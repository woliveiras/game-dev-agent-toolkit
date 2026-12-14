import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evals"))
import parcel_session
from cases import godot_binary


@unittest.skipUnless(godot_binary(), "needs Godot")
class HierarchyTests(unittest.TestCase):
    def replay(self, probe, layout, order):
        with tempfile.TemporaryDirectory() as tmp:
            game = Path(tmp) / "game"
            parcel_session.prepare(game, layout)
            flags = [] if os.environ.get("GAME_DEV_TEST_GRAPHICS") == "1" else ["--headless"]
            result = subprocess.run([godot_binary(), *flags, "--path", game, "--script",
                Path(__file__).with_name(probe).resolve(), "--", *parcel_session.options(order, layout)],
                text=True, capture_output=True, timeout=12)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertNotIn("ERROR:", result.stderr)

    def test_discovery_and_optional_forecast(self):
        for layout in ("compact", "planning"):
            for order in ("A", "B"):
                with self.subTest(layout=layout, order=order):
                    self.replay("probe_hierarchy.gd", layout, order)

    def test_direct_and_modal(self):
        for layout in ("direct", "compact"):
            with self.subTest(layout=layout):
                self.replay("probe_commit.gd", layout, "A")

    def test_refined_session(self):
        for order in ("A", "B"):
            with self.subTest(order=order):
                self.replay("probe_refined.gd", "refined", order)

    def test_seeded_challenges(self):
        for order in ("A", "B"):
            self.replay("probe_challenge.gd", "challenge", order)

    def test_district(self):
        for order in ["A", "B"]:
            self.replay("probe_district.gd", "district", order)
