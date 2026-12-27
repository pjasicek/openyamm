# Handoff mm7_m174_opus

Run Blender steps with `bash scripts/any.sh bash scripts/steps.sh "a.py | b.py"` (the bench server first, else a local heavy slot; `HERE=1` stays local). Plain Python: `../claude_shared/gltf_venv/bin/python`.

| step | script | writes (work/) |
|---|---|---|
| body | body.py (sizes in shape.json), dump_body.py | body.blend, body_joints.json, body_pic.npz, body.npz |
| dress, collar, cord, front cloth, shoes | garments.py | high_/low_garments.npz |
| mask, rays, cap, strap, skin, eyes | headgear.py | high_/low_headgear.npz |
| arms, cuffs | arms.py | high_/low_arms.npz |
| mantle (plain Python) | mantle.py | high_/low_mantle.npz |
| mesh and body joints | rig_base.py | base.npz (58 body joints, provisional cloth pose) |
| donors (names in work/donor_clips.json, not in git) | donor.py | donor_CASTER.npz, donor_WALKER.npz |
| body clips | clips.py (with acts.py) | body_clips.npz |
| cloth solved offline | sim.py [clip], cloth.c | cloth_<clip>.npy |
| cloth gets joints | ssdr.py | rig.npz, clips.npz (109 joints, at most 4 influences) |
| contacts cleared on the skinned mesh | fixup.py (contact.py) | clips.npz |
| tests | gate.py (contacts, every frame), mantle_gate.py final (length, area and folds of the mantle halves), look_gate.py (head turn), look_limits.py yaw:pitch ... (which limits are clean), knee_gate.py (knee over foot), traj.py, palm.py (hand at the blow), flicker.py, holes.py (open edges) | - |
| plain GLB and shared checks | export_plain.py, verify_glb.py, checks.sh (gait gates, check_glb, see_through, look_check) | export/mm7_m174_plain.glb, work/logs |
| STOP A pictures | review.sh (film.py, sheets.py, victim.py, looks.py; old_attack.py = the clip in the game today) | review/a_*.png |
| UVs, frozen 2026-12-24 | freeze.sh, uv.py | work/frozen (rig, clips, geo_Body, geo_Head, high_*, sums.txt) |
| **new cloth motion on the frozen model** (since 2026-12-25) | cloth_round.sh: sim.py with skirt.py, refit.py, fixup.py, put_clips.py, refresh_frozen.py, all tests, strips.py | work/r4 (solved cloth), work/clips.npz, export; copy to ready/ by hand |
| its tests | cloth_trace.py (speed, turning back, dress bend), hold_trace.py, arm_axis.py (arm's own line through the mantle), flips.py (pleats turned over); before = `RIG=user1/rig_before`, `clips=user1/clips_before` | - |
| a later clip round | round.sh, then refresh_frozen.py (refuses if a vertex or triangle changed) | work/frozen/rig.npz, clips.npz |
| bakes | bakes.sh, bake_front.sh (bake.py, bake_join.py, clean_normal.py) | work/{Body,Head}_{normal,ao,id}.png |
| materials and exact lines | matcol.py, lines.py | work/{Body,Head}_mat.npz, Body_lines.npz |
| renders for the painter | sets.py, repaint_views.py | work/repaint/<set>_<view>.png |
| Codex paintings | codex_repaint.sh <set>, codex_all.sh (brief: references_repaint/CODEX_BRIEF.md) | references_repaint/<set>_<view>.png |
| paint to maps to LOD0 | paint.sh [project, merge or compose]: project.py, merge.py, compose.py with tune.json, export.py | work/maps, work/lod0.glb |
| LODs and shadows | reduce/levels.sh (settings), reduce/build.sh, lods.py, gridparts.py; reduce/finish.sh (second clip names); lods.py on its own builds the heavy levels | work/reduce, export/mm7_m174.glb |
| candidate | candidate.sh, bind.py, add_effect.py with sun_crown.yml (glow of the rays) | work/cand/cooked (never assets_dev) |
| textured pictures | tv.sh, tview.py, stop_b.sh | review/stopb |
| in the game | private_game.sh, ingame.py --cand, stop_b_game.sh | review/ingame, review/stopb/game_* |
| LOD texture transfer | transfer_own.py (called by lods.py; own copy, reads work/lod/labels.npz) | work/lod/bake |
| maps, LODs and candidate in one go | all.sh [compose or merge] [LOD level ...] | export, work/cand/cooked |
| viewer | make_viewer.py (needs work/tmp/a.yml from bind.py), viewer_check.sh (pictures and shared check) | viewer_cand/ (serve the repository on port 8912) |
| gates on the final GLB | final_gates.sh | work/logs/fin_* |
| films | film.py (final), preview.py (solved cloth before joints) | work/tmp |
| pictures | pic.py, look1.sh, look2.sh (head), cmp.py (beside the sprite, same scale) | work/tmp |

`interp.py` replaces scipy, which Blender on the second machine does not have.

After a change of shape or clips: `bash scripts/round.sh` (rig_base, clips, sim, ssdr, fixup, gate; 70 to 130 s), then look_gate.py, checks.sh, review.sh.

## Rules learnt here
- **round.sh runs ssdr.py, which makes new weights: never on the frozen model.** Use cloth_round.sh; refit.py keeps the weights and only fits the joints' motion (Running needs the strongest shape term, else a pleat turns over and shows the lining).
- Dress and front cloth in the clips are no simulation but a smooth field pushed out by the legs (skirt.py); only Standing and the fall of Death are solved. The solved mantle is afterwards smoothed over the whole clip in turns with its lengths and contacts (`settle()` in sim.py): no speeds, so nothing can shake.
- Attack: the right half's way back is led from the drape at the blow to the stand (`way_back()`); a free solve throws the flap over the falling arm. Never switch off the forearm's contact: the arm then comes out through the middle of the cloth and gate.py does not notice, arm_axis.py does.
- Corrections in fixup.py must be smooth in time only (SM 1.6); half raw ones made the cloth tremble.
- Open edges (arm holes, neck line, mask, eye slits, collar, mantle top, arm ends) are closed by the part `Band`, made in rig_base.py. It must stay a part of its own: as triangles of the bodice it pushed the cloth about.
- Attack, Cast, Hit and Fidget turn each knee over its foot (`Clip.knees()` in clips.py), because the own hip keys would swing them sideways.
- Death: the lying pose is solved for itself and the cloth eases into it between frames 28 and 37 (`death()` in fixup.py).

- Death: the head falls back 28 degrees over the stiff collar that props his shoulders (`acts.py`); without it the head floats 10 cm above the floor.
- The foot of neck and cap is drawn in to the collar (`rig_base.py`), else it crosses the collar when the head turns 40 degrees.
- A stiffer mantle flips over the raised arm: keep `HOLD` .45 and the opening at 1.32. The front cloth follows the pleats under it in Death.

- Raised arms: points on the arm's axis lift their own mantle half along its outward normal (`arm_axes()` in sim.py, `ax` in cloth.c); pierce.py counts what is left. In Attack the mantle also gives way to the mask turned to the
  limits of the look (`head_turned()`), because the game may turn the head at the blow.
- Mantle waves and dress stripes: colour from the exact line function (lines.py), only the thread grain comes from the painting, whose lines sit a pixel or two beside the baked grooves.
- Gold: the hue follows from the brightness (`metal()` in compose.py), because the painted views tint the backs of the rays blue.
- The lining of the dress is as red as the dress above the hem: in Dead some pleats fold over and show it.
- look_gate.py does not count mask edges through the mantle; work/lkall.py does.

Never run a script that lies in another project: read it, copy it here, change its paths, then run it.

- The texture transfer for LOD2 and LOD3 took lining texels for the outside of the dress (they join at the hem): brown slits. transfer_own.py stays on the same part and side.
- Clip pictures in the game: the numbers of the summoned actors differ from run to run, so ingame.py plays the clip on 50 to 300; spawning and holding must be one console step, else a body walks off.
- Dress at LOD1: a lining reduced on its own comes through the pleats, so lods.py reduces the outside only and gives it an exact turned copy below .46 m as lining.
- LOD2 and LOD3: a general collapse tears pleats, cuffs and mantle waves. gridparts.py builds dress, lining, cuffs (both) and the mantle (LOD3) from the frozen mesh's own grids; only the rest is collapsed, with the hands and wrists weighted up.
  transfer_own.py reads LOD0 at the same grid place, so stripes run on; `waves()` paints LOD3's mantle lines twice as wide.
- LOD1 to LOD3 of the game are the light ones ("Triangle reduction"); `work/lod/` holds the heavy ones of 24 December. `work/lod_stopb/` holds the levels and export of STOP B; `work/samecheck.py <a.glb> <b.glb>` compares meshes and clips.
- The "tan wedge" beside the collar was baked shadow on six mantle triangles; compose.py lifts it above z 1.44.
- Chrome refuses a temporary folder with a long path (socket path under 108 characters), so `work/tmp` is too long: `viewer_check.sh <short folder>`.
- The viewer's old model is the source file of the installed one (`work/old_model/source`), because the installed file has cooked textures that a browser cannot read.

## Next
**INSTALLED 25 December 2026** (lead D, allowed by the user). Nothing runs, nothing is open; leftovers, installed files and the way back: README.md.
After a further change: `bash scripts/all.sh compose` (light levels as they are; `all.sh compose LOD1` collapses that level again), or `cloth_round.sh` for new cloth motion; both end with `reduce/finish.sh`. Then `final_gates.sh`, a new private copy and films, `make_viewer.py`, `viewer_check.sh`; `export/mm7_m174.glb` to `ready/`, sha256 into README.md, install by the lead.
The new `all.sh` and `cloth_round.sh` were tested step by step (each step gave the installed file's data again), not as one run with the bake or the cloth solve. `bind.py` and `add_effect.py` refuse now, because rows and effect are installed; `candidate.sh` then takes the installed ones, `make_viewer.py` needs `work/tmp/a.yml` = a copy of today's `actors.yml`.

## Triangle reduction (25 December, approved and installed)

`work/reduce/mm7_m174.glb`, sha256 `80d09adb137a4046dd042f24f364102f9122d8c574a28cdce19b5ab96f455685`, is the light model without the second clip names; `reduce/finish.sh` makes the installed file from it (sha256 `f1536f3548345dad36da296b65486c29a7a9260595c38e4e50b6294ce5b797ff`, tested: identical). Triangles 11,732 / 3,484 / 1,594 / 883, shadows 1,199 / 1,000 / 599 / 349. LOD0, clips, skeleton, sockets, boxes and variants are those of the file before (`same.py`). Pictures: `review/reduce/`.

- **Keep `work/reduce/all/*.npz` (triangle lists), `lod0_src.glb`, `mm7_m174.glb` and `work/lod/` (`LOD_KEEP` reads the old triangles of head, collar and shoes there).**
- `work/private_game`, the films and the trial folders are deleted (25 December). For new films make the copy again as `../opus_wave/REDUCTION_BATCH4.md` says ("Private game copy": hard links to `assets_dev`, never write into an existing file there); `scripts/reduce/film.py` only reads there, candidates come in through `work/reduce/mount/`.
- The model before the reduction: `work/before_reduce/`.
- **How the lighter levels are built:** all settings are in `scripts/reduce/levels.sh`. `source` it, then `CAP_GB=16 LOD_WORKERS=4 scripts/reduce/build.sh <tag> LOD1 LOD2 LOD3 S0 S1 S2 S3` -> `work/reduce/<tag>/mm7_m174.glb` (`work/reduce/all.sh` does this and the comparison `same.py`). 8 GB is too little for the bake of two levels. LOD0, clips and textures come from `work/reduce/lod0_src.glb` (= LOD0 of `ready/` with its clips). `scripts/lods.py` without these settings builds the heavy levels of 24 December again.
- What the settings do: LOD1 collapses only the outer cloth of the mantle and makes lining and edge from it (`LOD_TWIN`; sheets collapsed one by one came through each other); skirt and lining get more of the budget (`LOD_GAIN`, `LOD_LINED`). LOD2 and LOD3 take skirt, lining, cuffs, mantle and front panel as grids (`LOD_GRID`). Head, collar and shoes keep the old triangles (`LOD_KEEP`; the collapse left splinters of the shoes, seen on the corpse).
- Tests: `see.sh` (stills old/new), `MOTION=1` with `film.py` and `motion_sheet.py` (many frames of gaits, blow, fall), `holes.sh` (every frame of all clips), `switch_sheet.py`, `geomgate.py` and `shcmp.py` (shadows), `gates.sh` (all gates on one file). `zoom.py` runs with python3, never with bash (ImageMagick's `import` would grab the screen).
- Also in the settings: `LOD_LIT` (the dress behind the front panel keeps its weight on LOD1; it caved in there while he walks), `LOD_TIPS` (the points of the rays go back onto LOD0's tips; the collapse cut up to 11 cm off, on the old levels too), `LOD_LIKE` (LOD3 has LOD2's front ray, 15 triangles for 7: the thin one was not drawn at 88 px and the figure shrank at the switch).
- More tests: `sky_sheet.py` (`MOTION=sky`: gaits from four sides on a white ground), `skirt_dev.py` (dress of LOD1 against LOD0), `level_sheet.py` (review sheets).
- LOD0 stays at 11,732: the one attempt gave 4.2 % (5.8 % with loose limits), under the 8 % that make it worth while.
