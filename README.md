# Game Development Agent Toolkit

An open-source toolkit for AI-assisted game development with Godot. Give coding agents reusable skills, interactive development environments and deterministic validation tools for building, testing and inspecting games.

[Getting started](docs/getting-started.md) · [Universal agent prompt](docs/agents/generic.md) · [Agent compatibility](docs/compatibility.md)

The [development harness](docs/vision.md) brings project memory, experiments and validation together from the first design decision through maintenance. See [current coverage and limits](docs/coverage.md), the [roadmap](docs/planning/roadmap.md) and the [evaluation matrix](docs/eval-matrix.md).

For a complete short run, try [Dispatch](docs/dispatch.md). To observe player choices without the deadline, use the [Parcel Room playtest](docs/parcel-room.md#run-the-observation-sessions). Compare two movement profiles, then try the same interaction with sound on and off in the [Field Survey playtest](docs/response.md#run-a-movement-and-audio-playtest). These experiments run from the checkout and stay outside installed games.

Try the [three-day market](docs/systems.md) to compare spending strategies or [district deliveries](docs/parcel-room.md#variable-deliveries) to plan routes with limited charges. Use the [Web release rehearsal](docs/shipping.md) to investigate slow frames, stale builds and recovery.

**New in 0.10.0** · [Resume a game that predates the toolkit](docs/project-memory.md). The agent checks the current implementation against project decisions, reviews changes before finishing and asks about unexplained conflicts. [Upgrade with the new installer](docs/getting-started.md#adopt-or-upgrade-a-game) and see the [release checks and limitations](evidence/0.10.0.md).

## Work on a Godot game

Start with the task at hand. The [development workflow](docs/creator-workflow.md) includes examples for planning features, investigating regressions, reviewing assets and preparing a build.

| What are you working on? | Where to start |
| --- | --- |
| An existing project | [Adopt the toolkit](#adopt-or-update) and connect the game's own scenes, tests and export settings. |
| A playable build | Try [`$game-dev playtest`](docs/agents/codex.md#conduct-a-playtest) in Codex CLI for a guided interview, one question at a time. |
| A mechanic to test | Ask for the smallest playable test and what to observe. In Codex CLI try [`$game-dev prototype`](docs/agents/codex.md#plan-a-playable-prototype) followed by your idea. |
| A feature or milestone | Use [game-planner](skills/game-planner/SKILL.md) to compare scope, dependencies and risk against the current design and playtest results. |
| Saves, economy, NPCs or procedural levels | Try the [Godot system studies](docs/systems.md) and reproduce a decision using synthetic data. |
| A bug or a change in game feel | [Measure a recording](#work-from-a-gameplay-video), reproduce the behavior in a lab and [check the production scene](docs/validation.md). |
| Art, animation or UI | Check the [approved references](skills/game-asset-development/references/visual-memory.md) and inspect changes in the [Developer Hub](#project-commands). |
| Finishing a session | Use [`$game-dev handoff`](docs/agents/codex.md#hand-off-a-session) in Codex CLI to update decisions, evidence and the next check in the game’s own records. |
| Returning after a break | Use [these session prompts](docs/project-memory.md) to recover decisions, local edits and test results, including in games created before the toolkit. The Codex profile includes [`$game-dev resume`](docs/agents/codex.md#resume-a-game-with-a-shortcut). |
| A new project | [Start from a brief](#quick-start-with-a-coding-agent) or try a [guided first game](docs/first-game.md). |

For example, in a game with the toolkit installed, open the repository and ask your agent to investigate.

> Read AGENTS.md and the current milestone. Players miss the scan action even though the input tests pass. Compare the latest playtest with the current HUD. Recommend one change, identify what could regress and tell me how to verify it. Leave the project unchanged.

## Quick start with a coding agent

On macOS or Linux with Git, Python 3 and Godot 4, open a coding agent with terminal access in the folder where you keep your games. Replace `my-game` with your game's folder name and paste this prompt.

```text
Create a new minimal Godot game in ./my-game. Resolve that path from my current
directory before changing folders. If the destination is occupied, ask me for
another path.

Use the Game Development Agent Toolkit from
https://github.com/woliveiras/game-dev-agent-toolkit.git. Reuse its checkout if
available, or clone it outside the game. From the checkout, read
skills/setup-game/SKILL.md. Run bin/setup-game init --path "<game directory>"
--dry-run using the full destination path. If it reports a conflict, show me
the path and stop. Otherwise repeat without --dry-run. Keep setup local.

From the new game directory, read AGENTS.md and run `./game-dev doctor`
and `./game-dev quality-gate`.
Summarize the check results, including anything skipped or blocked. Give me the
path to project.godot and the command to open the Developer Hub.
```

## Install from this checkout

On macOS or Linux, use a Python 3 interpreter and a Godot 4 editor with GDScript. The installer uses only the Python standard library. The live skill evaluations use Codex. Other agents can read the project instructions directly. GUI capture needs a functioning graphics session. A release export needs the export templates for the editor and target you use.

```sh
bin/setup-game install --dry-run
bin/setup-game install
setup-game doctor
```

The installer links `setup-game` into `$HOME/.local/bin` and the five universal skills into `$HOME/.agents/skills`. Keep the checkout in place. If you already have another personal command directory on PATH, use `bin/setup-game install --bin-dir "$MY_BIN_DIR"`. You can also call `bin/setup-game` directly from the checkout. The installer reports collisions before linking. It leaves shell profiles and agent settings alone.

## Start a game

```sh
mkdir my-game && cd my-game
setup-game init
./game-dev doctor
```

The directory supplies the project name. You can also run `setup-game init --name "Signal Field" --path "./Signal Field"`. The default player scene is an empty Node2D. Open `project.godot` to build your game. For a populated example, run `setup-game init --demo --path "./Field Survey Demo"` in a separate directory. Run `./game-dev playground hub` to open the development tools directly.

Open the game folder in your coding agent. Ask it to read `AGENTS.md` and the relevant `SKILL.md` before working. Try asking the agent to add movement, attack and defeat animations to a character. The project instructions require the asset skill. It checks existing resources, defines the character's contract, exercises the actual character scene in the Animation Lab and Gameplay Gym, captures evidence and tests the production integration. The project decides which animations and states belong to each entity.

### Choose project instructions

The default installs `AGENTS.md` and five project skills. For Codex, use `setup-game init --agent codex` to include [resume, prototype, playtest and handoff](docs/agents/codex.md) automatically. To share a game, repeat the optional profile flag, for example `setup-game init --agent codex --agent claude`. Codex, Cursor and OpenCode share the root file. Claude Code, Gemini CLI and Copilot get a short pointer in their respective instruction files. Profiles configure files only. Keep the shared skills and manifest under version control.

For a managed game, use `setup-game agents list`, preview `setup-game agents add claude gemini --dry-run`, then repeat without `--dry-run`. Run `setup-game agents doctor` to check the files. See the [upgrade walkthrough](docs/getting-started.md#adopt-or-upgrade-a-game) for older games.

## Adopt or update

From the root of an existing Godot game, run:

```sh
setup-game init --existing --dry-run
setup-game init --existing
setup-game validate
```

The setup keeps the game's settings, main scene, existing README and export presets. It appends a delimited section to project instructions and ignore rules. Adoption installs empty galleries. If you explicitly include `--demo` during adoption, the example lives under `playgrounds/demo/` and stays outside the production export. Register the game's own assets, screens and test cases and set its production roots and export preset in `tools/validation.json`. A populated game can immediately surface missing coverage. Updates remember your original choice. Games initialized before 0.2.0 retain their demonstration and local edits.

To take a newer toolkit revision, update this checkout, then run `setup-game update --dry-run` and `setup-game update` in the game. The installer records hashes, versions and ownership in `.game-dev/manifest.json`. An untouched managed file can be upgraded. A local edit survives when the upstream file is unchanged. If both sides changed, setup lists the conflicting paths before writing. Compare the project file with its source in this checkout and merge the desired upstream changes locally. Run `setup-game update --accept-merged PATH --dry-run` to preview, then repeat without `--dry-run` to keep that exact merged file and acknowledge the new upstream revision. Repeat the flag for each resolved path. A retired template file stays in the game and is released from management. Commit the manifest, project-local skills and the game's own edits together.

## Work from a gameplay video

The `game-video-reference` skill can analyze an excerpt, implement an original behavior from selected observations, or compare timing with a running Godot scene. In the game directory, ask your agent to read `.agents/skills/game-video-reference/SKILL.md` if it does not discover skills automatically. For example:

> Study seconds 12–14 of ../reference.mp4. Measure the pause before the camera follows the character. Separate visible events from guesses about the controller. Leave gameplay unchanged.

Install FFmpeg and FFprobe for video files. PNG sequence capture needs a graphical Godot session. See the [video guide](skills/game-video-reference/references/video.md) for a reproducible demo, agent prompts, measurement limits, audio, tracking and CI checks.

## Project commands

| Task | Command inside the game |
| --- | --- |
| Inspect installed tools | `setup-game doctor` or `./game-dev doctor` |
| Browse assets, animation, UI, screens and mechanics | `./game-dev playground hub` |
| Open an individual lab | `./game-dev playground animations` |
| Check technical asset properties or UI coverage | `./game-dev validate-assets` or `./game-dev validate-ui` |
| Test components and integration | `./game-dev test` |
| Capture candidates and compare pixels | `./game-dev screenshots` and `./game-dev test-visual` |
| Sample reference footage | `./game-dev video analyze ../clip.mp4 --start 0 --end 2` |
| Record a running scenario | `./game-dev capture-sequence --case courier-move --duration 2 --fps 30` (demo) |
| Measure temporal differences | `./game-dev video compare --reference DIR --candidate DIR` |
| Run all eight gates | `./game-dev quality-gate` or `setup-game validate` |
| Inspect available arguments | `setup-game --help` and `./game-dev --help` |

Games discover the editor through `GODOT_BIN`, PATH or the conventional macOS application bundle. To use a different installation, set `GODOT_BIN` to its executable. Each project includes an English `AGENTS.md`, the skills in `.agents/skills/`, the catalog in `playgrounds/catalog.json` and a production export preset for the starter. For CI, configure the editor, rendering environment and export templates, then invoke the same project commands used locally. Keep report and image files as artifacts even when a command exits nonzero.

For a GitHub-hosted game repository, an [example manual CI workflow](examples/ci/game-validation.yml) runs the project command and retains its evidence on failure or review. To use it, copy it into the game's `.github/workflows/` and select a runner with Godot, matching export templates and a graphics session. The example uses a self-hosted runner labeled `godot`. [Checkout action](https://github.com/actions/checkout) · [Artifact upload action](https://github.com/actions/upload-artifact)

## Maintain the toolkit

For the research and design behind the development workflow, see the [workspace review](docs/planning/workspace-review.md) and [continuity plan](docs/planning/continuity-plan.md). The development guide describes the current implementation.

For bug reports, changes and pull requests, see the [contribution guide](CONTRIBUTING.md). The [Code of Conduct](CODE_OF_CONDUCT.md) covers participation and private reporting.

Run the deterministic tests from the checkout with `python3 -m unittest discover -s tests -v`. Run the rendered and release checks on an initialized game. Run the separate skill eval suite when changing agent behavior. Model-backed evals execute in disposable workspaces and are separate from the game's runtime.

- [Runnable example and project commands](template/README.md)
- [Register assets, components and labs](template/playgrounds/README.md)
- [Validation, visual review and export](docs/validation.md)
- [Video measurements and verification](evidence/video-reference.md)
- [Skill evals and pilots](docs/evals.md) · [Codex coverage results](evidence/codex-coverage.md)
- [Architecture and framework decisions](docs/architecture.md)
- [Observed local tools](docs/discovery.md)
- [Verification results, exported pack and screenshots](evidence/README.md)

## License

The toolkit is released under the [MIT License](LICENSE). You can use it in commercial or open-source games and choose a license for your own work. When redistributing copies or substantial portions of the toolkit, include its copyright and permission notice.
