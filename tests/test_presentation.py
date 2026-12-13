import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evals"))


class PresentationTests(unittest.TestCase):
    def test_matched_reference_and_rejected_shortcuts(self):
        import presentation as pilot
        import compare
        for case in pilot.PROMPTS:
            with tempfile.TemporaryDirectory() as tmp:
                a, left = pilot.prepare(Path(tmp) / "control", case, "control")
                b, right = pilot.prepare(Path(tmp) / "candidate", case, "candidate")
                b.pop(pilot.REFERENCE)
                self.assertEqual((a, left), (b, right))
            row = dict(case=case, variant="control", common_sha256=left, status="PASS",
                       assertions=[dict(assertion="decision", **{"pass": True})])
            batch = {"results": [row]}
            self.assertEqual(compare.compare(batch, batch)["status"], "FAIL")
        self.assertFalse(pilot.correct("costly-plan", {"forecast":"hidden","commit":"direct","remove_names":False}))
        self.assertFalse(pilot.correct("feel-trace", {"delay_ms":50,"preferred":"B"}))
