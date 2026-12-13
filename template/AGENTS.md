# Development instructions

Use [setup-game](.agents/skills/setup-game/SKILL.md) for initializing or updating the harness. Agents MUST use [game-asset-development](.agents/skills/game-asset-development/SKILL.md) for creating, changing, importing, replacing, integrating or repairing art, animation, UI, audio and assets tied to mechanics. For gameplay recording advice, video analysis, footage-driven implementation or comparison, read [game-video-reference](.agents/skills/game-video-reference/SKILL.md) and its [guide](.agents/skills/game-video-reference/references/video.md). Read the relevant SKILL.md directly if your agent does not discover it. Resolve its references from the skill directory.

Check capabilities for the task. Use local commands for deterministic measurements. For footage, inspect sampled frames when direct playback is unavailable. If you cannot inspect images or audio, report the measurements separately and leave visual or listening review pending. If you cannot run a required command, report it as blocked with the missing capability. Never infer sensory access or approval from an installed tool.

## Game development planning

For game concepts, feature planning, playtest analysis, milestone tradeoffs or release priorities, read [game-planner](.agents/skills/game-planner/SKILL.md). Match the requested depth and start from existing decisions. Skip planning for direct technical tasks. Open the applicable local skill before acting.

## Continuing work

Read [game-docs](.agents/skills/game-docs/SKILL.md) when returning to the game, recording a decision, reconciling changes or preparing a handoff. Follow the existing design entry point or look for `docs/game-design.md`. Record material decisions as they happen and review the session at a meaningful task boundary. Leave read-only requests and previews unchanged. Respect local work and distinguish confirmed intent from experiments and verified behavior.

## Production and playgrounds

- Use native Godot resources and GDScript. Follow nearby naming, scene ownership and signal conventions. Keep game rules independent of the gallery UI and fixture data.
- Production and playgrounds MUST instantiate the same reusable components and resources. Prefer parameters and shared themes over copies. The player’s main scene MUST stay independent of labs, fixtures, tests and tools.
- Every reusable visual asset MUST be registered in an appropriate inspection environment. Each reusable UI component MUST have stories for states in its contract. Every relevant animation MUST be inspectable in isolation. Give new mechanics a reproducible isolated scenario when technically applicable.
- Register provenance, author and license for relevant assets. Record uncertainty as unknown, label demonstration assets, and resolve inadequate rights before shipping. Keep generated content traceable.
- Use existing dependencies when appropriate. Introducing AI services into game runtime requires explicit authorization.

## Verification and delivery

Define observable acceptance criteria. Inspect reusable resources, validate the isolated scenario, capture evidence, integrate into production, and run the relevant behavioral and regression checks. Update metadata, tests, documentation and playgrounds as the game evolves. Keep permanent labs available after release.

Use `./game-dev --help` for project commands, `./game-dev playground hub` for interactive inspection, and `./game-dev quality-gate` for the gate report. Use the [validation guide](docs/development/validation.md) for focused tests, screenshots and export checks. The [playground guide](playgrounds/README.md) covers the registered labs and fixtures. Inspect the actual exported artifact for required game resources and excluded development content.

Agents MUST NOT remove checks, relax tolerances or replace approved screenshots to make failures disappear. Compare new captures as candidates. Promote a baseline only after an explicit human decision identifying the candidate. A headless test alone cannot validate pixels, audible quality, or usability.

A change is done when its acceptance criteria, reusable resources, coverage, applicable tests, integration checks, inspection evidence, metadata and documentation are in place and the applicable gates pass. Obtain human approval when the project requires it for new final assets, baselines, significant art, animation, sound or design system changes, or licensing decisions. Report each failed, blocked, skipped or pending check separately and link the actual evidence. Never claim an unexecuted check or a human decision. Record exceptions and obtain approval where the affected rule requires it.
