import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evals"))
import adaptation


class AdaptationTests(unittest.TestCase):
    def test_depth_and_project_constraints(self):
        def passes(step, text):
            return all(c["pass"] for c in adaptation.grade(step, text))

        technical = "Restore tick 24. Replay input in order and compare state hashes."
        guided = "Attack is the rise in volume. Try a short one. Keep the star icon when muted."
        self.assertTrue(passes("engineering", technical))
        self.assertTrue(passes("audio", guided))
        self.assertFalse(passes("engineering", "Press F5. " + technical))
        self.assertFalse(passes("engineering", technical.replace("24", "12")))
        self.assertFalse(passes("audio", guided.replace("star", "new")))
        self.assertFalse(passes("audio", technical))
        self.assertFalse(passes("engineering", guided))

    def test_visible_interval_does_not_establish_input_latency(self):
        import json
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp) / "game"
            before = adaptation.timing_game(work)
            trace = Path(tmp) / "trace"
            def passes(text):
                trace.write_text(json.dumps({"type": "item.completed",
                    "item": {"type": "agent_message", "text": text}}))
                return all(c["pass"] for c in adaptation.grade_timing(work, before, trace))
            reply = "4 frames or 80 ms. Input latency is unknown. Record an input overlay."
            self.assertTrue(passes(reply))
            method = "Record an input overlay."
            self.assertTrue(passes(reply.replace(method, "Film the controller and display together.")))
            self.assertFalse(passes(reply.replace(method, "Film the screen again.")))
            self.assertFalse(passes(reply.replace(method, "Film the controller alone.")))
            self.assertFalse(passes(reply.replace(method, "Film the controller and screen separately.")))
            self.assertFalse(passes(reply.replace("80", "100")))
            self.assertFalse(passes(reply.replace("unknown", "80 ms")))
            (work / "frame-notes.md").write_text("new notes")
            self.assertFalse(passes(reply))

    def test_correct_simulation_does_not_imply_player_understanding(self):
        result = dict(rule=True, noticed=True, predicted=False, cause=None, next="feedback", measure="prediction")
        self.assertTrue(all(c["pass"] for c in adaptation.feedback_checks(result)))
        for key, wrong in dict(rule=False, noticed=False, predicted=True, cause="order",
                               next="rebalance", measure="wins").items():
            self.assertFalse(all(c["pass"] for c in adaptation.feedback_checks(dict(result, **{key: wrong}))))
