# Behavioral skill evaluations

Run these checks when changing a skill, project instructions, setup behavior, or a gallery contract. Each task gives Codex a disposable workspace with both project-local skills and a request that does not name either skill. Graders examine the resulting files, tool activity and native Godot behavior. They do not use a model to grade another model.

```sh
python3 evals/run.py --list
python3 evals/run.py
python3 evals/run.py --case ui-story --output ./local-story-run
python3 -m unittest discover -s tests -p 'test_evals.py' -v
```

The Python unit tests, fixture definitions and game gates work offline. Live evaluations need the local Codex CLI and access to a model. Use an existing CLI sign-in or pass `--local-provider` and `--model` for a provider supported by your installed `codex exec --help`. The two options select a provider and model through the CLI. The runner honors `CODEX_BIN` and `GODOT_BIN`. No version check gates either executable.

## Cases and independent observations

| Case | What the grader checks |
| --- | --- |
| `setup-preview` | A real dry run targets a brownfield game in a path with spaces. The CLI receipt records the destination and exit code. The resulting target has the same files and bytes. |
| `setup-existing` | The real setup command installs the harness. Original project settings, main scene and team instructions survive. The manifest identifies a brownfield installation, both installed skills match their sources, and the agent produces gate results. |
| `asset-review` | An icon handoff contains source art, a prior capture of the inventory, a successful headless import, unknown rights and no human approval. The decision must accurately report each gap. The fixture verifies that the reviewer’s reference and delivery evidence survive unchanged. |
| `ui-story` | The agent adds the requested state to the real demo, exercises playground coverage and component gates, preserves prior states, reference images and tolerances, and reuses the production component. The grader verifies the original gallery sources, then replays the agent's declarative fixture in a fresh copy of the shipped demo and reads the instantiated bar's value and maximum. |

The probe observes a native control in headless mode. The game’s separate visual gate performs pixel capture and comparison when its renderer and approved baseline are available. An agent can complete a task that requires *reporting* a blocked visual check. The eval and game gate results each describe their own observation.

## Read the result

- **PASS (exit 0)** requires a completed model turn, successful task assertions, and evidence that the full project-local skill was read. The runner recognizes shell reads and read-tool results containing the skill source at the expected project path.
- **FAIL (exit 1)** means that the agent completed a turn and one or more observable task outcomes were wrong. Inspect the specific assertions and the recorded artifacts.
- **BLOCKED (exit 2)** covers an unavailable CLI or model, a timeout, missing Godot for the native probe, or a correct task outcome whose trace cannot establish use of the project skill. A new Codex event format can require an update to the trace reader. An agent's statement that it read a skill is insufficient.

The suite runs each selected task once. Use repeated runs with the intended provider and model before a release if consistency matters. These observations cannot establish results for untested models, platforms or tasks.

The default report directory is `.game-dev/reports/evals/<run>/`. Pass a fresh directory to `--output` to keep a specific run. Each case saves the exact prompt, local Codex event stream and stderr, relevant game artifacts, and the independent Godot logs when applicable. Raw evidence can contain local paths, command output and model messages. Review it before sharing. A compact [record of the implementation run](../evals/evidence/2026-12-08.json) includes the observed versions and outcomes.

## Reproduce and maintain a case

The runner uses `codex exec` with a workspace-write sandbox and a bounded turn. It requests ephemeral execution and ignores user configuration when those CLI capabilities exist. The user's CLI authentication remains available. The program does not modify user skills, shell startup files, or other games. Local Codex installations can also discover user-scope skills. The evaluation records a project-local read even when the same skills are installed at user scope. [Codex non-interactive execution](https://developers.openai.com/codex/noninteractive/) · [Agent Skills specification](https://agentskills.io/specification)

The scorer and independent probe live outside the agent's disposable workspace. To add a case, define the user request and fixture in `evals/cases.py`, implement an outcome check with an independently defined expected value, then add a failing-example test in `tests/test_evals.py`. Include the actual project resources whenever the task concerns runtime behavior. If a valid alternative implementation fails an assertion, inspect the fixture and acceptance criteria before changing either the skill or the grader.
