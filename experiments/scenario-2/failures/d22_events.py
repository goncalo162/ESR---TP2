"""Correlate the existing Java observer records used by the D22 subexperiment."""
from dataclasses import dataclass
import re
from uuid import UUID

TTL_NS = 60_000_000_000
LEARNING_NS = 12_000_000_000
REPAIR_NS = 30_000_000_000
NANOSECOND = 1_000_000_000
UID = r'[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}'
ID = r'[A-Za-z0-9_-]{1,32}'
NUMBER = r'-?\d+'
SOURCE = (fr'SourceKey\[nodeId=(?P<source_node>{ID}), instanceId=(?P<source_instance>{UID}), '
          fr'connectionId=(?P<source_connection>{UID}), helloRequestId=(?P<hello>{UID})\]')
PREFIX = re.compile(fr'^EVENT node=(?P<node>{ID}) instance=(?P<instance>{UID}) (?P<event>.*)$')
SESSION = re.compile(fr'^Neighbor(?P<direction>Up|Down)\[session=Session\[nodeId=(?P<peer>{ID}), '
                     fr'instanceId=(?P<peer_instance>{UID}), connectionId=(?P<connection>{UID}), endpoint=.*\]$')
LEARNED = re.compile(fr'^DiscoveryAccepted\[source={SOURCE}, queryId=(?P<query>{UID}), '
                     fr'lostConnectionId=(?P<lost>{UID}), lossAtNanos=(?P<loss>{NUMBER}), '
                     fr'queryStartedNanos=(?P<started>{NUMBER}), learnedNanos=(?P<learned>{NUMBER}), '
                     fr'generation=(?P<generation>\d+), availableCandidateIds=\[(?P<candidates>[^\]]*)\]\]$')
REPAIR = re.compile(fr'^RepairStarted\[attempt=RepairAttempt\[requestId=(?P<request>{UID}), '
                    fr'instanceId=(?P<owner>{UID}), needEpoch=(?P<need>\d+), source={SOURCE}, '
                    fr'targetId=(?P<target>{ID}), generation=(?P<generation>\d+), '
                    fr'queryStartedNanos=(?P<started>{NUMBER}), ttlNanos=(?P<ttl>\d+), '
                    fr'selectedAtNanos=(?P<selected>{NUMBER})\]\]$')


@dataclass(frozen=True)
class Session:
    node: str
    instance: str
    connection: str


@dataclass(frozen=True)
class Learning:
    source: Session
    hello: str
    target: str
    lost: str
    query: str
    loss_ns: int
    started_ns: int
    learned_ns: int
    generation: int
    index: int


def source(fields):
    return Session(fields['source_node'], fields['source_instance'], fields['source_connection'])


def parse(lines, node, instance, first_index=0):
    """Keep ordered records owned by this JVM, and fail closed on truncated proof lines."""
    parsed = []
    kinds = (('NeighborUp[', SESSION), ('NeighborDown[', SESSION),
             ('DiscoveryAccepted[', LEARNED), ('RepairStarted[', REPAIR))
    for index, line in enumerate(lines, first_index):
        prefix = PREFIX.fullmatch(line)
        if not prefix or prefix['node'] != node or prefix['instance'] != instance:
            continue
        event = prefix['event']
        for label, pattern in kinds:
            if event.startswith(label):
                match = pattern.fullmatch(event)
                if match is None:
                    raise ValueError(f'{node}: incomplete proof record {label}')
                parsed.append((index, label[:-1], match.groupdict()))
                break
    return parsed


def session_fields(fields):
    return Session(fields['peer'], fields['peer_instance'], fields['connection'])


def require_no_early_repair(records, target):
    if any(kind == 'RepairStarted' or kind == 'NeighborUp' and fields['peer'] == target
           for _, kind, fields in records):
        raise ValueError('Direct adjacency or repair attempted before the second loss')


def learning(records, lost, survivor, target, first_loss_index):
    """Require a fresh nonempty acceptance from the exact session that survived."""
    possible = []
    seen_queries = set()
    for pos, kind, fields in records:
        if kind != 'DiscoveryAccepted' or pos <= first_loss_index or fields['lost'] != lost.connection:
            continue
        if fields['query'] in seen_queries:
            raise ValueError('Duplicate discovery acceptance for the same query')
        seen_queries.add(fields['query'])
        candidates = fields['candidates'].split(', ') if fields['candidates'] else []
        loss, started, learned = (int(fields[name]) for name in ('loss', 'started', 'learned'))
        generation = int(fields['generation'])
        if (source(fields) != survivor or candidates != [target] or generation <= 0
                or not loss < started <= learned < started + 2 * NANOSECOND
                or UUID(fields['query']).int == 0 or UUID(fields['hello']).int == 0):
            continue
        possible.append(Learning(survivor, fields['hello'], target, lost.connection, fields['query'],
                                 loss, started, learned, generation, pos))
    return max(possible, key=lambda row: row.index, default=None)


def down_index(records, peer):
    return next((pos for pos, kind, fields in records
                 if kind == 'NeighborDown' and session_fields(fields) == peer), None)


def repair(records, proof, target_session, local_instance):
    """Distinguish starting a repair from accepting the peer's incoming TCP connection."""
    loss = down_index(records, proof.source)
    attempts, incoming = [], []
    for pos, kind, fields in records:
        if kind == 'RepairStarted':
            started, selected, ttl = (int(fields[n]) for n in ('started', 'selected', 'ttl'))
            if (loss is None or pos <= loss or fields['owner'] != local_instance
                    or source(fields) != proof.source or fields['hello'] != proof.hello
                    or fields['target'] != proof.target or int(fields['generation']) != proof.generation
                    or started != proof.started_ns or ttl != TTL_NS or not
                    proof.learned_ns <= selected < started + ttl):
                raise ValueError('Repair attempt does not reuse the fresh corroborated proof')
            attempts.append(pos)
        if kind == 'NeighborUp':
            if loss is None or pos <= loss or session_fields(fields) != target_session:
                raise ValueError('Unexpected peer or adjacency during the isolated repair')
            incoming.append(pos)
        if kind == 'NeighborDown' and fields['peer'] == target_session.node:
            raise ValueError('Repaired direct session went down in the observation window')
    if loss is None or len(incoming) != 1 or len(attempts) > 1:
        raise ValueError('Missing last Down, unique direct Up or bounded repair attempts')
    return {'last_down_index': loss, 'direct_up_index': incoming[0], 'repair_start_indices': attempts}


def elapsed_interval(start, sample):
    """Conservative bounds in ms using the collector's monotonic clock only."""
    earlier, later = sample['from_mono_ns'], sample['to_mono_ns']
    if earlier > later or later < start:
        raise ValueError('Invalid observed interval')
    return {'lower': max(0, earlier - start) / 1e6, 'upper': (later - start) / 1e6}
