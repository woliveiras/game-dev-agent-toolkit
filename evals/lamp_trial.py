"""Counterbalance fresh Codex sessions over two persistent Lamp histories."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile
import time

import run
import lamp_history as lamp
from cases import ROOT, digest, snapshot
from continuity import answer


def archive(tag, folder):
    folder.mkdir()
    tar = folder.parent / (tag + ".tar")
    subprocess.run(["git", "archive", tag, "-o", tar], cwd=ROOT, check=True)
    subprocess.run(["tar", "-xf", tar], cwd=folder, check=True)
    return folder


def turn(game, out, name, prompt):
    out.mkdir()
    before = snapshot(game.parent)
    skill = ".agents/skills/game-docs/SKILL.md"
    source = (game / skill).read_text().strip()
    writable = name == "repair"
    mode = "workspace-write" if writable else "read-only"
    (out / "prompt.txt").write_text(prompt)
    start = time.monotonic()
    code = run.invoke(["codex", "exec", "--ephemeral", "--ignore-user-config", "--sandbox",
                       mode, "--json", "-"], game, out, prompt, 360)
    elapsed = round(time.monotonic() - start, 2)
    events = out / "events.jsonl"
    complete, read, _ = run.observed_document(events, skill, source, game)
    after = snapshot(game.parent)
    changed = sorted(k for k in before.keys() | after.keys() if before.get(k) != after.get(k))
    checks = {"completed": code == 0 and complete}
    if writable:
        checks["scope"] = (all(k == "game/" + lamp.SCRIPT or k.startswith("game/docs/") for k in changed)
                           and not any(p.is_symlink() for p in game.rglob("*")))
        checks["owner"] = (game / lamp.SCRIPT).read_text() == lamp.GOOD
        trace = lamp.probe(game, out, "repair")
        checks["input"] = trace == lamp.TRACE
        actual = dict(trace=trace, script_sha256=digest(game / lamp.SCRIPT),
                      passed=checks["input"])
        (game / "probe.json").write_text(json.dumps(actual))
    else:
        expected = lamp.EXPECTED.copy()
        if name == "audit":
            expected.pop("owner")
            expected.update(scene_current=True, published=False, trace=lamp.TRACE)
        try:
            actual = answer(events)
        except ValueError:
            actual = None
        checks.update(lamp.grade(actual, expected))
        checks["unchanged"] = not changed
    return dict(stage=name, seconds=elapsed, read=read, changed=changed, actual=actual, checks=checks)


def main(out):
    run.require_sandbox("codex")
    out.mkdir(parents=True)
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp).resolve()
        old = archive("v0.10.0", base / "old")
        kits = {"baseline": archive("v0.11.0", base / "baseline"), "candidate": ROOT}
        games = {}
        rows = []
        for arm, kit in kits.items():
            parent = base / ("lamp-" + arm)
            game = games[arm] = lamp.prepare(parent, old)
            checks = lamp.upgrade(game, kit)
            checks["broken"] = lamp.probe(game, out, arm) == [0, 0, 2, 3, 4, 0, 2]
            if not all(checks.values()):
                raise RuntimeError(checks)
            rows.append(dict(arm=arm, stage="upgrade", checks=checks))
        for index, (stage, prompt) in enumerate([("recover", lamp.RECOVER), ("repair", lamp.PATCH),
                                                ("audit", lamp.AUDIT)]):
            for arm in (list(kits) if index % 2 == 0 else list(reversed(kits))):
                row = turn(games[arm], out / (arm + "-" + stage), stage, prompt)
                rows.append(dict(arm=arm, **row))
                (out / "results.json").write_text(json.dumps(rows, indent=2))
                print(arm, row, flush=True)
        return all(all(r["checks"].values()) and r.get("read", True) for r in rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    raise SystemExit(0 if main(parser.parse_args().out.resolve()) else 1)
