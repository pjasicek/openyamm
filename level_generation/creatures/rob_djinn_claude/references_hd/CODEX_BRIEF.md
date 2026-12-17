# Codex brief: HD retexture masters for the Corrupted, Withered and Fallen Djinn (766-768) (`rob_djinn`, T → R, 2026-12-12)

Lane M1 of `level_generation/creatures/rise_of_baa/lanes/T2R_PLAN_20261212.md` (kind R, a retexture: a NEW PAINT on the
base's exact mesh, one paint per tier). Procedure: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_djinn_claude/references_hd/` (tier A) and
its `tier_b/`, `tier_c/` folders. Do not edit any other file, do not run builds, do not call Meshy.

## Base (the shape authority)

- Installed model: `assets_source/worlds/mm6/models/mm6_djn.glb`, sha256
  `4b4d91f14fa4b78106e83bc7419a227087cceea797468e2dc8295fabc62eac84`. It equals the `mm6_djn_lodrepair` export
  (a LOD repair of the `mm6_djn_claude` mesh; `rise_of_baa/work_m1/match_bases.txt`). Its mesh and paint came from
  these masters (`mm6_djn_claude/creature_3d_progress.json`).
- Base masters: `level_generation/creatures/mm6_djn_claude/references_hd/` `00_three_quarter.png` … `04_right.png`
  (sha256 00 `bfcfd1fb`, 01 `ccb9ef0c`, 02 `31cdfba4`, 03 `b1012652`, 04 `19094181`), 1024 x 1536 portrait.
- The base: a muscular bald blue djinn with pointed ears, a small black topknot in a gold ring, a short black beard
  and moustache, a gold earring, wide gold upper-arm bands and narrow wrist bands set with red and green gems, a gold
  waistband, and below it a tapering spiral smoke tail of grey-silver twisted strands curling to one side.
- **The base masters are "the exact body, pose and silhouette: keep; repaint only".** Each new master is an EDIT of
  the base master of the same view: same canvas (1024 x 1536 portrait), same scale, same position, same pose, every
  outline pixel kept (topknot, ears, beard, arms, bands, hands, waistband, tail and its curl). Only the surfaces
  change. The masters are projected as paint onto that mesh, so paint outside the outline or an outline moved by 20 px
  paints the wrong place. Maestro's ponytail, cap, turban, crossed arms, seated pose and carpet are NOT drawn; they
  are painted inside the base's own shapes as the mapping says.

## Tiers (each differs in pattern: one master set per tier, see `TIERS.md`)

| Tier | Monster | Maestro set | Folder |
|---|---|---|---|
| A | Corrupted Djinn (766) | `xm1067` | `references_hd/` |
| B | Withered Djinn (767) | `xm1068` | `references_hd/tier_b/` |
| C | Fallen Djinn (768) | `xm1069` | `references_hd/tier_c/` |

## Runs

- **RUN 1 (per tier)**: ONLY that tier's `00_three_quarter.png`, an edit of the base `00_three_quarter.png`. Stop
  after it, with the records.
- **RUN 2 (per tier, after Claude's gate)**: `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png`, each an
  edit of the base master of the same name, with the selected tier 00 as the paint authority.
- At most ONE corrective regeneration per view. Before selecting, compare each draft's alpha mask with the base
  master of that view at the same canvas: Claude's gate (`rise_of_baa/scripts/outline_fit.py`) needs an alpha IoU of
  at least 0.95 for 01-04; pick the closer draft that has the tier's paint.
- Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha (Claude zeroes
  the RGB under alpha 0 afterwards). No glow or halo around the figure, not even around a flame or cloud tail.

## Inputs

RUN 1 (tier X): 1. the base `00_three_quarter.png` (**the image to edit: keep every outline pixel; repaint only**);
2. the tier's `level_generation/creatures/rise_of_baa/native/<set>/standing_views.png`: Maestro's ORIGINAL five-view
sheet, left to right view 0 front, 1 front three-quarter, 2 side, 3 rear three-quarter, 4 back. Transparent PNG: the
empty area (palette index 0) is background. **Outfit, colours and materials authority** (not shape). In view 0 the
figure faces the camera, so ITS right hand is on the IMAGE LEFT; views 1-3 turn its RIGHT side toward the camera.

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
pose, same topknot, beard, ears, bands, hands, waistband and tail shapes. Only the surfaces change. Transparent
background, no floor, no shadow, no glow, no text, even soft neutral studio light, semi-realistic game materials with
sharp fine detail.

### Tier A, Corrupted Djinn (`xm1067`)

- **Skin** (head, torso, arms, hands): cool slate GREY-BLUE (about #6b88a6, darker #4a6280), smooth.
- **Topknot**: glossy deep COBALT-BLUE hair (about #1a2aa8) with its ring gold.
- **Beard and moustache area**: painted as smooth grey-blue skin (no hair) with a calm face.
- **Brow**: a thin LAVENDER-purple circlet band round the forehead with a small gold and red jewel at the centre.
- **Chest**: a bright RED-CORAL halter top (about #e2283e): a band round the neck and a triangle down to the chest,
  with a band round the ribs and back (Maestro views 0, 4), painted on the torso.
- **Upper-arm bands**: gold, gems purple. **Wrist bands**: dark bronze with a black-gold pattern.
- **Waistband**: gold.
- **Tail**: billowing WHITE CLOUD vapour (pure white tops #f2f6fa, pale blue-grey shadows #9bb0c4), soft puffy layers
  following the tail's shape and curl.
- **Earring**: gold.

### Tier B, Withered Djinn (`xm1068`)

- **Skin**: deep saturated ROYAL BLUE (about #1d55a0, darker #123c78), muscular.
- **Eyes**: glowing YELLOW (no glow halo).
- **Topknot and scalp top**: a dark MAROON-brown cloth cap (about #5a2a22) covering the crown above the ears, its edge a
  narrow band of gold and blue studs; the topknot is the cap's pointed peak in the same maroon cloth.
- **Beard and moustache**: a thin black moustache and a short black chin goatee.
- **Chest and back**: an open sleeveless VEST of dark maroon-brown brocade with a faint damask pattern (about #4a2219),
  edged with gold piping along the front opening, the armholes and the hem (the hem just above the waistband), painted
  on the torso: the chest centre and belly bare blue skin between the vest fronts.
- **Upper-arm bands**: gold, gems blue. **Wrist bands and forearms**: a dark BRONZE forearm bracer with an engraved
  gold swirl pattern (Maestro view 0), painted around the wrist band.
- **Waistband**: gold.
- **Tail**: bright CYAN-AZURE spirit FLAME (about #2aa4e6, light #6fdcff tongues, deeper #1a68b0 inside), licking
  flame strands following the tail's spiral shape, opaque paint (no glow outside the outline).
- **Earring**: gold hoop.

### Tier C, Fallen Djinn (`xm1069`)

- **Skin**: muted GREY-BLUE (about #5f7680, darker #485a62).
- **Topknot and scalp top**: a bright RED-ORANGE silk TURBAN (about #d83a18, folds darker #8e2010) wrapped round the
  crown above the ears, with a small gold and red jewel at the front; the topknot is the turban's top knot in the same
  silk.
- **Beard and moustache**: a black curled moustache and a thin pointed chin goatee.
- **Chest and back**: an open sleeveless VEST of pale LILAC-lavender silk (about #8a86d0) with thin gold piping along the
  front opening, armholes and hem, a gold necklace at the throat; the chest centre bare skin.
- **Upper-arm bands and wrist bands**: gold, gems red.
- **Waistband**: gold with a dark brown sash.
- **Tail**: dark BROWN patterned silk TROUSER cloth (about #3a2c1e, darkest #24160d) with a subtle gold paisley
  pattern and soft folds, following the tail's spiral shape.
- **Earring**: gold.

Do NOT: change any outline of the base image; draw a ponytail, a tall cap or turban outside the head's outline,
crossed arms, legs, a carpet or a cushion; add a glow; keep the base's bright blue skin on A and C or the grey swirl
tail; crop the topknot, hands or the tail's curl.

Checks per image (re-run before selecting): the silhouette matches the same-named base master (overlay at the same
scale); the tier's colours as the mapping; true transparent background; 1024 x 1536 portrait; for RUN 2, the same
paint as the selected tier 00, and the side views facing the stated direction.
