import os
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evals"))
from cases import godot_binary


class ObservationTests(unittest.TestCase):
    @unittest.skipUnless(godot_binary(), "needs Godot")
    def test_orders_and_retry(self):
        import parcel_session
        import subprocess
        import json
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for order, first in [("A", "Shortcut"), ("B", "Long route")]:
                work = root / order
                parcel_session.prepare(work)
                result = subprocess.run([godot_binary(), "--headless", "--path", work,
                    "--script", str(Path(__file__).resolve().parents[1] / "evals/probe_route.gd"),
                    "--", *parcel_session.options(order)], text=True, capture_output=True, timeout=30)
                self.assertEqual(result.returncode, 0, result.stderr)
                rows = [json.loads(line) for line in (work / "actions.jsonl").read_text().splitlines()]
                self.assertEqual(rows[0]["first_option"], first)
                rows = rows[1:]
                self.assertTrue(any(r["key"] == "P" for r in rows))
                self.assertTrue(any(r["key"] == "R" for r in rows))
                self.assertEqual([r["minutes"] for r in rows if r["key"] == "Enter"
                                  and r["delivered"] == 2][:2], [8, 5])

    @unittest.skipUnless(godot_binary(), "needs Godot")
    def test_play_by_click_in_both_orders(self):
        import parcel_session
        import subprocess
        import json
        with tempfile.TemporaryDirectory() as tmp:
            for order in ["A", "B"]:
                flags = [] if os.environ.get("GAME_DEV_TEST_GRAPHICS") == "1" else ["--headless"]
                work = Path(tmp) / order
                parcel_session.prepare(work)
                result = subprocess.run([godot_binary(), *flags, "--path", work,
                    "--script", str(Path(__file__).with_name("probe_parcel_click.gd").resolve()),
                    "--", *parcel_session.options(order)], text=True, capture_output=True, timeout=15)
                self.assertEqual(result.returncode, 0, result.stderr)
                rows = [json.loads(line) for line in (work / "actions.jsonl").read_text().splitlines()][1:]
                self.assertEqual([r["key"] for r in rows], ["S","Escape","L","P","P","Enter","S","Enter","R"])
                self.assertEqual([r["minutes"] for r in rows if r["key"] == "Enter"], [4, 5])
                self.assertEqual(rows[-1]["delivered"], 0)

    @unittest.skipUnless(godot_binary(), "needs Godot")
    def test_motion_and_previous_completed_result(self):
        import parcel_session
        import subprocess
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp) / "room"
            parcel_session.prepare(work)
            result = subprocess.run([godot_binary(), "--headless", "--path", work,
                "--script", str(Path(__file__).with_name("probe_feedback.gd").resolve())],
                text=True, capture_output=True, timeout=15)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertNotIn("ERROR:", result.stderr)
