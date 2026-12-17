# Codex brief: HD repaint masters for the Blackfang, Blood and Plague Rat (727-729) (`rob_rat`)

Lane M2 of `level_generation/creatures/rise_of_baa/lanes/T2R_PLAN_20261212.md` (kind R, a retexture: a NEW PAINT on an
existing 3D model's exact geometry). Procedure: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_rat_claude/references_hd/` (and its `tier_c/`). Do
not edit any other file, do not run builds, do not call Meshy.

## Base (the shape authority)

- Installed model: `assets_source/worlds/mm6/models/mm6_rat.glb`, sha256 `e681b5a92d06c9ef07f091810cdd93d544448aefa320351a73d064d617f40462`. It equals
  `level_generation/creatures/mm6_rat_reduce_claude/export/mm6_rat_sprint.glb` (sha256 match, 2026-12-12).
- Base masters: `level_generation/creatures/mm6_rat_claude/references_hd/` `00_three_quarter.png` … `04_right.png` (sha256 00 `ab7432c1`, 01 `9dfeed5c`, 02 `e4ffbf5e`, 03 `2d4ade2a`, 04 `291db644`).
  The installed sprint build (`mm6_rat_reduce_claude`) keeps the mesh made from the `mm6_rat_claude` masters.
- The base masters show: a hunched giant rat on four legs: coarse dark grey-brown fur on the back, flanks and head, a greenish-grey bare face, bare grey-green legs and long clawed toes, big round orange eyes, two incisors, round ears with pink insides, a spiked iron collar round the neck, and a long pink ringed tail curled forward along the ground.
- **The base masters are "the exact body, pose and silhouette: keep; repaint only".** Each new master is an EDIT of
  the base master of the same view: same canvas (1536 x 1024 landscape), same scale, same position, same pose, every outline
  pixel kept (head, ears, horns, wings and every wing tip, legs, toes, claws, tail). Only the surfaces change. The
  masters are projected as paint onto that mesh, so paint outside the outline or an outline moved by 20 px paints the
  wrong place. Where Maestro's creature has a part the base lacks (or lacks one the base has), the base's outline
  wins: paint the base's parts, never add or remove a shape.

## Tiers

| Tier | Monster | Maestro set | Masters |
|---|---|---|---|
| A | Blackfang Rat (727) | `xm1187` | `references_hd/` |
| B | Blood Rat (728) | `xm1188` | ramps on tier A's paint |
| C | Plague Rat (729) | `xm1189` | `references_hd/tier_c/` |

- **A, Blackfang (`xm1187`)**: masters. Near-black shaggy fur, grey bare legs, pink-mauve tail, small
  yellow-green eyes, long ivory incisors.
- **B, Blood Rat (`xm1188`)**: colour only against A (a lighter charcoal fur, silvery-grey legs, red eyes): ramps on
  A's paint. Its larger ears are shape, which a repaint cannot change: not carried over.
- **C, Plague Rat (`xm1189`)**: masters. It differs in pattern, not only colour: blue-violet fur crossed by crackling
  electric-blue and white lightning veins, small white spikes along the nape and head, a bright blue band round the
  tail root. A ramp on A's paint cannot draw the veins or the spikes, so C is a separate paint on the same mesh
  (CLAUDE_CREATURE_TEXTURES.md: a separate base colour only for a pattern difference).

The T version removed MM6's spiked collar from the mesh (`scripts/remove_collar.py`); every master paints the collar
band and its studs as the neck's fur.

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

Mapping for tier A, Blackfang Rat (727) (`xm1187`), folder `references_hd/`:

- The spiked iron collar is NOT on the 3D model any more: paint the collar band and its studs as the
  neck's continuous fur (no iron, no studs, no band).
- Fur (back, flanks, shoulders, top of the head, the neck): NEAR-BLACK coarse shaggy rat fur, charcoal with faint
  dark-grey highlights on the hair tips, slightly greasy.
- Bare skin (face and muzzle, the legs, the belly underside): dark grey to mid-grey hairless skin with a cool silvery
  sheen on the hind legs; the toes and claws long, pale pink-grey with darker claw tips.
- Ears: dark grey outside, dusky PINK inside.
- Eyes: SMALL, dark, with a yellow-green glint (paint the base's big orange eye as a dark socket around a small
  yellow-green eye).
- Teeth: the two incisors long, ivory-yellow, as long as the base's tooth outline allows.
- Tail: long, PINK-MAUVE, finely ringed scaly skin, lighter at the tip.

Mapping for tier C, Plague Rat (729) (`xm1189`), folder `references_hd/tier_c/`:

- The spiked iron collar is NOT on the 3D model any more: paint the collar band and its studs as the
  neck's continuous fur (no iron, no studs, no band).
- Fur (back, flanks, shoulders, top of the head, the neck): dark BLUE-VIOLET to indigo shaggy fur with a cold sheen,
  crossed all over by thin crackling ELECTRIC lightning veins: bright electric blue with white-hot cores, branching
  like cracks over the back, flanks, neck and head and running down the legs. The veins are paint on the surface
  only: no glow, haze or sparks outside the figure's outline.
- Along the nape and the top of the head: a row of small WHITE bone spikes painted on the fur (inside the outline).
- Bare skin (face, legs, belly): pale blue-grey skin with a silvery sheen, a few lightning veins on it; toes and claws
  pale lilac-grey.
- Ears: blue-grey outside, pink inside. Eyes: small, dark, with a cold blue glint. Incisors long, ivory.
- Tail: long, PALE PINK-LILAC, ringed; a bright electric-BLUE band round the tail root where it leaves the body.

Do NOT: change any outline of the base image; add or remove a horn, spike, ear, claw, toe, wing, head or tail;
keep any of the base's old colours or patterns where the mapping gives new ones; draw glow, sparks, haze or
particles outside the figure; draw a floor, shadow or background; crop any wing tip, claw or the tail.

Checks per image (re-run before selecting): the silhouette matches the same-named base master (overlay at the same
scale); the tier's colours, patterns and materials as the mapping and Maestro's sheet; counts of heads, legs, toes,
claws, wings and spikes as the base master; true transparent background; 1536 x 1024 landscape; for RUN 2, the same paint as the
selected tier 00, and each side view facing the way its base master faces.
