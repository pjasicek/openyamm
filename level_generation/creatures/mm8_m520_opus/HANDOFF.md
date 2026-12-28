# Hand-off mm8_m520_opus

## STATE 2026-12-28: FINISHED, waits in `ready/` for the lead's and the user's word. READ THIS FIRST
- Panel 3 is over (0 MUST). Its one repair Z1 is in: `scripts/rock_rise.py` (rock rises out of the ground, Attack f3-f5, only the node Boulder; f6 on unchanged). Against `review/panel3/candidate/` nothing else in LOD0 differs. Sheet: `review/lods/Z1_rock_rises.png`.
- Far levels and shadows of body and rock are in `export/` and `ready/`. Body 11,990 / 3,599 / 1,389 / 880, shadows 1,200 / 997 / 597 / 421; rock 600 / 300 / 150 / 72, shadows 200 / 150 / 72 / 48. Sheets: `review/lods/`.
- Rebuild: `paint.sh glb` writes LOD0 ONLY into `export/`. Afterwards always: copy it to `work/reduce/before/lod0.glb`, then `reduce/assemble.py work/reduce/before/lod0.glb work/reduce/mm8_m520.glb work/reduce/c_maps 1,2,3 work/reduce/sh` (absolute paths), `reduce/rock.py glb` (from a rock without levels: `work/reduce/before/rock.glb` copied to `export/`), then `reduce/ready_lods.sh`. New LOD0 pictures: bake first (`T=c_ reduce/bk.sh 1 2 3`). New shape: `reduce/shape.py`, `T=c_ reduce/uv.sh`, `reduce/shadow.py` too.
- Install: `ready/INSTALL.md`. Nothing installed, no git writes. `review/panel1/`, `panel2/`, `panel3/` are not to be changed.
- Deleted to save space, made again by: `work/private_game` (`private_game.sh`), `work/cand` (`candidate.sh`), films (`reduce/film.sh`; shadow films need `set=video.shadows=true set=video.model_shadow_quality=3`), `work/raster_*` (`raster.py`), `work/repaint/proj_*` (`project.py`).

## STATE 2026-12-28 09:15: FROZEN FOR THE REVIEW PANEL, ROUND 3 (last). history
- X1, X2 and the four free points of `review/panel2/panel.md` are worked in: `scripts/panel3.py` (rig and clips; reads the finished state `work/before_panel3/fixed`, writes `work/fixed`), then `mouth.py`, `disc_wear.py` (paint of the discs), `paint.sh glb`. Do NOT run `shape2/clips2/weights2` again: the shoulder fit reads the attack frames that changed.
- The user found him too dark: `scripts/skin_tone.py` (skin to sand, blotches out, hide and boots a touch darker) reads `work/before_panel3/maps`, writes `work/maps`. State before it: `work/before_skin/`.
- `paint.sh grade` or `maps` would overwrite skin tone and disc wear: run `skin_tone.py` and `disc_wear.py` after them, then `paint.sh glb`.
- Final: `export/mm8_m520.glb` (sha256 in `review/panel3/candidate/sha256.txt`, 11,990 triangles, 90 joints, 3 tiers) + the unchanged boulder. The same bytes in `ready/` and `review/panel3/candidate/`. Nothing installed, no git writes. `review/panel1/`, `review/panel2/`, `review/panel3/` are not to be changed.
- For the lead, not the panel: `work/changes_panel2_to_3.md`, `work/sheets_panel3/`. Gates: `work/logs/final/`.
- Next, while the last round runs: LOD1, LOD2, LOD3 and shadows of body and rock (`REDUCTION_BRIEF.md`, `REDUCTION_BATCH4.md`).

## STATE 2026-12-28 08:25: FROZEN FOR THE REVIEW PANEL, ROUND 2. history
- V1 to V10 of `review/panel1/panel.md` are worked in. Final: `export/mm8_m520.glb` (08:08, sha256 2881844d..., 11,990 triangles, 90 joints, 3 tiers) + `mm8_m520_boulder.glb` (291ead4d..., unchanged). The same bytes in `ready/` and `review/panel2/candidate/`; the row patches are the same as in panel 1. Nothing installed, no git writes.
- `review/panel2/`: only `candidate/` and `game/` (145 pictures, same names as panel 1). `review/panel1/` is untouched. Do not change either.
- For the lead, not the panel: `work/changes_panel1_to_2.md` (before, after, still open), `work/sheets_panel2/V1.png` to `V10.png`.
- Rebuild: `work/frozen` -> `shape2.py` -> `clips2.py` -> `weights2.py` -> `mouth.py` (always all four, in this order) -> `paint.sh glb`; see README, "After panel 1". UVs and `work/frozen` never change. State of panel 1: `work/before_panel2/`.
- Gates of this GLB: `work/logs/final/`. Trap: `gates_final.log` keeps the old GATESDONE until the new run starts; look at the times.
- Deleted: `work/private_game` (`private_game.sh`), `work/cand` (`candidate.sh`), `work/raster_*` and `work/repaint/paint_*` (`paint.sh maps`; `grade` needs them, `glb` does not), `work/before_panel`, trial pictures.
- Next: the panel's answer; then LOD1 to LOD3 with their own bake.

## STATE 2026-12-28 06:50: FROZEN FOR THE REVIEW PANEL, ROUND 1. history
- The six repairs after STOP B are done. Final: `export/mm8_m520.glb` (06:26, sha256 c4efaf0f..., 11,990 triangles, 86 joints, 3 tiers) + `mm8_m520_boulder.glb` (291ead4d...). The same bytes in `ready/` and `review/panel1/candidate/`. Nothing installed, no git writes.
- `review/panel1/`: only `candidate/` (2 GLBs, 2 patches, sha256.txt) and `game/` (145 pictures of this GLB, no HUD). Do not change it.
- For the lead, not the panel: `work/PANEL1_NOTES.md` (repairs, numbers, known weak points), `work/before_after_sheet.png`.
- Gates of this GLB: `work/logs/final/` (glb no FAIL, gaits ok, 0 SPIN, see-through 19 holes, depths as at STOP B, head-turn sweep `look_sweep.txt`, `seen_back.txt`).
- New since STOP B: `mouth.py`, `hidden.py`, `mouth_paint.py`, `seen_back.py`, `ingame.py --dist`; see README, "After STOP B". Now 422 hidden faces out, 82 extra turned copies (the 694 below is an older count).
- The pictures of this GLB lie only in `review/panel1/game/` (their copies in `review/ingame` are deleted).
- Deleted: `work/private_game` (`private_game.sh`), `work/raster_*`, `work/repaint/paint_*` (`paint.sh maps` makes them again; `grade` needs them; `glb` does not).
- Next: the panel's answer; then LOD1 to LOD3 with their own bake.

## STATE 2026-12-28 04:45: SIX REPAIRS AFTER STOP B. history
Order: `opus_wave/lead_messages/mm8_m520.md`, "Review of STOP B": 1 softer face and trunk, 2 skin darker and warmer, 3 jaw + mouth + teeth, 4 belt round, 5 hide and boots warmer, 6 worst see-through rays; then all gates, `review/panel1/` (candidate, game), notes to `work/`, `ready/` renewed, report of at most 12 lines, rest.
Progress (newest last): New step after the freeze: `scripts/mouth.py` (reads work/frozen, never writes it; needs work/hidden.npz of `scripts/hidden.py`) -> `work/panel/` + copies work/rig*.npz, clips.npz; `export.py` now reads `work/panel`. It rounds and tightens the belt (4), takes out 694 faces no ray leaves, cuts the lips open and builds inner lip, pocket, 16 teeth, tongue, joints B_Jaw, B_LipU, B_LipD and their curves (3); `scripts/mouth_paint.py` paints the free tiles (called by paint.sh). Clay pictures: `scripts/mouth_pics.py`. 11,813 triangles, 86 joints. Then colours (1, 2, 5) in compose.py: skin.calm / dark / flat, mats.*.pale.
- started; nothing changed yet. State before: `work/before_panel/`.

## Before that, 2026-12-28 04:25: STOP B REACHED, waiting for lead H's review. READ THIS FIRST
- Final: `export/mm8_m520.glb` + `mm8_m520_boulder.glb` (04:00), the same bytes in `ready/` (rock there: `mm8_m520_boulder_opus.glb`, the old rock stays for Xeen Giant D), rows and patches for mm8 and xeen, `ready/INSTALL.md`. Nothing installed.
- Pictures `review/stopB/`, gate logs `work/logs/final/`. New: `look_sweep.py` (head turn over the whole range, every clip, every frame) and `look_pics.py`.
- `lod_preview.png`, `game_fight.jpg`, `legs.png`, `walk.png`, `death.png` were made just before the nose patches were removed (texture of the nose only).
- Deleted: `work/private_game` (`private_game.sh` makes it again), `work/raster_*`, `work/repaint/paint_*` (`paint.sh maps` makes them again; `grade` needs them).
- Open: LOD1-3 with their own bake, head atlas fragments 4.4 %, see-through rays, review panel.

## Before that: STOP A2 ACCEPTED by lead H. READ THIS FIRST
Order: `opus_wave/lead_messages/mm8_m520.md`, last section. Six small points (brow, eye/mouth corners + nostrils, boulder, rock at the thigh, hairline over the ear, look limits), all gates as one state, `review/stopB/0_corrections.png`, then freeze the UVs WITHOUT another stop, bake, paint (28 or more single pictures), STOP B as in `opus_wave/LEADH_NOTES.md`. No tier colour on skin (the user's words). Nothing installed, no git writes, project under 2.5 GB.
State before this round: `work/before4/` (scripts, npz, glb, stopA2 boards).
Progress (newest last):
- backup made
- 1 brow (hair.py: 11 mm lower, back edge sunk, ragged JLO/JUP), 5 strands over the ear (hair.py), 2 corners + nostrils (headform.py pits, low.py NOS weight 160, eyering.py `on` both sides alike), 3 boulder (boulder.py: three plane-faced blocks grown together, palm flats, split 24 degrees): built and looked at. Triangles taken from Wrap, WrapCord, Strap. Skin TARGET 4691.
- 4 rock out of the thigh (new rock, carried 24 mm higher from the ground, 6 mm higher over the head): legs 0 mm. 6 look limits for the rows: **yaw 18, pitch 6** (hair under 40 mm deeper, cord 7 mm): `look_gate.py 18,6`.
- 00:xx `final.sh` started (all gates as one state).
- 01:20 resumed. The spin came from the elbow targets while the rock swings up. `scripts/spin.py` counts it as `scan.py` does; `work/tmp/spinsearch.py` searched new targets for his left arm (in `clip_attack.py`, .41 to .80 s) and then for his right one (result: last numbered line of `work/tmp/spin2.log`).
- 01:32 **geometry frozen**: `work/frozen/` (`freeze.py go`; motion later: `freeze.py clips`). Four texture sets: Body 2K, Head 1K, Trim 1K (all tubes, discs, straps: straight strips, `uv_trim.py`), Rock 1K. The tier colour lives only in Trim, so no mask touches a skin texture. Never run uv.py / uv_trim.py for real again once `work/frozen/geo_*.npz` exist.
- 02:20 gates of this state (clay): all read, 0 SPIN, see-through 22 holes, glb no FAIL, gaits ok, rock/head 3.4 mm, hand in rock 15.5 mm, hide 44.7, hair 48.8 (attack), 53.3 (Running), look 18,6: hair 39.6, cord 6.6. The rock had one folded lip (seen from behind): mended in `boulder.py`. `review/stopB/0_corrections.png` made (`corrections.py`).
- UVs: Trim, Rock, Head final; Body unwrapped once more (its first run had the nose in it). `geo_*.npz` present = frozen.
- Painted and looked at (good): ropes, cords, rock. Pictures in `references_repaint/`.
- 02:50 all UVs frozen (Body 73 %, Head 71 %, Trim 75 %), all bakes done, all pictures painted and looked at (`legs_right` = the mirrored `legs_left`: the picture tool refused it; `ropes_above` still to come, optional), `project.py` run for every set, first full `paint.sh` run -> `export/mm8_m520.glb` (11,990 triangles, 3 tiers). Clips frozen from the final motion.
- `stop_b.sh [name]` = Blender pictures into review/stopB; `candidate.sh`, `private_game.sh`, `stop_b_game.sh <run> <names>` = game; `far_preview.py` = LOD preview. Now: tuning `paint_tune.json` (`paint.sh grade`).
- 03:15 `round.sh <grade> <pictures> <game names>` = one tuning round. The game refuses an empty `openyamm_lods` list (removed from the exports). Skin was twice as bright as the sprite; second grade halves the way (compare with `work/tmp/med.py`). `work/private_game` exists: DELETE it at the end by its full path.
- 03:35 grade settled (detail kept by `crisp`, bright tones bent by `knee`, 6 mm blend at part borders, same AO strength on head and trunk). `rope_free.py` moved the belt ropes out of the hide (rig pose, `*_prerope.npz` = before). Running: the last full round `round.sh grade <all pictures> <all game names>`, then `gates_final.sh`, `far_preview.py`, boards, clean-up, report.
- 04:00 grade darkened once more (skin target 139,101,62; leather darker). Flat dark patches half way up the nose removed: `compose.py` read the fold depth from the roof of the nostril pit; it now drops values whose nearest sculpt face looks away. LOD preview redone per part (`far_preview.py`): LOD1 usable, LOD2/3 have gaps at the cuffs and a black left knee: real far levels need their own bake.
- 04:01 running (`work/logs/last.log`, ends ALLDONE): last pictures of the final GLB, victim's view (`v_attack`, IDS=92), all gates again. Then: `scripts/game_boards.py compare heads attack victim walk run corpse look turns`, `ready/`, clean up (`work/private_game`, `work/raster_*`, `work/repaint/paint_*`), report STOP B.
- Then: `bake_all.sh`, `repaint_views.py`, `codex_all.sh <sets>` (brief: `references_repaint/CODEX_BRIEF.md`), look at every picture, `project.py`, `merge.py`, `compose.py`, `export.py`.

## STATE 2026-12-28 00:37: STOP A2 REACHED. history

- All 13 points of "Review of STOP A" (`opus_wave/lead_messages/mm8_m520.md`) are worked in. One consistent state: `work/gear_*.npz`, `low.npz`, `rig.npz`, `clips.npz`, `rig_cover.npz`, `clay.glb` (11,990 triangles, 83 joints), `mm8_m520_boulder_opus.glb` (600, hard edges), `review/stopA2/`, `review/stopA/`, `work/logs/`.
- Rebuild: `bash work/tmp/final.sh > work/tmp/full.log 2>&1` (about 8 min; `FROM=clips` skips the gear, `COVER=1` starts at the cover copies), then `./pl sheets.py a2`. Never start it while an older one still waits in `gates2.sh`: both write `work/logs/`.
- Waiting for lead H's answer to STOP A2. NOT started: UV freeze, bake, paint, tiers, LOD1-3. Nothing installed, no git writes.
- Open, worst first: hair tips 48 mm in the back in the bow and up to 54 mm in the shoulders in the gaits (not seen); rock 17 mm at the left thigh for a frame at 0.38 s; attack keyed by hand; no nostril holes in the game mesh (bake).
- For the bake: the detailed hair and hide have small places seen from behind (magenta in `1_head.png`, back): the bake must take hits on back faces too. Toe undersides of the game mesh lie at z .0095 (in the sole), the detailed skin does not.
- 00:28 to 00:37: the ring round the eye is now closed by a shortest-strut strip (`eyering.py zip_`): the old one folded over and drew a dark slit in the upper lid. Everything rebuilt and gated after it: see-through 32 holes of 9.88 M rays, glb no FAIL, gaits ok.
- The state before this round is in `work/before3/`.

## How STOP A2 was made (from 2026-12-27 23:20)
Lead's review: last section of `opus_wave/lead_messages/mm8_m520.md`, 13 points (1-5 head, 6 hands, 7 hide, 8 boots/knee, 9 boulder, 10 attack asymmetry, 11 hide in the kneel, 12 walk/run arms and trunk, 13 back hair). Backup of the STOP A state: `work/before3/`. No UV freeze before the lead's answer.
Progress (newest last):
- 1/4 skin: new `scripts/headform.py` (run by bulk.py): no ridge, round dome, wide jaw, thick nose, cheek bones, folds, thick lids, larger ears. 6 + 8 (knee): new `scripts/handform.py`. Run `./pl bulk.py`, look with `./pl look_skin.py head|body`, `./pl _hand.py`.
- 1-4 gear: `hair.py` rewritten (one mass, ragged line climbing behind the ear, wavy locks, beard on the jaw, brow block). 7: `clothes.py` (short sides, small front flap, tongue behind, fur tufts). 8: `boots.py` (cuffs closer). `low.py` TARGET 4555, `eyering.py` one ring more.
- 9: `boulder.py`: broken cells in two sizes; `work/boulder_draw.npz` is the same rock with hard edges (over 38 deg), used by pictures and the GLB.
- 10: `clip_attack.py`: TURN, LEAN, ROLL, YAW, sideways weight in rA and pb, uneven follow-through; all zero at the release. Head and neck bow more after the throw (this solved most of 13).
- 12: `clip_gaits.py`: more lean, swing targets far apart with an arc (4th value of `swing`), OPEN hands.
- 11, 13: `sim.py`: back hide softer, may hang inwards, plumb share in the attack until .70 s; hair may lift to 77 deg outside the gaits.
- `sheets.py a2` writes the boards of STOP A2 to `review/stopA2/`. Then: `final.sh`, read all logs, README numbers.

## State 2026-12-27 23:10: STOP A

- One consistent state: `work/gear_*.npz`, `low.npz`, `rig.npz`, `clips.npz`, `rig_cover.npz`, `clay.glb` (11,990 triangles, 83 joints), `mm8_m520_boulder_opus.glb`, all of `review/stopA/`, all of `work/logs/`. No job is running.
- Rebuild: `bash work/tmp/final.sh > work/tmp/full.log 2>&1` (about 15 min, ends with ALLDONE). Attack answers, donors, regression case: README.
- Waiting for lead H's review of STOP A. Not started: UV freeze, bake, paint (no tier colour on skin, in any tier), tiers, LOD1-3. Nothing installed, no git writes.
- Open, worst first: attack keyed by hand and exactly symmetrical; hair tips 90 mm in the back in the follow-through; thigh skin through the hide in the kneel; no nostril holes in the game mesh (bake); side hair stands still in the gaits.
- Scripts new in this round: `wobble.py`, `backfaces.py`. Before the bake: toe undersides of the game mesh are lifted to z .0095 (in the sole), the detailed skin is not.

State 2026-12-26: before STOP A. Shape, rig, body motion and grip are done; hide/hair simulation is being tuned; then gates and pictures (`review/stopA/`).

- Order of steps: README. After a change of the body: bulk, garments, low, rig_mesh, clips (all), sim (all), merge, cover, export_clay.
- Lead H's three notes (hair as one mass, one brow, triangles at mouth and nostrils) are in hair.py and low.py.
- Never edit `work/skin_0.npz`, `cage_rig_0.npz`, `body_rig_0.npz`: bulk.py starts from them.
- `garments.py` with `ARG=1` must run again before the detailed mesh is shown or baked.
- Next after the lead's review: UV freeze, bake, paint (no tier colour on skin, in any tier), tiers, STOP B.

## 2026-12-27, second worker (after the limit stop)

- Running `work/tmp/full.sh` (whole chain once from its inputs, log `work/tmp/full.log`): garments, low, rig_mesh, clips, sim, cover, export, gates, gates2, sheets.

### 2026-12-27, second worker, state 13:40
Gear done (hair one mass, one brow, pelt hide, plain discs, lower boots); `work/gear_*.npz` are current. NOT yet rebuilt from it: low, rig, clips, clay (run `bash work/tmp/full.sh > work/tmp/full.log 2>&1`, whole chain + gates + boards).
Open: skull triangles (low.py), deeper wind-up behind the head (clip_attack.py), softer thumb/forefinger of the hanging hands, then the chain, boards, eight answers, README.
14:10: wind-up deeper (clip_attack.py), hands opened (LOOSE in clips.py), cuff narrower, sole wider, hair flared at the sides. Full chain running: `work/tmp/full.sh` > `work/tmp/full.log` (ends with DONE).

## PAUSE 2026-12-27 14:02 (user's request, through the lead). READ THIS FIRST; older sections above are history

**Goal still open: STOP A** (shape, rig, clips). No UVs, no paint, nothing installed, no git writes. No job of this project is running.

### Which files belong together
- **State N (newest, scripts + gear only):** all `scripts/*.py`, `work/gear_lo.npz`, `work/gear_hi.npz` (13:59). Seen in `work/film/hh_head.png`; the closed hair edges were not yet looked at against magenta.
- **State M (13:42-13:51, one consistent set, whole but one step behind N):** `work/low.npz`, `rig.npz`, `rig_cover.npz`, `clips_body.npz`, `clips.npz`, `clay.glb` (11,990 triangles, 83 joints), `mm8_m520_boulder_opus.glb`; logs of M: `work/logs/` check_glb, toe, scan, gait1, gait2, blow, gates, look, energy, see; picture of M: `review/stopA/7_look_limits.png`.
- **Out of date (older gear and older throw):** every other picture in `review/stopA/` (13:19-13:24 today, 7b and 8 from 26 Dec) and `work/logs/look_check.txt`. Do not judge or send them.
- No half-written file. Stopped on purpose (my own PIDs): the first run of `full.sh` after see_through, before look_check and `sheets.py`.

### Next command (about 20 min, ends with DONE in the log)
`bash <P>/work/tmp/full.sh > <P>/work/tmp/full.log 2>&1` (run in the background). `GATES=0` stops after the export, `FROM=clips` skips gear, low and rig. Then `./pl limbtable.py`, `./pl sheets.py limbs`.
Check first: total <= 12,000 triangles (skin target lowered to 5186 for the hair's new end caps, about 20 triangles).

### Changed today
- Hair one wavy mass with a second layer, whiskers as bushes, one brow; face 1 cm broader each side at temples and jaw. Last (only in N): side tips 2-3 cm shorter, side edges of the mass closed, `sim.py` hair may lift to 0.75 rad.
- Hide and cuffs with a fur relief (`pelt`), plain discs, sole wider, cuff narrower and lower, straps flat. More triangles on the skull.
- Throw: rock now goes down behind the head with bent elbows as on sprite frame ae (furthest back at 0.73 s), chest further back. Last (only in N): elbow path softer when he reaches down (`POL` in clip_attack.py). Hanging hands opened (`LOOSE` in clips.py).
- Backups of the scripts before the changes: `work/before2/`.

### Numbers of state M
check_glb no FAIL; gait gate PASSED (walk 2.24, run 4.1), head bob all ok (up 2.5, side 4.4-4.8); toe drag 3 cm walk, 0 jog. Throw: release 0.9667 s straight ahead, 25 degrees down, hips peak frame 23, hand and rock 25, chest 27; rock 11.3 m/s; wrist at most 30 back, 28 sideways.

### Open, worst first
1. see_through rose from 356 to **1197 of 9.8 M rays**: B_Head 421 (open side edges of the hair, closed in N, unproven), LoinBL2 174, LoinBR2 124, thighs about 100 each, LoinBM2 88.
2. Hair in the body: 87 mm Attack, 60 mm Hit and Fidget, 44 mm Death; up to 64 mm deeper at the look limits. Shorter tips in N should help; measure. Side hair stands at its 34 degree limit in all gaits.
3. Attack, state M: left forearm 25 mm in the body at frame 10.5, left forearm turns 52 degrees in one frame at frame 5, scan flags the right upper arm (spin 49, swing 41 at 0.63 s). N has the softer elbow path; measure.
4. Hide in body 40 mm (Attack), 37 mm (Death). Whisker locks jump up to 29 degrees a frame (Death), 27 (Hit).
5. Limb table before the last boot and hair change: cuff 14.5/11.2 against 11.4/8.4 % at 78 % height, back hair 19.2 against 21.8 at 16 %, feet 10 against 12.3 at 99 %. Measure again.
6. Rock at frame 7 lies wholly under the ground on the boards (hidden in the game); README says it shows from frame 8: align the text or `vis`.
7. Still to do for STOP A: look at every board at full size, brow/mouth/nostrils on the game mesh in the head board, masters beside the head, cloth_motion.py / robe_wobble.py / arm_spin.py / arm_in_body (check whether the gates cover them), the eight attack answers (`opus_wave/REVIEW_PANEL.md` 2 A), README update, report of at most 30 lines.

RESUMED 2026-12-27 21:43: full.sh with GATES=0 running (work/tmp/full.log), then measuring holes, hair, forearm before the boards.
21:50 forearm (now 0-2 mm), elbow (max 15 deg a frame) fixed in clip_attack.py; under-layer of the hair closed; skull weight 90. Next: measure see-through of it, full.sh with gates and boards.
22:00 hide: lining welded to the torn edge (no gap), weights follow the thigh (rig_mesh.py), sim checks edge/middle points: skin through the hide 0 % standing, ~0 walking (was 1-3 %), crouch in Attack 11 %. work/tmp/pk.py measures it. Checking the front flap's speed (B_LoinFM).
22:06 hide clean in all gaits (work/tmp/pk.py: 0-0.03 %). Export + gates running (work/tmp/gates.log), then boards with sheets.py.
22:13 hair: sim.py gap -.018, reach .12, limits .42 rad in loops / .85 else (e19) - rests on the shoulders, looks right. Whole chain running: work/tmp/full.sh > work/tmp/full.log (from clips on), then look at every board, README, report.
22:27 e20: hair/lock blend-in at clip starts longer (scripts/wobble.py found a 24 mm/frame jump in Fidget, now 5.8 wobble). FINAL chain running: FROM=clips work/tmp/full.sh > work/tmp/full.log; after it: scripts/wobble.py, limbtable.py + copy work/film/limbs.png to review/stopA/8_silhouette_and_limbs.png, look at all boards, README, report.
22:38 e21/e22: skin TARGET 4860 (room for back-side copies: magenta inside the boot rims and under a whisker), pelt finer, masters row in board 2. FULL chain from the start running (work/tmp/full.log ... ALLDONE).
22:45 e23: toe undersides lifted into the sole (specks in Sprint/Walking), disc cord end thinner. Whole chain incl. boards and gates = work/tmp/final.sh > work/tmp/full.log (ends ALLDONE), running.
22:57 e24: cover.py weights Standing/Walking/Hit/Dead; products up to clips.npz are final, running COVER=1 work/tmp/final.sh (cover, export, boards, gates) -> full.log ALLDONE. scripts/backfaces.py lists back faces still seen.
23:00 boards of the final state looked at (all in review/stopA/), README with the eight answers written; gates still running (gates.sh, limbtable, wobble, gates2).

28 December: accepted by the lead. Waits in `ready/`; not installed.

28 December: accepted by the user ("cyclopse - OK"). Not installed; installing needs its own word.
