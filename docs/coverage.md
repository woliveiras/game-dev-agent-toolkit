# What you can verify today

Choose the claim you need to make. Check the game itself for its current settings and ownership rules. The [roadmap](planning/roadmap.md) describes candidate capabilities and the evidence required before claiming them.

The toolkit checkout includes [system studies](systems.md) and an optional [Parcel Room challenge](parcel-room.md#replay-experiment--development-build). See [first observations](../evidence/0.8-development.md) and [revised studies and limits](../evidence/0.8-refinements.md).

| Goal | Available in 0.11.0 | Remaining responsibility |
| --- | --- | --- |
| Make a planning decision | The planner supports reversible engineering handoffs, [player choices](parcel-room.md), state ownership and playtest interpretation. | Validate the chosen architecture on the actual game. Detailed design, balancing and simulation services remain project work. |
| Resume a project | [Project memory](project-memory.md), scoped self-review and [fresh-session safety checks](../evidence/0.10-safety.md). | Keep decisions in source control. Resolve conflicting product choices. Closing the client triggers no automatic session review. |
| Inspect presentation | [Field Survey](response.md) compares movement and camera profiles, animation and muted scan feedback. [Parcel Room](parcel-room.md) compares information density, input and commitment. Labs retain reference hashes and family history. | Supply authorized sources, register coverage and inspect actual rendered and audible results. No general art, rights or accessibility certification. |
| Review game systems | [Save recovery, spending, NPC memory and generated paths](systems.md) with reproducible Godot studies. | Define trusted sources, tuning limits, compatible versions and meaningful rewards in the game. |
| Protect gameplay | Independent scene, input, regression and export checks in specific fixtures, including scene-driven and fixed-step route replays. | Extend fixtures to the actual game's mechanics. The save migration eval exercises an adapter in a disposable game. It installs no save subsystem in user projects. |
| Prepare a release | Inspect production roots, retain an identified package and [rehearse browser delivery and rollback](shipping.md). Compare [shipped game logic and save compatibility](../evidence/0.9-maintenance.md). | Platform deployment, store submission, data recovery and post-release support require game-specific work and authorization. |
| Work across clients | Universal [prompt examples](prompts.md), six instruction profiles and four [Codex CLI shortcuts](agents/codex.md). | Live behavioral evidence covers Codex only. A CLI version and default model setting cannot identify every underlying model revision. |

## Interpreting a green result

A successful check covers the observed fixture and revision. A gameplay probe can pass while a graphical capture is blocked. A passing demo human-review gate checks recorded approvals against current sources. It grants no fresh approval. Recheck a changed file, scene, device or release candidate when the earlier evidence no longer applies.

The available project evidence is strongest for Godot 2D and a local macOS environment. The [evaluation matrix](eval-matrix.md) names unrepresented combinations. Short scripted sessions simulate context loss. They leave multi-year use, independent human playtests, 3D production coverage and behavior across models open. Record these limits in a handoff rather than inferring readiness from a suite total.
