# Inspect game entities

For an NPC, name the player-facing behavior, allowed sensing, memory expiry, decision interval, stable tie break and action owner. Keep hidden state outside decision inputs. Compare worlds differing only in hidden facts through the first legitimate observation. Separate choosing a target, finding a path and moving.

Capture a bounded trace of tick, visible inputs, prior state, choice, reason, target, route revision, reservation and remaining retries. Replay a successful journey first. Remove a target before pickup and check release on the next decision. Block a path after pickup. Invalidate stale movement, conserve cargo, bound replans and specify the safe fallback and wake event. Verify exact resume and one delivery.

Inject a hidden-information leak. The paired traces must expose it. Watch the trace with the designer and ask whether the waiting and recovery make sense. Record that judgment separately from deterministic replay. Skip this workflow for coding agents.

## What does this character know?

Give a decision a cause inside the world. Separate the world's actual state from the character's last observation, source and time. A map revision can invalidate cached movement without telling an NPC that a distant road reopened. Try a remembered route, update stale beliefs after observation, and explore only if the role and risk allow it. Once alternatives run out, remaining blocked can be reasonable when delay carries no penalty. Model deadlines or cargo loss explicitly when they matter. Wake on sight, a credible message or a scheduled check. Restore learned routes, blocked locations, attempts and pending observations after loading. Compare a hidden change with an unchanged world before and after a legitimate signal.

## Social memory and narrative

For a recurring character, start with a motive, a relationship and the smallest remembered interaction that changes the next scene. Test a second meeting after reload for repeated introductions. Give news a path through witnesses, letters or an established network, with a believable delay. An NPC can name the source in dialogue. A friend and a rival can interpret the same news differently. An uninformed stranger should have no reaction to it.

Consider shared history, personal values, ties and the gravity of an act. A serious betrayal can outweigh favors. Check whether permanent loss or reconciliation serves the core experience before locking content. A greeting and a remembered favor may suffice for a casual game. Preserve relevant facts and their sources across saves. Avoid imposing a universal reputation score or a simulation of every relationship.

## Remembering an event and acting on it over time

First ask what changing the relationship adds to this game. Keep stable recognition when decay would only punish a break. For a character who changes over time, separate the remembered fact, its source and when it became known from the strength of its effect today.

- Keep defining events when losing them would contradict the character's history. A character can still recall a rescue after gratitude fades.
- Give temporary reactions an observable consequence, such as a discount, a tip or a different greeting. Define the importance to this character, the duration, what reinforces it and any lasting change. A repeated conversation or a duplicate message should not silently renew a favor.
- Expire stale operational information independently. An old closure can justify checking the road. It provides no evidence that the route reopened.
- Protect introductions, completed quests, claimed rewards, earned unlocks and irreversible decisions from routine forgetting. Distinguish a promised permanent benefit from a temporary courtesy.

Default to elapsed game time. Offline time counts only when the design explicitly calls for it. Persist the simulation clock and relevant event times or remaining duration. Compare uninterrupted play with a reload after a long real-world absence. Check just before and at expiry, after reinforcement and on a second visit. Verify the resulting action, recognition and reward count separately.

For a blocked courier, combine bounded periodic checks with reactions to credible news when appropriate. A rumor can trigger a trip to inspect the site. A trusted maintenance report can justify resuming immediately. A hidden change alone cannot. Choose the cost and cadence according to urgency and scale.
