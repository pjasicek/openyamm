# Codex brief: HD retexture masters for the Infected Dead and Putrid Walker (772-773) (`rob_zombie` tiers A and B, T → R, 2026-12-12)

Lane M1 of `level_generation/creatures/rise_of_baa/lanes/T2R_PLAN_20261212.md` (kind R, a retexture: a NEW PAINT on the
base's exact mesh, one paint per tier). Procedure: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.
Tier C (Plague Zombie) is lane L1's V work in `references_hd/` itself: this brief does NOT touch it.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_zombie_claude/references_hd/tier_a/` and
`references_hd/tier_b/`. Do not edit any other file (not `references_hd/` top level, not its `part_*` folders), do not
run builds, do not call Meshy.

## Base (the shape authority)

- Installed model: `assets_source/worlds/mm7/models/mm7_m438.glb`, sha256
  `a375a76f91e2a22f73344f95cbece6a409b4179daa5d38be059f200279da6677` = the `gait_rollout_20261031/h09` export of the
  `mm7_m438_claude` mesh (`rise_of_baa/work_m1/match_bases.txt`).
- Base masters: `level_generation/creatures/mm7_m438_claude/references_hd/` `00_three_quarter.png` … `04_right.png`
  (sha256 00 `9cd5c0f7`, 01 `27823c2a`, 02 `4cc6cf4c`, 03 `a5b41ab6`, 04 `b228c78f`), 1024 x 1536 portrait.
- The base: a gaunt zombie with very short grey hair and a tan cloth headband, grey dead skin, bloody wounds on the
  chest and a torn wound on the right flank, his RIGHT forearm ending in a ragged bloody stump below the elbow (the
  held forearm is a separate model), a white rope belt, loose olive-brown trousers with small bloody tears, its RIGHT
  trouser leg torn away below the knee showing a bloody flayed shin, bare feet.
- **The base masters are "the exact body, pose and silhouette: keep; repaint only".** Each new master is an EDIT of
  the base master of the same view: same canvas (1024 x 1536 portrait), same scale, same position, same pose, every
  outline pixel kept (head, arms, stump, hands, belt, trousers and their hems, shin, feet). Only the surfaces change.
  Maestro's held forearm and cleaver are NOT drawn.

## Tiers (each differs in pattern: one master set per tier, see `TIERS.md`)

| Tier | Monster | Maestro set | Folder |
|---|---|---|---|
| A | Infected Dead (772) | `xm1229` | `references_hd/tier_a/` |
| B | Putrid Walker (773) | `xm1230` | `references_hd/tier_b/` |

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
empty area (palette index 0) is background. **Outfit, colours, face and materials authority** (not shape). In view 0
the figure faces the camera, so ITS right hand is on the IMAGE LEFT.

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
pose, same head, stump, hands, belt, trousers and feet shapes. Only the surfaces change. Transparent background, no
floor, no shadow, no text, even soft neutral studio light, semi-realistic game materials with sharp fine detail.

### Tier A, Infected Dead (`xm1229`)

- **Skin** (head, torso, arms, hands, feet): dark rotting GREY-BROWN skin (about #4b4639, darker #2e2a22, olive-brown
  blotches), mottled and leathery.
- **Headband**: painted as the same skin (no cloth); the short hair dark grey.
- **Eyes**: glowing pale WHITE, the mouth open dark.
- **Chest and belly** (a stylised fantasy undead, like a classic game skeleton-zombie; no gore detail, no wet blood):
  a large area of the chest where the rotted skin has crumbled away from the collarbones to the navel, showing pale
  weathered grey-white RIB BONES over dry, dark maroon-brown shrivelled tissue in shadow, the skin edges dry and
  papery; the flank mark as the base, dry and dark.
- **Arms**: dry dark-maroon rings of withered tissue round both arms just above the elbows (Maestro); the RIGHT stump
  as the base, dry and dark maroon-brown; the LEFT forearm and hand the dark skin.
- **Belt**: a dark RED leather belt (about #7a1a18) with small steel buckles, over a dark green cloth waistband.
- **Trousers**: ragged BLACK-BROWN cloth trousers (about #1a1613, slightly lighter brown highlights) in the base
  trousers' own shape (Claude's gate, 2026-12-12: the selected 00 keeps its LEFT leg full length with a frayed hem at
  the ankle, its RIGHT leg (the IMAGE-LEFT leg in the front view) torn away at mid-shin as the base), a few stitched patches; its RIGHT bare shin dark skin
  with a thin dry dark-red scar.

### Tier B, Putrid Walker (`xm1230`)

- **Skin**: pale cold LAVENDER-GREY skin (about #9c96a2, darker #6e6878 in the recesses, purple-grey around the eyes),
  waxy.
- **Headband**: painted as the same skin; the short hair pale grey.
- **Eyes**: dead pale; the mouth open dark.
- **Chest**: a crude dark STITCHED seam running down from the left collarbone across the chest; on the RIGHT flank
  (the base's flank wound) a large open wound exposing pale yellowed RIBS with dark red blood (Maestro view 0): stylised and dry, dark maroon-brown, no gore detail.
- **Arms**: the RIGHT stump as a dark-red ragged cut; the LEFT arm and hand pale skin.
- **Belt**: a RED leather belt with small steel buckles.
- **Trousers**: dark BROWN cloth breeches (about #2f2522) to just below the knees, frayed hems.
- **RIGHT shin** (the IMAGE-LEFT leg in the front view) (the base's torn trouser leg and flayed shin): a carved pale BONE PEG LEG (yellowed bone, about
  #c8b896) from the knee to the ankle; the foot below it pale skin.

Do NOT: change any outline of the base image; draw a held forearm, a cleaver or any held object; add parts the base
does not have; keep the base's olive trousers, white rope belt or tan headband; crop the head, stump or feet.

Checks per image (re-run before selecting): the silhouette matches the same-named base master (overlay at the same
scale); the tier's colours and wounds as the mapping; true transparent background; 1024 x 1536 portrait; for RUN 2,
the same paint as the selected tier 00, and the side views facing the stated direction.
