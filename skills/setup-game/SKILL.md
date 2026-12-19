---
name: setup-game
description: Initialize a Godot game with the local setup-game CLI, add its development harness to an existing project, or upgrade a managed installation while preserving local work.
---

# Set up a game

Inspect the target directory, its project settings, instructions, existing skills, test framework and managed installation before choosing a command. Infer the name from the directory when appropriate. For existing games preserve the main scene, controls, renderer, platform settings and export presets. Confirm product choices only when the requested work needs them. Check the available Godot editor and local tools. Setup needs file and terminal access. Record any missing capability alongside the check it blocks.

Use the real `setup-game` executable. Inspect `setup-game --help` if its interface differs from these examples. In a toolkit checkout the executable is `bin/setup-game`. If it is unavailable, report the missing installation.

| Destination | Action |
| --- | --- |
| New game | Run `setup-game init`. Supply `--name` or `--path` only when needed. The main scene and catalogs start empty. |
| Playable example requested | Run `setup-game init --demo` in the requested destination. |
| Existing Godot project | Inspect `setup-game init --existing --dry-run` in the destination. Apply the safe changes with `setup-game init --existing` when installation is requested. Include the demo only on explicit request. |
| Managed game | Inspect `setup-game update --dry-run`. Run `setup-game update` for an authorized upgrade. |

A preview request ends after the dry run and its report. Preserve custom instructions, existing skills, source files and locally edited managed files. Report the conflicting paths and the available merge choices. Request a decision only for a conflicting change that would discard user work. Keep setup local to the requested target. Do not edit shell profiles or install unrelated tools.

After installation, run `setup-game doctor`, then `setup-game validate` in the game. Check the report for the individual gate statuses. Check the project-local files under `.agents/skills/`. If automatic discovery is unavailable, read the relevant SKILL.md explicitly. Distinguish file access from observed automatic discovery. Verify that the Developer Hub can start independently of the player's main scene. Report installed features, preserved customizations, conflicts, verification commands, evidence paths and any pending checks.

For adoption, distinguish the project's existing test commands from the toolkit suites. Report required checks that skipped, even when the process exited zero. Never run a script merely because its filename looks like a test. Follow trusted project instructions and the requested scope. Use `./game-dev test --require-tests integration` when a registered integration suite is required and supported. Check the real production preset and development exclusions before recommending a build. Preserve existing presets during setup. A missing default preset calls for selecting the intended target explicitly.
