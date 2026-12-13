# GitHub Copilot

Use `setup-game init --agent copilot` for a new game. In a managed game, run the following.

```sh
setup-game agents add copilot --dry-run
setup-game agents add copilot
setup-game agents doctor
```

Inspect `.github/copilot-instructions.md`. The managed section points to the game's AGENTS.md. For [repository-wide instructions](https://docs.github.com/en/copilot/customizing-copilot/adding-repository-custom-instructions-for-github-copilot), check that the repository root and game root coincide. In a monorepo explicitly name the game's path in your request.

> Read the game root's AGENTS.md and .agents/skills/setup-game/SKILL.md. Inspect the manifest and explain what a toolkit update would preserve. Do not apply an update.

Use a mode with repository access. If terminal access is unavailable, run checks locally and share the relevant results. [Universal workflow](generic.md) · [Verification status](../compatibility.md)
