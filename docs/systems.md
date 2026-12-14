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

Before discussing the simulation, ask what the player expected to unlock, when they chose to spend, whether waiting felt worthwhile and what they would try next. Record the seed order (1, 101, 2, 102), choices, results and a keep, revise or defer judgment. Avoid revealing future offers during play.

Run `godot --headless --path evals/fixtures/systems -s study.gd -- market continuous` and repeat with `market resume`. The latter reconstructs state after day one from an in-memory checkpoint. These commands run the original economy. Both policies see the same daily offers in each scenario. One always takes the current offer and the other saves for the package. This fixed horizon has no passive income between sessions. All trials terminate after three choices.


For the revised economy replace `market continuous` with `market variable` or `market variable-resume`. Compare buying daily, saving then buying the package on day two and spending the rest, or buying on day one and saving for a final package. These are sample strategies. They do not predict the player’s choice or prove an optimum.
