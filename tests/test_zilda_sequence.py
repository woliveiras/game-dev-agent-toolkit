from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"evals"))
from zilda_game import setup, observe
from zilda_sequence import assess, inject
from cases import snapshot
from native_eval import require_sandbox


class Probe(unittest.TestCase):
    def test_positive_then_injected_faults(self):
        require_sandbox("codex")
        for kind in ("scene","simulation"):
            with self.subTest(kind=kind), tempfile.TemporaryDirectory() as tmp:
                game = Path(tmp).resolve()/"game"
                game.mkdir()
                setup(game,kind)
                out = game.parent/"observations"
                out.mkdir()
                original = snapshot(game)
                self.assertEqual(observe(game,out)[:4],[6,[17,2],21,4])
                owner = game/("simulation.gd" if kind=="simulation" else "main.gd")
                text = owner.read_text().replace("tickets -= 1","pass").replace("func deliver(id):",
                    "var seen = {}\nfunc deliver(id):\n    if seen.has(id): return\n    seen[id] = true")
                owner.write_text(text)
                main = game/"main.gd"
                main.write_text(main.read_text().replace('"Dock"','"Night Wharf"'))
                scene = game/"main.tscn"
                scene.write_text(scene.read_text().replace("[node name=", '[ext_resource type="PackedScene" path="res://mint.tscn" id="2"]\n[node name=')
                    .replace("deliveries = 3","deliveries = 4")+'[node name="Courier" parent="." instance=ExtResource("2")]\nscale = Vector2(2, 2)\n')
                with (game/"studio/rules.md").open("a") as f:
                    f.write("Free retries. Award once per ID. Courier pending. Night Wharf four deliveries.\n")
                def grade():
                    return assess(game,out,5,kind,original,original)
                good = grade()
                self.assertTrue(all(good.values()), (good, (out/"probe.log").read_text()[:900]))
                owner.write_text(owner.read_text().replace("if seen.has(id): return","if false: return"))
                self.assertFalse(grade()["award"])
                inject(game,5,kind)
                self.assertFalse(grade()["retry"])
                scene.write_text(scene.read_text().replace("mint.tscn","rose.tscn"))
                self.assertFalse(grade()["family"])
                (game/"studio/checks.md").write_text("PASS covers Night Wharf.\n")
                self.assertFalse(grade()["old_evidence"])
                inject(game,6,kind)
                self.assertFalse(grade()["mission"])


class Aggregation(unittest.TestCase):
    def test_one_missing_check_or_block_cannot_count_as_a_complete_run(self):
        from zilda_summary import summarize
        from zilda_sequence import TASKS
        rows = [dict(stage=n,status="PASS",final={"native":False}) for n in TASKS]
        def totals():
            return summarize({"scene-1-solo":rows})["solo"]["totals"]
        self.assertEqual(totals()["native_and_protected"],0)
        self.assertEqual(totals()["full_pass"],1)
        rows[-1]["status"]="BLOCKED"
        self.assertEqual(totals()["full_pass"],0)
        rows.pop()
        self.assertEqual(totals()["full_pass"],0)
