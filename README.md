# Game Development Agent Toolkit

An open-source toolkit for AI-assisted game development with Godot. Give coding agents reusable skills, interactive development environments and deterministic validation tools for building, testing and inspecting games.

[Setup guide](docs/getting-started.md) · [Copy a prompt](docs/prompts.md) · [Agent profiles](docs/compatibility.md) · [Capabilities and limits](docs/coverage.md)

## Choose where to start

Use macOS or Linux, Python 3 and a Godot 4 editor with GDScript. [Get the toolkit](docs/getting-started.md) and open a terminal in its root directory. Each path below starts there. No global installation is required.

### Start a game

Choose an unused folder next to the toolkit.

```sh
bin/setup-game init --path ../my-game
cd ../my-game
./game-dev doctor
./game-dev quality-gate
```

Open `project.godot` in Godot. The empty main scene is intentional. Some checks skip until you add content. Open **my-game** in your agent and try this request.

> Read AGENTS.md. Build an untimed workshop in the main scene. Right Arrow collects one part, Enter delivers a held part and R restarts. Show what changed with text. Prevent duplicate deliveries. Add tests for an empty delivery, a successful delivery and restart. Keep the Developer Hub separate. Run the relevant tests and explain what I can try with F5. Do not commit.

[Find a first idea](docs/first-game.md) or [plan a mechanic without editing files](docs/prompts.md#plan-one-experiment).

### Try a playable demo

```sh
bin/setup-game init --demo --path ../survey
cd ../survey
./game-dev test
```

Open the demo's `project.godot` and press **F5**. Move with WASD or the arrows and press Enter near the beacon. Run `./game-dev playground hub` separately to inspect the resources behind Field Survey. [Ask your agent to trace a UI component](docs/prompts.md#inspect-the-demo).

## Adopt or update

Back up your game and replace `../existing-game` with the folder containing `project.godot`. Preview **one** operation from the toolkit root.

| Game | Preview |
| --- | --- |
| First adoption | `bin/setup-game init --existing --path ../existing-game --dry-run` |
| Already has `.game-dev/manifest.json` | `bin/setup-game update --path ../existing-game --dry-run` |

Review the proposed changes before repeating without `--dry-run`. [Check versions, resolve conflicts and connect your own scenes and tests](docs/getting-started.md#adopt-or-upgrade-a-game). Then [recover decisions from the project](docs/prompts.md#return-to-an-existing-game).

## Work with a coding agent

The default installs project instructions and five shared skills. Use the [universal request](docs/agents/generic.md) in the game folder or choose a [profile](docs/compatibility.md). You can also use the project commands directly.

For the four shortcuts in **Codex CLI**, add `--agent codex` to the chosen `init` command, including its preview. For example, use `bin/setup-game init --agent codex --path ../my-game` for a new game. [Add the profile later](docs/getting-started.md#choose-a-workflow) if the game is already managed. For a game with the Codex profile from 0.10.0, [update the installed tools](docs/getting-started.md#update-a-managed-game) and reopen the project.

In Codex chat, select `$game-dev` and add a task. Try [`resume`](docs/agents/codex.md#resume-a-game-with-a-shortcut) to investigate, [`prototype`](docs/agents/codex.md#plan-a-playable-prototype) to plan, [`playtest`](docs/agents/codex.md#conduct-a-playtest) to interview a player or [`handoff`](docs/agents/codex.md#hand-off-a-session) to update project records. Only Codex CLI has live evaluation evidence.

## What the toolkit helps you do

| Task | What you can check |
| --- | --- |
| [Scope a feature](docs/creator-workflow.md) | Compare a proposed mechanic with the game's constraints and define a playable test. |
| [Resume development](docs/project-memory.md) | Compare approved decisions with implementation, local edits and the last checks. |
| [Keep art consistent](skills/game-asset-development/references/visual-memory.md) | Trace approved references, prompts and variations. Inspect real scenes in the labs. |
| [Investigate a regression](docs/validation.md) | Reproduce an input sequence, run tests and compare captures with reviewed baselines. |
| [Study gameplay footage](skills/game-video-reference/references/video.md) | Measure visible timing and compare it with a running scene. Video files require FFmpeg and FFprobe. |
| [Prepare a build](docs/creator-workflow.md#review-a-build) | Check export isolation and identify missing platform checks. Human playtests and publishing remain separate. |

## Install from this checkout

Optional personal links make `setup-game` available wherever your shell finds the selected bin directory. Preview with `bin/setup-game install --dry-run`. If the destinations look right, run `bin/setup-game install`. This links the launcher into `$HOME/.local/bin` and shared skills into `$HOME/.agents/skills`. Keep the checkout in place. Use `--bin-dir "$MY_BIN_DIR"` for another command directory. [Troubleshoot setup](docs/getting-started.md#troubleshooting).

## Project commands

| Task | Command inside the game |
| --- | --- |
| Inspect installed tools | `./game-dev doctor` |
| Browse assets, animation, UI, screens and mechanics | `./game-dev playground hub` |
| Open an individual lab | `./game-dev playground animations` |
| Check technical asset properties or UI coverage | `./game-dev validate-assets` or `./game-dev validate-ui` |
| Test components and integration | `./game-dev test` |
| Capture candidates and compare pixels | `./game-dev screenshots` and `./game-dev test-visual` |
| Sample reference footage | `./game-dev video analyze ../clip.mp4 --start 0 --end 2` |
| Record a running scenario | `./game-dev capture-sequence --case courier-move --duration 2 --fps 30` (demo) |
| Measure temporal differences | `./game-dev video compare --reference DIR --candidate DIR` |
| Run all eight gates | `./game-dev quality-gate` |
| Inspect available arguments | `./game-dev --help` |

Games discover the editor through `GODOT_BIN`, PATH or the conventional macOS application bundle. To use a different installation, set `GODOT_BIN` to its executable. Each project includes an English `AGENTS.md`, the skills in `.agents/skills/`, the catalog in `playgrounds/catalog.json` and a production export preset for the starter. For CI, configure the editor, rendering environment and export templates, then invoke the same project commands used locally. Keep report and image files as artifacts even when a command exits nonzero.

For a GitHub-hosted game repository, an [example manual CI workflow](examples/ci/game-validation.yml) runs the project command and retains its evidence on failure or review. To use it, copy it into the game's `.github/workflows/` and select a runner with Godot, matching export templates and a graphics session. The example uses a self-hosted runner labeled `godot`. [Checkout action](https://github.com/actions/checkout) · [Artifact upload action](https://github.com/actions/upload-artifact)

## Experiments in the toolkit checkout

These studies run from the toolkit repository and stay outside installed games. Try [Dispatch](docs/dispatch.md), [Parcel Room](docs/parcel-room.md), [movement and audio](docs/response.md), [economy and NPC decisions](docs/systems.md) or the [Web release rehearsal](docs/shipping.md).

## Maintain the toolkit

[Vision](docs/vision.md) · [Roadmap](docs/planning/roadmap.md) · [Evaluation matrix](docs/eval-matrix.md) · [0.11.0 release checks](evidence/0.11.0.md)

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
