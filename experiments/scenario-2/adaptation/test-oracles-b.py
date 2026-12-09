#!/usr/bin/env python3
"""Offline controls for V-026-B oracles. No CORE required.

Run: python3 -B experiments/scenario-2/adaptation/test-oracles_b.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import oracles_b as O

PASS = 0
FAIL = 0


def check(name, condition, detail=''):
    global PASS, FAIL
    if condition:
        PASS += 1
        print(f'  PASS  {name} {detail}')
    else:
        FAIL += 1
        print(f'  FAIL  {name} {detail}')


def ns(s: float) -> int:
    return int(s * 1e9)


print('== V-026-B offline oracle controls ==')

# --- parse_route_switch ---
line = ('ROUTE_SWITCH stream=00000000-0000-4000-8000-000000000001 operation=op-1 '
        'phase=SUCCESS instantNs=1000 parentBefore=R2 parentAfter=R3 '
        'revisionBefore=5 revisionAfter=6 reason=RTT_IMPROVEMENT')
sw = O.parse_route_switch(line)
check('parse_route_switch basic', sw is not None and sw.phase == 'SUCCESS'
      and sw.parent_before == 'R2' and sw.parent_after == 'R3')

check('parse_route_switch non-switch', O.parse_route_switch('METRIC node=C1 x=1') is None)

# --- parse_metric ---
mline = 'METRIC instantNs=2000 node=R2 neighbor=S ewmaMicros=25000 costMicros=25000'
m = O.parse_metric(mline)
check('parse_metric basic', m is not None and m.ewma_micros == 25000 and m.node == 'R2')
check('parse_metric non-metric', O.parse_metric('ROUTE_SWITCH x=1') is None)

# --- parse_route_candidate ---
cline = ('ROUTE_CANDIDATE stream=00000000-0000-4000-8000-000000000001 node=C1 '
         'costMicros=50000 path=[S, R2, C1] expired=false instantNs=3000')
c = O.parse_route_candidate(cline)
check('parse_route_candidate basic', c is not None and c.cost_micros == 50000
      and c.path == ['S', 'R2', 'C1'] and not c.expired)

# --- B1 hysteresis: valid switch after delay ---
delay_applied = ns(10.0)
delay_removed = ns(70.0)
switches = [
    O.RouteSwitch(ns(16.0), 'op-1', 'SUCCESS', 'R2', 'R3', 5, 6, 'RTT_IMPROVEMENT'),
]
metrics = [O.MetricSample(ns(10.5 + i), 'C1', 'R2', 30000 + i * 100, 30000) for i in range(6)]
res = O.check_b1_hysteresis(switches, metrics, delay_applied, delay_removed)
check('B1 valid switch passes', res['pass'], f'elapsed={res.get("elapsed_s", 0):.2f}s obs={res.get("observations", 0)}')

# --- B1 hysteresis: too few observations ---
metrics_few = [O.MetricSample(ns(10.5 + i), 'C1', 'R2', 30000, 30000) for i in range(2)]
res2 = O.check_b1_hysteresis(switches, metrics_few, delay_applied, delay_removed)
check('B1 too few observations fails', not res2['pass'], res2.get('reason', ''))

# --- B1 hysteresis: switch before delay ---
res3 = O.check_b1_hysteresis([O.RouteSwitch(ns(5.0), 'op', 'SUCCESS', 'R2', 'R3', 1, 2, 'X')],
                             metrics, delay_applied, delay_removed)
check('B1 switch before delay fails', not res3['pass'], res3.get('reason', ''))

# --- B1 no switch at all ---
res4 = O.check_b1_hysteresis([], metrics, delay_applied, delay_removed)
check('B1 no switch fails', not res4['pass'], res4.get('reason', ''))

# --- B2 no oscillation: clean window ---
noise_start, noise_end = ns(20.0), ns(50.0)
res5 = O.check_b2_no_oscillation([], noise_start, noise_end)
check('B2 no switches during noise passes', res5['pass'])

# --- B2 oscillation detected ---
osc = [O.RouteSwitch(ns(25.0), 'op', 'SUCCESS', 'R2', 'R3', 1, 2, 'NOISE'),
       O.RouteSwitch(ns(30.0), 'op', 'SUCCESS', 'R3', 'R2', 2, 3, 'NOISE')]
res6 = O.check_b2_no_oscillation(osc, noise_start, noise_end)
check('B2 oscillation detected fails', not res6['pass'], res6.get('reason', ''))

# --- B3 TCP failure recovery: fast ---
fail_ns = ns(100.0)
fast_switches = [O.RouteSwitch(ns(103.0), 'op', 'SUCCESS', 'R2', 'R3', 1, 2, 'TCP_FAILURE')]
res7 = O.check_b3_tcp_failure_recovery(fast_switches, fail_ns)
check('B3 fast recovery passes', res7['pass'] and res7['ignored_hysteresis'],
      f'elapsed={res7["elapsed_s"]:.2f}s hysteresis_wait={res7["hysteresis_wait_s"]:.2f}s')

# --- B3 TCP failure recovery: slow (waited for hysteresis) ---
slow_switches = [O.RouteSwitch(ns(100.0 + 9.0), 'op', 'SUCCESS', 'R2', 'R3', 1, 2, 'TCP_FAILURE')]
res8 = O.check_b3_tcp_failure_recovery(slow_switches, fail_ns, max_recovery_s=5.0)
check('B3 slow recovery fails', not res8['pass'], f'elapsed={res8["elapsed_s"]:.2f}s')

# --- B3 no recovery ---
res9 = O.check_b3_tcp_failure_recovery([], fail_ns)
check('B3 no recovery fails', not res9['pass'], res9.get('reason', ''))

print(f'\nResult: {PASS} PASS, {FAIL} FAIL')
sys.exit(1 if FAIL else 0)
