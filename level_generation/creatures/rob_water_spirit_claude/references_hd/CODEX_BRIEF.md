# Codex brief: HD retexture masters for the Murky, Abyssal Elemental and Sea Witch (811-813) (`rob_water_spirit`)

Lane L1 of `level_generation/creatures/rise_of_baa/ORCHESTRATOR.md` (kind V, a variant: the base's body and pose with new parts; a NEW PAINT for the body and the parts). Procedure: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_water_spirit_claude/references_hd/` (and its `tier_b/`) (and its `tier_c/`). Do
not edit any other file, do not run builds, do not call Meshy.

## Base (the shape authority)

- Installed model: `assets_source/worlds/mm7/models/mm7_m282.glb`, sha256 `50f7411cee8392d93994b98088ca7ccbd72e3e1c4ae75e8efafa0c76064bf7b1`. It equals
  `level_generation/creatures/mm7_m282_attack_claude/export/mm7_m282.glb` (sha256 match, 2026-12-10).
- Base masters: `level_generation/creatures/mm7_m282_claude/references_hd/` `00_three_quarter.png` … `04_right.png` (sha256 00 `a807d782`, 01 `4f35345c`, 02 `c2002e6a`, 03 `229e38e1`, 04 `882b982f`).
  The export (attack pass) keeps the mesh built from the `mm7_m282_claude` masters (the gorgon retexture shares this base).
- The base: a gorgon: a woman's upper body with blue-grey skin, a head of green-and-gold snakes for hair, a silver scale bra with a gold rim, gold armbands, a long green scaled snake tail with a lavender belly ending in a ringed rattle, a quiver on her back.
- **The base masters are "the exact body, pose and silhouette: keep; repaint only".** Each new master is an EDIT of
  the base master of the same view: same canvas (1536 x 1024 landscape), same scale, same position, same pose, every outline
  pixel kept (head, hair, collar, shoulders, sleeves, hands, belt, hem, legs, feet). Only the surfaces change. The
  masters are projected as paint onto that mesh, so paint outside the outline or an outline moved by 20 px paints the
  wrong place.

## New parts (kind V)

- **No snake hair, no quiver** (drawn in place): the head is a smooth bald fish-like head of the same size,
  a flat nose, a wide lipless mouth, large dark eyes; the quiver is gone (the back is plain skin).
- **Fluke** (drawn in place): the rattle at the tail tip becomes a broad two-lobed FISH TAIL FIN (a fluke as wide as
  the hips), seen edge-on where the tail points at the camera.
- **Head fins per tier** (drawn in place, above and behind the head, inside the canvas): A one tall thin CREST fin
  from the brow over the crown to the nape; B a CROWN of thin spiny fin rays standing up around the head, and a pair
  of spiny HIP fins at the waist; C a large fan-shaped FRILLED fin HOOD rising behind the head, about one and a half
  heads tall.
- Everything else keeps the base outline: arms, hands, torso, the tail's curve.

## Tiers

| Tier | Monster | Maestro set | Folder |
|---|---|---|---|
| A | Murky Elemental (811) | `xm1046` | `references_hd/` |
| B | Abyssal Elemental (812) | `xm1047` | `references_hd/tier_b/` |
| C | Sea Witch (813) | `xm1048` | `references_hd/tier_c/` |

The three sets differ in outfit (A smooth aqua skin, one head crest fin; B marbled deep blue, a spiky fin crown and hip fins; C a dark marbled body, a large frilled fin hood and a cloth sash): three master sets. The variant cuts the snake hair, the quiver and the tail's rattle, and adds a fish FLUKE at the tail tip and each tier's head fins (tiers hide the fins they lack). The body, arms and tail curve keep the base outline.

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

All tiers: one smooth aquatic skin over the whole body and tail, fine fish scales on the tail only; the
bra becomes smooth scaled skin plates in the body colour (no nipples, no garment); the gold armbands are skin; the
fins thin and translucent with darker rays.

Tier A, Murky Elemental (`xm1046`): pale AQUA-turquoise skin, glossy, darker turquoise on the back, a slightly deeper
blue-green fluke; no markings.

Tier B, Abyssal Elemental (`xm1047`): deep BLUE skin marbled with white-violet swirls like stormy water, a glossy
sheen; the fins dark blue with white-violet edges.

Tier C, Sea Witch (`xm1048`): dark NAVY-cyan skin marbled with bright cyan streaks; a glowing VIOLET-purple pattern
down the belly and tail front; a pale silver-white cloth SASH tied round the hips with hanging ends; the fin hood
dark navy with cyan-white rays.

Do NOT: change any outline of the base image (except where the mapping says so); draw a weapon, shield, staff or held
object; open or close the hands differently from the base; add capes, pouches, armour pieces or hair that the
mapping does not list; keep any of the base's old colours or emblems; paint scale, pebble or reptile texture on skin;
crop the head or feet.

Checks per image (re-run before selecting): the silhouette matches the same-named base master (overlay at the same
scale); the tier's colours, emblems and materials as the mapping; true transparent background; 1536 x 1024 landscape; for RUN 2,
the same paint as the selected tier 00, and the side views facing the stated direction.
