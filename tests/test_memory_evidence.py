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
            self.assertTrue(read(brace,skill))
            self.assertFalse(read(brace+".old",skill))
            self.assertFalse(read(loop.replace("presentation","$name"),reference))
            (work/parent/"presentation.md").write_text("complete")
            self.assertFalse(read(find,reference))
