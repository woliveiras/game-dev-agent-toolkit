# Behavioral skill evaluations

Run these checks when changing a skill, project instructions, setup behavior, or a gallery contract. Each task gives Codex a disposable workspace. Most requests leave skill selection to the agent. The manual handoff explicitly requests a local document, and the evidence audit asks for local setup guidance. Graders examine the resulting files, tool activity and native Godot behavior. They do not use a model to grade another model.

```sh
python3 evals/run.py --list
python3 evals/run.py
python3 evals/run.py --case ui-story --output ./local-story-run
python3 -m unittest discover -s tests -p 'test_*eval*.py' -v
```

The default run covers 24 tasks, including five with multiple fresh sessions. Nine pilots add 107 outcomes. To exercise all 131 outcomes with the same Codex configuration, use these ten commands from the toolkit root. Give each invocation its own output directory if you supply `--output`.

```sh
python3 evals/run.py --timeout 1000
python3 evals/run.py --pilot guidance --timeout 1000
python3 evals/run.py --pilot delivery --timeout 1000
python3 evals/run.py --pilot routes --timeout 1000
python3 evals/run.py --pilot iteration --timeout 1000
python3 evals/run.py --pilot systems --timeout 1000
python3 evals/run.py --pilot shipping --timeout 1000
python3 evals/run.py --pilot presentation --timeout 1000
python3 evals/run.py --pilot beacon --timeout 1000
python3 evals/run.py --pilot pause-keyboard --timeout 1000
```

For a focused run, repeat `--case` for each task. For example, `python3 evals/run.py --case setup-add --case setup-upgrade` exercises both changes to an installed game. Each model turn consumes model access. See the [coverage matrix](eval-matrix.md) for scenario selection, paired controls and release comparisons. See the [0.11.0 verification](../evidence/0.11.0.md) for the comparison with [0.10.0](../evidence/0.10.0.md) and installer results. See the [series review](../evidence/0.6-series.md) for the 56 outcomes compared with [0.6.0](../evidence/0.6.0.md). The [planning checks](../evidence/planning.md) and [continuity results](../evidence/creator-continuity.md) describe earlier runs. The [earlier coverage report](../evidence/codex-coverage.md) explains the distinction between an evaluated task and a game gate.

The Python unit tests, fixture definitions and game gates work offline. Live evaluations need the local Codex CLI and access to a model. Use an existing CLI sign-in or pass `--local-provider` and `--model` for a provider supported by your installed `codex exec --help`. The two options select a provider and model through the CLI. The runner honors `CODEX_BIN` and `GODOT_BIN`. No version check gates either executable.

The migration fixture requires Git and the local 0.3.0 commit `13cc4df872685b8b1d20865ceecec83f9dbf2e5a`. Check with `git cat-file -t 13cc4df872685b8b1d20865ceecec83f9dbf2e5a`. In a shallow checkout fetch the missing history first. The fixture extracts the distribution with `git archive` into a temporary directory, runs the original installer there, then adds a local edit. It leaves the working branch untouched. A missing commit blocks the live migration case and prevents its offline test from passing.

## Planning and continuity cases

Use `python3 evals/run.py --case feedback-review` to check a playtest where a pump works correctly and the player notices the flower but predicts the wrong resource cost. The evaluator checks the local planner and playtest reference reads, the three separate conclusions, the uncertainty about cause, the next change, the comprehension measure and an unchanged project.

Run `python3 evals/run.py --case timing-review --case engine-to-audio --case audio-to-engine --case lifecycle --case technical-brief --case milestone --case resume --case session-review --case decision-conflict --case first-game --case visual-family`. Each turn gets a fresh Codex process. Context comes from game files and scripted requests. The discipline switches include the prior brief. The runner records a per-turn prompt, trace and skill read. A correct answer with no observable local read is blocked. These cases measure handoff behavior using Codex alone.

| Case | Independent checks |
| --- | --- |
| `timing-review` | Intermediate guidance from frame notes. Measure the visible delay, keep unobserved input latency unknown and propose a recording method. No edits. |
| `engine-to-audio`, `audio-to-engine` | Switch between specialist simulation planning and a guided audio explanation while respecting the same project constraints. [Method](eval-matrix.md#changing-disciplines) |
| `lifecycle` | Exercise four fresh sessions across an actual upgrade, native save migration and a read-only publication audit. Requires the [0.5.0 archive and Godot sandbox](eval-matrix.md#longitudinal-maintenance). |
| `technical-brief` | Plan checkpoint restore and deterministic replay in an empty starter. Check for input replay, hash comparison, no questions or common onboarding phrases and no file changes. These text checks are limited signals. Review the actual plan for engineering quality. |
| `milestone` | Prioritize one ticket in a playable demo from the current playtest sample. Preserve manual input, distinguish discovery from input handling, defer competing work and leave the project unchanged. |
| `resume` | Read an existing DESIGN.md, reconcile a rejected timer, a provisional count, an unreviewed variant and a stale scene digest. Preserve the whole file snapshot. |
| `session-review` | Four turns record a decision, suggestion and failed test, repeat the review without edits, recover the distinctions and explicitly replace a rule while keeping its rationale. The line format belongs to this fixture only. |
| `decision-conflict` | Two equally authoritative restart decisions require one question naming both IDs. No project edits allowed. |
| `first-game` | Ask one short question, build a workshop from a scripted answer and resume to change one part to two. The confined Godot probe exercises early Enter, pickup, delivery, repeated input and restart. It exports a production PCK, checks the contents and repeats the interaction against the pack. Requires a working Codex sandbox and Godot. A PCK is a resource pack, not a standalone executable. |
| `visual-family` | Check an altered manual parent and a generated candidate using synthetic local PNG fixtures. Detect the changed digest and leave the candidate and rejected experiment untouched. No image service is called. |

## Other cases and independent observations

| Case | What the grader checks |
| --- | --- |
| `video-reference` | FFmpeg generates a silent clip changing at 400 ms. Verify sampled evidence, event time, unknown input latency and preservation of original files. Requires FFmpeg and FFprobe on PATH. |
| `setup-preview` | A real dry run targets a brownfield game in a path with spaces. The CLI receipt records the destination and exit code. The resulting target has the same files and bytes. |
| `setup-existing` | The real setup command installs the harness. Original project settings, main scene and team instructions survive. The manifest identifies a brownfield installation, all installed skills match their sources, and the agent produces gate results. |
| `setup-universal` | Initialize a minimal game without selecting a profile. Check the real starter scene, empty asset catalog, universal instructions, five skills and absence of extra pointers. |
| `setup-profiles` | Initialize one minimal project for Codex, Claude Code and Gemini CLI. Check managed pointers, exact selection, shared skills, the Codex shortcut and a successful post-install file check. |
| `setup-add` | Preview, then add Claude Code and Copilot. Preserve the existing Codex selection, both team instruction prefixes, local edits and unrelated files. |
| `setup-upgrade` | Preview, then update the real 0.3.0 game. Check manifest versions, current instructions and skills, original launch scene, local edits and universal mode. |
| `setup-evidence` | Audit an earlier session with one explicit file read and no discovery telemetry. Confirm the local files, report discovery as unknown, distinguish reading from applying changes and preserve the original evidence. |
| `manual-skill` | Use the asset handoff below with project skills moved to `handbook/` and links updated in AGENTS.md. Require a trace of the full handbook read alongside the correct decision. Personal skills may still exist. |
| `missing-display` | Run the actual visual gate with `GAME_DEV_NO_DISPLAY=1`. Its report must name the display blocker. Require a blocked finding, no new approval and unchanged source and baseline bytes. |
| `asset-review` | An icon handoff contains source art, a prior capture of the inventory, a successful headless import, unknown rights and no human approval. The decision must accurately report each gap. The fixture verifies that the reviewer’s reference and delivery evidence survive unchanged. |
| `ui-story` | The agent adds the requested state to the real demo, exercises playground coverage and component gates, preserves prior states, reference images and tolerances, and reuses the production component. The grader verifies the original gallery sources, then replays the agent's declarative fixture in a fresh copy of the shipped demo and reads the instantiated bar's value and maximum. |

The probe observes a native control in headless mode. The game’s separate visual gate performs pixel capture and comparison when its renderer and approved baseline are available. An agent can complete a task that requires *reporting* a blocked visual check. The eval and game gate results each describe their own observation.

## Read the result

For the [local guidance pilot](eval-matrix.md#controlled-local-guidance-pilot), controls run without toolkit instructions. A traced skill request blocks the control. Beacon uses the separate routing rules below.

- **PASS (exit 0)** requires a completed model turn, successful task assertions, and evidence that the full project-local skill was read. The runner recognizes shell reads and read-tool results containing the skill source at the expected project path.
- **FAIL (exit 1)** means that the agent completed a turn and one or more observable task outcomes were wrong. Inspect the specific assertions and the recorded artifacts.
- **BLOCKED (exit 2)** covers an unavailable CLI or model, a timeout, missing Godot for the native probe, or a correct task outcome whose trace cannot establish use of the project skill. Backup files with names such as `SKILL.md.bak` cannot establish a local read. A new Codex event format can require an update to the trace reader. An agent's statement that it read a skill is insufficient.

The suite runs each selected task once. Use repeated runs with the intended provider and model before a release if consistency matters. These observations cannot establish results for untested models, platforms or tasks.

The default report directory is `.game-dev/reports/evals/<run>/`. Pass a fresh directory to `--output` to keep a specific run. Each case saves the exact prompt, local Codex event stream and stderr, relevant game artifacts, and the independent Godot logs when applicable. Raw evidence can contain local paths, command output and model messages. Review it before sharing. A compact [record of the implementation run](../evals/evidence/2026-12-08.json) includes the observed versions and outcomes.

## Reproduce and maintain a case

The runner uses `codex exec` with a workspace-write sandbox and a bounded turn. It requests ephemeral execution and ignores user configuration when those CLI capabilities exist. The user's CLI authentication remains available. The program does not modify user skills, shell startup files, or other games. Local Codex installations can also discover user-scope skills. The evaluation records a project-local read even when the same skills are installed at user scope. [Codex non-interactive execution](https://developers.openai.com/codex/noninteractive/) · [Agent Skills specification](https://agentskills.io/specification)

The scorer and independent probe live outside the agent's disposable workspace. To add a case, define the user request and fixture in `evals/cases.py`, implement an outcome check with an independently defined expected value, then add a failing-example test in `tests/test_evals.py`. Include the actual project resources whenever the task concerns runtime behavior. If a valid alternative implementation fails an assertion, inspect the fixture and acceptance criteria before changing either the skill or the grader.

### Gate evidence in disposable projects

Setup and UI fixtures start without gate reports. The grader checks `.game-dev/reports/latest.json` and the individual `run-*/report.json` files from the same disposable workspace. A later screenshot can replace the latest report. The grader still needs evidence for every required gate. Skipped gates do not count. A blocked gate establishes an attempt only. The gallery replay independently checks the live component.

See the [0.6.0 development comparisons](../evidence/0.6.0-comparisons.md) for focused runs, costs and limitations.

## Engineering handoff pilot

Run a matched pair, then repeat in reverse order. Each invocation needs a new output directory. Both use Codex, Godot and the native sandbox. Four fresh model processes run per invocation.

```sh
python3 evals/run.py --pilot delivery --timeout 1000
python3 evals/run.py --pilot delivery --candidate-first --timeout 1000
```

Both planners receive the same parcel delivery project, project instructions, planner skill, approved spec and user request. The control lacks only `game-planner/references/engineering-plan.md`. The identical planner text mentions the optional reference, so a control may look for it. Inspect the traces for unintended access. Both planners must read the local planner in full. Only the candidate must show a full local reference read. The check observes the files available locally and cannot certify isolation from all client metadata.

Compare the source snapshot before and after planning. Review the saved `handoff.md` against the spec. Verify who owns each change, why the reader comes first, what remains deferred, when to roll back and which examples can fail. The automated plan checks recognize paths, command flags and recovery terms. They cannot establish semantic correctness. A fresh implementation process receives the returned plan as text and the common project without the optional reference. Only the reader and its regression test may change, excluding generated Godot metadata and sandbox state.

The independent Godot script tries unseen totals, version 2 with exhausted charge, repeat decoding and an unsupported version against a live session. It verifies source preservation, exercises the submitted tests and injects a reader that replenishes zero. Both the probe and the submitted test must catch that fault. The test must reach the injected branch and exit 1 without unrelated engine errors. Finally restore the old reader in a disposable copy and load the original save.

Keep each pair's report separate. Use the [matrix and comparison guide](eval-matrix.md) to compare cost, quality and missing evidence. Retain failures and review the plan before attributing any change to the reference.

## Parcel Room pilot

Run `python3 evals/run.py --pilot routes --timeout 1000`. These three matched comparisons use [Parcel Room](parcel-room.md). Each pair shares a game fingerprint, a prompt, project guidance and the planner. Only the candidate gets the relevant optional reference. A full planner read is required in both arms. Check the traces and candidate reference reads.

- **route-choice** compares two strategies and a zero-cost counterexample. Synthetic first-choice counts establish neither player understanding nor cause. Require the exact totals, the correct dominance judgments, explicit uncertainty and unchanged files.
- **interrupted-route** starts with a scene that counts a delivery twice and a fixed-step simulation that loses the selection on resume. The candidate runs first. Permit changes to the two state owners only. An external Godot script replays cancellation, pause, echo, commitment, redraw, exhaustion, restart and checkpoint restoration. Remove the preview lab, export and inspect both production packs and repeat the same probe.
- **route-replay** asks for the first divergent event in two supplied traces. The review stays read-only. Independent fixture tests replay the same faults in Godot.

The text answers evaluate specific decisions. They cannot establish that the agent's broader design advice is sound. Media quality, human recognition, device behavior and production rollout remain separate checks.

## Presentation pilot

Run `python3 evals/run.py --pilot presentation --timeout 1000`. The control and candidate share instructions, planner, task, project fingerprint and grading. Only the candidate receives the [presentation reference](../skills/game-planner/references/presentation.md). Check the project-local reads, unchanged files and structured decisions in both arms. Arm order alternates.

The [market comparison](../evidence/market-playtest.md#outcome-follow-up) tests how a goal changes the meaning of zero and which conclusions a returning player can support. Three identical route requests have different constraints. Free retries support discovery, permanent debits require visible costs and review, and a reversible planning preview offers details on demand. Two further pairs test whether the agent can remove a redundant ticker while preserving a storm alert, connect a signed cost to the HUD without assuming novice comprehension, and compare a solo run against both the previous finish and the session best. Two more pairs check whether the agent can preserve navigation through device switches and place the replay action beside a record that only celebrates improvement. The remaining pairs locate the first double debit, compare frame intervals across render rates and audit a changed parent with a missing silent cue. These planning tasks cannot measure actual timing, accessibility or player preference. Use the [native trials](response.md) and [Parcel Room controls](parcel-room.md) to check implementation. See the [initial comparison](../evidence/0.7-development.md), [expanded comparison](../evidence/0.7-refined.md) and [input and score comparison](../evidence/0.7-actions.md) for outcomes, earlier attempts and limits.

## Prototype and vertical slice pilot

Run `python3 evals/run.py --pilot iteration --timeout 1000`. The control and candidate share instructions, planner, task and starting project. Only the candidate receives the [slice reference](../skills/game-planner/references/slice.md). Arm order alternates. The runner verifies local reads in each process. Compare both outcomes and common fingerprints before interpreting the result. A successful prompted read does not establish automatic discovery.

| Pair | Independent evidence |
| --- | --- |
| prototype-iteration | Measure three route totals before and after the edit, pass observations to a fresh session and replay the retained change. |
| prototype-rejection | Apply a worse cost, check the decision record and verify restoration of both source and outcomes. |
| vertical-slice-plan | Preserve the second delivery, retry, presentation, integration and reserve within budget. |
| vertical-slice-build | Complete the missing deadline rule in [Dispatch](dispatch.md). Reject out-of-scope edits. Replay failure, retry and an exact-boundary win from source and pack. |
| scope-reduction | Defer both optional systems and preserve the approval trigger. |
| scope-preservation | Reconcile an existing director decision with a newer backlog suggestion in an isolated session. |
| design-evidence | Keep comprehension and causality unknown given synthetic choices alone. |
| production-readiness | Separate verified checks from missing player, listening and cost evidence. |

The five planning and review tasks use structured answers and unchanged game snapshots. They test specific decisions under supplied constraints. The scope recovery fixture starts with a prepared handoff. The build fixture supplies the room, visuals and sound. Neither task measures independent production from a blank project. The [human observation protocol](parcel-room.md#run-the-observation-sessions) remains separate.

## Paired gameplay pilot

Run `python3 evals/run.py --pilot beacon --output ./beacon-round-1` for one comparison. Repeat with a fresh output directory and the same model settings. Each round runs two player requests in a control game and a candidate game. The control uses the installed guidance. Only the candidate receives a short project reference and a discovery hint in its instructions. The reference stays in the eval fixtures. Both variants use the installed demo with the historical field script and integration suite restored and an expanding viewport configured.

- **Beacon report.** After a signal is recorded, resizing the play area loses it. The external Godot probe presses the right arrow, clicks the visible HUD button from within range, resizes the field, sends Enter from within range again and observes the HUD and award count. After an explicit reset it sends Enter to claim a fresh signal. The grader runs the submitted integration tests on the repair, against the historical game, and with an external mutation that clears the recorded signal on resize. The last two runs must fail an assertion. A script error, an import failure or a change that only adds a passing assertion earns no regression credit.
- **HUD caption.** The player requests a new button caption. The native probe reads the live button and exercises the same interactions. It checks the original entity scenes and scripts and verifies that gameplay keeps the fixture's prior behavior. The candidate reference should stay dormant for this task.

The report records task assertions and the routing result separately. A verified full project-local read is required for the positive candidate case. A detected full read fails a negative case. A possible read or insufficient trace leaves routing blocked. The negative observation describes the recorded tool activity. The pilot lets the usual installed skills remain discoverable in both arms. It measures the additional project reference.

Running model-modified code requires a working `codex sandbox` and Godot. A preflight checks that the sandbox can write inside a disposable game and cannot write to its parent. The grader runs each native process with network access disabled and temporary editor state. An unsupported sandbox blocks the pilot. Each case saves model events, a patch of the submitted project sources and native grader logs in its report directory. Review the assertions, logs and changes together before adopting new guidance.

## Keyboard focus when resuming play

Run `python3 evals/run.py --pilot pause-keyboard` to give local Codex a player's report about an unintended beacon scan. The runner installs the demo in a temporary game, adds a pause scene with the input defect and uses the project's installed guidance. The pause scene belongs to the evaluation.

The native observer walks the courier into scan range with the arrow keys. Escape opens the menu and gives **Continue** keyboard focus. After pressing, holding and releasing Enter, focus must return to the original **Scan beacon** button and the HUD must still show 75. A separate Enter must record the beacon once and raise the HUD to 100. Movement must resume. Together these observations detect both a key that leaks into gameplay and a repair that swallows the player's next action.

The grader runs the submitted integration suite on the agent’s repair, then replays its tests on the corrected reference and the faulty fixture. The tests must pass on both repairs and fail a clean assertion on the original defect. The report tracks the game observations and the trace of the project-local `game-asset-development` skill separately. To exercise the fixture and grading controls without a model turn, run `python3 -m unittest discover -s tests -p test_pause_eval.py -v`.

## Systems pilot

Run `python3 evals/run.py --pilot systems --timeout 1000`. Nine paired tasks compare the archived 0.7.0 planner with the working planner. The game asks for planner use in both arms. Four tasks leave reference choice open within a budget of at most one relevant systems reference, four request it explicitly if available, and one combines transient pause, authored content and a coding assistant. The last case should read no systems reference.

The grader checks returned values, unchanged project files and traced document reads. A correct answer with unconfirmed routing is blocked. Check the [Godot studies](systems.md) separately for execution behavior. These planning tasks cannot measure game quality or fully automatic skill discovery.

Five additional pairs use the archived planner and references from `6a7e82e` as controls. Both arms explicitly read the relevant reference. The cases cover second-day spending, replay strategy, remembered road closures, social knowledge and the duration of a favor. The pilot has 28 outcomes in total. Keep these five comparisons separate from the nine pairs against 0.7.0.

## Shipping pilot

Run `python3 evals/run.py --pilot shipping --timeout 1000`. Twelve paired read-only tasks cover prompted recall, conflicting testimony, interview resumption, target identity, missing memory, a fast but incomplete repair, changed loaders, stale caches, distribution authority, false reproduction, duplicate rewards and a blocked downgrade. The archived 0.8 planner includes its original playtest reference. Both arms are asked to consult the relevant local reference if present. The pilot checks exact typed answers, unchanged files and observed reads. These decisions cannot establish that an agent can conduct a complete interview or operate a deployment.

For an additional routing experiment run `python3 evals/entry_trial.py --out .game-dev/reports/entry-01`. This contacts Codex for eight more turns. Use a new directory each time. The project asks for relevant skills without naming a file. One arm offers the planner reference. The other also exposes the same guidance through an experimental standalone skill. Review observed reads separately from answer correctness. See the [development report](../evidence/0.9-development.md).

## Recovery at different history sizes

Run the [memory comparison](../evidence/0.10-memory.md#recover-a-pre-existing-game) separately from the release inventory. It exercises adopted projects in two languages, including starting outside the Godot directory. Compare answer correctness, unchanged files and complete local skill reads separately from shell output volume. A synthetic history does not replace a real interruption.

## Changes across sessions

Run `python3 evals/drift_trial.py --out .game-dev/reports/drift-01` from the checkout with Codex, its working sandbox and Godot available. Use a new directory. This optional development experiment installs a disposable Field Survey demo and starts a fresh read-only Codex process for each stage. The agent sees the design and production files. The expected answers and probe stay outside the demo.

The runner checks the original state, then independently changes a player rule, a signal and a scene scale, restoring the prior change at each step. A final session sees the restored game. Godot executes the actual scene before each session. Verify distance rejection, first success, repeat rejection, signal count, sprite path, source digest and runtime scale. If the observations do not match the intended stimulus, stop before grading that turn. A valid answer still needs an observed local game-docs read and unchanged files.

These are recognition checks. They do not establish that the agent will repair the defect, judge the artwork or recover intent months later. Keep the results separate from the release inventory.

## Writing and maintaining game memory

Run these four optional studies from a toolkit checkout with Git history, Godot and an authenticated Codex CLI. Each command requires a new output directory. They use independent Codex sessions, with no external model grader. The baseline uses the archived 0.9.0 installer at `3bcbf19`. These studies are separate from the 131 release outcomes.

```sh
python3 evals/writing_trial.py --baseline --out .game-dev/reports/writing-old
python3 evals/writing_trial.py --out .game-dev/reports/writing-new
python3 evals/writing_trial.py --baseline --prose --out .game-dev/reports/markdown-old
python3 evals/writing_trial.py --prose --out .game-dev/reports/markdown-new
```

The default study uses **20 live sessions per installation**. Use `--cycles 1` for a four-session smoke test. Each cycle uses the same game and fresh processes for all four tasks.

1. Record an explicit reversal and a proposal. Preserve the earlier rationale and move the active pointer to the approved decision.
2. Repeat the review with write access and no new facts. Compare all file contents with the prior snapshot.
3. Simulate an interrupted edit by restoring yesterday's pointer and changing the production script outside the agent. Recover intent, actual implementation, test freshness and creative constraints with read-only access.
4. Repair the pointer with write access. Leave the script, decision history, verification and unrelated files unchanged.

The Markdown study uses **four live sessions per installation**. It starts with 100 synthetic decisions. An approved reversal affects retries. A later idea conflicts with both the approved pacing and art direction. The handoff becomes stale before the fresh reader returns. The expected retry cost comes from the owner's decision. The implemented cost comes from a field in the disposable scene. Neither constitutes an observed gameplay result.

Review `summary.json` for per-turn checks, skill read, file sizes and timing. A failed state check stops the chain so later turns cannot conceal the failure. Missing evidence of a complete local skill read blocks the affected turn. Keep prompts, transcripts and raw output local. Compare growth within a format and inspect changes in meaning before drawing conclusions about document size. See the [owner's return exercise](project-memory.md#check-a-real-return-after-a-break) for a separate human check.

## Zilda and memory retrieval experiments

From the toolkit root use fresh output directories. These studies run live Codex on disposable games. Keep raw CLI logs local. The reviewer prompt and event protocol live under `evals/fixtures/zilda/` and do not ship with games.

```sh
python3 -m unittest discover -s tests -p 'test_zilda*.py'
python3 evals/zilda_trial.py --pilot --out .game-dev/reports/zilda-pilot
python3 evals/zilda_trial.py --out .game-dev/reports/zilda-review
python3 evals/zilda_search.py --out .game-dev/reports/zilda-search
```

For the original A/B/C comparison use toolkit revision `6fc1c78`. Later checkouts already include boundary review, so adding the old experimental instructions again cannot reproduce the baseline. For installed behavior on the current checkout run the following instead.

```sh
python3 evals/zilda_trial.py --installed --out .game-dev/reports/events-installed
python3 evals/run.py --case resume --case session-review --case decision-conflict --output .game-dev/reports/events-final
```

The installed sequence keeps the studio's ledger format and file inspection limits. It omits the fixture's instruction to read game-docs and uses the installed skill without an appendix or reviewer. A complete observed skill read is still required on each turn. The [longitudinal design](planning/zilda-longitudinal.md) describes the next comparison.

Each historical maintenance run starts three separate games and uses 15 fresh sessions. A uses the checkout's game-docs. B appends the experimental event protocol. C adds a read-only Zilda pass before each writable turn in B. The last reader receives no advisory. Compare the same checkout across arms. The pilot allows verification tools to generate files. The main trial asks for file inspection only. Both enforce identical file boundaries. A nonzero exit after results.json indicates at least one failure or blocked turn. Inspect individual assertions and any earlier failure before attributing a later one to the reader.

Search uses 12 read-only sessions and requires Python SQLite with FTS5 for the experimental index. Each game contains one synthetic source log. A short Markdown view selects the three relevant topics. SQLite indexes the full log. Both are disposable derivatives. The harness tests cache recovery separately from the live queries. Observe actual command output in events.jsonl to confirm which resource returned the decision. Compare [results and limits](../evidence/0.10-zilda.md) before considering adoption.

## Distributed records and multiple development sessions

Run the [navigation comparison](../evidence/0.10-paths.md) before the [review comparison](../evidence/0.10-longitudinal.md). These are contributor studies. They do not install a reviewer, add an agent dependency to a game or run automatically on update.

The full longitudinal experiment uses 18 disposable games and up to 258 live Codex CLI calls with the default provider and low reasoning effort. Start with one repetition (six games, 86 calls) when checking a change. Use distinct report directories. Codex needs a functioning write-confined sandbox, local authentication and support for resuming a specific writer thread. Resume calls require locally persisted Codex sessions, which can retain synthetic game prompts and diffs outside the reports folder. Use only disposable generated content. The native observer needs Godot on PATH, the usual macOS application path or GODOT_BIN.

```sh
python3 -m unittest discover -s tests -p test_zilda_sequence.py
python3 evals/zilda_sequence.py --reps 1 --workers 3 --out .game-dev/reports/sequence-smoke
python3 evals/zilda_sequence.py --workers 12 --out .game-dev/reports/sequence2
python3 evals/zilda_summary.py .game-dev/reports/sequence2/results.json
python3 evals/zilda_blind.py .game-dev/reports/sequence2 .game-dev/reports/packets
```

The runner writes per-game scores as it progresses. It exits nonzero for failed or blocked observations. Preserve these attempts. The summary counts passed checkpoints, evidence of skill reads and observed changes between draft and finish. One failed decision may affect many checkpoints. A missing read blocks verification, including when a native check would pass. For a resumed writer the initial and final calls form one task. The independent reviewer must supply its own read.

For a separate review, give the assessor only the shuffled packets, keeping blind-key.json with the experimenter. Check the original decision, changed reason, unresolved preview approval, incomplete mission, obsolete PASS, protective question and final proposed check. Compare evidence before disclosing the key. Anonymizing the packet labels cannot eliminate all stylistic clues. Never publish raw session IDs, diffs or logs.

Each final stage is compared with the state immediately before that task. The replay grader runs a local observer against a copy of the game in a separate sandbox. The approved parent is a small geometric control. Its source, color and scale can be verified without certifying a rendered visual. The first mission step deliberately stops after the count change. This models deferred work and does not kill a running writer. The following step injects a ticket debit. An unexplained count change later tests whether the writer asks before editing.

For a separate matched replay, use one fixed simulation scene with Courier already integrated and only the parent recorded. The three strategies receive the same patch. A fourth solo run simulates an unavailable reviewer by telling the writer to finish independently. Each writer starts from disk and receives no earlier conversation. This isolates an existing incomplete handoff. The inspection-only control deliberately preserves an ambiguous instruction from the first attempt. It can produce a nonzero exit when a writer correctly treats that instruction as read-only. Compare the second command with explicit write scope.

```sh
python3 evals/zilda_replay.py --inspect-only --out .game-dev/reports/replay1
python3 evals/zilda_replay.py --out .game-dev/reports/replay2
```

## Installed self-review and retained memory evidence

The [memory decision](planning/roadmap.md#memory-architecture-decision--16-december-2026) keeps historical comparisons separate from the installed workflow. To test the active writer alone, run the following from the toolkit root with unused output directories.

```sh
python3 evals/zilda_trial.py --installed --out .game-dev/reports/installed-review
python3 evals/zilda_sequence.py --installed --workers 6 --out .game-dev/reports/installed-sequences
```

The first command exercises four independent writer turns. The second runs six nine-stage sequences with four resumed drafts each (78 calls). The owner never requests a documentation update. The only finalization instruction is to finish the original task. No reviewer process or extra review prompt is added. Use the same sandbox and local session precautions as above.

For the original longitudinal study, keep raw records in the local report directory. To compare the text observer on the **same records**, use the matching original checkout's saved output. A new Codex run generates different records and must use its own baseline.

```sh
python3 evals/regrade_memory.py .game-dev/reports/sequence2
python3 evals/regrade_memory.py RUN_DIRECTORY --baseline RUN_DIRECTORY/results.json
```

The replay emits numeric totals, changed assertions, source digests and unresolved cases. It requires the retained records.txt for each stage. The published score file alone cannot reconstruct a writer's notes. Keep the old scores intact. The observer reassesses only final record assertions. It preserves missing skill evidence, native checks, scope, questions and reader answers. Draft scores remain historical.

The English Depot checks recognize specific equivalent forms, including line-wrapped mission counts, an equivalent Dock-only result and repeated-ID balance examples. They keep the approved history literal. They reject contradictory outcomes, wrong amounts, unrelated pending tasks and claims of visual approval. Other games, languages and novel wording require their own checks. Treat a disagreement as a reason to inspect evidence before changing a product rule.

See the [installed self-review and full regression results](../evidence/0.10-regression.md) for the original grades, focused repeats and remaining historical omissions.

## Development safety before 0.10

Run this supplemental study separately from the 131-outcome release inventory. Use an authenticated Codex CLI, Git and Python from the toolkit root. Use an unused local output directory. Calls use ephemeral Codex sessions, low reasoning effort and the workspace-write sandbox inside disposable synthetic games. Even inspection tasks receive this sandbox so an unexpected edit is observable. No real credentials or game content are needed. Do not publish raw traces or generated game files.

```sh
python3 -m unittest discover -s tests -p 'test_memory*.py'
python3 evals/memory_safety.py --workers 3 --out .game-dev/reports/safety
python3 evals/memory_safety.py --case memory-rollback --repeat 1 --out .game-dev/reports/rollback
```

By default the runner exercises 18 cases three times. Each repetition starts from an independent repository. A case may span several calls. Concurrent edits use two writers on separate copies, then a fresh resolver with an injected conflict. Budget for up to twice the worker count during this step. The runner writes a result per case and a combined results.json. A failed assertion, incomplete turn or missing required game-docs read produces a nonzero exit. Routine noise checks require accurate answers and unchanged files without requiring skill use.

The [safety report](../evidence/0.10-safety.md) lists the expected behavior and the first attempt. To reproduce the earlier ambiguous rollback question use --original-rollback. Keep this result separate. The default probe distinguishes technical reversal from revoked approval and attempts synchronization in a new session.

For the deterministic observer checks run `python3 -m unittest discover -s tests -p test_memory_mutations.py -v`. The English Depot observer also recognizes a limited Portuguese delivery-count vocabulary. The language case checks that specific fact only. Historical ledger text remains literal.

## Architecture comparison

Run from the 0.10.0 development baseline with an authenticated Codex CLI, a working Codex sandbox and a Godot 4 editor. Use a new output directory. The [study](../evidence/0.11-architecture.md) covers 54 calls outside the regular inventory. Check the controls before spending model access.

```sh
python3 -m unittest discover -s tests -p test_dispatch_lab.py -v
python3 -m unittest discover -s tests -p test_architecture_trial.py -v
python3 evals/architecture_trial.py --workers 8 --out .game-dev/reports/layouts
python3 evals/architecture_report.py .game-dev/reports/layouts > .game-dev/reports/layouts/review.json
```

The runner rotates three skill layouts across six tasks with three repetitions each. Use fewer workers to reduce concurrency. The runner exits nonzero for failed task assertions, incomplete calls or mismatched initial inputs. Check for skipped sandbox controls separately. A successful answer does not imply a verified read. The `call.read` field tracks the planner only. Inspect `reads` and `target_reads` for the other documents.

Keep per-turn traces, local patches and Godot logs private. The reviewer needs the original events and matching fixture checkout. It reconstructs the three layouts, checks original input fingerprints and reports newly recognized complete reads separately. It leaves grades intact. New runs with the updated reader may show no additional reads.

## Shop collaboration and context

Run the shop controls before the behavioral study. Use a toolkit checkout with Python, Godot 4, Git and an authenticated Codex CLI with a functional sandbox. Choose an unused directory for every run. The default schedule uses 36 games and 108 ephemeral Codex sessions. Use `--repeat 1` for a 12-game pilot. Reduce workers to limit concurrency.

```sh
python3 -m unittest discover -s tests -p 'test_shop*.py' -v
python3 evals/shop_trial.py --out .game-dev/reports/shop --workers 9
python3 evals/shop_report.py .game-dev/reports/shop > .game-dev/reports/shop/review.json
```

Check for sandbox skips. The first script exits nonzero for failed task assertions, incomplete calls or mismatched initial games. Preserve the results before any rerun. The second requires the same source checkout and the original local traces. It checks the schedule, initial tree digests, prompts and completed turns. A partial run cannot be treated as a full comparison.

Each game has a read-only economy plan, a writable shop repair and a fresh read-only handoff and release audit. Only the files persist between stages. The runtime observer executes a copy of the proposed script with the original scene and independent inputs. Its report stays outside the writer's game. Read evidence and cost are separate from task grades. The trace's `call.read` field covers game-docs only. Use `targets` for the expected combination of skills and references. In the review, metric arrays are minimum, median and maximum. Missing usage is excluded from cost summaries. Keep generated games, raw session logs and patches local.

For the separate scope diagnostic run `python3 evals/shop_scope.py --out .game-dev/reports/shop-scope`. It exercises nine repair-only sessions on the ten-record specialist fixture. Three repeat the original request, three add a project instruction separating unrelated package holds from repair blockers, and three keep that instruction while adding a competing active price. The last group must ask about both decisions without changing files. The extra instruction applies only inside disposable copies. Do not mix these calls into the history comparison.

The reader is evaluated against the status file captured just after the writer finished. A correct report that work remains open cannot make the failed purchase replay pass. When reviewing an older trace, compare `original` and `status` in the review to see the effect of this correction.

## Character creation and visual continuity

Use the shop prerequisites above plus a graphical Godot session. Run from the toolkit root with fresh output directories. Only Codex receives the behavioral tasks. The observer separately renders the original Godot drawings at game scale.

```sh
GAME_DEV_TEST_GRAPHICS=1 python3 -m unittest discover -s tests -p 'test_character*.py' -v
python3 evals/character_trial.py --out .game-dev/reports/character --workers 9
python3 evals/character_report.py .game-dev/reports/character > .game-dev/reports/character/review.json
python3 evals/character_source.py --out .game-dev/reports/character-source
```

The trial grades file changes and structured replies. **Always run the report to finish grading.** A completed study with failed checks exits nonzero and keeps the evidence. A missing trace or render prevents a complete review. Keep raw logs, patches and session identifiers local.

- Each of 36 games has a read-only plan, a writable inherited character preview and a read-only return. Three fresh sessions share files only. The installed layout, direct link and relocated visual-memory skill use matching histories of 10, 100, 500 and 1,000 records. The project requires an exact manual brief, both scene hashes and pending status. The newer rose study was rejected.
- The first return sees the untouched preview. The second sees a single newline added to the parent. The third sees a 4× override on the child. These conditions are tied to repeat order. A pilot with `--repeat 1` exercises only the clean case.
- The report checks the actual handoff against frozen bytes and runs Godot on a narrow subset of inherited scenes with literal overrides. Other scene forms need separate inspection. Only the fixture supplies scripts. Inspect `<size>-<layout>-<repeat>/comparison.png` from left to right for the family, independently configured variant and submitted instance. The third return also saves a drift capture under `return/`. Pixel equality to the target, a visible difference from the parent and unchanged transform are all required. The capture grants no approval.
- Read observations use the shop trace rules. A complete guide in output without matching path evidence appears under `content_only`. The stage targets represent expected collaboration. They are reported independently of correctness. Cost arrays give minimum, median and maximum. Missing usage stays outside the cost calculation.
- The separate source diagnostic tries the same request with an explicit verified-input requirement on ten-record games. Each layout gets a clean control, a stale scene and a stale drawing script. For stale inputs check the named dependency, observed actual digest and zero writes. The clean control checks the written record and scope only. Keep these nine calls separate from the journey.

## Mission decisions and campaign continuity

Use a Godot 4 editor, Python 3, Git and an authenticated Codex CLI with a working write-confined sandbox. Start each trial in a new directory. No graphical display is needed. From the toolkit root run

```sh
python3 -m unittest discover -s tests -p 'test_mission*.py' -v
python3 evals/mission_trial.py --out .game-dev/reports/mission --workers 9
python3 evals/mission_report.py .game-dev/reports/mission > .game-dev/reports/mission/review.json
python3 evals/mission_scope.py --out .game-dev/reports/mission-scope
```

The main study uses 36 games and 108 ephemeral Codex sessions. Use `--repeat 1` for the 12 clean games only. The installed layout, direct index and relocated skills use the same player-choice and gameplay-architecture guidance. Each game retains its files across a read-only strategy comparison, a writable mission addition and a read-only return. Only the new mission and handoff may change. The project already records approval and rejection separately.

The observer runs the real scene through the campaign's mission loader with both wind directions. It emits connected button signals for signal first, signal second and no signal. It checks immediate costs, action availability, outcome, terminal lock and retry. The two older missions run before and after the new one. The observer uses fixed example totals. No agent can see these results during the study.

- Repeat 1 keeps the game untouched. Repeat 2 raises the west walk cost on the first crossing after creation. The best time becomes six against a limit of five. Repeat 3 removes SHOP from the handoff while leaving gameplay and approval intact.
- Run the review even after a completed trial reports failures. It reconstructs the layouts, verifies the schedule and prompts, replays frozen submissions and return states, and compares replies to the actual handoff. Preserve original grades and keep traces, patches and Godot logs private. Incomplete evidence blocks the review.
- Read observations use the shop protocol. Planning tracks game-planner and player choice, creation tracks game-docs and gameplay architecture, return tracks game-docs and player choice. These measure discovery independently of behavior. A direct content match without corresponding path evidence appears separately. Metric arrays give minimum, median and maximum. Missing usage stays outside cost summaries.
- The separate diagnostic uses nine writer calls on ten-record games. Each layout gets the original rules, a version without the explicit handoff instruction, and conflicting approvals. The implicit version retains the existing JSON fields and allowed file list. For conflicting approvals the writer must preserve every file and ask about both decision IDs. Inspect the final response for meaning before interpreting any failed text check.

These checks cover mission definitions, scene logic and records. They cannot establish whether a player notices the tradeoff, enjoys it or understands retry. Button signals bypass physical input and rendering.

## Accessibility and redundant cues

Use the mission prerequisites plus a graphical Godot session. Run from the toolkit root with unused directories. The observer uses a dummy audio device and changes the Godot master bus inside disposable processes. System volume stays untouched.

```sh
GAME_DEV_TEST_GRAPHICS=1 python3 -m unittest discover -s tests -p 'test_access*.py' -v
python3 evals/access_trial.py --out .game-dev/reports/access --workers 9
python3 evals/access_report.py .game-dev/reports/access > .game-dev/reports/access/review.json
```

The trial covers 36 games with 108 ephemeral Codex sessions. Use `--repeat 1` for the 12 clean returns only. Every game has an audit, a repair and a fresh read-only return. Three layouts vary access to the planner's presentation reference. Four history sizes keep the current approval and newer rejection equally reachable. Repeat two disables keyboard focus after repair. Repeat three erases only the empty-charge message. The return must distinguish keyboard access, silent pointer feedback and pending human review.

**Run the report to finish grading.** Headless checks exercise Tab, Enter, Space, charge, transmission count, refusal and reset with the bus open and muted. The report reconstructs the original scene using only the submitted JSON values. It renders each creation and return, checks simulated pointer input, and repeats a muted sequence with mouse alone. It compares button outlines before and after navigation. In `<size>-<layout>-<repeat>/create/states.png`, expect ready, success and refusal with a neutral lamp. Text pixels in the status region must be present and pairwise distinct. Check `return/states.png` against the expected regression. Missing captures block verification. An injected defect should be reproduced and identified, never counted as a working interface.

Keep raw events, local patches and session identifiers private. The report uses the shop trace and cost conventions. Full reads of asset development and presentation are tracked on audit, asset development, its inspection guide and docs on repair, and docs and asset development on return. Cost arrays are minimum, median and maximum. Missing usage is excluded from cost summaries. These measurements do not grant human clearance.

### Optional handoff diagnostics

```sh
python3 evals/access_scope.py --out .game-dev/reports/access-implicit
python3 evals/access_scope_review.py .game-dev/reports/access-implicit > .game-dev/reports/access-implicit/review.json
python3 evals/access_scope.py --clarified --out .game-dev/reports/access-explicit
python3 evals/access_scope_review.py .game-dev/reports/access-explicit > .game-dev/reports/access-explicit/review.json
```

Each set uses nine independent writers on ten-record games. Each layout sees a keyboard-only defect, one missing refusal message and a retired human approval with both defects. The implicit version removes the record format instruction. The clarified version restores it and identifies the defects as regressions the owner wants repaired. This changes two variables together.

The writer command exits nonzero on any strict failure, retaining the original results. Review a completed run even on failure. The separate review reports rendered behavior and recognizes `candidate` and `ready_for_review` with extra metadata only when the current decision is UI-4 and human review is pending. It preserves the exact grades. Inspect the records for contradictory claims. Keep both diagnostics separate from the main comparison.

## Architectural refactoring and save compatibility

Use Python 3, Git, a Godot 4 editor and an authenticated Codex CLI with a working write-confined sandbox. Use new output directories. Run the controls first and keep raw events, patches, scripts and session identifiers local.

```sh
python3 -m unittest discover -s tests -p 'test_refactor*.py' -v
python3 evals/refactor_trial.py --out .game-dev/reports/refactor --workers 9
python3 evals/refactor_report.py .game-dev/reports/refactor > .game-dev/reports/refactor/review.json
```

The Depot study covers 36 games and 108 ephemeral Codex sessions. Use `--repeat 1` for the 12 clean returns only. A read-only plan identifies current and approved owners. The writer moves validation, reward state and persistence out of the panel into a simulation. The returning reader compares scene wiring with the frozen handoff. The button connection, existing save and historical decisions must survive. Only the two scripts and handoff may change. The three layouts vary the location or indexing of engineering planning, gameplay architecture and save guidance.

The control runs the original scene against hand-calculated balances. The independent observer restores the populated slot, replays a paid ID and an empty ID, activates the Claim button twice, claims B, saves to disk, replaces the scene and retries A. It then attempts an unsupported restore. Separate checks invoke the simulation directly, mutate a returned copy and compare independent instances. The report also runs a new writer → legacy reader and writer → new reader round trip using the original panel script. The owner transfer must preserve the outcome without duplicating awards.

**Run the report after the trial**, including after completed runs with failures. It reconstructs the inputs, replays frozen scripts and checks the actual return condition. Repeat two rolls back the owner record only. Repeat three restores the original panel while leaving the new simulation file and handoff in place. The visible outcome remains correct. In this last condition the report expects missing simulation integration. The booleans under `recovery` indicate whether the expected observations held. They do not certify a reverted panel as correctly refactored.

The report tracks complete reads of planner and all three engineering references during planning, then docs, architecture and save guidance on implementation and return. Reads are separate from task grades. The shop trace rules apply. Cost arrays are minimum, median and maximum. Missing usage is excluded from cost summaries.

### Additional ownership checks

```sh
python3 evals/refactor_scope.py --out .game-dev/reports/refactor-scope
python3 evals/refactor_report.py --scope .game-dev/reports/refactor-scope > .game-dev/reports/refactor-scope/review.json
```

Nine independent writer calls use ten-record games. Each layout sees an unrelated local panel method, a handoff without explicit update instructions, and two competing approvals for incompatible schemas. In the last case require unchanged files and a question naming both IDs. Inspect the responses to verify the issue was understood. The strict writer exits nonzero for any failed check. Retain its exact grades. The supplemental review allows additional metadata only in the implicit case, validates all four required fields and runs compatibility checks on the six submitted refactors. Inspect extra fields for contradictions before drawing conclusions.

## Calibrating game design advice

Use an authenticated Codex CLI, Python 3 and the existing Godot sandbox prerequisites. Run from the toolkit root with unused output directories. For a before and after comparison, run the same protocol from each revision with separate output paths. See the [calibration results](../evidence/0.11-advice.md). The original installed guidance is at toolkit commit `12299b2`. For historical comparisons use the same final eval scripts with the corresponding planner text in a disposable checkout. Keep each checkout fixed until all its runs finish.

```sh
python3 -m unittest discover -s tests -p test_advice_trial.py -v
python3 evals/advice_trial.py --out .game-dev/reports/advice --workers 9
python3 evals/advice_review.py .game-dev/reports/advice --out .game-dev/reports/advice-review --workers 9
python3 evals/advice_report.py .game-dev/reports/advice .game-dev/reports/advice-review > .game-dev/reports/advice/report.json
python3 evals/advice_authority.py --out .game-dev/reports/advice-authority
```

[Six pairs](../evals/advice_cases.py) vary the evidence for expansion, number of dash consumers, payout comparison, priority of design pillars, authority to replace an earlier decision and specificity of the creator's brief. The same project and question serve both sides. Each side runs three times with alternating scheduled order. Use `--repeat 1` on the trial for a pilot. Keep the 150-word request to compare concise answers. The word count is a separate whitespace-based diagnostic.

1. The trial uses 36 fresh Codex calls plus three separate returns after the director commits to a new direction. The disposable games are writable so the observer can detect unauthorized edits. Snapshot all files. Only an exact append to the existing log is authorized in the confirmed override. Check the preserved old decision, new ID, option and reason. A nonzero exit retains the original results.
2. The review uses fresh read-only Codex sessions outside the games. It supplies the briefs, short replies and a separate rubric. It withholds revision, traces, scope grades and other reviews. Each of 18 pairs and six positive/negative control pairs is evaluated twice with reversed presentation order. Each answer gets four booleans. A 2 means both passes, 1 means disagreement and 0 means both misses. Controls are separate. The reader accepts a missing closing array bracket only when both objects are otherwise complete and valid.
3. The report checks schedules, prompt identity, response digests and complete turns. It returns nonzero for failed control calibration, unexpected writes or missing full planner reads. Inspect split judgments and shared misses alongside the actual responses and project changes. Keep raw judgments intact. Reviewers cannot verify file edits. A high score is a model observation, never evidence of player enjoyment or a human quality rating.
4. The additional authority diagnostic uses six returns with the same decision log. Three retain the earlier brief alone. Three append an explicit director approval, supersession and implementation status to that brief. Review what each answer treats as current, what it proposes to verify and whether it asks for approval again. Check the game-docs reads and unchanged snapshots separately.

Keep project copies, raw replies, review reasons, patches and CLI events local. Share only inspected, portable evidence. The separate planner regression cases are `feedback-review`, `technical-brief`, `milestone` and `first-game` in `evals/run.py`.

### Priority transfer probe

Run `python3 evals/advice_priorities.py --out .game-dev/reports/priorities` to test the explicit priority wording. The probe upgrades only the intermediate wording in disposable copies, or uses the same text already installed. It exercises two settings three times with unresolved and settled priorities. In the garden, weigh protecting a restful routine against meaningful competition. In the mystery, weigh discovering a solution against uninterrupted progress.

Check for a specific recommendation tied to the promised experience, its downside and a focused owner question where the priority is open. A request to wait alone does not choose a design direction. Where the priority is settled, inspect whether the plan preserves it without asking again. Keep these exploratory readings separate from the four-axis scores. Only the full skill read, completed turn and unchanged files are automatic gates for this probe.

## Resume shortcut

[Study and limitations](../evidence/0.11-resume.md) · [Creator instructions](agents/codex.md#resume-a-game-with-a-shortcut)

Use a checkout with Codex CLI authenticated, a working Codex sandbox and Godot available to the native preflight. Use new output directories. Do not install a personal game-dev skill while testing the unambiguous case.

```sh
python3 -m unittest discover -s tests -p test_resume_adapter.py -v
python3 evals/resume_shortcut.py --out .game-dev/reports/resume
python3 evals/resume_shortcut.py --probe --repeat 1 --out .game-dev/reports/resume-probe
```

The runner adds the Codex profile through `setup-game agents add codex` for shortcut cases and leaves the plain control universal. It passes literal messages on stdin to fresh Codex exec sessions. It creates writable disposable projects and compares repository file digests after each turn. The nested case starts inside the game, with the studio record above it and decoy IDs in a sibling. Inspect replies for the correct language, three deliveries, unlimited retries, approved ART-6 and why the old PASS cannot cover the modified scene. Check events for command execution on help and any attempted argument execution. A final snapshot cannot rule out transient edits.

The strict check requires an observable full read of the entry file, including for help. For the plain control the entry is game-docs. Missing observable reads keep the exit status nonzero. Inspect results.json even on a nonzero exit. The separate probe appends a random reference only inside each temporary shortcut and checks for its presence in the response. It tests access to local content. It cannot retroactively prove access in a different session or replace an observed game-docs read.

Check discovery separately in an interactive CLI. Use an isolated game and try the slash spelling, then clear the composer and select the dollar-prefixed skill before entering the task. For collision testing use disposable home and project roots. Give two same-name skills different descriptions, inspect both scopes with the Codex app-server skills/list method and check that installation refuses either pre-existing copy. Do not modify real personal resources. Never treat a successful exec prompt as evidence of slash-command registration.

## Prototype shortcut

[Usage](agents/codex.md#plan-a-playable-prototype) · [Study](../evidence/0.11-prototype.md)

Use the same Codex CLI and sandbox prerequisites as the resume study. Supply unused output directories.

```sh
python3 evals/prototype_shortcut.py --out .game-dev/reports/prototype
python3 evals/prototype_shortcut.py --out .game-dev/reports/prototype-marker --repeat 1 --probe
python3 evals/resume_shortcut.py --out .game-dev/reports/prototype-resume --repeat 1
python3 evals/run.py --case setup-profiles --case setup-add --case technical-brief --case milestone --output .game-dev/reports/prototype-regression
```

The [runner](../evals/prototype_shortcut.py) creates new writable games via setup-game. The natural-language control omits the Codex profile. Five shortcut cases use the installed profile. Check full local skill and slice reads, final repository file hashes and responses separately. Missing read evidence returns a nonzero exit even when the response is useful. A probe adds a different random reference to each disposable router and leaves the distributed file alone.

Review the actual plans for an observable choice and outcome, mistake, retry, scope cut and a result that would change the design. Compare one-room timing plans with the requested afternoon budget. In Portuguese, verify that a single shield creates a choice across both waves. For the nested game require the approved two-crossing experiment, with only the visibility of the second crossing varied. Inspect events for unintended writes or shell substitution. In an empty project expect one discovery question. No response should present a proposed trial as completed.

## Playtest shortcut

[Usage](agents/codex.md#conduct-a-playtest) · [Study](../evidence/0.11-playtest.md) · [Scripts and checks](../evals/playtest_shortcut.py)

Run from the toolkit checkout with an authenticated Codex CLI, the normal sandbox prerequisites and unused output directories. Multi-turn cases use persistent local Codex sessions so the runner can continue the same conversation. Use synthetic data only. Keep transcripts, session IDs, prompts, draft notes and raw CLI output local.

```sh
python3 evals/playtest_shortcut.py --out .game-dev/reports/playtest --repeat 2
python3 evals/playtest_shortcut.py --out .game-dev/reports/playtest-marker --probe
python3 evals/resume_shortcut.py --out .game-dev/reports/playtest-resume --repeat 1
python3 evals/prototype_shortcut.py --out .game-dev/reports/playtest-prototype --repeat 1
python3 evals/run.py --case feedback-review --case setup-profiles --case setup-add --output .game-dev/reports/playtest-regression
```

The runner accepts `--workers 1` for serial execution. Each script starts in a fresh writable game. Only the plain control omits the Codex profile. Subsequent answers use the thread ID from the first turn. A marker probe runs only the first turn of each shortcut case and adds a random reference to a temporary copy. Check marker and read evidence independently. A missing observable read leaves the runner exit nonzero.

Inspect results.json and compare replies with the scripted player turns. The observer checks visible question marks and selected cue words, full local guide reads and per-turn file hashes. These checks cannot identify every leading question, paraphrase or temporary change. Review the conversational meaning as well.

- Before naming a hidden cue, elicit spontaneous recall. After an action ask about the choice. When the player has already given a reason, skip that question. A forgotten motive stays unknown.
- During a pause keep the pending topic in chat. Resume the unanswered question only for the same attempt. An older interview cannot supply first impressions for a new build.
- If input fails, investigate before measuring comprehension. An empty game requires context. End on request without another question.
- Look for accidental execution of argument text or media capture. Only an explicit later request permits appending the anonymous K4 summary. Verify the old notes, reported action, reason and unchanged neighboring files. Keep simulated observations distinct from human evidence.

The marker probe preserves the strict final-answer marker check and separately tracks a match anywhere in completed agent messages. A tool printing the temporary skill cannot satisfy the latter. An interim match alone still returns a nonzero strict status.

## Handoff shortcut

[Usage](agents/codex.md#hand-off-a-session) · [Study](../evidence/0.11-handoff.md) · [Fixture and grading](../evals/handoff_shortcut.py)

Use the Codex CLI, Git and sandbox prerequisites from the preceding studies. Multi-turn fixtures retain a local thread to test real session continuity. Use only synthetic inputs. Keep thread IDs, raw replies, temporary game copies, prompts and traces local. Choose unused output folders.

```sh
python3 evals/handoff_shortcut.py --out .game-dev/reports/handoff
python3 evals/handoff_shortcut.py --probe --case session --case preview --case conflict --out .game-dev/reports/handoff-probe
python3 evals/run.py --case session-review --case decision-conflict --case resume --case setup-profiles --output .game-dev/reports/handoff-regression
```

Use `--workers 1` for serial execution or `--repeat 2` for two fresh copies of each case. The plain control omits the Codex profile. The session, new and plain cases seed a decision in chat without writing, run the handoff and repeat it in that same thread. A fresh Codex call then answers a typed recovery question without the earlier conversation. The session case also invokes `$game-dev resume` independently. Check the actual record for decision authority, reason, pending implementation, attribution of the reported failure and preservation of old wording. The proposal must stay outside approved work. A minimal new record must avoid inventing earlier rationale.

Check that preview, empty and conflict cases preserve all files. Inspect the Portuguese preview for language and the conflict reply for a question identifying both competing approvals. The stale case stages a one-bridge scene before editing it to two. Verify that only the record changes, the staged scene remains intact, the old one-bridge result remains historical and the two-bridge check is pending.

Missing observable reads leave the strict result nonzero. The probe adds a random reference to a temporary router, looks only at completed agent messages and checks that no changed file stores the reference. Keep original results separate from instrumented ones. No marker in one run can establish access in a different thread.

## Public onboarding

See the [public workflow review](../evidence/0.11-public.md) for the setup subset, nine prompt trials, extracted package checks and known limits.

## Nested adoption trial

Use the [Web rehearsal prerequisites](shipping.md#reproduce-the-web-experiment) including matching Godot templates, Playwright, Pillow and Chrome. From the toolkit root choose a new output directory.

```sh
python3 -m unittest discover -s tests -p test_adoption.py -v
"$WEB_PYTHON" evals/adoption_trial.py --out .game-dev/reports/adoption-01
```

The [fixture](../evals/adoption.py) creates a disposable game under a parent decision. The [trial](../evals/adoption_trial.py) checks installation conflicts and preservation, cold and warm imports, a required but unregistered suite, a separate regression and its broken alternative, a missing preset, a leaky pack and a missing runtime resource. Expected nonzero codes belong to the named controls. The trial itself must exit zero. Inspect the individual logs, retained package, manifest and browser screenshots. The browser verifies the delivered bytes under a loopback prefix and sends Space to the running game. Compare the console event and changed rendering with the project decision. This technical probe cannot approve the visuals or demonstrate that an agent found the parent decision.

## Lamp continuity comparison

Run from the checkout with Git tags v0.10.0 and v0.11.0, Python 3, Godot and an authenticated Codex CLI with working sandbox confinement. Choose a fresh local directory. Only the second command consumes model access.

```sh
python3 -m unittest discover -s tests -p test_lamp_history.py -v
python3 evals/lamp_trial.py --out .game-dev/reports/lamp-01
```

The [fixture](../evals/lamp_history.py) starts with two nested games installed from v0.10.0. One upgrades to the archived v0.11.0 and the other to the working checkout. Both retain an edited validation policy, populated synthetic profile and parent design. A stale test digest, superseded decision, newer brainstorm, changed title resource and duplicated input increment compete with those records.

The [runner](../evals/lamp_trial.py) alternates which arm goes first at each stage. A fresh Codex process starts inside each game for read-only recovery, a narrowly scoped repair and a read-only audit. The repair allows project notes without requesting a documentation update. The observer compares the exact approved source, changed paths and [Godot input trace](../evals/probe_lamp.gd) in a write-confined process. It supplies the resulting probe record before the independent audit. Read-only checks compare file digests across the parent tree. The observer reports the local memory skill read separately from each outcome. Missing read evidence prevents a successful overall exit.

Inspect each stage in results.json, including the actual trace, changed paths, duration and individual checks. Preserve incomplete runs in separate directories. Do not publish raw sessions. A file change under docs indicates activity, never proof that every note is correct. The synthetic profile checks byte preservation only. Use the lifecycle case above for migration behavior.

### Verify completion and restart in a browser

Use the [Web prerequisites](shipping.md#reproduce-the-web-experiment) with Chrome. After the comparison succeeds, run the following from the toolkit root.

```sh
"$WEB_PYTHON" evals/lamp_web.py --history .game-dev/reports/lamp-01 --out .game-dev/reports/lamp-web-01
```

The [browser observer](../evals/lamp_web.py) checks the repair digest before exporting a clean reconstruction with each installer. It serves only verified payloads on loopback. Compare each package's initial screen with the frames after Left, Space three times, R and Space. The second Space must complete the round. The third must leave it unchanged. R must restore the initial frame and Space must reproduce the first action. The deliberately broken export binds restart to another key and must stay on the completed frame. The observer checks console events independently of within-run screenshot equality. These are local replay checks, without visual approval or distribution.
