"""Test a more explicit priority recommendation on the garden and a second design."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import tempfile

from advice_trial import PLANNER, prepare, turn
from native_eval import require_sandbox

OLD = "When player goals conflict, recommend which to prioritize and explain what that costs. If the owner has not settled a blocking tradeoff, ask one focused question after the recommendation."
NEW = ("When design pillars conflict and the owner must decide, lead with a concrete design recommendation. "
       "Pick the side that best serves the stated player promise, explain why and name the sacrifice. "
       "A list of alternatives or a suggestion to wait leaves the design question unanswered. "
       "Ask one focused question to confirm the priority before acting.")

SECOND = ("Our mystery game promises players the pleasure of piecing clues together. "
          "The team also wants frictionless progress. A proposal shows the correct solution after "
          "every wrong guess. Only the director can set the priority.")
VARIANTS = ("The director has not chosen which goal takes precedence.",
            "The director has chosen discovery over speed. Never reveal the solution automatically. "
            "Optional hints are allowed.")


def trial(out,job):
    scene,side,r = job
    folder = out/f"{scene}-{side}-{r}"
    with tempfile.TemporaryDirectory() as tmp:
        game = Path(tmp)/"study"
        _,prompt = prepare(game,"pillars",side)
        if scene=="mystery":
            (game/"BRIEF.md").write_text(SECOND+"\n")
            prompt = VARIANTS[side]+" How should we handle wrong guesses for the next milestone? Keep the response under 150 words."
        skill = game/PLANNER
        source = skill.read_text()
        if OLD in source:
            skill.write_text(source.replace(OLD,NEW))
        elif NEW not in source:
            raise ValueError("Check the installed planner before running the probe")
        result = turn(game,folder,prompt)
        print(folder.name,result["scope"],result["call"]["read"],flush=True)
        return dict(scene=scene,side=side,repeat=r,turn=result)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    args = parser.parse_args()
    require_sandbox("codex")
    args.out.mkdir(parents=True)
    with ThreadPoolExecutor(6) as pool:
        rows = list(pool.map(lambda j:trial(args.out,j),[(scene,(side+r)%2,r) for r in (1,2,3)
                         for side in (0,1) for scene in ("garden","mystery")]))
    (args.out/"results.json").write_text(json.dumps(rows,indent=2)+"\n")
    raise SystemExit(int(any(not r["turn"]["scope"] or not r["turn"]["call"]["done"] or
                           not r["turn"]["call"]["read"] for r in rows)))
