# Codex brief: HD retexture masters for the Venom, Corrupted and Dread Manticore (802-804) (`rob_manticore`)

Lane L1 of `level_generation/creatures/rise_of_baa/ORCHESTRATOR.md` (kind V, a variant: the base's body and pose with new parts; a NEW PAINT for the body and the parts). Procedure: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_manticore_claude/references_hd/` (and its `tier_b/`) (and its `tier_c/`) (and its `prop_wings/`). Do
not edit any other file, do not run builds, do not call Meshy.

## Base (the shape authority)

- Installed model: `assets_source/worlds/mm7/models/mm7_m278.glb`, sha256 `8f238b9b2386ea7b942ea21e2fa386ef034688a11857889ce80b464de0fe257b`. It equals
  `level_generation/creatures/mm7_m278_lodrepair_claude/export/mm7_m278.glb` (sha256 match, 2026-12-10).
- Base masters: `level_generation/creatures/mm7_m278_claude/references_hd/` `00_three_quarter.png` … `04_right.png` (sha256 00 `7f015622`, 01 `565f3b1f`, 02 `f8f43af3`, 03 `7646840a`, 04 `2beb619f`).
  The export is the LOD repair of the `mm7_m278_claude` mesh (its texpass project holds byte copies of 01-04).
- The base: a lion-bodied manticore: a pale cream-tan lion body, a huge shaggy mane of cream and dark red spiky fur around the head and chest, a snarling dog-like face with fangs, a segmented bronze scorpion tail curled up over the back, black claws.
- **The base masters are "the exact body, pose and silhouette: keep; repaint only".** Each new master is an EDIT of
  the base master of the same view: same canvas (1536 x 1024 landscape), same scale, same position, same pose, every outline
  pixel kept (head, hair, collar, shoulders, sleeves, hands, belt, hem, legs, feet). Only the surfaces change. The
  masters are projected as paint onto that mesh, so paint outside the outline or an outline moved by 20 px paints the
  wrong place.

## New parts (kind V)

- **Bat wings** (NOT drawn on the body views; drawn alone in `prop_wings/` from tier A): a pair of
  large leathery bat wings raised high and spread (Maestro's standing pose), each with a long arm bone and three or
  four finger bones, a thin membrane between them, a small claw at the wrist; tier A's colour: golden TAN membrane
  with darker tan-brown bones. Mirror-symmetric, joined by a small root plate where they meet the shoulders. Prop
  views: 00 front-right three-quarter, 01 front, 02 back.
- On the body views nothing is added: the mane and back keep the base outline.

## Tiers

| Tier | Monster | Maestro set | Folder |
|---|---|---|---|
| A | Venom Manticore (802) | `xm1097` | `references_hd/` |
| B | Corrupted Manticore (803) | `xm1098` | `references_hd/tier_b/` |
| C | Dread Manticore (804) | `xm1099` | `references_hd/tier_c/` |

The three sets differ in pattern (A tan with a red mane and a goblin face; B red with a brown mane and a goblin face; C mottled brown with a lion's face and mane): three body master sets on the same mesh. The faces are head paint (ORCHESTRATOR.md §5). The wings are one shape in all three sets (A tan, B red, C white membrane on red bones): one prop set from tier A, B and C by region mask and ramps. Maestro's tier A has a thin tail with a spade tip; the variant keeps the base's scorpion tail for all tiers (one mesh), painted as tan flesh on A, a difference from Maestro.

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

## Deliverables per tier (transparent background, 1536 x 1024 landscape, unresized returns)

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

All tiers: the body keeps its lion outline, the mane its spiky outline, the tail its segments.

Tier A, Venom Manticore (`xm1097`): the body smooth golden-TAN hide, lighter belly; the mane dark RED shaggy hair; the
face a GOBLIN's: green-tan skin, a broad flat nose, small yellow eyes, a wide grinning mouth with small teeth, pointed
ears (painted on the base's face and ears); the tail tan FLESH with soft segments (no shell sheen); claws RED.

Tier B, Corrupted Manticore (`xm1098`): the body deep RED hide; the mane BROWN shaggy hair; the face a red-skinned
GOBLIN's (as A, in red, a lighter red muzzle); the tail glossy dark BROWN chitin segments with dark RED joints near the
body; claws dark red.

Tier C, Dread Manticore (`xm1099`): the body mottled BROWN fur with darker spots; the mane a thick shaggy brown-grey
LION mane; the face a male LION's (tawny, dark nose, pale whiskers, fangs); the tail dark brown chitin with red-brown
joints; claws dark.

Do NOT: change any outline of the base image (except where the mapping says so); draw a weapon, shield, staff or held
object; open or close the hands differently from the base; add capes, pouches, armour pieces or hair that the
mapping does not list; keep any of the base's old colours or emblems; paint scale, pebble or reptile texture on skin;
crop the head or feet.

Checks per image (re-run before selecting): the silhouette matches the same-named base master (overlay at the same
scale); the tier's colours, emblems and materials as the mapping; true transparent background; 1536 x 1024 landscape; for RUN 2,
the same paint as the selected tier 00, and the side views facing the stated direction.
