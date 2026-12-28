# MM8 ratman with sword (`mm8_ratman`), hand-modelled rebuild

Ids 37 to 39 = `ratman_a` (green), `ratman_b` (blue), `ratman_c` (crimson); sprites `m448`, palettes 449 to 451. Lead H,
worker: one Claude subagent. Task: `../opus_wave/lead_messages/mm8_ratman.md` (wins), rules: `../opus_wave/LEADH_NOTES.md`,
`../opus_wave/waves/RULES.md`, brief: `../astra_prompts/mm8/D11_mm8_ratman.md`. Nothing goes into `assets_dev` or `assets_source`.

## What makes him recognisable from ten metres (read from the raw bitmaps)

1. A hump: the back goes up and forward to a flat top at 1.47 m, and the head hangs in front of it, not on top.
2. A long rat head (38 cm from skull to nose, a quarter of his height), thin upright ears at the back, dark bead eye.
3. The mouth stands open: long white teeth, orange-pink lower lip, a bundle of dark whiskers at the nose.
4. Off-white sleeveless vest with a V in front, diagonal folds over the back, hem in long rags.
5. Baggy trousers in the tier colour, broad light down the front and dark behind, ragged at mid shin.
6. Brown leather boots with white cross lacing in front; four fat pink toes with long white claws come out of them.
7. Three long bony fingers and a short thumb on each hand, claws 6 to 7 cm; hand as long as the forearm.
8. Grey-brown fur down to the elbow, then bare tan skin.
9. A bare tan tail as thick as a wrist at the root, down to knee height, with a kink before the thin tip.
10. A broad plain sword without a guard, held up in front of him; one leg ahead, both knees half bent.


## State: finished with LOD1 to LOD3 and shadows, 28 December 2026 (not installed)

Result in `ready/` (`INSTALL.md`). The last repair (W1, left elbow) and what it left alone: `work/changes_panel3_to_final.md`.

## Far levels (28 December): 3,436 / 1,349 / 899 triangles, shadows 1,200 / 999 / 600 / 350, sword 115 / 57 / 29

All numbers are in `scripts/reduce/levels.json` (`1` to `3`, `sword1` to `sword3`, `shadow`). Inputs: `work/frozen` and LOD0's textures. No plain collapse of LOD0.
1. `reduce/shape.py <1|2|3> - work/reduce/s<n>.npz` (about 1 min): linings out first, one collapse over posed frames with weights and a least number of triangles per part (`qem3.py`), backs behind open cloth (`twins`). `focus` boxes hold the ears, the torn slit of the right trouser leg (without them it opens into a dark hole) and at LOD3 the curl of the tail. The 18 whiskers are slivers at LOD1 and gone below.
2. `reduce/sword_far.py`: the sword, outline and tip first. The sword's axes are not turned like the body's (`C` in `bake.py`).
3. `LOCAL=1 reduce/uv.sh 1 2 3 sword1 sword2 sword3`, `reduce/bk.sh` with the same names: own charts, own textures from LOD0 (body 1024 / 512 / 256, head 512 / 256 / 256, sword 512 / 256 / 128). Boot laces are paint at every far level, the stud at LOD2 and LOD3.
4. `reduce/shadow.py work/reduce/sh`, then `reduce/ready.sh`: puts all together into `export/`, `work/cand` and `ready/`. Always end with it: `candidate.sh` alone writes LOD0 only.
5. Second candidates (28 December, a third only for LOD2):
   - LOD2 1,349 kept. At first the slit of the right trouser leg opened into a dark hole; two `focus` boxes on its ends closed it. See-through 907 ppm (1,000 at 1,499), no difference at game size.
   - LOD3 740 not kept, 899 stays: see-through up by half (quick test 2,658 against 1,733 ppm), the slit opens, the tip of the right ear is gone, the eye tears and the snout gets pointed. Several parts at once, so no third try and no game film.
6. Tests: `reduce/private_game.sh`, `reduce/film.sh <tag> <glb> weapon=<sword.glb>`, `lodsheet.py`, `switch_sheet.py`, `one_shadow.py` + `shadow_sheet.py` (set `shadows=true` and `model_shadow_quality=3` in `work/private_game/settings.ini` before the films, the copy has 0), `holes.py`, `geomgate.py <glb with levels> <same>`. Sheets: `review/lods/`.

## Frozen for review panel 3, 28 December 2026

Frozen: `review/panel3/candidate/` (`sha256.txt`), game pictures `review/panel3/game/`; LOD0 before W1.
After panel 1: `scripts/tex/reshape.py` (arms, elbows, waist, crotch, boots, tail, laces; runs before `mend.py`), three twist joints per
forearm, new gates `scripts/look_range.py` (whole range of the look) and `scripts/scrape.py` (soles and toes), `scripts/tex/freeze.py`.
After STOP B: `scripts/tex/folds.py` (vest folds as one height field for normal and colour), `compose.py` (fur running out in single hairs,
cuticles), `mend.py` (whiskers, boots, arm holes), the attack's wind-up in `scripts/clips.py` (`WU`). Order now: `mend.py go`, `folds.py`,
`paint.sh compose`, `candidate.sh`, `check_final.sh`, `panel_game.sh`. `raster.py` makes the deleted `work/raster_*.npz` again.

Files: `export/mm8_ratman_opus.glb` (LOD0, tiers `ratman_a/b/c`, 11,730 triangles + sword 229 = 11,959, 66 joints, 4 influences),
`export/mm8_ratman_sword_opus.glb` (node `Sword`), rows `actors_rows.patch`. Boards `review/stopB/`, old game pictures
`review/ingame/g_*`, gate logs of the final GLB `work/logs/final/`.

- Order of the texture work (`scripts/tex/`): `freeze.py`, `uv.py`, `high.py`, `bake.py`, `join.py`, `matcol.py`, `views.py`,
  `codex_paint.sh` (47 paint-overs in `references_repaint/`), `mend.py go`, `paint.sh [project|merge|compose]`, `candidate.sh`,
  `stop_b.sh`, `stop_b_game.sh`, `check_final.sh`, `boards.py`, `lod_preview.sh`. All colours are set in `tune.json`.
- `mend.py` moves points and weights after the freeze, never triangles or UVs: linings back behind their cloth, the trousers' hole
  closed round the tail and moving with it, boot upper and toes on the foot instead of the shin. It starts from `work/frozen/rig_0.npz`.
- Atlas use: body .72, head .67, sword .35. Median density of what is visible 1,012 / 1,450 (face 1,500) / 2,100 px per metre (panel 1),
  fragments at most .6 %, stretch p90 at most 1.32. The head's charts are xatlas (PartUV failed on it).
- Base colour: one region mask (trousers), three ramps. `level` in `tune.json` takes the light from above out of the paint, measured with
  `even.py`: undersides against the rest of the same material fur 1.00, skin .97, vest .90, trousers .94, toes 1.05 outside the
  boot, boots .98. Only the tail stays darker underneath (.81), as the paint notes ask.
- LODs: plain decimation breaks the linings through the cloth from about 2,500 triangles on; take the linings out first.


## STOP A, 27 December 2026 (accepted with corrections)

Shape, rig and clips are built; UVs are not cut, nothing is textured or installed. Game mesh 11,941 triangles with the
sword (limit 12,000), 62 joints, 4 influences. Pictures: `review/stopA/`, gate logs: `work/logs/`, body and sword for the
game: `export/mm8_ratman.glb`, `export/mm8_ratman_sword_opus.glb` (node `Sword`), rows: `actors_rows.patch`.

### Decisions

- Head: long flat rat skull, 38 cm, neck runs into the hump, jaw on its own bone `B_Jaw`, ears on bones. No fur strips anywhere:
  fur is relief in the detailed mesh (tufts) and goes into the normal map, so nothing can leak or leave a hole.
- Vest and trousers were simulated in Blender over the body, cut along a torn outline and given 5.5 mm thickness and a lining.
  The game mesh takes the cloth without its overlapping folds; the folds go into the normal map. (Folds kept in the game mesh
  showed as dark dashes on the trousers, the "streaks" of the installed model.)
- No cloth joints: the vest is tucked close to the body, the rags are 3 to 8 cm long. The torn edge on the shoulder and the
  collar carry the weights of the skin under them (`rig.py` `drape`), so the edge falls with the arm and the neck never comes through. So `cloth_motion.py` and `robe_wobble.py` have nothing to measure here.
- Tail: 8 joints with lag, checked against floor and legs in every clip.
- The free hand grooms in front of the snout in Fidget without touching it, so a turned head (look limits) meets as little as possible.

### Clips and donors (library names only in `work/donors.txt`)

| clip | length | source | why |
|---|---|---|---|
| Standing | 3.0 s loop | own, from the sprite's stand; breathing, tail, ears | the pose is the likeness |
| Walking | 0.733 s, stride 1.66 m | library walk of a hunched, sword-carrying brute | long low stalking stride; own path for the free foot |
| Running, Sprint | 0.667 s 3.05 m, 0.533 s 3.95 m | run of the same rig | real flight phase, body leans |
| Attack | 1.23 s, hit 0.567 s (native .625 s, ratio .91) | that rig's backhand as the start, body and step now own and stronger; sword arm own, as angles about the shoulder | its blow starts at the left shoulder as on the sprite, but its wind-up was .27 s and its blade fell too low |
| Hit | 0.80 s | flinch of the same rig, 55 % | recoil from the front |
| Fidget | 3.0 s | own: sniffs left, lifts the claw to the snout, grooms | rat gesture |
| Death, Dead | 1.50 s | library fall on the back of a light humanoid, last pose solved on the floor | thrown back, legs up |

Auditions for the attack (`review/stopA/21_donors_victim.png`): backhand from the left shoulder, level backhand, forehand, each as
the donor plays it, on our stand. Choice: the first, because the sprite's sword comes from his own left shoulder; the forehand is
the installed model's blow, winds up over the head and shows the victim his back.

### The eight questions on the attack

Rebuilt on 28 December for more force (the user: "low energy"). Hand's top speed in head heights a second, pelvis forward, pelvis drop
(`opus_wave/leadh_energy.py`): former 5.1 / 20 % / 9 %, now 6.9 / 34 % / 12 %; hit .80 s, now .567 s; clip 1.60 s, now 1.23 s.
Pictures: `review/attack/` (films old, former, new; the victim's eyes; the strike in the game), made by `scripts/attack_film.py`.

1. One diagonal backhand cut from over his left shoulder down through the victim's chest and up to his right: a quick low coil (0 to .3 s),
   a short hang, the cut, a run-on of body, head and tail, and the way back.
2. Coil: hand 61 cm to his left, tip behind the left shoulder at 1.6 m, pelvis 15 cm lower and 14 cm back, left foot lifted for the step.
3. Path: tip 1.11 m high at the hit, 1.38 m in front of him and 19 cm to his right, then up to 1.5 m at his right side.
4. Edge to path 15 degrees at the hit (the limit), blade 25 degrees off straight ahead. At the start of the cut (f12, 5 to 6 m/s) 27 degrees.
5. The hand keeps the same closed grip in every frame; wrist at most 42 degrees.
6. Peaks: hips f14, chest f15, upper arm f18, blade f19 (hit f17). Tip 17.5 m/s at the hit, no stop after it. The left foot steps
   forward and lands with the hit; the right foot stays planted on its toes and the heel rises.
7. Forearm to head 11.9 cm, to chest 7.9 cm; blade to head 10.3 cm. The fur at the root of the sword arm presses into the chest by at most
   1.3 cm on 1 to 3 points in f12 to f16 (former attack: 1.8 cm). The head turned over the whole look range stays 7 mm clear of everything.
8. The free arm goes back in the coil and out to his left in the blow, elbow 18 cm under the shoulder; its shoulder sinks in the run-on so
   that a turned head does not touch it (`SHL`, `SID` in `scripts/clips.py`).

Two checks read old data until 28 December and are mended: `arm_in_body.py` always took `export/clay_figure.glb`, `holes.py` posed every file
in the clips of the first one.

### For the lead: regression case

`mm8_ratman_actor_models_keep_native_roles` (`HeadlessOutdoorDiagnostics.cpp`) asks for a standing height of 158 +- 4 units
(ears at 1.538 m x 103.0679 = 158.5), nodes `Ratman` and `Sword` and nine clip names; all kept. `Sprint` is new. The attachment's file name changes to
`mm8_ratman_sword_opus.glb`: if the case names the file, that line has to follow. `actors_rows.patch`: hit time 0.567 s, strides 1.66 / 3.05 / 3.95 m, look limits 35 / +20 / -8
degrees (installed 45 / 30 / -30: there the snout meets the blade and the free hand).

### Later, before LODs

`claude_shared/look_check.py` hides every mesh with "lod" in its name: use `scripts/look.py` (own), or a copy that hides LOD1 and up only.
