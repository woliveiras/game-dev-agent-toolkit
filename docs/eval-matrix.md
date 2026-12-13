# Behavioral coverage

Run `python3 evals/matrix.py` from the checkout. The JSON maps case IDs and selected substeps to four independent axes and lists uncovered value pairs for each pair of axes. A case describes its principal task. A separate row names a step when its context changes. Pilot arms share a scenario. Counts describe the design of the suite, independent of whether the tasks ran or passed.

| Axis | Interpretation |
| --- | --- |
| Experience | Requested depth in this discipline. Use guided for explicit teaching, specialist for a technical contract, intermediate for a bounded explanation building on stated knowledge and unknown when unspecified. |
| Stage | The situation being simulated, from an idea through a maintained release. A small fixture can represent a maintenance problem. |
| Discipline | The primary responsibility under evaluation. Other disciplines may contribute. |
| Intent | The action authorized by the prompt. An unresolved choice can require a question even when implementation was requested. |

Select a missing pair with high consequences, then hold the other dimensions constant where practical. For example, compare planning and implementation with the same game and goal. Check file preservation in the planning arm and behavior in the implementation arm. Include counterexamples such as technical work on a blank project and guided help in production. Add the executable case and its row together. Run the matrix inventory test and the live case. Keep unsupported combinations visible. An empty gap list would still leave higher-order interactions and real user experience unproven.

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

## Controlled local guidance pilot

Run `python3 evals/run.py --pilot guidance --timeout 1000`. Use a fixed `--model` available to your Codex CLI for repeated trials. Each pair uses the same planning packet, team pointer, prompt, grading function, CLI settings and time limit. Resume runs control first. Milestone runs candidate first. Compare the two common SHA-256 fingerprints before interpreting results.

- The control receives only the team's brief and relevant game evidence. A traced skill request blocks attribution.
- The candidate additionally receives the toolkit AGENTS.md guidance and the five project skills. An observed complete local read of the target skill is required.
- These are planning excerpts, without the executable harness. The contrast measures local guidance. The CLI may still expose user-level metadata. Run on a clean test account to reduce that risk. Ephemeral execution and ignored user configuration do not prove global isolation.
- Compare incorrect decisions and unauthorized edits first. Inspect duration and reported usage separately. Cached input is a subset of input. Missing usage is unknown. A time limit is not a token budget. One pair does not establish a causal or statistically reliable advantage. Repeat against the same model with comparable machine load, retain failed attempts and review mismatched results before claiming improvement.
