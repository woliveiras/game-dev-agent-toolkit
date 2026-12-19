# Codex

The [default game](../getting-started.md) already includes [AGENTS.md](https://developers.openai.com/codex/guides/agents-md/). To record Codex as a team choice and start the CLI, run these commands from the game root with both executables on PATH.

```sh
setup-game agents add codex
setup-game agents doctor
codex
```

Try a request without naming a skill first.

> Review the existing health bar's gallery states and identify a missing boundary case. Leave implementation and baselines unchanged.

Use the demo for this request. Inspect the trace for a read of the project-local asset skill. If a global copy was used, request the explicit [local workflow](generic.md). A game may pin a different revision from the global installation.

Maintainers run [behavioral evaluations](../evals.md) from the toolkit checkout in disposable games. Normal game development does not require the evaluation runner.

## Resume a game with a shortcut

In a fresh session in your game's Godot directory, you can always ask in your own language.

> Where did we stop? Read the project's game-docs skill. Compare the latest approved decisions with the current game and suggest one next check. Leave all files unchanged.

For repeated use, this checkout includes an **optional Codex CLI prototype**. First [install or adopt the toolkit](../getting-started.md). Check the skill picker for an existing `game-dev` entry. If you already have one, use the request above. From the toolkit checkout, run this once in your terminal, substituting the folder that contains `project.godot`.

```sh
python3 adapters/codex/install.py ../my-game
```

Open a **new Codex session in that game folder**. Type `$game-dev`, select **Explicit game-dev session shortcut** with Enter, then type `resume` and submit. The full message in the composer should look like this.

```text
$game-dev resume
```

This is chat input. A shell would expand the dollar sign. Codex CLI 0.171.0 rejected `/game-dev resume`. Its built-in `codex resume` reopens a conversation. This shortcut instead recovers the game from its files, even in a new conversation. Desktop and other clients remain unverified.

Expect a brief summary in your language of the player's goal, approved decisions, actual implementation, uncertain evidence and one next check. For example, a scene can require three deliveries while the last passing test covers only two. The next step is to recheck the current scene. Approving or implementing changes takes a separate request. Use the client's read-only sandbox for an enforced write restriction. The shortcut itself is an instruction.

- For nested games, start in the intended Godot directory. The project record may live higher up in the same repository.
- If the picker is empty, check `.agents/skills/game-dev/SKILL.md` and `.agents/skills/game-docs/SKILL.md`, then reopen the session. If the shortcut is missing or duplicated, use the plain request. Do not rely on precedence.
- The [installer](../../adapters/codex/install.py) checks conventional skill folders and simple name declarations. A plugin, unusual front matter or another provider can still introduce a duplicate. Existing destinations are never replaced. The universal profile stays unchanged.
- The optional copy belongs to your project. Compare it with the [source](../../adapters/codex/game-dev/SKILL.md) when updating. To uninstall, remove only that file after checking for local edits and remove its directory if empty. Leave game-docs and your records intact.

Only `resume` is available. See the [Codex study](../../evidence/0.11-resume.md) for what was measured.
