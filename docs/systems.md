# Godot system studies

Use these examples from the toolkit checkout. Games receive planning guidance. Fixtures stay in the checkout. Set GODOT_BIN if needed. Run all system checks with `python3 -m unittest discover -s tests -p test_systems.py -v`. Each test copies the fixture to a fresh directory, invokes the engine and checks the report independently.

## Durable progress

Ask the planner to “plan migration of my checkpoint and reproduce a lost reward after closing the results screen.” Provide the oldest supported schema, the allowed loss and an anonymized example. See [save guidance](../skills/game-planner/references/save.md).

Try a simulated interruption on a disposable copy using a Godot editor on PATH.

```sh
study=$(mktemp -d)
cp -R evals/fixtures/systems/. "$study/"
echo '{"version":1,"coins":7,"victories":3}' > "$study/slot.0"
godot --headless --path "$study" -s study.gd -- claim 0 after
godot --headless --path "$study" -s study.gd -- load
godot --headless --path "$study" -s study.gd -- claim 1
```

The first command reports a lost acknowledgment. Both subsequent commands report 10 coins, generation 1 and one claimed reward. The fixture scans generations directly and needs no index. It models one writer, one grant and a local filesystem. It retains all generations. It cannot certify power loss, concurrent writers, cloud conflict handling or device storage. Keep the fixture isolated from actual save data.

## Economy

Ask “can a player afford the upgrade, and is there a reason to buy either option?” Share the reward schedule, purchase costs and competing goals. See [economy guidance](../skills/game-planner/references/economy.md).

From the repository root run `godot --headless --path evals/fixtures/systems -s study.gd -- economy base`. Replace `base` with `loop`, `price` or `better` to inject a repeatable refund, a price above the maximum income, or a dominant option across two contexts. Use `play earn,earn,earn,buy,refund` in place of `economy base` to try an action sequence from zero. The same rules handle all actions. The finite study proves affordability and compares two payoff vectors. It cannot establish human pacing.

## Entity decisions

Ask “why did this courier stall after a route changed?” Provide visible targets, topology changes and the retry budget. See [entity guidance](../skills/game-planner/references/entities.md).

Run `godot --headless --path evals/fixtures/systems -s study.gd -- courier base`. Each tick is one decision. A disappears at tick 1. B becomes the destination. At ticks 4 and 5 the courier spends two attempts, waits with the parcel at 6 and 7 and delivers when the route reopens at 8. Compare `clear`, `hidden`, `resume` (serialized state round trip) and `leak` (illegal hidden target). Review whether waiting with the parcel is appropriate. The example uses a binary route signal, with no navigation mesh or real-time scheduling.

## Generated objectives

Ask “can this seed trap the player behind a locked door?” Include the generator revision and required objectives. See [generation guidance](../skills/game-planner/references/generation.md).

Run `godot --headless --path evals/fixtures/systems -s study.gd -- graph 42 base`. The seed varies optional branches. Compare `order` and `cosmetic` against the gameplay digest. Try `locked` or `disconnected` to exhaust three attempts. Append a previous revision after the mode to check rejection. The witness visits the key, door and exit. This example validates a finite graph on one engine build. Continuous movement, physical clearance and engagement require separate checks.

## Play the three-day market

Run `python3 evals/market_session.py` from the checkout. The Portuguese interface uses the same rules as the offline study. Each day grants two coins. Choose a daily offer, the special package when affordable, or wait. Maximize points over three days. **Tentar novamente** repeats the offers. **Novo mercado** cycles through four scenarios. The revised package costs four coins. Its daily points use a separate seeded draw without replacement from 4 through 9, an experimental tuning range. Only today’s values are visible. Each day permits one purchase. Leftovers expire at closing. Use `python3 evals/market_session.py --classic` for the six-coin, eight-point package in the same interface. Closing the window copies displayed offers, rule variant, choices, points and balances into the printed local report directory. Compare attempts by seed and attempt index.

The opening shows the goal. The second day explains the deposit and the last day warns that unused coins expire. Each enabled card buys immediately. The HUD uses the same coin and star as the cards.

The launcher keeps one local best across scenarios and launches for each ruleset. The first finish sets a baseline. A strictly higher score plays a chime and shows a short animation before the highlighted result. Ties and lower scores keep the previous best. Use `--mute` to silence the chime and `--reduce-motion` to skip scaling. The best includes the effect of luck. Compare choices on the same offers to investigate strategy.

Godot stores score markers under the System studies project’s `user://` directory. To reset a study, close the game and remove only its `variable-*.score` or `classic-*.score` markers. Values range from 0 to 15. Invalid markers are ignored and preserved. A write failure leaves the improved score in memory for that session. The launcher does not import historical logs or synchronize scores across devices.

Before discussing the simulation, ask what the player expected to unlock, when they chose to spend, whether waiting felt worthwhile and what they would try next. Record the seed order (1, 101, 2, 102), choices, results and a keep, revise or defer judgment. Avoid revealing future offers during play.

Run `godot --headless --path evals/fixtures/systems -s study.gd -- market continuous` and repeat with `market resume`. The latter reconstructs state after day one from an in-memory checkpoint. These commands run the original economy. Both policies see the same daily offers in each scenario. One always takes the current offer and the other saves for the package. This fixed horizon has no passive income between sessions. All trials terminate after three choices.


For the revised economy replace `market continuous` with `market variable` or `market variable-resume`. Compare buying daily, saving then buying the package on day two and spending the rest, or buying on day one and saving for a final package. These are sample strategies. They do not predict the player’s choice or prove an optimum.

## Knowledge, messages and memory

From the checkout run `godot --headless --path evals/fixtures/systems -s study.gd -- knowledge unseen` and compare with `knowledge closed`. The courier remembers a bridge, observes its closure, explores a lane and finds it blocked too. The bridge reopens out of sight at tick 6 only in the first world. Both traces must remain identical. Compare `sight`, `check`, `letter` and `rumor`. The first three provide a credible observation at tick 7. A rumor triggers an inspection at tick 7. Compare `rumor` with `false-rumor` through tick 8. Only the inspection can confirm a reopening and release the parcel. Without a tip, `periodic` and `periodic-closed` inspect at tick 8, four decisions after exhausting retries. A failed check keeps the cargo and schedules another inspection four decisions after the observation. Use `restore-periodic` after the checkpoint to reproduce the uninterrupted schedule.

The rival saw the player help a merchant. A friend receives a letter about that event at tick 6. The stranger has no source. Compare their reactions before and after the letter. The second encounter should recognize the player. These examples exercise a scripted event and two relationships. They cannot establish general social behavior, actual visibility geometry or travel time.

Try a restart in a fresh directory. The checkpoint command refuses an existing character file. Each command starts a new Godot process.

```sh
study=$(mktemp -d)
cp -R evals/fixtures/systems/. "$study/"
godot --headless --path "$study" -s study.gd -- knowledge checkpoint
godot --headless --path "$study" -s study.gd -- knowledge restore-hidden
godot --headless --path "$study" -s study.gd -- knowledge restore
```

Both branches start from the same blocked snapshot with one parcel, no remaining attempts, two known closures and an undelivered social message. Only the last branch receives a separate road report. Compare ticks 5–7 against continuous play. The reader accepts only this synthetic checkpoint. Use the separate SAVE study for migration and interrupted publication.

## Remembering a favor after its influence fades

Ask the planner which facts stay true after a shopkeeper's gratitude fades. Identify the benefit the shopkeeper promised and which events could renew it. See [entity memory](../skills/game-planner/references/entities.md#remembering-an-event-and-acting-on-it-over-time).

Run the merchant study in a new disposable directory. Prices and days are illustrative. The scripted reader accepts only this day-two checkpoint and refuses to replace an existing file.

```sh
study=$(mktemp -d)
cp -R evals/fixtures/systems/. "$study/"
godot --headless --path "$study" -s study.gd -- favor continuous
godot --headless --path "$study" -s study.gd -- favor no-new-favor
godot --headless --path "$study" -s study.gd -- favor save
godot --headless --path "$study" -s study.gd -- favor resume
```

A rescue on day two grants one quest reward and a temporary discount. The price starts at 8 and returns toward 10 by one coin per game day. A new favor after the day-three visit renews the courtesy. The next price is 9 with reinforcement and 10 without it. Replaying the original rescue on day four has no effect. By day five both paths charge 10. The merchant still remembers the rescue and greets a returning customer. Compare the save and resume outputs together with continuous play. No system time enters the calculation.

## Facilitate a record playtest

Run `python3 evals/market_session.py --trial .game-dev/reports/trial-01`. Use a new directory for a fresh participant. Repeat the command with the same directory to reopen after closing the window. This variable market starts with a four-point record and copies earned records to the trial directory. Each launch has its own action log. Keep the directory local. The normal profile remains untouched.

Ask the agent to conduct the trial, one question at a time. Stop after the first result and leave the window open. The facilitator should ask what stood out before mentioning a record. Compare a repeat with the same choices, a lower result and a relaunch. Ask for the prediction before reopening. Follow the [interview protocol](../skills/game-planner/references/playtest.md#facilitate-a-live-session) and preserve any hints in the handoff.

## Rehearse a save repair

From a checkout with the 0.8.0 commit available, run `python3 evals/repair_trial.py`. The rehearsal extracts only the study scripts from Git. It uses separate temporary directories for the old version, patch, backup, restored copy and ordinary upgrade. It never accepts a live save path.

The old writer could publish generation 2147483647 after a corrupt high-number slot even though its reader rejected that generation. The patch returns `exhausted` before writing. Retain the original for recovery. On the healthy profile the exercise migrates, interrupts acknowledgement, reopens twice and retries a reward. It verifies the backup before restoring and checks progress with the original reader. This covers the released toolkit study. A shipped game's own executable and profile still require a game-specific check.

## Zero-point finish

The market uses **Você perdeu** only when a completed run earns zero. The result still shows the current score, personal best, expired coins and both replay actions. There is no extra cost or forced restart. To reproduce, save on the first two days and finish without buying. Repeat with a daily purchase on the final day for the positive-score control.
