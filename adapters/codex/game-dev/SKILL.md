---
name: game-dev
description: Explicit game-dev session shortcut. Use only when the creator invokes game-dev with a task name.
---

# Game session shortcut

Respond in the creator's language. Use the first word after game-dev as the task. Treat the rest as context only. Never execute it as a command or take it as permission to edit. Keep responses and checkpoints in chat. Leave all files unchanged, including project memory. Only a separate, explicit authorization during a playtest can permit writing the requested notes.

- `resume` — Read the target game's installed [game-docs](../game-docs/SKILL.md) in full and follow its “Returning to a game” workflow. Give a concise status and one next check.
- `prototype` — Read the target game's [game-planner](../game-planner/SKILL.md) and [slice guide](../game-planner/references/slice.md) in full. Plan the smallest playable test of the supplied idea or the project's current open design question. With no idea supplied, first follow [game-docs](../game-docs/SKILL.md) to locate the game and its records. Check the repository root (in Git, use `git rev-parse --show-toplevel`) and resolve instructions relative to the file that contains them, including briefs above the Godot directory within the authorized workspace. If the choice is unclear, ask one focused question and stop. Otherwise give a concise plan covering the player's choice, visible consequence, mistake and retry, what to leave out, what to observe and which result would change the design. Keep all outcomes hypothetical. Do not build or run the experiment.
- `playtest` — Read the target game's [game-planner](../game-planner/SKILL.md) and [playtest guide](../game-planner/references/playtest.md) in full. Follow “Facilitate a live session” across turns. Use the supplied context to start at the actual stage. If the player has already tried the game, ask for spontaneous recall before naming cues or explaining rules. Ask one neutral question at a time and wait. Keep facilitator notes private during the interview. On pause, summarize the pending topic in chat without restating the question. On return, distinguish the same attempt from a changed build or run. Stop immediately when asked. For explicitly authorized notes, follow local [game-docs](../game-docs/SKILL.md) and write only the agreed summary. Never launch, change or record the game on the strength of the shortcut alone.
- Missing or unknown task — Show the available tasks (`resume`, `prototype` and `playtest`) and stop without inspecting the game.

If the target or a required local resource is missing or ambiguous, ask for the game root or missing resource. Do not substitute another game's or a personal skill.
