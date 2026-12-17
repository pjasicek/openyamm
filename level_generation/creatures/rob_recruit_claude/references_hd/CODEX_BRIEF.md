# Codex brief: HD retexture masters for the Recruit, Footman and Militia of Baa (700-702) (`rob_recruit`)

Lane L1 of `level_generation/creatures/rise_of_baa/ORCHESTRATOR.md` (kind R, a retexture: a NEW PAINT on an existing
3D model's exact geometry). Procedure: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_recruit_claude/references_hd/` (and its `tier_b/`) (and its `tier_c/`). Do
not edit any other file, do not run builds, do not call Meshy.

## Base (the shape authority)

- Installed model: `assets_source/worlds/mm7/models/mm7_m226.glb`, sha256 `ab92721c1ac0178dc08bf2a2b0c7396fb25d108f408e8e203f4c6843df3f3f8f`. It equals
  `level_generation/creatures/gait_rollout_20261031/h07/export/mm7_m226.glb` (sha256 match, 2026-12-10).
- Base masters: `level_generation/creatures/mm7_m226_claude/references_hd/` `00_three_quarter.png` … `04_right.png` (sha256 00 `34742297`, 01 `fa1dd0e2`, 02 `1778be1b`, 03 `aeeaea22`, 04 `29d3f4e9`).
  The export (gait roll-out of 2026-10-31) keeps the mesh built from the `mm7_m226_claude` masters.
- The base: a young man with a dark ponytail: a green quilted jacket with long sleeves, a spiked leather shoulder yoke, a green scarf, spiked leather bracers, a belt with a gold dagger at the hip and a sword hilt over the back, brown leather trousers with green lacing, tall black buckled boots.
- **The base masters are "the exact body, pose and silhouette: keep; repaint only".** Each new master is an EDIT of
  the base master of the same view: same canvas (1024 x 1536), same scale, same position, same pose, every outline
  pixel kept (head, hair, collar, shoulders, sleeves, hands, belt, hem, legs, feet). Only the surfaces change. The
  masters are projected as paint onto that mesh, so paint outside the outline or an outline moved by 20 px paints the
  wrong place.

## Tiers

| Tier | Monster | Maestro set | Folder |
|---|---|---|---|
| A | Recruit of Baa (700) | `xm1059` | `references_hd/` |
| B | Footman of Baa (701) | `xm1058` | `references_hd/tier_b/` |
| C | Militia of Baa (702) | `xm1060` | `references_hd/tier_c/` |

The three sets differ in outfit (A sleeveless leather vest; B bare chest with a harness and studded sleeves; C steel helmet, spiked pauldrons and leg plates): three master sets, separate paints on the same mesh (pattern and material differ, CLAUDE_CREATURE_TEXTURES.md). The curved sword is a prop: not drawn.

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
empty area (palette index 0) is background. **Outfit, colours, face and materials authority** (not shape: his figure
has another pose and cut and may hold a weapon). In view 0 he faces the camera, so HIS right hand is on the IMAGE
LEFT; views 1-3 turn his RIGHT side toward the camera.

RUN 2 (tier X): 1.-4. the base masters `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png` (each the image to
edit for the same-named output: keep every outline pixel; repaint only); 5. the selected tier `00_three_quarter.png`
(paint authority); 6. the tier's `standing_views.png`.

## Deliverables per tier (transparent background, 1024 x 1536 portrait, unresized returns)

`00_three_quarter.png`, `01_front.png` (his RIGHT hand on the IMAGE LEFT), `02_back.png`, `03_left.png` (his LEFT side,
facing IMAGE LEFT), `04_right.png` (his RIGHT side, facing IMAGE RIGHT): the same views as the base masters of the same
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

All tiers: the dagger at the hip and the sword hilt on the back stay as they are (steel and leather);
the hands bare skin; muscular tanned skin where the tier is bare.

Tier A, Recruit (`xm1059`): blond slicked-back hair with the ponytail, a short blond beard; the jacket becomes a
SLEEVELESS black leather VEST with a wide brown leather belt with a round buckle; the sleeves and the scarf become
bare muscular skin (arms, neck); the shoulder yoke becomes black leather with dark studs where the spikes are; the
bracers become brown leather wrist wraps; trousers black worn leather; boots brown leather with steel SHIN plates.

Tier B, Footman (`xm1058`): dark slicked hair, ponytail, stubble; the jacket becomes a BARE CHEST crossed by black
leather HARNESS straps with a ring at the sternum; the sleeves become black leather sleeves covered in rows of small
silver STUDS, black gloves; the shoulder yoke studded black leather; the scarf bare neck; a wide black belt with a
silver band; the trousers black to the knee with brown leather knee cuffs; boots black.

Tier C, Militia (`xm1060`): the hair becomes a polished steel open HELMET with a nasal bar (inside the head outline;
the ponytail becomes the helmet's dark leather neck flap); a dark beard; the jacket becomes a black sleeveless crop
vest with a grey sash across the chest; the shoulder yoke becomes polished steel spiked PAULDRONS; the sleeves bare
skin; the bracers steel vambraces; the trousers black with steel THIGH plates; boots black with steel GREAVES.

Do NOT: change any outline of the base image (except where the mapping says so); draw a weapon, shield, staff or held
object; open or close the hands differently from the base; add capes, pouches, armour pieces or hair that the
mapping does not list; keep any of the base's old colours or emblems; paint scale, pebble or reptile texture on skin;
crop the head or feet.

Checks per image (re-run before selecting): the silhouette matches the same-named base master (overlay at the same
scale); the tier's colours, emblems and materials as the mapping; true transparent background; 1024 x 1536; for RUN 2,
the same paint as the selected tier 00, and the side views facing the stated direction.
