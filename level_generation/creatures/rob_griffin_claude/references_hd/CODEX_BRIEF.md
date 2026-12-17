# Codex brief: HD repaint masters for the Corrupted, Razorclaw and Fallen Griffin (784-786) (`rob_griffin`)

Lane M2 of `level_generation/creatures/rise_of_baa/lanes/T2R_PLAN_20261212.md` (kind R, a retexture: a NEW PAINT on an
existing 3D model's exact geometry). Procedure: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_griffin_claude/references_hd/` (and its `tier_c/`). Do
not edit any other file, do not run builds, do not call Meshy.

## Base (the shape authority)

- Installed model: `assets_source/worlds/mm7/models/mm7_m258.glb`, sha256 `b6a31e7c2d716c715ee8d5dd192ba33066681eefea2dd25f955345f796f00b80`. It equals
  `level_generation/creatures/mm7_m258_texpass_claude/export/mm7_m258.glb` (sha256 match, 2026-12-12).
- Base masters: `level_generation/creatures/mm7_m258_claude/references_hd/` `00_three_quarter.png` … `04_right.png` (sha256 00 `e454f176`, 01 `46d5161a`, 02 `5f4d64c6`, 03 `b20b6e17`, 04 `2f452269`).
  The installed texture pass (`mm7_m258_texpass_claude`) re-used the `mm7_m258_claude` masters (byte-identical 01-04).
- The base masters show: a hovering griffin: an eagle front with a TEAL-GREEN feathered head, neck, chest and wing coverts, bronze-brown flight feathers, a yellow eagle beak, yellow scaly taloned front legs with dark claws, a tawny lion body and hind legs with paw pads, a long lion tail ending in a teal feather tuft.
- **The base masters are "the exact body, pose and silhouette: keep; repaint only".** Each new master is an EDIT of
  the base master of the same view: same canvas (1536 x 1024 landscape), same scale, same position, same pose, every outline
  pixel kept (head, ears, horns, wings and every wing tip, legs, toes, claws, tail). Only the surfaces change. The
  masters are projected as paint onto that mesh, so paint outside the outline or an outline moved by 20 px paints the
  wrong place. Where Maestro's creature has a part the base lacks (or lacks one the base has), the base's outline
  wins: paint the base's parts, never add or remove a shape.

## Tiers

| Tier | Monster | Maestro set | Masters |
|---|---|---|---|
| A | Corrupted Griffin (784) | `xm1082` | `references_hd/` |
| B | Razorclaw Griffin (785) | `xm1083` | ramps on tier A's paint |
| C | Fallen Griffin (786) | `xm1084` | `references_hd/tier_c/` |

- **A, Corrupted (`xm1082`)**: masters. Golden-ochre and burnt-orange feathers, tawny lion body.
- **B, Razorclaw (`xm1083`)**: colour only against A (white-grey feathers everywhere A has gold, the same tawny body,
  yellow beak and legs): ramps on A's paint with the feather region.
- **C, Fallen (`xm1084`)**: masters. Pattern differs: a white eagle head over a black chest and black wings whose
  coverts are mottled with white speckles. The speckling is a pattern a ramp cannot draw.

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

Mapping for tier A, Corrupted Griffin (784) (`xm1082`), folder `references_hd/`:

- Head, neck and chest feathers: rich GOLDEN-OCHRE to orange-brown feathers with darker brown flecks.
- Wing coverts (the base's teal feathers on the wings): golden ochre to orange.
- Flight feathers: deep BURNT ORANGE to rust-brown, darker brown tips and shafts.
- Beak: yellow, dark tip; eye amber. Front legs: yellow scaly skin, dark grey-black talons (as the base).
- Lion body and hind legs: TAWNY red-brown short fur, paw pads dark.
- Tail: tawny; the end tuft dark brown-black (not teal).

Mapping for tier C, Fallen Griffin (786) (`xm1084`), folder `references_hd/tier_c/`:

- Head and upper neck: WHITE feathers (a bald-eagle head), soft grey shading.
- Armour (review round 2, Maestro's identity; painted on the existing shapes, no new outline): a STEEL-GREY metal
  HELM over the crown, the brow and the upper root of the beak (a cap with a rim above the eyes and a nose strip
  down to the beak root; eyes and the lower beak stay visible); the base's two ear tufts are the helm's ear guards,
  steel with GOLD tips; a SILVER NECK GUARD, a rimmed curved metal plate, over the front of the neck and upper chest,
  with a WHITE feathered bib showing below and around it. The same helm and guard in all five views.
- Lower neck and chest: BLACK feathers with a faint brown sheen.
- Wing coverts: BLACK feathers mottled with many small WHITE speckles and broken white patches.
- Flight feathers: black-brown with slightly lighter edges.
- Beak: yellow, dark tip; eye amber. Front legs: pale CREAM-yellow scaly skin (Maestro's, paler than tier A's),
  dark talons.
- Lion body and hind legs: TAWNY red-brown short fur, paw pads dark.
- Tail: tawny; the end tuft black.

Do NOT: change any outline of the base image; add or remove a horn, spike, ear, claw, toe, wing, head or tail;
keep any of the base's old colours or patterns where the mapping gives new ones; draw glow, sparks, haze or
particles outside the figure; draw a floor, shadow or background; crop any wing tip, claw or the tail.

Checks per image (re-run before selecting): the silhouette matches the same-named base master (overlay at the same
scale); the tier's colours, patterns and materials as the mapping and Maestro's sheet; counts of heads, legs, toes,
claws, wings and spikes as the base master; true transparent background; 1536 x 1024 landscape; for RUN 2, the same paint as the
selected tier 00, and each side view facing the way its base master faces.
