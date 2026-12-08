"""Small independent controls for the planned outcomes without a live CORE session."""
from copy import deepcopy
from pathlib import Path
import ipaddress
import json
import struct
import tempfile
from types import SimpleNamespace
import unittest
from uuid import UUID

from faults import ESTABLISHED, Fault, owned_sockets
import a5_profile as A5
import oracles as O

EPOCH = '2a0682f5-876b-47ff-9969-2cb1da736358'
OLD = 'bc592522-a80d-48e9-997e-7b77a80050ac'
ALT = '92ad5710-375a-40cf-83e7-52d561ebb5e9'


def snapshot(time, presented, parent, client='C1'):
    return {'at_ns': time * 10**9, 'neighbors': {'R2': OLD, 'R3': ALT},
            'video': {'phase': 'PLAYING', 'graphical': True, 'authorityValid': True,
                      'selection': O.STREAM, 'epoch': EPOCH, 'consumer': client,
                      'frames': presented, 'presented': presented},
            'route': {'origin': 'S', 'parent': parent}, 'metric_fresh': True}


def wire(parent=None, first=None, last=None):
    return {'frames_by_parent': {parent: 1} if parent else {}, 'datagrams': int(parent is not None),
            'first_complete_ns': first, 'last_complete_ns': last,
            'first_complete_by_parent_ns': {parent: first} if parent and first is not None else {}}


def rig(case):
    baseline = [{'C1': snapshot(1, 50, 'R2'), 'C2': snapshot(1, 50, 'R3')},
                {'C1': snapshot(2, 60, 'R2'), 'C2': snapshot(2, 60, 'R3')}]
    fault = [{'C1': snapshot(5, 65, 'R3'), 'C2': snapshot(5, 80, 'R3')},
             {'C1': snapshot(8, 95, 'R3'), 'C2': snapshot(8, 100, 'R3')}]
    restoration = deepcopy(fault)
    restoration[-1]['C1']['neighbors']['R2'] = 'new'
    d = {'event': {'wall_ns': 3 * 10**9, 'applied_ns': 3 * 10**9, 'stop_confirmed': True},
         'parent_before': 'R2', 'old_session_down': True, 'fault_drops': 200, 'wire': {'C1': {
             'baseline': wire('R2', 10**9, 2 * 10**9), 'fault': wire('R3', 5 * 10**9, 8 * 10**9)}}}
    if case == 'A3':
        for row in fault:
            row['C1']['video'].update(phase='UNAVAILABLE', authorityValid=False, presented=60)
            row['C1']['neighbors'] = {}
        d['wire']['C1']['fault'] = wire()
    if case == 'A4':
        for row in fault:
            row['C1']['route']['parent'] = 'R2'
            row['C1']['video'].update(presented=60)
        d['wire']['C1']['fault'] = wire()
        d['old_session_down'] = False
    if case == 'A5':
        baseline[-1]['ip_path'] = [{'dev': 'eth1', 'gateway': '10.0.2.1'}]
        for row in fault:
            row['ip_path'] = [{'dev': 'eth2', 'gateway': '10.0.3.2'}]
            row['ip_path_at_ns'] = row['C1']['at_ns'] - 1
            row['C1']['route']['parent'] = 'R2'
        d['old_session_down'] = False
        d['wire']['C1']['fault'] = wire('R2', 5 * 10**9, 8 * 10**9)
        restoration = deepcopy(fault)
    return baseline, fault, restoration, d


class Outcomes(unittest.TestCase):
    def test_six_independent_cases(self):
        for case in O.WINDOW_NS:
            with self.subTest(case=case):
                result = O.verdict(case, *rig(case))
                self.assertEqual('PASS', result['status'], result['errors'])

    def test_new_play_or_epoch_cannot_count_as_tcp_recovery(self):
        for field in ('consumer', 'epoch'):
            with self.subTest(field=field):
                base, fault, restore, d = rig('A2')
                for row in fault:
                    row['C1']['video'][field] = 'replacement'
                self.assertEqual('FAIL', O.verdict('A2', base, fault, restore, d)['status'])

    def test_selection_snapshot_can_expire_without_hiding_confirmed_delivery(self):
        base, fault, restore, d = rig('A2')
        for sample in fault:
            sample['C1']['route'] = {'origin': 'S', 'parent': None, 'state': 'UNAVAILABLE'}
        self.assertEqual('PASS', O.verdict('A2', base, fault, restore, d)['status'])

    def test_partial_stop_can_follow_frames_from_both_active_sessions(self):
        base, fault, restore, d = rig('A6')
        d['parent_before'] = None
        d['wire']['C1']['baseline']['frames_by_parent']['R3'] = 1
        self.assertEqual('PASS', O.verdict('A6', base, fault, restore, d)['status'])
        d['wire']['C1']['baseline']['frames_by_parent']['unknown'] = 1
        self.assertEqual('FAIL', O.verdict('A6', base, fault, restore, d)['status'])

    def test_control_failure_or_unobserved_drop_fails_udp_only(self):
        for bad in ('metric', 'session', 'drop-counter', 'ingress'):
            with self.subTest(bad=bad):
                base, fault, restore, d = rig('A4')
                if bad == 'metric':
                    fault[1]['C1']['metric_fresh'] = False
                elif bad == 'session':
                    fault[1]['C1']['neighbors']['R2'] = 'unrelated'
                elif bad == 'drop-counter':
                    d['fault_drops'] = 0
                else:
                    d['wire']['C1']['fault'] = wire('R2')
                self.assertEqual('FAIL', O.verdict('A4', base, fault, restore, d)['status'])

    def test_partition_cannot_pass_with_an_active_peer(self):
        base, fault, restore, d = rig('A3')
        fault[-1]['C1']['neighbors']['R1'] = ALT
        self.assertEqual('FAIL', O.verdict('A3', base, fault, restore, d)['status'])

    def test_ip_change_distinguished_from_app_recovery(self):
        self.assertEqual('IP_RECONVERGENCE_SAME_SESSION', O.verdict('A5', *rig('A5'))['classification'])
        base, fault, restore, d = rig('A5')
        d['old_session_down'] = True
        for row in fault:
            row['C1']['neighbors']['R2'] = ALT
        self.assertEqual('IP_CHANGE_AND_RECONFIRMED_OVERLAY',
                         O.verdict('A5', base, fault, restore, d)['classification'])

    def test_no_ip_evidence_or_no_playback_cannot_count_as_recovery(self):
        base, fault, restore, d = rig('A5')
        for row in fault:
            row['ip_path'] = None
        self.assertEqual('FAIL', O.verdict('A5', base, fault, restore, d)['status'])
        base, fault, restore, d = rig('A6')
        for row in fault:
            row['C2']['video']['presented'] = base[-1]['C2']['video']['presented']
        self.assertEqual('FAIL', O.verdict('A6', base, fault, restore, d)['status'])

    def test_ten_second_goal_has_values_for_measured_interval(self):
        self.assertEqual('MET', O.verdict('A1', *rig('A1'))['tcp_10s_goal'])
        base, fault, restore, d = rig('A1')
        fault[0]['C1']['video']['authorityValid'] = False
        fault[0]['C1']['at_ns'] = 12 * 10**9
        fault[1]['C1']['at_ns'] = 14 * 10**9
        self.assertEqual('INCONCLUSIVE_AT_SAMPLING_PRECISION',
                         O.verdict('A1', base, fault, restore, d)['tcp_10s_goal'])

    def test_route_projects_session_key_and_only_eligible_candidates(self):
        header = f'ROUTE stream={O.STREAM} origin=S epoch=Optional[{EPOCH}] selected=Optional[SessionKey[nodeId=R2, instanceId={EPOCH}, connectionId={OLD}]] state=INACTIVE revision=34 snapshotOnly=true costMicros=20'
        candidate = f'ROUTE_CANDIDATE stream={O.STREAM} session=SessionKey[nodeId=R2] path=[S, R1, R2, C1] costMicros=20 remainingNanos=1 expired=false'
        bad = candidate.replace('R2', 'R3').replace('expired=false', 'expired=true')
        parsed = O.selected([header, candidate, bad, 'ROUTES_END'])
        self.assertEqual('R2', parsed['parent'])
        self.assertEqual({'R2': ['S', 'R1', 'R2', 'C1']}, parsed['paths'])

    def test_session_requires_active_and_valid_identity(self):
        line = f'NEIGHBOR node=R2 state=ACTIVE session=Optional[Session[nodeId=R2, connectionId={OLD}]]'
        self.assertEqual({'R2': OLD}, O.sessions([line, line.replace('ACTIVE', 'DOWN')]))
        with self.assertRaises(ValueError):
            O.sessions([line, line])

    def test_video_boolean_validation(self):
        v = (f'VIDEO phase=PLAYING authorityValid=true selection={O.STREAM} epoch={EPOCH} consumer=x '
             'grantRevision=0 frames=230 presented=222 graphical=true')
        self.assertEqual(222, O.video(v)['presented'])
        with self.assertRaises(ValueError):
            O.video(v.replace('graphical=true', 'graphical=unknown'))


UDP = ('10.0.4.1', 5201, '10.0.4.20', 5401)


def ipv4_udp(seq, index, length, epoch=EPOCH, port=5401, endpoint=UDP, media_time=None):
    count = (length + 1135) // 1136
    frame = (b'OTT1\x01\x00\x00\x40' + UUID(O.STREAM).bytes + UUID(epoch).bytes
             + struct.pack('!qqIHH', seq, seq if media_time is None else media_time, length, index, count)
             + bytes([index]) * min(length - index * 1136, 1136))
    udp = struct.pack('!HHHH', endpoint[1], port, len(frame) + 8, 0) + frame
    return (struct.pack('!BBHHHBBH', 0x45, 0, len(udp) + 20, 1, 0, 64, 17, 0)
            + ipaddress.IPv4Address(endpoint[0]).packed + ipaddress.IPv4Address(endpoint[2]).packed + udp)


class Capture(unittest.TestCase):
    def analyze(self, packets):
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory) / 'capture.pcap'
            with p.open('wb') as stream:
                stream.write(struct.pack('<IHHIIII', 0xa1b2c3d4, 2, 4, 0, 0, 65535, 101))
                for sec, packet in enumerate(packets, 1):
                    stream.write(struct.pack('<IIII', sec, 0, len(packet), len(packet)) + packet)
            return O.capture_summary(p, {UDP: 'R2'}, EPOCH, {'fixed': (0, 9 * 10**9)})['fixed']

    def test_full_frame_duplicate_and_incomplete_are_distinct(self):
        records = [ipv4_udp(1, 0, 1137), ipv4_udp(1, 0, 1137), ipv4_udp(1, 1, 1137), ipv4_udp(2, 1, 1137)]
        result = self.analyze(records)
        self.assertEqual(4, result['datagrams'])
        self.assertEqual({'R2': 1}, result['frames_by_parent'])
        self.assertEqual(1, result['duplicates'])
        self.assertEqual(1, result['incomplete'])
        self.assertEqual(3 * 10**9, result['last_complete_ns'])

    def test_rejects_mismatched_tuple_and_epoch(self):
        for packet in (ipv4_udp(1, 0, 1, port=5402), ipv4_udp(1, 0, 1, epoch=OLD)):
            with self.subTest(packet=packet), self.assertRaises(ValueError):
                self.analyze([packet])


def write_pcap(path, records):
    with path.open('wb') as stream:
        stream.write(struct.pack('<IHHIIII', 0xa1b23c4d, 2, 4, 0, 0, 65535, 101))
        for at, packet in sorted(records, key=lambda row: row[0]):
            sec, ns = divmod(at, 10**9)
            stream.write(struct.pack('<IIII', sec, ns, len(packet), len(packet)) + packet)


def ipv4_tcp(endpoints, seq, ack, flags, data=b''):
    src, sport, dst, dport = endpoints
    segment = struct.pack('!HHIIBBHHH', sport, dport, seq, ack, 0x50, flags, 8192, 0, 0) + data
    return (struct.pack('!BBHHHBBH', 0x45, 0, len(segment) + 20, 1, 0, 64, 6, 0)
            + ipaddress.IPv4Address(src).packed + ipaddress.IPv4Address(dst).packed + segment)


class A5ProfileControls(unittest.TestCase):
    original = ('10.0.2.2', 40100, '10.0.4.1', 5200)
    replacement = ('10.0.3.1', 40200, '10.0.4.1', 5200)
    media = ('10.0.0.1', 5301, '10.0.4.1', 5201)

    @staticmethod
    def tcp_view(endpoint, sessions, at):
        return {'started_ns': at, 'observed_ns': at + 100,
                'sessions': dict(zip(A5.UPSTREAM, sessions)) | {'C1->R2': 'client', 'R2->C1': 'relay'},
                'sockets': dict(zip(A5.UPSTREAM, ([endpoint], [endpoint[2:] + endpoint[:2]])))
                | {'C1->R2': [('10.0.4.20', 40500, '10.0.4.1', 5200)],
                   'R2->C1': [('10.0.4.1', 5200, '10.0.4.20', 40500)]}}

    def run_profile(self, reconnect=False, defect=None):
        base, fault, restoration, data = rig('A5')
        fault.append({'C1': snapshot(10, 112, 'R2'), 'C2': snapshot(10, 115, 'R3'),
                      'ip_path': fault[1]['ip_path']})
        original = self.tcp_view(self.original, (OLD, ALT), 3_900_000_000)
        endpoint = self.replacement if reconnect else self.original
        new_ids = (EPOCH, O.STREAM) if reconnect and defect != 'old IDs' else (OLD, ALT)
        if defect == 'no socket':
            for row in fault:
                row['a5_tcp'] = deepcopy(original)
                row['a5_tcp']['sockets']['R1->R2'] = []
        else:
            for row in fault:
                active = reconnect and row['C1']['at_ns'] >= 8_000_000_000
                row['a5_tcp'] = self.tcp_view(endpoint if active else self.original,
                                             new_ids if active else (OLD, ALT), row['C1']['at_ns'])
        data.update(profile=A5.NAME, epoch=EPOCH, pre_cut=base[-1], a5_tcp_before_cut=original,
                    a5_session_events=[])
        events = []
        for lr in (self.media, endpoint):
            for direction, src, dst in (('R1', lr[0], lr[2]), ('R2', lr[2], lr[0])):
                target = 'R2' if direction == 'R1' else 'R1'
                when = 6_200_000_400 if defect == 'late route' else 5_200_000_000
                events.append({'stage': 'ip-route-lookup', 'source': direction, 'target': target,
                               'source_ip': src, 'target_ip': dst, 'wall_ns': when - 100,
                               'observed': {'wall_ns': when}, 'route': A5.ALTERNATE_ROUTES[(direction, target)]})
        logs = {'R1': [], 'R2': [], 'C1': []}
        if reconnect:
            for (direction, node, peer), old, new in zip(
                    (('R1->R2', 'R1', 'R2'), ('R2->R1', 'R2', 'R1')), (OLD, ALT), new_ids):
                line = f' NeighborDown[session=Session[nodeId={peer}, connectionId={old}, reason=TRANSPORT]]'
                logs[node].append(line)
                data['a5_session_events'].append({'direction': direction, 'kind': 'Down', 'connection_id': old,
                                                  'received_ns': 5_600_000_000, 'line': line})
                if defect != 'no Up' or node == 'R1':
                    data['a5_session_events'].append({'direction': direction, 'kind': 'Up', 'connection_id': new,
                                                      'received_ns': 6_300_000_000})
        left, right, c1 = [], [], [(3_500_000_000, ipv4_udp(20, 0, 1))]
        reverse = endpoint[2:] + endpoint[:2]
        segments = [(6_000_000_000, ipv4_tcp(endpoint, 100, 0, 2), True),
                    (6_100_000_000, ipv4_tcp(reverse, 200, 101, 18), False),
                    (6_200_000_000, ipv4_tcp(endpoint, 101, 201, 16), True)] if reconnect else [
                    (6_000_000_000, ipv4_tcp(endpoint, 100, 201, 24, b'ab'), True),
                    (6_100_000_000, ipv4_tcp(reverse, 201, 102, 16), False)]
        for index, (at, packet, forward) in enumerate(segments):
            origin, dest = (left, right) if forward else (right, left)
            origin.append((at, packet))
            if defect != 'missing TCP hop' or index == 0:
                dest.append((at + 500, packet))
        for index in (0, 1):
            started = 8_500_000_000 + 1000 * index
            media_time = 22 if defect == 'mixed frame headers' and index == 1 else 21
            datagram = ipv4_udp(21, index, 1137, epoch=OLD if defect == 'epoch' else EPOCH,
                                port=self.media[3], endpoint=self.media, media_time=media_time)
            left.append((started, datagram))
            if defect != 'missing fragment' or index == 0:
                right.append((started + 100, datagram))
            c1.append((started + 200, ipv4_udp(21, index, 1137, media_time=media_time)))
        windows = {'pre_cut': (1_000_000_000, 4_000_000_000), 'fault': (4_000_000_000, 14_000_000_000)}
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root/'captures').mkdir()
            (root/'logs').mkdir()
            for observer, packets in ((A5.R1_SIDE, left), (A5.R2_SIDE, right), ('C1', c1)):
                write_pcap(root/'captures'/f'{observer}.pcap', packets)
            for node, lines in logs.items():
                (root/'logs'/f'{node}.log').write_text('\n'.join(lines))
            nodes = {'R1': dict(host=self.media[0], data=self.media[1]), 'R2': dict(host=UDP[0], data=UDP[1]),
                     'C1': dict(host=UDP[2], data=UDP[3])}
            run = SimpleNamespace(data=data, output=root, events=events, nodes=nodes, wire_filters={'C1': {UDP: 'R2'}},
                                  snapshots={'fault': fault}, clock_offsets=(0, 200))
            data['a5_profile_evidence'] = A5.summarize(run, windows)
        return O.verdict('A5', base, fault, restoration, data)

    def test_a5_classes_use_the_affected_tcp_edge_and_cross_capture_frame(self):
        for reconnect, expected in ((False, 'IP_RECONVERGENCE_SAME_SESSION'),
                                    (True, 'IP_CHANGE_AND_RECONFIRMED_OVERLAY')):
            with self.subTest(reconnect=reconnect):
                result = self.run_profile(reconnect)
                self.assertEqual('PASS', result['status'], result['errors'])
                self.assertEqual(expected, result['classification'])
                self.assertLess(result['presentation_after_ns'], result['a5_profile_evidence']['frame_path']['complete_ns'])

    def test_a5_requires_ordered_real_tuple_sessions_and_complete_frame(self):
        for reconnect, defect in ((False, 'no socket'), (True, 'old IDs'), (True, 'no Up'), (True, 'late route'),
                                  (True, 'missing TCP hop'), (False, 'missing fragment'), (True, 'epoch'),
                                  (True, 'mixed frame headers')):
            with self.subTest(defect=defect):
                result = self.run_profile(reconnect, defect)
                self.assertEqual('FAIL', result['status'])
                self.assertNotIn('classification', result)


class MockCore:
    def __init__(self, path):
        from types import SimpleNamespace
        self.output = path
        self.nodes = {'C1': {'host': '10.0.4.20', 'control': 5400, 'data': 5401},
                      'R2': {'host': '10.0.4.1', 'control': 5200, 'data': 5201},
                      'R3': {'host': '10.0.5.1', 'control': 5600, 'data': 5601}}
        self.processes = {'C1': SimpleNamespace(pid=41)}
        self.data = {}
        self.calls = []
        self.table = None
        self.established = ['0 0 10.0.4.20:44220 10.0.4.1:5200 users:(("java",pid=41,fd=8))',
                            '0 0 10.0.4.20:45670 10.0.5.1:5600 users:(("java",pid=41,fd=9))']

    def filter_sockets(self, args):
        target = (args[1], args[4][1:], args[6], args[9][1:])
        return [row for row in self.established if target in owned_sockets(row, self.processes['C1'].pid)]

    def require(self, value, reason):
        if not value:
            raise ValueError(reason)

    def peer_addresses(self, node):
        return [self.nodes[node]['host']]

    def command(self, node, *args, data=None, allowed=(0,)):
        self.calls.append((node, args, data))
        if args[:len(ESTABLISHED)] == ESTABLISHED:
            rows = self.filter_sockets(args[len(ESTABLISHED):]) if len(args) > len(ESTABLISHED) else self.established
            return '\n'.join(rows)
        if args[:2] == ('ss', '-K'):
            for row in self.filter_sockets(args[2:]):
                self.established.remove(row)
        if args[:2] == ('nft', '-f'):
            self.table = data.splitlines()[0].split()[-1]
        if args[:4] == ('nft', '-j', 'list', 'tables'):
            return json.dumps({'nftables': [{'table': {'name': self.table}}] if self.table else []})
        if args[:4] == ('nft', '-j', 'list', 'table'):
            return '{"nftables":[{"rule":{"expr":[{"counter":{"packets":19}}]}}]}'
        if args[:2] == ('nft', 'delete'):
            self.table = None
        return ''


class FaultCommands(unittest.TestCase):
    def test_udp_rule_has_both_exact_ports_and_restores_own_table(self):
        with tempfile.TemporaryDirectory() as d:
            run = MockCore(Path(d))
            fault = Fault(run, 'A4', 'R2')
            fault.apply()
            text = (run.output / 'fault-rules.nft').read_text()
            self.assertIn('ip saddr 10.0.4.1 ip daddr 10.0.4.20 udp sport 5201 udp dport 5401 counter drop', text)
            self.assertNotIn('tcp', text)
            fault.restore(restart=False)
            self.assertEqual(19, run.data['fault_drops'])
            self.assertIsNone(run.table)
            self.assertIn(('R2', ('nft', 'delete', 'table', 'inet', fault.table), None), run.calls)

    def test_tcp_cut_uses_only_the_observed_tuple(self):
        with tempfile.TemporaryDirectory() as d:
            run = MockCore(Path(d))
            fault = Fault(run, 'A2', 'R2')
            fault.apply()
            text = (run.output / 'fault-rules.nft').read_text()
            self.assertIn('tcp dport 5200', text)
            self.assertIn('tcp dport 5400', text)
            self.assertNotIn(' udp ', text)
            expected = ('ss', '-K', 'src', '10.0.4.20', 'sport', '=', ':44220', 'dst', '10.0.4.1', 'dport', '=', ':5200')
            self.assertIn(('C1', expected, None), run.calls)
            self.assertTrue(run.data['tcp_cut']['target_absent'])
            self.assertTrue(run.data['tcp_cut']['alternate_preserved'])
            self.assertEqual([('10.0.4.20', '45670', '10.0.5.1', '5600')],
                             owned_sockets('\n'.join(run.established), 41))
            fault.restore(restart=False)
            self.assertIsNone(run.table)

    def test_tcp_cut_parses_both_captured_ipv4_mapped_socket_lists(self):
        evidence = Path(__file__).resolve().parents[2] / 'construction/015-core/test-01'
        cases = [('A2-r02', 2065, 'R3', '41628', '10.0.5.1', '5600', '45094', '10.0.4.1', '5200'),
                 ('A2-r03', 1953, 'R2', '39462', '10.0.4.1', '5200', '38214', '10.0.5.1', '5600')]
        for case, pid, parent, sport, dst, dport, alt_sport, alt_dst, alt_dport in cases:
            with self.subTest(case=case), tempfile.TemporaryDirectory() as d:
                run = MockCore(Path(d))
                run.processes['C1'].pid = pid
                listing = evidence / case / 'run/preflight/0031-C1-ss.log'
                run.established = listing.read_text().splitlines()
                unrelated = [f'0 0 10.0.4.20:45000 {dst}:{dport} users:(("java",pid={pid}0,fd=8))',
                             f'0 0 10.0.4.21:45000 {dst}:{dport} users:(("java",pid={pid},fd=8))',
                             f'0 0 10.0.4.20:45000 10.0.9.9:{dport} users:(("java",pid={pid},fd=8))',
                             f'0 0 10.0.4.20:45000 {dst}:6000 users:(("java",pid={pid},fd=8))']
                run.established.extend(unrelated)
                Fault(run, 'A2', parent).apply()
                self.assertEqual(('10.0.4.20', sport, dst, dport), run.data['tcp_cut']['target'])
                self.assertEqual(('10.0.4.20', alt_sport, alt_dst, alt_dport), run.data['tcp_cut']['alternate'])
                self.assertTrue(run.data['tcp_cut']['target_filter_verified'])
                self.assertTrue(run.data['tcp_cut']['target_absent'])
                self.assertTrue(run.data['tcp_cut']['alternate_preserved'])
                self.assertEqual(unrelated, run.established[1:])

    def test_tcp_cut_refuses_two_matching_target_sockets(self):
        with tempfile.TemporaryDirectory() as d:
            run = MockCore(Path(d))
            run.established.append(run.established[0].replace('44220', '44221'))
            with self.assertRaisesRegex(ValueError, 'Expected one established C1-to-parent socket'):
                Fault(run, 'A2', 'R2').apply()
            self.assertEqual([('C1', ESTABLISHED, None)], run.calls)


if __name__ == '__main__':
    unittest.main(verbosity=2)
