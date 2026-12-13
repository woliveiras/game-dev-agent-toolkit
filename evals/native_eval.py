"""Native Godot evaluation in a disposable, write-confined game workspace."""

import difflib
from pathlib import Path
import re
import subprocess
import sys
import tempfile

from cases import ROOT, godot_binary


def install_demo(work):
    subprocess.run([ROOT / "bin/setup-game", "init", "--demo", "--path", work,
                    "--name", "Field survey"], check=True, capture_output=True, timeout=30)


def project_sources(work):
    sources = {}
    for path in sorted(work.rglob("*")):
        relative = path.relative_to(work)
        if (path.is_symlink() or any(name.startswith(".") for name in relative.parts)
                or path.suffix not in {".gd", ".tscn", ".tres", ".godot", ".json", ".cfg", ".md"}
                or not path.is_file()):
            continue
        sources[relative.as_posix()] = path.read_text()
    return sources


def record_changes(work, before, evidence):
    after = project_sources(work)
    with (evidence / "submission.patch").open("w") as patch:
        for path in sorted(before.keys() | after.keys()):
            old, new = before.get(path, ""), after.get(path, "")
            if old != new:
                delta = difflib.unified_diff(old.splitlines(keepends=True), new.splitlines(keepends=True),
                                             fromfile=f"a/{path}" if path in before else "/dev/null",
                                             tofile=f"b/{path}" if path in after else "/dev/null")
                for line in delta:
                    patch.write(line)
                    if not line.endswith("\n"):
                        patch.write("\n\\ No newline at end of file\n")
    return after


def sandbox_command(cli):
    return [cli, "sandbox", "-c", 'sandbox_mode="workspace-write"',
            "-c", "sandbox_workspace_write.network_access=false",
            "-c", "sandbox_workspace_write.exclude_tmpdir_env_var=true",
            "-c", "sandbox_workspace_write.exclude_slash_tmp=true", "--"]


def require_sandbox(cli):
    if not godot_binary():
        raise RuntimeError("Godot is required for the gameplay pilot.")
    with tempfile.TemporaryDirectory(prefix="pilot confinement ") as directory:
        work = Path(directory) / "game"
        work.mkdir()
        # A nonfunctional CLI or a configuration that grants parent writes cannot grade agent code.
        probe = ("from pathlib import Path\nPath('inside').touch()\n"
                 "try: Path('../outside').touch()\nexcept PermissionError: pass\n")
        test = subprocess.run([*sandbox_command(cli), sys.executable, "-c", probe],
                              cwd=work, capture_output=True, timeout=30)
        if test.returncode or not (work / "inside").exists() or (work.parent / "outside").exists():
            raise RuntimeError("A working, write-confined Codex sandbox is required for the native gameplay grader.")


def native(cli, work, evidence, label, args):
    # Set Godot's transient paths inside the sandbox, after Codex filters the parent environment.
    local = work / ".eval-state"
    local.mkdir(exist_ok=True)
    env = [f"TMPDIR={local}", f"HOME={local}", f"CFFIXED_USER_HOME={local}", f"XDG_DATA_HOME={local / 'data'}",
           f"XDG_CACHE_HOME={local / 'cache'}", f"XDG_CONFIG_HOME={local / 'config'}"]
    proc = subprocess.run([*sandbox_command(cli), "env", *env, godot_binary(), "--headless", "--path", str(work),
                           "--log-file", str(local / "godot.log"), *args], cwd=work,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=90)
    (evidence / f"{label}.log").write_text(proc.stdout)
    # This host's macOS keychain is unavailable in the network-disabled sandbox.
    output = re.sub(r'ERROR: Condition "ret != noErr" is true\. Returning: ""\n\s+at: '
                    r'get_system_ca_certificates \(platform/macos/os_macos\.mm:\d+\)\n', '', proc.stdout)
    clean = "ERROR:" not in output
    return proc.returncode, clean, output


def suite_passed(code, clean, output):
    return code == 0 and clean and len(re.findall(r"^HARNESS_CHECKS [1-9]\d*$", output, re.MULTILINE)) == 1


def assertion_failure(code, clean, text):
    return (code == 1 and clean and bool(re.search(r"^FAIL  \S", text, re.MULTILINE))
            and len(re.findall(r"^HARNESS_CHECKS [1-9]\d*$", text, re.MULTILINE)) == 1)
