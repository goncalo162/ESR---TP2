#!/usr/bin/env python3
"""Collect the separately scoped V-035/D22 CORE extension."""
from dataclasses import asdict
import os
import re
import signal
import time

from collect import Run, arguments, BASELINE, WARMUP, write_json
import d22_events as E
import oracles as O

PEERS = {'S': 'C1', 'C1': 'S'}
MANIFEST = 'f997d9e8dd8a6fd3d374fe8db323ee3036abd5e31c7f0040fad711d0f6d57996'


def sockets(lines, pid):
    """Project the owned socket rows without conflating the listener with its child socket."""
    result = []
    for line in lines.splitlines():
        if not re.search(fr'\bpid={pid}\b', line):
            continue
        endpoints = re.findall(r'(?<![\d.])(\d+\.\d+\.\d+\.\d+)\]?:([0-9]+)\b', line)
        if len(endpoints) != 2:
            raise ValueError('Ambiguous endpoint tuple for owned TCP socket')
        result.append(tuple((host, int(port)) for host, port in endpoints))
    return result


class D22Run(Run):
    roles = ('BOOT', 'S', 'R2', 'R3', 'C1')
    clients = ('C1',)
    upstreams = (*O.ROUTERS, 'S')
    manifest_hash = MANIFEST

    def snapshot(self):
        started = time.monotonic_ns()
        neighbors = {node: self.neighbor_view(node) for node in PEERS}
        direct = None
        if all(set(neighbors[node]) == {peer} for node, peer in PEERS.items()):
            direct = self.direct_socket()
        route = self.route_view('C1')
        _, line = self.find('C1', 'video', 'VIDEO ')
        wall = time.time_ns()
        mono = time.monotonic_ns()
        self.clock_offsets.append(wall - mono)
        return {'from_mono_ns': started, 'to_mono_ns': mono, 'wall_ns': wall,
                'neighbors': neighbors, 'direct_socket': direct, 'route': route, 'video': O.video(line)}

    def direct_socket(self):
        rows = {}
        for node in PEERS:
            raw = self.command(node, 'ss', '-Htnp', 'state', 'established')
            rows[node] = sockets(raw, self.processes[node].pid)
        one_each = all(len(rows[node]) == 1 for node in PEERS)
        if not one_each or rows['S'][0] != rows['C1'][0][::-1]:
            return None
        server, client = rows['S'][0]
        if (server[0] != self.nodes['S']['host'] or client[0] != self.nodes['C1']['host']
                or self.nodes['S']['control'] != server[1] and self.nodes['C1']['control'] != client[1]):
            return None
        return rows['S'][0]

    def log(self, node):
        return (self.output / 'logs' / f'{node}.log').read_text().splitlines()

    def records(self, node, first=0):
        lines = self.log(node)
        self.require(first <= len(lines), 'Proof log shrank for ' + node)
        return E.parse(lines[first:], node, self.instances[node], first)

    def verify_identity(self, node, initial):
        process = self.processes[node]
        ticks = process._ticks(process.pid)
        self.require(ticks == initial[node]['start_ticks'] and process.pid == initial[node]['pid']
                     and process.proc.poll() is None, node + ' JVM identity changed')

    def check_routers(self):
        for node in O.ROUTERS:
            self.require(self.command(node, 'sysctl', '-n', 'net.ipv4.ip_forward').strip() == '1',
                         node + ' IP forwarding stopped')
        for node, peer in PEERS.items():
            src = self.nodes[node]['host']
            dst = self.nodes[peer]['host']
            self.command(node, 'ip', '-j', 'route', 'get', dst, 'from', src)
            self.command(node, 'ping', '-n', '-I', src, '-c', '1', '-W', '1', dst)
        self.command('S', 'ping', '-n', '-I', self.nodes['S']['host'], '-c', '1', '-W', '1', '10.0.0.1')

    def finish_intentionally(self, node, exit_code, action, not_after_mono_ns=None):
        process = self.processes[node]
        self.require(process.pid and process.start_ticks and process._ticks(process.pid) == process.start_ticks,
                     'Unverified PID before ' + action)
        started = self.event(action, node=node, pid=process.pid, start_ticks=process.start_ticks)
        if exit_code == 137:
            if not_after_mono_ns is not None:
                self.require(time.monotonic_ns() < not_after_mono_ns,
                             'Second relay protected: original freshness interval expired')
            os.kill(process.pid, signal.SIGKILL)
            started['signal_sent_mono_ns'] = time.monotonic_ns()
            started['signal_sent_wall_ns'] = time.time_ns()
            process.proc.wait(timeout=self.remaining(5))
        result = process.finish()
        self.terminated[node] = result
        self.processes.pop(node)
        self.require(result['pid_gone'] and result['reader_terminated'] and result['normal_deadline']
                     and result['java_exit'] == result['wrapper_exit'] == exit_code and self.ports_free(node),
                     'Exit or listener release not verified for ' + node)
        self.event(action + '-verified', node=node, code=exit_code)
        return started

    def baseline(self, initial_deadline):
        self.snapshots['baseline'] = samples = []
        while time.monotonic() < initial_deadline:
            before = time.monotonic()
            self.check()
            samples.append(self.snapshot())
            self.wait_until(min(initial_deadline, before + 1))
        self.require(len(samples) >= 2, 'D22 baseline missing')
        first, last = samples[0]['video'], samples[-1]['video']
        self.require(last['selection'] == O.STREAM and last['epoch'] == self.instances['S']
                     and last['consumer'] != 'NONE' and O.identity(samples[0]) == O.identity(samples[-1])
                     and O.playing(samples[-1]) and last['presented'] > first['presented'],
                     'Baseline must present video from the original server and consumer')
        return samples[-1]

    def initial_sessions(self, snapshot):
        evidence = {}
        for node, peer in PEERS.items():
            self.require(set(snapshot['neighbors'][node]) == set(O.ROUTERS), 'Initial redundancy missing for ' + node)
            owned = self.records(node)
            E.require_no_early_repair(owned, peer)
            self.require(not any(kind == 'DiscoveryAccepted' and peer in fields['candidates'].split(', ')
                                 for _, kind, fields in owned), 'Target already learned before the initial loss')
            evidence[node] = {}
            for relay, connection in snapshot['neighbors'][node].items():
                matches = [E.session_fields(fields) for _, kind, fields in owned
                           if kind == 'NeighborUp' and fields['peer'] == relay and fields['connection'] == connection]
                self.require(len(matches) == 1 and matches[0].instance == self.instances[relay],
                             'Cannot tie active Session to its relay instance')
                evidence[node][relay] = matches[0]
        return evidence

    def barrier(self, loss, first, sessions):
        self.snapshots['between'] = []
        self.snapshots['repairs'] = []
        survivor = 'R3' if first == 'R2' else 'R2'
        cutoff = loss['mono_ns'] + E.LEARNING_NS
        old_deadline = self.deadline
        self.deadline = min(old_deadline, cutoff / E.NANOSECOND)
        try:
            while time.monotonic_ns() < cutoff:
                began = time.monotonic()
                views = {node: self.neighbor_view(node) for node in PEERS}
                accepted, lengths = {}, {}
                for node, peer in PEERS.items():
                    lines = self.log(node)
                    lengths[node] = len(lines)
                    records = E.parse(lines, node, self.instances[node])
                    E.require_no_early_repair(records, peer)
                    original = sessions[node][first]
                    remaining = sessions[node][survivor]
                    down = E.down_index(records, original)
                    if down is not None and views[node] == {survivor: remaining.connection}:
                        proof = E.learning(records, original, remaining, peer, down)
                        if proof is not None:
                            accepted[node] = proof
                observation = {'at_mono_ns': time.monotonic_ns(), 'views': views,
                               'accepted': {node: asdict(p) for node, p in accepted.items()},
                               'log_lengths': lengths}
                self.snapshots['between'].append(observation)
                write_json(self.output / 'learning-evidence.json', observation)
                if accepted.keys() == PEERS.keys() and observation['at_mono_ns'] < cutoff:
                    return survivor, accepted, lengths
                self.wait_until(min(cutoff / E.NANOSECOND, began + 1))
        finally:
            self.deadline = old_deadline
        raise RuntimeError('Second relay protected: no complete two-sided learning before 12 s')

    def observe_repair(self, loss, offsets, accepted, initial, original):
        self.snapshots['repairs'] = samples = []
        end = loss['mono_ns'] + E.REPAIR_NS
        first_direct = None
        while time.monotonic_ns() < end:
            began = time.monotonic()
            self.check()
            sample = self.snapshot()
            if sample['to_mono_ns'] <= end:
                samples.append(sample)
                if first_direct is None and sample['direct_socket'] is not None:
                    first_direct = sample
            self.wait_until(min(end / E.NANOSECOND, began + 1))
        for node in PEERS:
            self.verify_identity(node, initial)
        self.require(first_direct is not None and samples, 'Direct TCP connection missing within 30 s')
        final = samples[-1]
        first_index = samples.index(first_direct)
        self.require(all(point['direct_socket'] == first_direct['direct_socket']
                         and point['neighbors'] == first_direct['neighbors'] for point in samples[first_index:]),
                     'Direct physical connection or active Sessions changed')
        events = {}
        for node, peer in PEERS.items():
            events[node] = E.repair(self.records(node, offsets[node]), accepted[node],
                                    E.Session(peer, initial[peer]['instance'], final['neighbors'][node][peer]),
                                    initial[node]['instance'])
        self.require(any(row['repair_start_indices'] for row in events.values()), 'No correlated local RepairStarted')
        first_direct_interval = {'from_mono_ns': samples[first_index - 1]['from_mono_ns'] if first_index else loss['mono_ns'],
                                 'to_mono_ns': first_direct['to_mono_ns']}
        self.data['overlay'] = {'observed': E.elapsed_interval(loss['mono_ns'], first_direct_interval),
                                'events': events, 'socket': first_direct['direct_socket'],
                                'neighbors': first_direct['neighbors']}
        self.data['repair_deadline_mono_ns'] = end
        self.check_routers()
        self.require(self.ports_free('BOOT'), 'BOOT listener returned during the experiment')
        self.close_captures()
        self.require(max(self.clock_offsets) - min(self.clock_offsets) <= 5_000_000, 'Clock mapping exceeded 5 ms')

        epoch = original['video']['epoch']
        wire = O.capture_summary(self.output / 'captures/C1.pcap', self.wire_filters['C1'], epoch, {
            'after_second_loss': (loss['signal_sent_wall_ns'],
                                 loss['signal_sent_wall_ns'] + E.REPAIR_NS),
        })['after_second_loss']
        self.data['wire_after_second_loss'] = wire
        resumed = wire['first_complete_by_parent_ns'].get('S')
        self.require(resumed is not None, 'No complete OTT frame from S on the repaired direct path')
        for previous, sample in zip(samples[first_index:], samples[first_index + 1:]):
            frames, presented = sample['video']['frames'], sample['video']['presented']
            old = previous['video']
            if (sample['wall_ns'] >= resumed and sample['direct_socket'] == first_direct['direct_socket']
                    and O.playing(sample) and O.identity(sample) == O.identity(original)
                    and frames > old['frames'] and presented > old['presented']):
                self.data['video_resume'] = {
                    'observed': E.elapsed_interval(loss['mono_ns'], {
                        'from_mono_ns': previous['from_mono_ns'], 'to_mono_ns': sample['to_mono_ns']}),
                    'first_complete_direct_frame_ns': resumed, 'sample': sample,
                }
                upper = self.data['video_resume']['observed']['upper']
                self.data['tcp_10s_goal'] = 'OBSERVED_WITHIN' if upper <= 10_000 else 'NOT_DEMONSTRATED_WITHIN'
                return
        raise RuntimeError('Direct adjacency confirmed, but video did not demonstrably resume within 30 s')

    def collect(self):
        for node in self.roles:
            self.start_node(node)
        self.start_captures()
        self.admission('C1')
        self.wait_until(time.monotonic() + WARMUP)
        original = self.baseline(time.monotonic() + BASELINE)
        self.confirm('baseline', 'Confirma o losango no CORE e A em movimento no cliente C1')
        self.finish_intentionally('BOOT', 0, 'bootstrap-stop')
        self.check_routers()
        original = self.snapshot()
        self.require(O.playing(original) and original['video']['epoch'] == self.instances['S']
                     and original['video']['selection'] == O.STREAM, 'Original video authority absent before first loss')
        sessions = self.initial_sessions(original)
        self.data['initial_proof'] = {node: {relay: asdict(value) for relay, value in rows.items()}
                                      for node, rows in sessions.items()}
        initial = {node: {'pid': self.processes[node].pid, 'start_ticks': self.processes[node].start_ticks,
                          'instance': self.instances[node]} for node in PEERS}
        self.data['endpoint_identity'] = initial
        now = time.time_ns()
        recent = O.capture_summary(self.output / 'captures/C1.pcap', self.wire_filters['C1'], original['video']['epoch'],
                                   {'pre_first': (now - 3 * E.NANOSECOND, now)})['pre_first']
        relays = recent['frames_by_parent']
        self.data['pre_first_capture'] = recent
        self.require(len(relays) == 1 and set(relays) <= set(O.ROUTERS), 'First relay not identified by recent ingress')
        first = next(iter(relays))
        loss = self.finish_intentionally(first, 137, 'first-relay-stop')
        survivor, accepted, offsets = self.barrier(loss, first, sessions)
        self.require(self.ports_free('BOOT'), 'BOOT listener returned before second loss')
        for node in PEERS:
            self.verify_identity(node, initial)
            self.require(self.neighbor_view(node) == {survivor: accepted[node].source.connection},
                         'Surviving Session changed after the learning barrier')
        for node, peer in PEERS.items():
            lines = self.log(node)
            E.require_no_early_repair(E.parse(lines[offsets[node]:], node, self.instances[node], offsets[node]), peer)
            offsets[node] = len(lines)
        self.data['learning'] = {node: asdict(proof) for node, proof in accepted.items()}
        self.data['learning_log_boundary'] = offsets
        second = self.finish_intentionally(survivor, 137, 'second-relay-stop', loss['mono_ns'] + E.TTL_NS)
        self.require(second['signal_sent_mono_ns'] - loss['mono_ns'] < E.TTL_NS,
                     'Second loss did not occur inside the conservative freshness bound')
        self.observe_repair(second, offsets, accepted, initial, original)
        self.confirm('repair-and-video', 'Confirma a retoma de A em C1, com o bootstrap parado')
        return {'status': 'PASS', 'errors': [], 'subexperiment': 'V-035/D22 CORE',
                'overlay': self.data['overlay'], 'video_resume': self.data['video_resume'],
                'tcp_10s_goal': self.data['tcp_10s_goal']}


if __name__ == '__main__':
    raise SystemExit(D22Run(arguments(('D22',), __doc__)).execute())
