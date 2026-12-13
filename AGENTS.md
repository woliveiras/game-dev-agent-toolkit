# Working on the Game Development Agent Toolkit

These instructions govern maintenance of this checkout. The installer distributes [template/AGENTS.md](template/AGENTS.md) to games. Put a rule there only when someone developing a game also needs to follow it.

## Continuing the development workflow design

For game planning, playtest iteration, guided learning, project memory, visual continuity or skill consolidation, start with the [vision](docs/vision.md), [capability criteria](docs/planning/roadmap.md) and [coverage boundaries](docs/coverage.md). The [continuity plan](docs/planning/continuity-plan.md) records the first milestone. Consult the [workspace review](docs/planning/workspace-review.md) for source evidence. Keep proposals separate from shipped behavior and implement only the requested scope.

## Releases and compatibility

- Keep `VERSION` unchanged during routine development. Update it only when preparing a toolkit release or when the maintainer explicitly requests a version change. It supplies the CLI version and the toolkit, template and skill versions recorded in new or updated manifests.
- Keep the toolkit Godot-specific. The public setup command must work without an engine argument. Detect the capabilities a task needs. Record observed Godot and Codex versions in test evidence. Never turn a contributor's installed version or local path into an installation requirement.
- Write project code, identifiers, skills, messages and documentation in English. Use repository-relative paths for project files and variables for machine-specific locations.

## Installation and ownership

- Preserve the minimal default for new and existing games. Demo content requires an explicit choice at initialization. Updates must respect the installed profile, including games created before profiles were recorded.
- Preserve user-owned files, project settings, custom instructions and local edits to managed files. A dry run must leave the target untouched. An unresolved upgrade conflict must be reported before the first write. Verify installer changes in temporary game directories.
- Keep the setup tool usable with the Python standard library. Godot games and their deterministic checks must run independently of Codex or a model service.

## Evidence required for changes

- Exercise changed behavior through its public entry point. For a reproducible bug, add a regression case that fails for the reported reason before the fix. For prose-only edits, review the affected instructions and links directly.
- When a change affects a skill's decisions, run its local Codex eval. Verify both the resulting behavior and evidence that the project skill was used. Keep the grader independent of the agent's self-report. [Eval protocol](docs/evals.md)
- Labs must exercise the resources the game uses. Keep development tools, samples intended only for labs, tests and fixtures out of production exports. When changing export isolation, inspect the resulting pack.
- Report which checks ran, which were blocked or skipped, and which need human review. Headless checks establish behavior. Visual comparison requires a rendered capture. Baseline promotion requires explicit approval of the exact candidate. Never weaken a test or tolerance to make a failing result pass. [Validation guide](docs/validation.md)

Use the [contribution guide](CONTRIBUTING.md) to choose commands and prepare a reviewable change.
