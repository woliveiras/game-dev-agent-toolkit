# Inspect game entities

For an NPC, name the player-facing behavior, allowed sensing, memory expiry, decision interval, stable tie break and action owner. Keep hidden state outside decision inputs. Compare worlds differing only in hidden facts through the first legitimate observation. Separate choosing a target, finding a path and moving.

Capture a bounded trace of tick, visible inputs, prior state, choice, reason, target, route revision, reservation and remaining retries. Replay a successful journey first. Remove a target before pickup and check release on the next decision. Block a path after pickup. Invalidate stale movement, conserve cargo, bound replans and specify the safe fallback and wake event. Verify exact resume and one delivery.

Inject a hidden-information leak. The paired traces must expose it. Watch the trace with the designer and ask whether the waiting and recovery make sense. Record that judgment separately from deterministic replay. Skip this workflow for coding agents.
