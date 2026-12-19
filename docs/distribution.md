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
