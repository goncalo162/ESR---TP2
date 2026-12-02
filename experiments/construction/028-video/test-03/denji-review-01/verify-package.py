#!/usr/bin/env python3
"""Read-only package verification; applies deltas only in a temporary directory."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

PACKAGE = Path(__file__).resolve().parent
ROOT = PACKAGE.parents[4]


def sha(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as source:
        for part in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(part)
    return digest.hexdigest()


def require(condition, detail):
    if not condition:
        raise SystemExit("PACKAGE_CHECK_FAILED " + detail)


def main():
    manifest = json.loads((PACKAGE / "manifest.json").read_text())
    for row in (PACKAGE / "SHA256SUMS").read_text().splitlines():
        expected, name = row.split("  ", 1)
        path = (PACKAGE / name).resolve()
        require(PACKAGE in path.parents, "Unexpected package path")
        require(sha(path) == expected, "Package hash mismatch: " + name)
    for path, digest in manifest["source_POM_sha256"].items():
        require(sha(ROOT / path) == digest, "Current approved source changed: " + path)
    jar = manifest["JAR"]
    require(sha(ROOT / jar["path"]) == jar["sha256"], "Fixed JAR mismatch")
    for path, digest in manifest["referenced_evidence_sha256"].items():
        require(sha(ROOT / path) == digest, "Referenced evidence changed: " + path)
    with tempfile.TemporaryDirectory(prefix="denji-review-check-") as temp:
        work = Path(temp)
        shutil.copytree(PACKAGE / "sources/base", work, dirs_exist_ok=True)
        result = subprocess.run(["git", "apply", str(PACKAGE / "deltas/all-java-POM-since-9cabc12.patch")],
                                cwd=work, capture_output=True, text=True)
        require(result.returncode == 0, "Delta application failed: " + result.stderr)
        for item in manifest["file_inventory_since_base"]:
            path = work / item["path"]
            if item["current_sha256"] is None:
                require(not path.exists(), "Removed source remains: " + item["path"])
            else:
                require(sha(path) == item["current_sha256"], "Delta does not reconstruct approved bytes: " + item["path"])
    print(json.dumps({"package_verified": True, "delta_reconstructs_current_sources": True,
                      "source_POM_hashes": len(manifest["source_POM_sha256"]),
                      "JAR_sha256": jar["sha256"], "Denji_approved": False,
                      "producer_human_manual": "pending personal execution", "global_Test_approved": False}, indent=2))


if __name__ == "__main__":
    main()
