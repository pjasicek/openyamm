# Codex brief: HD retexture masters for the Plague, Carrion and Evil Harpy (787-789) (`rob_harpy`, T → R, 2026-12-12)

Lane M1 of `level_generation/creatures/rise_of_baa/lanes/T2R_PLAN_20261212.md` (kind R, a retexture: a NEW PAINT on the
base's exact mesh, one paint per tier). Procedure: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_harpy_claude/references_hd/` (tier A) and
its `tier_b/`, `tier_c/` folders. Do not edit any other file, do not run builds, do not call Meshy.

## Base (the shape authority)

- Installed model: `assets_source/worlds/mm7/models/mm7_m262.glb`, sha256
  `80b9800e90f3740db98f765a5488b9cb828bdce036f5e606b7ba01a6157cf591`. It equals
  `level_generation/creatures/mm7_m262_animfix_claude/export/mm7_m262.glb` (a clip fix of the `mm7_m262_claude` mesh;
  `rise_of_baa/work_m1/match_bases.txt`). Its mesh and paint came from these masters
  (`mm7_m262_claude/creature_3d_progress.json`).
- Base masters: `level_generation/creatures/mm7_m262_claude/references_hd/` `00_three_quarter.png` … `04_right.png`
  (sha256 00 `4265c0b8`, 01 `5fb51684`, 02 `bd43c1a3`, 03 `bec59618`, 04 `9ecb5e0f`), 1536 x 1024 landscape.
- The base: a harpy, a muscular woman's torso and arms with long silver-white braided hair down the back, a steel
  bra with gold trim, teal bracers, a white loincloth, thighs covered in brown scale-like feathers, orange scaly bird
  legs with four black talons, a fan of tail feathers at the back, two large spread wings (teal flight feathers, brown
  coverts).
- **The base masters are "the exact body, pose and silhouette: keep; repaint only".** Each new master is an EDIT of
  the base master of the same view: same canvas (1536 x 1024 landscape), same scale, same position, same pose, every
  outline pixel kept (wings, hair, arms, hands, bra, loincloth, feathered thighs, tail, bird legs, talons). Only the
  surfaces change. The masters are projected as paint onto that mesh, so paint outside the outline or an outline moved
  by 20 px paints the wrong place.

## Tiers (each differs in pattern: one master set per tier, see `TIERS.md`)

| Tier | Monster | Maestro set | Folder |
|---|---|---|---|
| A | Plague Harpy (787) | `xm1085` | `references_hd/` |
| B | Carrion Harpy (788) | `xm1086` | `references_hd/tier_b/` |
| C | Evil Harpy (789) | `xm1087` | `references_hd/tier_c/` |

## Runs

- **RUN 1 (per tier)**: ONLY that tier's `00_three_quarter.png`, an edit of the base `00_three_quarter.png`. Stop
  after it, with the records.
- **RUN 2 (per tier, after Claude's gate)**: `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png`, each an
  edit of the base master of the same name, with the selected tier 00 as the paint authority.
- At most ONE corrective regeneration per view. Before selecting, compare each draft's alpha mask with the base
  master of that view at the same canvas: Claude's gate (`rise_of_baa/scripts/outline_fit.py`) needs an alpha IoU of
  at least 0.95 for 01-04; pick the closer draft that has the tier's paint.
- Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha (Claude zeroes
  the RGB under alpha 0 afterwards). No glow or halo around the figure.

## Inputs

RUN 1 (tier X): 1. the base `00_three_quarter.png` (**the image to edit: keep every outline pixel; repaint only**);
2. the tier's `level_generation/creatures/rise_of_baa/native/<set>/standing_views.png`: Maestro's ORIGINAL five-view
sheet, left to right view 0 front, 1 front three-quarter, 2 side, 3 rear three-quarter, 4 back. Transparent PNG: the
empty area (palette index 0) is background. **Outfit, colours, face and materials authority** (not shape: her figure
crouches with thin bird legs and holds a curved dagger, which is NOT drawn). In view 0 the figure faces the camera, so
ITS right hand is on the IMAGE LEFT; views 1-3 turn its RIGHT side toward the camera.

RUN 2 (tier X): 1.-4. the base masters `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png` (each the image to
edit for the same-named output: keep every outline pixel; repaint only); 5. the selected tier `00_three_quarter.png`
(paint authority); 6. the tier's `standing_views.png`.

## Deliverables per tier (transparent background, 1536 x 1024 landscape, unresized returns)

`00_three_quarter.png`, `01_front.png` (the figure's RIGHT hand on the IMAGE LEFT), `02_back.png`, `03_left.png` (its
LEFT side, facing IMAGE LEFT), `04_right.png` (its RIGHT side, facing IMAGE RIGHT): the same views as the base masters
of the same names. Also `generation_runs.json` in the tier folder (id, prompt, inputs with sha256, output path,
selected flag, reason, alpha IoU against the base, superseded runs) and, after RUN 2, a `selected_views_review.png`
contact sheet. Raw drafts in `raw/` of the tier folder.

## Prompt content (adapt per view and tier)

TASK CONTEXT: FANTASY-GAME ASSET RESTORATION. Repaint an existing 3D game character's reference image so that its
outfit takes the colours, patterns and materials of an existing game unit (the supplied original low-resolution
sprites), as a texture reference for that SAME 3D model. Keep every outline of the base image exactly: same body, same
pose, same wings, hair, bra, loincloth, thighs, tail, legs and talons shapes. Only the surfaces change. Transparent
background, no floor, no shadow, no glow, no text, even soft neutral studio light, semi-realistic game materials with
sharp fine detail.

### Tier A, Plague Harpy (`xm1085`)

- **Skin** (face, neck, torso, arms, hands): TEAL-TURQUOISE mottled, faintly scaly skin (about #3f8f90, darker
  #24595c, pale aqua highlights), a pale YELLOW-OCHRE belly band from the breastbone to the navel.
- **Hair** (inside the base's hair outline): near-black dark teal, glossy.
- **Bra**: dark GREEN lace-patterned cloth (about #1f4a24). **Loincloth**: the same dark green cloth.
- **Bracers**: teal skin (bare forearms).
- **Feathered thighs**: teal mottled scaly skin as the torso (no brown).
- **Bird legs and feet**: pale pinkish-tan scaly bird skin (about #b09080), dark grey talons.
- **Wings and tail feathers**: CHARCOAL-BLACK feathers with dark grey-brown sheen (about #2c2a28), slightly lighter
  coverts; no teal, no brown-orange.
- **Eyes**: pale, sickly.

### Tier B, Carrion Harpy (`xm1086`)

- **Skin**: pale warm human skin (about #d4b49c). **Eyes**: glowing PINK-RED (no glow halo).
- **Hair**: WHITE-silver.
- **Bra**: polished STEEL cups with short spikes and a RED inner lining. **Loincloth**: RED leather briefs (about
  #8c2020) with a silver buckle.
- **Bracers**: dark STEEL vambraces.
- **Feathered thighs**: mottled grey-BROWN feathers (about #7d6656).
- **Bird legs and feet**: pinkish-tan scaly skin, dark grey talons.
- **Wings and tail**: dark BROWN feathers (about #4e3a2c) with lighter tan-brown undersides and edges.

### Tier C, Evil Harpy (`xm1087`)

- **Skin**: warm tan human skin (about #c59a7c). **Eyes**: glowing PINK-RED.
- **Hair**: light ash-BROWN; a thin silver circlet with a GREEN gem across the brow, painted on the forehead.
- **Bra**: dark BRONZE-brown leather and metal cups with a small silver pendant at the cleavage.
- **Loincloth**: a short dark brown LEATHER strip skirt with a dark belt and bronze buckle.
- **Bracers**: dark brown leather.
- **Feathered thighs and bird legs**: OLIVE-YELLOW scaly skin (about #8a7a2c), dark talons.
- **Wings and tail**: OLIVE-GOLD feathers (about #6e6428) with a bright YELLOW leading edge along each wing's arm
  (about #d8c840) and darker olive-brown flight feather tips.

Do NOT: change any outline of the base image; draw a dagger or held object; add parts the base does not have; keep
the base's teal-and-brown wings, orange feet or steel-and-gold bra (except where the tier lists steel); add a glow;
crop the wings, tail or talons.

Checks per image (re-run before selecting): the silhouette matches the same-named base master (overlay at the same
scale); the tier's colours as the mapping; true transparent background; 1536 x 1024 landscape; for RUN 2, the same
paint as the selected tier 00, and the side views facing the stated direction.
