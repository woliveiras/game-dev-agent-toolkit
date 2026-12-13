# Dispatch · one playable vertical slice

From the checkout, choose an unused destination and run the game with the Godot editor.

```sh
python3 evals/slice_trial.py ./dispatch-trial
"${GODOT_BIN:-godot}" --path ./dispatch-trial
GAME_DEV_TEST_EXPORT=1 python3 -m unittest discover -s tests -p test_slice.py -v
```

Deliver two parcels by minute five. S or L selects a route, Enter commits, Escape cancels, P pauses and R restarts. Spend the charge early to finish late in eight minutes. Retry with L then S to finish exactly on time. Compare with both long deliveries in ten. Check that the progress bars advance once, that the last chime changes on a late delivery and that the written outcome still works with audio muted.

This slice tests whether one battery decision can support a short complete run. A second delivery makes the decision meaningful. Additional maps, saves and upgrades wait until players can explain the cost and a second level can be produced within budget. The scene uses native text, drawn progress indicators and synthesized tones. Presentation quality, comprehension and content cost still need review. The source and exported pack share the same room and deadline logic. The test deliberately breaks both sides of the deadline and runs the corrected scene again from the pack.

Use the original [Parcel Room](parcel-room.md) for the observation study. The deadline changes the task. Do not mix participants or observations across these games.
