"""Offline negative and positive controls for the D22 experiment gate."""
import importlib.util
from pathlib import Path
from unittest import TestCase, main
from unittest.mock import Mock, patch

import d22_events as E

SOURCE = E.Session('R3', 'bf863092-6f7a-4a05-8da8-920382b0f41a', '310276e1-09fe-42da-b65a-b3b9f44ddefe')
LOST = E.Session('R2', '736ebbbe-124d-47ea-8d75-fbc1d724570f', '98f022e7-9e49-4413-bf49-f3b7cdf2e605')
OWNER = '4c47621f-4629-47bc-aacb-9f29609aa9b5'
DIRECT = E.Session('S', 'e7e093f1-d6ff-4f97-bf10-8fea03338abf', '2efe868f-d68d-42b7-a044-4828d0d5f507')
HELLO = '266aedf4-4a2d-49b0-b43b-541cfca03528'
QUERY = 'b78cf825-4e16-440e-8cad-e1bf9fec5291'
ATTEMPT = 'acd4e1b5-9417-4908-9d6c-813e92549490'
SRC = (f'SourceKey[nodeId={SOURCE.node}, instanceId={SOURCE.instance}, connectionId={SOURCE.connection}, '
       f'helloRequestId={HELLO}]')
EVENT = f'EVENT node=C1 instance={OWNER} '
START = 1000
ACCEPTANCE = (EVENT + f'DiscoveryAccepted[source={SRC}, queryId={QUERY}, lostConnectionId={LOST.connection}, '
              f'lossAtNanos=900, queryStartedNanos={START}, learnedNanos=1100, generation=1, availableCandidateIds=[S]]')


def session_record(kind, session):
    return EVENT + (f'Neighbor{kind}[session=Session[nodeId={session.node}, instanceId={session.instance}, '
                    f'connectionId={session.connection}, endpoint=Endpoint[nodeId={session.node}]]'
                    + (', reason=REMOTE_CLOSED]' if kind == 'Down' else ']'))


def repair_record(selected, owner=OWNER, proof_source=SRC):
    return EVENT + (f'RepairStarted[attempt=RepairAttempt[requestId={ATTEMPT}, instanceId={owner}, needEpoch=2, '
                    f'source={proof_source}, targetId=S, generation=1, queryStartedNanos={START}, '
                    f'ttlNanos={E.TTL_NS}, selectedAtNanos={selected}]]')


def parsed(*lines):
    return E.parse(lines, 'C1', OWNER, 10)


def learn(*lines, lost=LOST, survivor=SOURCE):
    timeline = parsed(*lines)
    return E.learning(timeline, lost, survivor, 'S', E.down_index(timeline, lost))


spec = importlib.util.spec_from_file_location('d22_collector', Path(__file__).with_name('collect-d22.py'))
D22 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(D22)


class LearningGate(TestCase):
    def test_requires_fresh_acceptance_on_survivor_after_current_down(self):
        proof = learn(session_record('Down', LOST), ACCEPTANCE)
        self.assertEqual((SOURCE, HELLO, 'S', QUERY, LOST.connection, START, 1),
                         (proof.source, proof.hello, proof.target, proof.query, proof.lost,
                          proof.started_ns, proof.generation))
        self.assertIsNone(learn(ACCEPTANCE, session_record('Down', LOST)))

    def test_empty_wrong_or_stale_claims_have_no_credit(self):
        negative = (ACCEPTANCE.replace('[S]]', '[]]'), ACCEPTANCE.replace('[S]]', '[C2]]'),
                    ACCEPTANCE.replace(SOURCE.connection, LOST.connection),
                    ACCEPTANCE.replace(SOURCE.instance, LOST.instance),
                    ACCEPTANCE.replace(LOST.connection, DIRECT.connection),
                    ACCEPTANCE.replace('lossAtNanos=900', 'lossAtNanos=1000'),
                    ACCEPTANCE.replace('learnedNanos=1100', f'learnedNanos={START + 2 * E.NANOSECOND}'))
        for line in negative:
            with self.subTest(line=line):
                self.assertIsNone(learn(session_record('Down', LOST), line))

    def test_stale_observer_instance_and_duplicate_query(self):
        foreign = ACCEPTANCE.replace(f'instance={OWNER} ', f'instance={DIRECT.instance} ')
        self.assertIsNone(learn(session_record('Down', LOST), foreign))
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            learn(session_record('Down', LOST), ACCEPTANCE, ACCEPTANCE)

    def test_early_up_or_early_repair_disallows_second_cut(self):
        for line in (session_record('Up', DIRECT), repair_record(1200)):
            with self.subTest(line=line), self.assertRaisesRegex(ValueError, 'before the second loss'):
                E.require_no_early_repair(parsed(line), 'S')

    def test_truncated_event_fails_closed(self):
        with self.assertRaisesRegex(ValueError, 'incomplete proof record'):
            parsed(ACCEPTANCE[:-4] + '...')

    def test_collector_never_kills_second_relay_when_barrier_refuses(self):
        run = object.__new__(D22.D22Run)
        run.start_node = Mock()
        run.start_captures = Mock()
        run.admission = Mock()
        run.wait_until = Mock()
        run.baseline = Mock()
        run.confirm = Mock()
        run.finish_intentionally = Mock()
        run.check_routers = Mock()
        run.initial_sessions = Mock(return_value={})
        run.barrier = Mock(side_effect=RuntimeError('Second relay protected'))
        run.verify_identity = Mock()
        run.observe_repair = Mock()
        run.data = {}
        run.instances = {'S': DIRECT.instance, 'C1': OWNER}
        run.processes = {node: Mock(pid=i, start_ticks='100') for i, node in enumerate(D22.PEERS, 1)}
        run.output = Path('/unused')
        run.wire_filters = {'C1': {}}
        run.snapshot = Mock(return_value={'video': {'phase': 'PLAYING', 'graphical': True,
            'authorityValid': True, 'selection': D22.O.STREAM, 'epoch': DIRECT.instance}})
        with patch.object(D22.O, 'capture_summary', return_value={'pre_first': {'frames_by_parent': {'R2': 1}}}):
            with self.assertRaisesRegex(RuntimeError, 'Second relay protected'):
                run.collect()
        self.assertEqual(['BOOT', 'R2'], [call.args[0] for call in run.finish_intentionally.call_args_list])
        run.observe_repair.assert_not_called()

    def test_only_one_endpoint_learning_cannot_open_real_barrier(self):
        run = object.__new__(D22.D22Run)
        run.deadline = 100.0
        run.instances = {'C1': OWNER, 'S': DIRECT.instance}
        run.snapshots = {}
        run.output = Path('/unused')
        run.neighbor_view = Mock(return_value={'R3': SOURCE.connection})
        run.log = Mock(side_effect=lambda node: [session_record('Down', LOST), ACCEPTANCE]
                       if node == 'C1' else [])
        run.wait_until = Mock()
        sessions = {node: {'R2': LOST, 'R3': SOURCE} for node in D22.PEERS}
        with patch.object(D22.time, 'monotonic_ns', side_effect=(1, 2, E.LEARNING_NS)), \
                patch.object(D22.time, 'monotonic', return_value=0), patch.object(D22, 'write_json'):
            with self.assertRaisesRegex(RuntimeError, 'no complete two-sided learning before 12 s'):
                run.barrier({'mono_ns': 0}, 'R2', sessions)
        self.assertEqual({'C1'}, run.snapshots['between'][-1]['accepted'].keys())
        self.assertEqual(100.0, run.deadline)

    def test_ttl_is_checked_before_signal(self):
        run = object.__new__(D22.D22Run)
        process = Mock(pid=23, start_ticks='900')
        process._ticks.return_value = '900'
        run.processes = {'R3': process}
        run.event = Mock(return_value={})
        with patch.object(D22.time, 'monotonic_ns', return_value=E.TTL_NS), patch.object(D22.os, 'kill') as kill:
            with self.assertRaisesRegex(RuntimeError, 'original freshness interval expired'):
                run.finish_intentionally('R3', 137, 'second-relay-stop', E.TTL_NS)
        kill.assert_not_called()


class RepairGate(TestCase):
    def setUp(self):
        self.proof = learn(session_record('Down', LOST), ACCEPTANCE)

    def test_valid_local_attempt_and_passive_incoming_are_distinct(self):
        active = parsed(session_record('Down', SOURCE), repair_record(1200), session_record('Up', DIRECT))
        result = E.repair(active, self.proof, DIRECT, OWNER)
        self.assertEqual([11], result['repair_start_indices'])
        passive = parsed(session_record('Down', SOURCE), session_record('Up', DIRECT))
        self.assertEqual([], E.repair(passive, self.proof, DIRECT, OWNER)['repair_start_indices'])

    def test_expired_or_replaced_candidate_rejected(self):
        for line in (repair_record(START + E.TTL_NS), repair_record(1200, proof_source=SRC.replace(HELLO, QUERY)),
                     repair_record(1200).replace('generation=1', 'generation=2')):
            with self.subTest(line=line), self.assertRaisesRegex(ValueError, 'corroborated proof'):
                E.repair(parsed(session_record('Down', SOURCE), line, session_record('Up', DIRECT)),
                         self.proof, DIRECT, OWNER)

    def test_missing_last_down_duplicate_connection_and_direct_down_rejected(self):
        up, down = session_record('Up', DIRECT), session_record('Down', SOURCE)
        for lines in ((up,), (down, up, up), (down, up, session_record('Down', DIRECT))):
            with self.subTest(lines=lines), self.assertRaises(ValueError):
                E.repair(parsed(*lines), self.proof, DIRECT, OWNER)

    def test_reports_distinct_monotonic_intervals(self):
        self.assertEqual({'lower': 0.0007, 'upper': 0.0008}, E.elapsed_interval(100, {
            'from_mono_ns': 800, 'to_mono_ns': 900}))
        with self.assertRaises(ValueError):
            E.elapsed_interval(100, {'from_mono_ns': 900, 'to_mono_ns': 800})

    def test_socket_rows_filter_current_pid_and_accept_mapped_ipv4(self):
        rows = ('0 0 [::ffff:10.0.4.20]:41000 [::ffff:10.0.0.20]:5100 users:(("java",pid=17,fd=8))\n'
                '0 0 10.0.4.20:41001 10.0.0.20:5100 users:(("java",pid=170,fd=8))')
        self.assertEqual([(('10.0.4.20', 41000), ('10.0.0.20', 5100))], D22.sockets(rows, 17))


if __name__ == '__main__':
    main(verbosity=2)
