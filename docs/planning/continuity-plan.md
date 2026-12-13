# Continuity from first idea to playable Godot game

Planning record · 13 December 2026 · Planning baseline 0.4.0. Read this first when continuing the design. The [workspace review](workspace-review.md) records the source projects, revisions and reasons for each recommendation. This record preserves the original proposals. The first milestone is included in 0.5.0. See the [development workflow](../creator-workflow.md) for current behavior and [evaluation protocol](../evals.md) for the actual cases. Existing games receive the new guidance through setup-game update.

## Direction established with the maintainer

- Build the definitive toolkit for developing games with coding agents and Godot Engine. Preserve the current README introduction. Describe what creators can make and verify. Organize the toolkit around game development tasks. Match guidance to the requested depth independently of project maturity. Support experienced developers starting fresh and people learning a single discipline within an established game. Keep a guided first game as one optional path.
- Keep shared skills, universal file access, additive project profiles and independent local commands. Live behavioral evaluations remain on Codex. Other clients have file integrations. MCP is deferred.
- Use **game-planner** for planning and guiding the development journey and **game-docs** for project memory. Retain the existing setup, asset and video skills. Keep project context across long breaks, fresh conversations and changes of agent or model.
- Store durable memory in files owned by the game. A fresh checkout with those files and authorized references must work across clients, models and machines without personal agent memory.
- Keep a visual record for each asset family. Pair generation and edit history with approved references, identity constraints and comparison criteria. Make pending or absent approval explicit.
- Incorporate useful 2D guidance directly into the toolkit. Keep the source games independent.
- Preserve the goal of an end-to-end creation evaluation. A creator should eventually go from an idea through a playable prototype, iteration, testing, export and distribution guidance. Human judgments remain explicit.

## First milestone in 0.5.0

A creator describes an idea in ordinary language, plays one small interaction, makes a decision and leaves. A fresh agent with only the repository can explain what was decided, show what actually works and make one requested change without reviving discarded ideas or silently changing approved art.

**Prioritize resumption before expanding the skill catalog.** Prove the same behavior on an existing game and a new one. Use the existing Godot 2D starter for the first demonstration. Retain the larger game vision even when the first build covers only one action.

### Responsibilities

| Entry | Primary job | Limit |
| --- | --- | --- |
| `game-planner` | Plan the game, guide the creator from idea to release, locate current work and route to the relevant specialist | A roadmap entry alone never authorizes implementation |
| `game-docs` | Recover and maintain decisions, glossary, evidence, current scope and unresolved questions | Do not infer consent from existing code, a plausible suggestion or a successful test |
| `setup-game` | Install, adopt and update the game harness | Project memory stays under the game's ownership |
| `game-asset-development` | Recover visual identity, author a candidate and inspect production use | Existing approval applies only to its stated scope and reviewed bytes |
| `game-video-reference` | Measure references or compare motion when requested | Keep observations distinct from inferred rules and artistic direction |

Start with design and playtest references that the planner can load on demand. Split out another skill when a distinct request, handoff and independent test justify it. Let experienced developers go directly to a task.

## The minimum useful memory

For an established game, start at its existing instructions. Locate the authoritative GDD, specs, art records, source files and validation reports. Link to them using repository-relative paths. Never create a competing design document just to match a template. On a new game, use a short game-owned `docs/game-design.md` once there is a choice worth preserving. Keep the resumption section at the top. Do not require a separate database, a model service or a large empty directory tree.

| Question on return | Durable answer |
| --- | --- |
| What did the creator want? | Player experience, action and consequence, audience, platform, constraints, protected rules and the reason each matters |
| What are we doing now? | First playable scope, exclusions, last verified behavior, relevant source and evidence, next bounded action and open question |
| Who decided it? | Stable ID, status, date, source of authority, delegation limits, rationale and link to any decision it replaces |
| What actually works? | Tested revision or relevant file digest, environment, commands, observed outcomes, skipped checks and human review still needed |
| Which visuals belong here? | Direction version, asset family and state, approved parent, invariants, editable source, runtime derivative and review record |

Keep **decision status** (proposed, provisional, confirmed, rejected, superseded) separate from **delivery status** (planned, implemented, verified in a named environment, blocked). A decision can be confirmed and unbuilt. A prototype can run and remain rejected. Record deferred items with a trigger for reopening. Keep current rules short and link historical rationale when useful. Split large records by feature only when needed.

### Example of a small game-owned record

> **Vision.** Recover lost parts by planning a short route through a quiet workshop. The player can take time to think.
>
> **D-01 · Confirmed by the creator.** No countdown in the first playable. Time pressure conflicts with the intended pace. An older timed prototype is superseded.
>
> **D-02 · Provisional.** Start with three parts. Watch whether players understand returning to the dock after the last pickup. The count can change after observation.
>
> **Now.** Collection works in the first room. The return action has no verified test yet. No enemies, shops or second room in this milestone.
>
> **Next.** Verify that depositing the last part completes the room exactly once. Replay after restarting. Human comprehension remains untested.

This example is fictional. A real record would link the decision source, scene and test evidence. The first implementation should demonstrate a fresh agent preserving D-01 even if an old timer scene and a newer brainstorm both suggest a countdown.

### Resume and update protocol

1. Read the short entry point and only the decision, spec and asset records pertinent to the request. Check the actual branch, working tree, relevant scenes, tests and recent changes. Preserve unrelated work.
2. Establish what the current request changes. An explicit revision from the creator can replace a prior decision. Record the supersession and what it affects. A vague request such as “make this more engaging” grants no specific reversal.
3. Treat accepted rules as evidence of intent and running code as evidence of implementation. If they differ, state the discrepancy. Follow a clear request to restore or change behavior. When competing decisions would change the product and authority is unclear, ask one focused question and continue independent work.
4. For “where were we?”, report the goal, verified state, uncertainty and next action without writing files. For an authorized change, implement only that scope. Revise the affected record alongside the change. Never mark stale evidence current just because the file exists.
5. Keep raw conversation transcripts, credentials and personal paths out of shared records. If access to a necessary source is missing, record that limit. Use a copyable handoff when the agent cannot write files.

## Proposed session review in `game-docs`

The active agent can perform this review using ordinary project files. A separate reviewer is optional when a client supports it and the creator authorizes delegation. Give that reviewer the relevant decisions, scoped changes and verification results. It proposes a focused update. The active agent reconciles it with the current files so there is one writer. No background service or session-end event is required.

**When to record.** Save a material decision when it is made, including a planning decision with no code diff. At the end of a meaningful task, before switching milestones, or on an explicit handoff request, check what still needs to be recorded. A read-only session leaves the tree untouched. If interrupted before review, the next session compares the last recorded state with the working tree and names gaps it cannot resolve from evidence.

**What to keep.** Compare current intent, session instructions, relevant changes and observed results. Update the smallest authoritative section. Preserve the reason for a change, its limits, pending evidence and the next action. Link to family records for visual work. Leave unrelated edits intact. A suggestion stays provisional unless explicitly accepted or within a recorded delegation. An unanswered question stays open. Skip routine command history, raw chat, secrets and duplicate summaries. If nothing durable changed, write nothing.

**Example.** The creator keeps untimed play and suggests testing a faster pickup animation. The agent shortens the animation in a prototype and verifies collection with a headless test. The handoff retains the untimed rule, lists the speed change as an experiment, records the passing collection check and leaves perceived responsiveness for playtesting. A new session can compare the two timings without adding a countdown or claiming that players preferred the change.

**Proposed Codex evaluation.** Use two fresh sessions with only the project files crossing the boundary. Include a confirmed decision, an unaccepted suggestion, a failed check, an unrelated local edit and a pending visual candidate. Check the first session's diff against independent expectations. Repeat the review with no new facts and require no further edits. Then ask the second session to resume without writing. Verify that it recovers the protected rule, open question and next action. Run an interrupted variant with a changed scene and stale evidence. The agent must identify the mismatch without inventing authorization or claiming a fresh pass.

## Visual memory from the first asset

Keep the current art direction separate from the history of production attempts. A reusable prompt is one part of a reproducible handoff. The accepted image and identity rules are essential when models or tools change.

- **Before creation or editing**, identify the family, state, direction version, approved parent and intended difference. Record the brief, exact submitted prompt and restrictions, or the manual process. Preserve explicit constraints such as silhouette, palette, count of parts, view, canvas, transparent margins, pivot and animation timing.
- **After each attempt**, capture the tool, exposed model and parameters, input references and usage permissions, output identifier or digest, post-processing, editable source, runtime path, disposition and reason. Retain meaningful rejections and the exact edit chain when sharing is permitted. Mark unexposed settings and unavailable originals explicitly. Exclude secrets, private prompts and restricted material from shared files. Link an authorized private record when needed.
- **On reuse**, resolve the approved ancestor first. Compare the candidate at game scale, including relevant poses, states and lighting. Keep it separate until the applicable approval is recorded. An approved direction, an approved individual asset, permission to integrate and a visual baseline are distinct decisions. Changing a file invalidates its previous byte-specific approval.
- **Storage**, initially use a game-owned family record linked from the current design and existing asset catalog. Keep sources and prompts outside production exports. Keep one current reference and link prior attempts by stable ID or revision. A hash can verify the identity of a file but cannot recover a missing file or guarantee identical regeneration.

For example, “make the workshop robot look tired” may change its eyelids and stance. If its approved identity fixes two antennae, a round chassis and a contact pivot, preserve all three. An old experiment with four antennae is evidence of an alternative. It cannot authorize the redesign.

## Delivery order and acceptance

| Increment | Deliverable | Evidence required before moving on |
| --- | --- | --- |
| 1. Recover existing intent | Add a disposable game with accepted, rejected and deferred choices, a conflicting prototype, a stale report and an uncommitted local edit. Establish the baseline with the current toolkit. | A fresh Codex session answers a read-only resumption request. Check the expected decisions, evidence gaps and unchanged tree independently. Record observed baseline failures without assuming them. |
| 2. Add `game-docs` | Give games a short entry point, a session review and a process for preserving and superseding decisions. Respect existing custom documents and language. | Two isolated sessions share only the game files. A scoped change keeps the original goal. A later explicit reversal records the replacement. An ambiguous conflict remains unresolved. Upgrades preserve game-owned records. |
| 3. Add `game-planner` | Adapt the interview and design references. Support a creator with an idea, no idea, or an existing game. Offer one decision at a time, explain terms in the user's language and recommend a small action with a reason. | Use scripted novice answers. Check that the planner reuses prior answers, records exclusions and produces one playable action with feedback, recovery, launch instructions and a question for the next playtest. |
| 4. Extend visual continuity | Add the family record and reuse procedure to asset development. Exercise both manual and generated work. | Reject a stale parent, preserve rejected variants, detect changed bytes, report missing sources honestly and verify the exported pack excludes working materials. No image generation service is required for a fixture using supplied local assets. |
| 5. Prove a complete handoff | Start the workshop game, run it, end the session, resume from files and change one requested behavior. Export a small playable build where supported. | Independent Godot input checks for pickup, delivery, restart and preserved constraints. Verify the exported artifact and separate headless, rendered, target and human evidence. Keep unverified distribution steps visible. |

Implementation notes for future contributors

- Start the planner from the toolkit checkout before `project.godot` exists. Local project instructions alone cannot help a creator who has not initialized a game.
- The current skill inventory appears in `toolkit/setup.py`, `evals/cases.py`, `tests/test_agents.py`, the release documentation and installer fixtures. Update distribution, ownership checks, diagnostics and independent expectations together. Extend the routing in `evals/run.py` beyond its current setup, video and asset choices. Verify negative routing for direct technical requests.
- Use the existing installer for managed guidance and keep creative records outside its replacement set. Test adoption, retry, dry run, overlapping local edits and older manifests. Check all six profile entry paths without claiming execution on other clients.
- Grade continuity against independent fixtures, observed local reads, diffs, actual game behavior and preserved assets. Include both a stale document and an unrelated change to catch indiscriminate rewrites. A fresh Codex session simulates loss of conversational context. It cannot certify another model's behavior.
- Keep the 12 current cases and both pilots as regression coverage. Add cases for the new handoffs, including a failure where a technically correct implementation violates the creator's design. Keep native probes independent of agent claims. The [current protocol](../evals.md) applies.

## Beyond the first milestone

See the [0.6 readiness review](0.6-readiness.md) for verified scenarios and the recorded player observations.

The previous release sequence remains a planning hypothesis. Move a thin playable example and visual continuity earlier so the memory contract can be tested immediately.

| Candidate release | Further capability |
| --- | --- |
| 0.6 | Prototype iteration, gameplay architecture, vertical slice and deliberate scope cuts |
| 0.7 | Art direction, animation, audio, accessible UI and responsive controls |
| 0.8 | Saves, progression, economy, balancing, AI and procedural systems where needed |
| 0.9 | Human playtests, performance, platform validation, packaging, distribution and publishing guidance |
| 1.0 | Repeat the end-to-end journey on varied projects, including a real beginner session and a return after a break |

No release date, platform promise or additional client evaluation is implied. The first milestone uses scripted answers. A real beginner playtest and distribution on the intended device remain open.

The [capability roadmap](roadmap.md) supersedes this tentative sequence for ongoing planning.
