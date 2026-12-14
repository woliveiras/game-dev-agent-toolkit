# Courier decision review · 14 December 2026

Designer review complete. **Keep the fallback and revise how the courier learns that travel is possible again.** The discussion covered a recorded sequence and hypothetical situations. Only the sequence below ran in the [Godot fixture](../evals/fixtures/systems/courier.gd) at `1422a91`.

## Reviewed sequence

Reproduce from the checkout with `godot --headless --path evals/fixtures/systems -s study.gd -- courier base`. Each tick represents a decision opportunity. A and B are visible at the start. A third target is hidden.

| Tick | Observed behavior | Designer judgment |
| --- | --- | --- |
| 0–3 | Reserve A. Release it when it disappears. Reserve B on the next decision and pick up the parcel. | Keep. B is the only remaining visible option. A cost for losing a route depends on the game. |
| 4–5 | The route closes. The courier keeps the parcel and consumes two attempts. | Bound repeated work. If the game offers other paths, try known alternatives or explore. Attempt to clear a blockage only when the courier knows how and has the ability. |
| 6–7 | The trace reports `wait` with no retries left and one parcel. | Treat this as being stuck. The courier has no reason to predict reopening. Remaining still is acceptable while alternatives are exhausted and delay carries no penalty. |
| 8 | The fixture passes a new revision and an open route directly to the courier. It delivers once. | Keep the single delivery. Require a plausible observation before resuming in a game that models limited knowledge. |

The two attempts count blocked decisions. The fixture has no path search. Its hidden-target check covers target selection only. It also reproduces the trace after serializing state at tick 4 in memory. This leaves discovery, long-term memory and persistence across a game restart unverified.

## Design direction for future work

**Routes and memory.** Characters can seek new paths, but using one requires discovery. A remembered route can justify an attempt. A newly observed obstruction updates the memory and prompts a search for alternatives. Preserve learned routes, known blockages and prior attempts on save and load. A visible change, a report from another character or a periodic check could reveal that a route reopened.

A useful next check would replay two otherwise identical situations. In one, an unseen road reopens. In the other, it stays closed. Until an observation reaches the courier, both decisions should match. Then supply a credible report in the first situation and verify that the courier resumes once. Repeat across save and load.

**Relationships and story.** Even a small game can give a character a reason to act. Remember introductions and meaningful encounters where relevant. Connect personal history, interests and bonds to other characters and world events. A merchant might thank the player for helping a sibling after receiving a letter. A rival who learns the same news may react unfavorably. Establish how each learned the news and let dialogue reveal the source when helpful.

Weigh the meaning of an act alongside prior trust. A serious betrayal can outweigh many favors for one character. Choose whether reconciliation or permanent loss serves the core experience. A casual game might need only a familiar greeting and a remembered favor. An RPG might support lasting consequences. Genre alone does not decide the rule.

These are design preferences for future guidance. This review adds no social simulation, global reputation system or requirement for a new skill.

## Follow-up · 14 December 2026

The designer selected bounded periodic checks combined with credible reports for the courier. An unverified rumor should prompt personal inspection. A maintenance crew's confirmation can justify immediate travel. The earlier knowledge fixture still ignores a rumor and scripts the check. It does not demonstrate autonomous investigation. The desired behavior remains a separate change.

For merchants, let credible news affect actions such as prices or information offered. Before a letter arrives, the recipient can remember a prior visit without knowing about the favor. After delivery, acknowledge the source once and preserve the relationship on later visits.

The designer approved separating event retention from current influence. Base ordinary fading on game time, protect progression and decide which memories persist according to importance. The [merchant study](../docs/systems.md#remembering-a-favor-after-its-influence-fades) implements one example. A new favor renews a courtesy discount. Routine visits and duplicates do not. The price returns to 10 on day five while recognition and the single reward survive a fresh process. The restart test changed the checkpoint's filesystem timestamp to verify that its age has no effect. This is a deterministic check. No human trial of that price schedule has taken place.

### Focused checks

Godot 4.7.2 stable official ed1daf0bf and Codex CLI 0.171.0 with default model and provider. All 18 systems and grader tests, five release comparison tests and one matrix inventory test passed. The [first Codex run](../evals/evidence/0.8-favor.json) covered the favor, news and road-memory pairs from the systems pilot. Both arms answered all three correctly. Five outcomes passed all checks. The archived road-memory control also read the save reference, so the exact-reference check marked that outcome blocked. A [repeat of both road-memory arms](../evals/evidence/0.8-favor-retry.json) reproduced the extra control read. Retain the block. The comparison does not establish an accuracy gain. This was a targeted run, not the full release suite.
