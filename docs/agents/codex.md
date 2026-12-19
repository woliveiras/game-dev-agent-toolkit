# Codex

[Set up the terminal](../getting-started.md#try-it-without-changing-your-agent-settings) first. For a new game, select Codex when you initialize the harness. Run this from the directory that should contain the game.

```sh
setup-game init --agent codex --path my-game
cd my-game
codex
```

The Codex profile includes [resume](#resume-a-game-with-a-shortcut), [prototype](#plan-a-playable-prototype), [playtest](#conduct-a-playtest) and [handoff](#hand-off-a-session) in the same operation. No global skills or additional installer are required. From the toolkit root you can also run `bin/setup-game init --agent codex --path ../my-game` and then `cd ../my-game`.

| Current project | From the Godot directory |
| --- | --- |
| Existing Godot game without the toolkit | `setup-game init --existing --agent codex` |
| Universal toolkit installation | `setup-game agents add codex` |
| Codex profile from an earlier checkout | `setup-game update` |

Append `--dry-run` to preview. Run `setup-game agents doctor` to check the installed files. For an older game missing game-docs, [update the toolkit](../getting-started.md#adopt-or-upgrade-a-game) before adding the profile.

In a [Field Survey demo](../getting-started.md#exercise-a-complete-example), try a request without naming a skill first. For an empty starter, [choose a first interaction](../prompts.md#build-one-interaction).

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

Expect a brief summary in your language of the player's goal, approved decisions, actual implementation, uncertain evidence and one next check. Keep stable decision and test IDs in your records so resume can point to the exact check. An incomplete procedure should surface as a gap. For example, a scene can require three deliveries while the last passing test covers only two. The next step is to recheck the current scene. Approving or implementing changes takes a separate request. Use the client's read-only sandbox for an enforced write restriction. The shortcut itself is an instruction.

- For nested games, start in the intended Godot directory. The project record may live higher up in the same repository.
- If the picker is empty, check `.agents/skills/game-dev/SKILL.md` and `.agents/skills/game-docs/SKILL.md`, then reopen the session. If the shortcut is missing or duplicated, use the plain request. Do not rely on precedence.
- The installer checks conventional personal and project skill folders for name collisions. Plugins and unusual declarations may escape detection. Resolve conflicts before applying the profile or stay in universal mode.
- The profile tracks `.agents/skills/game-dev/SKILL.md` in the manifest. A matching copy from the standalone prototype joins managed updates without rewriting it. A different untracked copy blocks adoption. Preserve your custom skill before resolving the name conflict.
- Use `setup-game update` to refresh the [shortcut](../../adapters/codex/game-dev/SKILL.md). Local edits or deletions are preserved when upstream is unchanged. The doctor flags drift. If both sides changed, review and merge before acknowledging the conflict. Profiles are additive.

See the [original Codex study](../../evidence/0.11-resume.md) and [profile checks](../../evidence/0.11-codex-profile.md).


## Plan a playable prototype

Choose `$game-dev` in the Codex CLI composer and type `prototype` followed by the decision you want to test. Include real constraints such as available time, controls or a rule that must stay fixed.

```text
$game-dev prototype Can players learn when to dash across a pit? One room, one afternoon.
```

A useful plan might put two platforms and a gap in one room. Give the player one dash, mark its endpoint and reset immediately after a fall. Watch whether players adjust when they dash and can repeat a successful crossing. If they understand why they missed but keep falling, try a wider timing window. If they cannot explain a miss, test clearer feedback first. Save extra levels and final art for later.

For an existing game, try the shortcut alone.

```text
$game-dev prototype
```

The agent looks for an open design question in the game's records. Start in the intended Godot folder even if the brief lives at the repository root. If there is no clear choice, expect one question. Answer in your own language. The output is a plan in chat. Building the prototype, running a playtest and recording decisions require separate requests.

With the previous Codex profile, run `setup-game update` from the game with the updated checkout, then reopen Codex. Check `setup-game agents doctor` for the installed tasks. For a missing local resource, inspect game-planner and its `references/slice.md` before updating. Preserve customizations.

For any agent, use this equivalent request with your idea.

> Use the local game-planner skill and slice guide. Propose the smallest playable test of this choice. Explain what the player sees, how to retry, what to observe and which result would change the design. Keep the plan in chat and leave all files unchanged.

See the [Codex prototype study](../../evidence/0.11-prototype.md).

## Conduct a playtest

Select `$game-dev` in the Codex CLI composer and type `playtest`. Add where you are in the session. For an older Codex profile, run `setup-game update` from the game with the updated checkout and reopen Codex. There is no separate shortcut installer.

Before playing, give the agent the build, device and task if known. Keep the facilitator's hypothesis away from the player.

```text
$game-dev playtest Help me test the first delivery in build K4 on desktop. I haven't started yet.
```

Look for a short goal, the controls needed to start and a stopping point. Open the game yourself. If the launch path is unclear or the window ignores input, describe what you see so the agent can address that first. Use an isolated profile for a score or save experiment. An empty project needs a playable build before the interview can measure anything.

Already played? Start here instead, in your own language.

```text
$game-dev playtest I finished my first delivery and left the window open. Please interview me.
```

Expect one neutral question at a time, beginning with what you noticed. Say when you are unsure or cannot remember. Mention any prior exposure or help. Answer normally in the same conversation. You do not need to repeat the shortcut. The agent cannot see your actions from the chat alone.

| What you need | Example follow-up in chat |
| --- | --- |
| Pause | Pause here. Keep the checkpoint in chat. |
| Continue the same run | Resume the interview. Same build, same attempt, window still open. |
| Change builds | I closed K4 and tried K5. Treat this as a new attempt. |
| End immediately | Stop the interview now. |
| Debrief in chat | End the interview. Separate my observations from hypotheses and suggest one retest. |
| Save notes | End the interview and append an anonymous summary to observations.md only. Preserve existing notes. |

A pause leaves a short checkpoint in the conversation. To continue in a new chat, provide that checkpoint and the current build and run state. The shortcut leaves project files alone by default. Give separate permission for a specific written summary. That permission does not cover media capture, implementation or changes to the game. Use a read-only sandbox when you need enforced write restrictions.

For clients without this shortcut, try the same request directly.

> Read the local game-planner playtest guide. Interview me one neutral question at a time. Ask what I noticed before naming any cues. Wait after each question and keep notes in chat.

See the [Codex interview study](../../evidence/0.11-playtest.md) for the scripted cases and limits.

## Hand off a session

Use this shortcut in the **conversation where the work happened**, before switching sessions or models. It reviews the current session against the game's files. It can update relevant project records. For an older Codex profile, use the updated checkout to run `setup-game update` from the game and reopen Codex. Check `setup-game agents doctor` for the installed tasks.

```text
$game-dev handoff
```

If you want to see the proposed changes first, use a plain-language restriction in the same message.

```text
$game-dev handoff Preview only. Leave all files unchanged.
```

For example, suppose you approved a third bridge to test pacing, the scene still has two and you reported a restart failure in build K4. The record should keep the old decision, explain its replacement, mark the third bridge as pending and attribute the failure to your report. A tournament mentioned as a possibility stays outside approved work. A handoff does not implement the third bridge, reproduce the bug or create a Git commit.

The shortcut uses the game's existing records. If none exist and there is something durable to keep, game-docs starts with `docs/game-design.md`. A repeated review without new information should leave files byte-identical. Conflicting approvals or an unexplained mismatch require clarification before edits. If access prevents writing, expect a proposed change in chat. Check the reported paths and review the diff before sharing the project.

Open a new conversation in the same project and use [`$game-dev resume`](#resume-a-game-with-a-shortcut) to recover the decision, actual implementation and next check. Only information available in the new workspace can travel this way. Preserve the relevant files when moving to another computer.

For a client without shortcuts, try this request.

> Review this session with the local game-docs skill. Update only the game's durable decisions, reasons, implementation status, evidence and next check. Keep existing history and local edits. Ask before changing anything if approvals conflict. Tell me what changed.

See [project memory](../project-memory.md) and the [Codex handoff study](../../evidence/0.11-handoff.md).
