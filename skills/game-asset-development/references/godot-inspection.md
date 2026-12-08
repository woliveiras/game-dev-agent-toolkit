# Godot inspection by resource type

The generated project's `playgrounds/catalog.json` is the part of the harness that connects production resources to inspection scenes. Read an entry of the same kind before adding one. Keep dimensions, clip lengths and frame data in the engine resource where Godot can inspect them. Put intended constraints and provenance in the catalog.

| Change | Isolate and exercise | Evidence |
| --- | --- | --- |
| Sprite, icon, tile, material or effect | Use a production instance in the Asset Gallery or a specialized lab. Check imported dimensions, pivot, pixel density, palette, atlas boundaries, filtering and alignment at the intended scale as applicable. | Render at the supported scale and inspect representative surfaces or backgrounds. |
| Animation | Use the real entity in the Animation Lab. Compare its project-specific clip, direction, loop, transition, speed and event contracts. Step through starts, contact poses and ends. | Save representative frames or a sequence. Run a test for a gameplay event that depends on a frame or state. |
| Component or screen | Instantiate its production scene with fixture data. Register stories for its meaningful states. Change explicit properties and observe signals. Exercise supported input/focus, translations, long text and boundary values. | Compare the deterministic story capture. Inspect the composed screen at the target resolutions. |
| Mechanic with presentation | Reproduce it in the Gameplay Gym with controlled state, seed and steps. Check interactions using actual production code and resources. | Run behavioral and integration tests and record the deterministic state or frame. |
| Sound or music | Load the actual stream in an Audio Lab or focused test. Inspect import settings, transitions, gain and bus routing where relevant. | Record what was measured and what was heard. A dummy output device cannot establish listening approval. |

Use `./game-dev --help` for the installed commands. The generated harness writes gate evidence to `.game-dev/reports/latest.json`. A missing renderer, comparison baseline, listening session or approval needs its own status. Preserve failures and distinguish the candidate, approved reference and diff when reporting a visual change.
