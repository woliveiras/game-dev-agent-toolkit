# Game development with coding agents

Start with a decision, a change or an observed problem. Give the agent the scope you want and any constraints it cannot discover in the repository. You can ask for technical detail in one area and a walkthrough in another. No experience setting is required.

[Adopt an existing project](getting-started.md#adopt-or-upgrade-a-game) · [Set up a new project](getting-started.md) · [Guided first game](first-game.md)

## Plan a feature

> Read the current spec and the save format. Compare keeping a second inventory in memory with deriving it from the simulation. We need deterministic replay and old saves must still load. Give me the tradeoffs, affected systems and regression cases. Planning only.

Use [game-planner](../skills/game-planner/SKILL.md) for decisions about scope and sequencing. In a new repository, a technical brief is enough to start. For example, ask for a vertical slice that exercises two controllers joining, disconnecting and rejoining before investing in level content. Include the intended device and budget when they constrain the choice.

For an isolated bug, go straight to reproduction and the relevant test. A planning interview adds little when the expected behavior is already specified.

## Turn a playtest into a change

> Six players tried the current build. Four needed help finding Scan. All six could use it once they found it. Keep scanning manual. We have time for one change before the next test. What should we try?

A useful proposal might move the prompt closer to the target while preserving its input binding. Check the prompt at supported viewport sizes, then verify that one press records one scan. To evaluate discoverability, repeat the task with players who have never seen it and record how many find the action without a hint. These checks answer different questions. See the [playtest guide](../skills/game-planner/references/playtest.md).

## Investigate a regression

> After closing pause with Enter, the focused action fires too. Reproduce this in the production scene. Add a regression test that fails before the fix. Preserve focus and verify the next deliberate press still works.

Use the game's own test runner. For projects with registered fixtures, use `./game-dev playground hub` to inspect the affected scene. For timing questions, compare a [gameplay recording](../skills/game-video-reference/references/video.md) with a capture of the same interaction. Keep measured frame timing separate from assumptions about controller input.

## Maintain visual continuity

> Produce a tired idle variant from the approved character. Preserve silhouette, pivot and timing. Check the parent digest first. Keep the existing animation selected until I review the result.

Follow the [family record](../skills/game-asset-development/references/visual-memory.md). Inspect the actual scene at game scale. Run `./game-dev review` for source and approval checks. Record any new prompt or manual brief, the result and the decision in the game's own files.

## Resume work or hand it off

> Read the active spec, decisions and relevant changes since our last verified build. Identify outdated evidence, unresolved decisions and the next dependency. Leave files unchanged.

For an authorized update, ask [game-docs](../skills/game-docs/SKILL.md) to record the decision, reason, affected checks and remaining work. Follow existing design documents. A new game can start with one `docs/game-design.md`. Commit it with the game. The active agent reviews the session while it has context. Closing a window does not trigger a background review.

## Review a build

> Run the configured checks for this release candidate. Compare the pack inventory with the intended production resources. Separate verified behavior, regressions, blocked checks and outstanding device tests. Do not publish.

Use `./game-dev doctor` and `./game-dev quality-gate` alongside existing CI. Check the configured production roots, registered resources and export preset before interpreting the [results](validation.md). An empty gallery leaves the corresponding behavior untested. Keep the target, build revision and pending checks in the handoff.
