# mm8_ratman_opus: hand-off

## Present state, 28 December 2026: finished, waits for the lead. Nothing runs, nothing is installed

- W1 (left elbow) repaired, LOD1 to LOD3 and shadows built, `ready/` renewed (body ad96f9c5, sword 6af0df02, patch 9fb31abb). What changed: `work/changes_panel3_to_final.md`. How to build it again: README, "Far levels".
- Sheets: `review/lods/` (`LOD1.jpg`, `LOD2.jpg`, `LOD3.jpg`, `level_switches.png`, `shadows.png`, `final_in_game.jpg`), `work/pictures_panel3/elbow_before_after.jpg`.
- New Attack (user's word, 28 Dec): 1.23 s, hit .567 s, hand 6.9 heads/s, pelvis 34 % forward, 12 % down; README "The eight questions on the attack"; pictures `review/attack/`. The state with the former Attack: `work/bak_ready2/`, its scripts and clips `work/bak_attack1/`. `review/lods/shadows.png` still shows the former Attack (the shadow meshes are the same).
- See-through over all 352 frames, parts per million: LOD0 180, LOD1 707, LOD2 900, LOD3 1,608 (between the fingers, trouser seat, boot tops).
- Second candidates: LOD2 1,349 kept, LOD3 740 refused (README, "Far levels" 5). The state before, with LOD2 1,499: `work/bak_ready1/`.
- Left as they are: claw scuff in Walking (P16); LOD3 shadow stands up to 54 mm out of the LOD3 body (p95 at most 21), not visible in the films.
- Deleted, made again by the scripts: `work/private_game`, `work/cand`, `work/final` (check_final.sh), `work/tmp`, `work/raster_*`, films, `review/ingame/p_*`. State before W1: `work/bak_panel3/`.
- Next: only on the lead's word.

### Frozen for panel 3 (do not change)

T1 to T4 of panel 2 are worked in.

- Frozen: `review/panel3/candidate/` (GLB 64587402, sword c4924895, `actors_rows.patch` 34ce64dd, `sha256.txt`) and `review/panel3/game/` (113 pictures, names as in panel 2). Do not change them, nor `review/panel1/` and `review/panel2/`.
- What changed: `work/changes_panel2_to_3.md` (before that `work/changes_panel1_to_2.md`). Panel-2 state: `work/bak_panel2/`, panel-1 state: `work/bak_panel1/`.
- Gates on exactly this GLB: `work/logs/final/`, all pass; `look_range.py` now also tests the upper arms with their shoulder caps.
- Whole chain: `scripts/tex/shape.sh shape clips` (reshape, mend, clips) -> `folds.py` -> `paint.sh compose` -> `candidate.sh` -> `check_final.sh` -> `panel_game.sh day back dark darkcorpse face arm strike chase walk fall corpse` -> `freeze.py <n>`. Deleted, made again by it: `work/raster_*`, `work/cand`, `work/final`, `review/ingame/p_*` (all in `review/panel3/game/`). The STOP A backups are deleted; `work/repaint/` stays, `compose.py` needs `paint_*.npz` (packed without loss on 28 December).
- The painter works on `v_paint` in `geo_*.npz` (the points before the two drawn in for T3), so the paint stays exact.
- Known (for the lead, not for the panel): dead blade 4.8 degrees off level, not under 4; least air head to right upper arm 6.7 mm (Attack f16, 35 degrees to his right); left upper arm at 77 % of its section at Death f33; see-through 474 of 5.1 million rays.

Everything below is history and the build order of the shape.

Order of the work (all in `scripts/`, numbers in metres, Blender axes: he faces -y, his left is +x):

1. `joints.py` bind joints; `head.py`, `body.py` the body as distance fields; `skin.py` adds the fur in tufts.
2. `cloth_in.py` + `sims.sh vest|pants <tag> key=val` (Blender cloth, `LOCAL=1` = this PC); `garment.py vest|pants <tag>` cuts the torn outline and gives thickness and lining. In use: vest `v7`, trousers `p5`.
3. `parts.py` (claws, eyes, teeth, tongue, whiskers, tail, feet), `boots.py` (boots, laces), `props.py belt sword`.
4. `skin_low.py` game mesh of the skin, `grip.py` the closed sword hand (`grip.json`), `rig.py` skeleton and weights -> `work/rig.npz`.
   All of it: `build.sh skin`, `build.sh cloth v7 p5`, `build.sh rig 4545`.
5. `stance.py` the stand, `clips.py [name ...]` every clip -> `work/clips.npz` (`clips.py Audition` adds the donor auditions). `motion.py`, `plant.py`, `calm.py` are the shared base from the dragon hunter, changed for three fingers, turned-out feet and a three-part spine.
6. Looking: `posed.py stand [hi]`, `strip.py <clip>`, `simview.py`. Numbers: `blow.py`, `gates.py`, `limbs.py`. GLB: `clay_glb.py`, `sword_glb.py`.

## 27 December 2026: STOP A

One consistent state: `work/parts`, `work/rig.npz` (22:29), `work/clips.npz`, `export/*.glb`, `work/logs/`, `review/stopA/` (boards 22:30 to 22:40).
Safe copy: `work/bak_stopA/`. Older ones deleted 28 December (disk limit). Nothing runs, nothing is installed.
Whole chain again: `bash work/tmp/run5.sh` (then RUN5_DONE in its output), `bash work/tmp/chk.sh` (gates and boards; `work/tmp/check.log` ends CHECK_DONE).
`REUSE=1` before `build.sh rig 4545` skips the slow surface step; only while `skin.py`, `head.py`, `body.py` and the vest's outline stay as they are.

Done since the pause: eyelids laid by hand (`eyelid.py`); blade 23 degrees off at the hit (keys and elbow pole in `clips.py`); vest edge and collar
carry the weights of the skin under them (`rig.py` `drape`), edge 12 mm further out; hollow between collar and shoulder smoothed, linings deeper, a disc
closes the vest from above (`garment.py`); throat pit filled (`skin.py` `base`); skin under the vest drawn in, no tuft through the cloth (`skin_low.py`);
look limits 35 / +20 / -8 and impact 0.80 in `actors_rows.patch`; README has the STOP A text.

Open, worst first:
- [ ] corpse: right lapel stands up as a point, vest gapes about 5 cm at the V.
- [ ] skin at the front of the right shoulder stretched 4.1 times in the death, trousers 3.9; toes 3.6 when a foot rolls.
- [ ] sword hand turns 40 degrees in one frame just before the hit (f23), left toes 51 in the death (f12).
- [ ] dark line of about 1 cm between collar and neck; to be judged after the paint.
- [ ] boot opening: a speck of back face at the outer edge in the sprint, seen from below.

Next after the review: its corrections, then freeze, UVs, bakes, colour. LODs last.

## 27 Dec 22:42 STOP A accepted with corrections (12 points, lead_messages/mm8_ratman.md); working on them, then freeze to STOP B
- 23:20 changed so far: toes/heel (body, boots), nose/brow/lids/whiskers (head, parts), big fur clumps in both meshes (skin.py clumps), collar/lapels/arm holes laid on the fur with the edge turned in (garment.py tuck_vest), uneven hems (rag), attack/hit/tail/gait keys (clips.py). Safe copy before: work/bak_1227c

## 2026-12-27 23:10: corrections of the review, second round (still before the freeze)
- Tail: `tail()` in clips.py now also swings about the axis along the body (a hanging tail does not move when it only turns about the vertical): tip 18 to 22 cm sideways in the gaits and the attack.
- Hit stronger. Vest: the two torn holes in the back are gone (they looked like black holes), the knot of the cloth sim beside the tail is smoothed. Pouch: the two loops on top are gone.
- Rig target 4500 for the skin (whole figure with sword under 12,000).
- Next: gates (`work/tmp/chk.sh`), corpse, stretch, `review/stopB/0_corrections.png`, then freeze.

## 2026-12-27 23:25: corrections done, state frozen for the UVs
- New `scripts/untangle.py` (runs at the end of `build.sh rig`): cloth triangles that turned over in a pose (violet slits in the corpse's trousers) and fur that came through the vest. 35 -> 4 tiny triangles.
- Walking drag 28 -> 11 cm, hand to head 8.5 cm in the attack, sword hand at most 28 degrees a frame, Death toes at most 37.
- `review/stopB/0_corrections.png` (made by `scripts/corr.py`: sprite, STOP A, now). Safe copy of this state: `work/bak_corr/`.
- Next: freeze, UVs, bake, paint. Template: `../mm8_m456_opus/scripts/` (copied into `scripts/tex/`, paths and part names changed).

## 2026-12-27 23:40: mesh frozen, UVs running
- `scripts/tex/`: freeze.py (done, `work/frozen/`), uv.py (Head, Body, Sword; `run.sh "uv.py Head"`), high.py, bake.py + join.py, matcol.py, sets.py, views.py, `references_repaint/CODEX_BRIEF.md` + codex_paint.sh, project.py, merge.py, compose.py + tune.json, export.py, tview.py + tv.sh. Order as listed.
- Nothing in work/frozen may be remade once `geo_*.npz` exist: packing differs from run to run.

## 2026-12-28 00:25: UVs frozen (geo_*.npz read-only), bakes nearly done, painting starts
- Atlas use body .72, head .68, sword .35; median 1012 / 1450 (face 1500) / 2100 px per metre; stretch p90 at most 1.3 (`uvq.py`).
- `join.py Body 2` after a body bake (two shards), `join.py Head|Sword` after the others. Paint: `codex_paint.sh <set ...>`, first sword toes tail props, then vest trousers boots head, then arms, then hands (they refer to the earlier ones). Then `paint.sh`.
- 00:50 painted and projected: arms hands vest trousers boots toes tail props sword (all looked at, good). Head is being painted (codex_paint.sh head). Then `paint.sh`, `tv.sh`/`stop_b.sh` pictures, tune.json, candidate.sh, game pictures, gates.

## 2026-12-28 01:05: PAUSED (usage limit). State: painted candidate exists, colours nearly final, STOP B boards and gates still open
Done
- All sets painted (`references_repaint/`), projected, merged; `scripts/tex/mend.py go` ran once (vest and trouser linings behind their cloth, tail hole closed round the tail; before = `work/frozen/rig_0.npz`; do not run again).
- `scripts/tex/paint.sh compose` -> `export/mm8_ratman_opus.glb` (LOD0, 3 tiers) and `export/mm8_ratman_sword_opus.glb`; `candidate.sh` -> `work/cand/cooked` (used as --extra-mount; nothing in assets_dev). Settings: `scripts/tex/tune.json`.
- Looked at in Blender and in the game (`review/ingame/cand2`, `g_stand`, `g_back`, `g_look`): no black ring at the collar, three muted tiers, fur/skin edge ragged, all good.
- `stop_b_game.sh stand face back look fight dead corpse` was running at the pause (may have ended by itself): check that g_fight, g_dead, g_corpse have pictures. g_face shows only the top of the head (camera too high), use g_look or tview.
- `review/stopB/`: 0_corrections.png good. turnaround.png and parts.png are from OLDER colours, head.png from the second last: all to be made again.
Next
1. Look at g_fight, g_dead, g_corpse; then `stop_b_game.sh dark walk chase`.
2. `stop_b.sh` (all names) with the final GLB; boards in `review/stopB/`: tiers near and far beside the old model (`review/ingame/before*`) and the sprite (`review/lead_native/tiers.png`), head 1:1, attack in the game from the victim, walk, run, death, corpse.
3. All gates on the FINAL GLB: scripts/check.sh works on export/clay_figure.glb and work/rig.npz, so point it at export/mm8_ratman_opus.glb and work/frozen/rig.npz (mend.py moved points); `claude_shared/texture_quality.py` on both GLBs; see_through.
4. Quick LOD preview only. Delete `work/cand` afterwards (literal paths). README for STOP B, then the report (at most 30 lines, worst first).
Known, to be reported: UV charts of the head by xatlas (PartUV failed there); sword atlas use .35; trousers stretch 3.9 at Death f24; sword hand 28 degrees a frame.

## 2026-12-28 (resumed): base colour evened, two mesh faults mended
- `tune.json` "level": light from above taken out of the base colour (skin down .85 -> .97, head fur down .83 -> .99, pants .82 -> .96); check = `scripts/tex/even.py`. The tail stays darker underneath, as the paint notes ask, but only half as much.
- `mend.py` now always starts from `rig_0.npz` (may be run again): the boot's upper over the toes went with the shin and stood up as a flap, now with the foot; the rim of the tail's hole takes the tail's weights.
- Running next: `candidate.sh`, `stop_b.sh`, `stop_b_game.sh` (all), then gates with `scripts/tex/check_final.sh`.
- 01:45 mend.py also moves the toes from shin to foot (toe humps gone). `check_final.sh` run on the final GLB: all gates pass (logs `work/logs/final/`). candidate.sh done. Running: `stop_b.sh` (all), `stop_b_game.sh stand look fight corpse back dead dark walk chase`. Then boards near/far beside old model and sprite, README, cleanup of work/cand, report.
- 01:55 Toes evened too (level on open texels only), final GLB exported, candidate cooked again, all game pictures made and looked at (`review/ingame/g_*`), boards 1 to 6 by `scripts/tex/boards.py`. In g_fight the front claws sink into the sloping shore; the installed model does the same there, on flat ground claws are 2 mm above the floor. Running: `stop_b.sh` + `check_final.sh` + `lod_preview.sh`; then boards.py once more, README, delete work/cand, report.

## 2026-12-28 02:05: STOP B reached, waiting for the lead's review
- Final GLB of 01:44 (`export/`), all gates pass on it (`work/logs/final/`), boards `review/stopB/` 0 to 7 and turnaround, head, parts, hands, attack, other. `work/cand` and `work/final` deleted (`candidate.sh` and `check_final.sh` make them again). Nothing runs, nothing installed.
- Next, only after the lead's word: panel of three, fixes, recheck, then LOD1 to LOD3 (linings out first) and shadow meshes.
- Known: thin light slit between boot upper and toes from close up; trousers stretch 4.0 at Death f25; Sprint left foot 49 degrees a frame; sword atlas use .35; head UVs by xatlas.

## 2026-12-28: STOP B accepted with six small repairs (lead message, section "Review of STOP B")
- Working through them; state noted here after each point. Then review/panel1/{candidate,game,ready}.
- Point 6 done: clips.py `WU` (hand's loop, rises to f16, never under 1.6 m/s, tip never under 2.6; before .9), stance.py `round_` (tail in one curve, bends 12..26 instead of 42). All clips rebuilt and copied to work/frozen/clips.npz (old: work/bak_corr/clips_stopB.npz). Gates still to be run on the final GLB (check_final.sh).
- Plan for the rest: shape in mend.py (whisker points on new curves, boot rim down on the toes, heel and sole rounded, arm-hole line); vest: new folds as one height field that goes into normal and colour (scripts/tex/folds.py); upper arms: calmer mottle, hairs drawn into the skin (compose.py); hand claws: cuticle line at a fixed place along the claw, painted on claw and finger.
- Points 4 and 5 (shape) in mend.py, written into work/frozen (old mend.py in work/bak_corr): whiskers 3x3 rows, boot edge on the toes, heel and sole rounded. To be looked at; colour of the whiskers in tune.json.
- Boots and whiskers looked at: good (edge lies on the toes, heel round, whiskers in rows). Next: arm holes from the front, then vest folds.
- Arm holes: edge lies on the ribs and hangs on their weights (mend.py), lining lighter (tune.json). Next: scripts/tex/folds.py = folds of the vest as one height field -> work/vest_folds.npz, used by compose.py for normal and colour alike.
- folds.py + compose.py (smooth_vest, folds in normal and colour) work; normals look right. The "hard round edge" on the arms was the blend block "fur into skin" in compose.py (no mottle, other level): being replaced by hairs drawn into the skin over ~9 cm (scripts/tex/arms part of compose.py). Then hand claws: cuticle line.
- compose.py: smooth_vest, calm_arms, hairs into the skin, cuticle on the hand claws are written (settings folds/arms/cuticle in tune.json). NOTE tview shows work/maps/tier_*: run paint.sh compose (or tier_textures) before looking.
- Points 1, 2, 3 done and looked at in Blender (vest folds soft, own weave from a clean patch; arm hairs run out over ~9 cm, elbow bare; cuticle on hand claws, claw roots inside the finger). Next: paint.sh compose, even.py, check_final.sh, boards, game pictures, then freeze for the panel.
- All six points finished. Now: final compose -> candidate.sh -> check_final.sh -> game runs p_* (ingame.py --dist for 2/5/10/20 m) -> review/panel1/{candidate,game}, ready/. Afterwards delete work/cand, work/final, work/tmp/srch, raster caches, old review/ingame/g_*.

## 2026-12-28 03:50: FROZEN FOR PANEL 1, resting
- `review/panel1/candidate/` (GLB, sword, rows patch, sha256.txt), `review/panel1/game/` (110 pictures, no HUD), `ready/` (GLB under its install name, INSTALL.md, SHA256SUMS). Do not change `candidate/` or `ready/` while the panel reads.
- All gates pass on exactly this GLB (`work/logs/final/`); all game pictures were taken after its export. Nothing runs, nothing installed.
- `panel_game.sh` cases: `strike` (attack at .3 speed) and `fall` (death at .12) made attack_* and death_*. `work/cand`, `work/final`, raster caches and the big films deleted; `candidate.sh`, `check_final.sh`, `raster.py`, `panel_game.sh` make them again.
- Next, only after the lead's word: panel findings, recheck, then LOD1 to LOD3 (linings out first) and shadow meshes.
- Known (for the lead, not for the panel): fur at his left inner elbow looks dark in the crease; trousers stretch 4.0 at Death f25; Sprint feet fast; sword atlas .35.

## 2026-12-28: panel 1 is over, working through P1 to P14 (review/panel1/panel.md, order in the lead message "After panel 1")
- Backups of the panel-1 state: work/bak_panel1/ (scripts, clips.npz). Notes per point: work/changes_panel1_to_2.md. `review/panel1/` stays unchanged.
- Tools: `scripts/tex/shape.sh shape` (reshape.py -> mend.py -> work/tmp/q.glb), `shape.sh clips [name]`; measuring as reviewer 1 does: work/tmp/gauge/a/plate.py and sections_motion.py on q.glb. reshape.py is new: all P2/P3/P8/P9/P12 changes of shape, two more twist joints per forearm (66 joints); mend.py now starts from rig_1.npz and also writes work/rig.npz.
- Shape done and measured: shoulder 15.1, upper arm 12.4, forearm 8.9, wrist 6.4, waist 35, calf 18.1, ankle 12.4, tail 10.2/7.5/4.8 px; forearm section never under 93 %. Next: clips (P1, P4, P5, P6, P7), then paint (P3, P11..P14).
- Clips done (P1, P4..P7): guard hand 3 cm forward and blade 6 degrees (stance.py), wind-up further out, seat() = soles on the floor, swing()/release() = foot lifts first, corpse() with the right leg long and the sword beside him. New gates: scripts/look_range.py (whole range of the look), scripts/scrape.py. gates.py passes on all clips. Next: paint (P3, P11..P14) in compose.py.
- Paint done (P3, P11..P14) in compose.py/tune.json: locks round the elbows (lock()), hairs and mottling on the forearms, blade face/bevel/edge, leather laid anew under the lacing, crown fur beside the ears, vest_tone; mend.py brings the boot's edge down on the toes. Next: candidate.sh, check_final.sh, panel_game.sh (day back dark darkcorpse face strike chase walk fall corpse arm), then freeze review/panel2.

## 2026-12-28: panel 2 is over, T1 to T4 worked in (lead message "After panel 2"); notes work/changes_panel2_to_3.md, state before: work/bak_panel2/

## 28 December: lead accepts the new attack and LOD2 at 1,349; waits for the word of the user.

28 December: the user accepts the new attack ("ratman ok aswell"). Not installed; installing needs its own word.
