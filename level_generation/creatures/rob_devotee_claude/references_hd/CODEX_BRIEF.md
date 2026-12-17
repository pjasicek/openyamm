# Codex brief: HD retexture masters for the Devotee and Worshipper of Baa (686-688) (`rob_devotee`)

Lane L1 of `level_generation/creatures/rise_of_baa/ORCHESTRATOR.md` (kind R, a retexture: a NEW PAINT on an existing
3D model's exact geometry). Procedure: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_devotee_claude/references_hd/`. Do
not edit any other file, do not run builds, do not call Meshy.

## Base (the shape authority)

- Installed model: `assets_source/worlds/mm6/models/mm6_sor1.glb`, sha256 `20d59f4ea0a20e91547840020ec13ad98e392abb6217f85e05b1f01e5fe556fc`. It equals
  `level_generation/creatures/mm6_sor1_followup2_claude/export/mm6_sor1.glb` (sha256 match, 2026-12-10).
- Base masters: `level_generation/creatures/mm6_sor1_codex/references_hd/` `00_three_quarter.png` … `04_right.png` (sha256 00 `09391634`, 01 `429ad1ba`, 02 `a50640d0`, 03 `34022627`, 04 `a5ef5ae3`).
  `mm6_sor1_followup2_claude` (the export) is a follow-up of the mesh built from the `mm6_sor1_codex` masters (ORCHESTRATOR.md §5 names them).
- The base: a bearded sorcerer: a tall stand-up collar, gold shoulder points, a long purple robe to the floor with a red-and-gold front band, a gold belt of round discs, wide sleeves to the wrists with gold bracers, brown shoes.
- **The base masters are "the exact body, pose and silhouette: keep; repaint only".** Each new master is an EDIT of
  the base master of the same view: same canvas (1024 x 1536), same scale, same position, same pose, every outline
  pixel kept (head, hair, collar, shoulders, sleeves, hands, belt, hem, legs, feet). Only the surfaces change. The
  masters are projected as paint onto that mesh, so paint outside the outline or an outline moved by 20 px paints the
  wrong place.

## Tiers

| Tier | Monster | Maestro set | Folder |
|---|---|---|---|
| A | Devotee of Baa (686) | `xm1019` | `references_hd/` |

Devotee (686) and Worshipper (687, 688) all use `xm1019` with a tint: colour-only tiers, one master set (ramps later).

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

- Head: Maestro's man: BALD, very dark brown skin, no beard: paint the base's hair and beard areas as
  his dark skin (the outline stays; the beard area becomes a dark-skinned jaw and neck).
- The collar and shoulder points: the robe's turquoise cloth.
- The robe: a long shiny TURQUOISE / cyan robe (mottled satin), with a large GOLD ANKH on the chest and another on the
  back; along the bottom of the robe, painted orange-yellow FLAMES rising from the hem to about knee height, all
  around; the red-and-gold front band becomes plain turquoise.
- The belt of discs: a white-silver sash belt with an orange-red SUN medallion at the front.
- Sleeves: turquoise; the bracers and hands: his dark skin.
- Shoes: dark brown sandals or shoes.

Do NOT: change any outline of the base image (except where the mapping says so); draw a weapon, shield, staff or held
object; open or close the hands differently from the base; add capes, pouches, armour pieces or hair that the
mapping does not list; keep any of the base's old colours or emblems; paint scale, pebble or reptile texture on skin;
crop the head or feet.

Checks per image (re-run before selecting): the silhouette matches the same-named base master (overlay at the same
scale); the tier's colours, emblems and materials as the mapping; true transparent background; 1024 x 1536; for RUN 2,
the same paint as the selected tier 00, and the side views facing the stated direction.
