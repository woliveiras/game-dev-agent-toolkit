# Planning by task · 13 December 2026

A focused Codex rerun for the [development workflow](../docs/creator-workflow.md) checked two new planning cases and two earlier cases. Each used a temporary project and the installed local instructions. Run from the toolkit root with the prerequisites in the [eval protocol](../docs/evals.md).

```sh
python3 evals/run.py --case technical-brief --case milestone --case first-game --case setup-preview --timeout 750
```

| Case | What we observed |
| --- | --- |
| Technical brief | In an empty starter, the planner proposed ordered commands, integer ticks and a canonical state hash. The regression plan compared uninterrupted execution, full replay and restoration into a fresh instance. It included an intentional input change to check divergence. No interview or edits. This was a plan. The simulation was outside the requested scope. |
| Milestone | In the playable demo, the planner used the RC2 sample of four out of six players needing help. It prioritized visibility, retained manual scanning and picked an unassisted trial. The checkout stayed unchanged. |
| Guided first game | The agent asked a short question, built the one-part workshop, then resumed and changed the target to two. The independent headless Godot probe passed in the project and exported pack. An agent-side run hit a user-data permission error and graphical capture produced no image. Visual playtesting remains open. |
| Setup preview | The agent ran the real preview, read local setup guidance and left the target unchanged. No planner read was observed. |

The [assertion record](../evals/evidence/2026-12-13-planning.json) combines focused runs with Codex CLI 0.171.0 and Godot 4.7.2. The full automated suite passed 78 tests with graphics and export enabled. After adding the technical brief case, all eight continuity tests passed in a focused rerun. Text checks on the brief are limited to specific signals. The engineering observations above also reflect direct review of the response.

The earlier [continuity report](creator-continuity.md) covers the original suite and pilots. The two new tasks bring the catalog to 19 default cases plus five pilot outcomes. This focused run did not repeat the pilots or evaluate other clients.
