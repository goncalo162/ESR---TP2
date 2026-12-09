"""Regression controls of the V-027 collector sidecar."""
import json
from pathlib import Path
import sys
import tempfile
import time
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from collect import LogReceipts, TimestampedProcess


class ReceiptTests(unittest.TestCase):
    def test_exact_lines_and_clock_order_for_two_processes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            receipts = LogReceipts(root / 'log-receipts.jsonl')
            outputs = {'C3': b'alpha \t\r\nalpha \t\r\nend', 'R2': 'Olá\n'.encode()}
            start = time.monotonic_ns()
            processes = {node: TimestampedProcess(
                [sys.executable, '-c', f'import sys; sys.stdout.buffer.write({value!r})'],
                root / f'{node}.log', node, receipts) for node, value in outputs.items()}
            for item in processes.values():
                item.proc.wait(timeout=3)
                finished = item.finish()
                self.assertTrue(finished['reader_terminated'])
                self.assertEqual(0, finished['wrapper_exit'])
                self.assertIsNone(finished['logger_error'])
            end = time.monotonic_ns()
            self.assertEqual({'file': 'log-receipts.jsonl', 'rows': 4, 'error': None},
                             receipts.finish())
            rows = [json.loads(line) for line in (root / 'log-receipts.jsonl').read_text().splitlines()]
            for node, value in outputs.items():
                points = [row for row in rows if row['node'] == node]
                self.assertEqual(value, ''.join(p['line'] for p in points).encode())
                self.assertEqual(value, (root / f'{node}.log').read_bytes())
                times = [p['mono_ns'] for p in points]
                self.assertEqual(sorted(times), times)
                self.assertTrue(all(start <= stamp <= end for stamp in times))
                self.assertTrue(all(p['utc_ns'] > 0 for p in points))


if __name__ == '__main__':
    unittest.main(verbosity=2)
