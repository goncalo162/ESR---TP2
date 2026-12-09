#!/usr/bin/env python3
"""Agrega métricas dos três cenários CORE num CSV consolidado.

Lê CSV de experiments/scenario-1, scenario-2 e scenario-3, normaliza
unidades e produz experiments/metrics/consolidated.csv.
"""
import csv
import os
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
METRICS_OUT = BASE / "metrics" / "consolidated.csv"

# Esquema do CSV consolidado (cabeçalho estável segundo 09-TESTING-STRATEGY.md)
HEADER = [
    "run_id", "scenario", "condition", "node_id", "stream_id",
    "metric_name", "metric_value", "unit", "source_file"
]


def read_csv(path: Path):
    """Lê um CSV e devolve lista de dicionários."""
    if not path.exists():
        return []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return list(reader)


def collect_scenario1():
    """Cenário 1: metrics.csv + runs/*/events.csv, key-counts.csv, normalized.csv."""
    rows = []
    s1 = BASE / "scenario-1"

    # metrics.csv principal
    for r in read_csv(s1 / "metrics.csv"):
        rows.append({
            "run_id": r.get("run_id", "scenario1"),
            "scenario": "1",
            "condition": r.get("condition", "baseline"),
            "node_id": r.get("node_id", ""),
            "stream_id": r.get("stream_id", ""),
            "metric_name": r.get("metric_name", ""),
            "metric_value": r.get("metric_value", ""),
            "unit": r.get("unit", ""),
            "source_file": "scenario-1/metrics.csv",
        })

    # runs individually
    runs_dir = s1 / "runs"
    if runs_dir.exists():
        for run_dir in sorted(runs_dir.iterdir()):
            if not run_dir.is_dir():
                continue
            run_id = run_dir.name
            for fname in ["events.csv", "key-counts.csv", "normalized.csv"]:
                for r in read_csv(run_dir / fname):
                    rows.append({
                        "run_id": run_id,
                        "scenario": "1",
                        "condition": r.get("condition", "baseline"),
                        "node_id": r.get("node_id", ""),
                        "stream_id": r.get("stream_id", ""),
                        "metric_name": r.get("metric_name", fname.replace(".csv", "")),
                        "metric_value": r.get("metric_value", r.get("count", "")),
                        "unit": r.get("unit", ""),
                        "source_file": f"scenario-1/runs/{run_id}/{fname}",
                    })
    return rows


def collect_scenario2():
    """Cenário 2: adaptation + failures."""
    rows = []
    s2 = BASE / "scenario-2"

    # adaptation metrics
    adapt_dir = s2 / "adaptation"
    if adapt_dir.exists():
        for csv_file in adapt_dir.glob("*.csv"):
            for r in read_csv(csv_file):
                rows.append({
                    "run_id": r.get("run_id", csv_file.stem),
                    "scenario": "2",
                    "condition": r.get("condition", "adaptation"),
                    "node_id": r.get("node_id", ""),
                    "stream_id": r.get("stream_id", ""),
                    "metric_name": r.get("metric_name", ""),
                    "metric_value": r.get("metric_value", ""),
                    "unit": r.get("unit", ""),
                    "source_file": f"scenario-2/adaptation/{csv_file.name}",
                })

    # failures runs
    runs_dir = s2 / "failures" / "runs"
    if runs_dir.exists():
        for run_dir in sorted(runs_dir.iterdir()):
            if not run_dir.is_dir():
                continue
            for csv_file in run_dir.glob("*.csv"):
                for r in read_csv(csv_file):
                    rows.append({
                        "run_id": run_dir.name,
                        "scenario": "2",
                        "condition": r.get("condition", "failure"),
                        "node_id": r.get("node_id", ""),
                        "stream_id": r.get("stream_id", ""),
                        "metric_name": r.get("metric_name", csv_file.stem),
                        "metric_value": r.get("metric_value", r.get("count", "")),
                        "unit": r.get("unit", ""),
                        "source_file": f"scenario-2/failures/runs/{run_dir.name}/{csv_file.name}",
                    })
    return rows


def collect_scenario3():
    """Cenário 3: test-correlation-01, test-receipts-01."""
    rows = []
    s3 = BASE / "scenario-3"

    for sub in ["test-correlation-01", "test-receipts-01"]:
        sub_dir = s3 / sub
        if not sub_dir.exists():
            continue
        for csv_file in sub_dir.rglob("*.csv"):
            for r in read_csv(csv_file):
                rows.append({
                    "run_id": r.get("run_id", sub),
                    "scenario": "3",
                    "condition": r.get("condition", sub),
                    "node_id": r.get("node_id", ""),
                    "stream_id": r.get("stream_id", ""),
                    "metric_name": r.get("metric_name", csv_file.stem),
                    "metric_value": r.get("metric_value", r.get("count", "")),
                    "unit": r.get("unit", ""),
                    "source_file": f"scenario-3/{sub}/{csv_file.name}",
                })
    return rows


def main():
    all_rows = []
    all_rows.extend(collect_scenario1())
    all_rows.extend(collect_scenario2())
    all_rows.extend(collect_scenario3())

    METRICS_OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(METRICS_OUT, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=HEADER)
        writer.writeheader()
        writer.writerows(all_rows)

    print(f"Consolidated {len(all_rows)} rows -> {METRICS_OUT}")
    # Resumo por cenário
    by_scenario = {}
    for r in all_rows:
        by_scenario.setdefault(r["scenario"], 0)
        by_scenario[r["scenario"]] += 1
    for s in sorted(by_scenario):
        print(f"  Cenário {s}: {by_scenario[s]} linhas")


if __name__ == "__main__":
    main()
