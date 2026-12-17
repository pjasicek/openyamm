# Codex brief: HD retexture masters for the Swordsman and Templar of Baa (720-721) (`rob_swordsman`)

Lane L1 of `level_generation/creatures/rise_of_baa/ORCHESTRATOR.md` (kind R, a retexture: a NEW PAINT on an existing
3D model's exact geometry). Procedure: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_swordsman_claude/references_hd/` (and its `tier_b/`). Do
not edit any other file, do not run builds, do not call Meshy.

## Base (the shape authority)

- Installed model: `assets_source/worlds/mm7/models/mm7_m406.glb`, sha256 `664a162455fd64c0e8f320f344ef56e33426f82f38d0e0d780d663ec6793f88b`. It equals
  `level_generation/creatures/mm7_m406_rework_codex/export/mm7_m406.glb` (sha256 match, 2026-12-10).
- Base masters: `level_generation/creatures/mm7_m406_claude/references_hd/` `00_three_quarter.png` … `04_right.png` (sha256 00 `68d4db9c`, 01 `8d458a53`, 02 `2ae92c66`, 03 `6cfcbf8c`, 04 `8e5bfcef`).
  The installed rework (`mm7_m406_rework_codex`, 2026-12-02) reused the five masters of `mm7_m406_claude` (its BRIEF.md and review/gates/input_sha256.txt).
- The base: a bearded swordsman: a spiked open helmet over a mail coif, a blue-and-white quartered tabard with white chevrons, a brown leather belt, bare upper arms, steel vambraces and gauntlets, steel plate legs with gold knee cops, steel sabatons.
- **The base masters are "the exact body, pose and silhouette: keep; repaint only".** Each new master is an EDIT of
  the base master of the same view: same canvas (1024 x 1536), same scale, same position, same pose, every outline
  pixel kept (head, hair, collar, shoulders, sleeves, hands, belt, hem, legs, feet). Only the surfaces change. The
  masters are projected as paint onto that mesh, so paint outside the outline or an outline moved by 20 px paints the
  wrong place.

## Tiers

| Tier | Monster | Maestro set | Folder |
|---|---|---|---|
| A | Swordsman of Baa (720) | `xm1061` | `references_hd/` |
| B | Templar of Baa (721) | `xm1062` | `references_hd/tier_b/` |

A and B differ in outfit (B a closed great helm with a plume, full plate arms, a white-and-magenta tabard with a griffin): two master sets on the same mesh. The sword and B's round shield are props; B's feather plume lies outside the base head and is a separate part: not drawn.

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

Tier A, Swordsman (`xm1061`): the same as the base with Maestro's colours: the helmet and coif steel; the
tabard ROYAL BLUE and WHITE quartered with white chevrons on the blue, clean (no blood stains); a red-brown belt;
bare upper arms; black-and-steel gauntlets with black cuffs; steel plate legs with DARK steel knee cops (not gold);
the lower legs and feet black leather boots.

Tier B, Templar (`xm1062`): the head becomes a closed steel GREAT HELM with a narrow eye slit and green-trimmed edges
(inside the head and coif outline; no face, no beard visible); the bare upper arms become full steel PLATE arms; the
tabard WHITE and MAGENTA quartered with a magenta rampant GRIFFIN on the white quarter (front) and plain quarters on
the back; a red belt; steel gauntlets; steel plate legs and sabatons.

Do NOT: change any outline of the base image (except where the mapping says so); draw a weapon, shield, staff or held
object; open or close the hands differently from the base; add capes, pouches, armour pieces or hair that the
mapping does not list; keep any of the base's old colours or emblems; paint scale, pebble or reptile texture on skin;
crop the head or feet.

Checks per image (re-run before selecting): the silhouette matches the same-named base master (overlay at the same
scale); the tier's colours, emblems and materials as the mapping; true transparent background; 1024 x 1536; for RUN 2,
the same paint as the selected tier 00, and the side views facing the stated direction.
