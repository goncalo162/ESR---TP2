"""One real CORE diagnostic, outside the V-025-B repetitions."""
import argparse
import importlib.util
import json
from pathlib import Path
import re
import time

spec = importlib.util.spec_from_file_location('measure_run', Path(__file__).with_name('measure-run.py'))
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)

class Diagnostic(M.Run):
    def check_time(self):
        super().check_time()
        for name in ('S-out', 'SR'):
            path = self.output / 'captures' / (name + '.pcap')
            if path.exists() and path.stat().st_size >= M.A.MAX_PCAP:
                raise M.StopProof('Diagnostic capture size limit')

    def observe(self):
        packet_filter = 'udp and src host 10.0.0.20 and src port 5101 and dst host 10.0.0.1 and dst port 5301'
        observations = {}
        failure = None
        try:
            self.preflight()
            self.start_nodes()
            for name, node, direction in [('S-out', 'S', 'out'), ('SR', 'R', 'in')]:
                path = self.output / 'captures' / (name + '.pcap')
                argv = self.prefixes[node] + ['sh', '-c', 'echo OWNED_PID=$$; exec "$@"', 'capture',
                    'tcpdump', '-n', '-i', 'eth0', '-Q', direction, '-s', '0', '-U', '-B', '4096',
                    '-w', str(path), packet_filter]
                process = M.OwnedProcess(argv, self.output / 'logs' / (name + '-tcpdump.log'), capture=True)
                self.captures[name] = process
                process.wait_lines(0, lambda rows: any('listening on eth0' in line for _, line in rows), 5)
                observations[name] = {'node': node, 'direction': direction, 'interface': 'eth0', 'bpf': packet_filter}
            self.wait(10)
            self.play('C1')
            self.warmup(['C1'])
            self.window('W1', ['C1'])
            self.play('C2')
            self.warmup(['C1', 'C2'])
        except Exception as error:
            failure = repr(error)
        finally:
            for node in ('C2', 'C1'):
                if node in self.processes and self.processes[node].proc.poll() is None:
                    try:
                        self.stop(node)
                    except (M.StopProof, OSError):
                        pass
            if len(self.captures) == 2:
                self.wait(17)
            for name, process in self.captures.items():
                observations.setdefault(name, {})['cleanup'] = process.finish(capture=True)
                observations[name]['sha256'] = M.A.sha256(self.output / 'captures' / (name + '.pcap'))
                observations[name]['statistics_raw'] = process.log.read_text().splitlines()[-3:]
            self.captures_closed = True
            cleanup = self.cleanup()
        M.write_json(self.output / 'manifest.json', self.m)
        M.write_json(self.output / 'diagnostic.json', {'scope': 'diagnostic S egress vs R ingress; not V-025-B',
            'failure': failure, 'observations': observations, 'events': self.events, 'cleanup': cleanup})
        with (self.output / 'checksums.sha256').open('w') as f:
            for path in sorted(self.output.rglob('*')):
                if path.is_file() and path.name != 'checksums.sha256':
                    f.write(M.A.sha256(path) + '  ' + str(path.relative_to(self.output)) + '\n')
        print(json.dumps({'diagnostic': True, 'failure': failure, 'windows': [w['name'] for w in self.m['windows']]}))
        return 2 if failure else 0

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run')
    for key in ('runtime', 'output', 'prefixes', 'environment', 'java'):
        parser.add_argument('--' + key, type=Path, required=True)
    parser.add_argument('--session-id', type=int, required=True)
    parser.add_argument('--core-session-confirmed', action='store_true')
    parser.add_argument('--operator', required=True)
    parser.add_argument('--kind', required=True)
    raise SystemExit(Diagnostic(parser.parse_args()).observe())

if __name__ == '__main__':
    main()
