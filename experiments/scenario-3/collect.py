#!/usr/bin/env python3
"""Collect one V-027 case inside the collector's own CORE PID namespace."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import re
import select
import signal
import subprocess
import sys
from threading import Lock
import time

import oracles as O
from support import (CASES, CLIENTS, RELAYS, MIX, READY, WARMUP, STABLE, TRANSITION, GLOBAL,
                     CLEANUP, NS, capture, legacy, manifest, manifest_path, processes, save,
                     verify_inputs, wire_tuple)


class CaseFailed(RuntimeError):
    """The evidence is sufficient to reject the case."""


class LogReceipts:
    """Best-effort sidecar for the existing subprocess readers."""

    def __init__(self, path):
        self.file = path.open('x', encoding='utf-8')
        self.lock = Lock()
        self.rows = 0
        self.error = None

    def append(self, node, line, utc_ns, mono_ns):
        row = {'utc_ns': utc_ns, 'mono_ns': mono_ns, 'node': node, 'line': line}
        with self.lock:
            if self.error is None:
                try:
                    self.file.write(json.dumps(row, ensure_ascii=False) + '\n')
                    self.rows += 1
                except OSError as error:
                    self.error = str(error)

    def finish(self):
        with self.lock:
            try:
                self.file.close()
            except OSError as error:
                self.error = self.error or str(error)
            return {'file': Path(self.file.name).name, 'rows': self.rows, 'error': self.error}


class TimestampedProcess(processes.OwnedProcess):
    """Keep the original log and CLI timing while recording line reception."""

    def __init__(self, args, log, node, receipts):
        self.node = node
        self.receipts = receipts
        super().__init__(args, log)

    def _read(self):
        try:
            with self.log.open('xb') as original:
                while True:
                    line = self.proc.stdout.readline(8193)
                    if not line:
                        break
                    utc_ns, mono_ns = time.time_ns(), time.monotonic_ns()
                    self.bytes += len(line)
                    if len(line) > 8192 or self.bytes > 16 * 1024**2:
                        raise processes.StopProof('Bounded log/line limit reached')
                    original.write(line)
                    original.flush()
                    original_text = line.decode('utf-8', errors='strict')
                    text = original_text.rstrip()
                    with self.condition:
                        self.lines.append((time.time_ns(), text))
                        match = re.search(r'(?:OWNED_PID=|\bpid=)(\d+)', text)
                        if match and self.pid is None:
                            self.pid = int(match.group(1))
                            self.start_ticks = self._ticks(self.pid)
                        self.condition.notify_all()
                    self.receipts.append(self.node, original_text, utc_ns, mono_ns)
        except Exception as error:
            self.error = str(error)


class Run:
    def __init__(self, args):
        self.args = args
        self.root = args.runtime.resolve()
        self.output = self.root / 'run'
        self.output.mkdir()
        (self.output / 'logs').mkdir()
        (self.output / 'captures').mkdir()
        self.profile = manifest()
        self.nodes = self.profile['nodes']
        self.streams = self.profile['streams']
        self.started = time.monotonic()
        self.deadline = self.started + args.budget - CLEANUP
        self.processes, self.captures, self.disarmed, self.closed = {}, {}, {}, {}
        self.last_query, self.interfaces, self.wire_sources = {}, {}, {}
        self.stats, self.windows, self.timeline = {}, {}, {}
        self.clock_offsets, self.events, self.operator = [], [], []
        self.pre_fault = None
        self.observed_down = None
        self.log_receipts = LogReceipts(self.output / 'log-receipts.jsonl')

    @staticmethod
    def require(condition, message):
        if not condition:
            raise processes.StopProof(message)

    def remaining(self, limit, end=None):
        until = self.deadline if end is None else min(end, self.deadline)
        left = until - time.monotonic()
        self.require(left > 0, 'Prazo de recolha esgotado')
        return min(left, limit)

    def event(self, stage, **details):
        record = dict(processes.now(), stage=stage, **details)
        self.events.append(record)
        return record

    def wait_until(self, deadline):
        delay = deadline - time.monotonic()
        if delay > 0:
            time.sleep(self.remaining(delay))

    def command(self, node, *args):
        return subprocess.check_output(self.prefixes[node] + list(args), text=True,
                                       timeout=self.remaining(4), stderr=subprocess.STDOUT)

    def confirm(self, stage, message):
        if self.args.kind != 'human':
            return
        print(f'{stage}: {message} Descreve a observação ou escreve FAIL.', flush=True)
        readable, _, _ = select.select([sys.stdin], [], [], self.remaining(60))
        note = sys.stdin.readline().strip() if readable else ''
        self.require(note and not note.upper().startswith('FAIL'), 'Observação humana em falta: ' + stage)
        self.operator.append(self.event('human', step=stage, note=note))

    def preflight(self):
        self.require(capture.sha256(manifest_path()) == self.args.manifest_sha256,
                     'Manifesto do ensaio divergente')
        verify_inputs(self.profile, self.root, staged=True)
        self.prefixes = capture.bounded_json(self.root / 'prefixes.json')
        self.require(set(self.prefixes) == set(self.nodes), 'Namespaces em falta')
        namespaces = {}
        for node, endpoint in self.nodes.items():
            raw_identity = self.command(node, 'sh', '-c',
                'readlink /proc/self/ns/net; readlink /proc/self/ns/pid; readlink /proc/self/ns/time')
            net, pid, clock = raw_identity.strip().splitlines()
            self.require(pid == os.readlink('/proc/self/ns/pid')
                         and clock == os.readlink('/proc/self/ns/time'), 'PID/relógio incompatível: ' + node)
            namespaces[node] = net
            interfaces = json.loads(self.command(node, 'ip', '-j', '-4', 'addr'))
            matching = [row for row in interfaces
                        if endpoint['host'] in [item['local'] for item in row.get('addr_info', [])]]
            self.require(len(matching) == 1 and matching[0]['mtu'] >= 1280, 'IP/MTU inesperado: ' + node)
            self.interfaces[node] = matching[0]['ifname']
            self.require(self.ports_free(node), 'Porto já ocupado: ' + node)
        self.require(namespaces['BOOT'] == namespaces['S1'] and len(set(namespaces.values())) == 10,
                     'O ensaio exige dez namespaces distintos e BOOT no PC de S1')
        self.event('preflight', namespaces=namespaces, session=self.args.session)
        self.confirm('Canvas', 'Confirma o cenário 3, os PCs e a disposição dos processos.')

    def ports_free(self, node):
        endpoint = self.nodes[node]
        return not any(re.search(fr':{port}(?:\s|$)', self.command(node, 'ss', option))
                       for port, option in ((endpoint['control'], '-Hltn'), (endpoint['data'], '-Hlun'))
                       if port is not None)

    def start(self, node):
        java = self.root / 'java21/bin/java'
        cmd = self.prefixes[node] + ['sh', '-c',
            '"$@"; code=$?; printf "JAVA_EXIT=%s\\n" "$code"; exit "$code"',
            'java-wrapper', str(java), '-cp', str(self.root / 'ott-streaming.jar'),
            'pt.uminho.esr.ott.app.OttApplication', '--role', self.nodes[node]['role'],
            '--config', str(self.root / 'config' / f'{node}.properties')]
        item = TimestampedProcess(cmd, self.output / 'logs' / f'{node}.log', node, self.log_receipts)
        self.processes[node] = item

    def ready(self, node, expires):
        item = self.processes[node]
        marker = f'READY node={node} '
        rows = item.wait_lines(0, lambda lines: item.pid is not None and item.start_ticks is not None
                               and any(line.startswith(marker) for _, line in lines)
                               and (node not in CLIENTS or any(line == 'GUI_READY' for _, line in lines)),
                               self.remaining(READY, expires))
        ready = next(line for _, line in rows if line.startswith(marker))
        self.event('ready', node=node, pid=item.pid, start_ticks=item.start_ticks, line=ready)

    def query(self, node, command, done, end=None):
        kind = (node, command.split()[0])
        eligible = self.last_query.get(kind, 0) + 1
        self.require(end is None or eligible < end, 'Consulta sem saldo: ' + command)
        self.wait_until(eligible)
        self.remaining(3, end)
        item = self.processes[node]
        self.last_query[kind] = time.monotonic()
        at_ns = time.time_ns()
        item.send(command)
        return item.wait_lines(at_ns, done, self.remaining(3, end))

    def find(self, node, command, prefix, end=None):
        rows = self.query(node, command, lambda items: any(line.startswith(prefix) for _, line in items), end)
        return next((when, line) for when, line in rows if line.startswith(prefix))

    def listing(self, node, command, end=None):
        final = command.upper() + '_END'
        return [line for _, line in self.query(node, command,
                lambda items: any(line == final for _, line in items), end)]

    def neighbors(self, node):
        def complete(rows):
            size = next((re.search(r' count=(\d+)$', line) for _, line in rows
                         if line.startswith('NEIGHBORS ')), None)
            return size and sum(line.startswith('NEIGHBOR ') for _, line in rows) >= int(size[1])
        return legacy.sessions([line for _, line in self.query(node, 'neighbors', complete)])

    def route_candidates(self, client, stream, end=None):
        paths = {}
        origin = epoch = None
        for line in self.listing(client, 'routes', end):
            if line.startswith(f'ROUTE stream={stream} '):
                fields = dict(re.findall(r'(\w+)=([^ ]+)', line))
                origin = fields['origin']
                wrapped = re.fullmatch(r'Optional\[([0-9a-f-]{36})\]', fields['epoch'])
                epoch = wrapped[1] if wrapped else None
            if line.startswith(f'ROUTE_CANDIDATE stream={stream} '):
                path = re.search(r'\bpath=\[([^\]]+)\]', line)
                if path and ' expired=false' in line and re.search(r'\bcostMicros=\d+\b', line):
                    hops = path[1].split(', ')
                    if len(hops) == 4 and hops[-1] == client and hops[1] == 'R1':
                        paths[hops[-2]] = hops
        return {'origin': origin, 'epoch': epoch, 'paths': paths}

    def video(self, client, end=None):
        stamp, line = self.find(client, 'video', 'VIDEO ', end)
        return {'at_ns': stamp, 'video': legacy.video(line)}

    def trace(self, client, stream):
        tag = f'TRACE_STARTED stream={stream} '
        _, row = self.find(client, 'trace ' + stream, tag)
        ticket = row.split(' trace=')[1]
        rows = self.processes[client].wait_lines(0, lambda items: any(
            line.startswith(('TRACE_RESULT ', 'TRACE_ERROR ')) and f' trace={ticket} ' in line
            for _, line in items), self.remaining(4))
        return next(line for _, line in rows if line.startswith(('TRACE_RESULT ', 'TRACE_ERROR '))
                    and f' trace={ticket} ' in line)

    def admit(self, client, alias):
        expires = time.monotonic() + READY
        stream = self.streams[alias]
        wanted = stream['id']
        origin = stream['origin']
        complete_catalog = {data['id']: data['origin'] for data in self.streams.values()}
        last = self.video(client, expires)
        while time.monotonic() + 1 < expires:
            pairs = re.findall(r'^CATALOG_STREAM stream=(\S+) origin=(\S+)',
                               '\n'.join(self.listing(client, 'catalog', expires)), re.M)
            route = self.route_candidates(client, wanted, expires)
            if (route['epoch'] and len(pairs) == len(complete_catalog) and dict(pairs) == complete_catalog
                    and route['origin'] == origin and set(route['paths']) == set(RELAYS)):
                self.event('eligible', client=client, alias=alias, catalog=pairs, route=route)
                break
        else:
            raise CaseFailed(f'{client} {alias}: INELIGIBLE antes de Play')
        prefix = f'PLAY stream={wanted} requested='
        stamp, row = self.find(client, f'play {wanted}', prefix, expires)
        self.event('play-response', client=client, alias=alias, reply=row, response_ns=stamp)
        if row != prefix + 'true':
            raise CaseFailed(f'{client} {alias}: PLAY_REFUSED')
        while time.monotonic() + 1 < expires:
            point = self.video(client, expires)
            state = point['video']
            if (legacy.playing(point) and state['selection'] == wanted and state['epoch'] == route['epoch']
                    and state['presented'] > last['video']['presented']):
                self.event('presenting', client=client, alias=alias, observation=point)
                return
        current = self.route_candidates(client, wanted)
        reason = 'TEMPORARILY_INELIGIBLE' if not current['paths'] else 'ACTIVATION_DEADLINE'
        self.event('play-pending', client=client, alias=alias, route=current)
        raise CaseFailed(f'{client} {alias}: {reason}')

    def capture(self, name, dst, senders):
        iface = self.interfaces[dst]
        tuples = {wire_tuple(self.nodes, src, dst): src for src in senders}
        filt = 'udp and (' + ' or '.join(
            f'(src host {a} and src port {p} and dst host {b} and dst port {q})'
            for a, p, b, q in tuples) + ')'
        target = self.output / 'captures' / f'{name}.pcap'
        argv = self.prefixes[dst] + ['sh', '-c', 'echo OWNED_PID=$$; exec "$@"', 'capture',
            'tcpdump', '-n', '-i', iface, '-Q', 'in', '-s', '0', '-U', '-B', '4096', '-w', str(target), filt]
        self.stats[name] = {'node': dst, 'interface': iface, 'direction': 'in', 'filter': filt,
                            'drop_before': self.interface_drops(dst, iface)}
        item = processes.OwnedProcess(argv, self.output / 'logs' / (name + '-tcpdump.log'), capture=True)
        self.captures[name] = item
        self.wire_sources[name] = tuples
        item.wait_lines(0, lambda rows: any('listening on ' + iface in line for _, line in rows),
                        self.remaining(5))

    def interface_drops(self, node, iface):
        row, = json.loads(self.command(node, 'ip', '-s', '-j', 'link', 'show', 'dev', iface))
        counts = row.get('stats64') or row['stats']
        return counts['rx']['dropped']

    def start_wire(self):
        for origin in ('S1', 'S2'):
            self.capture(origin + '-R1', 'R1', (origin,))
        for relay in RELAYS:
            self.capture('R1-' + relay, relay, ('R1',))
        for client in CLIENTS:
            self.capture(client, client, RELAYS)

    def cpu_ticks(self):
        result = {}
        for node, item in self.processes.items():
            if node not in self.disarmed and item.pid is not None:
                fields = Path(f'/proc/{item.pid}/stat').read_text().rsplit(')', 1)[1].split()
                self.require(fields[19] == item.start_ticks, 'Processo mudou durante a medição de CPU: ' + node)
                result[node] = int(fields[11]) + int(fields[12])
        return {'ticks': result, 'ticks_per_second': os.sysconf('SC_CLK_TCK')}

    def window(self, name, clients, duration, start_event=None):
        start = processes.now() if start_event is None else start_event
        start_ns = start['wall_ns']
        deadline = start['mono_ns'] / NS + duration
        end_ns = start_ns + duration * NS
        self.windows[name] = (start_ns, end_ns)
        self.timeline[name] = {node: [] for node in clients}
        self.event('window-start', name=name, start=start_ns, end=end_ns, cpu=self.cpu_ticks())
        self.clock_offsets.append(start_ns - start['mono_ns'])
        while time.monotonic() < deadline:
            tick = time.monotonic()
            for client in clients:
                point = self.video(client)
                if start_ns <= point['at_ns'] < end_ns:
                    self.timeline[name][client].append(point)
            if name == 'post' and self.args.case == 'C3.3' and self.observed_down is None:
                self.observed_down = self.neighbor_down()
            self.wait_until(min(deadline, tick + 1))
        finished = self.event('window-end', name=name, cpu=self.cpu_ticks())
        self.clock_offsets.append(finished['wall_ns'] - finished['mono_ns'])
        self.require(all(len(points) >= 2 for points in self.timeline[name].values()),
                     'Amostragem insuficiente: ' + name)

    def select_fault(self):
        reference = self.video('C1')
        state = reference['video']
        sessions = self.neighbors('C1')
        candidate = self.route_candidates('C1', state['selection'])
        end = time.time_ns()
        packets = O.read_packets(self.output / 'captures/C1.pcap', self.wire_sources['C1'])
        complete = O.complete_frames(packets, end - 3 * NS, end, state['selection'], state['epoch'])
        senders = {sender for sender, _ in complete}
        self.pre_fault = {'sample': reference, 'sessions': sessions, 'routes': candidate,
                          'observed_senders': sorted(senders), 'pcap_window_ns': [end - 3 * NS, end]}
        self.require(legacy.playing(reference) and candidate['origin'] == 'S1'
                     and len(senders) == 1 and set(RELAYS) <= sessions.keys()
                     and set(candidate['paths']) == set(RELAYS),
                     'A janela antes do corte não identifica um único relay e uma alternativa ativa')
        return next(iter(senders))

    def cut(self, node):
        target = self.processes[node]
        self.require(target.proc.poll() is None and target.pid and target.start_ticks
                     and target._ticks(target.pid) == target.start_ticks,
                     'Identidade física da JVM a parar ausente: ' + node)
        self.event('cut-request', node=node, pid=target.pid, start_ticks=target.start_ticks)
        os.kill(target.pid, signal.SIGKILL)
        # Reap and verify the exit before anchoring post-fault evidence.
        # Store ownership at once so cleanup can classify the intentional exit.
        self.disarmed[node] = True
        target.proc.wait(timeout=self.remaining(5))
        self.require(target.proc.returncode == 137 and target._ticks(target.pid) is None,
                     'Paragem física da JVM não confirmada: ' + node)
        return self.event('cut-confirmed', node=node, exit=target.proc.returncode)

    def collection(self):
        self.start('BOOT')
        self.ready('BOOT', time.monotonic() + READY)
        limit = time.monotonic() + READY
        for node in self.nodes:
            if node != 'BOOT':
                self.start(node)
        for node in self.nodes:
            if node != 'BOOT':
                self.ready(node, limit)
        self.start_wire()
        assignment = {node: 'A' for node in CLIENTS} if self.args.case == 'C3.2' else MIX
        if self.args.case == 'C3.2':
            self.admit('C1', 'A')
            self.wait_until(time.monotonic() + WARMUP)
            self.window('one', ('C1',), STABLE)
        for node, alias in assignment.items():
            if self.args.case != 'C3.2' or node != 'C1':
                self.admit(node, alias)
        self.confirm('Vídeo', 'Identifica o conteúdo em cada uma das cinco janelas pela atribuição ' + str(assignment))
        self.wait_until(time.monotonic() + WARMUP)
        self.window('steady', CLIENTS, STABLE)
        self.event('diagnostics', trace=self.trace('C1', self.streams['A']['id']),
                   metrics=self.listing('C1', 'metrics'))
        if self.args.case == 'C3.3':
            parent = self.select_fault()
            cut = self.cut(parent)
            self.window('post', CLIENTS, TRANSITION, cut)
            self.event('after-relay-cut', neighbors=self.neighbors('C1'),
                       routes=self.route_candidates('C1', self.streams['A']['id']))
            self.confirm('Alternativa', 'Confirma a retoma de C1 sem novo Play.')
        if self.args.case == 'C3.4':
            cut = self.cut('S1')
            self.window('post', CLIENTS, STABLE, cut)
            self.event('after-S1-cut', bootstrap_alive=self.processes['BOOT'].proc.poll() is None,
                       s2_alive=self.processes['S2'].proc.poll() is None)
            self.confirm('Isolamento', 'Confirma A/B indisponíveis e descreve C e D ainda em movimento.')
        # Retain exact edge evidence past the stable half-open interval.
        self.wait_until(time.monotonic() + 1)
        return assignment

    def close_capture(self, entry):
        name, item = entry
        info = self.stats[name]
        try:
            state = item.finish(capture=True)
            match = re.search(r'^(\d+) packets? dropped by kernel', item.log.read_text(), re.M)
            info.update(cleanup=state, kernel_drops=int(match[1]) if match else None)
            info['interface_drop_delta'] = self.interface_drops(info['node'], info['interface']) - info['drop_before']
        except (OSError, ValueError, subprocess.SubprocessError, processes.StopProof) as error:
            return f'{name}: {error}'
        if (not self.ended(state, 0, no_java=True) or info['kernel_drops'] != 0
                or info['interface_drop_delta'] != 0):
            return 'Captura ou prova de drops incompleta: ' + name
        return None

    def close_node(self, entry):
        node, item = entry
        errors = []
        if node in CLIENTS and item.proc.poll() is None:
            try:
                self.find(node, 'stop', 'STOP requested=true')
            except (OSError, processes.StopProof) as error:
                errors.append(f'Stop {node}: {error}')
        state = item.finish()
        code = 137 if node in self.disarmed else 0
        if not self.ended(state, code):
            errors.append('Fecho de JVM por confirmar: ' + node)
        try:
            if not self.ports_free(node):
                errors.append('Porto ainda ocupado: ' + node)
        except (OSError, subprocess.SubprocessError, processes.StopProof) as error:
            errors.append(f'Portos {node}: {error}')
        return node, state, errors

    def cleanup(self):
        self.deadline = self.started + self.args.budget
        with ThreadPoolExecutor(max_workers=11) as workers:
            errors = [error for error in workers.map(self.close_capture, self.captures.items()) if error]
            clients = [(node, self.processes[node]) for node in CLIENTS if node in self.processes]
            infrastructure = [(node, item) for node, item in self.processes.items() if node not in CLIENTS]
            # Keep the upstream alive until the clients have stopped and closed.
            results = list(workers.map(self.close_node, clients))
            results.extend(workers.map(self.close_node, infrastructure))
        cleanup = {}
        for node, state, problems in results:
            cleanup[node] = state
            errors.extend(problems)
        return {'errors': errors, 'processes': cleanup, 'captures': self.stats}

    @staticmethod
    def ended(state, code, no_java=False):
        return (state['pid_gone'] and state['reader_terminated'] and state['normal_deadline']
                and not state['logger_error'] and state['wrapper_exit'] == code
                and (no_java or state['java_exit'] == code))

    def evidence(self, assignment):
        wire = {name: O.read_packets(self.output / 'captures' / f'{name}.pcap', senders)
                for name, senders in self.wire_sources.items()}
        state = {'errors': [], 'clients': {}}
        bounds = self.windows['steady']
        for node, alias in assignment.items():
            points = self.timeline['steady'][node]
            first = points[0]
            stream = self.streams[alias]
            selection, epoch, consumer = legacy.identity(first)
            delivery = O.path_delivery(wire, node, stream['origin'], stream['id'], epoch, *bounds)
            presentation = O.advances(points, first, *bounds)
            source = O.audit_window(wire[stream['origin'] + '-R1'], *bounds, stream['id'], epoch)
            ingress = O.audit_window(wire[node], *bounds, stream['id'], epoch)
            gaps = O.compare_keys(source, ingress)
            frame_counts = O.complete_frames(wire[node], *bounds, stream['id'], epoch)
            state['clients'][node] = {'origin': stream['origin'], 'identity': [selection, epoch, consumer],
                                      'complete_frames': len(delivery), 'first_frame': delivery[0] if delivery else None,
                                      'presentation': presentation,
                                      'udp_keys_at_source': len(source[0]), 'udp_keys_at_client': len(ingress[0]),
                                      'unexplained_missing_at_client': len(O.unexplained(gaps['missing_on_branch'])),
                                      'complete_frames_at_client': len(frame_counts),
                                      'frame_gaps_at_client': O.fragment_gaps(ingress),
                                      'presented_delta': points[-1]['video']['presented'] - first['video']['presented']}
            if (selection != stream['id'] or consumer == 'NONE' or not delivery or not presentation
                    or not all(O.state_matches(point, first) for point in points)):
                state['errors'].append('Baseline completo por provar: ' + node)
        if self.args.case == 'C3.2':
            a = self.streams['A']['id']
            before = self.timeline['one']['C1']
            after = self.timeline['steady']['C1']
            epoch = legacy.identity(before[0])[1]
            state['sharing'] = {
                'one': O.sharing(wire, ('C1',), a, epoch, *self.windows['one']),
                'five': O.sharing(wire, CLIENTS, a, epoch, *bounds),
            }
            wire_one = O.path_delivery(wire, 'C1', 'S1', a, epoch, *self.windows['one'])
            if (not all(O.state_matches(item, before[0]) for item in before + after)
                    or not O.advances(before, before[0], *self.windows['one']) or not wire_one):
                state['errors'].append('Identidade, progresso ou percurso por provar entre as janelas de C1')
            for report in state['sharing'].values():
                state['errors'].extend(report['errors'])
        if self.args.case == 'C3.3':
            state['recovery'] = self.recovery(wire)
            state['errors'].extend(state['recovery']['errors'])
        if self.args.case == 'C3.4':
            state['isolation'] = self.isolation(wire)
            state['errors'].extend(state['isolation']['errors'])
        return state

    def neighbor_down(self):
        requested = next(event for event in self.events if event['stage'] == 'cut-request')
        lineage = self.pre_fault['sessions'][requested['node']]
        with self.processes['C1'].condition:
            rows = tuple(self.processes['C1'].lines)
        return next(({'at_ns': stamp, 'line': line} for stamp, line in rows if stamp >= requested['wall_ns']
                     and ' NeighborDown[' in line and 'connectionId=' + lineage + ',' in line), None)

    def recovery(self, wire):
        start, end = self.windows['post']
        cut = next(event for event in self.events if event['stage'] == 'cut-confirmed')
        parent = cut['node']
        alternative = next(relay for relay in RELAYS if relay != parent)
        reference = self.pre_fault['sample']
        stream, epoch, _ = legacy.identity(reference)
        latest = next(event for event in self.events if event['stage'] == 'after-relay-cut')
        down = self.observed_down or self.neighbor_down()
        received = (O.path_delivery(wire, 'C1', 'S1', stream, epoch, max(start, down['at_ns']), end, alternative)
                    if down else [])
        progress = O.advances(self.timeline['post']['C1'], reference, received[0]['at_ns'], end) if received else []
        errors = []
        if not (down and received and progress and latest['neighbors'].get(alternative)
                and parent not in latest['neighbors']
                and alternative in latest['routes']['paths']
                and latest['routes']['origin'] == 'S1'):
            errors.append('Falta correlação entre NeighborDown, alternativa física e novo presented na mesma intenção')
        return {'errors': errors, 'old_parent': parent, 'new_parent': alternative, 'down': down,
                'received_frames': len(received), 'first_complete': received[0] if received else None,
                'presentation_advances': progress}

    def isolation(self, wire):
        start, end = self.windows['post']
        result = {'errors': [], 'survivors': {}, 'lost': {}}
        observed = next(event for event in self.events if event['stage'] == 'after-S1-cut')
        if not (observed['bootstrap_alive'] and observed['s2_alive']):
            result['errors'].append('BOOT ou S2 deixou de estar saudável')
        for node, alias in MIX.items():
            reference = self.timeline['steady'][node][-1]
            samples = self.timeline['post'][node]
            if alias in ('C', 'D'):
                stream, epoch, _ = legacy.identity(reference)
                fresh = O.path_delivery(wire, node, 'S2', stream, epoch, start, end)
                proof = O.continuity(samples, reference, fresh, start, end)
                result['survivors'][alias] = dict(proof, node=node, fresh_frames=len(fresh))
                if not proof['pass']:
                    result['errors'].append(f'{node}/{alias}: a apresentação após a perda de S1 ficou por provar')
            else:
                proof = O.lost_source(samples, reference, start, start + TRANSITION * NS)
                result['lost'][node] = proof
                if not proof['pass']:
                    result['errors'].append(f'{node}/{alias}: perda de autoridade e paragem da apresentação por provar')
        return result

    def run(self):
        assignment = None
        result = {'status': 'INCONCLUSIVE', 'errors': []}
        try:
            self.preflight()
            assignment = self.collection()
        except CaseFailed as error:
            result = {'status': 'FAIL', 'errors': [str(error)]}
        except (OSError, ValueError, processes.StopProof, subprocess.SubprocessError, KeyboardInterrupt) as error:
            result['errors'].append(str(error) or 'Execução interrompida')
        finally:
            try:
                cleanup = self.cleanup()
            finally:
                log_receipts = self.log_receipts.finish()
        if assignment is not None:
            try:
                result.update(self.evidence(assignment))
                if max(self.clock_offsets) - min(self.clock_offsets) > 5_000_000:
                    result['errors'].append('Diferença UTC/monotónico fora da resolução de correlação')
                else:
                    result['status'] = 'FAIL' if result['errors'] else 'PASS'
            except (OSError, ValueError) as error:
                result['errors'].append(str(error))
        if cleanup['errors']:
            result['status'] = 'INCONCLUSIVE' if result['status'] == 'PASS' else result['status']
        if result['status'] == 'PASS' and self.args.kind == 'human':
            try:
                self.confirm('Fecho', 'Confirma o fecho das cinco janelas e das JVMs do ensaio.')
            except processes.StopProof as error:
                result.update(status='INCONCLUSIVE')
                result['errors'].append(str(error))
        result.update(case=self.args.case, kind=self.args.kind, operator=self.args.operator,
                      observations=self.operator, manifest_sha256=self.args.manifest_sha256,
                      events=self.events, windows=self.windows, pre_fault=self.pre_fault,
                      session=self.args.session, cleanup=cleanup, log_receipts=log_receipts)
        save(self.output / 'timeline.json', self.timeline)
        save(self.output / 'report.json', result)
        print(f"{self.args.case} {result['status']} {self.output / 'report.json'}", flush=True)
        return 0 if result['status'] == 'PASS' else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--case', choices=CASES, required=True)
    parser.add_argument('--kind', choices=('technical', 'human'), required=True)
    parser.add_argument('--operator', required=True)
    parser.add_argument('--runtime', type=Path, required=True)
    parser.add_argument('--manifest-sha256', required=True)
    parser.add_argument('--session', type=int, required=True)
    parser.add_argument('--budget', type=int, default=GLOBAL)
    args = parser.parse_args()
    if not CLEANUP < args.budget <= GLOBAL:
        parser.error('O orçamento tem de incluir tempo de recolha e de cleanup')
    return Run(args).run()


if __name__ == '__main__':
    sys.exit(main())
