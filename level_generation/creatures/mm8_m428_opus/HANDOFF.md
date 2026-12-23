# Handoff: MM8 dark elf woman `mm8_m428` (installed, 2026-12-23)

Contract: `../opus_wave/BRIEF.md` and `../opus_wave/ASTRA_TIPS.md` (binding; the tips win). `README.md` here explains shape, donors and scripts. P = this folder.

## Reduced levels: installed 2026-12-23 at 18:58 (lead's order)

- Installed now: `work/reduce/cand/final/mm8_m428.glb` (sha256 a1967973...) and `mm8_m428_dagger_opus.glb`, made by `scripts/reduce/final.sh`; numbers, commands and backup in the last section of `README.md`. The scripts below alone bring the heavier levels back. LOD0 and the clips are unchanged.

## State

- **Installed 2026-12-23** after the lead's short list at STOP B; waiting for the user's look. Nothing left to do unless the user or the lead asks.
- Installed: `mm8_m428.glb`, `mm8_m428_dagger_opus.glb` (byte copy of the dark elf man's finished dagger), three rows in MM8's `actors.yml`. `mm8_m424_dagger.glb` was not touched.
- Ears on LOD2 and LOD3 added and installed again (2026-12-23 08:03, `scripts/far_ears.py`); the install before that is in `work/before_install_2/`.
- Backup and undo: `work/before_install/`, `scripts/restore.py`. The installed set (export, rig, clips, maps, scripts) is saved in `work/good_installed/`.
- Geometry and UVs stay as they are: never run `low.py`, `uv.py` or `rebuild.sh` again. `rig_mesh.py` may run for weights only; afterwards `cuff_normals.py`, `close_waist.py` and `close_slit.py` again, because they patch its output.
- Short list done: skirt line closed on every LOD, skirt layers together on LOD1 to LOD3, belt and band nicks, LOD3 chin, hair slits 25 % lighter in the darkest part.

## Files

| What | Source of truth |
| --- | --- |
| Shape (frozen) | `work/frozen/` (low.blend, high.blend, geo and uv files, body bake, scripts of that moment) |
| UVs | `scripts/uv.py <Head|Body>` -> `work/geo_<set>.npz`; the face is one chart (`face_chart`) |
| Bake | `scripts/bake.py <Head|Body> [ao]` -> `work/<set>_{normal,id,ao}.png`; `scripts/brass.py` -> `work/Body_brass.png` (eyelets) |
| Paint | `scripts/repaint_views.py` -> `work/repaint/`; `scripts/codex_repaint.sh <set>` with `references_repaint/CODEX_BRIEF.md` -> `references_repaint/<set>_<view>.png` |
| Maps | `scripts/project.py`, `merge_paint.py`, `compose.py` (`tune.json` "paint") -> `work/maps/`; `scripts/build.sh [merge|compose]` makes `work/lod0.glb` |
| Rig, clips | `scripts/rig_mesh.py` -> `work/rig.npz`; `scripts/clips.py` -> `work/clips.npz` |
| LODs | `scripts/lods.sh`: `lod1.py`, `lod1_lining.py`, `build_far.py`, `transfer_far.py`, `far_chin.py`, `far_sink.py` -> `export/mm8_m428.glb` |
| Game | `scripts/candidate.sh`, `scripts/shoot.sh`, `scripts/ingame.py`, `scripts/bind.py` (rows for `actors.yml`) |

- `scripts/who.py <out> <clip> <frame> az,el joint:x,y,z size`: every part in its own colour, seconds, no Blender. Best way to find out what a strip or hole is.

## How to run

- Paint changed: `scripts/build.sh merge` (new projections or merge rules) or `compose` (grade only, 1 to 2 min), then `scripts/final_b.sh <name>` (LODs, game, all gates; about 15 min), then `game_sheet.py <name>`.
- Never write `work/rig.npz` or `work/geo_*.npz` while one of these runs.
- Quick look without the game: `glbview.py` (final GLB, any LOD and clip), `far_view.sh` (both far LODs), `tview.py` (work files).
- The steps below belong to the shape before the freeze and stay for reference.

Blender headless through `scripts/bl.sh` (server first, then `heavy3.sh` here); Python: `../claude_shared/gltf_venv/bin/python`; TMPDIR is set by the scripts to `work/tmp`.
1. `scripts/rebuild.sh [body] [skirt] [sleeve] [dress] [hair]`: named parts, game mesh, rig. Only the game mesh: `bl.sh low.py`, then `bl.sh rig_mesh.py` (1 min).
2. `scripts/anim.sh [clip ...]`: clips, `gate.py` on the real mesh, strips `review/s_*.png` (4 to 7 min for all).
3. `scripts/final2.sh none`: STOP A pictures, gait gate, look_check, `see.py`, `see_through.py` (about 6 min; `none` = clips stay).
4. `<venv python> ../opus_wave/check_glb.py work/clay.glb` (seconds; run it after `final2.sh`, which exports the GLB).
5. `scripts/second_look.sh`: the four sheets in `review/second_look/` (1 to 2 min).
- All of 2 to 5 in one go: `work/run_gates.sh` (10 to 15 min; logs `work/logs/{sl,an,f2,check_glb}.txt`). Mesh only with close-ups: `work/shape3.sh [hair]` (3 min).
- `scripts/stretch.py` (venv python): longest visible edges against rest and foot movement. `scripts/silhouette.sh`: `review/silhouette.png`.
- `work/redo.sh`: every report picture again, only those older than the clips.
- Close-ups: `bl.sh shot.py work/low.blend <out> views=back,-150/0 at=x,y,z size=.22` and `bl.sh strip.py <out> <clip> <n> f=a,b rows=ut,uf,vt,vf cell=460` (absolute paths).

## History: the lead's review after STOP A (quoted)

Accepted: "clip choice, the low thrust, the skirt in walk, run and death, dagger hand, body and bodice, 11,835 triangles (do not cut; stay under 12,000)."

1. "Face, the most important one. She was picked because of her "flat face", and in clay she now reads as a gaunt man. Compare with the head master in the same view: fuller lips with a real upper-lip bow, softer and narrower jaw and chin, fuller cheeks below the cheekbones (remove the hard diagonal crease under the eye), narrower nose bridge and tip, larger almond eyes with upper lid thickness and a lid crease, arched brows. Give the eyes iris and pupil in the clay render, blank white eyes cannot be judged. Neck slightly slimmer." **Done**, for the lead to judge.
2. "Hair. The edge of the back hair behind the ear is torn and shows gaps (three-quarter, side and back view). This is geometry, bake and paint will not hide it: make it one clean closed edge that overlaps the side lock. The fringe ends in equal saw teeth: vary length and width, with a few finer strands. The side locks are flat boards from the side: give them some thickness and a taper." **Done.**
3. "Sleeves. The puffs are smooth balloons with visible corners. Put the main gathers into the geometry of the detailed mesh, running from the green band to the cuff, and round the outline of the game mesh. The green bands are tyres: make them thinner cloth with a folded edge as in the master. The ruffle at the cuff needs even waves, not torn points." **Done**; the ruffle of the game mesh is still a little angular.
4. "Hem. The underskirt should show the soft waves of the master at its lower edge; now it is almost a cone." **Done** (game mesh somewhat angular, 504 triangles).
5. "Motion leftovers, in parallel: hair ends 37-45 mm inside body or sleeves (attack, hit, death), the 36 degree hand step in the hit, the underskirt 32 mm through the overskirt in the death." **Partly**: hand 32 degrees, underskirt no longer reported; hair see the numbers.
- "Binding: use the new Attack clip for attack_melee with your blow at frame 17; attack_ranged the same. [...] Replace the comment in the row, and list the change under "For the lead: regression case"." **Open** until the install; listed in the README.
- "Second look: one sheet with head master beside clay in the same four views, sleeves close up from two sides, hem from the front and side, and the redrawn turnaround." **Done**, sheets in `review/second_look/`.
- "Take what the face and hair need from eyelets, lacing and flounces." Done: the eyelets are only in the detailed mesh and must come through the bake.

The lead's second message (from three Astra reviews):
1. "The stare is her main fault, on the detailed head as well. Build the lids and lips as loops as in mm7_m342_astra/scripts/portrait.py:4-189 (result: mm7_m342_astra/review/s2c/head_clay.png): upper lid over part of the iris, relaxed lower lid, thickness tapering to the corners." **Done.**
2. "The fringe takes 498 of 1,693 hair triangles and still reads as a row of points: three or four overlapping masses, interrupted over one eyebrow, side locks curving away from the cheeks. The 108 eyelet triangles can go into the bake." **Done** (gap over her left brow).
3. "Skirt: the opening is narrow and almost straight; let more of the underskirt show toward the hem, as in the master. Method: mm7_m342_astra/scripts/skirt.py:7-85." **Done.**
4. "Attack: show a little of the blade's flat before and after the thrust, it points straight at the viewer. Check bodice lacing and slit in Death." **Done**; lacing and slit hold.

Earlier decisions of the lead: "do not build one [dagger], the dark elf man's agent makes a new shared one [...] bind the new one before STOP B. After binding it, run your blade clearance and see-through checks again, because the blade is longer." It is `../mm8_m424_opus/export/mm8_m424_dagger_opus.glb`; `gate.py` and `strip.py` already use it. "Tones: follow her own sprite. Her skin is a little lighter and warmer than his, her hair a warm white, his a cool silver grey."

Numbers of the second look of STOP A (00:53 to 01:08; the numbers of STOP B are in `README.md`):
- Dagger and both hands touch nothing in any clip. Gait gate PASSED, strides 0.9753 / 1.5465. `check_glb.py`: no FAIL (LOOK: 2 loose fragments of 1 to 3 triangles). 11,875 triangles: only 125 left under the limit of 12,000 (tip 7 wants about 200).
- Hair in body: Walk2 9 mm (2 frames), Running 27 (3), Attack 40 (frame 3, tip of the left side lock), Hit 30, Fidget 18, Death 40 (frame 25). Hair in sleeves: Death 52 (frames 5 to 10).
- Leg outside the skirt 7 mm in Walk2 (28), 6 mm in Running (11), one frame each. Scabbard in dress, Death 16 mm (15 frames). Left hand at most 32 degrees a frame (Hit).
- Under the floor: Death overskirt 8 mm (1 frame), back hair 11 mm (3 frames); Attack clean.
- `see_through.py`: 1,118 of 4,026,804 rays (before: 1,172); largest B_Pelvis 337 (rest .09/.09/1.10), B_Spine1 179. `see.py`: 901 of 2,303,258 (before: 1,115). The waist was looked at in `review/z_waist.png`: no hole in normal views.
- `stretch.py`: soles still in Standing, Hit, Fidget; Attack right foot 6 mm. Edges over 2.5 times rest: Death Sleeve.L 5.8 (inner elbow, 23 edges), Underskirt 3.9, Sleeve.R 3.1; Attack Hair_back and Underskirt 3.5, Overskirt 2.6; Hit Sleeve.L 3.0, Skin 2.7; Fidget Sleeve.R 2.9.

Flaws still seen: Death 9 to 16 a thin light strip (chemise) beside the buckle above the belt; Death 13 to 20 small dark slits at the bodice edge in her left armpit; Death 9 to 12 and Attack 18 to 21 a little nape skin through the ragged side edge of the back hair; blunt or notched ends of the back locks; ruffle and hem slightly angular; side locks narrower than in the master; from the front the dagger points at the viewer in Standing and Walk2 and is hard to see at 96 px; detailed mesh: a sleeve speck on the right arm band and a few bodice specks in the back hair (bake part by part).

Astra tips still open: 5 (edges above, folds not repaired) and everything about UVs, paint, LODs and the game (15 to 21). Tip 6 done (`review/silhouette.png`), tip 8: blow 0.57 s against 0.50 s native = 1.13, fine.

## Next steps

0. Before any new picture and after any install by anyone: `python3 ../opus_wave/cooked_check.py` (a full model cook of another session can put an old model back). If `mm8_m428` is STALE: `tools/install_model.py` again, then check again.
   Last clean: 2026-12-23, at the end of the ear install.

1. Only on request: the open flaws below the numbers in the report (coarse weave, cuffs inside, LOD1 bands dark at the lower rim).

## Traps

- A sliver triangle turns over when she moves, and then `clips.py` and `gate.py` push or count the hair the wrong way (nape, 2026-12-23: 50 mm of "hair in body" that was a real push into the bodice). `low.py` merges the nape's short edges and `clips.py` skips slivers; look for it first when the hair numbers jump.
- Skin under the bodice must have the bodice's weights by height (`rig_mesh.py`), otherwise the bust or the back comes through in Death and Hit.
- The sleeve under the arm band is drawn 16 mm in (`under_band`). Copying the band's weights instead made horns at the armpit.
- A render can crash when the PC is full and leaves the old picture: check the file times.
- Side locks: pushing them fully clear of the shoulder folded one across her mouth in Attack; now the push fades out for deep contacts, so the tip rests in the shoulder (the 43 mm). Do not "fix" the number that way again.
- `gate.py` counts hair against outer cloth only; the linings gave false alarms.
- Skin above the ear wears the hair material in the game mesh, bare skin in the detailed one: paint it as hair.
- `rebuild.sh` runs `body.py` with LOCAL=1; it also works on the server. `shot.py` needs `-90/0`, not `-90`.
- Pictures can be older than the mesh while a run is going: check the times.
- The donor's wrist is never copied; `wield` solves the dagger hand. Linings are separate `*_in` faces because the game draws front faces only.

## Binding (installed)

Three rows in `assets_dev/worlds/mm8/models/actors.yml` (Dark Elf Pesant Female A/B/C, skins `m428_a/b/c`; about line 1142). Changes: `run: Running`, `stride_length: 0.9753`, `run_stride_length: 1.5465`, `attack_melee: Attack`, `attack_ranged: Attack` (blow frame 17, 0.57 s), new comment there, attachment = the new dagger, scale about 111 (check against the sprite height). Tip 20 checked: no other world, layer or test names the model, only these three rows (lines 1155, 1183, 1211 today).
Meshy credits used: 0 of 60. Codex: 5 body masters (`references_hd/`) and 4 head masters (`references_head/`), none missing.

## Pictures (STOP B, all in `review/stop_b/`)

Installed files: `review/installed_old_new.png`; ears on LOD1 to LOD3: `review/lod_ears_before_after.png`; forced LODs of the installed file: `review/installed_lod_heads.png`, `review/installed_lod_body.png`; bent poses (export file, not the game): `review/layers.png`.
`turnaround`, `heads` (all tiers), `hands`, `head_turns`, `attack`, `attack_head`, `attack_paths`, `death`, `weak` (red = weak texels), from the game: `compare` (installed, new, mm7_m406), `near`, `look`, `fight`, `lod_heads` and `lod_body` (LOD0 to 3 forced).
Earlier stops: `review/second_look/`, `review/stop_a/`.
