#!/usr/bin/env python3
"""Repeat IMP-021 checks against the fixed JAR; human confirmation stays explicit."""

import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import uuid
import zipfile


TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parents[3]
MANIFEST = ROOT / "experiments/construction/027-video/test-01/fixed-artifact.json"
STAGES = (
    (1, "JDK21, fontes e JAR fixados", None),
    (2, "Reordenação e bytes imutáveis", "02-reorder.jsh"),
    (3, "Expiração sem novos datagramas/accept", "03-idle-expiration.jsh"),
    (4, "Ordenação e prazo próprio de READY", "04-ordering.jsh"),
    (5, "Overflow e manutenção antes da expulsão", "05-overflow.jsh"),
    (6, "Contexto antigo inerte e nova época confiada", "06-context.jsh"),
    (7, "512/MAX, recusa, reentrância e fecho", "07-limits-sink-close.jsh"),
)


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def execute_source(jdk, jar, script, log, env, stage):
    command = [str(jdk / "bin/java"), "-Djava.awt.headless=true", "-Xmx256m",
               "--source", "21", "--class-path", str(jar), str(script)]
    try:
        result = subprocess.run(command, cwd=ROOT, env=env, text=True,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=40)
        output = result.stdout
        exit_code = result.returncode
    except subprocess.TimeoutExpired as failure:
        output = failure.stdout or ""
        if isinstance(output, bytes):
            output = output.decode("utf-8", errors="replace")
        output += "\nFA_LAUNCHER_TIMEOUT after=40s\n"
        exit_code = None
    log.write_text(output, encoding="utf-8")
    markers = set(output.splitlines())
    passed = (exit_code == 0 and f"FA_SCRIPT_PASS stage={stage}" in markers
              and any(line.startswith("FA_JAR_ORIGIN_OK path=") for line in markers)
              and "FA_SCRIPT_FAIL" not in output and "FA_LAUNCHER_TIMEOUT" not in output)
    return {"command": command, "exit_code": exit_code, "technical_pass": passed,
            "log": log.name, "sha256": sha256(log)}, output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kind", choices=("human", "automated"), required=True)
    parser.add_argument("--operator", required=True)
    parser.add_argument("--jdk-home", type=Path,
                        default=Path(os.environ.get("JAVA_HOME", "/usr/lib/jvm/java-21-openjdk-amd64")))
    args = parser.parse_args()
    if args.kind == "human" and not sys.stdin.isatty():
        parser.error("human exige terminal interativo; não encaminhar respostas por pipe")
    if not args.operator.strip():
        parser.error("indica o operador real")

    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_id = stamp + "-" + uuid.uuid4().hex[:8]
    run = ROOT / "experiments/construction/027-video/test-manual-runs" / run_id
    run.mkdir(parents=True, exist_ok=False)
    jdk = args.jdk_home.expanduser().resolve()
    manifest = json.loads(MANIFEST.read_text())
    jar = (ROOT / manifest["jar"]["path"]).resolve()
    report = {"run_id": run_id, "kind": args.kind, "operator_self_reported": args.operator,
              "started_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
              "jar": str(jar), "expected_jar_sha256": manifest["jar"]["sha256"],
              "fixed_manifest_sha256": sha256(MANIFEST), "stages": [], "commands": [],
              "technical_complete": False, "manual_human_complete": False,
              "Test_approval": "pending", "Waheed_review": "pending", "integration": "pending",
              "tools_sha256": {p.name: sha256(p) for p in sorted(TOOLS.iterdir()) if p.is_file()},
              "integration_with_App_player_scheduler_claimed": False, "wrapper_exit": None}
    logfile = (run / "manual.log").open("w", encoding="utf-8")

    def persist():
        temporary = run / "report.json.tmp"
        temporary.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        temporary.replace(run / "report.json")

    def emit(message):
        print(message, flush=True)
        logfile.write(message + "\n")
        logfile.flush()

    def confirm(item):
        item["operator_responses"] = []
        while True:
            answer = input("Inspecionaste o resultado e confirmas esta etapa? [sim/nao] ").strip()
            item["operator_responses"].append(answer)
            logfile.write("OPERATOR_RESPONSE=" + answer + "\n")
            logfile.flush()
            persist()
            normalized = answer.casefold()
            if normalized == "sim":
                item["operator_confirmed"] = True
                persist()
                return
            if normalized in ("nao", "não"):
                item["operator_confirmed"] = False
                persist()
                raise RuntimeError("Operador não confirmou a etapa " + str(item["stage"]))
            emit("Resposta inválida; aguarda a pergunta e escreve exatamente sim ou nao.")

    env = os.environ.copy()
    env["JAVA_HOME"] = str(jdk)
    env["PATH"] = str(jdk / "bin") + os.pathsep + env.get("PATH", "")
    exit_code = 1
    persist()
    try:
        emit("IMP-021: biblioteca autónoma, relógio controlado; sem App/player/scheduler/UDP.")
        emit("KIND=" + args.kind + " OPERATOR_SELF_REPORTED=" + args.operator)
        if args.kind == "automated":
            emit("ENSAIO AUTOMÁTICO: não conta como manual humano nem aprovação de Test.")
        for number, title, source in STAGES:
            item = {"stage": number, "title": title, "technical_pass": False,
                    "operator_confirmed": None}
            report["stages"].append(item)
            persist()
            emit(f"STAGE {number}: {title}")
            if number == 1:
                actual = sha256(jar)
                report["actual_jar_sha256"] = actual
                if actual != manifest["jar"]["sha256"]:
                    raise RuntimeError("JAR difere do artefacto fixado")
                mismatches = [path for path, digest in manifest["source_POM_sha256"].items()
                              if not (ROOT / path).is_file() or sha256(ROOT / path) != digest]
                report["source_hash_mismatches"] = mismatches
                if mismatches:
                    raise RuntimeError("Fontes/POM diferem da versão aprovada: " + ", ".join(mismatches))
                tools = json.loads((TOOLS / "tools-manifest.json").read_text())
                bad_tools = [name for name, digest in tools["sha256"].items()
                             if not (TOOLS / name).is_file() or sha256(TOOLS / name) != digest]
                if bad_tools:
                    raise RuntimeError("Ferramentas diferem do roteiro fixado: " + ", ".join(bad_tools))
                version = subprocess.run([str(jdk / "bin/java"), "-version"], env=env, text=True,
                                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                         check=True, timeout=15).stdout
                report["java_version"] = version
                if not re.search(r'version "21(?:\.|\")', version):
                    raise RuntimeError("O roteiro exige JDK21")
                with zipfile.ZipFile(jar) as archive:
                    if "pt/uminho/esr/ott/client/FrameAssembler.class" not in archive.namelist():
                        raise RuntimeError("FrameAssembler ausente do JAR fixado")
                emit(version.rstrip())
                emit("JAR_SHA256=" + actual)
                emit("SOURCE_HASHES_OK count=" + str(len(manifest["source_POM_sha256"])))
                for path, digest in manifest["primary_sources"].items():
                    emit("SOURCE_SHA256=" + digest + " path=" + path)
                item["technical_pass"] = True
            else:
                script = run / f"stage-{number:02}.source"
                helper = (TOOLS / "helpers.jsh").read_text()
                imports, scenario = helper.split("class Scenario implements AutoCloseable", 1)
                scenario = "static class Scenario implements AutoCloseable" + scenario
                body = "\n".join(line for line in (TOOLS / source).read_text().splitlines()
                                 if line.strip() != "/exit")
                script.write_text(imports + "\nclass ManualStep\n{\n" + scenario
                                  + "\npublic static void main(String[] args)\n{\n"
                                  + "String expectedJarUri = " + json.dumps(jar.as_uri())
                                  + ";\n" + body + "\n}\n}\n", encoding="utf-8")
                result, output = execute_source(jdk, jar, script, run / f"stage-{number:02}.log", env, number)
                result["script_sha256"] = sha256(script)
                report["commands"].append(result)
                emit(output.rstrip())
                item["technical_pass"] = result["technical_pass"]
                if not item["technical_pass"]:
                    raise RuntimeError(f"Verificação da etapa {number} falhou; consultar {result['log']}")
            persist()
            if args.kind == "human":
                confirm(item)
        report["technical_complete"] = True
        report["manual_human_complete"] = args.kind == "human" and all(
            item["operator_confirmed"] is True for item in report["stages"])
        exit_code = 0
    except KeyboardInterrupt:
        report["error"] = "Interrompido pelo operador"
        exit_code = 130
        emit("CHECK_INTERRUPTED")
    except EOFError:
        report["error"] = "Fim de entrada antes de confirmar todas as etapas"
        exit_code = 2
        emit("CHECK_INCOMPLETE")
    except Exception as failure:
        report["error"] = type(failure).__name__ + ": " + str(failure)
        emit("CHECK_FAILED " + report["error"])
    finally:
        report["technical_complete"] = (len(report["stages"]) == len(STAGES)
                                         and all(item["technical_pass"] for item in report["stages"]))
        report["manual_human_complete"] = (args.kind == "human" and report["technical_complete"]
                                            and all(item["operator_confirmed"] is True for item in report["stages"]))
        report["wrapper_exit"] = exit_code
        report["finished_at"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
        persist()
        emit("REPORT=" + str(run / "report.json"))
        emit("WRAPPER_EXIT=" + str(exit_code))
        logfile.close()
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
