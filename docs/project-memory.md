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
