"""Deterministic evidence-helper checks: notification storms, reply latency and UNAVAILABLE."""
from collections import deque
import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[4]
SOURCE = ROOT / 'experiments/construction/028-video/test-manual-tools/run-checks.py'
spec = importlib.util.spec_from_file_location('manual_under_test', SOURCE)
manual = importlib.util.module_from_spec(spec)
spec.loader.exec_module(manual)


class Clock:
    nanos = 0

    def now(self):
        return self.nanos / 1_000_000_000


class Condition:
    def __init__(self, clock, notify):
        self.clock, self.notify = clock, notify

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def wait(self, duration):
        self.clock.nanos += max(1, min(1_000_000, round(duration * 1_000_000_000)))
        self.notify()


class Process:
    def poll(self):
        return None


class CadenceTest(unittest.TestCase):
    def rig(self, reply_after=None):
        clock = Clock()
        node = manual.Node.__new__(manual.Node)
        node.identity, node.sequence, node.rows = 'C', 0, deque(maxlen=4096)
        node.process = Process()
        sent = []
        replied = [False]

        def notify():
            node.sequence += 1
            if reply_after is not None and clock.nanos >= reply_after and not replied[0]:
                node.rows.append((node.sequence, 'VIDEO phase=PLAYING'))
                replied[0] = True
            else:
                node.rows.append((node.sequence, 'VIDEO phase=UNAVAILABLE'))

        node.condition = Condition(clock, notify)
        node.send = lambda command: sent.append(clock.now())
        return node, clock, sent

    def test_notifications_do_not_accelerate_queries_or_extend_deadline(self):
        node, clock, sent = self.rig()
        with patch.object(manual.time, 'monotonic', clock.now):
            with self.assertRaises(TimeoutError):
                node.query('video', lambda line: line == 'VIDEO phase=PLAYING', seconds=1)
        self.assertLessEqual(len(sent), 7, sent[:12])
        self.assertTrue(all(b - a >= 0.15 - 1e-8 for a, b in zip(sent, sent[1:])), sent)
        self.assertLessEqual(clock.now(), 1.000000001)

    def test_matching_reply_is_observed_without_waiting_for_next_send(self):
        node, clock, sent = self.rig(reply_after=10_000_000)
        with patch.object(manual.time, 'monotonic', clock.now):
            value = node.query('video', lambda line: line == 'VIDEO phase=PLAYING', seconds=1)
        self.assertEqual(value, 'VIDEO phase=PLAYING')
        self.assertLess(clock.now(), 0.15)
        self.assertEqual(len(sent), 1)

    def test_unavailable_never_satisfies_playing_and_does_not_trigger_retry_storm(self):
        node, clock, sent = self.rig(reply_after=160_000_000)
        with patch.object(manual.time, 'monotonic', clock.now):
            value = node.query('video', lambda line: line == 'VIDEO phase=PLAYING', seconds=1)
        self.assertEqual(value, 'VIDEO phase=PLAYING')
        self.assertGreaterEqual(clock.now(), 0.16)
        self.assertEqual(len(sent), 2)


if __name__ == '__main__':
    unittest.main(verbosity=2)
