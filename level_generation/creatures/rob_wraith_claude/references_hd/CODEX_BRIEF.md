# Codex brief: HD retexture masters for the Plague Wight, Fester and Tormented Wraith (769-771) (`rob_wraith`)

Lane L1 of `level_generation/creatures/rise_of_baa/ORCHESTRATOR.md` (kind R, a retexture: a NEW PAINT on an existing
3D model's exact geometry). Procedure: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_wraith_claude/references_hd/` (and its `tier_b/`) (and its `tier_c/`). Do
not edit any other file, do not run builds, do not call Meshy.

## Base (the shape authority)

- Installed model: `assets_source/worlds/mm7/models/mm7_m430.glb`, sha256 `3469c45eb134623cfec3c47bc0fb8ca88d486a2af37d7e98463d69bbe0de4aba`. It equals
  `level_generation/creatures/mm7_m430_animfix_claude/export/mm7_m430.glb` (sha256 match, 2026-12-10).
- Base masters: `level_generation/creatures/mm7_m430_claude/references_hd/` `00_three_quarter.png` … `04_right.png` (sha256 00 `5bc9f461`, 01 `a7fc32f8`, 02 `73d17c89`, 03 `435f9a49`, 04 `53b09de9`).
  The export (anim fix) keeps the mesh built from the `mm7_m430_claude` masters.
- The base: a skeletal undead: a skull face, long white hair down the back, a brown ragged robe with a rope belt, holes and tatters, bony hands.
- **The base masters are "the exact body, pose and silhouette: keep; repaint only".** Each new master is an EDIT of
  the base master of the same view: same canvas (1024 x 1536 portrait), same scale, same position, same pose, every outline
  pixel kept (head, hair, collar, shoulders, sleeves, hands, belt, hem, legs, feet). Only the surfaces change. The
  masters are projected as paint onto that mesh, so paint outside the outline or an outline moved by 20 px paints the
  wrong place.

## Tiers

| Tier | Monster | Maestro set | Folder |
|---|---|---|---|
| A | Plague Wight (769) | `xm1223` | `references_hd/` |
| B | Fester (770) | `xm1224` | `references_hd/tier_b/` |
| C | Tormented Wraith (771) | `xm1225` | `references_hd/tier_c/` |

The three sets differ in pattern (A dark green robe; B a blue-violet checked satin robe; C grey wool with brown sleeves and a crown): three master sets on the same mesh. C's crown spikes lie above the head outline: only its band is painted, the spikes are a separate part, not drawn. The daggers are props.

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

All tiers: a rotting dark face (dark brown-grey dried skin over the skull), bony hands; the robe keeps
its ragged hem and holes.

Tier A, Plague Wight (`xm1223`): long WHITE hair; the robe dark GREEN wool; a dark opening at the chest showing ribs;
the rope belt dark green.

Tier B, Fester (`xm1224`): BALD: the hair area painted as a high PURPLE collar and hood lining at the back; glowing
white eyes; the robe BLUE-VIOLET satin with a checked pattern and a sheen.

Tier C, Tormented Wraith (`xm1225`): long WHITE hair under a silver spiked CROWN band (the band only); glowing RED
eyes; the robe GREY wool with wide BROWN sleeves and a brown hem band.

Do NOT: change any outline of the base image (except where the mapping says so); draw a weapon, shield, staff or held
object; open or close the hands differently from the base; add capes, pouches, armour pieces or hair that the
mapping does not list; keep any of the base's old colours or emblems; paint scale, pebble or reptile texture on skin;
crop the head or feet.

Checks per image (re-run before selecting): the silhouette matches the same-named base master (overlay at the same
scale); the tier's colours, emblems and materials as the mapping; true transparent background; 1024 x 1536; for RUN 2,
the same paint as the selected tier 00, and the side views facing the stated direction.
