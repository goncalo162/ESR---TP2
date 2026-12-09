"""Controlled oracle vectors; none represent a CORE session."""
from dataclasses import replace
from ipaddress import IPv4Address
from pathlib import Path
import struct
import tempfile
import unittest
from unittest.mock import Mock, patch

import oracles as O
from collect import CaseFailed, Run
from support import CLIENTS, MIX, NS, REPO, manifest, wire_tuple

PROFILE = manifest()
STREAM_ID = PROFILE['streams']['A']['id']
EPOCH = 'ae040022-02b5-435b-a9a7-10d94b030c01'
START, STOP = 10 * NS, 70 * NS


def packet(sender, seq, at_ns, index=0, total=1, stream=STREAM_ID, epoch=EPOCH):
    return O.Packet(at_ns, sender, (stream, epoch, seq, index), total, f'{seq}:{index}', 65)


def wire_fixture(clients=CLIENTS, stream=STREAM_ID, origin='S1', start=START):
    legs = {origin + '-R1': (), 'R1-R2': (), 'R1-R3': ()}
    for i, client in enumerate(clients):
        legs[client] = ('R2' if i % 2 == 0 else 'R3',)
    timestamps = [start + NS, start + 21 * NS, start + 41 * NS]
    result = {}
    root_sender = {origin + '-R1': origin, 'R1-R2': 'R1', 'R1-R3': 'R1'}
    for edge, senders in legs.items():
        delay = 2 if senders else 0 if edge.startswith(origin) else 1
        sender = senders[0] if senders else root_sender[edge]
        result[edge] = [packet(sender, seq, at_ns + delay, stream=stream)
                        for seq, at_ns in enumerate(timestamps, 1)]
    return result


def video(at, count, client='C4', alias='C', playing=True, epoch=EPOCH):
    return {'at_ns': at * NS, 'video': {'selection': PROFILE['streams'][alias]['id'],
            'epoch': epoch, 'consumer': client + '-request', 'graphical': True,
            'phase': 'PLAYING' if playing else 'UNAVAILABLE', 'authorityValid': playing,
            'presented': count}}


def timeline(client, alias, from_second=10, to_second=70, increment=True):
    return [video(t, t if increment else 9, client, alias) for t in range(from_second, to_second)]


class SharingTests(unittest.TestCase):
    def setUp(self):
        self.wire = wire_fixture()

    def result(self):
        return O.sharing(self.wire, CLIENTS, STREAM_ID, EPOCH, START, STOP)

    def test_one_copy_and_five_clients(self):
        proof = self.result()
        self.assertEqual([], proof['errors'])
        self.assertEqual(3, proof['trunk_keys'])
        self.assertEqual(195, proof['trunk_udp_payload_bytes'])
        self.assertEqual(5, len(proof['paths']))

    def test_branch_only_key_is_not_hidden_by_intersection(self):
        lost = self.wire['S1-R1'].pop(1).key
        proof = self.result()
        self.assertTrue(proof['errors'])
        self.assertIn({'key': lost, 'observed_outside': False}, proof['links']['C2']['missing_on_trunk'])

    def test_trunk_only_key_is_not_hidden_by_intersection(self):
        missing = self.wire['C3'].pop(1).key
        proof = self.result()
        self.assertIn({'key': missing, 'observed_outside': False}, proof['links']['C3']['missing_on_branch'])
        self.assertTrue(proof['errors'])

    def test_duplicate_trunk_key_missing_at_every_client_remains_visible(self):
        duplicate = self.wire['S1-R1'][1]
        self.wire['S1-R1'].append(duplicate)
        for node in CLIENTS:
            self.wire[node].pop(1)
        proof = self.result()
        self.assertIn({'key': duplicate.key, 'copies': 2}, proof['links']['C5']['trunk_duplicates'])
        self.assertTrue(proof['errors'])

    def test_duplicate_when_client_changes_relay_is_counted(self):
        duplicate = self.wire['C1'][0]
        self.wire['C1'].append(replace(duplicate, sender='R3'))
        proof = self.result()
        self.assertEqual([{'key': duplicate.key, 'copies': 2}], proof['links']['C1']['branch_duplicates'])
        self.assertTrue(proof['errors'])

    def test_path_gap_between_trunk_and_client_is_visible(self):
        lost = self.wire['R1-R2'].pop(1).key
        proof = self.result()
        self.assertIn({'key': lost, 'relay': 'R2'}, proof['paths']['C1']['missing_at_relay'])
        self.assertTrue(proof['errors'])

    def test_boundary_mismatch_requires_packet_in_adjacent_capture(self):
        for name, packets in self.wire.items():
            packets[-1] = replace(packets[-1], at_ns=STOP - 1 if name == 'S1-R1' else STOP + 1)
        proof = self.result()
        self.assertEqual([], proof['errors'])
        self.assertTrue(proof['links']['C1']['missing_on_branch'][0]['observed_outside'])

    def test_fragment_absent_everywhere_still_detected(self):
        for name, packets in self.wire.items():
            packets[1] = replace(packets[1], fragments=2)
        proof = self.result()
        self.assertEqual(1, len(proof['trunk_gaps']['missing_fragments']))
        self.assertEqual(1, len(proof['links']['C1']['missing_fragments']))

    def test_complete_frame_absent_everywhere_still_detected(self):
        for packets in self.wire.values():
            packets.pop(1)
        proof = self.result()
        self.assertEqual([[2, 2]], proof['trunk_gaps']['unobserved_sequence_ranges'])
        self.assertEqual([[2, 2]], proof['links']['C1']['unobserved_sequence_ranges'])

    def test_wrong_payload_for_same_key_is_detected(self):
        self.wire['C1'][0] = replace(self.wire['C1'][0], digest='other')
        proof = self.result()
        self.assertEqual(1, len(proof['links']['C1']['content_mismatches']))
        self.assertTrue(proof['errors'])

    def test_client_without_play_must_not_receive_stream(self):
        proof = O.sharing(self.wire, ('C1',), STREAM_ID, EPOCH, START, STOP)
        self.assertIn('C5', proof['inactive_traffic'])
        self.assertTrue(proof['errors'])


class SourceIsolationTests(unittest.TestCase):
    def setUp(self):
        self.run = object.__new__(Run)
        self.run.windows = {'post': (START, STOP)}
        self.run.events = [{'stage': 'after-S1-cut', 'bootstrap_alive': True, 's2_alive': True}]
        self.run.timeline = {'steady': {}, 'post': {}}
        self.wire = {}
        for node, alias in MIX.items():
            self.run.timeline['steady'][node] = [video(9, 9, node, alias)]
            if alias in ('C', 'D'):
                self.run.timeline['post'][node] = timeline(node, alias)
                for edge, packets in wire_fixture((node,), PROFILE['streams'][alias]['id'], 'S2').items():
                    self.wire.setdefault(edge, []).extend(packets)
            else:
                self.run.timeline['post'][node] = [video(t, 12, node, alias, playing=False)
                                                   for t in range(12, 70)]

    def test_two_survivors_and_lost_authority(self):
        proof = self.run.isolation(self.wire)
        self.assertEqual([], proof['errors'])
        self.assertEqual({'C', 'D'}, proof['survivors'].keys())
        self.assertTrue(all(section['presentation_advances'] for s in proof['survivors'].values()
                            for section in s['sections']))

    def test_d_keeps_tcp_but_has_no_presentation(self):
        self.run.timeline['post']['C5'] = timeline('C5', 'D', increment=False)
        proof = self.run.isolation(self.wire)
        self.assertTrue(proof['survivors']['C']['pass'])
        self.assertFalse(proof['survivors']['D']['pass'])
        self.assertTrue(proof['errors'])

    def test_tail_freeze_is_detected(self):
        before = self.run.timeline['post']['C4'][:40]
        after = [video(t, 49, 'C4', 'C') for t in range(50, 70)]
        self.run.timeline['post']['C4'] = before + after
        proof = self.run.isolation(self.wire)
        self.assertFalse(proof['survivors']['C']['sections'][2]['presentation_advances'])
        self.assertTrue(proof['errors'])

    def test_presentation_without_new_frames_from_s2_is_rejected(self):
        for edge in ('S2-R1', 'R1-R2', 'C5'):
            self.wire[edge] = [p for p in self.wire[edge] if p.key[0] != PROFILE['streams']['D']['id']]
        proof = self.run.isolation(self.wire)
        self.assertEqual(0, proof['survivors']['D']['fresh_frames'])
        self.assertTrue(proof['errors'])

    def test_queued_pre_cut_frames_do_not_satisfy_the_origin_oracle(self):
        self.wire['S2-R1'] = [replace(p, at_ns=START - 1) if p.key[0] == PROFILE['streams']['D']['id']
                              else p for p in self.wire['S2-R1']]
        self.assertTrue(self.run.isolation(self.wire)['errors'])

    def test_restarted_epoch_does_not_count_as_survival(self):
        self.run.timeline['post']['C5'][20] = video(30, 30, 'C5', 'D', epoch='different')
        self.assertTrue(self.run.isolation(self.wire)['errors'])

    def test_s1_authority_not_revoked(self):
        self.run.timeline['post']['C1'] = timeline('C1', 'A')
        proof = self.run.isolation(self.wire)
        self.assertFalse(proof['lost']['C1']['pass'])
        self.assertTrue(proof['errors'])


class PacketTests(unittest.TestCase):
    def test_classic_pcap_and_exact_tuple_on_independent_vector(self):
        vector = bytes.fromhex((REPO / 'experiments/scenario-1/tools/fixtures/golden-ott1.hex').read_text())
        nodes = PROFILE['nodes']
        src, sport, dst, dport = wire_tuple(nodes, 'R2', 'C1')
        udp = struct.pack('!HHHH', sport, dport, 8 + len(vector), 0)
        ip = (b'\x45\x00' + (28 + len(vector)).to_bytes(2, 'big')
              + b'\x00\x01\x40\x00\x40\x11\x00\x00'
              + IPv4Address(src).packed + IPv4Address(dst).packed)
        data = b'\0' * 12 + b'\x08\x00' + ip + udp + vector
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / 'golden.pcap'
            p.write_bytes(b'\xd4\xc3\xb2\xa1' + struct.pack('<HHiIII', 2, 4, 0, 0, 65535, 1)
                          + struct.pack('<IIII', 100, 0, len(data), len(data)) + data)
            frame, = O.read_packets(p, {(src, sport, dst, dport): 'R2'})
            self.assertEqual(('R2', len(vector)), (frame.sender, frame.bytes))
            with self.assertRaisesRegex(ValueError, 'Tuplo UDP inesperado'):
                O.read_packets(p, {(src, sport + 1, dst, dport): 'R2'})
            p.write_bytes(p.read_bytes()[:-1])
            with self.assertRaisesRegex(ValueError, 'Truncated record bytes'):
                O.read_packets(p, {(src, sport, dst, dport): 'R2'})


class CollectorTests(unittest.TestCase):
    def test_routes_unwraps_the_app_epoch_before_comparing_with_video(self):
        run = object.__new__(Run)
        run.listing = Mock(return_value=[
            f'ROUTE stream={STREAM_ID} origin=S1 epoch=Optional[{EPOCH}] selected=Optional.empty '
            'state=UNAVAILABLE revision=115 snapshotOnly=true costMicros=UNAVAILABLE',
            f'ROUTE_CANDIDATE stream={STREAM_ID} session=R2 path=[S1, R1, R2, C1] '
            'costMicros=106919 remainingNanos=6668569340 expired=false',
            'ROUTES_END',
        ])
        route = run.route_candidates('C1', STREAM_ID)
        self.assertEqual('S1', route['origin'])
        self.assertEqual(video(1, 1, 'C1', 'A')['video']['epoch'], route['epoch'])
        self.assertEqual({'R2': ['S1', 'R1', 'R2', 'C1']}, route['paths'])
        run.listing.return_value[0] = run.listing.return_value[0].replace(f'Optional[{EPOCH}]', 'Optional.empty')
        self.assertIsNone(run.route_candidates('C1', STREAM_ID)['epoch'])

    def test_explicit_play_refusal_does_not_wait_or_retry(self):
        run = object.__new__(Run)
        run.streams = PROFILE['streams']
        run.video = Mock(return_value=video(9, 0, 'C1', 'A'))
        run.listing = Mock(return_value=[f"CATALOG_STREAM stream={s['id']} origin={s['origin']}"
                                        for s in run.streams.values()])
        run.route_candidates = Mock(return_value={'origin': 'S1', 'epoch': EPOCH,
                                                   'paths': {'R2': [], 'R3': []}})
        run.find = Mock(return_value=(START, f'PLAY stream={STREAM_ID} requested=false'))
        run.event = Mock()
        with patch('collect.time.monotonic', side_effect=[0, 0]):
            with self.assertRaisesRegex(CaseFailed, 'PLAY_REFUSED'):
                run.admit('C1', 'A')
        run.find.assert_called_once()
        run.video.assert_called_once()

    def test_recovery_requires_correlated_down_and_new_presentation(self):
        run = object.__new__(Run)
        run.windows = {'post': (START, STOP)}
        run.events = [{'stage': 'cut-confirmed', 'node': 'R2'}, {'stage': 'after-relay-cut',
                      'neighbors': {'R3': 'healthy'}, 'routes': {'origin': 'S1', 'paths': {'R3': []}}}]
        run.pre_fault = {'sample': video(9, 9, 'C1', 'A')}
        run.timeline = {'post': {'C1': timeline('C1', 'A')}}
        run.neighbor_down = Mock(return_value=None)
        run.observed_down = None
        wire = wire_fixture(('C1',))
        wire['C1'] = [replace(p, sender='R3') for p in wire['C1']]
        self.assertTrue(run.recovery(wire)['errors'])
        run.observed_down = {'at_ns': START, 'line': 'correlated'}
        self.assertEqual([], run.recovery(wire)['errors'])
        run.timeline['post']['C1'] = timeline('C1', 'A', increment=False)
        self.assertTrue(run.recovery(wire)['errors'])

    def test_exit_alone_is_not_cleanup(self):
        exit_proof = {'pid_gone': False, 'reader_terminated': True, 'normal_deadline': True,
                      'logger_error': None, 'wrapper_exit': 137, 'java_exit': 137}
        self.assertFalse(Run.ended(exit_proof, 137))
        self.assertTrue(Run.ended(dict(exit_proof, pid_gone=True), 137))


if __name__ == '__main__':
    unittest.main(verbosity=2)
