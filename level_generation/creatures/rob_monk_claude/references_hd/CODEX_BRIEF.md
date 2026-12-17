# Codex brief: HD retexture masters for the Monk, Penitent and Flagellant of Baa (781-783) (`rob_monk`, T → R, 2026-12-12)

Lane M1 of `level_generation/creatures/rise_of_baa/lanes/T2R_PLAN_20261212.md` (kind R, a retexture: a NEW PAINT on the
base's exact mesh, one paint per tier). Procedure: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_monk_claude/references_hd/` (tier A) and
its `tier_b/`, `tier_c/` folders. Do not edit any other file, do not run builds, do not call Meshy.

## Base (the shape authority)

- Installed model: `assets_source/worlds/mm6/models/mm6_mnk1.glb`, sha256
  `7748eed0ed459c43963da4d909325a3bc8eb9c48a8c9acf4b5ce4459d8595cc1`. It equals
  `level_generation/creatures/mm6_mnk1_robefix_claude/export/mm6_mnk1.glb` (a clip fix of the `mm6_mnk1_codex` mesh;
  `rise_of_baa/work_m1/match_bases.txt`). Its mesh and paint came from these masters
  (`mm6_mnk1_codex/creature_3d_progress.json`).
- Base masters: `level_generation/creatures/mm6_mnk1_codex/references_hd/` `00_three_quarter.png` … `04_right.png`
  (sha256 00 `7aa7f26f`, 01 `579c4eb6`, 02 `2c8b1c5b`, 03 `f63d09e6`, 04 `5bf9b4ff`), 1024 x 1536 portrait.
- The base: a monk in a full-length blue wool robe with wide bell sleeves, a deep pointed hood whose opening is a
  pitch-black void (no face is modelled), a draped cowl over the shoulders, a cream rope belt with two hanging ends,
  bare pale hands spread in an A-pose, dark shoes under the hem.
- **The base masters are "the exact body, pose and silhouette: keep; repaint only".** Each new master is an EDIT of
  the base master of the same view: same canvas (1024 x 1536 portrait), same scale, same position, same pose, every
  outline pixel kept (hood, cowl, sleeves, hands, rope ends, hem, shoes). Only the surfaces change. The masters are
  projected as paint onto that mesh, so paint outside the outline or an outline moved by 20 px paints the wrong place.
- **The hood opening stays a pitch-black void in every tier** (no face painted there): a face, where a tier has one,
  is a separate head texture set made later.

## Tiers (each differs in pattern: one master set per tier, see `TIERS.md`)

| Tier | Monster | Maestro set | Folder |
|---|---|---|---|
| A | Monk of Baa (781) | `xm1106` | `references_hd/` |
| B | Penitent of Baa (782) | `xm1107` | `references_hd/tier_b/` |
| C | Flagellant of Baa (783) | `xm1108` | `references_hd/tier_c/` |

## Runs

- **RUN 1 (per tier)**: ONLY that tier's `00_three_quarter.png`, an edit of the base `00_three_quarter.png`. Stop
  after it, with the records.
- **RUN 2 (per tier, after Claude's gate)**: `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png`, each an
  edit of the base master of the same name, with the selected tier 00 as the paint authority.
- At most ONE corrective regeneration per view. Before selecting, compare each draft's alpha mask with the base
  master of that view at the same canvas: Claude's gate (`rise_of_baa/scripts/outline_fit.py`) needs an alpha IoU of
  at least 0.95 for 01-04; pick the closer draft that has the tier's paint.
- Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha (Claude zeroes
  the RGB under alpha 0 afterwards).

## Inputs

RUN 1 (tier X): 1. the base `00_three_quarter.png` (**the image to edit: keep every outline pixel; repaint only**);
2. the tier's `level_generation/creatures/rise_of_baa/native/<set>/standing_views.png`: Maestro's ORIGINAL five-view
sheet, left to right view 0 front, 1 front three-quarter, 2 side, 3 rear three-quarter, 4 back. Transparent PNG: the
empty area (palette index 0) is background. **Outfit, colours and materials authority** (not shape: his hands are
joined in prayer, which is NOT drawn; keep the base's spread hands). In view 0 the figure faces the camera, so ITS
right hand is on the IMAGE LEFT; views 1-3 turn its RIGHT side toward the camera.

RUN 2 (tier X): 1.-4. the base masters `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png` (each the image to
edit for the same-named output: keep every outline pixel; repaint only); 5. the selected tier `00_three_quarter.png`
(paint authority); 6. the tier's `standing_views.png`.

## Deliverables per tier (transparent background, 1024 x 1536 portrait, unresized returns)

`00_three_quarter.png`, `01_front.png` (the figure's RIGHT hand on the IMAGE LEFT), `02_back.png`, `03_left.png` (its
LEFT side, facing IMAGE LEFT), `04_right.png` (its RIGHT side, facing IMAGE RIGHT): the same views as the base masters
of the same names. Also `generation_runs.json` in the tier folder (id, prompt, inputs with sha256, output path,
selected flag, reason, alpha IoU against the base, superseded runs) and, after RUN 2, a `selected_views_review.png`
contact sheet. Raw drafts in `raw/` of the tier folder.

## Prompt content (adapt per view and tier)

TASK CONTEXT: FANTASY-GAME ASSET RESTORATION. Repaint an existing 3D game character's reference image so that its
outfit takes the colours, patterns and materials of an existing game unit (the supplied original low-resolution
sprites), as a texture reference for that SAME 3D model. Keep every outline of the base image exactly: same body, same
pose, same hood, cowl, sleeves, hands, rope and hem shapes. Only the surfaces change. Transparent background, no floor,
no shadow, no text, even soft neutral studio light (no dark vignette, no coloured glow), semi-realistic game materials
with sharp fine detail (coarse wool weave, soft folds).

### Tier A, Monk of Baa (`xm1106`)

- **Robe, sleeves, cowl and hood**: coarse DARK BROWN homespun wool (about #3a2a20, darker #231811 in the folds), a
  faint lighter seam along the cowl's lower edge; slightly worn and dusty toward the hem. No trim, no emblem.
- **Rope belt and its two ends**: worn GREY-BROWN hemp rope (about #6e5a4a).
- **Hands**: as the base, pale natural skin.
- **Shoes**: simple brown leather sandals (dark straps; the toes may show as skin between the straps).
- **Hood opening**: pitch-black void, as the base.

### Tier B, Penitent of Baa (`xm1107`)

- **Robe, sleeves, cowl and hood**: deep saturated ULTRAMARINE-BLUE wool (about #12108a, darker #07064f in the folds).
- **Gold piping**: a thin bright GOLD cord along the cowl's lower edge (the yoke line round the shoulders and back), round
  the hood opening, and down the short front neck opening.
- **Emblem**: one small WHITE pointed four-point star / chevron on the chest centre, below the cowl (Maestro view 0).
- **Rope belt and its two ends**: bright GOLD-yellow cord (about #d8cc22).
- **Hands**: pale natural skin. **Shoes**: brown leather sandals.
- **Hood opening**: pitch-black void.

### Tier C, Flagellant of Baa (`xm1108`)

- **Robe and sleeves**: deep CRIMSON wool (about #74140f) that darkens through a murky brown band at the knees into a
  mottled OLIVE-OCHRE (about #767008) for the lower legs to the hem, a soft blotchy gradient as if stained (Maestro).
- **Hood**: burnished GOLD-OCHRE cloth (about #b8820e, orange-gold highlights) fading into crimson over the cowl and
  shoulders.
- **Gold piping**: a thin bright GOLD cord along the cowl's lower edge and round the hood opening, as tier B.
- **Rope belt and its two ends**: bright GOLD-yellow cord.
- **Hands**: pale natural skin. **Shoes**: brown leather sandals.
- **Hood opening**: pitch-black void.

Do NOT: change any outline of the base image; join the hands or move them; draw a face, eyes or a mask in the hood;
draw a weapon, book, whip or held object; add capes, pouches or parts the base does not have; keep the base's blue
colour on tiers A and C; crop the hood or feet.

Checks per image (re-run before selecting): the silhouette matches the same-named base master (overlay at the same
scale); the tier's colours, trims and emblem as the mapping; the hood opening black; true transparent background;
1024 x 1536 portrait; for RUN 2, the same paint as the selected tier 00, and the side views facing the stated
direction.
