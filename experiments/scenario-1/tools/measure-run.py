#!/usr/bin/env python3
"""Prepare immutable inputs or collect one fresh CORE run;never install/start Docker."""
import argparse
from collections import deque
import csv
import datetime
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import re
import select
import shutil
import signal
import subprocess
import sys
import threading
import time
import uuid

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('capture_analysis', HERE / 'analyze-captures.py')
A = importlib.util.module_from_spec(spec); spec.loader.exec_module(A)
STREAM = '00000000-0000-4000-8000-000000000001'
SCENARIO_MANIFEST_SHA256 = 'f9fd88a29fae975738adcc71ee7d18d959eeb7511817cdd2f8e5f39eb0bf33d9'
NODES = {'BOOT': ('BOOTSTRAP', '10.0.0.20'), 'S': ('SERVER', '10.0.0.20'),
         'R': ('RELAY', '10.0.0.1'), 'C1': ('CLIENT', '10.0.2.20'), 'C2': ('CLIENT', '10.0.1.20')}
PORTS = {'BOOT': ([5002], []), 'S': ([5100], [5101]), 'R': ([5300], [5301]),
         'C1': ([5400], [5401]), 'C2': ([5500], [5501])}


class StopProof(RuntimeError):
    pass


def now():
    return {'wall_ns': time.time_ns(), 'mono_ns': time.monotonic_ns()}


def write_json(p, value):
    p.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')


def repository(path):
    p = Path(path).resolve()
    if not (p / 'experiments/scenario-1/config/manifest.json').is_file():
        raise StopProof('Repository/scenario manifest not found')
    return p


def stage(repo, destination):
    """Only a NEW directory in the existing volume;no Git writes or downloads."""
    repo = repository(repo)
    dest = Path(destination).resolve()
    volume = (repo / 'CORE/volume').resolve()
    if volume not in dest.parents or not volume.exists() or dest.exists():
        raise StopProof('Destination must be new and inside existing CORE/volume')
    config = repo / 'experiments/scenario-1/config'
    if A.sha256(config / 'manifest.json') != SCENARIO_MANIFEST_SHA256:
        raise StopProof('Approved scenario manifest diverged;do not alter historical evidence')
    m = A.bounded_json(config / 'manifest.json')
    sources = []
    for logical, entry in m['inputs'].items():
        src = repo / entry['source']
        if not src.is_file() and logical in ('media/a.Mjpeg', 'media/b.Mjpeg'):
            src = repo / 'Projeto/src/main/resources/media' / Path(logical).name
        if not src.is_file() or A.sha256(src) != entry['sha256']:
            raise StopProof('Missing/hash-mismatching approved input: ' + logical)
        with src.open('rb') as f:
            if f.read(64).startswith(b'version https://git-lfs.github.com/spec/'):
                raise StopProof('LFS pointer cannot substitute full media')
        sources.append((logical, src, entry))
    need = sum(src.stat().st_size for _, src, _ in sources) + 2 * 1024**3
    if shutil.disk_usage(volume).free < need:
        raise StopProof('Insufficient volume space (inputs plus2GiB reserve)')
    dest.mkdir(parents=True)
    resolved = []
    for logical, src, entry in sources:
        target = A.within(dest, logical); target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, target)
        if A.sha256(target) != entry['sha256']:
            raise StopProof('Copy verification failed: ' + logical)
        resolved.append({'logical_path': logical, 'historical_source': entry['source'],
                         'resolved_source': str(src), 'sha256': entry['sha256'],
                         'bytes': target.stat().st_size})
    for name in ('manifest.json', 'SHA256SUMS'):
        target = dest / 'config' / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(config / name, target)
    (dest / 'tools').mkdir()
    for name in ('measure-run.py', 'analyze-captures.py'):
        shutil.copyfile(HERE / name, dest / 'tools' / name)
    write_json(dest / 'resolved-sources.json', resolved)
    return {'stage': str(dest), 'resolved_source': resolved, 'sessions_started': False}


class OwnedProcess:
    """Owns bounded logs and commands;no global pkill/session/container teardown."""
    def __init__(self, args, log, capture=False):
        self.args, self.log = args, log
        self.lines = deque(maxlen=256)
        self.condition = threading.Condition()
        self.error = None
        self.pid = None
        self.start_ticks = None
        self.bytes = 0
        self.proc = subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=subprocess.STDOUT, start_new_session=True,
                                     env={**os.environ, 'LC_ALL': 'C'})
        self.thread = threading.Thread(target=self._read, name='measurement-reader', daemon=True)
        self.thread.start()

    def _read(self):
        try:
            with self.log.open('xb') as f:
                while True:
                    line = self.proc.stdout.readline(8193)
                    if not line:
                        break
                    self.bytes += len(line)
                    if len(line) > 8192 or self.bytes > 16 * 1024**2:
                        raise StopProof('Bounded log/line limit reached')
                    f.write(line); f.flush()
                    text = line.decode('utf-8', errors='strict').rstrip()
                    with self.condition:
                        self.lines.append((time.time_ns(), text))
                        match = re.search(r'(?:OWNED_PID=|\bpid=)(\d+)', text)
                        if match and self.pid is None:
                            self.pid = int(match.group(1))
                            self.start_ticks = self._ticks(self.pid)
                        self.condition.notify_all()
        except Exception as ex:
            self.error = str(ex)

    @staticmethod
    def _ticks(pid):
        try:
            # comm can contain spaces;field22 is index19 after final ')'.
            return Path('/proc', str(pid), 'stat').read_text().rsplit(')', 1)[1].split()[19]
        except OSError:
            return None

    def send(self, command):
        if self.proc.poll() is not None or self.error:
            raise StopProof('Owned process exited/logger failed: ' + str(self.error))
        self.proc.stdin.write((command + '\n').encode()); self.proc.stdin.flush()

    def wait_lines(self, since, predicate, timeout=3):
        end = time.monotonic() + timeout
        with self.condition:
            while time.monotonic() < end:
                rows = [(t, s) for t, s in self.lines if t >= since]
                if predicate(rows):
                    return rows
                if self.error or self.proc.poll() is not None:
                    raise StopProof('Process/logger failed before expected response')
                self.condition.wait(min(.1, end - time.monotonic()))
        raise StopProof('CLI/readiness deadline expired')

    def signal_owned(self, sig):
        # Node commands must share the collector PID namespace (preflight checks).
        if self.pid and self.start_ticks and self._ticks(self.pid) == self.start_ticks:
            os.kill(self.pid, sig)
        elif self.proc.poll() is None:
            # This group belongs to the wrapper we created,never a user process.
            os.killpg(self.proc.pid, sig)

    def finish(self, capture=False):
        normal = True
        try:
            if self.proc.poll() is None:
                if capture:
                    self.signal_owned(signal.SIGINT)
                else:
                    self.send('quit')
            self.proc.wait(timeout=5 if capture else 3)
        except (OSError, StopProof, subprocess.TimeoutExpired):
            normal = False
            try:
                self.signal_owned(signal.SIGKILL)
                self.proc.wait(timeout=2)
            except (OSError, subprocess.TimeoutExpired):
                pass
        try:
            self.proc.stdin.close()
        except OSError:
            normal = False
        self.thread.join(timeout=1)
        if not self.thread.is_alive():
            self.proc.stdout.close()
        java_codes = [int(s.split('=', 1)[1]) for _, s in self.lines
                      if re.fullmatch(r'JAVA_EXIT=\d+', s)]
        return {'wrapper_exit': self.proc.poll(), 'owned_pid': self.pid,
                'java_exit': java_codes[-1] if java_codes else None,
                'pid_gone': bool(self.pid and self.start_ticks and self._ticks(self.pid) is None),
                'reader_terminated': not self.thread.is_alive(), 'logger_error': self.error,
                'normal_deadline': normal}


class Run:
    def __init__(self, args):
        self.args = args
        self.output = args.output.resolve()
        if self.output.exists():
            raise StopProof('Fresh output directory required;never overwrite a run')
        self.output.mkdir(parents=True)
        for name in ('preflight', 'logs', 'captures'):
            (self.output / name).mkdir()
        self.deadline = time.monotonic() + 600
        self.processes, self.captures = {}, {}
        self.prefixes = A.bounded_json(args.prefixes)
        if set(self.prefixes) != set(NODES) or any(
                not isinstance(v, list) or not 1 <= len(v) <= 64
                or not all(isinstance(s, str) and 0 < len(s) <= 4096 for s in v)
                for v in self.prefixes.values()):
            raise StopProof('Five explicit verified namespace argv prefixes required')
        self.m = {'run_id': self.output.name, 'kind': args.kind, 'stream_id': STREAM,
                  'started_ns': time.time_ns(), 'session_id_CORE': args.session_id,
                  'core_session_verified': False, 'epoch': None, 'captures': [], 'windows': [],
                  'client_counters': {}, 'stops': {}, 'clock_samples': [now()],
                  'stable_context_verified': False, 'same_clock_domain_verified': False,
                  'configured_loss_percent': None, 'configured_dup_percent': None,
                  'manual_approval': False, 'final_review': 'pending Denji',
                  'namespace_prefixes': self.prefixes, 'tools_sha256': {
                      name: A.sha256(HERE / name) for name in ('measure-run.py', 'analyze-captures.py')}}
        self.snapshots = {}
        self.events = []
        self.captures_closed = False
        self.confirmations = []

    def check_time(self):
        if time.monotonic() >= self.deadline:
            raise StopProof('Global600s deadline')
        if any(p.error for p in list(self.processes.values()) + list(self.captures.values())):
            raise StopProof('Bounded logger failure')
        for name in A.LINKS:
            p = self.output / 'captures' / (name + '.pcap')
            if p.exists() and p.stat().st_size >= A.MAX_PCAP:
                raise StopProof('128MiB capture limit;partial run inconclusive')

    def event(self, event_type, **details):
        self.events.append(dict(now(), event=event_type, **details))

    def confirm(self, stage_name):
        if self.args.kind != 'human':
            return
        print('OPERATOR ' + stage_name + ': descreve o que observaste (ou FAIL):', flush=True)
        self.check_time()
        ready, _, _ = select.select([sys.stdin], [], [], max(0, self.deadline - time.monotonic()))
        note = sys.stdin.readline().strip() if ready else ''
        if not note or note.upper().startswith('FAIL'):
            raise StopProof('Human stage not confirmed: ' + stage_name)
        self.confirmations.append(dict(now(), stage=stage_name, operator=self.args.operator, note=note))

    def command(self, node, argv, name, timeout=5, allow_failure=False):
        self.check_time()
        proc = subprocess.Popen(self.prefixes[node] + argv, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, start_new_session=True,
                                env={**os.environ, 'LC_ALL': 'C'})
        logfile = self.output / 'preflight' / (node + '-' + name + '.log')
        suffix = 1
        while logfile.exists():
            logfile = self.output / 'preflight' / (node + '-' + name + '-attempt' + str(suffix) + '.log')
            suffix += 1
        data = bytearray()
        end = time.monotonic() + min(timeout, max(0, self.deadline - time.monotonic()))
        try:
            while True:
                if time.monotonic() >= end:
                    raise StopProof('Bounded preflight command timeout')
                ready, _, _ = select.select([proc.stdout], [], [], min(.1, end - time.monotonic()))
                if ready:
                    chunk = os.read(proc.stdout.fileno(), 4096)
                    if not chunk:
                        break
                    if len(data) + len(chunk) > 1024**2:
                        raise StopProof('Preflight command output exceeds1MiB')
                    data.extend(chunk)
            proc.wait(timeout=max(.001, end - time.monotonic()))
        except Exception:
            if proc.poll() is None:
                os.killpg(proc.pid, signal.SIGKILL)
                proc.wait(timeout=2)
            raise
        finally:
            proc.stdout.close()
            logfile.write_bytes(('EXIT=' + str(proc.returncode) + '\n').encode() + data)
        if proc.returncode != 0 and not allow_failure:
            raise StopProof('Preflight/namespace command failed ' + node + '/' + name)
        return data.decode('utf-8', errors='strict')

    def links_snapshot(self, tag):
        rows = json.loads(self.command('R', ['ip', '-s', '-j', 'link', 'show'], tag))
        result = {}
        for row in rows:
            name = row['ifname'].split('@')[0]
            stats = row.get('stats64', row.get('stats'))
            if name in ('eth0', 'eth1', 'eth2'):
                if not stats:
                    raise StopProof('Missing interface drop statistics')
                result[name] = stats
        if set(result) != {'eth0', 'eth1', 'eth2'}:
            raise StopProof('Router interface mismatch')
        return result

    def preflight(self):
        if platform.system() != 'Linux' or not self.args.core_session_confirmed:
            raise StopProof('Run only inside existing Linux CORE container;operator must confirm fresh session')
        env = A.bounded_json(self.args.environment)
        if (env.get('core_version') != '9.2.1' or env.get('session_id') != self.args.session_id
                or not env.get('operator_verified') or not env.get('fresh_session')
                or not re.fullmatch(r'sha256:[a-f0-9]{64}', env.get('image_id', ''))
                or not isinstance(env.get('image_inspect'), dict)):
            raise StopProof('Need real CORE9.2.1/image inspect/fresh-session evidence from operator')
        self.m['environment'] = env
        self.m['collector_platform'] = {'kernel': platform.release(), 'architecture': platform.machine(),
                                        'DISPLAY': os.environ.get('DISPLAY')}
        self.m['collector_java'] = str(self.args.java)
        if shutil.disk_usage(self.output).free < 2 * 1024**3:
            raise StopProof('Need2GiB free for this repetition')
        local_pid_ns = os.readlink('/proc/self/ns/pid')
        local_time_ns = os.readlink('/proc/self/ns/time') if Path('/proc/self/ns/time').exists() else None
        identities = {}
        if A.sha256(self.args.runtime / 'config/manifest.json') != SCENARIO_MANIFEST_SHA256:
            raise StopProof('Approved runtime manifest hash mismatch')
        approved = A.bounded_json(self.args.runtime / 'config/manifest.json')
        for logical, item in approved['inputs'].items():
            src = A.within(self.args.runtime.resolve(), logical)
            if not src.is_file() or A.sha256(src) != item['sha256']:
                raise StopProof('Runtime hash mismatch ' + logical)
        self.m['inputs'] = approved['inputs']
        self.m['resolved_source'] = A.bounded_json(self.args.runtime / 'resolved-sources.json')
        for node, (_, address) in NODES.items():
            rows = json.loads(self.command(node, ['ip', '-j', '-4', 'address'], 'addresses'))
            addresses = {a['local'] for r in rows for a in r.get('addr_info', [])}
            if address not in addresses:
                raise StopProof('Advertised address not local in ' + node)
            if any(r.get('mtu', 0) < 1280 for r in rows if r['ifname'] != 'lo'):
                raise StopProof('MTU incompatible with application datagram cap')
            identity = self.command(node, ['sh', '-c',
                'readlink /proc/self/ns/net; readlink /proc/self/ns/pid; readlink /proc/self/ns/time'], 'namespace').splitlines()
            if len(identity) != 3 or identity[1] != local_pid_ns or identity[2] != local_time_ns:
                raise StopProof('Collector and nodes require common PID/time namespace')
            identities[node] = identity
            self.command(node, ['ip', '-4', 'route'], 'routes')
            for dest in ['10.0.0.20', '10.0.0.1', '10.0.2.20', '10.0.1.20']:
                self.command(node, ['ip', '-4', 'route', 'get', dest, 'from', address], 'route-' + dest)
            for flag, ports, suffix in [('-ltn', PORTS[node][0], 'tcp'), ('-lun', PORTS[node][1], 'udp')]:
                sockets = self.command(node, ['ss', '-H', flag], suffix + '-before')
                if any(re.search(r':' + str(p) + r'\s', sockets) for p in ports):
                    raise StopProof('Application port already occupied ' + node)
            qdisc = json.loads(self.command(node, ['tc', '-s', '-j', 'qdisc', 'show'], 'qdisc'))
            if any(q.get('kind') == 'netem' or q.get('drops', 0) for q in qdisc):
                raise StopProof('Non-baseline qdisc/drops;do not alter infrastructure')
            self.command(node, [str(self.args.java), '-version'], 'java-version')
        if identities['BOOT'][0] != identities['S'][0] or len({identities[n][0] for n in ('S', 'R', 'C1', 'C2')}) != 4:
            raise StopProof('Expected four distinct CORE network namespaces')
        if self.command('R', ['sysctl', '-n', 'net.ipv4.ip_forward'], 'forwarding').strip() != '1':
            raise StopProof('IP forwarding not enabled')
        info = self.command('R', ['tcpdump', '--version'], 'tcpdump-version')
        self.command('R', ['tcpdump', '-h'], 'tcpdump-help')
        self.m['namespace_identity'] = identities
        self.m['tcpdump_version'] = info
        self.m['core_session_verified'] = True
        self.m['same_clock_domain_verified'] = True
        self.m['configured_loss_percent'] = 0
        self.m['configured_dup_percent'] = 0
        self.before_interfaces = self.links_snapshot('link-counters-before')
        self.confirm('1-preflight-version-canvas')

    def start_nodes(self):
        for node, (role, _) in NODES.items():
            argv = self.prefixes[node] + ['sh', '-c',
                '"$@"; code=$?; printf "JAVA_EXIT=%s\\n" "$code"; exit "$code"', 'java-wrapper',
                str(self.args.java), '-cp', str(self.args.runtime / 'ott-streaming.jar'),
                'pt.uminho.esr.ott.app.OttApplication', '--role', role,
                '--config', str(self.args.runtime / 'config' / (node + '.properties'))]
            p = OwnedProcess(argv, self.output / 'logs' / (node + '.log'))
            self.processes[node] = p
            p.wait_lines(0, lambda rows: any('READY node=' + node in s for _, s in rows), 20)
            if node in ('C1', 'C2'):
                p.wait_lines(0, lambda rows: any(s == 'GUI_READY' for _, s in rows), 3)
        end = time.monotonic() + 20
        while True:
            try:
                self.neighbors(); break
            except StopProof:
                if time.monotonic() >= end:
                    raise
                self.wait(.15)

    def query(self, node, command, terminal, timeout=3):
        p = self.processes[node]; since = time.time_ns(); p.send(command)
        return p.wait_lines(since, lambda rows: any(terminal in s for _, s in rows), timeout)

    def neighbors(self):
        rows = self.query('R', 'neighbors', 'NEIGHBORS node=R')
        # Snapshot header precedes its declared entries;do not wait for entries
        # which were not in that snapshot (startup retries take a NEW snapshot).
        since = rows[0][0]
        header = next(s for _, s in rows if s.startswith('NEIGHBORS node=R'))
        count = int(re.search(r'count=(\d+)', header).group(1))
        if count != 3:
            raise StopProof('Router degree not yet3')
        rows = self.processes['R'].wait_lines(since,
            lambda values: sum(s.startswith('NEIGHBOR ') for _, s in values) == 3)
        values = sorted(s for _, s in rows if s.startswith('NEIGHBOR '))
        peers = {re.search(r'node=([^ ]+)', s).group(1) for s in values}
        if (len(values) != 3 or peers != {'S', 'C1', 'C2'}
                or not all('state=ACTIVE' in s for s in values)):
            raise StopProof('Router expected three confirmed ACTIVE neighbors')
        return values

    def video(self, node, timeout=3):
        rows = self.query(node, 'video', 'VIDEO phase=', timeout)
        t, line = next((t, s) for t, s in reversed(rows) if s.startswith('VIDEO phase='))
        parts = dict(re.findall(r'(\w+)=([^ ]+)', line))
        for name in ('frames', 'presented', 'refused'):
            parts[name] = int(parts[name])
        parts['authorityValid'] = parts.get('authorityValid') == 'true'
        parts['at_ns'] = t
        return parts

    def relay_selection(self, neighbors):
        source = next(line for line in neighbors if line.startswith('NEIGHBOR node=S '))
        source_session = re.search(
            r'session=Optional\[Session\[nodeId=S, instanceId=([^,]+), connectionId=([^,]+), endpoint=', source)
        if not source_session:
            raise StopProof('Cannot identify the active source session')
        instance, connection = source_session.groups()
        key = f'SessionKey[nodeId=S, instanceId={instance}, connectionId={connection}]'
        rows = self.query('R', 'routes', 'ROUTES_END')
        route = next((s for _, s in rows if s.startswith('ROUTE stream=' + STREAM)), None)
        # routes is the selection projection. Forwarding is observed separately
        # through client authority and the endpoint/epoch correlation in PCAP.
        epoch = self.m['epoch']
        expected = f'ROUTE stream={STREAM} origin=S epoch=Optional[{epoch}] selected=Optional[{key}] '
        if not epoch or not route or not route.startswith(expected):
            raise StopProof('Relay selection does not match the active source session and client epoch')
        if not re.search(r' snapshotOnly=true costMicros=\d+$', route):
            raise StopProof('Relay selection lacks a measured cost')
        candidate = f'ROUTE_CANDIDATE stream={STREAM} session={key} path=[S, R] '
        if not any(line.startswith(candidate)
                   and re.fullmatch(r'costMicros=\d+ remainingNanos=[1-9]\d* expired=false', line[len(candidate):])
                   for _, line in rows):
            raise StopProof('Relay selection has no eligible candidate for the expected path')
        return epoch, key

    def context(self, active):
        neighbors = self.neighbors()
        selected = self.relay_selection(neighbors)
        values = {n: self.video(n) for n in active}
        for v in values.values():
            if not v['authorityValid'] or v.get('selection') != STREAM or v.get('epoch') != self.m['epoch']:
                raise StopProof('Client authority/selection invalid')
        fingerprint = (neighbors, selected,
                       {n: [v.get(k) for k in ('selection', 'epoch', 'consumer', 'refused')] for n, v in values.items()})
        return hashlib.sha256(json.dumps(fingerprint, sort_keys=True).encode()).hexdigest(), values

    def wait(self, seconds):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            self.check_time(); time.sleep(min(.1, max(0, end - time.monotonic())))

    def play(self, node):
        end = min(self.deadline, time.monotonic() + 20)
        route_prefix = 'ROUTE stream=' + STREAM + ' '
        self.event('play-eligibility-wait', node=node, stream=STREAM)
        while (remaining := end - time.monotonic()) > 0:
            rows = self.query(node, 'routes', 'ROUTES_END', min(3, remaining))
            route = next((line for _, line in rows if line.startswith(route_prefix)), None)
            if route and re.search(r' snapshotOnly=true costMicros=\d+$', route):
                self.event('play-eligibility-observed', node=node, route=route)
                break
            self.wait(max(0, min(.15, end - time.monotonic())))
        else:
            raise StopProof('Play eligibility deadline expired;no Play sent')
        remaining = end - time.monotonic()
        if remaining <= 0:
            raise StopProof('Play eligibility deadline expired;no Play sent')
        self.event('play-request', node=node, stream=STREAM)
        reply_prefix = 'PLAY stream=' + STREAM + ' requested='
        rows = self.query(node, 'play ' + STREAM, reply_prefix, min(3, remaining))
        reply = next(line for _, line in rows if line.startswith(reply_prefix))
        self.event('play-response', node=node, response=reply)
        if reply != reply_prefix + 'true':
            raise StopProof('Play refused;preserve this run,do not retry silently')
        self.event('play-reply-accepted', node=node, stream=STREAM)
        while (remaining := end - time.monotonic()) > 0:
            v = self.video(node, min(3, remaining))
            if v['authorityValid'] and v['presented'] > 0:
                if self.m['epoch'] and self.m['epoch'] != v['epoch']:
                    raise StopProof('Clients selected different epoch')
                self.m['epoch'] = v['epoch']
                self.event('client-presentation-observed', node=node, epoch=v['epoch'], presented=v['presented'])
                return
            self.wait(max(0, min(.15, end - time.monotonic())))
        raise StopProof('No real client frames within20s')

    def warmup(self, active):
        fingerprint, _ = self.context(active)
        self.event('warmup-start', active=active)
        for _ in range(10):
            self.wait(1)
            value, _ = self.context(active)
            if value != fingerprint:
                raise StopProof('Context changed during fixed warm-up')
        self.event('warmup-end', active=active)

    def window(self, name, active):
        fingerprint, before = self.context(active)
        start = time.time_ns(); end = start + 60000000000
        self.event('window-start', name=name, start_ns=start)
        while time.time_ns() < end:
            self.wait(min(1, max(0, (end - time.time_ns()) / 1e9)))
            current, _ = self.context(active)
            if current != fingerprint:
                raise StopProof('Context changed inside fixed window;no post-hoc reselection')
            self.m['clock_samples'].append(now())
        _, after = self.context(active)
        w = {'name': name, 'start_ns': start, 'end_ns': end, 'active': active}
        self.m['windows'].append(w)
        self.m['client_counters'][name] = {n: [before[n], after[n]] for n in active}
        self.snapshots[name] = {'before': before, 'after': after, 'stable_context_sha256': fingerprint}
        self.event('window-end', name=name, end_ns=end)

    def stop(self, node):
        before = time.time_ns()
        rows = self.query(node, 'stop', 'STOP requested=true')
        reply = next(t for t, s in rows if 'STOP requested=true' in s)
        self.m['stops'][node] = {'before_ns': before, 'reply_ns': reply}
        self.event('stop', node=node, before_ns=before, reply_ns=reply)

    def start_captures(self):
        for name, (iface, direction, src, sport, dst, dport) in A.LINKS.items():
            filt = f'udp and src host {src} and src port {sport} and dst host {dst} and dst port {dport}'
            argv = self.prefixes['R'] + ['sh', '-c', 'echo OWNED_PID=$$; exec "$@"', 'capture',
                'tcpdump', '-n', '-i', iface, '-Q', direction, '-s', '0', '-U', '-B', '4096',
                '-w', str(self.output / 'captures' / (name + '.pcap')), filt]
            p = OwnedProcess(argv, self.output / 'logs' / (name + '-tcpdump.log'), capture=True)
            self.captures[name] = p
            rows = p.wait_lines(0, lambda rows: any('listening on ' + iface in s for _, s in rows), 5)
            ready = next(t for t, s in rows if 'listening on ' + iface in s)
            self.m['captures'].append({'observer': name, 'interface': iface, 'direction': direction,
                'file': 'captures/' + name + '.pcap', 'ready_ns': ready, 'filter': filt,
                'source': 'Router1 canonical capture'})

    def close_captures(self):
        if self.captures_closed:
            return
        after = self.links_snapshot('link-counters-after')
        for c in self.m['captures']:
            name = c['observer']; p = self.captures[name]
            c['ended_ns'] = time.time_ns()  # conservative cutoff:BEFORE requesting SIGINT
            outcome = p.finish(capture=True); c['flush_finished_ns'] = time.time_ns()
            c['cleanup'] = outcome; c['exit_code'] = outcome['wrapper_exit']
            text = p.log.read_text()
            written = re.search(r'(\d+) packets? captured', text)
            dropped = re.search(r'(\d+) packets? dropped by kernel', text)
            iface, direction = A.LINKS[name][:2]; counter = 'rx' if direction == 'in' else 'tx'
            start_value = self.before_interfaces[iface][counter].get('dropped')
            end_value = after[iface][counter].get('dropped')
            delta = end_value - start_value if isinstance(start_value, int) and isinstance(end_value, int) else None
            c['statistics'] = {'written': int(written.group(1)) if written else None,
                'kernel_dropped': int(dropped.group(1)) if dropped else None, 'interface_dropped': delta,
                'interface_counter_source': f'ip -s -j link {iface}/{counter}.dropped delta (all traffic)'}
            c['sha256'] = A.sha256(self.output / c['file'])
        self.captures_closed = True

    def cleanup(self):
        result = {}
        if self.captures and not self.captures_closed:
            try:
                self.close_captures()
            except Exception as ex:
                result['capture_cleanup_error'] = str(ex)
                for name, p in self.captures.items():
                    result[name] = p.finish(capture=True)
        for name in ['C1', 'C2', 'R', 'S', 'BOOT']:
            if name in self.processes:
                result[name] = self.processes[name].finish()
        sockets = {}
        for node in self.processes:
            sockets[node] = {}
            for flag, ports in [('-ltn', PORTS[node][0]), ('-lun', PORTS[node][1])]:
                try:
                    value = self.command(node, ['ss', '-H', flag], 'sockets-after-' + flag)
                    sockets[node][flag] = not any(re.search(r':' + str(p) + r'\s', value) for p in ports)
                except Exception as ex:
                    sockets[node][flag] = False
                    sockets[node]['error'] = str(ex)
        result['application_ports_free'] = sockets
        result['CORE_session_removed'] = False
        result['session_note'] = 'Externally created fresh session;operator must remove only this session and record confirmation'
        result['session_id_CORE'] = self.args.session_id
        write_json(self.output / 'cleanup.json', result)
        return result

    def execute(self):
        status, failure = 'INCONCLUSIVE', None
        try:
            self.preflight(); self.start_nodes(); self.start_captures()
            self.m['baseline'] = {'start_ns': time.time_ns()}
            self.event('baseline-start'); self.wait(10); self.event('baseline-end')
            self.m['baseline']['end_ns'] = self.m['baseline']['start_ns'] + 10000000000
            self.play('C1'); self.warmup(['C1']); self.window('W1', ['C1'])
            self.confirm('2-C1-alone')
            self.play('C2'); self.warmup(['C1', 'C2']); self.window('W2', ['C1', 'C2'])
            self.confirm('3-same-stream-two-clients')
            self.stop('C1'); self.wait(7); self.warmup(['C2']); self.window('W3', ['C2'])
            self.confirm('4-partial-stop-C2-continues')
            self.stop('C2'); self.wait(17); self.confirm('5-last-stop-quiet')
            self.close_captures(); self.m['clock_samples'].append(now())
            self.m['stable_context_verified'] = True
            write_json(self.output / 'manifest.json', self.m)
            # Separate bounded process:the analyzer's256MiB address-space cap
            # must NEVER be inherited by the Java application processes.
            self.command('R', [sys.executable, '-B', str(HERE / 'analyze-captures.py'), str(self.output)],
                         'capture-analysis', timeout=60, allow_failure=True)
            result = A.bounded_json(self.output / 'analysis.json'); status = result['status']
            if status != 'PASS':
                raise StopProof('Capture analysis ' + status + ':' + ';'.join(result['errors'][:3]))
            self.confirm('6-capture-analysis-and-limits')
        except Exception as ex:
            failure = str(ex)
            if isinstance(ex, StopProof) and ('Context changed' in failure or 'Play refused' in failure):
                status = 'FAIL'
        finally:
            outcome = self.cleanup()
            self.m['clock_samples'].append(now())
            write_json(self.output / 'manifest.json', self.m)
            write_json(self.output / 'counter-snapshots.json', self.snapshots)
            write_json(self.output / 'conditions.json', {'loss_percent': self.m['configured_loss_percent'],
                'dup_percent': self.m['configured_dup_percent'], 'mode': 'unchanged baseline,see preflight',
                'not_PDF_SLA': True, 'prune_target_ms': 7000})
            with (self.output / 'events.csv').open('w', newline='') as f:
                writer = csv.writer(f); writer.writerow(['wall_ns', 'mono_ns', 'event', 'details_json'])
                for e in self.events:
                    writer.writerow([e['wall_ns'], e['mono_ns'], e['event'], json.dumps(e)])
        bad = [n for n in NODES if n in outcome and not all([
            outcome[n].get('wrapper_exit') == 0, outcome[n].get('java_exit') == 0,
            outcome[n].get('pid_gone'),
            outcome[n].get('reader_terminated'), outcome[n].get('normal_deadline'),
            not outcome[n].get('logger_error')])]
        capture_bad = any(not c.get('cleanup', {}).get('reader_terminated')
                          or not c.get('cleanup', {}).get('pid_gone')
                          or not c.get('cleanup', {}).get('normal_deadline') for c in self.m['captures'])
        if bad or capture_bad or any(not v for row in outcome.get('application_ports_free', {}).values() for v in row.values()):
            status, failure = 'INCONCLUSIVE', 'Physical cleanup not confirmed:' + str(bad)
        if status == 'PASS':
            try:
                self.confirm('7-own-process-cleanup-and-remove-session')
            except StopProof as ex:
                status, failure = 'INCONCLUSIVE', str(ex)
        write_json(self.output / 'manual-report.json', {'kind': self.args.kind,
            'operator': self.args.operator, 'confirmations': self.confirmations,
            'human_stage_confirmations_complete': self.args.kind == 'human' and len(self.confirmations) == 7,
            'Test_approved': False, 'Denji_review': 'pending', 'CORE_session_removal': 'operator evidence required'})
        self.m['collection_result'] = {'status': status, 'failure': failure,
            'capture_analysis_only': True, 'full_G_CORE': 'pending session-removal/human/Test validation',
            'Test_approved': False, 'review': 'pending Denji'}
        write_json(self.output / 'manifest.json', self.m)
        with (self.output / 'report.md').open('a') as f:
            f.write('\n## Collection/cleanup\n\n' + json.dumps(self.m['collection_result'], indent=2) + '\n')
        with (self.output / 'checksums.sha256').open('w') as f:
            for p in sorted(self.output.rglob('*')):
                if p.is_file() and p.name != 'checksums.sha256':
                    f.write(A.sha256(p) + '  ' + str(p.relative_to(self.output)) + '\n')
        print(json.dumps({'status': status, 'failure': failure, 'output': str(self.output)}))
        return 0 if status == 'PASS' else 2


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest='operation', required=True)
    stagep = sub.add_parser('stage')
    stagep.add_argument('--repo', type=Path, required=True)
    stagep.add_argument('--destination', type=Path, required=True)
    runp = sub.add_parser('run')
    runp.add_argument('--runtime', type=Path, required=True)
    runp.add_argument('--output', type=Path, required=True)
    runp.add_argument('--prefixes', type=Path, required=True,
                      help='Operator-verified namespace argv prefixes,not shell strings')
    runp.add_argument('--environment', type=Path, required=True,
                      help='Actual image-inspect/session/version evidence;never fabricated by collector')
    runp.add_argument('--session-id', type=int, required=True)
    runp.add_argument('--core-session-confirmed', action='store_true')
    runp.add_argument('--java', type=Path, required=True)
    runp.add_argument('--operator', required=True)
    runp.add_argument('--kind', choices=['technical', 'human'], required=True)
    args = ap.parse_args()
    try:
        if args.operation == 'stage':
            print(json.dumps(stage(args.repo, args.destination), indent=2)); return 0
        if args.session_id <= 0 or not args.java.is_absolute() or not args.runtime.is_absolute():
            raise StopProof('Positive actual session ID and absolute runtime/java paths required')
        return Run(args).execute()
    except (StopProof, ValueError, OSError) as ex:
        print('INCONCLUSIVE: ' + str(ex)); return 2


if __name__ == '__main__':
    raise SystemExit(main())
