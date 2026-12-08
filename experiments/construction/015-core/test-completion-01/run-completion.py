"""Fresh CORE repetitions for the remaining A3, A4 and A6 technical results."""
import importlib.util
from pathlib import Path
import subprocess
import sys

PROOF = Path(__file__).resolve().parent
prior = PROOF.parent / 'test-follow-up-01/run-followup.py'
spec = importlib.util.spec_from_file_location('v026_followup', prior)
suite = importlib.util.module_from_spec(spec)
spec.loader.exec_module(suite)
CASES = ('A3', 'A4', 'A6')


def write_report(series):
    temporary = PROOF / 'progress.tmp'
    temporary.write_text(suite.json.dumps(series, indent=2, ensure_ascii=False) + '\n')
    temporary.replace(PROOF / 'progress.json')


def main():
    report = PROOF / 'progress.json'
    if report.exists():
        raise RuntimeError('Existing progress; preserve original attempts')
    assert suite.core_state() == 'exited' and suite.sha(suite.JAR) == suite.JAR_SHA256
    series = {'jar_sha256': suite.JAR_SHA256, 'started_at': suite.now(),
              'accepted_by_luis': {'A1': '3/3', 'A2': '3/3', 'D22': '3/3'},
              'targets': dict.fromkeys(CASES, 1), 'collected': dict.fromkeys(CASES, 0), 'results': []}
    write_report(series)
    for rep in range(1, 7):
        for case in CASES:
            if series['collected'][case]:
                continue
            assert suite.core_state() == 'exited' and suite.sha(suite.JAR) == suite.JAR_SHA256
            subprocess.run(['sha256sum', '-c', '--quiet', str(PROOF / 'inputs.sha256')], check=True)
            folder = PROOF / f'{case}-a{rep:02}'
            print(f'START {folder.name}', flush=True)
            with folder.with_suffix('.log').open('xb') as log:
                code = subprocess.run([sys.executable, '-B', str(suite.TOOLS / 'prepare-core.py'),
                                       '--case', case, '--proof', str(folder)],
                                      stdout=log, stderr=subprocess.STDOUT).returncode
            folder.with_suffix('.exit').write_text(str(code) + '\n')
            row = suite.inspect_attempt(case, folder, code)
            series['results'].append(row)
            if row['status'] == 'PASS' and row['session_closed'] and row['requested_evidence_collected']:
                series['collected'][case] += 1
            write_report(series)
            print(f"RESULT {row['evidence']} {row['status']} applied={row['fault_applied']} "
                  f"evidence={row['requested_evidence_collected']} close={row['session_closed']} {row['errors']}", flush=True)
            if not row['session_closed']:
                raise RuntimeError('CORE session removal is unconfirmed')
        if all(series['collected'].values()):
            break
    series['finished_at'] = suite.now()
    write_report(series)


if __name__ == '__main__':
    main()
