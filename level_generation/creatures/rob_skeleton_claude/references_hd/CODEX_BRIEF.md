# Codex brief: HD retexture masters for the Blight Skeleton, Bone Knight and Grave Knight (799-801) (`rob_skeleton`, T → R, 2026-12-12)

Lane M1 of `level_generation/creatures/rise_of_baa/lanes/T2R_PLAN_20261212.md` (kind R, a retexture: a NEW PAINT on the
base's exact mesh, one paint per tier). Procedure: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_skeleton_claude/references_hd/` (tier A)
and its `tier_b/`, `tier_c/` folders. Do not edit any other file, do not run builds, do not call Meshy.

## Base (the shape authority)

- Installed model: `assets_source/worlds/mm7/models/mm7_m398.glb` (MM7 Skeleton Warrior), the
  `mm7_m398_rework_codex` export (installed 2026-12-03; `rise_of_baa/work_m1/match_bases.txt`). The rework kept the
  `mm7_m398_claude` mesh, head and approved paint and changed only the rig and clips (its `BRIEF.md`, `README.md`), so
  the paint and shape authority are the `mm7_m398_claude` masters.
- Base masters: `level_generation/creatures/mm7_m398_claude/references_hd/` `00_three_quarter.png` … `04_right.png`
  (sha256 00 `f80e1311`, 01 `38e46c12`, 02 `da2c81f5`, 03 `8efea9c5`, 04 `cf47bdff`), 1024 x 1536 portrait.
- The base: a skeleton warrior standing in an A-pose: a riveted steel half-dome helmet with a spike and a brass rim,
  a skull, a steel cuirass with brass collar, armholes and waist rim (bare rib-cage bones visible at the sides),
  bare bone upper arms, steel gauntlets with brass cuffs, torn purple knee-length breeches, bare bone knees, tall steel
  boots with brass rims and plated feet.
- **The base masters are "the exact body, pose and silhouette: keep; repaint only".** Each new master is an EDIT of
  the base master of the same view: same canvas (1024 x 1536 portrait), same scale, same position, same pose, every
  outline pixel kept (helmet and spike, skull, cuirass, arms, gauntlets, breeches and their torn hem, knees, boots).
  Only the surfaces change. The masters are projected as paint onto that mesh. Maestro's sword and mace, horns and
  crouched pose are NOT drawn.

## Tiers (each differs in parts: one master set per tier, see `TIERS.md`)

| Tier | Monster | Maestro set | Folder |
|---|---|---|---|
| A | Blight Skeleton (799) | `xm1199` | `references_hd/` |
| B | Bone Knight (800) | `xm1200` | `references_hd/tier_b/` |
| C | Grave Knight (801) | `xm1201` | `references_hd/tier_c/` |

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
empty area (palette index 0) is background. **Outfit, colours and materials authority** (not shape). In view 0 the
figure faces the camera, so ITS right hand is on the IMAGE LEFT.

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
pose, same helmet, cuirass, gauntlet, breeches and boot shapes. Only the surfaces change. Transparent background, no
floor, no shadow, no text, even soft neutral studio light, semi-realistic game materials with sharp fine detail.

Common: bones are pale aged IVORY bone (about #d6ccb4, grey-brown in the joints), no brass anywhere (the base's brass
rims become the tier's metal or cloth).

### Tier A, Blight Skeleton (`xm1199`): no armour

- **Helmet dome, rim and spike**: painted as the bare bone CRANIUM (ivory skull bone with suture lines); the spike as a
  jagged bone shard. **Skull**: ivory bone.
- **Cuirass**: a ragged sleeveless SHIRT of faded pale BLUE-GREY linen (about #9fb2b8), torn and holed, with dried
  blood stains (dark red-brown) and a thin dark leather strap diagonally across the chest from the right shoulder; the
  rib bones show through the larger holes.
- **Gauntlets**: bone hands and wrists wrapped in rust-red BLOODY BANDAGE strips (about #8a3a2c) around the forearm;
  the fingers bare bone.
- **Breeches**: tattered dark MAROON-RED cloth rags (about #5a1a1c), long torn strips, frayed hem.
- **Boots**: wrapped in the same dark maroon rags and torn cloth strips down to the feet; bone toes at the front.

### Tier B, Bone Knight (`xm1200`)

- **Helmet**: RUSTY dark STEEL (about #5a4a46 with orange-red rust #8a3a22 and blood-red stains), a ring of short
  spikes round the rim, the top spike rusty steel. **Skull**: ivory bone.
- **Cuirass, rims and collar**: RUSTY dark steel plate, blotched with red rust and dried blood, dark iron rivets; a thin
  leather strap across the chest.
- **Gauntlets**: rusty steel vambraces with short spikes; bone fingers.
- **Breeches**: torn greyish MAUVE-BROWN cloth rags (about #7a6464).
- **Boots**: rusty steel greaves and sabatons, blood stained.

### Tier C, Grave Knight (`xm1201`)

- **Helmet**: dark RUSTED IRON (about #4a3a36, heavy red rust #7a2a1a), riveted, the rim with two curled horn bases
  painted at the sides, the top spike rusty iron. **Skull**: darkened, stained ivory bone in the eye sockets and jaw.
- **Cuirass, rims and collar**: heavy dark rusted iron plate with rivets and a hanging iron CHAIN across the chest.
- **Gauntlets**: dark rusted iron vambraces with short spikes and articulated iron fingers.
- **Breeches**: rusted iron plate TASSETS / armoured skirt (dark iron, red rust, rivets) painted over the breeches'
  shape, its torn hem read as dented plate edges.
- **Knees and shins**: dark rusted iron (the bare bone knees painted as iron knee cops).
- **Boots**: dark rusted iron greaves and sabatons with short spikes at the knee.

Do NOT: change any outline of the base image; draw a sword, a mace, horns or spikes outside the outline; add parts the
base does not have; keep any brass, the base's purple breeches or bright steel; crop the spike, hands or feet.

Checks per image (re-run before selecting): the silhouette matches the same-named base master (overlay at the same
scale); the tier's colours and parts as the mapping; true transparent background; 1024 x 1536 portrait; for RUN 2, the
same paint as the selected tier 00, and the side views facing the stated direction.
