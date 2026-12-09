"""OTT1 capture and presentation oracles for V-027."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256

from support import NS, RELAYS, capture, legacy


@dataclass(frozen=True)
class Packet:
    at_ns: int
    sender: str
    key: tuple
    fragments: int
    digest: str
    bytes: int


def read_packets(path, senders):
    result = []
    for at_ns, link, data in capture.pcap(path):
        address, payload = capture.udp_payload(link, data)
        if address not in senders:
            raise ValueError(f'Tuplo UDP inesperado em {path.name}: {address}')
        stream, epoch, seq, index, total, _, _ = capture.ott(payload)
        result.append(Packet(at_ns, senders[address], (stream, epoch, seq, index),
                             total, sha256(payload).hexdigest(), len(payload)))
    return result


def group_by_key(packets):
    grouped = defaultdict(list)
    for packet in packets:
        grouped[packet.key].append(packet)
    return grouped


def audit_window(packets, start, end, stream, epoch):
    """Retain every key in the window and every extra copy before any join."""
    selected = [p for p in packets if p.key[:2] == (stream, epoch)]
    inside = group_by_key(p for p in selected if start <= p.at_ns < end)
    boundary = group_by_key(p for p in selected if start - NS <= p.at_ns < start
                            or end <= p.at_ns < end + NS)
    return inside, boundary


def same_packet(a, b):
    return a.digest == b.digest and a.fragments == b.fragments


def compare_keys(trunk, branch):
    """Two-way difference with explicit proof for window-edge mismatches."""
    tx, tx_edges = trunk
    rx, rx_edges = branch
    missing, extra = [], []
    for upstream, downstream, edges, findings, direction in (
        (tx, rx, rx_edges, missing, 1), (rx, tx, tx_edges, extra, -1)
    ):
        for key in sorted(upstream.keys() - downstream.keys()):
            original = upstream[key][0]
            proven = any(same_packet(original, edge) and direction * (edge.at_ns - original.at_ns) >= 0
                         for edge in edges.get(key, ()))
            findings.append({'key': key, 'observed_outside': proven})
    return {
        'missing_on_branch': missing,
        'missing_on_trunk': extra,
        'trunk_duplicates': [{'key': key, 'copies': len(copies)}
                             for key, copies in sorted(tx.items()) if len(copies) > 1],
        'branch_duplicates': [{'key': key, 'copies': len(copies)}
                              for key, copies in sorted(rx.items()) if len(copies) > 1],
        'content_mismatches': sorted(key for key in tx.keys() & rx.keys()
                                     if not same_packet(tx[key][0], rx[key][0])),
    }


def unexplained(differences):
    return [entry for entry in differences if not entry['observed_outside']]


def fragment_gaps(window):
    observed, boundary = window
    counts = defaultdict(set)
    indices = defaultdict(set)
    for key, copies in observed.items():
        counts[key[:3]].update(packet.fragments for packet in copies)
        indices[key[:3]].add(key[3])
    gaps = []
    for frame, sizes in counts.items():
        if len(sizes) != 1:
            raise ValueError(f'Contagens de fragmentos divergentes em {frame}')
        for index in sorted(set(range(next(iter(sizes)))) - indices[frame]):
            key = (*frame, index)
            gaps.append({'key': key, 'observed_outside': key in boundary})
    seqs = sorted(frame[2] for frame in counts)
    ranges = [[a + 1, b - 1] for a, b in zip(seqs, seqs[1:]) if b > a + 1]
    return {'missing_fragments': gaps, 'unobserved_sequence_ranges': ranges}


def complete_frames(packets, start, end, stream, epoch, sender=None):
    """Group by sender and frame identity and require every fragment."""
    grouped = defaultdict(list)
    for packet in packets:
        if start <= packet.at_ns < end and packet.key[:2] == (stream, epoch):
            if sender is None or packet.sender == sender:
                grouped[(packet.sender, packet.key[:3])].append(packet)
    complete = {}
    for key, frame in grouped.items():
        by_key = group_by_key(frame)
        size = frame[0].fragments
        if any(p.fragments != size for p in frame):
            raise ValueError(f'Fragment counts diverge for {key}')
        if any(len({p.digest for p in copies}) > 1 for copies in by_key.values()):
            raise ValueError(f'Conflicting copies of {key}')
        if len(by_key) == size:
            complete[key] = (max(p.at_ns for p in frame),
                             tuple(copies[0].digest for _, copies in sorted(by_key.items())))
    return complete


def path_delivery(wire, client, origin, stream, epoch, start, end, sender=None):
    """Match complete client frames to both upstream links by identity and bytes."""
    source = complete_frames(wire[origin + '-R1'], start, end, stream, epoch, origin)
    relay_frames = {relay: complete_frames(wire['R1-' + relay], start, end, stream, epoch, 'R1')
                    for relay in RELAYS}
    delivery = []
    for (relay, frame), (arrived_ns, digests) in complete_frames(
        wire[client], start, end, stream, epoch, sender
    ).items():
        sent = source.get((origin, frame))
        forwarded = relay_frames[relay].get(('R1', frame))
        if (sent and forwarded and sent[1] == forwarded[1] == digests
                and sent[0] <= forwarded[0] <= arrived_ns):
            delivery.append({'at_ns': arrived_ns, 'sender': relay, 'frame': frame,
                             'origin_complete_ns': sent[0], 'relay_complete_ns': forwarded[0]})
    return sorted(delivery, key=lambda row: row['at_ns'])


def state_matches(point, reference):
    return legacy.playing(point) and legacy.identity(point) == legacy.identity(reference)


def advances(points, reference, start, end):
    """Only credit increases bounded by two valid observations in this interval."""
    comparisons = []
    previous = None
    for point in points:
        if not start <= point['at_ns'] < end:
            continue
        if (previous and state_matches(previous, reference) and state_matches(point, reference)
                and point['video']['presented'] > previous['video']['presented']):
            comparisons.append({'from_ns': previous['at_ns'], 'at_ns': point['at_ns'],
                                'count': point['video']['presented'] - previous['video']['presented']})
        previous = point
    return comparisons


def continuity(points, reference, delivery, start, end):
    """Coverage across the whole post-cut window, split into three equal periods."""
    span = end - start
    sections = []
    for i in range(3):
        left, right = start + i * span // 3, start + (i + 1) * span // 3
        fresh = [frame for frame in delivery if left <= frame['origin_complete_ns']
                 and frame['at_ns'] < right]
        progress = advances(points, reference, fresh[0]['at_ns'], right) if fresh else []
        sections.append({'start_ns': left, 'end_ns': right, 'frames_from_origin': len(fresh),
                         'first_frame': fresh[0] if fresh else None, 'presentation_advances': progress})
    observed = [point for point in points if start <= point['at_ns'] < end]
    changes = advances(observed, reference, start, end)
    markers = [start, *(item['at_ns'] for item in changes), end]
    return {
        'pass': all(section['presentation_advances'] for section in sections)
        and all(state_matches(point, reference) for point in observed),
        'sections': sections,
        'authority_changes': [point for point in observed if not state_matches(point, reference)],
        'largest_observed_gap_ns': max(b - a for a, b in zip(markers, markers[1:])),
    }


def sharing(wire, clients, stream, epoch, start, end):
    windows = {name: audit_window(packets, start, end, stream, epoch)
               for name, packets in wire.items() if name != 'S2-R1'}
    trunk = windows['S1-R1']
    trunk_gaps = fragment_gaps(trunk)
    links, errors = {}, []
    matched_paths = {}
    for name in ('R1-R2', 'R1-R3', *clients):
        branch = windows[name]
        diff = compare_keys(trunk, branch)
        counts = Counter(p.sender for copies in branch[0].values() for p in copies)
        links[name] = dict(diff, distinct_keys=len(branch[0]), datagrams_by_sender=dict(counts),
                           udp_payload_bytes=sum(p.bytes for copies in branch[0].values() for p in copies))
        if (diff['trunk_duplicates'] or diff['branch_duplicates'] or diff['content_mismatches']
                or unexplained(diff['missing_on_trunk'])):
            errors.append(f'Duplicados, conflitos ou chaves sem tronco em {name}')
        # A physical branch may carry a subset. Each requested client must
        # receive the complete trunk keyspace in the stable window.
        if name in clients and (not branch[0] or unexplained(diff['missing_on_branch'])):
            errors.append(f'Lacunas no ramo de {name}')
        if name in clients:
            gaps = fragment_gaps(branch)
            links[name].update(gaps)
            missing = []
            for key, copies in sorted(branch[0].items()):
                for packet in copies:
                    mid, mid_edge = windows['R1-' + packet.sender]
                    source = [*mid.get(key, ()), *mid_edge.get(key, ())]
                    if not any(other.at_ns <= packet.at_ns and same_packet(other, packet) for other in source):
                        missing.append({'key': key, 'relay': packet.sender})
            matched_paths[name] = {'missing_at_relay': missing}
            if missing:
                errors.append(f'Chaves de {name} sem passagem observada no ramo do relay')
    if not trunk[0]:
        errors.append('Tronco sem chaves')
    inactive = {name: sorted(rows[0]) for name, rows in windows.items()
                if name.startswith('C') and name not in clients and rows[0]}
    if inactive:
        errors.append('Tráfego observado em cliente sem Play')
    return {'errors': errors, 'links': links, 'paths': matched_paths, 'inactive_traffic': inactive,
            'trunk_keys': len(trunk[0]), 'trunk_datagrams': sum(map(len, trunk[0].values())),
            'trunk_gaps': trunk_gaps,
            'trunk_udp_payload_bytes': sum(p.bytes for copies in trunk[0].values() for p in copies)}


def lost_source(points, reference, start, transition_end):
    down = next((point for point in points if start <= point['at_ns'] < transition_end
                 and point['video']['phase'] == 'UNAVAILABLE'
                 and not point['video']['authorityValid']), None)
    if down is None:
        return {'pass': False, 'unavailable': None}
    later = [point for point in points if point['at_ns'] > down['at_ns']]
    # A queued frame can be presented while Stop/revocation is being observed.
    # After the transition, require two readings and a stationary counter.
    settled = [point for point in later if point['at_ns'] >= transition_end]
    return {'pass': len(settled) >= 2
            and all(not point['video']['authorityValid'] for point in later)
            and all(point['video']['selection'] == reference['video']['selection'] for point in later)
            and settled[0]['video']['presented'] == settled[-1]['video']['presented'],
            'unavailable': down, 'settled': settled}
