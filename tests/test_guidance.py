import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evals"))
import guidance


class GuidanceTests(unittest.TestCase):
    def test_only_local_guidance_changes(self):
        for case in guidance.PAIRS:
            with tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                c, a = guidance.prepare(case, root / "c", "control")
                t, b = guidance.prepare(case, root / "t", "candidate")
                self.assertEqual(a, b)
                self.assertFalse(any(k.startswith(".agents/") for k in c))
                self.assertIn(".agents/skills/game-docs/SKILL.md", t)
                for k in set(c) | set(t):
                    if k != "AGENTS.md" and not k.startswith(".agents/"):
                        self.assertEqual(c[k], t[k])

    def test_control_contamination_and_missing_usage(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "trace"
            path.write_text('{"type":"turn.completed"}\n')
            self.assertFalse(guidance.external_skill_read(path))
            self.assertIsNone(guidance.usage(path))
            path.write_text(json.dumps({"item": {"type": "command_execution",
                "command": "cat ../other/SKILL.md"}}) + '\n' +
                '{"type":"turn.completed","usage":{"input_tokens":8,"cached_input_tokens":3}}\n')
            self.assertTrue(guidance.external_skill_read(path))
            self.assertEqual(guidance.usage(path)["input_tokens"], 8)
