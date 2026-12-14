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

## Play the refined room

From the checkout run either command. A puts the shortcut first. B puts the long route first. Both open the same mission in Brazilian Portuguese.

```sh
python3 evals/parcel_session.py A
python3 evals/parcel_session.py B
```

Choose **Iniciar partida** or press Enter. Click or tap a route, press S for the shortcut or L for the long route. Tab moves focus. Each choice starts one delivery. The controls lock during travel. Watch the package, battery and clock. Both routes show the HUD battery. The shortcut costs −1 and drains the meter as the parcel moves. The long route shows 0 even when the battery is empty. Travel time is simulated and independent of reaction speed.

Use the top-right pause button or P. Continue with P or the focused action. To restart mid-run, open pause and choose **Reiniciar** or press R there. R during ordinary play has no effect. Restart skips the briefing. After both packages arrive, use **Jogar novamente** inside the result panel or press R. **Entregas concluídas** shows the current time and **Melhor tempo**, the fastest finish in this window. The first finish sets the reference. Only a strictly faster finish earns **Novo recorde!**. A tie, an unfinished attempt or a faster run that still misses the best earns no badge. Closing the window clears the record.

The start and replay actions use gold fills even without keyboard focus. A click or tap hides the navigation outline while keeping buttons reachable. Press Tab or use a directional pad to navigate with a visible outline. Pointer motion alone leaves the outline intact.

### Choose a comparison

Add `--layout NAME` to either command. Hold the order fixed when comparing layouts. The refined screen changes multiple elements at once, so it cannot isolate the effect of one cue.

| Layout | When to use it |
| --- | --- |
| `refined` (default) | Mission before play, expanded map, immediate action and personal results |
| `direct` | Earlier immediate dispatch with the running commentary and visible restart |
| `compact` | Earlier compact labels with confirmation. Choose a route then **Entregar** or Enter. Escape cancels. |
| `planning` | Confirmation plus exact forecasts via **Tempos** or T |
| `classic` | Original 0.6 observation interface |

In confirmation layouts, selecting the next route can skip the previous travel animation. Both immediate layouts lock route controls until arrival. Use a 900 × 640 window or the tested smaller 720 × 512 view.

## Run the observation sessions

Before starting, obtain agreement to record game actions and anonymous notes locally. Keep this page and the terminal out of view during play. Record prior exposure. Familiarity affects interpretation, so distinguish a returning player's preference from first-use recognition. Record which layout and order you launched.

1. Say “Deliver two parcels in as few minutes as you can.” Allow exploration. Note any help, interruption or previous exposure. Avoid demonstrating the keys or indicating which option to use.
2. After the first delivery, ask what changed and what the player expects to be able to do next. Let them finish before asking about specific cues. Before a retry, ask “What choices did you have? What did you expect to happen? Why did you choose that route?” Record the spontaneous explanation. Then ask about the battery and what they would do differently. Distinguish prompted answers.
3. Offer one retry with R in the same window. Ask what the displayed times mean and what changed after the retry. In refined mode, ask what would earn a new record. In earlier layouts, ask which attempt was faster and by how much. Close the game window normally. Open the printed notes file and finish the account while the attempt is fresh.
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

## Replay experiment · development build

Run `python3 evals/parcel_session.py A --layout challenge --seed 0` from the checkout. Use B to swap the controls. Omitting the layout keeps the fixed refined puzzle. The challenge map shows both legs before commitment. The lightning marks shortcuts. Each dot represents one minute. Use the same one charge, immediate controls, pause and restart as in refined mode.

**Tentar novamente** repeats that seed. **Novo desafio** switches to its partner in a pair of consecutive seeds starting at an even number. There are exactly two curated schedules. Even seeds use the original costs. Odd seeds reverse the advantage. The build compares best times only within this session, seed, rules, schedule revision and information mode. No scores carry over to a new window.

Before explaining the symbols, ask what influenced the first route. After a retry, ask what changed the plan and whether another challenge is appealing. Record prior exposure, spontaneous answers and any hints separately in the generated notes. The action log records the rules, seed and schedule when they change. Solving both schedules cannot establish lasting replay value.

## Variable deliveries

Use `python3 evals/parcel_session.py A --layout district --seed 0` for six curated challenges. B reverses the action order. The seed picks the starting schedule modulo six. New challenges advance through the set and return to the initial seed after six. The original two-schedule experiment remains available with `--layout challenge`.

Read all legs together before committing. Each stage has two to four deliveries and one or two charges. Retry preserves capacity, schedule and the session best for that seed. The map highlights the active leg. Time dots and shortcuts keep the previous meaning. There is no new scenery or infinite generator.

Ask what influenced the first route before explaining the markings. On a new challenge ask whether the previous plan still works and which deliveries deserve a charge. Distinguish noticing a different map from deciding to change strategy. Check interest in a fresh challenge separately from repeating a solved one.

District capacity changes briefly show a signed difference beside the battery. A faster repeat of the same challenge plays a short chime and animates three stars above the result. The first time, ties and slower runs stay quiet. Retry clears the cue. Pass `--mute` or `--reduce-motion` to the Parcel Room launcher to silence the chime or skip the record scaling effect.
