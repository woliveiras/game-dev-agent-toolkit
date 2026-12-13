# Extending the playgrounds

Open `res://playgrounds/hub.tscn` in the editor or run `./game-dev playground hub`. The hub reads `playgrounds/catalog.json` at startup. With `setup-game init --demo`, the catalog includes original, AI-assisted demonstration resources. The catalog records their authorship, origin and human approval. The four demo assets use the MIT license; the notice ships in `assets/DEMO-LICENSE.txt`. Set release policy and obtain the necessary rights before distributing final art or audio.

## Assets and animations

Add the production file under the project's registered asset roots and a production scene that displays or plays it. Append an asset record with a stable `id`, display `name`, `category`, resource `path`, production `scene`, validation `lab`, `source`, `author`, `license`, `provenance`, creation `tool`, `validation` and `human_review`. Paths use Godot's `res://` scheme. The catalog pairs a sprite sheet with the actual character scene so the lab uses the in-game offsets, frame library and collision shapes. Use the same approach for effects or interactive props. The Asset Gallery filters available categories and search terms, compares scenes at game or original scale, and draws registered collision shapes and pivots on demand.

Use `game_scale` for the intended zoom. Texture contracts can specify `dimensions` in source pixels and `import` as a mapping of expected Godot import parameters. The lab reads sprite frames, pivots, durations and track lists from engine resources. Unknown provenance fields use the literal `unknown`. Register AI tools and source material when applicable. For review of a shared theme or animation resource, add a catalog `reviews` record with `path` and `reason`. The review gate expects the human reviewer and the matching file digest after approval.

An example animation contract extends the courier's actual Godot scene as follows.

```json
{
  "sprite_node": "Sprite",
  "animations": {"move": {"frames": 2, "loop": true, "fps": 8}},
  "player_node": "AnimationPlayer",
  "player_clips": {"move": {"length": 0.5, "loop": true}},
  "tree_node": "AnimationTree",
  "transitions": [["idle", "move"], ["move", "idle"]]
}
```

All fields are project-specific. To require method-track events, add e.g. `"events": {"attack": ["damage_window_open"]}` when that clip and event belong to the production animation. For symmetrical directions, use e.g. `"direction_groups": [["walk_north", "walk_south"]]`. Each group checks frame count and timing. Separate clips appear in the animation selector, while Face left visually inspects a mirrored sprite. State transition drives the entity's actual AnimationTree. Compare displays a second independently instantiated production scene. Track clips step by their animation's configured time step, while sprite clips step by their actual frame durations.

A capture fixture for a sprite clip has the form `entity:clip:zero_based_frame`, for example `courier:move:1`. When clip names overlap, use an explicit kind, such as `courier:track:move:1` or `courier:sprite:move:1`. For a representative sequence, register one capture case per required frame in `tools/validation.json`. This yields separate candidates, baselines and differences for every frame.

## Components and screens

Place UI scenes in the game's production directories. Use the game's theme for its controls. In the demo, the shared theme and tokens live in `ui/themes/`. The minimal starter keeps the lab styling under `playgrounds/themes/`. Production scenes emit signals and accept explicit data, so fixtures can control them without a game session.

Register an entry in `components` or `screens` with its unique `id`, `name`, `category`, `scene` and `stories`. A story uses Godot properties already exposed by the real Control. The example includes a focused and a hover fixture in addition to interactive input. The gallery applies an optional `focus` or `hover` flag while preparing that fixture. The hover fixture sends a local pointer event to the isolated viewport and exercises the native button state. Example:

```json
{"id": "critical", "properties": {"value": 12}}
```

By default the fixture picker fits the longest item. Set the optional `picker_min_width` on a component or screen to reserve a minimum width in UI pixels and size the picker to the selected label. Adding a longer label elsewhere in the menu then leaves existing captures unchanged. The demo reserves the original measured widths of 92 for health and 110 for action and HUD. Longer selected labels can still expand.

The gallery exposes numeric, text and Boolean fixture properties for live editing. Reset reconstructs the story. Set the preview window, scale and locale to inspect layout and available translations. Without a project translation catalog, switching locale uses the fallback text. For composed screens, the same properties can carry state such as integrity and mission text. Add fixtures for supported small screens, long localized text, invalid input and other relevant boundaries. Check keyboard or controller focus and real touch on supported targets. `health:critical` directly selects one component story. Every registered fixture is also instantiated during the native health suite, which checks its production scene and property values.

## New labs and replayable scenarios

In the minimal starter, add a scenario to the `gameplay` or `performance` lab entry in `playgrounds/catalog.json`, for example `"scenarios": [{"id":"movement", "scene":"res://scenes/movement.tscn"}]`. Use a real project scene at that path. The lab can open and restart it, and the health suite exercises each registered scenario. For a reproducible capture, put deterministic initial conditions in the scene.

Add a standalone scene and a lab entry with `id`, `name` and `scene`. The hub discovers it automatically. A lab can extend `res://playgrounds/lab.gd`; set the root's `lab_id` and implement `build()`. Register reusable gameplay scenes, scripts and resources in the game and reference those same files in the gym. Give repeatable scenarios an explicit seed, initial state and parameters. The sample gym runs the actual field scene, supports speed changes, teleporting to the beacon and resetting the encounter. Audio Lab plays the registered sound through a local gain control. Performance Lab measures actual process time and frame rate for a selected count of real courier instances.

For capture, implement `apply_capture(fixture: String) -> bool`. It must set a deterministic state, return false for unknown inputs and finish before returning true. Add a case under `visual.cases` in `tools/validation.json`. A successful automated rendering produces a candidate; aesthetic and listening review are separate decisions. The developer hub is a development entry point. Production scenes should only reference production resources.
