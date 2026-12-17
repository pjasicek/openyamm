# Codex brief: HD retexture masters for the Veteran, Zealot and Executioner of Baa (718-719, 723) (`rob_plate_woman`)

Lane L1 of `level_generation/creatures/rise_of_baa/ORCHESTRATOR.md` (kind R, a retexture: a NEW PAINT on an existing
3D model's exact geometry). Procedure: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_plate_woman_claude/references_hd/` (and its `tier_b/`) (and its `tier_c/`). Do
not edit any other file, do not run builds, do not call Meshy.

## Base (the shape authority)

- Installed model: `assets_source/worlds/mm7/models/mm7_m230.glb`, sha256 `add4d66a4067b113e710a271b33afb160d0f12d66e2d194cb572bd0fbafb6097`. It equals
  `level_generation/creatures/gait_rollout_20261031/h07/export/mm7_m230.glb` (sha256 match, 2026-12-10).
- Base masters: `level_generation/creatures/mm7_m230_claude/references_hd/` `00_three_quarter.png` … `04_right.png` (sha256 00 `e4fa682e`, 01 `8afe57ca`, 02 `c4a13e05`, 03 `f4367159`, 04 `2c6ac0ba`).
  The export (gait roll-out of 2026-10-31) keeps the mesh built from the `mm7_m230_claude` masters.
- The base: a knight in full steel plate with gold trim: a closed steel great helm with a tall green-and-white plume, steel pauldrons and arms, a white tabard with green quarters and a red-flower and green-leaf pattern hanging to the knees in front and behind, a brown belt, gold knee cops, steel sabatons.
- **The base masters are "the exact body, pose and silhouette: keep; repaint only".** Each new master is an EDIT of
  the base master of the same view: same canvas (1024 x 1536 portrait), same scale, same position, same pose, every outline
  pixel kept (head, hair, collar, shoulders, sleeves, hands, belt, hem, legs, feet). Only the surfaces change. The
  masters are projected as paint onto that mesh, so paint outside the outline or an outline moved by 20 px paints the
  wrong place.

## Tiers

| Tier | Monster | Maestro set | Folder |
|---|---|---|---|
| A | Veteran of Baa (718) | `xm1055` | `references_hd/` |
| B | Zealot of Baa (719) | `xm1056` | `references_hd/tier_b/` |
| C | Executioner of Baa (723) | `xm1057` | `references_hd/tier_c/` |

The three sets differ in outfit (A silver scale armour and an open helmet; B blue scale armour and no helmet; C silver-and-gold plate with a closed helmet): three master sets, separate paints on the same mesh. The base is a man in a closed great helm: the helm and its plume are mesh, so every tier keeps a helmet (coordinator, 2026-12-10). Tier B's bare head with long dark hair cannot be painted on it: B gets an open-faced helmet in Maestro's tier-B blue steel, a difference from Maestro. A's and B's faces are painted in the helm's face opening; C's helm stays closed. The plume becomes a horsehair crest in the tier's colours. The swords and C's spiked pauldron tips are not drawn.

## Runs

- **RUN 1 (per tier)**: ONLY that tier's `00_three_quarter.png`, an edit of the base `00_three_quarter.png`. Stop
  after it, with the records.
- **RUN 2 (per tier, after Claude's gate)**: `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png`, each an
  edit of the base master of the same name, with the selected tier 00 as the paint authority.
- At most ONE corrective regeneration per view. Before selecting, compare each draft's alpha mask with the base
  master of that view at the same canvas: Claude's gate (`rise_of_baa/scripts/outline_fit.py`) needs an alpha IoU of
  at least 0.95 for 01-04 (after at most one uniform scale and offset); pick the closer draft.
- Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha (Claude zeroes
  the RGB under alpha 0 afterwards).

## Inputs

RUN 1 (tier X): 1. the base `00_three_quarter.png` (**the image to edit: keep every outline pixel; repaint only**);
2. the tier's `level_generation/creatures/rise_of_baa/native/<set>/standing_views.png`: Maestro's ORIGINAL five-view
sheet, left to right view 0 front, 1 front three-quarter, 2 side, 3 rear three-quarter, 4 back. Transparent PNG: the
empty area (palette index 0) is background. **Outfit, colours, face and materials authority** (not shape: the figure
has another pose and cut and may hold a weapon). In view 0 the figure faces the camera, so ITS right hand is on the IMAGE
LEFT; views 1-3 turn its RIGHT side toward the camera.

RUN 2 (tier X): 1.-4. the base masters `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png` (each the image to
edit for the same-named output: keep every outline pixel; repaint only); 5. the selected tier `00_three_quarter.png`
(paint authority); 6. the tier's `standing_views.png`.

## Deliverables per tier (transparent background, 1024 x 1536 portrait, unresized returns)

`00_three_quarter.png`, `01_front.png` (the figure's RIGHT hand on the IMAGE LEFT), `02_back.png`, `03_left.png` (its LEFT side,
facing IMAGE LEFT), `04_right.png` (its RIGHT side, facing IMAGE RIGHT): the same views as the base masters of the same
names. Also `generation_runs.json` in the tier folder (id, prompt, inputs with sha256, output path, selected flag,
reason, alpha IoU against the base, superseded runs) and, after RUN 2, a `selected_views_review.png` contact sheet.
Raw drafts in `raw/` of the tier folder.

## Prompt content (adapt per view and tier)

TASK CONTEXT: FANTASY-GAME ASSET RESTORATION. Repaint an existing 3D game character's reference image so that its
outfit takes the colours, patterns and materials of an existing game unit (the supplied original low-resolution
sprites), as a texture reference for that SAME 3D model. Keep every outline of the base image exactly: same body, same
pose, same proportions, same head, collar, sleeves, hem, legs and feet shapes. Only the surfaces change. Transparent
background, no floor, no shadow, no text, even soft neutral studio light (no dark vignette, no coloured glow),
semi-realistic game materials with sharp fine detail.

Mapping of the base's parts to the new outfit:

All tiers: a WOMAN under the armour (slimmer face where the face shows); the outline stays the base's
(helm, plume, pauldrons, tabard panels, legs). The plume becomes a long horsehair crest (A white-silver, B dark blue,
C black). The tabard panels become armoured skirt panels (tassets) of the tier's armour, front and back.

Tier A, Veteran (`xm1055`): the great helm painted as a polished STEEL open-faced helmet: the face plate area shows
her face (fair skin, calm, pale blue eyes) framed by steel cheek guards, a strand of BLOND hair painted at the
temples; the chest and arms SILVER chain-scale armour (small overlapping silver scales) with polished steel plate
edges; the pauldrons polished steel; the tabard panels silver scale tassets with steel rims; the legs dark grey-black
leather with polished steel knee cops and greaves; sabatons steel; gauntlets steel.

Tier B, Zealot (`xm1056`): the great helm painted as an open-faced helmet of BLUE steel (Maestro's tier-B metallic
blue): her face (light olive skin, dark eyes) framed by the cheek guards, DARK brown hair at the temples; the whole
body BLUE metallic scale armour (overlapping blue scales, a sheen), darker blue plate edges; dark navy leather gloves;
the tabard panels blue scale tassets; legs blue scale; feet brown leather boots.

Tier C, Executioner (`xm1057`): the great helm a CLOSED polished silver helm with a gold-trimmed visor slit; the chest
a polished silver breastplate with GOLD trim and gold curved accents; the pauldrons silver with gold edges (their
spike tips are not drawn); the arms silver plate with bronze-brown leather under-sleeves; the tabard panels white-
silver CHAINMAIL skirt panels with silver plate rims; the knee cops GOLD; legs silver plate; sabatons silver.

Do NOT: change any outline of the base image (except where the mapping says so); draw a weapon, shield, staff or held
object; open or close the hands differently from the base; add capes, pouches, armour pieces or hair that the
mapping does not list; keep any of the base's old colours or emblems; paint scale, pebble or reptile texture on skin;
crop the head or feet.

Checks per image (re-run before selecting): the silhouette matches the same-named base master (overlay at the same
scale); the tier's colours, emblems and materials as the mapping; true transparent background; 1024 x 1536; for RUN 2,
the same paint as the selected tier 00, and the side views facing the stated direction.
