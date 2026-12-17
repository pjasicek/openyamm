# Codex brief: HD retexture masters for the Corrupted, Fallen and Doom Titan (757-759) (`rob_titan`, T → R, 2026-12-12)

Lane M1 of `level_generation/creatures/rise_of_baa/lanes/T2R_PLAN_20261212.md` (kind R, a retexture: a NEW PAINT on the
base's exact mesh, one paint per tier). Procedure: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_titan_claude/references_hd/` (tier A) and
its `tier_b/`, `tier_c/` folders. Do not edit any other file, do not run builds, do not call Meshy.

## Base (the shape authority)

- Installed model: `assets_source/worlds/mm7/models/mm7_m414.glb`, sha256
  `aad98e82544d080c79d480b83cac7388f8d30410bda34906b055a389801ba1c1`. It equals
  `level_generation/creatures/lod_repair_claude/export/mm7_m414.glb` (sha256 match, `rise_of_baa/work_m1/match_bases.txt`);
  its body was painted from these masters (`mm7_m414_claude/creature_3d_progress.json`, body_retexture_v1).
- Base masters: `level_generation/creatures/mm7_m414_claude/references_hd/` `00_three_quarter.png` … `04_right.png`
  (sha256 00 `d4671e31`, 01 `1eda7940`, 02 `d17422ce`, 03 `6b7437e7`, 04 `f3ae10dd`), 1024 x 1536 portrait.
- The base: a huge muscular giant with pale stone-grey skin in A-pose, a blue-and-gold crested helmet with cheek
  guards (a white horsehair crest on a gold holder), a blue scale vest with gold rims, a gold belt with a lion-head
  buckle, a blue scale skirt to mid-thigh, blue bracers and tall blue greaves with gold lightning-bolt trim, gold
  sandals.
- **The base masters are "the exact body, pose and silhouette: keep; repaint only".** Each new master is an EDIT of
  the base master of the same view: same canvas (1024 x 1536 portrait), same scale, same position, same pose, every
  outline pixel kept (crest, helmet, shoulders, arms, hands, vest edge, belt, skirt hem, bracers, greaves, feet). Only
  the surfaces change. The masters are projected as paint onto that mesh, so paint outside the outline or an outline
  moved by 20 px paints the wrong place. Where a tier has no armour on a part, the armour's shape is painted as what
  the tier has there (bare skin, cloth), still inside the same outline.

## Tiers (each differs in outfit: one master set per tier, see `TIERS.md`)

| Tier | Monster | Maestro set | Folder |
|---|---|---|---|
| A | Corrupted Titan (757) | `xm1211` | `references_hd/` |
| B | Fallen Titan (758) | `xm1212` | `references_hd/tier_b/` |
| C | Doom Titan (759) | `xm1213` | `references_hd/tier_c/` |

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
empty area (palette index 0) is background. **Outfit, colours, face and materials authority** (not shape: his figure
stands wider and holds a lightning sword, which is NOT drawn). In view 0 the figure faces the camera, so ITS right hand
is on the IMAGE LEFT; views 1-3 turn its RIGHT side toward the camera.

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
pose, same proportions, same helmet, crest, vest edge, belt, skirt hem, bracers, greaves and feet shapes. Only the
surfaces change. Transparent background, no floor, no shadow, no text, even soft neutral studio light (no dark
vignette, no coloured glow, no lightning), semi-realistic game materials with sharp fine detail.

### Tier A, Corrupted Titan (`xm1211`)

- **Skin** (everywhere bare, and every part below that A does not wear): pale cool grey MARBLE-like skin (about
  #c9c2be, darker #9e9794 in the muscle recesses, faint fine grey veining), the base's muscle relief.
- **Helmet**: polished GOLD-BRONZE with fine engraved scrollwork, the same helmet shape and cheek guards; the face
  inside it grey marble skin, pale eyes.
- **Crest**: DARK RED horsehair (about #6a1512, deep crimson strands).
- **Scale vest** (chest, back, its gold rims): BARE CHEST and back: the marble skin with the base's muscles; no
  scales, no rims.
- **Belt**: the rolled waistband of the loincloth (the same striped cloth).
- **Scale skirt**: a soft cloth wrap/loincloth of OFF-WHITE linen with CORAL-RED wavy horizontal stripes (Maestro
  view 0 and 4), soft folds; no scales.
- **Bracers**: polished COPPER-bronze cuffs (about #b8644a, warm metal).
- **Greaves**: BARE shins and calves (marble skin), no metal, no bolts.
- **Sandals**: brown leather sandal straps and soles.

### Tier B, Fallen Titan (`xm1212`)

- **Skin**: pale grey marble-like skin as tier A (about #bdb6b0).
- **Helmet**: polished GOLD-BRONZE with engraved scrollwork; **crest** BROWN-BRONZE bristles (about #5a4128).
- **Scale vest**: GOLDEN-BRONZE armour of overlapping leaf-shaped scales (about #b08a4c, darker #6e5230 between the
  scales), bronze rims.
- **Belt**: polished GOLD with a round boss buckle.
- **Scale skirt**: the same golden-bronze leaf scales.
- **Bracers**: bare forearms (marble skin), no metal.
- **Greaves**: tall boots of DARK blackened leather with polished GOLD-BRONZE front plates and gold straps (Maestro
  view 0).
- **Sandals**: gold-bronze soles and straps.

### Tier C, Doom Titan (`xm1213`)

- **Skin**: BLUE-GREY mottled stone skin (about #5c7396, darker #3e5070 in the recesses, cloudy stone mottling).
- **Helmet**: deep ROYAL-BLUE lacquered metal (about #2e33a0) with a thin dark edge; the face inside blue stone skin,
  pale glowing-white eyes (no glow halo).
- **Crest**: BLUE-VIOLET (about #4a35b0).
- **Scale vest**: BARE CHEST and back (blue stone skin), no scales, no rims.
- **Belt**: BRONZE with a square buckle.
- **Scale skirt**: a ROYAL-BLUE cloth kilt (about #3f4cc8) with a row of small WHITE triangles along the hem and the
  front edges (Maestro view 0), a narrow PURPLE loincloth panel at the front centre, two short BRONZE leather flaps at
  the hips.
- **Bracers**: bronze cuffs with blue inlay.
- **Greaves**: BLUE-VIOLET metal (about #4434a8) with bronze edges.
- **Sandals**: pale silver-white.

Do NOT: change any outline of the base image; draw a sword, lightning or any held object; open or close the hands
differently from the base; add wings, capes, pouches or armour the tier does not list; keep any of the base's blue
scale armour on a part the tier lists as skin or cloth; keep the base's gold lightning bolts; crop the crest or feet.

Checks per image (re-run before selecting): the silhouette matches the same-named base master (overlay at the same
scale); the tier's colours, materials and bare parts as the mapping; true transparent background; 1024 x 1536
portrait; for RUN 2, the same paint as the selected tier 00, and the side views facing the stated direction.
