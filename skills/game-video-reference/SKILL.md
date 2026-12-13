---
name: game-video-reference
description: Analyze gameplay video, translate a reference clip into original Godot behavior, or compare recorded motion, camera, animation, UI transitions, effects or sound timing with a rendered game sequence. Use for footage-based tasks, not routine still-image validation.
---

# Game video reference

Choose the requested scope. Analysis and comparison leave production and approved baselines unchanged. Implement only when requested. Follow the game's direction, simulation boundaries and ownership rules.

## Analyze

1. Identify the question, source, permission, time window and event origin. Record unknowns. Keep source footage outside production and avoid external uploads. If the clip is inaccessible, request a usable local excerpt. Never invent frames or timestamps.
2. In an equipped game run `./game-dev video inspect FILE` and `./game-dev video analyze FILE --start S --end E --fps N` (seconds, exclusive end). Use `--audio` only for sound tasks with audio. Read [the command guide](references/video.md) for limits and interpretation. If commands are unavailable, use an available local decoder or supplied timestamped evidence and disclose missing measurements.
3. Inspect the contact sheet and adjacent frames around each transition. Use original playback for rhythm and sound when available. Record observed states separately from measurements with units, uncertainty and evidence paths. Label inferred causes and alternatives. A recording alone does not establish hidden rules, input time or world scale.
4. Deliver the requested format. Otherwise write observations and a short behavior specification beside the report. Include event order, ranges, failure cases and what remains for human review.

## Implement

Turn selected principles into observable criteria for an original implementation. Respect the project's tests and existing resources. Use game-asset-development for presentation work when available. Exercise the actual resource in an isolated scenario, then its production consumer. Keep extracted frames and audio out of game assets. Preserve existing tolerances and obtain explicit approval before any baseline promotion.

## Compare

Align event origins, framing, fps and sample counts. Use `./game-dev capture-sequence --case ID --duration S --fps N` for a registered moving scenario. Compare the returned directories with `./game-dev video compare --reference DIR --candidate DIR`. Inspect the frames as well as comparison.json. Use distinct markers only where visible. Report missing tracks, cuts and offsets. A static fixture, a headless test or an empty checks object cannot establish a motion match. For an authorized repair, retest the same scenario after the change and preserve both results. Stop when criteria are met or further progress requires missing evidence or a design decision.
