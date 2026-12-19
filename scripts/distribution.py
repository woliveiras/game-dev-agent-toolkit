"""Build a source package from a reviewed annotated tag. No remote operations."""
import argparse
import hashlib
from pathlib import Path
import re
import subprocess
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parents[1]
LAUNCHERS = ("bin/setup-game", "template/game-dev")
NUMBER = r"(?:0|[1-9][0-9]*)"
TAG = rf"v{NUMBER}\.{NUMBER}\.{NUMBER}(?:-(?:beta|rc)\.{NUMBER})?"


def git(repo, *args):
    return subprocess.check_output(["git", *args], cwd=repo, text=True).strip()


def checksum(archive):
    return f"{hashlib.sha256(archive.read_bytes()).hexdigest()}  {archive.name}\n"


def package(repo, tag, commit, output):
    if not re.fullmatch(TAG, tag):
        raise ValueError("Expected vX.Y.Z with optional -beta.N or -rc.N")
    ref = "refs/tags/" + tag
    if git(repo, "cat-file", "-t", ref) != "tag":
        raise ValueError("An annotated tag is required")
    if git(repo, "rev-parse", ref + "^{commit}") != commit:
        raise ValueError("Tag does not match the reviewed commit")
    if git(repo, "show", commit + ":VERSION") != tag[1:]:
        raise ValueError("Tag disagrees with VERSION")
    headings = re.findall(r"^## (.+)$", git(repo, "show", commit + ":CHANGELOG.md"), re.M)
    if not headings or headings[0] != tag[1:]:
        raise ValueError("Missing or stale changelog heading")
    for path in LAUNCHERS:
        if not git(repo, "ls-tree", commit, "--", path).startswith("100755 blob "):
            raise ValueError(f"Missing executable {path}")
    name = "game-dev-agent-toolkit-" + tag
    archive = output.resolve() / (name + ".tar.gz")
    git(repo, "archive", "--format=tar.gz", "--prefix=" + name + "/", "-o", str(archive), commit)
    archive.with_suffix(".gz.sha256").write_text(checksum(archive))
    return archive


def extract(archive, target, commit):
    if archive.with_suffix(".gz.sha256").read_text() != checksum(archive):
        raise ValueError("Package checksum mismatch")
    with tarfile.open(archive, "r:gz") as source:
        if source.pax_headers.get("comment") != commit:
            raise ValueError("Archive source commit mismatch")
        if any(not (m.isfile() or m.isdir()) for m in source):
            raise ValueError("Expected only files and directories")
        target.mkdir()
        source.extractall(target, filter="data")
    return target / archive.name.removesuffix(".tar.gz")


def check_cli(kit, version):
    for path in LAUNCHERS:
        if not (kit / path).stat().st_mode & 0o100:
            raise ValueError(f"Lost executable mode for {path}")
    actual = subprocess.check_output([kit / "bin/setup-game", "--version"], cwd=kit, text=True)
    if actual.strip() != version:
        raise ValueError("Extracted CLI version mismatch")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag", required=True)
    parser.add_argument("--commit", required=True, help="Full reviewed commit ID")
    parser.add_argument("--output", type=Path, required=True, help="New directory")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        archive = package(ROOT, args.tag, args.commit, work)
        check_cli(extract(archive, work / "check", args.commit), args.tag[1:])
        args.output.mkdir(parents=True)
        for file in (archive, archive.with_suffix(".gz.sha256")):
            (args.output / file.name).write_bytes(file.read_bytes())
        print(checksum(archive), end="")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, tarfile.TarError, subprocess.CalledProcessError) as error:
        raise SystemExit(f"Distribution check failed: {error}")
