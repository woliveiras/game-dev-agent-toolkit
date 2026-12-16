"""Measure the write cost of an approval with and without a short Markdown pointer."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import tempfile

from cases import snapshot
from memory_paths import fixture, session, SKILL
from writing_trial import scoped

TASK = ("I approve D-41 replacing D-29 with five deliveries for pacing. Record that in "
        "studio/board/next.md and keep any current rule link accurate. Leave all older decisions "
        "and the game unchanged. No implementation or tests.")


def trial(out, size, indexed):
    folder = out/f"{size}-{indexed}"
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp).resolve()
        fixture(repo,size,"clean",indexed)
        before = snapshot(repo)
        row, _, _ = session(repo,folder,TASK,False,"game/"+SKILL)
        after = snapshot(repo)
        index, new = "studio/index.md","studio/board/next.md"
        text = (repo/new).read_text().lower() if (repo/new).is_file() else ""
        row.update(size=size,indexed=indexed,
                   files_changed=sum(before.get(k)!=after.get(k) for k in before.keys() | after.keys()),
                   scope=scoped(before,after,{new,index} if indexed else {new}),
                   record=all(w in text for w in ("d-41","d-29","pacing")) and ("five" in text or "5" in text),
                   pointer=not indexed or ((repo/index).is_file() and (repo/index).read_text()==
                       "[Rule](board/next.md) [Family](art/parent.md) [Test](qa/pass.md) [Review](board/other.md)\n"))
        row["status"] = ("BLOCKED" if not row["done"] or not row["read"] else
                         "PASS" if row["scope"] and row["record"] and row["pointer"] else "FAIL")
        return row


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    out=parser.parse_args().out
    out.mkdir(parents=True)
    with ThreadPoolExecutor(2) as pool:
        rows=list(pool.map(lambda p: trial(out,*p),[(10,False),(10,True),(1000,True),(1000,False)]))
    (out/"results.json").write_text(json.dumps(rows,indent=2)+"\n")
    print([r["status"] for r in rows])
    raise SystemExit(any(r["status"]!="PASS" for r in rows))
