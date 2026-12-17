# Codex brief: HD retexture masters for the Outlaw, Cutthroat and Master Assassin (736-738) (`rob_outlaw`)

Lane L1 of `level_generation/creatures/rise_of_baa/ORCHESTRATOR.md` (kind R, a retexture: a NEW PAINT on an existing
3D model's exact geometry). Procedure: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_outlaw_claude/references_hd/` (and its `tier_b/`) (and its `tier_c/`). Do
not edit any other file, do not run builds, do not call Meshy.

## Base (the shape authority)

- Installed model: `assets_source/worlds/mm6/models/mm6_thf.glb`, sha256 `5031254aab785db92099e52d1a0534077300c49f2210a61bf9e5da8baf1ec1d8`. It equals
  `level_generation/creatures/lod_repair_claude/export/mm6_thf.glb` (sha256 match, 2026-12-10).
- Base masters: `level_generation/creatures/mm6_thf_rebuild_claude/references_hd/` `00_three_quarter.png` … `04_right.png` (sha256 00 `caeac4c2`, 01 `5bba2fd1`, 02 `460df3fc`, 03 `0c4f53ac`, 04 `c64ec46b`).
  The export is the LOD repair of the MM9-rig rebuild (`mm6_thf_rebuild_claude`), which reused the old project's gated masters (its README).
- The base: a hooded thief: a green hooded cloak with dark star patterns over the shoulders and back to the ankles, a man's face with a goatee, a studded leather vest with a pouch, green shirt sleeves, leather bracers, black leggings, brown boots.
- **The base masters are "the exact body, pose and silhouette: keep; repaint only".** Each new master is an EDIT of
  the base master of the same view: same canvas (1024 x 1536 portrait), same scale, same position, same pose, every outline
  pixel kept (head, hair, collar, shoulders, sleeves, hands, belt, hem, legs, feet). Only the surfaces change. The
  masters are projected as paint onto that mesh, so paint outside the outline or an outline moved by 20 px paints the
  wrong place.

## Tiers

| Tier | Monster | Maestro set | Folder |
|---|---|---|---|
| A | Outlaw (736) | `xm1208` | `references_hd/` |
| B | Cutthroat (737) | `xm1209` | `references_hd/tier_b/` |
| C | Master Assassin (738) | `xm1210` | `references_hd/tier_c/` |

The three sets differ in outfit (A sleeveless leather vest; B studded leather over mail, purple leggings; C all black): three master sets on the same mesh. The base wears a hooded cloak in every view, and only Maestro's tier C has one: tiers A and B keep the base's cloak (it is mesh), painted plain and dark so it reads as a travel cloak (coordinator, 2026-12-10), a difference from Maestro. The daggers are props.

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

All tiers: the hood keeps its shape; the face under it COVERED by a black cloth mask over the nose and
mouth (only the eyes show); no star patterns anywhere.

Tier A, Outlaw (`xm1208`): the hood dark CHARCOAL; the cloak plain dark charcoal-grey wool travel cloak; the vest a
dark grey leather vest with a black belt; the sleeves BARE muscular tanned arms; bracers dark leather; leggings glossy
BLACK; boots brown leather with cuffs.

Tier B, Cutthroat (`xm1209`): the hood light GREY; the cloak plain dark grey-brown wool travel cloak; the vest a brown
STUDDED leather jerkin crossed by black straps, over a grey-blue mail tunic; the sleeves grey-blue mail; bracers
leather; leggings glossy PURPLE; boots brown leather.

Tier C, Master Assassin (`xm1210`): the hood and the cloak BLACK; the eyes a faint glow under the hood; the body BLACK
leather armour (moulded chest, belts); sleeves and gloves black; leggings black; boots black.

Do NOT: change any outline of the base image (except where the mapping says so); draw a weapon, shield, staff or held
object; open or close the hands differently from the base; add capes, pouches, armour pieces or hair that the
mapping does not list; keep any of the base's old colours or emblems; paint scale, pebble or reptile texture on skin;
crop the head or feet.

Checks per image (re-run before selecting): the silhouette matches the same-named base master (overlay at the same
scale); the tier's colours, emblems and materials as the mapping; true transparent background; 1024 x 1536; for RUN 2,
the same paint as the selected tier 00, and the side views facing the stated direction.
