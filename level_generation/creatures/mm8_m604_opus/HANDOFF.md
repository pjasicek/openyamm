# Hand-off

## PRESENT STATE (28 December, 14:30): the accepted head is in the finished model; `ready/` waits for the lead's word to install
- `ready/`: mm8_m604.glb 5338e5e7..., sword 8f9619cf... (unchanged), patch unchanged and applies, `SHA256SUMS`. LOD0 11,992 / 3,439 / 1,350 / 881; shadows 1,200 / 999 / 599 / 386. How it is built: README, "The accepted head". The state before: `work/bak_ready_face1/`.
- Passed: check_glb; body buffers, clips, joints, skin and tiers equal to the old `ready/`; head-turn sweep (sword at least 182 mm, shoulders 3 mm, as before); no hole and no eyeball through the lids; see-through 15 / 377 / 776 / 1,627 ppm.
- Open flaws: in Death the chin, 7 mm further forward, touches the collar in 7 frames (up to about 5 mm deep, frames 19 to 30; before: one frame). In Attack at yaw 25 down 4 the jaw touches the mantle in 4 frames (5 before). A cure for Death was tried and taken out, because the body had to stay equal: the front edge of the mantle 8 to 20 mm forward in the rest shape clears it.
- `work/private_game` and `work/cand/cooked` are deleted: `scripts/private_game.sh`, `ready.sh` make them again (then copy `work/cand/actors_new.yml` to `actors.yml` in the cooked models folder).

## BEFORE THAT: TRIAL HEAD (28 December), accepted by the user
Order: `opus_wave/lead_messages/mm8_m604.md`, "The user's word on the face". Everything in `work/face_trial/`: `shape.py` (points, new lids: 400 triangles in two free places of the head atlas, 222 old ones round the eyes out), `paint.py` (paint by place on the new shape), `glb.py` (into the LOD0 file), `board.sh` -> `review/face/trial.png` (viewer set `face`), `game.sh` and `gameboard.py` -> `review/face/trial_game.png`; `all.sh` runs all (first `scripts/private_game.sh`; for the row "ours now" `V=now bash game.sh`).
If it is taken: `rig.npz` and `geo_Head.npz` need the new points and lids, then the head's far levels and shadows again (`scripts/reduce/`), look_gate and look_sweep (chin 7 mm further forward), hands and feet of the far levels in the new skin colour. Death: jaw to mantle 0.1 mm at the least, 2.0 before.

## BEFORE THAT (28 December, 11:00): finished, `ready/` holds LOD0 to LOD3 and shadows; waiting for the lead's word to install
- Panel 3 clean. After it only Y4 (`scripts/y4.py`: outer corner joints of the rear strip in Jog and its second name Running; Attack untouched) and the far levels (README, "Far levels"; sheets `review/lods/`).
- `export/` and `ready/`: mm8_m604.glb d4f73f54..., sword 8f9619cf... LOD0 mesh, clips, joints, tiers and textures equal `work/before_reduce/` (`same_but_lods.py`). All gates of `scripts/final_gates.sh` passed on it.
- Install steps and the one C++ line that goes with them: `ready/INSTALL.md`.
- After a rebuild of the strips: delete `work/tmp/clips_y4_before.npz`, run `scripts/y4.py go`.

## BEFORE THAT (28 December, 10:20): panel 2 worked in (Y1 to Y3, new Attack), `review/panel3/` frozen; now LOD1 to LOD3 and shadows
Orders: `opus_wave/lead_messages/mm8_m604.md`, sections "After panel 2" and "The user's word on the attack". Per point: `work/changes_panel2_to_3.md`. `export/`, `ready/`, `review/panel3/candidate/` hold the same model (mm8_m604.glb 4e694fe1...). Nothing installed, no git.
- New Attack: `scripts/attack.sh` (attack2.py + attack2.json -> attack_in.py -> cloth2, ssdr_one, cloth_in, fit_all, strip2, strip_in, freeze). Clips before it (accepted old Attack + Y1): `work/tmp/clips_y1.npz`.
- Sword in Death: `scripts/sword_free.py` (in motion_end.sh), gate `scripts/sword_gate.py`.
- Hair: `shape2.py` (Y2 block), `compose.py` `locks()`. Gold: `paint_tune.json` gold.duo, `scripts/gold_measure.py`. Paint again: `./py merge.py Head|Body|Sword` first (deleted for space).
- `work/private_game` is kept for the films of the far levels: delete it afterwards.
- Next: far levels per REDUCTION_BRIEF.md / REDUCTION_BATCH4.md (body 4,000 then 3,400 / 1,600 then 1,350 / 900 then 700, shadows 1,200 / 1,000 / 600 / 350, sword 50 / 25 / 12 %), work in `work/reduce/`, candidate there, `ready/` and `export/` untouched until the lead approves.

## BEFORE THAT (28 December, 08:45): K1 to K17 done, `review/panel2/` frozen, waiting for the lead
Order: `opus_wave/lead_messages/mm8_m604.md`, last section, and `review/panel1/panel.md`. What was done per point: `work/changes_panel1_to_2.md`. Back to panel 1: `work/panel1_state/` (never change). Nothing installed, no git.
`export/`, `ready/` and `review/panel2/candidate/` hold the same model (sha256 of mm8_m604.glb d221f0fb...). No LODs yet (last step, after the panel).

Chain, always from `work/panel1_state` + `work/shape_body.npz`, every step can be run again:
1. `./py shape2.py` body shape, teeth, hair strands (laid on the skull) -> `work/shape_body.npz`
2. `bash scripts/mantle.sh [seat] [cloth] [ssdr] [fit]`: seat.py, seat_in.py, bodyfix.py, cloth2.py, ssdr.py (with lining.py: lining 5 mm behind the outer layer), cloth_in.py, fit2.py -> `work/rig.npz` (98 joints), `work/clips.npz`
3. `bash scripts/strips.sh` (strip3.py, strip2.py)
4. `bash scripts/motion_end.sh`: strip_in.py, floor.py (nothing under the floor in Death), hair_normals.py, freeze.py clips. After a change of shape2.py alone: seat_in.py, hair_normals.py, freeze.py clips.
5. `./py compose.py` (first `project.py` / `merge.py`: `work/repaint/paint_*.npz` were deleted for space), `bash scripts/glb.sh`, `bash scripts/candidate.sh`, `bash scripts/panel_game.sh <runs>` (makes `work/private_game` again; delete it afterwards)
6. `bash scripts/final_gates.sh`, `./py look_sweep.py <clip>`, `./py shade_check.py`, `python3 -B scripts/panel_freeze.py` (needs all `review/ingame/panel_*` films; walk, chase, attack and dead PNGs were deleted after the freeze)

- [x] K1 to K17
- [x] gates on the final model: shared gates, floor, gait, check_glb, motion gates: no FAIL
- [x] game pictures (day, tomb, back, face, look, attack, walk, chase, death, corpse), without damage numbers
- [x] panel2 (204 game pictures), changes list, `ready/`, project 2485 MB

Known, for the lead (not written into panel2):
- Mantle steps over 35 mm a frame relative to the chest: outer hem on the free arm in Attack f24 to 26 (54/43/58 mm), Death 53, elsewhere up to 41; a few short edges over 1.4 times rest.
- Head turn, `look_gate.py`: collar up to 13 mm deeper in head or neck at yaw 25, up 10, Attack f12 (other clips up to 10). `look_sweep.py`: chin to shoulder at least 1 mm (Attack f11, yaw 25, 4 down), sword at least 195 mm from the head.
- Skin through strips, `poke.py`, worst: Death rear strip 8.6 cm2 (f41), Jog front 8.3 (f15), Hit front 7.9 (f2), Dead 6.8. Mantle: nothing.
- Dead: hair tips 5 mm under the floor; soles 1 mm, head 1 mm above it.
- `review/stopB/` boards 1, 2, 3 and 6 use game pictures of 08:01, before the last change of hair and cheeks; the current ones are in panel2.

## After panel 1 (28 December): K1 to K17
Texts: `review/panel1/panel.md` and `../opus_wave/lead_messages/mm8_m604.md`, section "After panel 1". State of panel 1 to go back to: `work/panel1_state/` (frozen, rig, clips, scripts). Order: mantle K1-K3 with body K12-K14 (shape first, then cloth), strips K4-K6 K8, feet K7 K9, blade K10, hair K11, gold K17, rear strip K15, eyes and teeth K16. Then gates, `review/panel2/`, `work/changes_panel1_to_2.md`, `ready/`.
- K12, K13, K14, teeth and hair shape: `shape2.py` -> `work/shape_body.npz`. K1 to K3: `seat.py` (cloth falls on the shoulders in the stand; settings KU=.94 LX=.9 LB=.9 KS=1.2 KF=1.0 KB_=.81 KB=1.2 SQ=.8 GAP=16 FL=62 N=400) -> `work/tmp/seat.npz`: width 98, depth 45 of 200. Plan for the motion: `fixmotion.py` (body: K7, K9, K10) -> cloth simulation of mantle and strips in every clip -> joints and weights fitted to it (all from `work/panel1_state`).

# HISTORY up to STOP A, STOP B and the panel (older first)

State 2026-12-26: Shape (detailed and game mesh, 11,839 triangles, now 11,854, 89 joints), rig, grip, eight clips and cloth are done; no UVs, no textures, no LODs. Nothing outside this folder was changed.
Next after STOP A: corrections, then UV freeze (`claude_shared/uv_atlas.py`), a full-resolution run of `wraps.py` for the bake (the present skin is the quick one), paint, tiers, LODs last.
Rules learnt here: run `relax.py` after every `rig_mesh.py`; cloth is simulated on `work/clips_body.npz` and written to `work/clips.npz`; shoulder skin lies 21 mm deeper under the mantle on purpose (`low.py`), do not undo it when the skin is baked.
Donor names are only in `work/donor_clips.json` (not in git).

## 27 December, new worker
- 1: `work/tmp/chain.sh` = low, rig_mesh, relax, cloth (all), check_all (gates), from the inputs of 26 Dec 17:31. Log `work/logs/chain1.log`. After it: own look, repairs (loin cloth in Death, mantle in Attack, 109 holes), then shared.sh, boards.py, stopa_strips.sh, report STOP A.
- 1 done 13:20 (chain1.log, deterministic: same numbers as 26 Dec, holes 58). Strips of stopA/ redrawn. Own faults to repair: (a) loin strip front: Death 42 mm in body + stands in the air frames 20-34, Jog 41, Sprint 21, Hit 19, Attack 13; (b) mantle Attack 31 mm @22.5, Hit 13; (c) mantle slit near [.39,1.65,-.09] = 42 of the 58 see-through rays, armpit [.18,1.54,-.03] 9; (d) mantle folds of the detailed mesh too shallow; (e) scaly pattern on hands/feet of the detailed mesh (wraps.py); (f) neck in Death 38-44; (g) stopA lacks path picture and limb table.
- 13:50. Done in the scripts: `cloth.py` `drop()` (the front strip really falls in Death), `way_out()` (raised thigh lifts it), `clear()` (last pass: joints carry drawn cloth out of the body); `low.py` closes the mantle slits (0 open edges); `gear.py` `CREASE` (small falling folds, bake only, gear_lo unchanged). New check `scripts/poke.py`: cm2 of body showing through cloth per frame (before: Attack mantle 60 @11, 37 @24; Jog strip 85 @14; Death strip 46 @7; Hit 25).
- run_cloth.sh with clear() and poke finished 13:52 (`work/tmp/pk_<clip>.txt`). Backup of the cloth before clear(): `work/tmp/cl_before.npz`, script `work/tmp/cloth_bak.py`.
- Then: rig_mesh, relax (low.npz changed), cloth again, check_all, look; head/neck in Death; boards incl. path picture and limb table; report.

## Pause (27 December, 14:05)
No job of mine runs. Nothing outside this folder was changed, no UVs, no paint.

**Consistent state**: none across the whole project; the chain below makes one. What belongs together:
- `work/rig.npz` (13:18) and `work/clips.npz` (13:45): the old mesh with the new cloth, but with the OLD Death/Dead body motion. Films of all clips except Death/Dead are valid.
- `work/gear_lo.npz` (13:38, same low parts as before), `work/low.npz` (13:33, mantle slits closed): NEWER than the rig. rig_mesh and relax have not run on them.
- `work/clips_body.npz` (13:59): new Death/Dead (head and neck), NEWER than `clips.npz`.
- `review/stopA/`: all pictures are out of date; strips 13:20, boards 26 December, `6_head_turns.png` 27 December on the old mesh with the old limits.
- `export/` and `work/logs/g_*.out`: made before the changes.

**Stopped halfway** (nothing half written, every npz loads): `run_cloth.sh Death Dead` (no merge done, so `clips.npz` still has the old Death) and a `gates.py` run. gates.py has not measured the new cloth yet.

**Next command** (then everything is one state; log ends with CHAIN DONE; cloth takes 5 to 10 minutes when the PC is loaded):
`P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m604_opus; nohup bash $P/work/tmp/chain.sh > $P/work/logs/chain2.log 2>&1 &`
Then: `./py poke.py <clip>` for every clip, `bash $P/shared.sh`, `LIM=yaw,pitch ./py look_gate.py review/stopA/6_head_turns.png`, `./py boards.py` (shape, colour, head, hands, limbs), `scripts/stopa_strips.sh`, the path picture `review/stopA/5_paths.png` (from trace.py: front, side, above), `./py rows.py`, README, look at every picture, report STOP A (at most 30 lines).

**Changed on 27 December**
- `cloth.py`: `drop()`, `way_out()`, `clear()`; mantle limit C/G [0.10, 0.35]. That limit is still read from the environment variable CG with this default: make it a plain constant.
- `clip_death.py`: head no longer pressed into the collar at the landing nor tipped 20 degrees back at the end; the neck lies back. Lowest point of the head 100 mm over the floor without the neck change, 49 mm with it (body 10 mm). NOT looked at yet. Backup `work/tmp/clip_death_bak.py`.
- `low.py`: 0 open edges in the mantle (was 20). `gear.py`: `CREASE`, small folds for the bake only; looked at, good.
- `look_gate.py`: `LIM=yaw,pitch`. `poke.py`: new; limit for skin over cloth now 8 mm, was 6 mm, so repeat the "before" on `work/tmp/cl_before.npz` for a fair comparison.

**Numbers so far** (old mesh). Worst cm2 of body through cloth, before -> after clear(): Attack mantle about 60 -> 9.7 (frame 11); Jog front strip 85 -> 7.6 (3); Hit strip 24.5 -> 8.6 (2), Hit mantle 18 -> 1.4; Death strip 46 -> 38.9 (23, two frames), Death mantle 33 -> 33 (28 and 29, before the new neck). Part of the gain may come from the 8 mm limit, see above.
Look limits, collar deeper in head or neck than without the look, mm (Standing/Walk2/Jog/Attack/Hit/Fidget): 45,30: 26/40/31/52/36/58. 45,15: 11/24/8/48/20/15. 30,15: 4/11/3/45/12/9. 30,10: 0/7/3/38/9/7.

**Open, worst first**
1. Look limits 45/30 of the installed row are not clean: the chin goes into the mantle. Choose smaller ones (30/10 is the best tested, the attack still 38 mm) and put them into `rows.py`.
2. Death: new head and neck unseen; head 49 mm over the floor; front strip at frame 23; mantle at 28 and 29.
3. Armpit hole near [.18, 1.54, -.03] in Dead/Death (9 rays): not examined.
4. Mantle flap stiff on the raised arm in Attack 8 to 20; mantle joints were moved by clear(): check for jumps in film (cloth_motion, robe_wobble).
5. Regular scale pattern on hands and feet of the detailed skin (`wraps.py`, quick run); belt stands off at the back; ankle ring zig-zags into the shin (minor).
6. `review/stopA/` lacks the path picture and the limb table.

## Resumed 27 December, 21:45
- low, rig_mesh, relax run on the closed mantle (11,841 tris, relax 2.17, 0 edges over 2.5). CG limit is a constant; `poke.py` counts at 6 mm again (`G=.008` for the other).
- Death: neck -24, head +6 (more puckers the throat); the torso is flat, its back lies about 4 cm up on belt and mantle, the head level with it. Running next: cloth of all clips, then check_all (`work/logs/chain2.log`).
- Correction: `G` in `poke.py` is the spacing of the rays, not a tolerance; the check was never loosened (6 and 8 mm give the same within 2 cm2).
- "Armpit hole" found: the rays went through the open top of the neck funnel under the skull; `low.py` closes it now (11,854 tris, Skin no open edge), `rig_mesh.py` finds that ring by its place.
- Look limits: 30/10 in `rows.py` (chin rests on the cloth in every clip; at 45/30 the mouth sinks in). `actors_rows.patch` written again.
- Hatch on hands and feet of the detailed skin: `fine` in `wraps.py` line 97 (.00035 at 260); lower it to about .00012 in the full-resolution run before the bake. Not changed now, the game mesh would change with it.
- Running: final chain -> `work/logs/chain3.log`, then shared.sh -> `work/logs/shared3.log`.
- 22:15. `cloth.py`: `by_width()` and `steady()`: a link of the front strip that folded back on itself flipped by 178 degrees between two Death frames (found by gates.py, joint step). The strip now folds about its width and no link twists more than 18 degrees a frame. Death strip 57 -> 14 mm deep, 39 -> 5.8 cm2.
- Running: `work/tmp/final.sh` -> `work/logs/chain4.log` (chain), `shared4.log`, `work/tmp/pk6_*.txt`, `look.out`, then boards and strips. After it: look, README, report.

## STOP A, 27 December, 22:20
**One consistent state**: low, rig, relax, clips_body, clips, clay.glb, export, logs (`chain4.log`, `shared4.log`, `gates.out`, `see.out`, `look.out`) and every picture of `review/stopA/` come from one run of `work/tmp/final.sh` (plus `paths_board.py`). Nothing of mine runs. No UVs, no paint.
Next, only after the lead's word: corrections, UV freeze, full-resolution `wraps.py` run (lower `fine` first), paint. Do not run low.py after the UV freeze.
**Open, worst first**
1. Jog 28 and Sprint 27 mm: edge of the front strip in the raised thigh (visible 8 and 2 cm2); one strip joint turns 56 degrees in a frame at Jog 15.
2. Death: chin and collar overlap at the landing, frames 17 to 30 (22 cm2, 12 mm); one hidden mantle tip turns 73 degrees in a frame at 32; the head lies 5 cm up, level with the back, which lies on belt and mantle; the flying sword touches the mantle hem at frame 23.
3. Attack: at the look limits the raised mantle still goes 38 mm into the jaw at frame 12; mantle edges stretch to 2.6.
4. Ankles 15 % too thick; belt stands off at the back; ankle ring zig-zags into the shin.
5. Hatch on bare skin and regular teeth on bandage edges of the detailed mesh (`wraps.py`), bake only.

## STOP A accepted with 12 corrections (27 December, 22:10); goal now STOP B
Order: shape points 1 to 6 (head.py, gear.py, wraps.py full resolution, low.py), clip points 7 to 12, chain and gates, `review/stopB/0_corrections.png`, UV freeze, bake, paint, tiers, candidate, gates. Backup of the STOP A state: `work/stopA_state/`.
- 22:45 shape points 1 to 6 built (head.py brow/lids, gear.py KEY/FOLDS/HEM/SP/tail, wraps.py full resolution, tune.json calf), hair joints B_HairL/R/B (gear.py, rig_mesh.py, cloth.py `hair`), belt weights `beltw`, clips 8, 9, 11, 12 (clip_attack `dip`/`yaw`, clip_gaits `knees`, clip_death floor on skin not belt, cloth.py `calm_links`). The "hair sprout" of the review was the raised left hand behind the crown: lowered. Next: gates, corrections sheet, UV freeze.
- 23:20. Points 1 to 12 settled, seen in `review/stopB/0_corrections.png` (`corrections.py`: sprite | STOP A | now; STOP A state in `work/stopA_state/`). Changes of the last hour:
  collar goes with the neck (`rig_mesh.py`, Mantle, `AW` .35), new joint `B_NapeCloth` (93 joints), pressed flat in Death (`cloth.py` end of `run()`), `ground()`: no cloth or hair under the floor; the front strip keeps the path of its fall in Death;
  loose bandage ends removed (they read as hooks); Jog 1.0305. The "sprout" of the hair was the raised left hand behind the crown; the arm is lower now, and the free hair ends have joints of their own (`hair()`).
- **Frozen 23:20**: `freeze.py` -> `work/frozen/` (rig, clips, high.npz with materials, sword). Mesh changes from here on need new UVs. Motion and weights only: `./py freeze.py clips`.
- Texture steps, all in `scripts/`: `uv.py` (via `./bl 10 uv.py Body|Head|Sword`), `bakes.sh` (bake, matcol, views), `codex_all.sh <sets>` (brief `references_repaint/CODEX_BRIEF.md`, sets in `sets.py`), `project.py`, `merge.py`, `compose.py` (`paint_tune.json`), `export.py`, `candidate.sh`.
- 28 Dec 00:30. UVs frozen (Body use .69, Head .71, Sword .77), baked, 54 pictures painted by Codex (`references_repaint/`), projected, composed; three tiers. One command from pictures to model: `bash scripts/paint.sh` (then `export/mm8_m604.glb`, `export/mm8_m604_sword_opus.glb`);
  pictures `bash scripts/stop_b.sh [face trunk legs hands turnaround attack death gaits]` -> `review/stopB/`. Colours: `scripts/paint_tune.json`. Rows: `rows.py` -> `actors_rows.patch`. Cooked candidate: `scripts/candidate.sh`; game: `scripts/private_game.sh`, `scripts/ingame.py ... --cand`; delete `work/private_game` after use.
  Attention: `shared.sh` copies the clay over `export/`; for the final GLB use `scripts/final_gates.sh`.

## PAUSE 28 December, 01:04 (usage limit; order of the coordinator)
No job of mine runs. `work/private_game` is deleted. Nothing outside this folder was written, nothing installed, no git writes.

**State.** Shape, rig, clips, UVs, bake and the 54 paintings are done; all 12 points of the STOP A review are made (`review/stopB/0_corrections.png`). Colours are at their last round.
- `export/mm8_m604.glb` and `export/mm8_m604_sword_opus.glb` (01:03) are the newest: `paint_tune.json` with gold target [176, 95, 25], metal .43. This gold has NOT been looked at yet.
- `work/maps/tier_m604_c.png` is one round older (the run was stopped there); `work/cand/cooked/` (00:59) is also one round older (gold [164, 98, 22], metal .50: slightly lemon under the blue sky; [196, 108, 30] with a low cap looked like hemp rope).
- `review/ingame/day`, `dark`, `face`: 00:59 to 01:01, one round old. `fight`, `corpse`, `back`, `look`, `walk`, `chase`: 00:53 to 00:57, two rounds old (only gold and skin hue differ). `sprite`, `before`: final.
- `review/stopB/*.png` without a number: 00:29 to 00:44, before the tone was matched in the game (too pale). Must all be drawn again.
- Tone against the sprite in the same light (`scripts/tone.py`): thigh 91,92,73 to 87,86,68; head 80,83,78 to 70,73,63; strip 92,74,118 to 92,76,112.
- Gates on the painted GLB of 00:27 (`work/logs/f_*.out`): window and stride pass, gait gate exit 0, check_glb no FAIL, body atlas 69.3 %, fragments 1.5 %, stretch p90 1.21; head 70.7 %, 0.4 %, 1.21; sword 76.5 %, fragments 44.8 % (many small barbs). Mesh and clips have not changed since, but the gates must run again on the last GLB.

**Next step.** `bash scripts/private_game.sh && bash scripts/final.sh > work/logs/final.txt 2>&1` (about 25 minutes: colours, model, candidate, all game films, `stop_b.sh`, `final_gates.sh`, `far_preview.py`). Then:
1. Look at `review/ingame/day/01-close.png` and `face/`: gold rich, neither lemon nor rope. If not, `scripts/paint_tune.json`, then `final.sh` again.
2. `bash work/tmp/extra.sh` (tier edges 1:1), `python3 scripts/boards_b.py` (written, never run), `scripts/look_check.py` (own copy), a picture of `work/lod/far_1..3.glb` with `scripts/tv.sh`.
3. `ready/` with both GLBs and `actors_rows.patch` (`rows.py`), `python3 ../opus_wave/viewer/build_leadh.py`, `SET=leadh ../opus_wave/compare_viewer.sh mm8_m604`.
4. Delete `work/private_game` by its literal path. The project is 3.1 GB, the limit is 2.5: delete old films and try-outs in `work/`. Delete `scripts/_t.py`, `scripts/_u.py`.
5. README, HANDOFF, report STOP B (30 lines at most).

**Known weak points for the report.** Hair strands look like stiff cords (mesh frozen); mantle meets the jaw 22 mm at the look limit in Attack frame 12; one-frame fast mantle links in Attack (51 degrees) and Death; Sprint toe drag 19 cm "LOOK"; black gaps between bandages still harder than in the sprite; regression case needs the sword name `mm8_m604_sword_opus.glb`.

## Resumed 28 December
- `shade_check.py` (new): undersides were darker in the base colour (arms 95 to 123, palms 71 to 122, armlets 116 to 187). `compose.py` `upright()` takes the direction-dependent share out, baked shade on those parts is a quarter. Now equal within a few percent. Running: `scripts/final.sh` -> `work/logs/final.txt`.
- **STOP B reached, 28 December.** Bandage target now [102, 102, 75], cloth tiers darkened by 14 %, gold [176, 95, 25] kept after looking at it in the game. All game films, `review/stopB/0` to `10`, `review/claude/compare_*.png` and all gates (`work/logs/f_*.out`) are from this final model. `0_corrections.png` is older (clay, before the paint).
- `ready/`: both GLBs and `actors_rows.patch`. Not installed. `work/private_game`, raster caches (`raster.py` makes them again) and the STOP A state are deleted; the walk film is kept as JPG (`review/ingame/walk_jpg`). No job runs.
- The shared `build_leadh.py` stops while `mm8_m612_opus/ready/actors_rows.yml` is missing; own copy of the viewer in `viewer/`, started by `SET=leadh bash scripts/compare_viewer.sh mm8_m604`.
- **Next:** panel of three (started by the lead), fixes, recheck, only then LOD1 to 3 (LOD2 and 3 need own UVs and a bake: `9_far_details_preview.png`) and shadow meshes.

## Order after STOP B (28 December): eight repairs, then the panel
Text: `../opus_wave/lead_messages/mm8_m604.md`, section "Review of STOP B". Points: 1 hair, 2 mantle holes, 3 gold, 4 armlets, 5 bandages, 6 chest and front strip, 7 Attack frames 14 to 22, 8 mantle in jaw and Death. Then `review/panel1/candidate/` + `sha256.txt`, `review/panel1/game/`, `ready/`. **All done, see the end of this file.**
- Repairs, state: `work/stopB_state/` holds the STOP B rig, UVs, detailed mesh, maps and scripts (go back from there). `gear.py` (new hair, torn holes, rough plait) -> `repair_mesh.py` (writes new `work/frozen/*` and `work/rig.npz`; 11,849 triangles, only hair moved and mantle holes recut) -> `repair_skin.py` (narrow bandage gaps, tears in the leather, detailed mesh only) -> `bakes.sh` -> Codex `rings` -> `paint.sh`. Attack: `clip_attack.py` has the deeper load (blade 53 degrees under level at .63 s, slowest 2.8 m/s; old one: `work/tmp/clip_attack_stopB.py`); the mantle on it still has to be fitted.
- **Point 8 (mantle) done, point 7 done; clips frozen (28 December).** New chain after `run_cloth.sh`: `collar.py` (once; three joints `B_CollarR/F/L`, 96 joints now) -> `chin.py` (Death: chin 4 degrees and 14 mm off the chest, frames 14 to 33) -> `drape.py Attack|Death` (real cloth, only the wish) -> `fit.py` (joints to that cloth, all frames at once, contact also at the look limits) <-> `reweight.py` (better weights of the mantle, three rounds) -> `newrig.py work/clips.npz Attack Death Hit Fidget` -> `calm.py` (loin cloth in Death and Sprint) -> `freeze.py clips`. The commands with their settings: `work/tmp/{alt,f1,fin,chk}.sh`. Inputs kept: `work/tmp/{clips_sim0,clips_sim,rig_w0,rig_w1,weights,fit_*,drape_*}.npz`.
  Result: no body visible through the mantle in any frame of Attack, Death, Hit (`poke.py`); largest mantle step 28 degrees; jaw against the collar at the look limits 5 mm (was 22).
- Points 4, 5, 6 in the detailed mesh, baked; `rings` painted anew by Codex and projected (`project.py rings`, `merge.py Body`). `bakes.sh` now deletes the old `*_normal_raw.png` first (it had used the old bake). Next: `compose.py` (points 1, 2, 3, 5, 6), then `paint.sh`.
- Points 1 to 6 in `compose.py`/`merge.py`/`paint_tune.json`: scalp hair painted (`scalp`), flat locks with the skull's normals (`hair_normals.py`), dark rims round the new torn holes, gold brown to cream (`duo`), closed gaps filled, front strip 1.18. Next: `private_game.sh`, `final.sh` (round, boards, gates, game runs), look, then `review/panel1`, `ready/`.
- Head turn over the whole range (`scripts/look_sweep.py`, log `work/logs/look_sweep.txt`): at 30/10 the jaw went up to 26 mm into the left shoulder in Attack frames 10 to 12 (yaw 20 to 30, looking down). Row limits now yaw 25, up 10, down 4 (`min_pitch_degrees: -4`): nothing touches. Colours judged in game (day, tomb, sprite): fine. Next: `final.sh`, `work/tmp/extra.sh`, `boards_b.py`, `shade_check.py`, `compare_viewer.sh`, then `review/panel1`.
- **All eight repairs and the head-turn test done, 28 December, 05:10. Frozen for the panel:** `review/panel1/candidate/` (GLB 22b3c109, sword 401b432e, rows 3d57ca05; `sha256.txt`), `review/panel1/game/` (204 pictures, no HUD), `ready/` is the same state. Row look limits: yaw 25, up 10, down 4. Gates on this model: `work/logs/f_*.out`, `final_gates.txt`, `look_sweep.txt`; boards `review/stopB/1` to `10`, `review/claude/compare_*.png`. Do not run `paint.sh`, `export.py` or `panel_freeze.py` before the panel has answered (they write `export/` and the frozen folders).
- Deleted, made again when needed: `work/private_game` (`private_game.sh`), `work/repaint/paint_*.npz` (`paint.sh` full run), `work/raster_*_2048.npz` (`shade_check.py`). Panel pictures: `scripts/panel_game.sh <runs>` (uses `ingame_panel.py`), then `panel_freeze.py`.
- Next: wait for the panel. LOD2/3 after it.


28 December: accepted by the lead; the user accepted the Attack. Waits in `ready/`; not installed.

28 December: finished with the new head on all levels, accepted by the lead. Waits in `ready/`; not installed.
