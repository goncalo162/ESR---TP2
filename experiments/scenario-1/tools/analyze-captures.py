#!/usr/bin/env python3
"""Bounded, offline V-025-B analysis. PCAP counters are not application counters."""
import argparse
import csv
import datetime
import hashlib
import io
import json
import os
import platform
from pathlib import Path
import sqlite3
import struct
import tempfile
import uuid

LINKS = {
    'SR': ('eth0', 'in', '10.0.0.20', 5101, '10.0.0.1', 5301),
    'RC1': ('eth2', 'out', '10.0.0.1', 5301, '10.0.2.20', 5401),
    'RC2': ('eth1', 'out', '10.0.0.1', 5301, '10.0.1.20', 5501),
}
METRICS_HEADER = ['run_id', 'sample_time_utc', 'elapsed_ms', 'node_id', 'stream_id',
                  'direction', 'neighbor_id', 'metric_name', 'metric_value', 'unit']
MAX_RECORDS = 1000000
MAX_PCAP = 128 * 1024 * 1024
MAX_MANIFEST = 1024 * 1024


class InvalidCapture(ValueError):
    pass


def bounded_json(path):
    if path.stat().st_size > MAX_MANIFEST:
        raise InvalidCapture('Manifest/input exceeds 1MiB')
    return json.loads(path.read_text(encoding='utf-8'))


def within(root, name):
    p = (root / name).resolve()
    if root != p and root not in p.parents:
        raise InvalidCapture('Input/output escapes run directory')
    return p


def sha256(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for data in iter(lambda: f.read(1024 * 1024), b''):
            h.update(data)
    return h.hexdigest()


def pcap(path):
    """Classic micro/nanosecond PCAP; unknown containers/linktypes fail closed."""
    if path.stat().st_size > MAX_PCAP:
        raise InvalidCapture('PCAP exceeds 128MiB')
    formats = {b'\xd4\xc3\xb2\xa1': ('<', 1000), b'\xa1\xb2\xc3\xd4': ('>', 1000),
               b'\x4d\x3c\xb2\xa1': ('<', 1), b'\xa1\xb2\x3c\x4d': ('>', 1)}
    with path.open('rb') as f:
        h = f.read(24)
        if len(h) != 24 or h[:4] not in formats:
            raise InvalidCapture('Missing/unsupported PCAP header (PCAPNG not accepted)')
        endian, multiplier = formats[h[:4]]
        major, minor, _, _, snap, link = struct.unpack(endian + 'HHiIII', h[4:])
        if (major, minor) != (2, 4) or snap < 1280 or snap > 1048576:
            raise InvalidCapture('Unsupported PCAP version/snaplen')
        if link not in (1, 113, 276, 101):
            raise InvalidCapture('Unsupported linktype ' + str(link))
        for _ in range(MAX_RECORDS + 1):
            header = f.read(16)
            if not header:
                return
            if len(header) != 16:
                raise InvalidCapture('Truncated record header')
            sec, fraction, size, wire = struct.unpack(endian + 'IIII', header)
            if size != wire or size > min(snap, 65536) or size == 0:
                raise InvalidCapture('Truncated/oversized capture record')
            if fraction >= 1000000000 // multiplier:
                raise InvalidCapture('Invalid timestamp fraction')
            data = f.read(size)
            if len(data) != size:
                raise InvalidCapture('Truncated record bytes')
            yield sec * 1000000000 + fraction * multiplier, link, data
        raise InvalidCapture('Record limit exceeded')


def udp_payload(link, data):
    if link == 1:
        if len(data) < 14:
            raise InvalidCapture('Short Ethernet')
        proto, offset = struct.unpack_from('!H', data, 12)[0], 14
        for _ in range(2):
            if proto not in (0x8100, 0x88a8):
                break
            if len(data) < offset + 4:
                raise InvalidCapture('Short VLAN')
            proto = struct.unpack_from('!H', data, offset + 2)[0]
            offset += 4
    elif link == 113:
        if len(data) < 16:
            raise InvalidCapture('Short SLL')
        proto, offset = struct.unpack_from('!H', data, 14)[0], 16
    elif link == 276:
        if len(data) < 20:
            raise InvalidCapture('Short SLL2')
        proto, offset = struct.unpack_from('!H', data, 0)[0], 20
    else:
        proto, offset = 0x800, 0
    if proto != 0x800:
        raise InvalidCapture('Unexpected non-IPv4 record in canonical capture')
    ip = data[offset:]
    if len(ip) < 20 or ip[0] >> 4 != 4:
        raise InvalidCapture('Short/invalid IPv4')
    ihl = (ip[0] & 15) * 4
    total, flags = struct.unpack_from('!HH', ip, 2)[0], struct.unpack_from('!H', ip, 6)[0]
    if ihl < 20 or total < ihl + 8 or total > len(ip) or ip[9] != 17:
        raise InvalidCapture('Invalid IP/UDP lengths or protocol')
    if flags & 0x3fff:
        raise InvalidCapture('Unexpected IP fragmentation')
    src = '.'.join(map(str, ip[12:16]))
    dst = '.'.join(map(str, ip[16:20]))
    sport, dport, length = struct.unpack_from('!HHH', ip, ihl)
    if length != total - ihl or length < 8:
        raise InvalidCapture('UDP/IP length mismatch')
    return (src, sport, dst, dport), ip[ihl + 8:total]


def ott(data):
    if not 65 <= len(data) <= 1200:
        raise ValueError('OTT1 datagram length')
    if data[:8] != b'OTT1\x01\x00\x00\x40':
        raise ValueError('OTT1 magic/version/flags/header')
    stream, epoch = str(uuid.UUID(bytes=data[8:24])), str(uuid.UUID(bytes=data[24:40]))
    seq, media, length, index, count = struct.unpack_from('!qqIHH', data, 40)
    if seq < 0 or media < 0 or not 1 <= length <= 2097152:
        raise ValueError('OTT1 sequence/time/frame length')
    expected_count = (length + 1135) // 1136
    if count != expected_count or not 1 <= count <= 1847 or index >= count:
        raise ValueError('OTT1 fragment count/index')
    expected_length = min(1136, length - index * 1136)
    if len(data) != 64 + expected_length:
        raise ValueError('OTT1 fragment payload length')
    return stream, epoch, seq, index, count, length, media


def utc(ns):
    return datetime.datetime.fromtimestamp(ns / 1e9, datetime.timezone.utc).isoformat()


def analyze(root, output=None):
    root = Path(root).resolve()
    output = Path(output).resolve() if output else root
    output.mkdir(parents=True, exist_ok=True)
    if any((output / name).exists() for name in
           ('analysis.json', 'report.md', 'normalized.csv', 'key-counts.csv')):
        raise InvalidCapture('Fresh analysis output required;preserve prior results')
    m = bounded_json(root / 'manifest.json')
    result = {'status': 'INCONCLUSIVE', 'scope': 'V-025-B capture analysis,not human/Test approval',
              'counter_source': 'PCAP-derived,not independent application counters',
              'run_id': m['run_id'], 'errors': [], 'error_count': 0, 'windows': [], 'stops': [],
              'metrics_rows': [], 'capture_sha256': {}, 'excluded_diagnostics': []}

    def problem(message):
        result['error_count'] += 1
        if len(result['errors']) < 100:
            result['errors'].append(str(message))

    valid = True
    captures = {}
    for c in m.get('captures', []):
        if c.get('role') == 'diagnostic':
            result['excluded_diagnostics'].append(c['file'])
            continue
        name = c['observer']
        if name not in LINKS or name in captures:
            problem('Duplicate/unknown canonical observer'); valid = False; continue
        captures[name] = c
        stats = c.get('statistics', {})
        if (any(type(stats.get(k)) is not int or stats[k] != 0
                for k in ('kernel_dropped', 'interface_dropped'))
                or type(stats.get('written')) is not int
                or c.get('exit_code') != 0 or not c.get('ready_ns')):
            problem(name + ': unknown/nonzero drops,readiness or capture failure'); valid = False
        if (c.get('interface'), c.get('direction')) != LINKS[name][:2]:
            problem(name + ': interface/direction mismatch'); valid = False
    if set(captures) != set(LINKS):
        problem('Exactly three canonical captures required'); valid = False
    windows = m.get('windows', [])
    if len(windows) > 3 or len(captures) > 3:
        raise InvalidCapture('Window/observer resource limit')
    if [(w.get('name'), w.get('active')) for w in windows] != [
            ('W1', ['C1']), ('W2', ['C1', 'C2']), ('W3', ['C2'])]:
        problem('Expected W1/W2/W3 in fixed order'); valid = False
    previous_end = 0
    for w in windows:
        if w['end_ns'] - w['start_ns'] != 60000000000 or w['start_ns'] < previous_end:
            problem('Windows must be disjoint fixed60s'); valid = False
        previous_end = w['end_ns']
        for name, c in captures.items():
            if c.get('ready_ns', 2**63) > w['start_ns'] or c.get('ended_ns', 0) < w['end_ns']:
                problem(name + ': window not covered by capture'); valid = False
    baseline = m.get('baseline', {})
    if (not isinstance(baseline.get('start_ns'), int) or not isinstance(baseline.get('end_ns'), int)
            or baseline['end_ns'] - baseline['start_ns'] != 10000000000):
        problem('Missing/fixed10s baseline not verified'); valid = False
    else:
        for name, c in captures.items():
            if c.get('ready_ns', 2**63) > baseline['start_ns'] or c.get('ended_ns', 0) < baseline['end_ns']:
                problem(name + ': baseline capture not covered'); valid = False
    if len(windows) == 3:
        first_stop = m.get('stops', {}).get('C1', {}).get('before_ns')
        last_stop = m.get('stops', {}).get('C2', {}).get('before_ns')
        if (not isinstance(first_stop, int) or not isinstance(last_stop, int)
                or not windows[1]['end_ns'] <= first_stop < windows[2]['start_ns']
                or last_stop < windows[2]['end_ns']):
            problem('Stop/window chronology invalid'); valid = False
    samples = m.get('clock_samples', [])
    if len(samples) < 2 or not m.get('same_clock_domain_verified'):
        problem('Missing verified capture/collector clock mapping'); valid = False
    elif max(s['wall_ns'] - s['mono_ns'] for s in samples) - min(
            s['wall_ns'] - s['mono_ns'] for s in samples) > 5000000:
        problem('Clock offset drift exceeds5ms validity tolerance'); valid = False
    if m.get('configured_loss_percent') != 0 or m.get('configured_dup_percent') != 0:
        problem('Baseline must have zero configured loss/duplication'); valid = False

    dbfile = tempfile.NamedTemporaryFile(prefix='v025-', suffix='.sqlite', dir=output, delete=False)
    dbfile.close()
    db = sqlite3.connect(dbfile.name)
    db.executescript('PRAGMA cache_size=-8192; PRAGMA temp_store=FILE; PRAGMA mmap_size=0; '
                     'PRAGMA max_page_count=131072; '
                     'CREATE TABLE p(t INTEGER,o TEXT,s INTEGER,i INTEGER,n INTEGER,l INTEGER,b INTEGER,h TEXT);')
    normalized = output / 'normalized.csv'
    try:
        with normalized.open('w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['observer', 'timestamp_ns', 'stream', 'session', 'frame', 'index',
                             'fragment_count', 'frame_length', 'datagram_bytes', 'ott_sha256'])
            records = 0
            for name, c in captures.items():
                path = within(root, c['file'])
                try:
                    if path.stat().st_size > MAX_PCAP:
                        raise InvalidCapture('PCAP exceeds128MiB before hashing/reading')
                    result['capture_sha256'][name] = sha256(path)
                    if c.get('sha256') and c['sha256'] != result['capture_sha256'][name]:
                        raise InvalidCapture('Captured file hash changed after collection')
                    for t, link, data in pcap(path):
                        records += 1
                        if records > MAX_RECORDS:
                            raise InvalidCapture('Global record limit')
                        endpoints, payload = udp_payload(link, data)
                        if endpoints != LINKS[name][2:]:
                            raise InvalidCapture('Unexpected canonical endpoint')
                        try:
                            stream, epoch, seq, index, count, length, _ = ott(payload)
                        except ValueError as ex:
                            problem(name + ': ' + str(ex)); continue
                        if stream != m['stream_id'] or epoch != m['epoch']:
                            problem(name + ': stream/epoch changed'); continue
                        digest = hashlib.sha256(payload).hexdigest()
                        db.execute('INSERT INTO p VALUES(?,?,?,?,?,?,?,?)',
                                   (t, name, seq, index, count, length, len(payload), digest))
                        writer.writerow([name, t, stream, epoch, seq, index, count, length, len(payload), digest])
                    if c.get('statistics', {}).get('written') != db.execute(
                            'SELECT COUNT(*) FROM p WHERE o=?', (name,)).fetchone()[0]:
                        problem(name + ': written count differs from valid records')
                except (InvalidCapture, OSError) as ex:
                    problem(name + ': ' + str(ex)); valid = False
        db.executescript('CREATE INDEX ix ON p(s,i,o); CREATE INDEX tx ON p(o,t);')
        db.commit()
        if baseline.get('start_ns') is not None and baseline.get('end_ns') is not None:
            count = db.execute('SELECT COUNT(*) FROM p WHERE t>=? AND t<?',
                               (baseline['start_ns'], baseline['end_ns'])).fetchone()[0]
            result['baseline_video_datagrams'] = count
            if count:
                problem('Video observed before any Play in baseline')
        metric_rows = result['metrics_rows']

        def metric(w, observer, name, value, unit):
            peer = {'SR': 'S', 'RC1': 'C1', 'RC2': 'C2'}[observer]
            metric_rows.append([m['run_id'], utc(w['end_ns']),
                                (w['end_ns'] - m['started_ns']) / 1000000, 'R', m['stream_id'],
                                'ingress' if observer == 'SR' else 'egress', peer, name, value, unit])

        with (output / 'key-counts.csv').open('w', newline='') as f:
            writer = csv.writer(f); writer.writerow(['window', 'frame', 'index', 'SR', 'RC1', 'RC2', 'different_hashes'])
            for w in windows:
                active = ['SR'] + ['R' + c for c in w['active']]
                lo, hi = db.execute('SELECT MIN(s),MAX(s) FROM p WHERE o=? AND t>=? AND t<?',
                                    ('SR', w['start_ns'] + 1000000000, w['end_ns'] - 1000000000)).fetchone()
                if lo is None or hi - lo < 3:
                    problem(w['name'] + ': no nonempty aligned frame range'); continue
                lo, hi = lo + 1, hi - 1
                detail = {'name': w['name'], 'start_ns': w['start_ns'], 'end_ns': w['end_ns'],
                          'first_frame': lo, 'last_frame': hi,
                          'boundary_rule': '1s guard then exclude only first/last trunk frame;no key intersection',
                          'counters': {}}
                for observer in LINKS:
                    raw = db.execute('SELECT COUNT(*),COALESCE(SUM(b),0) FROM p WHERE o=? AND t>=? AND t<?',
                                     (observer, w['start_ns'], w['end_ns'])).fetchone()
                    n, unique, total_bytes = db.execute(
                        'SELECT COUNT(*),COUNT(DISTINCT s||":"||i),COALESCE(SUM(b),0) '
                        'FROM p WHERE o=? AND s BETWEEN ? AND ?', (observer, lo, hi)).fetchone()
                    detail['counters'][observer] = {'raw_datagrams': raw[0], 'raw_bytes': raw[1],
                        'aligned_datagrams': n, 'aligned_bytes': total_bytes, 'unique_keys': unique,
                        'extra_copies': n - unique, 'source': 'PCAP'}
                    metric(w, observer, 'capture_video_datagrams', n, 'datagrams')
                    metric(w, observer, 'capture_video_bytes', total_bytes, 'bytes')
                    metric(w, observer, 'capture_extra_copies', n - unique, 'datagrams')
                    if observer not in active and raw[0]:
                        problem(w['name'] + ': video on inactive branch ' + observer)
                    if observer in active:
                        seqs = db.execute('SELECT COUNT(DISTINCT s) FROM p WHERE o=? AND s BETWEEN ? AND ?',
                                          (observer, lo, hi)).fetchone()[0]
                        if seqs != hi - lo + 1:
                            problem(w['name'] + ': interior missing frame ' + observer)
                        for seq, fragments, minimum, maximum, lengths, first, last in db.execute(
                                'SELECT s,COUNT(DISTINCT i),MIN(n),MAX(n),COUNT(DISTINCT l),MIN(t),MAX(t) '
                                'FROM p WHERE o=? AND s BETWEEN ? AND ? GROUP BY s', (observer, lo, hi)):
                            if fragments != minimum or minimum != maximum or lengths != 1:
                                problem(w['name'] + ': incomplete/inconsistent interior frame ' + str(seq))
                            if first < w['start_ns'] or last >= w['end_ns']:
                                problem(w['name'] + ': aligned frame outside declared window')
                for seq, index, sr, c1, c2, hashes in db.execute(
                        'SELECT s,i,SUM(o="SR"),SUM(o="RC1"),SUM(o="RC2"),COUNT(DISTINCT h) '
                        'FROM p WHERE s BETWEEN ? AND ? GROUP BY s,i', (lo, hi)):
                    counts = {'SR': sr, 'RC1': c1, 'RC2': c2}
                    writer.writerow([w['name'], seq, index, sr, c1, c2, hashes])
                    if hashes != 1 or any(counts[o] != (1 if o in active else 0) for o in LINKS):
                        problem(w['name'] + ': key mismatch/duplicate ' + str((seq, index)))
                for client in w['active']:
                    pair = m.get('client_counters', {}).get(w['name'], {}).get(client)
                    if not pair or len(pair) != 2:
                        problem(w['name'] + ': missing client counter pair'); continue
                    a, b = pair
                    # A healthy lease renewal may advance grantRevision.
                    identity = ['selection', 'epoch', 'consumer']
                    if (any(a.get(k) != b.get(k) for k in identity)
                            or a.get('selection') != m['stream_id'] or a.get('epoch') != m['epoch']
                            or not a.get('authorityValid') or not b.get('authorityValid')
                            or not a.get('consumer') or not a.get('grantRevision')
                            or b.get('frames', 0) <= a.get('frames', 0)
                            or b.get('presented', 0) <= a.get('presented', 0)
                            or not (a.get('at_ns', 0) <= w['start_ns'] <= w['end_ns'] <= b.get('at_ns', 0))):
                        problem(w['name'] + ': no stable advancing client authority/counters')
                    for key, name in [('frames', 'client_frames_complete'), ('presented', 'client_frames_shown')]:
                        metric_rows.append([m['run_id'], utc(b['at_ns']),
                            (b['at_ns'] - m['started_ns']) / 1000000, client, m['stream_id'], 'local', '',
                            name, b.get(key, 0) - a.get(key, 0), 'frames'])
                result['windows'].append(detail)
        for client, observers in [('C1', ['RC1']), ('C2', list(LINKS))]:
            stop = m.get('stops', {}).get(client, {})
            before, reply = stop.get('before_ns'), stop.get('reply_ns')
            if not isinstance(before, int) or not isinstance(reply, int) or reply < before:
                problem('Missing/bracket-invalid Stop ' + client); continue
            end = before + 17000000000
            for observer in observers:
                c = captures.get(observer, {})
                if c.get('ended_ns', 0) < end:
                    problem('Quiet interval not covered ' + client); valid = False
                pre = db.execute('SELECT COUNT(*) FROM p WHERE o=? AND t>=? AND t<?',
                                 (observer, before - 10000000000, before)).fetchone()[0]
                late = db.execute('SELECT COUNT(*) FROM p WHERE o=? AND t>=? AND t<?',
                                  (observer, before + 7000000000, end)).fetchone()[0]
                # Do not ignore contradictory video recorded AFTER the minimum
                # ten-second quiet window (e.g. while the human is observing).
                observed_end = c.get('ended_ns', end)
                late = db.execute('SELECT COUNT(*) FROM p WHERE o=? AND t>=? AND t<?',
                                  (observer, before + 7000000000, observed_end)).fetchone()[0]
                last = db.execute('SELECT MAX(t) FROM p WHERE o=? AND t>=? AND t<?',
                                  (observer, before, observed_end)).fetchone()[0]
                needs_prior_traffic = client == 'C1' or observer in ('SR', 'RC2')
                if (needs_prior_traffic and pre == 0) or late:
                    problem('Stop lacks positive traffic or exceeds7s ' + client + '/' + observer)
                result['stops'].append({'client': client, 'observer': observer, 'before_ns': before,
                    'reply_ns': reply, 'last_packet_ns': last, 'late_packets': late,
                    'residual_upper_ms': max(0, (last - before) / 1000000) if last else 0,
                    'limit_ms': 7000, 'not_PDF_SLA': True, 'required_quiet_end_ns': end,
                    'quiet_end_ns': observed_end})
        if not m.get('stable_context_verified'):
            problem('Stable context/session/route observations not verified'); valid = False
        result['status'] = 'INCONCLUSIVE' if not valid else ('FAIL' if result['error_count'] else 'PASS')
    except (sqlite3.Error, OSError, InvalidCapture) as ex:
        problem(ex); result['status'] = 'INCONCLUSIVE'
    finally:
        db.close()
        os.unlink(dbfile.name)
    (output / 'analysis.json').write_text(json.dumps(result, indent=2) + '\n')
    (output / 'report.md').write_text('# V-025-B capture analysis\n\nStatus: ' + result['status']
        + '\n\nPCAP-derived counters,not independent application counters.\n'
        + 'No human/Test/G-CORE acceptance is inferred.\n\n'
        + '\n'.join('- ' + x for x in result['errors']) + '\n')
    return result


def publish_metrics(root, result, destination):
    m = bounded_json(Path(root) / 'manifest.json')
    if m.get('kind') not in ('technical', 'human') or not m.get('core_session_verified'):
        raise InvalidCapture('Synthetic/unverified data cannot enter scenario metrics.csv')
    destination = Path(destination)
    existing = []
    original = b''
    if destination.exists():
        if destination.stat().st_size > 16 * 1024 * 1024:
            raise InvalidCapture('Metrics aggregate limit')
        with destination.open(newline='') as f:
            reader = csv.reader(f)
            if next(reader, None) != METRICS_HEADER:
                raise InvalidCapture('Metrics header mismatch')
            existing = list(reader)
        original = destination.read_bytes()
        if original and not original.endswith(b'\n'):
            raise InvalidCapture('Metrics aggregate missing final newline')
    if any(row[0] == m['run_id'] for row in existing):
        raise InvalidCapture('Run already published;refuse duplicate aggregate')
    new = io.StringIO(newline='')
    writer = csv.writer(new, lineterminator='\n')
    if not original:
        writer.writerow(METRICS_HEADER)
    writer.writerows(result['metrics_rows'])
    addition = new.getvalue().encode('utf-8')
    if len(original) + len(addition) > 16 * 1024**2:
        raise InvalidCapture('Metrics aggregate limit after append')
    tmp = tempfile.NamedTemporaryFile(prefix='.metrics-', dir=destination.parent, delete=False)
    try:
        with tmp:
            tmp.write(original); tmp.write(addition); tmp.flush(); os.fsync(tmp.fileno())
        os.chmod(tmp.name, destination.stat().st_mode & 0o777 if destination.exists() else 0o644)
        os.replace(tmp.name, destination)
    finally:
        if os.path.exists(tmp.name):
            os.unlink(tmp.name)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('run', type=Path)
    ap.add_argument('--output', type=Path)
    ap.add_argument('--metrics-output', type=Path)
    args = ap.parse_args()
    try:
        if platform.system() == 'Linux':
            import resource
            resource.setrlimit(resource.RLIMIT_AS, (256 * 1024**2, 256 * 1024**2))
            resource.setrlimit(resource.RLIMIT_FSIZE, (512 * 1024**2, 512 * 1024**2))
        result = analyze(args.run, args.output)
        if args.metrics_output:
            publish_metrics(args.run, result, args.metrics_output)
        print(json.dumps({k: result[k] for k in ['status', 'error_count', 'counter_source']}))
        return {'PASS': 0, 'FAIL': 1, 'INCONCLUSIVE': 2}[result['status']]
    except (ValueError, KeyError, OSError) as ex:
        print('INCONCLUSIVE: ' + str(ex)); return 2


if __name__ == '__main__':
    raise SystemExit(main())
