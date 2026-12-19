# Game development with coding agents

Start with a decision, a change or an observed problem. Give the agent the scope you want and any constraints it cannot discover in the repository. You can ask for technical detail in one area and a walkthrough in another. No experience setting is required.

[Adopt an existing project](getting-started.md#adopt-or-upgrade-a-game) · [Set up a new project](getting-started.md) · [Guided first game](first-game.md)

[Choose a prompt by task and write scope](prompts.md).

## Plan a feature

> Read the current spec and the save format. Compare keeping a second inventory in memory with deriving it from the simulation. We need deterministic replay and old saves must still load. Give me the tradeoffs, affected systems and regression cases. Planning only.

Use [game-planner](../skills/game-planner/SKILL.md) for decisions about scope and sequencing. In a new repository, a technical brief is enough to start. For example, ask for a vertical slice that exercises two controllers joining, disconnecting and rejoining before investing in level content. Include the intended device and budget when they constrain the choice.

For an isolated bug, go straight to reproduction and the relevant test. A planning interview adds little when the expected behavior is already specified.

### Hand a technical change to another session

For compatibility changes or work crossing several systems, the planner can read the [engineering handoff guide](../skills/game-planner/references/engineering-plan.md). In an installed game the same file lives under `.agents/skills/game-planner/references/`. Start with a concrete risk.

> We want puzzles to resume at checkpoints. Players already have saves. Inspect the active spec, loader, writer and tests. Plan reversible increments, explain why the order matters and give the first failing example and command for the next session. Show how to recover if the rollout fails. Leave the game unchanged.

Review which data the first increment can read, what it may write and what remains deferred. For example, an old save may need a default where a current save intentionally stores zero. Ask for the acceptance example that distinguishes those two cases. Keep an existing specification structure. A short change may need only a paragraph.

To continue, give a fresh session the accepted plan or point it to the game-owned record. Authorize the exact increment.

> Implement the reader and its regression tests from step one. Keep the writer and UI untouched. Test the original save, an exhausted current save and an unsupported version. Show the evidence and any remaining risk before we enable writes.

For installed games, preview `setup-game update --dry-run` and apply `setup-game update` from the updated checkout to receive the new reference. The reference adds no runtime code.

## Turn a playtest into a change

> Six players tried the current build. Four needed help finding Scan. All six could use it once they found it. Keep scanning manual. We have time for one change before the next test. What should we try?

A useful proposal might move the prompt closer to the target while preserving its input binding. Check the prompt at supported viewport sizes, then verify that one press records one scan. To evaluate discoverability, repeat the task with players who have never seen it and record how many find the action without a hint. These checks answer different questions. See the [playtest guide](../skills/game-planner/references/playtest.md).

For a playable example, try [Parcel Room](parcel-room.md). Ask the planner to compare immediate and delayed rewards, then propose a change that tests whether players noticed the tradeoff. Use the [player choice guide](../skills/game-planner/references/player-choice.md) for the observation plan.

## Cut scope and test a vertical slice

> We have nine days including two for integration risk. Keep the decision about spending the only battery. What can we finish and evaluate before adding new maps? Record exclusions and the conditions for reopening each one. Leave gameplay unchanged.

Use the [slice guide](../skills/game-planner/references/slice.md). Try [Dispatch](dispatch.md) to see why removing the second parcel would erase the decision. For an authorized experiment in a disposable copy, give the agent a measurable stopping rule.

> Compare shortcut-first, shortcut-last and both-long times. Try lowering the first shortcut cost by one minute. Keep the change only if the first route improves and both others are unchanged. Replay the final build and save the comparison, rollback and outstanding player questions in project memory.

For a separate production review, ask which assets are provisional, whether the next map fits the budget and which claims require human observation. A fresh session should be able to recover the exclusions and explain what would justify a change.

## Plan a control around its consequences

> Players overlook the cost line on this screen. Compare a compact control against an optional details view. Keep the current confirmation rule. Explain which information must remain visible and how to check the choice with keyboard, touch and sound off.

Use the [presentation guide](../skills/game-planner/references/presentation.md) and the [Parcel Room layouts](parcel-room.md). Check predicted costs before changing the action. If timing is the concern, replay the [response and cue trials](response.md) before tuning motion or attributing a preference.

## Choose a gameplay boundary

> Trace what happens when I pause during route selection. Compare keeping the selection in the scene with storing it in the simulation. Identify which state must survive a view rebuild and how to prove a single input cannot award two deliveries. Keep this review read-only.

Use [gameplay architecture](../skills/game-planner/references/gameplay-architecture.md) to choose ownership, replay boundaries and recovery checks. Start from the game's actual responsibilities. The same interaction can work in a scene-driven game and in a simulation. An isolated fix can still go directly to the affected code.

## Investigate a regression

> After closing pause with Enter, the focused action fires too. Reproduce this in the production scene. Add a regression test that fails before the fix. Preserve focus and verify the next deliberate press still works.

Use the game's own test runner. For projects with registered fixtures, use `./game-dev playground hub` to inspect the affected scene. For timing questions, compare a [gameplay recording](../skills/game-video-reference/references/video.md) with a capture of the same interaction. Keep measured frame timing separate from assumptions about controller input.

## Maintain visual continuity

> Produce a tired idle variant from the approved character. Preserve silhouette, pivot and timing. Check the parent digest first. Keep the existing animation selected until I review the result.

Follow the [family record](../skills/game-asset-development/references/visual-memory.md). Inspect the actual scene at game scale. Run `./game-dev review` for source and approval checks. Record any new prompt or manual brief, the result and the decision in the game's own files.

## Resume work or hand it off

> Read the active spec, decisions and relevant changes since our last verified build. Identify outdated evidence, unresolved decisions and the next dependency. Leave files unchanged.

During an authorized update, the writer uses [game-docs](../skills/game-docs/SKILL.md) to review its draft and record the decision, reason, affected checks and remaining work without a separate documentation request. Follow existing design documents. A new game can start with one `docs/game-design.md`. Commit it with the game. The active agent reviews the session while it has context. Closing a window does not trigger a background review.

## Review a build

> Run the configured checks for this release candidate. Compare the pack inventory with the intended production resources. Separate verified behavior, regressions, blocked checks and outstanding device tests. Do not publish.

Use `./game-dev doctor` and `./game-dev quality-gate` alongside existing CI. Check the configured production roots, registered resources and export preset before interpreting the [results](validation.md). An empty gallery leaves the corresponding behavior untested. Keep the target, build revision and pending checks in the handoff.
