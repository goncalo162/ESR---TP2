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
        self.route_queries = 0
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
        if command == 'routes':
            self.route_queries += 1
            if self.route_queries == 1:
                line = 'ROUTE stream=S costMicros=10'
                assert predicate(line)
                return line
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
    bench.emit = lambda message: None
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


current = load(ROOT / 'experiments/construction/028-video/test-manual-tools/run-checks.py', 'applied')
false_case = scenario(current, False)
assert not false_case['playing_waits']
assert false_case['outcome']['message'].startswith('REFUSED_TEMPORARY_ELIGIBILITY_EVIDENCE:')
assert false_case['calls'].count('play S') == 1
true_case = scenario(current, True)
assert true_case['outcome']['return'] == 'PLAYING' and true_case['playing_waits'] == [20]
activation = scenario(current, True, True)
assert activation['outcome']['message'].startswith('ACTIVATION_UNAVAILABLE_BY_DEADLINE:')
failure_node = FakeNode(False)
def no_diagnostics(command, predicate, **kwargs):
    failure_node.calls.append(command)
    if command == 'routes' and failure_node.route_queries == 0:
        failure_node.route_queries += 1
        return 'ROUTE stream=S costMicros=10'
    raise TimeoutError('diagnostics deadline')
failure_node.query = no_diagnostics
bench = current.Bench.__new__(current.Bench)
bench.nodes, bench.media = {'C': failure_node}, {'A': {'stream_id': 'S'}}
bench.event = lambda *args, **kwargs: None
bench.emit = lambda message: None
bench.video = lambda *args, **kwargs: (_ for _ in ()).throw(AssertionError('Must not wait'))
try:
    with patch.object(current.time, 'monotonic', lambda: 0):
        bench.play('C', 'A')
    raise AssertionError('Refusal expected')
except RuntimeError as error:
    assert str(error).startswith('REFUSED_UNCLASSIFIED: PLAY stream=S requested=false')

from collections import deque
cadence = load(ROOT / 'experiments/construction/028-video/implement-context-01/query-cadence-test.py', 'cadence_helpers')
for respond in [True, False]:
    clock = cadence.Clock()
    node = current.Node.__new__(current.Node)
    node.identity, node.sequence, node.rows = 'C', 0, deque(maxlen=4096)
    node.process = cadence.Process()
    sent = []
    node.send = lambda command: sent.append((clock.now(), command))
    def notify():
        node.sequence += 1
        line = 'PLAY stream=S requested=false' if respond and clock.nanos >= 10_000_000 else 'EVENT unrelated'
        node.rows.append((node.sequence, line))
    node.condition = cadence.Condition(clock, notify)
    with patch.object(current.time, 'monotonic', clock.now):
        if respond:
            reply = node.request_reply('play S', lambda line: line.startswith('PLAY stream=S requested='), 0.05)
            assert reply.endswith('false') and clock.now() < 0.05
        else:
            try:
                node.request_reply('play S', lambda line: line.startswith('PLAY stream=S requested='), 0.05)
                raise AssertionError('Response timeout expected')
            except TimeoutError:
                assert clock.now() <= 0.050000001
    assert len(sent) == 1, sent
no_route = FakeNode(True)
no_route.query = lambda *args, **kwargs: (_ for _ in ()).throw(TimeoutError('no eligibility'))
bench = current.Bench.__new__(current.Bench)
bench.nodes, bench.media = {'C': no_route}, {'A': {'stream_id': 'S'}}
bench.event, bench.emit = lambda *args, **kwargs: None, lambda message: None
bench.video = lambda *args, **kwargs: (_ for _ in ()).throw(AssertionError('Must not wait'))
try:
    with patch.object(current.time, 'monotonic', lambda: 0):
        bench.play('C', 'A')
    raise AssertionError('Eligibility timeout expected')
except TimeoutError as error:
    assert str(error).startswith('TEMPORARY_ELIGIBILITY_WAIT_EXPIRED_NO_PLAY:')
assert not any(call.startswith('play ') for call in no_route.calls)
(BASE / 'helper-response-result.json').write_text(json.dumps({'applied_source': str(ROOT / 'experiments/construction/028-video/test-manual-tools/run-checks.py'), 'controls_passed': 7, 'cases':[false_case,true_case,activation], 'refusal_preserved_when_diagnostics_timeout':True, 'actual_request_reply_once_under_notifications':True, 'missing_reply_single_deadline_no_resend':True, 'current_original_refusal_cause':'unknown'}, indent=2)+'\n')
print('APPLIED_HELPER_PASS controls=7 requested_false=true accepted=true activation_timeout=true secondary_failure=true single_request=true global_response_deadline=true')
