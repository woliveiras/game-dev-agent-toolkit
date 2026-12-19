"""Rehearse a candidate using an isolated tag, two archives and disposable games."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import tarfile
import tempfile

from toolkit.setup import version_key

from .distribution import ROOT, TAG, check_cli, checksum, extract, git, package

MANIFEST = ".game-dev/manifest.json"
SHORTCUT = ".agents/skills/game-dev/SKILL.md"


def snapshot(game):
    return {f.relative_to(game): (stat.S_IMODE(f.stat().st_mode), f.read_bytes())
            for f in game.rglob("*") if f.is_file()}


def setup(kit, game, *args, reject=False):
    result = subprocess.run([kit / "bin/setup-game", *args, "--path", game],
                            cwd=kit, text=True, capture_output=True)
    if reject:
        if result.returncode != 1 or "999.0.0" not in result.stderr:
            raise ValueError("Expected a newer manifest rejection")
    elif result.returncode:
        raise ValueError(f"Setup failed for {args}: {result.stderr}")


def preview(kit, game, *args):
    before = snapshot(game)
    existed = game.exists()
    setup(kit, game, *args, "--dry-run")
    if snapshot(game) != before or existed != game.exists():
        raise ValueError("Installer preview modified the destination")


def check_game(kit, game, version, demo):
    setup(kit, game, "agents", "doctor")
    state = json.loads((game / MANIFEST).read_text())
    versions = {state["toolkit_version"], state["template_version"], *state["skill_versions"].values()}
    if versions != {version} or state["demo"] != demo or state["agents"] != ["codex"]:
        raise ValueError("Installed versions or profile differ from the requested game")
    if not (game / "game-dev").stat().st_mode & 0o100:
        raise ValueError("Installed game launcher is not executable")
    if (game / SHORTCUT).read_bytes() != (kit / "adapters/codex/game-dev/SKILL.md").read_bytes():
        raise ValueError("Codex session resource mismatch")


def exercise(previous, candidate, work, version):
    for demo in (False, True):
        game = work / ("demo" if demo else "minimal")
        args = ["init", "--agent", "codex"] + (["--demo"] if demo else [])
        preview(candidate, game, *args)
        setup(candidate, game, *args)
        check_game(candidate, game, version, demo)

    game = work / "previous game"
    setup(previous, game, "init", "--agent", "codex")
    with (game / "AGENTS.md").open("a") as notes:
        notes.write("\nLocal instruction for the game.\n")
    (game / "decisions.md").write_text("Keep the workshop untimed.\n")
    original = snapshot(game)
    backup = shutil.copytree(game, work / "backup")
    preview(candidate, game, "update")
    setup(candidate, game, "update")
    check_game(candidate, game, version, False)
    updated = snapshot(game)
    for name in ("decisions.md", "project.godot", "scenes/main.tscn"):
        if original[Path(name)] != updated[Path(name)]:
            raise ValueError(f"Lost local content in {name}")
    if not (game / "AGENTS.md").read_text().endswith("Local instruction for the game.\n"):
        raise ValueError("Lost custom instructions")
    setup(candidate, game, "update")
    if snapshot(game) != updated:
        raise ValueError("Repeated update changed the game")

    manifest = game / MANIFEST
    state = json.loads(manifest.read_text())
    state["toolkit_version"] = "999.0.0"
    manifest.write_text(json.dumps(state))
    incompatible = snapshot(game)
    for flags in (["--dry-run"], []):
        setup(candidate, game, "update", *flags, reject=True)
        if snapshot(game) != incompatible:
            raise ValueError("Incompatible game was modified")
    game.rename(work / "rejected game")
    shutil.copytree(backup, game)
    if snapshot(game) != original:
        raise ValueError("Restored game differs from the original")
    setup(previous, game, "agents", "doctor")


def fixture(work, tag, source):
    """Create the prerelease identity only in a new, unrelated local repository."""
    if not re.fullmatch(TAG, tag) or "-" not in tag:
        raise ValueError("Use a synthetic beta or rc tag")
    archive = work / "snapshot.tar.gz"
    git(ROOT, "archive", "--format=tar.gz", "--prefix=snapshot/", "-o", str(archive), source)
    archive.with_suffix(".gz.sha256").write_text(checksum(archive))
    repo = extract(archive, work / "fixture", source)
    (repo / "VERSION").write_text(tag[1:] + "\n")
    changelog = repo / "CHANGELOG.md"
    changelog.write_text(f"# Changelog\n\n## {tag[1:]}\n\nLocal rehearsal only.\n\n" +
                         changelog.read_text().split("\n", 1)[1])
    if any(key in os.environ for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE",
                                          "GIT_OBJECT_DIRECTORY", "GIT_NAMESPACE")):
        raise ValueError("Run outside a Git hook with no repository overrides")
    git(repo, "init", "-q", "--template=")
    if Path(git(repo, "rev-parse", "--show-toplevel")).resolve() != repo.resolve():
        raise ValueError("Expected a disposable Git repository")
    config = ["-c", "user.name=Rehearsal", "-c", "user.email=local@example.invalid",
              "-c", "commit.gpgSign=false", "-c", "tag.gpgSign=false"]
    git(repo, "add", "-f", ".")
    git(repo, *config, "commit", "-qm", "test: exercise local packaging")
    git(repo, *config, "tag", "-a", tag, "-m", "Temporary identity only")
    return repo, git(repo, "rev-parse", "HEAD")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--previous", required=True)
    parser.add_argument("--previous-commit", required=True)
    parser.add_argument("--preview", required=True)
    args = parser.parse_args()
    if version_key(args.preview[1:]) <= version_key(args.previous[1:]):
        parser.error("Choose a preview newer than the previous tag")
    source = git(ROOT, "rev-parse", "HEAD")
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        old = package(ROOT, args.previous, args.previous_commit, work)
        previous = extract(old, work / "previous", args.previous_commit)
        check_cli(previous, args.previous[1:])
        print("Previous:", checksum(old).strip())
        repo, commit = fixture(work, args.preview, source)
        new = package(repo, args.preview, commit, work)
        candidate = extract(new, work / "candidate", commit)
        check_cli(candidate, args.preview[1:])
        print("Synthetic preview of", source, checksum(new).strip())
        exercise(previous, candidate, work, args.preview[1:])
        print("PASS clean installs, upgrade, retry, rejection and backup restore")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, tarfile.TarError, subprocess.CalledProcessError) as error:
        raise SystemExit(f"Rehearsal failed: {error}")
