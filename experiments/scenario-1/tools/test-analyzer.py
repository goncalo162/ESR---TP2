#!/usr/bin/env python3
"""Independent golden bytes and adverse datasets;none are CORE measurements."""
import copy
import importlib.util
import json
from pathlib import Path
import struct
import tempfile
import argparse
import hashlib
import sys
import time
import unittest
from unittest import mock

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('capture_analysis', HERE / 'analyze-captures.py')
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)
runner_spec = importlib.util.spec_from_file_location('measurement', HERE / 'measure-run.py')
R = importlib.util.module_from_spec(runner_spec)
runner_spec.loader.exec_module(R)
GOLD = bytes.fromhex((HERE / 'fixtures/golden-ott1.hex').read_text())
EXPECTED = json.loads((HERE / 'fixtures/golden-expected.json').read_text())
BASE = 1700000000000000000
NS = 1000000000


def wire(observer, second, mutation=None):
    # Header expectation above is literal,not produced by the production encoder.
    payload = bytearray(GOLD)
    payload[40:48] = second.to_bytes(8, 'big')
    if mutation:
        mutation(payload)
    addresses = {'SR': (b'\x0a\x00\x00\x14', 5101, b'\x0a\x00\x00\x01', 5301),
                 'RC1': (b'\x0a\x00\x00\x01', 5301, b'\x0a\x00\x02\x14', 5401),
                 'RC2': (b'\x0a\x00\x00\x01', 5301, b'\x0a\x00\x01\x14', 5501)}
    src, sport, dst, dport = addresses[observer]
    ethernet = b'\x00' * 12 + b'\x08\x00'
    ip = b'\x45\x00' + (28 + len(payload)).to_bytes(2, 'big')
    ip += b'\x00\x01\x40\x00\x40\x11\x00\x00' + src + dst
    udp = struct.pack('!HHHH', sport, dport, 8 + len(payload), 0)
    return ethernet + ip + udp + payload


def write_pcap(path, observer, samples, mutate=None, endian='<', nano=False, link=1):
    magic = (b'\x4d\x3c\xb2\xa1' if nano else b'\xd4\xc3\xb2\xa1')
    if endian == '>':
        magic = b'\xa1\xb2\x3c\x4d' if nano else b'\xa1\xb2\xc3\xd4'
    with path.open('wb') as f:
        f.write(magic + struct.pack(endian + 'HHiIII', 2, 4, 0, 0, 65535, link))
        for second in samples:
            data = wire(observer, second, mutate if second == 120 else None)
            ip = data[14:]
            if link == 113:
                data = b'\x00' * 14 + b'\x08\x00' + ip
            elif link == 276:
                data = b'\x08\x00' + b'\x00' * 18 + ip
            elif link == 101:
                data = ip
            sec = BASE // NS + second
            f.write(struct.pack(endian + 'IIII', sec, 0, len(data), len(data)))
            f.write(data)


def dataset(root):
    captures = []
    for observer, samples in [('SR', range(10, 241)), ('RC1', range(10, 161)), ('RC2', range(90, 241))]:
        name = observer + '.pcap'; write_pcap(root / name, observer, samples)
        iface, direction = {'SR': ('eth0', 'in'), 'RC1': ('eth2', 'out'), 'RC2': ('eth1', 'out')}[observer]
        captures.append({'observer': observer, 'file': name, 'interface': iface, 'direction': direction,
            'ready_ns': BASE, 'ended_ns': BASE + 260 * NS, 'exit_code': 0,
            'statistics': {'written': len(samples), 'kernel_dropped': 0, 'interface_dropped': 0}})
    windows = [{'name': name, 'start_ns': BASE + start * NS, 'end_ns': BASE + end * NS, 'active': active}
               for name, start, end, active in [('W1', 20, 80, ['C1']),
                   ('W2', 100, 160, ['C1', 'C2']), ('W3', 180, 240, ['C2'])]]
    clients = {}
    for w in windows:
        clients[w['name']] = {}
        for client in w['active']:
            a = {'selection': EXPECTED['stream'], 'epoch': EXPECTED['session'],
                 'consumer': client + '-consumer', 'grantRevision': '1', 'frames': 10, 'presented': 8,
                 'authorityValid': True, 'at_ns': w['start_ns']}
            b = dict(a, grantRevision='30', frames=610, presented=608, at_ns=w['end_ns'])
            clients[w['name']][client] = [a, b]
    return {'run_id': 'synthetic-only', 'kind': 'synthetic', 'core_session_verified': False,
        'stream_id': EXPECTED['stream'], 'epoch': EXPECTED['session'], 'started_ns': BASE,
        'baseline': {'start_ns': BASE, 'end_ns': BASE + 10 * NS},
        'captures': captures, 'windows': windows, 'client_counters': clients,
        'stops': {'C1': {'before_ns': BASE + 161 * NS, 'reply_ns': BASE + 161 * NS + 1},
                  'C2': {'before_ns': BASE + 241 * NS, 'reply_ns': BASE + 241 * NS + 1}},
        'clock_samples': [{'wall_ns': BASE, 'mono_ns': 0}, {'wall_ns': BASE + 260 * NS, 'mono_ns': 260 * NS}],
        'same_clock_domain_verified': True, 'stable_context_verified': True,
        'configured_loss_percent': 0, 'configured_dup_percent': 0}


class AnalyzerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.m = dataset(self.root)

    def tearDown(self):
        self.tmp.cleanup()

    def run_analysis(self):
        (self.root / 'manifest.json').write_text(json.dumps(self.m))
        return A.analyze(self.root)

    def assert_status(self, expected, message=None):
        r = self.run_analysis()
        self.assertEqual(expected, r['status'], r['errors'])
        if message:
            self.assertTrue(any(message in e for e in r['errors']), r['errors'])
        return r

    def rewrite(self, observer, samples, mutation=None):
        write_pcap(self.root / (observer + '.pcap'), observer, samples, mutation)
        next(c for c in self.m['captures'] if c['observer'] == observer)['statistics']['written'] = len(samples)

    def test_literal_golden(self):
        self.assertEqual(65, len(GOLD))
        self.assertEqual((EXPECTED['stream'], EXPECTED['session'], 7, 0, 1, 1, 1000), A.ott(GOLD))

    def test_shared_trunk_stop_and_renewed_grant_positive(self):
        r = self.assert_status('PASS')
        w2 = next(w for w in r['windows'] if w['name'] == 'W2')
        self.assertEqual(56, w2['counters']['SR']['aligned_datagrams'])
        self.assertEqual(56, w2['counters']['RC1']['aligned_datagrams'])
        self.assertEqual(56, w2['counters']['RC2']['aligned_datagrams'])
        self.assertEqual(0, sum(s['late_packets'] for s in r['stops']))

    def test_duplicate_trunk_is_not_deduplicated(self):
        samples = sorted(list(range(10, 241)) + [120])
        self.rewrite('SR', samples)
        self.assert_status('FAIL', 'duplicate')

    def test_missing_interior_branch_not_hidden_by_intersection(self):
        self.rewrite('RC1', [s for s in range(10, 161) if s != 120])
        self.assert_status('FAIL', 'interior missing frame')

    def test_same_total_different_key_fails(self):
        samples = sorted([s for s in range(10, 161) if s != 120] + [121])
        self.rewrite('RC1', samples)
        self.assert_status('FAIL')

    def test_diagnostic_observer_not_added(self):
        self.m['captures'].append({'role': 'diagnostic', 'file': 'SR.pcap', 'observer': 'S-egress'})
        self.assertEqual(['SR.pcap'], self.assert_status('PASS')['excluded_diagnostics'])

    def test_duplicate_canonical_observer_inconclusive(self):
        self.m['captures'].append(copy.deepcopy(self.m['captures'][0]))
        self.assert_status('INCONCLUSIVE', 'Duplicate')

    def test_changed_ott_bytes_fails(self):
        self.rewrite('RC2', list(range(90, 241)), lambda p: p.__setitem__(64, 0))
        self.assert_status('FAIL', 'mismatch')

    def test_epoch_change_not_merged(self):
        self.rewrite('RC2', list(range(90, 241)), lambda p: p.__setitem__(24, 0x22))
        self.assert_status('FAIL', 'epoch')

    def test_stream_change_not_merged(self):
        self.rewrite('RC2', list(range(90, 241)), lambda p: p.__setitem__(8, 0x22))
        self.assert_status('FAIL', 'stream')

    def test_malformed_header_fails(self):
        self.rewrite('RC2', list(range(90, 241)), lambda p: p.__setitem__(5, 1))
        self.assert_status('FAIL', 'header')

    def test_incomplete_interior_frame_fails_even_all_observers_match(self):
        def fragment(p):
            p[56:60] = (1137).to_bytes(4, 'big')
            p[60:62] = (1).to_bytes(2, 'big')
            p[62:64] = (2).to_bytes(2, 'big')
        for o, samples in [('SR', range(10, 241)), ('RC1', range(10, 161)), ('RC2', range(90, 241))]:
            self.rewrite(o, list(samples), fragment)
        self.assert_status('FAIL', 'incomplete')

    def test_kernel_capture_drop_inconclusive(self):
        self.m['captures'][0]['statistics']['kernel_dropped'] = 1
        self.assert_status('INCONCLUSIVE', 'drops')

    def test_unknown_interface_drop_not_zero(self):
        del self.m['captures'][0]['statistics']['interface_dropped']
        self.assert_status('INCONCLUSIVE', 'drops')

    def test_truncated_record_inconclusive(self):
        p = self.root / 'SR.pcap'; p.write_bytes(p.read_bytes()[:-1])
        self.assert_status('INCONCLUSIVE', 'Truncated')

    def test_capture_direction_mismatch(self):
        self.m['captures'][0]['direction'] = 'out'
        self.assert_status('INCONCLUSIVE', 'direction')

    def test_capture_starts_late(self):
        self.m['captures'][0]['ready_ns'] = BASE + 25 * NS
        self.assert_status('INCONCLUSIVE', 'covered')

    def test_silence_capture_ends_early(self):
        self.m['captures'][0]['ended_ns'] = BASE + 250 * NS
        self.assert_status('INCONCLUSIVE', 'Quiet interval')

    def test_last_stop_late_packet(self):
        self.rewrite('SR', list(range(10, 241)) + [250])
        self.assert_status('FAIL', 'exceeds7s')

    def test_partial_stop_does_not_allow_late_branch(self):
        self.rewrite('RC1', list(range(10, 161)) + [180])
        self.assert_status('FAIL', 'inactive')

    def test_no_client_progress_is_failure(self):
        pair = self.m['client_counters']['W2']['C2']; pair[1]['frames'] = pair[0]['frames']
        self.assert_status('FAIL', 'advancing')

    def test_old_consumer_cannot_corrobate_current_one(self):
        self.m['client_counters']['W2']['C2'][1]['consumer'] = 'substitute'
        self.assert_status('FAIL', 'authority')

    def test_clock_jump_invalidates_timing(self):
        self.m['clock_samples'][1]['wall_ns'] += NS
        self.assert_status('INCONCLUSIVE', 'Clock')

    def test_missing_context_not_silently_trusted(self):
        self.m['stable_context_verified'] = False
        self.assert_status('INCONCLUSIVE', 'context')

    def test_synthetic_not_published_as_real_metrics(self):
        r = self.assert_status('PASS')
        with self.assertRaises(A.InvalidCapture):
            A.publish_metrics(self.root, r, self.root / 'metrics.csv')

    def test_metrics_atomic_append_preserves_old_bytes_and_refuses_duplicate(self):
        # Serialization-only test with simulated collector flags IN A TEMP DIR.
        # This is not a real CORE run and never touches scenario-1/metrics.csv.
        self.m['kind'] = 'technical'; self.m['core_session_verified'] = True
        r = self.assert_status('PASS')
        destination = self.root / 'aggregate.csv'
        original = (','.join(A.METRICS_HEADER) + '\r\n').encode()
        destination.write_bytes(original)
        A.publish_metrics(self.root, r, destination)
        complete = destination.read_bytes()
        self.assertTrue(complete.startswith(original))
        with self.assertRaises(A.InvalidCapture):
            A.publish_metrics(self.root, r, destination)
        self.assertEqual(complete, destination.read_bytes())

    def test_analysis_refuses_overwriting_existing_positive_or_negative_evidence(self):
        self.assert_status('PASS')
        original = (self.root / 'analysis.json').read_bytes()
        with self.assertRaises(A.InvalidCapture):
            A.analyze(self.root)
        self.assertEqual(original, (self.root / 'analysis.json').read_bytes())

    def test_pcap_endian_timestamp_and_linktypes(self):
        for endian in ['<', '>']:
            for nano in [False, True]:
                for link in [1, 113, 276, 101]:
                    p = self.root / 'variant.pcap'
                    write_pcap(p, 'SR', [7], endian=endian, nano=nano, link=link)
                    items = list(A.pcap(p)); self.assertEqual(1, len(items))
                    ts, dlt, data = items[0]
                    self.assertEqual(BASE + 7 * NS, ts)
                    endpoints, payload = A.udp_payload(dlt, data)
                    self.assertEqual(('10.0.0.20', 5101, '10.0.0.1', 5301), endpoints)
                    self.assertEqual(GOLD, payload)

    def test_resource_limit_before_packet_allocation(self):
        p = self.root / 'bad.pcap'
        p.write_bytes((self.root / 'SR.pcap').read_bytes()[:24]
                      + struct.pack('<IIII', 1, 0, 0xffffffff, 0xffffffff))
        with self.assertRaises(A.InvalidCapture):
            list(A.pcap(p))

    def test_path_escape_rejected(self):
        self.m['captures'][0]['file'] = '../escape.pcap'
        self.assert_status('INCONCLUSIVE', 'escapes')

    def test_hash_changed_since_collection(self):
        self.m['captures'][0]['sha256'] = '0' * 64
        self.assert_status('INCONCLUSIVE', 'hash changed')

    def test_boolean_unknown_drop_not_counted_as_zero(self):
        self.m['captures'][0]['statistics']['kernel_dropped'] = False
        self.assert_status('INCONCLUSIVE', 'drops')

    def test_video_reappears_after_minimum_quiet_interval(self):
        self.rewrite('SR', list(range(10, 241)) + [259])
        self.assert_status('FAIL', 'exceeds7s')

    def test_configured_loss_not_baseline(self):
        self.m['configured_loss_percent'] = 1
        self.assert_status('INCONCLUSIVE', 'zero configured')

    def test_silence_everywhere_is_not_a_pass(self):
        for observer in A.LINKS:
            self.rewrite(observer, [])
        self.assert_status('FAIL', 'nonempty')

    def test_non_sixty_second_window_rejected(self):
        self.m['windows'][0]['end_ns'] -= NS
        self.assert_status('INCONCLUSIVE', 'fixed60s')

    def test_phase_count_bound(self):
        self.m['windows'].append(copy.deepcopy(self.m['windows'][0]))
        with self.assertRaises(A.InvalidCapture):
            self.run_analysis()

    def test_video_before_play_is_not_silently_excluded(self):
        self.rewrite('SR', [5] + list(range(10, 241)))
        self.assert_status('FAIL', 'before any Play')

    def test_stop_cannot_be_moved_into_stable_window(self):
        self.m['stops']['C1']['before_ns'] = BASE + 120 * NS
        self.assert_status('INCONCLUSIVE', 'chronology')

    def test_absence_baseline_not_assumed_without_record(self):
        del self.m['baseline']
        self.assert_status('INCONCLUSIVE', 'baseline')


class CollectorTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name).resolve()

    def tearDown(self):
        self.tmp.cleanup()

    def stage_fixture(self):
        repo = self.root / 'repo'
        config = repo / 'experiments/scenario-1/config'; config.mkdir(parents=True)
        media = repo / 'Projeto/src/main/resources/media'; media.mkdir(parents=True)
        (repo / 'CORE/volume').mkdir(parents=True)
        content = b'synthetic-copy-test-only-not-a-JPEG'
        (media / 'a.Mjpeg').write_bytes(content)
        manifest = {'inputs': {'media/a.Mjpeg': {'source': 'absent/a.Mjpeg',
                      'sha256': hashlib.sha256(content).hexdigest()}}}
        (config / 'manifest.json').write_text(json.dumps(manifest))
        (config / 'SHA256SUMS').write_text('Synthetic-only unit test\n')
        return repo, config, media, repo / 'CORE/volume/new-run'

    def test_stage_resolved_source_exact_hash_and_no_original_change(self):
        repo, config, media, dest = self.stage_fixture()
        pin = A.sha256(config / 'manifest.json')
        with mock.patch.object(R, 'SCENARIO_MANIFEST_SHA256', pin):
            result = R.stage(repo, dest)
        self.assertEqual(str(media / 'a.Mjpeg'), result['resolved_source'][0]['resolved_source'])
        self.assertEqual((media / 'a.Mjpeg').read_bytes(), (dest / 'media/a.Mjpeg').read_bytes())
        self.assertFalse(result['sessions_started'])

    def test_stage_refuses_existing_directory(self):
        repo, _, _, dest = self.stage_fixture(); dest.mkdir()
        with self.assertRaises(R.StopProof):
            R.stage(repo, dest)
        self.assertEqual([], list(dest.iterdir()))

    def test_stage_refuses_outside_existing_volume(self):
        repo, _, _, _ = self.stage_fixture()
        with self.assertRaises(R.StopProof):
            R.stage(repo, self.root / 'outside')
        self.assertFalse((self.root / 'outside').exists())

    def test_stage_hash_divergence_before_creating_destination(self):
        repo, config, media, dest = self.stage_fixture()
        pin = A.sha256(config / 'manifest.json'); (media / 'a.Mjpeg').write_bytes(b'different')
        with mock.patch.object(R, 'SCENARIO_MANIFEST_SHA256', pin), self.assertRaises(R.StopProof):
            R.stage(repo, dest)
        self.assertFalse(dest.exists())

    def test_stage_rejects_lfs_pointer_even_if_manifest_were_to_hash_pointer(self):
        repo, config, media, dest = self.stage_fixture()
        content = b'version https://git-lfs.github.com/spec/v1\noid sha256:' + b'0' * 64 + b'\nsize 10\n'
        (media / 'a.Mjpeg').write_bytes(content)
        m = json.loads((config / 'manifest.json').read_text())
        m['inputs']['media/a.Mjpeg']['sha256'] = hashlib.sha256(content).hexdigest()
        (config / 'manifest.json').write_text(json.dumps(m)); pin = A.sha256(config / 'manifest.json')
        with mock.patch.object(R, 'SCENARIO_MANIFEST_SHA256', pin), self.assertRaises(R.StopProof):
            R.stage(repo, dest)
        self.assertFalse(dest.exists())

    def test_preflight_refuses_unconfirmed_core_before_running_namespace_commands(self):
        prefixes = self.root / 'prefixes.json'
        prefixes.write_text(json.dumps({n: ['DO_NOT_EXECUTE'] for n in R.NODES}))
        args = argparse.Namespace(output=self.root / 'run', prefixes=prefixes,
            kind='technical', session_id=1, core_session_confirmed=False,
            runtime=self.root / 'not-a-runtime', java=Path('/not-java'), operator='offline-unit-test')
        r = R.Run(args)
        with mock.patch.object(subprocess_stub := R.subprocess, 'Popen', side_effect=AssertionError('unexpected process')):
            with self.assertRaises(R.StopProof):
                r.preflight()

    def test_inactive_selection_with_active_source_and_client_authority(self):
        test = mock.Mock(spec=['m', 'neighbors', 'video', 'query', 'relay_selection'])
        test.m = {'epoch': 'source-epoch'}
        test.neighbors.return_value = [
            'NEIGHBOR node=S state=ACTIVE session=Optional[Session[nodeId=S, '
            'instanceId=source-epoch, connectionId=current, endpoint=Endpoint[...]]]']
        test.video.return_value = {'selection': R.STREAM, 'epoch': 'source-epoch',
                                   'authorityValid': True, 'consumer': 'c1', 'refused': 0}
        upstream = 'SessionKey[nodeId=S, instanceId=source-epoch, connectionId=current]'
        route = f'ROUTE stream={R.STREAM} origin=S epoch=Optional[source-epoch] selected=Optional[{upstream}] '
        route += 'state=INACTIVE revision=19 snapshotOnly=true costMicros=7537'
        candidate = f'ROUTE_CANDIDATE stream={R.STREAM} session={upstream} path=[S, R] '
        candidate += 'costMicros=7537 remainingNanos=6347019535 expired=false'
        test.query.return_value = [(1, route), (2, candidate)]
        test.relay_selection.side_effect = lambda peers: R.Run.relay_selection(test, peers)

        fingerprint, clients = R.Run.context(test, ['C1'])
        self.assertRegex(fingerprint, r'^[0-9a-f]{64}$')
        self.assertEqual({'C1': test.video.return_value}, clients)
        for invalid_route, invalid_candidate in (
                (route.replace('connectionId=current', 'connectionId=retired'), candidate),
                (route.replace('epoch=Optional[source-epoch]', 'epoch=Optional[older]'), candidate),
                (route.replace('costMicros=7537', 'costMicros=UNAVAILABLE'), candidate),
                (route, candidate.replace('expired=false', 'expired=true')),
                (route, candidate.replace('path=[S, R]', 'path=[S, C2, R]'))):
            with self.subTest(route=invalid_route, candidate=invalid_candidate):
                test.query.return_value = [(1, invalid_route), (2, invalid_candidate)]
                with self.assertRaises(R.StopProof):
                    R.Run.context(test, ['C1'])
        test.query.return_value = [(1, route), (2, candidate)]
        for authority, epoch in ((False, 'source-epoch'), (True, 'older')):
            with self.subTest(authority=authority, epoch=epoch):
                test.video.return_value = {'selection': R.STREAM, 'epoch': epoch, 'authorityValid': authority}
                with self.assertRaisesRegex(R.StopProof, 'Client authority/selection invalid'):
                    R.Run.context(test, ['C1'])

    def test_fixed_window_records_named_boundaries(self):
        collector = object.__new__(R.Run)
        collector.m = {'clock_samples': [], 'windows': [], 'client_counters': {}}
        collector.snapshots = {}
        collector.events = []
        collector.context = mock.Mock(return_value=('stable', {'C1': {'presented': 1}}))
        wall = BASE

        def wait(seconds):
            nonlocal wall
            wall += round(seconds * NS)

        collector.wait = wait
        with mock.patch.object(R.time, 'time_ns', side_effect=lambda: wall):
            collector.window('W1', ['C1'])
        self.assertEqual([('window-start', 'W1'), ('window-end', 'W1')],
                         [(event['event'], event['name']) for event in collector.events])
        self.assertEqual([{'name': 'W1', 'start_ns': BASE, 'end_ns': BASE + 60 * NS, 'active': ['C1']}],
                         collector.m['windows'])

    def test_play_waits_for_eligibility_and_never_resends_on_refusal(self):
        for scenario in ('unavailable', 'refused', 'accepted'):
            with self.subTest(scenario=scenario):
                collector = object.__new__(R.Run)
                collector.m = {'epoch': None}
                collector.deadline = 100
                collector.events = []
                clock = 0.0
                requests = []

                def wait(seconds):
                    nonlocal clock
                    clock += seconds

                def query(node, command, terminal, timeout=3):
                    requests.append(command)
                    self.assertLessEqual(clock + timeout, 20)
                    if command == 'routes':
                        cost = 'UNAVAILABLE' if scenario == 'unavailable' or clock == 0 else '42'
                        return [(1, f'ROUTE stream={R.STREAM} snapshotOnly=true costMicros={cost}')]
                    reply = 'true' if scenario == 'accepted' else 'false'
                    return [(2, f'PLAY stream={R.STREAM} requested={reply}')]

                collector.wait = wait
                collector.query = query
                collector.video = mock.Mock(return_value={'presented': 1, 'authorityValid': True, 'epoch': 'new'})
                with mock.patch.object(R.time, 'monotonic', side_effect=lambda: clock):
                    if scenario == 'accepted':
                        collector.play('C1')
                        self.assertEqual('new', collector.m['epoch'])
                        collector.video.assert_called_once()
                    else:
                        reason = 'no Play sent' if scenario == 'unavailable' else 'Play refused'
                        with self.assertRaisesRegex(R.StopProof, reason):
                            collector.play('C1')
                        collector.video.assert_not_called()
                self.assertEqual(0 if scenario == 'unavailable' else 1, requests.count('play ' + R.STREAM))
                if scenario == 'unavailable':
                    self.assertEqual(20, clock)
                else:
                    self.assertEqual(['routes', 'routes', 'play ' + R.STREAM], requests)

    def test_own_reader_and_quit_terminate_no_unverified_physical_claim(self):
        script = 'import os,sys; print("pid="+str(os.getpid()),flush=True); print("READY",flush=True); sys.stdin.readline()'
        p = R.OwnedProcess([sys.executable, '-u', '-c', script], self.root / 'child.log')
        try:
            p.wait_lines(0, lambda rows: any(s == 'READY' for _, s in rows))
        finally:
            outcome = p.finish()
        self.assertEqual(0, outcome['wrapper_exit'])
        self.assertTrue(outcome['reader_terminated'])
        self.assertTrue(p.proc.stdout.closed)
        if not Path('/proc').exists():
            self.assertFalse(outcome['pid_gone'])  # no fabricated /proc proof on macOS

    def test_oversized_child_line_is_bounded_and_only_owned_child_cleaned(self):
        script = 'import sys; print("x"*9000,flush=True); sys.stdin.readline()'
        p = R.OwnedProcess([sys.executable, '-u', '-c', script], self.root / 'long.log')
        end = time.monotonic() + 2
        while p.error is None and time.monotonic() < end:
            time.sleep(.01)
        outcome = p.finish()
        self.assertIn('Bounded log/line', outcome['logger_error'])
        self.assertTrue(outcome['reader_terminated'])
        self.assertIsNotNone(outcome['wrapper_exit'])

    def test_explicit_child_exit_is_preserved_separately_from_wrapper(self):
        # A Python helper tests the shell protocol,not a Java/CORE execution.
        script = 'import sys; print("READY",flush=True); sys.stdin.readline(); sys.exit(3)'
        shell = '"$@"; code=$?; printf "JAVA_EXIT=%s\\n" "$code"; exit "$code"'
        p = R.OwnedProcess(['sh', '-c', shell, 'protocol-test', sys.executable, '-u', '-c', script],
                           self.root / 'exit.log')
        try:
            p.wait_lines(0, lambda rows: any(s == 'READY' for _, s in rows))
        finally:
            outcome = p.finish()
        self.assertEqual(3, outcome['wrapper_exit'])
        self.assertEqual(3, outcome['java_exit'])
        self.assertTrue(outcome['reader_terminated'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
