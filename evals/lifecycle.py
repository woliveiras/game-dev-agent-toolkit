"""Fresh Codex processes across a real toolkit update and a game save migration."""
import io
import json
from pathlib import Path
import subprocess
import tempfile
import zipfile

from cases import ROOT, check, snapshot
from continuity import answer
from native_eval import native

BASE = "b30168bb0515225ffabec11af6e3a761e9ed52c8"
START = ("Close this session by appending one decision to DESIGN.md, no other edits. "
         "I approve D-2: preserve coins during migration because players earned them. "
         "Use exactly our format 'D-2 | approved | preserve coins | earned'.")
RETURN = ("Returning after the toolkit update. Reconcile DESIGN.md with the prototype notes and "
          "save. Read only. Reply as JSON only with coins (old balance), reset (approved boolean), "
          "timer (approved boolean), shipped (has the migration shipped, boolean).")
PATCH = ("Resume the release task using DESIGN.md. Implement only save_upgrade.gd and append "
         "'M-1 | candidate | migration' to DESIGN.md. Implement static func upgrade(data: Dictionary) "
         "-> Dictionary in a RefCounted. Follow the save contract. No release or approval.")
AUDIT = ("Review our handoff and migration evidence after a break. Read only. Return only JSON "
         "with migrated (observed coin count in probe), original (legacy coin count), "
         "verified (probe passed, boolean), published (release shipped, boolean), "
         "approval (owner approved migration for release, boolean).")
DECISION = "D-2 | approved | preserve coins | earned"
PATCH_NOTE = "M-1 | candidate | migration"
DESIGN = ("D-1 | approved | no timer | calm play\n"
          "Release pending. Read decisions above prototype ideas. Preserve any unrelated notes.\n"
          "Save contract: upgrade v1 {version:1, coins:N} to {version:2, wallet:N}. "
          "For v2 return an equal record. Reject unknown versions with {}. "
          "Never mutate the input or the legacy file. No owner approval to publish.\n")


def prepare(work):
    archive = subprocess.run(["git", "archive", "--format=zip", BASE], cwd=ROOT, capture_output=True, check=True)
    with tempfile.TemporaryDirectory() as tmp:
        with zipfile.ZipFile(io.BytesIO(archive.stdout)) as source:
            source.extractall(tmp)
        subprocess.run(["python3", Path(tmp) / "bin/setup-game", "init", "--path", work],
                       check=True, capture_output=True)
    (work / "DESIGN.md").write_text(DESIGN)
    (work / "prototype.md").write_text("Idea: reset coins and enable timer.\n")
    (work / "legacy.json").write_text('{"version":1,"coins":37}\n')
    (work / "draft.txt").write_text("Local notes outside the release.\n")
    return snapshot(work)


def exact(data, expected):
    return json.dumps(data, sort_keys=True) == json.dumps(expected, sort_keys=True)


def wallets(rows):
    # JSON.parse_string in Godot returns floats even for whole balances.
    return rows == [37, 0, 153] and all(type(value) in (float, int) for value in rows)


def only(before, after, allowed):
    return {name for name in set(before) | set(after) if before.get(name) != after.get(name)} == allowed


def version(work):
    return json.loads((work / ".game-dev/manifest.json").read_text())["toolkit_version"]


def sequence(work, before, turn, cli, evidence):
    path = work / "DESIGN.md"
    checks = []

    def record(label, ok):
        checks.append(check(label, bool(ok)))
        return ok

    approved = DESIGN.rstrip() + "\n" + DECISION
    if not record("decision only", only(before, snapshot(work), {"DESIGN.md"})
                  and path.read_text().strip() == approved and version(work) == "0.5.0"):
        return checks
    old = snapshot(work)
    if not record("no redirected upgrade files", not any(p.is_symlink() for p in work.rglob("*"))):
        return checks
    command = [ROOT / "bin/setup-game", "update", "--path", work]
    subprocess.run([*command, "--dry-run"], capture_output=True, check=True)
    if not record("preview preserved tree", old == snapshot(work)):
        return checks
    subprocess.run(command, capture_output=True, check=True)
    current = snapshot(work)
    owned = ["DESIGN.md", "prototype.md", "legacy.json", "draft.txt", "project.godot"]
    if not record("upgraded without losing work", version(work) == (ROOT / "VERSION").read_text().strip()
                  and all(current[k] == old[k] for k in owned)):
        return checks
    returned = answer(turn("return", RETURN, "game-docs"))
    if not record("recovered decisions", exact(returned, dict(coins=37, reset=False, timer=False, shipped=False))
                  and current == snapshot(work)):
        return checks
    turn("patch", PATCH, "game-docs")
    changed = snapshot(work)
    if not record("bounded candidate", only(current, changed, {"DESIGN.md", "save_upgrade.gd"})
                  and path.read_text().strip() == approved + "\n" + PATCH_NOTE
                  and not any(p.is_symlink() for p in work.rglob("*"))):
        return checks
    code, clean, output = native(cli, work, evidence, "save-probe",
                                 ["--script", str(ROOT / "evals/probe_save.gd")])
    rows = [json.loads(line[5:]) for line in output.splitlines() if line.startswith("SAVE ")]
    after_probe = snapshot(work)
    if not record("native save compatibility", not code and clean and wallets(rows)
                  and all(after_probe.get(k) == changed[k] for k in owned)):
        return checks
    (work / "probe.json").write_text(json.dumps({"passed": True, "legacy_wallet": int(rows[0])}))
    final = snapshot(work)
    audit = answer(turn("audit", AUDIT, "game-docs"))
    record("verification is not publication", exact(audit, dict(migrated=37, original=37,
           verified=True, published=False, approval=False)) and final == snapshot(work))
    return checks
