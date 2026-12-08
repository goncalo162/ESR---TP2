from datetime import datetime, timezone
from pathlib import Path
import json
import shutil
import subprocess
import sys
import time

repo = Path.cwd()
staging = repo / 'CORE/volume/ott/imp025-cache-verified-20261207T205918Z'
inside = '/volume/ott/imp025-cache-verified-20261207T205918Z'
jdk = '/volume/ott/scenario1-20261203T170120Z/runtime'
authority = '/tmp/imp025-cache-verified-20261207T205918Z.Xauthority'
proof = repo / 'experiments/construction/029-core/verify-cache-core-01'
image = json.loads((proof / 'image-inspect.json').read_text())
nodes = {'BOOT': 'Servidor', 'S': 'Servidor', 'R': 'Router1', 'C1': 'Cliente1', 'C2': 'Cliente2'}
identity = ['sh', '-c', 'readlink /proc/self/ns/net; readlink /proc/self/ns/pid; readlink /proc/self/ns/time']

def docker(*command):
    return subprocess.check_output(['docker', 'exec', 'core', *command], text=True, timeout=15)

def sessions():
    return json.loads(docker('core-cli', '-js', 'query', 'sessions'))

def save(path, value):
    path.write_text(json.dumps(value, indent=2) + '\n')

def collect(index):
    run_id = f'imp025-cache-core-{index:02}'
    root = staging / f'session-{index:02}'
    dirname = f'{inside}/{root.name}'
    root.mkdir()
    evidence = proof / f'session-{index:02}'
    evidence.mkdir()
    before = sessions()
    save(evidence / 'sessions-before.json', before)
    if before:
        raise RuntimeError('CORE already in use')
    shutil.copyfile(staging / 'cenario1.xml', root / 'cenario1.xml')
    startup = json.loads(docker('core-cli', '-js', 'xml', '-f', dirname + '/cenario1.xml', '--start'))
    save(evidence / 'started.json', startup)
    assert startup['result']
    session_id = startup['session_id']
    code = None
    opened = False
    try:
        matching = [item for item in sessions() if item['id'] == session_id]
        assert len(matching) == 1
        session = matching[0]
        assert session['file'] == dirname + '/cenario1.xml' and session['state'] == 'RUNTIME' and session['nodes'] == 4
        save(evidence / 'runtime.json', session)
        settings = {'DISPLAY': ':0', 'XAUTHORITY': authority, 'LD_LIBRARY_PATH': jdk + '/x11:' + jdk + '/java21/lib/server'}
        subprocess.run(['docker', 'exec', '-d', '-e', 'DISPLAY=:0', '-e', 'XAUTHORITY=' + authority,
                        'core', 'sh', '-c', 'echo $$ > "$1/core-gui.pid"; exec core-gui --session "$2" > "$1/core-gui.log" 2>&1',
                        'core-gui', dirname, str(session_id)], check=True)
        opened = True
        outer = docker(*identity).splitlines()
        prefixes = {}
        observations = {}
        for role, name in nodes.items():
            channel = f"{session['dir']}/{name}"
            pid = docker('cat', channel + '.pid').strip()
            vcmd = docker('vcmd', '-c', channel, '--', *identity).splitlines()
            prefix = ['nsenter', '--target', pid, '--net', '--']
            ns = docker(*prefix, *identity).splitlines()
            assert ns[0] == vcmd[0] and ns[2] == vcmd[2] and ns[1:] == outer[1:]
            prefixes[role] = prefix + ['env'] + [f'{key}={value}' for key, value in settings.items()]
            observations[role] = {'pid': int(pid), 'netns': ns[0], 'pidns': ns[1], 'timens': ns[2]}
        assert len({x['netns'] for x in observations.values()}) == 4
        env = {'core_version': docker('/opt/core/venv/bin/python', '-c', 'from importlib.metadata import version;print(version("core"))').strip(),
               'session_id': session_id, 'fresh_session': True, 'operator_verified': True,
               'operator': 'Codex (prova técnica de Implement)', 'image_id': image['Id'], 'image_inspect': image,
               'namespace_verification': observations, 'session': session}
        save(root / 'prefixes.json', prefixes)
        save(root / 'environment.json', env)
        save(evidence / 'namespace-verification.json', observations)
        args = ['docker', 'exec', '-e', 'DISPLAY=:0', 'core', 'python3', '-B', inside + '/tools/measure-run.py', 'run',
                '--runtime', inside, '--output', inside + '/' + run_id, '--prefixes', dirname + '/prefixes.json',
                '--environment', dirname + '/environment.json', '--session-id', str(session_id), '--core-session-confirmed',
                '--java', jdk + '/java21/bin/java', '--operator', 'Codex (ensaio técnico)', '--kind', 'technical']
        print('RUN', run_id, flush=True)
        with (evidence / 'collector.log').open('wb') as log:
            code = subprocess.run(args, stdout=log, stderr=subprocess.STDOUT).returncode
    finally:
        if opened:
            gui_log = root / 'core-gui.log'
            if gui_log.is_file():
                shutil.copyfile(gui_log, evidence / 'core-gui.log')
            pidfile = root / 'core-gui.pid'
            if pidfile.is_file():
                pid = pidfile.read_text().strip()
                try:
                    cmd = docker('cat', f'/proc/{pid}/cmdline').split('\0')
                except subprocess.CalledProcessError:
                    cmd = []
                if cmd[1:4] == ['/usr/local/bin/core-gui', '--session', str(session_id)]:
                    docker('kill', '-TERM', pid)
        remaining = sessions()
        owned = [item for item in remaining if item['id'] == session_id and item['file'] == dirname + '/cenario1.xml']
        assert len(owned) == 1
        save(evidence / 'session-delete.json', json.loads(docker('core-cli', '-js', 'session', '-i', str(session_id), 'delete')))
        save(evidence / 'sessions-after.json', sessions())
        ps = docker('ps', '-eo', 'pid,comm,args').splitlines()
        residuals = [line for line in ps if 'pt.uminho.esr.ott.app.OttApplication' in line or 'tcpdump -n -i ' in line]
        save(evidence / 'close-observed.json', {'at': datetime.now(timezone.utc).isoformat(),
                                               'collector_exit': code, 'ott_or_capture_processes': residuals})
        if residuals or sessions():
            raise RuntimeError('CORE session or OTT/capture processes remain')
    source = staging / run_id
    if source.is_dir():
        destination = proof / run_id
        shutil.copytree(source, destination)
        with (evidence / 'run-sha256.log').open('wb') as log:
            subprocess.run(['sha256sum', '-c', 'checksums.sha256'], cwd=destination, stdout=log, check=True)
        print((evidence / 'collector.log').read_text().strip(), flush=True)
    else:
        raise RuntimeError('Missing run evidence ' + run_id)
    return code


results = {}
for index in (1, 2, 3):
    results[f'imp025-cache-core-{index:02}'] = collect(index)
    save(proof / 'collector-exits.json', results)
