#!/usr/bin/env python3
"""V-035 on Linux: owned JVMs, real TCP and relay deaths on localhost."""
import argparse
import datetime as dt
import importlib.util
import json
from pathlib import Path
import re
import shutil
import signal
import socket
import subprocess
import tempfile
import time
import uuid

ROOT = Path(__file__).resolve().parents[4]
BOLT = ROOT / 'experiments/construction/036-overlay'
FIXED = BOLT / 'test-01/fixed-artifact.json'
ORIGINAL = ROOT / 'experiments/overlay-recovery/run-manual.py'
spec = importlib.util.spec_from_file_location('v034_observation', ORIGINAL)
v034 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v034)
Child, sha, save, utc = v034.Child, v034.sha, v034.save, v034.utc
FIXTURE = BOLT / 'implement-q-c-65-01/process-runs/6287f424-8a53-4871-97b4-08f200cc3a90/video1.Mjpeg'
TTL = 60_000_000_000


class Run(v034.Run):
    def __init__(self, args):
        self.args = args
        self.operator = args.operator
        self.java = Path(args.java).resolve()
        self.javac = self.java.with_name('javac')
        self.fixed = json.loads(FIXED.read_text())
        self.jar = ROOT / self.fixed['JAR']['path']
        self.jar_hash = self.fixed['JAR']['sha256']
        self.helper_hash = sha(v034.HELPER)
        self.started = utc()
        self.actions, self.checks, self.graphs, self.all_children, self.confirmations = [], [], [], [], []
        self.suspended = set()
        runs = BOLT / ('test-manual-runs' if args.kind == 'human' else 'test-01/real-jvm-runs')
        runs.mkdir(parents=True, exist_ok=True)
        self.path = Path(tempfile.mkdtemp(prefix=dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ-'), dir=runs))
        self.log = (self.path / 'run.log').open('x')
        self.message('EVIDENCE ' + str(self.path))

    def confirm(self, stage, observation):
        self.message(f'{stage} — {observation}')
        if self.args.kind == 'human':
            answer = input('Inspecionaste e confirmas esta etapa? [sim/nao] ').strip().lower()
            self.confirmations.append({'stage': stage, 'answer': answer, 'at': utc()})
            self.check(answer == 'sim', 'Confirmação pessoal de ' + stage)

    def prepare(self):
        for path, digest in self.fixed['observation_dependencies'].items():
            self.check(sha(ROOT / path) == digest, 'Observador fixado: ' + path)
        manifest = ROOT / self.fixed['source_POM_manifest']
        self.check(sha(manifest) == self.fixed['source_POM_manifest_sha256'], 'Manifesto de fontes fixado')
        for path, digest in json.loads(manifest.read_text()).items():
            if sha(ROOT / self.fixed['archived_sources'] / path) != digest or sha(ROOT / path) != digest:
                raise ValueError('Fonte ou POM diverge da versão aprovada: ' + path)
        super().prepare()
        for src in (FIXED, Path(__file__), ORIGINAL, v034.HELPER):
            shutil.copyfile(src, self.path / (src.name + '.input'))
        self.confirm('Versão', 'JDK21 e 79 fontes/POM conferidos. SHA-256 do JAR ' + self.jar_hash)

    def mark(self, action, child):
        self.actions.append({'at': utc(), 'action': action, 'node': child.ident, 'pid': child.proc.pid,
                             'start_identity': child.start_identity})

    def suspend(self, child):
        self.check(child.proc.poll() is None and child.identity() == child.start_identity,
                   'PID do ensaio confirmado antes de SIGSTOP: ' + child.ident)
        child.proc.send_signal(signal.SIGSTOP)
        self.suspended.add(child)
        self.mark('SIGSTOP-owned-JVM', child)
        deadline = time.monotonic() + 2
        while time.monotonic() < deadline:
            if re.search(r'^State:\s+T', Path(f'/proc/{child.proc.pid}/status').read_text(), re.M):
                return
            time.sleep(.005)
        raise TimeoutError('JVM não suspensa: ' + child.ident)

    def resume(self, child):
        child.proc.send_signal(signal.SIGCONT)
        self.suspended.remove(child)
        self.mark('SIGCONT-owned-JVM', child)

    @staticmethod
    def candidates(states, node):
        return states[node]['payload']['candidates']

    def learned(self, child, initial, before, lost, remaining, target):
        session = initial['payload']['sessions'][lost]
        survivor = initial['payload']['sessions'][remaining]
        downs = [r for r in child.events('NeighborDown') if r['payload']['data']['session'] == session]
        for down in downs:
            for record in child.events('DiscoveryAccepted'):
                if record['nano'] < down['nano']:
                    continue
                event = record['payload']['data']
                source = event['source']
                if (event['lostConnectionId'] != session['connectionId'] or
                        source['nodeId'] != remaining or source['instanceId'] != survivor['instanceId'] or
                        source['connectionId'] != survivor['connectionId'] or target not in event['availableCandidateIds'] or
                        not event['lossAtNanos'] < event['queryStartedNanos'] <= event['learnedNanos'] or
                        not 0 <= event['learnedNanos'] - event['queryStartedNanos'] < 2_000_000_000 or
                        not 0 <= before['nano'] - event['queryStartedNanos'] < TTL or event['generation'] <= 0):
                    continue
                for candidate in before['payload']['candidates']:
                    if candidate['nodeId'] == target and candidate['state'] == 'AVAILABLE':
                        for proof in candidate['sources']:
                            if (proof['source'] == source and proof['generation'] == event['generation'] and
                                    proof['ttlNanos'] == TTL and all(proof[k] == event[k] for k in ('queryStartedNanos', 'learnedNanos'))):
                                return {'down': down, 'accepted': record, 'proof': proof}
        return None

    def graph(self, name, deeper=False, reverse=False, alternate_ids=False, mode='local'):
        folder = self.path / name
        folder.mkdir()
        client, origin = ('ZC', 'AS') if alternate_ids else ('C', 'S')
        anchor = 'R1' if deeper else origin
        pair = ('R2', 'R3') if deeper else ('R1', 'R2')
        first, second = pair[::-1] if reverse else pair
        edges = ({origin: [anchor], anchor: [origin, *pair], **{r: [anchor, client] for r in pair}, client: list(pair)}
                 if deeper else {origin: list(pair), **{r: [origin, client] for r in pair}, client: list(pair)})
        roles = {n: 'SERVER' if n == origin else 'CLIENT' if n == client else 'RELAY' for n in edges}
        ports, reserved = [], []
        try:
            for _ in range(1 + 2 * len(edges)):
                sock = socket.socket(); reserved.append(sock); sock.bind(('127.0.0.1', 0)); ports.append(sock.getsockname()[1])
        finally:
            for sock in reserved:
                sock.close()
        common = 'bind.host=127.0.0.1\nadvertised.host=127.0.0.1\n'
        profiles = {'BOOT': folder / 'BOOT.properties'}
        profiles['BOOT'].write_text(f'node.id=BOOT\nnode.role=BOOTSTRAP\n{common}control.port={ports[0]}\ntopology.file=topology.properties\n')
        topo = 'node.ids=' + ','.join(edges) + '\n'
        streams = ['00000000-0000-4000-8000-000000000001', '00000000-0000-4000-8000-000000000002']
        stream_config = 'stream.ids=' + ','.join(streams) + '\n'
        for i, stream in enumerate(streams, 1):
            fixture = f'video{i}.Mjpeg'
            shutil.copyfile(FIXTURE.with_name(fixture), folder / fixture)
            stream_config += f'stream.{stream}.title=Control fixture {i}\nstream.{stream}.file={fixture}\nstream.{stream}.fps=10\nstream.{stream}.loop=true\n'
        (folder / 'streams.properties').write_text(stream_config)
        for i, (n, peers) in enumerate(edges.items()):
            ctrl, data = ports[1+2*i:3+2*i]
            topo += f'node.{n}.host=127.0.0.1\nnode.{n}.controlPort={ctrl}\nnode.{n}.dataPort={data}\nnode.{n}.role={roles[n]}\nnode.{n}.neighbors={",".join(peers)}\n'
            profiles[n] = folder / (n + '.properties')
            media = f'streams.file=streams.properties\nmedia.base={folder}\n' if n == origin else ''
            profiles[n].write_text(f'node.id={n}\nnode.role={roles[n]}\n{common}control.port={ctrl}\ndata.port={data}\nbootstrap.host=127.0.0.1\nbootstrap.port={ports[0]}\n{media}')
        (folder / 'topology.properties').write_text(topo)
        validate = [str(self.java), '-cp', self.classpath, 'ManualV034Node', 'validate', *map(str, profiles.values())]
        result = subprocess.run(validate, capture_output=True, text=True, timeout=10)
        (folder / 'offline-validation.log').write_text(result.stdout + result.stderr)
        self.check(result.returncode == 0, name + ' perfis validados antes do arranque')
        token = uuid.uuid4().hex
        children = {}
        for n in profiles:
            child = Child(self, n, roles.get(n, 'BOOTSTRAP'), profiles[n], self.classpath, token)
            self.all_children.append(child)
            children[n] = child
            child.ready()
        initial = self.wait_graph(children, edges)
        boot = children['BOOT']
        self.check(all(not self.candidates(initial, n) and not children[n].events('DiscoveryAccepted') for n in edges), name + ' cache inicial vazia e nenhum DiscoveryAccepted')
        save(folder / '01-initial.json', initial)
        self.mark('quit-bootstrap', boot)
        self.check(boot.quit() == 0, name + ' bootstrap terminou antes das mortes')
        self.confirm(name + ' / arranque', 'Todos os enlaces previstos ACTIVE, caches vazias e bootstrap parado. ' + str(folder / '01-initial.json'))
        targets = {client: anchor} if deeper else {client: origin, origin: client}
        if mode == 'no-interval':
            for n in targets:
                self.suspend(children[n])
            children[first].kill_relay()
            children[second].kill_relay()
            for n in targets:
                self.resume(children[n])
            deadline = time.monotonic() + 12
            while True:
                state = self.snapshot('isolated', children)
                if all(state[n]['payload']['recovery']['reason'] == 'NO_CANDIDATE' for n in targets):
                    break
                if time.monotonic() >= deadline:
                    raise TimeoutError('NO_CANDIDATE ausente: ' + repr(state))
                time.sleep(.05)
            for n in targets:
                self.check(not state[n]['payload']['sessions'] and not self.candidates(state, n)
                           and not children[n].events('RepairStarted') and not children[n].events('DiscoveryAccepted'), name + f' {n} isolado sem prova e sem reparação')
            save(folder / '02-no-candidate.json', state)
            final = state
            physical = []
        else:
            children[first].kill_relay()
            remaining = {n: [p for p in peers if p != first] for n, peers in edges.items() if n != first}
            self.wait_graph(children, remaining)
            def await_learning():
                deadline = time.monotonic() + 12
                while time.monotonic() < deadline:
                    state = self.snapshot('between-losses', children)
                    witnesses = {n: self.learned(children[n], initial[n], state[n], first, second, t) for n,t in targets.items()}
                    if all(witnesses.values()):
                        return state, witnesses
                    time.sleep(.05)
                raise TimeoutError('DiscoveryAccepted correlacionado e prova AVAILABLE ausentes: ' + name)
            between, witnesses = await_learning()
            save(folder / '02-between-deaths.json', {'state': between, 'witnesses': witnesses})
            self.confirm(name + ' / primeira perda', f'{first} morreu. {client} aceitou {anchor} via {second}, após o Down. {client} mantém só {second} ACTIVE. ' + str(folder / '02-between-deaths.json'))
            between, witnesses = await_learning()
            for n, peers in remaining.items():
                self.check(set(between[n]['payload']['sessions']) == set(peers) and not children[n].events('RepairStarted'), name + f' {n} sem reparação prematura')
            if deeper:
                self.check(not self.candidates(between, anchor), name + ' âncora passou 3→2 e não aprendeu C')
            save(folder / '03-before-second-death.json', {'state': between, 'witnesses': witnesses})
            paused = children[anchor]
            if mode == 'local':
                self.suspend(paused)
            children[second].kill_relay()
            if mode == 'local':
                try:
                    children[client].wait(lambda: children[client].events('RepairStarted'), 3)
                finally:
                    self.resume(paused)
            end_edges = ({origin: [anchor], anchor: [origin, client], client: [anchor]} if deeper else {origin: [client], client: [origin]})
            final = self.wait_graph(children, end_edges)
            selections = {}
            for n, t in targets.items():
                down = [r for r in children[n].events('NeighborDown') if r['payload']['data']['session'] == between[n]['payload']['sessions'][second]]
                self.check(len(down) == 1, name + f' {n} confirmou a segunda perda')
                selections[n] = children[n].events('RepairStarted')
                for r in selections[n]:
                    a = r['payload']['data']['attempt']
                    self.check(a['targetId'] == t and r['nano'] >= down[0]['nano'] and
                               all(a[k] == witnesses[n]['proof'][k] for k in ('source','generation','queryStartedNanos','ttlNanos')) and
                               0 <= a['selectedAtNanos'] - a['queryStartedNanos'] < TTL,
                               name + f' {n} selecionou em isolamento a prova original')
            self.check(bool(selections[client]) if mode == 'local' else any(selections.values()), name + ' seleção local observada')
            for n, peers in end_edges.items():
                self.check((final[n]['pid'], final[n]['instance']) == (initial[n]['pid'], initial[n]['instance']), name + f' {n} mesmo PID e instância')
                for peer in peers:
                    if peer in initial[n]['payload']['sessions']:
                        old = initial[n]['payload']['sessions'][peer]
                        self.check(final[n]['payload']['sessions'][peer] == old and not any(r['payload']['data']['session'] == old for r in children[n].events('NeighborDown')), name + f' {n}–{peer} mesma sessão e zero Down')
                    else:
                        ups = [r for r in children[n].events('NeighborUp') if r['payload']['data']['session']['nodeId'] == peer]
                        self.check(len(ups) == 1 and not any(r['payload']['data']['session']['nodeId'] == peer for r in children[n].events('NeighborDown')), name + f' {n}–{peer} um Up e zero Down')
            physical = self.ss(folder, 'repaired', children, (client, anchor))
            if deeper:
                self.ss(folder, 'healthy', children, (origin, anchor))
            save(folder / '04-repaired.json', {'state': final, 'selections': selections, 'physical': physical})
            self.confirm(name + ' / reparação', f'{second} morreu. RepairStarted em isolamento e um TCP físico {client}–{anchor}. ' + ('S–R1 preservado nos dois sentidos. ' if deeper and not alternate_ids else '') + str(folder / '04-repaired.json'))
        self.check(boot.proc.poll() == 0, name + ' bootstrap permaneceu parado')
        for n in final:
            children[n].send('quit')
        self.check(all(children[n].finish() == 0 for n in final), name + ' JVMs sobreviventes terminaram com código 0')
        for port in ports:
            with socket.socket() as sock:
                sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                sock.bind(('127.0.0.1', port))
        self.check(all(c.proc.poll() is not None and not c.reader.is_alive() for c in children.values()), name + ' sem processos ou leitores pendentes, portas TCP reutilizáveis')
        graph = {'graph': name, 'mode': mode, 'order': [first, second], 'client': client, 'anchor': anchor,
                 'physical_tcp': physical, 'exits': {n: c.proc.returncode for n,c in children.items()}, 'ports': ports}
        if mode != 'no-interval':
            graph['initiators'] = [n for n, values in selections.items() if values]
        save(folder / 'result.json', graph)
        self.graphs.append(graph)
        self.confirm(name + ' / fecho', 'Processos e leitores terminados, portas TCP reutilizáveis. ' + str(folder / 'result.json'))

    def execute(self):
        failure = None
        try:
            self.prepare()
            cases = [
                ('losango-C-menor', {}),
                ('assimetrico-C-menor', {'deeper': True}),
                ('losango-ordem-inversa-C-maior', {'reverse': True, 'alternate_ids': True}),
                ('assimetrico-C-maior', {'deeper': True, 'reverse': True, 'alternate_ids': True}),
                ('losango-iniciacao-livre', {'mode': 'concurrent'}),
                ('losango-sem-intervalo', {'mode': 'no-interval'}),
            ]
            for name, options in (cases[:2] if self.args.kind == 'human' else cases):
                self.graph(name, **options)
            self.check(sha(self.jar) == self.jar_hash, 'JAR reconferido após o ensaio')
        except BaseException as error:
            failure = repr(error)
            self.message('CHECK_FAILED ' + failure)
        finally:
            cleanup_errors = []
            for child in self.all_children:
                try:
                    if child in self.suspended and child.proc.poll() is None:
                        self.resume(child)
                    if child.proc.poll() is None:
                        self.mark('cleanup-kill-owned-JVM', child)
                        child.proc.kill()
                    if child.reader.is_alive() or not child.proc.stdin.closed:
                        child.finish()
                except Exception as error:
                    cleanup_errors.append(repr(error))
            pending = [c.proc.pid for c in self.all_children if c.proc.poll() is None or c.reader.is_alive()]
            save(self.path / 'actions.json', self.actions)
            save(self.path / 'report.json', {'kind': self.args.kind, 'operator': self.operator, 'started_at': self.started,
                 'finished_at': utc(), 'jar_sha256': self.jar_hash, 'graphs': self.graphs, 'checks': self.checks,
                 'confirmations': self.confirmations, 'human_test_approval': 'pending external confirmation',
                 'passed': not (failure or pending or cleanup_errors), 'error': failure,
                 'cleanup_errors': cleanup_errors, 'pending': pending,
                 'files': {str(p.relative_to(self.path)): sha(p) for p in self.path.rglob('*') if p.is_file() and p.name != 'run.log'}})
            self.message('REPORT=' + str(self.path / 'report.json'))
            self.log.close()
        return int(bool(failure or pending or cleanup_errors))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--kind', required=True, choices=('automatic', 'human'))
    parser.add_argument('--operator', required=True)
    parser.add_argument('--java', default='/usr/lib/jvm/java-21-openjdk-amd64/bin/java')
    raise SystemExit(Run(parser.parse_args()).execute())
