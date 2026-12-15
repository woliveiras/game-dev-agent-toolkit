# Test a build, its delivery and its recovery

For a project with an installed toolkit start with [retaining the inspected build](validation.md#keep-the-inspected-build). The optional exercises here run from the toolkit checkout. They use a disposable Field Survey project. Never inject the slowdown into a live game.

## Reproduce the Web experiment

Use the Godot editor and matching Web templates, Python, an isolated environment with Playwright and Pillow, and Chrome. The installer and ordinary quality gate do not require browser automation. Set `GODOT_BIN` if needed. The browser scripts accept `--channel chromium` when using a Playwright Chromium installation.

```sh
python3 -m venv .game-dev/web-env
.game-dev/web-env/bin/python -m pip install playwright pillow
export WEB_PYTHON=.game-dev/web-env/bin/python
export TRIAL=.game-dev/reports/web-01
python3 evals/build_trial.py --out "$TRIAL"
"$WEB_PYTHON" evals/staging_trial.py "$TRIAL/good" "$TRIAL/slow" --out "$TRIAL/staging"
```

Choose unused output directories. The build script creates an unmodified demo, a copy with 42 ms of extra work per frame and a repair that removes it. Copy each printed identity into a trusted local record. Retain the package and its manifest together. Rebuilding can change bytes. The sample names are experimental conditions, not source-control revisions.

The staging script serves only the selected Web files under `/trial/` on loopback. A fresh browser opens the original and sends Enter. The test rejects a missing PCK before switching. It then switches to the second package, checks the responses and simulates a stale PCK by serving the first pack alongside the second loader. On detection it selects the previous directory, verifies its digest and repeats input in the returning browser context. Inspect `result.json` and both pairs of screenshots. This rehearsal has no hosted service, service worker, signing, accounts or real saves.

## Measure the repair

Declare the device and limits before scoring. The example uses an idle courier, seed 42, Enter and a fixed 960 × 640 browser viewport. The HUD should change from the search instruction to a distance hint and match across runs. Repeated input, level changes and mobile performance need their own workloads.

```sh
"$WEB_PYTHON" evals/web_trial.py "$TRIAL/good" "$TRIAL/slow" "$TRIAL/repaired" \
  --hardware "$HARDWARE" --out "$TRIAL/runs"
```

The runner alternates order over three repetitions. Each fresh page waits 120 browser frames before input and measures 600 animation frame intervals with JavaScript heap samples every 30 frames. Memory excludes some native and GPU allocations. The HUD hashes check the same visible response. They cannot establish internal tick parity. Keep the browser focused and avoid other loads on the machine.

Use the [budget format](validation.md#score-a-performance-comparison). Set `baseline` from the good manifest, `target` from the corresponding sample, `runs` to 3 and `samples` to 600. Use the predeclared limits. The study used 35 ms p95, 8 ms allowed increase and 536870912 bytes of JavaScript heap. These limits are illustrative.

```sh
python3 template/tools/gates.py frame-budget --policy "$TRIAL/policy.json" \
  --baseline "$TRIAL"/runs/good-*/sample.json --candidate "$TRIAL"/runs/slow-*/sample.json
python3 template/tools/gates.py frame-budget --policy "$TRIAL/policy.json" \
  --baseline "$TRIAL"/runs/good-*/sample.json --candidate "$TRIAL"/runs/repaired-*/sample.json
```

Expect a measured failure on the slow build. Inspect the violated metric before accepting the negative control. A blocked run is inconclusive. The repaired build should pass. Preserve the three reports, target, manifests, workload and remaining risks.

## Adapt the workflow to your own game

1. Choose a stable route with a known starting profile, controlled seed, actions, expected visible change and meaningful final state. Adapt the Field Survey browser entry, HUD region and input assertion. Include pause and resume where supported, restart, focus changes and exit. Confirm resources resolve under the intended hosting prefix and verify compression against the actual delivery configuration.
2. Keep fast source, import and unit checks in an unprivileged CI job. Pin the editor and templates. Key rebuildable caches by toolchain, dependencies and import settings. Run integration and rendered checks with the required display. Preserve pending reviews.
3. Build once on a trusted runner. Retain the payload, manifest and checks with a documented expiration and restricted access. Pass the approved digest separately. Reverify after transfer. Keep credentials and participant data out of artifacts. Use separate jobs for each target with the inspector appropriate for its format.
4. Stage the package. Verify bytes, browser or device input and an actual gameplay outcome with both fresh and returning profiles. Check listing, licenses, release notes, data compatibility and the recovery plan. Publish only after explicit authorization for the exact destination and operation.
5. For a live defect record the old artifact identity and failing action. Replay it against the fix and a nearby unaffected case. Upgrade a synthetic populated profile, reload twice and retry a reward. Restore a verified backup into a separate directory. Block an incompatible downgrade. See [the repair rehearsal](systems.md#rehearse-a-save-repair) and [handoff fields](../skills/game-docs/references/record.md#release-and-repair-handoff).

## Replay a historical repair

The [Misturix record](../evidence/0.9-maintenance.md) summarizes a private trial. For a public alternative, use the [save repair rehearsal](systems.md#rehearse-a-save-repair). This optional contributor trial requires access to the two original release ZIPs, a local Misturix Git checkout with the repaired release tag, Git, jarsigner and a Godot runtime compatible with the compiled assets. Use the original downloaded archives without unpacking or recompressing. If the artifacts expire, recover matching retained copies or report the replay as blocked.

```bash
python3 evals/maintenance_trial.py --game-repo "$MISTURIX_REPO" \
  --before-archive "$MISTURIX_0180_ZIP" --after-archive "$MISTURIX_0191_ZIP"
```

The runner pins both downloads and two test helpers, mounts the packaged scripts under desktop Godot and creates temporary synthetic profiles. It prints a JSON record on success. A changed artifact, unexpected move, incompatible migration or unsafe restore fails the run. For another game, derive the expected schema changes from its migration contract. Compare every unaffected field, exercise both sides of the defect and keep the original backup separate from every writable test copy.
