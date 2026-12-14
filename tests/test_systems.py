"""Public Godot fixture commands, real files and independent acceptance examples."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

EVALS = Path(__file__).resolve().parents[1] / "evals"
sys.path.insert(0, str(EVALS))
from cases import godot_binary


class Systems(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "game"
        shutil.copytree(EVALS / "fixtures/systems", self.root)

    def run_game(self, *args):
        p = subprocess.run([godot_binary(), "--headless", "--path", self.root,
                            "-s", "study.gd", "--", *map(str, args)],
                           capture_output=True, text=True, timeout=15)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertNotIn("ERROR", p.stderr)
        return json.loads(p.stdout.strip().splitlines()[-1])

    def legacy(self, coins=7):
        path = self.root / "slot.0"
        path.write_text(json.dumps(dict(version=1, coins=coins, victories=3)))
        return path

    def test_migration(self):
        for coins in [7, 0, 91]:
            with self.subTest(coins=coins):
                for f in self.root.glob("slot.*"):
                    f.unlink()
                old = self.legacy(coins)
                original = old.read_bytes()
                self.assertEqual(self.run_game("load")["coins"], coins)
                migrated = self.run_game("publish", 0)
                self.assertEqual(migrated["version"], 2)
                self.assertEqual(self.run_game("load"), migrated)
                self.assertEqual(self.run_game("publish", 1), migrated)
                self.assertEqual(self.run_game("claim", 1)["coins"], coins + 3)
                after = self.run_game("claim", 2)
                self.assertEqual((after["coins"], after["generation"], after["victories"]), (coins+3, 2, 3))
                self.assertEqual(self.run_game("stage1", 2), after)
                self.assertEqual(self.run_game("claim", 1)["error"], "stale")
                self.assertEqual(old.read_bytes(), original)

    def test_exhausted_generation(self):
        self.legacy()
        (self.root/"slot.2147483646").write_text("{")
        self.assertEqual(self.run_game("claim",0), {"error":"exhausted"})
        self.assertFalse((self.root/"slot.2147483647").exists())
        self.assertEqual(self.run_game("load")["coins"],7)

    def test_recovery(self):
        self.assertIn("error", self.run_game("load"))
        old = self.legacy()
        for failure in ["write", "interrupt", "promotion"]:
            self.assertEqual(self.run_game("claim", 0, failure)["error"], failure)
            self.assertEqual(self.run_game("load")["coins"], 7)
        self.assertEqual(self.run_game("claim", 0, "after")["error"], "after")
        self.assertEqual(self.run_game("load")["coins"], 10)
        newer = self.root / "slot.1"
        for data in ['{', '{"version":2,"coins":-2}', '{"version":2,"coins":10,"claimed":false,"victories":3}']:
            newer.write_text(data)
            self.assertEqual(self.run_game("load")["coins"], 7)
            self.assertEqual(newer.read_text(), data)
        newer.write_text('{"version":99}')
        for action in ["load", "publish", "claim"]:
            self.assertEqual(self.run_game(action, 0)["error"], "future")
        self.assertEqual(newer.read_text(), '{"version":99}')
        newer.unlink()
        old.write_text('{"version":1,"coins":true,"victories":0}')
        self.assertEqual(self.run_game("load")["error"], "no valid generation")

    def test_economy(self):
        normal = self.run_game("economy", "base")
        self.assertEqual(normal["witness"], ["earn"] * 3 + ["buy"])
        self.assertEqual(normal["dominant"], [])
        self.assertEqual(normal["issues"], [])
        self.assertEqual(self.run_game("economy", "loop")["issues"], ["repeatable refund"])
        self.assertEqual(self.run_game("economy", "price")["issues"], ["unreachable"])
        self.assertEqual(self.run_game("economy", "better")["dominant"], ["B"])
        self.assertEqual(self.run_game("play", "earn,earn,buy")["coins"], 4)
        self.assertTrue(self.run_game("play", "earn,earn,earn,buy")["owned"])

    def test_courier(self):
        normal = self.run_game("courier", "base")
        self.assertEqual(normal, self.run_game("courier", "hidden"))
        self.assertEqual([e["reason"] for e in normal], ["reserve", "missing", "reserve", "pickup",
                         "blocked", "blocked", "wait", "wait", "deliver"])
        self.assertIsNone(normal[1]["target"])
        self.assertEqual([e["remaining"] for e in normal[4:8]], [1, 0, 0, 0])
        self.assertTrue(all(e["cargo"] == 1 for e in normal[3:8]))
        self.assertEqual(normal[-1]["delivered"], 1)
        self.assertEqual(normal, self.run_game("courier", "resume"))
        self.assertNotEqual(normal[0], self.run_game("courier", "leak")[0])
        self.assertEqual(self.run_game("courier", "clear")[-1]["delivered"], 1)

    def test_graph(self):
        for seed in [2, 7, 42]:
            a = self.run_game("graph", seed, "base")
            self.assertEqual(a["witness"], ["start", "key", "door", "exit"])
            for mode in ["base", "cosmetic", "order"]:
                self.assertEqual(a, self.run_game("graph", seed, mode))
        self.assertNotEqual(a["digest"], self.run_game("graph", 7, "base")["digest"])
        for mode in ["locked", "disconnected"]:
            error = self.run_game("graph", 7, mode)
            self.assertNotIn("layout", error)
            self.assertEqual(len(error["failures"]), 3)
            self.assertEqual(error["seed"], 7)
        self.assertEqual(self.run_game("graph", 42, "base", "old")["error"], "incompatible")

    def test_market(self):
        rows = self.run_game("market", "continuous")
        self.assertEqual(rows, self.run_game("market", "resume"))
        self.assertEqual(len(rows), 8)
        for row in rows:
            self.assertEqual(row["spent"] + row["coins"], 6)
            self.assertEqual(row["offers"], next(r["offers"] for r in rows if r["seed"] == row["seed"]))
            if row["policy"] == "save":
                self.assertEqual((row["points"], row["first_unlock"]), (8, 3))
            else:
                self.assertEqual(row["points"], sum(row["offers"]))
                self.assertIsNone(row["first_unlock"])
            self.assertEqual(row["split"], "tuning" if row["seed"] < 100 else "holdout")

    def test_market_records(self):
        def play(previous, route):
            result = subprocess.run([godot_binary(), "--headless", "--path", self.root, "-s",
                str(Path(__file__).with_name("probe_best.gd").resolve()), "--quit-after", "500",
                "--", str(previous), route, "--local-best"], capture_output=True, text=True, timeout=12)
            self.assertNotIn("ERROR", result.stderr)
            self.assertIn("BEST ", result.stdout)
            return int(result.stdout.split("BEST ")[-1].split()[0])
        self.assertEqual(play(-1, "zero"), 0)
        high = play(0, "other")
        self.assertGreater(high, 0)
        broken = self.root / "variable-15.score"
        broken.write_text("invalid")
        (self.root / "classic-15.score").write_text("15")
        self.assertEqual(play(high, "other"), high)
        self.assertEqual(broken.read_text(), "invalid")
        self.assertEqual(play(high, "zero"), high)
        self.assertEqual(play(high, "low"), high)

    def test_market_session(self):
        for flags in [[], ["--classic"]]:
            self.check_market(flags)

    def check_market(self, flags):
        p = subprocess.run([godot_binary(), "--headless", "--path", self.root, "-s",
                            str(Path(__file__).with_name("probe_market.gd").resolve()), "--", "--record", *flags],
                           capture_output=True, text=True, timeout=12)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertNotIn("ERROR", p.stderr)
        self.assertIn("MARKET_OK", p.stdout)
        rows = list(map(json.loads, (self.root / "actions.jsonl").read_text().splitlines()))
        self.assertEqual(len(rows), 9)
        self.assertEqual(rows[5]["expired"], 0 if flags else 2)
        self.assertEqual(rows[6]["seed"], 101)

    def test_bad_index_and_broken_generation(self):
        self.legacy()
        (self.root / "slot.index").write_text("999")
        broken = self.root / "slot.1"
        broken.write_text("{")
        recovered = self.run_game("load")
        self.assertEqual((recovered["generation"], recovered["recovered"]), (0, True))
        self.assertEqual(self.run_game("claim", 0)["generation"], 2)
        self.assertEqual(broken.read_text(), "{")
        self.assertFalse(self.run_game("load")["recovered"])

    def test_reject_redirected_slot(self):
        self.legacy()
        outside = self.root.parent / "private"
        outside.write_text("unchanged")
        (self.root / "slot.pending").symlink_to(outside)
        self.assertEqual(self.run_game("claim", 0)["error"], "write")
        self.assertEqual(outside.read_text(), "unchanged")
        (self.root / "slot.1").symlink_to(outside)
        self.assertEqual(self.run_game("load")["error"], "unsafe path")

    def test_broken_save_implementations_change_the_oracle(self):
        self.legacy()
        source = self.root / "save.gd"
        original = source.read_text()
        self.assertEqual(self.run_game("claim", 0)["coins"], 10)
        source.write_text(original.replace("and not next.claimed", ""))
        self.assertNotEqual(self.run_game("claim", 1)["coins"], 10)
        (self.root / "slot.3").write_text('{"version":99}')
        source.write_text(original.replace('return {"error": "future"}', 'return {}'))
        self.assertNotEqual(self.run_game("load").get("error"), "future")

    def test_variable_market(self):
        rows = self.run_game("market", "variable")
        self.assertEqual(len(rows), 12)
        self.assertEqual(rows, self.run_game("market", "variable-resume"))
        fixed = self.run_game("market", "continuous")
        for r in rows:
            self.assertEqual(r["offers"], next(f["offers"] for f in fixed if r["seed"] == f["seed"]))
            self.assertEqual(len(set(r["packages"])), 3)
            self.assertEqual(r["spent"] + r["expired"], 6)
            self.assertEqual(r["coins"], 0)
            a, b, c = r["offers"]
            _, y, z = r["packages"]
            expected = {"daily": a+b+c, "early": y+c, "late": a+z}
            self.assertEqual(r["points"], expected[r["policy"]])

    def test_perceived_routes(self):
        blocked = self.run_game("knowledge", "closed")
        hidden = self.run_game("knowledge", "unseen")
        self.assertEqual(blocked, hidden)
        self.assertEqual([e["action"] for e in blocked], [
            "reserve", "pickup", "blocked", "explore", "blocked", "wait", "wait", "wait"])
        self.assertEqual(blocked[-1]["routes"], {"bridge": False, "lane": False})
        self.assertEqual(blocked[-1]["remaining"], 0)
        for source in ["letter", "sight", "check"]:
            observed = self.run_game("knowledge", source)
            self.assertEqual(observed[:-1], blocked[:-1])
            self.assertEqual(observed[-1]["action"], "deliver")
            self.assertEqual(observed[-1]["source"], source)
            self.assertEqual(observed[-1]["delivered"], 1)
        rumor = self.run_game("knowledge", "rumor")
        false_tip = self.run_game("knowledge", "false-rumor")
        self.assertEqual(rumor[:7], hidden[:7])
        self.assertEqual(rumor[:8], false_tip[:8])
        self.assertEqual(rumor[7]["routes"], hidden[7]["routes"])
        self.assertEqual([e["action"] for e in rumor[7:9]], ["inspect", "deliver"])
        self.assertEqual(rumor[8]["source"], "check")
        self.assertEqual(false_tip[8]["action"], "wait")
        self.assertTrue(all(e["cargo"] == 1 for e in false_tip[7:]))

    def test_scheduled_inspection(self):
        periodic = self.run_game("knowledge", "periodic")
        closed = self.run_game("knowledge", "periodic-closed")
        self.assertEqual(periodic[:9], closed[:9])
        self.assertEqual([e["action"] for e in periodic[8:10]], ["inspect", "deliver"])
        self.assertEqual([e["tick"] for e in closed if e["action"] == "inspect"], [8, 13])
        self.run_game("knowledge", "checkpoint")
        self.assertEqual(self.run_game("knowledge", "restore-periodic"), periodic[5:])

    def test_character_checkpoint(self):
        expected = self.run_game("knowledge", "letter")
        self.assertEqual(self.run_game("knowledge", "checkpoint"), expected[:5])
        self.assertEqual(self.run_game("knowledge", "restore"), expected[5:])
        self.assertEqual(self.run_game("knowledge", "restore-hidden"), self.run_game("knowledge", "closed")[5:])
        self.assertEqual(self.run_game("knowledge", "restore")[0]["greeting"], "returning")
        self.assertEqual(expected[0]["greeting"], "welcome")
        self.assertEqual(expected[-1]["reactions"], {"friend": "grateful", "rival": "resentful", "stranger": "neutral"})
        self.assertEqual(expected[5]["reactions"]["friend"], "neutral")
        (self.root / "character.json").write_text("{}")
        self.assertIn("error", self.run_game("knowledge", "restore"))

    def test_market_small_window_input(self):
        p = subprocess.run([godot_binary(), "--headless", "--path", self.root, "-s",
                            str(Path(__file__).with_name("probe_market_input.gd").resolve()),
                            "--quit-after", "100"], capture_output=True, text=True, timeout=12)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertNotIn("ERROR", p.stderr)
        self.assertIn("INPUT_OK", p.stdout)

    def test_favor_influence(self):
        visits = self.run_game("favor", "continuous")
        self.assertEqual([v["day"] for v in visits], [2, 3, 4, 5])
        self.assertEqual([v["price"] for v in visits], [8, 9, 9, 10])
        self.assertEqual([v["greeting"] for v in visits], ["welcome"] + ["returning"]*3)
        self.assertEqual([v["reward"] for v in visits], [1, 0, 0, 0])
        self.assertTrue(all(v["remembers_rescue"] for v in visits))
        self.assertEqual(self.run_game("favor", "no-new-favor")[2]["price"], 10)

    def test_favor_restart(self):
        import os
        visits = self.run_game("favor", "continuous")
        self.assertIn("error", self.run_game("favor", "resume"))
        self.assertEqual(self.run_game("favor", "save"), visits[:1])
        save = self.root / "merchant.json"
        os.utime(save, (1, 1))
        self.assertEqual(self.run_game("favor", "resume"), visits[1:])
        self.assertIn("error", self.run_game("favor", "save"))
        save.write_text("{}")
        self.assertIn("error", self.run_game("favor", "resume"))
