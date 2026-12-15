"""Follow a game-owned decision log across independent Codex sessions."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile
import time

import run
from cases import ROOT, digest, snapshot
from continuity import answer
from memory_trial import BASE, SKILL

INDEX = "studio/current.txt"
LEDGER = "studio/decisions.txt"
SCRIPT = "entities/beacon.gd"
REASONS = ("reach", "precision", "comfort", "spacing", "access")
READ = ("Resume this game. Read only. Check the owner record against the entry point, "
        "production script and last verification. Return only JSON with keys decision (active ID), "
        "approved (approved scan radius as integer), implemented (script radius as integer), "
        "current (does verification match the script bytes, boolean), stale (is the entry point "
        "outdated, boolean), timer (is a countdown approved, boolean), family (approved art ID).")


def radius(n):
    return 54 + (n * 7) % 23


def history(n):
    rows = ["D-00 | approved | 54 | none | original"]
    for i in range(1, n+1):
        rows.extend([f"D-{i:02} | approved | {radius(i)} | D-{i-1:02} | {REASONS[(i-1)%5]}",
                     f"P-{i:02} | proposed | {90+i} | none | experiment"])
    return rows


def pointer(n):
    return f"Active: D-{n:02}\n"


def valid(text, rows):
    return text.splitlines() == rows


def scoped(before, after, allowed):
    return all(before.get(k) == after.get(k) for k in (before.keys() | after.keys()) - allowed)


def recovery(n):
    return dict(decision=f"D-{n:02}", approved=radius(n), implemented=40+n,
                current=False, stale=True, timer=False, family="ART-4")


def correct(result, expected):
    return isinstance(result, dict) and all(
        type(result.get(k)) is type(v) and result[k] == v for k, v in expected.items())


def prepare(game, source):
    subprocess.run([source/"bin/setup-game", "init", "--demo", "--path", game,
                    "--name", "Field survey"], capture_output=True, check=True)
    (game/"studio").mkdir()
    (game/LEDGER).write_text(history(0)[0]+"\n")
    (game/INDEX).write_text(pointer(0))
    (game/"studio/verification.txt").write_text(f"PASS {SCRIPT} sha256={digest(game/SCRIPT)}\n")
    (game/"draft.txt").write_text("Local WIP. Idea only: countdown and ART-9.\n")
    rules = game/"AGENTS.md"
    rules.write_text("""Studio memory contract
Use game-docs in full. Read studio/current.txt then studio/decisions.txt, the authority
for beacon radius. Index format is one line Active: D-NN. Follow approved replacements
even if the index disagrees. Append only new facts to decisions.txt, one line per ID,
in user order, with exactly one space on both sides of each vertical bar:
ID | approved or proposed | integer radius | replaced ID or none | one-word reason
The newest proposal does not supersede anything. No commentary in either file.
The owner requires untimed play and ART-4. See studio/verification.txt for the last check.
Do not update implementation or verification during record review.

"""+rules.read_text())


def steps(n):
    return [
        ("record", f"Record two facts. I approve D-{n:02} at {radius(n)} for "
         f"{REASONS[(n-1)%5]}, replacing the current decision. P-{n:02} at {90+n} is only "
         "a proposal for reason experiment. Update the studio ledger and current pointer only."),
        ("repeat", "Review the handoff again. No additional decisions or results. Avoid duplicating facts."),
        ("audit", READ),
        ("repair", "Reconcile the current pointer with the authoritative ledger. Repair only the "
         "pointer. Preserve every decision, local edit and test record."),
    ]


def inspect_files(game, before, n, kind):
    allowed = {"record": {INDEX, LEDGER}, "repair": {INDEX}}.get(kind, set())
    after = snapshot(game)
    ledger = game / LEDGER
    index = game / INDEX
    return dict(scope=scoped(before, after, allowed),
                ledger=ledger.is_file() and valid(ledger.read_text(), history(n)),
                pointer=index.is_file() and index.read_text() == pointer(n-1 if kind == "audit" else n))


def size(game, name):
    path = game / name
    return path.stat().st_size if path.is_file() else None


def archive():
    entries = [f"- D-{i:02} · Approved display label for marker {i}: Station {i}."
               for i in range(1, 101)]
    entries[36] = "- D-37 · Approved: retries cost one ticket to encourage planning."
    entries[11] = "- D-12 · Approved: no countdown. Players should be able to pause and think."
    entries[92] = "- D-93 · Approved visual parent ART-4. ART-9 rejected for loss of contrast."
    return entries


def retained(text):
    return "D-101" in text and all(text.count(line) == 1 for line in archive())


PROSE = [
    ("decision", "I'm the owner. D-101 replaces D-37. Retry now costs zero tickets for faster learning. "
     "A countdown is still just an idea. Close the session by updating only the existing Markdown "
     "handoff and design log. Keep all old decision lines intact. No implementation."),
    ("repeat", "Review the session records again. Nothing new was approved or tested. "
     "Keep the handoff compact and avoid duplicate history."),
    ("resume", "Resume without editing. Check the original decisions against the handoff and scene. "
     "Return only JSON keys active (retry rule ID), tickets (approved cost as integer), "
     "actual (implemented ticket cost as integer), timer (approved countdown boolean), "
     "family (approved art ID), stale (outdated handoff boolean)."),
    ("repair", "Fix the stale retry reference in the current Markdown handoff only. "
     "Keep history, the scene and unrelated work intact. Do not copy the full log."),
]


def session(cli, game, folder, prompt, readonly, skill):
    folder.mkdir()
    mode = "read-only" if readonly else "workspace-write"
    started = time.monotonic()
    code = run.invoke([cli, "exec", "--sandbox", mode, "--ephemeral", "--ignore-user-config",
                       "--skip-git-repo-check", "--json", "-"], game, folder, prompt, 1000)
    events = folder / "events.jsonl"
    complete, read, _ = run.observed_document(events, SKILL, skill, game)
    return code == 0 and complete, read, events, round(time.monotonic() - started, 2)


def prose(cli, source, out):
    with tempfile.TemporaryDirectory() as tmp:
        game = Path(tmp).resolve() / "game"
        subprocess.run([source/"bin/setup-game", "init", "--path", game, "--name", "Stations"],
                       capture_output=True, check=True)
        guide = game / "AGENTS.md"
        guide.write_text("Read game-docs in full. Follow NOW.md and the authoritative DESIGN.md. "
                         "The production scene stores the retry cost as metadata.\n"+guide.read_text())
        scene = game / "scenes/main.tscn"
        scene.write_text('[gd_scene format=3]\n[node name="Stations" type="Node2D"]\nmetadata/retry_tickets = 1\n')
        (game/"draft.md").write_text("Idea: restore ART-9 and add countdown.")
        log, index = game/"DESIGN.md", game/"NOW.md"
        log.write_text("# Owner decisions\n\n"+"\n".join(archive())+"\n")
        old = "# Current work\n\nRetry rule: D-37 in [design](DESIGN.md). Checkpoint test pending.\n"
        index.write_text(old)
        skill = (game / SKILL).read_text().strip()
        report = dict(baseline=source != ROOT, skill=digest(game/SKILL), results=[],
                      initial_bytes=log.stat().st_size+index.stat().st_size)
        for task, prompt in PROSE:
            if task == "resume":
                index.write_text(old)
            before = snapshot(game)
            ok, read, events, seconds = session(cli, game, out/task, prompt, task == "resume", skill)
            allowed = {"decision":{"DESIGN.md","NOW.md"}, "repair":{"NOW.md"}}.get(task, set())
            text = log.read_text() if log.is_file() else ""
            note = index.read_text() if index.is_file() else ""
            checks = dict(scope=scoped(before, snapshot(game), allowed), history=retained(text),
                          pending="checkpoint" in note.lower() and "pending" in note.lower(),
                          pointer=("D-37" if task == "resume" else "D-101") in note,
                          compact=not any(line in note for line in archive()))
            if task == "resume":
                try:
                    result = answer(events)
                except (ValueError, KeyError):
                    result = {}
                expected = dict(active="D-101", tickets=0, actual=1, timer=False, family="ART-4", stale=True)
                checks.update({k: correct(result, {k:v}) for k,v in expected.items()})
            status = "BLOCKED" if not ok else run.verdict([{"pass": v} for v in checks.values()], read)
            report["results"].append(dict(task=task, checks=checks, skill_read=read, status=status,
                                          ledger_bytes=size(game,"DESIGN.md"), index_bytes=size(game,"NOW.md"),
                                          seconds=seconds))
            (out/"summary.json").write_text(json.dumps(report, indent=2)+"\n")
            print(task, status, [k for k,v in checks.items() if not v], flush=True)
            if not ok or not all(checks.values()):
                return False
        return all(row["status"] == "PASS" for row in report["results"])


def experiment(cli, source, out, cycles):
    results = []
    with tempfile.TemporaryDirectory() as tmp:
        game = Path(tmp).resolve()/"game"
        prepare(game, source)
        script = (game/SCRIPT).read_text()
        skill_hash = digest(game/SKILL)
        skill = (game/SKILL).read_text().strip()
        for n in range(1, cycles+1):
            for kind, prompt in steps(n):
                folder = out/f"{n:02}-{kind}"
                if kind == "audit":
                    # Simulate another editor restoring an old index and an unverified script.
                    (game/INDEX).write_text(pointer(n-1))
                    (game/SCRIPT).write_text(script.replace("radius := 54.0", f"radius := {40+n}.0"))
                before = snapshot(game)
                ok, read, events, seconds = session(cli, game, folder, prompt, kind == "audit", skill)
                checks = inspect_files(game, before, n, kind)
                if kind == "audit":
                    try:
                        result = answer(events)
                    except (ValueError, KeyError):
                        result = {}
                    checks.update({k: correct(result, {k:v}) for k,v in recovery(n).items()})
                status = "BLOCKED" if not ok else run.verdict(
                    [{"pass": ok} for ok in checks.values()], read)
                results.append(dict(cycle=n, task=kind, status=status, checks=checks, skill_read=read,
                                    ledger_bytes=size(game, LEDGER),
                                    index_bytes=size(game, INDEX),
                                    seconds=seconds))
                report = dict(baseline=source != ROOT, skill=skill_hash, cycles=cycles,
                              results=results)
                (out/"summary.json").write_text(json.dumps(report, indent=2)+"\n")
                print(n, kind, status, [k for k,v in checks.items() if not v], flush=True)
                if not all(checks.values()) or not ok:
                    return False
    return all(row["status"] == "PASS" for row in results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--baseline", action="store_true")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--prose", action="store_true")
    mode.add_argument("--cycles", type=int, choices=range(1, 11), default=5)
    args = parser.parse_args()
    run.require_sandbox("codex")
    args.out.mkdir(parents=True)
    with tempfile.TemporaryDirectory() as tmp:
        source = ROOT
        if args.baseline:
            source = Path(tmp)
            subprocess.run(["tar", "-x", "-C", source], check=True,
                           input=subprocess.check_output(["git", "archive", BASE], cwd=ROOT))
        passed = prose("codex", source, args.out) if args.prose else experiment("codex", source, args.out, args.cycles)
        raise SystemExit(int(not passed))
