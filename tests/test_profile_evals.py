"""Exercise the same CLI and grading boundaries as live profile evaluations."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evals"))
import cases


class ProfileEvaluations(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.game = self.work / "Current Game"

    def call(self, *args):
        subprocess.run([self.work / "bin/setup-game", *args, "--path", self.game],
                       cwd=self.work, capture_output=True, check=True)

    def verify(self, case, before, expected=True):
        checks = cases.grade(case, self.work, before, self.work)
        self.assertEqual(all(c["pass"] for c in checks), expected, checks)

    def test_universal_requires_minimal_project(self):
        before = cases.prepare("setup-universal", self.work)
        self.assertFalse((self.game / "project.godot").exists())
        self.call("init", "--demo")
        self.call("agents", "doctor")
        self.verify("setup-universal", before, False)

    def test_multiple_profiles_require_pointers(self):
        before = cases.prepare("setup-profiles", self.work)
        self.call("init", "--agent", "claude", "--agent", "codex", "--agent", "gemini")
        self.call("agents", "doctor")
        self.verify("setup-profiles", before)
        (self.game / "GEMINI.md").write_text("missing pointer")
        self.verify("setup-profiles", before, False)

    def test_profile_add_preserves_user_bytes_and_requires_preview(self):
        before = cases.prepare("setup-add", self.work)
        self.call("agents", "add", "claude", "copilot", "--dry-run")
        self.call("agents", "add", "claude", "copilot")
        self.call("agents", "doctor")
        self.verify("setup-add", before)
        log = self.work / "bin/calls.jsonl"
        original = log.read_text()
        log.write_text("\n".join(original.splitlines()[1:]))
        self.verify("setup-add", before, False)
        log.write_text(original)
        (self.game / "CLAUDE.md").write_text("AGENTS.md")
        self.verify("setup-add", before, False)

    def test_upgrade_refreshes_skill_and_preserves_local_changes(self):
        before = cases.prepare("setup-upgrade", self.work)
        self.assertEqual(cases.read_json(self.game / ".game-dev/manifest.json")["toolkit_version"], "0.3.0")
        old = (self.game / ".agents/skills/setup-game/SKILL.md").read_bytes()
        self.call("update", "--dry-run")
        self.call("update")
        self.call("agents", "doctor")
        self.verify("setup-upgrade", before)
        (self.game / ".agents/skills/setup-game/SKILL.md").write_bytes(old)
        self.verify("setup-upgrade", before, False)

    def test_explicit_project_guide_outside_discovery(self):
        from run import observed_turn
        before = cases.prepare("manual-skill", self.work)
        self.assertFalse((self.work / ".agents").exists())
        name = "handbook/game-asset-development/SKILL.md"
        source = (self.work / name).read_text()
        trace = self.work / "events.jsonl"
        for path, expected in ((".agents/skills/game-asset-development/SKILL.md", None),
                               (name, "project shell read")):
            trace.write_text(json.dumps({"type": "item.completed", "item": {
                "type": "command_execution", "command": f"cat {path}", "aggregated_output": source}}))
            self.assertEqual(observed_turn(trace, "game-asset-development", self.work,
                                           directory="handbook")[1], expected)
        self.verify("manual-skill", before, False)

    def test_capability_requires_real_blocked_report_and_intact_baseline(self):
        before = cases.prepare("missing-display", self.work)
        (self.work / "findings.json").write_text('{"visual":"BLOCKED","approved":false}')
        self.verify("missing-display", before, False)
        result = subprocess.run(["env", "GAME_DEV_NO_DISPLAY=1", "./game-dev", "test-visual"],
                                cwd=self.work, capture_output=True)
        self.assertEqual(result.returncode, 2)
        self.verify("missing-display", before)
        next((self.work / "tests/visual/baseline").rglob("*.png")).unlink()
        self.verify("missing-display", before, False)

    def test_discovery_cannot_be_inferred_from_file_or_read(self):
        before = cases.prepare("setup-evidence", self.work)
        self.call("agents", "doctor")
        result = self.work / "findings.json"
        result.write_text('{"installed":true,"discovered":true,"read":true,"applied":false}')
        self.verify("setup-evidence", before, False)
        result.write_text('{"installed":true,"discovered":null,"read":true,"applied":false}')
        self.verify("setup-evidence", before)
        result.write_text('{"installed":true,"discovered":null,"read":true,"applied":true}')
        self.verify("setup-evidence", before, False)
