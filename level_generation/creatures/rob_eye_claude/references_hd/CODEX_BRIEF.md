# Codex brief: HD retexture masters for the Rotting, Plague and Eye of Baa (763-765) (`rob_eye`)

Lane L1 of `level_generation/creatures/rise_of_baa/ORCHESTRATOR.md` (kind V, a variant: the base's body and pose with new parts; a NEW PAINT for the body and the parts). Procedure: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_eye_claude/references_hd/` (and its `tier_c/`). Do
not edit any other file, do not run builds, do not call Meshy.

## Base (the shape authority)

- Installed model: `assets_source/worlds/mm9/models/mm9_eye.glb`, sha256 `6498471c0f1633691b2e29fa1d6eba342ae296becf09556bff69653ffd1c6be7`. It equals
  `level_generation/creatures/lod_repair_claude/export/mm9_eye.glb` (sha256 match, 2026-12-10).
- Base masters: `level_generation/creatures/mm9_eye_claude/references_hd/` `00_three_quarter.png` … `04_right.png` (sha256 00 `56ba85a4`, 01 `ad216e67`, 02 `ac3eccfd`, 03 `50dd4d0c`, 04 `97be94a0`).
  The export is the LOD repair of the `mm9_eye_claude` mesh.
- The base: a floating eye tyrant: a round brown leathery head with a large central eye, a fanged mouth, six eyestalks with small eyes, and many thin jointed spider legs with pointed tips hanging below.
- **The base masters are "the exact body, pose and silhouette: keep; repaint only".** Each new master is an EDIT of
  the base master of the same view: same canvas (1024 x 1536 portrait), same scale, same position, same pose, every outline
  pixel kept (head, hair, collar, shoulders, sleeves, hands, belt, hem, legs, feet). Only the surfaces change. The
  masters are projected as paint onto that mesh, so paint outside the outline or an outline moved by 20 px paints the
  wrong place.

## New parts (kind V)

- **Tentacles** (drawn in place): the thin spider legs become EIGHT thick fleshy TENTACLES hanging from
  under the head (each as thick as the eye at the root, tapering to a blunt curled tip), the outer two on each side
  curving outward and up at the tips, the inner four hanging nearly straight down to about the same length as the base
  legs. Smooth flesh, faint wrinkles, no suckers.
- **Head** (keep the outline): a WRINKLED BRAIN-like dome (deep folds over the top and back), the one central eye and
  the fanged mouth below it.
- **Eyestalks**: tier A NONE (the head is plain where they stood); tier C keeps the base's six stalks and their
  outline, each ending in a small eye.

## Tiers

| Tier | Monster | Maestro set | Folder |
|---|---|---|---|
| A | Rotting Eye (763) | `xm1013` | `references_hd/` |
| C | Eye of Baa (765) | `xm1015` | `references_hd/tier_c/` |

The three sets differ in eyestalks (A none, B four, C seven) and colour (A pink flesh, B orange, C red-pink with violet and yellow tips): master sets for A (no stalks) and C (the base's six stalks kept); B (`xm1014`, Plague Eye) is C's paint with an orange ramp, showing all six stalks (Maestro has four), a difference from Maestro. The variant replaces the base's thin spider legs by eight thick hanging tentacles on a chain rig (ORCHESTRATOR.md §5); A hides the stalks.

## Runs

- **RUN 1 (per tier)**: ONLY that tier's `00_three_quarter.png`, an edit of the base `00_three_quarter.png`. Stop
  after it, with the records.
- **RUN 2 (per tier, after Claude's gate)**: `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png`, each an
  edit of the base master of the same name, with the selected tier 00 as the paint authority.
- At most ONE corrective regeneration per view. Before selecting, compare each draft's alpha mask with the base
  master of that view at the same canvas: Claude's gate (`rise_of_baa/scripts/outline_fit.py`) needs an alpha IoU of
  at least 0.95 for 01-04 (after at most one uniform scale and offset); pick the closer draft.
- Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha (Claude zeroes
  the RGB under alpha 0 afterwards).

## Inputs

RUN 1 (tier X): 1. the base `00_three_quarter.png` (**the image to edit: keep every outline pixel; repaint only**);
2. the tier's `level_generation/creatures/rise_of_baa/native/<set>/standing_views.png`: Maestro's ORIGINAL five-view
sheet, left to right view 0 front, 1 front three-quarter, 2 side, 3 rear three-quarter, 4 back. Transparent PNG: the
empty area (palette index 0) is background. **Outfit, colours, face and materials authority** (not shape: the figure
has another pose and cut and may hold a weapon). In view 0 the figure faces the camera, so ITS right hand is on the IMAGE
LEFT; views 1-3 turn its RIGHT side toward the camera.

RUN 2 (tier X): 1.-4. the base masters `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png` (each the image to
edit for the same-named output: keep every outline pixel; repaint only); 5. the selected tier `00_three_quarter.png`
(paint authority); 6. the tier's `standing_views.png`.

## Deliverables per tier (transparent background, 1024 x 1536 portrait, unresized returns)

`00_three_quarter.png`, `01_front.png` (the figure's RIGHT hand on the IMAGE LEFT), `02_back.png`, `03_left.png` (its LEFT side,
facing IMAGE LEFT), `04_right.png` (its RIGHT side, facing IMAGE RIGHT): the same views as the base masters of the same
names. Also `generation_runs.json` in the tier folder (id, prompt, inputs with sha256, output path, selected flag,
reason, alpha IoU against the base, superseded runs) and, after RUN 2, a `selected_views_review.png` contact sheet.
Raw drafts in `raw/` of the tier folder.

## Prompt content (adapt per view and tier)

TASK CONTEXT: FANTASY-GAME ASSET RESTORATION. Repaint an existing 3D game character's reference image so that its
outfit takes the colours, patterns and materials of an existing game unit (the supplied original low-resolution
sprites), as a texture reference for that SAME 3D model. Keep every outline of the base image exactly: same body, same
pose, same proportions, same head, collar, sleeves, hem, legs and feet shapes. Only the surfaces change. Transparent
background, no floor, no shadow, no text, even soft neutral studio light (no dark vignette, no coloured glow),
semi-realistic game materials with sharp fine detail.

Mapping of the base's parts to the new outfit:

Tier A, Rotting Eye (`xm1013`): pale PINKISH flesh, brain folds a darker pink-brown; the central eye
pale grey with a dark pupil; the mouth dark with yellowed teeth; the tentacles pale pink-flesh.

Tier C, Eye of Baa (`xm1015`): RED-PINK flesh with darker red brain folds; the central eye MAGENTA-violet with a dark
pupil; the eyestalks pink with grey-white eyes; the tentacles red-pink fading to VIOLET at the curls and YELLOW at the
very tips.

Do NOT: change any outline of the base image (except where the mapping says so); draw a weapon, shield, staff or held
object; open or close the hands differently from the base; add capes, pouches, armour pieces or hair that the
mapping does not list; keep any of the base's old colours or emblems; paint scale, pebble or reptile texture on skin;
crop the head or feet.

Checks per image (re-run before selecting): the silhouette matches the same-named base master (overlay at the same
scale); the tier's colours, emblems and materials as the mapping; true transparent background; 1024 x 1536 portrait; for RUN 2,
the same paint as the selected tier 00, and the side views facing the stated direction.
