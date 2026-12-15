# What to bring into the Godot toolkit

Research snapshot, 13 December 2026. See the [proposed delivery plan](continuity-plan.md) for priorities. This review covers the files, recorded experiments and installed skill instructions in local checkouts. It does not establish how the games play today. Game examples summarize transferable practices. Keep source revisions and gameplay details in the owning project.

## Main finding

The strongest reusable practice is the ability to reconstruct a decision. A future contributor needs to find what the player should experience, who chose it, the boundaries of that choice and what has actually been tested. The same problem appears in art production. A prompt can describe a desired edit without establishing which result was accepted.

The current toolkit at `971ae12` gives a game reproducible checks and an editable installation. Its manifest records installed versions, hashes, profiles and file ownership. The catalog and `template/tools/checks.py::review_items` bind human review to asset bytes and flag unknown provenance. The [existing evaluations](../../evidence/codex-coverage.md) exercise installation, explicit skill reads, asset review, gameplay and other tasks in disposable workspaces. They leave three questions unanswered.

1. Can someone with no programming or design vocabulary turn an idea into one decision they can try in Godot?
2. Can a fresh session resume the right task when a plausible alternative appears in an older plan, a prototype or the code?
3. Can it make a visual variant from the approved parent without changing the character or silently promoting the result?

## Evidence and transfer decisions

### First Game Planner

`skills/first-game-planner/SKILL.md` and `references/handoff.md` ask about constraints, recommend a choice and carry accepted or provisional answers into a small playable milestone with exclusions and a playtest question. The interview assumes an experienced programmer, includes engine selection and stops before implementation.

**Adapt** the interview, including the path for someone without an idea. Explain a concept when the player needs to decide. Keep Godot fixed and continue through opening, playing and evaluating the first scene. A one-mechanic experiment should be possible without a complete GDD or a set of feature files.

### Game Design Principles

`skills/game-design-principles/references/principles.md` contains 13 principles. The worksheet in `assets/level-design-checklist.md` ties a decision to entry knowledge, feedback, failure and recovery. The entry skill separates observed behavior from hypotheses about what a player noticed.

**Adapt** these as references for concrete design and playtest questions. Use one relevant test at a time. A first session should not become a 13-point questionnaire. Preserve the link from a design choice to the observation that could change it.

### Formikarium

**Adopt** durable identifiers, reasoning, a pointer to the authoritative rule and an explicit condition for revisiting deferred work. Start with one document. Add the separate index only when locating decisions becomes difficult. A long design record can describe a complete idea with no playable evidence.

### Ant’s Farm

**Adopt** targeted reading, scope of approval and edit lineage. Keep deferred verification separate from the current task. An old open item should not automatically become the next assignment. Leave portrait layout, specific camera rules and biological content in the game.

### Rusted

**Adopt** proportional documentation, regression examples and per-state visual constraints. The save defect suggests an eval that interrupts a game between commitment and presentation. Leave Phaser, DOM, infrastructure and project-specific approval gates behind. The art skill here mentions Codex directly. Prefer the tool-independent source below.

### Misturix

**Adopt** a current visual reference per identity and explicit evidence requirements. Reconcile this with Ant’s Farm by keeping the current decision easy to find and linking historical attempts by stable revision or record. Git alone cannot recover an input that was never stored. Avoid automatic deletion of older material.

### Junta

**Adopt** behavior examples with independent expectations, experiment boundaries and an availability check for external art. Leave full review matrices optional. Treat an unavailable source as a reproducibility gap and preserve the existing approved output.

### Electropanic

**Adopt** a short playtest note, an explicit protected behavior and a change to compare. Include animation geometry alongside style references. A visible prototype is insufficient evidence that a future mechanic was selected.

## Skill inventory and consolidation

The 2D skills cover twelve recurring responsibilities. Use one Godot implementation of each relevant workflow. Formal specification work remains optional.

- Electropanic's `game-design-principles` entry matches the standalone repository. Rusted has 18 entries, including a different 2D family and focused refinement, specification, testing, bug, docs, verification and commit workflows. Different names do not establish an independent capability.
- The toolkit ships three skills. The inspected personal installation links two of these to the toolkit. Project-local copies should remain usable with no personal skills.

| Source family | Bring into the toolkit | Keep out of the default path |
| --- | --- | --- |
| First Game Planner and Game Design Principles | Interview, smallest playable decision, first attempt, retry and retest | Engine comparison, programmer prerequisites and compulsory worksheets |
| Gameplay, testing, feel | Godot-specific state, input, timing, interruption and feedback examples | Parallel testing harnesses and Phaser branches |
| Art, audio, UI accessibility | Extend the existing asset workflow with art identity, sound cues, focus, touch and alternate signals | Competing asset owners and provider-specific commands |
| Save progression, AI, procedural generation, performance | Use only for relevant features. Start with interrupted saves, deterministic seeds, invalid layouts and measured regressions | Mandatory persistence, generated worlds or optimizations for every project |
| CI and release | Verify the actual Godot export, target and retry path | Hosting choices and automated publication |
| SDD and Rusted workflow skills | Stable acceptance examples, authority, glossary, failure reproduction and proportional change size | Fixed approval ceremonies, Git policy or exhaustive paperwork |

Use original examples. Keep game-specific art, prompts, characters, private discussions and publication configuration in their respective games.

## Limits of this review

These are design recommendations from repository evidence. No game was rebuilt, no agent comparison was performed and no player study was conducted. The related games include current Godot projects and a non-Godot example. The concrete harness evidence is strongest for 2D. Generalizing the agent interface does not by itself establish 3D or platform coverage.
