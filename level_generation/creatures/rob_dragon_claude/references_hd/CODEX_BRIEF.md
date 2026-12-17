# Codex brief: HD repaint masters for the Venom, Frost, Inferno, Rotting, Void and Ashen Dragon (748-750, 754-756) (`rob_dragon`)

Lane M2 of `level_generation/creatures/rise_of_baa/lanes/T2R_PLAN_20261212.md` (kind R, a retexture: a NEW PAINT on an
existing 3D model's exact geometry). Procedure: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_dragon_claude/references_hd/`. Do
not edit any other file, do not run builds, do not call Meshy.

## Base (the shape authority)

- Installed model: `assets_source/worlds/mm7/models/mm7_m182.glb`, sha256 `5c77f0d74dfe10eccd5686dfc9a2588930f5c7a783a4fe9aa7270fed6211e22a`. It equals
  `level_generation/creatures/mm7_m182_lodrepair_claude/export/mm7_m182.glb` (sha256 match, 2026-12-12).
- Base masters: `level_generation/creatures/mm7_m182_claude/references_hd_v3/` `00_three_quarter.png` … `04_right.png` (sha256 00 `20eb2990`, 01 `b181dc18`, 02 `764608c6`, 03 `ff3a0812`, 04 `b58d263c`).
  The installed model is the far-LOD repair of the head texture pass, built on `mm7_m182_claude` v3b: the MM6 `cdr1` body and wings with the MM7 head grafted. The v3 whole-dragon masters (`references_hd_v3/`, byte-identical 01-04 in `mm7_m182_texpass_claude`) are the masters of that installed paint; the older `references_hd/` are v1's.
- The base masters show: a winged dragon: dark green scaled body, neck, legs and long tail, yellow belly plates, yellow spines along the back and tail and a crest of spikes round the head, pale green-grey wing membranes with a scale pattern between dark green wing bones, ivory claws and wing-tip claws.
- **The base masters are "the exact body, pose and silhouette: keep; repaint only".** Each new master is an EDIT of
  the base master of the same view: same canvas (1536 x 1024 landscape), same scale, same position, same pose, every outline
  pixel kept (head, ears, horns, wings and every wing tip, legs, toes, claws, tail). Only the surfaces change. The
  masters are projected as paint onto that mesh, so paint outside the outline or an outline moved by 20 px paints the
  wrong place. Where Maestro's creature has a part the base lacks (or lacks one the base has), the base's outline
  wins: paint the base's parts, never add or remove a shape.

## Tiers

| Tier | Monster | Maestro set | Masters |
|---|---|---|---|
| A | Venom Dragon (748) | `xm1025` | `references_hd/` |
| B | Frost Dragon (749) | `xm1026` | ramps on tier A's paint |
| C | Inferno Dragon (750) | `xm1027` | ramps on tier A's paint |
| D | Rotting Dragon (754) | `xm1431` | ramps on tier A's paint |
| E | Void Dragon (755) | `xm1432` | ramps on tier A's paint |
| F | Ashen Dragon (756) | `xm1262` | ramps on tier A's paint |

All six sets show one design in six colourings over the same four regions (body with the wing bones,
membranes, belly, spines and head crest): masters for A alone, B-F as ramps on A's paint.

- **A, Venom (`xm1025`)**: masters. Olive-khaki body and membranes, green belly, bright green spines.
- **B, Frost (`xm1026`)**: ramps: sky-blue body and membranes, violet head frill, grey-blue chest.
- **C, Inferno (`xm1027`)**: ramps: red body, violet membranes, olive-yellow belly, orange spines.
- **D, Rotting (`xm1431`)**: ramps: yellow body, pale grey membranes.
- **E, Void (`xm1432`)**: ramps: black-brown body, indigo-violet membranes, olive chest.
- **F, Ashen (`xm1262`)**: ramps: a white body with black back spines. Maestro gives it one white and one black wing;
  that is a left/right split of the membrane region, not a pattern, so it needs no paint of its own: the build can
  split the membrane region by side (or record one membrane colour as a departure, as the T version did). Its longer,
  slimmer body and narrow wings are shape: not carried over.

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

Mapping for tier A, Venom Dragon (748) (`xm1025`), folder `references_hd/`:

- Body, neck, head, legs, tail and the wing arm and finger bones: dull OLIVE-KHAKI (brown-green) with a
  mottled, leathery scale texture, darker olive on the back.
- Wing membranes: the same olive-khaki leather, a little lighter and semi-matte, with faint veins; no scale pattern.
- Belly plates and throat: GREEN with segment lines.
- Back and tail spines and the crest of spikes round the head: BRIGHT GREEN.
- Claws, wing-tip claws, horns: ivory. Eyes: yellow-green. Mouth: dark red inside, ivory teeth.

Do NOT: change any outline of the base image; add or remove a horn, spike, ear, claw, toe, wing, head or tail;
keep any of the base's old colours or patterns where the mapping gives new ones; draw glow, sparks, haze or
particles outside the figure; draw a floor, shadow or background; crop any wing tip, claw or the tail.

Checks per image (re-run before selecting): the silhouette matches the same-named base master (overlay at the same
scale); the tier's colours, patterns and materials as the mapping and Maestro's sheet; counts of heads, legs, toes,
claws, wings and spikes as the base master; true transparent background; 1536 x 1024 landscape; for RUN 2, the same paint as the
selected tier 00, and each side view facing the way its base master faces.
