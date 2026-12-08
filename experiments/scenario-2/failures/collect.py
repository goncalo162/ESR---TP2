#!/usr/bin/env python3
"""Collect one A1–A6 run in a fresh, externally owned CORE namespace graph."""
import argparse
from datetime import datetime, timezone
import importlib.util
import ipaddress
import json
import os
from pathlib import Path
import re
import select
import subprocess
import sys
import time

from faults import Fault, LINKS
import a5_profile
import oracles as O

spec = importlib.util.spec_from_file_location('v025_process', O.SHARED / 'measure-run.py')
shared = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)

MANIFEST = '356368b3c406c143ac4d8cb7cb1d32f8d57d051304a0e4a8443d10a02abf0db1'
CLIENTS = ('C1', 'C2')
NODES = ('BOOT', 'S', 'R1', 'R2', 'R3', *CLIENTS)
WARMUP = 10
BASELINE = 60
RESTORATION = 30
READINESS = 20
GLOBAL = 600
CLEANUP_RESERVE = 120


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')


def properties(file):
    return dict(line.split('=', 1) for line in file.read_text().splitlines() if line and not line.startswith('#'))


class Run:
    roles = NODES
    clients = CLIENTS
    manifest_hash = MANIFEST
    upstreams = O.ROUTERS

    def __init__(self, args):
        self.args = args
        self.a5 = args.profile == a5_profile.NAME
        self.require(not self.a5 or args.case == 'A5', 'The selected profile requires A5')
        if self.a5:
            self.manifest_hash = a5_profile.MANIFEST
        self.runtime = args.runtime.resolve()
        self.output = args.output.resolve()
        self.started = time.monotonic()
        self.deadline = self.started + GLOBAL - CLEANUP_RESERVE
        self.output.mkdir()
        for name in ('logs', 'preflight', 'captures'):
            (self.output / name).mkdir()
        self.processes, self.captures, self.cut = {}, {}, None
        self.terminated = {}
        self.prefixes = {}
        self.nodes = {}
        self.instances = {}
        self.ips = {}
        self.interfaces = {}
        self.wire_filters = {}
        self.capture_info = {}
        self.snapshots = {'baseline': [], 'fault': [], 'restoration': []}
        self.events = []
        self.manual = []
        self.clock_offsets = []
        self.command_index = 0
        self.data = {'run_id': self.output.name, 'kind': args.kind, 'operator': args.operator,
                     'case': args.case, 'started_utc': datetime.now(timezone.utc).isoformat(),
                     'session_id': args.session, 'fault_drops': 0, 'old_session_down': False}
        if self.a5:
            self.data['profile'] = a5_profile.NAME

    @staticmethod
    def require(condition, detail):
        if not condition:
            raise shared.StopProof(detail)

    def event(self, stage, **detail):
        event = dict(shared.now(), stage=stage, **detail)
        self.events.append(event)
        return event

    def remaining(self, limit):
        remaining = self.deadline - time.monotonic()
        self.require(remaining > 0, 'Collection deadline exhausted; preserve reserved cleanup')
        return min(limit, remaining)

    def check(self):
        self.remaining(1)
        for process in (*self.processes.values(), *self.captures.values()):
            self.require(not process.error, 'Bounded log failure: ' + str(process.error))
        for path in (self.output / 'captures').glob('*.pcap'):
            self.require(path.stat().st_size < O.capture.MAX_PCAP, 'Capture limit reached')

    def command(self, node, *argv, data=None, allowed=(0,)):
        self.command_index += 1
        timeout = self.remaining(5)
        log = self.output / 'preflight' / f'{self.command_index:04}-{node}-{argv[0]}.log'
        with log.open('wb') as stream:
            result = subprocess.run(self.prefixes[node] + list(argv), input=data.encode() if data else None,
                                    stdout=stream, stderr=subprocess.STDOUT, timeout=timeout)
        self.require(log.stat().st_size <= 1024**2, 'Command log exceeds 1 MiB')
        result_text = log.read_text()
        self.require(result.returncode in allowed, f'{node} {argv[0]} failed ({result.returncode}): {result_text[:300]}')
        return result_text

    def peer_addresses(self, node):
        return self.ips[node]

    def preflight(self):
        require = self.require
        env = json.loads((self.runtime / 'environment.json').read_text())
        require(env['session_id'] == self.args.session and env['core_version'] == '9.2.1', 'Unexpected CORE identity')
        sessions = json.loads(subprocess.check_output(['core-cli', '-js', 'query', 'sessions'], timeout=5))
        require(len(sessions) == 1 and sessions[0]['file'] == env['session_file']
                and sessions[0]['state'] == 'RUNTIME' and sessions[0]['id'] == self.args.session
                and sessions[0]['nodes'] == 6, 'The verified scenario must own the fresh CORE session')
        manifest = self.runtime / 'config/manifest.json'
        require(O.capture.sha256(manifest) == self.manifest_hash, 'Wrong pinned manifest')
        inputs = json.loads(manifest.read_text())['inputs']
        for name, item in inputs.items():
            require(O.capture.sha256(self.runtime / name) == item['sha256'], 'Staged copy hash mismatch ' + name)
        self.prefixes = json.loads((self.runtime / 'prefixes.json').read_text())
        require(set(self.prefixes) == set(self.roles), 'Expected one prefix per role')
        own_pid = os.readlink('/proc/self/ns/pid')
        own_time = os.readlink('/proc/self/ns/time')
        networks = {}
        for node in self.roles:
            p = properties(self.runtime / 'config' / f'{node}.properties')
            self.nodes[node] = {'role': p['node.role'], 'host': p['advertised.host'],
                                'control': int(p['control.port']), 'data': int(p.get('data.port', '0'))}
            ns = self.command(node, 'sh', '-c',
                              'readlink /proc/self/ns/net; readlink /proc/self/ns/pid; readlink /proc/self/ns/time').splitlines()
            require(ns[1:] == [own_pid, own_time], 'PID or clock namespace differs')
            networks[node] = ns[0]
            rows = json.loads(self.command(node, 'ip', '-j', '-4', 'addr'))
            interfaces = {ipaddress.IPv4Address(item['local']): row['ifname']
                          for row in rows for item in row.get('addr_info', [])}
            ip = ipaddress.IPv4Address(p['advertised.host'])
            require(ip in interfaces, 'Missing advertised address in ' + node)
            self.interfaces[node] = interfaces[ip]
            self.ips[node] = sorted(str(address) for address in interfaces if not address.is_loopback)
            require(self.ports_free(node), 'Application port occupied in ' + node)
        require(networks['BOOT'] == networks['S'] and len(set(networks.values())) == len(self.roles) - 1,
                'Wrong namespace graph')
        self.data.update(environment=env, inputs=inputs, namespaces=networks,
                         tools_sha256={path.name: O.capture.sha256(path) for path in Path(__file__).parent.glob('*.py')})
        self.confirm('preflight-canvas', 'Confirma o canvas com seis nós e a versão do cenário')

    def ports_free(self, node):
        p = self.nodes[node]
        tcp = self.command(node, 'ss', '-H', '-ltn')
        udp = self.command(node, 'ss', '-H', '-lun')
        return not any(re.search(fr':{port}(?:\s|$)', rows)
                       for rows, port in ((tcp, p['control']), (udp, p['data'])) if port)

    def confirm(self, stage, prompt):
        if self.args.kind != 'human':
            return
        print(f'OPERATOR {stage}. {prompt}. Descreve a observação ou escreve FAIL:', flush=True)
        ready, _, _ = select.select([sys.stdin], [], [], self.remaining(GLOBAL))
        answer = sys.stdin.readline().strip() if ready else ''
        self.require(answer and not answer.upper().startswith('FAIL'), 'Human observation absent or failed: ' + stage)
        self.manual.append(dict(shared.now(), stage=stage, note=answer))

    def start_node(self, node, suffix=''):
        p = self.nodes[node]
        argv = self.prefixes[node] + ['sh', '-c', '"$@"; code=$?; printf "JAVA_EXIT=%s\\n" "$code"; exit "$code"',
                'java-wrapper', str(self.args.java), '-cp', str(self.runtime / 'ott-streaming.jar'),
                'pt.uminho.esr.ott.app.OttApplication', '--role', p['role'],
                '--config', str(self.runtime / 'config' / (node + '.properties'))]
        process = shared.OwnedProcess(argv, self.output / 'logs' / (node + suffix + '.log'))
        self.processes[node] = process
        def ready(rows):
            seen = [line for _, line in rows]
            return (process.pid is not None and process.start_ticks is not None
                    and any(line.startswith('READY node=' + node + ' ') for line in seen)
                    and (node not in self.clients or 'GUI_READY' in seen))
        rows = process.wait_lines(0, ready, self.remaining(READINESS))
        line = next((line for _, line in rows if line.startswith('READY node=' + node + ' ')), '')
        self.instances[node] = next(field.split('=', 1)[1] for field in line.split() if field.startswith('instance='))
        self.require(process.pid and process.start_ticks, 'Missing JVM PID identity for ' + node)

    def query(self, node, text, predicate):
        process = self.processes[node]
        sent = time.time_ns()
        process.send(text)
        return process.wait_lines(sent, predicate, self.remaining(3))

    def find(self, node, text, start):
        rows = self.query(node, text, lambda rows: any(line.startswith(start) for _, line in rows))
        return next((t, line) for t, line in rows if line.startswith(start))

    def listing(self, node, text):
        rows = self.query(node, text, lambda rows: any(line == text.upper() + '_END' for _, line in rows))
        return [line for _, line in rows]

    def neighbor_view(self, node):
        def complete(rows):
            headers = [re.match(r'^NEIGHBORS .* count=(\d+)$', line) for _, line in rows]
            count = next((int(match[1]) for match in headers if match), None)
            return count is not None and sum(line.startswith('NEIGHBOR ') for _, line in rows) >= count
        return O.sessions([line for _, line in self.query(node, 'neighbors', complete)])

    def route_view(self, node):
        return O.selected(self.listing(node, 'routes'))

    def start_captures(self):
        for client in self.clients:
            p = self.nodes[client]
            self.wire_filters[client] = {(self.nodes[r]['host'], self.nodes[r]['data'], p['host'], p['data']): r
                                         for r in self.upstreams}
            filt = f"udp and dst host {p['host']} and dst port {p['data']}"
            self.start_capture(client, client, self.interfaces[client], 'in', filt)
        if self.a5:
            a5_profile.start_transit_captures(self)

    def start_capture(self, name, node, iface, direction, filt):
        target = self.output / 'captures' / f'{name}.pcap'
        argv = self.prefixes[node] + ['sh', '-c', 'echo OWNED_PID=$$; exec "$@"', 'capture',
            'tcpdump', '-n', '-i', iface, '-Q', direction, '-s', '0', '-U', '-B', '4096', '-w', str(target), filt]
        process = shared.OwnedProcess(argv, self.output / 'logs' / (name + '-tcpdump.log'), capture=True)
        self.captures[name] = process
        process.wait_lines(0, lambda rows: any('listening on ' + iface in line for _, line in rows),
                           self.remaining(5))
        self.capture_info[name] = {'interface': iface, 'node': node, 'direction': direction, 'filter': filt,
                                   'interface_drop_before': self.interface_drops(node, iface)}

    def interface_drops(self, node, iface):
        rows = json.loads(self.command(node, 'ip', '-s', '-j', 'link', 'show', 'dev', iface))
        stats = rows[0].get('stats64', rows[0].get('stats'))
        return stats['rx']['dropped']

    def admission(self, client):
        expires = min(self.deadline, time.monotonic() + READINESS)
        expected = {a5_profile.RELAY} if self.a5 and client == 'C1' else set(O.ROUTERS)
        while time.monotonic() < expires:
            route = self.route_view(client)
            if set(route['paths']) == expected and route.get('costMicros', '').isdigit():
                break
            self.wait_until(min(expires, time.monotonic() + 1))
        else:
            raise shared.StopProof(('No eligible R2 path before Play on ' if len(expected) == 1
                                    else 'No two eligible paths before Play on ') + client)
        self.require(time.monotonic() < expires, 'Admission budget exhausted before Play')
        prefix = 'PLAY stream=' + O.STREAM + ' requested='
        sent, reply = self.find(client, 'play ' + O.STREAM, prefix)
        self.event('play-response', client=client, reply=reply, reply_ns=sent)
        self.require(reply == prefix + 'true', 'Play refused; preserve this attempt')
        while time.monotonic() < expires:
            _, line = self.find(client, 'video', 'VIDEO ')
            state = O.video(line)
            if time.monotonic() <= expires and state['authorityValid'] and state['graphical'] and state['presented'] > 0:
                return
            self.wait_until(min(expires, time.monotonic() + 1))
        raise shared.StopProof('No presented frames within 20 s after the start of admission')

    def sample(self, parent=None):
        pair = {}
        if parent and self.args.case == 'A5':
            pair['ip_path'] = self.paths(parent)
            pair['ip_path_at_ns'] = time.time_ns()
            if self.a5:
                a5_profile.probe_route_pairs(self)
        for client in CLIENTS:
            route = self.route_view(client)
            overlay = None
            if client == 'C1' and self.args.case == 'A5':
                overlay = self.event('overlay-neighbor-observation', client=client)
            neighbors = self.neighbor_view(client)
            if overlay is not None:
                overlay.update(observed=shared.now(), sessions=neighbors, route_selection=route)
            age, metric = None, False
            if client == 'C1' and parent and self.args.case == 'A4':
                for line in self.listing(client, 'metrics'):
                    if line.startswith('METRIC node=' + parent + ' '):
                        age = re.search(r'sampleAgeNanos=OptionalLong\[(\d+)\]', line)
                        current_session = neighbors.get(parent)
                        metric = bool(age and int(age[1]) <= 3_000_000_000 and ' state=MEASURED ' in line
                                      and current_session and 'connectionId=' + current_session in line)
            t, state = self.find(client, 'video', 'VIDEO ')
            pair[client] = {'at_ns': t, 'video': O.video(state), 'route': route, 'neighbors': neighbors,
                            'metric_fresh': metric, 'metric_age_ns': int(age[1]) if age else None}
            if overlay is not None:
                overlay['video_log_received_ns'] = t
        if self.a5 and parent:
            pair['a5_tcp'] = a5_profile.tcp_snapshot(self, pair['C1']['neighbors'])
            a5_profile.observe_session_events(self)
        now = shared.now()
        self.clock_offsets.append(now['wall_ns'] - now['mono_ns'])
        return pair

    def paths(self, parent):
        result = []
        for source, target in (('R1', parent), (parent, 'R1')):
            src, dst = self.nodes[source]['host'], self.nodes[target]['host']
            route = self.route_lookup(source, target, src, dst)
            if route is None and not self.a5:
                return None
            result.append(route)
        return result if all(result) else None

    def route_lookup(self, source, target, src, dst):
        probe = self.event('ip-route-lookup', source=source, source_ip=src, target=target, target_ip=dst)
        raw = self.command(source, 'ip', '-j', 'route', 'get', dst, 'from', src, allowed=(0, 2))
        probe.update(observed=shared.now(), route=None)
        if raw.startswith('[') and (rows := json.loads(raw)):
            probe['route'] = {k: rows[0].get(k) for k in ('dev', 'gateway')}
        else:
            probe['response'] = raw.strip()
        return probe['route']

    def wait_until(self, deadline):
        while time.monotonic() < deadline:
            self.check()
            time.sleep(min(.1, max(0, deadline - time.monotonic())))

    def window(self, name, duration, parent=None):
        start = time.monotonic()
        wall = time.time_ns()
        deadline = start + duration
        self.event('window-start', name=name, start_ns=wall, end_ns=wall + int(duration * 1e9))
        end_ns = wall + int(duration * 1e9)
        while time.monotonic() < deadline:
            before = time.monotonic()
            self.check()
            observation = self.sample(parent)
            if all(wall <= observation[client]['at_ns'] < end_ns for client in CLIENTS):
                self.snapshots[name].append(observation)
                if self.args.case == 'A3' and name == 'fault':
                    self.observe_partition(observation['C1'])
            self.wait_until(min(deadline, before + 1))
        self.event('window-end', name=name)
        return wall, end_ns

    def observe_partition(self, snapshot):
        proof = self.data['partition_observation']
        if not snapshot['video']['authorityValid'] and 'first_authority_loss' not in proof:
            proof['first_authority_loss'] = snapshot
        if not snapshot['neighbors'] and 'first_without_active_peers' not in proof:
            proof['first_without_active_peers'] = snapshot
        process = self.processes['C1']
        with process.condition:
            lines = tuple(process.lines)
        for observed_ns, line in lines:
            if not self.data['event']['wall_ns'] <= observed_ns <= snapshot['at_ns']:
                continue
            match = re.search(r' NeighborDown\[session=Session\[nodeId=([^,]+),[^\]]*connectionId=([0-9a-f-]{36}),', line)
            if match and proof['original_sessions'].get(match[1]) == match[2]:
                proof['neighbor_down'].setdefault(match[1], {'log_received_ns': observed_ns,
                                                            'connection_id': match[2], 'line': line})

    def observe_down(self, old_session):
        # The unique prior connection ID is matched in the actual observer log.
        log = (self.output / 'logs/C1.log').read_text()
        return any(' NeighborDown[' in line and 'connectionId=' + old_session in line
                   for line in log.splitlines())

    def close_captures(self):
        for name, capture in list(self.captures.items()):
            close = capture.finish(capture=True)
            log = capture.log.read_text()
            drops = re.search(r'^(\d+) packets? dropped by kernel', log, re.M)
            info = self.capture_info[name]
            info.update(cleanup=close, kernel_drops=int(drops[1]) if drops else None)
            self.captures.pop(name)
            info['interface_drop_delta'] = self.interface_drops(info['node'], info['interface']) - info['interface_drop_before']
        for info in self.capture_info.values():
            self.require(info['cleanup']['pid_gone'] and info['cleanup']['reader_terminated']
                         and info['cleanup']['normal_deadline'] and info['kernel_drops'] == 0
                         and info['interface_drop_delta'] == 0, 'Capture cleanup/drop proof incomplete')

    def collect(self):
        for node in NODES:
            self.start_node(node)
        self.start_captures()
        for client in CLIENTS:
            self.admission(client)
        self.wait_until(time.monotonic() + WARMUP)
        windows = {'baseline': self.window('baseline', BASELINE)}
        self.confirm('baseline', 'Confirma A em movimento nos dois clientes e a seleção inicial no log')
        initial = self.snapshots['baseline'][-1]
        epoch = initial['C1']['video']['epoch']
        self.require(epoch == initial['C2']['video']['epoch'] == self.instances['S']
                     and O.playing(initial['C1']) and O.playing(initial['C2']), 'Baseline stream authority not stable')
        rows = self.query('C1', 'trace ' + O.STREAM,
                          lambda rows: any(line.startswith(('TRACE_RESULT ', 'TRACE_ERROR ')) for _, line in rows))
        trace = next(row for row in rows if row[1].startswith(('TRACE_RESULT ', 'TRACE_ERROR ')))
        self.data['trace_before'] = {'observed_ns': trace[0], 'line': trace[1]}
        latest = self.sample()
        self.data['pre_cut'] = latest
        expected = {a5_profile.RELAY} if self.a5 else set(O.ROUTERS)
        self.require(set(latest['C1']['neighbors']) == expected
                     and O.playing(latest['C1']) and O.identity(latest['C1']) == O.identity(initial['C1'])
                     and any(row['C1']['neighbors'] == latest['C1']['neighbors']
                             and set(row['C1']['route']['paths']) == expected
                             for row in self.snapshots['baseline']),
                     'No sole R2 delivery authority evidenced on the live Session' if self.a5
                     else 'No alternate path evidenced on the live Sessions')
        spot = time.time_ns()
        ingress_window = (spot - 3_000_000_000, spot)
        live = O.capture_summary(self.output / 'captures/C1.pcap', self.wire_filters['C1'], epoch,
                                 {'pre_cut': ingress_window})['pre_cut']['frames_by_parent']
        self.data.update(epoch=epoch, pre_cut_sources=live, pre_cut_ingress_window_ns=ingress_window)
        self.require(live and set(live) <= latest['C1']['neighbors'].keys(),
                     'Complete C1 UDP frames must come from an active Session')
        if self.args.case != 'A6':
            self.require(len(live) == 1, 'Expected one active parent evidenced by current C1 UDP ingress')
        parent = next(iter(live)) if len(live) == 1 else None
        self.data['parent_before'] = parent
        if self.args.case in ('A1', 'A4'):
            self.data['target_session_before_cut'] = latest['C1']['neighbors'][parent]
        if self.args.case == 'A3':
            self.data['partition_observation'] = {'original_sessions': latest['C1']['neighbors'], 'neighbor_down': {}}
        if self.args.case == 'A6':
            first = self.snapshots['baseline'][0]['C2']
            advanced = O.advance(self.snapshots['baseline'], 'C2', 0, first)
            self.data['stop_reference_C2'] = {'baseline_start': first, 'baseline_advance': advanced,
                                              'before_stop': latest['C2']}
            self.require(O.playing(latest['C2']) and O.identity(latest['C2']) == O.identity(initial['C2'])
                         and advanced, 'No valid comparable C2 reference before Stop')
        if self.args.case == 'A5':
            initial['ip_path'] = self.paths(parent)
            self.require(initial['ip_path'] and tuple(row['dev'] for row in initial['ip_path']) == LINKS[parent]
                         and all(row['gateway'] is not None for row in initial['ip_path']),
                         'The selected branch must use the physical link before the cut')
            if self.a5:
                self.require(initial['ip_path'] == list(a5_profile.ORIGINAL_ROUTES.values()),
                             'Expected direct R1-R2 IP route in both directions')
                original_tcp = a5_profile.tcp_snapshot(self, latest['C1']['neighbors'])
                self.data['a5_tcp_before_cut'] = original_tcp
                self.require(a5_profile.two_connections(original_tcp),
                             'Could not prove both original owned TCP tuples before cutting the link')
                self.data['a5_session_events'] = []
        self.cut = Fault(self, self.args.case, parent)
        event = self.event('fault-start', case=self.args.case, parent=parent)
        windows['pre_cut'] = (event['wall_ns'] - 3_000_000_000, event['wall_ns'])
        self.cut.apply()
        event['applied_ns'] = time.time_ns()
        if self.args.case == 'A5':
            event['applied_mono_ns'] = time.monotonic_ns()
        event['stop_confirmed'] = self.args.case == 'A6'
        self.data['event'] = event
        windows['fault'] = self.window('fault', O.WINDOW_NS[self.args.case] / 1e9, parent)
        if parent is not None:
            self.data['old_session_down'] = self.observe_down(latest['C1']['neighbors'][parent])
        restored = self.event('link-restore-start', parent=parent) if self.args.case == 'A5' else None
        self.cut.restore(restart=True)
        if restored is not None:
            restored['observed'] = shared.now()
        windows['restoration'] = self.window('restoration', RESTORATION, parent)
        self.confirm('fault-and-restoration', 'Descreve o que aconteceu em C1 e C2 durante a falha e após a reposição')
        self.close_captures()
        self.require(max(self.clock_offsets) - min(self.clock_offsets) <= 5_000_000,
                     'Clock calibration exceeded 5 ms')
        self.require(all(self.snapshots.values()), 'No in-window samples collected for a planned phase')
        self.data['windows_ns'] = windows
        self.data['wire'] = {client: O.capture_summary(self.output / 'captures' / f'{client}.pcap',
                                                      self.wire_filters[client], epoch, windows)
                             for client in CLIENTS}
        if self.a5:
            try:
                self.data['a5_profile_evidence'] = a5_profile.summarize(self, windows)
            except (OSError, ValueError) as error:
                self.data['a5_profile_evidence'] = {'errors': [str(error)]}
        return O.verdict(self.args.case, self.snapshots['baseline'], self.snapshots['fault'],
                         self.snapshots['restoration'], self.data)

    def execute(self):
        result = {'status': 'INCONCLUSIVE', 'errors': []}
        cleanup = {'issues': [], 'processes': {}, 'captures': self.capture_info}
        try:
            self.preflight()
            result = self.collect()
        except (RuntimeError, ValueError, OSError, subprocess.SubprocessError) as error:
            result['errors'].append(str(error))
            if str(error).startswith(('Play refused', 'No presented frames within')):
                result['status'] = 'FAIL'
        except KeyboardInterrupt:
            result['errors'].append('Operator interrupted collection')
        finally:
            self.deadline = self.started + GLOBAL
            if self.cut:
                try:
                    self.cut.restore(restart=False)
                except (RuntimeError, ValueError, OSError, subprocess.SubprocessError) as error:
                    cleanup['issues'].append('Fault restoration: ' + str(error))
            if self.captures:
                try:
                    self.close_captures()
                except (RuntimeError, ValueError, OSError, subprocess.SubprocessError) as error:
                    cleanup['issues'].append('Capture cleanup: ' + str(error))
                    for item in self.captures.values():
                        item.finish(capture=True)
            for node, process in reversed(list(self.processes.items())):
                closed = process.finish()
                cleanup['processes'][node] = closed
                if not all((closed['pid_gone'], closed['reader_terminated'], closed['normal_deadline'],
                            closed['wrapper_exit'] == 0, closed['java_exit'] == 0)):
                    cleanup['issues'].append('Process cleanup unconfirmed: ' + node)
                try:
                    if not self.ports_free(node):
                        cleanup['issues'].append('Application port remains occupied: ' + node)
                except (RuntimeError, OSError, subprocess.SubprocessError) as error:
                    cleanup['issues'].append(str(error))
            cleanup['session_removal'] = 'host launcher verifies separately'
            if self.terminated:
                cleanup['intentional_exits'] = self.terminated
            write_json(self.output / 'cleanup.json', cleanup)
        if cleanup['issues'] or time.monotonic() >= self.started + GLOBAL:
            result['status'] = 'INCONCLUSIVE'
            result['errors'] += cleanup['issues']
            if time.monotonic() >= self.started + GLOBAL:
                result['errors'].append('Global run deadline reached')
        write_json(self.output / 'analysis.json', result)
        if result['status'] == 'PASS':
            try:
                self.confirm('analysis-and-cleanup', 'Confere o PASS, os oráculos da condição e o fecho das JVMs')
            except shared.StopProof as error:
                result['status'] = 'INCONCLUSIVE'
                result['errors'].append(str(error))
                write_json(self.output / 'analysis.json', result)
        write_json(self.output / 'manifest.json', {**self.data, 'result': result['status'], 'Test_approved': False})
        write_json(self.output / 'events.json', self.events)
        write_json(self.output / 'counter-snapshots.json', self.snapshots)
        write_json(self.output / 'manual-report.json', {'kind': self.args.kind, 'operator': self.args.operator,
                   'confirmations': self.manual, 'Test_approved': False})
        (self.output / 'checksums.sha256').write_text(''.join(f'{O.capture.sha256(path)}  {path.relative_to(self.output)}\n'
            for path in sorted(self.output.rglob('*')) if path.is_file() and path.name != 'checksums.sha256'))
        print(json.dumps({'status': result['status'], 'errors': result['errors'], 'output': str(self.output)}))
        return 0 if result['status'] == 'PASS' else 2


def arguments(cases, description=__doc__):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument('--runtime', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--java', type=Path, required=True)
    parser.add_argument('--case', choices=cases, required=True)
    parser.add_argument('--session', type=int, required=True)
    parser.add_argument('--kind', choices=('technical', 'human'), required=True)
    parser.add_argument('--operator', required=True)
    parser.add_argument('--profile', choices=(a5_profile.NAME,))
    return parser.parse_args()


def main():
    return Run(arguments(tuple(O.WINDOW_NS))).execute()


if __name__ == '__main__':
    sys.exit(main())
