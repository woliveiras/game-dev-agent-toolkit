# Agent compatibility

The default game includes `AGENTS.md` and three [Agent Skills](https://agentskills.io/specification) under `.agents/skills/`. Choose a profile for project instructions. The same game, commands, skills and acceptance criteria apply to every profile. You can [get started](getting-started.md) without a global installation.

| Workflow | Profile | Project entry point | Evidence for 0.4.0 |
| --- | --- | --- | --- |
| [Any coding agent](agents/generic.md) | omit flag | Explicit read of AGENTS.md | Universal |
| [Codex](agents/codex.md) | codex | AGENTS.md | Evaluated |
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

No other clients were run for this release. File checks cannot certify model behavior. See the [release checks](../evidence/agent-profiles.md) and [expanded Codex results](../evidence/codex-coverage.md).

## Shared repositories

A profile using AGENTS.md records the selection without adding another rules file. Other profiles add a short managed block directing the client to the game root. The installer leaves personal client settings alone. No client-specific skill copies are maintained. If the game is nested inside a larger repository, repository-wide instructions may need an explicit reference from the repository root. Setup writes only inside the chosen game.

Use `setup-game agents list` for selections and `setup-game agents doctor` for files. In custom export presets, exclude all entry points above, `.agents/`, the manifest and the other [development content](validation.md). If a client cannot load an instruction file, follow the [explicit workflow](agents/generic.md).
