# Make a first game and return to it later

The toolkit gives your coding agent instructions and local tools. Your game owns its decisions. Start from any of the steps below. You can resume an existing game without repeating the interview.

For an existing milestone or a technical task, see the [development workflow](creator-workflow.md).

## 1. Find an idea

Open the toolkit folder with an agent that can read files. Before installing anything, try this request.

> Read skills/game-planner/SKILL.md. I've never made a game and I have no idea yet. Help me pick a small project for Godot. Ask one question at a time and explain unfamiliar terms. Let's plan only.

If you already have an idea, describe what you want the player to experience. For example, “A peaceful workshop where I help a robot collect parts. I want to play on my laptop. I have one afternoon.” Expect a small experiment, an explanation of what can wait and a way to tell whether it worked. Correct assumptions as you go.

## 2. Try a complete interaction

Follow [getting started](getting-started.md) to create a minimal game, or ask your agent to run setup for you. Open the **game** folder for the next request. The empty starter has no gameplay until you build something.

> Read AGENTS.md. Make a tiny playable workshop for someone new to Godot. Right Arrow picks up a part and Enter delivers it. Make the result visible. R starts over. Keep it untimed, with no enemies. Use simple text for now. Remember why the game should feel peaceful. Show me how to launch it and what to try.

In Godot, import the game's `project.godot`, open the project and run it with **F5**. Try Enter before collecting anything, collect the part, deliver it and restart. Ask someone to try it without explaining the controls. What did they think they should do next? See [playtesting](../skills/game-planner/references/playtest.md) for a focused experiment.

## 3. Preserve a decision

> Keep the workshop untimed because the player should have time to explore. Two parts is an experiment. Review this session and update our handoff. Keep the failed restart test visible until it passes.

The [memory skill](../skills/game-docs/SKILL.md) follows the game's existing design entry point. For a new game it starts with `docs/game-design.md` once there is a decision to preserve. Keep the file and relevant sources in your project's version control. The installer never generates a placeholder design or manages that file. Keep private details out of shared records.

The agent reviews changes while it has context. Closing a window does not trigger a background job. Ask for a review before switching tasks if you need a specific handoff. The project can retain only the information that reached its files. Once the files are saved, another client can use the same history through the [universal workflow](agents/generic.md).

## 4. Return after a break

Start a fresh session in the game and try this read-only request.

> Read AGENTS.md and the current design. Where were we? Check the actual scene and any relevant reports. Tell me what is confirmed, what is provisional and what I should try next. Leave the game unchanged.

If that matches your intent, give a specific task.

> Try two parts instead of one, update the visible count and keep the controls, quiet pace and restart behavior. Verify that delivery requires both parts and record what still needs player feedback.

To change your mind, identify the prior choice and reason. For example, “Replace the rule against timing for the bonus room only. Keep the main room untimed.” The old rule still governs the main room. Unclear conflicts should produce a focused question.

## 5. Keep art consistent

> Audit the robot's approved reference, identity and edit history. Can we reuse the same silhouette and lower only the eyelids? Report missing references before making changes.

Use [visual memory](../skills/game-asset-development/references/visual-memory.md) for a family record and an optional link from the catalog. Check the actual parent image, rights, edit instructions, reviewed bytes and game-scale result. Preserve rejected variants separately. Run `./game-dev review` for the mechanical checks. A human still decides whether the result fits.

## 6. Check a build

Run `./game-dev quality-gate`. Review the individual checks and evidence under `.game-dev/reports/`. A packaged Godot project can pass an input test while still needing a browser or device check. Use the [validation guide](validation.md) for export requirements and visual approvals. Keep the intended distribution target and outstanding checks in the handoff. Publication is a separate action.

## Updating an existing installation

Use a checkout containing the five skills. From the game run `setup-game update --dry-run`, resolve conflicts, then run `setup-game update` and `setup-game agents doctor`. If you also use personal links, repeat `bin/setup-game install --dry-run` and `bin/setup-game install` from the checkout. Project-local skills work without the personal links. A project with custom instructions should keep its design pointer outside managed markers.
