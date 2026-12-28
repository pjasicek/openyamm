# CALM SKIN, READY AGAIN (28 December 2026, second pass on the dark splotches)

- `ready/` = `export/mm8_m612.glb`, sha256 adab20963e5c. Nothing installed. The state before is in `work/bak_ready2/` (ready, maps, the scripts before this pass), the one before that in `work/bak_ready1/`.
- Cause (`muscles.py` strokes against the sculpt, `work/tmp/relief.py`): many painted strokes on arms, legs and flanks had no groove under them, some lay on ridges; their noise, `patch`, the old paint on the body and the shade 4 to 40 mm beside each stroke closed them into clouds. Now `scales.json` uses `"strokes": "calm"` (only edges the sculpt has), no noise, no old paint on the body, even scale rims a little stronger, lower face and neck lighter, and `bulge`: one smooth slope on each large limb muscle (+10 / -15 percent of the paint value).
- Checked on this GLB: check_glb no FAIL, checksums, both patches apply, all 793 geometry, rig and clip buffers equal to the ready/ before, three tiers front and back at 2 m, 5 to 20 m, MM7, every level at its switch. Gait, contact and see-through not run again (only paint changed). The regression case has not been run.
- Pictures: `review/splotches/trial.jpg` (installed, before, new), `review/lods/`, `review/ingame/s7_*`, `t_s7_back`. `review/ingame/final_jpg/` and `review/lods/shadows.png` still show the skin before.
- Deleted, come back by script: `work/stage` and `work/raster_*`, `work/repaint/paint_*.npz` (`work/tmp/stage.sh`), `work/private_game`, `work/cand`, `work/trials`, `work/reduce/film` and `mount`. The whole chain: `work/tmp/stage.sh`, then `scripts/private_game.sh`, then `work/tmp/final4.sh`. `scripts/splotch.py` and `cause.py` measure clouds in the base colour.

# BEFORE THAT (28 December 2026): scaled skin and wicked face, all levels, ready to install

`ready/` = `export/mm8_m612.glb` (sha256 d881679f819a). Nothing installed, no job running. The user has accepted the new skin. Next: the lead's install by `ready/INSTALL.md`. The state before this pass is in `work/bak_ready1/` (GLB, maps, frozen, scripts); it can go once the new one is installed.
- Skin: `scripts/muscles.py` (large forms), `scripts/scales.py` and `scales.json` (overlapping scales), laid on by `scripts/skinlay.py`; see README, "Paint". Rule of the user and the lead: no dark splotches, dark only along the edge of a form.
- Face: `scripts/shape3.py`, `shape3.json`. 843 vertices of head and chin moved, at most 17 mm; body, UVs, weights, joints and all ten clips are as before (compared value by value).
- Pictures: `work/pictures_skin/installed_and_new_2m.jpg`, `tiers_2m.jpg`, `trials.jpg`; `review/ingame/final_jpg/` (clips, corpse, dark place, MM7), `s6_dist` (2 to 20 m); `review/lods/`.
- Gates. On this GLB: check_glb, nodes, skins and LOD0 unchanged by the far levels, texture quality, both patches, game pictures, level films. On the export before it (6140ba82af33; after it only the skin paint was changed, no shape or clip step ran again): the others in this list; the ray count is from a version earlier still. Results: check_glb no FAIL, gait ok, toe drag 0, see-through 8 stray rays of 6.8 million; LOD0 to LOD3 10 / 136 / 12 / 41 ppm, no NaN, eyes closed all round, clips, nodes, skins and LOD0 unchanged by the far levels, both patches apply.
- Known: right tusk touches the body 1.7 cm in Attack with the head turned to its limit (yaw -20, pitch -8), 0.9 cm in Fidget (was 1.4 and 0.6: the jaw is a little open now). Body atlas of LOD1 60 percent (the sparrow packer failed, xatlas took over). The regression case has not been run with the new model.
- Deleted to save room, come back by script: `work/stage` and `work/raster_*_2048.npz` (`paint.sh all`), `work/private_game` (`private_game.sh`), `work/cand` (`candidate.sh`), `work/trials`, `work/reduce/film` and `mount`, trial game runs. `work/tmp` keeps the small scripts only (`skin.sh`, `final2.sh`, `final3.sh`: whole chain; `pair.py`: installed beside new).

# BEFORE THAT (28 December 2026): after panel 3, all levels, ready to install

`ready/` = `export/mm8_m612.glb` (sha256 d5104274069f). Nothing installed, no job running. Next: the lead's look at U1 and U2, then the install by `ready/INSTALL.md`.
- U1 Death (`clips2.py`): the tail is lifted from the first pictures and held to f13. Links 7 and 8 are 107 and 122 mm over the floor at f6; the left foot at f6 81 mm. In the game the green tail is whole on the bank from f3 to f13, at f14 a short piece is covered while it settles. Dead bit for bit as before.
- U2 arrow: the pale band came from `compose.py` (the form light read the nearest skin within 50 mm, and beyond that an arbitrary face). Now off for the arrow; `broad.py` leaves the arrow out and gives it one quiet tone with a narrow ridge light (`arrow`, `ridge` in `paint_tune.json`).
- Fingers: Fidget and Cast (`kit.roll_to` carries them with the hand). Against panel 3 only finger bones differ there, only tail bones in Death; the other seven clips are bit for bit equal.
- Far levels: `scripts/reduce/`, see README. A first candidate (3,599 / 1,500 / 849) was clean, so the lighter one was built and kept.
- Pictures: `work/pictures_panel3/` (U1, U2, fingers), `review/lods/` (LOD1 to LOD3 beside LOD0 at game size, level switches, shadows). State of panel 3: `work/panel3_keep/`.
- Gates on this GLB: check_glb no FAIL, gait ok, toe drag 0, feet slide at most 5.1 mm, nothing inside another part, see-through LOD0 to LOD3 10 / 136 / 25 / 64 ppm, no NaN, no triangle against its normals on LOD1 to LOD3, LOD0 mesh, joints and clips unchanged by the far levels.
- Known: right tusk touches the body 1.4 cm in Attack with the head turned to its limit (yaw -20, pitch -8), 0.6 cm in Fidget; tail underside 4 mm in the floor in Standing.
- Deleted, come back by script: `work/private_game` (`private_game.sh`), `work/raster_*_2048.npz`, `work/reduce/mount` and `film`, trial game runs.

# AFTER PANEL 2 (28 December 2026): S1 to S3 done, frozen for panel 3

Present state: `review/panel3/candidate/` (GLB sha256 9ff13dad...) and `review/panel3/game/` (88 pictures, same names as panel 2); `ready/` holds the same model. Nothing installed, no job running. `review/panel1/` and `review/panel2/` stay unchanged. Notes for the lead: `work/changes_panel2_to_3.md`, pictures `work/pictures_panel2_to_3/` (not into the review folder).
- S1, S2: `scripts/clips2.py Death Dead` (`air` = height of the tail over the floor, `twist_of`, fingers carried with `roll_to`), then copy `work/clips.npz` to `work/frozen/`. `kit.unkink` and `floor_dirs` take a height per frame and link. All other clips are bit for bit those of panel 2.
- S3: `scripts/broad.py`, called by `compose.py`; settings `broad` in `paint_tune.json`.
- State before: `work/panel2_keep/` (rig, clips, scripts, settings).
- Same finger fault as S2 in Fidget (left, 22 degrees) and Cast (right, 14 degrees): left alone by order, reported.
To repeat: `scripts/private_game.sh`, then `work/tmp/last.sh <tag>` (paint, model, games) or `work/tmp/end.sh <tag>` (without paint); delete the private copy afterwards.
Gates on this GLB: check_glb no FAIL, gait ok, toe drag 0, feet slide at most 4.2 mm, nothing inside another part in any clip, see-through 0 to 3 stray rays per group, texture atlas and stretch as before; look-turn tusk contact 1.4 cm as in panel 2 (Attack .73 s).
Deleted, come back by themselves or by script: `work/private_game`, `work/raster_*_2048.npz`, `work/cand/cooked` (`candidate.sh`), `work/lod/far_*.glb` (`far_preview.py`), trial game runs. `work/frozen/skin.npz` is now stored compressed, same contents.
Next: wait for panel 3. LOD1 to LOD3 only after a clean round.

# AFTER PANEL 1 (28 December 2026): 17 points, all done, frozen for panel 2

Order: `review/panel1/panel.md` (P1 to P17) and "After panel 1" in `opus_wave/lead_messages/mm8_m612.md`. `review/panel1/` stays unchanged. Sequence: P10 to P14 (widths, elbow), P15 (eye corners), P5 P6 P7 P3 P4 P8 P9 (clips), P1 P2 P16 P17 (paint), gates on all clips, then `review/panel2/`.
State before the work: `work/panel1_keep/` (scripts, rig and clips of the panel 1 model).
Done (numbers: `python3 scripts/widths.py`, a port of reviewer 1's measurement; old mesh: `widths.py work/panel1_keep/rig.npz`):
- P10 to P15 shape: `scripts/shape2.py` with `shape2.json` moves vertices of `work/panel1_keep/rig.npz` -> `work/rig.npz`, `work/frozen/rig.npz`, `work/frozen/geo_*.npz` (normals turned along, UVs untouched). Always starts from `panel1_keep`, so it can be run again. `scripts/eye_holes.py`: 341 -> 0 mm2 open over 20 head angles. Inner eye corners were open too when turned (not in the panel's list), closed the same way.
- P3 to P9 clips: only Attack, Cast, Death, Dead made again (`python3 scripts/clips2.py Attack Cast Death Dead`), the others are bit for bit those of panel 1; copied to `work/frozen/clips.npz`. New in `clips.py`: `ease_arm`, `close_late`, `beard=` in `finish`; Death tail and beard are keyed in `clips2.py` (TA, SX, go). Numbers old/new: `python3 scripts/clipcheck.py`; contacts `motion.py` after `export_clay.py`: nothing inside another part in any clip.
- P1, P2, P14, P16, P17 paint: `zones.quiet` (smooth shoulders, arms, face), `zones.ear`, `zones.ridges`, `zones.groove`, `detail.stipple` (one fine grain), `detail.level_cuts` (both sides of every UV cut), `calm` and `cuts` in `paint_tune.json`. State before: `work/panel1_keep/paint/`. `compose.py` needs a cap of 22 GB (killed at 14).
- Trunk profile once more after the first game pictures (hard corner under the ribs), collarbone fold smoothed: `shape2.py`, `shape2.json`.
**DONE 2026-12-28: frozen for panel 2.** `review/panel2/candidate/` (GLB sha256 08e38302...), `review/panel2/game/` (88 pictures, names of panel 1). `ready/` holds the same model. Next: wait for the panel; LOD1 to LOD3 only after it.
To repeat: `shape2.py`, `clips2.py Attack Cast Death Dead`, copy `work/clips.npz` to `work/frozen/`, `work/tmp/last.sh <tag>` (needs `scripts/private_game.sh` first; delete the copy afterwards). Raster files and trial game runs are deleted and come back by themselves.
Changed order of the coordinator (2026-12-28): the notes on the repairs go to `work/changes_panel1_to_2.md`, their pictures to `work/pictures_panel1_to_2/`. NOT into `review/panel2/`: that folder gets only `candidate/` and `game/`, the reviewers judge without the notes.

# FROZEN FOR REVIEW PANEL 1 (28 December 2026)

The five paint repairs of "Review of STOP B" are done. Model: `ready/mm8_m612.glb` = `export/mm8_m612.glb` = `review/panel1/candidate/mm8_m612.glb` (sha256 ca2409e59bdc...). **Do not touch `review/panel1/candidate/`.** Game pictures: `review/panel1/game/` (names say what they show; attack and cast are from the victim's side). Nothing installed.
Geometry, UVs and clips are those of STOP B. Gates on this GLB: check_glb no FAIL, gait ok, toe drag 0, atlas 74.3 / 72.0 %. Not run again, since only paint changed: slide, see-through, tusk and beard.
How: `scripts/detail.py` (`stipple` in two sizes, `roots`, `eyes`, `seams`, `folds_belly`), called by `scripts/compose.py`; settings `scripts/paint_tune.json`. The pale ramp (belly grey, breastbone white) is now the same in all tiers.

Open, for the lead (paint cannot mend it, so it was left alone): **hole at the outer corner of each eye**, a crescent of about 3 x 5 mm between eyeball and socket where sky shows through the head (19 of 8,100 rays from the front at 1.2 m). It was there at STOP B too. Repair: move the outer rim vertices of the two eyeballs a few mm outwards, or add a small strip behind the corner.

Next: panel verdicts, then LOD1 to LOD3 (`REDUCTION_BRIEF.md`), `ready/` again, the regression test's r_hand offset.
Deleted, can be made again: `work/skin0.npz` (`skin.py`; `sculpt.py` and `touch.py` read it), the fine skin of STOP A, `work/private_game` (`scripts/private_game.sh`), `work/raster_*_2048.npz` (`raster.py`), trial game runs d1 to e1. A repaint: `bash work/tmp/full.sh <run> "<names>"`.

# STOP B reached (28 December 2026, 01:00)

Candidate `export/mm8_m612.glb` = `ready/mm8_m612.glb` (sha256 0cae46f9dce7...), run name `c6`. Pictures: `review/stopB/` (boards, `game_*.jpg`, `lod_preview.png`). Gates: `work/logs/gates/`. Nothing installed; private game copy deleted (make it again with `scripts/ingame.py`'s helper before the next game run).
Next: lead's review and the three-reviewer panel; then LOD1 to LOD3 (LOD2/3 need their own atlas or repaired UVs: the quick preview drags seams), then `ready/` again and the regression test's r_hand offset.
Removed to save space (all can be made again): `work/skin.npz` (was identical to `work/frozen/skin.npz`: copy it back before a script asks for it), `work/raster_*_2048.npz` (raster.py writes them), `work/cand` (`scripts/candidate.sh`), `work/film`, game runs c1 to c5 except `c5_chase`.
Late changes: region mask is written for the shader's order (one region laid over the other, R then G then B); `tiermaps.py` does the same. Green smears on horn backs in Cycles boards are shadow with bounce light, not paint (atlas and game are clean).

# Hand-off mm8_m612_opus

State (2026-12-27 22:30, second worker): resumed, working towards STOP B. All 10 corrections settled before the freeze (lead's look: 1, 2, 3, 5, 8, tail tip and cast pose good).

1. 2. 3. 5. 8.: done. Knee (lead): rounded kneecap with a dent below (`sculpt.py`).
4. mouth: gap wider, lower lip thin and flat, corners up, 8 and 7 single teeth (`touch.py`, `head.json`).
6. tail: clear of legs and feet in all clips (`kit.py` `clear_legs()`, `python3 work/tmp/tl.py` lists nothing).
7. beard and tusks: look limits yaw 20, pitch 8 for the rows; head higher in Attack and Fidget. Left: one tusk tip 0.9 cm in the shoulder at yaw -20, pitch -8 in Attack 0.73 s (`look_turn.py`).
9. cast: `clips.py` `elbow_even()` spreads the roll: forearm 17 and 23, upper arm 15 and 21 degrees over 0.1 s (`scan.py` counts over three frames, not one: before 42 and 33).
10. shoulders: `scripts/shoulder_checker.py` -> `review/stopB/0_shoulder_checker.png`; max x3.41 (Cast 25), 8 of 1281 edges over 2.5; the checker is even.

Sheets: `review/stopB/0_corrections_a.png`, `_b.png`. STOP A is kept in `work/stopA_keep/`.
**UVs frozen 27 Dec 22:35** (`work/frozen/geo_Body.npz` 74.3 % filled, median 1,134 px/m; `geo_Head.npz` 72 %, face 2,208 px/m; never run `uv.py` again). Baked (`bake_body.sh`, `bake.py Head`), `matcol.py` done, paint views in `work/repaint/`.
Paint done: 41 pictures accepted (hands, legs, tail redone; `descratch.py` takes out thin scratch lines, originals in `references_repaint/raw/`), projected (`project.log`), graded (`paint.sh [maps|grade|glb]`, settings `paint_tune.json`; seams between parts and at the neck levelled in `compose.py`). Tiers by ramps.
Next: `work/tmp/chain3.sh <run> "<names>"` = grade + candidate + game sequences of `stop_b_game.sh` (needs `work/private_game`; delete that folder by full path at the end), `stop_b.sh` boards, `far_preview.py`, gates on `export/mm8_m612.glb`, `ready/`, report.

Run after a change: skin `bash scripts/s5.sh > work/logs/s5.log 2>&1`, then `bash scripts/full.sh > work/logs/full.log 2>&1` (ends with FULLDONE); after a change of clips only `scripts/full.sh clips`. Never two of them at once: both write `work/rig.npz`.

Folded triangles: `python3 scripts/folds.py` lists them (mostly ankles in Death).

## The eight attack questions (REVIEW_PANEL.md, 2 A)

1. Reads as a blow: yes, the arm is up at 0.43 s, the claws run from 0.50 s, hit at 0.733 s (native 0.625, ratio 1.17).
2. Wind-up: right hand out to the side and up behind the shoulder, left hand before the chest, chest turned 30 degrees away; slowest point 1.1 m/s, no stop.
3. Path: one arc from high outside right, forward at face height, down across to his left; hit at x -0.13, 1.01 m ahead, 1.41 m high.
4. Rotation: palm and spread claws face the victim at the hit; no turn of the forearm above 25 degrees per frame.
5. Grip: none, bare claws; wrist at most 41 degrees.
6. Weight: pelvis peaks at frame 18, upper arm 21, chest 22, claw tip 22, forearm 23 (the chest is one frame late against the wanted order); both feet stay (0.3 and 5.0 mm), run-on 8.4, 6.7, 5.5 m/s, then a slow return.
7. Nothing through the body: arms 24.7 cm clear of the head; tail 0.9 cm in the calf with 3 points at frame 24.
8. Hands: right open and spread at the hit, relaxed after it; Cast: both palms towards the victim at the release (frame 24, 0.80 s).

## Lead's last look (28 Dec): ACCEPTED, nothing left to build
- U1, U2, fingers, LOD1-3 (3,199 / 1,300 / 719) and shadows checked; every level filmed in all nine clips; checksums and both `git apply --check` good. Waits in `ready/` for the user's word.
- To save room the lead deleted `review/ingame/bank_old`, `bank_new`, `p6_dist`, `p6_far`, the unnamed pictures of `review/panel1/astra1/ortho`, and packed the `.npz` files under `work/` (same arrays, compressed).

28 December: new skin and face accepted by the lead. Waits in `ready/`; not installed.
