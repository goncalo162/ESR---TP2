"""Preserve the three isolated A5 verdicts and confirm each CORE teardown."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path.cwd()
WORK = ROOT / 'experiments/scenario-2/failures'
PROOF = Path(__file__).resolve().parent
JAR = 'e8dcffb43be4fe5871c71149d8cfec53142a4f0de49184f9aae2405bcf0af5d5'
ORACLE = 'ab7d8893ec7ede7a00b606ebecea094ec330c85cb397b0360c76e258a8b27020'


def now():
    return datetime.now(timezone.utc).isoformat()


def read(path):
    return json.loads(path.read_text())


def core_state():
    return subprocess.check_output(['docker', 'inspect', 'core', '--format', '{{.State.Status}}'],
                                   text=True, timeout=10).strip()


def inspect(folder, code):
    archive = folder / 'run'
    verdict = read(archive / 'analysis.json')
    manifest = read(archive / 'manifest.json')
    close = read(folder / 'close-observed.json')
    assert manifest['case'] == 'A5' and manifest['profile'] == 'a5-single-parent'
    assert manifest['inputs']['ott-streaming.jar']['sha256'] == JAR
    assert manifest['tools_sha256']['oracles.py'] == ORACLE
    subprocess.run(['sha256sum', '-c', '--quiet', 'checksums.sha256'], cwd=archive, check=True)
    evidence = manifest.get('a5_profile_evidence', {})
    cleanup = read(archive / 'cleanup.json')
    return {'case': 'A5', 'evidence': folder.name, 'status': verdict['status'], 'errors': verdict['errors'],
            'exit_code': code, 'run_id': manifest['run_id'], 'fault_applied': bool(manifest.get('event', {}).get('applied_ns')),
            'archive_checksums_verified': True, 'cleanup_issues': cleanup['issues'],
            'session_closed': (not close['sessions_after'] and not close['own_processes_remaining']
                               and read(folder / 'session-delete.json')['result'] is True and core_state() == 'exited'),
            'profile_evidence_complete': evidence.get('complete', False),
            'oracle_classification': verdict.get('classification'), 'finished_at': now()}


def record(path, results):
    temporary = path.with_suffix('.tmp')
    temporary.write_text(json.dumps(results, indent=2, ensure_ascii=False) + '\n')
    temporary.replace(path)


def main():
    report = PROOF / 'progress.json'
    if report.exists():
        raise RuntimeError('Existing progress; preserve original attempts')
    assert hashlib.sha256((WORK / 'oracles.py').read_bytes()).hexdigest() == ORACLE
    series = {'jar_sha256': JAR, 'started_at': now(), 'expected': 3, 'results': []}
    for number in range(1, 4):
        assert core_state() == 'exited'
        subprocess.run(['sha256sum', '-c', '--quiet', str(PROOF / 'inputs.sha256')], check=True)
        proof = PROOF / f'A5-r{number:02}'
        if number == 1:
            code = int(proof.with_suffix('.exit').read_text())
        else:
            print(f'START {proof.name}', flush=True)
            with proof.with_suffix('.log').open('xb') as log:
                code = subprocess.run([sys.executable, '-B', str(WORK / 'prepare-core.py'),
                                       '--case', 'A5', '--profile', 'a5-single-parent', '--proof', str(proof)],
                                      stdout=log, stderr=subprocess.STDOUT).returncode
            proof.with_suffix('.exit').write_text(str(code) + '\n')
        result = inspect(proof, code)
        series['results'].append(result)
        record(report, series)
        print(f"RESULT {proof.name} {result['status']} applied={result['fault_applied']} "
              f"profile_evidence={result['profile_evidence_complete']} close={result['session_closed']} {result['errors']}",
              flush=True)
        if not result['session_closed']:
            raise RuntimeError('Physical cleanup unconfirmed')
    series['finished_at'] = now()
    record(report, series)


if __name__ == '__main__':
    main()
