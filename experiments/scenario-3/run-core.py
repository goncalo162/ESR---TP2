#!/usr/bin/env python3
"""Stage and run one V-027 session or validate the profiles offline."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import uuid
import xml.etree.ElementTree as ET

from support import (CASES, CLIENTS, CLEANUP, GLOBAL, HERE, REPO, capture, load, manifest, manifest_path,
                     save, verify_inputs)

sys.path.insert(0, str(REPO / 'experiments/scenario-2/failures'))
core_setup = load('v026_core_setup', '', 'experiments/scenario-2/failures/prepare-core.py')
HOST_JAVA = core_setup.HOST_JDK / 'bin/java'
VOLUME = REPO / 'CORE/volume'
IDENTITY = core_setup.IDENTITY
PROFILE_PROBE = """
import java.nio.file.Path;
import java.util.Arrays;
import pt.uminho.esr.ott.config.ConfigurationLoader;

class ProfileProbe {
    public static void main(String[] args) throws Exception {
        for (var node : ConfigurationLoader.loadDeployment(Arrays.stream(args).map(Path::of).toList())) {
            System.out.printf("NODE %s %s %s %d %d%n", node.nodeId(), node.role(), node.advertisedHost(),
                    node.controlPort(), node.dataPort());
            for (var stream : node.streams()) {
                System.out.printf("STREAM %s %s %d %b%n", stream.streamId(), stream.serverId(),
                        stream.fps(), stream.loop());
            }
            System.out.println("RUNTIME " + node.nodeId() + " " + node.runtime());
        }
    }
}
"""


def command(*argv, timeout=15):
    return subprocess.check_output(argv, timeout=timeout, text=True, stderr=subprocess.STDOUT).strip()


def core(*argv, timeout=15):
    return command('docker', 'exec', 'core', *argv, timeout=timeout)


def sessions():
    return core_setup.sessions()


def require(condition, detail):
    if not condition:
        raise RuntimeError(detail)


def check_map(profile):
    root = ET.parse(REPO / profile['inputs']['cenario3.xml']['source']).getroot()
    pcs = {int(node.get('id')): node.get('name') for node in root.findall('./devices/device')
           if node.get('type') == 'PC'}
    interfaces = {}
    for link in root.findall('./links/link'):
        for index in (1, 2):
            node = int(link.get(f'node{index}'))
            if node in pcs:
                iface = link.find(f'iface{index}')
                require(iface.get('name') == 'eth0' and node not in interfaces, 'PC sem eth0 único')
                interfaces[node] = iface.get('ip4')
    nodes = profile['nodes']
    require(len(pcs) == 10 and {node['id'] for node in nodes.values()} == pcs.keys(), 'Mapa CORE incompleto')
    ports = set()
    for name, node in nodes.items():
        require(pcs[node['id']] == node['device'] and interfaces[node['id']] == node['host'],
                'PC/IP divergente para ' + name)
        for transport, port in (('tcp', node['control']), ('udp', node['data'])):
            if port is not None:
                addr = node['host'], transport, port
                require(addr not in ports, 'Endpoint repetido')
                ports.add(addr)
        require(all(name in nodes[peer]['neighbors'] for peer in node['neighbors']),
                'Grafo não é simétrico: ' + name)
    require(nodes['BOOT']['id'] == nodes['S1']['id'] != nodes['S2']['id'], 'Origens não estão em PCs distintos')


def check_config(profile, java):
    check_map(profile)
    jar = REPO / profile['inputs']['ott-streaming.jar']['source']
    with tempfile.TemporaryDirectory(prefix='v027-loader-') as tmp:
        probe = Path(tmp) / 'ProfileProbe.java'
        probe.write_text(PROFILE_PROBE)
        configs = [str(HERE / 'config' / f'{node}.properties') for node in profile['nodes']]
        rows = command(str(java), '-cp', str(jar), str(probe), *configs, timeout=30).splitlines()
    expected_nodes = {f"NODE {n} {p['role']} {p['host']} {p['control']} {p['data'] or 0}"
                      for n, p in profile['nodes'].items()}
    expected_streams = {f"STREAM {s['id']} {s['origin']} {s['fps']} {str(s['loop']).lower()}"
                        for s in profile['streams'].values()}
    require(set(row for row in rows if row.startswith('NODE ')) == expected_nodes, 'Loader e manifesto divergem')
    require(set(row for row in rows if row.startswith('STREAM ')) == expected_streams,
            'Streams do loader divergem do manifesto')
    return rows


def stage(profile, folder):
    need = sum((REPO / entry['source']).stat().st_size for entry in profile['inputs'].values())
    require(shutil.disk_usage(VOLUME).free >= need + 3 * 1024**3, 'Espaço insuficiente para JDK, media e PCAPs')
    folder.mkdir(parents=True)
    for logical, item in profile['inputs'].items():
        target = capture.within(folder, logical)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(REPO / item['source'], target)
    shutil.copyfile(manifest_path(), folder / 'config/manifest.json')
    shutil.copytree(core_setup.HOST_JDK, folder / 'java21', symlinks=True)
    (folder / 'x11').mkdir()
    shutil.copyfile(core_setup.HOST_XTST, folder / 'x11/libXtst.so.6')
    for path, digest in core_setup.RUNTIME_PINS.items():
        require(capture.sha256(folder / path) == digest, 'Runtime gráfico divergente: ' + path)
    for tool in ('support.py', 'oracles.py', 'collect.py'):
        shutil.copyfile(HERE / tool, folder / 'tools' / tool)
    probe = core_setup.DISPLAY_PROBE.replace('V-026-A', 'V-027')
    (folder / 'DisplayProbe.java').write_text(probe)
    verify_inputs(profile, folder, staged=True)


class CoreRun:
    def __init__(self, args, profile, folder):
        self.args = args
        self.profile = profile
        self.folder = folder
        self.inside = '/volume/' + folder.relative_to(VOLUME).as_posix()
        self.xml = self.inside + '/cenario3.xml'
        self.authorization = '/tmp/' + folder.name + '.Xauthority'
        self.session = None
        self.gui = False
        self.started_container = False
        self.checked_sessions = False
        self.deadline = time.monotonic() + GLOBAL
        self.proof = {'errors': []}

    def x11(self):
        display = os.environ.get('DISPLAY')
        require(display, 'V-027 exige DISPLAY X11 gráfico')
        cookies = command('xauth', 'nlist', display).splitlines()
        require(cookies, 'Autorização X11 em falta')
        with tempfile.NamedTemporaryFile(prefix='ott-v027-xauth-') as cookie:
            subprocess.run(['xauth', '-f', cookie.name, 'nmerge', '-'],
                           input=''.join('ffff' + row[4:] + '\n' for row in cookies),
                           check=True, text=True, timeout=10)
            command('docker', 'cp', cookie.name, 'core:' + self.authorization)
        return display

    def namespaces(self, session, display):
        prefixes, identities = {}, {}
        outer = core(*IDENTITY).splitlines()
        for role, node in self.profile['nodes'].items():
            channel = str(Path(session['dir']) / node['device'])
            proc = int(core('cat', channel + '.pid'))
            prefix = ['nsenter', '--target', str(proc), '--net', '--']
            ns = core(*prefix, *IDENTITY).splitlines()
            also = core('vcmd', '-c', channel, '--', *IDENTITY).splitlines()
            require(ns[0] == also[0] and ns[1:] == outer[1:], 'Identidade do namespace divergente: ' + role)
            prefixes[role] = prefix + ['env', 'DISPLAY=' + display, 'XAUTHORITY=' + self.authorization,
                                       'LD_LIBRARY_PATH=' + self.inside + '/x11:' + self.inside + '/java21/lib/server']
            identities[role] = {'pid': proc, 'identity': ns}
        save(self.folder / 'namespace-identities.json', identities)
        save(self.folder / 'prefixes.json', prefixes)
        return prefixes

    def paths(self, prefixes):
        nodes = self.profile['nodes']
        directions = {(name, peer) for name, node in nodes.items() for peer in node['neighbors']}
        directions.update((name, 'BOOT') for name in nodes if name not in ('BOOT', 'S1'))
        directions.update(('BOOT', name) for name in nodes if name not in ('BOOT', 'S1'))
        pending = set(directions)
        attempts, result = [], {}
        expires = min(self.deadline - 20, time.monotonic() + 45)
        while pending and time.monotonic() < expires:
            for src, dst in sorted(pending):
                if time.monotonic() >= expires:
                    break
                a, b = nodes[src]['host'], nodes[dst]['host']
                try:
                    route = json.loads(core(*prefixes[src], 'ip', '-j', '-4', 'route', 'get', b, 'from', a, timeout=3))
                    ping = core(*prefixes[src], 'ping', '-n', '-I', a, '-c', '1', '-W', '1', b, timeout=3)
                except (subprocess.SubprocessError, ValueError) as error:
                    attempts.append({'edge': [src, dst], 'error': str(getattr(error, 'output', error))})
                    continue
                require(bool(route), 'Rota vazia')
                result[src + '-' + dst] = {'route': route, 'ping': ping}
                pending.remove((src, dst))
            if pending:
                time.sleep(.25)
        save(self.folder / 'ip-paths.json', {'paths': result, 'attempts': attempts, 'pending': sorted(pending)})
        require(not pending, 'Preflight IP insuficiente nas duas direções')

    def collect(self):
        display = self.x11()
        launch = core('core-cli', '-js', 'xml', '-f', self.xml, '--start')
        (self.folder / 'session-launch.log').write_text(launch + '\n')
        answer = json.loads(launch)
        require(answer['result'], 'CORE recusou cenario3.xml')
        self.session = int(answer['session_id'])
        session = next((row for row in sessions() if row['id'] == self.session and row['file'] == self.xml), None)
        require(session and session['state'] == 'RUNTIME' and session['nodes'] == 25,
                'Sessão CORE fora do perfil de 25 equipamentos')
        save(self.folder / 'session.json', session)
        prefixes = self.namespaces(session, display)
        self.paths(prefixes)
        java = self.inside + '/java21/bin/java'
        for node in CLIENTS:
            result = core(*prefixes[node], java, self.inside + '/DisplayProbe.java', node)
            (self.folder / f'{node}-swing.log').write_text(result + '\n')
            require(result == 'SWING_WINDOW_VISIBLE ' + node, 'Janela Swing por comprovar: ' + node)
        if self.args.kind == 'human':
            command('docker', 'exec', '-d', '-e', 'DISPLAY=' + display,
                    '-e', 'XAUTHORITY=' + self.authorization, 'core',
                    'sh', '-c', 'echo $$ > "$1/core-gui.pid"; exec core-gui --session "$2" > "$1/core-gui.log" 2>&1',
                    'gui-wrapper', self.inside, str(self.session))
            self.gui = True
        self.proof['environment'] = {
            'core_image': command('docker', 'inspect', 'core', '--format', '{{.Image}}'),
            'java': core('sh', '-c', '"$1" -version 2>&1', 'java21', java),
            'volume': core('df', '-P', self.inside),
            'tools': {tool.name: capture.sha256(tool) for tool in (self.folder / 'tools').glob('*.py')},
        }
        remaining = int(self.deadline - time.monotonic()) - 25
        require(remaining > CLEANUP, 'Saldo insuficiente após preflight')
        return subprocess.run(['docker', 'exec', *(['-it'] if self.args.kind == 'human' else []),
            'core', 'python3', '-B', self.inside + '/tools/collect.py',
            '--runtime', self.inside, '--case', self.args.case, '--kind', self.args.kind,
            '--operator', self.args.operator, '--session', str(self.session),
            '--manifest-sha256', capture.sha256(manifest_path()), '--budget', str(remaining)],
            timeout=remaining + 5).returncode

    def close(self):
        if not self.checked_sessions:
            return
        before = sessions()
        owned = next((r for r in before if r['file'] == self.xml
                      and (self.session is None or r['id'] == self.session)), None)
        gui_identity = None
        canvas_tracked = not self.gui
        if self.gui:
            pidfile = self.folder / 'core-gui.pid'
            if pidfile.exists():
                canvas_tracked = True
                pid = str(int(pidfile.read_text()))
                try:
                    identity = core('ps', '-p', pid, '-o', 'args=', '--no-headers')
                except subprocess.CalledProcessError as error:
                    if error.returncode != 1:
                        raise
                else:
                    if identity.split()[-3:] == ['/usr/local/bin/core-gui', '--session', str(self.session)]:
                        gui_identity = (pid, identity)
                        core('kill', '-TERM', pid)
        residuals = [row for row in core('ps', '-eo', 'pid,comm,args').splitlines() if self.inside + '/' in row
                     and any(x in row for x in ('OttApplication', 'tcpdump ', '/tools/collect.py', 'DisplayProbe.java'))]
        self.proof['own_processes_remaining'] = residuals
        if owned and not residuals:
            self.proof['session_delete'] = core('core-cli', '-js', 'session', '-i', str(owned['id']), 'delete')
        after = sessions()
        self.proof['session_removed'] = not any(r['file'] == self.xml for r in after)
        if gui_identity is not None:
            pid, identity = gui_identity
            until = time.monotonic() + 3
            while time.monotonic() < until:
                try:
                    if core('ps', '-p', pid, '-o', 'args=', '--no-headers', timeout=2) != identity:
                        gui_identity = None
                        break
                except subprocess.CalledProcessError as error:
                    if error.returncode != 1:
                        raise
                    gui_identity = None
                    break
                time.sleep(.1)
        self.proof['canvas_closed'] = canvas_tracked and gui_identity is None
        core('sh', '-c', 'if [ -e "$1" ]; then unlink "$1"; fi', 'xauth-cleanup', self.authorization)
        require(not residuals and self.proof['session_removed'] and self.proof['canvas_closed'],
                'Fecho da sessão própria por confirmar')
        if self.started_container and not after:
            command('docker', 'stop', 'core')

    def run(self):
        exit_code = 1
        try:
            status = command('docker', 'inspect', 'core', '--format', '{{.State.Status}}')
            require(status in ('running', 'exited'), 'Contentor CORE indisponível: ' + status)
            if status == 'exited':
                command('docker', 'start', 'core')
                self.started_container = True
            self.proof['sessions_before'] = core_setup.wait_daemon()
            self.checked_sessions = True
            exit_code = self.collect()
        except (RuntimeError, ValueError, OSError, subprocess.SubprocessError, KeyboardInterrupt) as error:
            self.proof['errors'].append(str(error) or 'Execução interrompida')
        finally:
            try:
                self.close()
            except (RuntimeError, ValueError, OSError, subprocess.SubprocessError) as error:
                self.proof['errors'].append(str(error))
            self.proof['collector_exit'] = exit_code
            self.proof['session_id'] = self.session
            self.proof['status'] = 'PASS' if (exit_code == 0 and not self.proof['errors']
                                             and self.proof.get('session_removed')) else 'NOT_ACCEPTED'
            save(self.folder / 'close-observed.json', self.proof)
            if not self.proof.get('own_processes_remaining'):
                evidence = [path for path in self.folder.iterdir() if path.is_file()]
                evidence.extend(path for path in (self.folder / 'run').rglob('*') if path.is_file())
                evidence.extend(path for path in (self.folder / 'tools').glob('*.py'))
                (self.folder / 'evidence.sha256').write_text(''.join(
                    f'{capture.sha256(path)}  {path.relative_to(self.folder)}\n' for path in sorted(evidence)))
        return 0 if self.proof['status'] == 'PASS' else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument('--check-config', action='store_true')
    action.add_argument('--case', choices=CASES)
    parser.add_argument('--kind', choices=('technical', 'human'), default='technical')
    parser.add_argument('--operator', default='Codex')
    args = parser.parse_args()
    require(args.kind != 'human' or (args.case and args.operator != 'Codex' and sys.stdin.isatty()),
            'O manual exige caso, operador humano identificado e terminal interativo')
    profile = manifest()
    verify_inputs(profile, REPO)
    rows = check_config(profile, HOST_JAVA)
    if args.check_config:
        print('\n'.join(rows))
        return 0
    run_id = datetime.now(timezone.utc).strftime('imp028-%Y%m%dT%H%M%SZ-') + uuid.uuid4().hex[:8]
    folder = VOLUME / 'ott' / run_id
    print('EVIDENCIA=' + str(folder), flush=True)
    stage(profile, folder)
    (folder / 'config-loader.log').write_text('\n'.join(rows) + '\n')
    return CoreRun(args, profile, folder).run()


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as error:
        print(getattr(error, 'output', None) or str(error), file=sys.stderr)
        sys.exit(1)
