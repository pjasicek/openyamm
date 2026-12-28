# Handoff `mm7_m270_opus`

**INSTALLED 28 December 2026 on the user's word** (`opus_wave/install_leadg.sh`), with the old clip names kept as second names for published mods. Way back: `work/before_install/`. Every "not installed" below is older.

**FINISHED, accepted by lead G on 28 December 2026, 13:26. Nothing runs, nothing is installed.** `ready/` is final (LOD0 to LOD3 11,932 / 3,397 / 1,348 / 699); install by `ready/INSTALL.md`. This replaces the state notes below; the state before the last step is in `work/before_uv`.

State 2026-12-28: paint round after STOP B. STOP A was accepted with five changes, then two more (brows, staff stripes): `opus_wave/lead_messages/mm7_m270.md`. Nothing in `assets_dev` or `assets_source`.

## Done
- **Attack** (`clips.py attack()`): trunk thrown back 29 degrees, crystal .70 m ahead at release (.633 s), highest point 1.86 m (crown 1.70), jaw 16 degrees. Leg > skirt 8.5 mm (was 26.6): the strip fit in `mailskirt.py` now measures the skinned cloth against the legs and refits.
- **Shapes**: slanted brows over deep slanted sockets, narrow jaw, 8 + 8 teeth, `Cheek`, blunt crown towers, sleeve with uneven ends and deep rolls. Body 12,000 triangles, staff 752.
- **Coif**: the neck trim came out through it at the back in `Hit` (and 1 to 2 mm in `Attack`); the gate never measured it. Weights now follow the chest up to 1.39 m (`rig.py`); `scripts/cover.py` measures it: nothing comes out in any clip.
- **Staff stripes**: only the preview (`clay.py` had 60 samples on triangles 1.2 m long). `work/tmp/wood.py`: no doubled or flipped faces. Proof from the GLB: `work/film/shaft/`.
- **Frozen**: `work/frozen/{rig,low,high}.npz` (mesh final; only weights may still change, then copy `rig.npz` again).

- **Gates** on the grey body: all pass (`work/logs/gates.txt`); attack film `review/stopA/04b_*.png`, shapes `review/stopA/6_*.png`.
- **UVs** frozen (`work/frozen/geo_*.npz`): body 211 charts, 69.5 % used, visible parts 1015 to 1100 px/m; head 69 %, face 2020 px/m; staff 50 %. **Bakes** done and looked at: `work/<set>_normal.png` (2x), `<set>_ao.png`.
- Written, not run on real pictures yet: `project.py`, `merge.py`, `compose.py` + `tune.json`, the painted part of `export.py` (runs when `work/maps/ramps.json` and `m270_basecolor.png` exist; `--grey` for the plain one), `candidate.sh`, `bind.py`, `private_game.sh`, `ingame.py` (`--cast <distance>` films a cast), `game_round.sh`.

## State: paint round after STOP B (28 Dec); see the last line of this block for what runs

The lead accepted shape, clips, staff and spell and sent the paint back once (`opus_wave/lead_messages/mm7_m270.md`, last section). The accepted state is in `work/accepted_stopB/`; `scripts/same.py` proves that clips, skeleton, weights, triangles, UVs and the staff mesh are byte-equal to it.
- **Mail**: `scripts/mailrows.py` lays rows of single scales on by calculation (22 mm on the skirt, 16.5 mm on coif and sleeves; the old rings were 7.8 mm). Paint gives only folds and colour. Settings `scales` in `tune.json`.
- **Sleeves and brow**: `scripts/sleeve_calm.py` moves points of the sleeves (two calm folds, 26 mm shorter: bone at the elbow) and of the brow (inner ends up 5 mm). It always starts from `work/accepted_stopB`; run it again after anything that rewrites `work/rig.npz` or `work/frozen/`.
- **Face**: black sockets by place (`socket.eye`), cheeks in bone colour (`cheek`), violet coif lining with rows. **Steel**: `scripts/plates.py` (lights, middle line, muscles, seven rust spots). **Gold**: ramp in `tune.json`.
- `ingame.py --steps`: 10 and 20 m, two pictures each, 10 cm apart (flicker of the rows); `scripts/flick.py <run>` measures it.
- Average mail colour is kept at the accepted one (tiers `grey` and `violet` in `tune.json` lowered to make up for the light scale edges).

After a change of the clips, in this order: `clip_round.sh <clips>`, `lining_in.py` (the skirt's black lining, solved over all clips), `sleeve_calm.py`, `private_game.sh` (the copy was deleted after use), `look_round.sh`
with game runs, `W=1.23 J=1.55 gates.sh`, `panel.py` all clips, `opus_wave/leadg_flips.py export/mm7_m270.glb 60`, `deliver.sh`.
- `ingame.py --look` writes only `look_*.png`: the numbered stills in that folder stay old. Use a new run name.
- `strip.py` culls back faces like the game. The raster caches (`work/raster_*`) are rebuilt by `raster.py`.
- `bind.py` adds `release: staff_head`; the installed rows lack it and the spell left from the belt.
- Attack: the free hand waits where the shaft will come (`LET tc, tw` in `clips.py`); reaching after the shaft made the elbow jump 72 degrees in one frame.

Known faults before panel round 1 (for the present ones see the end): the rows flicker more than the old mail at 10 m (change over a 10 cm step .125 of the brightness, old .067; no bands); coif lining nearly black in the dungeon; Death right heel 111 to 114 mm per frame (leg thrown up in the fall); Attack hand 6 mm into the skirt at f20; jaw 6 and coif 8 mm in the neck ring, already in Standing; fingertips 61 to 72
degrees per frame when they close and open; from the front the skirt is narrow at the hem when he stands.

## Panel round 1 (28 Dec, 03:35): 15 points in `review/panel1/panel.md` (never write there)

State before it saved in `work/accepted_panel1/`. Order: shape (1, 5, 8, 9, 11, 12, 14), skirt (2, 4), clips (3, 6, 7, 10, 15), paint (1, 13).
- `scripts/shape_panel1.py` (always from `work/accepted_panel1`): cheeks out, jaw branch in, dark sheet, wings, bracers, sleeves, boots, teeth, rims, joint `Eyes` + two discs, return under the breastplate. Then `scripts/skirt_shape.py`: skirt outline from the bitmap with deeper folds (`work/skirt_rest.npy` = solver's rest).
- `scripts/skirtfit.py`: new strip fit (Gauss-Newton, stretch limit) and solved skin weights of the mail; `mailskirt.py` + `cloth.c` reworked (one rest shape, shape memory `hold`). `scripts/stretch.py`: the stretch gate (before: Jog 26.1 / 8.7 %, Walking 16.2 / 3.2 % over 1.5 / 2 times; trial with the new cloth: under 1 % / 0).
- `scripts/quick.py`: painted pictures of any clip in seconds without Blender. `scripts/eyes_joint.py`: way of the eyes.
- `scripts/blade_weights.py [skirt]`: shoulder blade takes the wing's weights; `skirt` puts the solved mail weights (`work/skirt_w.npy`) back after a new shape_panel1.py run. `pose.py wings()`: the wing follows the upper arm. `wingcut.py`, `fall.py`: the two new measures. `newpaint.py`: jaw branch paint and eye picture.
- Never run `sleeve_calm.py` or `throat_wide.py` again (their results are in `accepted_panel1`; they would undo the new shape). Order: shape_panel1 -> skirt_shape -> blade_weights skirt -> `motion_round.sh [noweights]` -> compose -> export.
- `skirt_shape.py` filters the wave from column to column out of the hung cloth (hem zigzag 23 mm, now 8). `lining_in.py`: hem row pinned 7 mm behind the mail (`PIN`), hem strip solved onto the lining's edge, top of the lining `HUB` -.09 / `BACK` .05 (other values nick the corpse's lap), its pinhole closed. `mailskirt.apart()`: in the landing the mail's front stays 35 mm above its back.
- `clips.py` limits threads itself: eight fit workers with all threads each drowned the PC.
- `between.py`: Death is exported with 60 keys a second (all tracks alike); the freed staff hangs on the turning left hand and left its path by 27 mm between plain keys. In `leadg_flips.py` a "frame" of Death is therefore 1/60 s.
- `export.py`: the eye discs have 2 % size everywhere but in the Fidget, where they grow (LINEAR) while still behind the sockets. `quarter.py` measures the exported file at quarter steps, `quarter.py eyes` counts eye pixels from nine sides.
- Small checks in `scripts/check/` (they were in `work/tmp`): legs, half (stretch between frames), prof (profile against the bitmap), try_clip. `jag.py` hem zigzag, `contact.py` fingers in wood and mail. `ingame.py --look --clip Fidget --eyes 200` films the eyes.
- STATUS: DONE 28 Dec 06:45. All 15 points built, `ready/` renewed (sha256 checked), game round `review/ingame/j_*`, overview `review/ingame/sheets_panel1/`. Nothing running, nothing installed, no far levels. Next: panel round 2 or acceptance by lead G.
- Faults left: soles 6.1 mm (Attack f9) and 4.8 mm (Walking f18) in the floor (broader soles; 2.3 and 1.0 before); left finger 3.3 mm (f19), right 2.9 mm (f22) in the wood; the unseen black lining still stretches (Jog 8 % of all skirt area over 1.5); profile at the knee 34 px against 31; fingers turn 61 to 72 degrees a frame at f11 to 14 and f20 to 21 of the Attack; flicker of the scales at 10 m kept as ordered.

## Panel round 2 (28 Dec): 10 SHOULDs, last repair round
Saved before: `work/accepted_panel2/` (compare everything with it). List: `review/panel2/panel.md`.
Build order now: `shape_panel2.py` (always from `accepted_panel2`; closes every one-sided edge, new jaw branch, sleeve) and `staff_cup.py` -> `skirt_shape.py` (depth) -> `motion_round.sh` (clips, weights, lining) -> paint of the new jaw branch -> `export.py`. Do NOT run `sleeve_calm.py`, `throat_wide.py`, `shape_panel1.py`: they bring back older shapes.
New gates: `backface.py` (daylight at one-sided edges, all clips), `wingcut.py` rewritten, `relief.py <clips.npz>` (fingers in the wood), `check/skprof.py <folder>` (depth and back edge of the skirt), `check/try_skirt.py` (trial of one clip).
Done: shape (daylight sky 9.05 -> 0.34 cm2 per picture), wings (`WEXT`), fingers (`relief.ease`), resting hand, skirt depth, no seat capsule in Attack.
Lining (last fault found by myself): after the skirt was reshaped the black lining of the BACK came through the FRONT mail in the fall (Death f13 to 15) and a loose solve made slits at the backs of the knees in Jog f12. `lining_in.py` now holds it near its own mail (KS 300, TAN 1, SH 8) and, in Death and Dead, behind the mail of the other side too (OPP, DM, SO). It judges all frames of Death, Jog, Hit, Attack.
New checks: `check/keep.py` (what must stay, against accepted_panel2), `check/outline.py` (lining past the outline), `through.py state=<folder>`, `check/who.py` (which lining faces come through), `check/jerk.py`, `check/slw.py`, `check/vs.py`, `check/mont.py`. `leadg_loops.py` and `leadg_flips.py` need `claude_shared/gltf_venv/bin/python`.
Final numbers: 11,988 triangles, staff 759; daylight sky 9.02 -> 0.34, deep 3.52 -> 0.85 cm2 per picture; wing in the sleeve 11 frames -> 0; fingers in wood 6.1 -> 1.9 mm at most; mail over 1.5x stretched 0.5 % (Jog); body joints of all clips and the crystal 0.0 mm off the state before.
Left: Attack f13 the upper and middle depth of the skirt are 80/105 px of the sprite's 102/123, f19 101/126/220 against 90/108/231; back edge in Walking 25 deg in 6 frames (was 19); daylight up to 1.9 cm2 at the armpits from low behind.
STATUS: DONE 28 Dec. `ready/` renewed (sha256 checked), game round `review/ingame/l_*` (l_walk every 5th picture; montages m_*.png beside), every-frame sheets `review/frames_round2/`. Older game runs j_* and h_* partly deleted. Private game copy deleted. Nothing running, nothing installed, no far levels. Next: panel round 3 or acceptance by lead G.

## Mail colour (28 Dec, after round 2): tier A looks splotched; one hue per tier, shade as smooth gradient. Textures only. Pictures review/mail_colour/. Never write review/panel3/.
Saved before the mail colour: `work/accepted_mail/` (ready/, maps/, rig, clips, geo).
Order from the lead (28 Dec): 1) mail colour, short report with pictures, WAIT for the answer; 2) part 1 = six points of `review/panel3/panel.md` in the order 8, 13, 14, 19, 20, 6 (at most 12,000 triangles, daylight gate must cover flanks and back of the wings and fail there on the present file); 3) part 2 = far levels by `opus_wave/REVIEW_PANEL.md` section 4, `REDUCTION_BRIEF.md`, `REDUCTION_BATCH4.md` (LOD1 4000 then 3400, LOD2 1600 then 1350, LOD3 900 then 700, shadows 1200/1000/600/350, staff 50/25/12 %; tools of mm6_ske_opus far_*.py, export_far.py, far.sh); 4) all gates, loops, flips 60, check_glb.py, game round from a private copy, ready/ with INSTALL.md, README, folder under 2.5 GB; final report at most 40 lines.
Mail colour DONE 28 Dec, waiting for the lead's answer before part 1. `scripts/mail_colour.py` (after compose.py; colours BASE and SHADE, strength LIT) writes only the region mask and ramps: R mail, G black linings, B shade. Checks: `check/hue.py <maps> ...`, `check/same_but.py old.glb new.glb`, `check/pair.py`; `ingame.py --colour`, `--mount <folder>`; `candidate.sh` takes CAND= and SRC=. Pictures `review/mail_colour/`, raw ones `review/ingame/n_*` (new) and `m_old_*`. In m_old_* the letters a and c in the file names are swapped. ready/ renewed. Nothing running.
Running: private copy work/private_game (delete by its literal path); colour C golden runs review/ingame/o_*. No stop after it: part 1, part 2.

## Panel round 3, part 1 (28 Dec) - state before it: `work/accepted_gold/` (mail colour with tier C golden, accepted)

Order of a rebuild now: `shape_panel3.py` (patch on `work/accepted_gold`, starts from there every time) -> `clips.py Attack Hit` -> `lining_in.py` (ALWAYS after shape_panel3, it writes the lining into rig and frozen) -> `export.py` -> `checks.sh` (log `work/logs/checks.txt`, ends "CHECK fin").
- 8 skirt in the cast: `clips.py` CAST, STEP, ROLLS, CASTDEPTH; `mailskirt.py` EXTRA, depth(); trial tool `check/try_cast.py`.
- 13, 14 daylight: `shape_panel3.py`; new gate `slits.py` (fails on `state=work/accepted_gold`).
- 19, 6 fingers: `relief.py` Wall (belt), edges sampled; LET in `clips.py`; gate `handbelt.py`.
- 20 throat: `shape_panel3.py`.
Then part 2, far levels (REVIEW_PANEL.md section 4, REDUCTION_BATCH4.md). No private game copy exists, nothing runs.
- Added 28 Dec 10:20: the hips forward cost the staff arm its reach (crystal up to 12.8 mm off its path beside f18/19): the staff shoulder goes 7 degrees along (`sh` in `clips.py attack()`), now 3.8 mm at most, 0.0 at the release. The joints lost the narrow mail of the lift: `mailskirt.fit` aims past the cloth for Attack (`sweeps=3, even=True`), `skirtfit.TURN` keeps the turns even from frame to frame. `check/castprof.py` = depth against the sprite with the right guide scale (2.53 mm; `skprof.py` still uses 2.853 for the release rows), `check/halfskirt.py` = mail at half steps between keys.
- Rebuild of the attack: `work/tmp/rebuild.sh` = clips.py Attack, castprof, castcheck, export.py, checks.sh (15 minutes, results `work/logs/checks.txt`, `gates.txt`).

## Panel round 3, part 2: far levels (28 Dec)
Everything in `scripts/far_*.py`, `far.sh`, `far.c`, `export_far.py`; results in `work/reduce/`.
- `far_spec.py`: ALL numbers (columns x rows per part and level, shadows, staff). `far_geo.py`: every part is a regular grid in LOD0, a far part is the same grid with fewer columns and rows, places AND weights averaged; skull, jaw, shoes, shoulder blades by quadrics; fingers and bones as bars; crown spikes as blocks; staff turned anew. Far materials are two-sided.
- `far_uv.py` own charts, `far_bake.py` textures from LOD0 by rays (`DRAFT=1` for trials; final about 9 minutes for LOD1/2), `far_cmp.py <level> [all] [tier=1|2]` numbers and sheet, `far_view.py` any pose, `export_far.py` hangs them onto the files of `export.py` (run `export.py` first), `export_far.py alone` single levels for the gates.
- Order: far.sh 1 2 3 w1 w2 w3 -> far_geo.py s0 s1 s2 s3 -> far_cmp.py -> export.py -> export_far.py -> deliver.sh.
- Part 1 is finished: every check passed 28 Dec 10:26 (`work/logs/checks.txt`), state saved in `work/before_reduce/` (sha256 in `work/before_reduce.sha256`).
- 28 Dec 11:10, found while comparing the far levels: the black lining came through the mail of the CORPSE (a 5 cm dash, made by the part 1 rebuild of the lining, NOT in `accepted_gold`; `through.py` had left the clip Dead out, and its 261 px in the fall were not followed up). `lining_in.py` now keeps the rim of the closed top away from the opposite side too; new check `check/lining_look.py`, in checks.sh (`accepted_gold` 38 mm2 on the corpse, passes; the state before the repair 920 on the corpse and 1474 in the fall, failed; now 28 and 235). `work/before_reduce/` = the end of part 1 WITH this repair; LOD0 in the delivery is identical to it.
- Far levels, order: `LOCAL=1 ../opus_wave/wave_heavy.sh g 16 bash scripts/far_all.sh` (20 minutes) -> `export.py` -> `export_far.py` (refuses a file that has levels) -> `export_far.py alone` -> `candidate.sh` -> `far_pose.py attack=Attack:19 jog=Jog:5 corpse=Dead:0` -> `far_game.sh` -> `deliver.sh`.
- Checks: `far_holes.py` (openings over all frames), `far_shadow.py`, `far_flicker.py`, `far_strip.py`, `far_cmp.py <level> [all]`; `1b 2b 3b` are the refused lower steps.
- Traps met: ends that turn back (Tier.two) must be taken by column (`AT`), a mean cut 43 mm off each flank; a gold ring needs the cuff's end inside it (`reach`); the dome needs its cap; more than three bakes at once go over 14 GB; `np.load` archives must be read into memory before a Pool forks.

## STOPPED 28 Dec 11:22 on the lead's order (nothing running, private game copy deleted, nothing installed)
Before going on read `../opus_wave/lead_messages/ALL_dark_paint.md` (not read yet) and `mm7_m270.md` beside it.

**Done**
- Part 1 with the lining repair: all checks of `checks.sh` PASSED again at 11:19 (gates, cast, handbelt, fingers, stretch, wingcut, slits, lining; `work/logs/ck/`). End state with sha256: `work/before_reduce/`, `work/before_reduce.sha256`.
- Far levels built, baked and in `export/` (body 11,932 / 3,478 / 1,442 / 758, shadows 1,167 / 881 / 504 / 335, staff 759 / 388 / 204 / 108); LOD0, clips, skeleton, textures byte-identical to part 1; `check_glb.py` no FAIL. LOD3 new: dark lid inside the hem (`lid()`), trunk core gone.
- Forced levels in the game at 345 / 855 / 2130 units, standing, attack, jog, corpse: `review/far/game_far*.png` (`far_sheet.py`). Looked at attack, jog and corpse: no missing part, switches inconspicuous. Motion strips `review/far/motion_*`.
- Refused lower steps 1b / 2b / 3b with their faults (draft textures, real size: `work/tmp/vs.py 1,2,2b 220 2 Standing:0:0:0 ...`): 1b black notch in the hem over the shoe and gashes at the collar; 2b black slits in the hem, black cuffs; 3b black shoulders and cuffs.

**Half done**
- The levels are 78 / 92 / 58 triangles over the second targets (3,400 / 1,350 / 700). Plan: take out what is hardly seen (`scripts/far_seen.py`, lists in `work/logs/far_seen_3.txt`, `far_seen_2.txt`; LOD1 not measured, slow, run it in the background). LOD3: both Bone.radius (12), Blade L and R (25), Trim.neck (12), skull 66 to about 58. LOD2: Tier.shelf1, NeckPad, Jaw.ramus, Bone.radius, Tier.shelf. Keep Eye (red in the Fidget) and Leg.shin (seen in the Jog). Nothing of this is in `far_spec.py` yet.
- Full game round: p_day, p_look, p_corpse, p_dead, p_fight, p_walk, p_chase, p_cast ran (not looked at); p_eyes and p_steps were cut off or incomplete; dark spot (LOD0 to 3) and shadow quality 3 (`--shadows`) not run.

**Next command**: after the change in `far_spec.py`: `LOCAL=1 ../opus_wave/wave_heavy.sh g 16 bash scripts/far_all.sh` (20 min), then `export.py`, `export_far.py`, `export_far.py alone` (the 1st with gltf_venv python), `scripts/private_game.sh`, `candidate.sh`, `far_pose.py attack=Attack:19 jog=Jog:5 corpse=Dead:0`, and `bash work/tmp/game.sh` (forced levels plus the full round with dark spot and shadows).
**Then**: `leadg_loops.py`, `leadg_flips.py 60`, `reduction_uv_audit.py`, `far_shadow.py`, sheets for tiers / switches / limits in `review/far/`, `deliver.sh` (`ready/` still holds the OLD delivery: no far levels, old lining; `ready/INSTALL.md` is already written for the new one, correct its triangle line), README far table, delete `work/private_game`, `work/cand_attack`, `work/cand_jog`, `work/cand_corpse`, trials in `work/tmp`; folder under 2.5 GB; final report at most 40 lines, faults first.

## 28 Dec, trim after the stop (order of the lead: folder, trim, teeth, every frame, unseen pictures, dark list; then stop). NO final bake, NO compose, NO new ready/ until the lead sends the warrior's values for the dark paint
- `far_spec.py` trimmed: body 3,397 / 1,348 / 699 (targets 3,400 / 1,350 / 700 met). Gone: LOD1 forearm sinews, middle ring of the radius; LOD2 neck pad, Tier.shelf, rear arm trims, radius; LOD3 radius, shoulder blades, neck trim. Textures of `work/reduce/maps` for 1, 2, 3 are DRAFTS (`DRAFT=1`), so `export/` still holds the levels from before the trim.
- `far_bake.py`: short rays (HF) at skull and jaw (light bone flecks in sockets and nose are gone), LOD1 teeth light, two thirds flat (TEETH, .68).
- Found by the every-frame pass (`far_frames.py <level>`, films `review/far/film_*`) and repaired: LOD2 trunk core through the belly plate (Death f12, core slimmer), LOD3 top of the shin through the skirt (Jog f6, shin starts halfway). Tried and refused: longer lining at LOD1 (black slits in the skirt, Death f12).
- Pictures at real size: `review/far/switch_LOD0_LOD1.png`, `switch_LOD1_LOD2.png`, `teeth.png`; measured dark paint per part: `check/dark_parts.py`.
- `work/accepted_stopB` does not exist any more: deleted by this worker in the clean-up of 28 Dec 07:31 (05:31 UTC). Only `same.py` and `sleeve_calm.py` (both retired) read it.
- NEXT, after the values: change the paint (tune.json `lining`, `socket`; compose.py lines for `lin`, `Tier.shelf`, `dark_in`, throat), do NOT forget that `mail_colour.py` and `paint_panel2.py` start from accepted_mail / accepted_panel2 maps; then `far_all.sh`, `export.py`, `export_far.py`, game round, `deliver.sh`.
- Final every-frame pass (28 Dec, after the repairs; `work/logs/frames.txt`, 1,432 pictures a level): LOD1 overlap >= .95, LOD2 >= .94, LOD3 >= .91; no missing limb. Named openings looked at (LOD2 Attack f24, Hit f17, Attack f27): gaps beside the arms, no holes.
- Known and left: LOD1 Death about f20-24 from the front, the raised skirt shows mail inside where LOD0 is black (439 px at 550 px), because the lining is only two rows deep; the longer lining gave black slits.
- State: STOPPED, no job running. Waiting for the lead's paint values.

## 28 Dec, dark paint (order of the lead: ALL_dark_paint.md, sample b; to the end, with new export/ and ready/)
- State before it: `work/before_dark/` (maps, export GLBs, far levels, paint_panel2.py). NEW last step of the paint: `scripts/dark_paint.py` (always starts from `work/before_dark/maps`; all numbers at its top), then `scripts/far_paint.sh` (final bakes LOD1 to 3, 7 minutes; `scripts/far_gain.json` evens out the holes at the switches), `export.py`, `export_far.py`, `export_far.py alone`.
- The hood's wall behind the jaw belongs to the HEAD material: the head now has a region mask (512, green = lining) and one material per tier (LichHead, LichHead_B, LichHead_C). The second ramp of `ramps.json` is the linings' (own range), ramps 1 and 3 (the mail) keep their bytes.
- `paint_panel2.py shade=`: second shade of the jaw branches .50 -> .35 (with .50 it still gives the old map byte for byte).
- Checks: `check/same_shape.py old new`, `check/dark_parts.py [maps]`, `far_dark.py tiers=0,1,2` (holes at each switch), `dark_look.py` (before / after pictures, share of dark pixels).
- Game round: `scripts/dark_round.sh`, log `work/logs/dark_round.txt` (ends "GAME fin"); needs `private_game.sh`; delete work/private_game afterwards. Then `checks.sh`, `deliver.sh`.
- **28 Dec 12:35, state:** game round done and looked at (sheets `review/ingame/s_*.png`, `review/far/game_*.png`), `ready/` new (deliver.sh, patch dry run clean), INSTALL.md and README.md up to date, private game copy deleted.
  Before any new game run: `bash scripts/private_game.sh`; `work/reduce/glb` comes back with `export_far.py`. Large npz of `work/repaint` are compressed now (same content).
- **28 Dec 12:39: FINISHED.** `checks.sh` all passed on the final export, nothing is running. Waiting for the lead (install by `ready/INSTALL.md`).

## 28 Dec, hood wall, mouth and nose lighter (second order of the lead, new UVs allowed)
- Cause: the 78 faces of Throat and Throat.back shared one patch of 6 x 6 texels. NEW `scripts/throat_uv.py` (before dark_paint.py; starts from `work/before_uv`): four charts in free space of the head atlas, 10 texels from the others; the bar in the nose 12 mm back (14 vertices). LOD1 to 3 keep shapes and UVs (they had real charts there).
- `dark_paint.py`: WALL and FACE numbers at its top; measured in the lead's viewer: `scripts/view_head.py` (own copy of the viewer in work/viewer), `scripts/head_zones.py mark | <prefix>` (visible values zone by zone). Sockets and outer mail untouched on purpose.
- State before: `work/before_uv/` (geo, rig, maps, ready.glb, far maps). `work/uv_try` was the trial, delete it at the end.
- Order: throat_uv.py, dark_paint.py, `LOCAL=1 ../opus_wave/wave_heavy.sh g 16 bash scripts/far_paint.sh`, export.py, export_far.py, far_dark.py, private_game.sh, game, checks.sh, deliver.sh. Check: `check/uv_moved.py work/before_uv/ready.glb export/mm7_m270.glb`.
- 13:20: throat_uv, paint, far bakes, export, viewer sheet (`review/dark/before_after.png` by `scripts/head_sheet.py`; the game's in `before_after_game.png`), check_glb, UV audit, uv_moved done. Running: `checks.sh` (work/logs/checks.txt), then `far_*`, `farattack_*`, `farcorpse_*`, `q_3m` (work/logs/round_uv2.txt). Then: far_sheet.py, deliver.sh, INSTALL.md, delete work/private_game, work/uv_try, raw far runs.
- **28 Dec: FINISHED (second paint order).** checks.sh all passed on the final export (skull, Throat and hood wall never open to daylight in any clip), game round clean, `ready/` new with checksums (the game ran exactly these files), INSTALL.md point 8. Deleted: work/private_game, work/uv_try, work/zones (`head_zones.py mark` makes it again), cand_attack, cand_corpse (`far_pose.py`). `review/far/game_farjog.png` is still from the first paint. Kept: `work/before_uv`. Nothing is running. Waiting for the lead.
