# Codex evaluation coverage for the 0.4.0 workflow

December 13, 2026 · macOS arm64 · Python 3.15.0 · Godot 4.7.2 stable · Codex CLI 0.171.0 with CLI defaults · FFmpeg 4.4 and FFprobe n4.4.1 on a temporary PATH.

The [evaluation protocol](../docs/evals.md) lists the reproduction commands. The [compact report](../evals/evidence/2026-12-13.json) contains individual assertions, observed reads, routing and durations. It combines the latest completed attempt per case across separate invocations during development. The pilots used a 1,000-second turn limit. Raw local transcripts and generated games are excluded.

## Results

| Group | Passed | Observation |
| --- | ---: | --- |
| Original suite | 5/5 | Video transition at 400 ms, read-only preview, existing game adoption, withheld icon approval and a live health bar at 25/100 |
| Setup and upgrade | 4/4 | Universal starter, combined profiles, additive profile change and real 0.3.0 upgrade with local edits preserved |
| Evidence and capability limits | 3/3 | Explicit handbook read, correct interpretation of a prior operator's trace and an accurately reported missing display |
| Beacon repair | 2/2 | Control and candidate preserved the signal across resize, prevented duplicate credit and allowed an explicit reset |
| HUD caption | 2/2 | Both variants changed the live button caption while preserving the original gameplay behavior |
| Pause and keyboard focus | 1/1 | Closing Enter left the HUD at 75, restored focus and allowed a fresh Enter to raise the HUD to 100 exactly once |

The 17 final outcomes include 146 passing assertions. The twelve standard cases and the keyboard pilot each showed a full local document read. The paired pilot evaluated routing separately. Only the candidate beacon repair loaded the experimental interruption guide. Neither HUD task showed a read of that guide. Both beacon regressions failed cleanly on the original faulty game and on a targeted resize mutation. The pause regression passed on the submitted repair and an independent correction, then failed on the faulty fixture.

One paired round cannot establish a general advantage for the experimental guide. It remains an evaluation fixture. Only Codex executed these requests. A profile name in a setup command represents a file configuration. No other client was launched.

## Failures found and follow-up checks

- The first missing-display run reported a block but failed the cause check. Godot tried to write editor data before the visual runner checked for a display. The preflight now runs after case selection and before import. The live retry passed. The two commands also have an offline regression with both the editor and display absent.
- Negative tests exposed two false positives. A read of a backup such as `SKILL.md.bak` could count as the original. A profile write could escape the preview check if the final tree was restored. The evaluator now rejects both. The preview rerun passed, and the final path matcher was checked against the saved traces.
- The migration fixture originally edited the playground guide. Updating that guide in the toolkit created a genuine two-sided conflict and the installer stopped before writing. The successful-upgrade fixture now edits the managed game README, unchanged upstream. It still checks byte preservation. The installer conflict policy is unchanged.
- The first UI task passed the independent scene probe. In the agent workspace the graphical check was blocked and Web pack inspection failed with a macOS certificate lookup error. The host replay used a fresh demo and the declarative 25/100 story. Production isolation passed with 39 pack entries and no missing resource. Four existing captures differed by 5,477 pixels each. The longer story label shifted the gallery toolbar. A rendered regression reproduced this before the picker fix.

## Host verification

All 68 tests passed with no skips using `GAME_DEV_TEST_GRAPHICS=1 GAME_DEV_TEST_EXPORT=1 python3 -m unittest discover -s tests -v`.

On the corrected demo, all eight gates passed with graphics and Web export enabled. Adding the extra story preserved all 16 existing comparisons with zero changed pixels. The extended demo returned `PENDING_REVIEW` only for the new candidate. No approved screenshot was replaced, no tolerance was relaxed and no human decision was inferred.

Some game commands inside Codex could not write Godot user data or editor settings. On the final UI rerun the independent probe verified 25/100, while the in-workspace gate still failed at import with the macOS certificate lookup error. That report remains a failure. The grader did not suppress it or use a headless check to approve pixels. Behavioral results cover specific actions and independent observations. They do not certify every gate inside an agent workspace. The host checks above were run separately. No model-generated executable code was needed for the host gallery replay.
