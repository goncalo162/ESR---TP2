#!/usr/bin/env python3
"""Read frozen IMP-025 evidence and bracket packet gaps with existing control logs."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import statistics
import subprocess

OUTPUT = Path(__file__).resolve().parent
EXPERIMENTS = OUTPUT.parents[2]
NORMAL = EXPERIMENTS / "scenario-1/runs/imp025-technical-04"
JFR = OUTPUT.parent / "diagnosis-jfr-01"
DIAGNOSTIC = JFR / "imp025-jfr-core-02"
RUNS = (NORMAL, DIAGNOSTIC)
OBSERVERS = {"SR": "R ingresso", "RC1": "R egress C1", "RC2": "R egress C2"}
SEQUENCES = {"W1": [601], "W2": [1190, 1297], "W3": [1788]}
KINDS = {"ACTIVATE", "SUBSCRIPTION_RENEW", "ACTIVATE_ACK", "DEACTIVATE"}
ALERT = re.compile(r'^ROUTE_SWITCH |^FATAL |\btype=ERROR,|^EVENT .*Diagnostic\[.*\bphase=FAILED')
FIELDS = re.compile(r'([A-Za-z]+)=([^,\[\] ]+)')


def load(path):
    return json.loads(path.read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def utc(ns):
    return datetime.fromtimestamp(ns // 10**9, timezone.utc).strftime("%H:%M:%S") + f".{ns % 10**9:09}Z"


def preserve():
    result = {}
    root = EXPERIMENTS.parent
    for run in RUNS:
        checksums = run / "checksums.sha256"
        subprocess.run(["sha256sum", "--quiet", "-c", checksums.name], cwd=run, check=True)
        result[str(run.relative_to(root))] = {
            "checksums_sha256": sha(checksums),
            "manifest_sha256": sha(run / "manifest.json"),
            "files": len(checksums.read_text().splitlines()),
        }
    for key in ("approved", "diagnostic"):
        artifact = load(JFR / "artifact.json")
        assert sha(root / artifact[f"{key}_jar"]) == artifact[f"{key}_sha256"]
    return result


def pack(parser, run):
    frames = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    first = {}
    sizes = Counter()
    for observer in OBSERVERS:
        file = NORMAL / "captures" / f"{observer}.pcap"
        for timestamp, link, wire in parser.pcap(file):
            endpoints, ott = parser.udp_payload(link, wire)
            assert endpoints == parser.LINKS[observer][2:]
            stream, epoch, sequence, index, count, length, media = parser.ott(ott)
            assert (stream, epoch) == (run["stream_id"], run["epoch"])
            packet = {"ts_ns": timestamp, "ott_sha256": hashlib.sha256(ott).hexdigest(),
                      "count": count, "size": len(ott), "frame_size": length, "media_us": media}
            frames[sequence][observer][index].append(packet)
            first.setdefault(observer, {"sequence": sequence, "ts_ns": timestamp})
            sizes[observer] += 1
    for kept in run["captures"]:
        assert sizes[kept["observer"]] == kept["statistics"]["written"]
    return frames, first, sizes


def shape(group):
    return {
        "indices": sorted(group),
        "counts": {index: len(packets) for index, packets in sorted(group.items())},
        "first_ns": min((p["ts_ns"] for packets in group.values() for p in packets), default=None),
        "last_ns": max((p["ts_ns"] for packets in group.values() for p in packets), default=None)
    }


def packet_evidence(frames, first, run):
    result = {}
    for window, targets in SEQUENCES.items():
        w = next(w for w in run["windows"] if w["name"] == window)
        for seq in targets:
            group = frames.get(seq, {})
            # A frame absent on all observations needs a bracket from the adjacent
            # complete frames. This does not assign an invented timestamp to it.
            if group:
                lo = min(p["ts_ns"] for pkts in group["SR"].values() for p in pkts)
                hi = max(p["ts_ns"] for pkts in group["SR"].values() for p in pkts)
            else:
                lo = shape(frames[seq-1]["SR"])["last_ns"]
                hi = shape(frames[seq+1]["SR"])["first_ns"]
            assert w["start_ns"] < lo <= hi < w["end_ns"]
            indices = sorted(group.get("SR", {}))
            lost = {observer: sorted(set(indices) - set(group.get(observer, {})))
                    for observer in ("RC1", "RC2") if observer[1:] in w["active"]} if indices else None
            matches = {obs: all([p["ott_sha256"] for p in pkts] ==
                                [p["ott_sha256"] for p in group["SR"][idx]]
                                for idx, pkts in group[obs].items())
                       for obs in group if obs != "SR"}
            result[seq] = {
                "window": window, "active": w["active"], "source_packet_bracket_ns": [lo, hi],
                "source_packet_bracket_utc": [utc(lo), utc(hi)], "since_window_start_ms": (lo-w["start_ns"])/1e6,
                "time_since_first_capture_ms": {
                    obs: [(lo-row["ts_ns"])/1e6, (hi-row["ts_ns"])/1e6]
                    for obs,row in first.items() if row["ts_ns"] <= lo
                },
                "missing_indices_vs_ingress": lost, "matching_ott_bytes": matches,
                "capture_shapes": {candidate: {obs: shape(frames.get(candidate, {}).get(obs, {}))
                                              for obs in OBSERVERS}
                                   for candidate in (seq-1,seq,seq+1)}
            }
    return result


def read_logs(run_dir, stream, epoch):
    rows = []
    summaries = {}
    for node in ("S", "R", "C1", "C2"):
        log = (run_dir / "logs" / f"{node}.log").read_text().splitlines()
        local_rows = []
        neighbors = []
        snapshots = []
        video = []
        for number, line in enumerate(log, 1):
            if line.startswith("NEIGHBOR "):
                values = FIELDS.findall(line)
                snapshots.append({
                    "line": number, "peer": dict(values)["node"], "state": dict(values)["state"],
                    "connection": dict(values).get("connectionId")
                })
            if " NeighborUp[" in line or " NeighborDown[" in line:
                values = dict(FIELDS.findall(line))
                neighbors.append({
                    "line": number, "peer": values["nodeId"], "connection": values["connectionId"],
                    "kind": "UP" if " NeighborUp[" in line else "DOWN", "reason": values.get("reason")
                })
            if line.startswith("VIDEO "):
                video.append({"line": number, **dict(FIELDS.findall(line))})
            if "message=ControlMessage[" not in line:
                continue
            prefix, payload = line.split("message=ControlMessage[", 1)
            fields = dict(FIELDS.findall(payload))
            if fields.get("type") not in KINDS or fields.get("streamId") != stream or fields.get("serverEpoch") != epoch:
                continue
            values = dict(FIELDS.findall(prefix))
            row = {
                "node": node, "line": number, "sender": fields["senderId"], "type": fields["type"],
                "connection": values.get("connectionId"), "epoch": fields["serverEpoch"],
                "stream": fields["streamId"], "request": fields["requestId"],
                "subscription": fields["subscriptionId"], "wire_revision": int(fields["revision"])
            }
            for field in ("grantedLeaseMs", "leaseMs"):
                if field in fields:
                    row[field] = int(fields[field])
            local_rows.append(row)
        rows.extend(local_rows)
        summaries[node] = {
            "neighbors": neighbors,
            "neighbor_snapshots": len(snapshots),
            "observed_peer_sessions": {peer: sorted({(x["state"], x["connection"] or "")
                                                    for x in snapshots if x["peer"] == peer})
                                       for peer in sorted({x["peer"] for x in snapshots})},
            "alerts": [{"line": i, "text": line} for i,line in enumerate(log,1) if ALERT.search(line)],
            "video_after_first_valid": {},
            "stop_lines": [i for i,line in enumerate(log,1) if line.startswith("STOP ")],
        }
        starting = next((i for i,v in enumerate(video) if v.get("authorityValid") == "true"), len(video))
        video = video[starting:]
        if video:
            summaries[node]["video_after_first_valid"] = {
                "samples": len(video),
                "authority_values": sorted({x.get("authorityValid") for x in video}),
                "epochs": sorted({x.get("epoch") for x in video}),
                "consumers": sorted({x.get("consumer") for x in video}),
                "grant_revisions": sorted({x.get("grantRevision") for x in video}),
                "refused": sorted({int(x.get("refused", 0)) for x in video}),
                "last_line": video[-1]["line"],
            }
    return rows, summaries


def join_requests(rows):
    pairs = defaultdict(list)
    by_key = defaultdict(list)
    for row in rows:
        key = (row["request"], row["subscription"], row["wire_revision"], row["epoch"], row["stream"])
        by_key[key].append(row)
    for entries in by_key.values():
        for request in entries:
            if request["type"] not in ("ACTIVATE","SUBSCRIPTION_RENEW"):
                continue
            acks = [ack for ack in entries if ack["type"] == "ACTIVATE_ACK"
                    and ack["sender"] == request["node"] and ack["node"] == request["sender"]]
            pairs[(request["sender"],request["node"])].append({"request":request,"acks":acks})
    return pairs


def route_samples(run):
    # The Listing header publishes the snapshot's monotonic creation instant
    # and its age at the query. A log line has no timestamp of enqueue/print.
    # These are clock-mapped query observations, not timestamps of adjacent
    # asynchronously printed events.
    offsets = [sample["wall_ns"]-sample["mono_ns"] for sample in run["clock_samples"]]
    median = int(statistics.median(offsets))
    snapshots = []
    for number,line in enumerate((NORMAL/"logs/R.log").read_text().splitlines(),1):
        m = re.fullmatch(r'ROUTES capturedAt=(\d+) ageNanos=(\d+) count=snapshot',line)
        if m:
            snapshots.append({"line":number,"query_utc_ns_estimated":sum(map(int,m.groups()))+median})
    return snapshots,max(offsets)-min(offsets)


def correlate_leases(missing, pairs, samples):
    result = {}
    for seq, frame in missing.items():
        lo, hi = frame["source_packet_bracket_ns"]
        left = [x for x in samples if x["query_utc_ns_estimated"] < lo][-2:]
        right = [x for x in samples if x["query_utc_ns_estimated"] > hi][:2]
        bounds = [left[0]["line"],right[-1]["line"]]
        around = defaultdict(list)
        for (src,dst), transactions in pairs.items():
            label = f"{src}->{dst}"
            for txn in transactions:
                events_in_r = [x for x in [txn["request"],*txn["acks"]] if x["node"]=="R"]
                if any(bounds[0] <= x["line"] <= bounds[1] for x in events_in_r):
                    around[label].append(txn)
        result[seq] = {"route_observations_before":left,"route_observations_after":right,
                       "file_line_bounds":bounds,"correlated_transactions_by_log_order":dict(around)}
    return result


def main():
    arguments = argparse.ArgumentParser(description=__doc__)
    arguments.add_argument("--output", type=Path, default=OUTPUT/"correlation.json")
    destination = arguments.parse_args().output
    parser_path=EXPERIMENTS/"scenario-1/tools/analyze-captures.py"
    spec=importlib.util.spec_from_file_location("capture_analysis",parser_path)
    parser=importlib.util.module_from_spec(spec); spec.loader.exec_module(parser)
    original=preserve()
    run=load(NORMAL/"manifest.json")
    frames,first,counts=pack(parser,run)
    gaps=packet_evidence(frames,first,run)
    rows,log_summary=read_logs(NORMAL,run["stream_id"],run["epoch"])
    pairs=join_requests(rows)
    samples,spread=route_samples(run)
    diag=load(JFR/"core-correlation.json")
    d_run=load(DIAGNOSTIC/"manifest.json")
    d_rows,d_logs=read_logs(DIAGNOSTIC,d_run["stream_id"],d_run["epoch"])
    diag_pairs=join_requests(d_rows)
    d601=diag["frames"]["601"]
    result={
        "scope":"read-only investigation of two archived CORE sessions",
        "preservation":original, "epoch":run["epoch"], "stream":run["stream_id"],
        "capture_stats":{row["observer"]:row["statistics"] for row in run["captures"]},
        "first_canonical_datagrams":first,"packets":dict(counts),"packet_observations":gaps,
        "clock_sample_spread_ns":spread,"session_and_client_logs":log_summary,
        "transactions":{f"{src}->{dst}":{
            "requests":len(txns),
            "renewals":sum(t["request"]["type"]=="SUBSCRIPTION_RENEW" for t in txns),
            "vs_ack":Counter(len(t["acks"]) for t in txns),
            "first_revision":min(t["request"]["wire_revision"] for t in txns),
            "last_revision":max(t["request"]["wire_revision"] for t in txns),
            "leases_ms_observed":sorted({ack["grantedLeaseMs"] for t in txns for ack in t["acks"]}),
            "connection_at_receiver":sorted({t["request"]["connection"] for t in txns}),
            "connection_at_sender":sorted({ack["connection"] for t in txns for ack in t["acks"]}),
            "subscriptions":sorted({t["request"]["subscription"] for t in txns})
        } for (src,dst),txns in pairs.items()},
        "deactivation_messages_observed":[x for x in rows if x["type"]=="DEACTIVATE"],
        "lease_near_gaps_by_log_order":correlate_leases(gaps,pairs,samples),
        "diagnostic_601":{
            "status":diag["status"],"epoch":d_run["epoch"],"producer":[x["decision"] for x in d601["producer"]],
            "forwarder":Counter(x["decision"] for x in d601["forwarder"]),
            "udp_decisions":Counter(x["decision"] for x in d601["udp"]),
            "cache_decisions":Counter(x["cacheDecision"] for x in d601["udp"]),
            "matches_pcap_by_fragment":set(d601["S-out"])==set(d601["R-in"]) and all(
                [p["sha256"] for p in q]==[p["sha256"] for p in d601["R-in"][i]]
                for i,q in d601["S-out"].items()),
            "fragments":[int(i) for i in d601["S-out"]],
            "source_to_R_connection":diag["source_to_R_connection"],
            "session_observation_S":d_logs["S"]["neighbors"],
            "session_observation_R":d_logs["R"]["neighbors"],
            "matched_renewals":{f"{src}->{dst}":sum(t["request"]["type"]=="SUBSCRIPTION_RENEW" and bool(t["acks"])
                                                    for t in txns)
                                for (src,dst),txns in diag_pairs.items()},
        }
    }
    assert set(result["packet_observations"])=={601,1190,1297,1788}
    assert result["diagnostic_601"]["fragments"]==list(range(7))
    with destination.open("x") as f:
        json.dump(result,f,indent=2)
        f.write("\n")


if __name__=="__main__":
    main()
