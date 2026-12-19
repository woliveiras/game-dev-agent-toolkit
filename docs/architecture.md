# Architecture decisions

## Distribution and upgrades

A single checkout supplies the command, five Agent Skills and a runnable Godot project. The installer links the command and user skills to that checkout. Each game receives its own editable snapshot and a manifest of managed files. This lets a game run its checks offline and decide when to adopt toolkit changes. Generated games keep their own production resources and contracts.

The scaffold targets the Godot 4 resource format and GDScript. Python's standard library handles project setup. The game has no AI runtime dependency. The Codex CLI is an optional evaluator and authoring client. The setup command discovers capabilities separately from project configuration. A machine's editor and CLI versions belong in run evidence.

## Runtime and validation

The checkout keeps the runnable demonstration in `template/` for teaching and regression tests. By default the installer combines its shared tools and labs with the minimal entry points in `starter/`. The demo is an explicit choice on initialization. The installation manifest remembers this choice for updates. Labs instantiate the same scenes, resources and UI controls used by the game. Project-specific policies and examples live beside the game. Local checks and CI can call the same project command. The production export is inspected separately from the source project.

The template uses Godot scene-tree scripts for its small behavioral suite. GUT provides GDScript unit tests, doubles and a runner. GdUnit4 also provides scene testing and editor integration. Both publish license and compatibility information with their releases. A new game can run the included suite without installing an editor add-on or reconciling its release with the editor. Existing games can keep their test framework and run their own suites alongside the harness. [GUT](https://github.com/bitwes/Gut) · [GdUnit4](https://github.com/godot-gdunit-labs/gdUnit4)

## Extension boundary

Reuse the workflow, review states, evidence and skill structure across projects. Resource discovery, labs, renderer, tests and export inspection are Godot-specific. To support another engine in a future fork, implement those operations against a real fixture and prove the same failure cases. Add engine selection only when another implementation exists.

## References

- [Agent Skills specification](https://agentskills.io/specification)
- [Codex skill discovery](https://developers.openai.com/codex/skills/)
- [Codex non-interactive execution](https://developers.openai.com/codex/noninteractive/)
- [Godot command line](https://docs.godotengine.org/en/stable/tutorials/editor/command_line_tutorial.html)

## Project agent profiles

The game owns one set of skill documents. Profiles either use AGENTS.md directly or add a managed instruction block pointing to it. The CLI writes the sorted selection under `agents` in the schema 1 manifest. An absent key means the universal configuration. Profiles are additive and independent of the minimal/demo choice.

`setup-game agents add` uses the ordinary preflight, block ownership, lock and rollback logic. It updates only profile resources and their manifest entries. The Codex profile adds the game-dev router under `.agents/skills/`. Its checksum is tracked in `files`. The five shared skills retain their own `skill_versions` entries. The router is never linked globally. A full update refreshes all managed files and retains the selection. Project commands and game runtime never launch an agent. The separate behavioral evaluator uses Codex.
