#!/usr/bin/env python3
"""Human producer supplement; approved JAR, controlled contracts, no GUI/network."""
import argparse
import collections
import datetime
import hashlib
import json
import os
from pathlib import Path
import selectors
import shutil
import subprocess
import sys
import time
import uuid

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parents[3]
FIXED = TOOLS.parent / "test-03/fixed-artifact.json"
EXPECTED_JAR = "990156cde93500d9065522200bce777e98659810cb621379d745b6c9a8e6e3d0"
STAGES = [
    "Qualificação real: fonte inexistente recusa preparação e fecha A; duas fontes válidas retêm um primeiro frame cada, sem binding/oferta.",
    "Sem procura: avançar 3 s lógicos; leituras A/B continuam 1/1 e ofertas 0/0.",
    "Cadência/cursor: A oferece seq0/time0 do frame retido e seq1/time100000000 do segundo JPEG; B não avança.",
    "Pausa de 5 s: nenhuma leitura/oferta; retoma no terceiro JPEG, seq2/time200000000, uma oferta; só após100 ms vem seq3.",
    "Loop A: seq/timestamp crescentes; B sem loop termina com duas ofertas e retira só B. Salto ativo de40 períodos produz apenas uma oferta.",
    "Cleanup: produtor/coordenador/workers e owner terminados; handles END/CLOSED, inclusive substitutos; orçamento único de2 s.",
]


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def sha256(path):
    result = hashlib.sha256()
    with Path(path).open("rb") as source:
        for part in iter(lambda: source.read(1024 * 1024), b""):
            result.update(part)
    return result.hexdigest()


def confirm(answer):
    if answer.strip().lower() != "sim":
        raise RuntimeError("Operator did not confirm the current stage")


class Console:
    def __init__(self, process, path):
        self.process = process
        self.log = path.open("xb")
        self.selector = selectors.DefaultSelector()
        self.selector.register(process.stdout, selectors.EVENT_READ)
        self.buffer = b""
        self.rows = collections.deque()
        self.lines = 0

    def wait(self, prefix, deadline, reject_failure=True):
        while True:
            while self.rows:
                line = self.rows.popleft()
                if reject_failure and line.startswith("PRODUCER_FAILURE "):
                    raise RuntimeError(line)
                if line.startswith(prefix):
                    return json.loads(line[len(prefix):])
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise RuntimeError("Helper protocol deadline exhausted: " + prefix)
            ready = self.selector.select(remaining)
            if not ready:
                raise RuntimeError("Helper protocol timeout: " + prefix)
            block = os.read(self.process.stdout.fileno(), 65536)
            if not block:
                raise RuntimeError("Helper ended before protocol record: " + prefix)
            self.log.write(block)
            self.log.flush()
            self.buffer += block
            while b"\n" in self.buffer:
                raw, self.buffer = self.buffer.split(b"\n", 1)
                self.lines += 1
                if self.lines > 256 or len(self.buffer) > 1024 * 1024:
                    raise RuntimeError("Bounded helper console exhausted")
                line = raw.decode("utf-8", errors="replace")
                self.rows.append(line)
                if not line.startswith("PRODUCER_STAGE_PASS "):
                    print(line, flush=True)

    def close(self):
        self.selector.close()
        self.log.close()


def write_report(run, report):
    (run / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")


def execute(args):
    run = TOOLS.parent / "producer-manual-runs" / (
        datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ-") + uuid.uuid4().hex[:8])
    run.mkdir(parents=True, exist_ok=False)
    print("RUN_DIR=" + str(run.relative_to(ROOT)), flush=True)
    report = {
        "started_at": now(), "kind": args.kind, "operator_self_reported": args.operator,
        "scope": "Producer library supplement;fixtures/clock/owner/demand/FramePort controlled;no TCP/UDP/GUI",
        "stages": [], "technical_complete": False, "manual_human_complete": False,
        "global_Test_approved": False, "TASK_020_LOCAL_01": "OPEN", "Denji_review": "pending",
        "Waheed_review": "pending", "integration": "pending", "wrapper_exit": 1,
        "original_refusal_exact_cause": "UNKNOWN", "historical_R17_exact_cause": "UNKNOWN",
        "no_project_build_or_GUI_repeat": True, "cleanup_secondary": [],
    }
    process = console = None
    protocol_exit = None
    audit_cursor = 0
    try:
        if args.kind == "human" and not sys.stdin.isatty():
            raise RuntimeError("Human mode requires a personal interactive TTY;no piped confirmations")
        fixed = json.loads(FIXED.read_text())
        jar = ROOT / fixed["jar"]["path"]
        if fixed["jar"]["sha256"] != EXPECTED_JAR or sha256(jar) != EXPECTED_JAR:
            raise RuntimeError("Fixed approved JAR hash mismatch")
        for path, digest in fixed["source_POM_sha256"].items():
            if sha256(ROOT / path) != digest:
                raise RuntimeError("Approved source/POM hash changed: " + path)
        tools_manifest = json.loads((TOOLS / "tools-manifest.json").read_text())
        for name, digest in tools_manifest["sha256"].items():
            if sha256(TOOLS / name) != digest:
                raise RuntimeError("Helper hash changed: " + name)
        if tools_manifest["fixed_manifest_sha256"] != sha256(FIXED):
            raise RuntimeError("Fixed input manifest changed")
        inputs = run / ".input"
        inputs.mkdir()
        for name in ["run-checks.py", "ProducerManual.java", "tools-manifest.json"]:
            shutil.copy2(TOOLS / name, inputs / name)
        shutil.copy2(FIXED, inputs / "fixed-artifact.json")
        java_home = Path(os.environ.get("JAVA_HOME", "/usr/lib/jvm/java-21-openjdk-amd64"))
        version = subprocess.run([str(java_home / "bin/java"), "-version"], capture_output=True, text=True, timeout=5)
        javac_version = subprocess.run([str(java_home / "bin/javac"), "-version"], capture_output=True, text=True, timeout=5)
        version_text = version.stdout + version.stderr
        if version.returncode or 'version "21.' not in version_text or javac_version.returncode or "javac 21." not in javac_version.stdout:
            raise RuntimeError("Java and javac21 are required")
        print(version_text.strip(), flush=True)
        print("JAR_SHA256=" + EXPECTED_JAR, flush=True)
        print("Controlled producer contracts;fixture JPEGs;no GUI,no network sockets,ADMITTED is local only.", flush=True)
        report.update(jar={"path": str(jar.relative_to(ROOT)), "sha256": EXPECTED_JAR},
                      fixed_manifest_sha256=sha256(FIXED), source_POM_hashes_verified=79,
                      tools_sha256={name: sha256(inputs / name) for name in tools_manifest["sha256"]},
                      java_version=version_text, javac_version=javac_version.stdout,
                      controls=tools_manifest["controls"])
        classes = run / "classes"
        classes.mkdir()
        command = [str(java_home / "bin/javac"), "--release", "21", "-cp", str(jar),
                   "-d", str(classes), str(inputs / "ProducerManual.java")]
        compiled = subprocess.run(command, cwd=ROOT, capture_output=True, timeout=15)
        (run / "compile.log").write_bytes(compiled.stdout + compiled.stderr)
        report["compile_helper_only"] = {"command": command, "exit": compiled.returncode}
        if compiled.returncode:
            raise RuntimeError("Helper compilation failed;see compile.log;approved JAR was not rebuilt")
        launch = [str(java_home / "bin/java"), "-Xmx128m", "-Djava.awt.headless=true",
                  "-cp", str(classes) + os.pathsep + str(jar), "ProducerManual", str(run), str(jar)]
        process = subprocess.Popen(launch, cwd=ROOT, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                   stderr=subprocess.STDOUT, bufsize=0)
        report["process"] = {"pid": process.pid, "command": launch}
        console = Console(process, run / "producer-console.log")
        report["loaded_library"] = console.wait("PRODUCER_READY ", time.monotonic() + 10)
        if Path(report["loaded_library"]["classOrigin"]).resolve() != jar.resolve():
            raise RuntimeError("Unexpected library class origin")
        for stage, description in enumerate(STAGES, 1):
            print("\nSTAGE " + str(stage) + ": " + description, flush=True)
            process.stdin.write(("STAGE " + str(stage) + "\n").encode())
            process.stdin.flush()
            result = console.wait("PRODUCER_STAGE_PASS ", time.monotonic() + 15)
            if result["stage"] != stage:
                raise RuntimeError("Wrong helper stage response")
            audit_path = run / "producer-events.jsonl"
            audit = [json.loads(row) for row in audit_path.read_text().splitlines()]
            for row in audit[audit_cursor:]:
                if row["event"] in ["fixture", "source_read", "frame_offer", "expected_qualification_negative", "availability", "source_close", "pause_observed", "late_clock_one_attempt"]:
                    print(json.dumps(row, ensure_ascii=False), flush=True)
            audit_cursor = len(audit)
            print("OBSERVED " + json.dumps(result["observed"], ensure_ascii=False), flush=True)
            entry = {"stage": stage, "description": description, "technical_pass": True,
                     "human_confirmed": False, "observed": result["observed"], "at": now()}
            report["stages"].append(entry)
            write_report(run, report)
            if args.kind == "human":
                answer = input("Inspecionaste e confirmas esta etapa do produtor? [sim/nao] ")
                entry["answer_verbatim"] = answer
                confirm(answer)
                entry["human_confirmed"] = True
                entry["confirmed_at"] = now()
                write_report(run, report)
        report["technical_complete"] = True
    except (Exception, KeyboardInterrupt) as failure:
        report["primary_failure"] = repr(failure)
        print("CHECK_FAILED " + repr(failure), flush=True)
    finally:
        if process is not None:
            deadline = time.monotonic() + 8
            try:
                if process.poll() is None:
                    process.stdin.write(b"QUIT\n")
                    process.stdin.flush()
                protocol_exit = console.wait("PRODUCER_EXIT ", deadline, reject_failure=False) if console else None
                process.wait(timeout=max(0.001, deadline - time.monotonic()))
            except Exception as secondary:
                report["cleanup_secondary"].append(repr(secondary))
                if process.poll() is None:
                    process.kill()
                    report["forced_kill"] = True
                    process.wait(timeout=3)
            finally:
                process.stdin.close()
                process.stdout.close()
                if console:
                    console.close()
            report["process"]["termination"] = {"exit": process.returncode, "alive": process.poll() is None,
                                                     "protocol_exit": protocol_exit}
        cleanup_path = run / "cleanup.json"
        if cleanup_path.is_file():
            report["producer_cleanup"] = json.loads(cleanup_path.read_text())
        success = (report["technical_complete"] and "primary_failure" not in report
                   and not report["cleanup_secondary"] and not report.get("forced_kill")
                   and process is not None and process.returncode == 0
                   and protocol_exit is not None and protocol_exit["exit"] == 0
                   and protocol_exit["stagesExecuted"] == 6)
        report["technical_complete"] = bool(success)
        report["manual_human_complete"] = bool(success and args.kind == "human"
                                                 and all(s["human_confirmed"] for s in report["stages"]))
        report["wrapper_exit"] = 0 if success else 1
        report["finished_at"] = now()
        write_report(run, report)
        paths = sorted(p for p in run.rglob("*") if p.is_file() and p.name != "SHA256SUMS")
        (run / "SHA256SUMS").write_text("".join(sha256(p) + "  " + str(p.relative_to(run)) + "\n" for p in paths))
        print("REPORT=" + str(run.relative_to(ROOT) / "report.json"), flush=True)
        print("WRAPPER_EXIT=" + str(report["wrapper_exit"]), flush=True)
    return report["wrapper_exit"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kind", choices=["human", "automated"], default="human")
    parser.add_argument("--operator", required=True)
    sys.exit(execute(parser.parse_args()))
