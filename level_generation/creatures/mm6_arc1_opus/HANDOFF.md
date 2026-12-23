# Handoff: MM6 archer woman `mm6_arc1`, installed 2026-12-23

Contract: `../opus_wave/BRIEF.md`, then `../opus_wave/ASTRA_TIPS.md` (binding, wins where they differ). Lead's words: `../opus_wave/lead_messages/mm6_arc1.md`. Decisions and commands: `README.md`.

## Reduced levels: installed 2026-12-23 at 18:47 (lead's order)

- Installed now: `work/reduce/cand/final/mm6_arc1.glb` and `mm6_arc1_bow.glb`, made by `scripts/reduce/final.sh`; numbers, commands and backup in the last section of `README.md`. `close.sh` alone brings the heavier levels back. LOD0 and the clips are those of head_c5, described below.

## Now: new head (user, 2026-12-23), accepted by the lead and INSTALLED 2026-12-23 (58b28811fa2e...)
- Order: the old, simpler head was prettier. Softer face, dark arched brows, and the OLD hairstyle: smooth bob, centre parting, inverted V, no fringe, one simple shell, strands as paint and relief only. Also the head tilt of 14 degrees in Running (limit 7).
- Everything starts from `work/stateB4/` (the installed state, 285f6f7d) and can run again: `scripts/head_all.sh <out.png>` = `head_src.py` (Meshy head from the masters, 35 credits) -> `new_head.py` (face moved onto it, hair shell, plate behind the lips) -> `uv.py Head` (new UVs for the head set only) -> `head_hi.py`, `head_bake.py`, `bake.py Head ao` -> `head_paint.py` (skin from the source, hair drawn) -> `compose.py head` ("make", "lash" in `tune.json`) -> `export.py` -> `work/lod0.glb`. `head_quick.sh shape|paint|maps <out.png>` keeps the UVs.
- `head_up.py` raises the gaze in Standing, Fidget and levels the head in Running (`level()`); already in `work/clips.npz`, the clips before are `work/tmp/clips_before.npz` and `work/stateB4/clips.npz`.
- The version with a fringe and strand cards: `work/state_fringe/` (scripts only, dropped).
- Shown first: `work/stateC1/` = `review/head_c2_*`. Lead: HAIR ACCEPTED, face one softening round with the UVs kept.
- **Softening round = `head_c3`** (state `work/stateC3/`, later only mouth corners, under-eye relief and lower liner touched): `head_src.py soften()` (cheeks and under-eye fuller, jaw and chin narrower, nose tip narrower and shorter), `new_head.py` (eyes 12 % taller on the ball, slivers in the lid creases pulled in; rims stay), `compose.py face_grade()` (one even skin tone with blush, only pores stay of the source; source folds out of the relief: `keep`, `pores`, `folds`), brows, lashes, eyes in `tune.json`, finer strands in `head_paint.py`. One round: `scripts/head_try.sh shape|paint|maps <name>`; picture that decides: `review/<name>_game.png`.
- LOD1-3 are built from it (`fartest.sh`, `close.sh`; LOD3: hair 190, face 290 triangles, the rest for turned copies), `lod_heads.sh <glb> <png>` shows the three heads. Head movement: `review/run_front.png`, `run_side.png` (`run_strip.py`), numbers by `work/tmp/bobc.py export/mm6_arc1.glb`.
- **Final candidate = `head_c5`** (`export/mm6_arc1.glb`, state `work/stateC5/`; pores 1.35). Pictures `review/head_c5_{game,painted,untextured,master,lods,film}.png`. Gates: see-through rays LOD0-3 70, 105, 368, 757 (installed 98, 124, 462, 1200); face detail 4.59; gait passed; check_glb no FAIL; run tilt 5. One-shots differ from the installed ones only at neck, head and side locks, at most 1.8 degrees at the ends that meet the standing pose.
- Contacts (`gate_head.py`): hair in the right sleeve up to 23 mm, sleeve in hair 39 mm (Attack 22-25), hair hem 11 mm in the nape at rest; nothing visible. Arrows, string and bow never touch the hair.
- **Installed** with `tools/install_model.py` (model only; `actors.yml`, bow and arrow byte for byte as before). Triangles LOD0-3: 11,923 / 6,076 / 3,500 / 2,000. Backup of the model before it (285f6f7d...): `work/before_install_3/` (29 files, `BACKUP=before_install_3 backup.py verify`); going back = install that source GLB. Do not run `install.sh` or `bind_live.py` again: others have added glow_effect rows to `actors.yml`. `reinstall.sh` films into `ingame/rd_*`, which `lod_fix_before_after.png` is made of.
- After the install: validation of all worlds 1382 descriptors on 420 models, 0 refused (binary of 12:42); `cooked_check.py` 0 stale after the install and after the game run; picture of the installed model `review/installed_head_c5.png`.
- Accepted flaws: hair hem 11 mm in the nape at rest; hair and right sleeve overlap in the shot; dark wedges at the mouth corners and an uneven lip line very close up; LOD2 and LOD3 rough when forced close.

## State
- **Installed 2026-12-23** with `scripts/install.sh`: `export/mm6_arc1.glb` (first d0e4fe42..., after the arm repair 285f6f7d..., now with the new head 58b28811...) through `tools/install_model.py`, and the rows BArcher A, B, C in MM6's `actors.yml` (`bind_live.py`). Compared as parsed: only these three rows changed, no Xeen row. `mm6_arc1_bow.glb` and `mm6_arc1_arrow.glb` are byte for byte as before. 35 of 60 Meshy credits (the new head). Waiting for the user's verdict.
- Validation of all worlds: 1382 descriptors on 420 models, 0 refused. `../opus_wave/cooked_check.py`: 0 stale after the install, after the game run and at the end. If a full cook by another session makes it STALE, run `install_model.py` again.
- **Backup**: `work/before_install/` (20 files with `sha256.json`; `backup.py verify`): old source and cooked model, its 12 textures, bow and arrow, both `actors.yml`. Going back: install the old source GLB with `tools/install_model.py`, put back only the three rows.
- Pictures: `review/installed_old_new.png`, `review/installed_side_lods.png` (Attack LOD2, LOD3, Running LOD3 from the side; then the raised arm on LOD0, 2, 3), `review/b3_paint_before_after.png`, `review/b2_head.png`.
- `work/stateB1/` = STOP B, `work/stateB2/` = head rework before the last paint. `work/` is git-ignored and exists only on this disk: do not clean it.

## Last paint (`soften()` in `compose.py`, "soften" in `tune.json`)
Brow hairs lifted, skin healed, the same hairs laid flatter (inner ends 3 mm up) and thinner; frown shadow, inner wedge and outer corners lighter; lips 13 % fuller and rosier; a breath of warmth on the cheeks. `face_map.py <maps> <png> grid` shows the painted face flat with a millimetre grid.

## Repair after the install (lead, 2026-12-23): arms on LOD2 and LOD3
- One picture: `review/lod_fix_before_after.png`. Decisions in `README.md` ("Arms on LOD2 and LOD3", "Dyed cloth is grey").
- `arm_holes.py` (all 51 frames of Attack and Cast, 40 directions, both shoulders and upper arms; the two clips share the body): rays seen through LOD2 8,305 -> 865 of 2.7 M, LOD3 8,244 -> 2,829, LOD0 317.
- Brows 24 % darker, same shape: `soften.ink` 1.0 -> 1.3 in `tune.json`.
- `work/before_install_2/` = the model as first installed (sha256 d0e4fe42..., 29 files, `BACKUP=before_install_2 backup.py verify`); `work/stateB3/` = its scripts, maps and LODs. Going back: install that source GLB; `actors.yml` was not touched.

## Known, left as it is
- LOD3 up close: thin dark slivers where the leather strap passes under the shoulder cap, dark arrow quiver edge; not visible at its real size.

## Head rework (reads `work/stateB1/`, so every step can run again)
1. `head_fix.py`: fringe rim by a table, crown and sides in, hem locks out, 7 one-triangle locks (`WISP`), writes `work/rig_split.npz` and `work/geo_*.npz`. Positions only; the UVs stay, the new locks read existing hair paint.
2. `forehead.py`: paint for the freed forehead. Do **not** rerun `project_paint.py` for the hair: it needs the old positions.
3. `bl.sh "bake.py Head ao"`: AO only; the thin locks are left out as target, or they darken the hair they share paint with.
4. `head_up.py 6.5`: neck and head up in Standing, Walking, Fidget; Attack, Cast, Hit and Death take it at their ends in the standing pose. Writes `work/clips.npz`.
5. `maps.sh`, `fartest.sh b2u`, `close.sh`, `holes.sh`; `shoot.sh <name> near day grass dark`, `lodfilm.sh <name>`, `b2_sheet.py <new> <installed> <front render>`. Clearance: `bl.sh "gate_head.py"` (Blender, not `py:`).

## Files after the freeze
| What | Script | Result |
|---|---|---|
| frozen mesh, rig, UVs (**never rerun** `low.py`, `rig_mesh.py`, `split.py`, `uv.py`) | | `work/rig_split.npz`, `work/uv_*`, `work/geo_*`; copy at the freeze `work/stateB0/` |
| toe correction, already applied once | `toe_fix.py` | in `work/geo_Body.npz` |
| clips (accepted, unchanged) | `clips.py` | `work/clips.npz` |
| normals, AO | `bake.py` from `work/high_w.blend` | `work/{Body,Head}_{normal,ao}.png` |
| paint | `repaint_views.py`, `codex_repaint.sh`, `project_paint.py` | `work/repaint/` (pictures, `align.json`, `paint_*.npz`) |
| maps, mask, tier ramps | `compose.py` + `tune.json`, `export.py` (`maps.sh`) | `work/maps/`, `work/lod0.glb` |
| LOD shapes, far maps | `lods.py`, `lod_variants.py`, `far_maps.py` (`fartest.sh`) | `work/lod/lods.glb`, `baked.glb` |
| open back faces, export, candidate | `cover.py`, `candidate.sh`, `bind.py` (`close.sh`) | `export/mm6_arc1.glb`, `work/cand/cooked` |

Change a colour: `tune.json`, then `maps.sh`, `fartest.sh <tag>`, `KEEP=1 close.sh` (about 8 minutes). Change an LOD budget: `lods.py`, `fartest.sh`, `close.sh` without KEEP, then `holes.sh`.

## Numbers
- Triangles 12,000 / 6,140 / 3,500 / 2,000 with the turned copies. `check_glb.py`: no FAIL (LOOK: 40 and 8 loose pieces of 1-3 triangles).
- `see_through.py`, all nine clips: LOD0 98 of 4.46 M rays, LOD1 124, LOD2 462, LOD3 1,200 (first install: 2,751 and 2,617).
- `gait_gate.py`: PASSED with 1.35 and 2.25. `uv_gate.py`: LOD0 0.3 mm, LOD1 1.0 mm median.
- `wax.py`, fine detail (target 4.5): chest 4.59, face 4.94, cheek 5.89, forehead 1.63 (freed skin, smoother).
- `gate_head.py`: hair in body 0 in Standing, Walking, Running; Fidget 6, Hit 3, Attack 31 (as at STOP B), Death 36 lying; hair in the right sleeve 24 mm (was 34); arrows and quiver never touch the hair.
- Accepted at STOP A: soles -5 mm in Walking, right sleeve 10 mm in the hair for two frames, stretch 2.7 at the crotch, left arm short at the draw.

## Traps
- A dark patch on the skin beside the neckline was not paint: `compose.py` darkened skin under the trim like a lining (`inner`) and by AO; `chest_skin()` clears both.
- Blender welds the turned copies of `cover.py` with their originals and then shows holes or black faces that neither the file nor the game has: `view.py` moves them 1 mm first (`apart()`).
- `ingame.py`: `PlayActorClip` needs the map's actor numbers; on `oute3.odm` the first summoned is 255.
- Local Vulkan crashes since 23 Dec: `bl.sh` uses the server; look at a picture's time before trusting it.
- `mask_check.py` stops at the missing head mask after printing the body: harmless.
- Source clip names stay out of tracked files: `work/donors.txt`.
- Earlier traps about modelling (`low.py`, `hair.py`, caps, `drop.py`): `work/stateB0/HANDOFF.md`.
