# Codex brief: HD retexture masters for the Blooddrinker (739) (`rob_blooddrinker`)

Lane L1 of `level_generation/creatures/rise_of_baa/ORCHESTRATOR.md` (kind V, a variant: the base's body and pose with new parts; a NEW PAINT for the body and the parts). Procedure: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_blooddrinker_claude/references_hd/` (and its `prop_wings/`). Do
not edit any other file, do not run builds, do not call Meshy.

## Base (the shape authority)

- Installed model: `assets_source/worlds/mm8/models/mm8_m468.glb`, sha256 `1cd4f6b992ae5ab7f77bae78a98fb33b3d7369fc85f865f093d1ffdd8aa3125f`. It equals
  `level_generation/creatures/gait_rollout_20261031/h21/export/mm8_m468.glb` (sha256 match, 2026-12-10).
- Base masters: `level_generation/creatures/mm8_m468_claude/references_hd/` `00_three_quarter.png` … `04_right.png` (sha256 00 `d850517f`, 01 `c7456931`, 02 `8c6b4036`, 03 `b9b845d0`, 04 `c78f66ec`).
  The export (gait roll-out of 2026-10-31) keeps the mesh built from the `mm8_m468_claude` masters (the plain names, not the `_v1` draft).
- The base: a pale blue-skinned vampire ghoul: a bald head with pointed ears and fangs, a ragged red-brown leather vest, small bat-wing fins on the shoulders, ragged green trousers with a belt, long clawed hands and bare clawed feet.
- **The base masters are "the exact body, pose and silhouette: keep; repaint only".** Each new master is an EDIT of
  the base master of the same view: same canvas (1024 x 1536 portrait), same scale, same position, same pose, every outline
  pixel kept (head, hair, collar, shoulders, sleeves, hands, belt, hem, legs, feet). Only the surfaces change. The
  masters are projected as paint onto that mesh, so paint outside the outline or an outline moved by 20 px paints the
  wrong place.

## New parts (kind V)

- **Bat wings** (NOT drawn on the body views; drawn alone in `prop_wings/`): a pair of large leathery BAT
  wings, each with a long arm bone and four long finger bones fanning out, a thin tan-brown semi-translucent membrane
  between them with a scalloped trailing edge, a small hooked thumb claw at the wrist joint. Spread wide and slightly
  lowered as in Maestro's frames (the span about three times the body's shoulder width), mirror-symmetric, joined by a
  small root plate where they meet the upper back. Prop views: 00 front-right three-quarter, 01 front, 02 back.
- On the body views the base's shoulder fins stay (their outline), painted as the same tan membrane.

## Tiers

| Tier | Monster | Maestro set | Folder |
|---|---|---|---|
| A | Blooddrinker (739) | `xm1217` | `references_hd/` |

One monster, one sprite set `xm1217`: one master set for the body and one for the wings alone (`prop_wings/`). The bat wings reach far beyond the base canvas, so they are not drawn on the body views (ORCHESTRATOR.md §4.1); they get bones on the base rig (§5) and are placed by the shoulder landmarks. The base's small shoulder fins are their roots and are painted as wing membrane.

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
- **PROP RUN (after the tier 00 named below passed Claude's gate)**: `prop_wings/00_three_quarter.png`, then
  `prop_wings/01_front.png` and `prop_wings/02_back.png` with the prop 00 as an extra input: the part ALONE, 1536 x 1024
  landscape, no body, as described in "New parts". The tier named: A.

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

- Head: a HUMAN man, light skin, short brown hair (painted on the bald scalp, close to the head), a normal
  face, pale with blood at the mouth and chin; the ears painted as skin (no change of outline).
- Skin everywhere: light, natural human skin (no blue); the clawed fingers and toes keep their outline, with BLOOD-RED
  hands up to the wrist.
- The ragged vest: a sleeveless WHITE-cream satin waistcoat with a high stand collar, buttoned down the front, its
  ragged edges painted as a straight hem.
- The trousers: tight glossy BLACK leather trousers with a WHITE stripe down the outer side seam; the belt black.
- Feet: bare.

Do NOT: change any outline of the base image (except where the mapping says so); draw a weapon, shield, staff or held
object; open or close the hands differently from the base; add capes, pouches, armour pieces or hair that the
mapping does not list; keep any of the base's old colours or emblems; paint scale, pebble or reptile texture on skin;
crop the head or feet.

Checks per image (re-run before selecting): the silhouette matches the same-named base master (overlay at the same
scale); the tier's colours, emblems and materials as the mapping; true transparent background; 1024 x 1536 portrait; for RUN 2,
the same paint as the selected tier 00, and the side views facing the stated direction.
