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
