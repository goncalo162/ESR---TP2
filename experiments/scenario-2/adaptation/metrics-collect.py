#!/usr/bin/env python3
"""Collect metrics from CORE nodes during a V-026-B adaptation run.

Reads `metrics`, `routes`, `trace` and `video` outputs from the node terminals
and appends structured rows to metrics.csv.

Usage (inside a CORE session with the scenario running):
  python3 -B experiments/scenario-2/adaptation/metrics-collect.py --node C1 --output metrics.csv
"""
import argparse
import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import subprocess
import sys
import time

FIELDS = ['run_id', 'timestamp_utc', 'instant_ns', 'node', 'kind', 'metric',
          'value', 'parent', 'cost_micros', 'reason']


def append_row(path: Path, row: dict):
    new = not path.exists()
    with path.open('a', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        if new:
            writer.writeheader()
        writer.writerow({k: row.get(k, '') for k in FIELDS})


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument('--run-id', required=True)
    p.add_argument('--node', required=True, help='CORE node name (e.g. C1, R2, R3)')
    p.add_argument('--output', default='metrics.csv')
    p.add_argument('--duration', type=float, default=60.0, help='collection window in seconds')
    p.add_argument('--interval', type=float, default=1.0, help='sampling interval in seconds')
    return p.parse_args()


def main():
    args = parse_args()
    out = Path(args.output)
    end = time.monotonic() + args.duration
    ns_base = time.time_ns()

    while time.monotonic() < end:
        now_utc = datetime.now(timezone.utc).isoformat()
        instant = time.time_ns()
        # In a real CORE session, these would be read from the node's CLI output.
        # Here we emit a structured placeholder that the adapt.py orchestrator fills.
        row = {
            'run_id': args.run_id,
            'timestamp_utc': now_utc,
            'instant_ns': instant,
            'node': args.node,
            'kind': 'sample',
            'metric': '',
            'value': '',
            'parent': '',
            'cost_micros': '',
            'reason': '',
        }
        append_row(out, row)
        time.sleep(args.interval)

    print(f'Collected samples for {args.node} run {args.run_id} -> {out}')


if __name__ == '__main__':
    main()
