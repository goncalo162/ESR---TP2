"""Correlate A5 route probes, the affected TCP connection and OTT1 transit."""
from bisect import bisect_left
from collections import defaultdict
from hashlib import sha256
import re
import struct
import time

from faults import ESTABLISHED, owned_sockets
import oracles as O

NAME = 'a5-single-parent'
MANIFEST = 'eae33c83010e93d1e02e6daaa63e313c9a14d090c2ab5380e2fdcb261e189efd'
RELAY = 'R2'
PEERS = {'C1': ('R2',), 'R1': ('R2',), 'R2': ('C1', 'R1')}
ORIGINAL_ROUTES = {('R1', 'R2'): {'dev': 'eth1', 'gateway': '10.0.2.1'},
                   ('R2', 'R1'): {'dev': 'eth1', 'gateway': '10.0.2.2'}}
ALTERNATE_ROUTES = {('R1', 'R2'): {'dev': 'eth2', 'gateway': '10.0.3.2'},
                    ('R2', 'R1'): {'dev': 'eth0', 'gateway': '10.0.1.1'}}
R1_SIDE, R2_SIDE = 'R3-to-R1', 'R3-to-R2'
UPSTREAM = ('R1->R2', 'R2->R1')
SESSION_EVENT = re.compile(r' Neighbor(Up|Down)\[session=Session\[nodeId=([^,]+),[^\]]*connectionId=([0-9a-f-]{36}),')


def start_transit_captures(run):
    left, right = run.nodes['R1'], run.nodes['R2']
    hosts = ['(' + ' or '.join('host ' + ip for ip in run.peer_addresses(node)) + ')'
             for node in ('R1', 'R2')]
    tcp = f"tcp and {hosts[0]} and {hosts[1]} and (port {left['control']} or port {right['control']})"
    udp = (f"udp and src host {left['host']} and dst host {right['host']} and "
           f"src port {left['data']} and dst port {right['data']}")
    for name, interface in ((R1_SIDE, 'eth1'), (R2_SIDE, 'eth0')):
        run.start_capture(name, 'R3', interface, 'inout', f'ip and (({tcp}) or ({udp}))')


def probe_route_pairs(run):
    # Each endpoint that opens a connection may use an interface address. The
    # other endpoint listens at its advertised address. Probe before the SYN.
    for origin, target in (('R1', 'R2'), ('R2', 'R1')):
        advertised = run.nodes[origin]['host']
        remote = run.nodes[target]['host']
        for alias in run.peer_addresses(origin):
            if alias != advertised:
                run.route_lookup(origin, target, alias, remote)
                run.route_lookup(target, origin, remote, alias)


def observe_session_events(run):
    evidence = run.data['a5_session_events']
    seen = {(row['direction'], row['kind'], row['connection_id']) for row in evidence}
    cutoff = run.data['event']['wall_ns']
    for node, peer in (('R1', 'R2'), ('R2', 'R1')):
        process = run.processes[node]
        with process.condition:
            lines = tuple(process.lines)
        for at, text in lines:
            if at < cutoff:
                continue
            event = SESSION_EVENT.search(text)
            if event is None or event[2] != peer:
                continue
            direction = f'{node}->{peer}'
            key = direction, event[1], event[3]
            if key not in seen:
                evidence.append({'direction': direction, 'kind': event[1], 'connection_id': event[3],
                                 'received_ns': at, 'line': text})
                seen.add(key)


def tcp_snapshot(run, client_neighbors):
    started = time.time_ns()
    sessions, sockets = {}, {}
    for node, peers in PEERS.items():
        neighbors = client_neighbors if node == 'C1' else run.neighbor_view(node)
        owned = owned_sockets(run.command(node, *ESTABLISHED), run.processes[node].pid)
        for peer in peers:
            key = f'{node}->{peer}'
            sessions[key] = neighbors.get(peer)
            sockets[key] = [row for row in owned
                            if row[0] in run.peer_addresses(node) and row[2] in run.peer_addresses(peer)
                            and (int(row[1]) == run.nodes[node]['control']
                                 or int(row[3]) == run.nodes[peer]['control'])]
    return {'started_ns': started, 'observed_ns': time.time_ns(), 'sessions': sessions, 'sockets': sockets}


def two_connections(snapshot):
    if not all(snapshot['sessions'].values()):
        return False
    sockets = snapshot['sockets']
    for left, right in (('C1', 'R2'), ('R1', 'R2')):
        forward, reverse = sockets[f'{left}->{right}'], sockets[f'{right}->{left}']
        if len(forward) != 1 or len(reverse) != 1 or forward[0][2:] + forward[0][:2] != reverse[0]:
            return False
    return True


def complete_frames(path, endpoints, epoch, windows):
    by_window = {label: {} for label in windows}
    for timestamp, relay, sequence, fragment, total in O.packets(path, endpoints, epoch):
        for label, (start, end) in windows.items():
            if not start <= timestamp < end:
                continue
            key = (relay, sequence)
            expected, fragments, last = by_window[label].setdefault(key, (total, set(), timestamp))
            if expected != total:
                raise ValueError('Conflicting OTT fragment totals')
            fragments.add(fragment)
            by_window[label][key] = expected, fragments, max(last, timestamp)
    return {label: sorted((last, relay, seq) for (relay, seq), (total, fragments, last) in items.items()
                          if len(fragments) == total)
            for label, items in by_window.items()}


def neighbor_down_logs(run, original):
    logs = {node: (run.output / 'logs' / (node + '.log')).read_text().splitlines() for node in PEERS}
    return {key: [line for line in logs[key.split('->')[0]]
                  if ' NeighborDown[' in line and 'connectionId=' + connection + ',' in line]
            for key, connection in original['sessions'].items()}


def tcp_identity(snapshot):
    sockets = snapshot['sockets']
    forward, reverse = (sockets.get(key, []) for key in UPSTREAM)
    sessions = tuple(snapshot['sessions'].get(key) for key in UPSTREAM)
    if len(forward) != 1 or len(reverse) != 1 or not all(sessions):
        return None
    if forward[0][2:] + forward[0][:2] != reverse[0]:
        return None
    local, sport, remote, dport = forward[0]
    return {'tuple': (local, int(sport), remote, int(dport)), 'sessions': sessions}


def ipv4_protocol(link, packet):
    if link == 1 and len(packet) >= 14 and packet[12:14] == b'\x08\x00':
        return packet[14:]
    if link == 101:
        return packet
    raise ValueError('Expected Ethernet or raw IPv4 in the transit capture')


def tcp_segment(ip):
    if len(ip) < 20 or ip[0] >> 4 != 4:
        raise ValueError('Invalid IPv4 in the transit capture')
    ihl = (ip[0] & 15) * 4
    total = int.from_bytes(ip[2:4], 'big')
    if ihl < 20 or not ihl + 20 <= total <= len(ip) or int.from_bytes(ip[6:8], 'big') & 0x3fff:
        raise ValueError('Invalid or fragmented TCP segment')
    sport, dport, seq, ack, size, flags = struct.unpack_from('!HHIIBB', ip, ihl)
    end = ihl + (size >> 4) * 4
    if not ihl + 20 <= end <= total:
        raise ValueError('Invalid TCP header length')
    src = '.'.join(map(str, ip[12:16]))
    dst = '.'.join(map(str, ip[16:20]))
    payload = ip[end:total]
    return (src, sport, dst, dport), seq, ack, flags, len(payload), sha256(payload).hexdigest()


def packet_index(path, endpoint, epoch, window):
    tcp, fragments = defaultdict(list), defaultdict(list)
    start, end = window
    for count, (stamp, link, packet) in enumerate(O.capture.pcap(path)):
        if count >= O.SAFETY_RECORDS:
            raise ValueError('Scenario PCAP record cap reached')
        if not start <= stamp < end:
            continue
        ip = ipv4_protocol(link, packet)
        if len(ip) < 20:
            raise ValueError('Short IPv4 in the A5 capture')
        if ip[9] == 6:
            tcp[tcp_segment(ip)].append(stamp)
        elif ip[9] == 17:
            addresses, wire = O.capture.udp_payload(link, packet)
            if addresses != endpoint:
                continue
            stream, origin_epoch, sequence, index, total, length, media_time = O.capture.ott(wire)
            if stream == O.STREAM and origin_epoch == epoch:
                fragments[(sequence, index, total, length, media_time, sha256(wire).hexdigest())].append(stamp)
    for stamps in (*tcp.values(), *fragments.values()):
        stamps.sort()
    return tcp, fragments


def matched_transit(ingress, egress, threshold):
    for key in ingress.keys() & egress.keys():
        arrivals, departures = ingress[key], egress[key]
        cursor = bisect_left(departures, threshold)
        for seen in arrivals[bisect_left(arrivals, threshold):]:
            cursor = bisect_left(departures, seen, lo=cursor)
            if cursor >= len(departures):
                break
            yield key, seen, departures[cursor]
            cursor += 1


def transit_segments(wire, endpoints, threshold):
    forward, reverse = {}, {}
    for index, role in ((forward, endpoints), (reverse, endpoints[2:] + endpoints[:2])):
        index.update({key: vals for key, vals in wire[0].items() if key[0] == role})
    return sorted(((key, start, end) for key, start, end in
                   (*matched_transit(forward, wire[1], threshold), *matched_transit(wire[1], reverse, threshold))),
                  key=lambda row: row[1])


def acknowledged_data(segments):
    for key, start, end in segments:
        endpoints, sequence, _, flags, length, _ = key
        if not length or flags & 0x07:
            continue
        expected_ack = (sequence + length) % 2**32
        reverse = endpoints[2:] + endpoints[:2]
        for other, ack_start, ack_end in segments:
            if (ack_start >= end and other[0] == reverse and other[2] == expected_ack
                    and other[3] & 0x17 == 0x10):
                return {'data': [key, start, end], 'ack': [other, ack_start, ack_end], 'complete_ns': ack_end}
    return None


def handshake(segments):
    for syn, first, left in segments:
        if syn[3] & 0x17 != 0x02:
            continue
        reverse = syn[0][2:] + syn[0][:2]
        client_ack = (syn[1] + 1) % 2**32
        for reply, second, right in segments:
            if second < left or reply[0] != reverse or reply[3] & 0x17 != 0x12 or reply[2] != client_ack:
                continue
            server_ack = (reply[1] + 1) % 2**32
            for confirm, third, completed in segments:
                if (third >= right and confirm[0] == syn[0] and confirm[3] & 0x17 == 0x10
                        and confirm[1] == client_ack and confirm[2] == server_ack):
                    return {'syn': [syn, first, left], 'syn_ack': [reply, second, right],
                            'ack': [confirm, third, completed], 'complete_ns': completed}
    return None


def frame_through_relay(wire, epoch, last_before, after):
    completed = defaultdict(dict)
    for key, ingress, egress in matched_transit(wire[0], wire[1], after):
        sequence, index, total, length, media_time, digest = key
        if sequence <= last_before or key not in wire[2]:
            continue
        arrivals = wire[2][key]
        received = bisect_left(arrivals, egress)
        if received < len(arrivals):
            fragment = {'index': index, 'sha256': digest, 'timestamps_ns': [ingress, egress, arrivals[received]]}
            frame_key = (sequence, total, length, media_time)
            prior = completed[frame_key].get(index)
            if prior is None or fragment['timestamps_ns'][2] < prior['timestamps_ns'][2]:
                completed[frame_key][index] = fragment
    frames = [{'epoch': epoch, 'sequence': seq, 'fragment_count': count, 'length': length, 'media_time': media_time,
               'fragments': [parts[index] for index in range(count)],
               'complete_ns': max(row['timestamps_ns'][2] for row in parts.values())}
              for (seq, count, length, media_time), parts in completed.items() if len(parts) == count]
    return min(frames, key=lambda row: row['complete_ns'], default=None)


def alternate_routes(events, pair, window):
    start, end = window
    routes = {}
    for direction, addresses in zip(ALTERNATE_ROUTES, (pair, pair[::-1])):
        routes['->'.join(direction)] = next((row for row in events if row['stage'] == 'ip-route-lookup'
            and (row['source'], row['target']) == direction and (row['source_ip'], row['target_ip']) == addresses
            and row.get('route') == ALTERNATE_ROUTES[direction]
            and start <= row['wall_ns'] <= row['observed']['wall_ns'] < end), None)
    return routes


def route_completion(routes):
    return max(row['observed']['wall_ns'] for row in routes.values()) if all(routes.values()) else None


def session_events(events, kind, sessions, window):
    start, end = window
    return {direction: next((row for row in events if row['direction'] == direction and row['kind'] == kind
                            and row['connection_id'] == session and start <= row['received_ns'] < end), None)
            for direction, session in zip(UPSTREAM, sessions)}


def prove_connection(original, snapshots, events, raw_down, probes, wire, media, window, drift):
    media_routes = alternate_routes(probes, (media[0], media[2]), window)
    media_confirmed = route_completion(media_routes)
    proof = {'media_routes': media_routes, 'original': original}
    if media_confirmed is None:
        return proof, 'Bidirectional alternate route for R1-R2 media unproven'
    preserved = snapshots and all(tcp_identity(s) == original for s in snapshots) and not any(raw_down.values())
    if preserved:
        proof['affected_snapshots'] = len(snapshots)
        endpoints = original['tuple']
        routes = alternate_routes(probes, (endpoints[0], endpoints[2]), window)
        proof['control_routes'] = routes
        confirmed = route_completion(routes)
        if confirmed is None:
            return proof, 'Bidirectional alternate route for the original TCP tuple unproven'
        boundary = max(confirmed, media_confirmed) + drift
        data_ack = acknowledged_data(transit_segments(wire, endpoints, boundary))
        if data_ack is None:
            return proof, 'Original TCP data and corresponding ACK not observed across the detour'
        proof.update(kind='IP_RECONVERGENCE_SAME_SESSION', tcp_transit=data_ack,
                     frame_after_ns=data_ack['complete_ns'] + drift)
        return proof, None

    down = session_events(events, 'Down', original['sessions'], window)
    proof['old_down'] = down
    if not all(down.values()):
        return proof, 'Original R1-R2 sessions lack correlated NeighborDown events'
    replacement = next(((row, new) for row in snapshots if (new := tcp_identity(row))
                         and new['tuple'] != original['tuple']
                         and all(a != b for a, b in zip(new['sessions'], original['sessions']))), None)
    if replacement is None:
        return proof, 'Replacement reciprocal TCP tuple and two new session IDs unproven'
    observation, new = replacement
    up = session_events(events, 'Up', new['sessions'], window)
    proof.update(replacement=new, replacement_snapshot=observation, new_up=up)
    if not all(up.values()) or any(down[d]['received_ns'] >= up[d]['received_ns'] for d in UPSTREAM):
        return proof, 'Replacement sessions lack ordered NeighborUp events on both ends'
    endpoints = new['tuple']
    routes = alternate_routes(probes, (endpoints[0], endpoints[2]), window)
    confirmed = route_completion(routes)
    proof['control_routes'] = routes
    if confirmed is None:
        return proof, 'Bidirectional alternate route for the replacement TCP tuple unproven'
    traced = handshake(transit_segments(wire, endpoints, window[0]))
    proof['handshake'] = traced
    if traced is None:
        return proof, 'Replacement TCP handshake not observed across both detour interfaces'
    complete = traced['complete_ns']
    if max(confirmed, media_confirmed) + drift >= complete:
        return proof, 'Order of alternate IP confirmation and completed TCP handshake unproven'
    if any(row['received_ns'] < complete for row in up.values()):
        return proof, 'Order of TCP completion and both replacement session events unproven'
    proof.update(kind='IP_CHANGE_AND_RECONFIRMED_OVERLAY', frame_after_ns=max(
        observation['observed_ns'], *(row['received_ns'] for row in up.values())) + drift)
    return proof, None


def summarize(run, windows):
    fault = windows['fault']
    epoch = run.data['epoch']
    original_rows = run.data['a5_tcp_before_cut']
    original = tcp_identity(original_rows)
    captures = run.output / 'captures'
    left, right, client = (run.nodes[node] for node in ('R1', 'R2', 'C1'))
    media = (left['host'], left['data'], right['host'], right['data'])
    access = (right['host'], right['data'], client['host'], client['data'])
    left_tcp, left_frames = packet_index(captures / (R1_SIDE + '.pcap'), media, epoch, fault)
    right_tcp, right_frames = packet_index(captures / (R2_SIDE + '.pcap'), media, epoch, fault)
    _, client_frames = packet_index(captures / 'C1.pcap', access, epoch, fault)
    pre_cut = complete_frames(captures / 'C1.pcap', run.wire_filters['C1'], epoch,
                              {'pre_cut': windows['pre_cut']})['pre_cut']
    last_before = max((seq for _, relay, seq in pre_cut if relay == RELAY), default=None)
    all_samples = [row['a5_tcp'] for row in run.snapshots['fault']]
    samples = [row for row in all_samples if fault[0] <= row['started_ns'] <= row['observed_ns'] < fault[1]]
    downs = neighbor_down_logs(run, original_rows)
    drift = max(run.clock_offsets) - min(run.clock_offsets)
    events = run.data['a5_session_events']
    proof, error = prove_connection(original, samples, events, {key: downs[key] for key in UPSTREAM},
                                    run.events, (left_tcp, right_tcp), media, fault, drift)
    proof.update(last_pre_cut_frame_sequence=last_before, epoch=epoch, session_events=events,
                 neighbor_down=downs, clock_offset_span_ns=drift,
                 c1_access_snapshot_count=len(samples),
                 c1_access_unchanged_samples=sum(all(row['sessions'][key] == original_rows['sessions'][key]
                     and row['sockets'][key] == original_rows['sockets'][key] for key in ('C1->R2', 'R2->C1'))
                     for row in samples))
    if error is not None:
        proof['errors'] = [error]
        return proof
    frame = frame_through_relay((left_frames, right_frames, client_frames), epoch, last_before,
                               proof['frame_after_ns']) if last_before is not None else None
    proof['frame_path'] = frame
    if frame is None:
        proof['errors'] = ['New complete frame not correlated through both detour interfaces and C1']
    else:
        presented = O.advance(run.snapshots['fault'], 'C1', frame['complete_ns'] + drift, run.data['pre_cut']['C1'])
        proof['presentation_after_frame'] = presented
        proof['errors'] = [] if presented else ['No presentation advance with the original identity after the proven frame']
    return proof
