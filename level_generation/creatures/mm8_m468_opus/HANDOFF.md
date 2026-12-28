# Hand-off, mm8_m468

**INSTALLED 28 December 2026 on the user's word** (`opus_wave/install_leadg.sh`), with the old clip names kept as second names for published mods. Way back: `work/before_install/`. Every "not installed" below is older.

**FINISHED 28 Dec, 13:00: folds of the green and purple trousers (after the fangs and the dark paint). Nothing runs, nothing is installed, no private game copy; waiting for the lead.** Replaces the numbers and the "Half done" notes in the blocks below.
Final model: `work/reduce/mm8_m468.glb` = `ready/mm8_m468.glb`, sha256 8bb3e24b... (LOD0 11,986 / 3,512 / 1,357 / 698); LOD0 only: `export/mm8_m468.glb` = `work/before_reduce/mm8_m468.glb`. `work/reduce/bake/`, `u1` to `u3.npz`, `work/maps/` belong to it. Against a58d09ea only the ramps and the region masks of the four levels differ (the trouser lining is a second region now). Before this step: `work/tmp/r7/before/` (do not delete). Logs `work/logs/r7_*.txt`.
How: README.md, "Dark places and the mouth of the far levels". Fallbacks: `work/tmp/r6/before/` (trial 07c7a001, maps, bake, scripts), `work/tmp/r5/before/` (before the fangs; `mouth.py` reads u1, u2 there), `work/tmp/r4/before/` (before the ears; `headnew.py`, `headlod.py`): do not delete.
Pictures: `review/dark/` (before_after, tiers, day, dungeon, all_levels_real_size), `review/reduce/`. Logs `work/logs/r6_*.txt`. For a game run first `private_game.sh`, `candidate.sh work/reduce/mm8_m468.glb`.
Tidied for space: `work/tmp/r1` (try-outs of panel round 1) deleted, pictures of `review/ingame/fight` halved in size except fight_09.
Known: 5th percentile of the outer cloth 38 (green) and 40 (purple), not 45: the median may only rise by 10 % (43, 49) and lies below or near 45 itself; the lids in the green trouser legs have 11 % below 32 (none below 16); mouth of LOD3 turned 30 degrees 80 % of LOD2's brightness, of LOD2 in the green tier 118 % of LOD1's.

The list from before the change:
Dark paint (`opus_wave/lead_messages/ALL_dark_paint.md`), only listed, nothing changed. Share of the LOD0 sheet's surface below 32 (`work/tmp/r5/darklist.py`; Body 6.9 %, Head 13.9 %); no occlusion map exists: ORM red is the specular mask, shade is multiplied into the base colour.
- Head: Mouth 8.0 % (median 10) and inside of the lips 2.9 % (median 4): `paint_tune.json` mouth.target [15,8,9], `compose.py` line 128 (x .45 in the depth), 144 (ao .5, floor .05), 154 to 158 (inside of the lips takes the median mouth colour). Gums 1.6 %, tongue .8 % (medians 23 to 26): their targets and ao .5. Eyes .6 %: dark ring and pupil, `eyes()`.
- Nostrils .05 % (p5 19): folds.nostril .92. Eye surround 0 % (median 61, p5 40): face.dark .82, face.colour [20,24,36]; not near black.
- Body: Trousers 2.6 %, TrousersIn 1.4 %, Belt .9 %, VestIn .8 % (median 47), Cap .3 %, webs .5 %: `compose.py` line 143 (`inner` .9 for hidein, clothin) and 144 (ao .3 to .55, floor .05).
- Far levels: `bake.py` line 67 (`mouth` widens the dark mouth of LOD2/3) and 68 to 77 (lining field of LOD1 from LOD0's mean: mouth [8,4,4], tongue [22,9,9]; `levels.json` mouth_col can set them).

Order of the lead (face accepted, only LOD1 left): in `review/reduce/lod0_lod1_real_size.png` (sfc, wkc, cac, dhc) the white fangs vanish at the switch and the mouth becomes a black cross. Ceiling of LOD1 4,000 triangles.
- Two upper fangs as separate wedges, full LOD0 length, slightly wider; lower pair likewise or one light row; flat light ivory, generous gutter in the L1 head set. Mouth a clean oval as on LOD0, dark lining a touch lighter if it reads blacker than LOD0.
- LOD2 the same if it helps, at most 30 triangles more; LOD3 stays.
- Measure at the real switch size: light tooth pixels and mean brightness of the mouth area on LOD1 at 80 to 125 % of LOD0 in Standing, Walking, Attack, Cast. Everything else byte-identical.
- Head of LOD1 (and LOD2 if changed) in every frame, one short game round for the switch, ready/ with checksums, INSTALL.md numbers, `lod0_lod1_real_size.png`, enlarged `review/reduce/fangs_lod0_lod1.png`. Report in at most 8 lines. Heavy jobs only through wave_heavy.sh g, ONE at a time; no assets_dev, no assets_source, no commits.

Done:
- `scripts/reduce/mouth.py` (shape: lip edge = the oval LOD0 shows, one ring of lip skin, own lining, all LOD0 teeth with the four fangs 1.2 times as wide; LOD2: four wedges of two triangles), LOD1 3,512 triangles, LOD2 1,357. `uv.py` takes a last argument `Head`; `bake.py` paints flat fields for teeth and lining in a strip at the top of the head sheet and leaves the hidden inside of the lips out; `levels.json` has `mouth_col`.
- `run/mouth.sh <levels>` (shape, charts, bake), `run/mbake.sh <levels>` (only added faces and bake). Both write to `work/tmp/r5/bake/`, never to `work/reduce/bake/`.
- First bake looked at: oval and fangs of LOD1 match LOD0. Second bake (lighter ivory, no blue specks on the lip, LOD2 wedges turned round and in front of the painted mouth) is finished in `work/tmp/r5/bake/` but NOT looked at.
Half done: `work/reduce/u1.npz` and `u2.npz` are already the NEW shapes, while `work/reduce/bake/` and the GLB are the old ones. So do not run `run/fin.sh` or `run/bk.sh` now. To go back: copy u1, u2, `reduce/` scripts and levels.json from `work/tmp/r5/before/`.

Next command (picture LOD0 / LOD1 / LOD2 of the mouth), after `. work/tmp/r4/env.sh`:
`$V work/tmp/r5/mouthview.py work/tmp/r5/m1.png work/tmp/r5/bake:1 work/tmp/r5/bake:2`
Then: copy only `L1_Head.npz`, `L1_m468_head_*.png` (and L2 if better) into `work/reduce/bake/`; `assemble.py` as in `work/tmp/r4/glb.sh` (last lines; not the whole script, it would run headlod.py); `same0.py`, `samebody.py <work/tmp/r5/before/mm8_m468.glb> <new>` (only the LOD1/LOD2 head may differ), geomgate, check_glb, uv audit; `private_game.sh`, `run/film.sh c <glb>`; measure; frames; ready.sh; pictures; delete the private game.

**FINISHED 28 Dec, 11 h: real ears and expression, head of LOD1 to LOD3 renewed. Nothing runs, nothing is installed; waiting for the lead.** Replaces the numbers in the blocks below.
Final model: `work/reduce/mm8_m468.glb` = `ready/mm8_m468.glb`, sha256 288a5e5cdbb4... (`ready/sha256.txt`), LOD0 11,986 triangles; LOD0 only: `export/mm8_m468.glb` = `work/before_reduce/mm8_m468.glb`.
**Fallback: `work/tmp/r4/before/`** (complete accepted state before this, ready/ sha256 110198eb...). `headnew.py` and `headlod.py` read it: do not delete.
How it is made and checked: README.md, "Ears and expression". Logs `work/logs/r4_*.txt`. Pictures `review/reduce/face_old_before_new.png`, `review/head/`, `review/ingame/{face,facedark,day,dark}`.
`work/raster_Head_2048.npz` was deleted (cache, `raster.py` builds it again); game runs need `private_game.sh` and `candidate.sh` first.
Known: 13 tiny faces of LOD0 lie against their own normals (11 before).

**Earlier, 28 Dec: the 8 last repairs and the far levels LOD1 to LOD3. Nothing runs, nothing is installed; waiting for the lead (look, install after `ready/INSTALL.md`).** Replaces the blocks below.
Final model: `work/reduce/mm8_m468.glb` = `ready/mm8_m468.glb` (sha256 in `ready/sha256.txt`); LOD0 only: `export/mm8_m468.glb` = `work/before_reduce/mm8_m468.glb`, sha256 6c0ef366...
Part 1: `scripts/shape_fix3.py` (11, 23, 8, 30), `scripts/death_fine.py` + `work/death_fine.json` (25, 27, 28, 29; Death only, Dead copied); state before: `work/tmp/r3/before/`. Do not run `shape_fix3.py` again, its result is in `work/frozen/`.
Part 2: README.md, "Far levels". Shapes `work/reduce/s?.npz`, with UVs `u?.npz`, paint `work/reduce/bake/`, films c (all views) and m (attack).
Checked on the final file: LOD0 byte for byte, 394 frames in 11 views, normals, UVs, shadows with shadows on, day and dungeon in three tiers.
Open: at LOD2 the mouth is small and paler, at LOD3 only a dark spot; spines cover .53 / .60 of their area at LOD2 / LOD3; two unit tests hold the old impact times (`ready/INSTALL.md`, step 2).
`work/private_game` and `work/cand` are deleted; `private_game.sh` and `candidate.sh` make them again.

**PANEL ROUND 2 REPAIR FINISHED 28 Dec; nothing runs, waiting for the lead (last round of the panel, then far levels, install).** Replaces the blocks below.
Final model: `export/mm8_m468.glb` = `ready/mm8_m468.glb`, sha256 528e749f2b0333d57dcc9c149868c64176fe9cd1a4d2a9b771a9b89291eb08d3; row patch and checksums in `ready/` renewed (strides and impact unchanged).
Current files in `work/frozen/`: rig = `work/tmp/r2/rigE.npz`, geo_Body = `geoE.npz`, tuftuv = `tuftuvN.npz`, clips = `clH.npz`. All in one: `work/tmp/r2/final.sh` (rig, clips, export).
Where each point lives: 18 `clip_attack.py`; 19 `clip_small.py`; 22, 25 `clip_death.py` (each finger opens or closes until its tip touches; `EZ`, the lift of an elbow, lets go at the end, otherwise the forearms of the dead hover); 11, 20, 21 `hang.py`, `clips.py`; 8, 20, 23, 26 `shape_fix2.py`; 9 `compose.py` with `work/mouth_faces.json`; 24 `tuftfur.py` (always after `tuftuv.py`).
Checks: `round2.py` (points 11, 18 to 22, 25; `work/logs/round2_after.txt`), `through.py` (skin in front of whole cloth, every frame, 24 directions; `through_after.txt`), `tear_vis.py`. `wax_probe.py` now leaves out the faces inside the mouth, which are black on purpose and otherwise make it fail.
Gates of the final file, all read: gait, scan, see_through 196 holes, check_glb no FAIL, cloth, wax, panel, knee_vis, loops 0.0 mm, flips over 60 degrees 0. Looked at: every frame of Attack, Hit, Fidget, Death from front and side, `review/round2/`, `review/ingame/` (all seven runs with this file).
Open: right loop one hidden edge of the vest's lining still cuts it in the stand (40 of 90 frames) and Fidget (50 of 79), outer hide is clear; skin through trousers up to 1.1 cm2 in the fall (f11), 0.8 in Sprint; left tip still changes speed, not direction; finger 2 is 13 to 23 mm off the throat at f7 to f9, the thumb touches.
State before the round: `work/tmp/r2/before/`. `work/private_game` and `work/cand` are deleted.

**PANEL ROUND 1 REPAIR FINISHED 28 Dec; nothing runs, waiting for the lead (second look of the panel, far levels, install).** Replaces the blocks below.
Final model: `export/mm8_m468.glb` = `ready/mm8_m468.glb`, sha256 a632eb2e...; row patch and checksums in `ready/` renewed (strides and impact unchanged).
Scripts: `shape_fix.py` (points 3, 8, 17), `clip_attack.py`, `clip_death.py`, `clip_small.py`, `clip_cast.py`, `clip_gaits.py`, `clipkit.py` (`opens` = elbow angles over time, `hold` = ball of the foot fixed), `hang.py` (`clear_web`, `around`, `lay_rag`), `compose.py` (palate), `paint_tune.json` (ramp tops). Numbers: `round1.py`, before `work/logs/round1_before.txt`, after `work/logs/round1_after.txt`; `tear_vis.py`.
Gates of the final file, all read: gait, scan, see_through 238 holes, check_glb no FAIL, cloth, wax, panel, knee_vis. Pictures looked at: every frame of Attack, Death, Hit, Cast (grey), `review/round1/`, `review/ingame/` (`darkbefore` = old model in the dungeon).
Open: knees creep about 4 cm in all while the trunk passes over (aim 2); round1 still counts 16 to 37 mm of left web in the vest at Death f48, f49, f57, not seen in pictures; green and purple still dark in the unlit tunnel.
Careful: `work/raster_Body_2048.npz` holds the positions from before `shape_fix.py` on purpose, so the accepted skin paint stays texel for texel; it must be newer than `work/frozen/geo_Body.npz`, otherwise it is built again and the projection moves. For a new paint run only `compose.py`, not `merge.py`.
State before the round: `work/tmp/r1/before/`. `work/private_game` and `work/cand` are deleted.

**FINISHED 28 Dec, after the pause; nothing runs, waiting for the lead (review panel, then far levels, then install).** This block replaces the PAUSED block below.
Final model unchanged since 00:47: `export/mm8_m468.glb` = `ready/mm8_m468.glb`, sha256 dadbbcfc...; `ready/` is current. All gate logs of this file read: no FAIL. All pictures looked at (day, tomb, face, eyes, fight, corpse, back, `review/stopB/`).
Cloth check: `cloth_check.py` now reads the painted GLB itself (parts from `work/frozen/rig.npz`); `run_extra.sh` uses that; right numbers in `work/logs/cloth.txt`. The numbers of the STOP B report came from an older clay GLB.
Right knee: five more tries (`work/tmp/knee_try.py`: weights .25, .5, 1 with the borders left alone; cloth 15 mm outward; both). None was clean, not used. `scripts/knee_vis.py` (96 directions, every frame of 7 clips, 5 mm grid) shows that at most 1.8 cm2 of covered skin comes into sight on the right; log `work/logs/knee_vis.txt`, pictures `review/knee/`. Left at most 6.5 cm2: skin inside the torn hole and the open cuff.
Skin grain judged acceptable at 1 m, slightly speckled; knob `skin_life` in `paint_tune.json` (wax 55 / 52 mm, limit 70).
`work/private_game` and `work/cand` are deleted; `private_game.sh` and `candidate.sh` make them again.

**RESUMED 27 Dec 21:45** (lead: density 973 accepted, trousers and stretch accepted). State 22:20.
Shape order, each from the one before: `scripts/slim.py` (trousers and shins to the sprite's outline, vertices only, always reads `work/tmp/wide/`), `capped.py` (dark lids in the trouser legs), `tuftuv.py`, `export_clay.py` (11,902 triangles, see-through rays 1,246 -> 348). `form.py` (breast, belly, ribs, shoulder blades, sinews in the detailed skin only, reads `work/skinlid_slim.npz`), then the normal bake `work/tmp/bakeN.sh` (AO unaffected). `work/frozen/*` is current; never run `work/tmp/freeze.sh` again.
Paint: `repaint_views.py <set>` -> `codex_repaint.sh <set>` (`codex_all.sh` for several; `codex_fix.sh` for a correction of finished pictures) -> `project.py <set>` -> `paint.sh` (merge, compose, export, tiers; `paint.sh glb` only the model) -> `stop_b.sh`. Pictures by Codex lie in `references_repaint/`. `wax_probe.py` checks the skin, `cloth_skin.py` cloth against skin, `candidate.sh` + `private_game.sh` + `ingame.py` the game pictures.
Done 28 Dec 00:00: three tiers painted, tone measured equal to the sprite in game (`work/tmp/tone.py sprite day`); wrist and ankle rims healed and specks filled in `compose.py` (`rim`, `undot`). List of the first review panel gone through with `scripts/panel.py`: every clip starts exactly in the stand (`put` in `clips.py`), Walk2 swing foot lifted 31 mm (`clear`), Jog and Sprint swing evened (`even`), Death without anything under the floor, elbows, webbing and knees of the dead on the ground. `work/clips.npz` = `work/frozen/clips.npz` (before: `work/tmp/clips_before_toe.npz`).
LAST ORDER of the lead (28 Dec, after STOP B; mesh, UVs, triangles frozen; far levels later): 1 face: no hair brows, bony ridge light on top and dark below, sockets blue-grey to near black, pale pouch, small dark orange-red iris, no white eyeball, still two red points at 5 m and in the tomb (else weak emissive on the iris only); 2 mouth inside near black, lips skin-coloured, fangs whiter; 3 no brown spots, no red scratches on head, neck, arms, hands, veins half as strong; 4 purple and green trousers to the sprite's value in game, red stays; 5 Sprint one-frame jerk of webbing and hem out, Hit webbing one dying swing; 6 webbing root in vest (Death), trousers in leg (Death, Sprint) if possible; 7 Sprint stride 3.064 in the rows, gate passes with candidate rows. Neck, belt, dead left elbow stay. Then all gates, pictures (face 1 m day and tomb, day beside sprite and installed, tomb, Sprint and Hit webbing), `ready/` like `../mm6_ske_opus/ready`, report 25 lines.
All points of the last order are in (states before them: `work/tmp/*before*`): paint = `scripts/face.py` + `compose.py`, settings `clean`, `face`, `eye`, `skin_life` in `paint_tune.json`; iris emission = `m468_head_emissive.png`, factor .32, bloom off (`export.py`); clips = `hang.py` `steady`, `clip_gaits.py` `push`; weights = `scripts/weights_fix.py` .5 1 0 (left knee, webbing root; the right knee opened a gap and stays old). `scripts/facepv.py` shows the head in seconds. `run_extra.sh` repaired: `cloth_check.py` reads a clay GLB written from the same clips; it had crashed on the painted one, the cloth numbers of the STOP B report came from an earlier clay GLB. `run_gates.sh` judges with the candidate rows.
`ready/` written by `scripts/ready.sh` (model, row patch, checksums). Run it again after any change of the GLB.
(old) PAUSED 28 Dec 01:05 (usage limit, order of the lead). Final model = `export/mm8_m468.glb` = `ready/mm8_m468.glb`, sha256 dadbbcfc...; nothing half written.
Measured on this file: wax ok (55 / 52 mm), toe_drag ok in all three gaits, panel.py (`work/logs/panel.txt`), ready patch applies. NOT yet read for this file: `work/logs/rg.txt`, `re.txt` (the same mesh, clips and weights passed at 00:42: stride ok with the candidate rows, 323 see-through rays; only paint grain and iris emission .22 -> .32 changed since).
Already queued before the pause and left to finish by themselves: `work/tmp/runs5.sh` (fight, corpse, back; log `work/logs/ig4.txt`), `work/tmp/final1.sh` (gates), `stop_b.sh` (face). They write only into this project.
Next: 1 read rg.txt, re.txt, cloth.txt. 2 look at the new pictures, none of the final file seen in the game yet: `review/ingame/{face,facedark,day,dark,fight,corpse,back}`, `review/stopB/{face,legs,sprint_web,hit_web}.png`; `work/tmp/eyes.py` = eyes by distance, `tone.py sprite day`; rebuild `sprite_new_installed.png` with `side.py`. 3 judge whether the skin grain is too speckled (`skin_life.grain` .15, head .125; wax limit leaves a little room); after a change paint.sh, ready.sh, gates again. 4 delete `work/private_game` and `work/cand` by full path. 5 report, at most 25 lines, own faults first (also: the cloth numbers at STOP B came from an earlier clay GLB, cloth_check had crashed). Overlaps left: trousers in the right leg behind the knee 47 mm Death, 28 mm Sprint; webbing root 14 mm Death.

STOP B reached 28 Dec 00:30, nothing running, waiting for the lead. Final model `export/mm8_m468.glb`, rows `export/actors_rows.yml`. Pictures: `review/stopB/`, `review/ingame/{day,dark,face,back,fight,corpse}`, `review/claude/compare_*.png`. Gates: `work/logs/rg.txt`, `re.txt`, `check.txt`, `cloth.txt`; `scripts/panel.py`, `scripts/wax_probe.py`.
The private game copy and the cooked candidate are deleted; `scripts/private_game.sh` and `scripts/candidate.sh` make them again.
Open: Sprint stride 3.064 in actors.yml at install; far levels (`work/lod/far_*.glb`) are a preview, LOD1 has holes in the trousers, LOD2 and LOD3 are unusable (colour from the wrong charts, LOD3 without a head form); brown spots on the skull and scratches on the arms are in the paint, not in the sprite.

What follows was written at the pause:

**PAUSED 27 Dec 14:00 by order of the user (all work stopped, to be resumed). No job runs, no private game copy exists, nothing outside this folder was written.**

Done and current:
- The five shape changes are built, rigged, animated, looked at: 11,866 triangles. Grey body `export/mm8_m468_grey.glb` (= `export/clay.glb`), pictures `review/stopA/6_1_body.png` to `6_6_attack.png`. Gates after it in `work/logs/gates.txt`: only the Sprint stride fails (old value in `actors.yml`).
- `work/frozen/`: rig, clips, garments, parts, tufts, skin, `skinlid.npz` (skin with lids for the bake), `geo_Head.npz` (13:44, use 76 %), `geo_Body.npz` (13:59, use 70 %; the second layout, the first is `work/tmp/geo_Body_v1.npz`). FROZEN from here on; no change to `low.py` or `uv.py` any more.
- Head: `work/Head_normal.png` (repaired by `clean_normal.py`, raw one kept), `Head_ao.png`, `Head_flat.png`, `Head_mat.npz`, and the four pictures for the painter `work/repaint/face_*.png` (narrow lips, 13:59).
- Paint scripts adapted from `mm6_natm_opus/scripts`; run so far: `uv.py`, `skinlid.py`, `bake.py`, `matcol.py`, `clean_normal.py` and `repaint_views.py` for the Head, `bind.py`. Never run yet: `bake_join.py`, Body in `matcol.py`/`repaint_views.py`, `codex_repaint.sh`, `codex_all.sh`, `project.py`, `merge.py`, `compose.py` (`paint_tune.json`), `export.py`, `tview.py`/`tv.sh`, `stop_b.sh`, `candidate.sh`, `private_game.sh`, `ingame.py`. Brief for the painter: `references_repaint/CODEX_BRIEF.md`. No picture painted yet.

Half done or stale: `work/frozen/tuftuv.npz` (13:48) belongs to the first body layout: run `scripts/tuftuv.py` again first. Body is not baked.

Next, in this order (`P` = this folder, `V` = `../claude_shared/gltf_venv/bin/python -W ignore`):
1. `$V $P/scripts/tuftuv.py`; then `bash $P/work/tmp/bakeB.sh > $P/work/logs/bakeB.txt 2>&1` (two shards, AO, join; about 10 min); `$V $P/scripts/clean_normal.py Body`; `$V $P/scripts/matcol.py Body`.
2. `bash $P/bl 6 repaint_views.py trunk arms hands legs feet vest trousers belt webL webR` (one job per few sets), look at every picture, above all ribs, breast, belly, shoulder blades (change 5 of the lead).
3. `bash $P/scripts/codex_all.sh face trunk arms hands legs feet vest trousers belt webL webR`, look at every painted picture at full size.
4. `project.py`, `merge.py Head`, `merge.py Body`, `compose.py`, `export.py $P/export/mm8_m468.glb` + `claude_shared/region_variants.py` with `work/maps/ramps.json`, then `stop_b.sh`.
5. Gates, `wax_probe.py` (from `mm7_m470_astra/scripts`), head from 1 m, quick far levels, game pictures by day and in a dungeon (`private_game.sh`, delete the copy after use), `SET=leadg opus_wave/compare_viewer.sh mm8_m468`, STOP B report.
Notes: skin target in `paint_tune.json` [134,152,167] is probably too dark, start near [158,176,190]; `iris_mm` 8.4 probably too big, try 7.2; `even` of the skin .55 may wash out the dirt of knees and feet, try .35. Tier colours were measured from palettes 469 to 471 (`work/tmp/pal.py`). `see_through.py` finds 1,246 holes in 6.6 million rays, mostly dropped skin seen from below through the right slit. **Open:** median density of the body is 973 px/m, below the limit of 1,000 of `LEADG_NOTES.md` (skin, vest, webbing 990 to 1,150; trousers and lower legs 890). Accept it or lay the body out once more BEFORE the bake; `geo_Body.npz` must then be moved away first.

State 2026-12-27: STOP A accepted with changes (`../opus_wave/lead_messages/mm8_m468.md`, last section). The rebuild of 26 Dec 17:33 had ended cleanly.
Order of the lead: the five changes before the UV freeze (vest edges, head outline and jaw, trousers, webbing opens with raised arms, ribs from the bake), then UVs, bake, paint, STOP B. Paint chain: adapted from `mm6_natm_opus/scripts` (same family of scripts).
Not started: LODs, reduction, `ready/`, install (after the panel).
Rules: nothing into `assets_dev` or `assets_source`; `work/film/lead/` and `review/lead_*` belong to the lead.

## Go on from here
1. Everything is rebuilt with `scripts/run_all.sh SGM` through `opus_wave/wave_heavy.sh g 8` (see README). `work/tmp/` holds only try-outs and old patches.
2. Do not read a board before the run has ended; the pictures are from the run before.
3. Knobs: `tune.json` (body), `headfit.py` (head landmarks), `garments.py` (cloth), `budget.json` (triangles), `pose.json` (Standing), `clip_*.py` (targets of the hands), `hang.py` (springs).

## For the install (lead)
Attack impact .5 s, cast release .6 s, strides Walk2 1.738, Jog 3.228, Sprint 3.064. The stride gate fails for Sprint until `actors.yml` gets the new value (binding 4.108 is the old clip).

## Attack, the eight questions of REVIEW_PANEL 2A
1. Reads as a blow at the player within .5 s: yes, the claw comes from high outside and is the biggest thing on the screen at the hit.
2. Wind-up: hips and chest turn 21 and 33 degrees to his right, hand behind and above the head at .30 s; reversal takes two frames.
3. Path: one arc from high right to low left; at the hit the middle claw is .97 m ahead, 1.25 m high, .15 m to his left. The three traced views are in `4c_blow_traced.png`.
4. Leading edge: claws first, palm turning in; no roll of the wrist before the hit.
5. Grip: unarmed.
6. Order: hips and chest peak at .47, upper arm, forearm and claw at .50; claw speed 14 m/s at .47 and .50; it runs on to .67 and comes home without a jump; both feet stay where they are.
7. Arm to head at least 16 cm; free elbow at most 5 mm above its shoulder.
8. Hand opens in the wind-up, half closes to claws at the hit, opens again.
Donor audition: six clips on this body, `4d_attack_audition.png`; the first row was taken (only one with a wind-up over the head and one clear rake). The others: two blows, a low sweep, too deep a bow, or a sideways lean in the wind-up.
