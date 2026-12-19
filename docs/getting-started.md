# Set up a Godot project with any coding agent

Use macOS or Linux, Git, Python 3 and a Godot 4 editor with GDScript. For another editor location, export `GODOT_BIN` with its executable path. Use matching Godot export templates for release checks. Rendering requires a graphics session. FFmpeg and FFprobe are optional until you work with video files.

For a game already in development, [adopt or upgrade in place](#adopt-or-upgrade-a-game). For a new game, use the commands below. See [development workflows](creator-workflow.md) for task examples or [a guided first game](first-game.md) for a step-by-step introduction.

## Try it without changing your agent settings

Run these commands from a directory where you keep projects. Choose an unused destination.

```sh
git clone https://github.com/woliveiras/game-dev-agent-toolkit.git
kit="$PWD/game-dev-agent-toolkit/bin/setup-game"
"$kit" --version
"$kit" doctor
"$kit" init --path "./my-game" --dry-run
"$kit" init --path "./my-game"
cd my-game
"$kit" agents doctor
./game-dev doctor
./game-dev quality-gate
```

Read the preview before applying it. If the destination already contains a game, use the adoption steps below. The absolute variable works throughout this shell session. To use the shorter `setup-game` command in the examples, follow the [optional installation steps](../README.md#install-from-this-checkout) or substitute `"$kit"`. Project-local commands work independently of the checkout.

The minimal game opens an empty scene. Open `project.godot` in Godot to edit it. Run `./game-dev playground hub` for the development scenes. A minimal project may skip checks until you register content. Inspect each gate in `.game-dev/reports/latest.json` before drawing conclusions. See [validation](validation.md) for graphics, baselines and exports.

## Choose a workflow

- **Any agent** — open the game directory, paste the [universal prompt](agents/generic.md) and give it a task. No profile is required.
- **Named agent** — pick a [profile](compatibility.md). Add it during initialization with `--agent NAME` or later from the game root. For Codex, `setup-game init --agent codex --path "./my-game"` includes [the resume shortcut](agents/codex.md#resume-a-game-with-a-shortcut) during setup. Profiles write local instructions and resources. They never install a model, sign you in or change global settings.
- **Terminal only** — run `./game-dev --help` and use the [project commands](../README.md#project-commands). A coding agent is optional.

For example, to share the same checkout between two agents, run these from the initialized game.

```sh
setup-game agents list
setup-game agents add codex claude --dry-run
setup-game agents add codex claude
setup-game agents doctor
```

Review and commit the managed instruction blocks, project skills and `.game-dev/manifest.json` together. Reopen the project in your agent. Avoid editing the same files from simultaneous sessions. The list shows configured profiles, independent of installed applications. The doctor checks local files and managed markers. Confirm actual loading in the agent's tool history when available.

## Exercise a complete example

From a parent directory, use a separate game for the demo.

```sh
setup-game init --demo --path "./survey" --agent codex --agent claude
cd survey
./game-dev test
./game-dev playground animations
```

Run the demo in Godot. Use the arrows or WASD to move near the beacon and Enter to scan. For an interactive comparison of motion and sound, run the [Field Survey session](response.md#run-a-movement-and-audio-playtest) from the toolkit checkout.

After closing the lab, try this request in the demo.

> Read AGENTS.md and .agents/skills/game-asset-development/SKILL.md. Add a gallery state named quarter-charge for the existing health bar at 25 out of 100. Reuse the production component. Preserve existing states and approved baselines. Run the relevant checks and point me to the evidence.

Check the gallery, examine the diff and review the [validation report](validation.md). Human visual approval remains a separate decision.

## Adopt or upgrade a game

From the directory containing an existing Godot 4 project's `project.godot`, start with a clean working tree so you can review the changes.

```sh
setup-game init --existing --agent gemini --dry-run
setup-game init --existing --agent gemini
setup-game agents doctor
setup-game validate
```

Keep your game's existing settings and configure its production roots and export preset in `tools/validation.json`. Exclude the [instruction files](compatibility.md) from custom exports. Adoption preserves the existing export preset. If the game already has a toolkit manifest, use `update` instead.

Before changing an installation, compare `setup-game --version` with `toolkit_version` in the game’s `.game-dev/manifest.json`. Use a matching or newer checkout. Starting with 0.10.0, the installer refuses to overwrite newer toolkit, template or skill versions during init, update and profile changes, including previews. Older executables through 0.9.0 can silently downgrade a game. Replace the old CLI first. If metadata is damaged, recover a matching backup rather than editing version strings.

For an installed game, including 0.9.0, back up your project and update the checkout that supplies the CLI. Check that `setup-game --version` reports the intended version. Run the preview in the game folder and review its changes before applying them.

```sh
setup-game update --dry-run
setup-game update
setup-game agents list
setup-game agents doctor
```

An older manifest starts in universal mode. Add profiles only if you want them. `agents add` alone leaves the installed game tools and skill versions unchanged. Use a full update to get the latest skills. Profiles are additive. Omitting a previously selected profile keeps it enabled.

## Troubleshooting

- **Command missing** — use the checkout executable. Check your PATH and keep linked checkouts in place.
- **Conflicting file** — inspect the reported path. Preserve team instructions outside managed markers. For an edited managed block, follow the [merge procedure](../README.md#adopt-or-update). A new pointer with ambiguous markers requires manual reconciliation before adding the profile.
- **Missing skill or reference** — restore the intended file from version control. An update can preserve a local deletion. Rerun `agents doctor` and open the file in the agent.
- **Agent ignores instructions** — confirm the game root, repository trust and file permissions. Use the universal prompt to request an explicit read. A successful file check cannot prove the agent followed a rule.
- **Blocked gate** — inspect the report and supply the named capability. A headless run cannot establish rendered appearance or audio quality.
