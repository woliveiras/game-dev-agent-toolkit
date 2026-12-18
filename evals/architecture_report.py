"""Recheck discovery only on retained traces. Never replace the raw outcomes."""
import argparse
from collections import Counter
import json
from pathlib import Path
from statistics import median
import tempfile

from architecture_trial import ARMS, CASES, TOPICS, TARGETS, PLANNER, REQUEST, prepare, schedule
from hashlib import sha256
from run import observed_document


def review(directory):
    rows = json.loads((directory/"results.json").read_text())
    if [(r["case"],r["arm"],r["repeat"],r["position"]) for r in rows] != schedule():
        raise ValueError("Missing or reordered trial")
    result = []
    with tempfile.TemporaryDirectory() as tmp:
        for case in CASES:
            for arm in ARMS:
                game = Path(tmp)/case/arm/"shift"
                game.parent.mkdir(parents=True)
                common = prepare(game,case,arm)
                paths = sorted((game/".agents/skills").rglob("*.md"))
                for r in rows:
                    if (r["case"],r["arm"]) != (case,arm):
                        continue
                    if common != r["common"] or sha256(REQUEST[case].encode()).hexdigest()!=r["prompt"]:
                        raise ValueError("Fixture changed")
                    events = directory/f"{case}-{r['repeat']}-{arm}"/"events.jsonl"
                    reads = []
                    for p in paths:
                        name = p.relative_to(game).as_posix()
                        done,source,_ = observed_document(events,name,p.read_text().strip(),game)
                        if source:
                            reads.append(name)
                    if not set(r["reads"]) <= set(reads) or not done:
                        raise ValueError("Incomplete trace or missing earlier read")
                    topics = {t for t in TOPICS if (f".agents/skills/game-{t}/SKILL.md" if arm=="specialist"
                              else f".agents/skills/game-planner/references/{t}.md") in reads}
                    result.append(dict(case=case,arm=arm,repeat=r["repeat"],status=r["status"],
                                       additional_reads=sorted(set(reads)-set(r["reads"])),
                                       target_reads={t:t in topics for t in TARGETS[case]},
                                       off_topic=sorted(topics-set(TARGETS[case])),
                                       docs=".agents/skills/game-docs/SKILL.md" in reads,
                                       planner=PLANNER in reads))
    summary = {}
    for arm in ARMS:
        sample = [x for x in result if x["arm"]==arm]
        calls = [r["call"] for r in rows if r["arm"]==arm]
        usage = [c["usage"] for c in calls if c["usage"]]
        summary[arm] = dict(status=Counter(r["status"] for r in sample),
            reads=sum(sum(r["target_reads"].values()) for r in sample),
            slots=sum(len(r["target_reads"]) for r in sample),
            unrelated=sum(len(r["off_topic"]) for r in sample),
            docs=sum(r["docs"] for r in sample), planner=sum(r["planner"] for r in sample),
            shell_bytes=median(c["shell_bytes"] for c in calls),
            uncached=median(u["input_tokens"]-u["cached_input_tokens"] for u in usage) if usage else None,
            seconds=median(c["seconds"] for c in calls))
    return dict(summary=summary, observations=result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory",type=Path)
    print(json.dumps(review(parser.parse_args().directory),indent=2))
