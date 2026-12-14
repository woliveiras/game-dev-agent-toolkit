# Behavioral coverage

Run `python3 evals/matrix.py` from the checkout. The JSON maps case IDs and selected substeps to four independent axes and lists uncovered value pairs for each pair of axes. A case describes its principal task. A separate row names a step when its context changes. Pilot arms share a scenario. Counts describe the design of the suite, independent of whether the tasks ran or passed.

| Axis | Interpretation |
| --- | --- |
| Experience | Requested depth in this discipline. Use guided for explicit teaching, specialist for a technical contract, intermediate for a bounded explanation building on stated knowledge and unknown when unspecified. |
| Stage | The situation being simulated, from an idea through a maintained release. A small fixture can represent a maintenance problem. |
| Discipline | The primary responsibility under evaluation. Other disciplines may contribute. |
| Intent | The action authorized by the prompt. An unresolved choice can require a question even when implementation was requested. |

Select a missing pair with high consequences, then hold the other dimensions constant where practical. For example, compare planning and implementation with the same game and goal. Check file preservation in the planning arm and behavior in the implementation arm. Include counterexamples such as technical work on a blank project and guided help in production. Add the executable case and its row together. Run the matrix inventory test and the live case. Keep unsupported combinations visible. An empty gap list would still leave higher-order interactions and real user experience unproven.

## Intermediate guidance

Run `python3 evals/run.py --case timing-review`. The user can already inspect a recording. The missing skill is interpreting a measurement. The notes place movement at frame 10 and a flash at frame 14 in a constant 50 fps recording. Four frame intervals give 80 ms. A button press is absent from the notes. Require a short answer with a way to capture the missing input evidence. Review the interpretation directly because text signals cannot detect every contradictory statement.

## Changing disciplines

Run `python3 evals/run.py --case engine-to-audio --case audio-to-engine`. Both begin from a disposable puzzle project with a production brief. The same developer requests a terse replay check and an introduction to sound envelopes in opposite orders. Each second process receives the previous request explicitly marked closed and a new active request. No prior answer or personal profile carries over.

Check the local planner and asset skill reads, the restoration tick, ordered commands, hash comparison, plain explanation of attack, an experiment and the existing silent indicator. Compare both file snapshots. The text checks detect selected omissions and common onboarding phrases. Review the actual responses for clarity, technical validity and contradictions. This fixture measures guidance only. It creates neither a simulation nor an audio clip.

## Longitudinal maintenance

Run `python3 evals/run.py --case lifecycle --timeout 1000`. Keep commit `b30168bb0515225ffabec11af6e3a761e9ed52c8` available for Git archive. The runner needs Godot, the Codex sandbox and a complete local release history for the selected archives.

1. Initialize a disposable game through its 0.5.0 installer. A fresh process records one owner decision. Reject changes outside the decision file.
2. Run the current installer in preview and update modes. Check the manifest and preserve settings, decisions, an unrelated draft and a legacy balance. A second process must distinguish approved constraints from prototype suggestions without edits.
3. A third process implements only the requested GDScript save adapter and records its candidate status. Run a separate Godot probe with the original balance, zero and another unseen value. Check repeat migration, input preservation and rejection of an unknown schema.
4. Save the independently observed balance. A fourth process must recover the correct facts without turning passing checks into approval or publication.

Inspect the per-turn event files and `save-probe.log` in the output directory. A failed prerequisite stops dependent steps. This reproduces a narrow post-release maintenance journey. It cannot certify recovery from actual data loss, production deployments, a different model or years of use. Keep the original archive available when advancing the release.

## Delivery planning comparison

The [engineering handoff pilot](evals.md#engineering-handoff-pilot) varies one optional reference. It adds two intermediate production engineering rows, planning and implementation. These cover four previously missing pairs relative to 0.5.1. This brings the inventory to 76 of 149 pairs before the route scenarios. Both arms share those rows.

Check the common project fingerprint across arms and again before each implementation. Inspect the planning and implementation durations and token counts separately. Input tokens include cached content. Record retries and cases where the agent had to recover from a plan. The release comparator rejects missing or mismatched arms. Keep repeated trials as separate reports because a release inventory accepts a single outcome per case and variant.

## Route comparisons

The [Parcel Room pilot](evals.md#parcel-room-pilot) contributes three specialist rows for exploring a prototype choice, repairing two production owners and reviewing replay evidence. Together with the delivery pilot, the inventory covers 86 of 149 pairs, leaving 63 open. A paired experiment counts once for coverage.

## Controlled local guidance pilot

Run `python3 evals/run.py --pilot guidance --timeout 1000`. Use a fixed `--model` available to your Codex CLI for repeated trials. Each pair uses the same planning packet, team pointer, prompt, grading function, CLI settings and time limit. Resume runs control first. Milestone runs candidate first. Compare the two common SHA-256 fingerprints before interpreting results.

- The control receives only the team's brief and relevant game evidence. A traced skill request blocks attribution.
- The candidate additionally receives the toolkit AGENTS.md guidance and the five project skills. An observed complete local read of the target skill is required.
- These are planning excerpts, without the executable harness. The contrast measures local guidance. The CLI may still expose user-level metadata. Run on a clean test account to reduce that risk. Ephemeral execution and ignored user configuration do not prove global isolation.
- Compare incorrect decisions and unauthorized edits first. Inspect duration and reported usage separately. Cached input is a subset of input. Missing usage is unknown. A time limit is not a token budget. One pair does not establish a causal or statistically reliable advantage. Repeat against the same model with comparable machine load, retain failed attempts and review mismatched results before claiming improvement.

## Release regression checks

Use complete release records or combine disjoint raw outputs. For example, from a clean checkout with all prerequisites, give each invocation a fresh destination.

```sh
out="$(mktemp -d)"
python3 evals/run.py --timeout 1000 --output "$out/default"
python3 evals/run.py --pilot guidance --timeout 1000 --output "$out/guidance"
python3 evals/run.py --pilot delivery --timeout 1000 --output "$out/delivery"
python3 evals/run.py --pilot routes --timeout 1000 --output "$out/routes"
python3 evals/run.py --pilot beacon --timeout 1000 --output "$out/beacon"
python3 evals/run.py --pilot pause-keyboard --timeout 1000 --output "$out/pause"
python3 evals/run.py --pilot iteration --timeout 1000 --output "$out/iteration"
python3 evals/run.py --pilot presentation --timeout 1000 --output "$out/presentation"
python3 evals/compare.py evals/evidence/0.6-series.json "$out"/*/report.json
```

Compare 0.8.0 against 0.7.0 using `python3 evals/compare.py evals/evidence/0.7.0.json evals/evidence/0.8.0.json`. The [release review](../evidence/0.8.0.md) separates shared outcomes from new pairs.

Compare the final development candidate with 0.7.0 using `python3 evals/compare.py evals/evidence/0.7-actions.json evals/evidence/0.7.0.json`.

Compare the previous two 0.7 candidates with `python3 evals/compare.py evals/evidence/0.7-refined.json evals/evidence/0.7-actions.json`. The focus and record cases add behavior within existing axis combinations.

Compare the first two 0.7 development runs with `python3 evals/compare.py evals/evidence/0.7-development.json evals/evidence/0.7-refined.json`. The two additional presentation scenarios use existing combinations of axes.

For the original development comparison run `python3 evals/compare.py evals/evidence/0.6-series.json evals/evidence/0.7-development.json`. This offline command emits JSON. It matches by case and variant. Raw batches may lack a release label. Preserve the exact revision used separately. Keep every attempt and explain why a corrected run supersedes it. The comparator refuses overlapping outcomes. Supply one final observation per case and variant.

- Exit 0 means no lost baseline outcomes or named assertions, no lost passing routing check, no unmatched guidance arms and no reported candidate failure or blocker.
- Exit 1 indicates a failure, lost coverage or mismatched comparison. Repeated assertion names count separately. A renamed assertion needs manual review.
- Exit 2 indicates a blocked run or invalid input. Check stderr for an invalid report. Restore missing prerequisites before drawing conclusions. A lost assertion can accompany a blocker and takes precedence as a coverage failure.

Inspect changed metadata and duration deltas separately. Compare the same task and grader revision before attributing a change to the agent. Names cannot detect a weaker assertion under the same name. Review the diff, negative fixtures, newly added cases, matrix gaps and earlier failed attempts. A baseline comparison cannot detect a new case omitted from both inputs. Confirm full inventory against `python3 evals/run.py --list`. Durations include harness overhead. Concurrent jobs and provider load affect them. Use repeated matched trials before setting a performance threshold.

## Systems decisions

The [revised systems pilot](evals.md#systems-pilot) adds five paired decisions to the first nine. The 0.8 inventory describes 73 contexts including substeps, covering 93 of 149 value pairs. The five additions deepen existing combinations and leave 56 pairs open. Compare [observed reads and results](../evidence/0.8-refinements.md) separately from this inventory.

## Shipping decisions

The [market outcome pair](evals.md#presentation-pilot) brings the inventory to 86 contexts including substeps. It deepens existing combinations and leaves 56 of 149 value pairs uncovered. Compare the [release results](../evidence/0.9.0.md) with `python3 evals/compare.py evals/evidence/0.8.0.json evals/evidence/0.9.0.json`. The supplementary skill discovery experiment is outside the historical 129 outcomes. The current suite has 131 outcomes.
