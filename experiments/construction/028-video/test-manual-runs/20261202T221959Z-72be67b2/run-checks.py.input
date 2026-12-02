#!/usr/bin/env python3
"""IMP-023 fixed-JAR real TCP/UDP rehearsal and interactive graphical human manual."""
import argparse
from collections import deque
import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import socket
import shutil
import subprocess
import sys
import threading
import time
import uuid

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parents[3]
FIXED = TOOLS.parent / "test-03/fixed-artifact.json"


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as source:
        for part in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(part)
    return digest.hexdigest()


def fields(line):
    return dict(word.split("=", 1) for word in line.split() if "=" in word)


class Node:
    def __init__(self, bench, identity, role, graphical, log_key=None):
        self.bench = bench
        self.identity = identity
        self.log_key = log_key or identity
        self.play_requests = 0
        self.rows = deque(maxlen=4096)
        self.sequence = 0
        self.condition = threading.Condition()
        self.reader_error = None
        self.stopped = False
        self.log = (bench.run / (self.log_key + ".log")).open("w", encoding="utf-8")
        command = [str(bench.java), "-Xmx192m", "-Djava.awt.headless=" + str(not graphical).lower(),
                   "-cp", str(bench.jar), "pt.uminho.esr.ott.app.OttApplication", "--role", role,
                   "--config", str(bench.run / (identity + ".properties"))]
        self.process = subprocess.Popen(command, cwd=ROOT, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                        stderr=subprocess.STDOUT, text=True, bufsize=1)
        bench.report["processes"][self.log_key] = {"pid": self.process.pid, "command": command,
                                                "graphical_requested": graphical}
        self.reader = threading.Thread(target=self.read, name="manual-log-" + identity, daemon=True)
        self.reader.start()
        self.wait(lambda line: line.startswith("READY node=" + identity), 20)
        if identity == "C1":
            expected = "GUI_READY" if graphical else "HEADLESS_NO_GUI"
            self.wait(lambda line: line == expected, 3)

    def read(self):
        try:
            for raw in self.process.stdout:
                line = raw.rstrip("\n")
                self.log.write(line + "\n")
                self.log.flush()
                with self.condition:
                    self.sequence += 1
                    self.rows.append((self.sequence, line))
                    self.condition.notify_all()
        except Exception as error:
            self.reader_error = repr(error)
        finally:
            self.log.close()

    def send(self, command):
        if self.process.poll() is not None:
            raise RuntimeError(self.identity + " exited before command: " + command)
        if command.startswith("play "):
            self.play_requests += 1
        self.bench.event("command", node=self.identity, command=command)
        self.process.stdin.write(command + "\n")
        self.process.stdin.flush()

    def wait(self, predicate, seconds, after=0):
        deadline = time.monotonic() + seconds
        with self.condition:
            while True:
                for sequence, line in self.rows:
                    if sequence > after and predicate(line):
                        return line
                if self.process.poll() is not None:
                    raise RuntimeError(self.identity + " exited while waiting; inspect " + self.identity + ".log")
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise TimeoutError(self.identity + " observation deadline; inspect " + self.identity + ".log")
                self.condition.wait(min(remaining, 0.1))

    def query(self, command, predicate, seconds=15, deadline=None):
        if deadline is None:
            deadline = time.monotonic() + seconds
        next_query = time.monotonic()
        start = self.sequence
        while time.monotonic() < deadline:
            now = time.monotonic()
            if now >= next_query:
                self.send(command)
                next_query = now + 0.15
            with self.condition:
                for sequence, line in self.rows:
                    if sequence > start and predicate(line):
                        return line
                start = self.sequence
                if self.process.poll() is not None:
                    raise RuntimeError(self.identity + " exited; inspect process log")
                remaining = min(next_query, deadline) - time.monotonic()
                if remaining > 0:
                    self.condition.wait(remaining)
        raise TimeoutError(self.identity + " query deadline: " + command)

    def request_reply(self, command, predicate, deadline):
        start = self.sequence
        self.send(command)
        with self.condition:
            while True:
                for sequence, line in self.rows:
                    if sequence > start and predicate(line):
                        return line
                if self.process.poll() is not None:
                    raise RuntimeError(self.identity + " exited before command response")
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise TimeoutError(self.identity + " command response deadline: " + command)
                self.condition.wait(remaining)

    def finish(self, already_requested=False):
        if self.stopped:
            return
        if not already_requested:
            self.send("quit")
        self.process.wait(timeout=8)
        self.reader.join(1)
        outcome = {"exit": self.process.returncode, "alive": self.process.poll() is None,
                   "log_reader_alive": self.reader.is_alive(), "log_reader_error": self.reader_error,
                   "shutdown_record": any(line == "SHUTDOWN node=" + self.identity + " phase=closing-output"
                                          for _, line in self.rows)}
        self.bench.report["processes"][self.log_key]["termination"] = outcome
        self.process.stdin.close()
        self.process.stdout.close()
        if outcome != {"exit": 0, "alive": False, "log_reader_alive": False,
                       "log_reader_error": None, "shutdown_record": True}:
            raise RuntimeError(self.identity + " incomplete normal shutdown: " + repr(outcome))
        self.stopped = True

    def kill_for_recovery(self):
        self.process.kill()
        self.process.wait(timeout=4)
        self.reader.join(1)
        outcome = {"expected_injected_fault": True, "exit": self.process.returncode,
                   "alive": self.process.poll() is None, "log_reader_alive": self.reader.is_alive(),
                   "log_reader_error": self.reader_error}
        self.bench.report["processes"][self.log_key]["termination"] = outcome
        self.process.stdin.close()
        self.process.stdout.close()
        if outcome["alive"] or outcome["log_reader_alive"] or outcome["log_reader_error"] or self.process.returncode != -9:
            raise RuntimeError("Injected source death did not terminate physically: " + repr(outcome))
        self.stopped = True
        self.bench.event("real_source_death", node=self.identity, pid=self.process.pid, termination=outcome)



class Bench:
    def __init__(self, args, run, report):
        self.args, self.run, self.report = args, run, report
        self.nodes = {}
        self.java = args.jdk_home / "bin/java"
        self.fixed = json.loads(FIXED.read_text())
        self.jar = ROOT / self.fixed["jar"]["path"]
        self.media = {}
        self.hashes = {}
        self.ports = {}
        self.output = (run / "manual.log").open("w", encoding="utf-8")
        self.events = (run / "events.jsonl").open("w", encoding="utf-8")

    def persist(self):
        temporary = self.run / "report.json.tmp"
        temporary.write_text(json.dumps(self.report, ensure_ascii=False, indent=2) + "\n")
        temporary.replace(self.run / "report.json")

    def emit(self, message):
        print(message, flush=True)
        self.output.write(message + "\n")
        self.output.flush()

    def event(self, event, **values):
        self.events.write(json.dumps({"at": now(), "event": event, **values}, ensure_ascii=False) + "\n")
        self.events.flush()

    def confirm(self, stage, description):
        self.emit("STAGE " + str(stage) + ": " + description)
        human = self.args.kind == "human"
        answer = input("Inspecionaste e confirmas esta etapa? [sim/nao] ").strip().lower() if human else None
        self.report["stages"].append({"stage": stage, "description": description,
                                      "technical_pass": True, "human_confirmed": answer == "sim" if human else False,
                                      "at": now()})
        self.event("stage_confirmation", **self.report["stages"][-1])
        self.persist()
        if human and answer != "sim":
            raise RuntimeError("Operator did not confirm stage " + str(stage))

    def preflight(self):
        if sha256(self.jar) != self.fixed["jar"]["sha256"]:
            raise RuntimeError("Fixed JAR mismatch")
        bad = [name for name, digest in self.fixed["source_POM_sha256"].items()
               if not (ROOT / name).is_file() or sha256(ROOT / name) != digest]
        if bad:
            raise RuntimeError("Source/POM mismatch: " + repr(bad))
        tool_manifest = TOOLS / "tools-manifest.json"
        tools = json.loads(tool_manifest.read_text())
        if sha256(FIXED) != tools["fixed_manifest_sha256"]:
            raise RuntimeError("Test03 fixed manifest changed")
        if any(sha256(TOOLS / name) != digest for name, digest in tools["sha256"].items()):
            raise RuntimeError("Manual tools mismatch")
        self.report["tools_sha256"] = {**tools["sha256"], "tools-manifest.json": sha256(tool_manifest)}
        shutil.copy2(TOOLS / "run-checks.py", self.run / "run-checks.py.input")
        shutil.copy2(tool_manifest, self.run / "tools-manifest.json.input")
        shutil.copy2(FIXED, self.run / "fixed-artifact.json.input")
        version = subprocess.run([str(self.java), "-version"], stdout=subprocess.PIPE,
                                 stderr=subprocess.STDOUT, text=True, check=True, timeout=15).stdout
        if not re.search(r'version "21(?:\.|\")', version):
            raise RuntimeError("JDK21 required")
        self.report.update(java_version=version, jar=self.fixed["jar"], fixed_manifest_sha256=sha256(FIXED),
                           source_POM_hashes_verified=len(self.fixed["source_POM_sha256"]))
        self.emit(version.strip())
        self.emit("JAR_SHA256=" + sha256(self.jar))
        for original in self.fixed["approved_media"]:
            item = dict(original)
            alias = item["alias"]
            path = ((self.args.media_dir / (alias.lower() + ".Mjpeg")) if self.args.media_dir
                    else ROOT / item["path"]).resolve()
            audit = ROOT / item["records"]
            if sha256(audit) != item["records_sha256"]:
                raise RuntimeError("Approved independent frame index mismatch: " + alias)
            records = [json.loads(line) for line in audit.read_text().splitlines()]
            digest = hashlib.sha256()
            count, consumed = 0, 0
            hashes = set()
            with path.open("rb") as source:
                for record in records:
                    prefix = source.read(5)
                    if prefix != record["prefix"].encode("ascii") or record["offset"] != consumed:
                        raise RuntimeError("Media prefix/index mismatch: " + alias)
                    body = source.read(record["length"])
                    if len(body) != record["length"] or hashlib.sha256(body).hexdigest() != record["jpeg_sha256"]:
                        raise RuntimeError("Media frame mismatch: " + alias)
                    digest.update(prefix)
                    digest.update(body)
                    consumed += 5 + len(body)
                    count += 1
                    hashes.add(record["jpeg_sha256"])
                if source.read(1):
                    raise RuntimeError("Media has unexpected trailing records: " + alias)
            if digest.hexdigest() != item["sha256"] or count != item["expected_full_file_frames"] or consumed != item["bytes"]:
                raise RuntimeError("Complete approved media mismatch: " + alias)
            item.update(actual_path=str(path), actual_sha256=digest.hexdigest(), actual_frames=count,
                        actual_bytes=consumed, independent_index_all_frames=True, EOF=True,
                        scan="Independent Python integrity scan; not whole-file playback through VideoSource")
            self.media[alias], self.hashes[alias] = item, hashes
            self.report["media"].append(item)
            self.emit("MEDIA_INTEGRITY_PASS alias=" + alias + " frames=" + str(count) + " EOF=true sha256=" + digest.hexdigest())
        self.persist()
        self.confirm(1, "JDK/JAR/fontes e quatro binários completos fixados por hash; leitura integral independente/EOF")

    def configure(self):
        used = set()
        for index, identity in enumerate(["B", "S1", "S2", "R", "C1", "C2"]):
            self.ports[identity] = {}
            for offset, (kind, socktype) in enumerate([("control", socket.SOCK_STREAM), ("data", socket.SOCK_DGRAM)]):
                if identity == "B" and kind == "data":
                    continue
                with socket.socket(socket.AF_INET, socktype) as sock:
                    if self.args.port_base:
                        port = self.args.port_base + index * 2 + offset
                        sock.bind(("127.0.0.1", port))
                    else:
                        sock.bind(("127.0.0.1", 0))
                        port = sock.getsockname()[1]
                if port in used:
                    raise RuntimeError("Port collision; no silently changed ports")
                used.add(port)
                self.ports[identity][kind] = port
        ids = ["S1", "S2", "R", "C1", "C2"]
        topology = ["node.ids=" + ",".join(ids)]
        for identity in ids:
            role = "SERVER" if identity.startswith("S") else "RELAY" if identity == "R" else "CLIENT"
            neighbors = "S1,S2,C1,C2" if identity == "R" else "R"
            for key, value in {"host": "127.0.0.1", "controlPort": self.ports[identity]["control"],
                               "dataPort": self.ports[identity]["data"], "role": role, "neighbors": neighbors}.items():
                topology.append("node." + identity + "." + key + "=" + str(value))
            profile = ["node.id=" + identity, "node.role=" + role, "bind.host=127.0.0.1",
                       "advertised.host=127.0.0.1", "control.port=" + str(self.ports[identity]["control"]),
                       "data.port=" + str(self.ports[identity]["data"]), "bootstrap.host=127.0.0.1",
                       "bootstrap.port=" + str(self.ports["B"]["control"])]
            if role == "SERVER":
                items = [m for m in self.media.values() if m["server_id"] == identity]
                bases = {str(Path(item["actual_path"]).parent) for item in items}
                if len(bases) != 1:
                    raise RuntimeError("The two approved files for a server must share one media.base")
                profile.extend(["streams.file=" + identity + "-streams.properties", "media.base=" + bases.pop()])
                streams = ["stream.ids=" + ",".join(m["stream_id"] for m in items)]
                for item in items:
                    local = Path(item["actual_path"])
                    key = "stream." + item["stream_id"]
                    streams.extend([key + ".title=" + item["alias"] + " " + item["title"],
                                    key + ".file=" + local.name, key + ".fps=10", key + ".loop=true"])
                (self.run / (identity + "-streams.properties")).write_text("\n".join(streams) + "\n")
            (self.run / (identity + ".properties")).write_text("\n".join(profile) + "\n")
        (self.run / "topology.properties").write_text("\n".join(topology) + "\n")
        (self.run / "B.properties").write_text("node.id=B\nnode.role=BOOTSTRAP\nbind.host=127.0.0.1\nadvertised.host=127.0.0.1\ncontrol.port="
                                                + str(self.ports["B"]["control"]) + "\ntopology.file=topology.properties\n")
        self.report["ports"] = self.ports
        self.persist()

    def start(self):
        self.configure()
        for identity in ["B", "S1", "S2", "R", "C2", "C1"]:
            role = "BOOTSTRAP" if identity == "B" else "SERVER" if identity.startswith("S") else "RELAY" if identity == "R" else "CLIENT"
            graphical = self.args.kind == "human" and identity == "C1"
            # Register before ready()/GUI checks, so a failed startup is still owned and cleaned.
            node = Node.__new__(Node)
            self.nodes[identity] = node
            node.__init__(self, identity, role, graphical)
        catalogs = {}
        for client in ["C1", "C2"]:
            catalogs[client] = []
            for item in self.media.values():
                line = self.nodes[client].query("catalog", lambda value: value.startswith("CATALOG_STREAM stream=" + item["stream_id"])
                                                and "origin=" + item["server_id"] in value, 25)
                catalogs[client].append(line)
            self.nodes[client].query("neighbors", lambda value: value.startswith("NEIGHBOR node=R state=ACTIVE"), 15)
        self.report["catalogs"] = catalogs
        self.confirm(2, "Seis JVMs reais, TCP v2/UDP localhost; catálogo A/B emS1 e C/D emS2. Human: janela real C1 com quatro entradas; C2 é headless.")

    def video(self, identity, alias, minimum=1, deadline=None):
        item = self.media[alias]
        def matches(line):
            if not line.startswith("VIDEO phase=PLAYING"):
                return False
            state = fields(line)
            return (state.get("selection") == item["stream_id"] and state.get("admitted") == item["stream_id"]
                    and state.get("epoch") not in (None, "NONE") and int(state.get("frames", 0)) >= minimum
                    and int(state.get("presented", 0)) > 0 and state.get("lastFrameSha256") in self.hashes[alias])
        line = self.nodes[identity].query("video", matches, 20, deadline=deadline)
        self.event("video_observation", node=identity, alias=alias, status=line,
                   scope="Real App TCP/UDP decoded frame sample; complete-file membership, not complete playback")
        return fields(line)

    def play(self, identity, alias):
        deadline = time.monotonic() + 20
        node = self.nodes[identity]
        stream = self.media[alias]["stream_id"]
        self.emit("ELIGIBILITY_WAIT node=" + identity + " stream=" + stream + ";no Play sent yet;one shared20s budget")
        self.event("eligibility_wait", node=identity, stream=stream)
        try:
            eligible = node.query("routes", lambda line: line.startswith("ROUTE stream=" + stream + " ")
                                  and fields(line).get("costMicros", "UNAVAILABLE") != "UNAVAILABLE", deadline=deadline)
        except TimeoutError:
            self.event("eligibility_wait_timeout", node=identity, stream=stream, play_sent=False)
            raise TimeoutError("TEMPORARY_ELIGIBILITY_WAIT_EXPIRED_NO_PLAY: " + stream)
        self.event("eligibility_observed_before_single_play", node=identity, stream=stream, route=eligible,
                   scope="Observation before Play;response can still refuse if state changes")
        response = node.request_reply("play " + stream,
                                      lambda line: line.startswith("PLAY stream=" + stream + " requested="), deadline)
        accepted = fields(response).get("requested") == "true"
        self.event("play_response", node=identity, stream=stream, accepted=accepted, response=response)
        if not accepted:
            category = "REFUSED_UNCLASSIFIED"
            state, route, catalog, diagnostic_failure = {}, None, None, None
            try:
                state = fields(node.query("video", lambda line: line.startswith("VIDEO "), deadline=deadline))
                route = node.query("routes", lambda line: line.startswith("ROUTE stream=" + stream + " ")
                                   or line == "ROUTES_END", deadline=deadline)
                catalog = node.query("catalog", lambda line: line.startswith("CATALOG_STREAM stream=" + stream + " ")
                                     or line == "CATALOG_END", deadline=deadline)
                if state.get("phase") in ("FAILED", "CLOSED", "STOPPING"):
                    category = "REFUSED_CLIENT_STATE"
                elif catalog != "CATALOG_END" and fields(route).get("costMicros", "UNAVAILABLE") == "UNAVAILABLE":
                    category = "REFUSED_TEMPORARY_ELIGIBILITY_EVIDENCE"
            except (RuntimeError, TimeoutError) as problem:
                diagnostic_failure = repr(problem)
            self.event("play_refused", node=identity, stream=stream, category=category, video=state,
                       route=route, catalog=catalog, diagnostic_failure=diagnostic_failure,
                       classification_scope="Post-response observations;not an atomic refusal reason;never activation failure")
            raise RuntimeError(category + ": " + response)
        try:
            return self.video(identity, alias, deadline=deadline)
        except TimeoutError:
            latest = next((fields(line) for _, line in reversed(node.rows) if line.startswith("VIDEO ")), {})
            if latest.get("admitted") == "NONE":
                category = "ADMISSION_NOT_CONFIRMED"
            elif latest.get("authorityValid") == "false":
                category = "ACTIVATION_UNAVAILABLE_BY_DEADLINE"
            elif latest.get("authorityValid") == "true":
                category = "DATA_OR_PRESENTATION_TIMEOUT_WITH_AUTHORITY"
            else:
                category = "ACCEPTED_PLAY_TIMEOUT_UNCLASSIFIED"
            self.event("accepted_play_timeout", node=identity, stream=stream, category=category, video=latest)
            raise TimeoutError(category + ": " + stream)

    def stop(self, identity):
        self.nodes[identity].send("stop")
        line = self.nodes[identity].query("video", lambda value: value.startswith("VIDEO phase=IDLE")
                                         and fields(value).get("admitted") == "NONE", 5)
        self.event("withdrawal_observed", node=identity, status=line)

    def four(self):
        for alias, item in self.media.items():
            state = self.play("C1", alias)
            self.emit("PLAY_REAL alias=" + alias + " UUID=" + item["stream_id"] + " title=" + item["title"])
            if self.args.kind == "human":
                description = input("Observa a janela C1 até reconheceres " + alias + ". Descreve o conteúdo visto (nao aborta): ").strip()
                if len(description) < 4 or description.lower() in ("nao", "sim"):
                    raise RuntimeError("Identifiable human content description required: " + alias)
                state = self.video("C1", alias)
                self.report["content_witnesses"].append({"alias": alias, "stream_id": item["stream_id"],
                                                         "description": description, "at": now(), "state": state})
                self.event("human_content_witness", **self.report["content_witnesses"][-1])
            else:
                self.video("C1", alias, int(state["frames"]) + 5)
        self.confirm(3, "Quatro UUID reproduzidos porTCP/UDP; descrição visual de A/B/C/D só no modo human")

    def continuity(self):
        before = self.play("C1", "A")
        node = self.nodes["C1"]
        plays = node.play_requests
        keys = ("selection", "admitted", "consumer", "epoch", "grantRevision")
        if before.get("authorityValid") != "true":
            raise RuntimeError("CONTINUITY_REQUIRES_VALID_INITIAL_AUTHORITY")
        cursor = node.sequence
        began = time.monotonic()
        deadline = began + 12
        next_sample = began
        generations, traffic, samples = set(), [], []
        self.emit("CONTINUITY_REAL: observar ciclos de anúncios sem clicar Play/Stop;autoridade válida deve manter PLAYING.")
        while time.monotonic() < deadline:
            state = fields(node.query("video", lambda line: line.startswith("VIDEO "), deadline=deadline))
            with node.condition:
                for sequence, line in node.rows:
                    if sequence <= cursor or "streamId=" + self.media["A"]["stream_id"] not in line:
                        continue
                    if "serverEpoch=" + before["epoch"] not in line:
                        continue
                    kind = "announcement" if "type=STREAM_ANNOUNCE" in line else "withdrawal" if "type=STREAM_WITHDRAW" in line else None
                    if kind is not None:
                        match = re.search(r"announceSeq=(\d+)", line)
                        if match and kind == "announcement":
                            generations.add(int(match.group(1)))
                        traffic.append({"log_sequence": sequence, "kind": kind,
                                        "generation": int(match.group(1)) if match else None, "raw": line})
                cursor = node.sequence
            sample = {"at": now(), "elapsed_seconds": time.monotonic() - began, "state": state}
            samples.append(sample)
            self.event("authority_continuity_sample", **sample)
            self.report["announcement_continuity"] = {
                "before": before, "samples": samples, "control_traffic": traffic,
                "distinct_announcement_generations": sorted(generations), "required_generations": 3,
                "observation_cap_seconds": 12, "minimum_seconds": 6,
                "play_requests_before": plays, "play_requests_after": node.play_requests,
                "scope": "VIDEO authorityValid revalidates current owner grant/confirmation/lease;owner lease/context internals are not separately serialized by CLI."}
            if state.get("authorityValid") != "true":
                self.persist()
                raise RuntimeError("CONTINUITY_AUTHORITY_LOST:actual revocation observed;not classify as catalog-only cut")
            if any(state.get(key) != before[key] for key in keys):
                self.persist()
                raise RuntimeError("CONTINUITY_AUTHORITY_OR_SELECTION_CHANGED")
            if state.get("phase") != "PLAYING":
                self.persist()
                raise RuntimeError("CONTINUITY_CUT_WITH_VALID_AUTHORITY")
            if int(state["frames"]) < int(before["frames"]) or int(state["presented"]) < int(before["presented"]):
                self.persist()
                raise RuntimeError("CONTINUITY_COUNTER_REGRESSION")
            if (len(generations) >= 3 and time.monotonic() - began >= 6
                    and int(state["frames"]) >= int(before["frames"]) + 5):
                if node.play_requests != plays:
                    raise RuntimeError("CONTINUITY_UNEXPECTED_NEW_PLAY")
                self.report["announcement_continuity"]["technical_pass"] = True
                self.persist()
                self.emit("CONTINUITY_PASS generations=" + str(len(generations)) + " samples=" + str(len(samples))
                          + " withdrawalsObserved=" + str(sum(t["kind"] == "withdrawal" for t in traffic)))
                self.confirm(4, "Ciclos de anúncios:mesma seleção/consumidor/época/grant,autoridade válida e PLAYING contínuo;observa a janela e responde nao se viste cortes")
                return
            next_sample = max(next_sample + 0.15, time.monotonic())
            remaining = min(next_sample, deadline) - time.monotonic()
            if remaining > 0:
                time.sleep(remaining)
        self.persist()
        raise TimeoutError("CONTINUITY_ANNOUNCEMENT_CYCLES_NOT_ESTABLISHED_WITHIN_12S")

    def gui_controls(self):
        if self.args.kind == "human":
            input("Na janela C1,clica Stop e depois Enter neste terminal. ")
            self.nodes["C1"].query("video", lambda line: line.startswith("VIDEO phase=IDLE")
                                   and fields(line).get("admitted") == "NONE", 5)
            input("Seleciona B (UUID final0002) no catálogo da janela C1,clica Play e depois Enter. ")
            self.video("C1", "B")
        else:
            self.stop("C1")
            self.play("C1", "B")
        self.confirm(5, "Stop com retirada confirmada e novo Play; no modo human ambos pelos botões da GUI real")

    def recovery(self):
        self.stop("C1")
        self.stop("C2")
        before = self.play("C1", "A")
        other = self.play("C2", "D")
        plays = self.nodes["C1"].play_requests
        self.emit("RECOVERY_REAL: matar S1, observar UNAVAILABLE, reiniciar S1. Não clicar Play/Stop durante esta etapa.")
        self.nodes["S1"].kill_for_recovery()
        unavailable_line = self.nodes["C1"].query("video", lambda line: line.startswith("VIDEO phase=UNAVAILABLE"), 15)
        unavailable = fields(unavailable_line)
        for key in ("selection", "admitted", "consumer"):
            if unavailable.get(key) != before[key]:
                raise RuntimeError("Source death lost admitted client intention: " + key)
        other_continues = self.video("C2", "D", int(other["frames"]) + 5)
        replacement = Node.__new__(Node)
        self.nodes["S1"] = replacement
        replacement.__init__(self, "S1", "SERVER", False, log_key="S1-restarted")
        restored = self.video("C1", "A", int(before["frames"]) + 5)
        for key in ("selection", "admitted", "consumer"):
            if restored[key] != before[key]:
                raise RuntimeError("Recovery replaced admitted client intention: " + key)
        if restored["epoch"] == before["epoch"] or self.nodes["C1"].play_requests != plays:
            raise RuntimeError("Expected new source epoch and no new Play command")
        self.report["recovery_without_new_play"] = {
            "before": before, "unavailable": unavailable, "restored": restored,
            "C2_D_continues": other_continues, "play_requests_before": plays,
            "play_requests_after": self.nodes["C1"].play_requests,
            "scope": "Real source JVM death/restart changes source epoch and authority. Same-grant recovery is a separate deterministic I07 oracle."}
        self.event("real_recovery_without_new_play", **self.report["recovery_without_new_play"])
        self.persist()
        self.confirm(6, "A recuperou na mesma seleção/consumidor,sem novo Play; morte/reinício real deS1 com época nova. D/S2 continuou.")

    def sharing(self):
        self.stop("C1")
        self.stop("C2")
        one = self.play("C1", "A")
        two = self.play("C2", "A")
        if one["epoch"] != two["epoch"] or one["consumer"] == two["consumer"]:
            raise RuntimeError("Expected same stream epoch with separate real consumers")
        self.stop("C1")
        after = self.video("C2", "A", int(two["frames"]) + 5)
        self.report["sharing"] = {"same_epoch": one["epoch"], "consumer1": one["consumer"],
                                  "consumer2": two["consumer"], "survivor_after_stop": after,
                                  "wire_copy_count": "Not counted by this manual; separate TreeSharingIntegrationTest evidence"}
        self.stop("C2")
        self.confirm(7, "Dois consumidores deA; Stop C1 retira apenas C1 e C2 continua a receber. Contagem de cópias poraresta é prova separada.")

    def isolation(self):
        one = self.play("C1", "B")
        two = self.play("C2", "C")
        if one["epoch"] == two["epoch"]:
            raise RuntimeError("Expected independent origins/epochs")
        self.stop("C2")
        after = self.video("C1", "B", int(one["frames"]) + 5)
        self.report["isolation"] = {"B": one, "C": two, "B_after_C_stop": after}
        self.confirm(8, "B/S1 e C/S2 simultâneos,UUID/épocas/conteúdos corretos; Stop C2 não interrompe B na janela C1")
        self.stop("C1")

    def finish(self):
        if self.args.kind == "human":
            input("Fecha a janela C1 pelo X e depois Enter no terminal; não termines a JVM à força. ")
        else:
            self.nodes["C1"].send("quit")
        self.nodes["C1"].finish(already_requested=True)
        for identity in ["C2", "R", "S2", "S1", "B"]:
            self.nodes[identity].finish()
        rebound = []
        for identity, ports in self.ports.items():
            for kind, port in ports.items():
                socktype = socket.SOCK_STREAM if kind == "control" else socket.SOCK_DGRAM
                with socket.socket(socket.AF_INET, socktype) as sock:
                    if kind == "control":
                        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                    sock.bind(("127.0.0.1", port))
                    if kind == "control":
                        sock.listen(1)
                rebound.append({"node": identity, "kind": kind, "port": port})
        self.report["ports_rebound_after_exit"] = rebound
        self.report["normal_shutdown_complete"] = True
        self.confirm(9, "X/quit: seis JVMs exit0,SHUTDOWN+readers terminados e portas TCP/UDP reutilizáveis; sem recursos pendentes declarados só por timeout")

    def cleanup(self):
        errors = []
        for node in reversed(list(self.nodes.values())):
            process = getattr(node, "process", None)
            if process is None:
                continue
            try:
                if process.poll() is None:
                    node.send("quit")
                    process.wait(timeout=8)
                if hasattr(node, "reader"):
                    node.reader.join(1)
            except BaseException as error:
                errors.append({"node": node.identity, "error": repr(error)})
                if process.poll() is None:
                    process.kill()
                    process.wait(timeout=4)
                if hasattr(node, "reader"):
                    node.reader.join(1)
            finally:
                for stream in (process.stdin, process.stdout):
                    if stream is not None and not stream.closed:
                        stream.close()
        self.report["cleanup_secondary"] = errors
        self.report["live_owned_processes"] = [node.identity for node in self.nodes.values()
                                               if getattr(node, "process", None) is not None and node.process.poll() is None]
        self.events.close()
        self.output.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kind", choices=("human", "automated"), required=True)
    parser.add_argument("--operator", required=True)
    parser.add_argument("--jdk-home", type=Path, default=Path(os.environ.get("JAVA_HOME", "/usr/lib/jvm/java-21-openjdk-amd64")))
    parser.add_argument("--media-dir", type=Path)
    parser.add_argument("--port-base", type=int)
    args = parser.parse_args()
    if args.kind == "human" and not sys.stdin.isatty():
        parser.error("human exige terminal interativo; sem respostas por pipe")
    if not args.operator.strip() or (args.port_base is not None and not 1024 <= args.port_base <= 65523):
        parser.error("operador real e base de portas válida são obrigatórios")
    args.jdk_home = args.jdk_home.expanduser().resolve()
    if args.media_dir:
        args.media_dir = args.media_dir.expanduser().resolve()
    run = TOOLS.parent / "test-manual-runs" / (datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid.uuid4().hex[:8])
    run.mkdir(parents=True, exist_ok=False)
    report = {"test_version": "test-03", "kind": args.kind, "operator_self_reported": args.operator, "started_at": now(),
              "control_port": "REAL TCP v2 through bootstrap/OverlayNode/RoutingService",
              "data_port": "REAL UDP OTT1 through StreamForwarder/UdpTransport/ClientRuntime/FrameAssembler",
              "presenter": "Real StreamingClient; GUI C1 only in human mode; C2 always explicitly headless",
              "fixture_media": False, "processes": {}, "media": [], "stages": [], "content_witnesses": [],
              "technical_complete": False, "manual_human_complete": False, "G_GUI_human_evidence_complete": False,
              "Test_approval": "pending", "TASK_020_LOCAL_01": "OPEN", "Waheed_review": "pending",
              "integration": "pending", "R17_initial_cause": "unknown", "wrapper_exit": 1}
    bench = Bench(args, run, report)
    bench.persist()
    code = 1
    try:
        bench.emit("IMP-023 REAL TCP/UDP — " + args.kind + "; automatic mode never qualifies G-GUI or human approval.")
        for step in [bench.preflight, bench.start, bench.four, bench.continuity, bench.gui_controls, bench.recovery,
                     bench.sharing, bench.isolation, bench.finish]:
            step()
        report["technical_complete"] = True
        report["manual_human_complete"] = args.kind == "human" and len(report["stages"]) == bench.fixed["expected_human_stages"] and all(s["human_confirmed"] for s in report["stages"])
        report["G_GUI_human_evidence_complete"] = report["manual_human_complete"] and len(report["content_witnesses"]) == 4 and report.get("normal_shutdown_complete", False)
        code = 0
    except BaseException as error:
        report["primary_failure"] = {"type": type(error).__name__, "detail": str(error)}
        bench.emit("CHECK_FAILED " + repr(error))
    finally:
        try:
            bench.cleanup()
        except BaseException as cleanup:
            report["cleanup_failure"] = repr(cleanup)
            code = 1
        report["finished_at"], report["wrapper_exit"] = now(), code
        bench.persist()
        print("REPORT=" + str(run / "report.json"), flush=True)
        print("WRAPPER_EXIT=" + str(code), flush=True)
    return code


if __name__ == "__main__":
    sys.exit(main())
