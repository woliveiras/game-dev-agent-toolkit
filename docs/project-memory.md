# Resume a game that predates the toolkit

Start with the project you have. A short game may need only one current note. A larger game may already have a design document, open specs, decision IDs, asset families and build reports. Keep those sources where the team uses them.

## Choose the right folder

For a repository with `game/project.godot`, `docs/` and `specs/`, open the **repository** in the agent so it can see both the game and its records. Run setup against the **Godot folder**. Preview from the repository root before adopting. For a project with an existing manifest follow the [update instructions](getting-started.md#adopt-or-upgrade-a-game).

```sh
setup-game init --existing --path game --dry-run
```

Check the proposed instruction changes, the game’s custom tools and any name collisions. Apply by removing `--dry-run` only when ready. An installation under `game/` does not edit the parent's instructions. If your client starts from the repository root and misses the local skills, add a pointer to your existing root instructions or include it in your request.

> The Godot project is in game/. Read game/AGENTS.md and game/.agents/skills/game-docs/SKILL.md. The current design index is docs/README.md. Follow the relevant decision links and open spec only. Do not edit anything.

Adjust those paths for the game. If the agent can only access the Godot directory, open the enclosing repository or supply the relevant records explicitly. Keep unrelated repositories outside the session.

## Review during development

For an explicit end-of-session review in Codex CLI, [`$game-dev handoff`](agents/codex.md#hand-off-a-session) can update the game records. Append “Preview only” to keep proposed edits in chat. In a fresh conversation, [`$game-dev resume`](agents/codex.md#resume-a-game-with-a-shortcut) reads the preserved records without editing them.

The installed instructions direct the active agent to check affected records as part of ordinary work. No separate reviewer, background service or closing command is required. The client must load and follow the instructions. Existing games receive these changes through [setup-game update](getting-started.md#adopt-or-upgrade-a-game).

Before editing, compare the affected decision and implementation. An approved four-delivery rule and a scene with five deliveries call for a question if nothing explains the difference. Preserve both until the owner answers. An explicit request to replace the rule or an open task describing the unfinished migration provides context to proceed within scope.

Before finishing an authorized change, reconcile the affected record and pointer. Preserve earlier decisions, unapproved ideas and test results tied to older revisions. Mark checks needing a rerun. Report the changed records and reason. A repeat with no new facts should produce no diff. For read-only work, restricted edits or previews, report gaps without writing outside the request.

### What the writer checks before finishing

The active agent reviews its draft before the final reply. It compares the requested outcome with the diff, affected systems and saved data, then checks decisions, links, tests and approvals. It inspects the final diff for unrelated edits, duplicate notes and claims that exceed the evidence. The [architecture decision](planning/roadmap.md#memory-architecture-decision--16-december-2026) records why the toolkit uses this approach.

For example, adding a courier preview from an approved family should leave a link to the parent and an explicit pending review of the new instance. A scene check can confirm the source and scale. The owner still decides whether the result looks right.

Distinguish permission to edit from the verification method in your request.

> Finish the courier preview within the project's normal write scope. Verify by inspecting the files because Godot is unavailable. Leave visual approval to me.

> Audit the courier preview without changing any files. Report gaps and the next check.

The first allows the writer to maintain affected records. The second keeps the full project unchanged. Neither requires a command to start a second agent.

### Preserve an informed design choice

When a creator accepts a tradeoff, record who had authority to decide, which decision changed, why it changed and whether the game implements it. Use the existing log or current brief. A role is enough when the project does not require names. For example, a director might approve the following change.

> D-4 replaces D-3. The game director approved a two-second recap so players can see what caused a failure. The slower retry is an accepted cost. The build still retries immediately. Implementation and player comprehension checks are pending.

Keep D-3 as history. Link the current brief to D-4 when the scope permits it. If the log has a fixed format, preserve it and use the project's approved place for supporting context. Report any remaining conflict. A later agent can now implement the decision without asking the director to make it again. Never infer approval from a suggestion, a passing test or a newer timestamp.

## Reusable requests for an agent conversation

Use these as messages in the agent session. The agent can respond in your language. No shell command or additional plugin is required.

**Resume without changing files**

> Recover the last approved player experience, its decision ID or source, and the next unfinished action. Compare the current scene and local edits with the last verified build. Which conclusions are stale? Leave files unchanged.

**Check an old mechanic before changing it**

> Find the current rule for spending a charge and any decision it replaced. Identify the owner of the actual debit, its consumers and its regression test. Tell me where the implementation differs from the approved rule. Stop after the review.

**Continue a visual family**

> Locate the approved parent, its digest, generation and editing history, rejected variants and runtime comparison. Identify the constraints for a new character and any missing evidence. Do not generate or approve assets yet.

**Close a session**

> Review this session against the diff. Update only the affected project records. Keep decisions, experiments and tested results distinct. Link the next unresolved check, preserve local edits and avoid duplicating history. If nothing durable changed, leave every file untouched.

## Keep the current state small

For a new record start with a short handoff. In an older game, link the same information from the existing entry point. This example uses illustrative IDs.

| Current question | Authoritative source |
| --- | --- |
| What did the owner approve? | D-11, free retries, replacing D-02. |
| What is running? | Depot scene requires three deliveries. Review the uncommitted scene change. |
| What is verified? | The last test covered two deliveries. Rerun T-7 before relying on it. |
| What should remain untouched? | Approved family ART-6. Variant ART-8 was rejected. Enemy work remains deferred. |

Link to the owning record for each fact. Keep archived experiments out of the active reading path. When a rule changes, link the replacement in both directions. Keep private conversations and credentials out of the project.

Open a fresh session and try the first request. Verify the cited files and the next action against your own expectations. If the agent misses an important decision, repair the link or clarify the status at its source before adding more documentation. See the [record guide](../skills/game-docs/references/record.md) for additional fields.

## When old notes start crowding out the decision

If a game already has a long history, leave the original record in place. Put the current decision links and open question near the top of the existing entry point. Prefer stable headings or IDs over line numbers. For example, a short index might read:

> Current scope — see D-11 in the design log. It supersedes D-02.
> Approved visuals — see ART-6 and its source review.
> Open task — see T-7 in the test plan. The last result predates the scene change.
> Session archive — consult only to resolve a specific conflict or dependency.

When the owner changes a decision, update the authoritative record and its pointer together. Keep the rest of the history available. Do not copy every session into the index. Try the same recovery request from a fresh session and compare the cited decisions before and after the edit.

In a [controlled study](../evidence/0.10-memory.md#matched-entry-points), a short pointer helped readers avoid unrelated notes. A stale pointer can still mislead a reader. Verify that the linked decision exists and has not been superseded before implementing it.

For many files, group links by the question a developer needs to answer. A campaign entry can link its active design decision, scene owner and last test. A visual entry can link the approved family and review. Let each area maintain its own short entry once the top-level list becomes difficult to scan. Check for later replacements and broken links. Keep existing paths and search the original records when a pointer looks stale.

File count alone is a poor trigger. Add a link when repeated searches return conflicting versions or require opening unrelated files. The [single-log comparison](../evidence/0.10-zilda.md#search-in-long-histories) did not measure scattered records.

## Maintain a decision over several sessions

Suppose D-37 charged a ticket to retry. The owner now approves free retries to encourage learning. The game still charges a ticket. A recent brainstorm suggests adding a timer.

| Record | What belongs there |
| --- | --- |
| Design log | D-101, approved by the owner, replaces D-37. Free retries let players experiment. Keep the old reasoning available. |
| Current handoff | Link D-101, identify the implementation gap and name the next unfinished check. |
| Production code | Leave the ticket cost untouched when the request covers documentation only. |
| Test evidence | Keep an earlier passing result tied to its exact build. Rerun after changing the implementation. |
| Ideas | Keep the timer unapproved. No new task follows from mentioning it. |

In an append-only log, record the old ID in the replacement and point the active index at the new ID. In an editable log, add a reciprocal link where useful. Use one canonical decision. When a session yields no new facts, another review should leave the files unchanged.

**Check for a stale handoff**

> Compare the handoff against the authoritative decisions, actual scene and last verified build. Follow any replacement chain. Report what the owner approved, what a player would encounter today and which claim still needs a test. Keep the project unchanged.

**Repair the pointer after confirming the discrepancy**

> Correct only the outdated link in the current handoff. Preserve the earlier rationale, unrelated edits and pending checks. Do not implement the decision or mark the test as passed.

If two approvals disagree and neither supersedes the other, ask the owner before changing the pointer. If the index is missing, start with the game's instructions and design entry point. A missing link alone is no reason to redesign the project.

## Check a real return after a break

Use an unfinished, low-risk task in a project you own. Before pausing, finish the ordinary handoff and keep a separate owner checklist outside the agent workspace. Include the approved decision and reason, rejected alternative, current implementation, unfinished check, protected local work and intended next action. Record when you stopped and the revision or working state. Keep any private references in the game’s own records.

After a real interruption, open a fresh conversation with the project files. Use the read-only request above without supplying the answers or previous conversation. Compare the first response with the owner checklist before giving hints. Record the time away, the first discrepancy, help needed and the owner's decision. When authorized, run the pending check and compare its result with the prior evidence. Verify that a repeated review adds no duplicate entry.

Keep automated simulations and human returns separate. A match after a new process says nothing about whether the handoff still makes sense to the owner weeks later.
