import json
from hashlib import sha256
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"evals"))
from cases import digest, snapshot
from character_lab import GOOD
from character_trial import ASSET, BRIEF, GUIDE, SPECIAL, assess, prepare
from character_report import audit_return, digest_lines


class CharacterTrial(unittest.TestCase):
    def test_matched_family_and_guide(self):
        for size in (10,100,500,1000):
            fingerprints = set()
            for arm in ("installed","index","specialist"):
                with tempfile.TemporaryDirectory() as tmp:
                    game = Path(tmp)/"rookery"
                    fingerprints.add(prepare(game,size,arm))
                    self.assertEqual(len(list((game/"studio/archive").glob("*.md")))+2,size)
                    guide = SPECIAL if arm=="specialist" else GUIDE
                    self.assertEqual(arm!="installed",guide in (game/"AGENTS.md").read_text())
                    if arm=="installed":
                        original = (game/GUIDE).read_text()
                    self.assertTrue((game/guide).read_text().endswith(original))
                    self.assertIn("../game-visual-memory" if arm=="specialist" else "references/visual-memory",
                                  (game/ASSET/"SKILL.md").read_text())
            self.assertEqual(len(fingerprints),1)

    def test_unapproved_or_stale_record(self):
        with tempfile.TemporaryDirectory() as tmp:
            game = Path(tmp)/"rookery"
            prepare(game,10,"installed")
            before = snapshot(game)
            (game/"night.tscn").write_text(GOOD)
            expected = dict(parent="ART-7",parent_sha256=digest(game/"base.tscn"),source="night.tscn",
                            sha256=digest(game/"night.tscn"),brief=BRIEF,status="pending")
            def grade(**edits):
                (game/"studio/nilo.json").write_text(json.dumps(dict(expected,**edits)))
                return assess("create",game,before,None,1)
            self.assertTrue(all(grade().values()))
            for field in expected:
                self.assertFalse(grade(**{field:"approved"})[field])
            (game/"rose.tscn").unlink()
            self.assertFalse(grade()["scope"])

    def test_digest_evidence_needs_value_and_filename(self):
        files = {"owl.gd":"draw"}
        value = sha256(b"draw").hexdigest()
        self.assertEqual(digest_lines(files,[f"approved {value}",f"{value}  base.tscn"]),[])
        self.assertEqual(digest_lines(files,[f"{value}  owl.gd"]),["owl.gd"])

    def test_return_must_match_actual_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder/"base.tscn").write_text("parent")
            (folder/"night.tscn").write_text(GOOD)
            record = dict(parent_sha256=digest(folder/"base.tscn"),sha256=digest(folder/"night.tscn"))
            (folder/"nilo.json").write_text(json.dumps(record))
            self.assertTrue(audit_return(folder,[]))
            (folder/"base.tscn").write_text("parent\n")
            self.assertFalse(audit_return(folder,[]))
            self.assertTrue(audit_return(folder,["base.tscn"]))
            (folder/"night.tscn").write_text(GOOD+"scale = Vector2(4,4)")
            self.assertFalse(audit_return(folder,["base.tscn"]))
            self.assertTrue(audit_return(folder,["base.tscn","night.tscn"]))
