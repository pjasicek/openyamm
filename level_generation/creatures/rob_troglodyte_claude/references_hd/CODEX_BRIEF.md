# Codex brief: HD retexture masters for the Troglodyte, Infernal and Plague Troglodyte (730-732) (`rob_troglodyte`)

Lane L1 of `level_generation/creatures/rise_of_baa/ORCHESTRATOR.md` (kind R, a retexture: a NEW PAINT on an existing
3D model's exact geometry). Procedure: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_troglodyte_claude/references_hd/` (and its `tier_b/`) (and its `tier_c/`). Do
not edit any other file, do not run builds, do not call Meshy.

## Base (the shape authority)

- Installed model: `assets_source/worlds/mm9/models/mm9_troglodyte.glb`, sha256 `4ae3a06c7e033d3e74a5d55e5adde91a8afbaabe7ed885d55aed698e8e46e637`. It equals
  `level_generation/creatures/lod_repair_claude/export/mm9_troglodyte.glb` (sha256 match, 2026-12-10).
- Base masters: `level_generation/creatures/rob_troglodyte_claude/references_hd/base_masters/` `00_three_quarter.png` … `04_right.png` (sha256 00 `efc3b00e`, 01 `82d00648`, 02 `72d33aa8`, 03 `f76f0e13`, 04 `4ebda2b8`).
  The base masters are `mm9_troglodyte_claude`'s `*_clean.png` set (the one its Meshy jobs used), copied under the standard names into `base_masters/`.
- The base: a frog-like troglodyte: olive-green skin with dark spots and a fine scale pattern, a cream belly, red eyes, a wide mouth with teeth, long clawed hands and feet.
- **The base masters are "the exact body, pose and silhouette: keep; repaint only".** Each new master is an EDIT of
  the base master of the same view: same canvas (1024 x 1536 portrait), same scale, same position, same pose, every outline
  pixel kept (head, hair, collar, shoulders, sleeves, hands, belt, hem, legs, feet). Only the surfaces change. The
  masters are projected as paint onto that mesh, so paint outside the outline or an outline moved by 20 px paints the
  wrong place.

## Tiers

| Tier | Monster | Maestro set | Folder |
|---|---|---|---|
| A | Troglodyte of Baa (730) | `xm1214` | `references_hd/` |
| B | Infernal Troglodyte (731) | `xm1215` | `references_hd/tier_b/` |
| C | Plague Troglodyte (732) | `xm1216` | `references_hd/tier_c/` |

The three sets differ in pattern (A glossy green with orange-red hands and feet; B green with light stripes; C yellow, purple and cyan with a loincloth): three master sets on the same mesh. B's and C's back spikes lie outside the base outline: separate parts, not drawn. The spears are props.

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

All tiers: smooth glossy amphibian skin (no dark spots, no scale net), white teeth, the same eyes.

Tier A, Troglodyte of Baa (`xm1214`): bright GLOSSY GREEN, darker green on the back and head top, lighter yellow-green
belly and throat; hands and feet ORANGE-RED.

Tier B, Infernal Troglodyte (`xm1215`): green with LIGHT GREEN stripes across the back and down the spine; brownish
olive hands and feet.

Tier C, Plague Troglodyte (`xm1216`): the head top and back YELLOW with a PURPLE band below it; the body and limbs
CYAN-blue; hands and feet GREEN; a dark red-brown loincloth painted on the hips.

Do NOT: change any outline of the base image (except where the mapping says so); draw a weapon, shield, staff or held
object; open or close the hands differently from the base; add capes, pouches, armour pieces or hair that the
mapping does not list; keep any of the base's old colours or emblems; paint scale, pebble or reptile texture on skin;
crop the head or feet.

Checks per image (re-run before selecting): the silhouette matches the same-named base master (overlay at the same
scale); the tier's colours, emblems and materials as the mapping; true transparent background; 1024 x 1536; for RUN 2,
the same paint as the selected tier 00, and the side views facing the stated direction.
