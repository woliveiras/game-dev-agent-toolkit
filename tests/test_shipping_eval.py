import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evals"))
import shipping
import compare


class Shipping(unittest.TestCase):
    def test_controls(self):
        self.assertEqual(set(shipping.CASES), set(compare.SHIPPING_PAIRS))
        for case, (topic, _, expected) in shipping.CASES.items():
            with tempfile.TemporaryDirectory() as tmp:
                work = Path(tmp)/"candidate"
                before, common = shipping.prepare(work, case, "candidate")
                _, control = shipping.prepare(Path(tmp)/"control", case, "control")
                self.assertEqual(common, control)
                events = Path(tmp)/"events"
                def grade(values):
                    events.write_text(json.dumps({"type":"item.completed","item":{"type":"agent_message","text":json.dumps(values)}}))
                    return [c["pass"] for c in shipping.grade(case,work,before,events,None,None,None)]
                self.assertEqual(grade(expected), [True, True])
                for key in expected:
                    self.assertEqual(grade({**expected,key:not expected[key]}), [True, False])
                (work/"DESIGN.md").write_text("changed")
                self.assertEqual(grade(expected), [False, True])
