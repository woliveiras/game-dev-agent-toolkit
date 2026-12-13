# Video references for Godot

Run commands from the generated game root. Keep original media outside the project. Use local footage you have permission to study. Install FFmpeg and FFprobe on PATH or set FFMPEG_BIN and FFPROBE_BIN to their executables. These optional tools run during development only.

## Get started

For an existing managed game, run `setup-game update --dry-run` and review the plan before `setup-game update`. For a disposable demo use `setup-game init --demo --path video-demo` from an empty parent directory, then `cd video-demo`. Check `ffmpeg -version`, `ffprobe -version` and `./game-dev doctor`. The game and standard gates work without media tools.

Try the whole loop with a recording of your own demo. Run in a shell with a graphical session. Use a fresh directory for each recording.

```sh
set -e
first=$(./game-dev capture-sequence --case courier-move --duration 1 --fps 12)
ffmpeg -v error -framerate 12 -i "$first/frame-%04d.png" -c:v ffv1 "$first/demo.mkv"
ref=$(./game-dev video analyze "$first/demo.mkv" --fps 12)
second=$(./game-dev capture-sequence --case courier-move --duration 1 --fps 12)
diff=$(./game-dev video compare --reference "$ref" --candidate "$second" --region .4 .45 .2 .25)
cat "$diff/comparison.json"
```

The demo region surrounds the courier. Without it, the Play button changes before the first pose. Use `--region X Y WIDTH HEIGHT` to crop both inputs before measurement. Supply fractions of the entire frame from the upper left. For example, `--region 0 .5 1 .5` keeps the bottom half. The same rectangle must contain the event in both inputs. Coordinates and speeds then refer to the crop. Omit the option for full-frame activity.

Look for twelve frames per run, a visible pose change and eleven transition values per curve. Resampling and layout can affect the measurements. Inspect frames and choose a reproducible region before setting thresholds.

## Ask Codex

Open Codex at the game root. Use one of these requests with your file and case ID. Name `$game-video-reference` to select the workflow explicitly.

- **Analyze** — “Study seconds 12–14 of ../jump.mp4. Report anticipation, takeoff, apex and landing with frame evidence. Leave the game unchanged.”
- **Implement** — “Use the measured anticipation interval to tune our original jump animation. Preserve collision timing. Add a test and show the result in our Animation Lab.”
- **Compare** — “Compare ../jump.mp4 from 12 to 14 seconds with jump-start at 30 fps. Measure onset and point out pose differences. Report only.”

Keep the report directories together. Record who supplied the source, usage rights, clip hash, event origin, frame evidence, measurement uncertainty and unresolved questions. Check the generated material before sharing or uploading CI artifacts. The CLI produces measurements. The agent interprets the event, writes findings and, when requested, changes the game.

## Inspect and sample

```sh
./game-dev video inspect "../reference clip.mp4"
analysis=$(./game-dev video analyze "../reference clip.mp4" --start 12 --end 18 --fps 24)
cat "$analysis/source.json"
```

Inspect reads the first video stream excluding cover art, reports encoded dimensions, average frame rate as a fraction, duration in seconds when available, audio presence and the source SHA-256. Analysis prints a fresh directory under `.game-dev/reports/video/`. Open `contact-sheet.png` left to right, then top to bottom. Match tiles to `sheet_seconds`. Unused tiles are blank. Inspect individual PNGs for transitions. Frame 0001 represents the start, frame N the start plus (N − 1) / fps. The end is exclusive.

Use 1–120 samples per second (default 12), up to 720 samples per run. Split longer clips. Sampling fits images inside 640 × 360 and can repeat or drop frames. These are sample times, not original presentation timestamps. Verify important events in the original at normal speed. Record cuts, slow motion, missing scale and uncertainty before inferring gameplay timing. If a clip ends early or its duration is unknown, provide an explicit shorter interval. Only use a completed report from a successful command.

## Capture a running Godot scene

```sh
sequence=$(./game-dev capture-sequence --case courier-move --duration 2 --fps 30)
cat "$sequence/sequence.json"
ffmpeg -framerate 30 -i "$sequence/frame-%04d.png" -pix_fmt yuv420p "$sequence/preview.mp4"
```

The example requires a game initialized with `--demo`. For your own game add a unique ID, scene and fixture under `visual.cases` in `tools/validation.json`. This also registers a still for visual validation. The scene must implement `apply_capture(fixture: String) -> bool`. Set up the starting state there and reject unknown fixtures. Frame 0001 is captured after layout settles while paused. The runner then calls an optional `start_sequence() -> void` on the scene, resumes the tree and records each rendered frame at a fixed simulation rate. The Animation Lab starts playback through this hook. A fixture that disables its actor or waits for input may stay still. Supply a repeatable action in the hook and keep external input and real-time clocks out of the scenario.

Use a graphical session, 1–120 fps and a duration yielding 1–720 whole frames. Defaults are one second at 30 fps. Increase `--timeout` for slow renders. PNGs and a manifest with frame hashes, case and environment go into a fresh reports directory. Only the optional preview command needs FFmpeg. This measures simulated time, not device performance. Capture is silent and leaves approved stills untouched.

## Compare timing and use it in CI

Choose the same framing, event origin, frame count (at least two) and fps. Use directories from either command above. For example, to match the two-second demo capture:

```sh
reference=$(./game-dev video analyze "../reference clip.mp4" --start 12 --end 14 --fps 30)
result=$(./game-dev video compare --reference "$reference" --candidate "$sequence")
cat "$result/comparison.json"
```

The command verifies PNG hashes against each manifest. It resizes both sets to 160 × 90 with nearest sampling. Each activity value is the fraction of pixels changing by at least 24 in any RGB channel since the previous frame. Index zero of the array covers the transition from frame 0001 to 0002. Onset is the first frame with at least 0.1% changed pixels (zero-based frame index). Positive onset delta means the candidate starts later. Missing onset yields null. Activity MAE is the mean absolute difference of the two curves, from 0 to 1. Identical scores can hide different poses or opposite directions. Cuts, HUD changes and camera motion also count.

For a separate optional CI step, pass project-specific limits, for example:

```sh
./game-dev video compare --reference "$reference" --candidate "$sequence" \
  --max-onset-ms 50 --max-activity-mae 0.02
```

Use tolerances justified by a repeatable scenario. A requested onset check fails when either onset is missing. Exit 1 signals a failed check or processing error, 2 a missing dependency or invalid command syntax. Exit 0 without thresholds means the report was generated. Review `checks` and the images. These commands do not change the default eight gates or approve a baseline.

## Track actors and camera translation

For a controlled test, use a unique solid color per subject in both recordings. A stationary landmark can serve as the origin.

```sh
./game-dev video compare --reference "$reference" --candidate "$sequence" \
  --track player=00ff00 --track companion=ffff00 --anchor ff0000
```

The tracker averages pixels within ±20 per RGB channel on the 160 × 90 grid. Coordinates are fractions of width and height, positive right and down. Without an anchor the origin is the upper left. With one, `anchor_points` shows landmark movement on screen and actor positions are relative to that landmark. This compensates only for translation. Zoom, rotation, parallax, repeated colors, occlusion and small markers can invalidate the result. Inspect the samples. For ordinary footage without distinct colors, annotate landmarks manually and report uncertainty.

Each track includes points, speeds per second in normalized coordinates and mean speed over adjacent detected pairs. Missing observations are null. Trajectory RMSE is the root mean squared distance over mutually visible samples. Check coverage before interpreting a low error. These are screen measurements, not world units or an inference about pathfinding.

## Estimate audiovisual offset

```sh
sound=$(./game-dev video analyze "../reference clip.mp4" --start 12 --end 14 --fps 60 --audio)
cat "$sound/audio.json"
```

This requires a first audio track and at least two video samples. Listen to `audio.wav` (16 kHz mono) and verify that the sound belongs to the event. The detector marks the first 10 ms block at or above 1% full-scale RMS. Times are relative to the selected start. Positive `audio_minus_visual_ms` means sound starts later than detected visual activity. Silence or absent visual onset leaves the offset null. Music, encoder delay and ambient motion can dominate this estimate. For game audio use a separate synchronized recording with sound. The silent Godot sequence cannot verify audio.
