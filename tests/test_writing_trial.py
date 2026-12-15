import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evals"))
import writing_trial as trial


class WritingTests(unittest.TestCase):
    def test_bad_ledgers(self):
        rows = trial.history(2)
        text = "\n".join(rows)+"\n"
        self.assertTrue(trial.valid(text, rows))
        for bad in [text+rows[-1]+"\n", text.replace("proposed", "approved"),
                    text.replace("D-01", "D-99"), text.replace(rows[0], ""),
                    text.replace(rows[-1], rows[0]), text+"Last conversation\n"]:
            self.assertFalse(trial.valid(bad, rows))

    def test_reads_have_strict_types(self):
        expected = trial.recovery(2)
        self.assertTrue(trial.correct(expected, expected))
        for key in expected:
            self.assertFalse(trial.correct({**expected, key: None}, expected))
        self.assertFalse(trial.correct(dict(expected, current=0), expected))

    def test_noop_preserves_bytes_and_local_work(self):
        before = {"notes": "original", trial.LEDGER: "A", trial.INDEX: "B"}
        for path in before:
            self.assertFalse(trial.scoped(before, {**before, path: "edit"}, set()))
        self.assertFalse(trial.scoped(before, {**before, "notes":"edit"}, {trial.LEDGER}))
        self.assertTrue(trial.scoped(before, {**before, trial.INDEX:"edit"}, {trial.INDEX}))

    def test_history_retains_early_decision(self):
        previous = []
        for n in range(101):
            rows = trial.history(n)
            self.assertEqual(len(rows), 2*n+1)
            self.assertEqual(rows[:len(previous)], previous)
            self.assertEqual(len({r.split()[0] for r in rows}), len(rows))
            previous = rows

    def test_interruption_detects_lost_files(self):
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as tmp:
            game = Path(tmp)
            (game / "studio").mkdir()
            (game / trial.INDEX).write_text(trial.pointer(1))
            (game / trial.LEDGER).write_text("\n".join(trial.history(1))+"\n")
            before = trial.snapshot(game)
            self.assertTrue(all(trial.inspect_files(game, before, 1, "repeat").values()))
            (game / trial.INDEX).write_text(trial.pointer(0))
            stale = trial.snapshot(game)
            self.assertTrue(all(trial.inspect_files(game, stale, 1, "audit").values()))
            self.assertFalse(trial.inspect_files(game, stale, 1, "repair")["pointer"])
            (game / trial.INDEX).write_text(trial.pointer(1))
            self.assertTrue(all(trial.inspect_files(game, stale, 1, "repair").values()))
            (game / trial.LEDGER).unlink()
            checks = trial.inspect_files(game, stale, 1, "repair")
            self.assertFalse(checks["scope"])
            self.assertFalse(checks["ledger"])

    def test_long_form_record(self):
        original = trial.archive()
        self.assertEqual(len(original), 100)
        changed = "\n".join(original)+"\nD-101 supersedes D-37. Retry now free for faster learning."
        self.assertTrue(trial.retained(changed))
        self.assertFalse(trial.retained(changed.replace(original[0], "")))
        self.assertFalse(trial.retained(changed+"\n"+original[40]))
        self.assertFalse(trial.retained(changed.replace("D-101", "D-99")))

    def test_controlled_cycle_and_failure_stop(self):
        from tempfile import TemporaryDirectory
        from unittest.mock import patch

        def fake_session(cli, game, folder, prompt, readonly, skill):
            task = folder.name.split("-")[-1]
            self.assertEqual(readonly, task == "audit")
            if task == "record":
                (game / trial.LEDGER).write_text("\n".join(trial.history(1))+"\n")
            if task in ("record", "repair"):
                (game / trial.INDEX).write_text(trial.pointer(1))
            if task == "repeat" and corrupt:
                (game / "draft.txt").write_text("Lost unrelated work")
            return True, "fixture", None, 0

        for corrupt in (False, True):
            with TemporaryDirectory() as tmp, patch("builtins.print"), \
                    patch.object(trial, "session", side_effect=fake_session), \
                    patch.object(trial, "answer", return_value=trial.recovery(1)):
                output = Path(tmp)
                self.assertEqual(trial.experiment("unused", trial.ROOT, output, 1), not corrupt)
                rows = json.loads((output / "summary.json").read_text())["results"]
                self.assertEqual(len(rows), 2 if corrupt else 4)
                self.assertEqual(rows[-1]["status"], "FAIL" if corrupt else "PASS")
