# Visual memory by asset family

Keep the game's existing art guide and review system. For new work, use one game-owned family record under `docs/art/` and link to it from the design entry point. Keep source records, references and prompts outside production exports. Keep an accessible copy of the actual approved input where authorized. A hash can identify a missing file but cannot recover it.

## Before editing

Find the approved direction, family and specific parent version. Verify its source digest against the reviewed bytes. Compare palette, silhouette, geometry, proportions, canvas, margins, pivot and timing as applicable. List exactly what can change. If the parent is stale, rejected or missing, preserve the current asset and describe what is needed. A study may proceed separately when requested. An older experiment never silently becomes the parent.

Record the exact submitted prompt for each generation or edit, including negative constraints. For manual work record the brief and process. Include input references, permissions, tool, exposed model, settings, seed, intended dimensions and transparency. Mark unknown values explicitly. Keep sensitive instructions private. When the exact prompt cannot be shared, link the authorized record and flag incomplete reproducibility. Never fabricate missing text.

## After each attempt

Append a distinct version with source location, SHA-256, post-processing, runtime derivatives, status, reason and evidence. Keep rejected directions and their reasons. Identify the parent and its digest at edit time. Inspect the result beside the approved reference at actual game scale and across relevant states. Update only the selected entry when explicitly approved. Approval of a family, a particular file, its runtime integration and a screenshot are separate decisions.

## Optional machine check

In a toolkit game, add this property to a registered asset in `playgrounds/catalog.json` after the selected version is ready for review.

```json
"art_record": {"path": "res://docs/art/robot.json", "version": "tired"}
```

The example below illustrates a manual parent and a generated variant. Replace example paths and digest labels with real project values. Keep the approved selection while the new version is pending.

```json
{
  "direction": "Workshop v1",
  "invariants": ["Two antennae", "Bottom center pivot"],
  "compare": ["Check the antenna count and ground contact at 32 px"],
  "versions": {
    "idle": {
      "method": "manual", "brief": "Draw a round chassis with two antennae.",
      "source": "res://docs/art/robot-idle.png", "sha256": "<idle digest>",
      "status": "approved", "review": "Link to owner decision"
    },
    "tired": {
      "parent": "idle", "parent_sha256": "<idle digest>",
      "method": "generated", "prompt": "Lower only the eyelids. Preserve the chassis and both antennae.",
      "source": "res://docs/art/robot-tired.png", "sha256": "<candidate digest>",
      "status": "candidate", "tool": "Record actual tool", "seed": "unknown"
    }
  }
}
```

Run `./game-dev review`. The selected version and each ancestor must be approved and match their recorded source hashes. A generated entry needs a prompt and a manual one needs a brief. Unselected experiments are allowed. Missing or changed inputs and cycles require review. Malformed structures and out-of-project paths can fail validation. The separate runtime review still binds approval to the asset bytes. These checks cannot decide resemblance, authorship, rights or artistic quality.
