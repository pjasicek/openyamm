# mm8_m468_opus: the MM8 vampire monster, built by hand

**INSTALLED 28 December 2026 on the user's word** (`opus_wave/install_leadg.sh`), with the old clip names kept as second names for published mods. Way back: `work/before_install/`. Every "not installed" below is older.

Rows Vampire A/B/C (52/53/54, skins `m468_a/b/c`). Everything comes from scripts; `work/` and `review/` are products.

## What makes him recognisable at ten metres
1. Bald egg skull with high brow, carried far in front of the chest on a long bent neck.
2. Long pointed ears that stand up flat along the skull.
3. Red eyes under a straight dark brow; a narrow open mouth with two long upper fangs.
4. Pale blue-white, matt skin, gaunt, long arms.
5. Round back, hips low, both knees bent: right foot flat in front, left foot behind on its toes.
6. Webbing between arm and air on both arms, pale tan, carried by three dark spines each.
7. Torn red-brown hide vest: open in front, open at the sides, the back piece stands off the back.
8. Trousers torn below the knee (the only part that changes colour: green, purple, red), slit over the right knee, hole on the left thigh.
9. Dark belt with two small bone clasps instead of a buckle.
10. Big hands with claws of nearly the skin's colour, always half open.

## Scale
1 native pixel = 8.735 mm; the standing sprite is 187 px = 1.6335 m. The model is built in final metres (upright 1.915 m); `actors.yml` scale stays.

## Steps
Wrapper: `py <script> args` (numpy step through the wave queue), `bl <cap GB> <script>` (Blender).
| step | script | product |
|---|---|---|
| 1 base body from MakeHuman targets | `dump_body.sh`, `macro.json` | `work/base.npz` |
| 2 cage body, claws, head | `body.py` (`tune.json`, `headfit.py`) | `work/body.npz`, `body_rig.npz` |
| 3 detailed skin (214,000 points) | `sculpt.py` | `work/skin.npz`, `skin_w.npz` |
| 3a torn vest, trousers, belt | `garments.py`, `tear.py` | `work/garments.npz` |
| 3b webbing, spines, teeth, clasps | `parts.py` | `work/parts.npz`, `web.npz` |
| 4 game mesh | `low.py` (`budget.json`) | `work/low.npz` |
| 5 skeleton and weights (76 joints) | `skel.py`, `rig_mesh.py` | `work/rig.npz` |
| 6 clips | `clips.py` + `clipkit.py`, `clip_*.py`, `pose.json`, `hang.py` | `work/clips.npz` |
| 7 clay GLB | `export_clay.py` | `export/` |
| 8 paint-over onto the frozen UVs | `project.py <set>`, then `paint.sh` (merge, `compose.py`, export, tiers; `paint_tune.json`) | `export/mm8_m468.glb` |
| 8b dark, not black | `dark.py` (last step, after `compose.py`): `work/maps_plain/` -> `work/maps/`, numbers `dark` in `paint_tune.json`; look: `dark_measure.py work/maps`, `work/dark/shots.sh`, `game.sh` | base colours, region mask, ramps |
| 8a brow ridge, sockets, clean skin | `face.py` (called by `compose.py`), look: `facepv.py` | |
| 8b weights after the freeze | `weights_fix.py work/frozen/rig_before_weights.npz <out> .5 1 0` | `work/frozen/rig.npz` |
| 8b2 forearms, vest at the waist, skin behind the tear | `shape_fix.py <rig in> <rig out> [geo_Body in, out]` (once, already in the frozen files) | `work/frozen/` |
| 8c can cloth inside the leg be seen? | `knee_vis.py [clips]` | `work/logs/knee_vis.txt`, `review/knee/` |
| 8d numbers of the panel points, light through the tear | `round1.py [points]`, `tear_vis.py [Clip:frame]` | `work/logs/round1_after.txt`, `tear_vis.txt` |
| 8e second round: thigh tear, wrist, back of the vest | `shape_fix2.py <rig in> <rig out> [geo_Body in, out]` (once, already in the frozen files) | `work/frozen/` |
| 8f fur on the fringe (after `tuftuv.py`) | `tuftfur.py <in> <out>` | `work/frozen/tuftuv.npz` |
| 8g numbers of the second round, skin through whole cloth | `round2.py`, `through.py` | `work/logs/round2_after.txt`, `through_after.txt` |
| 8h third round: loops, belt, thigh tear, scrap; clips of the fall | `shape_fix3.py`, `death_fine.py` with `work/death_fine.json`; `poke.py` counts skin in front of the named cloth faces | `work/frozen/`, `work/clips.npz` |
| 9 pictures | `stop_b.sh`; game: `private_game.sh`, `candidate.sh`, `ingame.py` | `review/stopB/`, `review/ingame/` |
| 10 far levels | `scripts/reduce/`, see "Far levels" | `work/reduce/mm8_m468.glb` |
| 11 hand-over | `BODY=<P>/work/reduce/mm8_m468.glb bash scripts/ready.sh` | `ready/` |
Everything in one go: `bash opus_wave/wave_heavy.sh g 8 bash <P>/scripts/run_all.sh SGM` (letters: S body, G garments, M game mesh and rig; options as arguments, variables do not pass the queue). Logs in `work/logs/`, boards in `review/stopA/`.

How the harder parts are made
- Eyelids (`lids.py`, used by both meshes): the skin over the ball is cut along an almond, a clean lid of four rings is sewn into the hole.
- Vest (`garments.py`, `low.py`): torn edges by noise; in the game mesh the outline of small tears is held by heavy points, and flat pointed rags grow out of the long borders; lining only where an opening lets one look in.
- Belt: a closed ring that leans in with the waist, 6 to 17 mm off the skin at its top edge.
- Webbing (`parts.py`): spine directions solved against the sprite (`spine_dir.py`), skin hung between them with a scalloped edge, two-sided, own joints.
- Trousers in front below the knee take 40 % of the thigh's motion, so the hem hangs free of the shin.

Checks: `panel.py` (cloth layers, clip starts, floor and feet in every frame), `wax_probe.py` (skin), `limb_table.py` (thickness and heights against the sprite), `gates_own.py`, `energy.py`, `arm_in_body.py`, `cloth_check.py` (vest, webbing, hems), `look_check_clay.py` (head turned to the look limits), `crops.py` and `pv.py` (pictures).
Pictures: `looks.py`, `hs.py` (head), `strip.py` (film strips), `audition.py` (donor clips on this body), `spine_fit.py` (spine directions against the sprite).

Standing is fitted to the sprite: joints read off the front and side pictures, the back solved by least squares, arms and legs by two-bone IK (`clips.py`, table `NAT`).
Vest, front flaps and spines swing as damped sticks with weight and inertia (`hang.py`), then the vest is lifted off the body where it would touch.

Donors are named by short keys in `work/donor_clips.json` (git-ignored). Attack: trunk and rhythm of an MM9 undead rake, hands from the sprite's frames. Cast, hit, walk, fidget: MM9 vampire rig. Jog: MM9 thrall rig. Sprint: MM9 ghoul rig. Death: made here after the sprite (the donors fall on the back or fly).

Where the bitmaps differ from the written task, the bitmaps win: his LEFT foot is the one behind; three spines per arm; the vest has no side seams.

## Far levels (LOD1 to LOD3, December 2026)
- Triangles: LOD0 11,986, LOD1 3,512, LOD2 1,357, LOD3 698; shadows 1,200 / 1,000 / 600 / 350. Textures of their own: body 1024 / 512 / 256, head 512 / 256 / 128. Every number is in `scripts/reduce/levels.json`.
- `scripts/reduce/`: `src.py` (reads the frozen LOD0 `work/before_reduce/mm8_m468.glb`), `shape.py` (collapse; skin, cloth and web apart), `uv.py`, `bake.py`, `shadow.py`, `assemble.py` (puts the levels into the LOD0 file and touches nothing else).
- Order: `run/sh.sh 1 2 3` (shapes), `run/uv.sh 1 2 3`, `run/fin.sh 1 2 3` (paint, GLB, proof of LOD0, film `c`). Films need `scripts/private_game.sh` and `scripts/candidate.sh <glb>` first; the attack: `SET=motion run/film.sh m <glb>`; dungeon: `run/dark.sh`.
- Checks: `same0.py` (LOD0 byte for byte), `frames.py` (every frame of every clip against LOD0, 11 views), `geomgate.py <glb> <glb>`, `claude_shared/reduction_uv_audit.py`, `cmp.py`, `tri.py`, `blow_sheet.py`, `one_shadow.py` with `shadow_sheet.py`. A shadow film needs `shadows=1 set=video.shadows=true set=video.model_shadow_quality=3`: the settings of the private game have shadows off, and the comparison is then 0 everywhere.
- What was learned here: the lining of vest and trousers ends exactly on the rim of the cloth, so both are welded into one sheet with a crease before the collapse, otherwise gaps open at hems and tears. The mouth disappears at LOD2 unless it is painted darker and wider (`teeth`, `mouth`). Trousers climb over the belt and the thigh comes through at LOD3 without `tuck`, `thin` and `skin_cut`.
- One step lower (2,599 / 1,014 / 516) breaks as in `review/reduce/one_step_lower_lod1.png`, `_lod2.png`, `_lod3.png` (third picture of each group). Pictures of the final levels: `review/reduce/`.

## Ears and expression (28 December 2026)
- `scripts/ear.py` (ears as a distance field on the detailed skin), `scripts/folds.py [ear]` (frown, nose root, crow's feet, pouches, snarl folds, upper lip, nostrils; tables `LINES`, `FORMS`) -> `work/frozen/skinface.npz`, which `bake.py Head` reads.
- `scripts/earlow.py`: ears of the game mesh, drawn row by row (table `ROWS`); a collapse breaks them. `scripts/headnew.py` puts them into the frozen mesh, lays out the head sheet again and carries the paint over. It starts from `work/tmp/r4/before/`, which therefore stays.
- Everything in order: `work/tmp/r4/all.sh [ear|paint]` (head sheet), `work/tmp/r4/glb.sh` (GLB, head of the far levels, proof). Paint numbers: `scripts/paint_tune.json` (`ear`, `folds`, `face.frown`).
- Far levels: `scripts/reduce/headlod.py` keeps triangles, charts and weights and moves only the ears and the broad forms. Front and back of a far ear share their places, so their normals are summed per side.
- Checks: `scripts/reduce/samebody.py <old> <new>` (all but the head byte for byte), `scripts/headtest.py <clip>` (ears against cloth, web and arms in every frame, sheet in `review/head/`), `scripts/headpv.py` (quick look).
- Blender's workbench shows the glow map of the head sheet instead of its paint (black head): compare heads in the game (`ingame.py --face 90 --turn 0,40,90`).

## Dark places and the mouth of the far levels (28 December 2026)
- The user found holes in the paint pitch black. `dark.py`: mouth, inside of the lips, gums and tongue run from the lip edge (68) into the throat (30) in dark red-brown, by the distance to the lip; inside of vest and trousers, lids in the trouser legs and belt have one curve per material; everything else gets a soft floor of 24. The ramps of the tiers have the same floor, each stop at the percentile it had; then green and purple run through a curve (`dark.cloth`: shown value before -> after): folds up to 36 and more, streaks down (satin before), hue kept; red unchanged. The trouser lining has a ramp of its own per tier (second region, green channel of the mask, `dark.trouser_lining`), median 80 % of the outside. A change of the numbers needs only `dark.py` and `swap_maps.py`; the masks of the far levels only if the regions themselves change.
- `work/maps_plain/m468_basecolor.png` is the accepted body paint. It is older than the last run of `compose.py` (only the head was painted anew), so a new run of `compose.py` changes the body a little: for a change of the dark places run only `dark.py`. `compose.py` also needs `work/tmp/r4/skin_ear.npz`, deleted for space; `scripts/ear.py` writes it.
- Far levels: `reduce/bake.py` for all three, only base colour and region mask are taken over, then `swap_maps.py` (asserts that every mesh, UV, bone and clip keeps its bytes). `levels.json`: `mouth_col` (teeth, lining of LOD1 and LOD2), `teeth` and `mouth` (LOD2, LOD3) set the brightness of the mouth at the switches.
- Mouth of LOD1 and LOD2: `reduce/mouth.py`, `run/mouth.sh`, `run/mbake.sh`; checks `reduce/mouth_measure.py <film> <glb>` (teeth and brightness in the game film), `reduce/mouth_frames.py` (every frame).
