# Codex brief: HD retexture masters for the Whispering, Tempest and Storm Elemental (817-819) (`rob_storm_elemental`, T → R, 2026-12-12)

Lane M1 of `level_generation/creatures/rise_of_baa/lanes/T2R_PLAN_20261212.md` (kind R, a retexture: a NEW PAINT on the
base's exact mesh). Procedure: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_storm_elemental_claude/references_hd/`
(tier A, shared by tier B) and its `tier_c/` folder. Do not edit any other file, do not run builds, do not call Meshy.

## Base (the shape authority)

- Installed model: `assets_source/worlds/mm6/models/mm6_djn.glb` (MM6 djinn, the user's base choice of 2026-12-10,
  shared with `rob_djinn`), sha256 `4b4d91f14fa4b78106e83bc7419a227087cceea797468e2dc8295fabc62eac84`. Its mesh and
  paint came from the `mm6_djn_claude` masters.
- Base masters: `level_generation/creatures/mm6_djn_claude/references_hd/` `00_three_quarter.png` … `04_right.png`
  (sha256 00 `bfcfd1fb`, 01 `ccb9ef0c`, 02 `31cdfba4`, 03 `b1012652`, 04 `19094181`), 1024 x 1536 portrait.
- The base: a muscular bald blue djinn with pointed ears, a small black topknot in a gold ring, a short black beard, a
  gold earring, gold arm and wrist bands with gems, a gold waistband, and a tapering spiral smoke tail of grey-silver
  twisted strands curling to one side.
- **The base masters are "the exact body, pose and silhouette: keep; repaint only".** Each new master is an EDIT of
  the base master of the same view: same canvas (1024 x 1536 portrait), same scale, same position, same pose, every
  outline pixel kept (topknot, ears, beard, arms, bands, hands, waistband, tail and its curl). Only the surfaces
  change. Maestro's straight tornado column is NOT drawn; the base's curled tail stays.
- **Everything becomes the elemental's material**: the topknot, beard, eyebrows, bands, gems, earrings and waistband
  are painted in the same body material as the skin around them (no gold, no black hair, no gems), so the figure reads
  as one being of living air.

## Tiers (see `TIERS.md`)

| Tier | Monster | Maestro set | Folder |
|---|---|---|---|
| A | Whispering Elemental (817) | `xm1034` | `references_hd/` |
| B | Tempest Elemental (818) | `xm1035` | shares tier A's masters (a paler ramp) |
| C | Storm Elemental (819) | `xm1036` | `references_hd/tier_c/` |

## Runs

- **RUN 1 (per tier)**: ONLY that tier's `00_three_quarter.png`, an edit of the base `00_three_quarter.png`. Stop
  after it, with the records.
- **RUN 2 (per tier, after Claude's gate)**: `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png`, each an
  edit of the base master of the same name, with the selected tier 00 as the paint authority.
- At most ONE corrective regeneration per view. Before selecting, compare each draft's alpha mask with the base
  master of that view at the same canvas: Claude's gate (`rise_of_baa/scripts/outline_fit.py`) needs an alpha IoU of
  at least 0.95 for 01-04; pick the closer draft that has the tier's paint.
- Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha (Claude zeroes
  the RGB under alpha 0 afterwards). The figure is OPAQUE paint (no see-through holes, no translucency) and has NO glow,
  mist or sparks outside its outline: a glow is added in the engine later.

## Inputs

RUN 1 (tier X): 1. the base `00_three_quarter.png` (**the image to edit: keep every outline pixel; repaint only**);
2. the tier's `level_generation/creatures/rise_of_baa/native/<set>/standing_views.png`: Maestro's ORIGINAL five-view
sheet, left to right view 0 front, 1 front three-quarter, 2 side, 3 rear three-quarter, 4 back. Transparent PNG: the
empty area (palette index 0) is background; his figure is speckled with background holes (translucency), which is NOT
copied. **Colours and materials authority** (not shape). In view 0 the figure faces the camera, so ITS right hand is
on the IMAGE LEFT.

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

TASK CONTEXT: FANTASY-GAME ASSET RESTORATION. Repaint an existing 3D game character's reference image so that it takes
the colours and materials of an existing game unit (the supplied original low-resolution sprites), as a texture
reference for that SAME 3D model. Keep every outline of the base image exactly: same body, same pose, same topknot,
beard, ears, bands, hands, waistband and tail shapes. Only the surfaces change. Transparent background, no floor, no
shadow, no glow, no text, even soft neutral studio light, semi-realistic stylised game material with sharp fine detail.

### Tier A, Whispering Elemental (`xm1034`), shared by Tempest (`xm1035`)

- **Head, torso, arms, hands** (and the topknot, beard, bands, earrings and waistband in the same material): a body of
  compressed living AIR: saturated bright CYAN-AQUA (about #2cc8dc), smooth glassy-wind surface with soft swirling
  streaks of pale aqua and white (#bdf6fa) over the muscle highlights, deeper cyan-teal (#1a8a9a) in the recesses;
  the face's features faint and smoothed (eye sockets as softly brighter spots, no pupils), as if sculpted from wind.
- **Tail**: a whirling column of wind: layered horizontal swirling bands of cyan (#40d0e0) and pale aqua-white
  vapour, torn wisps and streaks following the tail's spiral shape and curl.

### Tier C, Storm Elemental (`xm1036`)

- **Head, torso, arms, hands** (and the topknot, beard, bands, earrings and waistband): a storm-cloud body of dark
  slate TEAL (about #1e6a72, darker charcoal-teal #12343a in the recesses, lighter #3c8385 on the muscles), smooth and
  slightly glassy, crossed by thin branching jagged LIGHTNING cracks of bright WHITE with VIOLET-PINK and pale blue
  edges (Maestro: one big crack from the left shoulder across the chest, others down the arms and back, violet-pink
  glow on the forearms), painted flat inside the surface (no glow outside the outline); the eyes two small white-blue
  sparks.
- **Tail**: a whirling column of dark teal storm wind (about #2c8088) laced with many thin white, blue and violet-pink
  lightning threads along its swirling bands, following the tail's spiral shape and curl.

Do NOT: change any outline of the base image; straighten the tail; draw fists, crossed arms or lightning bolts outside
the outline; paint see-through holes; add a glow, mist or sparks around the figure; keep any gold, black hair, gems or
the base's blue skin; crop the topknot, hands or the tail's curl.

Checks per image (re-run before selecting): the silhouette matches the same-named base master (overlay at the same
scale); the tier's colours as the mapping; true transparent background; 1024 x 1536 portrait; for RUN 2, the same
paint as the selected tier 00, and the side views facing the stated direction.
