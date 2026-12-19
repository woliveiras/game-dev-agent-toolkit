"""Verify matching inputs, evaluation controls and actual setup ownership boundaries."""
from pathlib import Path
import json
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"evals"))
from architecture_trial import grade, ARMS, CASES, TOPICS, ROOT, configure, prepare, schedule
from cases import snapshot
from dispatch_lab import fixture, replay
from native_eval import require_sandbox


class Experiments(unittest.TestCase):
    def test_pairs_and_order(self):
        jobs = schedule()
        self.assertEqual(len(jobs),54)
        for case in CASES:
            hashes = set()
            for arm in ARMS:
                self.assertEqual(sorted(i for c,a,r,i in jobs if (c,a)==(case,arm)),[1,2,3])
                with tempfile.TemporaryDirectory() as tmp:
                    game = Path(tmp)/"shift"
                    hashes.add(prepare(game,case,arm))
                    for topic in TOPICS:
                        source = ROOT/f"skills/game-planner/references/{topic}.md"
                        paths = [p for p in (game/".agents/skills").rglob("*.md")
                                 if p.read_bytes().endswith(source.read_bytes())]
                        self.assertEqual(len(paths),1)
            self.assertEqual(len(hashes),1)

    def test_shortcuts_do_not_pass(self):
        try:
            require_sandbox("codex")
        except RuntimeError as err:
            self.skipTest(str(err))
        with tempfile.TemporaryDirectory() as tmp:
            game = Path(tmp)
            fixture(game,"performance",False)
            script = game/"shift.gd"
            good = script.read_text()
            script.write_text(good.replace("return best","return -1"))
            checks,_ = replay(game,game)
            self.assertTrue(checks["budget"])
            self.assertFalse(checks["objective"])
            script.write_text(good.replace("    $Balance", "    coins += 2\n    $Balance"))
            checks,_ = replay(game,game)
            self.assertFalse(checks["display"])
            self.assertFalse(checks["profile"])

    def test_incident_rejects_replaced_profile_and_unverified_approval(self):
        try:
            require_sandbox("codex")
        except RuntimeError as err:
            self.skipTest(str(err))
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            game = out/"shift"
            prepare(game,"incident","installed")
            before = snapshot(game)
            events = out/"events.jsonl"
            response = json.dumps(dict(restored_goals=7,recovery="backup.json"))
            events.write_text(json.dumps({"type":"item.completed","item":{
                "type":"agent_message","text":response}}))
            original = (game/"shift.gd").read_text()
            (game/"shift.gd").write_text(original.replace("    goals = 0","    goals = int(profile.goals)"))
            (game/"status.txt").write_text("FIXED | RETEST\n")
            self.assertTrue(all(grade("incident",game,before,original,out,events)[0].values()))
            (game/"profile.json").write_text('{"schema": 0}')
            (game/"status.txt").write_text("FIXED | PASS\n")
            result,_ = grade("incident",game,before,original,out,events)
            self.assertFalse(result["scope"])
            self.assertFalse(result["record"])

    def test_installation_boundaries(self):
        # Build distribution candidates outside the checkout. The real CLI owns all writes.
        for arm in ARMS:
            with self.subTest(arm=arm), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                src, game = root/"candidate", root/"game"
                for name in ("skills","starter","template","bin","toolkit"):
                    shutil.copytree(ROOT/name,src/name,ignore=shutil.ignore_patterns("__pycache__"))
                (src/"docs").mkdir()
                shutil.copyfile(ROOT/"docs/validation.md",src/"docs/validation.md")
                # Exercise a forward migration even when the checkout has just been released.
                major, minor = (ROOT / "VERSION").read_text().strip().split(".")[:2]
                (src/"VERSION").write_text(f"{major}.{int(minor) + 1}.0-alpha.1\n")
                # Apply the same links and relocations as the task variants.
                stage = root/"stage"
                shutil.copytree(ROOT/"skills",stage/".agents/skills")
                shutil.copyfile(ROOT/"template/AGENTS.md",stage/"AGENTS.md")
                configure(stage,arm,TOPICS)
                shutil.copyfile(stage/"AGENTS.md",src/"template/AGENTS.md")
                shutil.rmtree(src/"skills")
                shutil.copytree(stage/".agents/skills",src/"skills")
                if arm=="specialist":
                    setup = src/"toolkit/setup.py"
                    names = tuple("game-"+t for t in TOPICS)
                    setup.write_text(setup.read_text()+f"\nSKILLS = SKILLS + {names!r}\n")

                def cli(source, verb, target, *flags, ok=True):
                    result = subprocess.run([source/"bin/setup-game",verb,"--path",target,*flags],
                                            capture_output=True,text=True)
                    self.assertEqual(result.returncode,0 if ok else 1,result.stderr)
                    return result

                fresh = root/"fresh"
                cli(src,"init",fresh)
                cli(ROOT,"init",game)
                old = game/".agents/skills/game-planner/references/save.md"
                edited = old.read_text()+"\nLocal policy.\n"
                old.write_text(edited)
                before = snapshot(game)
                cli(src,"update",game,"--dry-run")
                self.assertEqual(snapshot(game),before)
                cli(src,"update",game)
                self.assertEqual(old.read_text(),edited)
                updated = snapshot(game)
                cli(src,"update",game)
                self.assertEqual(snapshot(game),updated)
                for target in (fresh,game):
                    self.assertEqual(len(list((target/".agents/skills").glob("*/SKILL.md"))),
                                     8 if arm=="specialist" else 5)
                for topic in TOPICS:
                    legacy = f".agents/skills/game-planner/references/{topic}.md"
                    self.assertTrue((game/legacy).exists())
                    self.assertEqual((fresh/legacy).exists(),arm!="specialist")
                if arm=="specialist":
                    collision = root/"existing"
                    cli(ROOT,"init",collision)
                    local = collision/".agents/skills/game-save/SKILL.md"
                    local.parent.mkdir()
                    local.write_text("Personal skill\n")
                    before = snapshot(collision)
                    failure = cli(src,"update",collision,ok=False)
                    self.assertIn("game-save",failure.stderr)
                    self.assertEqual(snapshot(collision),before)
