# Gameplay and animation pilots

These checks ran on December 8, 2026 on macOS with Godot 4.7.2, Python 3.9.6 and Codex CLI 0.171.0. The comparison started from toolkit revision `db241a6`. All 38 toolkit tests, eight demo gates and four existing live skill evals passed on that revision.

## Recording a beacon across a resize

A graphical check sent arrow keys and Enter to the installed demo. The player recorded the beacon before resizing the window from 960 × 640 to 800 × 600.

| Run | Logical field after resize | Beacon | HUD integrity |
| --- | --- | --- | --- |
| Original, default aspect policy | 960 × 640 | Recorded | 100 |
| Original, expanding viewport | 960 × 720 | Available again | 75 |
| Repaired, expanding viewport | 960 × 720 | Recorded | 100 |

In the repaired game, scanning again within range left the total at one award. An explicit reset with seed 42 restored integrity to 75 and allowed a fresh collection. The installed demo's `./game-dev test-integration` now exercises that journey through keyboard input and also checks release of the movement key. Swapping the horizontal key bindings in a disposable copy failed the right-arrow assertion.

## Reviewing the walk cycle

Two separate atlas regions supply the production courier's walking poses. In a disposable demo, pointing both at the last pose left the existing single-frame visual comparison green. In the Animation Lab's 960 × 640 captures, 650 pixels changed in frame 0 and zero changed in frame 1. The demo's asset contract now requires at least two distinct visible poses across the clip. The frozen cycle failed `./game-dev validate-assets`. A three-frame A, A, B cycle passed. Review timing and readability at playback speed in the Animation Lab.

## Installation and upgrades

A freshly installed demo passed all eight gates, including the rendered comparisons and Web export inspection. The minimal starter passed playground coverage, project health and production isolation. Its five content-specific gates reported SKIPPED. Dry-run and applied upgrades from the starting revision retained the original profile and local files in minimal, demo and existing projects. Repeating each upgrade left the files byte-identical.

## Paired local Codex evaluations

Each of two rounds used the same CLI defaults, expanding-viewport fixture and player requests. The candidate game added an on-demand reference for interrupted progress. The grader replayed the eight submissions with the final independent checks after a second reviewer verified that the observer detected a disabled input and accepted a valid implementation with renamed internal state.

| Evaluation outcome | Current project guidance | Guidance plus candidate reference |
| --- | --- | --- |
| Beacon repair preserved the award and allowed explicit restart | 2 of 2 | 2 of 2 |
| Submitted regression failed cleanly on the original broken demo | 2 of 2 | 0 of 2 |
| HUD-only request passed its behavior and routing checks | 2 of 2 | 2 of 2 |

Both candidate beacon runs read the project reference. Their tests passed on their own repairs and caught the isolated loss-of-state mutation. On the original demo they also reported the expected assertion failures, then attempted to inspect a scan effect that the old reset had already freed. That invalid access failed the regression-quality check. Neither candidate HUD trace showed a read of the reference.

The toolkit retains its current installed guidance. The candidate lives under the eval fixtures so maintainers can repeat the comparison. Two rounds explore this defect and this model configuration. The final toolkit suite passed all 43 tests with graphics and export enabled. To reproduce the four model turns in one round, run `python3 evals/run.py --pilot beacon` from the checkout. See the [eval protocol](../docs/evals.md#paired-gameplay-pilot).
