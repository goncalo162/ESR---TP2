import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest

ROOT=Path(__file__).resolve().parents[5]
TOOL=ROOT/'experiments/construction/028-video/producer-manual-tools/run-checks.py'
spec=importlib.util.spec_from_file_location('producer_manual',TOOL)
helper=importlib.util.module_from_spec(spec);spec.loader.exec_module(helper)

class Controls(unittest.TestCase):
    def test_confirm_rejects_empty_no_and_merged_answers(self):
        helper.confirm('sim')
        for answer in ['','nao','sisim','sim sim']:
            with self.subTest(answer=answer),self.assertRaises(RuntimeError):helper.confirm(answer)

    def console_case(self,code,action):
        with tempfile.TemporaryDirectory() as folder:
            p=subprocess.Popen([sys.executable,'-u','-c',code],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
            c=helper.Console(p,Path(folder)/'control.log')
            try:action(c)
            finally:
                if p.poll() is None:p.kill()
                p.wait(timeout=2);p.stdout.close();c.close()

    def test_failure_is_not_hidden_by_later_stage_pass(self):
        def action(c):
            with self.assertRaisesRegex(RuntimeError,'PRODUCER_FAILURE'):
                c.wait('PRODUCER_STAGE_PASS ',time.monotonic()+2)
        self.console_case('print(\'PRODUCER_FAILURE {"primary":"controlled-negative"}\');print(\'PRODUCER_STAGE_PASS {"stage":1}\')',action)

    def test_eof_never_satisfies_a_stage(self):
        def action(c):
            with self.assertRaisesRegex(RuntimeError,'ended before'):
                c.wait('PRODUCER_STAGE_PASS ',time.monotonic()+2)
        self.console_case('print("CONTROL_EOF_ONLY")',action)

    def test_missing_reply_obeys_existing_deadline(self):
        def action(c):
            with self.assertRaisesRegex(RuntimeError,'timeout|exhausted'):
                c.wait('PRODUCER_STAGE_PASS ',time.monotonic()+0.02)
        self.console_case('import time;time.sleep(5)',action)

if __name__=='__main__':
    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Controls))
    Path(__file__).with_name('helper-control-result.json').write_text(json.dumps({'controls':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),'passed':result.wasSuccessful(),'scope':'Wrapper confirmation/protocol controls,not personal manual or production tests'},indent=2)+'\n')
    sys.exit(0 if result.wasSuccessful() else 1)
