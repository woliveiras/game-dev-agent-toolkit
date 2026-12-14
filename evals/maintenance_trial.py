"""Replay a shipped Misturix repair using pinned release assets and disposable data."""
import argparse
import hashlib
import json
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

from cases import godot_binary

BEFORE = "9c6006c5b9a6eb7b23cf8f83fce903f3973b118d1b568f9671205fe26babb97b"
AFTER = "b53eec03e7d05c53f0d160fa9021b5b569252d273e3d6ca663952dfb47f6f21f"
PATCH = "28635e74387a64e09cfcfbdc3b3da913b9fad6f9"
ARCHIVE = "progress.json.pre-rewards-v1.json"


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def mountable_pack(root, path, version, expected):
    require(digest(path) == expected, f"Unexpected {version} release archive")
    bundle = root / (version + ".aab")
    with zipfile.ZipFile(path) as archive:
        metadata = json.loads(archive.read("misturix-release.json"))
        bundle.write_bytes(archive.read("misturix-release.aab"))
    require(metadata["version_name"] == version and metadata["sha256"] == digest(bundle)
            and metadata["signature_verified"], "Release metadata mismatch")
    verification = subprocess.run(["jarsigner", "-verify", str(bundle)], capture_output=True)
    require(verification.returncode == 0, "JAR signature verification failed")
    pack = bundle.with_suffix(".zip")
    prefix = "assetPackInstallTime/assets/"
    with zipfile.ZipFile(bundle) as source, zipfile.ZipFile(pack, "w") as target:
        for name in source.namelist():
            if name.startswith(prefix) and not name.endswith("/"):
                target.writestr(name[len(prefix):], source.read(name))
        require("scripts/domain/shopping_session.gdc" in target.namelist(), "Missing game code")
    return pack, dict(version=version, archive_sha256=expected, aab_sha256=digest(bundle),
                      certificate_sha256=metadata["certificate_sha256"])


def snapshot(folder):
    return {p.name: digest(p) for p in sorted(folder.iterdir()) if p.is_file()}


def trial(args, root):
    old, before = mountable_pack(root, args.before_archive, "0.18.0", BEFORE)
    new, after = mountable_pack(root, args.after_archive, "0.19.1", AFTER)
    require(before["certificate_sha256"] == after["certificate_sha256"], "Signer mismatch")
    project = shutil.copytree(Path(__file__).parent / "fixtures/maintenance", root / "runner")
    (project / "project.godot").write_text('config_version=5\n[application]\nconfig/name="ToolkitMaintenanceTrial"\n')
    for path, dest, sha in [
        ("tools/apk_upgrade_probe.gd", "upgrade.gd",
         "55e69445c8d5b4f1d93b48a463ed4dd1c29e286d0be1d52fb08b1ae43e092b6a"),
        ("tests/fixtures/yard_rescue_fixture.gd", "tests/fixtures/yard_rescue_fixture.gd",
         "90d1fc1757778ab557dfef9eeda6297e630620fe0aebd12785983cfeda541be4"),
    ]:
        helper = project / dest
        helper.parent.mkdir(parents=True, exist_ok=True)
        helper.write_bytes(subprocess.check_output(["git", "-C", args.game_repo, "show", PATCH + ":" + path]))
        require(digest(helper) == sha, "Unexpected test helper")

    engine = godot_binary()
    require(engine, "Set GODOT_BIN to a compatible Godot binary")

    def run(script, pack, *params):
        command = [engine, "--headless", "--path", project, "-s", script,
                   "--quit-after", "200", "--", pack, *params]
        process = subprocess.run(command, capture_output=True, text=True, timeout=60)
        require(process.returncode == 0 and "ERROR:" not in process.stderr,
                f"{script} failed: {process.stderr[:500]}")
        return process.stdout.splitlines()

    for pack, info, blocked in [(old, before, False), (new, after, True)]:
        results = [json.loads(line) for line in run("traffic.gd", pack) if line.startswith("{")]
        require(results == [
            dict(closed=True, preview=not blocked, accepted=not blocked, unchanged=blocked),
            dict(closed=False, preview=True, accepted=True, unchanged=False)
        ], "Unexpected traffic regression or open control")
        info["traffic"] = results

    def inspect(pack, folder, mode="load"):
        rows = [json.loads(line[8:]) for line in run("profile.gd", pack, mode, folder)
                if line.startswith("PROFILE ")]
        require(len(rows) == 1, "Missing or ambiguous profile result")
        return rows[0]

    source = root / "source"
    source.mkdir()
    lines = run("profile.gd", old, "source", source, f"--directory={source}",
                "--stage=source", "--run-id=trial09")
    require(any(line.startswith("UPGRADE_QA trial09 source ") for line in lines), "Seed failed")
    original = json.loads((source / "upgrade-expectation.json").read_text())
    original.pop("run_id")
    original["opened"] = True
    profile = original["profile"]
    require(profile["schema"] == 8 and profile["revision"] == 1
            and profile["economy"]["coins"] == 23 and profile["economy"]["inventory"]
            and original["state"]["moves_left"] == 17, "Unexpected source fixture")
    backup = root / "backup"
    backup.mkdir()
    for item in source.iterdir():
        shutil.copyfile(item, backup / item.name).chmod(0o400)
    hashes = snapshot(backup)
    require(hashes == snapshot(source) and inspect(old, source) == original, "Source mismatch")

    def restore(name):
        folder = shutil.copytree(backup, root / name, copy_function=shutil.copyfile)
        require(snapshot(folder) == hashes, "Backup copy changed")
        return folder

    working = restore("upgrade")
    # Simulate an interrupted archive write before committing the migration.
    obstacle = working / (ARCHIVE + ".tmp")
    obstacle.mkdir()
    failed = inspect(new, working)
    require(failed == dict(opened=False, reason="save") and snapshot(working) == hashes, f"Unsafe migration: {failed.keys()}")
    obstacle.rmdir()
    expected = dict(original, profile=dict(profile, schema=9, revision=2,
                    last_operation_id="profile-migration:2",
                    rewards=dict(date="", objectives=[], receipt={}, version=1)))
    retry = inspect(new, working, "retry")
    require(retry == dict(expected, retry=[True, False, "stale_revision"], stable=True),
            "Unexpected migration or replayed source operation")
    require(digest(working / ARCHIVE) == hashes["progress.json"], "Legacy archive changed")
    for _ in range(2):
        require(inspect(new, working) == expected, "Unstable migration")
    advanced = inspect(new, working, "advance")
    require(advanced.pop("move") == [True, True] and advanced.pop("stable")
            and advanced.pop("retry") == [True, False, "duplicate"]
            and advanced["state"]["moves_left"] == 16 and inspect(new, working) == advanced,
            "Next action failed to persist exactly once")
    downgrade = shutil.copytree(working, root / "downgrade")
    upgraded = snapshot(downgrade)
    require(inspect(old, downgrade) == dict(opened=False, reason="load")
            and snapshot(downgrade) == upgraded, "Unsafe downgrade")
    require(snapshot(backup) == hashes and inspect(old, restore("recovery")) == original,
            "Recovery mismatch")
    return dict(godot=subprocess.check_output([engine, "--version"], text=True).strip(),
                runtime="headless desktop, mounted AAB assets", before=before, after=after,
                backup_sha256=hashes, migration_write_block=failed["reason"],
                schema=[8, 9], reloads=2, moves_left=[17, 16], old_retry="stale_revision",
                new_retry="duplicate", downgrade="refused unchanged", restore="matched")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("game-repo", "before-archive", "after-archive"):
        parser.add_argument("--" + name, type=Path, required=True)
    options = parser.parse_args()
    with tempfile.TemporaryDirectory() as temporary:
        print(json.dumps(trial(options, Path(temporary).resolve()), indent=2))
