"""Diagnostic-only comparison of current helper and proposed Play handshake."""
import importlib.util
import json
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[4]
BASE = Path(__file__).resolve().parent


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class FakeNode:
    def __init__(self, accepted):
        self.accepted = accepted
        self.calls = []
        self.rows = [(1, 'VIDEO phase=UNAVAILABLE admitted=S authorityValid=false')]

    def send(self, command):
        self.calls.append(command)

    def request_reply(self, command, predicate, deadline):
        self.calls.append(command)
        response = 'PLAY stream=S requested=' + str(self.accepted).lower()
        assert predicate(response)
        assert deadline == 20
        return response

    def query(self, command, predicate, **kwargs):
        self.calls.append(command)
        assert kwargs['deadline'] == 20
        line = {'video': 'VIDEO phase=IDLE admitted=NONE',
                'routes': 'ROUTE stream=S costMicros=UNAVAILABLE',
                'catalog': 'CATALOG_STREAM stream=S state=UNAVAILABLE'}[command]
        assert predicate(line)
        return line


def scenario(module, accepted, activation_timeout=False):
    bench = module.Bench.__new__(module.Bench)
    node = FakeNode(accepted)
    bench.nodes, bench.media = {'C': node}, {'A': {'stream_id': 'S'}}
    events, waits = [], []
    bench.event = lambda event, **values: events.append({'event': event, **values})

    def video(*args, **kwargs):
        waits.append(kwargs.get('deadline'))
        if activation_timeout:
            raise TimeoutError('no authority')
        if not accepted:
            raise AssertionError('FALSE_PLAY_MUST_NOT_WAIT_FOR_PLAYING')
        return 'PLAYING'

    bench.video = video
    try:
        with patch.object(module.time, 'monotonic', lambda: 0):
            value = bench.play('C', 'A')
        outcome = {'return': value}
    except BaseException as error:
        outcome = {'exception': type(error).__name__, 'message': str(error)}
    return {'accepted': accepted, 'activation_timeout': activation_timeout, 'outcome': outcome,
            'playing_waits': waits, 'calls': node.calls, 'events': events}


current = load(ROOT / 'experiments/construction/028-video/test-manual-tools/run-checks.py', 'current')
proposed = load(BASE / 'proposal/auxiliary.py', 'proposed')
negative = scenario(current, False)
assert negative['outcome']['message'] == 'FALSE_PLAY_MUST_NOT_WAIT_FOR_PLAYING'
false_case = scenario(proposed, False)
assert not false_case['playing_waits']
assert false_case['outcome']['message'].startswith('REFUSED_TEMPORARY_ELIGIBILITY_EVIDENCE:')
assert false_case['calls'].count('play S') == 1
true_case = scenario(proposed, True)
assert true_case['outcome']['return'] == 'PLAYING' and true_case['playing_waits'] == [20]
activation = scenario(proposed, True, True)
assert activation['outcome']['message'].startswith('ACTIVATION_UNAVAILABLE_BY_DEADLINE:')
assert activation['playing_waits'] == [20]
failure_node = FakeNode(False)
def no_diagnostics(*args, **kwargs):
    raise TimeoutError('diagnostics deadline')
failure_node.query = no_diagnostics
bench = proposed.Bench.__new__(proposed.Bench)
bench.nodes, bench.media = {'C': failure_node}, {'A': {'stream_id': 'S'}}
bench.event = lambda *args, **kwargs: None
bench.video = lambda *args, **kwargs: (_ for _ in ()).throw(AssertionError('Must not wait'))
try:
    with patch.object(proposed.time, 'monotonic', lambda: 0):
        bench.play('C', 'A')
    raise AssertionError('Refusal expected')
except RuntimeError as error:
    assert str(error).startswith('REFUSED_UNCLASSIFIED: PLAY stream=S requested=false')
(BASE / 'helper-response-result.json').write_text(json.dumps({'current_expected_negative': negative,
    'proposal_checks': [false_case, true_case, activation], 'refusal_preserved_when_diagnostics_timeout': True, 'scope': 'Fake-clock/port diagnostic only;no human retry,no source mutation,no root cause asserted from boolean false'}, indent=2)+'\n')
print('CURRENT_HELPER_NEGATIVE_CONFIRMED false_starts_PLAYING_wait=true')
print('PROPOSAL_HELPER_CHECKS_PASS refusal=true accepted=true activation_timeout=true same_global_deadline=true')
