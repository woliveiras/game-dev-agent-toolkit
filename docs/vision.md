# A development harness for Godot games

The Game Development Agent Toolkit gives an AI coding agent a working environment for a game over its lifetime. A developer should be able to change models, resume after a break, ship an update and diagnose an old save using the project's own records and executable checks.

The unit of work is the developer's current task. An experienced engineer can start with an empty project and a precise brief. An artist working on a released game can ask for a guided introduction to replay debugging. Expertise belongs to the task. Avoid storing a global proficiency label. Use the user's words, the game's actual state and the evidence available for the decision.

## What should survive a change of agent

Keep creative decisions, design constraints, source references, tests and reproducible commands in the game. A new collaborator should be able to distinguish the approved direction from a trial, locate the relevant code and reconstruct the last verified result. Keep private conversations and machine-specific settings outside these records. The game must still run without the agent.

## A decision rule for contributions

Describe the recurring development problem, the smallest useful intervention and the evidence that would show a better outcome. Compare with the same task without the intervention when practical. Preserve existing project ownership, support explicit file reads across clients and keep a direct path for isolated engineering work. Planning, implementation and publication each require appropriate scope.

For current tasks see [development workflows](creator-workflow.md). For the design decisions behind the first milestone see the [continuity plan](planning/continuity-plan.md).

## Six pillars

| Responsibility | How to use it | What to keep or inspect |
| --- | --- | --- |
| Specialized knowledge | Select the relevant [project skill](agents/generic.md) for a task. Follow its references only when needed. | A decision grounded in project constraints, including why other alternatives wait. |
| Project memory | Use [game-docs](../skills/game-docs/SKILL.md) when resuming or handing off. | Approved decisions, experiments, superseded choices, evidence and next action. |
| Experimentation | Inspect the actual scene through the [Developer Hub](../README.md#project-commands) or compare a gameplay recording. | Reproduction steps, inputs, build, changed parameter and observations. |
| Deterministic validation | Run the [game checks](validation.md) and existing project tests. | A reproducible result with explicit failures, skipped checks and remaining human review. |
| Development process | Choose a bounded increment through the [development workflow](creator-workflow.md). | The requested change, acceptance criteria, risk and scope boundaries. |
| Agent evaluation | Run [behavioral evaluations](evals.md) on disposable projects. | Measured behavior, local skill reads, evidence of regressions and limitations. |

For example, when a pause menu leaks an input, recover its focus contract, replay the gesture, repair the production scene and verify the next distinct action. Retain the regression in the game. If agents repeatedly miss this failure, reproduce it in the toolkit's behavioral suite. A direct fix can follow this path without a new planning exercise.

See the [capability roadmap](planning/roadmap.md) for proposed work and dependencies.
