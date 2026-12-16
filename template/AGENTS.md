# Development instructions

Read the applicable project SKILL.md in full before acting. Resolve references from its directory.

- [setup-game](.agents/skills/setup-game/SKILL.md) covers initializing or updating the harness.
- [game-asset-development](.agents/skills/game-asset-development/SKILL.md) is required for UI repairs, including keyboard focus, menu input and transitions between controls and gameplay. Read it for sound design guidance even when the request is planning only. Use it for creating, changing, importing, integrating and repairing art, animation, audio and assets tied to mechanics. Read it before visual validation on headless builders and read-only audits of visual families, source history, reuse and approval. Follow its relevant references after reading the skill.
- For gameplay recording advice, video analysis, footage-driven implementation or comparison, read [game-video-reference](.agents/skills/game-video-reference/SKILL.md) and its [guide](.agents/skills/game-video-reference/references/video.md).

Check capabilities for the task. Use local commands for deterministic measurements. For footage, inspect sampled frames when direct playback is unavailable. If you cannot inspect images or audio, report the measurements separately and leave visual or listening review pending. If you cannot run a required command, report it as blocked with the missing capability. Never infer sensory access or approval from an installed tool.

## Game development planning

For game concepts, feature planning, engineering handoffs, replay test plans, playtest analysis, milestone tradeoffs or release priorities, read [game-planner](.agents/skills/game-planner/SKILL.md). Match the requested depth and start from existing decisions. Skip planning for direct technical tasks. Open the applicable local skill before acting.

## Continuing work

Read [game-docs](.agents/skills/game-docs/SKILL.md) when resuming, making a durable decision, changing game behavior or architecture, approving assets, reviewing playtests or validation, or preparing a handoff or release. Check intent before editing. Ask before any edit if implementation conflicts with approval without explanation. Within scope, reconcile affected records before finishing and report changes even without a documentation request. Preserve local work. Leave read-only requests, previews and audits unchanged.

## Production and playgrounds

- Use native Godot resources and GDScript. Follow nearby naming, scene ownership and signal conventions. Keep game rules independent of the gallery UI and fixture data.
- Production and playgrounds MUST instantiate the same reusable components and resources. Prefer parameters and shared themes over copies. The player’s main scene MUST stay independent of labs, fixtures, tests and tools.
- Every reusable visual asset MUST be registered in an appropriate inspection environment. Each reusable UI component MUST have stories for states in its contract. Every relevant animation MUST be inspectable in isolation. Give new mechanics a reproducible isolated scenario when technically applicable.
- Register provenance, author and license for relevant assets. Record uncertainty as unknown, label demonstration assets, and resolve inadequate rights before shipping. Keep generated content traceable.
- Use existing dependencies when appropriate. Introducing AI services into game runtime requires explicit authorization.

## Verification and delivery

Define observable acceptance criteria. For input regressions, preserve existing timing and focus behavior. Test the outcome of a complete gesture, including held input and release, and the next distinct action. Assert an intermediate press or release state only when the game requires that specific timing.

In integration tests, follow the existing scene teardown pattern. Before freeing a scene after a sound plays, await the end of any active one-shot audio and allow a process frame for cleanup. Stop looping playback explicitly. Check for leaked resources even when assertions pass.

Inspect reusable resources, validate the isolated scenario, capture evidence, integrate into production, and run the relevant behavioral and regression checks. Update metadata, tests, documentation and playgrounds as the game evolves. Keep permanent labs available after release.

Use `./game-dev --help` for project commands, `./game-dev playground hub` for interactive inspection, and `./game-dev quality-gate` for the gate report. Use the [validation guide](docs/development/validation.md) for focused tests, screenshots and export checks. The [playground guide](playgrounds/README.md) covers the registered labs and fixtures. Inspect the actual exported artifact for required game resources and excluded development content.

Agents MUST NOT remove checks, relax tolerances or replace approved screenshots to make failures disappear. Compare new captures as candidates. Promote a baseline only after an explicit human decision identifying the candidate. A headless test alone cannot validate pixels, audible quality, or usability.

A change is done when its acceptance criteria, reusable resources, coverage, applicable tests, integration checks, inspection evidence, metadata and documentation are in place and the applicable gates pass. Obtain human approval when the project requires it for new final assets, baselines, significant art, animation, sound or design system changes, or licensing decisions. Report each failed, blocked, skipped or pending check separately and link the actual evidence. Never claim an unexecuted check or a human decision. Record exceptions and obtain approval where the affected rule requires it.
