# Parcel Room · exploratory interview · 13 December 2026

One participant tried A then B on build `bed86288b7e4a2b163f6c6c3a170f082f55bc886ef247ad67fd69842d7eff7da`. The participant had seen the keyboard-only room and received instructions on selecting and confirming routes. A battery question preceded B. The participant attributed easier navigation in B to practice. This session cannot isolate the effect of display order.

| Order | Completed runs in available local logs | Participant account |
| --- | --- | --- |
| A · shortcut first | Long then shortcut, 5 simulated minutes. After resets and a pause, both long, 10 minutes. | Recalled both long to avoid a suspected penalty. Recognized a charge cost but missed the battery and the first delivery's consequences. Which run the answer describes is uncertain. |
| B · long first | Shortcut then long, 8 minutes. Both long on retry, 10 minutes. | Tried the shortcut out of curiosity. Noticed the disabled button and inferred the cost. Both endings felt identical. |

The participant reported difficulty finding the goal among the text and proposed icons, color, visible parcel movement, a battery discharge, a clock and a comparison with the previous run. Raw records remain local. Durations above are game time. Only completed deliveries count.

## Proposed next experiment

Keep the costs and order variants fixed. First isolate the result summary. Show total simulated minutes and the signed change from the last completed run, with explicit faster, slower or tied wording. Omit the comparison on the first finish. After two different runs, ask which was faster and by how much before giving any explanation. In a separate trial test animated travel with visible charge and time changes, short labels and redundant icons. Ask what changed after the first delivery and what remains available.

Record the director's decision separately. Repeat with fresh participants per order on the revised build before attributing recognition to the presentation.

## Director's decision and presentation trial

The director chose to retain the route rules and revise how the game communicates them. The tester could complete both runs but could not compare them or explain the cost confidently. This supersedes the earlier suggestion to isolate only the result summary. Test the combined experience before attributing an effect to any single cue.

Manual implementation brief for the next candidate, based on the Portuguese observation room at `d347694`. Draw a compact courier map in Godot with a gold shortcut, a teal detour, a moving parcel and native controls. Animate simulated time and battery expenditure, preserve a written receipt after arrival and compare completed attempts. Keep both future costs visible, both display orders and all keyboard actions. Use original code-drawn shapes with no external assets. The new presentation awaits player review.

## Candidate for the next observation

Build SHA256 `74a43ba1cdddc3e3bbaf1b3c7bb3d7b8928b4b8acb03730859bde801198a0e8a`. Godot 4.7.2 rendered the 900 × 640 observation window. The map and controls are drawn in code in `evals/parcel_map.gd` and `evals/observe_parcel.gd`. The original room and route owner remain unchanged. No baseline was promoted.

The original screen failed the discharge feedback regression. The updated room passed the keyboard and click replays in both orders, plus travel, pause, depleted battery, restart, first finish, abandoned run, improvement, slower finish and tie checks. Rendered review caught and corrected a route label partially obscured by the result panel. Graphical synthetic clicks passed in both orders. These checks do not establish human recognition.

Codex CLI 0.171.0 passed both focused cases (14 assertions) with `python3 evals/run.py --case feedback-review --case milestone`. The new garden case recorded reads of the local planner and playtest guide. The technician can verify the debit and the player can recall the flower opening while still predicting the wrong cost. The next interview should test recall and prediction before naming specific indicators, then relative performance after a retry in the same window.
