---
name: game-asset-development
description: Create, change, import, integrate or fix reusable Godot game assets, animations, audio, UI and gameplay presentation. Use when work needs isolated fixtures, native resource checks, captures or release evidence for these changes.
---

# Game asset development

For visual creation, editing or review, first read [visual memory](references/visual-memory.md). Locate the approved family and parent, check what must stay unchanged, then preserve the exact prompt or manual brief and the outcome. Keep candidates separate. For a read-only review, leave the records untouched.

1. Read the game's instructions and the acceptance criteria. Inspect the nearest production resource, its consumers, the project’s art or sound direction, its gallery entry and any existing test. Identify reusable scenes, themes and import settings before authoring.
2. Define what an observer should see, hear or be able to do. Identify relevant states, failure cases and supported devices. Mark subjective choices that need an owner’s decision.
3. Build or adapt the production resource. Parameterize an existing component when only its values change. Record source, author, tool, license and provenance, including AI involvement when applicable. Use `unknown` for missing facts. Resolve rights before release.
4. Validate the resource with Godot and exercise it in a permanent isolated scenario. The playground must instantiate the same resource that the game uses. Register the asset, animation, story, screen or mechanic. See [Godot inspection](references/godot-inspection.md) for what to check by resource type.
5. Run the focused tests and inspect the rendered or audible result as applicable. Capture evidence and identify its environment. A headless import or behavior test establishes technical behavior only.
6. Integrate the verified resource into its production consumers. Re-run integration and regression tests, then update the catalog, metadata and affected documentation. Keep the validation scene for future changes.
7. Run the applicable quality gates. On failure, inspect the cause, fix the resource or integration and rerun. Keep the original result visible until a new observation supersedes it. Report the scenario, commands, results, evidence paths, blockers and outstanding human decisions.

Preserve meaningful tests, tolerances and approved baselines. Capture a candidate for a changed visual and wait for an explicit human decision before promoting it. A passing comparison establishes similarity to a specific image. Final art, animation direction, audio quality and rights require the project's designated reviewer when applicable. Label demonstrators and placeholders accurately. Keep AI tooling out of the game runtime unless the user explicitly authorizes that dependency.
