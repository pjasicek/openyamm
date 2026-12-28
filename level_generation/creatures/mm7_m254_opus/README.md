# mm7_m254_opus: the golem (Bronze, Brass, Gold Golem), hand-modelled route

Worker project under lead H (`opus_wave/LEADH_NOTES.md`, `opus_wave/lead_messages/mm7_m254.md`). Nothing is installed from here.

## Route
1. `scripts/base.py` body of `shape.json`; `bones.py` bind joints measured on the raw stand bitmaps (195 px = 1.70 m).
2. `scripts/shape.sh`: `limbs.py`, `ends.py` (head, hands, feet), `torso.py`, then `gear.py` (brief, belt, aprons, cuffs, headdress, collar). Parts in `work/parts/`.
3. `scripts/rig.py`: hidden faces off, thinning, weights -> `work/rig.npz` (LOD0). `fistfit.py` -> `fist.json`.
4. `scripts/clips.py` (+ `motion.py`, `plant.py`, `calm.py`, `hang.py`) -> `work/clips.npz`. Donor keys are named only in `work/donors.txt`.
5. `scripts/all_clips.sh` builds all clips side by side, `export/clay.glb` and every gate (`work/gates/`). Then `limbtable.py`, `blow.py`, `cloth.py`, `look.py`, `see.py`.
6. Pictures for STOP A: `boards.py`, `clip_strips.sh`, `goldboard.py` -> `review/stopA/`; films with `../opus_wave/leadh_film.sh`.
7. Gold test before the UV freeze: `private_game.sh`, `gold_glb.sh`, `gold_game.sh noon shade dark back oldnoon oldshade olddark` (private hard-linked copy, delete it by its full path afterwards).
8. `actors_patch.py` -> `actors_rows.patch`, the proposed binding.
Light steps run with `scripts/run.sh <script.py>`, heavy ones through `../opus_wave/wave_heavy.sh h`.

## How the figure is built
An articulated statue: rigid muscles between balls in elbow and knee that turn half way, shoulder caps that turn with the upper arm, one trunk skin that only bends at the waist, stiff collar with a tipping flap over each shoulder, head cloth of a pleated back sheet and two separate flaps, aprons on their own chains. 88 joints, LOD0 11,966 triangles, at most 4 influences.

## Clips and donors (names only in `work/donors.txt`)
| Clip | Length | Base | Why |
|---|---|---|---|
| Attack | 1.80 s, hit .80 s | G_h1, own keys | the only audited donor with both fists overhead, a crouch and a fall through the hips; the others (r_h2, e_h1) swing one arm after the other or turn off the victim |
| Walk2 | 1.10 s, stride 1.38 m | t_walk | heavy two-legged giant, bent arms |
| Running, Sprint | .80 s, 2.00 m; .63 s, 2.45 m | t_run | heavy run with fists |
| Hit, Fidget, Standing | .80, 2.70, 3.20 s | own keys from the stand | no donor has the sprite's stand; short moves of few joints |
| Death, Dead | 1.90 s | own: a falling pillar by physics | a statue falls in one piece; every donor folds its knees |

## The blow, eight points
1. Reads as a two-fisted hammer blow at the player; the sprite's stages (crouch, both fists up, lean back, slam, crouch) are all there.
2. Wind-up .17 to .60 s: fists up to 1.83 m, chest 19 degrees back, weight on the rear foot (.40).
3. Path: straight ahead, fists .30 m apart, over the head, forward with bent, wide elbows, 1.09 m high and .75 m ahead at the hit, down to .47 m.
4. Turn: face 0 degrees off the victim at the hit, never more than 3; side tilt of the chest taken out (`square`).
5. No weapon; wrists at most 16 degrees.
6. Peaks (after panel 1) hips .67, chest .73, arms and fists .74 s; 7.5 m/s (knuckles 7.7); feet planted; runs on for .3 s, comes up in .7 s; no still frames between .15 and 1.3 s.
7. Fists at least 15 cm clear of head, horns and beard; no arm in the body.
8. Open hands close from .16 s, fists from .50 to 1.12 s, open again on the way up.

## Gold, what the game shows
Full metal is dark and olive outdoors (blue sky, dark ground). Works: bands painted into the colour (dark brown to near white, light from front and back above), metal .22 to .50, roughness .24; studs and rims bright with metal .25. Sheets must bake from their outer side only and without shadows of arms and beard.

## Look limits
Yaw 30, pitch 12 (installed: 20). At 20 degrees down the beard sinks into the collar; at 12 it stays in front (`look.py`, `review/stopA/2_head_turn_corners.png`).

## Paint and tiers (after the shape was frozen in `work/frozen/`; never rebuild that)
1. `uvs.sh` (`uv.py`: inner and outer side of sheets get their own charts), `bake.py Body|Head` (outer fold wins; no contact lines between parts that move apart; a poking lower part wears the skin of the part above).
2. `views.sh`, `codex_all.sh`: 53 painted views in `references_repaint/`; `project.py` (tones matched to the flat colour), `merge.py`.
3. `compose.py` with `tune.json`: gold by one ramp, `turning` evens the baked light on limbs that turn (raised arms went chocolate brown), one texture set, mask R/G and 16-stop ramps per tier.
4. `candidate.sh`: `export.py` -> `export/mm7_m254_opus.glb`, cook and binding into `work/cand/`.
5. `gold_game.sh <runs>` pictures in a private game, `gameboards.py` -> `review/stopB/8_*.png`; `final_gates.sh` -> `work/gates/`.
6. Repairs of three panel rounds below, then "Far levels". `ready/` holds the result.

## Repairs after STOP B
- Arms, hands, legs, feet: `compose.py` `even_sides` (`sides` in `tune.json`): the same mean gold on every side of a limb. Raised forearm in the game 49 and 77 % of the chest before, 92 and 106 % now (`work/tmp/ratio.py`).
- Eyes: `eyelids` in `compose.py` (`lids` in `tune.json`), closed metal lids with one dark line.
- Corpse: `collar_rest.py` reads `work/before_panel/`, gives the front lobe of the collar the joint B_Collar_B and the corners two new joints (B_L_Corner, B_R_Corner); only Death and Dead move them.
- Crotch: the hems' stripes there come from their own curve, no torn paint, no baked shadow edge.
- `wobble.py` runs robe_wobble on a scratch copy with a LOD1; `panel_game.sh` makes the panel's game pictures.

## Repairs after panel 1 (details and values: `work/changes_panel1_to_2.md`)
- `panel2_shape.py` (cuffs, calves, tip of the beard) and `panel2_weights.py` (elbow, knee, foot, two joints under the front of the collar) move the frozen points in place, start from `work/before_panel2/` and keep UVs and triangle order. 88 joints. Both are run by `work/tmp/shape.sh`.
- Clips: `collar_fit.py` lays the collar over the shoulders in Attack; `corpse_collar.py` replaces `collar_rest.py`; gaits use one mean step for both legs (`clips_moves.gait`), Walk2 35 and Sprint 21 frames; aprons in `hang.py`.
- Paint: `reverse`, `plait`, `grooves`, `seam` in `tune.json`. `ingame.py --melee 420 --start 1000` = one golem on the flat path from the party's eyes.

## Repairs after panel 2 (details and values: `work/changes_panel2_to_3.md`)
- Calf (`panel2_shape.py`), push-off (`clips_moves.py` kick, drop), head cloth and collar in the blow (`panel2_weights.py`, `veil_fit.py`, `collar_fit.py` with `work/collar_start_*.npy`), cut of shoulder cap and arm (`compose.py` CUT). `look_blow.py` checks the head turned in the blow. Frozen as `review/panel3/`.

## Repairs after panel 3
`panel3.py` (R1, R2): the three head-cloth joints hang from `B_Spine2`, the cloth follows the head less and less from z 1.59 down to 1.40, so a turned head no longer pushes it through the collar (`look_all.py`: every angle to 30/12, every frame of 7 clips, at most 10 mm). Cap and arm share one normal field at their cut (31 to 34 degrees apart before, 1.3 now).

## Build LOD0 again
`scripts/repair_shape.sh` -> `scripts/run_clips.sh Standing Walk2 Running Sprint Attack Hit Fidget Death` -> `scripts/run.sh merge_clips.py` -> clips to `work/frozen` with new `sums.txt` -> `scripts/run.sh compose.py` -> `scripts/candidate.sh` -> far levels -> `scripts/ready.sh`. `candidate.sh` alone writes a file with LOD0 only: always end with `ready.sh`. `compose.py` needs `work/bake_*.npz` (kept: a new bake would start from the repaired shape and not give the accepted paint again) and `work/raster_*.npz` (deleted, `raster.py` makes them).

## Far levels (28 December): 3,399 / 1,400 / 779 triangles, shadows 1,182 / 973 / 581 / 342
All numbers are in `scripts/reduce/levels.json` (`1`, `2`, `3`, `shadow`); inputs are `work/frozen` and LOD0's textures. Never a plain collapse of LOD0: cloth, plait, aprons and horns smear.
1. `reduce/shape.py <1|2|3> - work/reduce/s<n>.npz` (about 2 min): `one_shoulder` makes arm and shoulder cap one skin; `clean_end` cuts limbs inside their cuffs; crown, belt and cuffs of LOD2/3 are bars built by hand (`prism`); one collapse over 37 posed frames with weights and a least number of triangles per part (`qem3.py`); backs behind open cloth where one could look through (`twins`). Pelvis skin lies 6 mm deeper at LOD2/3 (`shrink`), otherwise it comes through the loincloth. Horns keep at least 9 triangles, otherwise the tips go.
2. `reduce/uv.sh 1 2 3`: own charts. `reduce/bk.sh 1 2 3`: own textures from LOD0 (1024/512, 512/256, 256/256), nearest point that faces the same way; studs are paint at LOD2/3.
3. `reduce/shadow.py` -> `work/reduce/sh/`; `scripts/ready.sh` puts all together. LOD0, clips, joints and tiers stay bit for bit (`../opus_wave/same_but_lods.py`).
4. Tests: `reduce/holes.py <n> <glb>` (all 398 frames), `reduce/geomgate.py <old> <new>`, `reduce/film.sh <tag> <glb>` + `reduce/lodsheet.py`, `switch_sheet.py`, `one_shadow.py` + `shadow_sheet.py` (they need `private_game.sh`). A prefix `T=x_` keeps a second candidate apart. Sheets: `review/lods/`.
Candidates: 3,949 / 1,589 / 889 (right horn tip 30 mm short at LOD3), 3,399 / 1,350 / 700 (LOD1 kept; both horn tips 40 to 50 mm short, skin through the loincloth at the right hip), 1,400 / 779 kept.

## Gold G3 (28 December, picked by the user)
`tune.json`: calmer gold (hue 31 to 38) with deep shade: `shade`, `shade_mm`, `shade_fine`, `flank` in `compose.py`; raised arms keep a gentler curve so they stay gold. Noon in the game, dark / middle / light of chest and thighs: brightness .29 / .47 / .67, saturation .50 / .50 / .41. `ready/mm7_m254.glb` sha256 aed0b8a002e9a2b65c9d4282ad29ffc920afa1a6df63460e5d3ffa2b93962dbe; the gold before it is in `work/bak_ready_gold1/`.
