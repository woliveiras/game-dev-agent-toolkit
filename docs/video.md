# Video references for Godot

Run commands from the generated game root. Keep original media outside the project. Use local footage you have permission to study. Install FFmpeg and FFprobe on PATH or set FFMPEG_BIN and FFPROBE_BIN to their executables. These optional tools run during development only.

## Inspect and sample

```sh
./game-dev video inspect "../reference clip.mp4"
analysis=$(./game-dev video analyze "../reference clip.mp4" --start 12 --end 18 --fps 24)
cat "$analysis/source.json"
```

Inspect reads the first video stream excluding cover art, reports encoded dimensions, average frame rate as a fraction, duration in seconds when available, audio presence and the source SHA-256. Analysis prints a fresh directory under `.game-dev/reports/video/`. Open `contact-sheet.png` left to right, then top to bottom. Match tiles to `sheet_seconds`. Unused tiles are blank. Inspect individual PNGs for transitions. Frame 0001 represents the start, frame N the start plus (N − 1) / fps. The end is exclusive.

Use 1–120 samples per second (default 12), up to 720 samples per run. Split longer clips. Sampling fits images inside 640 × 360 and can repeat or drop frames. These are sample times, not original presentation timestamps. Verify important events in the original at normal speed. Record cuts, slow motion, missing scale and uncertainty before inferring gameplay timing. If a clip ends early or its duration is unknown, provide an explicit shorter interval. Only use a completed report from a successful command.
