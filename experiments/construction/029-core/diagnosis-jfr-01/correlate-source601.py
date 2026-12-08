#!/usr/bin/env python3
"""Compare the source-only JFR recording with the two diagnostic PCAPs."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime
import hashlib
import importlib.util
import json
from pathlib import Path
import re

EVENTS = {'ott.ProducerFrame601': 'producer', 'ott.ForwarderFrame601': 'forwarder',
          'ott.UdpSend601': 'udp', 'ott.UdpCache601': 'cache'}


def records(parser, path, run):
    frames = defaultdict(lambda: defaultdict(list))
    for timestamp, link, wire in parser.pcap(path):
        endpoints, datagram = parser.udp_payload(link, wire)
        if endpoints != parser.LINKS['SR'][2:]:
            raise ValueError(f'Unexpected endpoint in {path.name}')
        stream, epoch, sequence, index, count, _, _ = parser.ott(datagram)
        if (stream, epoch) != (run['stream_id'], run['epoch']):
            raise ValueError(f'Unexpected stream or epoch in {path.name}')
        if 598 <= sequence <= 604:
            frames[sequence][index].append({'timestamp_ns': timestamp, 'bytes': len(datagram),
                                            'fragments': count, 'sha256': hashlib.sha256(datagram).hexdigest()})
    return frames


def utc_nanos(value):
    match = re.fullmatch(r'(.+?)(?:\.(\d{1,9}))?(Z|[+-]\d\d:\d\d)', value)
    base, fraction, zone = match.groups()
    seconds = int(datetime.fromisoformat(base + ('+00:00' if zone == 'Z' else zone)).timestamp())
    return seconds * 10**9 + int((fraction or '').ljust(9, '0'))


def correlate(parser, path, event_path):
    run = json.loads((path / 'manifest.json').read_text())
    diagnostic = json.loads((path / 'diagnostic.json').read_text())
    recorded = json.loads(event_path.read_text())['recording']['events']
    source, ingress = (records(parser, path / 'captures' / f'{name}.pcap', run) for name in ('S-out', 'SR'))
    events = defaultdict(lambda: defaultdict(list))
    problems = []
    caches = []
    clock_offsets = []
    for event in recorded:
        event_type = event['type']
        if event_type == 'jdk.DataLoss':
            problems.append('JFR reported data loss')
        if event_type not in EVENTS:
            continue
        row = dict(event['values'])
        row.pop('eventThread', None)
        row.pop('stackTrace', None)
        row['utc_ns'] = utc_nanos(row['startTime'])
        if event_type == 'ott.UdpCache601':
            caches.append(row)
        else:
            if (row['streamId'], row['serverEpoch']) != (run['stream_id'], run['epoch']):
                problems.append('JFR stream/epoch mismatch')
            events[row['frameSeq']][EVENTS[event_type]].append(row)
        clock_offsets.append(row['utc_ns'] - row['monoNanos'])

    clock_points = [row['wall_ns'] - row['mono_ns'] for row in run['clock_samples']]
    if not clock_offsets or max(clock_offsets + clock_points) - min(clock_offsets + clock_points) > 5_000_000:
        problems.append('JFR/PCAP clock mapping exceeded the approved 5ms tolerance')
    for observer, observation in diagnostic['observations'].items():
        if observation.get('statistics_raw', [])[-1:] != ['0 packets dropped by kernel']:
            problems.append(f'{observer}: missing/positive kernel drop observation')
        if observation.get('cleanup', {}).get('wrapper_exit') != 0:
            problems.append(f'{observer}: capture did not close normally')
    relay_connection = set()
    for seq in (600, 602):
        frame = events[seq]
        counters = Counter(v['decision'] for v in frame['producer'])
        forwarder = Counter(v['decision'] for v in frame['forwarder'])
        udps = {v['fragmentIndex']: v for v in frame['udp']}
        if (counters != {'ASSIGNED': 1, 'ADMITTED': 1} or not udps
                or len(udps) != len(frame['udp']) or forwarder['LOCAL_ADMITTED'] != 1
                or forwarder['FRAGMENT_READY'] != len(udps) or forwarder['EGRESS_QUEUED'] != len(udps)
                or forwarder['SEND_OK'] != len(udps)):
            problems.append(f'{seq}: incomplete positive control at producer, forwarder or UDP')
            continue
        relay_connection.update(v['connectionId'] for v in udps.values())
        if set(udps) != set(range(len(udps))) or set(udps) != source[seq].keys() or set(udps) != ingress[seq].keys():
            problems.append(f'{seq}: inconsistent fragment index coverage')
            continue
        for i, trace in udps.items():
            src, dst = source[seq][i], ingress[seq][i]
            if (len(src) != 1 or len(dst) != 1 or src[0]['sha256'] != dst[0]['sha256']
                    or src[0]['bytes'] != trace['bytes'] or trace['lastChannelBytes'] != trace['bytes']
                    or trace['fragmentCount'] != len(udps) or trace['calls'] != 1
                    or trace['decision'] != 'DATAGRAM_SENT' or trace['cacheDecision'] != 'CACHE_FRESH'):
                problems.append(f'{seq}/{i}: JFR and diagnostic PCAPs disagree')
    if len(relay_connection) != 1:
        problems.append('Positive controls do not identify one R connection')

    frame = events[601]
    records_601 = frame['udp']
    assigned = [x for x in frame['producer'] if x['decision'] == 'ASSIGNED']
    forwarder = Counter(x['decision'] for x in frame['forwarder'])
    expected = (assigned[0]['frameLength'] + 1135) // 1136 if len(assigned) == 1 else None
    status = 'INCONCLUSIVE'
    expired = [row for row in records_601 if row['cacheDecision'] == 'CACHE_EXPIRED'
               and row['decision'] == 'NO_ADDRESS' and row['calls'] == 0
               and row['cacheObservedNanos'] >= row['cacheExpiresNanos'] > 0
               and row['lastChannelBytes'] == -1 and row['connectionId'] in relay_connection]
    renewed = False
    if expired:
        renewal = max(row['cacheObservedNanos'] for row in expired)
        fresh = min((row['cacheObservedNanos'] for row in events[602]['udp']), default=0)
        renewed = any(row['decision'] == 'CACHE_PUBLISHED' and renewal < row['monoNanos'] <= fresh
                      and row['expiresNanos'] > fresh for row in caches)
    if source[601] or ingress[601]:
        problems.append('The full absence of 601 did not recur in the instrumented interval')
    elif (not problems and expected and len(expired) == expected == len(records_601)
          and {row['fragmentIndex'] for row in expired} == set(range(expected))
          and all(row['fragmentCount'] == expected for row in expired)
          and Counter(row['decision'] for row in frame['producer']) == {'ASSIGNED': 1, 'ADMITTED': 1}
          and forwarder['LOCAL_ADMITTED'] == 1 and forwarder['EGRESS_QUEUED'] == expected
          and forwarder['SEND_FAILED'] == expected and renewed):
        status = 'REPRODUCED_CACHE_EXPIRY_BEFORE_UDP'
    elif not problems:
        problems.append('601 absent, but no complete source-to-cache causal chain was established')

    return {'status': status, 'scope': 'separate diagnostic; no V-025-B acceptance',
            'run_id': run['run_id'], 'server_epoch': run['epoch'], 'problems': problems,
            'clock_offset_spread_ns': max(clock_offsets + clock_points) - min(clock_offsets + clock_points),
            'event_count': len(recorded), 'source_to_R_connection': sorted(relay_connection),
            'expected_fragments_601': expected, 'expired_before_udp_601': len(expired),
            'cache_publication_before_602': renewed, 'cache_events': caches,
            'frames': {seq: {'producer': events[seq]['producer'], 'forwarder': events[seq]['forwarder'],
                             'udp': events[seq]['udp'], 'S-out': source[seq], 'R-in': ingress[seq]}
                       for seq in range(598, 605)}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run', type=Path)
    parser.add_argument('events', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    analyzer = Path(__file__).resolve().parents[3] / 'scenario-1/tools/analyze-captures.py'
    module = importlib.util.spec_from_file_location('capture_analysis', analyzer)
    capture = importlib.util.module_from_spec(module)
    module.loader.exec_module(capture)
    result = correlate(capture, args.run, args.events)
    with args.output.open('x') as out:
        json.dump(result, out, indent=2)
        out.write('\n')
    print(result['status'], result['problems'])


if __name__ == '__main__':
    main()
