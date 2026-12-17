# Codex brief: HD repaint masters for the Cracked, Blight Terra and Magma Elemental (814-816) (`rob_earth_elemental`)

Lane M2 of `level_generation/creatures/rise_of_baa/lanes/T2R_PLAN_20261212.md` (kind R, a retexture: a NEW PAINT on an
existing 3D model's exact geometry). Procedure: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_earth_elemental_claude/references_hd/` (and its `tier_c/`). Do
not edit any other file, do not run builds, do not call Meshy.

## Base (the shape authority)

- Installed model: `assets_source/worlds/mm8/models/mm8_m504.glb`, sha256 `437154a1d41e85107e949a732703493b417cb7cb5ef86dd84e0de8e08aa2c7db`. It equals
  `level_generation/creatures/gait_rollout_20261031/h15/export/mm8_m504.glb` (sha256 match, 2026-12-12).
- Base masters: `level_generation/creatures/mm8_m504_claude/references_hd/` `00_three_quarter.png` … `04_right.png` (sha256 00 `97ce4b18`, 01 `2ee21fdf`, 02 `6016d0bb`, 03 `60d69eb1`, 04 `6393d582`).
  The installed gait roll-out export (2026-10-31) keeps the mesh made from the `mm8_m504_claude` masters.
- The base masters show: a bulky stone giant standing with arms out: its whole body built of rounded brown stone plates with dark cracks between them, huge stone fists, a small blocky head with a heavy brow.
- **The base masters are "the exact body, pose and silhouette: keep; repaint only".** Each new master is an EDIT of
  the base master of the same view: same canvas (1024 x 1536 portrait), same scale, same position, same pose, every outline
  pixel kept (head, ears, horns, wings and every wing tip, legs, toes, claws, tail). Only the surfaces change. The
  masters are projected as paint onto that mesh, so paint outside the outline or an outline moved by 20 px paints the
  wrong place. Where Maestro's creature has a part the base lacks (or lacks one the base has), the base's outline
  wins: paint the base's parts, never add or remove a shape.

## Tiers

| Tier | Monster | Maestro set | Masters |
|---|---|---|---|
| A | Cracked Elemental (814) | `xm1037` | `references_hd/` |
| B | Blight Terra Elemental (815) | `xm1038` | ramps on tier A's paint |
| C | Magma Elemental (816) | `xm1039` | `references_hd/tier_c/` |

- **A, Cracked (`xm1037`)**: masters. Sandy-brown porous, pitted stone.
- **B, Blight Terra (`xm1038`)**: colour only against A (the same pitted stone, dark grey-brown): ramps on A's paint.
- **C, Magma (`xm1039`)**: masters. Pattern differs: black basalt crossed by glowing orange-yellow lava veins. A ramp
  on A's paint cannot place the veins; the build derives C's emission mask from C's paint (the T version used the
  base's crack network).

## Runs

- **RUN 1 (per mastered tier)**: ONLY that tier's `00_three_quarter.png`, an edit of the base `00_three_quarter.png`.
  Stop after it, with the records.
- **RUN 2 (per mastered tier, after Claude's gate)**: `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png`,
  each an edit of the base master of the same name, with the selected tier 00 as the paint authority.
- At most ONE corrective regeneration per view. Before selecting, compare each draft's alpha mask with the base
  master of that view at the same canvas: Claude's gate (`rise_of_baa/scripts/outline_fit.py`) needs an alpha IoU of
  at least 0.95 (after at most one uniform scale and offset); pick the closer draft that has the tier's paint.
- Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha (Claude zeroes
  the RGB under alpha 0 afterwards).

## Inputs

RUN 1: 1. the base `00_three_quarter.png` (**the image to edit: keep every outline pixel; repaint only**); 2. the
tier's `level_generation/creatures/rise_of_baa/native/<set>/standing_views.png`: Maestro's ORIGINAL five-view sheet,
left to right view 0 front, 1 front three-quarter, 2 side, 3 rear three-quarter, 4 back. Transparent PNG: the empty
area (palette index 0) is background. **Colours, patterns, markings and materials authority** (not shape: his
creature has another pose and sometimes other parts).

RUN 2: 1.-4. the base masters `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png` (each the image to edit for
the same-named output: keep every outline pixel; repaint only); 5. the selected tier `00_three_quarter.png` (paint
authority); 6. the tier's `standing_views.png`.

## Deliverables per mastered tier (transparent background, 1024 x 1536 portrait, unresized returns)

`00_three_quarter.png`, `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png`: the same views as the base
masters of the same names, each facing exactly the way its base master faces. Also `generation_runs.json` in the tier
folder (id, prompt, inputs with sha256, output path, selected flag, reason, alpha IoU against the base, superseded
runs) and, after RUN 2, a `selected_views_review.png` contact sheet. Raw drafts in `raw/` of the tier folder.

## Prompt content (adapt per view and tier)

TASK CONTEXT: FANTASY-GAME ASSET RESTORATION. Repaint an existing 3D game creature's reference image so that its
skin, fur, feathers or scales take the colours, patterns and materials of an existing game monster (the supplied
original low-resolution sprites), as a texture reference for that SAME 3D model. Keep every outline of the base
image exactly: same body, same pose, same proportions, same head, wings, legs, claws and tail shapes. Only the
surfaces change. Transparent background, no floor, no shadow, no text, even soft neutral studio light (no dark
vignette, no coloured glow, no rim light), semi-realistic game materials with sharp fine detail.

Mapping for tier A, Cracked Elemental (814) (`xm1037`), folder `references_hd/`:

- Every stone plate (body, arms, fists, legs, head): weathered SANDY-BROWN to tan stone with a POROUS, PITTED
  surface: many small dark holes and craters like pumice or sponge rock, lighter worn high points, darker brown in
  the hollows. Keep the plates as forms, but the surface is pitted porous stone, not smooth cobbles.
- The cracks between the plates: dark brown, a little deeper than the pits.
- Face: two deep dark eye hollows under the brow, no glow.

Mapping for tier C, Magma Elemental (816) (`xm1039`), folder `references_hd/tier_c/`:

- Every stone plate: matte BLACK to charcoal-grey BASALT, rough and cracked.
- The cracks between the plates, and a network of veins across the larger plates (chest, belly, thighs, upper arms,
  back): glowing molten LAVA, bright yellow-orange at the centre of each vein and deep red-orange at its edges, as in
  Maestro's sheet where roughly a third of the figure is lit by veins. On the chest, belly, upper thighs and back
  several veins widen into BROAD MOLTEN PATCHES, with smaller basalt plates as islands in them (review touch-up,
  2026-12-12: thin seams alone covered 13-16 % of the figure against Maestro's 22-31 %).
- Face: black rock, the eye hollows glowing orange.
- The glow is paint only: no haze, light spill or sparks outside the figure's outline; no dark vignette.

Do NOT: change any outline of the base image; add or remove a horn, spike, ear, claw, toe, wing, head or tail;
keep any of the base's old colours or patterns where the mapping gives new ones; draw glow, sparks, haze or
particles outside the figure; draw a floor, shadow or background; crop any wing tip, claw or the tail.

Checks per image (re-run before selecting): the silhouette matches the same-named base master (overlay at the same
scale); the tier's colours, patterns and materials as the mapping and Maestro's sheet; counts of heads, legs, toes,
claws, wings and spikes as the base master; true transparent background; 1024 x 1536 portrait; for RUN 2, the same paint as the
selected tier 00, and each side view facing the way its base master faces.
