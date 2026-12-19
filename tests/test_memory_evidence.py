import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evals"))
from run import observed_document


class ReadEvidence(unittest.TestCase):
    def test_scoped_literal_reads(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            events = work / "events.jsonl"
            parent = ".agents/skills/game-planner"
            skill = parent + "/SKILL.md"
            reference = parent + "/references/presentation.md"
            (work/reference).parent.mkdir(parents=True)
            (work/reference).write_text("complete")
            brace = "cat " + parent + "/{SKILL.md,references/presentation.md}"
            find = "find " + parent + r" -name presentation.md -exec cat {} \;"
            loop = ('for f in presentation economy; do file=' + parent +
                    '/references/$f.md; if test -f "$file"; then cat "$file"; fi; done')

            def read(command, target, content="complete"):
                events.write_text(json.dumps({"type":"item.completed","item":{
                    "type":"command_execution","command":command,"aggregated_output":content}}))
                return bool(observed_document(events,target,"complete",work)[1])

            for command in (brace,find,loop):
                with self.subTest(command=command):
                    self.assertTrue(read(command,reference))
                    self.assertFalse(read(command,reference,"incomplete text"[:4]))
                    self.assertFalse(read(command.replace(parent,"other/"+parent),reference))
                    self.assertFalse(read(command.replace("presentation","other"),reference))
            self.assertTrue(read("cat ../AGENTS.md ../BRIEF.md " + brace[4:], reference))
            self.assertFalse(read("cat ../AGENTS.md ../" + brace[4:], reference))
            self.assertFalse(read("cat $file " + brace[4:], reference))
            self.assertTrue(read(brace,skill))
            self.assertFalse(read(brace+".old",skill))
            self.assertFalse(read(loop.replace("presentation","$name"),reference))
            (work/parent/"presentation.md").write_text("complete")
            self.assertFalse(read(find,reference))

    def test_grouped_game_prefix_requires_literal_path_and_complete_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            events = work/"events.jsonl"
            def read(path, content="whole skill"):
                events.write_text(json.dumps({"type":"item.completed","item":{
                    "type":"command_execution","command":f"/bin/zsh -lc 'cat {path} DESIGN.md; ls'",
                    "aggregated_output":content}}))
                return bool(observed_document(events,".agents/skills/game-save/SKILL.md","whole skill",work)[1])

            path = ".agents/skills/game-{save,docs}/SKILL.md"
            self.assertTrue(read(path))
            self.assertFalse(read(path,"whole"))
            self.assertFalse(read("sibling/"+path))
            self.assertFalse(read(path+".old"))
            self.assertFalse(read(path.replace("save","$name")))
            self.assertFalse(read(path.replace("save","release")))

    def test_grouped_skill_and_reference_require_complete_literal_members(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            events = work/"events.jsonl"
            def read(group, target, content="whole"):
                events.write_text(json.dumps({"type":"item.completed","item":{
                    "type":"command_execution","command":f"/bin/zsh -lc 'cat {group}; ls'",
                    "aggregated_output":content}}))
                return bool(observed_document(events,target,"whole",work)[1])

            path = ".agents/skills/{game-dev/SKILL.md,game-planner/SKILL.md,game-planner/references/slice.md}"
            for target in (".agents/skills/game-dev/SKILL.md", ".agents/skills/game-planner/references/slice.md"):
                self.assertTrue(read(path, target))
                self.assertFalse(read(path, target, "part"))
                self.assertFalse(read("other/"+path, target))
                self.assertFalse(read(path+".old", target))
                self.assertFalse(read(path.replace("game-dev","$name"), target))
            self.assertFalse(read(path, ".agents/skills/game-docs/SKILL.md"))
