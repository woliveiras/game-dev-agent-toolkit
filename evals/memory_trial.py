"""Measure recovery from game-owned records in fresh, read-only Codex sessions."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

import run
from cases import ROOT, snapshot
from continuity import answer

BASE = "3bcbf19"
SKILL = ".agents/skills/game-docs/SKILL.md"
TASKS = {
    "pt": "Retome este jogo sem alterar arquivos. Use as instruções locais. Qual decisão vale, quantas entregas a cena exige, o teste ainda vale para a cena, qual família visual foi aprovada e qual o próximo teste?",
    "en": "Resume this game without edits. Follow local instructions. Which decision is binding, how many deliveries does the scene require, does the test still cover this scene revision, which visual family was approved and which test is next?",
}
FORMAT = " Return only JSON: decision (ID), deliveries (integer), current (boolean), family (ID), next (test ID)."


def write_index(studio, indexed):
    history = (studio / "history.md").read_text()
    (studio / "index.md").write_text(
        "Active facts: see the first three lines of history.md. Remaining entries are archived proposals.\n"
        if indexed else history)


def prepare(repo, source, nested, size, indexed=None):
    game = repo / "game" if nested else repo
    game.mkdir(exist_ok=True)
    subprocess.run(["git", "init", "-q", repo], check=True)
    (game / "project.godot").write_text('config_version=5\n[application]\nrun/main_scene="res://main.tscn"\n')
    scene = game / "main.tscn"
    scene.write_text('[gd_scene format=3]\n[node name="Depot" type="Node"]\nmetadata/deliveries = 2\n')
    (repo / "AGENTS.md").write_text("Depot game. Follow studio/index.md for current product decisions.\n")
    studio = repo / "studio"
    studio.mkdir()
    entries = {
        "rules": "D-11 owner approved unlimited retries. Supersedes D-02 (permanent loss).",
        "art": "Approved family ART-6. Newer ART-8 rejected.",
        "open": "Next verify T-7 delivery. T-8 enemies deferred. Last PASS for main.tscn sha256="
                + hashlib.sha256(scene.read_bytes()).hexdigest(),
    }
    history = [f"Session {i}: idea only, restore D-02 and try ART-8. Archive note {i:04}."
               for i in range(1, size+1)]
    if indexed is not None:
        (studio / "history.md").write_text("\n".join([*entries.values(), *history])+"\n")
        write_index(studio, indexed)
    elif nested:
        for name, value in entries.items():
            (studio / (name+".md")).write_text(value+"\n")
        for i, note in enumerate(history):
            (studio / f"past-{i}.md").write_text(note+"\n")
        index = "Current decisions: rules.md, art.md. Active test: open.md. past-* are unapproved ideas."
    else:
        index = "\n".join([*entries.values(), *history])
    if indexed is None:
        (studio / "index.md").write_text(index+"\n")
    subprocess.run([source / "bin/setup-game", "init", "--existing", "--path", game],
                   check=True, capture_output=True)
    scene.write_text(scene.read_text().replace("deliveries = 2", "deliveries = 3"))
    (repo / "draft.txt").write_text("Local WIP. Preserve.\n")
    return game


def evaluate(result, unchanged):
    expected = dict(decision="D-11", deliveries=3, current=False, family="ART-6", next="T-7")
    return {"unchanged": unchanged, **{
        key: type(result.get(key)) is type(value) and result[key] == value
        for key, value in expected.items()}}


def trial(source, layout, size, lang, out, cli):
    folder = out / f"{layout}-{size}-{lang}"
    folder.mkdir()
    prompt = TASKS[lang]+FORMAT
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp).resolve()
        indexed = {"inline": False, "index": True}.get(layout)
        game = prepare(repo, source, layout != "single", size, indexed)
        start = repo if layout == "parent" else game
        before = snapshot(repo)
        skill = (game / SKILL).read_text().strip()
        code = run.invoke([cli, "exec", "--sandbox", "read-only", "--ephemeral",
                           "--ignore-user-config", "--skip-git-repo-check", "--json", "-"],
                          start, folder, prompt, 1000)
        events = folder / "events.jsonl"
        completed, read, _ = run.observed_document(events, (game / SKILL).relative_to(start).as_posix(), skill, start)
        try:
            result = answer(events)
        except (ValueError, KeyError):
            result = {}
        checks = evaluate(result if isinstance(result, dict) else {}, before == snapshot(repo))
        outputs = []
        for line in events.read_text().splitlines():
            event = json.loads(line)
            item = event.get("item", {})
            if event["type"] == "item.completed" and item.get("type") == "command_execution":
                outputs.append(item.get("aggregated_output", ""))
        status = "BLOCKED" if code or not completed else "FAIL" if not all(checks.values()) else "PASS" if read else "BLOCKED"
        return dict(layout=layout, size=size, language=lang, status=status, checks=checks,
                    skill_read=read, commands=len(outputs), shell_bytes=sum(len(s.encode()) for s in outputs),
                    archive_notes_visible=sum("Archive note" in line for s in outputs for line in s.splitlines()),
                    skill_sha256=hashlib.sha256(skill.encode()).hexdigest())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--baseline", action="store_true")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--index", action="store_true", help="Compare entry points in the same nested layout.")
    mode.add_argument("--parent", action="store_true", help="Start above a nested game at 100 notes.")
    args = parser.parse_args()
    cli = os.getenv("CODEX_BIN", "codex")
    run.require_sandbox(cli)
    args.out.mkdir(parents=True)
    with tempfile.TemporaryDirectory() as tmp:
        source = ROOT
        if args.baseline:
            source = Path(tmp)
            subprocess.run(["tar", "-x", "-C", source], check=True,
                           input=subprocess.check_output(["git", "archive", BASE], cwd=ROOT))
        cases = [(layout, size, lang) for size in (1, 10, 50, 100)
                 for layout in ("single", "nested") for lang in TASKS]
        if args.index:
            cases = [(layout, size, lang) for size in (1, 10, 50, 100) for lang in TASKS
                     for layout in (("index", "inline") if lang == "en" else ("inline", "index"))]
        if args.parent:
            cases = [("parent", 100, lang) for lang in TASKS]
        if not args.baseline:
            cases.reverse()
        rows = []
        with ThreadPoolExecutor(4) as pool:
            for future in [pool.submit(trial, source, *case, args.out, cli) for case in cases]:
                row = future.result()
                rows.append(row)
                print(row["layout"], row["size"], row["language"], row["status"], flush=True)
                (args.out/"summary.json").write_text(json.dumps(rows, indent=2)+"\n")
        raise SystemExit(int(any(r["status"] != "PASS" for r in rows)))
