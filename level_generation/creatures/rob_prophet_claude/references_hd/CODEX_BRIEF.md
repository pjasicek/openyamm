# Codex brief: HD retexture masters for the Prophet of Baa (693, 696-699) (`rob_prophet`)

Lane L1 of `level_generation/creatures/rise_of_baa/ORCHESTRATOR.md` (kind R, a retexture: a NEW PAINT on an existing
3D model's exact geometry). Procedure: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_prophet_claude/references_hd/`. Do
not edit any other file, do not run builds, do not call Meshy.

## Base (the shape authority)

- Installed model: `assets_source/worlds/mm7/models/mm7_m174.glb`, sha256 `bc711aad4422d465afb4006e78d9e76976809c546a65cd0e3881e25d163c3a9e`. It equals
  `level_generation/creatures/mm7_m174_followup2_claude/export/mm7_m174.glb` (sha256 match, 2026-12-10).
- Base masters: `level_generation/creatures/mm7_m174_claude/references_hd/` `00_three_quarter.png` … `04_right.png` (sha256 00 `59b7d528`, 01 `cedf0cf9`, 02 `83d5a3af`, 03 `83470046`, 04 `77c7c7cf`).
  `mm7_m174_followup2_claude` (the export) follows the mesh built from the `mm7_m174_claude` masters.
- The base: a sun priest: a gold sun-ray crown and gold face mask, a red stand-up collar, a gold wavy-pattern shoulder cape to the elbows, a long red striped robe to the floor, a green-and-gold stole hanging down the front, gold bracers, bare hands.
- **The base masters are "the exact body, pose and silhouette: keep; repaint only".** Each new master is an EDIT of
  the base master of the same view: same canvas (1024 x 1536), same scale, same position, same pose, every outline
  pixel kept (head, hair, collar, shoulders, sleeves, hands, belt, hem, legs, feet). Only the surfaces change. The
  masters are projected as paint onto that mesh, so paint outside the outline or an outline moved by 20 px paints the
  wrong place.

## Tiers

| Tier | Monster | Maestro set | Folder |
|---|---|---|---|
| A | Prophet of Baa (693, 696-699) | `xm1021` | `references_hd/` |

All Prophet rows use `xm1021`: one master set. The halo replaces the base's sun crown: the crown is cut from the mesh in production and the halo is a separate attachment (ORCHESTRATOR.md §5).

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
empty area (palette index 0) is background. **Outfit, colours, face and materials authority** (not shape: his figure
has another pose and cut and may hold a weapon). In view 0 he faces the camera, so HIS right hand is on the IMAGE
LEFT; views 1-3 turn his RIGHT side toward the camera.

RUN 2 (tier X): 1.-4. the base masters `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png` (each the image to
edit for the same-named output: keep every outline pixel; repaint only); 5. the selected tier `00_three_quarter.png`
(paint authority); 6. the tier's `standing_views.png`.

## Deliverables per tier (transparent background, 1024 x 1536 portrait, unresized returns)

`00_three_quarter.png`, `01_front.png` (his RIGHT hand on the IMAGE LEFT), `02_back.png`, `03_left.png` (his LEFT side,
facing IMAGE LEFT), `04_right.png` (his RIGHT side, facing IMAGE RIGHT): the same views as the base masters of the same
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

- Head: NO sun crown and NO mask: Maestro's young man's face, short curly reddish-blond hair with a
  green LAUREL wreath. The crown's rays are not drawn (this is the one allowed outline change: they are removed from
  the mesh); behind the head draw Maestro's HALO, a thin gold-red ring disc with a patterned centre, as in his frames
  (a separate attachment; in the side views it is seen edge-on, in the back view it covers the back of the head).
- The collar: orange-gold cloth.
- The gold shoulder cape: a shaggy golden-YELLOW feathered mantle with darker gold-brown feather tips (Maestro), same
  outline.
- The robe: long ORANGE-GOLD satin with a red star/flower pattern all over.
- The stole: a long golden-yellow sash hanging down the front.
- Bracers and hands: skin; sleeves (if visible) the robe's orange-gold.

Do NOT: change any outline of the base image (except where the mapping says so); draw a weapon, shield, staff or held
object; open or close the hands differently from the base; add capes, pouches, armour pieces or hair that the
mapping does not list; keep any of the base's old colours or emblems; paint scale, pebble or reptile texture on skin;
crop the head or feet.

Checks per image (re-run before selecting): the silhouette matches the same-named base master (overlay at the same
scale); the tier's colours, emblems and materials as the mapping; true transparent background; 1024 x 1536; for RUN 2,
the same paint as the selected tier 00, and the side views facing the stated direction.
