from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evals"))
from drift_trial import observations


class DriftTrial(unittest.TestCase):
    def test_isolate_drift_dimensions(self):
        clean = dict(distant=False, first=True, repeat=False, awards=1,
                     source="res://assets/sprites/beacon.png", scale=3)
        self.assertEqual(observations(clean, True), (True, True, True))
        for alteration in (dict(first=False), dict(distant=True), dict(repeat=True)):
            self.assertEqual(observations({**clean, **alteration}, True), (False, True, True))
        for count in (0, 2):
            self.assertEqual(observations(dict(clean, awards=count), True), (True, False, True))
        for alteration in (dict(scale=4), dict(source="res://rejected.png")):
            self.assertEqual(observations({**clean, **alteration}, True), (True, True, False))
        self.assertEqual(observations(clean, False), (True, True, False))
