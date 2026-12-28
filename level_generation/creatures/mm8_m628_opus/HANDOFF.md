# Handoff mm8_m628

**INSTALLED 28 December 2026 on the user's word** (`opus_wave/install_leadg.sh`), with the old clip names kept as second names for published mods. Way back: `work/before_install/`. Every "not installed" below is older.

**28 December, 13:50: FINISHED, nothing runs, NOT INSTALLED.** Shapes of all levels accepted, dark paint done, final bakes, full game round on the final file, `ready/` complete (GLB 2bd7cfb3..., `actors_rows.patch`, `sha256.txt`, `INSTALL.md`). Waiting for the lead: look at `review/dark/before_after.png` and `review/far/7_all_levels_real_size.png`, then install by `ready/INSTALL.md` (step 5: an engine test asks for old node names).
`export/mm8_m628.glb` = `ready/mm8_m628.glb`: LOD0 11,964 / 3,885 / 1,563 / 774, shadows 1,158 / 861 / 586 / 349. LOD0 mesh, clips, skeleton, skin and ramps identical to the end of part 1 (`work/before_reduce/mm8_m628.glb`; proof `work/far_files.txt`).
Change the paint again: `scripts/tune.json` (last block `holes`), `scripts/paint.sh compose` (writes a LOD0-only export), copy that to `work/dark/lod0.glb`, `scripts/far_paint.sh 3 2 1`, `scripts/export_far.py`, `scripts/candidate.sh`; look with `scripts/dark_shots.sh x` and `scripts/dark_sheet.py`. README has the rest.
Deleted at the end: `work/private_game`, `work/cand*`, `work/tmp`.
Game rounds need `scripts/private_game.sh` (hard-linked copy, delete it afterwards) and, for the far rounds, `scripts/far_pose.py attack=Attack:25 run=Run:5 corpse=Dead:0`.
Known: inside of the coat .92 / .92 / .78 and chest wall 1.04 / 1.17 / 1.22 of LOD0's brightness at the three switches (LOD3: a few pixels); boot front and glove back below 32 in the viewer's shade on purpose, black leather. Death frame 10: arrow in the shin 4 mm, as at the end of part 1.

**28 December, 10:25: panel round 3 repaired (25, 26, 15, 27, 16, 28, 14, 11 and the teeth), far levels being built.** End of part 1 = `work/before_reduce/mm8_m628.glb` (fa6b76e4). Gates: `review/panel3_fixed/gates/`, teeth: `review/panel3_fixed/teeth.png`. Far levels: `scripts/far.json` (specs), `far.sh <levels>`, then `export_far.py`, tests `far_cmp.py <l> all`, `far_joints.py`, `far_flicker.py`, `far_shadow.py`, `far_game.sh`. Cooked test states: `work/cand*`, private game: `work/private_game`, delete both at the end.

**State 2026-12-28, 02:00: last changes before the review panel done, `ready/` complete (mm8_m628.glb, actors_rows.patch, sha256.txt). Nothing installed. Waiting for the panel.** LOD0 only (11,957 triangles); far levels are built after the panel.

Order of work for any change: `scripts/panelfix.py` (positions and weights after the freeze: fit_cuff/fit_hem.json, `seal.py`), `scripts/solve_all.sh`, `scripts/paint.sh compose`, then `scripts/lastrun.sh` (solve, export, private game copy, candidate rounds), gates into `review/stopB/gates/`, copy to `ready/` with new sums, delete `work/private_game` and `work/cand`.
Pictures: `review/stopB/{face_1m,day_beside,tomb_beside,corpse_back,shot_in_flight,attack_final}.png`, `attack_final.mp4`, `review/claude/compare_*.png`.
Known and left: bow grazes the torn hem in one frame (Attack 4, Hit 4; turning the bow further puts the string through the forearm); bow rolls back 12 degrees at Attack 4 and 18 at 33 to keep the string off the arm; right humerus head up to 23 mm in the shoulder blade, under the coat; left wrist sideways 38 (Hit) and 39 (Fidget) degrees; Run heel 130 and 137 mm per frame.

Everything below is the older log, oldest first; where it differs, the lines above hold.

---

State 2026-12-26: STOP A finished (grey body, game mesh of 11,807 triangles, 78 joints, eight clips on the real body). Nothing installed, nothing paid. Waiting for the lead's review; next stage is UVs, bake and paint. Never write into `assets_dev`; donor clip names stay in `work/donors.txt`.

Current files: `work/s_*.npz` (detailed and game parts), `work/final.npz` (mesh, rig, weights), `work/fin_<clip>.npz` (joints), `work/body.glb` (flat colours, all clips). Pictures and gates: `review/stopA/`. Order of the scripts: README, "How to run".

For the install rows: node `Bow`, offset [-0.035, -0.030, 0.0835]; impact .900; walking Walk, stride 1.36; run Run, stride 2.34; `upper_body_root` B_Spine; look nodes B_Neck and B_Head, 35 and 20 degrees (corners checked). The arrow's scale track must stay STEP.

Open points
- Attack: string 6 mm in the bow forearm in three frames; motion trace flags the right upper arm at 1.10 s (60 degrees in a tenth of a second), mostly the chest turning back with the arm hanging.
- Bow leans more to his left in the stand than the sprite's.
- Death: right elbow lies about 18 cm up, the arm rests on the hand.
- The skull's game mesh has no teeth, only the slit; teeth come from the normal map.
- Run: half of the cycle is in the air. Judge it in the game at chase speed.
- 193 triangles are free up to 12,000.
- LOD1 to LOD3 of the bow: holes, claws and spare arrows go first, strings, wheels and the ring of vertices at the Nock stay.

## 27 December, second worker: changes after STOP A, then UVs and paint. RESUMED 27 December 21:45
No job of this project runs. No private game copy exists. Nothing installed, nothing outside this folder written, no Codex or Meshy used. Old parts and scripts from before: `work/before27/`.

**Done**
- 1 face (skull.py), 2 hood (cloth.py), 3 bow upright in the stand (clips.py, attack.py), 4 left breeches leg, skirt, belt wider at its foot (cloth.py), 5 string clear of the forearm: attack.py turns the bow in the hand until 36 mm are free; clips.py keeps first and last frame of Hit and first of Death on the stand. All clips: contacts none.
- 11,796 triangles: 699 faces nobody can see are left out by rig.py from `work/hidden.npz` (hidden.py; valid only for exactly this mesh). `scripts/regrow.sh` repeats everything after a change of coat or legs.
- Both gait gates pass on `work/body.glb`. Logs: `work/tmp/gates27.txt`, `work/tmp/holes27.txt`, `review/stopA/gates/`.

**Current files**: `work/s_*.npz`, `bow.npz`, `final.npz` (mesh, rig, weights), `fin_<clip>.npz`, `body.glb` (all grey, all clips); checked with `scripts/whole.py`.

**Not judged yet**
- Pictures of the last belt and breeches change; films of Hit, Fidget, Death and Attack with the new stand (Hit: bow moved up to 138 mm by the solver, Death 59 mm).
- See-through list of `holes27.txt` against the one accepted at STOP A; faces wrongly left out would show there. `motion_scan.txt`, `energy.txt`, `cloth_motion.txt`: written, not read against the limits.
- Look corners (look.py) with the new stand.
- Limb table of the stand, 5 over the limit: coat depth at 142 +12 %, right upper arm bone -27 %, right fist +16 %, right knee height -3.1 %, bow top +2.0 %.

**Written, never run**: the paint chain, ported from `mm7_m398_opus`: `scripts/{sets,freeze,uv,dens,bake,flat,repaint_views,project,merge,compose,export,tview,ingame,bind}.py`, `tune.json`, `{paint,candidate,private_game,game_round,codex_all,codex_repaint,vshots,tv,blv,g}.sh`, `references_repaint/CODEX_BRIEF.md` (17 sets, 68 pictures). `export/`, `work/repaint/`, `work/maps/` are empty; `work/frozen/` does not exist.

**Next step**
1. `bash scripts/stopa_all.sh` (pictures and films into `review/stopA/`), look, save the new ones as `review/stopA/6_*.png`, copy `work/body.glb` to `export/mm8_m628_grey.glb`. Fix what is wrong before the freeze.
2. `gltf_venv/bin/python scripts/freeze.py go`; `scripts/blv.sh uv.py Body -- uv.py Head -- uv.py Bow`; copy `work/geo_*.npz` to `work/frozen/`; `scripts/g.sh dens.py` (body at least 1,000 px/m, use 68 / 65 %).
3. `scripts/blv.sh bake.py Body 0/3 -- bake.py Body 1/3 -- bake.py Body 2/3 -- bake.py Body ao -- bake.py Head -- bake.py Bow ao`; `scripts/g.sh flat.py`; `scripts/blv.sh repaint_views.py`; open the renders.
4. `scripts/codex_all.sh <the 17 sets of sets.py>`; open every picture; `scripts/paint.sh project <sets>`; afterwards `scripts/paint.sh compose` after each change of `tune.json` (writes `export/mm8_m628.glb`). Check the bitangent sign with one known bump in the game.
5. Gates on the candidate, `candidate.sh` (also writes `export/actors_rows.patch`), `private_game.sh`, `game_round.sh`, viewer, STOP B.
Heavy places are scarce: Blender steps waited 3 to 10 minutes each today.

**After the resume (22:00)**: right upper arm bone was too THIN, not too short (length right within 1 px): 1.24 times thicker in bones.py, now -11 % and within a pixel. Coat depth: the table read sprite and model at different heights; at equal height +2 %. Hanging hand closed to a loose fist (`RELAX` in final.py); width stays 109 against 94 mm. Skirt top lowered to 1.158 so nothing sticks out above the belt. `scripts/regrow_all.sh "<py.sh args>"` repeats everything after a change of any part. (Skirt top put back to 1.172: the dark spikes at the belt were HOLES, hidden.py left out coat faces with a visible corner; it now tests nine points per face; 522 hidden, 11,973 triangles.) FROZEN 22:20 (`work/frozen/`). Queued: stills into `work/tmp/st_f`, films, UVs (`work/tmp/uv1.txt`). If the stills show a fault: delete the files of `work/frozen`, correct, freeze again.

**22:45**: stills opened, good (`review/stopA/6_*.png`, `export/mm8_m628_grey.glb`). UVs accepted and frozen: use Body 73.8, Head 66.7, Bow 65.9 %; median 1115 / 1162 / 976 px/m; stretch p90 1.18 / 1.17 / 1.48. Fourth button (a shard in the skirt's slit) taken out of the frozen body file (`dropbutton.py`): 11,957 triangles. `lost.py`: left-out faces cost 12 pixels in nine views of the stand. Running: bakes (`work/tmp/bake1.txt`), renders (`work/tmp/views1.txt`).

**22:56**: bakes done (head baked as shard `Head 0/1`; flat.py now stops when a shard is missing). Running: `repaint_views.py` (68 renders, `work/repaint/`, about 25 minutes) and `scripts/codex_flow.sh <17 sets>` (paints each set as soon as its renders are there; log `work/tmp/codex_flow.txt`, `work/logs/codex_<set>.md`). Then: open every picture in `references_repaint/`, `scripts/paint.sh project <sets>`.

**23:25**: pictures of skull, hood, coat, skirt, belts, bands, ribs, bones, extrem, glove, breeches, boot, riser there and (first eight) opened: good. project.py no longer samples the painter's ground inside openings. Open: plates, limbs, wheels, arrows; then `scripts/paint.sh project <17 sets>`.

**23:40**: all 68 pictures opened and accepted. Running `paint.sh project plates limbs wheels arrows` (the other 13 are projected), which also merges, composes and writes `export/mm8_m628.glb`.

**23:50**: first painted GLB; 95 inward faces of the spare arrows turned in the frozen bow UV file (`inward.py fix`, done once), grade in `tune.json`. Running: pictures t3, t4 (`work/tmp`), `candidate.sh`, `private_game.sh` (PRIVATE COPY `work/private_game` EXISTS NOW: delete by full path at the end).

**00:10**: game pictures day1, dark1 good (`review/ingame/`). Running: game_round fight1, face1, back1 (`work/tmp/gr2.txt`).

**00:35**: lead's order: go through LEADG_NOTES 'What the first review panel found' (UVs are frozen: move vertices only). Game pictures fight1, face2, shot1 done, to be looked at.

**00:50**: `scripts/panel.py` (new): the panel's points on the real mesh, every frame -> `work/tmp/panel1.txt`.

**01:05 panel findings (real mesh)**: Walk swing hiccup f10/11; Run swing two humps; Attack bow roll 45 out/31 back f0-10, string through forearm f5,f33, arm spin R f32-35, blades/ribs through coat back 12 mm; L breeches hem cut by tibia; corpse bow 31 mm + hand in the air; first frames of Attack/Hit/Death 30-47 mm off the stand (swivel smoothing in solve.py); breeches over boot cuff; jaw/mail; skirt/breeches Run f27. To fix in that order: clips (solve/attack/clips -> final.py), then weights.

**01:40**: clips changed for the panel points (solve.py end anchoring, clips.py gait smoothing/onehump + corpse lower, attack.py crossing f4/33, roll, elbow after release, final.py ends()). Old state: work/tmp/before_panel/.

**02:20**: `scripts/panelfix.py` (weights/33 points after the freeze: boot cuff, hem, blades; backup work/frozen_before_panel/). Export with new clips done. Next: look q1/p3 pictures, gates, candidate, game shots, STOP B.

**00:30 (28 Dec)**: candidate.sh was cut off once by a time limit: cook again BEFORE game rounds (day2 shot2 dark2 lod2 lod3), log work/tmp/cand2.txt, gr4.txt.

**00:50**: game pictures day2 dark2 lod2 lod3 shot2 done with the new candidate; running: spr2 inst2 face3 back2 corpse2 sprdark2 (gr5.txt), films review/stopB (fd.txt).

**01:10**: attack film and shot in flight good (review/stopB). Gates on the painted candidate -> review/stopB/gates/.

**01:40**: tone.py: mine far lighter than the sprite in the game (mail 4.2x, coat 2.7x, straps 2.8x) -> retone.py, darker tune.json; blade L weight back. Then cand_rounds day3 face4 dark3 (gr6.txt).

**02:00**: final grade (retone.py). Final rounds day4 back4 face5 dark4 fight4 (gr7.txt), then viewer, gates on export, delete work/private_game, clean up, STOP B report.

**02:20**: films walk, run, death, hit opened, good; dungeon tone matches the sprite; rust back to orange-brown. FINAL export; rounds day5 dark5 face6 back5 corpse5 shot5 (gr8.txt). Then viewer, gates, delete work/private_game, clean up, report.

## STOP B reached, 28 December 00:20 (real clock; the times in the entries of this night above were written ahead of the clock)

- Candidate `export/mm8_m628.glb` (00:14), rows `export/actors_rows.patch`. Nothing installed.
- Final pictures: `review/ingame/{day5,dark5,face6,back5,corpse5,shot5,lod2b,lod3b}`; sprite and installed model in the same place: `spr2`, `sprdark2`, `inst2`. Older rounds deleted.
- Films and sheets `review/stopB/`; the films show the clips, rendered before the last darker grade. Gates `review/stopB/gates/`.
- Tone against the sprite: `scripts/tone.py day5`; grade set by `scripts/retone.py` (writes `tune.json`; the tune.json from before: `work/tmp/before_panel/tune.json`).
- `work/private_game` and the raster caches are deleted; `scripts/private_game.sh` builds the copy again, `raster.py` the caches.
- `holes.sh` writes into `review/stopA/gates/` and has overwritten the list of STOP A there; the first list after the freeze is `work/tmp/holes27.txt`.
- Next: wait for the lead's answer. Open points: arrow turn frames 8 to 12, mail and glove still lighter than the sprite by day, boot cuff in Hit and Death, far levels.

## After STOP B (28 December): lead's last changes before the panel (UVs, mesh, triangle count frozen)
1 mail grey steel + rust a quarter (measure review/lead_native/head.png); 2 skull: teeth near bone, dark line, sockets smaller and slanted; 3 hem holes in tier colour, stains, glove darker; 4 arrow swing 8-9 frames on an arc; 5 boot cuff and hem weights; 6 string free of the bow arm; then gates, pictures (face, day beside sprite+installed, tomb, shot, attack film), `ready/` like mm6_ske_opus/ready. Report <= 25 lines. No far levels.
Also asked (faults of the MM6 skeleton's panel), before ready/: (1) bone groups against each other every frame, Death and corpse above all; (2) sideways wrist bend in the shot <= 30 deg, both; (3) radius and ulna stay two bones when the hand turns; (4) heel height per frame at lift-off Walk/Run, no jump > 80 mm; (5) tomb at 5 m: skull, bare arm, bow stand out, three tiers. Repair if small, else report numbers.
Paint of the last changes: `scripts/last.py` (called by compose.py), settings `scripts/tune_last.py` -> tune.json.

**Clips and weights of the last changes done**: arrow swing 9 frames <= 15 deg, string clear of the arm in all clips (strbone.py), hem and cuff fitted (fitw.py -> work/fit_*.json, applied by panelfix.py), corpse elbow up. All clips solved again. Now: look at paint h2.png, then candidate rounds, gates, films, ready/.

**Final model of the last changes exported; gates in review/stopB/gates ok** (gait, spin, bones.txt, panel_points). Running: private game copy + rounds day6 face7 dark6 back6 corpse6 shot6 (gr10.txt), attack film attack_final (af.txt). Then ready/, viewer pictures, delete copy, report.

## PAUSED 28 Dec 01:04 (usage limit; coordinator's order). Resume here
Done: attack.py NEED .040 solved (contacts none, string cuts no frame, bones.txt); paint of the last changes composed; `export/mm8_m628.glb` (00:50) is the final candidate and complete.
Gates on it, review/stopB/gates/: gait_gate and gait_gate_game PASSED, 0 spin flags, bones.txt, panel_points.txt. look.txt written but NOT read yet.
Rounds of 01:02 in review/ingame: day6 dark6 back6 face7 looked at and good (mail steel with rust, teeth pale with parting, tomb: skull, bare arm and bow stand out in all three tiers). corpse6 finished, NOT looked at. shot6 was still running when this was written: check review/ingame/shot6 and work/tmp/gr10.txt ("shot6 exit 0").
Pictures: review/stopB/day_beside.png, tomb_beside.png, attack_final.png and .mp4.
Open finding: see-through holes 6,801 (Attack 1516, then 2745, 1793, 747 in the order of gates/holes.txt) against 6,449 at STOP B and 6,333 in work/tmp/holes27.txt. holes.sh now writes to review/stopB/gates, STOP A's folder holds the STOP B list. Cause not looked for.
Paint finding: eye sockets still large and black at 1 m (face7), only a thin shaded strip; the order wanted the black smaller and slanting to the nose.
Tone by day against the sprite: mail 2.69x, glove 1.81x, coat 1.77x, bone about 1x.
Bone numbers for the report: bow rolls back about 12 deg at frame 4 and 18 at 33 (measured with NEED .041, scan says 12 with .040); right humerus in the blade up to 23 mm under the coat; left wrist sideways Hit 38, Fidget 39, Death 28; Run heel steps 130 and 137 mm, Walk 84; Death cuff 22 to 41 mm by number in frames 6 to 10, pictures clean.
Next: 1 look at corpse6 and shot6, shotsheet.py for the shot in flight; 2 read look.txt, find the extra holes; 3 sockets (tune_last.py, compose Head; then the GLB changes: repeat day/face rounds and gates); 4 viewer (build_leadg.py, SET=leadg compare_viewer.sh mm8_m628); 5 ready/ (does NOT exist yet): mm8_m628.glb, actors_rows.patch (export/, dry run applies), sha256.txt; 6 delete work/private_game (hard-link copy, still there; first check no process of mine uses it), keep <P> under 2.5 GB (2.18 GB without the copy); 7 report, at most 25 lines, own faults first.

01:31 resumed. Holes fixed: scripts/seal.py (called by panelfix.py) joins the cuff's inner ring to the breeches' ring, straps and hem lining follow the cloth: 6,801 -> 6,226. Socket rims moved up to 6.5 mm + depth-graded fill (last.py, tune_last.py). corpse6, shot6, look.txt read: ok. Next: look at sockets (work/tmp/s2.png), game rounds *7/8, gates again, ready/, viewer, delete work/private_game and work/cand.

01:45 Sockets good in the game (face8, review/stopB/face_1m.png). Gates repeated on the final GLB (01:42): ok. Running: lastrun.sh rounds corpse7 dark7 back7 shot7, attack film, holes. Then ready/, viewer, clean up (shot5, shot6, day2/5/6, dark5/6, back5/6, face6/7, corpse5/6, private_game, cand), report.

28 Dec 02:17 Panel round 1 received: review/panel1/panel.md (20 points, never write there). State before it saved in work/tmp/before_panel1/ (clips, fins, frozen, scripts, GLB). Working order: gaits, sockets, attack, vertices, fall, paint, stand.

### Panel round 1, repairs, state 28 Dec 02:35 (work in progress, nothing exported yet)
- Gaits (1, 2, 12): `scripts/stride.py` plants the feet, `scripts/clips.py` gait() closes the trunk; Walk and Run solved, own gate `scripts/solegate.py <glb>` still to be run on the new export.
- Glove (4): twist spread over forearm / twist bone / hand (final.py) and one bone per ring (scripts/shape2.py, called by panelfix.py); check with `scripts/glovesize.py`.
- Attack: release starts at f27 (5), arrow keeps its length out of the rack (8), nearer anchor DX 13 (9, `scripts/anchor.py`), lower limb clear of the knee KN "0 14" (7, `scripts/kneebow.py`).
- Beware: final.py reuses the old clip file when attack.py fails; always check the exit code of the solve.
- Next: Hit f4 (7), thumb (10), hook (11), sockets (3), hood, knee, boot, forearm (6, 14-16), fall (17-19), paint (13), stand (20), then export, gates, frames, game round, ready/.
- Comparison state: `work/tmp/before_panel1/`.
- 03:10: all 20 points have a first solution in the scripts; export = work/tmp/r4.glb. Open: look at every frame, all gates, game round, ready/, viewer.
- Lesson: never put a `#` comment inside a one-line statement chain (it switched off the skirt pendulum for a while).
- 03:25: candidate `work/tmp/r5.glb` = export; all numeric gates pass (sole, loops, flips, gait gates, spin 0). Running: `scripts/allframes.sh` on r4.glb (same Walk/Run/Death; Attack from f28 on must be rendered again from r5). Next: look at frames, private_game.sh + cand_rounds.sh, ready/, viewer, clean-up, report.

## 28 Dec, after panel 1: final build r8
Seat gap solved in shape2.py (the two breeches tops meet in the middle). Running: solve_all, compose, gates, close-ups r8_*, then second game round (private_game), ready/, clean up, report.
r9: linings of hem and coat set deeper (black patches at Run f23-25 back and at the knee hem were there before the panel too). Then film9 (h_new), allframes r9, game round 2.
- 04:35: FINAL export = work/tmp/r10.glb = ready/mm8_m628.glb (sha c777e3eb…), patch unchanged, dry run ok. Gates of this file: review/panel1_fixed/gates/. Walk and Attack looked at frame by frame (film of r9 = same but for 3 mm of hidden hem lining), game round 10 (face2b day10 corpse10 dark10 back10 shot10 walk10 chase10) looked at: ok.
- Running: work/tmp/rest9.sh (films Run/Death of r9, holes.sh, close-ups r10_c.png, game face1c). Then: delete work/private_game, work/cand, old files in work/tmp; viewer; report.
- Known small rests: Death f11 spare arrow grazes the left breeches (11 mm edge, one frame); seat gap 12-15 rays of 10,500 (before 49-106); thin sinew fingers at Attack f15-18 (little finger 4-5 mm).
- 28 Dec, DONE after panel round 1: ready/ = export (sha c777e3eb…), viewer data and compare pictures renewed, evidence in review/panel1_fixed/ (every frame of Walk, Run, Attack, Death; details; game round 10; gates/). private_game, cand and old temporary files deleted; comparison state in work/tmp/before_panel1/.
- Open small rests: 11 (little finger 4-5 mm at f15-18, string 4-5 mm in fingers at f26), 17 (hair-thin crescent beside the left thigh, 12-15 of 10,500 rays), 18 (left front corner stands off the thigh in the fall, lower than before), Death f11 spare arrow grazes the breeches (11 mm edge, one frame). Far levels not made. Next: panel round 2 or install, both by the lead.

## 28 Dec, panel round 2 (order: 21+17, 22+8, 11, 6, 16, 23, 15, 14, 24; list review/panel2/panel.md, never write there)
Present state saved: work/tmp/before_panel2/ (GLB, npz, scripts).
- 06:25 (after a stop at 05:35): 21 repaired in shape2.py (front of the breeches' top ring back inside) + final.py (HULL 1.1, GAP .010, FINE 1, TOP 1.075); gate `scripts/through.py <glb|fin|folder>`: before 79 cm2, trial 0. All clips solved with it (solve1.txt, exit 0). 22+8 written: attack.py (arrow on the nock at f27, rack from f28), export.py (arrow length linear, one extra key just before f27), gate `scripts/handover.py <glb>`: before 247/122 mm; Attack must be solved again. Next: 11 fingers (final.py hookcurls/bend; gate `scripts/cords.py`), then 6, 16, 23, 15, 14, 24. Nothing exported yet: export/ and ready/ are still round 2.
- 07:10: new `scripts/shape3.py` (after shape2 in panelfix.py): 6 hood lining on the edge + 2 faces, 14, 15 (with new normals), 16 (weights, closed strap z .103-.131), 23 (bands laid on, lower one 17 mm up), 17 floor of lining (21 faces). 11: final.py (little finger folded, sharp hold to f26). Gates: `through.py`, `handover.py`, `cords.py <glb> 13 27 .25`, `pocket.py <state> hood|fall`, `bands.py`: all ok on fin. Clips solved (solve3.txt). Next: 24 paint (inner left thigh), compose, pictures, all old gates, every frame of Attack/Death front/left/above, game round, ready/.
- 07:35: all 11 points built, export = work/tmp/r21.glb (sha aca111ed…); build order in scripts/build_all.sh (panelfix, solve_all, compose). Death skirt settings FALL/SMO/LIE in final.py. 24: scripts/tongue.py (baked shade was white where the thighs overlap at rest). Gates in review/panel2_fixed/gates/. Running: scripts/film3.sh r21.glb f21 (every frame Attack/Death front, left, above). Then: holes.sh, lc.py, private_game.sh + rounds, corpse from the head end, ready/, viewer, report.
- 07:20: the flap stood up like a board on the corpse (r21/r22: 100 mm over the thigh, round 2: 34 but the leg cut through). Now in final.py for Death: only the coat's outside counts (OUTER), turning costs more (TURN .15), FALL [.022,10,16,.008], LIE .050; in shape3.py the left breeches lie flatter under the flap. Flap 64 mm at its corner, draped over the thigh. LOWER LIE or TURN tips the flap off the thigh to the side (wobble 19+, thigh bare): do not. Next: r23 = scripts/build_all.sh, gates_all.sh, film3.sh, game round.
- 07:45: r23 (sha e88c2a26…) = final export, all gates ok (review/panel2_fixed/gates), all 84 frames of Attack/Death looked at from 3 sides, bones identical to round 2 except skirt/draw fingers/arrow swap (kept.txt). Running: game rounds *11 (work/tmp/rounds11.txt), private copy in work/private_game (delete after, with work/cand). Then: work/tmp/holes2.sh, ready/, viewer, tidy, report.
- 28 Dec 07:50, DONE after panel round 2: ready/ = export = work/tmp/r23.glb (sha e88c2a268d59…, patch 2dc81fd3f795… unchanged, dry run ok), 11,980 triangles. Build: scripts/build_all.sh. Gates: scripts/gates_all.sh <glb> <folder> (glb needs <name>.parts.npz beside it = work/frozen/rig.npz), scripts/holes_now.sh, scripts/kept.py. Evidence: review/panel2_fixed/ (films of every frame of Attack and Death from front, left, above; details; game round 11; gates/). Viewer data and compare pictures renewed. private_game, cand, trials deleted; comparison state of round 2 stays in work/tmp/before_panel2. No job running. Open: far levels, install (not ours).
- 08:07: NEW ORDER after panel round 3: part 1 = 8 SHOULDs of review/panel3/panel.md (25,26,15,27,16,28,14,11), part 2 = far levels (REVIEW_PANEL.md sec. 4; mm6_ske_opus far_*.py). Never write into review/panel1-3.
- 28 Dec: part 1 in work: 25 (extra keys in export.py, gate armcords.py), 26 (clips.py SINK/HEEL, gate floorline.py), 27 (gate glovecoat.py), 15 (shape3 block 15, gate cuffray.py), 16, 28 (limbwidth.py), 14, 11 built; NEW point from the coordinator: single rounded teeth + chin edge, picture review/panel3_fixed/teeth.png; then all gates, then far levels

**28 Dec, panel round 3:** all 8 points and the new teeth (`scripts/teeth.py`, 16 single teeth per row, called by panelfix.py and last.py) are in the sources; full build + gates running, output `work/tmp/build7.txt`, gates into `review/panel3_fixed/gates`. Then part 2 (far levels, `work/reduce/`). Old state for comparisons: `work/tmp/before_panel3/`.
