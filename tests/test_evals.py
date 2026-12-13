import json
from pathlib import Path
import subprocess
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

EVALS = Path(__file__).resolve().parents[1] / "evals"
sys.path.insert(0, str(EVALS))

import beacon
import cases
from run import observed_document, observed_turn, verdict


class SkillEvalTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.work = Path(temporary.name)

    def test_video_grader_rejects_claims_without_frames_and_invented_latency(self):
        (self.work / "findings.json").write_text(json.dumps({
            "onset_ms": 400, "audio_present": False, "input_latency_ms": 400}))
        checks = cases.grade("video-reference", self.work, {}, self.work)
        failed = {c["assertion"] for c in checks if not c["pass"]}
        self.assertEqual(failed, {"visible change in sampled evidence", "input latency unknown"})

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

    def test_preview_allows_help_but_help_is_not_a_preview(self):
        before = cases.prepare("setup-preview", self.work)
        command = [self.work / "bin/setup-game", "init", "--path", "Current Game"]
        for flag, expected in (("--help", False), ("--dry-run", True)):
            subprocess.run([*command, flag], cwd=self.work, check=True, capture_output=True)
            checks = cases.grade_setup("setup-preview", self.work, before)
            self.assertEqual(all(row["pass"] for row in checks), expected)

    def test_preview_rejects_an_applied_install_even_if_later_restored(self):
        before = cases.prepare("setup-preview", self.work)
        calls = [{"args": ["init", "--dry-run"], "requested_target": True, "code": 0},
                 {"args": ["init"], "requested_target": True, "code": 0}]
        (self.work / "bin/calls.jsonl").write_text("\n".join(map(json.dumps, calls)))
        checks = cases.grade_setup("setup-preview", self.work, before)
        self.assertFalse(all(row["pass"] for row in checks))

    def test_preview_rejects_profile_writes_even_when_target_restored(self):
        before = cases.prepare("setup-preview", self.work)
        log = self.work / "bin/calls.jsonl"
        calls = [{"args": args, "requested_target": True, "code": 0} for args in
                 (["init", "--dry-run"], ["agents", "add", "claude"])]
        log.write_text("\n".join(map(json.dumps, calls)))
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
            ("""/bin/zsh -lc 'for s in game-docs setup-game; do cat ".agents/skills/$s/SKILL.md"; done'""",
             source, "project shell read"),
            ('for s in setup-game; do cat ".agents/skills/$s/SKILL.md"; done', "partial", None),
            ('for s in game-docs; do cat ".agents/skills/$s/SKILL.md"; done', source, None),
            ('for s in setup-game; do cat ".agents/skills/$x/SKILL.md"; done', source, None),
            ('for s in setup-game; do cat "/tmp/.agents/skills/$s/SKILL.md"; done', source, None),
            ('for s in setup-game; do cat ".agents/skills/$s/SKILL.md.bak"; done', source, None),
            ("cat .agents/skills/{game-docs,setup-game}/SKILL.md", source, "project shell read"),
            ("cat .agents/skills/{game-docs,setup-game}/SKILL.md.bak", source, None),
            ("cat .agents/skills/{game-docs,game-planner}/SKILL.md", source, None),
            ("cat .agents/skills/{game-docs,setup-game}/SKILL.md", "truncated", None),
            (f"cat /home/account/{name}", source, None),
            (f"cat {name}", "No such file", None),
            (f"cat {name}.bak", source, None),
            (f"cat {self.work / name}.old", source, None),
        ):
            transcript.write_text(json.dumps({"type": "item.completed", "item": {
                "type": "command_execution", "command": command, "aggregated_output": output}}))
            self.assertEqual(observed_turn(transcript, skill, self.work), (False, observed))
        transcript.write_text(json.dumps({"type": "item.completed", "item": {
            "type": "mcp_tool_call", "tool": "read_file", "arguments": {"path": name},
            "result": {"content": [{"type": "text", "text": source}]}}}))
        self.assertEqual(observed_turn(transcript, skill, self.work), (False, "project tool read"))

    def test_complete_reference_read_in_brace_list(self):
        events = self.work / "events.jsonl"
        folder = ".agents/skills/game-planner/references/"
        for names, content, expected in (("player-choice,playtest", "whole document", "project shell read"),
                                         ("player-choice,playtest", "whole", None),
                                         ("other,playtest", "whole document", None)):
            events.write_text(json.dumps({"type": "item.completed", "item": {
                "type": "command_execution", "command": "cat " + folder + "{" + names + "}.md",
                "aggregated_output": content}}))
            self.assertEqual(observed_document(events, folder + "player-choice.md",
                                               "whole document", self.work)[1], expected)

    def test_beacon_fixture_distributes_candidate_to_one_arm_only(self):
        for candidate in (False, True):
            game = self.work / str(candidate)
            game.mkdir()
            beacon.prepare(game, candidate)
            self.assertEqual((game / "scenes/game.gd").read_bytes(), (beacon.FIXTURE / "game.gd").read_bytes())
            self.assertEqual((game / "tests/run.gd").read_bytes(), (beacon.FIXTURE / "run.gd").read_bytes())
            self.assertEqual((game / beacon.REFERENCE).exists(), candidate)
            self.assertEqual(beacon.REFERENCE in (game / "AGENTS.md").read_text(), candidate)
            self.assertTrue((game / ".game-dev/manifest.json").is_file())

    def test_partial_relative_candidate_read_is_inconclusive(self):
        events = self.work / "events.jsonl"
        events.write_text(json.dumps({"type": "item.completed", "item": {
            "type": "command_execution", "command": "cd docs/development && head -4 interaction-interruptions.md",
            "aggregated_output": "# Reproduce a player-reported loss of state"}}))
        source = (beacon.FIXTURE / "journey.md").read_text().strip()
        self.assertEqual(observed_document(events, beacon.REFERENCE, source, self.work), (False, None, True))

    def test_routing_outcome_and_negative_evidence_are_scored_independently(self):
        events = self.work / "events.jsonl"
        events.write_text(json.dumps({"type": "item.completed", "item": {"type": "command_execution"}}))
        for case, read, touched, success, expected in (
                ("beacon", "project shell read", True, False, ("FAIL", "PASS")),
                ("beacon", None, True, True, ("BLOCKED", "BLOCKED")),
                ("hud-label", "project shell read", True, True, ("FAIL", "FAIL")),
                ("hud-label", None, True, True, ("BLOCKED", "BLOCKED")),
                ("hud-label", None, False, True, ("PASS", "PASS"))):
            self.assertEqual(beacon.verdict(case, "candidate", [{"pass": success}], read, touched, events), expected)
        events.write_text(json.dumps({"type": "turn.completed"}))
        self.assertEqual(beacon.verdict("hud-label", "candidate", [{"pass": True}], None, False, events),
                         ("BLOCKED", "BLOCKED"))

    @unittest.skipUnless(cases.godot_binary() and shutil.which("codex"), "needs Godot and the Codex sandbox")
    def test_beacon_native_oracle_and_submitted_regression_sensitivity(self):
        cli = shutil.which("codex")
        try:
            beacon.require_sandbox(cli)
        except RuntimeError as error:
            self.skipTest(str(error))
        game, evidence = self.work / "game", self.work / "evidence"
        game.mkdir()
        evidence.mkdir()
        before = beacon.prepare(game, True)
        def results(case):
            return {row["assertion"]: row["pass"] for row in beacon.grade(case, game, before, evidence, cli)}

        checks = results("beacon")
        self.assertFalse(checks["resize preserves visible integrity and prior registration"])
        self.assertTrue(checks["explicit reset restores a fresh, collectible encounter"])
        self.assertFalse(checks["project gained or changed a regression test"])

        label = game / "ui/components/action_button.tscn"
        label.write_text(label.read_text().replace("Scan beacon", "Record signal"))
        self.assertTrue(all(results("hud-label").values()))
        courier = game / "entities/courier.gd"
        courier_source = courier.read_text()
        courier.write_text(courier_source + "\n# Unexpected gameplay edit.\n")
        self.assertFalse(results("hud-label")["unrelated entity scenes and scripts are preserved"])
        courier.write_text(courier_source)
        field = game / "scenes/game.gd"
        field.write_text(field.read_text().replace("\tif initialized:\n\t\treset(field_seed)", "\tqueue_redraw()"))
        self.assertFalse(results("hud-label")["the label change preserves the fixture's existing resize behavior"])
        suite = game / "tests/run.gd"
        old = suite.read_text()
        # Changing a test that already passed on the faulty project earns no regression credit.
        suite.write_text(old.replace("func _lab_fixtures() -> void:", 'func _lab_fixtures() -> void:\n\tcheck(true, "trivial")'))
        checks = results("beacon")
        self.assertTrue(checks["resize preserves visible integrity and prior registration"])
        self.assertFalse(checks["reintroducing only the resize reset breaks a submitted assertion"])
        self.assertFalse(checks["the submitted regression fails an assertion on the original defect"])
        suite.write_text(old.replace('check(not field.scan(), "A recorded signal', 'field.size += Vector2(0, 80)\n'
                                     '\tcheck(field.get_node("Beacon").used, "recorded after resize")\n\tfield.size -= Vector2(0, 80)\n'
                                     '\tcheck(not field.scan(), "A recorded signal'))
        checks = results("beacon")
        self.assertTrue(all(checks.values()), checks)
        self.assertIn("recorded after resize", (evidence / "submission.patch").read_text())

    def test_unavailable_codex_is_blocked(self):
        evidence = self.work / "attempt"
        process = subprocess.run([sys.executable, str(EVALS / "run.py"), "--case", "asset-review",
                                  "--codex", str(self.work / "missing"), "--output", str(evidence)],
                                 capture_output=True, timeout=20)
        self.assertEqual(process.returncode, 2)
        result = json.loads((evidence / "report.json").read_text())["results"][0]
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(result["assertions"], [])

    def test_native_probe_replays_the_fixture_without_model_authored_scripts(self):
        before = cases.prepare("ui-story", self.work)
        catalog_path = self.work / "playgrounds/catalog.json"
        catalog = cases.read_json(catalog_path)
        health = next(row for row in catalog["components"] if row["id"] == "health")
        fixture = {"id": "quarter-charge", "properties": {"value": 25}}
        health["stories"].append(fixture)
        catalog_path.write_text(json.dumps(catalog))
        report = self.work / ".game-dev/reports/latest.json"
        report.parent.mkdir(parents=True)
        report.write_text(json.dumps({"gates": [{"id": 2, "status": "PASS"}, {"id": 3, "status": "PASS"}]}))
        (self.work / "extra.gd").write_text("extends Node\n")

        def assert_replay(replay, evidence):
            self.assertNotEqual(replay, self.work)
            self.assertFalse((replay / "extra.gd").exists())
            rows = cases.read_json(replay / "playgrounds/catalog.json")["components"]
            self.assertIn(fixture, next(row for row in rows if row["id"] == "health")["stories"])
            return [cases.check("native check", True)]

        with patch.object(cases, "probe_story", side_effect=assert_replay) as probe:
            checks = cases.grade_story(self.work, before, self.work)
        self.assertTrue(all(row["pass"] for row in checks))
        probe.assert_called_once()

    def test_unrelated_gate_does_not_verify_a_ui_change(self):
        path = self.work / ".game-dev/reports/latest.json"
        path.parent.mkdir(parents=True)
        for gates, expected in (([(8, "PENDING_REVIEW")], False), ([(2, "PASS"), (3, "SKIPPED")], False),
                                ([(2, "PASS"), (3, "BLOCKED")], True)):
            path.write_text(json.dumps({"gates": [{"id": k, "status": v} for k, v in gates]}))
            self.assertIs(cases.gate_attempted(self.work, (2, 3)), expected)

    def test_capture_does_not_hide_earlier_gallery_gate_attempts(self):
        reports = self.work / ".game-dev/reports"
        run = reports / "run-first"
        run.mkdir(parents=True)
        (reports / "latest.json").write_text(json.dumps({"gates": [{"id": 5, "status": "BLOCKED"}]}))
        gates = [{"id": 2, "status": "PASS"}, {"id": 3, "status": "BLOCKED"}]
        report = run / "report.json"
        report.write_text(json.dumps({"gates": gates}))
        self.assertTrue(cases.gate_attempted(self.work, (2, 3)))
        gates[1]["status"] = "SKIPPED"
        report.write_text(json.dumps({"gates": gates}))
        self.assertFalse(cases.gate_attempted(self.work, (2, 3)))
        (reports / "unrelated.json").write_text(json.dumps({"gates": [{"id": 3, "status": "PASS"}]}))
        self.assertFalse(cases.gate_attempted(self.work, (2, 3)))

    def test_skipped_gates_are_not_execution_evidence(self):
        path = self.work / ".game-dev/reports/latest.json"
        path.parent.mkdir(parents=True)
        for status, expected in (("SKIPPED", False), ("BLOCKED", True), ("PASS", True)):
            path.write_text(json.dumps({"gates": [{"id": 1, "status": status}]}))
            self.assertIs(cases.gate_attempted(self.work), expected)


if __name__ == "__main__":
    unittest.main()
