# Prompts for working on a Godot game

Open the **game** in your agent after [setup](getting-started.md). Copy one request at a time. Use your own language and replace the example rules, observations and time limits with yours. Keep private logs, credentials and personal information out of prompts. A client with no terminal access can propose changes but cannot verify them locally.

| If you want to… | Start here | Expected changes |
| --- | --- | --- |
| Find a small idea | [Explore](#explore-an-idea) | Chat only |
| Decide whether a mechanic works | [Prototype](#plan-one-experiment) | Chat only |
| Build a first interaction | [Implement](#build-one-interaction) | Game, tests and relevant notes |
| Understand an existing project | [Resume](#return-to-an-existing-game) | Chat only |
| Check a risky technical change | [Plan a migration](#protect-existing-saves) | Chat only |
| Inspect a real component | [Field Survey](#inspect-the-demo) | Chat only |
| Observe a player | [Playtest](#interview-a-player) | Chat unless recording is authorized |
| Carry decisions forward | [Handoff](#close-a-session) | Relevant records only |

The natural-language prompts work as requests in any client with access to the project. Only Codex CLI has behavioral evidence. With the [Codex profile](agents/codex.md), select `$game-dev` in the composer and add the task. These are **chat messages**, never terminal commands. The four starting points are `$game-dev prototype`, `$game-dev resume`, `$game-dev playtest` and `$game-dev handoff`. A prompt limits the requested scope. Use client permissions to enforce read-only access.

## Explore an idea

For an empty starter, try this before choosing a genre.

> Read AGENTS.md and the local game-planner skill. I have one evening and a keyboard. I don't have a game idea yet. Help me choose something I'd enjoy making. Ask one question about what the player would enjoy doing, then wait. Leave the project unchanged.

Expect a question you can answer without knowing engine terminology. If you already have a mechanic, skip discovery.

## Plan one experiment

> Read AGENTS.md and the local game-planner skill. Can players learn when to dash across a pit? I have one room and one afternoon. Plan a playable test with a visible consequence, a mistake and a retry. Tell me what to observe and which result would change your recommendation. Planning only. Leave files unchanged.

Look for a difference between a player who understands the timing but misses and a player who cannot explain the miss. Those observations call for different changes. A proposed success threshold is a hypothesis. [See the prototype workflow](agents/codex.md#plan-a-playable-prototype).

## Build one interaction

Use a new minimal game. This request authorizes implementation. Substitute the interaction you chose if you already have a plan.

> Read AGENTS.md. Build an untimed workshop in the main scene. Right Arrow collects one part, Enter delivers a held part and R restarts. Show what changed with text. Prevent duplicate deliveries. Add tests for an empty delivery, a successful delivery and restart. Keep the Developer Hub separate. Run the relevant tests and explain what I can try with F5. Do not commit.

In Godot press **F5**. Try Enter first, then Right Arrow, Enter twice and R. You should see a single delivery before restart. Compare what you see with the test results. [Continue a first game](first-game.md) or [plan the next feature](creator-workflow.md).

## Return to an existing game

> Read AGENTS.md and the local game-docs skill. Where did we stop? Compare the current decision with the main scene and the last test. Keep their IDs. Separate approved work from implemented work and tell me which check is next. Flag any disagreement before proposing edits. Leave all files unchanged.

If earlier decisions live above the Godot directory, give the agent access to the containing repository and identify the intended game. Ask for the source of any surprising claim. [See project memory](project-memory.md).

## Protect existing saves

For a project with an existing save system, give the agent the actual compatibility requirement.

> Read AGENTS.md and the local game-planner skill. We want checkpoint saves and must still load our existing saves. Inspect the reader, writer and tests. Propose a reversible first change, a failing example and a rollback check. Explain how you will distinguish an absent field from a valid zero. If any evidence is missing, identify it. Do not edit files or open real player saves.

Expect a specific fixture and a safe order of changes. A proposal alone cannot establish compatibility. [See technical handoffs](creator-workflow.md#hand-a-technical-change-to-another-session).

## Inspect the demo

In [Field Survey](getting-started.md#exercise-a-complete-example), try a read-only inspection first.

> Read AGENTS.md and the local game-asset-development skill. Find the suit integrity bar in the gallery catalog. List its registered states and values, identify the production scene and propose one missing boundary case. Leave all files and baselines unchanged.

Compare the answer with the health stories in `playgrounds/catalog.json`. Inspect the actual control with `./game-dev playground ui --fixture health:critical`. A catalog entry does not prove that the rendered state is legible.

## Interview a player

Use a playable game. Let the player speak before offering a theory.

> Read AGENTS.md and the local game-planner playtest guide. I finished my first delivery and left the window open. Interview me one neutral question at a time. Ask what I noticed before naming any cues. Wait after each question. Keep notes in chat and leave files unchanged.

Answer normally. Mention prior experience or help. Say “Pause here” to keep a checkpoint in chat or “Stop now” to end. [See the interview protocol](agents/codex.md#conduct-a-playtest).

## Close a session

Use the conversation where the work happened. Start with a preview when you want to review the proposed edits.

> Read the local game-docs skill. Preview a handoff for this session. Identify decisions, reasons, actual implementation, test results and one next check. Keep proposals separate from approvals. Show the proposed changes in chat only. Do not edit files.

After reviewing the preview, authorize the record update in the same conversation.

> Update only the relevant game records with the confirmed decisions, evidence and next check from this session. Preserve history and unrelated edits. Ask before changing anything if approvals conflict. Skip duplicate entries. Report the changed paths. Do not implement or commit.

Review the diff. In a new conversation, try [the resume request](#return-to-an-existing-game) and compare the answer with the record. A fresh agent can recover only what it can access.
