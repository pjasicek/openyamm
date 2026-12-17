# Codex brief: HD repaint masters for the Night, Blood and Plague Bat (760-762) (`rob_bat`)

Lane M2 of `level_generation/creatures/rise_of_baa/lanes/T2R_PLAN_20261212.md` (kind R, a retexture: a NEW PAINT on an
existing 3D model's exact geometry). Procedure: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_bat_claude/references_hd/` (and its `tier_c/`). Do
not edit any other file, do not run builds, do not call Meshy.

## Base (the shape authority)

- Installed model: `assets_source/worlds/mm6/models/mm6_bat.glb`, sha256 `b39ba615a0fed10a2a5d8db33c6d32c115e7c081998bff2534253863c44847c5`. It equals
  `level_generation/creatures/mm6_bat_rework_codex/export/mm6_bat.glb` (sha256 match, 2026-12-12).
- Base masters: `level_generation/creatures/mm6_bat_claude/references_hd/` `00_three_quarter.png` … `04_right.png` (sha256 00 `54c0443d`, 01 `f016c30c`, 02 `2df1e23b`, 03 `0e3feed5`, 04 `83f9da37`).
  The installed rework (`mm6_bat_rework_codex`, 2026-12-03) changed clips, UVs and cook only; the mesh is the one made from the `mm6_bat_claude` masters (copies in `mm6_bat_reduce_claude`).
- The base masters show: a giant bat in flight: the wings spread wide with BLUE leathery membranes stretched between dark brown finger bones, a stocky grey-brown furred body and chest, big pointed ears with pink insides, glowing red eyes, white fangs, small clawed feet.
- **The base masters are "the exact body, pose and silhouette: keep; repaint only".** Each new master is an EDIT of
  the base master of the same view: same canvas (1536 x 1024 landscape), same scale, same position, same pose, every outline
  pixel kept (head, ears, horns, wings and every wing tip, legs, toes, claws, tail). Only the surfaces change. The
  masters are projected as paint onto that mesh, so paint outside the outline or an outline moved by 20 px paints the
  wrong place. Where Maestro's creature has a part the base lacks (or lacks one the base has), the base's outline
  wins: paint the base's parts, never add or remove a shape.

## Tiers

| Tier | Monster | Maestro set | Masters |
|---|---|---|---|
| A | Night Bat (760) | `xm1007` | `references_hd/` |
| B | Blood Bat (761) | `xm1008` | ramps on tier A's paint |
| C | Plague Bat (762) | `xm1009` | `references_hd/tier_c/` |

- **A, Night Bat (`xm1007`)**: masters. Ash-grey membranes, dark brown-black body.
- **B, Blood Bat (`xm1008`)**: colour only against A (red-orange membranes, darker red along the finger bones): ramps
  on A's paint; the membrane's shading becomes the red-to-orange streaks.
- **C, Plague Bat (`xm1009`)**: masters. Pattern differs: pale pink membranes with a network of dark red veins, red
  eyes and mouth. A ramp cannot draw the veins. Its tall ears are shape: not carried over.

The base's cook sidecar (two-sided wings) stays with the build; the masters are unaffected.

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

Mapping for tier A, Night Bat (760) (`xm1007`), folder `references_hd/`:

- Wing membranes: smooth ASH-GREY to warm light-grey leather, slightly translucent-looking, with faint darker
  fold lines and soft wrinkles near the finger bones; darker grey where they meet the body. No blue anywhere.
- Arm and finger bones, wing claws: dark grey-brown, the little thumb claws pale.
- Body, chest, head: short dense DARK brown-black fur, a little lighter on the chest.
- Ears: dark grey-brown, dusky pink inside. Face: dark grey, a small dark nose.
- Eyes: dark, small, with a faint dark-red glint (not glowing). Fangs small, white. Feet dark grey, pale claws.

Mapping for tier C, Plague Bat (762) (`xm1009`), folder `references_hd/tier_c/`:

- Wing membranes: PALE PINK-WHITE thin skin with a fine branching network of thin DARK-RED blood veins
  running from the bones to the edges; a soft rosy flush near the bones and a darker grey band where they meet the
  body. No blue anywhere.
- Arm and finger bones, wing claws: dark grey.
- Body, chest, head: short dark grey-brown fur with a reddish tinge on the chest and belly.
- Ears: grey, pink inside. Face: dark grey, a red-rimmed open mouth with white fangs.
- Eyes: glowing bright RED (paint only, no glow outside the outline). Feet dark grey, pale claws.

Do NOT: change any outline of the base image; add or remove a horn, spike, ear, claw, toe, wing, head or tail;
keep any of the base's old colours or patterns where the mapping gives new ones; draw glow, sparks, haze or
particles outside the figure; draw a floor, shadow or background; crop any wing tip, claw or the tail.

Checks per image (re-run before selecting): the silhouette matches the same-named base master (overlay at the same
scale); the tier's colours, patterns and materials as the mapping and Maestro's sheet; counts of heads, legs, toes,
claws, wings and spikes as the base master; true transparent background; 1536 x 1024 landscape; for RUN 2, the same paint as the
selected tier 00, and each side view facing the way its base master faces.
