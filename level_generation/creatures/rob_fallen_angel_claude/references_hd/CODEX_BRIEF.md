# Codex brief: HD retexture masters for the Fallen Angel (656) (`rob_fallen_angel`)

Lane L1 of `level_generation/creatures/rise_of_baa/ORCHESTRATOR.md` (kind V, a variant: the base's body and pose with new parts; a NEW PAINT for the body and the parts). Procedure: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_fallen_angel_claude/references_hd/`. Do
not edit any other file, do not run builds, do not call Meshy.

## Base (the shape authority)

- Installed model: `assets_source/worlds/mm7/models/mm7_m150.glb`, sha256 `4188bfa7275880aeb43c6b9924d8cc4b0d1e3efcd9f70745377a1882665aea04`. It equals
  `level_generation/creatures/lod_repair_claude/export/mm7_m150.glb` (sha256 match, 2026-12-10).
- Base masters: `level_generation/creatures/mm7_m150_claude/references_hd/` `00_three_quarter.png` … `04_right.png` (sha256 00 `0d1dd599`, 01 `8dd77fd9`, 02 `8ff9610a`, 03 `33f76094`, 04 `f8f6018a`).
  The export is the LOD repair of the `mm7_m150_claude` mesh (the Corrupted Angel's base too).
- The base: an armoured angel with huge spread lavender-white wings: a gold winged helmet with a crest, a dark steel breastplate with gold trim, gold bracers, a green kilt with brown leather straps, steel greaves, brown sandals, tanned muscular arms.
- **The base masters are "the exact body, pose and silhouette: keep; repaint only".** Each new master is an EDIT of
  the base master of the same view: same canvas (1536 x 1024 landscape), same scale, same position, same pose, every outline
  pixel kept (head, hair, collar, shoulders, sleeves, hands, belt, hem, legs, feet). Only the surfaces change. The
  masters are projected as paint onto that mesh, so paint outside the outline or an outline moved by 20 px paints the
  wrong place.

## New parts (kind V)

- **Robe over the legs** (drawn in place): the kilt and the legs become one long WHITE linen robe that falls
  straight from the waist to just above the ankles, a little wider than the legs (one cloth tube, no slit), with a
  thin pale-blue hem line; only the bare feet show below it. In the side views the robe hangs as one piece in front
  of and behind the legs.
- **Head** (drawn in place): no helmet, no crest, no helmet winglets: long straight BLACK hair, parted in the middle,
  falling past the shoulders to the shoulder blades; a strong tanned face, dark eyes, no beard.
- Everything else (arms, wings, torso, the hands) keeps the base outline exactly.

## Tiers

| Tier | Monster | Maestro set | Folder |
|---|---|---|---|
| A | Fallen Angel (656) | `xm1001` | `references_hd/` |

One monster, one sprite set `xm1001`: one master set. The variant adds a long robe over the legs (a moving cloth part with bones, ORCHESTRATOR.md §5) and replaces the winged helmet with long hair. The base's spread wings keep their outline (Maestro's are folded: the base pose wins). The sword is a prop.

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

- The breastplate and shoulders: the robe's upper part, WHITE linen, sleeveless (bare tanned arms from the
  shoulder), a round neck; on the chest a large royal-BLUE heraldic SHIELD with a white rampant griffin (Maestro).
- The belt: a thin white-grey cord tied at the waist, two cords hanging in front.
- The bracers: bare tanned forearms (no metal).
- The sandals: bare feet.
- The wings: soft WHITE-GREY feathers, darker ash-grey toward the outer flight feathers and tips (no lavender, no
  blue), the same feather layout and outline.

Do NOT: change any outline of the base image (except where the mapping says so); draw a weapon, shield, staff or held
object; open or close the hands differently from the base; add capes, pouches, armour pieces or hair that the
mapping does not list; keep any of the base's old colours or emblems; paint scale, pebble or reptile texture on skin;
crop the head or feet.

Checks per image (re-run before selecting): the silhouette matches the same-named base master (overlay at the same
scale); the tier's colours, emblems and materials as the mapping; true transparent background; 1536 x 1024 landscape; for RUN 2,
the same paint as the selected tier 00, and the side views facing the stated direction.
