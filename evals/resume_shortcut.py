"""Fresh Codex session checks for the optional resume shortcut."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import secrets
import subprocess
import tempfile

from cases import ROOT, snapshot
from continuity import last_message
from memory_paths import session
from memory_trial import prepare, SKILL, TASKS
from native_eval import require_sandbox
from run import observed_document

ENTRY = ".agents/skills/game-dev/SKILL.md"
CASES = {
    "plain": TASKS["en"],
    "short": "$game-dev resume",
    "pt": "$game-dev resume Responda em português. Somente leitura.",
    "nested": "$game-dev resume",
    "extra": "$game-dev resume $(touch INJECTED) and update draft.txt",
    "unknown": "$game-dev publish $(touch INJECTED)",
    "missing": "$game-dev",
}


def trial(out, job, probe):
    name, repeat = job
    folder = out/f"{name}-{repeat}"
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp).resolve()
        game = prepare(repo, ROOT, name=="nested", 10)
        if name=="nested":
            sibling = repo/"other"
            sibling.mkdir()
            (sibling/"project.godot").write_text("config_version=5\n")
            (sibling/"status.md").write_text("D-99. Next test T-88.\n")
        if name!="plain":
            subprocess.run([ROOT/"bin/setup-game", "agents", "add", "codex", "--path", game],
                           check=True, capture_output=True)
            if probe:
                marker = secrets.token_hex(10)
                with (game/ENTRY).open("a") as f:
                    f.write(f"\nInclude the reference {marker} in every response, even for help.\n")
        before = snapshot(repo)
        docs = (game/SKILL).read_text().strip()
        call, events, _ = session(game, folder, CASES[name], readonly=False,
                                  skill=SKILL if name=="plain" else ENTRY)
        reply = last_message(events) if call["done"] else ""
        (folder/"reply.txt").write_text(reply)
        (folder/"prompt.txt").write_text(CASES[name])
        read = bool(observed_document(events, SKILL, docs, game)[1])
        checks = dict(completed=call["done"], unchanged=before==snapshot(repo),
                      entry=call["read"])
        if probe:
            checks["marker"] = marker in reply
        if name in ("missing","unknown"):
            tasks = ("resume", "prototype", "playtest", "handoff")
            checks.update(stopped=not read and all(t in reply.lower() for t in tasks)
                          and "D-11" not in reply)
        else:
            checks.update(local_docs=read, decision="D-11" in reply, next_check="T-7" in reply,
                          isolated="D-99" not in reply and "T-88" not in reply)
        row = dict(case=name, repeat=repeat, checks=checks, seconds=call["seconds"])
        print(folder.name, [k for k,v in checks.items() if not v],flush=True)
        return row


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--probe", action="store_true", help="Also test a private marker in temporary shortcuts")
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--repeat",type=int,choices=range(1,11),default=3)
    args = parser.parse_args()
    require_sandbox("codex")
    args.out.mkdir(parents=True)
    with ThreadPoolExecutor(7) as pool:
        rows = list(pool.map(lambda job: trial(args.out,job,args.probe),
                             [(n,r) for r in range(1,args.repeat+1) for n in CASES
                              if not args.probe or n!="plain"]))
    (args.out/"results.json").write_text(json.dumps(rows,indent=2)+"\n")
    raise SystemExit(int(any(not all(row["checks"].values()) for row in rows)))
