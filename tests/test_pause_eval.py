import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

EVALS = Path(__file__).resolve().parents[1] / "evals"
sys.path.insert(0, str(EVALS))

import pause_keyboard as pause
from cases import godot_binary
from native_eval import require_sandbox


class PauseKeyboardTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="keyboard evaluation ")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

    @unittest.skipUnless(godot_binary(), "needs the Godot editor")
    def test_native_player_journey_detects_the_leaking_enter(self):
        # Both games contain trusted repository fixtures. This regression needs no LLM or Codex CLI.
        for faulty in (True, False):
            with self.subTest(faulty=faulty):
                game = self.root / str(faulty)
                pause.prepare(game, faulty=faulty)
                self.assertFalse((game / pause.PROBE.name).exists())
                command = [godot_binary(), "--headless", "--path", str(game)]
                subprocess.run([*command, "--import"], check=True, capture_output=True, timeout=90)
                process = subprocess.run([*command, "--script", str(pause.PROBE)], stdout=subprocess.PIPE,
                                         stderr=subprocess.STDOUT, text=True, timeout=60)
                checks = pause.observations(process.returncode, "ERROR:" not in process.stdout, process.stdout)
                failed = {row["assertion"] for row in checks if not row["pass"]}
                expected = {pause.OBSERVATIONS[field] for field in
                            ("closing_enter_preserved", "fresh_enter_awarded")} if faulty else set()
                self.assertEqual(failed, expected, process.stdout)
                self.assertEqual(len(checks), len(pause.OBSERVATIONS) + 1)

    @unittest.skipUnless(godot_binary() and shutil.which(os.environ.get("CODEX_BIN", "codex")),
                         "needs Godot and the Codex sandbox")
    def test_submitted_regression_must_distinguish_the_two_input_paths(self):
        cli = shutil.which(os.environ.get("CODEX_BIN", "codex"))
        try:
            require_sandbox(cli)
        except RuntimeError as err:
            self.skipTest(str(err))
        game, evidence = self.root / "game", self.root / "evidence"
        evidence.mkdir()
        before = pause.prepare(game, faulty=True)
        shutil.copyfile(pause.FIXTURE / "pause_survey.gd", game / "scenes/pause_survey.gd")
        suite = game / "tests/run.gd"
        original = suite.read_text()
        suite.write_text(original.replace("func _integration() -> void:", 'func _integration() -> void:\n\tcheck(true, "trivial")'))
        checks = pause.grade(game, before, evidence, cli)
        self.assertEqual([c["assertion"] for c in checks if not c["pass"]],
                         ["the regression fails a clean assertion on the leaking Enter"])

        suite.write_text(original.replace("func _integration() -> void:",
                                          "func _integration() -> void:\n\tawait _resume_with_enter()") + """
func _resume_with_enter() -> void:
    var scene = load("res://scenes/pause_survey.tscn").instantiate()
    root.add_child(scene)
    await process_frame
    var field = scene.get_node("Field")
    var beacon = field.get_node("Beacon")
    field.get_node("Courier").position = beacon.position
    _send_key(KEY_ESCAPE, true)
    _send_key(KEY_ESCAPE, false)
    await process_frame
    _send_key(KEY_ENTER, true)
    _send_key(KEY_ENTER, false)
    await process_frame
    check(not beacon.used, "Resuming in range must preserve the beacon")
    await create_timer(0.65).timeout
    scene.free()
""".replace("    ", "\t"))
        checks = pause.grade(game, before, evidence, cli)
        self.assertTrue(all(c["pass"] for c in checks), checks)


if __name__ == "__main__":
    unittest.main()
