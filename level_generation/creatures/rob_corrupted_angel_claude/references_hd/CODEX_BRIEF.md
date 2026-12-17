# Codex brief: HD retexture masters for the Corrupted Angel (658-660) (`rob_corrupted_angel`, T → R, 2026-12-12)

Lane M1 of `level_generation/creatures/rise_of_baa/lanes/T2R_PLAN_20261212.md` (kind R, a retexture: a NEW PAINT on the
base's exact mesh). Procedure: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_corrupted_angel_claude/references_hd/`.
Do not edit any other file, do not run builds, do not call Meshy.

## Base (the shape authority)

- Installed model: `assets_source/worlds/mm7/models/mm7_m150.glb`, sha256
  `4188bfa7275880aeb43c6b9924d8cc4b0d1e3efcd9f70745377a1882665aea04`. It equals
  `level_generation/creatures/lod_repair_claude/export/mm7_m150.glb` (sha256 match, `rise_of_baa/work_l1/match_batch3.txt`).
  That mesh is the **v2** Smart Topology of `mm7_m150_claude` (bare head; the helmet is a separate model), body
  retextured from the v2 masters (`mm7_m150_claude/creature_3d_progress.json`).
- Base masters: `level_generation/creatures/mm7_m150_claude/references_hd/v2/` `00_three_quarter.png` … `04_right.png`
  (sha256 00 `17af9c2f`, 01 `b96770fe`, 02 `284ab473`, 03 `b0428864`, 04 `ceb3a314`). Note: the Fallen Angel (V, 12-10)
  used the top-level v1 masters (`0d1dd599`…, helmeted head), which are not the installed mesh's.
- The base: a muscular bare-headed angel with long wavy dark-brown hair to the shoulders, huge spread lavender-white
  wings, a polished steel muscle cuirass with gold trim and studded gold-edged shoulder straps, a brown leather belt
  with a round gold boss, brown leather strap tabs (pteruges) with gold rings over a green pleated kilt, gold-edged
  steel bracers, steel greaves with gold trim and brown leather calf straps, brown leather sandals, tanned skin.
- **The base masters are "the exact body, pose and silhouette: keep; repaint only".** Each new master is an EDIT of
  the base master of the same view: same canvas (1536 x 1024 landscape), same scale, same position, same pose, every
  outline pixel kept (wings, hair, head, shoulders, arms, hands, belt, tabs, kilt hem, legs, greaves, feet). Only the
  surfaces change. The masters are projected as paint onto that mesh, so paint outside the outline or an outline
  moved by 20 px paints the wrong place.

## Tiers

| Tier | Monsters | Maestro set | Folder |
|---|---|---|---|
| A | Corrupted Angel (658, 659, 660) | `xm1002w` | `references_hd/` |

One sprite set for all three rows: one master set (see `TIERS.md`).

## Runs

- **RUN 1**: ONLY `00_three_quarter.png`, an edit of the base `00_three_quarter.png`. Stop after it, with the records.
- **RUN 2 (after Claude's gate)**: `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png`, each an edit of the
  base master of the same name, with the selected 00 as the paint authority.
- At most ONE corrective regeneration per view. Before selecting, compare each draft's alpha mask with the base
  master of that view at the same canvas: Claude's gate (`rise_of_baa/scripts/outline_fit.py`) needs an alpha IoU of
  at least 0.95 for 01-04; pick the closer draft that has the right paint.
- Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha (Claude zeroes
  the RGB under alpha 0 afterwards).

## Inputs

RUN 1: 1. the base `00_three_quarter.png` (**the image to edit: keep every outline pixel; repaint only**);
2. `level_generation/creatures/rise_of_baa/native/xm1002w/standing_views.png`: Maestro's ORIGINAL five-view sheet,
left to right view 0 front, 1 front three-quarter, 2 side, 3 rear three-quarter, 4 back. Transparent PNG: the empty
area (palette index 0) is background. **Outfit, colours, face and materials authority** (not shape: his figure hovers
with one knee raised and holds a wavy blade and a round shield; neither is drawn). In view 0 the figure faces the
camera, so ITS right hand is on the IMAGE LEFT; views 1-3 turn its RIGHT side toward the camera.

RUN 2: 1.-4. the base masters `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png` (each the image to edit for
the same-named output: keep every outline pixel; repaint only); 5. the selected `00_three_quarter.png` (paint
authority); 6. Maestro's `standing_views.png`.

## Deliverables (transparent background, 1536 x 1024 landscape, unresized returns)

`00_three_quarter.png`, `01_front.png` (the figure's RIGHT hand on the IMAGE LEFT), `02_back.png`, `03_left.png` (its
LEFT side, facing IMAGE LEFT), `04_right.png` (its RIGHT side, facing IMAGE RIGHT): the same views as the base masters
of the same names. Also `generation_runs.json` (id, prompt, inputs with sha256, output path, selected flag, reason,
alpha IoU against the base, superseded runs) and, after RUN 2, a `selected_views_review.png` contact sheet. Raw drafts
in `raw/`.

## Prompt content (adapt per view)

TASK CONTEXT: FANTASY-GAME ASSET RESTORATION. Repaint an existing 3D game character's reference image so that its
outfit takes the colours, patterns and materials of an existing game unit (the supplied original low-resolution
sprites), as a texture reference for that SAME 3D model. Keep every outline of the base image exactly: same body, same
pose, same proportions, same wings, hair, armour edges, tabs, kilt hem, greaves and feet shapes. Only the surfaces
change. Transparent background, no floor, no shadow, no text, even soft neutral studio light (no dark vignette, no
coloured glow), semi-realistic game materials with sharp fine detail.

Mapping of the base's parts to Maestro's Corrupted Angel:

- **Cuirass** (the steel muscle cuirass, front and back): DEEP ROYAL-BLUE lacquered metal (about #3a3f8c, glossy
  highlights, darker #262a63 in the recesses), the same muscle relief; its edge trim (neckline, armholes, lower edge)
  stays polished GOLD. On the upper chest the gold lines form TWO GOLD SPIRAL SCROLLS curling outward over the
  pectorals (Maestro view 0), following the base's curved chest lines; no other emblem.
- **Shoulder straps**: the same deep blue with their gold edges and gold studs.
- **Belt**: dark oxblood-brown leather with gold studs; the round boss stays GOLD.
- **Strap tabs (pteruges) hanging from the belt**: DARK RED leather (about #5a2420, oxblood, soft leather sheen), gold
  rings and studs kept.
- **The pleated kilt under the tabs**: an off-WHITE linen pleated skirt (about #e4e0d8, light grey folds), visible
  between and below the red tabs, as Maestro's white skirt under the red tabs.
- **Bracers**: deep blue lacquered metal with GOLD edges (Maestro's blue bracers).
- **Greaves**: deep blue lacquered metal with GOLD edge trim and gold knee point; the leather calf straps dark brown.
- **Sandals**: brown leather (as the base).
- **Skin**: warm bronze-tan, as the base or a touch deeper (Maestro), natural, no scale or pebble texture.
- **Head**: bareheaded (no helmet, no circlet). The hair inside the base's own hair outline: VERY DARK BROWN, almost
  black, wavy. A FULL DARK-BROWN BEARD and moustache, close and dense (Maestro), painted on the jaw, chin, cheeks and
  upper lip inside the face's outline (no beard sticking out of the outline); dark eyes, stern mature face.
- **Wings**: the same feather layout and outline, soft WARM WHITE feathers (about #dcd2cc) with pale grey shading
  between the rows and slightly greyer outer flight feathers; NO lavender, NO blue, no purple shading.

Do NOT: change any outline of the base image; draw a weapon, shield, whip or held object; open or close the hands
differently from the base; add a helmet, cape, pouch, armour pieces or hair that the base does not have; keep any of
the base's steel-grey armour, green kilt or lavender wing colours; paint blue light or glow on the skin or wings; crop
the wings, head or feet.

Checks per image (re-run before selecting): the silhouette matches the same-named base master (overlay at the same
scale); the colours as the mapping (deep blue armour with gold trim, red tabs over a white kilt, white wings, dark
beard); true transparent background; 1536 x 1024 landscape; for RUN 2, the same paint as the selected 00, and the side
views facing the stated direction.
