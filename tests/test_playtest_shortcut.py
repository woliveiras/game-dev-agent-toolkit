import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"evals"))
from playtest_shortcut import visible_messages


class InterviewEvidence(unittest.TestCase):
    def test_interim_reply_counts_but_tool_output_does_not(self):
        with tempfile.TemporaryDirectory() as tmp:
            events = Path(tmp)/"events.jsonl"
            items = [
                {"type":"command_execution", "aggregated_output":"hidden marker"},
                {"type":"agent_message", "text":"First reply with marker"},
                {"type":"agent_message", "text":"What caught your attention?"},
            ]
            events.write_text("".join(json.dumps({"type":"item.completed", "item":item})+"\n"
                                      for item in items))
            self.assertEqual(visible_messages(events), "First reply with marker\nWhat caught your attention?")
