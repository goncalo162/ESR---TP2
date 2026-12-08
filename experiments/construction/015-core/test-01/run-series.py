"""One ordered V-026-A series; stop on unverifiable physical cleanup."""
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import subprocess
import sys

ROOT = Path.cwd()
WORK = ROOT / 'experiments/scenario-2/failures'
PROOF = Path(__file__).resolve().parent
VERIFIED = json.loads((PROOF.parent / 'implement-d22-01/verification.json').read_text())
CASES = ('A1', 'A2', 'A3', 'A4', 'A5', 'A6', 'D22')
JAR = ROOT / 'experiments/construction/029-core/cache-refresh-correction-01/verify/ott-streaming.jar'


def now():
    return datetime.now(timezone.utc).isoformat()


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def record(path, data):
    temporary = path.with_suffix('.tmp')
    temporary.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n')
    temporary.replace(path)


def verify_inputs():
    assert sha(JAR) == VERIFIED['jar_sha256'], 'Approved JAR mismatch'
    for name, digest in VERIFIED['collector_hashes'].items():
        assert sha(ROOT / name) == digest, f'Collector changed: {name}'


def core_state():
    return subprocess.check_output(['docker', 'inspect', 'core', '--format', '{{.State.Status}}'],
                                   text=True, timeout=10).strip()


def inspect_attempt(case, attempt, code, location):
    output = location / 'run'
    result = read(output / 'analysis.json') if (output / 'analysis.json').is_file() else {}
    close = read(location / 'close-observed.json') if (location / 'close-observed.json').is_file() else {}
    verified = not close.get('sessions_after', True) and not close.get('own_processes_remaining', True)
    manifest = read(output / 'manifest.json') if (output / 'manifest.json').is_file() else {}
    recorded_jar = manifest.get('inputs', {}).get('ott-streaming.jar', {}).get('sha256')
    if manifest:
        assert manifest['case'] == case
    if recorded_jar:
        assert recorded_jar == VERIFIED['jar_sha256']
    sums = output / 'checksums.sha256'
    if sums.is_file():
        subprocess.run(['sha256sum', '-c', '--quiet', sums.name], cwd=output, check=True)
    state = core_state()
    terminal = {
        'case': case, 'repetition': attempt, 'outcome': result.get('status', 'INCONCLUSIVE'),
        'errors': result.get('errors', []), 'exit_code': code, 'run_id': manifest.get('run_id'),
        'jar_sha256': recorded_jar, 'archive_checksums': sums.is_file(), 'evidence': location.name,
        'session_removal_verified': verified, 'container_state': state, 'finished_at': now(),
    }
    if case == 'D22':
        terminal['learning_between_losses'] = manifest.get('learning')
        terminal['tcp_repair'] = manifest.get('overlay')
        terminal['video_resume_without_new_play'] = manifest.get('video_resume')
    return terminal


def main():
    report = PROOF / 'series-progress.json'
    if report.exists():
        raise RuntimeError('Series directory already contains results')
    verify_inputs()
    assert core_state() == 'exited', 'Expected the test container to be stopped'
    series = {'jar_sha256': VERIFIED['jar_sha256'], 'started_at': now(), 'slots_expected': 21, 'results': []}
    record(report, series)
    for rep in range(1, 4):
        for case in CASES:
            verify_inputs()
            location = PROOF / f'{case}-r{rep:02}'
            print(f'START {location.name}', flush=True)
            with location.with_suffix('.log').open('xb') as log:
                code = subprocess.run([sys.executable, '-B', str(WORK / 'prepare-core.py'),
                                       '--case', case, '--proof', str(location)],
                                      stdout=log, stderr=subprocess.STDOUT).returncode
            terminal = inspect_attempt(case, rep, code, location)
            series['results'].append(terminal)
            record(report, series)
            print(f"RESULT {location.name} {terminal['outcome']} code={code} "
                  f"cleanup={terminal['session_removal_verified']} {terminal['errors']}", flush=True)
            if not terminal['session_removal_verified'] or terminal['container_state'] != 'exited':
                raise RuntimeError('Physical cleanup cannot be confirmed; stop before the next CORE session')
    series['finished_at'] = now()
    record(report, series)


if __name__ == '__main__':
    main()
