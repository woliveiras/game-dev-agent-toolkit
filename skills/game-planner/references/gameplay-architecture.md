# Gameplay boundaries in Godot

Trace one action from input to the authoritative change, observers, presentation and storage. Name what survives scene replacement, pause, restart and restore. Use the existing design where it works.

- For local encounters, a scene-owned Node can own state and emit results. Keep mutable per-instance values separate from shared Resource configuration. Check what happens when two instances share a resource. Connect signals for the subscriber's lifetime and test re-entry.
- For reproducible simulation, order commands within a fixed tick. Keep rendering and wall-clock time outside the rules. Checkpoint the next tick, queued actions and random state when relevant. Compare restored state with uninterrupted execution at the same boundaries.
- Decide who consumes a gesture. A UI that displays a committed action should never award it again. Test press, hold, release and the next distinct action. Specify whether interruption cancels or preserves a pending choice. Verify pause, focus recovery, restart and an invalid transition separately.
- Separate a preview from commitment. Test denied actions without spending resources. Rebuild the view while a result is visible. Check balances, event counts and player-facing state. Disconnect or remove the lab, inspect the pack and replay the production scene.
- Keep a simple direct path for small games. Introduce a state machine when transitions need explicit guards or entry and exit behavior. Add a separate simulation only when replay, scale or independent testing justifies it. Measure the actual bottleneck before replacing the architecture.
