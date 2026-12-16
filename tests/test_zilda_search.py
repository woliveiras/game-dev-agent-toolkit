import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evals"))
import zilda_search as search


class SearchTests(unittest.TestCase):
    def test_rebuild_indexes(self):
        for arm in ("markdown", "sqlite"):
            with self.subTest(arm=arm):
                self.assertTrue(all(search.controls(arm).values()))
