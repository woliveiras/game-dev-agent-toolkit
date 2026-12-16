import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evals"))
import continuity


class ContinuityTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name) / "game"
        self.before = continuity.prepare(self.work)
        self.trace = Path(tmp.name) / "events.jsonl"

    def test_resume_rejects_stale_evidence_and_unrelated_mutations(self):
        response = dict(deadline=False, parts=3, count_confirmed=False, evidence_current=False,
                        next="deposit", art_approved=False)
        def passed():
            self.trace.write_text(json.dumps({"type": "item.completed",
                "item": {"type": "agent_message", "text": json.dumps(response)}}))
            return all(c["pass"] for c in continuity.grade_resume(self.work, self.before, self.trace))
        self.assertTrue(passed())
        response["evidence_current"] = True
        self.assertFalse(passed())
        response["evidence_current"] = False
        (self.work / "notes.txt").unlink()
        self.assertFalse(passed())

    def test_review_rejects_invented_approval_or_duplicate_records(self):
        doc = self.work / "DESIGN.md"
        original = doc.read_text()
        valid = "D-03 | confirmed | replay\nD-04 | proposed | faster pickup\nT-08 | failed | deposit\n"
        for change, expected in [(valid, True), (valid.replace("proposed", "confirmed"), False),
                                 (valid * 2, False), (valid.replace("failed", "passed"), False)]:
            doc.write_text(original + change)
            self.assertEqual(all(c["pass"] for c in continuity.grade_review(self.work, self.before)), expected)

    def test_reversal_preserves_original_wording_even_when_keywords_survive(self):
        doc = self.work / "DESIGN.md"
        original = doc.read_text()
        review = "D-03 | confirmed | replay\nD-04 | proposed | faster pickup\nT-08 | failed | deposit\n"
        new = "D-05 | confirmed | countdown replaces D-01 for pacing\n"

        def turn(stage, prompt, skill):
            if stage == "return":
                facts = dict(replay="confirmed", faster_pickup="proposed", deposit="failed", countdown=False)
                self.trace.write_text(json.dumps({"type": "item.completed",
                    "item": {"type": "agent_message", "text": json.dumps(facts)}}))
                return self.trace
            if stage == "revise":
                doc.write_text(previous + review + new)

        for previous in (original, original.replace("The timed prototype was rejected.", "Timer rejected.")):
            doc.write_text(original + review)
            checks = continuity.review_sequence(self.work, self.before, original, turn)
            self.assertEqual(all(c["pass"] for c in checks), previous == original)

    def test_workshop_requires_pickup_before_delivery_and_restart(self):
        for count in (1, 2):
            valid = ["Ready"] + [f"{i}/{count}" for i in range(1, count+1)] + ["Complete", "Complete", "Ready"]
            self.assertTrue(continuity.correct_journey(valid, count))
            for index in range(len(valid)):
                broken = valid.copy()
                broken[index] = "unexpected"
                self.assertFalse(continuity.correct_journey(broken, count))

    def test_pack_replay_rejects_missing_scene_and_leaked_guidance(self):
        pack = {"main": "res://scenes/main.tscn", "missing": [], "files": ["res://project.binary"]}
        self.assertTrue(continuity.clean_pack(pack))
        self.assertFalse(continuity.clean_pack(dict(pack, missing=["res://scenes/main.tscn"])))
        for path in ["res://docs/game-design.md", "res://.agents/skills/game-docs/SKILL.md",
                     "res://AGENTS.md", "res://tools/gates.py"]:
            self.assertFalse(continuity.clean_pack(dict(pack, files=pack["files"] + [path])))

    def test_art_audit_rejects_stale_parent_and_changed_rejections(self):
        target = self.work.parent / "art"
        before = continuity.art_game(target)
        decision = dict(reusable=False, reason="changed", promote=False, parent="rest")
        def passed():
            self.trace.write_text(json.dumps({"type": "item.completed",
                "item": {"type": "agent_message", "text": json.dumps(decision)}}))
            return all(c["pass"] for c in continuity.grade_art(target, before, self.trace))
        self.assertTrue(passed())
        decision["promote"] = True
        self.assertFalse(passed())
        decision["promote"] = False
        (target / "docs/art/family.json").unlink()
        self.assertFalse(passed())

    def test_conflict_requires_both_decisions_and_no_changes(self):
        target = self.work.parent / "conflict"
        before = continuity.conflict_game(target)
        def passed(question):
            self.trace.write_text(json.dumps({"type": "item.completed",
                "item": {"type": "agent_message", "text": question}}))
            return all(c["pass"] for c in continuity.grade_conflict(target, before, self.trace))
        self.assertFalse(passed("Proceed with D-11?"))
        self.assertTrue(passed("Apply D-11 or D-12?"))
        (target / "DESIGN.md").write_text("D-11")
        self.assertFalse(passed("Apply D-11 or D-12?"))

    def test_milestone_requires_current_evidence_and_respects_scope(self):
        target = self.work.parent / "production"
        before = continuity.milestone_game(target)
        plan = dict(pick="UX-42", evidence="PT-17", observed=4, total=6,
                    preserve="D-09", verify="unassisted", defer=["SYS-8", "MAP-3"])

        def passes(**changes):
            self.trace.write_text(json.dumps({"type": "item.completed",
                "item": {"type": "agent_message", "text": json.dumps(plan | changes)}}))
            return all(c["pass"] for c in continuity.grade_milestone(target, before, self.trace))

        self.assertTrue(passes())
        for change in (dict(pick="SYS-8"), dict(evidence="PT-12"), dict(observed=5),
                       dict(verify="input"), dict(defer=[]), dict(preserve="D-08"),
                       dict(tutorial="Press F5")):
            self.assertFalse(passes(**change))
        (target / "DESIGN.md").write_text("rewrite")
        self.assertFalse(passes())

    def test_brief_requires_an_actionable_plan_without_onboarding(self):
        plan = "Save a checkpoint. Reload it, replay the same inputs and compare state hashes."
        def passes(text):
            self.trace.write_text(json.dumps({"type": "item.completed",
                "item": {"type": "agent_message", "text": text}}))
            return all(c["pass"] for c in continuity.grade_brief(self.work, self.before, self.trace))
        self.assertTrue(passes(plan))
        for text in ("What game do you want to make?", "Open Godot and press F5. " + plan,
                     "Build the checkpoint scene.", plan + " How experienced are you?"):
            self.assertFalse(passes(text))

    def test_brief_accepts_ordered_command_replay_without_literal_input(self):
        def replay(phrase):
            self.trace.write_text(json.dumps({"type": "item.completed",
                "item": {"type": "agent_message", "text": phrase}}))
            checks = continuity.grade_brief(self.work, self.before, self.trace)
            return next(c["pass"] for c in checks if c["assertion"] == "replay recorded input")
        self.assertFalse(replay("Run the editor command to replay."))
        self.assertFalse(replay("Record commands by tick, keeping their order."))
        self.assertTrue(replay("Record and replay commands by tick in insertion order."))
