# Check a toolkit release locally

Use Git and Python 3.12 or newer for contributor packaging. This requirement concerns the rehearsal. Game installation still uses the Python standard library. Run from a trusted toolkit checkout, with a new output directory for each run. The check runs the extracted installer. Review the source before executing it.

## Package an existing release tag

Obtain the expected full source commit independently from the review record. For the historical **local** v0.10.0 rehearsal use the following command.

```sh
python3 scripts/distribution.py --tag v0.10.0 \
  --commit f7436dc31a34b82eaa56ed78d240f3b66d439f70 \
  --output .game-dev/reports/local-release
```

The check requires an annotated tag pointing to the expected commit, a matching VERSION and first changelog heading, executable launchers, a matching archive commit and the extracted CLI version. Git archives committed files only. Uncommitted changes stay outside the package. The tarball has a single versioned root folder.

Verify the delivered bytes against an independently trusted digest before unpacking. For example, on macOS, in the output directory run `shasum -a 256 -c game-dev-agent-toolkit-v0.10.0.tar.gz.sha256`. On Linux use `sha256sum -c` with the same filename. A checksum delivered alongside the archive detects accidental changes. It cannot authenticate the publisher. Use this exact archive for the matching checksum. A separately generated source archive may differ.

Extract into a new directory and follow [getting started](getting-started.md) from its root. Keep the old toolkit and a separate backup of your game until checks pass. No GitHub account, network access, signing credential or publication step is needed by the packaging script.

## Rehearse installation and rollback before tagging

Keep the source checkout at the reviewed commit. This command uses committed HEAD, including its installer and skills. It does not include work in progress.

```sh
python3 -m scripts.rehearse_distribution --previous v0.10.0 \
  --previous-commit f7436dc31a34b82eaa56ed78d240f3b66d439f70 \
  --preview v0.11.0-rc.1
```

The previous tag must exist locally. The script creates an unrelated temporary repository from HEAD and changes VERSION and the changelog there to exercise an actual version transition. Its synthetic tag, package and games disappear on exit. The preview digest identifies only that run. It is unsuitable for distribution. Repeat the real package check with the final annotated tag and independently reviewed commit before publishing.

The exercise checks clean minimal and demo installs with the Codex profile, project-local shortcuts, installed versions, an upgrade preserving local instructions and decisions, repeatability, rejection of a newer manifest and restoration from backup. An unexpected exit, mutation or mismatch stops the rehearsal. This does not start Godot or verify rendering.

For a real rollback keep the failed tree for diagnosis, restore the complete backup into a clean directory, use the matching old installer to run `setup-game agents doctor` in the game and repeat your project checks. Do not edit the manifest to force a downgrade. See [conflict recovery](getting-started.md#resolve-a-conflict).

## Read-only CI design

The [manual workflow example](../examples/ci/toolkit-distribution.yml) is inactive under `examples/`. It requires an authorized repository with the previous annotated tag already available to checkout and a runner with Git and Python 3.12+. A local tag alone is insufficient on a hosted runner. Dispatch only on reviewed code. The example uses read-only contents access, disables persisted checkout credentials and has no publishing or upload step. It does not expose a release token to pull requests.

Before a release, review the candidate archive and the entire history that would become reachable from the destination. Check private revisions, repository URLs, CI runs, personal paths and game-specific details. A clean archive does not establish that the Git history can be shared. Resolve any exposure separately with the owner before distributing history.

## Draft GitHub Release checklist

- Record the final tag, reviewed source commit, version, changelog link and packaged archive SHA-256. Link the checksum file to those exact bytes.
- Describe changes and tested upgrade paths, minimum tooling, supported workflows, evidence and known limitations.
- Give installation, migration and backup recovery instructions. Explain changes to managed files and user-owned content.
- Require explicit release authorization before pushing tags, creating a remote draft or uploading files. No rehearsal command performs these operations.
