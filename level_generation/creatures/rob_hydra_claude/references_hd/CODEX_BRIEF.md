# Codex brief: HD repaint masters for the Plague, Rotting and Doom Hydra (790-792) (`rob_hydra`)

Lane M2 of `level_generation/creatures/rise_of_baa/lanes/T2R_PLAN_20261212.md` (kind R, a retexture: a NEW PAINT on an
existing 3D model's exact geometry). Procedure: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_hydra_claude/references_hd/`. Do
not edit any other file, do not run builds, do not call Meshy.

## Base (the shape authority)

- Installed model: `assets_source/worlds/mm7/models/mm7_m266.glb`, sha256 `ec7e3fc8b8bf4c2d00aba1bef08c288e7abe147189326f9d5defb78ba4682cd8`. It equals
  `level_generation/creatures/mm7_m266_lodrepair_claude/export/mm7_m266.glb` (sha256 match, 2026-12-12).
- Base masters: `level_generation/creatures/mm7_m266_claude/references_hd/` `00_three_quarter.png` … `04_right.png` (sha256 00 `664efec2`, 01 `db082fc8`, 02 `3adb2a68`, 03 `057ecb34`, 04 `b635ca21`).
  The installed far-LOD repair of the texture pass keeps the mesh made from the `mm7_m266_claude` masters (byte-identical 01-04 in `mm7_m266_texpass_claude`).
- The base masters show: a squat four-legged hydra with five necks and heads (the heads painted blue, near-black, teal and rust with ivory horns and frills), a blue-violet scaled body and long tail, large cream spikes along the back and tail, grey segmented plates down the front of the necks and the belly, cream claws, red open mouths with ivory teeth.
- **The base masters are "the exact body, pose and silhouette: keep; repaint only".** Each new master is an EDIT of
  the base master of the same view: same canvas (1536 x 1024 landscape), same scale, same position, same pose, every outline
  pixel kept (head, ears, horns, wings and every wing tip, legs, toes, claws, tail). Only the surfaces change. The
  masters are projected as paint onto that mesh, so paint outside the outline or an outline moved by 20 px paints the
  wrong place. Where Maestro's creature has a part the base lacks (or lacks one the base has), the base's outline
  wins: paint the base's parts, never add or remove a shape.

## Tiers

| Tier | Monster | Maestro set | Masters |
|---|---|---|---|
| A | Plague Hydra (790) | `xm1088` | `references_hd/` |
| B | Rotting Hydra (791) | `xm1089` | ramps on tier A's paint |
| C | Doom Hydra (792) | `xm1090` | ramps on tier A's paint |

- **A, Plague (`xm1088`)**: masters. Green body with black tiger stripes, pink-lavender neck and belly
  plates.
- **B, Rotting (`xm1089`)**: colour only against A (a brighter green with the same stripes, cyan neck and belly
  plates): ramps on A's paint with the plate region.
- **C, Doom (`xm1090`)**: colour only against A (rust-brown with the same stripes, cyan plates): ramps. Its dark red
  bat wings and B/C's pale head fins are parts the base lacks: not carried over (as in the T version).

Maestro's A has three heads, ours five: all five are painted alike.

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

## Deliverables per mastered tier (transparent background, 1536 x 1024 landscape, unresized returns)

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

Mapping for tier A, Plague Hydra (790) (`xm1088`), folder `references_hd/`:

- Body, legs, tail, the backs and sides of all five necks, all five heads: mottled LEAF-GREEN reptile scales
  with bold BLACK-GREEN TIGER STRIPES across the back, flanks, legs, tail and the backs of the necks; every head the
  same green with darker stripes (no blue, teal, rust or black heads).
- Plates down the front of the necks and along the belly: PINK-LAVENDER (mauve) with soft darker segment lines.
- The back and tail spikes: DARK OLIVE-GREEN (not cream), paler tips.
- Horns and head frills: dark olive-bone. Claws: dark grey.
- Eyes: yellow. Mouths: red inside, ivory teeth.

Do NOT: change any outline of the base image; add or remove a horn, spike, ear, claw, toe, wing, head or tail;
keep any of the base's old colours or patterns where the mapping gives new ones; draw glow, sparks, haze or
particles outside the figure; draw a floor, shadow or background; crop any wing tip, claw or the tail.

Checks per image (re-run before selecting): the silhouette matches the same-named base master (overlay at the same
scale); the tier's colours, patterns and materials as the mapping and Maestro's sheet; counts of heads, legs, toes,
claws, wings and spikes as the base master; true transparent background; 1536 x 1024 landscape; for RUN 2, the same paint as the
selected tier 00, and each side view facing the way its base master faces.
