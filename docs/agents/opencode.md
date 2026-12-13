# OpenCode

Create a game with `setup-game init --agent opencode`. To add the profile later, run these inside the game.

```sh
setup-game agents add opencode --dry-run
setup-game agents add opencode
setup-game agents doctor
```

The profile shares the root [AGENTS.md instructions](https://opencode.ai/docs/rules/). Keep existing project rules outside the managed block. Start a session in the game directory and try this request.

> Read AGENTS.md and .agents/skills/setup-game/SKILL.md. Run ./game-dev doctor and explain which checks I can run locally. Leave the game sources unchanged.

Check file access and terminal permissions separately from model availability. Use the [explicit workflow](generic.md) if the local instructions are missing from the session. [Verification status](../compatibility.md)
