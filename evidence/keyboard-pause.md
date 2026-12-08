# Keyboard pause and resume pilot

The maintainer fixture adds a pause menu to a disposable installation of the field survey. It uses the demo's production courier, beacon, scan button and HUD. The starting revision was `bc7e55e`. The observed environment on December 8, 2026 was macOS with Godot 4.7.2, Python 3.9.6 and Codex CLI 0.171.0.

## Reproducing the input defect

The player starts with **Scan beacon** focused. Escape opens the menu and focuses **Continue**. The faulty fixture restores focus while the same Enter event is still being dispatched. The reference consumes that event before resuming the game.

| Observation in a Godot window | Original fixture | Corrected reference |
| --- | --- | --- |
| Focus after resuming | Scan beacon | Scan beacon |
| After pressing and releasing Enter on Continue | 1 award, HUD 100 | 0 awards, HUD 75 |
| After a subsequent Enter from within range | 1 award in total | 1 award in total |

The headless observer walks the courier into range, checks focus, exercises the key press, repeat and release, and verifies that arrow-key movement stops during pause and resumes afterwards. In independent checks, a repair that used the button's native activation also passed. Dropping focus restoration, awarding a scan on a deferred call or leaving movement disabled each failed the corresponding observation.

Fresh minimal and demo installations matched the starting revision byte for byte across 61 and 119 files respectively, including each installation manifest. The test scene lives in the maintainer fixtures. See the [pilot command and grading criteria](../docs/evals.md#keyboard-focus-when-resuming-play).

## Local Codex results

Two independent runs of `python3 evals/run.py --pilot pause-keyboard` used fresh faulty games, the same player report and the CLI defaults. Both traces verified a full read of the installed `game-asset-development` skill. Both repairs passed all 16 grader assertions.

| Submitted integration test | On its repair | On the reference repair | On the original defect |
| --- | --- | --- | --- |
| First run | PASS | PASS | Failed assertions on the unintended scan and changed HUD |
| Second run | PASS | PASS | Failed assertions on the held Continue key, premature collection and the subsequent scan |

A deliberately trivial passing test earned no regression credit. Both model submissions were also replayed with the final observer and grader. The installed skill already supported this task in both samples. The pilot adds a regression and a repeatable eval for maintainers.

The final toolkit suite passed all 45 tests with graphics and export checks enabled.
