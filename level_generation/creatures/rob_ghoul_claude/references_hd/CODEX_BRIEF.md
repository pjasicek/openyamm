# Codex brief: HD retexture masters for the Plague, Rotting and Pestbringer Ghoul (745-747) (`rob_ghoul`, T → R, 2026-12-12)

Lane M1 of `level_generation/creatures/rise_of_baa/lanes/T2R_PLAN_20261212.md` (kind R, a retexture: a NEW PAINT on the
base's exact mesh, one paint per tier). Procedure: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_ghoul_claude/references_hd/` (tier A) and
its `tier_b/`, `tier_c/` folders. Do not edit any other file, do not run builds, do not call Meshy.

## Base (the shape authority)

- Installed model: `assets_source/worlds/mm7/models/mm7_m470.glb`, sha256
  `e0ac9cd12e0068f1d091919398b47b244c622de3768f0f47501bca9f32be29e8`. It equals
  `level_generation/creatures/gait_rollout_20261031/h09/export/mm7_m470.glb` (a clip fix of the `mm7_m470_claude` mesh;
  `rise_of_baa/work_m1/match_bases.txt`). Its mesh and paint came from these masters
  (`mm7_m470_claude/creature_3d_progress.json`).
- Base masters: `level_generation/creatures/mm7_m470_claude/references_hd/` `00_three_quarter.png` … `04_right.png`
  (sha256 00 `92966edf`, 01 `ccfb87ee`, 02 `423c6bb4`, 03 `4be9e4cf`, 04 `dac51de7`), 1024 x 1536 portrait.
- The base: a gaunt, wiry ghoul with pale bone-white skin, long pointed ears, yellow eyes, a snarling fanged mouth,
  long straight blond hair swept back to the shoulder blades, a brown leather sleeveless unitard laced at the chest and
  back with steel eyelets down the outer legs, leather bracers with eyelets on both forearms, bare clawed feet.
- **The base masters are "the exact body, pose and silhouette: keep; repaint only".** Each new master is an EDIT of
  the base master of the same view: same canvas (1024 x 1536 portrait), same scale, same position, same pose, every
  outline pixel kept (ears, hair, shoulders, arms, claws, legs, feet). Only the surfaces change. The masters are
  projected as paint onto that mesh, so paint outside the outline or an outline moved by 20 px paints the wrong place.
  Where a tier is bare, the unitard's area is painted as skin inside the same outline.

## Tiers (each differs in pattern: one master set per tier, see `TIERS.md`)

| Tier | Monster | Maestro set | Folder |
|---|---|---|---|
| A | Plague Ghoul (745) | `xm1256` | `references_hd/` |
| B | Rotting Ghoul (746) | `xm1257` | `references_hd/tier_b/` |
| C | Pestbringer Ghoul (747) | `xm1258` | `references_hd/tier_c/` |

## Runs

- **RUN 1 (per tier)**: ONLY that tier's `00_three_quarter.png`, an edit of the base `00_three_quarter.png`. Stop
  after it, with the records.
- **RUN 2 (per tier, after Claude's gate)**: `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png`, each an
  edit of the base master of the same name, with the selected tier 00 as the paint authority.
- At most ONE corrective regeneration per view. Before selecting, compare each draft's alpha mask with the base
  master of that view at the same canvas: Claude's gate (`rise_of_baa/scripts/outline_fit.py`) needs an alpha IoU of
  at least 0.95 for 01-04; pick the closer draft that has the tier's paint.
- Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha (Claude zeroes
  the RGB under alpha 0 afterwards). No glow or halo around the figure.

## Inputs

RUN 1 (tier X): 1. the base `00_three_quarter.png` (**the image to edit: keep every outline pixel; repaint only**);
2. the tier's `level_generation/creatures/rise_of_baa/native/<set>/standing_views.png`: Maestro's ORIGINAL five-view
sheet, left to right view 0 front, 1 front three-quarter, 2 side, 3 rear three-quarter, 4 back. Transparent PNG: the
empty area (palette index 0) is background. **Outfit, colours, face and materials authority** (not shape). In view 0
the figure faces the camera, so ITS right hand is on the IMAGE LEFT; views 1-3 turn its RIGHT side toward the camera.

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
pose, same ears, hair, claws, legs and feet shapes. Only the surfaces change. Transparent background, no floor, no
shadow, no glow, no text, even soft neutral studio light, semi-realistic game materials with sharp fine detail.

Common to all tiers: the skin is a cold pale LAVENDER-GREY (about #b0a2b6, darker #7e7184 in the recesses), corpse-
like, with the base's muscles and sinews; dark grey claws; fanged snarl.

### Tier A, Plague Ghoul (`xm1256`)

- **Upper unitard and the chest lacing**: BARE torso, chest and back (lavender-grey skin, faint chest hair); a dark
  grey-black tribal TATTOO on the upper back below the neck (Maestro views 3, 4).
- **Unitard below the waist to the knees**: torn knee-length SHORTS of dark indigo-blue worn denim-like cloth (about
  #3d4277), mottled, with several long diagonal pale tears showing skin, a frayed jagged hem at the knees.
- **Below the knees and the feet**: bare skin.
- **Bracers**: bare forearms (skin).
- **Hair** (inside the base's hair outline): stiff WHITE-silver hair with grey roots, combed up and back.
- **Eyes**: yellow.

### Tier B, Rotting Ghoul (`xm1257`)

- **Upper unitard**: a glossy BLOOD-RED leather sleeveless top (about #8a1a18), deep V-neck laced with black cord, a
  racer back.
- **Legs**: the same red leather tights to the feet, mottled darker, with many diagonal slashes showing pale skin;
  the feet's front red leather with bare toes.
- **Bracers**: bare forearms (skin).
- **Hair**: stiff WHITE-silver hair as tier A. **Eyes**: yellow.

### Tier C, Pestbringer Ghoul (`xm1258`)

- **Upper unitard**: a glossy BLACK leather sleeveless top (about #1e1c1c) with rows of slashes over the chest showing
  pale skin.
- **Legs**: black leather tights with diagonal slashes showing skin; the feet RED (red leather foot covers, bare toes).
- **Bracers**: the RIGHT forearm a smooth BLACK leather bracer; the LEFT forearm bare skin.
- **Hair** (inside the base's hair outline): slick JET-BLACK hair with grey streaks.
- **Face**: a pinker flushed tone around the eyes and mouth; RED eyes.

Do NOT: change any outline of the base image; shorten or restyle the hair outline; draw a shoulder pad, collar,
weapon or held object; add parts the base does not have; keep the base's brown leather or steel eyelets; add a glow;
crop the ears, hands or feet.

Checks per image (re-run before selecting): the silhouette matches the same-named base master (overlay at the same
scale); the tier's colours, bare parts and slashes as the mapping; true transparent background; 1024 x 1536 portrait;
for RUN 2, the same paint as the selected tier 00, and the side views facing the stated direction.
