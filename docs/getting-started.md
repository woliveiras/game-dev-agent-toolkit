# Set up a Godot project with any coding agent

Use macOS or Linux, Git, Python 3 and a Godot 4 editor with GDScript. For another editor location, export `GODOT_BIN` with its executable path. Use matching Godot export templates for release checks. Rendering requires a graphics session. FFmpeg and FFprobe are optional until you work with video files.

For a game already in development, [adopt or upgrade in place](#adopt-or-upgrade-a-game). For a new game, use the commands below. See [development workflows](creator-workflow.md) for task examples or [a guided first game](first-game.md) for a step-by-step introduction.

## Try it without changing your agent settings

Extract the toolkit archive or clone it with Git. If you already have the toolkit, skip the clone and enter its root folder.

```sh
git clone https://github.com/woliveiras/game-dev-agent-toolkit.git
cd game-dev-agent-toolkit
```

From the **toolkit root**, put this copy first on PATH for the current terminal. This also makes the shorter commands in the agent guides work when you change directories. Repeat in a new terminal or use [optional personal links](../README.md#install-from-this-checkout).

```sh
export PATH="$PWD/bin:$PATH"
setup-game --version
setup-game doctor
```

Choose **one** path from the toolkit root. [Try the demo](#exercise-a-complete-example), [adopt or upgrade a game](#adopt-or-upgrade-a-game) or preview a new game in an unused sibling directory. If you want Codex shortcuts, include `--agent codex` on both init calls.

```sh
setup-game init --path ../my-game --dry-run
```

Check the destination and resolve any collisions before applying. To delegate setup, open the toolkit folder in your agent and ask it to read `skills/setup-game/SKILL.md`, preview the exact command above and show the plan before writing.

```sh
setup-game init --path ../my-game
cd ../my-game
setup-game agents doctor
./game-dev doctor
./game-dev quality-gate
```

The minimal game opens an empty scene. Open `project.godot` in Godot to edit it. Run `./game-dev playground hub` for the development scenes. [Choose a prompt](prompts.md) to plan or implement your first interaction. A minimal project may skip checks until you register content. Inspect each gate in `.game-dev/reports/latest.json` before drawing conclusions. See [validation](validation.md) for graphics, baselines and exports.

## Choose a workflow

- **Any agent** — open the game directory, paste the [universal prompt](agents/generic.md) and give it a task. No profile is required.
- **Named agent** — pick a [profile](compatibility.md). Add it during initialization with `--agent NAME` or later from the game root. For Codex, `setup-game init --agent codex --path ../my-game` includes [resume, prototype, playtest and handoff](agents/codex.md) during setup. Profiles write local instructions and resources. They never install a model, sign you in or change global settings.
- **Terminal only** — run `./game-dev --help` and use the [project commands](../README.md#project-commands). A coding agent is optional.

For example, to share the same checkout between two agents, run these from the initialized game.

```sh
setup-game agents list
setup-game agents add codex claude --dry-run
```

After reviewing the files that would change, apply the profiles.

```sh
setup-game agents add codex claude
setup-game agents doctor
```

Review and commit the managed instruction blocks, project skills and `.game-dev/manifest.json` together. Reopen the project in your agent. Avoid editing the same files from simultaneous sessions. The list shows configured profiles, independent of installed applications. The doctor checks local files and managed markers. Confirm actual loading in the agent's tool history when available.

## Exercise a complete example

From the toolkit root in the same terminal, use a separate folder. The profiles are optional.

```sh
setup-game init --demo --path ../survey --agent codex --agent claude
cd ../survey
./game-dev test
./game-dev playground animations
```

Run the demo in Godot. Use the arrows or WASD to move near the beacon and Enter to scan. For an interactive comparison of motion and sound, run the [Field Survey session](response.md#run-a-movement-and-audio-playtest) from the toolkit checkout.

After closing the lab, try this request in the demo.

> Read AGENTS.md and .agents/skills/game-asset-development/SKILL.md. Add a gallery state named quarter-charge for the existing health bar at 25 out of 100. Reuse the production component. Preserve existing states and approved baselines. Run the relevant checks and point me to the evidence.

Check the gallery, examine the diff and review the [validation report](validation.md). Human visual approval remains a separate decision.

## Adopt or upgrade a game

Back up the game, including local files outside version control. Start from the toolkit root with the PATH above. Substitute your actual game directory.

```sh
cd ../existing-game
```

If `.game-dev/manifest.json` exists, skip directly to [updating](#update-a-managed-game).

### Adopt an unmanaged game

Preview the changes. Omit the example profile on both calls for universal setup.

```sh
setup-game init --existing --agent gemini --dry-run
```

Check the paths. Adoption keeps the existing README, settings, main scene and presets. It adds managed sections to instructions and ignore rules.

```sh
setup-game init --existing --agent gemini
setup-game agents doctor
setup-game validate
```

Keep your game's existing settings and configure its production roots and export preset in `tools/validation.json`. Exclude the [instruction files](compatibility.md) from custom exports. Adoption preserves the existing export preset. The galleries start empty. [Register your content](../template/playgrounds/README.md) and run the existing game tests alongside toolkit checks. Follow the [worked example for existing suites and export presets](validation.md#adopt-a-game-with-existing-tests) to require registered tests and run standalone checks separately. With explicit `--demo` at adoption the sample lives under `playgrounds/demo/`.

### Update a managed game

Before changing an installation, compare `setup-game --version` with `toolkit_version` in the game’s `.game-dev/manifest.json`. Use a matching or newer checkout. Starting with 0.10.0, the installer refuses to overwrite newer toolkit, template or skill versions during init, update and profile changes, including previews. Older executables through 0.9.0 can silently downgrade a game. Replace the old CLI first. If metadata is damaged, recover a matching backup rather than editing version strings.

For an installed game, including 0.9.0, back up your project and update the checkout that supplies the CLI. Check that `setup-game --version` reports the intended version. Run the preview in the game folder and review its changes before applying them.

```sh
setup-game update --dry-run
```

If the preview matches your intent, apply it.

```sh
setup-game update
setup-game agents list
setup-game agents doctor
```

An older manifest starts in universal mode. Add profiles only if you want them. `agents add` alone leaves the installed game tools and skill versions unchanged. Use a full update to get the latest skills. Profiles are additive. Omitting a previously selected profile keeps it enabled.

### Resolve a conflict

An update replaces unchanged managed files. A local edit survives if the upstream file stayed the same. A retired template file remains in the project outside management. If both copies changed, the installer reports conflicts before writing.

1. Compare each reported game file with its source in the new toolkit. Merge the changes manually in the game and keep custom instructions outside managed sections.
2. Run `setup-game update --accept-merged PATH --dry-run` with the actual game-relative path. Repeat the flag for each resolved file.
3. Review the preview and repeat without `--dry-run`. This keeps your exact merged file and acknowledges the upstream revision. The flag performs no merge.
4. Run `setup-game agents doctor`, `./game-dev quality-gate` and your game tests. Review the diff and commit managed files, skills and manifest together. If you need to roll back, restore the complete backup including its matching manifest.

## Troubleshooting

- **Command missing** — use the checkout executable. Check your PATH and keep linked checkouts in place.
- **Conflicting file** — inspect the reported path. Preserve team instructions outside managed markers. For an edited managed block, follow the [merge procedure](#resolve-a-conflict). A new pointer with ambiguous markers requires manual reconciliation before adding the profile.
- **Missing skill or reference** — restore the intended file from version control. An update can preserve a local deletion. Rerun `agents doctor` and open the file in the agent.
- **Agent ignores instructions** — confirm the game root, repository trust and file permissions. Use the universal prompt to request an explicit read. A successful file check cannot prove the agent followed a rule.
- **No active graphical display** — a sandbox may have no access to the desktop. [Repeat the capture in a graphical session](validation.md#visual-evidence-and-baseline-approval) and check the new result before using any existing images.
- **Blocked gate** — inspect the report and supply the named capability. A headless run cannot establish rendered appearance or audio quality.
