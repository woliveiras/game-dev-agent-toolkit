# Hand off a reversible engineering change

Start with the approved behavior and one concrete example of what must survive. Inspect the active spec, relevant scenes or scripts, callers, stored data and test commands. Resolve stale prototypes against decisions. Mark missing evidence. Ask only when an unresolved choice changes what can safely ship.

## Choose the size of the plan

For an isolated repair, give the failing example, smallest fix and regression check. For work spanning owners or versions, trace a player action through input, state change, presentation and storage. Identify which part owns each decision and which consumers depend on it. Name the failure that makes order matter.

Reuse the team's format. If the project needs separate artifacts, keep decisions and risks in plan.md, a dependency-ordered checklist in tasks.md and observable examples in acceptance.feature. A short handoff can hold all three. For planning only, return the handoff in the response and leave the checkout untouched.

## Sequence by risk

1. Name the smallest change another session can implement and verify on its own. Give actual paths, interfaces, the first failing example, expected result and runnable check. Include implementation and tests in the same increment. State what must remain untouched.
2. Connect later increments to specific prerequisites. Separate reversible changes from commitments such as publishing a new format. For persistent data, test reading existing and current samples before enabling writes. Preserve valid zero values. Check repeat loading, interruption and unknown versions without replacing live state or original bytes.
3. Separate local test failures from rollout failures. During implementation, diagnose, fix and rerun within scope. An expected failing test or a correctable fixture mismatch should not trigger an automatic rollback. For deployment, name the specific stop condition, how to revert and what proves recovery. Reverting code alone may strand newer data. Identify a compatible reader or a verified backup before crossing that boundary.
4. Distinguish tests to run from results already observed. Derive expected values from approved examples. For serialized data, compare the contractual values after parsing and check the types that matter to the game. Include a realistic fault the test must detect. Separate machine checks from player or device review.

Example: when introducing checkpointed puzzles, first replay a recorded command stream into a fresh puzzle and compare the expected board at the restored tick. Change one command to prove the comparison can fail. Connect autosave only after restore works, then interrupt a write and recover from the last complete checkpoint. Keep the existing level editor outside the change.

Finish with enough context for a fresh collaborator to start at the first open step without reopening settled decisions. Explicitly defer unrelated requests. Record durable changes through the game's existing memory workflow when authorized.
