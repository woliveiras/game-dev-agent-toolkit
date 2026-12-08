# Implementation verification · December 8, 2026

A fresh installation named Signal Field ran the eight quality gates through the user-installed `setup-game validate`. The overall result was **PENDING_REVIEW** (exit 3). The installation has 16 rendered candidates awaiting baseline approval. Four demonstration assets have open license and human review records. The shared UI theme and the courier animation also await review.

| Check | Observed outcome |
| --- | --- |
| Asset validation | PASS · 43 native checks plus metadata and resource checks |
| Playground coverage | PASS · registered assets, component fixtures, screens and seven labs |
| Component testing | PASS · 5 isolated assertions |
| Integration testing | PASS · 16 assertions across the playable scene, UI and gym |
| Visual validation | PENDING_REVIEW · 16 candidate images captured from the graphical renderer |
| Project health | PASS · 62 assertions, including live fixture properties, native hover and keyboard focus |
| Production isolation | PASS · Web release exported, 37 PCK entries inspected, production scene loaded |
| Human review | PENDING_REVIEW · four assets and two project decisions |

The [gate report](demo/report.json) records durations and checked items. Its evidence paths were rebased into this archive. Engine logs retain the observed checks with terminal styling and trailing whitespace removed. A second game initialized from an archive of the committed checkout passed its project health gate and reported an unchanged upgrade preview. The [release inventory](demo/logs/production.json) includes the artifact names, pack digest, packed paths and required-resource result. The [discovery record](../docs/discovery.md) describes the observed host.

## Rendered evidence

The [Developer Hub](demo/developer-hub.png) was captured after the run. Open the [movement frame](demo/screenshots/courier-move.png), [critical health bar](demo/screenshots/health-critical.png), [composed HUD](demo/screenshots/hud-field.png), or [seeded gameplay scenario](demo/screenshots/movement-seed.png) to inspect individual fixtures. The [screenshot directory](demo/screenshots/) contains all candidates and their environment and content digests.

A separate disposable game exercised the approval and regression mechanism with a synthetic reference. Re-rendering the original state matched. Tinting the scene then changed 614,400 of 614,400 pixels and the gate returned FAIL while the reference digest stayed intact. The test did not promote a baseline for the demonstration. [Reference](controlled-regression/baseline.png) · [Changed capture](controlled-regression/actual.png) · [Difference](controlled-regression/diff.png) · [Recorded outcome](controlled-regression/result.json)

## Reproduction and coverage

```sh
GAME_DEV_TEST_EXPORT=1 GAME_DEV_TEST_GRAPHICS=1 python3 -m unittest discover -s tests -v
python3 evals/run.py
```

All 35 toolkit tests ran and passed, including the opt-in display and export cases. [Test output](toolkit-tests.log)

| Scenario | Verification |
| --- | --- |
| Install, empty project, full initialization, repeat and path with spaces | User installer and real CLI invoked from a separate directory. A second init and an unchanged update made no edits. |
| Existing project, custom instructions, existing files and safe upgrade | Original project settings and main scene retained, custom instructions preserved, demo relocated to development-only paths. Conflicting upgrades stopped before mutation. Explicitly merged upgrades preserved local bytes. |
| Dry run | Fresh target stayed absent. Brownfield preview preserved existing content. |
| Skill installation and discovery | Both skills present in generated games. Live Codex traces established which project skill the agent read. |
| Hub, galleries and automated game tests | Native suites loaded the live resources and exercised state, signals, interaction, fixture properties and startup. |
| Real captures and intentional regression | Graphical captures, exact comparison, failed digest approval, and a visible change detected in a disposable game. |
| Invalid references, missing story and unregistered asset | Deliberate mutations produced FAIL and identified the affected record or path. An invalid fixture property also failed when exercised in the actual gallery. |
| Development dependencies and release isolation | Bad source dependencies and intentionally leaked pack content both failed. The clean Web pack loaded production resources. |
| All quality gates and missing prerequisites | Full run above. Tests distinguished missing editor, display and writable editor data from broken project code. |

Four model-backed tasks exercised preview, brownfield setup, asset release judgment and a new UI fixture. The external probe verified the new fixture's live production control at 25/100. The model was asked to report blocked checks inside its workspace sandbox. The host game verification above ran with the real graphics and export environment. [Eval results](../evals/evidence/2026-12-08.json) · [Eval protocol](../docs/evals.md)

The observed export target was Web with an external pack. Physical devices, signed packages, human playtesting and subjective sound or art approval were outside this run.
