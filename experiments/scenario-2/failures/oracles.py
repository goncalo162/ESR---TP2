"""Offline video and observation checks for V-026-A."""
from collections import Counter
import importlib.util
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
SHARED = HERE if (HERE / 'analyze-captures.py').is_file() else HERE.parents[1] / 'scenario-1/tools'
spec = importlib.util.spec_from_file_location('v025_capture', SHARED / 'analyze-captures.py')
capture = importlib.util.module_from_spec(spec)
spec.loader.exec_module(capture)
STREAM = '00000000-0000-4000-8000-000000000001'
PLAYER_FIELDS = ('phase', 'authorityValid', 'selection', 'epoch', 'consumer', 'grantRevision',
                 'frames', 'presented', 'graphical')
ROUTERS = ('R2', 'R3')
WINDOW_NS = {case: (60 if case == 'A4' else 30) * 10**9 for case in ('A1', 'A2', 'A3', 'A4', 'A5', 'A6')}
SAFETY_RECORDS = 100_000


def video(line):
    values = dict(re.findall(r'(\w+)=([^ ]+)', line))
    if not line.startswith('VIDEO ') or any(key not in values for key in PLAYER_FIELDS):
        raise ValueError('Missing video projection fields')
    for key in ('frames', 'presented'):
        values[key] = int(values[key])
    for key in ('authorityValid', 'graphical'):
        if values[key] not in ('true', 'false'):
            raise ValueError('Invalid video boolean ' + key)
        values[key] = values[key] == 'true'
    return values


def sessions(lines):
    found = {}
    for line in lines:
        if not line.startswith('NEIGHBOR ') or ' state=ACTIVE ' not in line:
            continue
        node = re.search(r'^NEIGHBOR node=([^ ]+)', line)
        session = re.search(r'connectionId=([0-9a-f-]{36})', line)
        if node is None or session is None or node[1] in found:
            raise ValueError('Ambiguous active Session: ' + line)
        found[node[1]] = session[1]
    return found


def selected(lines):
    row = next((line for line in lines if line.startswith('ROUTE stream=' + STREAM + ' ')), '')
    fields = {key: value for key, value in re.findall(r'\b(origin|epoch|state|costMicros)=([^ ]+)', row)}
    parent = re.search(r'\bselected=Optional\[([^,\]]+)', row)
    session = re.search(r'\bselected=Optional\[SessionKey\[nodeId=([^,\]]+)', row)
    fields['parent'] = session[1] if session else parent[1] if parent else None
    fields['paths'] = {}
    for line in lines:
        if not line.startswith('ROUTE_CANDIDATE stream=' + STREAM + ' '):
            continue
        advertised = re.search(r'\bpath=\[([^\]]+)\]', line)
        if advertised and ' expired=false' in line and re.search(r'\bcostMicros=\d+\b', line):
            path = advertised[1].split(', ')
            if len(path) >= 2:
                fields['paths'][path[-2]] = path
    return fields


def packets(path, expected, epoch):
    """Match exact IPv4 UDP tuples and preserve all OTT keys, including duplicates."""
    count = 0
    for timestamp, link, data in capture.pcap(path):
        count += 1
        if count > SAFETY_RECORDS:
            raise ValueError('Scenario PCAP record cap reached')
        udp, payload = capture.udp_payload(link, data)
        if udp not in expected:
            raise ValueError('Unexpected UDP tuple: ' + str(udp))
        stream, packet_epoch, seq, index, total, _, _ = capture.ott(payload)
        if stream != STREAM or packet_epoch != epoch:
            raise ValueError('Unexpected stream or epoch in capture')
        yield timestamp, expected[udp], seq, index, total


def capture_summary(path, expected, epoch, windows):
    outcome = {name: {} for name in windows}
    for timestamp, router, seq, index, total in packets(path, expected, epoch):
        for name, (start, end) in windows.items():
            if start <= timestamp < end:
                key = (router, seq)
                count, indices, last = outcome[name].setdefault(key, (total, Counter(), timestamp))
                if count != total:
                    raise ValueError('Conflicting OTT fragment counts for the same frame')
                indices[index] += 1
                outcome[name][key] = count, indices, max(last, timestamp)
    return {
        label: {
            'datagrams': sum(sum(indices.values()) for _, indices, _ in records.values()),
            'duplicates': sum(sum(c - 1 for c in indices.values()) for _, indices, _ in records.values()),
            'incomplete': sum(len(indices) != count for count, indices, _ in records.values()),
            'frames_by_parent': dict(Counter(router for (router, _), (count, indices, _) in records.items()
                                             if len(indices) == count)),
            'first_complete_ns': min((t for count, indices, t in records.values() if len(indices) == count),
                                     default=None),
            'last_complete_ns': max((t for count, indices, t in records.values() if len(indices) == count),
                                    default=None),
            'first_complete_by_parent_ns': {router: min(
                t for (owner, _), (count, indices, t) in records.items() if owner == router and len(indices) == count)
                for router in sorted(set(expected.values())) if any(owner == router and len(indices) == count
                                             for (owner, _), (count, indices, _) in records.items())},
        }
        for label, records in outcome.items()
    }


def identity(sample):
    state = sample['video']
    return state['selection'], state['epoch'], state['consumer']


def playing(sample):
    v = sample['video']
    return v['graphical'] and v['authorityValid'] and v['phase'] == 'PLAYING'


def advance(samples, client, start, reference):
    """Return the first presentation advance with the same authority lineage."""
    previous = reference['video']['presented']
    for pair in samples:
        point = pair[client]
        current = point['video']['presented']
        if (point['at_ns'] >= start and current > previous and playing(point)
                and identity(point) == identity(reference)):
            return point
        previous = current
    return None


def verdict(case, baseline, fault, restoration, data):
    errors = []
    first, last = baseline[0], baseline[-1]
    pre_cut = data.get('pre_cut', last)
    c1, c2 = pre_cut['C1'], pre_cut['C2']
    parent = data['parent_before']
    peer = 'R3' if parent == 'R2' else 'R2'
    old_session = c1['neighbors'].get(parent)
    submitted = data['event']['applied_ns']
    if any(not advance(baseline, side, 0, first[side]) for side in ('C1', 'C2')):
        errors.append('Baseline requires progress on both real clients')
    views = data['wire']['C1']
    before_wire, during_wire = views.get('pre_cut', views['baseline']), views['fault']
    before_sources = set(before_wire['frames_by_parent'])
    expected_sources = c1['neighbors'].keys() if case == 'A6' else {parent}
    if not before_sources or not before_sources <= expected_sources or before_wire['last_complete_ns'] is None:
        errors.append('Baseline capture must confirm complete frames from the expected Sessions')
    after = None
    if case in ('A1', 'A2'):
        first_alt = during_wire['first_complete_by_parent_ns'].get(peer)
        if first_alt is not None:
            after = advance(fault, 'C1', max(submitted, first_alt), c1)
        if (not data['old_session_down'] or not after or not during_wire['frames_by_parent'].get(peer)
                or after['neighbors'].get(peer) != c1['neighbors'].get(peer)):
            errors.append('Failed to correlate old Session Down, alternate UDP path and resumed presentation')
        if not any(row['C1']['neighbors'].get(parent)
                   and row['C1']['neighbors'][parent] != old_session for row in restoration):
            errors.append('Returned peer has no verified new Session')
    elif case == 'A3':
        unavailable = [row['C1'] for row in fault if not row['C1']['video']['authorityValid']
                       and row['C1']['video']['phase'] == 'UNAVAILABLE']
        if (len(unavailable) < 2 or unavailable[-1]['video']['presented'] != unavailable[0]['video']['presented']
                or unavailable[-1] != fault[-1]['C1'] or any(row['neighbors'] for row in unavailable)):
            errors.append('Partition never established quiet UNAVAILABLE with no active peer')
    elif case == 'A4':
        stable = all(row['C1']['neighbors'].get(parent) == old_session
                     and row['C1']['metric_fresh']
                     and identity(row['C1']) == identity(c1) for row in fault)
        if not stable or data['old_session_down'] or not data['fault_drops'] or during_wire['datagrams']:
            errors.append('UDP-only block or independent healthy TCP condition not proven')
        if fault[-1]['C1']['video']['presented'] != fault[0]['C1']['video']['presented']:
            errors.append('C1 presentation continued during the sampled UDP block')
        data['udp_window'] = {'drop_counter_packets': data['fault_drops'],
                              'ingress_datagrams': during_wire['datagrams'],
                              'delivered_frames_delta': fault[-1]['C1']['video']['frames'] - fault[0]['C1']['video']['frames'],
                              'presented_frames_delta': fault[-1]['C1']['video']['presented'] - fault[0]['C1']['video']['presented']}
    elif case == 'A5' and data.get('profile') == 'a5-single-parent':
        after = advance(fault, 'C1', submitted, c1)
        proof = data.get('a5_profile_evidence', {})
        errors.extend(proof.get('errors', ()))
        if set(during_wire['frames_by_parent']) != {parent}:
            errors.append('Expected complete frames from the sole active C1 relay during the cut')
        if not any(row.get('ip_path') for row in restoration):
            errors.append('No viable bidirectional IP route observed after restoring the link')
        if not errors:
            frame = proof.get('frame_path')
            kind = proof.get('kind')
            if (kind not in ('IP_RECONVERGENCE_SAME_SESSION', 'IP_CHANGE_AND_RECONFIRMED_OVERLAY')
                    or not frame or frame['epoch'] != c1['video']['epoch']
                    or not proof.get('presentation_after_frame')):
                errors.append('Missing affected TCP connection and complete frame path proof')
            else:
                data['classification'] = kind
    elif case == 'A5':
        reroutes = [row for row in fault if row.get('ip_path') and row['ip_path'] != last.get('ip_path')]
        if not reroutes:
            errors.append('No IP route change observed on the affected underlay path')
        else:
            after = advance(fault, 'C1', submitted, c1)
            if not after or not during_wire['frames_by_parent']:
                errors.append('No resumed or continuing delivery observed after link cut')
            elif data['old_session_down']:
                if (reroutes[0]['ip_path_at_ns'] <= after['at_ns']
                        and after['neighbors'].get(parent) != old_session):
                    data['classification'] = 'IP_CHANGE_AND_RECONFIRMED_OVERLAY'
                else:
                    errors.append('Temporal ordering of IP and overlay recovery is unproven')
            elif (reroutes[0]['ip_path_at_ns'] <= after['at_ns'] and after['neighbors'].get(parent) == old_session
                  and set(during_wire['frames_by_parent']) == {parent}):
                data['classification'] = 'IP_RECONVERGENCE_SAME_SESSION'
            else:
                errors.append('Cannot isolate IP reconvergence from overlay change')
        if not any(row.get('ip_path') for row in restoration):
            errors.append('No viable bidirectional IP route observed after restoring the link')
    elif case == 'A6':
        if not data['event'].get('stop_confirmed'):
            errors.append('Stop was not acknowledged')
    else:
        raise ValueError('Unknown V-026-A case')
    if case in ('A3', 'A4', 'A6') and not advance(fault, 'C2', submitted, c2):
        errors.append('Unaffected C2 did not continue with the same stream and consumer')
    data['presented_deltas_in_fault_window'] = {
        client: fault[-1][client]['video']['presented'] - pre_cut[client]['video']['presented']
        for client in ('C1', 'C2')}
    if restoration:
        data['restoration_observed'] = {client: {'phase': restoration[-1][client]['video']['phase'],
            'authority_valid': restoration[-1][client]['video']['authorityValid'],
            'neighbors': restoration[-1][client]['neighbors'],
            'presentation_advanced': bool(advance(restoration, client, submitted, fault[-1][client]))}
            for client in ('C1', 'C2')}
    if after:
        data['presentation_after_ns'] = after['at_ns']
        previous = [row['C1']['at_ns'] for row in fault if row['C1']['at_ns'] < after['at_ns']]
        lower = max(0, (max(previous, default=c1['at_ns']) - submitted) / 10**6)
        upper = (after['at_ns'] - data['event']['wall_ns']) / 10**6
        data['presentation_elapsed_after_fault_ms'] = {'lower': lower, 'upper': upper}
        if case in ('A1', 'A2'):
            data['tcp_10s_goal'] = ('MET' if upper <= 10_000 else 'MISSED' if lower > 10_000
                                    else 'INCONCLUSIVE_AT_SAMPLING_PRECISION')
    if before_wire['last_complete_ns'] is not None and during_wire['first_complete_ns'] is not None:
        data['complete_frame_reception_gap_ms'] = (during_wire['first_complete_ns']
                                                   - before_wire['last_complete_ns']) / 10**6
    data['errors'] = errors
    data['status'] = 'FAIL' if errors else 'PASS'
    return data
