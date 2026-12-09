"""Locations, pinned inputs and reuse of the previous CORE collectors."""
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
STAGED = (HERE / 'analyze-captures.py').is_file()
REPO = HERE.parents[1] if not STAGED else None


def load(name, local, original):
    path = HERE / local if STAGED else REPO / original
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


capture = load('v025_capture', 'analyze-captures.py', 'experiments/scenario-1/tools/analyze-captures.py')
processes = load('v025_process', 'measure-run.py', 'experiments/scenario-1/tools/measure-run.py')
legacy = load('v026_oracles', 'legacy_oracles.py', 'experiments/scenario-2/failures/oracles.py')
CASES = ('C3.1', 'C3.2', 'C3.3', 'C3.4')
CLIENTS = ('C1', 'C2', 'C3', 'C4', 'C5')
RELAYS = ('R2', 'R3')
MIX = dict(zip(CLIENTS, 'AABCD', strict=True))
READY = 20
WARMUP = 10
STABLE = 60
TRANSITION = 30
GLOBAL = 600
CLEANUP = 100
NS = 1_000_000_000


def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def manifest_path():
    root = HERE.parent if STAGED else HERE
    return root / 'config/manifest.json'


def manifest():
    return capture.bounded_json(manifest_path())


def verify_inputs(profile, root, staged=False):
    for target, item in profile['inputs'].items():
        name = target if staged else item['source']
        if capture.sha256(capture.within(root, name)) != item['sha256']:
            raise ValueError(f'SHA-256 divergente: {name}')


def wire_tuple(nodes, src, dst):
    return nodes[src]['host'], nodes[src]['data'], nodes[dst]['host'], nodes[dst]['data']
