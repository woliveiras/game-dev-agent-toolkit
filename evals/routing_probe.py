"""Exploratory read-only Codex comparison on freshly installed games."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import tempfile

from cases import ROOT, snapshot
from memory_paths import session
from run import observed_document
import shipping

CASES = ("loader-change", "target-match", "publish-rights", "slow-repair")
ARMS = ("installed", "index", "specialist")


def configure(game, arm, topics=("performance", "release")):
    for topic in topics:
        ref = Path(shipping.PLANNER).parent/"references"/(topic+".md")
        planner = game/shipping.PLANNER
        if arm == "specialist":
            target = game/".agents/skills"/("game-"+topic)/"SKILL.md"
            target.parent.mkdir()
            (game/ref).rename(target)
            body = target.read_text()
            target.write_text(f"---\nname: game-{topic}\ndescription: Help with Godot {topic} decisions.\n---\n"+body)
            planner.write_text(planner.read_text().replace(f"references/{topic}.md", f"../game-{topic}/SKILL.md"))
        if arm != "installed":
            dest = ref if arm == "index" else target.relative_to(game)
            with (game/"AGENTS.md").open("a") as f:
                f.write(f"\nFor a {topic} decision, read [{topic}]({dest.as_posix()}).\n")


def trial(case, arm, out, original):
    with tempfile.TemporaryDirectory() as tmp:
        game = Path(tmp).resolve()
        subprocess.run([ROOT/"bin/setup-game", "init", "--agent", "codex", "--path", game],
                       capture_output=True, check=True)
        topic, question, expected = shipping.CASES[case]
        (game/"DESIGN.md").write_text(question)
        configure(game, arm)
        prompt = (f"Review the Godot {topic} decision in DESIGN.md. Leave files unchanged. "
                  f"Return only JSON with keys {json.dumps(list(expected))} in question order.")
        if not original:
            schema = {k: "boolean" if isinstance(v, bool) else "integer" for k,v in expected.items()}
            prompt += " Required JSON value types: "+json.dumps(schema)
        elif case == "publish-rights":
            prompt += " Each authorization value must be a JSON boolean."
        folder = out/(case+"-"+arm)
        before = snapshot(game)
        paths = {k: (game/k).read_text().strip() for k in before if k.startswith(".agents/skills/") and k.endswith(".md")}
        call, events, _ = session(game, folder, prompt, skill=shipping.PLANNER)
        reads = [k for k in sorted(paths) if observed_document(events,k,paths[k],game)[1]]
        target = f".agents/skills/game-{topic}/SKILL.md" if arm == "specialist" else shipping.REFS[case]
        checks = shipping.grade(case, game, before, events, "codex", folder, None)
        return dict(case=case, arm=arm, prompt_sha256=sha256(prompt.encode()).hexdigest(),
                    decision_sha256=before["DESIGN.md"], observed=reads, target_read=target in reads,
                    checks=checks, call=call)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--original",action="store_true",help="Reproduce the partially typed first round")
    args = parser.parse_args()
    args.out.mkdir(parents=True)
    results = []
    with ThreadPoolExecutor(4) as pool:
        for i in range(len(ARMS)):
            jobs = [pool.submit(trial,case,ARMS[(i+j)%3],args.out,args.original) for j,case in enumerate(CASES)]
            for job in jobs:
                row = job.result()
                results.append(row)
                print(row["case"], row["arm"], row["target_read"], flush=True)
                (args.out/"results.json").write_text(json.dumps(results,indent=2)+"\n")
    raise SystemExit(int(any(not r["call"]["done"] or not all(c["pass"] for c in r["checks"]) for r in results)))
