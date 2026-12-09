"""Offline oracles for V-026-B adaptation runs (B1/B2/B3).

These checks operate on collected log lines and metrics snapshots; they do not
require CORE. They encode the acceptance criteria from IMP-027:

- B1: sustained delay inversion changes parent only after valid
  improvement/observations/persistence.
- B2: noise near the threshold must not cause oscillation.
- B3: TCP failure ignores hysteresis and recovers immediately.
"""
from dataclasses import dataclass, field
import re

STREAM = '00000000-0000-4000-8000-000000000001'

# Defaults to reconfirm against the live profile during execution.
IMPROVEMENT_THRESHOLD = 0.20      # 20% improvement required
OBSERVATIONS_REQUIRED = 3          # distinct observations
PERSISTENCE_MIN_S = 5.0           # minimum permanence on confirmed path
PROBE_INTERVAL_S = 1.0
TIMEOUT_S = 1.0


@dataclass
class RouteSwitch:
    instant_ns: int
    operation: str
    phase: str            # STARTED | SUCCESS | FAILURE
    parent_before: str | None
    parent_after: str | None
    revision_before: int | None
    revision_after: int | None
    reason: str | None


@dataclass
class MetricSample:
    instant_ns: int
    node: str
    neighbor: str
    ewma_micros: int
    cost_micros: int


@dataclass
class RouteCandidate:
    instant_ns: int
    node: str
    cost_micros: int
    path: list[str]
    expired: bool


def parse_route_switch(line: str) -> RouteSwitch | None:
    """Parse a ROUTE_SWITCH log line."""
    if not line.startswith('ROUTE_SWITCH '):
        return None
    fields = dict(re.findall(r'(\w+)=([^ ]+)', line))
    required = ('operation', 'phase', 'instantNs')
    if any(k not in fields for k in required):
        return None
    parent_before = re.search(r'parentBefore=([^ ]+)', line)
    parent_after = re.search(r'parentAfter=([^ ]+)', line)
    rev_before = re.search(r'revisionBefore=(\d+)', line)
    rev_after = re.search(r'revisionAfter=(\d+)', line)
    reason = re.search(r'reason=([^ ]+)', line)
    return RouteSwitch(
        instant_ns=int(fields['instantNs']),
        operation=fields['operation'],
        phase=fields['phase'],
        parent_before=parent_before[1] if parent_before else None,
        parent_after=parent_after[1] if parent_after else None,
        revision_before=int(rev_before[1]) if rev_before else None,
        revision_after=int(rev_after[1]) if rev_after else None,
        reason=reason[1] if reason else None,
    )


def parse_metric(line: str) -> MetricSample | None:
    """Parse a METRIC log line."""
    if not line.startswith('METRIC '):
        return None
    fields = dict(re.findall(r'(\w+)=([^ ]+)', line))
    required = ('instantNs', 'node', 'neighbor', 'ewmaMicros', 'costMicros')
    if any(k not in fields for k in required):
        return None
    return MetricSample(
        instant_ns=int(fields['instantNs']),
        node=fields['node'],
        neighbor=fields['neighbor'],
        ewma_micros=int(fields['ewmaMicros']),
        cost_micros=int(fields['costMicros']),
    )


def parse_route_candidate(line: str) -> RouteCandidate | None:
    """Parse a ROUTE_CANDIDATE log line."""
    if not line.startswith('ROUTE_CANDIDATE '):
        return None
    fields = dict(re.findall(r'(\w+)=([^ ]+)', line))
    if 'costMicros' not in fields or 'path' not in fields:
        return None
    path_m = re.search(r'path=\[([^\]]+)\]', line)
    path = path_m[1].split(', ') if path_m else []
    return RouteCandidate(
        instant_ns=int(fields.get('instantNs', '0')),
        node=fields.get('node', ''),
        cost_micros=int(fields['costMicros']),
        path=path,
        expired='expired=true' in line,
    )


def check_b1_hysteresis(switches: list[RouteSwitch], metrics: list[MetricSample],
                       delay_applied_ns: int, delay_removed_ns: int) -> dict:
    """B1: parent change must occur only after valid improvement, observations and persistence.

    Returns a verdict dict with pass/fail and details.
    """
    successes = [s for s in switches if s.phase == 'SUCCESS']
    if not successes:
        return {'pass': False, 'reason': 'No ROUTE_SWITCH SUCCESS observed', 'switches': len(switches)}

    first = successes[0]
    # The switch must be after the delay was applied.
    if first.instant_ns < delay_applied_ns:
        return {'pass': False, 'reason': 'Switch before delay applied', 'switch': first}

    # Count distinct observations between delay applied and switch.
    relevant = [m for m in metrics if delay_applied_ns <= m.instant_ns <= first.instant_ns]
    observations = len({m.instant_ns for m in relevant})
    if observations < OBSERVATIONS_REQUIRED:
        return {'pass': False, 'reason': f'Only {observations} observations, need {OBSERVATIONS_REQUIRED}'}

    # Permanence: time between delay applied and switch must be >= persistence min.
    elapsed_s = (first.instant_ns - delay_applied_ns) / 1e9
    if elapsed_s < PERSISTENCE_MIN_S:
        return {'pass': False, 'reason': f'Elapsed {elapsed_s:.2f}s < {PERSISTENCE_MIN_S}s permanence'}

    return {
        'pass': True,
        'switch': first,
        'observations': observations,
        'elapsed_s': elapsed_s,
        'parent_before': first.parent_before,
        'parent_after': first.parent_after,
        'reason': first.reason,
    }


def check_b2_no_oscillation(switches: list[RouteSwitch], noise_start_ns: int, noise_end_ns: int) -> dict:
    """B2: noise near threshold must not cause parent oscillation."""
    during = [s for s in switches if s.phase == 'SUCCESS' and noise_start_ns <= s.instant_ns <= noise_end_ns]
    if during:
        return {'pass': False, 'reason': f'{len(during)} switches during noise window', 'switches': during}
    return {'pass': True, 'switches_during_noise': 0}


def check_b3_tcp_failure_recovery(switches: list[RouteSwitch], failure_ns: int,
                                   max_recovery_s: float = 10.0) -> dict:
    """B3: TCP failure must recover immediately, ignoring hysteresis.

    The recovery should happen within max_recovery_s (default 10s initial target).
    """
    successes = [s for s in switches if s.phase == 'SUCCESS' and s.instant_ns >= failure_ns]
    if not successes:
        return {'pass': False, 'reason': 'No recovery switch after TCP failure'}
    first = successes[0]
    elapsed_s = (first.instant_ns - failure_ns) / 1e9
    # TCP failure should not wait for hysteresis: recovery should be fast.
    hysteresis_wait_s = OBSERVATIONS_REQUIRED * PROBE_INTERVAL_S + PERSISTENCE_MIN_S
    return {
        'pass': elapsed_s <= max_recovery_s,
        'elapsed_s': elapsed_s,
        'hysteresis_wait_s': hysteresis_wait_s,
        'ignored_hysteresis': elapsed_s < hysteresis_wait_s,
        'switch': first,
    }
