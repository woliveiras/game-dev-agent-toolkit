# Three-day market · 13 December 2026

Interview closed on the [development study](../docs/systems.md#play-the-three-day-market). The tested package cost six coins and paid eight points. The launcher cycles through seeds 1, 101, 2 and 102. Retry repeats a seed. The session has no persisted input trace.

## Observations

The player missed the goal, found the screen text-heavy and wanted clearer action emphasis and icons. The special package was initially unclear. Buying daily seemed natural because saving had no apparent purpose. Curiosity prompted a retry saving for the package. The player recalled 9 points versus 8. Replaying the configured first seed under those policies yielded 12 versus 8. Keep the first score unverified. No per-day recollection or log resolves the discrepancy.

In the next market a one-point opening offer encouraged saving. Low later offers made waiting feel like advancing time. In a subsequent market a four-point second offer caused hesitation. The player calculated that the last offer would need to pay at least five to beat eight, chose to wait and then ignored the final daily offer because the earlier opportunity had passed. Uncertainty was acceptable. The player stopped because most decisions felt settled on day one.

## Decision · revise and retest

Preserve the three days, two coins per day and one purchase per day. The proposed revision makes the package cost four coins, varies its points daily and reveals only today's values. Unspent coins expire. Saving through day one permits a package on day two and a daily purchase on day three. Buying daily on day one and waiting on day two permits a final package. With four coins on day two, a daily purchase still leaves enough for tomorrow's package. The player wants that consequence left for discovery.

This revision is unimplemented. Compare it with the original on matched daily offers. Record displayed values, purchases and final score. Ask when a later offer changed the plan and whether waiting felt worthwhile. Review goal visibility and package comprehension separately. No payout distribution or pacing improvement has been established.

## Revised market · 14 December 2026

Interview closed on the variable package build at `e823094`. The local action log contained nine choices across three completed attempts. Each attempt spent six coins and left none to expire.

| Seed | Day 1 | Day 2 | Day 3 | Points |
| --- | --- | --- | --- | ---: |
| 1 | Daily | Save | Package | 10 |
| 101 | Save | Package | Daily | 9 |
| 2 | Save | Package | Daily | 13 |

**Pacing decision.** Retain the four-coin package and daily variation for this study. The player tried the first purchase out of curiosity, saved when a one-point offer felt weak and spontaneously identified the nine-point package on day two of the uninterrupted third run as a reason to spend. They wanted new offers for surprise and would repeat a known market to improve a score. This supports interest in risk and replay for this player. The last two runs followed the same action sequence. There is no evidence that every later choice prompted replanning.

**Comprehension.** The player missed the first balance change and initially confused six available coins with the four-coin package price. After prompting, they identified an alternate sequence on seed 101. It would also score nine. The player did not predict that tie independently.

**Requested presentation changes.** Introduce rules incrementally. Lead with the goal, show income and expiry when relevant, retire repeated instructions, match the HUD coin icon to the offer cards, clarify the purchase action and reduce result copy with contextual icons. Test those changes separately.

**Requested record policy.** Track one personal best across markets and launches. The player expected recognition for 13, the highest logged result. Celebrate a new high with sound, a pre-result animation and a visible highlight on the final screen. This differs from Parcel Room's per-challenge timing. Persistence and celebration remain unimplemented.

## Record trial · 14 December 2026

Closed at the player's request. Development revision `1594845`, Godot 4.7.2 on macOS, variable market, seed 1, isolated four-point starting record. The player knew the earlier rules. The question was whether the player would notice a new record and predict what survives a tie, a lower finish and a restart.

- **Spontaneous observation.** The player mentioned the animated record screen first. They described it as satisfying and wanted to beat their own score. They valued visual polish, hierarchy, icons and prominent controls. They found the interface cleaner and easy to use, while explicitly reserving judgment about first-time comprehension.
- **Logged results.** The first window ended runs at 7, 7, 12 and 0. The player associated two unused coins with a possible opportunity to score more. This is a strategy hypothesis. Before repeating the same choices they correctly predicted a tie without another celebration.
- **Assistance.** Asked to finish lower, the player instead reached 12. The facilitator then supplied the three no-purchase actions. The player reported a clear zero and no celebration. This demonstrates recognition of a deliberately induced result. It gives no evidence about the natural frequency of zero scores.
- **Reopening.** Before closing the player predicted the highest score would survive the zero. The first launch saved a 12-point marker. After reopening the same trial the player reported seeing both the current result and the retained 12. The second window's action log was not yet exported at review time. No exact score is attributed to that run.

Keep the record behavior. The player requested a distinct poor-result screen for zero points with no additional gameplay penalty. No other change was requested.

## Outcome follow-up

Revision `677a7c8` adds [zero-point feedback](../docs/systems.md#zero-point-finish). The regression failed before implementation. The systems suite passed all 19 tests after the change, including the zero and positive controls, best preservation and clean retry. A rendered 800×540 capture was inspected. The new state has not had a human retest.

On 14 December 2026, `python3 evals/run.py --pilot presentation --timeout 1000` produced [22 passing outcomes](../evals/evidence/0.9-market.json) with 22 verified routing results on macOS, Codex CLI 0.171.0 defaults, Python 3.15.0 and Godot 4.7.2. Comparing only the presentation rows of the [earlier run](../evals/evidence/0.9-development.json) with `compare.compare` found 20 shared outcomes, unchanged statuses, matched pair inputs and no lost assertions. The pilot fixture fingerprint changed.

Both new arms identified the zero-point defeat, distinguished one point and zero errors, preserved the 12-point best, charged no penalty and withheld a first-use claim. The control also passed, so this run establishes scenario coverage without demonstrating a benefit over the control. This was a targeted pilot. The full 131-outcome run remains for release validation.
