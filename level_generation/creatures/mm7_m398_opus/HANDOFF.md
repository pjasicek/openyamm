# Hand-off, mm7_m398 (lead G)

**INSTALLED 28 December 2026 on the user's word** (`opus_wave/install_leadg.sh`), with the old clip names kept as second names for published mods. Way back: `work/before_install/`. Every "not installed" below is older.

## DARK HOLES REPAINT (2026-12-28, FINISHED, waiting for the lead) - read this first
Strength b (chosen by the lead) is on all levels and in ready/ (body = work/dark/b_all.glb = work/reduce/i.glb). State before: `work/before_dark/` (never delete before the install). Sample a, the private game copy, and cooked copies are deleted; `work/dark/viewer` stays (shots.sh needs it, the recipe names it).
- Red of the ORM map = strength of the highlights, not occlusion. How to paint again: README.md, "Dark holes". tune.json `holes.use` is b: a plain compose.py run now gives the accepted paint.
- wave_heavy.sh does not hand on environment variables: set them inside the command (first far bake silently used the old paint). work/reduce/film `i` = old paint, `b` = new, same poses.
- Measured: jump2.py -2 / +14 / -6 % in the holes at the three switches, -1 / -4 / -4 % over their surroundings. check_glb no FAIL, all 682 accessors identical. Pictures review/dark/.
- Next: only what the lead orders.

## PANEL ROUND 3 REPAIR and FAR LEVELS (2026-12-28, both FINISHED; waiting for the lead's approval; nothing installed)
Order: review/panel3/panel.md (never write there). Backup of the state before: `work/before_panel3/`.
- Part 1 DONE and reported: thigh bones no longer pass whole cloth (thigh_gate 0.0 mm, all clips, both legs), right shin .3 px deeper, all gates, flips, loops, game runs clean; ready/ renewed (body sha 1d204c88). Picture `review/claude/hip_fixed.png`. `hem_fit.py again` ADDS to work/hem.npz: never run it again without a new shape.
- Part 2, far levels. Scripts `scripts/reduce/`: shape.py (QEM + hand-built rims `ring`, long bones `tube`, rib body `core`, cheeks, backs, prune), levels.json (every number), uv.py, bake.py (rib body gets its picture by rays), shadow.py, held.py, assemble.py, film.py / tri.py / cmp.py (pictures), holes.py (all frames). Reference for "LOD0 the same": `work/reduce/before/`.
  Chain: `work/reduce/tmp/sh.sh 1 2 3` (shapes) -> `scripts/reduce/shadow.py work/reduce/<tag>` -> `work/reduce/tmp/chain.sh <tag> 1 2 3` in the background (uv, bake, assemble, film; about 10 min) -> `work/reduce/<tag>.glb`, `work/reduce/film/<tag>/`.
  Candidates: a = plain collapse (rims fill, sky through armholes), b = built rims (same sky), c = rib body, d = + throat sheet, helmet lid, e = one step lower 2,884 / 1,348 / 817 (picture of what breaks), f = 3,579 / 1,638 / 1,000 ( frames.py = every frame against LOD0). Building f: `work/reduce/tmp/chain_f.sh`.
  State 2026-12-28: `work/reduce/f.glb` built and tested (check_glb, same_but_lods against part 1, UV audit, geomgate, holes 1-3: all good; held things keep their full length now, same_but_lods good).
  **THE CHOICE is `i`: LOD1 3,579 (from f), LOD2 1,350 (from g), LOD3 889 (g with a better skull; g's was a cone through the helmet)**; levels.json and s1..3.npz are i. Built by `tmp/chain_i.sh`. One step lower, h (1,138 / 743, shapes only, `tmp/h2.json`, `h3.json`), breaks: thigh, ribs, knee through cloth and plate; slit torn open, ribs lost.
  FINISHED: `ready/` is `work/reduce/i.glb` with the held things of `work/reduce/` (sha256.txt, INSTALL.md, actors_rows.patch). All tests on i pass: check_glb, same_but_lods (LOD0, clips, nodes, skins, variants, LOD0 pictures identical to part 1), UV audit, geomgate, holes, frames (every frame of every clip); game by day, dungeon at every level, fight, corpse, chase, all exit 0. Nothing is running; work/private_game, the trials a to g and their films are deleted.
  Deleted to save room: chase pictures, work/cand/cooked and source (candidate.sh with BODY and HELD makes them again).
  Pictures: review/claude/lods_switch.png (levels side by side at real size), lods_attack.png, lods_stop.png (what stops each level), lods_shadow.png (shadow meshes alone; `render lod` changes only the colour mesh, so shadows need one_shadow.py), lods_dungeon.png.
  To change a level: levels.json, then `T=x_ work/reduce/tmp/sh.sh <level>` -> `uv.sh` -> `bk.sh` -> assemble.py -> film.sh, as in `work/reduce/tmp/chain_i.sh`; private_game.sh first (delete the copy afterwards). Next: only what the lead orders.
  Careful: `work/tmp/last.sh` and `scripts/ready.sh` write the files WITHOUT far levels into ready/.

## PANEL ROUND 2 REPAIR (last round; finished, started 2026-12-28 01:25) - read this first

- DONE (step 13, 6, 7): reshape.py (shins, femur, greaves, cap CAP_IN/CAP_CALF, tendon wedge), hem_fit.py -> work/hem.npz (left hem + flap; `reshape.py nohem` -> hem_fit.py -> `reshape.py`), ROLL_L in clips.py (left thigh rolls with the shin in Death). hem_gate passes in all clips.
- DONE (15, 10, 16): scripts/fall.py + fall.json (skull and helmet throws, arms settle, thumb), called from clips.py's Death block; death_gate, pile_gate, hem_gate pass. Reverse of the slit painted (compose.py, tune.json `slit`).
- DONE (17): joins (rolled() in clips.py), join_gate passes, Attack f6-40 bit-identical, DeathIn from f5 and work/death_sim.npz stay those of work/before_panel2 (death_sim.py is frozen: exits without `-- new`). Three new gates are in gates_all.sh.
- FINISHED: all gates pass (work/tmp/gates.txt), flips gate (leadg_flips.py 60) clean, ready/ with sha256.txt, game, stopB and compare pictures all from one state (work/tmp/last.sh); work/private_game deleted again. Never run death_sim.py, rig.py, freeze.py, all.sh. Shape chain: reshape.py first, cloth_weights.py, reshape.py nohem, hem_fit.py, reshape.py, clips.py. Open: far levels (not asked).
Task: review/panel2/panel.md (read-only, like panel1): 15 MUST helmet through the skull in Death; 13 shins and greaves, 6 flap, 7 kneecap, 10 left arm at rest, 16 thumb at the release, 17 heel at the joins. Attack f6-40 stays bit for bit.
Order: gates first, then 13, 6 + 7, 15 + 10 + 16, 17, ALL gates again, ready/ + sha256, game pictures, compare, report of 20 lines. Start state: work/before_panel2/ (never delete).

## PANEL ROUND 1 REPAIR (finished 2026-12-28 00:40, waiting for the panel's recheck) - read this first
Task: repair all 14 points of review/panel1/panel.md (read-only folder), then ready/, gates, complete picture set, report of 25 lines, stop.
Backup and INPUT of the new shape step: work/before_panel1/ (never delete). all.sh, rig.py and freeze.py are not to be run any more.
Shape order: reshape.py first -> cloth_weights.py -> reshape.py -> clips.py -> rim_gate.py (work/tmp/cyc.sh). Rig has 61 joints now (B_L_Knee, B_R_Knee, B_L_Flap).
New gates: rim_gate.py (cloth against the plate), blade_gate.py (roll, visible blade), shoulder.py (upper arm against the armhole).
Quick pictures without export: pv.sh.
Done: 1, 6, 7, 12 and shape of 11, 13; shoulder solver (4) and new wind-up (2, 3: sword_way, arm_for in clips.py) written.
Clips done and gates green (rim_gate, shoulder, blade_gate, swing, pile_gate; fist.py closed the hand; whole cycle = work/tmp/cyc2.sh, with LOCAL=1).
Paint touch-ups done (compose.py: face, bevel, seam in tune.json), all gates of gates_all.sh green on work/export (2026-12-28 00:35).
All 14 points done; ready/ = export/ = work/export (00:31), stopB, ingame, compare from that state; own pictures review/claude/repair1_*.png. After the first ready the heap changed once more (death.json: elbow limits, because the left upper arm stood up at rest; pile_gate now also checks upright bones and the sword) and the red on the brow went darker.
Known rests: blade nearly edge-on from the victim in Attack f7-11 and f18-21; helmet lies against the boot in the heap.
work/repaint/proj_skull_old.npz is an INPUT of merge.py (red patches), never delete it; it was deleted by mistake on 28 Dec and rebuilt from work/repaint/old/r2_skull_* with the geometry of before_panel1 (merge Head came out identical, bit for bit). raster_*.npz are caches.
work/private_game is deleted. Next: only what the lead orders (recheck, then far levels).


State 2026-12-27 (old lines of 26 December below): STOP A accepted by the lead. The six points before the UV freeze are done, **the shape is frozen** (`work/frozen/`, made by `scripts/freeze.py go`; the rig must not change any more, clips may). UVs, bakes and paint are done.

## STOP B, second round (five paint points of the lead), 27 December 23:12. Ready for the review panel; waiting for the lead.
**Current files:** `export/*.glb` = `ready/*.glb`, `ready/actors_rows.patch`, `ready/sha256.txt` (23:12; body 11,995 triangles, one level). Nothing in `assets_dev` or `assets_source`. Every picture in `review/stopB/`, `review/claude/` and `review/ingame/{day,dark,face,fight,corpse,back,look}` was made after 23:12 from these files (`before*` = installed model). Private game copy deleted.
**Changed:** new paintings for boots (one set per boot: `boot_r`, `boot_l`), sword (blood on the +x edge only: it looks down in the stand and leads the blow, `edge.py`) and skull (bone, dry skin, sinew; the red patches on brow, temples and cheekbones still come from the first painting, `proj_skull_old.npz`, see `merge.py`). Old pictures: `work/repaint/old/r2_*`, `r3_sword_*`.
Grading in `compose.py` / `tune.json`: warm steel, `spots` (small rust spots scattered in space), `glint` (places rubbed bright, by the direction the plate faces) with `steel_glint`, `cage` (ribs, spine and blades dark where they look inwards), `lining`, old brass gold.
**Chin:** `chin.py` looked at one frame per clip only and said 7 mm; over all frames it was 17.7 mm in Fidget (`chin_all.py`). Fidget lifts the skull more and turns it less (`clips.py`), look limits are now yaw 24, down 2 (`bind.py`): no contact in any clip, nearest 1.3 mm (Walking).
**Gates** (`work/tmp/gates.txt`, 23:05, with the new Fidget; colour changes only since; `check_glb` again on the final file): no FAIL, sway ok, game gait PASSED, toe drag ok, sword to body at least 28 mm. SPIN flags in Attack, Death, Hit: real shoulder turns, judged no fault. See-through 2,250 of 2.59 M rays: open-backed ribs, stay as they are (lead).

**Colour lessons:** judge steel and gold in the game: its light takes the red out (steel comes out neutral when the viewer shows it warm; gold greenish). The skull has its own shade without the helmet (`blv.sh bake.py Head bare`).
**After a new grade:** `scripts/paint.sh compose Body Head Sword`, `ready.sh`, `candidate.sh`, wait for each, `private_game.sh`, `game_round.sh "<run> <options>" ...` (the seven runs: `work/tmp/final.sh`), `stopb.sh`, `compare_viewer.sh`; delete the private copy by its full path.
Do not run `scripts/all.sh` or `rig.py` again: they drop the mouth ground (then `scripts/mouth.py go` once more).

**Next:** the review panel, then the far levels. Plain decimation holds at 4,268 and 2,037 triangles, at 812 the rims survive and helmet, boots and gauntlets vanish: level 3 needs protected volumes and thrown-away linings. Blender's importer drops one side of the two-sided mouth ground.

| Step | State |
| --- | --- |
| Detailed mesh (3.58 M triangles), game mesh (11,969 triangles, head 2,950, 58 joints, at most 3 influences) | frozen |
| Six points: mouth a quarter less open with torn flesh cheekbone to jaw, sockets closed, neck processes short, left elbow 106 %, helmet 24 x 5, right wrist at most 29 degrees in the blow | done |
| Standing 2.4 s, Attack 1.5 s (hit .767), Walking .9, Running .667, Sprint .533, Hit .767, Fidget 2.7, Death 1.5, Dead 1.0 | done |
| UVs (`scripts/uv.py`, `dens.py`) | Body 2048: 66.3 % filled, median 1,015 px/m; Head 1024: 65.7 %, 1,249; Sword 1024: 2,159 px/m; Arrows 512: 628 px/m; stretch p90 at most 1.21 |
| Bakes | done, checked 27 Dec (every picture and npz opens) |
| Paint, 27 Dec (second worker) | all 12 sets (48 pictures) painted and opened; boots and arms painted twice (first try in `work/repaint/old/`). One command: `scripts/paint.sh project [sets]`, `merge` or `compose` -> maps, tiers, `export/*.glb` |
| Mouth, 27 Dec | after the freeze a dark ground of 30 triangles (`Lining.mouth`) was added at the END of the mesh by `scripts/mouth.py go`, because sky showed through the open mouth; nothing else moved, first state in `work/frozen/before_mouth/`. Now 11,995 triangles, no reserve |
| Game | pictures done, private copy deleted |
| Gates | run on the painted candidate 27 Dec, see above (`LOCAL=1 bash scripts/gates_all.sh`, `work/tmp/gates.txt`) |

Paint order: `blv.sh bake.py <set>`, `g.sh flat.py <set>`, `blv.sh repaint_views.py <set>`, `codex_all.sh <set>` (open every picture), `g.sh project.py`, `merge.py`, `compose.py` (`tune.json`), `export.py`, `export_props_painted.py`.

Before the freeze, after a shape change: `scripts/all.sh` (rig, props, clips, death simulation, GLB; about 90 s), then `gates_all.sh`.

## Binding proposal
`run: Running`, `sprint: Sprint`, strides 1.50 / 2.30 / 3.00, impact .767, `upper_body_root: B_Spine1`, look node `B_Head`; `max_yaw_degrees: 24`, `max_pitch_degrees: 15`, `min_pitch_degrees: -2` (read in `game/fx/WorldFxSystem.cpp`):
the chin stays clear of the collar in every clip (`chin_all.py 24 2`). One `Fidget` for all three rows; row A's `FidgetLong` goes. Sword and arrows: the three `*_opus.glb` files; the old ones stay for the Rise of Baa rows. Death moves loose pieces by translation channels: read in the engine code, not yet cooked or run.

## Sliding (`slide.py`, sole points under 6 mm, gaits moved by their stride)
Walking, Running, Sprint: a planted boot moves at most 3.0 mm in a frame, 6.1 mm summed over a contact. Walking's right boot glides 13 mm in frame 0 to 1 while it is still landing, 5 mm above the floor. The approved revision's 10.1 / 4.3 mm
came from another tool, so the two are not measured alike.

## Limb table (Standing; native pixels, model pixels, 1 px = 9.55 mm, body 172 px)
| Thickness | view | native | model | % |
| --- | --- | --- | --- | --- |
| upper arm right / left | front | 5.0 / 5.0 | 4.9 / 4.7 | 97 / 94 |
| left elbow | front | 9.0 | 9.5 | 106 |
| gauntlet right / left | front | 9.0 / 10.5 | 9.5 / 10.0 | 106 / 95 |
| right gauntlet; cuff rim | side; front | 9.5; 13.0 | 9.5; 13.8 | 100; 106 |
| right thigh bone | front / side | 5.0 / 4.5 | 5.0 / 4.9 | 100 / 109 |
| right knee | front | 11.0 | 11.0 | 100 |
| left boot | front / side | 11.0 / 13.0 | 11.6 / 13.8 | 105 / 106 |
| left boot rim | front / side | 16.5 / 20.0 | 17.6 / 19.3 | 107 / 97 |

| Height | native | model | % of body |
| --- | --- | --- | --- |
| elbow left / right | 107 / 112 | 105.8 / 108.5 | -.7 / **-2.0** |
| wrist left / right | 92 / 84 | 91.6 / 83.8 | -.2 / -.1 |
| finger tips left | 79 | 79.9 | +.5 |
| knee left / right | 46 / 38 | 43.5 / 35.6 | -1.5 / -1.4 |
| boot rim; waist rim; chin; helmet rim; spike | 34; 80; 133; 151; 172 | 33.5; 78.6; 133.5; 153.0; 173.1 | -.3; -.8; +.3; +1.1; +.7 |

Not in the table: ankles (inside the boot tubes, no edge to read in the bitmap). The native values are read off by eye, good to about half a pixel, which is 10 % on a 5 px bone.

## Review panel section 2 A, answered by the worker
1. Reads as a blow in half a second: yes. Front knee lifts, sword goes back over the head, stamp, cut from high right to low left. Fits a one-handed broad sword and a light, loose body.
2. Wind-up: hand 1.65 m high beside the helmet, elbow bent, blade pointing backwards behind the head, chest turned 39 degrees away.
3. Path: one arc in all three views (`4_attack_paths.png`), no corner or loop. Tip at the hit 1.27 m high, 1.29 m in front, 5 cm off the middle. It almost rests for one frame (15) at the end of the wind-up.
4. Edge against path: 23, 15, **2 (hit)**, 11, 20 degrees for frames 21 to 25. Blade turns at most 27 degrees a frame. Right wrist bends to at most 29 degrees (41 before the six points).
5. Grip: sword rigid in the closed fist in all frames, fingers around the handle.
6. Weight: hips fastest at frames 18-19, then chest, upper arm, blade and tip within frames 21-23, tip fastest (15.9 m/s) one frame before the hit. Chest and arm are nearly together, not clearly one after the other. Planted boots move at most 2.3 mm in a frame (`slide.py`).
   The blade runs on to his left hip and the body returns to the stand without a jump.
7. Through the body: nothing. Closest: sword to cuirass 13 mm (frame 31), arm to trunk 20 mm (frame 32); hand and forearm stay 18 cm from the jaw.
8. No clip without a weapon.

## For the two other skeletons
- Bones rigid on one joint each. Blend only boots, breeches, neck, sinews. Check the boot weights in a deep lunge: mine pulled the toe cap up with the shin until the weight was tied to the foot's length.
- After moving the skull, look at the neck in profile: the column must end inside the skull's base.
- Death: rigid pieces in a physics run (`death_sim.py`, `death.json`), baked on the joints as rotation and translation. Lift the feet before the release, or a boot starts below the floor and shoots away. Limit the elbows.
- `see_through.py` counts rays through real wounds as holes; `see_where.py .6` keeps only the ones that meet nothing.
- Workbench shadows draw hairlines on smooth plate; they are not in the mesh.

Donor names are in `work/donors.txt` only.
