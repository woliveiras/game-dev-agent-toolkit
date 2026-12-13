# Agent profile verification for 0.4.0

Observed on December 13, 2026 on macOS with Python 3.15.0, Godot 4.7.2 stable, matching Web export templates, FFmpeg 4.4, FFprobe n4.4.1 and Codex CLI 0.171.0. Media tools were supplied on a temporary PATH.

## Installer and game

`GAME_DEV_TEST_GRAPHICS=1 GAME_DEV_TEST_EXPORT=1 python3 -m unittest discover -s tests -v` passed all 58 tests with no skips. Installer cases covered paths containing spaces, combined profiles, unchanged retries, dry runs, existing instructions, ambiguous blocks, missing files, legacy manifests and invalid requests.

A separate demo created with 0.3.0 (13cc4df) was upgraded with the 0.4.0 CLI. From the game root, after previewing and applying the upgrade, the following commands exercised all six profiles together.

```sh
setup-game agents add codex cursor opencode claude copilot gemini
setup-game agents doctor
setup-game update
./game-dev quality-gate
```

All six selections survived. The second update reported no changes. All eight demo gates passed using the existing demo review records. The inspected Web PCK contained 39 files and no Markdown instruction files. These checks cover installation, rendering and export. They confer no new human approval.

## Codex behavior

Across the [standard evaluations](../docs/evals.md), video-reference, setup-preview, setup-existing, asset-review and ui-story passed with project-local shell reads. The first video attempt lacked media tools. The first preview incorrectly failed because the grader counted `init --help` as a write. After supplying the tools and correcting the grader, both cases passed. A regression test requires a real dry run even when the agent also reads help. Both setup cases passed again after the profile CLI changes.

The other five clients were not launched. Their [integration status](../docs/compatibility.md) describes the project files. Automatic discovery, model behavior and permissions in those clients remain unverified.
