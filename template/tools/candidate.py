"""Retain the inspected export and check its complete delivery inventory."""
import hashlib
import json
from pathlib import Path
import shutil


def inventory(folder):
    if folder.is_symlink() or not folder.is_dir():
        raise ValueError("Missing or redirected payload")
    rows = []
    for path in sorted(folder.rglob("*")):
        if path.is_symlink() or not (path.is_file() or path.is_dir()):
            raise ValueError("Unexpected payload entry")
        if path.is_file():
            digest = hashlib.sha256()
            with path.open("rb") as stream:
                for block in iter(lambda: stream.read(1024*1024), b""):
                    digest.update(block)
            rows.append({"name": path.relative_to(folder).as_posix(), "bytes": path.stat().st_size,
                         "sha256": digest.hexdigest()})
    if not rows:
        raise ValueError("Empty payload")
    return rows


def identity(rows):
    return hashlib.sha256(json.dumps(rows, sort_keys=True, separators=(",",":")).encode()).hexdigest()


def verify(manifest, expected=None):
    if manifest.is_symlink() or manifest.parent.is_symlink():
        raise ValueError("Redirected manifest")
    data = json.loads(manifest.read_text())
    rows = inventory(manifest.parent/"payload")
    if (not isinstance(data, dict) or data.get("schema") != 1 or data.get("files") != rows
            or data.get("identity") != identity(rows) or expected is not None and expected != identity(rows)
            or data.get("entry") not in [r["name"] for r in rows if r["bytes"]]):
        raise ValueError("Candidate identity or inventory mismatch")
    return data


def retain(source, destination, project, metadata):
    destination = destination.absolute()
    if (destination.exists() or destination.is_symlink() or not destination.parent.is_dir()
            or destination.parent.is_symlink() or destination.resolve().is_relative_to(project.resolve())
            or destination.resolve().is_relative_to(source.resolve())):
        raise ValueError("Choose a new candidate directory outside the project under an existing directory")
    rows = inventory(source)
    destination.mkdir()
    try:
        shutil.copytree(source, destination/"payload")
        manifest = destination/"manifest.json"
        manifest.write_text(json.dumps({**metadata, "schema":1, "identity":identity(rows), "files":rows}, indent=2))
        verify(manifest)
        return manifest
    except Exception:
        shutil.rmtree(destination)
        raise
