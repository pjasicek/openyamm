# Codex brief: HD repaint masters for the Plague, Venom and Black Drake (751-753) (`rob_drake`)

Lane M2 of `level_generation/creatures/rise_of_baa/lanes/T2R_PLAN_20261212.md` (kind R, a retexture: a NEW PAINT on an
existing 3D model's exact geometry). Procedure: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_drake_claude/references_hd/`. Do
not edit any other file, do not run builds, do not call Meshy.

## Base (the shape authority)

- Installed model: `assets_source/worlds/mm8/models/mm8_m560.glb`, sha256 `6555347621ddc125535438a8f1b7825eca416a4de5fb3878951b73c1c27b217d`. It equals
  `level_generation/creatures/mm7_m434_rework_codex/export/mm8_m560.glb` (sha256 match, 2026-12-12).
- Base masters: `level_generation/creatures/mm8_m560_claude/references_hd/` `00_three_quarter.png` … `04_right.png` (sha256 00 `e21f42d0`, 01 `41fd58d3`, 02 `6d76c01f`, 03 `ad26ace3`, 04 `5d437584`).
  The installed wyvern rework (`mm7_m434_rework_codex`, 2026-12-02) changed the rig and clips and kept the mesh made from the `mm8_m560_claude` masters (byte-identical 01-04 in `mm8_m560_texpass_claude` and `mm8_m560_reduce_claude`).
- The base masters show: a wyvern in flight: a green finely scaled body, neck and head, a pale yellow-green belly, two legs with claws, a long tail with ivory spikes along the back, ORANGE wing membranes with a darker honeycomb pattern between green finger bones, ivory claws at the wing joints, red eyes.
- **The base masters are "the exact body, pose and silhouette: keep; repaint only".** Each new master is an EDIT of
  the base master of the same view: same canvas (1536 x 1024 landscape), same scale, same position, same pose, every outline
  pixel kept (head, ears, horns, wings and every wing tip, legs, toes, claws, tail). Only the surfaces change. The
  masters are projected as paint onto that mesh, so paint outside the outline or an outline moved by 20 px paints the
  wrong place. Where Maestro's creature has a part the base lacks (or lacks one the base has), the base's outline
  wins: paint the base's parts, never add or remove a shape.

## Tiers

| Tier | Monster | Maestro set | Masters |
|---|---|---|---|
| A | Plague Drake (751) | `xm1226` | `references_hd/` |
| B | Venom Drake (752) | `xm1227` | ramps on tier A's paint |
| C | Black Drake (753) | `xm1228` | ramps on tier A's paint |

- **A, Plague (`xm1226`)**: masters. Green body, pale off-white membranes.
- **B, Venom (`xm1227`)**: colour only against A (bright green body, bright green membranes): ramps on A's paint
  with the membrane region.
- **C, Black (`xm1228`)**: colour only against A (dark olive-black body, lavender-violet membranes): ramps. Its horned
  head is shape: not carried over.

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

Mapping for tier A, Plague Drake (751) (`xm1226`), folder `references_hd/`:

- Body, neck, head, legs, tail and the wing arm and finger bones: mid LEAF-GREEN with a fine mottled scale
  texture, darker green on the back.
- Belly plates and throat: lighter yellow-green with segment lines.
- Wing membranes: PALE OFF-WHITE to light pinkish-grey leather with faint fine veins and soft grey shading near the
  bones; NO honeycomb pattern, no orange.
- Back and tail spikes, claws, wing-joint claws: ivory bone.
- Eyes: dark with a yellow glint. Mouth: dark red inside, ivory teeth.

Do NOT: change any outline of the base image; add or remove a horn, spike, ear, claw, toe, wing, head or tail;
keep any of the base's old colours or patterns where the mapping gives new ones; draw glow, sparks, haze or
particles outside the figure; draw a floor, shadow or background; crop any wing tip, claw or the tail.

Checks per image (re-run before selecting): the silhouette matches the same-named base master (overlay at the same
scale); the tier's colours, patterns and materials as the mapping and Maestro's sheet; counts of heads, legs, toes,
claws, wings and spikes as the base master; true transparent background; 1536 x 1024 landscape; for RUN 2, the same paint as the
selected tier 00, and each side view facing the way its base master faces.
