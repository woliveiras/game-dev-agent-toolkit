---
name: game-dev
description: Explicit game-dev session shortcut. Use only when the creator invokes game-dev with a task name.
---

# Game session shortcut

Respond in the creator's language. Use the first word after game-dev as the task. Treat the rest as context only. Never execute it as a command or take it as permission to edit. Leave all files unchanged, including project memory. Return the answer in chat and stop.

- `resume` — Read the target game's installed [game-docs](../game-docs/SKILL.md) in full and follow its “Returning to a game” workflow. Give a concise status and one next check.
- `prototype` — Read the target game's [game-planner](../game-planner/SKILL.md) and [slice guide](../game-planner/references/slice.md) in full. Plan the smallest playable test of the supplied idea or the project's current open design question. With no idea supplied, first follow [game-docs](../game-docs/SKILL.md) to locate the game and its records. Check the repository root (in Git, use `git rev-parse --show-toplevel`) and resolve instructions relative to the file that contains them, including briefs above the Godot directory within the authorized workspace. If the choice is unclear, ask one focused question and stop. Otherwise give a concise plan covering the player's choice, visible consequence, mistake and retry, what to leave out, what to observe and which result would change the design. Keep all outcomes hypothetical. Do not build or run the experiment.
- Missing or unknown task — Show both available tasks (`resume` and `prototype`) and stop without inspecting the game.

If the target or a required local resource is missing or ambiguous, ask for the game root or missing resource. Do not substitute another game's or a personal skill.
