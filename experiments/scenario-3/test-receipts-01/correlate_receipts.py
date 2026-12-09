"""Cross-check sidecar observations with PCAPs and raw V-027 records."""
import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
from csv import DictWriter
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / 'test-correlation-01'))

from correlate import ACK_TYPES, ANNOUNCEMENTS, record
import oracles as O
from support import CLIENTS, MIX, NS, RELAYS, legacy, manifest, wire_tuple

PROFILE = manifest()
ID = {name: row['id'] for name, row in PROFILE['streams'].items()}


class Observation:
    def __init__(self, path):
        self.path = path
        root = path / 'run'
        self.report = json.loads((root / 'report.json').read_text())
        self.timeline = json.loads((root / 'timeline.json').read_text())
        self.messages = defaultdict(list)
        self.wire = {}
        self.rows = defaultdict(list)
        self.requests = defaultdict(list)
        self.video = defaultdict(list)
        with (root / 'log-receipts.jsonl').open() as receipts:
            for line in receipts:
                row = json.loads(line)
                node = row['node']
                self.rows[node].append(row)
                index = len(self.rows[node])
                text = row['line'].rstrip()
                times = {'utc_ns': row['utc_ns'], 'mono_ns': row['mono_ns']}
                if text.startswith('VIDEO '):
                    self.video[node].append((legacy.video(text), index, times))
                if parsed := record(text, index):
                    event = dict(parsed, **times)
                    self.messages[node].append(event)
                    if parsed['type'] in ACK_TYPES:
                        self.requests[parsed['request']].append({'observer': node, **event})
        for node, rows in self.rows.items():
            raw = (root / 'logs' / (node + '.log')).read_bytes()
            assert raw == ''.join(row['line'] for row in rows).encode(), node
            assert all(a['mono_ns'] <= b['mono_ns'] for a, b in zip(rows, rows[1:])), node
        expected = {p.stem for p in (root / 'logs').glob('*.log') if p.stem in PROFILE['nodes']}
        info = self.report['log_receipts']
        assert set(self.rows) == expected
        assert info['error'] is None and info['rows'] == sum(map(len, self.rows.values()))

    def describe(self):
        offsets = [row['utc_ns'] - row['mono_ns'] for rows in self.rows.values() for row in rows]
        return {'observed_lines_by_node': {node: len(rows) for node, rows in sorted(self.rows.items())},
                'clock_offset_range_ns': max(offsets) - min(offsets),
                'raw_logs_match': True, 'status': self.report['status'], 'errors': self.report['errors']}

    def packets(self, edge):
        if edge not in self.wire:
            senders, target = (RELAYS, edge) if edge in CLIENTS else ((edge.split('-')[0],), edge.split('-')[1])
            tuples = {wire_tuple(PROFILE['nodes'], sender, target): sender for sender in senders}
            self.wire[edge] = O.read_packets(self.path / 'run/captures' / (edge + '.pcap'), tuples)
        return self.wire[edge]

    def annotated(self, node, event):
        linked = [row for row in self.requests[event.get('request')]
                  if row['observer'] == event.get('peer') and row['peer'] == node
                  and row['type'] in {'ACTIVATE', 'DEACTIVATE', 'SUBSCRIPTION_RENEW'}]
        return dict(event, correlated_request=linked) if linked else event

    def anchor(self, node, sample):
        if sample is None:
            return None
        found = [(index, times) for state, index, times in self.video[node]
                 if state == sample['video'] and 0 <= sample['at_ns'] - times['utc_ns'] < NS]
        assert found, (node, sample)
        index, timing = max(found, key=lambda match: match[1]['utc_ns'])
        return dict(sample, line=index, receipt=timing)

    def relevant(self, node, stream):
        matched = []
        for event in self.messages[node]:
            item = self.annotated(node, event)
            if (event['type'].startswith('Neighbor') or event.get('streamId') == stream
                    or any(row.get('streamId') == stream for row in item.get('correlated_request', []))):
                matched.append(item)
        return matched

    def authority(self, window, node, alias):
        entries = self.timeline[window][node]
        stream = ID[alias]
        origin = PROFILE['streams'][alias]['origin']
        epoch = next((p['video']['epoch'] for p in self.timeline.get('steady', {}).get(node, [])
                      if p['video']['epoch'] != 'NONE'), None)
        if epoch is None:
            return []
        events = self.relevant(node, stream)
        result = []
        i = 0
        while i < len(entries):
            if entries[i]['video']['authorityValid']:
                i += 1
                continue
            j = i + 1
            while j < len(entries) and not entries[j]['video']['authorityValid']:
                j += 1
            before = self.anchor(node, entries[i - 1] if i else None)
            lost = [self.anchor(node, point) for point in entries[i:j]]
            back = self.anchor(node, entries[j] if j < len(entries) else None)
            window_start = self.report['windows'][window][0]
            start = before['receipt']['utc_ns'] if before else window_start
            stop = (back or lost[-1])['receipt']['utc_ns']
            proof = [item for item in events if start <= item['utc_ns'] <= stop]
            last_loss = lost[0]['receipt']['utc_ns']
            preceding = [item for item in events if item['utc_ns'] < last_loss]
            subsequent = [item for item in events if item['utc_ns'] >= last_loss]
            timeline = {
                'window': window, 'node': node, 'alias': alias, 'origin': origin,
                'lost_relative_s': (last_loss - window_start) / NS, 'before': before, 'loss': lost,
                'resumed': back, 'local_events': proof,
                'sessions': [item for item in events if item['type'].startswith('Neighbor')],
                'closest_announcements': {peer: [e for e in preceding if e['type'] in ANNOUNCEMENTS
                                                  and e['peer'] == peer][-4:] for peer in RELAYS},
                'last_ack': next((e for e in reversed(preceding) if e['type'] == 'ACTIVATE_ACK'), None),
                'next_ack': next((e for e in subsequent if e['type'] == 'ACTIVATE_ACK'), None),
                'wire_frames_per_edge': {edge: dict(Counter(sender for sender, _ in O.complete_frames(
                    self.packets(edge), start, stop, stream, epoch))) for edge in
                    (origin + '-R1', 'R1-R2', 'R1-R3', node)},
            }
            result.append(timeline)
            i = j
        return result

    def sharing(self, output):
        stream = ID['A']
        all_reports = []
        csv_rows = []
        for label, phase in (('one', 'one'), ('five', 'steady')):
            if label not in self.report.get('sharing', {}):
                continue
            start, end = self.report['windows'][phase]
            epoch = self.report['clients']['C1']['identity'][1]
            upstream = {name: O.audit_window(self.packets(name), start, end, stream, epoch)[0]
                        for name in ('S1-R1', 'R1-R2', 'R1-R3')}
            for node, link in self.report['sharing'][label]['links'].items():
                if node not in CLIENTS:
                    continue
                groups = O.audit_window(self.packets(node), start, end, stream, epoch)[0]
                keys = [tuple(item['key']) for item in link['branch_duplicates']]
                assert set(keys) == {key for key, copies in groups.items() if len(copies) > 1}
                events = self.relevant(node, stream)
                acks = {peer: [item for item in events if item['type'] == 'ACTIVATE_ACK' and item['peer'] == peer]
                        for peer in RELAYS}
                ack_times = {peer: [e['utc_ns'] for e in acks[peer]] for peer in RELAYS}
                matched = 0
                related = {}
                packet_start, packet_end = None, None
                for key in keys:
                    copies = groups[key]
                    trunk = upstream['S1-R1'].get(key, [])
                    by_relay = {r: upstream['R1-' + r].get(key, []) for r in RELAYS}
                    exact = len(trunk) == 1 and all(any(
                        O.same_packet(packet, observed) and trunk[0].at_ns <= observed.at_ns <= packet.at_ns
                        for observed in by_relay[packet.sender])
                        and O.same_packet(packet, trunk[0]) for packet in copies)
                    matched += bool(exact)
                    for packet in copies:
                        relay = packet.sender
                        timestamp = packet.at_ns
                        packet_start = timestamp if packet_start is None else min(packet_start, timestamp)
                        packet_end = timestamp if packet_end is None else max(packet_end, timestamp)
                        idx = bisect_right(ack_times[relay], timestamp)
                        earlier = acks[relay][idx - 1] if idx else None
                        later = acks[relay][idx] if idx < len(acks[relay]) else None
                        for item in (earlier, later):
                            if item is not None:
                                related[item['line']] = item
                        csv_rows.append({'window': label, 'node': node, 'uuid': key[0], 'epoch': key[1],
                                         'sequence': key[2], 'fragment': key[3], 'sender': relay,
                                         'client_pcap_utc_ns': timestamp,
                                         'trunk_pcap_utc_ns': trunk[0].at_ns if trunk else None,
                                         'relay_pcap_utc_ns': by_relay[relay][0].at_ns if by_relay[relay] else None,
                                         'prior_ack_utc_ns': earlier['utc_ns'] if earlier else None,
                                         'prior_ack_mono_ns': earlier['mono_ns'] if earlier else None,
                                         'prior_ack_request': earlier['request'] if earlier else None,
                                         'prior_ack_session': earlier['session'] if earlier else None,
                                         'next_ack_utc_ns': later['utc_ns'] if later else None,
                                         'next_ack_mono_ns': later['mono_ns'] if later else None,
                                         'next_ack_request': later['request'] if later else None,
                                         'next_ack_session': later['session'] if later else None,
                                         'unique_trunk_and_matching_route': exact})
                details = [item for item in events if item['line'] in related or item['type'].startswith('Neighbor')]
                all_reports.append({'window': label, 'node': node, 'duplicate_keys': len(keys),
                                    'with_branch_and_trunk_match': matched, 'pcap_interval_ns': [packet_start, packet_end],
                                    'relative_interval_s': [(stamp - start) / NS if stamp else None
                                                            for stamp in (packet_start, packet_end)],
                                    'sessions_and_acks': details})
        if csv_rows:
            with (output / 'duplicates.csv').open('w', newline='') as target:
                writer = DictWriter(target, fieldnames=list(csv_rows[0]))
                writer.writeheader()
                writer.writerows(csv_rows)
        return all_reports


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('runtime', type=Path, nargs='+')
    args = parser.parse_args()
    args.output.mkdir()
    packages = {}
    for instance in args.runtime:
        observed = Observation(instance)
        case = observed.report['case']
        summary = observed.describe()
        if case == 'C3.2':
            summary['duplicates'] = observed.sharing(args.output)
        if case in ('C3.1', 'C3.4'):
            summary['authority'] = [episode for stage in observed.timeline for node, alias in MIX.items()
                                    for episode in observed.authority(stage, node, alias)]
            summary['source_and_trunk_sessions'] = {node: [ev for ev in observed.messages[node]
                                                           if ev['type'].startswith('Neighbor')]
                                                    for node in ('S1', 'S2', 'R1', 'R2', 'R3')}
            summary['cut'] = [e for e in observed.report['events'] if e['stage'].startswith('cut')]
        packages[case] = summary
    (args.output / 'correlation.json').write_text(json.dumps(packages, ensure_ascii=False, indent=2) + '\n')


if __name__ == '__main__':
    main()
