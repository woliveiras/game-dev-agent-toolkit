# Codex

For a new game, select Codex when you initialize the harness. Run this from the directory that should contain the game.

```sh
setup-game init --agent codex --path my-game
cd my-game
codex
```

The Codex profile includes [the resume shortcut](#resume-a-game-with-a-shortcut) in the same operation. No global skills or additional installer are required. If you run from a toolkit checkout, substitute `bin/setup-game` for `setup-game`.

| Current project | From the Godot directory |
| --- | --- |
| Existing Godot game without the toolkit | `setup-game init --existing --agent codex` |
| Universal toolkit installation | `setup-game agents add codex` |
| Codex profile from an earlier checkout | `setup-game update` |

Append `--dry-run` to preview. Run `setup-game agents doctor` to check the installed files. For an older game missing game-docs, [update the toolkit](../getting-started.md#adopt-or-upgrade-a-game) before adding the profile.

Try a request without naming a skill first.

> Review the existing health bar's gallery states and identify a missing boundary case. Leave implementation and baselines unchanged.

Use the demo for this request. Inspect the trace for a read of the project-local asset skill. If a global copy was used, request the explicit [local workflow](generic.md). A game may pin a different revision from the global installation.

Maintainers run [behavioral evaluations](../evals.md) from the toolkit checkout in disposable games. Normal game development does not require the evaluation runner.

## Resume a game with a shortcut

In a fresh session in your game's Godot directory, you can always ask in your own language.

> Where did we stop? Read the project's game-docs skill. Compare the latest approved decisions with the current game and suggest one next check. Leave all files unchanged.

Open a **new Codex session in that game folder**. Type `$game-dev`, select **Explicit game-dev session shortcut** with Enter, then type `resume` and submit. The full message in the composer should look like this.

```text
$game-dev resume
```

This is chat input. A shell would expand the dollar sign. Codex CLI 0.171.0 rejected `/game-dev resume`. Its built-in `codex resume` reopens a conversation. This shortcut instead recovers the game from its files, even in a new conversation. Desktop and other clients remain unverified.

Expect a brief summary in your language of the player's goal, approved decisions, actual implementation, uncertain evidence and one next check. For example, a scene can require three deliveries while the last passing test covers only two. The next step is to recheck the current scene. Approving or implementing changes takes a separate request. Use the client's read-only sandbox for an enforced write restriction. The shortcut itself is an instruction.

- For nested games, start in the intended Godot directory. The project record may live higher up in the same repository.
- If the picker is empty, check `.agents/skills/game-dev/SKILL.md` and `.agents/skills/game-docs/SKILL.md`, then reopen the session. If the shortcut is missing or duplicated, use the plain request. Do not rely on precedence.
- The installer checks conventional personal and project skill folders for name collisions. Plugins and unusual declarations may escape detection. Resolve conflicts before applying the profile or stay in universal mode.
- The profile tracks `.agents/skills/game-dev/SKILL.md` in the manifest. A matching copy from the standalone prototype joins managed updates without rewriting it. A different untracked copy blocks adoption. Preserve your custom skill before resolving the name conflict.
- Use `setup-game update` to refresh the [shortcut](../../adapters/codex/game-dev/SKILL.md). Local edits or deletions are preserved when upstream is unchanged. The doctor flags drift. If both sides changed, review and merge before acknowledging the conflict. Profiles are additive.

Only `resume` is available. See the [original Codex study](../../evidence/0.11-resume.md) and [profile checks](../../evidence/0.11-codex-profile.md).
