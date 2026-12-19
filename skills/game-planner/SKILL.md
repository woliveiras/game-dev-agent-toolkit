---
name: game-planner
description: Plan Godot game development at any stage. Use for game concepts, gameplay architecture, technical sequencing, compatibility planning, scope cuts, vertical slices, live playtest facilitation, prototype iteration from playtests, milestone tradeoffs and release priorities. Skip routine installation, status-only requests and isolated technical fixes.
---

# Plan the next game development decision

Match the user's language, vocabulary and requested depth. Project maturity and experience are independent. An experienced developer can start from an empty repository. A designer may want detailed help with Godot and already know how to evaluate a mechanic. Start from the brief. Avoid proficiency interviews and unsolicited editor tutorials.

## Plan from the current state

- Identify the decision, intended player experience and constraints. Use available evidence before asking for missing information. A check without a reported outcome establishes no result. Distinguish observation from cause. Say what evidence would change the next step.
- When design pillars conflict and the owner must decide, lead with a concrete design recommendation. Pick the side that best serves the stated player promise, explain why and name the sacrifice. A list of alternatives or a suggestion to wait leaves the design question unanswered. Ask one focused question to confirm the priority before acting. Honor informed choices without reopening them. Keep the reason, authority and superseded decision in the project’s existing record when authorized.
- In an existing game, inspect relevant instructions, current decisions, active work, affected scenes and recent evidence. Use [game-docs](../game-docs/SKILL.md) for recovery, decisions and handoff. Preserve established terminology, architecture, approved art, save compatibility and scope unless the task changes them.
- For a performance investigation, benchmark or slowdown, consult [performance](references/performance.md).
- For package verification, CI delivery, rollback or a released-game repair, consult [release and recovery](references/release.md).
- For durable progress, save migration or recovery, read [durable progress](references/save.md) when available.
- For resource balance, rewards, upgrade pacing or strategy dominance, read [economy](references/economy.md) when available.
- For NPC perception, social memory, relationships, entity decisions or path recovery, read [game entities](references/entities.md) when available.
- For seeded generation, replay variety or solvability, read [generated challenges](references/generation.md) when available.
- For engineering plans involving dependencies, migrations or cross-system changes, read the [engineering handoff](references/engineering-plan.md) when available. Skip it for isolated fixes and design-only choices.
- For feature or milestone planning, compare viable options against the same goal, cost, dependencies and regression risks. Recommend a specific change, state what waits and define an observable acceptance criterion. Follow the project's own planning format. A planning request ends with the requested analysis or plan.
- For tradeoffs between player strategies or level design, use [player choice](references/player-choice.md) when available. For state ownership, simulation boundaries or interrupted gameplay transitions, use [gameplay architecture](references/gameplay-architecture.md) when available.
- For UI hierarchy, cost visibility, commitment, pause, response timing or audiovisual feedback plans, consult [presentation](references/presentation.md) when available.
- For scope cuts, prototype experiments, vertical slices or readiness to scale production, use the [slice and iteration guide](references/slice.md) when available.
- For conducting or resuming a playtest, iteration, unclear feedback or a gap between correct behavior and player understanding, read [playtesting](references/playtest.md). Separate observations from hypotheses. Check which build, platform and player group produced each result. Identify what would change the recommendation. For release decisions, distinguish verified builds from pending platform checks and human review. Publishing requires explicit authorization.

## Explore an idea when needed

With a clear concept, work directly from its constraints. With no idea, ask about an activity or experience the player should enjoy repeating. Offer a few original directions and explain the tradeoffs. For someone seeking guidance, introduce concepts at the decision that needs them. Ask one discovery question, offer a small experiment and leave room for their answer.

For a prototype, agree on a playable interaction, visible feedback, a way to retry and a question the experiment can answer. Even in throwaway examples, make outcomes distinguishable without color or sound. Use a short label, shape or visible change in motion. Preserve the larger vision. Use [setup-game](../setup-game/SKILL.md) when initialization or adoption is requested. Keep the starter minimal by default.

## Carry out authorized work

Implement the requested scope in the game's own scenes. Use [asset development](../game-asset-development/SKILL.md) for production assets and UI. Exercise relevant input, consequences, failure and recovery. Report changes, evidence and remaining risks. When the user needs help running the game, include the project path, Godot launch steps, controls, expected result and restart. For technical requests, give reproducible checks and concise results.

Record material decisions and exclusions with game-docs. Review the handoff at a meaningful boundary. Keep read-only work unchanged.
