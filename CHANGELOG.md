# Changelog

## 0.11.0

- Use [Codex CLI session shortcuts](docs/agents/codex.md) to resume a project, plan a prototype, conduct a playtest or hand off work. Choose `--agent codex` during setup. Existing Codex games receive the resource through a full update. The universal installation keeps five shared skills.
- Start with a new game, an existing project or Field Survey using [the setup guide](docs/getting-started.md). [Task prompts](docs/prompts.md) describe what the agent may change and how to verify the result.
- [Planning guidance](evidence/0.11-advice.md) now distinguishes observed outcomes from proposed checks and explains the cost of a recommendation when design priorities conflict.
- [Headless Godot checks](docs/validation.md#headless-checks-in-a-restricted-macos-terminal) use temporary editor state in the macOS Codex sandbox. Capture commands detect unavailable display access before launching Godot. Use a graphical session for visual review.
- [Rehearse distribution](docs/distribution.md) with local annotated tags, archive verification, isolated upgrades and backup recovery. See [release evidence and limitations](evidence/0.11.0.md).

## 0.10.0

- [Resume an existing game](docs/project-memory.md) from the repository root or its Godot folder. Follow current decisions, unfinished work and visual approvals across sessions.
- The active agent reviews durable changes before finishing. Within scope it corrects stale facts, preserves superseded decisions and asks before resolving unexplained conflicts. Read-only requests leave files untouched.
- [Update safely](docs/getting-started.md#adopt-or-upgrade-a-game) with the 0.10.0 installer. It checks manifest compatibility and refuses newer toolkit, template or skill versions before writing. Replace older setup executables before updating a game.
- Review [release checks](evidence/0.10.0.md) and [18 additional Codex scenarios](evidence/0.10-safety.md) covering rollback, handoffs, privacy and adoption. No additional reviewer or database is required.

## 0.9.0

- Conduct [playtest interviews](evidence/market-playtest.md#record-trial--14-december-2026) that distinguish spontaneous observations, predictions and prompted actions. The three-day market now recognizes a zero-point loss without charging for retry.
- [Inspect a Web build](docs/shipping.md), measure the same input under a controlled slowdown, detect stale delivery and rehearse recovery on loopback.
- Plan a [post-release repair](evidence/0.9-maintenance.md) with identified artifacts, migration checks and verified backup restoration.
- Review [Codex comparisons and installation checks](evidence/0.9.0.md). The starter remains minimal. Browser experiments and archived-game trials run separately from setup.

## 0.8.0

- Plan save migration, economy checks, NPC knowledge and generated level validation with the [Godot system studies](docs/systems.md). The minimal starter stays unchanged.
- Compare spending strategies over three days. Market records persist locally across offers in each ruleset. Explore six [Parcel Room districts](docs/parcel-room.md#variable-deliveries) with changing capacity and separate times.
- Trace a courier's response to a rumor, trusted report or scheduled inspection. Restore a merchant's recognition independently of a temporary discount.
- Run the [systems pilot](docs/evals.md#systems-pilot) and review the [Codex results and upgrade checks](evidence/0.8.0.md).

## 0.7.0

- Plan information hierarchy, reversible actions, feedback and movement comparisons with the [presentation guide](skills/game-planner/references/presentation.md). Use visible resource costs and keep accessible navigation available across input methods.
- Try [Parcel Room](docs/parcel-room.md#play-the-refined-room) with a mission, expanded map, immediate routes, explicit battery costs, modal pause and personal records. Earlier layouts remain available for comparison.
- Run the [Field Survey session](docs/response.md) to compare movement and camera profiles against fixed landmarks, then check the beacon with and without sound. The demo supports WASD and arrows and keeps the idle courier visible before movement. The minimal starter stays unchanged.
- Use the [presentation pilot](docs/evals.md#presentation-pilot) for ten paired decisions. The evaluator recognizes complete project skill reads in literal shell loops.
- See the [release checks](evidence/0.7.0.md) for the Codex comparison, Godot tests, playtest decisions and upgrade from 0.6.1.

## 0.6.1

- Plan reversible prototype experiments and explicit scope cuts with the [slice guide](skills/game-planner/references/slice.md). Try [Dispatch](docs/dispatch.md) and the [eight paired evaluations](docs/evals.md#prototype-and-vertical-slice-pilot).
- Run [local Parcel Room observation sessions](docs/parcel-room.md#run-the-observation-sessions). The [0.6 closing review](docs/planning/0.6-readiness.md) records the decision to preserve route costs and improve feedback.
- Follow the package, battery and clock on the Portuguese observation screen and compare completed attempts. The planner distinguishes correct rules, noticed changes and player understanding in the new feedback review case.
- Keep late window input from changing a prepared hover capture. See the [verification report](evidence/0.6-series.md).
- Check the installed game's CLI help and editor version without writing Python caches or diagnostic reports into the game.

## 0.6.0

- Plan a [reversible engineering change](docs/creator-workflow.md#hand-a-technical-change-to-another-session) with dependencies, compatibility examples and recovery instructions. Hand off the first increment to another session.
- Use the existing planner's [player choice](skills/game-planner/references/player-choice.md) and [gameplay architecture](skills/game-planner/references/gameplay-architecture.md) references on demand. The five project skills remain available to every profile.
- Try [Parcel Room](docs/parcel-room.md) from the toolkit checkout. Compare route strategies and replay interrupted actions across scene-driven and fixed-step implementations. The experiment stays outside installed games.
- Run the new delivery and route pilots with Codex. The [evaluation guide](docs/evals.md) covers 23 default cases and five pilots. See the [release checks](evidence/0.6.0.md) for the comparison with 0.5.1.
- From an existing game, use the updated installer to run `setup-game update --dry-run`, resolve conflicts, then run `setup-game update` and `setup-game agents doctor`.

## 0.5.1

- Define the [Godot development harness](docs/vision.md), its six responsibilities and [current limits](docs/coverage.md). The [roadmap](docs/planning/roadmap.md) gives acceptance criteria through post-release maintenance.
- Inspect experience, stage, discipline and intent with `python3 evals/matrix.py`. Exercise changes of discipline, intermediate timing guidance and a four-session upgrade and save migration in disposable games.
- Run the new matched controls with `python3 evals/run.py --pilot guidance`. Use the [comparison guide](docs/eval-matrix.md) to identify missing cases, lost assertions and blocked checks across versions.
- See [release evidence](evidence/0.5.1.md) for all 23 default cases and three Codex pilots, including failures corrected during development. Existing games can preview `setup-game update --dry-run` before applying `setup-game update`. The new evaluation tooling stays in the toolkit checkout.

## 0.5.0

- Plan features, prioritize milestones from playtests or explore an idea with [game-planner](skills/game-planner/SKILL.md). The [development workflow](docs/creator-workflow.md) starts from the task. A [guided first game](docs/first-game.md) is available separately.
- Resume work and review decisions with [game-docs](skills/game-docs/SKILL.md). Keep the record in the game and distinguish approved constraints, experiments and outdated evidence. The active agent handles the review during the session.
- Track [visual families](skills/game-asset-development/references/visual-memory.md) with references, generation prompts, manual briefs and review history. Link a selected version through the optional `art_record` field for source and parent checks in `./game-dev review`.
- Upgrade with `setup-game update --dry-run`, then `setup-game update` and `setup-game agents doctor`. All profiles share five project skills. Existing games keep their own design files and can continue using catalogs without family records.
- Exercise 19 default [Codex cases](docs/evals.md) and two gameplay pilots. See the [release checks](evidence/0.5.0.md) for results and limitations.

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
