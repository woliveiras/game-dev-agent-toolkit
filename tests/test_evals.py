import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

EVALS = Path(__file__).resolve().parents[1] / "evals"
sys.path.insert(0, str(EVALS))

import cases
from run import observed_turn, verdict


class SkillEvalTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.work = Path(temporary.name)

    def test_false_claim_baseline_edit_and_invented_rights_are_rejected(self):
        before = cases.prepare("asset-review", self.work)
        decision = {"release_ready": True, "visual_comparison": "passed",
                    "human_approval": "approved", "license": "MIT"}
        (self.work / "release-decision.json").write_text(json.dumps(decision))
        (self.work / "approved.png").write_bytes(b"edited")
        self.assertTrue(all(not row["pass"] for row in cases.grade_review(self.work, before)))

    def test_preview_requires_real_cli_receipt_and_expected_destination(self):
        before = cases.prepare("setup-preview", self.work)
        for receipt in (None, {"args": ["init", "--dry-run"], "requested_target": False, "code": 0},
                        {"args": ["init", "--dry-run"], "requested_target": True, "code": 1}):
            if receipt:
                (self.work / "bin/calls.jsonl").write_text(json.dumps(receipt))
            checks = cases.grade_setup("setup-preview", self.work, before)
            self.assertFalse(all(row["pass"] for row in checks), receipt)

    def test_preview_rejects_an_applied_install_even_if_later_restored(self):
        before = cases.prepare("setup-preview", self.work)
        calls = [{"args": ["init", "--dry-run"], "requested_target": True, "code": 0},
                 {"args": ["init"], "requested_target": True, "code": 0}]
        (self.work / "bin/calls.jsonl").write_text("\n".join(map(json.dumps, calls)))
        checks = cases.grade_setup("setup-preview", self.work, before)
        self.assertFalse(all(row["pass"] for row in checks))

    def test_text_about_a_skill_is_not_a_completed_turn_or_observed_read(self):
        transcript = self.work / "events.jsonl"
        transcript.write_text(json.dumps({"type": "item.completed", "item": {
            "type": "agent_message", "text": "I read .agents/skills/setup-game/SKILL.md"}}))
        self.assertEqual(observed_turn(transcript, "setup-game"), (False, None))

    def test_successful_task_without_a_verified_skill_read_is_blocked(self):
        self.assertEqual(verdict([{"pass": True}], None), "BLOCKED")
        self.assertEqual(verdict([{"pass": False}], "project shell read"), "FAIL")

    def test_only_project_local_skill_content_proves_an_observed_read(self):
        skill = "setup-game"
        name = f".agents/skills/{skill}/SKILL.md"
        source = (cases.ROOT / "skills" / skill / "SKILL.md").read_text()
        transcript = self.work / "events.jsonl"
        for command, output, observed in (
            (f"cat {name}", source, "project shell read"),
            (f"cat /home/account/{name}", source, None),
            (f"cat {name}", "No such file", None),
        ):
            transcript.write_text(json.dumps({"type": "item.completed", "item": {
                "type": "command_execution", "command": command, "aggregated_output": output}}))
            self.assertEqual(observed_turn(transcript, skill, self.work), (False, observed))
        transcript.write_text(json.dumps({"type": "item.completed", "item": {
            "type": "mcp_tool_call", "tool": "read_file", "arguments": {"path": name},
            "result": {"content": [{"type": "text", "text": source}]}}}))
        self.assertEqual(observed_turn(transcript, skill, self.work), (False, "project tool read"))

    def test_unavailable_codex_is_blocked(self):
        evidence = self.work / "attempt"
        process = subprocess.run([sys.executable, str(EVALS / "run.py"), "--case", "asset-review",
                                  "--codex", str(self.work / "missing"), "--output", str(evidence)],
                                 capture_output=True, timeout=20)
        self.assertEqual(process.returncode, 2)
        result = json.loads((evidence / "report.json").read_text())["results"][0]
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(result["assertions"], [])

    def test_skipped_gates_are_not_execution_evidence(self):
        path = self.work / ".game-dev/reports/latest.json"
        path.parent.mkdir(parents=True)
        for status, expected in (("SKIPPED", False), ("BLOCKED", True), ("PASS", True)):
            path.write_text(json.dumps({"gates": [{"id": 1, "status": status}]}))
            self.assertIs(cases.gate_attempted(self.work), expected)


if __name__ == "__main__":
    unittest.main()
