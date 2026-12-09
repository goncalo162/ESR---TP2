#!/usr/bin/env python3
"""Stage and inspect an owned CORE session for V-026-A."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import uuid

import a5_profile

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
# Ambiente local 2026-12-08: usar JDK interno do contentor 'core' (glibc 2.35).
# O JDK do host (glibc 2.44) nao corre dentro do contentor; o do contentor
# tem os hashes originais abaixo.
HOST_JDK = Path('/usr/lib/jvm/java-21-openjdk-amd64')  # dentro do contentor
HOST_XTST = Path('/usr/lib/libXtst.so.6')              # dentro do contentor
RUNTIME_PINS = {
    'java21/bin/java': '880a7ed17c73bba9418de7f3ce4702a354a4d4c105e0da34c58e621139a8a31b',
    'java21/lib/libawt_xawt.so': '36e9e8e36859929974cbdac0f3c691aed523eba525a4a2d570fa78e6560ab145',
    'x11/libXtst.so.6': '4198b32dc9fba7dfc0ee2bb1b6bc85067c89adfc68d0279059ad82c207cc3c35',
}
# No staging, nao copiamos o JDK do host; usamos o path do contentor.
CORE_JDK = '/usr/lib/jvm/java-21-openjdk-amd64'
CORE_XTST = '/usr/lib/x86_64-linux-gnu/libXtst.so.6'
MANIFEST = '356368b3c406c143ac4d8cb7cb1d32f8d57d051304a0e4a8443d10a02abf0db1'
D22_MANIFEST = 'f997d9e8dd8a6fd3d374fe8db323ee3036abd5e31c7f0040fad711d0f6d57996'
DEVICES = {'BOOT': 'Servidor', 'S': 'Servidor', 'R1': 'Router1', 'R2': 'Router2',
           'R3': 'Router3', 'C1': 'Cliente1', 'C2': 'Cliente2'}
HOSTS = dict(zip(DEVICES, ('10.0.0.20', '10.0.0.20', '10.0.0.1', '10.0.4.1',
                           '10.0.5.1', '10.0.4.20', '10.0.5.20')))
EDGES = [('S', 'R1'), ('R1', 'R2'), ('R1', 'R3'), ('R2', 'C1'), ('R2', 'C2'),
         ('R3', 'C1'), ('R3', 'C2')]
D22_EDGES = [('S', 'R2'), ('S', 'R3'), ('R2', 'C1'), ('R3', 'C1'), ('S', 'C1')]
D22_NODES = ('BOOT', 'S', 'R2', 'R3', 'C1')
IDENTITY = ('sh', '-c', 'readlink /proc/self/ns/net; readlink /proc/self/ns/pid; readlink /proc/self/ns/time')
DISPLAY_PROBE = """
import javax.swing.*;
import java.awt.*;
class DisplayProbe {
    public static void main(String[] args) throws Exception {
        if (GraphicsEnvironment.isHeadless()) throw new IllegalStateException("Headless");
        SwingUtilities.invokeAndWait(() -> {
            JFrame frame = new JFrame("V-026-A CORE preflight " + args[0]);
            try {
                frame.add(new JLabel("JDK21 Swing / X11"));
                frame.pack();
                frame.setVisible(true);
                Toolkit.getDefaultToolkit().sync();
                if (!frame.isShowing()) throw new IllegalStateException("No visible window");
                System.out.println("SWING_WINDOW_VISIBLE " + args[0]);
            } finally { frame.dispose(); }
        });
    }
}
"""


def require(condition, detail):
    if not condition:
        raise RuntimeError(detail)


def sha(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def save(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n')


def command(*argv):
    return subprocess.check_output(argv, timeout=15, text=True, stderr=subprocess.STDOUT).strip()


def core(*argv):
    return command('docker', 'exec', 'core', *argv)


def sessions():
    return json.loads(core('core-cli', '-js', 'query', 'sessions'))


def wait_daemon():
    deadline = time.monotonic() + 15
    while True:
        try:
            return sessions()
        except (json.JSONDecodeError, subprocess.SubprocessError):
            if time.monotonic() >= deadline:
                raise
            time.sleep(.25)


def stage(destination, proof, d22=False, profile=None):
    volume = (REPO / 'CORE/volume').resolve()
    require(volume in destination.parents and not destination.exists(), 'New directory inside CORE volume required')
    require(shutil.disk_usage(volume).free >= 3 * 1024**3, 'Space for staging and 2 GiB collection reserve required')
    local_tools = sorted(HERE.glob('*.py'))
    for path in local_tools:
        compile(path.read_text(), str(path), 'exec')
    manifest = HERE.parent / ('config/d22/manifest.json' if d22 else 'config/manifest.json')
    manifest_hash = D22_MANIFEST if d22 else MANIFEST
    if profile == a5_profile.NAME:
        manifest = HERE.parent / 'config' / a5_profile.NAME / 'manifest.json'
        manifest_hash = a5_profile.MANIFEST
    require(sha(manifest) == manifest_hash, 'Scenario manifest differs from the approved staging inputs')
    inputs = json.loads(manifest.read_text())['inputs']
    paths = {name: REPO / rec['source'] for name, rec in inputs.items()}
    for name, source in paths.items():
        require(sha(source) == inputs[name]['sha256'], 'Input hash mismatch: ' + name)
    # Validar runtime dentro do contentor (onde e executavel).
    runtime_sources = {'java21/bin/java': '/usr/lib/jvm/java-21-openjdk-amd64/bin/java',
                       'java21/lib/libawt_xawt.so': '/usr/lib/jvm/java-21-openjdk-amd64/lib/libawt_xawt.so',
                       'x11/libXtst.so.6': '/usr/lib/x86_64-linux-gnu/libXtst.so.6'}
    for name, source in runtime_sources.items():
        actual = core('sha256sum', source).split()[0]
        require(actual == RUNTIME_PINS[name], 'Runtime changed in container: ' + name)
    destination.mkdir(parents=True)
    for name, source in paths.items():
        target = destination / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        require(sha(target) == inputs[name]['sha256'], 'Staged copy hash mismatch: ' + name)
    shutil.copyfile(manifest, destination / 'config/manifest.json')
    # Usar JDK interno do contentor via symlink no volume partilhado.
    (destination / 'java21').symlink_to(CORE_JDK, target_is_directory=True)
    (destination / 'x11').mkdir()
    (destination / 'x11/libXtst.so.6').symlink_to(CORE_XTST)
    # Validar hashes dentro do contentor (onde o JDK e executavel).
    for name, expected in RUNTIME_PINS.items():
        rel = name.split('/', 1)[1]
        actual = core('sha256sum', '/usr/lib/jvm/java-21-openjdk-amd64/' + rel if name.startswith('java21') else '/usr/lib/x86_64-linux-gnu/libXtst.so.6').split()[0]
        require(actual == expected, 'Runtime hash mismatch in container: ' + name)
    (destination / 'DisplayProbe.java').write_text(DISPLAY_PROBE)
    tools = destination / 'tools'
    tools.mkdir()
    for name in ('analyze-captures.py', 'measure-run.py'):
        shutil.copyfile(REPO / 'experiments/scenario-1/tools' / name, tools / name)
    for path in local_tools:
        shutil.copyfile(path, tools / path.name)
    save(proof / 'staging.json', {'manifest_sha256': manifest_hash, 'inputs': inputs,
                                 'runtime_sources': {name: {'path': src, 'sha256': RUNTIME_PINS[name]}
                                                     for name, src in runtime_sources.items()},
                                 'tools_sha256': {path.name: sha(path) for path in tools.iterdir()}})


def inspect_paths(prefixes, proof, d22=False):
    pairs = (D22_EDGES if d22 else EDGES) + [(role, 'BOOT') for role in prefixes if role != 'BOOT']
    directions = set(pairs) | {(b, a) for a, b in pairs}
    deadline = time.monotonic() + 45
    pending = sorted(directions)
    paths, attempts = {}, []
    while pending:
        for source, target in pending[:]:
            if time.monotonic() >= deadline:
                save(proof / 'path-attempts.json', attempts)
                raise RuntimeError(f'IP reachability unproven for {pending}')
            key = source + '-' + target
            try:
                route = json.loads(core(*prefixes[source], 'ip', '-j', 'route', 'get', HOSTS[target],
                                        'from', HOSTS[source]))
                ping = core(*prefixes[source], 'ping', '-n', '-I', HOSTS[source], '-c', '1', '-W', '1',
                            HOSTS[target])
            except (subprocess.CalledProcessError, json.JSONDecodeError, subprocess.TimeoutExpired) as error:
                message = getattr(error, 'output', None) or str(error)
                attempts.append({'path': key, 'status': 'failed', 'detail': str(message)})
            else:
                paths[key] = {'route': route, 'ping': ping}
                pending.remove((source, target))
                attempts.append({'path': key, 'status': 'passed'})
        if pending:
            time.sleep(.25)
    save(proof / 'path-attempts.json', attempts)
    save(proof / 'ip-paths.json', paths)


def namespace_prefixes(directory, inside, session, display, authority, proof, d22=False):
    outer = core(*IDENTITY).splitlines()
    prefixes, identities = {}, {}
    roles = D22_NODES if d22 else DEVICES
    for role in roles:
        device = DEVICES[role]
        channel = f"{session['dir']}/{device}"
        pid = int(core('cat', channel + '.pid'))
        prefix = ['nsenter', '--target', str(pid), '--net', '--']
        actual = core(*prefix, *IDENTITY).splitlines()
        via_vcmd = core('vcmd', '-c', channel, '--', *IDENTITY).splitlines()
        require(len(actual) == len(via_vcmd) == 3 and via_vcmd[0] == actual[0] and actual[1:] == outer[1:],
                'Namespace identity differs for ' + role)
        ip_rows = json.loads(core(*prefix, 'ip', '-j', '-4', 'addr'))
        ips = [ip['local'] for row in ip_rows for ip in row.get('addr_info', [])]
        require(HOSTS[role] in ips, 'Advertised address absent for ' + role)
        require(all(row.get('mtu', 0) >= 1280 for row in ip_rows), 'Unexpected MTU for ' + role)
        prefixes[role] = prefix + ['env', 'DISPLAY=' + display, 'XAUTHORITY=' + authority,
                                   'LD_LIBRARY_PATH=' + inside + '/x11:' + CORE_JDK + '/lib/server']
        identities[role] = {'pid': pid, 'net': actual[0], 'pid_ns': actual[1], 'time': actual[2], 'ipv4': ips}
        save(proof / (role + '-addresses.json'), ip_rows)
    require(identities['BOOT']['net'] == identities['S']['net']
            and len({row['net'] for row in identities.values()}) == len(roles) - 1,
            'Unexpected number of application network namespaces')
    save(directory / 'prefixes.json', prefixes)
    save(proof / 'namespaces.json', identities)
    return prefixes


def run_session(directory, proof, case, operator, kind, d22=False, profile=None):
    display = os.environ.get('DISPLAY')
    require(display, 'Graphical X11 DISPLAY required')
    inside = '/volume/' + directory.relative_to(REPO / 'CORE/volume').as_posix()
    session_file = inside + '/cenario2.xml'
    authority = '/tmp/' + directory.name + '.Xauthority'
    initial = command('docker', 'inspect', 'core', '--format', '{{.State.Status}}')
    require(initial in ('running', 'exited'), 'Unexpected CORE container state')
    owns_start = initial == 'exited'
    session_id = None
    allow_stop = False
    run = None
    try:
        if owns_start:
            command('docker', 'start', 'core')
        before = wait_daemon()
        save(proof / 'sessions-before.json', before)
        require(not before, 'Existing CORE sessions are in use')
        allow_stop = True
        cookies = command('xauth', 'nlist', display).splitlines()
        require(cookies, 'No X11 authorization for this display')
        with tempfile.NamedTemporaryFile(prefix='ott-v026-xauth-') as cookie:
            subprocess.run(['xauth', '-f', cookie.name, 'nmerge', '-'],
                           input=''.join('ffff' + row[4:] + '\n' for row in cookies),
                           check=True, text=True, timeout=10)
            command('docker', 'cp', cookie.name, 'core:' + authority)
        launch = json.loads(core('core-cli', '-js', 'xml', '-f', session_file, '--start'))
        save(proof / 'session-start.json', launch)
        require(launch['result'], 'CORE refused to launch the scenario')
        session_id = int(launch['session_id'])
        session = next(row for row in sessions() if row['id'] == session_id)
        require(session['state'] == 'RUNTIME' and session['nodes'] == 6 and session['file'] == session_file,
                'Unexpected CORE session identity')
        save(proof / 'session.json', session)
        prefixes = namespace_prefixes(directory, inside, session, display, authority, proof, d22)
        inspect_paths(prefixes, proof, d22)
        java = CORE_JDK + '/bin/java'
        for node in (('C1',) if d22 else ('C1', 'C2')):
            probe = core(*prefixes[node], java, inside + '/DisplayProbe.java', node)
            require(probe == 'SWING_WINDOW_VISIBLE ' + node, 'Swing probe failed: ' + node)
            (proof / f'{node}-swing.log').write_text(probe + '\n')
        info = {
            'image_id': command('docker', 'inspect', 'core', '--format', '{{.Image}}'),
            'core_version': core('/opt/core/venv/bin/python', '-c',
                                 'from importlib.metadata import version;print(version("core"))'),
            'java_version': core('sh', '-c', '"$1" -version 2>&1', 'java21', java),
            'volume': core('df', '-P', inside),
            'nft': core(*prefixes['C1'], 'nft', '--version'),
            'nft_readable': json.loads(core(*prefixes['C1'], 'nft', '-j', 'list', 'ruleset')),
            'session_id': session_id, 'session_file': session_file, 'inside': inside,
        }
        require(info['core_version'] == '9.2.1', 'Unexpected CORE version')
        save(directory / 'environment.json', info)
        save(proof / 'preflight.json', info)
        if case is None:
            return 0
        gui_log = inside + '/core-gui.log'
        command('docker', 'exec', '-d', '-e', 'DISPLAY=' + display, '-e', 'XAUTHORITY=' + authority, 'core',
                'sh', '-c', 'echo $$ > "$1/core-gui.pid"; exec core-gui --session "$2" > "$3" 2>&1',
                'core-gui', inside, str(session_id), gui_log)
        run_id = directory.name
        collector = 'collect-d22.py' if d22 else 'collect.py'
        argv = ['docker', 'exec', *(['-it'] if kind == 'human' else []), 'core', 'python3', '-B',
                inside + '/tools/' + collector, '--runtime', inside, '--java', java, '--session', str(session_id),
                '--case', case, '--kind', kind, '--operator', operator, '--output', inside + '/' + run_id]
        if profile:
            argv.extend(['--profile', profile])
        print('RUN=' + str(directory / run_id), flush=True)
        run = directory / run_id
        exit_code = subprocess.run(argv, timeout=620).returncode
        return exit_code
    finally:
        if allow_stop:
            after = sessions()
            found = next((row for row in after if row['file'] == session_file), None)
            processes = core('ps', '-eo', 'pid,comm,args').splitlines()
            residuals = [row for row in processes if inside + '/' in row and any(
                n in row for n in ('OttApplication', 'tcpdump ', '/tools/collect.py', '/tools/collect-d22.py', 'DisplayProbe.java'))]
            if found and not residuals:
                pidfile = directory / 'core-gui.pid'
                if pidfile.is_file():
                    pid = int(pidfile.read_text())
                    try:
                        identity = core('ps', '-p', str(pid), '-o', 'args=', '--no-headers').split()
                    except subprocess.CalledProcessError as error:
                        if error.returncode != 1:
                            raise
                        identity = []
                    if identity[-3:] == ['/usr/local/bin/core-gui', '--session', str(found['id'])]:
                        core('kill', '-TERM', str(pid))
                deletion = json.loads(core('core-cli', '-js', 'session', '-i', str(found['id']), 'delete'))
                save(proof / 'session-delete.json', deletion)
            after = sessions()
            save(proof / 'close-observed.json', {'session_id': session_id, 'sessions_after': after,
                                                'own_processes_remaining': residuals})
            if run and run.is_dir() and not residuals:
                archived = proof / 'run'
                shutil.copytree(run, archived)
                if (archived / 'checksums.sha256').is_file():
                    command('sh', '-c', 'cd "$1" && sha256sum --check --quiet checksums.sha256', 'checksums', str(archived))
            require(not residuals and not any(row['file'] == session_file for row in after),
                    'Owned processes or session remain; inspect evidence before another run')
            core('sh', '-c', 'if [ -e "$1" ]; then unlink "$1"; fi', 'xauth-cleanup', authority)
            if owns_start and not after:
                command('docker', 'stop', 'core')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--case', choices=('A1', 'A2', 'A3', 'A4', 'A5', 'A6', 'D22'))
    parser.add_argument('--preflight-d22', action='store_true')
    parser.add_argument('--kind', choices=('technical', 'human'), default='technical')
    parser.add_argument('--operator', default='Codex')
    parser.add_argument('--proof', type=Path)
    parser.add_argument('--profile', choices=(a5_profile.NAME,))
    args = parser.parse_args()
    require(not (args.case and args.preflight_d22), 'Choose one case or a preflight without a case')
    require(not args.profile or args.case == 'A5', 'The selected profile requires A5')
    d22 = args.case == 'D22' or args.preflight_d22
    require(args.kind != 'human' or args.case and args.operator != 'Codex' and sys.stdin.isatty(),
            'Human run requires a case, named operator and interactive terminal')
    identifier = datetime.now(timezone.utc).strftime('imp026-%Y%m%dT%H%M%SZ-') + uuid.uuid4().hex[:8]
    directory = REPO / 'CORE/volume/ott' / identifier
    proof = (args.proof or HERE / 'runs' / identifier).resolve()
    require(REPO in proof.parents, 'Evidence directory must be in the repository')
    proof.mkdir(parents=True, exist_ok=False)
    print('EVIDENCIA=' + str(proof), flush=True)
    stage(directory, proof, d22, args.profile)
    return run_session(directory, proof, args.case, args.operator, args.kind, d22, args.profile)


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (OSError, RuntimeError, ValueError, SyntaxError, subprocess.SubprocessError) as error:
        print('CHECK_FAILED ' + str(error), file=sys.stderr)
        sys.exit(1)
