"""Prepare or launch one personal V-025-B run with the approved CORE inputs."""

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


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
SERIES = HERE.parent / 'verify-cache-core-01'
RUNTIME = '/volume/ott/scenario1-20261203T170120Z/runtime'
NODES = {'BOOT': 'Servidor', 'S': 'Servidor', 'R': 'Router1', 'C1': 'Cliente1', 'C2': 'Cliente2'}
IDENTITY = ('sh', '-c', 'readlink /proc/self/ns/net; readlink /proc/self/ns/pid; readlink /proc/self/ns/time')


def load(path):
    return json.loads(path.read_text())


def save(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')


def sha(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def output(*argv):
    return subprocess.check_output(argv, text=True, timeout=15).strip()


def core(*argv):
    return output('docker', 'exec', 'core', *argv)


def sessions():
    return json.loads(core('core-cli', '-js', 'query', 'sessions'))


def stage(destination):
    pins = load(SERIES / 'staged-hashes.json')
    authorization = load(SERIES / 'authorization-and-inputs.json')
    tools = REPO / 'experiments/scenario-1/tools'
    require(sha(tools / 'measure-run.py') == authorization['original_collector_sha256'], 'Coletor base divergente')
    jar = REPO / authorization['approved_jar']
    require(sha(jar) == pins['approved_jar_sha256'] == authorization['sha256'], 'JAR revisto divergente')
    manifest = SERIES / 'runtime-manifest.json'
    require(sha(manifest) == pins['runtime_manifest_sha256'], 'Manifesto revisto divergente')
    subprocess.run([sys.executable, '-B', str(tools / 'measure-run.py'), 'stage',
                    '--repo', str(REPO), '--destination', str(destination)],
                   check=True, stdout=subprocess.DEVNULL, timeout=60)
    shutil.copyfile(jar, destination / 'ott-streaming.jar')
    shutil.copyfile(manifest, destination / 'config/manifest.json')
    inputs = load(manifest)['inputs']
    records = load(destination / 'resolved-sources.json')
    for record in records:
        name = record['logical_path']
        file = destination / name
        if name == 'ott-streaming.jar':
            record.update(resolved_source=str(jar), sha256=sha(file), bytes=file.stat().st_size)
        require(sha(file) == record['sha256'] == inputs[name]['sha256'], 'Input divergente ' + name)
    require({record['logical_path'] for record in records} == set(inputs), 'Inventário de inputs incompleto')
    save(destination / 'resolved-sources.json', records)
    sums = [f"{item['sha256']}  {name}" for name, item in inputs.items()]
    sums.append(f"{pins['runtime_manifest_sha256']}  config/manifest.json")
    (destination / 'config/SHA256SUMS').write_text('\n'.join(sums) + '\n')
    collector = destination / 'tools/measure-run.py'
    collector.write_text(collector.read_text().replace(pins['baseline_manifest_sha256'], pins['runtime_manifest_sha256']))
    require(sha(collector) == pins['runtime_collector_sha256'], 'Coletor revisto divergente da série técnica')
    require(sha(destination / 'tools/analyze-captures.py') == pins['runtime_analyzer_sha256'], 'Analisador divergente')
    print('JAR_SHA256=' + authorization['sha256'], flush=True)


def wait_for_daemon():
    for _ in range(15):
        try:
            return sessions()
        except (json.JSONDecodeError, subprocess.CalledProcessError):
            time.sleep(1)
    raise RuntimeError('CORE não devolveu a lista de sessões')


def install_display_cookie(display, authority):
    records = output('xauth', 'nlist', display).splitlines()
    require(records, 'Autorização X11 indisponível neste terminal gráfico')
    with tempfile.NamedTemporaryFile(prefix='ott-v025b-xauth-') as cookie:
        subprocess.run(['xauth', '-f', cookie.name, 'nmerge', '-'],
                       input=''.join('ffff' + line[4:] + '\n' for line in records),
                       text=True, check=True, timeout=10)
        output('docker', 'cp', cookie.name, 'core:' + authority)


def verified_prefixes(core_session, display, authority):
    outer = core(*IDENTITY).splitlines()
    prefixes, identities = {}, {}
    for role, name in NODES.items():
        channel = f"{core_session['dir']}/{name}"
        pid = core('cat', channel + '.pid')
        prefix = ['nsenter', '--target', str(int(pid)), '--net', '--']
        vcmd = core('vcmd', '-c', channel, '--', *IDENTITY).splitlines()
        ns = core(*prefix, *IDENTITY).splitlines()
        require(len(ns) == len(vcmd) == 3 and ns[0] == vcmd[0] and ns[2] == vcmd[2]
                and ns[1:] == outer[1:], 'Identidade de namespace divergente para ' + role)
        prefixes[role] = prefix + ['env', 'DISPLAY=' + display, 'XAUTHORITY=' + authority,
                                    'LD_LIBRARY_PATH=' + RUNTIME + '/x11:' + RUNTIME + '/java21/lib/server']
        identities[role] = {'pid': int(pid), 'netns': ns[0], 'pidns': ns[1], 'timens': ns[2]}
    require(identities['BOOT']['netns'] == identities['S']['netns']
            and len({row['netns'] for row in identities.values()}) == 4, 'Esperados quatro namespaces de rede')
    return prefixes, identities


def finish(destination, proof, inside, session_file, authority, started_container, collector_exit):
    residuals = [line for line in core('ps', '-eo', 'pid,comm,args').splitlines()
                 if inside + '/' in line and any(word in line for word in
                     ('pt.uminho.esr.ott.app.OttApplication', 'tcpdump ', '/tools/measure-run.py run'))]
    before = sessions()
    owned = next((row for row in before if row['file'] == session_file), None)
    result = {'collector_exit': collector_exit, 'own_session_id': owned['id'] if owned else None,
              'residual_processes': residuals, 'sessions_before_removal': before}
    if owned and not residuals:
        pidfile = destination / 'core-gui.pid'
        if pidfile.is_file():
            pid = str(int(pidfile.read_text().strip()))
            try:
                cmdline = core('ps', '-p', pid, '-o', 'args=', '--no-headers').split()
            except subprocess.CalledProcessError as error:
                if error.returncode != 1:
                    raise
                cmdline = []
            if cmdline[-3:] == ['/usr/local/bin/core-gui', '--session', str(owned['id'])]:
                core('kill', '-TERM', pid)
        result['session_removal'] = json.loads(core('core-cli', '-js', 'session', '-i', str(owned['id']), 'delete'))
    result['sessions_after_removal'] = sessions()
    save(proof / 'close-observed.json', result)
    if not residuals and not any(row['file'] == session_file for row in result['sessions_after_removal']):
        core('sh', '-c', 'if [ -e "$1" ]; then unlink "$1"; fi', 'xauth-cleanup', authority)
        if started_container and not result['sessions_after_removal']:
            output('docker', 'stop', 'core')
    require(not residuals and not any(row['file'] == session_file for row in result['sessions_after_removal']),
            'Cleanup incompleto. Consultar close-observed.json e conservar a sessão para inspeção.')


def run_personal(destination, proof, operator):
    display = os.environ.get('DISPLAY')
    require(display and sys.stdin.isatty() and sys.stdout.isatty(), 'Usa um terminal interativo no desktop X11')
    inside = '/volume/ott/' + destination.name
    run_id = destination.name
    session_file = inside + '/cenario1.xml'
    authority = '/tmp/' + destination.name + '.Xauthority'
    image = json.loads(output('docker', 'image', 'inspect', output('docker', 'inspect', 'core', '--format', '{{.Image}}'),
                              '--format', '{{json .}}'))
    state = output('docker', 'inspect', 'core', '--format', '{{.State.Status}}')
    require(state in ('running', 'exited'), 'Contentor CORE indisponível no estado atual')
    started_container = state == 'exited'
    if started_container:
        output('docker', 'start', 'core')
    before = wait_for_daemon()
    require(not before, 'CORE já contém sessões. Mantém as sessões existentes intactas.')
    save(proof / 'sessions-before.json', before)
    exit_code = None
    try:
        install_display_cookie(display, authority)
        started = json.loads(core('core-cli', '-js', 'xml', '-f', session_file, '--start'))
        save(proof / 'session-start.json', started)
        require(started['result'], 'A sessão CORE não arrancou')
        session_id = str(started['session_id'])
        session = next(row for row in sessions() if str(row['id']) == session_id)
        require(session['state'] == 'RUNTIME' and session['nodes'] == 4 and session['file'] == session_file,
                'Sessão CORE divergente')
        output('docker', 'exec', '-d', '-e', 'DISPLAY=' + display, '-e', 'XAUTHORITY=' + authority, 'core', 'sh', '-c',
               'echo $$ > "$1/core-gui.pid"; exec core-gui --session "$2" > "$1/core-gui.log" 2>&1',
               'core-gui', inside, session_id)
        prefixes, identities = verified_prefixes(session, display, authority)
        save(destination / 'prefixes.json', prefixes)
        version = core('/opt/core/venv/bin/python', '-c', 'from importlib.metadata import version;print(version("core"))')
        save(destination / 'environment.json', {'core_version': version, 'session_id': session['id'],
             'fresh_session': True, 'operator_verified': True, 'image_id': image['Id'], 'image_inspect': image,
             'namespace_verification': identities, 'session': session, 'operator': operator})
        shutil.copyfile(destination / 'environment.json', proof / 'environment.json')
        print(f'Sessão CORE {session_id}. Usa outro terminal para consultar os ficheiros em {destination / run_id}.', flush=True)
        exit_code = subprocess.run(['docker', 'exec', '-it', '-e', 'DISPLAY=' + display, 'core', 'python3', '-B',
            inside + '/tools/measure-run.py', 'run', '--runtime', inside, '--output', inside + '/' + run_id,
            '--prefixes', inside + '/prefixes.json', '--environment', inside + '/environment.json',
            '--session-id', session_id, '--core-session-confirmed', '--java', RUNTIME + '/java21/bin/java',
            '--operator', operator, '--kind', 'human']).returncode
    finally:
        try:
            finish(destination, proof, inside, session_file, authority, started_container, exit_code)
        finally:
            if (destination / run_id).is_dir():
                shutil.copytree(destination / run_id, proof / 'run')
                if (proof / 'run/checksums.sha256').is_file():
                    subprocess.run(['sha256sum', '-c', '--quiet', 'checksums.sha256'], cwd=proof / 'run', check=True)
            if (destination / 'core-gui.log').is_file():
                shutil.copyfile(destination / 'core-gui.log', proof / 'core-gui.log')
            print('EVIDENCIA=' + str(proof), flush=True)
    return exit_code


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--operator', required=True)
    parser.add_argument('--prepare-only', action='store_true')
    args = parser.parse_args()
    require(args.operator.strip(), 'Indica o nome do operador')
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    name = 'imp025-manual-' + stamp
    destination = REPO / 'CORE/volume/ott' / name
    stage(destination)
    print('RUNTIME=' + str(destination), flush=True)
    if args.prepare_only:
        return 0
    proof = HERE.parent / 'test-manual-runs' / name
    proof.mkdir(parents=True)
    return run_personal(destination, proof, args.operator)


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (RuntimeError, ValueError, OSError, subprocess.SubprocessError) as error:
        print('CHECK_FAILED ' + str(error), file=sys.stderr)
        sys.exit(1)
