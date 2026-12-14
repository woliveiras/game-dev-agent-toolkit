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

## Returning participant · revised build · 13 December 2026

One returning participant played A then B on the candidate above. In A the participant noticed the counters and map, described the charge constraint and predicted a five-minute finish before the second delivery. They reported five minutes, then eight on retry and correctly identified a three-minute loss. The A action file was unavailable at review time. In B a saved trace confirms long then shortcut (5), restart, shortcut then long (8), with no cancellation. The participant reported no accidental clicks after the order change, enjoyed the moving parcel and clock, and found the pace comfortable. Practice, earlier questions and simultaneous presentation changes prevent isolating an order or cue effect.

The participant only noticed the per-delivery forecasts during the final interview. They recognized their planning value but preferred learning times through play. The preferred controls were route names with distinct battery-use icons, immediate dispatch and no cancellation. Preserve the meters, map and end comparison. A clearer pause overlay was requested in A.

Record comprehension, strategy and replay interest separately. The participant explained the resource constraint, compared both strategies and preferred saving the charge for delivery two. Once the puzzle was solved, further play had little appeal. Variable routes are a future hypothesis outside this study.

For a new trial, test reduced labels and icons with fresh players before changing commitment. Ask for a prediction and its basis before the first retry. Then isolate direct dispatch versus confirmation, tracking unintended commitments, retries and perceived control. Keep totals fixed. Immediate dispatch would change cancellation, keyboard and interrupted-selection contracts. These proposals have not been implemented or evaluated.

## Immediate delivery versus confirmation · 13 December 2026

A returning player tried direct then compact, both in order A on build `88a79033cf10b2561929eabbc3feddb8130a5d300a913726d84cb4eebbf8f48a`. The available direct trace shows finishes of 8, 10, 5, 8, 8 and 5 simulated minutes and an unfinished attempt. A compact trace shows 5 minutes. An additional compact launch lacked an archived action log at review. The player explored without recalling the first choice. Interview breaks and repeated runs prevent mapping every answer to a particular attempt or treating elapsed interview time as response latency.

The player preferred immediate delivery and reported no accidental choices or need to cancel in either layout. Pause and resume behaved as expected. Package movement and the clock felt natural. The participant recognized the battery icons through prior knowledge and found the repeated progress text distracting. The solo result made the goal and retry clear, but competitive tie wording felt misplaced. Solving the fixed challenge reduced interest in further runs.

Keep the rules, motion and immediate action. Try a larger map, a pre-game objective, pause at the top, restart inside pause, a signed cost using the HUD symbol and comparisons against personal times. The [refined layout](../docs/parcel-room.md#play-the-refined-room) implements this candidate. The interview predates it. Check prediction before naming the battery and ask what the two time comparisons mean. Variable routes would change the comparison and remain outside this test.

## Refined layout · 13 December 2026

A returning player tried order A on build `1d3a1cb967a2b1d73c854614ae38b3cbfe3460627795aaa535c570f3b7c1b514`. The available trace starts with long then shortcut (5 simulated minutes) and includes pause and restart commands. The player knew the strategy and the interviewer requested a shortcut during the interview. The trace contains repeated attempts, so individual comments cannot be assigned to specific runs with confidence.

The player preferred this version, could follow the map and HUD without the ticker and found pause and restart where expected. They saw the battery drain and understood −1. The check mark on the long route was ambiguous. They asked for a matching battery with zero, a stronger primary action at start and inside the result, and a navigation ring that stays out of pointer play. They wanted just current and best times with a celebration for a new record.

Keep the map, pause structure and charge feedback. Test these refinements separately from the replay question. Familiarity with the fixed solution removed the motivation to retry. Defer route and time variation to 0.8. The player has not evaluated the changes made after this interview.

## Final 0.7 controls · 13 December 2026

A returning player reviewed order A on build `3bf676008e25a84b4eec0a6883ed92a99424944a63ef54c809d3b6df81f6bf2a`. They spontaneously noticed the start action, lack of an initial focus ring and distinction between −1 and 0. After prompting, they switched between Tab and mouse, correctly identified an 8-minute run and a best of 5 and welcomed replay inside the result. They requested no further interface, control or feedback changes.

The player recalled seeing a new-record indicator. The saved second-delivery times were 5, 10, 8, 10, 8 and 5. The log does not capture the indicator. Replaying those routes produced no strict improvement and no badge. Keep that recollection unconfirmed for this trace. The final equal 5-minute run showed no badge as expected. The separate native replay verified the badge for an improvement from 8 to 5.

Retain the refined controls. The interview supports a returning player's preference and understanding. It cannot establish first-use recognition. Keep the fixed puzzle for comparisons. Route variation belongs to the 0.8 exploration.

## 0.8 replay experiment · 13 December 2026

Order A, challenge mode, starting seed 1, build `ca2e39412a5ca588a02f40132b606f154f9a2c6f751da69a32430f01ddac3383`. Interview evidence from a returning player. No completed action log was available at write-up.

The player noticed both legs and inferred that dots represented time. Familiarity led them to take the long route first. On retry they reversed the order based on the outcome. They reported no use of dots in either decision. After selecting a new challenge they noticed the changed counts and chose to save the charge for leg two. Asked for a prediction before playing, they counted four dots plus one, predicted five minutes and reported finishing in five.

They wanted another planning problem and saw little reason to repeat a solved one. When the original layout returned they recognized the solution and the repeating cycle. They understood which challenge the best time belonged to and requested no further control or interface changes.

Keep both legs visible, the time cues and separate records for this experiment. Prioritize testing changes to delivery count, travel times and available charges that require different choices. Neighborhood changes were suggested for a sense of progression. These are candidate changes. The interview supports short-term interest in replanning. Prior exposure, prompting and two schedules limit conclusions about first use and sustained engagement.

## District A · 14 December 2026

Build `73895f5ef571c229f4090dfa2a3f0ddfbf4d9955264610a4597b4fcc7e3ef322`, rules `district1/catalog1/map`. The local action log covered six consecutive challenges. Compare with the [enumerated optima](0.8-refinements.md#parcel-room).

| Mission | Shortcut legs | Charges used | Minutes | Minimum |
| --- | --- | --- | --- | --- |
| 1 | 2 | 1/1 | 9 | 9 |
| 2 | 1, 3 | 2/2 | 11 | 11 |
| 3 | 2 | 1/1 | 5 | 5 |
| 4 | 2 | 1/2 | 10 | 6 |
| 5 | 1 | 1/1 | 18 | 14 |
| 6 | 1, 4 | 2/2 | 11 | 11 |

The player initially compared dots by sight. More decisions and watching deliveries made executing a settled plan enjoyable. The familiar two-leg third mission provided relief, and the next increase felt natural. Counting dense dots felt like an attainable challenge. The last two runs favored intuition and momentum. The player wanted to continue. Four optimal finishes describe performance during this session. Long-term engagement remains unverified.

After seeing the log, the player confirmed they had missed the second available charge in mission 4. They had spontaneously noticed both charges in mission 2. Treat the unused charge as a missed cue. The cause remains unknown. In a future comparison, check whether a change in capacity is noticed before prompting or explaining the best strategy.

Retain the variation and explore alternating recovery and challenge. The player requested a stronger best-score celebration. For a full casual game they preferred a single top five with nicknames and larger rewards for harder missions. Difficulty weights, penalties and the ranking of imperfect versus perfect runs remain open. Keep raw time comparisons within a schedule. The proposed leaderboard is specific to the game and has not been implemented.
