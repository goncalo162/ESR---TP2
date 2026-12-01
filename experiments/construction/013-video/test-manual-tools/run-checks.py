#!/usr/bin/env python3
"""Run the IMP-022 fixed-JAR graphical manual or an explicitly non-graphical rehearsal."""

import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import uuid


TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parents[3]
FIXED = ROOT / "experiments/construction/013-video/test-01/fixed-artifact.json"


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as source:
        for part in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(part)
    return digest.hexdigest()


def property_value(value):
    return (str(value).replace("\\", "\\\\").replace("\n", "\\n")
            .replace("\r", "\\r").replace("\t", "\\t"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kind", choices=("human", "automated", "headless-probe"), required=True)
    parser.add_argument("--operator", required=True)
    parser.add_argument("--jdk-home", type=Path,
                        default=Path(os.environ.get("JAVA_HOME", "/usr/lib/jvm/java-21-openjdk-amd64")))
    parser.add_argument("--media-dir", type=Path)
    args = parser.parse_args()
    if args.kind == "human" and not sys.stdin.isatty():
        parser.error("human exige terminal interativo; não encaminhar respostas por pipe")
    if not args.operator.strip():
        parser.error("indica o operador real")
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run = ROOT / "experiments/construction/013-video/test-manual-runs" / (stamp + "-" + uuid.uuid4().hex[:8])
    run.mkdir(parents=True, exist_ok=False)
    report = {"kind": args.kind, "operator_self_reported": args.operator,
              "started_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
              "events": [], "technical_complete": False, "manual_human_complete": False,
              "G_GUI_satisfied": False, "Test_approval": "pending", "Fillmore_review": "pending",
              "integration": "pending", "App_UDP_routing_tick_integrated": False,
              "control_port": "CONTROLLED_LOCAL_INTENTION_FIXTURE",
              "frame_port": "LOCAL_COMPLETE_FRAME_FIXTURE",
              "assembler_use": "Public-API fixture builder for opaque complete Frame values only; no UDP ingress/tick integration",
              "wrapper_exit": 1}
    process = None
    output = (run / "manual.log").open("w", encoding="utf-8")

    def persist():
        temporary = run / "report.json.tmp"
        temporary.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        temporary.replace(run / "report.json")

    def emit(message):
        print(message, flush=True)
        output.write(message + "\n")
        output.flush()

    persist()
    try:
        fixed = json.loads(FIXED.read_text())
        report["fixed_manifest_sha256"] = sha256(FIXED)
        jar = (ROOT / fixed["jar"]["path"]).resolve()
        report["jar"] = str(jar)
        report["jar_sha256"] = sha256(jar)
        if report["jar_sha256"] != fixed["jar"]["sha256"]:
            raise RuntimeError("JAR difere do artefacto fixado")
        bad = [name for name, digest in fixed["source_POM_sha256"].items()
               if not (ROOT / name).is_file() or sha256(ROOT / name) != digest]
        report["source_POM_mismatches"] = bad
        if bad:
            raise RuntimeError("Fontes/POM diferem da versão aprovada: " + ", ".join(bad))
        tool_manifest = TOOLS / "tools-manifest.json"
        tools = json.loads(tool_manifest.read_text())
        bad_tools = [name for name, digest in tools["sha256"].items()
                     if not (TOOLS / name).is_file() or sha256(TOOLS / name) != digest]
        if bad_tools:
            raise RuntimeError("Ferramentas diferem do roteiro fixado: " + ", ".join(bad_tools))
        report["tools_sha256"] = {**tools["sha256"], "tools-manifest.json": sha256(tool_manifest)}
        jdk = args.jdk_home.expanduser().resolve()
        version = subprocess.run([str(jdk / "bin/java"), "-version"], text=True,
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=True, timeout=15).stdout
        if not re.search(r'version "21(?:\.|\")', version):
            raise RuntimeError("O roteiro exige JDK21 completo")
        report["java_version"] = version
        emit("IMP-022 — PORTAS CONTROLADAS DE ENSAIO; SEM APP/UDP/ROUTING/TICK INTEGRADO.")
        emit("KIND=" + args.kind + " OPERATOR_SELF_REPORTED=" + args.operator)
        if args.kind != "human":
            emit("ENSAIO AUTOMÁTICO: não conta como manual humano, janela real ou aprovação Test.")
        emit(version.rstrip())
        emit("JAR_SHA256=" + report["jar_sha256"])
        emit("SOURCE_HASHES_OK count=" + str(len(fixed["source_POM_sha256"])))
        props = []
        checked = []
        for item in fixed["approved_media"]:
            path = ((args.media_dir / (item["alias"].lower() + ".Mjpeg")) if args.media_dir
                    else ROOT / item["path"]).expanduser().resolve()
            actual = sha256(path)
            if actual != item["sha256"]:
                raise RuntimeError("Binário completo difere do hash aprovado: " + item["alias"])
            checked.append({**item, "actual_path": str(path), "actual_sha256": actual})
            values = {"path": path, "sha256": actual, "id": item["stream_id"],
                      "server": item["server_id"], "title": item["title"],
                      "fps": item["fps_metadata"]["configuration"]}
            props.extend(item["alias"] + "." + key + "=" + property_value(value)
                         for key, value in values.items())
            emit("MEDIA_HASH_OK alias=" + item["alias"] + " sha256=" + actual)
        report["media"] = checked
        config = run / "media.properties"
        config.write_text("\n".join(props) + "\n", encoding="utf-8")
        source = TOOLS / "GraphicManual.source"
        shutil.copy2(source, run / "GraphicManual.source.input")
        command = [str(jdk / "bin/java"), "-Xmx256m"]
        if args.kind != "human":
            command.append("-Djava.awt.headless=true")
        command.extend(["--source", "21", "--class-path", str(jar), str(source), str(run),
                        jar.as_uri(), str(config), args.kind, args.operator])
        report["command"] = command
        persist()
        process = subprocess.Popen(command, cwd=ROOT, stdin=None, stdout=subprocess.PIPE,
                                   stderr=subprocess.STDOUT, text=True, bufsize=1)
        for line in process.stdout:
            emit(line.rstrip("\n"))
            if line.startswith("EVIDENCE_JSON="):
                report["events"].append(json.loads(line[len("EVIDENCE_JSON="):]))
                persist()
        code = process.wait()
        report["java_exit"] = code
        stages = {e["stage"] for e in report["events"] if e.get("event") == "stage_verified"
                  and e.get("technical_pass") is True}
        confirmations = {e["stage"] for e in report["events"] if e.get("event") == "stage_confirmation"
                         and e.get("human_confirmed") is True}
        complete = [e for e in report["events"] if e.get("event") == "complete"]
        graphical = [e for e in report["events"] if e.get("event") == "start" and e.get("headless") is False]
        witnesses = {e["alias"] for e in report["events"] if e.get("event") == "content_witness"
                     and e.get("description", "").strip()}
        cleanup = [e for e in report["events"] if e.get("event") in ("cleanup", "backend_cleanup")]
        report["stages_verified"] = sorted(stages)
        report["human_stages_confirmed"] = sorted(confirmations)
        report["technical_complete"] = (code == 0 and stages == set(range(1, 8))
                                         and bool(complete) and bool(cleanup)
                                         and all(e.get("pass") is True for e in cleanup))
        report["manual_human_complete"] = (args.kind == "human" and report["technical_complete"]
                                            and confirmations == set(range(1, 8)) and bool(graphical)
                                            and witnesses == {"A", "B", "C", "D"}
                                            and complete[-1].get("manual_human_complete") is True)
        report["G_GUI_satisfied"] = report["manual_human_complete"]
        if not report["technical_complete"] or args.kind == "human" and not report["manual_human_complete"]:
            raise RuntimeError("Roteiro incompleto/falhou; consultar log/eventos preservados")
        report["wrapper_exit"] = 0
    except KeyboardInterrupt:
        report["error"] = "Interrompido pelo operador"
        report["wrapper_exit"] = 130
        emit("CHECK_INTERRUPTED")
    except Exception as failure:
        report["error"] = type(failure).__name__ + ": " + str(failure)
        emit("CHECK_FAILED " + report["error"])
    finally:
        if process is not None and process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=12)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
            report["child_interrupted"] = True
            report["technical_complete"] = False
            report["manual_human_complete"] = False
            report["G_GUI_satisfied"] = False
        report["finished_at"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
        persist()
        emit("REPORT=" + str(run / "report.json"))
        emit("WRAPPER_EXIT=" + str(report["wrapper_exit"]))
        output.close()
    return report["wrapper_exit"]


if __name__ == "__main__":
    sys.exit(main())
