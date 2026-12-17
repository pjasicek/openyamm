# Codex brief: HD repaint masters for the Carrion, Corrupted and Fallen Roc (793-795) (`rob_roc`)

Lane M2 of `level_generation/creatures/rise_of_baa/lanes/T2R_PLAN_20261212.md` (kind R, a retexture: a NEW PAINT on an
existing 3D model's exact geometry). Procedure: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_roc_claude/references_hd/` (and its `tier_c/`). Do
not edit any other file, do not run builds, do not call Meshy.

## Base (the shape authority)

- Installed model: `assets_source/worlds/mm7/models/mm7_m390.glb`, sha256 `498614f55a2b4fef666d0eafe1d5521ce204fda189fc85a1899ea7399f1c64cd`. It equals
  `level_generation/creatures/mm8_m552_texpass_claude/export/mm7_m390.glb` (sha256 match, 2026-12-12).
- Base masters: `level_generation/creatures/mm8_m552_claude/references_hd/` `00_three_quarter.png` … `04_right.png` (sha256 00 `968d3c20`, 01 `f04d17ca`, 02 `d588c175`, 03 `d450da3d`, 04 `9cecb896`).
  The MM7 Roc is the MM8 Roc's body (`mm8_m552`) with its own reduction; the texture pass (`mm8_m552_texpass_claude`) wrote both and re-used the `mm8_m552_claude` masters (byte-identical copies in its `references_hd/`).
- The base masters show: a giant eagle in flight: wings spread, olive-green flight feathers and tail, brown wing coverts, back and body, a pale streaked brown head, a yellow hooked beak, yellow feet with dark talons.
- **The base masters are "the exact body, pose and silhouette: keep; repaint only".** Each new master is an EDIT of
  the base master of the same view: same canvas (1536 x 1024 landscape), same scale, same position, same pose, every outline
  pixel kept (head, ears, horns, wings and every wing tip, legs, toes, claws, tail). Only the surfaces change. The
  masters are projected as paint onto that mesh, so paint outside the outline or an outline moved by 20 px paints the
  wrong place. Where Maestro's creature has a part the base lacks (or lacks one the base has), the base's outline
  wins: paint the base's parts, never add or remove a shape.

## Tiers

| Tier | Monster | Maestro set | Masters |
|---|---|---|---|
| A | Carrion Roc (793) | `xm1193` | `references_hd/` |
| B | Corrupted Roc (794) | `xm1194` | ramps on tier A's paint |
| C | Fallen Roc (795) | `xm1195` | `references_hd/tier_c/` |

- **A, Carrion (`xm1193`)**: masters. Earth-brown body and coverts, dark olive-green flight feathers.
- **B, Corrupted (`xm1194`)**: colour only against A (golden-yellow plumage with ochre coverts): ramps on A's paint.
- **C, Fallen (`xm1195`)**: masters. Pattern differs: near-black navy plumage crossed by jagged lightning streaks
  (white, yellow, magenta, cyan). A ramp cannot draw the streaks.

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

Mapping for tier A, Carrion Roc (793) (`xm1193`), folder `references_hd/`:

- Body, back, head and neck: dark EARTH-BROWN feathers with slightly lighter brown edges; the head a little
  lighter brown, no pale streaks.
- Wing coverts: dark brown shading into olive.
- Flight feathers and tail: very dark OLIVE-GREEN to black-green, with lighter olive-green bands on the inner wing
  feathers (a mottled green camouflage), darker tips.
- Beak: yellow-olive, dark tip; eye yellow-green. Feet: bright yellow scaly skin, dark talons.

Mapping for tier C, Fallen Roc (795) (`xm1195`), folder `references_hd/tier_c/`:

- All plumage (body, head, coverts, flight feathers, tail): NEAR-BLACK with a deep NAVY-BLUE sheen, the
  feather edges catching dark blue.
- Over the wings, tail and body: thin jagged electric LIGHTNING streaks in white, pale yellow, magenta-pink and
  cyan, branching across the feathers (paint only: no glow or sparks outside the figure's outline).
- Beak: yellow, dark tip; eye pale yellow. Feet: yellow scaly skin, dark talons.

Do NOT: change any outline of the base image; add or remove a horn, spike, ear, claw, toe, wing, head or tail;
keep any of the base's old colours or patterns where the mapping gives new ones; draw glow, sparks, haze or
particles outside the figure; draw a floor, shadow or background; crop any wing tip, claw or the tail.

Checks per image (re-run before selecting): the silhouette matches the same-named base master (overlay at the same
scale); the tier's colours, patterns and materials as the mapping and Maestro's sheet; counts of heads, legs, toes,
claws, wings and spikes as the base master; true transparent background; 1536 x 1024 landscape; for RUN 2, the same paint as the
selected tier 00, and each side view facing the way its base master faces.
