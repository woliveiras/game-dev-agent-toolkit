# Measure a movement decision

Run `python3 evals/response_trial.py` from the toolkit checkout with a graphical Godot editor available. The command creates a disposable survey demo and emits JSON. It uses the real courier in both the game and the Gameplay Gym. The probe supplies the input profile and a camera for the trial. It does not change the default controller or install camera behavior.

Hold right from tick 0, release at 12 and reverse at 24. At 60 physics steps per second, target speed is 96 pixels per second. Snap reaches it on the first step. Smooth adds 24 per step and delays the camera by two ticks. The expected coast after release is (72 + 48 + 24) / 60 = 2.4 pixels. The displacement tolerance is 0.01 pixels.

Read first movement, full speed, camera motion, animation selection (cue) and full reverse as zero-based tick indices. Multiply by 1000 / 60 for milliseconds from the first step. Rendered is the physics tick observed at the first post-draw callback with the movement clip active. At fixed 30 fps allow one tick of sampling difference. At 60 fps require the same tick. This measures scene state at a render boundary. Use video capture for pixel onset and an external synchronized recording for real controller-to-display latency.

An extra snap replay injects three idle ticks. The normal contract must fail and the observer must see first movement on tick three. For a different game replace the fixture, movement adapter, time thresholds and camera source with its own. Preserve the same trace in the game and lab. Ask which version feels better before showing measurements.
