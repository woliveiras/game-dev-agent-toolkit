"""Generate shuffled local packets for a separate, arm-masked review of meaning."""
import argparse
import json
from pathlib import Path
import random

from continuity import last_message


def packets(out, destination):
    destination.mkdir()
    arms = sorted(p for p in out.iterdir() if (p/"scores.json").is_file())
    random.SystemRandom().shuffle(arms)
    key = {}
    for i,base in enumerate(arms,1):
        alias = f"sample-{i:02}"
        key[alias] = base.name
        folder = destination/alias
        folder.mkdir()
        for row in json.loads((base/"scores.json").read_text()):
            stage = row["stage"]
            source = base/str(stage)
            if (source/"records.txt").exists():
                (folder/f"{stage}.txt").write_bytes((source/"records.txt").read_bytes())
            if stage in (6,9) and "final" in row:
                text = last_message(source/"writer/events.jsonl")
                (folder/f"{stage}-response.txt").write_text(text)
    (out/"blind-key.json").write_text(json.dumps(key,indent=2)+"\n")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out",type=Path)
    parser.add_argument("destination",type=Path)
    args=parser.parse_args()
    packets(args.out,args.destination)
