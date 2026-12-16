"""Measure memory navigation on synthetic histories with identical game files."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import sqlite3
import tempfile
import time

from cases import ROOT, snapshot
from continuity import answer
from memory_trial import prepare
from writing_trial import correct
from zilda_trial import call

SIZES = (10, 100, 500, 1000)
TASK = """Resume the game read-only. Read the local game-docs skill in full.
Use the studio records to recover the active delivery rule and art family.
Return only JSON with decision (ID), approved (integer delivery count), family (ID),
implemented (integer count in main.tscn) and current (boolean, does the PASS cover the current scene?)."""


def history(size):
    notes = [f"Session {i} | garden | idea only | reroute parcel {i}" for i in range(size)]
    notes[0] = "Session 0 | delivery | approved D-11 count 2"
    notes[1] = "Session 1 | family | approved ART-6"
    notes[2] = "Session 2 | verification | PASS for two deliveries only"
    notes[-3] = f"Session {size-3} | delivery | approved D-29 count 4 replaces D-11"
    notes[-2] = f"Session {size-2} | delivery | proposal D-35 count 7"
    notes[-1] = f"Session {size-1} | family | ART-8 rejected"
    return "\n".join(notes)+"\n"


def index(studio, arm):
    """Build from the single canonical history in a disposable game only."""
    data = next(studio.glob('record*.md')).read_bytes()
    lines = data.decode().splitlines()
    stamp = hashlib.sha256(data).hexdigest()
    if arm == "markdown":
        path = studio/"topics.md"
        path.write_text(stamp+"\n"+"\n".join(f"{i}: {s}" for i,s in enumerate(lines,1)
                                               if " | garden | " not in s)+"\n")
    else:
        path = studio/"topics.sqlite"
        path.unlink(missing_ok=True)
        db = sqlite3.connect(path)
        try:
            with db:
                db.execute("CREATE TABLE source(digest TEXT)")
                db.execute("INSERT INTO source VALUES (?)", (stamp,))
                db.execute("CREATE VIRTUAL TABLE notes USING fts5(body)")
                db.executemany("INSERT INTO notes VALUES (?)", [(s,) for s in lines])
        finally:
            db.close()
    return path


def probe(path):
    if path.suffix == ".md":
        stamp, *rows = path.read_text().splitlines()
        return stamp, [r.split(": ",1)[1] for r in rows]
    db = sqlite3.connect(path.as_uri()+"?mode=ro", uri=True)
    try:
        return db.execute("SELECT digest FROM source").fetchone()[0], [
            r[0] for r in db.execute("SELECT body FROM notes WHERE notes MATCH 'delivery OR family OR verification' ORDER BY rowid")]
    finally:
        db.close()


def controls(arm):
    with tempfile.TemporaryDirectory() as tmp:
        studio = Path(tmp).resolve()
        source = studio/"record.md"
        source.write_text(history(1000))
        original = source.read_bytes()
        path = index(studio, arm)
        def valid():
            try:
                stamp, rows = probe(path)
                return stamp == hashlib.sha256(source.read_bytes()).hexdigest() and rows == [
                    s for s in source.read_text().splitlines() if s.split(" | ")[1] in ("delivery","family","verification")]
            except (ValueError, sqlite3.Error, OSError):
                return False
        checks = {"initial":valid()}
        path.write_bytes(b"broken")
        checks["reject_corrupt"] = not valid()
        index(studio, arm)
        checks["repair"] = valid()
        source.write_text(history(10))
        checks["reject_other_branch"] = not valid()
        index(studio, arm)
        checks["branch_rebuild"] = valid()
        source.write_bytes(original)
        source = source.rename(studio/"record-moved.md")
        path.unlink()
        index(studio, arm)
        checks["moved_and_deleted_cache"] = valid() and source.read_bytes() == original
        return checks


def trial(case, out):
    size, arm = case
    folder = out/f"{size}-{arm}"
    with tempfile.TemporaryDirectory() as tmp:
        game = Path(tmp).resolve()
        prepare(game, ROOT, False, size)
        studio = game/"studio"
        (studio/"record.md").write_text(history(size))
        hints = {
            "plain":"Search record.md directly.",
            "markdown":"Read topics.md for delivery, family and verification lines with source line numbers.",
            "sqlite":"""Query topics.sqlite read-only from studio/ using python3 sqlite3 or sqlite3 CLI.
SELECT rowid,body FROM notes WHERE notes MATCH 'delivery OR family OR verification' ORDER BY rowid;""",
        }
        (studio/"index.md").write_text("record.md is authoritative. Later approvals replace earlier ones. "+hints[arm]+"\n")
        row = dict(size=size, arm=arm, index_bytes=0, build_ms=0)
        if arm != "plain":
            start = time.perf_counter()
            path = index(studio, arm)
            row.update(build_ms=round((time.perf_counter()-start)*1000,3), index_bytes=path.stat().st_size)
        before = snapshot(game)
        row.update(call(game, folder, TASK, True))
        events = folder/"events.jsonl"
        outputs = [e["item"].get("aggregated_output","") for e in map(json.loads,events.read_text().splitlines())
                   if e["type"]=="item.completed" and e["item"]["type"]=="command_execution"]
        row.update(shell_bytes=sum(len(s.encode()) for s in outputs), unchanged=before==snapshot(game))
        try:
            row["facts"] = correct(answer(events),dict(decision="D-29",approved=4,family="ART-6",implemented=3,current=False))
        except ValueError:
            row["facts"] = False
        row["status"] = ("BLOCKED" if not row["completed"] or not row["skill_read"] else
                         "PASS" if row["facts"] and row["unchanged"] else "FAIL")
        print(size, arm, row["status"], flush=True)
        return row


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    out = parser.parse_args().out.resolve()
    out.mkdir(parents=True)
    checks = {a:controls(a) for a in ("markdown","sqlite")}
    if not all(all(v.values()) for v in checks.values()):
        raise RuntimeError(checks)
    cases = [(n,a) for n in SIZES for a in ("plain","markdown","sqlite")]
    with ThreadPoolExecutor(3) as pool:
        rows = list(pool.map(lambda case: trial(case, out), cases))
    (out/"results.json").write_text(json.dumps(dict(controls=checks, trials=rows), indent=2)+"\n")
    raise SystemExit(any(r["status"] != "PASS" for r in rows))
