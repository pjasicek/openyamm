# mm7_m422 vampire, hand-modelled rebuild (Claude worker)

Contract: `../opus_wave/BRIEF.md`, `../opus_wave/ASTRA_TIPS.md`, `../opus_wave/BATCH2_NOTES.md`,
`../opus_wave/lead_messages/mm7_m422.md`, brief `../astra_prompts/mm7/B17_mm7_m422.md`. Reviews 1 to 4 (end of the lead's file) are worked in. UVs are frozen. INSTALLED 2026-12-24 on the lead's word; the user's verdict is open.
Limits: 60 Meshy credits (used: 0), no git add/commit, install only after the lead's word, `xeen_m422` is not part of the job.

## State

| Step | State |
| --- | --- |
| Body, head, hair, clothes, detailed figure (`work/high.blend`), game mesh (11,898 triangles), rig (109 joints), nine clips | accepted (Reviews 1 to 3), frozen copies in `work/frozen/` |
| UVs | FROZEN: `work/frozen/geo_Body_uv.npz` (77.7 % use), `work/frozen/geo_Head_uv.npz` (78.9 %). Never run `uv.py` again |
| Bake, paint (Codex, seven sets of four views), tiers | done; colours in `scripts/tune.json` |
| LOD1 to LOD3, shadow meshes, `export/mm7_m422.glb` | done, see below |
| Candidate in the game (`work/cand/cooked`, `review/ingame/final*`, `mv2_*`) | done (colours of round r5) |
| STOP B pictures (`review/stop_b/`, `review/ingame/final*`) | done 2026-12-24 |
| Far faces (Review 4) | repaired, picture `review/stop_b/lod_faces.png` |
| Install | done 2026-12-24, see "Install" |

## Paint, LODs and candidate (after the UV freeze)

`scripts/round.sh <name> [step]` does everything from a step on (`project <sets>`, `merge`, `compose`, `far`, `join`), cooks the candidate and shoots it in the game without installing.

- Bake: `bake.py` + `fix_normal.py` + `bands.py` -> `work/{Body,Head}_{normal,ao,id}.png`; `normals.py` gives the corner normals (hard edges per part).
- Paint: `repaint_views.py` renders, `codex_repaint.sh <set>` paints them (`references_repaint/CODEX_BRIEF.md`), `project.py` puts them on the UVs, `merge.py` fills unseen texels.
  Pale skin is nearly as grey as the backdrop: `project.py` closes the figure with the model's own outline, or flat patches appear on the face.
- `compose.py`: skin tone, gold hollows, fold shade, gum line, hair roots, region masks, ramps. Tier B is the painted base. `work/maps/`.
- `lods.py`: LOD1 to LOD3 part by part (`BUDGET`), judged over poses of all clips. LOD1 keeps LOD0's UVs, LOD2 (1K) and LOD3 (512) have their own maps. `assemble.py` joins them.
- `candidate.sh`, `bind.py` (proposed strides and impact), `shoot.sh <name>`, `ingame.py`, `verify_glb.py`, `validate.sh`.
- Not solved: the back end of the red shoulder band curls into a small knot at Attack f8 to f12. Every weighting that lays it flat lets the coat through the band (tried .12 to .9).

- `last.sh [far]`: cooks the candidate, runs every gate on `export/mm7_m422.glb`, shoots the game pictures and `stop_b.sh`. Run it after any change.
- `crown.py`: lays the lock ridges on crown and sides onto the cap (Review 3); vertices only, after the UV freeze. Then `normals.py Head`, `build.sh compose`. It reads
  `work/frozen/*_before_crown.npz`; `rig_mesh.py` or `remodel.sh` would undo it.
- Linings: in bent poses the coarse linings of coat and cape lie outside their cloth on 0.5 to 2 % of its area (`lining.py`). The game does not draw or shadow faces that point away, so it
  shows nothing (`moving.sh <name>`: walking and striking bodies from side and back). In Cycles they made black patches; `view.py` therefore hides them from light rays.
  They would show with the setting `creature_outlines` only if the material got `openyamm_edge_darkening`; do not add it.
- Far levels: the cape's lining is the cape's own sheet turned over, and the coat's lining keeps the hem points of the coat; otherwise light gaps open along the hem.

- Far mouths (`lods.py`): at LOD2 and LOD3 teeth and cavity are one patch between the lips, with fixed lip points near the corners and painted by height (teeth above, a dark gap below). The lips take only
  what LOD0 shows from the front: the nearest surface was the dark, rolled-in inner lip and drew a moustache. The gold neck edge is painted onto the coat, so the shirt stays white.
- `lodshots.sh <name>` + `lodfaces.py <name>`: game pictures with each LOD forced -> `review/stop_b/lod_faces.png`. `farface.py`: the same faces unlit.

## Install (done 2026-12-24)

- `scripts/install.sh LEAD_SAID_INSTALL`: `tools/install_model.py`, then only the rows Vampire A, B, C through `../opus_wave/shared.sh`. Changed values: strides 1.395 / 2.205 / 2.748, impact 0.72 s, and
  the comment block above the rows. All other rows of `assets_dev/worlds/mm7/models/actors.yml` are as before.
- SHA-256: `export/mm7_m422.glb` = `assets_source/worlds/mm7/models/mm7_m422.glb` = `9849c75cd2ca48f3ded896525d26e83818f793aed755c532b17200f70d79fef5`.
  Cooked `assets_dev/worlds/mm7/models/mm7_m422.glb` = the candidate tested in the game = `ee28c048c8de5491e3e97b436248a6434060dc875b0d81e4184753f0f03e3ff8`; its 16 textures are present.
- Validation after the install: 1382 descriptors on 420 models, 0 refused. Game pictures of the installed files: `review/ingame/installed/`, `review/ingame/installed_fight/`; old and new: `review/stop_b/old_new.png`.
- Backup `work/before_install/` (source, cooked GLB, 12 textures, `actors.yml`, rows; `scripts/backup.py check`). `scripts/restore.sh RESTORE` puts the old vampire back (not tried).
- The 12 textures of the old model are still in `assets_dev/worlds/mm7/models/textures/`; no model file in that folder names them any more.

## Reduction of the distance versions (installed 2026-12-24 on the lead's word)

- Installed: body 11,898 / 5,046 / 2,258 / 1,176, shadows 2,468 / 1,769 / 840 / 489. Before: 11,898 / 5,498 / 2,258 / 1,293, shadows the same as the body. LOD0 and LOD2 of the body are byte for byte the old ones.
- Source, `export/mm7_m422.glb` and `work/reduce/cand/final/mm7_m422.glb`: sha256 `7e33096ce324b5f7d090525e12e148008d998cc1a700c438940c73b28d0ac98f`; cooked `877aab392387bc7411ee1f0b3c8b946822209e15ae41501a554060e93d3a82da`. `actors.yml` was not touched. Validation: 1,382 descriptors on 420 models, 0 refused.
- **Way back:** `work/before_reduce/` (source, cooked GLB, 16 textures, export, `lod/`, `sha256.json`) is the model before this step; `work/before_install/` is the vampire before the whole rebuild.
- **A rebuild without this step brings the heavier mesh back:** `build.sh far` writes the old LOD1 and LOD3 and full copies of the body as shadows. `work/lod/` holds the installed levels; after `assemble.py` run `shadow.py put work/reduce/shadow_b <in.glb> <out.glb>`.
- Checked in the unfrozen game at LOD1 size, shadow quality 3: no new pinhole at the left shoulder or the lower left cape corner. Old ones that stay: a small gap in the cape beside the corpse and a dark slot above the cape corner late in the attack.
- S2 lies more than 10 mm outside the old LOD2 on 3.45 % of the body seen from the sun (3.21 % against LOD0); no spots in the game (`sheets/s2_on_lod2_*.png`).
- `scripts/reduce/build.sh <name> <budget json> [levels]`: parts not named keep the installed triangles (`LOD_FROM`, `LOD_DIR` in `lods.py`, `assemble.py`, `farcheck.py`). The installed mix is `cand/h`: LOD1 from g, LOD2 the old one (not reduced), LOD3 from e. Budgets (the LOD2 column was rejected by the lead: a bright pinhole at the left shoulder from behind, see-through rays 5,464 to 8,596):
  `{"Skirt":[280,146,84],"SkirtIn":[90,50,30],"Cape":[230,94,50],"CapeIn":[90,1,1],"Band":[28,14,8],"Leg":[16,8,6],"Cuff":[28,16,8]}`, at LOD1 cape and lining stay installed (no entry) and `"Top":480,"SleeveIn":40,"Shoe":86,"Shoe_sole":16` come on top.
  A budget of 0 for `CapeIn` drops the cape's lining; 1 means "the cape turned over".
- Limits found: at LOD1 a cape of 230 and a coat top of 400 open the left shoulder and the lower left cape corner (see-through rays 2,929; now 1,662, installed 1,215); fewer triangles in the coat top draw a green notch into the belt and a dark patch on the corpse's chest (LOD2) and white specks at the front (LOD3); fewer in the boots cut the toes off.
- `scripts/reduce/shadow.py`: shadows built from the outer surfaces only; `sun.py` measures them from the sun's side in every clip. The rebuild chain (`build.sh far`, `assemble.py`) still writes full copies: run `shadow.py put` afterwards.
- Films and sheets: `films.sh`, `cmp.py`, `s3sheet.py`, `switch_film.py`, `zoom.py`, `shadow_zoom.py`, `sane.py` (weights, normals, winding of every mesh); strong sun: spot `oute3.odm,9000,2700,160 actor=255 clear=1`, because 7out01 and out08 are too hazy to judge shadows; sheets in `work/reduce/sheets/`. `same.py work/reduce/cand/final` proves which levels are unchanged; `live_film.py` films the unfrozen game (walk, attack, death, a kill) and `pinholes.py` looks for specks in it. The films and test mounts were deleted after the install; the scripts make them again.

## Results at STOP B (2026-12-24, after the repair of the far faces)

- Triangles 11,898 / 5,498 / 2,258 / 1,293, 109 joints, GLB 18.7 MB. `verify_glb.py`: every clip 0.0 mm from the source.
- `check_glb` no FAIL, both gait gates pass, `HOLES total 3227`, `see_through` LOD0 to LOD3 1,027 / 1,215 / 5,464 / 6,826 of 4 million rays.
- `farcheck.py` against LOD0: wrong or missing surface at most 0.00 / 0.03 / 0.13 % of the figure.
- Texture quality: Body 77.7 %, Head 78.9 % atlas; stretch p90 1.17 / 1.19. Skin detail (`wax`) sd 21.1, detail 4.84, against 30.9 and 7.32 on `mm7_m274`.
- `gate.sh`: Hit arm through cape edge, up to 3 edges; Death stretch 2.9 and crossings under the body (accepted at Review 2). Shoulder band knot, see above.

- Known flaws: at LOD2 and LOD3 the wide-open mouth of the attack is a pale patch instead of a dark opening; LOD1 has 10 corners
  off their UV chart (nothing seen in the game); a small crease on top of the left shoulder; `reduction_uv_audit.py` covers LOD0 only here.
- Final state kept in `work/frozen/rig_stop_b.npz` and `geo_Head_stop_b.npz`.

## For the lead: regression case

Belongs into `game/outdoor/HeadlessOutdoorDiagnostics.cpp` (not edited here). Expect these values on the installed files:

- Node `M422`, model `worlds/mm7/models/mm7_m422.glb`, rows Vampire A, B, C (ids 415, 416, 417) in `assets_dev/worlds/mm7/models/actors.yml`. No other row uses it: Rise of Baa has its own
  vampires, Xeen uses its copy `xeen_m422.glb` with the old mesh and skeleton (not part of this job).
- Clips (30 fps, frames, seconds): Standing 91, 3.00; Walking 28, .90; Jog 22, .70; Sprint 18, .57; Attack 49, 1.60; Hit 25, .80; Fidget 85, 2.80; Death 73, 2.40; Dead 31, 1.00.
- Triangles LOD0 to LOD3: 11,898 / 5,498 / 2,258 / 1,293, each with a shadow mesh; 109 joints; two palm sockets `Socket_Palm_L/R`.
- Strides: walk 1.395, run 2.205, sprint 2.748. Blow: `attack_melee` and `attack_ranged` impact 0.72 s.

## How to rebuild

Blender steps run through `HERE=1 GB=8 TH=6 bash scripts/any.sh bash scripts/steps.sh "<script.py args>" ...` (`a | b` = at the same time, logs in `work/logs/`):
`body.py`, `dump_body.py`, `head.py`, `hair.py`, `suit.py`, `garments.py top|skirt|cape`, `parts.py`, `high.py`, `low.py` (with `face_low.py`).
Everything after that needs no Blender (`claude_shared/gltf_venv`):

- `scripts/remodel.sh [parts.py high.py low.py]`: named model steps, then rig, clips and mesh gate (one minute).
- `scripts/rig_mesh.py`: joints and weights. `scripts/clips.sh [clip ...]`: `clips.py` (body motion) with `cloth.py` (coat and cape simulated, then
  corrected against the real mesh); clips run at the same time, 20 s for all. `ONLY` and `work/stand.npz`: every clip starts from the standing cloth.
- `scripts/gate.sh`: real-mesh tests on every frame. `scripts/motion.py`: feet, strides, head turn against the collar. `scripts/holes.py [pic]`: openings.
- `scripts/export_plain.py`: `export/mm7_m422_plain.glb` without textures. `scripts/gates.sh`: check_glb, both gait gates, see_through, holes on it.
- `scripts/stretch.py <clip> <frame> [part]`: the most stretched edges with their weights. `scripts/uv_trial.sh`: quick trial unwraps.
- `scripts/stop_a.sh` (`OUT=stop_a2` is the default folder): every STOP A picture and look_check.py (`stop_a.py turn head hands strips party small` for single sheets; `look_check.py` lives in `claude_shared/` and needs Blender).
- `scripts/strip.py <clip> <out.png> frames=.. views=.. res= size= at=x,y,z`, `scripts/traj.py`, `scripts/look.py`, `scripts/snap.sh`: pictures.

Donor clips are named by role in `work/donor_clips.json` (git-ignored; names stay out of tracked files). `scripts/donor.py` -> `work/donor.npz`.

## Look: the sprite wins over the HD masters and over the brief (lead, 2026-12-23)

1. No skirt chains exist. It is the gold front band of the coat with a column of hook-shaped clasps, neck to hem.
2. Mouth OPEN, dark, two upper fangs, angry slanting brows: parted lips, real mouth cavity, teeth; a restrained snarl, not a roar.
   Eyes pale, almost white, with a visible pupil.
3. Hair short and close, dark grey, slightly wavy, a low point over the forehead, ears free or half covered. Not the masters' mane.
4. White shirt at the V-neck and cuffs, round gold brooch at the throat, wide gold belt, relief buckle with two horns, thin gold edge on the
   high collar, cape hem and coat hem. Cape to the knee with a wavy lower edge; coat to mid-shin.
5. Attack: right claw high over the head while the FRONT LEG LIFTS, long low lunge, claw rakes forward and down, trunk far over the front
   knee, cape flying behind, then back up. Clearly deeper than the installed 28 cm step. Compare candidates and the installed clip with the strip.
   The user's own words on the old one: "please use legs during his attack - he is completely inert from the bottom down".
   Where other frames contradict this, follow the sprite and say so in the report.

## Joint budget (contract: at most 110, installed: 126)

Core 6, arms 12 (with twists), fingers 30, legs 8 = 56; coat skirt 10 chains x 3 = 30; cape 5 x 4 = 20; jaw 1; two palm sockets. Total 109.
Bone names stay `B_*` (upper_body_root `B_Spine`, look `B_Neck`, `B_Head`, sockets `Socket_Palm_L/R`).

## Findings at STOP A2 (2026-12-24, after Review 1)

- Hair (`hair.py`): a thin cap with its edge in the skin and 26 overlapping locks (`LOCKS`: spline points, width, height); high and game mesh use the same functions.
- Face: values in `shape.json`, sculpt lines in `head.py` (mouth corner measured from the mesh, eye region scaled by `SE`), teeth in `face_low.py`.
- Coat top (`garments.py top`, `reuse` skips the 150 s cloth run): the trunk takes one smooth outline, sleeves are tapering tubes, the armpit is relaxed, a knot
  in the suit's mesh is cut out and closed. Folds in `high.py` start at belt, armpit, shoulder seam and elbow only.
- `low.py lift()`: cape and red bands keep their distance to the reduced coat; the bands also cover cape corner and neck edge and dive under the cape behind.
  Clasps are seated on the reduced cloth, one rigid weight each, taken below the clasp.
- Weights: few bones in the armpit (no forearm, no lower spine), because the limit of four makes jumps; nearly linear blend between cloth chains.
- Cape: horizontal limits .90 to 1.02 in `cloth.py`, so it streams as one sheet; in Death it follows the trunk more and `even()` turns neighbouring chains alike.
- Attack: blow .72 s, native action 5 ticks = .625 s, wind-up ratio 1.15 (limit about 1.3). The path is the accepted one of STOP A.
- Passed: check_glb, both gait gates with the proposed strides, look_check without a throat spike, holes 3231 px (4458 before).
- `scripts/gate.sh`: Standing, Walking, Jog, Sprint, Attack, Fidget report nothing. Hit: right arm through the cape edge, up to 3 edges (f6-13).
  Death: coat hem stretch 2.9 at f51 (back of the coat, on the floor), coat and cape cross under the body (60 and 144 mm, f38-72); floor and legs clean.
- The collar crosses the chin when the head turns 60 degrees; keep the yaw limit at 35.
- Tilting the head back in the lunge pushes the hair into the collar: neck and head share the lift (`lk` in `clips.py`), .24 and .26 is the most that stays clear.
