"""Run fresh CORE sessions until the requested follow-up evidence is collected."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path.cwd()
PROOF = Path(__file__).resolve().parent
TOOLS = ROOT / 'experiments/scenario-2/failures'
JAR = ROOT / 'experiments/construction/029-core/cache-refresh-correction-01/verify/ott-streaming.jar'
JAR_SHA256 = 'e8dcffb43be4fe5871c71149d8cfec53142a4f0de49184f9aae2405bcf0af5d5'
CASES = ('A2', 'A5', 'A1', 'A3', 'A4', 'A6')
TARGETS = dict.fromkeys(CASES, 1)
TARGETS['A2'] = 2
ROUND_LIMIT = 6


def read(path):
    return json.loads(path.read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def now():
    return datetime.now(timezone.utc).isoformat()


def core_state():
    return subprocess.check_output(['docker', 'inspect', 'core', '--format', '{{.State.Status}}'],
                                   text=True, timeout=10).strip()


def inspect_attempt(case, folder, code):
    archive = folder / 'run'
    analysis = read(archive / 'analysis.json')
    manifest = read(archive / 'manifest.json')
    assert manifest['case'] == case
    assert manifest['inputs']['ott-streaming.jar']['sha256'] == JAR_SHA256
    assert manifest['tools_sha256']['oracles.py'] == sha(TOOLS / 'oracles.py')
    subprocess.run(['sha256sum', '-c', '--quiet', 'checksums.sha256'], cwd=archive, check=True)
    close = read(folder / 'close-observed.json')
    delete = folder / 'session-delete.json'
    removal_observed = (read(delete)['result'] is True if delete.is_file()
                        else close.get('mode') == 'resumed external observation'
                        and close.get('container_state_after') == 'exited')
    cleaned = (close['sessions_after'] == [] and close['own_processes_remaining'] == []
               and removal_observed and core_state() == 'exited')
    applied = bool(manifest.get('event', {}).get('applied_ns'))
    issues = read(archive / 'cleanup.json')['issues']
    captured = applied and bool(analysis.get('windows_ns')) and not issues
    details = {}
    if case == 'A2':
        tcp = manifest.get('tcp_cut', {})
        captured = (captured and analysis['status'] == 'PASS'
                    and all(tcp.get(k) is True for k in ('target_filter_verified', 'target_absent',
                                                        'alternate_preserved')))
        details = {'tcp_cut': tcp}
    elif case == 'A3':
        partition = manifest.get('partition_observation', {})
        captured = (captured and 'first_authority_loss' in partition
                    and bool(partition.get('original_sessions'))
                    and partition['original_sessions'].keys() == partition.get('neighbor_down', {}).keys())
        details = {'partition_observation': partition}
    elif case == 'A5':
        events = read(archive / 'events.json')
        key = {row['stage'] for row in events if 'observed' in row}
        captured = captured and {'ip-route-lookup', 'overlay-neighbor-observation', 'link-restore-start'} <= key
    elif case == 'A6':
        reference = manifest.get('stop_reference_C2', {})
        captured = captured and bool(reference) and reference['before_stop']['video']['authorityValid']
        details = {'stop_reference_C2': reference}
    result = {'case': case, 'evidence': folder.name, 'status': analysis['status'],
              'errors': analysis['errors'], 'exit_code': code, 'run_id': manifest['run_id'],
              'archive_checksums_verified': True, 'cleanup_issues': issues,
              'session_closed': cleaned, 'fault_applied': applied, 'requested_evidence_collected': captured,
              'finished_at': now(), **details}
    return result


def write_report(series):
    temporary = PROOF / 'progress.tmp'
    temporary.write_text(json.dumps(series, indent=2, ensure_ascii=False) + '\n')
    temporary.replace(PROOF / 'progress.json')


def record(series, result):
    series['results'].append(result)
    if result['requested_evidence_collected'] and result['session_closed']:
        series['collected'][result['case']] += 1
    write_report(series)
    print(f"RESULT {result['evidence']} {result['status']} applied={result['fault_applied']} "
          f"evidence={result['requested_evidence_collected']} close={result['session_closed']} {result['errors']}",
          flush=True)
    if not result['session_closed']:
        raise RuntimeError('CORE session removal is unconfirmed')


def main():
    assert core_state() == 'exited' and sha(JAR) == JAR_SHA256
    progress = PROOF / 'progress.json'
    if sys.argv[1:] == ['--resume']:
        series = read(progress)
        assert not series.get('finished_at') and all(row['session_closed'] for row in series['results'])
        recorded = {row['evidence'] for row in series['results']}
        recovered = PROOF / 'A6-a01'
        if recovered.name not in recorded and (recovered / 'close-observed.json').is_file():
            record(series, inspect_attempt('A6', recovered, None))
    else:
        if progress.exists():
            raise RuntimeError('Existing progress; explicit continuation required')
        series = {'jar_sha256': JAR_SHA256, 'started_at': now(), 'targets': TARGETS,
                  'collected': dict.fromkeys(CASES, 0), 'results': []}
        first = PROOF / 'A2-a01'
        record(series, inspect_attempt('A2', first, int(first.with_suffix('.exit').read_text())))
    recorded = {row['evidence'] for row in series['results']}
    for round_index in range(1, ROUND_LIMIT + 1):
        for case in CASES:
            if series['collected'][case] >= TARGETS[case]:
                continue
            index = round_index + (1 if case == 'A2' else 0)
            folder = PROOF / f'{case}-a{index:02}'
            if folder.name in recorded:
                continue
            assert core_state() == 'exited' and sha(JAR) == JAR_SHA256
            subprocess.run(['sha256sum', '-c', '--quiet', str(PROOF / 'follow-up-inputs.sha256')], check=True)
            print(f'START {folder.name}', flush=True)
            with folder.with_suffix('.log').open('xb') as log:
                code = subprocess.run([sys.executable, '-B', str(TOOLS / 'prepare-core.py'),
                                       '--case', case, '--proof', str(folder)],
                                      stdout=log, stderr=subprocess.STDOUT).returncode
            folder.with_suffix('.exit').write_text(str(code) + '\n')
            record(series, inspect_attempt(case, folder, code))
        if series['collected'] == TARGETS:
            break
    series['finished_at'] = now()
    write_report(series)


if __name__ == '__main__':
    main()
