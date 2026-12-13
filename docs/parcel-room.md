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
