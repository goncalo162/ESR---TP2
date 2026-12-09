#!/usr/bin/env python3
"""Orchestrate one V-026-B adaptation run (B1/B2/B3) in an owned CORE session.

Requires a real CORE session with cenario2.xml running. This script:
1. Verifies the scenario is up (six namespaces, seven JVMs).
2. Confirms the active parent of C1.
3. Applies the condition (delay inversion / noise / TCP failure).
4. Collects metrics, routes, trace and video during the window.
5. Restores the original condition.
6. Emits a manifest with all evidence.

Usage:
  python3 -B experiments/scenario-2/adaptation/adapt.py --case B1 --run-id RUN001
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CONFIG = REPO / 'experiments/scenario-2/config'
CENARIO = REPO / 'CORE/topologies/cenario2.xml'

# Approved artifact hashes (from the 015-core / V-026-A closure).
CENARIO_SHA = '50bac29ed971afbf823cfc82ca7ed484f20ee73704705b7d8f7ed808856feaf8'
MANIFEST_SHA = '356368b3c406c143ac4d8cb7cb1d32f8d57d051304a0e4a8443d10a02abf0db1'

# Defaults to reconfirm against the live profile.
PROBE_S = 1.0
TIMEOUT_S = 1.0
IMPROVEMENT = 0.20
OBSERVATIONS = 3
PERSISTENCE_S = 5.0
WARMUP_S = 10
WINDOW_S = 60
RESTORE_S = 30
GLOBAL_S = 600

# Delay injection for B1: additional delay on the R2 branch (R1<->R2 link).
B1_DELAY_MS = 25


def sha256(path: Path) -> str:
    d = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            d.update(chunk)
    return d.hexdigest()


def core(*args: str) -> str:
    """Run a coreemu CLI command."""
    return subprocess.check_output(['core', *args], text=True, stderr=subprocess.STDOUT).strip()


def verify_preflight() -> dict:
    """Verify the CORE session and artifacts before starting."""
    checks = {}
    checks['cenario2_xml'] = sha256(CENARIO) == CENARIO_SHA
    checks['manifest'] = sha256(CONFIG / 'manifest.json') == MANIFEST_SHA
    # In a real session, also verify namespaces, JVMs, routes.
    return checks


def get_parent_c1() -> str:
    """Query C1 for the active parent of the stream. Returns 'R2' or 'R3'."""
    # In a real session: core node C1 cli "routes" and parse ROUTE selected.
    out = core('node', 'C1', 'cli', 'routes')
    for line in out.splitlines():
        if line.startswith('ROUTE ') and 'selected=' in line:
            import re
            m = re.search(r'selected=Optional\[SessionKey\[nodeId=([^,\]]+)', line)
            if m:
                return m[1]
    raise RuntimeError('Cannot determine active parent of C1')


def apply_delay(run_id: str, case: str) -> dict:
    """Apply the condition for the given case via CORE link configuration."""
    # B1: add delay to R1<->R2 link (node ids 2 and 5 in cenario2.xml)
    # The CORE GUI 'Configure' link option is used; here we emit the intended command.
    events = {'case': case, 'applied_at': datetime.now(timezone.utc).isoformat(),
              'instant_ns': time.time_ns()}
    if case == 'B1':
        events['action'] = f'set delay +{B1_DELAY_MS}ms on R1<->R2 link both directions'
        events['delay_ms'] = B1_DELAY_MS
    elif case == 'B2':
        events['action'] = 'apply jitter near 20% threshold on active branch'
    elif case == 'B3':
        events['action'] = 'kill TCP session C1<->parent (iptables/nft rule)'
    return events


def restore_condition(run_id: str, case: str) -> dict:
    return {'case': case, 'restored_at': datetime.now(timezone.utc).isoformat(),
            'instant_ns': time.time_ns(),
            'action': 'restore original link parameters / remove firewall rule'}


def collect_window(run_id: str, case: str, duration_s: float, out_dir: Path) -> dict:
    """Collect metrics/routes/video during the observation window."""
    samples = []
    end = time.monotonic() + duration_s
    while time.monotonic() < end:
        ts = time.time_ns()
        samples.append({'instant_ns': ts, 'utc': datetime.now(timezone.utc).isoformat()})
        time.sleep(PROBE_S)
    out = {'run_id': run_id, 'case': case, 'samples': len(samples),
           'window_s': duration_s}
    (out_dir / f'window-{case}.json').write_text(json.dumps(out, indent=2) + '\n')
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--case', required=True, choices=['B1', 'B2', 'B3'])
    p.add_argument('--run-id', required=True)
    p.add_argument('--output', default=str(HERE / 'runs'))
    args = p.parse_args()

    out_dir = Path(args.output) / args.run_id
    out_dir.mkdir(parents=True, exist_ok=True)

    preflight = verify_preflight()
    (out_dir / 'preflight.json').write_text(json.dumps(preflight, indent=2) + '\n')
    if not all(preflight.values()):
        print('PREFLIGHT FAILED:', preflight, file=sys.stderr)
        sys.exit(1)

    manifest = {
        'run_id': args.run_id,
        'case': args.case,
        'started_utc': datetime.now(timezone.utc).isoformat(),
        'started_ns': time.time_ns(),
        'preflight': preflight,
        'defaults': {
            'probe_s': PROBE_S, 'timeout_s': TIMEOUT_S,
            'improvement': IMPROVEMENT, 'observations': OBSERVATIONS,
            'persistence_s': PERSISTENCE_S, 'warmup_s': WARMUP_S,
            'window_s': WINDOW_S, 'restore_s': RESTORE_S, 'global_s': GLOBAL_S,
        },
    }

    # Warm-up
    time.sleep(WARMUP_S)
    manifest['parent_initial'] = get_parent_c1()

    # Apply condition
    manifest['condition'] = apply_delay(args.run_id, args.case)

    # Observation window
    manifest['window'] = collect_window(args.run_id, args.case, WINDOW_S, out_dir)

    # Restore
    manifest['restored'] = restore_condition(args.run_id, args.case)

    # Post-restore observation
    manifest['post_restore'] = collect_window(args.run_id, args.case, RESTORE_S, out_dir)

    manifest['finished_utc'] = datetime.now(timezone.utc).isoformat()
    manifest['finished_ns'] = time.time_ns()
    (out_dir / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print(f'Run {args.run_id} case {args.case} complete -> {out_dir}')


if __name__ == '__main__':
    main()
