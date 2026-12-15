import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from toolkit.setup import Conflict


class InstallVersions(unittest.TestCase):
    def test_numeric_and_prerelease_order(self):
        from toolkit.setup import version_key
        ordered = ["0.9.8", "0.10.0-beta.2", "0.10.0-beta.11", "0.10.0-rc.1", "0.10.0", "1.0"]
        for low, high in zip(ordered, ordered[1:]):
            self.assertLess(version_key(low), version_key(high))
        self.assertEqual(version_key("1.0"), version_key("1.0.0+build.9"))
        for bad in (None, 42, "1", "0.1.2-01", "v1.0.1", "01.2.3", "1.2.3-", "1.2.3+"):
            with self.assertRaises(Conflict):
                version_key(bad)

    def test_cli_guard(self):
        with tempfile.TemporaryDirectory() as tmp:
            game = Path(tmp)
            cli = Path(__file__).resolve().parents[1] / "bin/setup-game"
            subprocess.run([cli, "init", "--path", game], capture_output=True, check=True)
            manifest = game / ".game-dev/manifest.json"
            original = json.loads(manifest.read_text())
            def snapshot():
                return {p: p.read_bytes() for p in game.rglob("*") if p.is_file()}
            for change in (dict(toolkit_version="999.0.0"), dict(template_version="999.0.0"),
                           dict(skill_versions={"game-docs":"999.0.0"}), dict(toolkit_version=None),
                           dict(schema=True), dict(schema=2), dict(skill_versions=[])):
                manifest.write_text(json.dumps({**original, **change}))
                before = snapshot()
                for command in (["init"], ["update"], ["agents","add","claude"]):
                    for flags in (["--dry-run"], []):
                        result = subprocess.run([cli,*command,"--path",game,*flags], capture_output=True, text=True)
                        self.assertEqual(result.returncode, 1, (change, command, flags))
                        self.assertNotIn("Traceback", result.stderr)
                        if "999" in str(change):
                            self.assertIn("999.0.0", result.stderr)
                            self.assertIn(original["toolkit_version"], result.stderr)
                        self.assertEqual(snapshot(), before)
