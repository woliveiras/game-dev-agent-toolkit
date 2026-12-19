# Universal workflow

Open the directory containing `project.godot`. Use a client with file access and terminal execution for the full workflow. With a chat-only client, supply the relevant documents yourself and run the commands locally. Keep private assets and logs out of shared prompts.

[Choose a prompt by task and write scope](../prompts.md).

## First request

> Read AGENTS.md at the game root. Open the appropriate project-local SKILL.md and its relevant references before working. Run ./game-dev doctor. Summarize the available checks and any missing tools. Leave game content unchanged.

| Task | Read from the game root |
| --- | --- |
| Game concepts, feature scope, playtest analysis or release priorities | `.agents/skills/game-planner/SKILL.md` |
| Session review, design decisions or resumption | `.agents/skills/game-docs/SKILL.md` |
| Adoption, setup or upgrade | `.agents/skills/setup-game/SKILL.md` |
| Assets, animation, UI, sound and integration | `.agents/skills/game-asset-development/SKILL.md` |
| Gameplay recording and measurement | `.agents/skills/game-video-reference/SKILL.md` |

Before the game exists, start with [planning](../../skills/game-planner/SKILL.md) or read [setup-game](../../skills/setup-game/SKILL.md) in the toolkit checkout. Follow [getting started](../getting-started.md) for the commands.

## Match the task to available tools

For a recording, ask the agent to analyze a short excerpt with `./game-dev video analyze ../clip.mp4 --start 0 --end 2`. Inspect extracted frames if direct playback is unavailable. With terminal access alone, report measurements and leave interpretation requiring sight or hearing pending. If asset creation requires an unavailable generator, request a source asset or agree on another production method. Never substitute a placeholder for approved art.

For changes, ask for a diff, the commands actually run, report paths and remaining checks. Inspect the resulting scene and evidence independently. Use the [compatibility table](../compatibility.md) if you want project-specific entry points.
