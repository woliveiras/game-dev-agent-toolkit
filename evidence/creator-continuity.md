# Creator continuity checks · 13 December 2026

This development snapshot covers the [creator workflow](../docs/creator-workflow.md). Run the [Codex protocol](../docs/evals.md) to repeat the tasks. The [compact results](../evals/evidence/2026-12-13-continuity.json) retain assertion outcomes and skill observations. Raw events, working directories and client paths stay local.

## Results

- All 77 tests passed in 123.140 seconds with graphics and export enabled. Run `GAME_DEV_TEST_GRAPHICS=1 GAME_DEV_TEST_EXPORT=1 python3 -m unittest discover -s tests -v` with Godot and the video tools available.
- All 17 default Codex tasks passed, including the five creator tasks below and 12 earlier regression cases.
- Both pilots passed. Beacon and the adjacent HUD label each passed in control and candidate conditions, including routing. Keyboard pause passed in a separate run. These five outcomes bring the total to 22 with 185 passing assertions. The paired results alone establish no advantage for either arm.

## What survived a fresh session

| Task | Observation |
| --- | --- |
| First game | A planning question left the starter untouched. A scripted answer led to a playable room. A new session changed the target from one part to two. Both design files included F5, keyboard controls, the untimed room without enemies and a question for the playtest. The second explicitly identified the displaced one-part target. |
| Resume | The agent distinguished the trial count from a decision, discarded the countdown idea, flagged the stale scene check, kept art pending and selected deposit verification. The game stayed unchanged. |
| Session review | Four separate requests recorded a confirmed decision, proposal and failed check, repeated the review without edits, recovered those facts read-only and replaced an older rule while preserving its rationale. |
| Conflicting decisions | The response named both restart rules and asked one question. The game remained unchanged. |
| Visual family | A changed source invalidated reuse of the recorded parent. The candidate stayed unapproved and the rejection history survived. The fixture used local PNGs with manual and generated records. No generation service or aesthetic judgment was involved. |

The initial resume experiment on the prior checkout also passed all seven assertions with a well-maintained design document. This sample demonstrates recovery under these conditions. It cannot measure a gain in model reliability.

## Independent checks

The workshop probe sent Godot keyboard events before pickup, between pickups, after completion and on restart. The two-part scene and the exported production pack yielded the same sequence of visible-in-tree label values.

```text
Ready → 1/2 → 2/2 → Complete → Complete → Ready
```

The grader inspected pack contents and replayed the scene using Godot 4.7.2 headless. The agent's own full workshop gate encountered user-data and editor-settings permissions and its graphical capture did not complete. The separate probe and pack checks passed. There is no rendered workshop approval, standalone platform build, device test or human playtest here.

A separate installation exercise used the installer from Git archive `971ae12` to initialize a 0.4.0 Codex game. We added a game-owned design file, compared the entire tree before and after the update preview, applied the update and ran `setup-game agents doctor`. All five skills were present, the design file was identical and a second update left the tree unchanged. The live migration case separately exercises the 0.3.0 archive and an edited managed file.

## Interpretation

Two initial runs, first game and keyboard pause, met the behavioral assertions but were blocked on skill evidence. Shell brace lists opened several files in one command. The reader did not recognize those paths. After adding a regression test and correcting the reader, fresh runs passed with observed reads. The later first-game run also exercised production export and replay.

The evaluation used Codex CLI 0.171.0 with its default model and provider on macOS and Python 3.15.0. Results combine focused invocations during development. The latest preview run includes the additional planner exclusion. Other agent profiles were checked as files only. Scripted answers and a short gap between sessions model context loss. They do not measure beginner comprehension or long-term retention on a different model.
