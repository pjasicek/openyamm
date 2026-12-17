# Codex brief: HD retexture masters for the Brute and Raider Goblin (796-797) (`rob_brute_goblin`)

Lane L1 of `level_generation/creatures/rise_of_baa/ORCHESTRATOR.md` (kind R, a retexture: a NEW PAINT on an existing
3D model's exact geometry). Procedure: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_brute_goblin_claude/references_hd/` (and its `tier_b/`). Do
not edit any other file, do not run builds, do not call Meshy.

## Base (the shape authority)

- Installed model: `assets_source/worlds/mm7/models/mm7_m246.glb`, sha256 `1b905907836f67de06091bc9ea5a156aca7c0a6a6067fe469be7a7088eaa861f`. It equals
  `level_generation/creatures/mm7_m246_lodrepair_claude/export/mm7_m246.glb` (sha256 match, 2026-12-10).
- Base masters: `level_generation/creatures/mm7_m246_claude/references_hd/` `00_three_quarter.png` … `04_right.png` (sha256 00 `98bd4c57`, 01 `4a0d80ae`, 02 `a094f7f9`, 03 `4ae38e82`, 04 `0b71e739`).
  The installed original (kept by the user; equal to `mm7_m246_rework_codex/work/before_rework/`) is the LOD repair of the `mm7_m246_claude` mesh.
- The base: a green goblin warrior: a gold crested helmet over red hair, a blue scale vest with gold trim, a spiked gold pauldron, gold-trimmed bracers, blue scale trousers, spiked gold greaves, brown boots.
- **The base masters are "the exact body, pose and silhouette: keep; repaint only".** Each new master is an EDIT of
  the base master of the same view: same canvas (1024 x 1536), same scale, same position, same pose, every outline
  pixel kept (head, hair, collar, shoulders, sleeves, hands, belt, hem, legs, feet). Only the surfaces change. The
  masters are projected as paint onto that mesh, so paint outside the outline or an outline moved by 20 px paints the
  wrong place.

## Tiers

| Tier | Monster | Maestro set | Folder |
|---|---|---|---|
| A | Brute Goblin (796) | `xm1073` | `references_hd/` |
| B | Raider Goblin (797) | `xm1074` | `references_hd/tier_b/` |

A and B differ in outfit (B a bronze helmet, bronze pauldrons and crossed chest straps): two master sets on the same mesh. The spiked flail is a prop: not drawn.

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

Both tiers: grey-GREEN skin (Maestro's dull olive-grey green, not bright green), tusks, long greasy
BLACK hair (the red hair area); ragged BROWN leather trousers with straps (the blue scale trousers); the greaves
brown leather leg wraps; the boots painted as bare grey-green FEET with toes; bracers brown leather wraps.

Tier A, Brute (`xm1073`): no helmet: the helmet area becomes the top of his head with the long black hair; the vest
becomes his BARE muscular grey-green torso; the pauldron a ragged brown leather shoulder pad.

Tier B, Raider (`xm1074`): a bronze-gold HELMET with a studded crest; bronze-gold PAULDRONS; the vest his bare torso
crossed by two brown leather STRAPS with a round bronze buckle on the chest.

Do NOT: change any outline of the base image (except where the mapping says so); draw a weapon, shield, staff or held
object; open or close the hands differently from the base; add capes, pouches, armour pieces or hair that the
mapping does not list; keep any of the base's old colours or emblems; paint scale, pebble or reptile texture on skin;
crop the head or feet.

Checks per image (re-run before selecting): the silhouette matches the same-named base master (overlay at the same
scale); the tier's colours, emblems and materials as the mapping; true transparent background; 1024 x 1536; for RUN 2,
the same paint as the selected tier 00, and the side views facing the stated direction.
