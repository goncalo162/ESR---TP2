"""Evidence-helper oracles distinguish a cut with authority from actual revocation."""
import importlib.util
import json
from collections import deque
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[4]
spec = importlib.util.spec_from_file_location('continuity_helper', ROOT / 'experiments/construction/028-video/test-manual-tools/run-checks.py')
manual = importlib.util.module_from_spec(spec)
spec.loader.exec_module(manual)


class Condition:
    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


results = []
for authority, expected in [('true', 'CONTINUITY_CUT_WITH_VALID_AUTHORITY'),
                            ('false', 'CONTINUITY_AUTHORITY_LOST')]:
    before = dict(selection='S', admitted='S', consumer='token', epoch='E', grantRevision='1',
                  authorityValid='true', phase='PLAYING', frames='10', presented='10')
    node = type('Node', (), {})()
    node.sequence, node.play_requests, node.rows, node.condition = 0, 1, deque(), Condition()
    state = {**before, 'phase': 'UNAVAILABLE', 'authorityValid': authority}
    node.query = lambda *args, **kwargs: 'VIDEO ' + ' '.join(k + '=' + v for k, v in state.items())
    bench = manual.Bench.__new__(manual.Bench)
    bench.nodes, bench.media, bench.report = {'C1': node}, {'A': {'stream_id': 'S'}}, {}
    bench.play = lambda *args: before
    bench.emit = lambda *args: None
    bench.event = lambda *args, **kwargs: None
    bench.persist = lambda: None
    try:
        with patch.object(manual.time, 'monotonic', lambda: 0):
            bench.continuity()
        raise AssertionError('Continuity must not silently pass')
    except RuntimeError as error:
        assert str(error).startswith(expected), str(error)
        results.append({'authorityValid': authority, 'observed': str(error), 'passed': True})
Path(__file__).with_name('continuity-guard-result.json').write_text(json.dumps({'controls_passed': 2, 'cases': results}, indent=2)+'\n')
print('CONTINUITY_GUARDS_PASS controls=2 valid_authority_cut_not_masked=true actual_revocation_distinguished=true')
