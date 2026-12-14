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

    def test_returning_player_and_abandoned_record(self):
        import presentation as pilot
        hud = dict(cost_symbol="cell", delta=-1, animate="balance", remove="ticker", first_use_verified=False)
        self.assertTrue(pilot.correct("battery-review", hud))
        self.assertFalse(pilot.correct("battery-review", dict(hud, first_use_verified=True)))
        score = dict(previous=10, best=5, change=-2, record=False)
        self.assertTrue(pilot.correct("solo-result", score))
        self.assertFalse(pilot.correct("solo-result", dict(score, best=4)))
        self.assertFalse(pilot.correct("solo-result", dict(score, record=True)))

    def test_device_switch_and_high_score(self):
        import presentation as pilot
        focus = dict(rings=[False, True, True, False, True], navigation=True, activations=0)
        self.assertTrue(pilot.correct("focus-switch", focus))
        self.assertFalse(pilot.correct("focus-switch", dict(focus, navigation=False)))
        score = dict(primary="replay", location="result", free_cost=0, celebrations=[3])
        self.assertTrue(pilot.correct("record-action", score))
        self.assertFalse(pilot.correct("record-action", dict(score, celebrations=[1, 3, 4])))

    def test_outcome_depends_on_goal(self):
        import presentation as pilot
        outcome = dict(losses=[1], best=12, debit=0, first_use=False)
        self.assertTrue(pilot.correct("zero-result", outcome))
        for bad in [dict(losses=[1, 2]),dict(losses=[1,3]),dict(best=0),dict(debit=1),dict(first_use=True)]:
            self.assertFalse(pilot.correct("zero-result", {**outcome,**bad}))
