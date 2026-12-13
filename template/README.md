# Godot game development harness

Open `project.godot` in the editor to work on the game. A new project starts with an empty 2D scene. The Developer Hub opens separately and discovers the resources you register. The optional `setup-game init --demo` profile includes a playable field survey and populated fixtures.

```sh
./game-dev playground hub
./game-dev playground assets
./game-dev playground animations
./game-dev playground ui
./game-dev playground screens
./game-dev playground gameplay
./game-dev playground audio
./game-dev playground performance
```

Use the agent skills in `.agents/skills/` and the workflow in `AGENTS.md`. A useful first change is to add a state to a reusable component, reproduce it in the gallery, exercise it in the running game and inspect the captured candidate.

## Register project resources

Start with [the playground guide](playgrounds/README.md) and `playgrounds/catalog.json`. Create reusable scenes under the relevant production directories. Labs load their production scene or resource directly. In an existing game, register the scenes that the game already uses.

## Run checks

```sh
./game-dev doctor
./game-dev validate-assets
./game-dev validate-ui
./game-dev test-unit
./game-dev test-integration
./game-dev screenshots
./game-dev test-visual
./game-dev quality-gate
```

The last command checks assets, playground coverage, isolated components, integration, rendered images, project health, export isolation and human review. See `.game-dev/reports/latest.json` for the latest run. Review each gate's status and evidence. A new baseline starts as a candidate. Capture, inspect and explicitly approve the exact image before promoting it. A graphical session and matching export templates enable the rendered and release checks. [Validation and review](docs/development/validation.md)

Use `tools/validation.json` to set the game's resource roots, coverage, license policy, capture cases and export target. When taking over an existing game, include its production roots and configure its own release preset. Run the game's existing test suite alongside these checks. Populate fixtures with representative values from the supported locales, screen sizes and input devices.

## Upgrade

Use `setup-game update --dry-run` to inspect the proposed changes, then `setup-game update` to apply them. Review conflicts against the toolkit source and retain your local edits. Commit the installation manifest and project changes so teammates can reproduce this snapshot.

## Toolkit license

The [MIT notice](licenses/game-dev-agent-toolkit.txt) covers the files supplied by the toolkit. Choose a license for your own game content. The supplied Web preset includes the notice in the export. If you distribute toolkit code or assets with a custom preset, include the notice in your release.

For gameplay footage, see [analyze, implement and compare video references](.agents/skills/game-video-reference/references/video.md).
