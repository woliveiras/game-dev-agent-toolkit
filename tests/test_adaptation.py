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
