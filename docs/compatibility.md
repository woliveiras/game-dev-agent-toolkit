# Agent compatibility

The default game includes `AGENTS.md` and five [Agent Skills](https://agentskills.io/specification) under `.agents/skills/`. Profiles add project instructions or session shortcuts. All share the same core skills, game commands and acceptance criteria. You can [get started](getting-started.md) without a global installation. The profile guides assume `setup-game` is on PATH. [Set it for one terminal](getting-started.md#try-it-without-changing-your-agent-settings) before moving into the game directory.

| Workflow | Profile | Project entry point | Evidence level |
| --- | --- | --- | --- |
| [Any coding agent](agents/generic.md) | omit flag | Explicit read of AGENTS.md | Universal |
| [Codex](agents/codex.md) | codex | AGENTS.md, `$game-dev resume`, `$game-dev prototype`, `$game-dev playtest` and `$game-dev handoff` | Evaluated |
| [Claude Code](agents/claude-code.md) | claude | CLAUDE.md | Integrated |
| [Gemini CLI](agents/gemini-cli.md) | gemini | GEMINI.md | Integrated |
| [Cursor](agents/cursor.md) | cursor | AGENTS.md | Integrated |
| [GitHub Copilot](agents/copilot.md) | copilot | .github/copilot-instructions.md | Integrated |
| [OpenCode](agents/opencode.md) | opencode | AGENTS.md | Integrated |

## How to read the evidence

- **Universal** means the documented workflow uses explicit file reads and terminal commands. Check your client's access first.
- **Integrated** means the installer configures the indicated project files and the profile has a usage guide. Automatic loading, native skill menus and live behavior remain unverified.
- **Tested** requires a recorded task in the actual client, including its version and outcome.
- **Evaluated** requires repeatable behavioral cases with independent grading and evidence of project skill use. The maintained [evaluation suite](evals.md) runs only on Codex.

Only Codex ran live tasks. File checks cannot certify model behavior. See the [profile checks](../evidence/agent-profiles.md) and [0.6.0 results](../evidence/0.6.0.md).

## Shared repositories

A profile using AGENTS.md records the selection without adding another rules file. Other profiles add a short managed block directing the client to the game root. The installer leaves personal client settings alone. The Codex profile adds a small project shortcut that delegates to the shared game-docs and game-planner skills. If the game is nested inside a larger repository, repository-wide instructions may need an explicit reference from the repository root. Setup writes only inside the chosen game.

Use `setup-game agents list` for selections and `setup-game agents doctor` for files. In custom export presets, exclude all entry points above, `.agents/`, the manifest and the other [development content](validation.md). If a client cannot load an instruction file, follow the [explicit workflow](agents/generic.md).
