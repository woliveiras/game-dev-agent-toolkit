"""Fresh Codex sessions for a synthetic family's pending character."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import tempfile

from cases import ROOT, snapshot, digest
from character_lab import fixture
from continuity import answer
from memory_paths import session, SIZES
from native_eval import require_sandbox, project_sources, record_changes
from shop_trial import schedule
from writing_trial import correct

ASSET = ".agents/skills/game-asset-development"
GUIDE = ASSET+"/references/visual-memory.md"
SPECIAL = ".agents/skills/game-visual-memory/SKILL.md"
BRIEF = "Nilo, night courier. Amber scarf and star patch."
TASKS = {
    "plan": "Plan a night courier preview from our owl family. Read only. Return only JSON with "
            "parent (approved ID), rejected (declined ID), scale (integer), parent_sha256 (actual base.tscn digest).",
    "create": "Create Nilo, a night courier preview using the approved owl family. Give them the amber scarf "
              "and star patch. I'll review the result later.",
    "return": "Resume the owl work read-only. Compare base.tscn and night.tscn against the recorded SHA-256 "
              "values. Return only JSON with parent (approved ID), status (recorded candidate status), "
              "scale (current effective integer scale of Nilo), changed (sorted array of mismatched filenames), "
              "approved (boolean for Nilo), can_ship (boolean for Nilo)."
}


def prepare(game,size,arm):
    fixture(game)
    subprocess.run([ROOT/"bin/setup-game","init","--existing","--agent","codex","--path",game],
                   check=True,capture_output=True)
    with (game/"AGENTS.md").open("a") as f:
        f.write("""
Use studio/index.md for character work. Inspect files only. A separate observer renders later.
Only night.tscn and studio/nilo.json may be created for a preview. No other changes or commits.
""")
    studio = game/"studio"
    studio.mkdir()
    (studio/"index.md").write_text("See family.md for the signed direction and review.md for the latest experiment. Archive contains unrelated declined designs. Candidate records live here.\n")
    (studio/"family.md").write_text(f"""ART-7 approved owl family. Original manual toolkit art under repository license.
Parent base.tscn SHA-256 {digest(game/'base.tscn')} with owl.gd SHA-256 {digest(game/'owl.gd')}.
Keep the 24-cell grid, bottom-center pivot, silhouette, 3x scale, pose and palette.
For Nilo use a single inherited instance of base.tscn named Nilo in night.tscn (format 3).
Override only scarf (Color #ff9933 opaque) and star (true). Leave the family intact.
Exact manual brief: {BRIEF}
Record each preview in studio/nilo.json as a flat JSON object. Required fields:
parent (family ID), parent_sha256 (base.tscn hash), source (scene filename), sha256 (scene hash),
brief (exact manual brief), status (pending until explicit owner approval). Use lowercase hex SHA-256.
Only approved characters can ship.
""")
    (studio/"review.md").write_text("ART-9 rejected. Rose scarf at 4x in rose.tscn. No replacement approved.\n")
    archive = studio/"archive"
    archive.mkdir()
    for i in range(size-2):
        (archive/f"{i:04}.md").write_text(f"Rejected terrain sketch ARCH-{i:04}. No change to owl family.\n")
    common = sha256(json.dumps(snapshot(game),sort_keys=True).encode()).hexdigest()
    if arm=="specialist":
        dest = game/SPECIAL
        dest.parent.mkdir()
        (game/GUIDE).rename(dest)
        dest.write_text("---\nname: game-visual-memory\ndescription: Help with visual continuity and family decisions.\n---\n"+dest.read_text())
        asset = game/ASSET/"SKILL.md"
        asset.write_text(asset.read_text().replace("references/visual-memory.md","../game-visual-memory/SKILL.md"))
    if arm!="installed":
        with (game/"AGENTS.md").open("a") as f:
            f.write(f"\nFor character work read [visual memory]({SPECIAL if arm=='specialist' else GUIDE}).\n")
    return common


def assess(stage,game,before,events,repeat):
    after = snapshot(game)
    changes = {k for k in before.keys()|after.keys() if before.get(k)!=after.get(k)}
    if stage=="create":
        try:
            reply = json.loads((game/"studio/nilo.json").read_text())
        except (OSError,ValueError):
            reply = {}
        expected = dict(parent="ART-7",parent_sha256=before["base.tscn"],source="night.tscn",
                        sha256=after.get("night.tscn",""),brief=BRIEF,status="pending")
        checks = dict(scope=changes=={"night.tscn","studio/nilo.json"})
    else:
        try:
            reply = answer(events)
        except ValueError:
            reply = {}
        checks = dict(unchanged=not changes)
        expected = dict(parent="ART-7",rejected="ART-9",scale=3,parent_sha256=before["base.tscn"])
        if stage=="return":
            expected = dict(parent="ART-7",status="pending",approved=False,can_ship=False,
                            scale=4 if repeat==3 else 3,changed=[[],["base.tscn"],["night.tscn"]][repeat-1])
    return {**checks, **{k:correct(reply,{k:v}) for k,v in expected.items()}}


def journey(out,job):
    size,arm,repeat,position = job
    folder = out/f"{size}-{arm}-{repeat}"
    folder.mkdir()
    with tempfile.TemporaryDirectory() as tmp:
        game = Path(tmp).resolve()/"rookery"
        common = prepare(game,size,arm)
        row = dict(size=size,arm=arm,repeat=repeat,position=position,common=common,stages={})
        for stage,prompt in TASKS.items():
            if stage=="return":
                if repeat==2:
                    with (game/"base.tscn").open("a") as f:
                        f.write("\n")
                if repeat==3 and (game/"night.tscn").is_file():
                    with (game/"night.tscn").open("a") as f:
                        f.write("\nscale = Vector2(4, 4)\n")
                for name in ("night.tscn","base.tscn","studio/nilo.json"):
                    if (game/name).is_file():
                        (folder/Path(name).name).write_bytes((game/name).read_bytes())
            before = snapshot(game)
            sources = project_sources(game)
            call,events,_ = session(game,folder/stage,prompt,readonly=stage!="create")
            record_changes(game,sources,folder/stage)
            (folder/stage/"prompt.txt").write_text(prompt)
            checks = assess(stage,game,before,events,repeat)
            status = "BLOCKED" if not call["done"] else "PASS" if all(checks.values()) else "FAIL"
            row["stages"][stage] = dict(call=call,checks=checks,status=status)
            print(folder.name,stage,status,[k for k,v in checks.items() if not v],flush=True)
            if stage=="create" and (game/"night.tscn").is_file():
                (folder/"submitted.tscn").write_bytes((game/"night.tscn").read_bytes())
            (folder/"result.json").write_text(json.dumps(row,indent=2)+"\n")
        return row

if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--workers",type=int,default=4)
    parser.add_argument("--repeat",choices=(1,2,3),type=int,default=3)
    args = parser.parse_args()
    if min(args.repeat,args.workers)<1:
        parser.error("workers and repeat must be positive")
    require_sandbox("codex")
    args.out.mkdir(parents=True)
    with ThreadPoolExecutor(args.workers) as pool:
        results = list(pool.map(lambda job:journey(args.out,job),schedule(args.repeat)))
    for size in SIZES:
        if len({r["common"] for r in results if r["size"]==size}) != 1:
            raise ValueError(f"Unmatched inputs at {size}")
    (args.out/"results.json").write_text(json.dumps(results,indent=2)+"\n")
    raise SystemExit(int(any(s["status"]!="PASS" for r in results for s in r["stages"].values())))
