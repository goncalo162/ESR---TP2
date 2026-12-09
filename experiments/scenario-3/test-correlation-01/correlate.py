"""Read-only V-027 correlation of archived application logs and PCAPs."""
from collections import Counter, defaultdict
from csv import DictWriter
from pathlib import Path
import argparse
import bisect
import json
import re
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(HERE.parent))
import oracles as oracle
from support import CLIENTS, MIX, NS, RELAYS, capture, legacy, manifest, wire_tuple

PROFILE = manifest()
ID = {alias: row['id'] for alias, row in PROFILE['streams'].items()}
ACK_TYPES = {'ACTIVATE', 'ACTIVATE_ACK', 'SUBSCRIPTION_RENEW', 'DEACTIVATE', 'ERROR'}
ANNOUNCEMENTS = {'STREAM_ANNOUNCE', 'STREAM_WITHDRAW'}
NEIGHBOR = re.compile(r' Neighbor(Up|Down)\[session=Session\[nodeId=([^,]+), instanceId=([^,]+), connectionId=([^,]+),')
RECEIVED = re.compile(r' Received\[session=Session\[nodeId=([^,]+), instanceId=([^,]+), connectionId=([^,]+),')
PAYLOAD = re.compile(r'\b(streamId|serverEpoch|announceSeq|subscriptionId|revision|leaseMs|grantedLeaseMs|code|relatedType)=([^,\] ]+)')
MESSAGE = re.compile(r'type=([A-Z_]+), requestId=([^,]+), senderId=([^,]+),')


def record(line, number):
    if line.startswith('ROUTE_SWITCH '):
        fields = dict(re.findall(r'\b(\w+)=([^ ]+)', line))
        return dict(fields, type='ROUTE_SWITCH', streamId=fields['stream'], line=number)
    if event := NEIGHBOR.search(line):
        action, peer, instance, session = event.groups()
        reason = re.search(r'\breason=([A-Z_]+)', line)
        return {'type': 'Neighbor' + action, 'peer': peer, 'instance': instance,
                'session': session, 'reason': reason[1] if reason else None, 'line': number}
    event = RECEIVED.search(line)
    msg = MESSAGE.search(line)
    if event and msg and msg[1] in ACK_TYPES | ANNOUNCEMENTS:
        peer, instance, session = event.groups()
        kind, request, sender = msg.groups()
        if peer != sender:
            raise ValueError(f'Unexpected peer/sender at line {number}')
        fields = dict(PAYLOAD.findall(line))
        path = re.search(r'\b(?:expectedPath|path)=\[([^\]]+)\]', line)
        return dict(fields, type=kind, request=request, peer=peer, instance=instance, session=session,
                    path=path[1].split(', ') if path else None, line=number)
    return None


class Evidence:
    def __init__(self, trial):
        archived = HERE.parent / 'test-01/runs' / trial
        self.original = REPO / (archived / 'original-directory.txt').read_text().strip()
        self.report = json.loads((self.original / 'run/report.json').read_text())
        self.timeline = json.loads((self.original / 'run/timeline.json').read_text())
        self.lines, self.events, self.video, self.wire = {}, {}, {}, {}
        self.requests = defaultdict(list)
        for file in sorted((self.original / 'run/logs').glob('*.log')):
            if file.stem not in PROFILE['nodes']:
                continue
            node = file.stem
            self.lines[node] = file.read_text().splitlines()
            self.video[node] = [(n, legacy.video(line)) for n, line in enumerate(self.lines[node], 1)
                                if line.startswith('VIDEO ')]
            events = [event for n, line in enumerate(self.lines[node], 1)
                      if (event := record(line, n)) is not None]
            self.events[node] = events
            for event in events:
                if event['type'] in ACK_TYPES:
                    self.requests[event['request']].append({'observer': node, **event})

    def node_proof(self, node, event):
        linked = [row for row in self.requests[event.get('request')]
                  if row['observer'] != node and row['peer'] == node
                  and row['type'] in {'ACTIVATE', 'SUBSCRIPTION_RENEW', 'DEACTIVATE'}]
        return dict(event, correlated_request=linked) if linked else event

    def selected_events(self, node, stream, start=0, stop=float('inf')):
        events = []
        for event in self.events[node]:
            if not start < event['line'] < stop:
                continue
            proof = self.node_proof(node, event)
            if (event.get('streamId') == stream or event['type'].startswith('Neighbor')
                    or any(row.get('streamId') == stream for row in proof.get('correlated_request', []))):
                events.append(proof)
        return events

    def anchors(self, phase, node):
        wanted = self.timeline[phase][node]
        observed = self.video[node]
        if not wanted:
            return []
        length = len(wanted)
        indexes = [i for i in range(len(observed) - length + 1)
                   if all(observed[i + j][1] == sample['video'] for j, sample in enumerate(wanted))]
        if len(indexes) != 1:
            raise ValueError(f'Ambiguous VIDEO alignment: {phase}/{node}, candidates={indexes}')
        return [dict(point, line=observed[indexes[0] + j][0]) for j, point in enumerate(wanted)]

    def packets(self, edge):
        if edge not in self.wire:
            senders, target = (RELAYS, edge) if edge in CLIENTS else ((edge.split('-')[0],), edge.split('-')[1])
            tuples = {wire_tuple(PROFILE['nodes'], sender, target): sender for sender in senders}
            self.wire[edge] = oracle.read_packets(self.original / 'run/captures' / (edge + '.pcap'), tuples)
        return self.wire[edge]

    def stream_wire(self, node, origin, stream, epoch, start, end):
        result = {}
        for edge in (origin + '-R1', 'R1-R2', 'R1-R3', node):
            frames = oracle.complete_frames(self.packets(edge), start, end, stream, epoch)
            result[edge] = dict(Counter(sender for sender, _ in frames))
        return result

    def authority(self, phase, node, stream, origin):
        series = self.anchors(phase, node)
        if not series:
            return []
        epoch = next((p['video']['epoch'] for p in series if p['video']['epoch'] != 'NONE'), None)
        left = self.report['windows'][phase][0]
        if epoch is None and phase == 'post':
            epoch = next(p['video']['epoch'] for p in self.anchors('steady', node) if p['video']['epoch'] != 'NONE')
        episodes = []
        i = 0
        while i < len(series):
            if series[i]['video']['authorityValid']:
                i += 1
                continue
            j = i + 1
            while j < len(series) and not series[j]['video']['authorityValid']:
                j += 1
            prior = series[i - 1] if i else None
            if prior is None and phase == 'post':
                previous = self.anchors('steady', node)[-1]
                prior = previous if previous['video']['authorityValid'] else None
            resume = series[j] if j < len(series) else None
            lo = prior['line'] if prior else series[i]['line']
            hi = resume['line'] if resume else series[j - 1]['line']
            begin = max(left, prior['at_ns']) if prior else series[i]['at_ns']
            end = resume['at_ns'] if resume else series[j - 1]['at_ns']
            relevant = self.selected_events(node, stream, lo, hi)
            before = self.selected_events(node, stream, stop=series[i]['line'])
            after = self.selected_events(node, stream, start=series[j - 1]['line'])
            sessions = [event for event in self.events[node] if event['type'].startswith('Neighbor')]
            by_peer = {}
            for relay in RELAYS:
                candidates = [e for e in before if e['type'] in ANNOUNCEMENTS and e['peer'] == relay]
                by_peer[relay] = candidates[-4:]
            episodes.append({
                'trial': self.report['case'], 'window': phase, 'client': node, 'stream': stream, 'origin': origin,
                'first_loss_from_window_s': (series[i]['at_ns'] - left) / NS,
                'last_valid': prior, 'loss_samples': series[i:j], 'first_recovered': resume,
                'local_events_between_samples': relevant, 'sessions_log': sessions,
                'last_ack': next((e for e in reversed(before) if e['type'] == 'ACTIVATE_ACK'), None),
                'first_later_ack': next((e for e in after if e['type'] == 'ACTIVATE_ACK'), None),
                'prior_announcements_by_peer': by_peer,
                'complete_frames_by_observer': self.stream_wire(node, origin, stream, epoch, begin, end),
            })
            i = j
        return episodes


def duplicates(e):
    start, stop = e.report['windows']['steady']
    stream = ID['A']
    epoch = e.report['clients']['C3']['identity'][1]
    wire = {edge: oracle.audit_window(e.packets(edge), start, stop, stream, epoch)
            for edge in ('S1-R1', 'R1-R2', 'R1-R3', 'C3')}
    stable = {name: data[0] for name, data in wire.items()}
    keys = sorted(key for key, values in stable['C3'].items() if len(values) > 1)
    expected = e.report['sharing']['five']['links']['C3']['branch_duplicates']
    assert keys == sorted(tuple(row['key']) for row in expected)
    video = e.anchors('steady', 'C3')
    stamp = [v['at_ns'] for v in video]
    switches = [ev for ev in e.events['C3'] if ev['type'] == 'ROUTE_SWITCH' and ev['streamId'] == stream]
    rows = []
    ancestors = Counter()
    for key in keys:
        src = stable['S1-R1'].get(key, [])
        mid = {r: stable['R1-' + r].get(key, []) for r in RELAYS}
        dst = {p.sender: p for p in stable['C3'][key]}
        assert set(dst) == set(RELAYS) and len(stable['C3'][key]) == 2
        ancestors[(len(src), len(mid['R2']), len(mid['R3']))] += 1
        ordered = bool(src) and all(mid[r] and oracle.same_packet(dst[r], src[0])
                  and oracle.same_packet(dst[r], mid[r][0])
                  and src[0].at_ns <= mid[r][0].at_ns <= dst[r].at_ns for r in RELAYS)
        first = min(p.at_ns for p in dst.values())
        last = max(p.at_ns for p in dst.values())
        lo = bisect.bisect_right(stamp, first) - 1
        hi = bisect.bisect_left(stamp, last)
        before = video[lo] if lo >= 0 else None
        after = video[hi] if hi < len(video) else None
        events = e.selected_events('C3', stream, before['line'] if before else 0,
                                   after['line'] if after else float('inf'))
        rows.append({'stream': key[0], 'epoch': key[1], 'sequence': key[2], 'fragment': key[3],
                     'S1-R1_ns': src[0].at_ns if src else None,
                     'R1-R2_ns': mid['R2'][0].at_ns if mid['R2'] else None,
                     'R1-R3_ns': mid['R3'][0].at_ns if mid['R3'] else None,
                     'R2-C3_ns': dst['R2'].at_ns, 'R3-C3_ns': dst['R3'].at_ns,
                     'ordered_equal_payload': ordered,
                     'before_video_line': before['line'] if before else None,
                     'after_video_line': after['line'] if after else None,
                     'before_grant': before['video']['grantRevision'] if before else None,
                     'after_grant': after['video']['grantRevision'] if after else None,
                     'ack_lines': ' '.join(str(ev['line']) for ev in events if ev['type'] == 'ACTIVATE_ACK'),
                     'error_lines': ' '.join(str(ev['line']) for ev in events if ev['type'] == 'ERROR')})
    control = [e.node_proof('C3', ev) for ev in e.events['C3'] if ev['type'].startswith('Neighbor')
               or ev['type'] == 'ERROR' or (ev['type'] == 'ACTIVATE_ACK' and ev.get('streamId') == stream)]
    return rows, {'window_ns': [start, stop],
                  'ancestors_counts': [{'S1-R1': a, 'R1-R2': b, 'R1-R3': c, 'keys': n}
                                       for (a, b, c), n in sorted(ancestors.items())],
                  'ordered_equal_payload_keys': sum(row['ordered_equal_payload'] for row in rows),
                  'route_switch_events': switches, 'acks_errors_and_sessions': control}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir()
    sharing = Evidence('C3.2-r1')
    rows, summary = duplicates(sharing)
    with (args.output / 'C3.2-duplicates.csv').open('w', newline='') as target:
        writer = DictWriter(target, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    report = {}
    for trial in ('C3.1-r1', 'C3.1-r2', 'C3.1-r3', 'C3.4-r1'):
        e = Evidence(trial)
        report[trial] = {
            'losses': [episode for phase in e.timeline for client, alias in MIX.items()
                       for episode in e.authority(phase, client, ID[alias], PROFILE['streams'][alias]['origin'])],
            'source_and_trunk_sessions': {node: [event for event in e.events[node]
                                                if event['type'].startswith('Neighbor')]
                                           for node in ('S1', 'S2', 'R1', 'R2', 'R3')},
        }
    for name, value in (('C3.2-control.json', summary), ('authority-episodes.json', report)):
        (args.output / name).write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')


if __name__ == '__main__':
    main()
