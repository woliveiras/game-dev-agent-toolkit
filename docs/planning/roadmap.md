# Capability roadmap

These are candidate milestones. Use them to prioritize contributions. A row is neither an implementation request nor a release commitment. The [vision](../vision.md) defines the product. The earlier [continuity plan](continuity-plan.md) preserves the historical design.

| ID | Candidate | Problem and proposed intervention | Dependencies |
| --- | --- | --- | --- |
| PLAN | 0.6 | Break engineering changes into reversible increments, with migration, risk and acceptance examples proportionate to the game. | Project decisions, test inventory |
| DESIGN | 0.6 | Compare player choices, incentives, difficulty and recovery through a playable vertical slice. | Playtest protocol, scope exclusions |
| ARCH | 0.6 | Choose scene ownership, state transitions and simulation boundaries for the specific game. | Production scenes and input tests |
| FEEL | 0.7 | Experiment with response, camera, animation timing and feedback using identical input traces. | ARCH, recordings, frame timing |
| ART | 0.7 | Extend family records into animation, accessible UI, touch input and sound production workflows. | Approved sources, component and audio labs |
| SAVE | 0.8 | Evolve save schemas and progression with recovery from interrupted writes. | Versioned samples, simulation state |
| ECON | 0.8 | Detect runaway rewards, dominant purchases and unreachable progression. | Reproducible simulation, progression rules |
| AI | 0.8 | Inspect entity decisions and failure recovery under changing world conditions. | State ownership, deterministic scenarios |
| PROC | 0.8 | Reproduce generated levels and catch invalid layouts before play. | Seed policy and level invariants |
| PERF | 0.9 | Set platform budgets and isolate regressions in representative gameplay. | Target devices and repeatable stress fixtures |
| SHIP | 0.9 | Prepare builds, distribution and explicitly authorized publishing with recovery instructions. | Export isolation, target smoke tests |
| MAINT | 0.9 | Repair a released game while preserving player data, custom work and release history. | SAVE, SHIP, prior builds |
| LIFE | 1.0 | Repeat the lifecycle across varied games, including a real guided first game and experienced teams returning after a break. | Evidence from the relevant capabilities above |

Treat tests, accessibility, save compatibility, performance and memory as constraints whenever a task touches them. A later milestone deepens support. It does not postpone the first relevant check. Reuse an existing skill or lab when it already owns the workflow. Introduce a new one only when a distinct decision or observation justifies it.

The [0.6 closing review](0.6-readiness.md) records the route decision and its limits. The [0.7 closing review](0.7-readiness.md) records FEEL and ART decisions, playtests and limits against the [plan](0.7.0.md).

The [0.8 workspace investigation](0.8-workspace-review.md) informs the [0.8.0 technical plan](0.8.0.md) for SAVE, ECON, AI, PROC and the Parcel Room replay experiment. The [development checks](../../evidence/0.8-development.md) record the first implementation. The [refinement report](../../evidence/0.8-refinements.md) covers revised decisions and playtests. The [0.8 closing review](0.8-readiness.md) maps each criterion to its evidence and limits.

The [0.9 workspace review](0.9-workspace-review.md) informs the [0.9.0 technical plan](0.9.0.md). The [closing review](0.9-readiness.md) maps PERF, SHIP and MAINT to the [release checks](../../evidence/0.9.0.md) and their limits.

See the [0.6.0 investigation](0.6.0.md) and [release report](../../evidence/0.6.0.md) for the engineering handoff, playable example and evaluation sequence across PLAN, DESIGN and ARCH.

The [0.10.0 release checks](../../evidence/0.10.0.md) cover memory, handoffs and installer safeguards. The [technical plan](1.0.0.md) keeps broader lifecycle validation open.

The [0.11 investigation](0.11-workspace-review.md) compares knowledge discovery in Codex. The [0.11.0 closing review](0.11-readiness.md) records the decision to retain five skills, session task evidence and [release results](../../evidence/0.11.0.md).

## Completion criteria

Use a positive example and a deliberately broken alternative for each technical claim. Verify the observer rejects the broken version. Record the fixture, relevant game and engine versions, commands, actual result and outstanding decisions. A written plan, a successful agent turn or a skipped check alone cannot close a capability.

| ID | Evidence needed before claiming support |
| --- | --- |
| PLAN | Starting with an existing spec and an older save, produce ordered changes with dependencies, rollback and observable checks. A reviewer can implement the first increment independently. A planning-only run leaves sources untouched. |
| DESIGN | On a level with an apparently dominant action, compare at least two viable choices, measure outcomes, observe whether players recognize the choice and document the decision to retain or revise it. Include a counterexample where popularity alone misleads. |
| ARCH | In a simulation and a scene-driven game, replay input including pause, restart and interrupted transitions. Verify stable state ownership and detect double consumption. Removing a lab must leave production functional. |
| FEEL | Replay identical input under two parameter sets and render rates, measure time to speed, stopping distance and feedback onset. Detect an injected delay. Collect player preference separately from timing. |
| ART | Reuse the approved parent, verify identity and animation states at runtime scale, exercise keyboard and touch, check an alternate cue with audio muted and retain named human approvals for rendered and audible results. Reject changed parents. |
| SAVE | Load an old save, migrate once, reload and compare progression. Simulate interruption, corruption and a newer unknown schema. Recover a valid prior save without overwriting the original. |
| ECON | Sweep a fixed scenario set against documented resource limits. Detect an injected reward loop and an unreachable upgrade. Confirm the intended pacing with players. |
| AI | Replay a decision sequence with a missing target and a blocked route. Check permitted observations, bounded recovery and a designer-reviewed trace. |
| PROC | Replay listed seeds with the same generator revision, check connectivity and required objectives, and reject an impossible layout within a bounded attempt count. |
| PERF | Record target hardware, build, warm-up, sample size, frame-time percentiles and memory for a fixed load. Catch a known slowdown against project budgets and repeat the comparison after repair. |
| SHIP | Inspect the actual package, launch on the intended target and rehearse a failed delivery and rollback in staging. Keep distribution authorization separate from a successful build. |
| MAINT | Reproduce a defect on a released build, apply the patch, replay the regression on both versions, upgrade a populated profile and restore a backup. Retain the compatibility record and remaining risks. |
| LIFE | Repeat from concept to maintenance on different games. Include an actual interruption, a fresh collaborator, owner review, a toolkit upgrade and a post-release repair. Publish limitations by game and platform. |

## 1.0 delivery order

The [workspace audit](1.0-workspace-review.md) and [technical plan](1.0.0.md) put project memory, safe upgrades and longitudinal evidence first. Follow with public documentation, in-session agent resources and a GitHub release rehearsal. Reserve complete reference games and human lifecycle trials for the final validation stage. Intermediate versions are options. The LIFE completion criteria above remain in effect.

The [beta.1 investigation](1.0.0-beta.1-workspace-review.md) found gaps between successful setup, existing game tests and export isolation. The [beta.1 plan](1.0.0-beta.1.md) starts with adoption checks and one playable iteration. Full lifecycle evidence remains open.

## Memory architecture decision · 16 December 2026

Use the active writer's self-review at meaningful task boundaries. Keep the project's own files authoritative, with short Markdown links where useful. The installed workflow needs no secondary agent, background process, database or session-close hook. This keeps the same protocol available in clients with different delegation capabilities. Existing experiments remain reproducible in the contributor checkout.

| Option | Decision and evidence | When to reconsider |
| --- | --- | --- |
| Mandatory Zilda review | Exclude from the default workflow. In the [longitudinal trial](../../evidence/0.10-longitudinal.md) both self-review and Zilda recorded pending preview approval in 6/6 sequences, compared with 4/6 for the ordinary writer. Both had 6/6 final recoveries. Zilda used 102 calls versus 78 with self-review. | Require a repeated reduction in consequential mistakes beyond a same-writer review across different projects. |
| Optional Zilda reviewer | Park the integration. A separate reader spotted gaps, but the [matched write-authorized replay](../../evidence/0.10-longitudinal.md#matched-visual-handoff) also succeeded with the writer alone. No client adapter or reviewer is installed. | Reopen for a specific unresolved problem, such as a cross-system migration that repeatedly defeats self-review. Compare added time and developer interventions. |
| SQLite search | Defer. [All 12 search trials](../../evidence/0.10-zilda.md#search-in-long-histories) recovered the same facts. At 1,000 entries the topic view took 373 bytes and the full database 131,072 bytes, with different coverage. [Distributed records](../../evidence/0.10-paths.md) showed no dependable file-count threshold for indexing. | Measure a real retrieval bottleneck. A future index must be disposable, ignored by Git and rebuildable from project sources alone. |

## Beyond 1.0

These are research candidates without a schedule or support commitment. Reconsider each against a demonstrated game development need.

| Candidate | Question before adoption |
| --- | --- |
| Dedicated graphical capture environment | Can an isolated runner with display access render a trusted game revision and return images, frame sequences and hashes tied to the exact fixture and renderer? Preserve [BLOCKED when no display is accessible](../../evidence/0.11-display.md), keep sandbox permissions intact and require separate human approval for baselines. |
| Remote update discovery | After 1.0, evaluate opt-in GitHub release checks, stable and prerelease channels, offline cache expiry and notices. Keep project updates explicit and local. |
| Client command adapters | Where direct `/game-dev resume` invocation is unavailable, can an optional native shortcut reuse the English agent resources without intercepting other commands? |
| Additional engines | Which recurring need would justify revisiting the Godot-specific scope and maintaining separate engine contracts? |
| MCP integration | Which task benefits from a persistent connection beyond files and local commands, and how would access be limited? |
| Full 3D production coverage | Which representative projects can exercise cameras, materials, rigging, lighting and performance on real targets? |
| Multiplayer | Which game needs repeatable network, authority and reconnect tests? |
| Backend infrastructure | What requires a service beyond local saves and how would ownership and recovery work? |
| Automated store publication | How would approvals bind to exact artifacts, accounts and destinations with recovery rehearsed? |
| Hosted asset generation | What gap remains after supporting user-selected tools and project-owned visual records? |
| Live behavioral evaluation across clients | Which clients can run comparable isolated tasks and provide independent evidence of guidance use? |
