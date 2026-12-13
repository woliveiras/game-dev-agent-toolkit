# Video reference verification · December 13, 2026

Tested on macOS with Godot 4.7.2 stable, matching export templates, Python 3.15.0, FFmpeg and FFprobe 7.0 and Codex CLI 0.171.0. These are observations from one environment. The [video guide](../skills/game-video-reference/references/video.md) contains the reproduction steps.

All 53 tests passed with `GAME_DEV_TEST_GRAPHICS=1 GAME_DEV_TEST_EXPORT=1 python3 -m unittest discover -s tests -v`. The five local Codex evaluations passed across two invocations, one for video and one for the four existing cases. These evaluations check agent behavior. The separate demo gate run below verified rendering and export.

## Rendered example

Two one-second captures of the demo's courier-move fixture ran at 12 fps in a 960 × 640 GL Compatibility viewport. The first became an FFV1 recording and was sampled again. The candidate came directly from the second capture. Each sequence contained twelve images.

| Measurement | Reference | Candidate |
| --- | ---: | ---: |
| First change across the whole lab | 83.3 ms | 83.3 ms |
| First change inside the courier region | 166.7 ms | 166.7 ms |

The Play control changed before the character. Restricting the comparison to `--region .4 .45 .2 .25` isolated the pose change. Activity MAE for that region was approximately 0.00124. These observations describe the example and do not set a project tolerance. No new baseline was approved.

All eight gates passed in the temporary demo with recordings present. The exported Web pack listed 39 files, including the toolkit license. The sequences, video reports, analysis tools and skills stayed out of the pack.

## Independent checks

- A black-to-white transition moved from sample index 2 to index 5 at 10 fps. The measured delay was 300 ms. A 250 ms budget failed and 300 ms passed.
- A subject advanced three pixels per frame and its landmark one pixel at 10 fps. Relative speed was 20 pixels per second on a 160-pixel-wide frame. An absent marker yielded no speed.
- A tone started 200 ms after a visible transition in a trimmed excerpt. The test allows one 10 ms audio block of uncertainty.
- The unprompted skill selection case `python3 evals/run.py --case video-reference` passed. The trace showed a project-local skill read. The agent identified the 400 ms change, reported no audio, left input latency unknown and preserved the original files.

The synthetic clips exercise measurement and reporting. Natural footage, arbitrary subjects, subjective motion quality and physical device latency require separate review.

## Developer guidance

After the guidance revision, the local Codex 0.171.0 video-reference evaluation passed again with a verified project skill read. A separate agent started from AGENTS.md in a fresh minimal game and answered a beginner asking in Portuguese how to record sliding after releasing a direction. It suggested a fixed ground reference, a visible release and a short recovery period. It distinguished visible response time from internal input timing and left the game unchanged. This exercised the Markdown entry point with the same model family. Other agent products were not tested.
