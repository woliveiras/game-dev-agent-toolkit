# Parcel Room

Use this small Godot project to explore [player choice](../skills/game-planner/references/player-choice.md) and [gameplay architecture](../skills/game-planner/references/gameplay-architecture.md). It lives in the evaluation fixtures and stays out of installed games. The delivery planning pilot separately tests compatibility with old saves. This room resets in memory.

## Play a run

Copy the project to a temporary directory to keep editor caches out of the source tree. Run these commands from the toolkit root with the Godot editor on PATH, or set `GODOT_BIN`.

```sh
room="$(mktemp -d)"
cp -R evals/fixtures/parcel/. "$room/"
"${GODOT_BIN:-godot}" --path "$room"
```

Use **S** to select a shortcut, **L** for the long route and **Enter** to deliver. **Escape** cancels a selection. **P** pauses and resumes with the selection intact. **R** starts over. Deliver two parcels in as few minutes as possible.

Run the room again with the same mechanics and reversed presentation order. To try the deliberately unbalanced version, remove the battery cost instead.

```sh
"${GODOT_BIN:-godot}" --path "$room" -- --swap
"${GODOT_BIN:-godot}" --path "$room" -- --free
```

## Run the observation sessions

Use two different people unfamiliar with the room, one per order for an initial qualitative comparison. Recruit additional pairs if the observations conflict. Before starting, obtain agreement to record game actions and anonymous notes locally. Explain that the interface and task are being evaluated. The observation launcher uses Brazilian Portuguese. Keep this page and the terminal out of view during play.

From the toolkit checkout run one command per person. A lists the shortcut first. B lists the long route first. Only the order changes.

```sh
python3 evals/parcel_session.py A
python3 evals/parcel_session.py B
```

Choose the layout separately from order A or B. The compact layout is the default. Use `--layout classic` for the unchanged 0.6 screen or `--layout planning` to expose exact forecasts with **Tempos** or T. Keep layout fixed when comparing order. The minus battery spends one charge. The checked battery preserves it. Both routes have accessible names and tooltips. Use S and L for direct selection or Tab to move focus. In confirmation mode Enter confirms a selected route, Escape cancels. Use a 900 × 640 window or the tested smaller 720 × 512 view.

The current observation build adds a map, a moving package, an animated battery and clock, an arrival message and a comparison with the previous completed run in this window. Travel animates the committed result. Pausing freezes the animation. In confirmation layouts, selecting another route skips ahead. In [direct mode](#compare-commitment-and-pause), route controls stay locked until arrival. The simulated cost does not depend on reaction speed. Restarting an incomplete run preserves the last completed time. Closing the window clears the comparison.

In the default layout, click a route and then **Entregar** for each parcel. The delivery button becomes available after selection. Keyboard shortcuts still work. Both orders share the same controls. Use the same build for both participants and keep earlier keyboard-only attempts separate.

1. Say “Deliver two parcels in as few minutes as you can.” Allow exploration. Note any help, interruption or previous exposure. Avoid demonstrating the keys or indicating which option to use.
2. After the first delivery, ask what changed and what the player expects to be able to do next. Let them finish before asking about specific cues. Before a retry, ask “What choices did you have? What did you expect to happen? Why did you choose that route?” Record the spontaneous explanation. Then ask about the battery and what they would do differently. Distinguish prompted answers.
3. Offer one retry with R in the same window. Ask which attempt was faster, by how much and what explains the difference. If the times match, record whether the player recognizes a tie. Close the game window normally. Open the printed notes file and finish the account while the attempt is fresh.
4. Compare the first attempts across orders. A route picked first may be more visible. Compare the participant's explanation with the actual cost and alternatives. If recognition is unclear, record that and propose one cue to retest. Never infer comprehension from the winning time alone.

Each launch creates a separate ignored folder under `.game-dev/reports/parcel/`. The notes include the build fingerprint and display order. The first line of `actions.jsonl` records the first option. Later lines record recognized game actions and their source (button or keyboard), elapsed milliseconds, selections, simulated minutes, charge, deliveries and pause state. A delivery is a count increase. Interrupted inputs, repeated attempts and incomplete sessions remain distinguishable. No screen, voice or personal identifiers are required. Keep raw records private.

### Director's decision

Share only an anonymized summary. For each order include build, prior exposure, assistance, committed routes, minutes, unprompted explanation, battery expectation and retry. Record the director's decision (retain, revise or gather more evidence), rationale, next test and any uncertainty. If revising, name the precise variable. Keep DESIGN open until player observations and a reasoned retain or revise decision are recorded. Two observations cannot establish population preferences.

## Observe a player

Give the goal without explaining the solution. Record the revision, display order, prior exposure, first choice, second choice, time, interruptions and retry. Ask what the player expected to happen to the battery and what they would change on a second run. Compare first attempts across presentation orders with different participants. Keep the free variant separate. Avoid treating a second attempt as an independent discovery.

### Facilitator notes

| Strategy | First arrival | Total | Charge left |
| --- | ---: | ---: | ---: |
| Shortcut then long | 2 | 8 | 0 |
| Long then shortcut | 4 | 5 | 0 |
| Both long | 4 | 10 | 1 |
| Both shortcuts with free travel | 2 | 3 | 1 |

The first two strategies trade early arrival against total time. The free shortcut dominates for those two goals. A preference for the first-listed action could reflect visibility. Keep an observation separate from its explanation. Record the director's decision to keep, revise or defer the choice with the supporting evidence.

## Exercise both ownership models

The project opens with scene-local state. The pilot also builds a fixed-step variant in a temporary game. Its commands enter a queue in order and a RefCounted object owns the state. To open this version from the toolkit root, use a fresh destination.

```sh
trial="$(mktemp -d)"
PYTHONPATH=evals python3 -c 'from pathlib import Path; import routes,sys; routes.install(Path(sys.argv[1]), "simulation")' "$trial/game"
"${GODOT_BIN:-godot}" --path "$trial/game"
```

Run `GAME_DEV_TEST_EXPORT=1 python3 -m unittest discover -s tests -p test_routes.py -v` for the native checks. Godot, matching export templates and the local Codex sandbox are needed. Check for skipped tests. See [the paired pilot](evals.md#parcel-room-pilot) for live Codex trials.

## Compare commitment and pause

From the checkout use `python3 evals/parcel_session.py A --layout compact` and `python3 evals/parcel_session.py A --layout direct` with the same order. Only the direct layout removes confirmation and cancellation. The first accepted press commits the route immediately. Travel locks the route controls until arrival, so a second rapid tap cannot spend another delivery. P opens the pause overlay. Continue with P or the focused button. R restarts. In the compact layout pause after selecting a route, resume and confirm that the original selection survived.

Record unintended commitments, retries and whether the player felt in control. A shorter sequence alone cannot establish preference. The log retains the internal selection and commit as separate commands even in direct mode. Count delivered increments for game actions. Measure gestures separately when reviewing direct activation. The classic layout intentionally preserves the prior pause behavior.

Run `GAME_DEV_TEST_GRAPHICS=1 python3 -m unittest discover -s tests -p test_hierarchy.py -v` for the graphical replay. This injects events into the viewport. It leaves physical touch and actual screen reader testing open.
