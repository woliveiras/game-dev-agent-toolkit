# Codex

The [default game](../getting-started.md) already includes [AGENTS.md](https://developers.openai.com/codex/guides/agents-md/). To record Codex as a team choice and start the CLI, run these commands from the game root with both executables on PATH.

```sh
setup-game agents add codex
setup-game agents doctor
codex
```

Try a request without naming a skill first.

> Review the existing health bar's gallery states and identify a missing boundary case. Leave implementation and baselines unchanged.

Use the demo for this request. Inspect the trace for a read of the project-local asset skill. If a global copy was used, request the explicit [local workflow](generic.md). A game may pin a different revision from the global installation.

Maintainers run [behavioral evaluations](../evals.md) from the toolkit checkout in disposable games. Normal game development does not require the evaluation runner.
