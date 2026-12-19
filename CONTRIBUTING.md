# Contributing to the Game Development Agent Toolkit

A contribution can be a reproducible bug, a clearer instruction, or a change to the tools. For community interactions and private conduct reports, see the [Code of Conduct](CODE_OF_CONDUCT.md).

## Start with the problem

For a bug, include the command or game action, the smallest example that reproduces it, what you expected and what happened. For setup issues, say whether the game was new, existing or being upgraded, and whether you selected the demo. When a check produced a report, include the relevant gate and status. Remove credentials, private source material and personal paths before sharing logs or model transcripts.

## Work in a disposable game

From the checkout, inspect the available tools and create a game under a temporary directory. The CLI works directly from the checkout.

```sh
bin/setup-game doctor
work_dir="$(mktemp -d)"
bin/setup-game init --path "$work_dir/minimal"
bin/setup-game init --demo --path "$work_dir/demo"
```

Use the minimal game to check the default experience. The demo supplies populated galleries, animation fixtures and a playable scene. To reproduce an adoption or upgrade issue, use a disposable copy of a representative existing project and inspect the dry run first.

| If you are changing… | Start here |
| --- | --- |
| The setup command, file ownership or upgrades | `bin/setup-game`, `toolkit/` and `tests/` |
| The minimal game, demo or shared playgrounds | `starter/`, `template/` and the [architecture decisions](docs/architecture.md) |
| Agent behavior or how it is evaluated | `skills/`, `evals/` and the [eval protocol](docs/evals.md) |

## Verify the change

- **Code and installer behavior.** Run the relevant tests during development. Run the full toolkit suite from the checkout with `python3 -m unittest discover -s tests -v`. When changing how setup writes or updates files, test a retry and an existing project with local edits.
- **Rendering or export.** On a machine with a graphical session and matching export templates, run `GAME_DEV_TEST_GRAPHICS=1 GAME_DEV_TEST_EXPORT=1 python3 -m unittest discover -s tests -v`. To inspect the eight gates together, run `./game-dev quality-gate` inside the generated game and read `.game-dev/reports/latest.json`. [Validation and baseline review](docs/validation.md)
- **Skill behavior.** Use `python3 evals/run.py --list` to find the affected cases, then run one with `python3 evals/run.py --case CASE_NAME`. Run the full set when a change affects all skills. Live evals use the local Codex CLI and its configured model access.
- **Documentation.** Read the result from the intended reader's starting directory. Check links and any commands you changed.

## Submit for review

Write the contribution in English. Keep each commit focused on one meaningful change, with its regression test or documentation alongside it. In the pull request, describe the user-visible effect, how a reviewer can reproduce it, and which checks you ran. Call out any blocked checks or pending human approvals. For a visual change, include the candidate or diff so the reviewer can inspect the affected state.

Routine contributions keep `VERSION` unchanged. The [repository instructions](AGENTS.md) define when to change it for a release.

## Examples from private games

Use a game name only with the owner's permission. Publish the transferable lesson, test outcome and limitations. Keep private repository URLs, commit IDs, CI run links, unreleased content, solutions, seeds and tuning tables in owner-controlled records. Use synthetic examples in public tests. Review tracked files and the history being published before pushing. Deleting a reference in a later commit leaves earlier commits intact. Retain revision links for this toolkit so its own evaluations remain reproducible.

## Rehearse distribution

Follow the [local distribution guide](docs/distribution.md) to check an annotated tag, package the exact source, exercise the extracted installers and restore a disposable game. The rehearsal keeps publication separate.
