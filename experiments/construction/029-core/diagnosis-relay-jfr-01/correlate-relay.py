#!/usr/bin/env python3
"""Compare PCAPs and RelayTrace events for missing fragments in one frozen run."""
import argparse
from collections import Counter, defaultdict
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import statistics

OBSERVERS = ("SR", "RC1", "RC2")
HOSTS = {"S": "10.0.0.20", "C1": "10.0.2.20", "C2": "10.0.1.20"}


def load(path):
    return json.loads(path.read_text())


def read_pcap(parser, run, manifest):
    records = {name: defaultdict(list) for name in OBSERVERS}
    for capture in manifest["captures"]:
        observer = capture["observer"]
        path = run / capture["file"]
        assert parser.sha256(path) == capture["sha256"]
        for timestamp, link, wire in parser.pcap(path):
            endpoint, payload = parser.udp_payload(link, wire)
            assert endpoint == parser.LINKS[observer][2:]
            stream, epoch, sequence, index, fragments, _, _ = parser.ott(payload)
            assert (stream, epoch) == (manifest["stream_id"], manifest["epoch"])
            records[observer][sequence,index].append({
                "utc_ns": timestamp, "fragments": fragments, "bytes": len(payload),
                "sha256": hashlib.sha256(payload).hexdigest(),
            })
    return records


def trace_rows(recorded, manifest):
    indexed = defaultdict(list)
    clocks = []
    cache_history = []
    for item in recorded:
        kind, values = item["type"], dict(item["values"])
        values.pop("eventThread", None)
        values.pop("stackTrace", None)
        values["type"] = kind
        if kind == "ott.RelayClock":
            clocks.append(values)
        elif kind == "ott.RelayCache" and values["sequence"] == -1:
            cache_history.append(values)
        elif kind in ("ott.RelayFragment","ott.RelayCache"):
            assert (values["streamId"],values["epoch"]) == (manifest["stream_id"],manifest["epoch"])
            indexed[(values["sequence"],values["index"])].append(values)
    for events in indexed.values():
        events.sort(key=lambda event:event["mono"])
    return indexed, clocks, cache_history


def validate_clock(clocks, samples):
    offsets = [row["wall_ns"] - row["mono_ns"] for row in samples]
    if not offsets or sorted(c["phase"] for c in clocks) != ["START","STOP"]:
        return None, False
    # The wall reading is millisecond-resolution, between the monotonic bounds.
    # This compares paired readings rather than comparing an event's commit UTC
    # with a monotonic timestamp collected before doing work in that event.
    limits = [[c["wallMillis"]*10**6-c["after"],(c["wallMillis"]+1)*10**6-c["before"]] for c in clocks]
    extrema = offsets + [bound for pair in limits for bound in pair]
    spread = max(extrema) - min(extrema)
    return {"offset_ns":int(statistics.median(offsets)),"combined_spread_ns":spread,
            "collector_spread_ns":max(offsets)-min(offsets),"relay_offset_bounds_ns":limits}, spread <= 5_000_000


def scoped_lineages(log):
    ids = defaultdict(set)
    for line in log.read_text().splitlines():
        if " NeighborUp[" not in line:
            continue
        match = re.search(r'NeighborUp\[session=Session\[nodeId=([^,]+), .*?connectionId=([a-f0-9-]+),',line)
        if match:
            ids[match[1]].add(match[2])
    return ids


def classify(events, ingress, peer, sessions, valid, clock):
    if not valid:
        return "INCONCLUSIVE_RECORDING_OR_CAPTURE"
    if len(ingress) != 1:
        return "INCONCLUSIVE_MULTIPLICITY_AT_INGRESS"
    received = [v for v in events if v.get("action")=="UDP_RECEIVED"]
    if len(received) != 1:
        return "INCONCLUSIVE_NO_UNIQUE_JVM_RECEIVE"
    first = received[0]
    packet = ingress[0]
    if (first["bytes"] != packet["bytes"] or first["fragments"] != packet["fragments"]
            or first.get("detail") != "/10.0.0.20:5101"):
        return "INCONCLUSIVE_RECEIVER_METADATA_MISMATCH"
    # Check event time against the actual packet as a sanity bound for the
    # local capture/socket observation. Identity is still the primary join.
    elapsed = first["mono"] + clock["offset_ns"] - packet["utc_ns"]
    if not -5_000_000 <= elapsed <= 1_000_000_000:
        return "INCONCLUSIVE_RECEIVER_TIME_MISMATCH"

    def actions(action, who=None, detail=None):
        return [v for v in events if v.get("action") == action and v["mono"] >= first["mono"]
                and (who is None or v.get("peer") == who and v.get("connectionId") in sessions[who])
                and (detail is None or v.get("detail") == detail)]
    def cache(side, who, limit, connection=None):
        return [v for v in events if v["type"]=="ott.RelayCache" and v.get("side")==side
                and v["host"]==HOSTS[who] and first["mono"]<=v["mono"]<=limit
                and (connection is None or v.get("connectionId")==connection)]
    drops = actions("INGRESS_DROP","S","UNAUTHORIZED_UPSTREAM")
    admitted = actions("QUEUE_ADMITTED",peer)
    if len(drops)==1 and not admitted:
        checks = cache("INGRESS","S",drops[0]["mono"])
        if len(checks)==1:
            observed = checks[0]
            if observed["decision"]=="EXPIRED" and observed["mono"]>=observed["expires"]>0:
                return "RELAY_INGRESS_CACHE_EXPIRED"
            if observed["decision"] in {"ABSENT","UNRESOLVED"}:
                return "RELAY_INGRESS_CACHE_"+observed["decision"]
    refusals = actions("UDP_REFUSED",peer,"NO_ADDRESS")
    if (len(admitted)==1 and len(refusals)==1 and actions("EGRESS_VISIBLE",peer)
            and actions("SEND_BEGIN",peer) and actions("EGRESS_DROP",peer,"SEND_FAILED")
            and not actions("UDP_CHANNEL_RESULT",peer)):
        refusal = refusals[0]
        checks = cache("EGRESS",peer,refusal["mono"],refusal["connectionId"])
        if len(checks)==1 and admitted[0]["mono"]<=checks[0]["mono"]:
            observed = checks[0]
            if observed["decision"]=="EXPIRED" and observed["mono"]>=observed["expires"]>0:
                return "RELAY_EGRESS_CACHE_EXPIRED"
            if observed["decision"] in {"ABSENT","UNRESOLVED"}:
                return "RELAY_EGRESS_CACHE_"+observed["decision"]
    for action, who in (("QUEUE_EVICTED",peer),("QUEUE_REMOVED",peer),("QUEUE_REFUSED",peer),
                        ("EGRESS_DROP",peer),("FORWARD_DROP",None),("INGRESS_DROP",None)):
        found = actions(action,who)
        reasons = {v["detail"] for v in found}
        if len(reasons)==1:
            return f"OBSERVED_{action}_{reasons.pop()}"
    if actions("SEND_RETURN",peer,"SENT"):
        return "INCONCLUSIVE_FULL_SEND_BEFORE_MISSING_CAPTURE"
    return "INCONCLUSIVE_NO_TERMINAL_TRACE"


def correlate(parser, run, event_path):
    manifest = load(run/"manifest.json")
    analysis = load(run/"analysis.json") if (run/"analysis.json").exists() else {}
    recorded = load(event_path)["recording"]["events"]
    records = read_pcap(parser, run, manifest)
    indexed,clocks,cache_history = trace_rows(recorded,manifest)
    clock, calibrated = validate_clock(clocks,manifest["clock_samples"])
    # Ensure it is a complete recording, not an extract that could have
    # dropped events or a PCAP whose kernel/interface counters are unverified.
    data_loss = any(item["type"]=="jdk.DataLoss" for item in recorded)
    capture_ok = len(manifest["captures"]) == 3 and all(
        capture.get("exit_code")==0
        and all(type(capture["statistics"].get(field)) is int and capture["statistics"][field]==0
                for field in ("kernel_dropped","interface_dropped"))
        and capture["statistics"]["written"]==sum(map(len,records[capture["observer"]].values()))
        for capture in manifest["captures"])
    valid = calibrated and not data_loss and capture_ok and (run/"relay.jfr").stat().st_size < 16*1024**2
    sessions = scoped_lineages(run/"logs/R.log")
    results = []
    missing_at_ingress = {}
    controls = []
    control_counts = Counter()
    windows = {w["name"]:w for w in manifest["windows"]}
    for window in analysis.get("windows", []):
        name = window["name"]
        lo, hi = window["first_frame"],window["last_frame"]
        targets = windows[name]["active"]
        input_keys = {key:packets for key,packets in records["SR"].items() if lo<=key[0]<=hi}
        missing_at_ingress[name] = sorted(set(range(lo,hi+1)) - {key[0] for key in input_keys})
        for key,input_record in sorted(input_keys.items()):
            events = indexed.get(key, [])
            for peer in targets:
                capture = records["R"+peer].get(key)
                if capture:
                    sent = [v for v in events if v.get("action")=="SEND_RETURN"
                            and v.get("peer")==peer and v.get("detail")=="SENT"]
                    if (valid and len(capture)==len(input_record)==len(sent)==1
                            and capture[0]["sha256"]==input_record[0]["sha256"]
                            and control_counts[name,peer]<2):
                        controls.append({"window":name,"sequence":key[0],"index":key[1],"peer":peer,
                                         "packet":capture[0],"send_event":sent[0]})
                        control_counts[name,peer]+=1
                    continue
                diagnosis = classify(events,input_record,peer,sessions,valid,clock)
                results.append({"window":name,"sequence":key[0],"index":key[1],"peer":peer,
                                "SR":input_record,"class":diagnosis,"trace":events})
    totals = Counter(row["class"] for row in results)
    kind = "OBSERVED_INSTRUMENTED_CAUSES" if controls and any(not name.startswith("INCONCLUSIVE")
                                                            for name in totals) else "INCONCLUSIVE"
    return {"status":kind,"run":manifest["run_id"],"scope":"R only, diagnostic JAR; no V-025-B acceptance",
            "epoch":manifest["epoch"],"collector_result":manifest.get("collection_result"),
            "clock":clock,"recording_calibrated":calibrated,"jfr_data_loss":data_loss,"capture_ok":capture_ok,
            "recording_events":len(recorded),"linked_sessions":{k:sorted(v) for k,v in sessions.items()},
            "pcap_control_samples":controls,"missing_at_SR_full_sequences":missing_at_ingress,
            "classification_counts_by_missing_branch_fragment":dict(totals),"missing_branch_fragments":results,
            "cache_lifecycle":cache_history}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run",type=Path)
    parser.add_argument("events",type=Path)
    parser.add_argument("output",type=Path)
    args = parser.parse_args()
    analyzer=Path(__file__).resolve().parents[3]/"scenario-1/tools/analyze-captures.py"
    spec=importlib.util.spec_from_file_location("capture_analysis",analyzer)
    pcap=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pcap)
    result=correlate(pcap,args.run,args.events)
    with args.output.open("x") as f:
        json.dump(result,f,indent=2)
        f.write("\n")
    print(result["status"],result["classification_counts_by_missing_branch_fragment"])


if __name__=="__main__":
    main()
