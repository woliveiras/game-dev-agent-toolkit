# Validating a Godot game

Run these commands in the generated project. CI can invoke the same project-local executable. Set `GODOT_BIN` to an editor executable if it is outside the search path. The default executable discovery also recognizes the standard macOS app location.

| Command | What it exercises |
| --- | --- |
| `./game-dev doctor` | Read the detected editor and Python versions |
| `./game-dev validate-assets` | Asset contracts, imports, metadata and catalog coverage |
| `./game-dev validate-ui` | Catalog coverage, component tests and smoke checks that apply every story to its real component |
| `./game-dev test-unit` / `test-integration` / `test` | Named native Godot suites |
| `./game-dev health` | Import and smoke tests for the running project and its permanent playgrounds |
| `./game-dev screenshots --case health-critical` | Capture one candidate in a real window |
| `./game-dev test-visual` | Capture and compare all registered fixtures |
| `./game-dev production` | Export a release, inspect its PCK and load production resources from that pack |
| `./game-dev review` | Inspect recorded human decisions and source digests |
| `./game-dev quality-gate` or `./game-dev validate` | Run all eight gates |
| `./game-dev playground ui --fixture health:critical` | Open the interactive gallery at a specific state |

The eight gate records in `.game-dev/reports/latest.json` contain the checked items, duration, status and relative evidence paths. Godot logs and an immutable copy of each engine-backed run's report live in a sibling `run-*` directory. Engine errors and timed-out processes fail the check. A host that prevents Godot from writing its own user-data directory or editor settings blocks the affected gate. For an executed suite, the native test runner must print exactly one `HARNESS_CHECKS N` line and exit successfully after at least one assertion. Change the per-process time limit with `--timeout SECONDS`. Interactive playgrounds stay open until closed.

| Overall status | Exit | Meaning |
| --- | --- | --- |
| PASS | 0 | All selected checks completed successfully |
| FAIL | 1 | At least one check found an error |
| BLOCKED | 2 | A prerequisite is unavailable |
| PENDING_REVIEW | 3 | The checks produced work awaiting a human decision |
| SKIPPED | 0 when all selected gates skip | Outside the command, or no applicable content or suite |

A capture-only job can complete successfully with the visual comparison gate marked SKIPPED. Automation should test both the command and its selected gates when interpreting a report.

## Headless checks in a restricted macOS terminal

Run `./game-dev quality-gate` directly from the game. In a Codex Seatbelt sandbox each headless Godot process uses a temporary home under the run directory. Editor settings and user data disappear after that process. Use explicit synthetic fixtures for tests that need to share state. The export step can read matching templates from the original home. Overriding HOME manually may hide those templates and block production inspection.

In this sandbox with networking disabled, Godot can report a failed system certificate lookup at startup even on a successful offline import. The raw log retains the diagnostic. Only the exact macOS `get_system_ca_certificates` diagnostic with a zero process exit is excluded from error classification. Other errors, nonzero exits and missing assertions still fail. These checks do not verify networking or certificate trust.

For a managed game, preview `setup-game update --dry-run` with the updated toolkit, review the changes and apply `setup-game update` before retrying. Inspect the first import log and the status of each gate in the report. An unavailable export template requires the matching editor templates, even when import and tests succeed.

## Starting from an empty game

The health gate launches the real main scene, hub and registered labs. Playground coverage scans the configured asset and UI directories, including when their catalogs are still empty. A new sprite without a catalog entry or a reusable component without stories fails coverage. With no assets, tests, visual fixtures or reviews to evaluate, the corresponding gate reports SKIPPED with its reason. Registering a UI story automatically adds a visual case.

In the minimal profile, component tests exercise the registered stories on the real controls. To add project assertions, create `tests/unit.gd` or `tests/integration.gd` extending `RefCounted`. Implement `func run(tree: SceneTree, assertion: Callable) -> void`, exercise the production behavior, and call `assertion.call(condition, "Expected behavior")`. A present suite must execute at least one assertion. The demo profile also includes tests specific to the field survey. Named capture commands below use the demo's fixture IDs.

## Project contracts

Configure the asset, UI component, production and development directories in `tools/validation.json`. Use project-relative paths. New reusable media under `asset_roots` must be registered by source path in `playgrounds/catalog.json`. A component scene under `component_roots` needs at least one story. Set an entry's optional `required_states` to the story IDs required by its contract. Use an explicit `license_allowlist` to enforce the project's license policy. Unknown licenses remain open human-review items.

Asset validation also executes Godot's `assets` suite against real imported resources. Extend the suites in `tests/run.gd` when adding a mechanic or state transition. Add an integration scenario for interactions across instances or scenes. The normal player entry point and the labs use the same production scenes.

A sprite clip can declare `min_distinct_poses` in its asset contract under `animations`. For example, the demo courier's `move` clip requires two poses. `validate-assets` reads every frame of the production `SpriteFrames` resource, crops the imported texture to its visible pixels and counts different RGBA images. Transparent padding, empty frames and repeated holds add no poses. A three-frame cycle containing two identical poses followed by a different one meets a minimum of two. Omit the field for clips without a pose-count requirement. Play the clip at normal speed in the Animation Lab to review timing and readability.

For a reviewed asset set `human_review` to an object containing `status: "approved"`, `reviewer` and the SHA-256 digest of its source in `sha256`. Replacement bytes reopen review. Store unresolved decisions as `"pending"`. For subjective changes beyond registered assets, add an item to the catalog's optional `reviews` list, for example `{"path":"res://ui/themes/field.tres","reason":"Palette change"}`. After an explicit decision, record the reviewer and the exact reviewed digest. Identify GitHub reviewers in reports and approval receipts by given name and handle, for example `Alex (@example)`. Listen to the audio and inspect animation motion when the change involves those qualities.

## Visual evidence and baseline approval

The visual policy defines the requested window size, renderer and capture cases. Each case names a real scene and a fixture. The scene's `apply_capture(case_id: String) -> bool` sets the deterministic state and rejects unknown fixtures. The runner seeds randomness, uses a fixed frame rate, freezes the scene and waits for post-draw signals before reading the viewport. UI and screen stories also become visual cases on registration. A frame sequence can be captured by registering consecutive frame fixtures and running `screenshots`. For example, use `courier:move:0` and `courier:move:1` for the two movement frames.

Capturing requires a working graphical session or a virtual display with the configured renderer. On macOS the harness checks how many active displays CoreGraphics exposes to the calling process. A sandboxed terminal may have none even while the desktop is visible. You can still set `GAME_DEV_NO_DISPLAY=1` explicitly on a headless worker.

If the process has no display, `screenshots`, `test-visual` and `capture-sequence` return BLOCKED (exit 2) before starting Godot for capture. The full quality gate continues its other checks. Existing images remain on disk and belong to previous runs. Check the current exit status and report before relying on them. A sequence prints its result directly and does not replace the gate report.

To finish a blocked review, use a trusted game revision in a graphical session with display access. From the game root, repeat the original command with the same case and parameters. For example, in Field Survey run `./game-dev screenshots --case courier-move` for one image or `./game-dev capture-sequence --case courier-move --duration 1 --fps 3` for three frames. Rerun `./game-dev quality-gate` there for an updated full report. No permission change or automatic approval is performed by the toolkit.

Headless checks can still decode and compare existing images. Keep fonts, viewport, seed, input state and renderer stable. The profile includes the actual viewport dimensions, platform, engine, adapter and rendering method. A new combination creates a separate set of candidates.

1. Run `./game-dev screenshots --case health-critical`. Open the PNG under `.game-dev/visual/<profile>/actual/` and inspect the component and its state. The adjacent JSON contains the fixture, environment and candidate SHA-256.
2. Run `./game-dev test-visual --case health-critical`. An unreviewed candidate is PENDING_REVIEW. With an approved reference the report links the baseline, candidate and diff. Magenta pixels mark differences. A dimension change always fails.
3. After the reviewer approves the exact candidate, run `./game-dev approve-baseline --case health-critical --reviewer "Alex (@example)" --sha256 REVIEWED_DIGEST`. Commit the PNG and JSON receipt under `tests/visual/baseline/<profile>/`.
4. Run `./game-dev test-visual --case health-critical` again. The gate checks the receipt and compares decoded RGBA pixels. Every comparison writes a diff under `.game-dev/visual/<profile>/diff/`.

The default tolerance is exact pixels inside a matching profile. Valid tolerances are integer `channel_tolerance` from 0 to 255 and `max_changed_ratio` from 0 to 1. Record a rationale in the visual policy and review tolerance changes independently of a failing candidate. Changing the fixture associated with a baseline requires a fresh approval.

## Release isolation

The generated Web preset excludes playgrounds, tests, tools, instructions, evidence and project-local skills. Use matching export templates for the editor running the export. For another production preset use `./game-dev production --preset "My release" --export-filename game.x86_64` or edit the corresponding fields in `tools/validation.json`. Use a target that produces an external PCK for this inspector. Targets producing only a bundle, embedded pack or signed package need a target-specific inspector and are reported as BLOCKED. The temporary release is local and is deleted after inspection.

The gate resolves main-scene and autoload dependencies with Godot, audits the configured production roots, exports with the selected real preset, and mounts the resulting PCK in a separate engine process. It walks the packed paths, checks required resources and imported assets, and instantiates the main scene. The report retains the pack digest and file inventory. Extend the integration tests to exercise runtime-computed resource paths used by your game. Run target-specific input, performance and platform tests separately.

## Toolkit regression tests

From the toolkit checkout run `python3 -m unittest discover -s tests -p test_gates.py -v`. Set `GAME_DEV_TEST_EXPORT=1` and `GAME_DEV_TEST_GRAPHICS=1` to run the real export and screenshot regression tests on a suitable host. The tests change only temporary games. They simulate missing resources, missing stories, unregistered assets, improper dependencies, missing test discovery, missing displays, changed review bytes, leaked exported content, and deliberate visible regressions.

## Asset family review

For visual work, keep a direction, an approved reference, identity constraints and comparison criteria alongside each family's edit history. The optional `art_record` property on a catalog asset links an exact version in a game-owned JSON document below `res://docs/`. See `.agents/skills/game-asset-development/references/visual-memory.md` in the installed game for the format and example.

Run `./game-dev review`. A stale parent digest, changed or unavailable source, pending selection, missing brief or prompt, or circular ancestry requires review. Unsafe paths and invalid record structures can fail the command. An unrelated rejected experiment does not prevent using the approved version. The original runtime hash, license and provenance checks still apply to every asset. The review cannot establish artistic quality, prompt accuracy or permission to publish.

## Keep the inspected build

From an installed game with a Web preset and matching export templates, choose a new directory outside the game. Paths are relative to the project root.

```sh
./game-dev candidate --output ../candidate-A --revision "$REVISION" --game-version "$GAME_VERSION"
./game-dev verify-candidate --manifest ../candidate-A/manifest.json --sha256 "$PAYLOAD_SHA256"
```

Record the printed payload SHA-256 independently. The optional digest pins file names, sizes and bytes. Without it verification only checks internal consistency. Keep the manifest outside the served `payload/` directory. Record any dirty files, custom template fingerprint, public flags, license review, target smoke evidence and authorization separately. This command runs the production inspection only. Run the full quality gate as well. A valid package does not authorize distribution. The original `production` command still deletes the temporary export.

## Score a performance comparison

Run `./game-dev frame-budget --policy policy.json --baseline a0.json a1.json a2.json --candidate b0.json b1.json b2.json` in the installed game. Each file describes one run. Match the baseline identity and target array exactly in the policy. Choose the policy before examining candidate results. Use the same input sequence, output state, renderer, hardware, runtime, warm-up, sample count and units. Do not mix simulation costs with browser frame intervals.

A minimal input example for testing the format follows. Real measurements need representative samples and repeated runs.

```json
{"identity":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","target":["device","OS","browser","engine","viewport","JS heap bytes"],"scenario":"room 1, seed 42, Enter","warmup":120,"run":0,"lost":false,"frames_ms":[16.7,16.6,16.7],"memory_bytes":[800000,810000]}
```

```json
{"baseline":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","target":["device","OS","browser","engine","viewport","JS heap bytes"],"runs":1,"samples":3,"p95_ms":35,"peak_bytes":536870912,"noise_ms":8}
```

Run numbers start at zero. Optional `hud` hashes must match across samples. Percentiles use linear interpolation at fraction times (count minus one). The report includes per-run peak and memory change. Each candidate run must satisfy absolute p95 and peak memory budgets and stay within the allowed p95 increase over its paired baseline. Exit 0 means pass, 1 means measured regression or budget violation, 2 means incomplete or incompatible evidence. A positive memory delta alone does not establish a leak.

### First import with generated translations

On a clean checkout Godot may read configured translations before it has imported their CSV. The gate runs one verification import only when the editor exited successfully, every error refers to a previously absent configured translation with a CSV source and the expected nonempty outputs now exist. Compare `import.log` and `import-verify.log` under the same report directory. A missing source, abort, timeout, unrelated diagnostic or failed verification remains a failure. Keep the original logs when reporting a cold start.

### Adopt a game with existing tests

Start from the game's instructions and current CI commands. Record which suites must run for this change. For example, a game with a standalone scene regression and a registered integration suite can use the following sequence from the game root. Replace the first command with the project's trusted invocation.

```sh
godot --headless --path . --import &&
godot --headless --path . --script tests/legacy.gd &&
./game-dev quality-gate --require-tests integration --preset "Trial Web" --export-filename index.html
```

Check the import log as well as the process exit code. For a targeted run use `./game-dev test --require-tests unit --require-tests integration`. Each flag requires assertions from that project's corresponding `tests/unit.gd` or `tests/integration.gd` through the harness interface above. Missing registration blocks the selected check (exit 2). A failed assertion fails it (exit 1). A command that omits the requested stage rejects the option. Gallery checks alone cannot meet this requirement. Without flags the minimal starter retains its optional stages.

On a skipped suite the report may list direct `tests/*.gd` scripts declaring SceneTree near the start. Treat these as leads only. This scan cannot identify every runner. The harness never invokes those scripts automatically. Keep their results alongside the gate report, including timeouts and skipped checks. Require both the existing command and the gate to succeed before accepting the change.

For a game with `src/` and `art/`, include both in `production_roots` and map `asset_roots` to the actual media directory in `tools/validation.json`. Review the catalog and register resources before claiming coverage. For an existing Web preset inspect the package first with `./game-dev production --preset "Trial Web" --export-filename index.html`. If blocked, confirm the preset name and matching templates. On a leak, inspect runtime dependencies, then exclude development-only folders such as `playgrounds/*`, `tools/*` and `tests/*` in the intended preset. Preserve unrelated filters. Repeat inspection and play the retained build on its target.
