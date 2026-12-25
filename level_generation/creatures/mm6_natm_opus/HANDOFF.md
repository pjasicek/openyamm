# mm6_natm_opus: hand-off

State: **INSTALLED 25 Dec 2026** (body, spear, buckler, rows). Checksums, way back and open points: `README.md`. The UVs are frozen: `work/frozen/` holds mesh, UVs and clips that everything after step 11 reads. Scripts of the first pass: `work/stopA_scripts/`.

Every step runs through `./py <script.py>`: numpy on this PC through `opus_wave/heavy3.sh 4` (the lead allowed it on 2026-12-24), or on the bench server with `WHERE=server`.

| Step | Script | Out (work/) |
|---|---|---|
| 1 base body, posed, head fitted to the accepted head | `body.py` (`headfit.py`, `tune.json`, `macro.json`) | `body.npz`, `body_rig.npz` |
| 2 muscles, lips, brows by hand-laid strokes | `sculpt.py` | `skin.npz`, `skin_w.npz` |
| 3 cape, collar, knot, necklace, hip fur, cords, loin cloth, bands, leggings, detailed and game version together | `garments.py` | `gear_hi.npz`, `gear_lo.npz`, `gear_at.npz`, `chains.json` |
| 4 game mesh (skin: one half reduced, then mirrored), spear and buckler | `low.py`, `gearlib.py` | `low.npz`, `spear*.npz`, `buckler*.npz` |
| 5 skeleton and weights; then weights evened where a clip stretches the skin (needs `clips_body.npz`) | `skel.py`, `rig_mesh.py`, `relax.py` | `rig.npz` |
| 6 fist round the shaft | `grip.py solve` | `scripts/grip.json` |
| 7 donors | `donor.py <mm9/RIG>`, `old_donor.py` (clips of the installed model) | `donor_*.npz` |
| 8 body motion of every clip | `clips.py [clips]` with `clipkit.py`, `clip_gaits.py`, `clip_attack.py`, `clip_small.py`, `clip_cast.py`, `clip_death.py` | `clips_body.npz` |
| 9 what hangs: cape, loin cloth, cords, tassels | `../sims.sh [clips]` (runs `sim.py`, Standing first, then merges) | `tmp/sim_*.npz`, `clips.npz` |
| 10 clay GLB, spear and buckler files, all checks | `../check_all.sh` (`export_clay.py`, `gates.py`, `stretch.py`, shared gates) | `clay.glb`, `logs/*.out` |
| 11 pictures of the shape | `boards.py`, `culled.py` (exported file, back faces magenta), `before_after.py` | `review/stopB/shape/` |
| 12 turned copies where one sees an inner side; motion checks | `cover.py` (part of `sims.sh`), `motion.py [glb]`, `bodycheck.py <clips>`, `arm_in_body.py <clip> <hit s> <R or L>` | `rig_cover.npz` |
| 13 UVs (done once) | `../freeze.sh`, `../uv.sh` (`uv.py`, `uv_gear.py`) | `frozen/geo_*.npz` |
| 14 after a change of a clip | `../refresh.sh` (refuses another mesh than the frozen one) | `frozen/clips.npz`, `frozen/rig_cover.npz` |
| 15 bakes and pictures for the painter | `../bake.sh` (`bake.py`, `matcol.py`, `sets.py`) | `Body_*.png`, `Head_*.png`, `Gear_*.png`, `repaint/` |
| 16 painted views to maps, tiers, LOD0 | `../paint.sh [sets]` (`project.py`, `merge.py`, `compose.py` with `paint_tune.json`, `export.py`); `KEEPMERGE=1` after a change of tones only | `maps/`, `lod_src.glb`, `lod0.glb` |
| 17 LODs, shadow meshes, game files, cooked candidate | `finish.sh`: `lods.py` (levels as in `reduce/final.json`; the bake takes 15 to 20 minutes, `LOD_KEEP_BAKE=1` uses the last pictures if LOD2 and LOD3 have not changed), `final.sh`, `candidate.sh`, `bind.py` | `lod/lods.glb`, `final/`, `cand/` |
| 18 gates on the final file | `final_gates.sh` (`verify_glb.py`, shared gates) | `logs/final.out` |
| 19 pictures | `stop_b.sh [name]` (Blender), `private_game.sh` then `stop_b_game.sh <run>` (game; `game_sheets.py`) | `../review/stopB/` |
| 20 calm cloth, after everything else | `calm_final.sh` (`calm.py`, `dying.py`, `swap_clips.py`, `verify_glb.py`, `trace.py`, `layers.py`), then `calm_gates.sh` and `films.sh` (`films.py`) | `calm/clips.npz`; `calm/after.glb` for the checks only; then `final.sh`; `../review/user1/` |
| 21 trying other levels | `reduce/try.sh <tag> <json>` (`BUILT=1` without the bake), `reduce/films.sh`, `films2.sh`, `cmp.py`, `crops.py`, `skygaps.py`, `gaps.sh`, `holes.sh`, `gates.sh`; `labels.py` and `reduce/private_game.sh` first, `seen.py LOD2` and `LOD3` after a change of mesh or clips | `reduce/`, `../review/reduce/` |

**The game files come from `final.sh` and nowhere else.** It takes `lod/lods.glb` (levels, still the cloth of STOP B), puts in the calm cloth of `calm/clips.npz`, adds the second clip names Walking and Running (`claude_shared/add_clip_alias.py`), and adds LOD1 to LOD3 to spear and buckler (`reduce/gear_lods.py` on `gear/*.glb`, which `paint.sh` writes). Result in `work/final/`; copy it to `ready/` and `export/` by hand once accepted. Checked on 25 Dec: it gives the three installed files byte for byte. No script writes a GLB into `ready/` or `export/` any more.

The reduced levels are the default of `lods.py`; `lod/config.json` keeps the numbers a triangle list was made with, and another number makes the list anew. After `paint.sh` with a new mesh name the levels to `finish.sh`, or the old lists stay. `lods.py` needs `frozen/seen_LOD2.npz` and `seen_LOD3.npz` (skin that shows in some clip).

`frozen/clips.npz` is still the cloth of STOP B: it is the source of `calm.py`. After a change of a clip (`sims.sh`, `refresh.sh`) run steps 16, 17 and 20, then `final.sh` again. To check the final file: `CL=$PWD/work/calm/clips.npz bash scripts/final_gates.sh` (reads `export/`).

`calm/fall.npz` is the fall of the loin cloth in Death without the drift over the thigh: `FLAP=.02,.60,1.5,3,3,.5,3 SUF=_fall ./py sim.py Death`, then copy `tmp/sim_Death_fall.npz` there.

Settings of `calm.py` (tables at its top): `PER`, `LOIN` the shortest swing in frames; `WF`, `WB` the least width of the front and back flap; `WIND` how far a run lifts the back flap; `OUTW` how much of a sideways push goes outward. A longer swing is calmer but goes deeper into the legs. More width costs speed or stretch (limit 2.5). Judge by `films.sh`, not by numbers alone: `WIND` 50 had the best numbers and stood out like a board.

Shortcuts: `./build.sh <step>` rebuilds from body, sculpt, garments, low, rig_mesh or relax on. `./go.sh "<step or empty>" <clips>` rebuilds, then makes clips. After either, run `./sims.sh`: steps 9 to 11 read the merged file, not `clips_body.npz`.

Good to know
- `private_game.sh` makes a hard-linked copy of program and data in `work/private_game`. Never edit a file in it (same inodes as `assets_dev`) and delete it by its full path after the pictures.
- Blender pictures read the tier maps `work/maps/tier_*`, which only `paint.sh` writes at its very end: after `compose.py` alone they show the old body. `compose.py` needs 9 GB.
- Render `work/lod_src.glb`, not `lod0.glb`: the turned copies lie exactly on their originals and shade them black in Cycles (not in the game).
- The painted sets are in `references_repaint/`; `legs` is missing on purpose (README, Paint).
- Weights of hanging pieces come from an anchor point per vertex (`gear_at.npz`). An anchor of (0,0,0) binds to a foot and the piece flies about; `garments.py` asserts against it. If something swings wildly, look at the weights first, not at the solver.
- `sim.py`: `LIM` is the most a link may turn in one frame, `fold_` the same for two neighbour links against each other, `sg` evens out the twist across a sheet. `FLAP` and `FRIC` (also as environment variables, with `SUF` for a separate output file) steer the front flap in Death.
- `pelt()` in `garments.py`: a ring is wound outwards already; its normals must not be turned by a guess (it turned the leggings' tufts into dents).
- The preview paint darkens the skin under the loin cloth (`paint.py`); keep that below the V of the hip fur.
- `hand_shield.py` measures the hand against the shield; `half.py "Jog:13,13.5,14" ...` renders frames and half frames without back faces (the same number of frames for every clip); `oldtex.py` renders the accepted head with its own texture for board 2.
- The buckler's place on the arm is the `Buckler` joint in `skel.py`; the straps are built from it in `low.py`, so a change there needs `./go.sh low ...`.
- `proxy.py`: smooth envelopes round leggings and hip fur. Never test against the clumps themselves: the nearest point of a jagged clump gives false depths of up to 90 mm.
- `dbg_arm.py` measures the left arm against the buckler along the buckler's axis. The buckler is a 12 mm shell, so a nearest-surface depth can never show more than 6 mm there.
- The server has five slots shared by all workers; with `WHERE=server` `./py` waits and tries again by itself.
- Donor clips: keys in `work/donor_clips.json` (git-ignored), never by name in tracked files.
- After any change to a joint or its parent run `./go.sh <step> Standing Walk2 Jog Sprint Attack Cast Hit Fidget Death` and `./sims.sh`: old clips do not fit the new skeleton.
- `low_try.py` searches the reduction weights per region by the shading error of the face; the best set is built into `low.py`.
- `dbg_vis.py` lists cloth and cord points inside the legs by height; `gates.py` reports the parts below the fur as true depth. An earlier version took the modelled depth off and hid cords lying in the thigh.
- `claude_shared/look_check.py` hides every mesh with "lod" in its name. The clay file calls its mesh LOD0: rename node and mesh in a copy first, or the pictures are empty.
