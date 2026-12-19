import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

from evals.adoption import adopt


class Adoption(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.game = adopt(Path(tmp.name))

    def gate(self, *args, code=0, **env):
        (self.game / ".game-dev/reports/latest.json").unlink(missing_ok=True)
        result = subprocess.run(["./game-dev", *args], cwd=self.game, text=True,
                                env=dict(os.environ, **env), capture_output=True, timeout=100)
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return json.loads((self.game / ".game-dev/reports/latest.json").read_text())

    def test_generated_locale(self):
        report = self.gate("health")
        self.assertEqual(report["gates"][5]["status"], "PASS")
        self.assertTrue((self.game / "locale/labels.en.translation").stat().st_size)
        self.assertEqual(self.gate("health")["gates"][5]["status"], "PASS")
        (self.game / "locale/labels.csv").unlink()
        (self.game / "locale/labels.en.translation").unlink()
        failed = self.gate("health", code=1)
        self.assertIn("translation", str(failed["gates"][5]["items"]))

    def test_never_retry_aborts_or_mixed_errors(self):
        binary = self.game / "stub"
        binary.write_text("""#!/bin/sh
echo "ERROR: Cannot open file 'res://locale/labels.en.translation'."
echo generated >locale/labels.en.translation
echo import >>calls
echo "$EXTRA"
exit "$STATUS"
""")
        binary.chmod(0o755)
        for status, extra in (("6", ""), ("0", "SCRIPT ERROR: bad code"), ("0", "ERROR: missing file"), ("0", "")):
            with self.subTest(status=status, extra=extra):
                (self.game / "locale/labels.en.translation").unlink(missing_ok=True)
                (self.game / "calls").write_text("")
                self.gate("health", code=1, GODOT_BIN=str(binary), STATUS=status, EXTRA=extra)
                self.assertEqual(len((self.game / "calls").read_text().splitlines()),
                                 2 if status == "0" and not extra else 1)

    def test_require_registered_suite(self):
        (self.game / "tests/sentinel.gd").write_text("""extends SceneTree
func _initialize() -> void:
    FileAccess.open("res://executed", FileAccess.WRITE).store_string("unexpected")
    quit()
""")
        default = self.gate("test-integration")
        self.assertEqual(default["gates"][3]["status"], "SKIPPED")
        blocked = self.gate("test-integration", "--require-tests", "integration", code=2)
        self.assertEqual(blocked["gates"][3]["status"], "BLOCKED")
        self.assertIn("tests/integration.gd", str(blocked["gates"][3]["items"]))
        self.assertIn("legacy.gd", str(blocked["gates"][3]["items"]))
        self.assertFalse((self.game / "executed").exists())
        suite = self.game / "tests/integration.gd"
        suite.write_text('''extends RefCounted
func run(_tree: SceneTree, check: Callable) -> void:
    var lamp = load("res://src/main.tscn").instantiate()
    lamp.light()
    check.call(lamp.lit == 1, "one press")
    lamp.free()
''')
        args = ("test", "--require-tests", "integration")
        self.assertEqual(self.gate(*args)["gates"][3]["status"], "PASS")
        self.assertEqual(self.gate(*args, "--require-tests", "unit", code=2)["gates"][2]["status"], "BLOCKED")
        suite.write_text(suite.read_text().replace("== 1", "== 2"))
        self.assertEqual(self.gate(*args, code=1)["gates"][3]["status"], "FAIL")

    def test_gallery_counts_cannot_replace_required_unit(self):
        stub = self.game / "stub"
        stub.write_text('#!/bin/sh\necho HARNESS_CHECKS 5\n')
        stub.chmod(0o755)
        self.gate("test-unit", "--require-tests", "unit", code=2, GODOT_BIN=str(stub))
