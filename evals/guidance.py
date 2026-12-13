"""Measure the local instruction bundle using matched project-only controls."""
import hashlib
import json
import shutil
from cases import ROOT, snapshot
import continuity

PAIRS = {
    "guidance-resume": (continuity.RESUME, "game-docs", continuity.grade_resume),
    "guidance-milestone": (continuity.MILESTONE, "game-planner", continuity.grade_milestone),
}


def prepare(case, work, variant):
    if case == "guidance-resume":
        continuity.prepare(work)
        retain = ("prototype.tscn", "brainstorm.md", "notes.txt", "last-check.txt", "scenes")
        team = "# Studio\nOur authoritative design is DESIGN.md.\n"
    else:
        continuity.milestone_game(work)
        retain = ("playtests.md",)
        team = "# Studio\nUse DESIGN.md for the release criteria.\n"
    # Both arms use a planning packet, with no executable harness or installed CLI.
    for path in work.iterdir():
        if path.name not in (*retain, "DESIGN.md"):
            if path.is_dir():
                shutil.rmtree(path)
            else:
                path.unlink()
    (work / "AGENTS.md").write_text(team)
    common = snapshot(work)
    if variant == "candidate":
        shutil.copytree(ROOT / "skills", work / ".agents/skills")
        (work / "AGENTS.md").write_text(team + "\n" + (ROOT / "template/AGENTS.md").read_text())
    fingerprint = hashlib.sha256(json.dumps(common, sort_keys=True).encode()).hexdigest()
    return snapshot(work), fingerprint


def usage(events):
    totals = {}
    for line in events.read_text().splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(event, dict) and event.get("type") == "turn.completed":
            for key, value in (event.get("usage") or {}).items():
                if isinstance(value, int):
                    totals[key] = totals.get(key, 0) + value
    return totals or None


def external_skill_read(events):
    for line in events.read_text().splitlines():
        event = json.loads(line)
        item = event.get("item", {})
        if item.get("type") in ("command_execution", "mcp_tool_call"):
            request = str(item.get("command", item.get("arguments", "")))
            if "SKILL.md" in request or "/skills/" in request:
                return True
    return False
