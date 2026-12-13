# Changelog

## 0.4.0

- Start in [universal mode](docs/agents/generic.md) or combine project instruction profiles with repeated `--agent` flags. All profiles share the same three project skills.
- Use `setup-game agents list`, `agents add` and `agents doctor` to manage an installed game. The [upgrade guide](docs/getting-started.md#adopt-or-upgrade-a-game) covers 0.3.0 projects and existing team instructions.
- Keep instruction files out of the starter export and detect them in inspected packs. Existing games retain their own export presets.
- Codex remains the behavioral evaluation client. Preview grading now recognizes help requests separately from installation attempts. See [compatibility](docs/compatibility.md) and [verification results](evidence/agent-profiles.md).

## 0.3.0

- Use the new [video reference skill](skills/game-video-reference/references/video.md) for recording advice, analysis, original gameplay implementation and comparison.
- Sample footage with FFmpeg, measure visible changes and relative movement in a region, and estimate audio onset. Capture a running Godot scenario for comparison.
- Upgrade an installed game with `setup-game update --dry-run` followed by `setup-game update`. The new skill ships alongside setup and asset development. Video tools are optional for ordinary game checks.

See [measurements and limitations](evidence/video-reference.md).
