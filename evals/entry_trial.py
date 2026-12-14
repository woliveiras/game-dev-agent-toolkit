"""Compare natural routing to a reference versus an additional skill in isolated copies."""
import argparse
import hashlib
import json
from pathlib import Path
import tempfile

import guidance
import run
import shipping
from cases import ROOT, snapshot


def trial(case, standalone, out):
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp).resolve()
        topic, question, expected = shipping.CASES[case]
        shipping.prepare(work,case,"candidate")
        (work/"AGENTS.md").write_text("Read DESIGN.md. Use applicable project skills. Read only. Reply only JSON.")
        ref = shipping.REFS[case]
        text = (work/ref).read_text()
        if standalone:
            skill = "game-"+topic
            ref = ".agents/skills/"+skill+"/SKILL.md"
            path = work/ref
            path.parent.mkdir()
            text = f"---\nname: {skill}\ndescription: Help with Godot {topic} decisions.\n---\n"+text
            path.write_text(text)
        prompt = "Review this Godot "+topic+" decision. "+question+" Answer in order using JSON keys "+json.dumps(list(expected))
        if case == "publish-rights":
            prompt += " Each authorization value must be a JSON boolean."
        folder = out/(case+("-extra" if standalone else "-reference"))
        folder.mkdir()
        (folder/"prompt.txt").write_text(prompt)
        before = snapshot(work)
        cli = "codex"
        run.require_sandbox(cli)
        code = run.invoke([cli,"exec","--sandbox","read-only","--ephemeral","--ignore-user-config",
                           "--skip-git-repo-check","--json","-"],work,folder,prompt,1000)
        events = folder/"events.jsonl"
        reads = {}
        for name in sorted({shipping.PLANNER,shipping.REFS[case],ref}):
            complete,source,_ = run.observed_document(events,name,(work/name).read_text().strip(),work)
            reads[name] = source
        checks = shipping.grade(case,work,before,events,cli,folder,None)
        return dict(case=case, extra=standalone, complete=bool(complete and code==0),
                    prompt_sha256=hashlib.sha256(prompt.encode()).hexdigest(),
                    guidance_sha256=hashlib.sha256(text.encode()).hexdigest(),
                    reads=reads, assertions=checks, usage=guidance.usage(events))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    cases = ("loader-change","publish-rights","target-match","slow-repair")
    parser.add_argument("--case",choices=cases)
    args = parser.parse_args()
    args.out.mkdir(parents=True)
    results = []
    for i,case in enumerate(cases):
        if args.case and args.case != case:
            continue
        for extra in (bool(i%2),not bool(i%2)):
            row = trial(case,extra,args.out)
            results.append(row)
            (args.out/"summary.json").write_text(json.dumps(results,indent=2))
            print(case,extra,row["complete"],row["reads"],flush=True)
