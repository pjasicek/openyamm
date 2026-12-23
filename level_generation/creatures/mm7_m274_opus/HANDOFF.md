# HANDOFF: MM7 sorcerer with staff, `mm7_m274` (INSTALLED 2026-12-23, candidate c8: c7 with a calmer Jog)

Read `../opus_wave/BRIEF.md`, `../opus_wave/ASTRA_TIPS.md` (wins over the brief) and `README.md` here (decisions) first. Paths are relative to this folder.

## State
- **2026-12-23 18:40: lighter levels, shadows and staff levels INSTALLED** (two GLBs only, `actors.yml` untouched; approved by the lead). A rebuild without `scripts/reduce/make_m274.sh` brings the heavier mesh back: README, "Reduced levels".
  Backup: `work/reduce/before/`, back with `../mm7_m170_opus/scripts/reduce/install_two.sh mm7_m274 mm7_m274_staff_opus back`. Do not run an old `install.sh`, `bind_live.py` or `rows.py`: they write `actors.yml`, which holds newer changes of others.
- STOP A passed. The lead's words: "freeze the UVs and go on to the paint without another stop. Next stop is STOP B."
- Done: shape, game mesh, rig, ten clips, UVs, paint, three tiers, new staff, LOD0-3, candidate binding, game shots, gates on all LODs.
- STOP B approved, installed 2026-12-23: `mm7_m274.glb` and `mm7_m274_staff_opus.glb` through `tools/install_model.py`, the three Mage rows of mm7's `actors.yml` through
  `../opus_wave/shared.sh`. `mm7_m274_staff.glb` untouched. Waiting for the user's verdict. Nothing is half written. Meshy: 0 of 60 credits.
- **Back to the old model:** `work/before_install/` (20 files, `sha256.json`; check with `scripts/backup.py verify`): copy the files back beside their live places and rename them in, then
  `../opus_wave/shared.sh python3 scripts/bind_live.py restore`.
- **c8 (Jog only) installed 2026-12-23 09:54**, only `mm7_m274.glb`; `actors.yml` and both staffs unchanged. **Back to c7:** `work/before_install_3/`, copied back the same way as c6 below.
- **c7 (LOD1-3 rebuilt) installed 2026-12-23 06:05**, only `mm7_m274.glb`; `actors.yml` and both staffs byte-identical. **Back to c6:** `work/before_install_2/` (32 files;
  `scripts/backup.py verify before_install_2`): copy the GLBs and textures back beside their live places and rename them in. 12 cooked LOD textures of c6 lie unused in
  `assets_dev/worlds/mm7/models/textures`; the next full `tools/cook_models.py` removes them.
- **Install again:** `scripts/install.sh` binds only rows that still have the old values; after a changed export run `tools/install_model.py` alone. Then `scripts/validate.sh`,
  `work/inst.sh inst`, `scripts/old_new.py`.

## What c8 changed against c7: head movement in the Jog (`../opus_wave/HEAD_BOB.md`)
- Accepted by the lead, also the collar's edge in hair and beard. `work/bob/mm7_m274.glb` = `export/mm7_m274.glb` = installed; c7 is in `work/before_bob/` (GLB, `clips.npz`, `clips.py`, `cloth.py`).
- A new run of `lods.sh` makes other LOD meshes (they are reduced over the poses of all clips): for a change of one clip use `splice.py`.
- Cause: the chest leans forward and turns 43 degrees about the vertical, which carried the neck 6.8 % sideways; the head tilted 13 degrees on top. `Clip.steady()` in `clips.py`: every spine bone
  keeps 35 % of its line's sideways swing and still turns about itself, the head likewise. Head side 8.3 -> 2.1 %, tilt 13 -> 5; up 3.9, nod 6, feet, arm directions and staff line as before.
- Made with `ONLY=Jog scripts/clips.py`, `scripts/export.py`, `scripts/splice.py` (puts one clip into the finished GLB, all meshes, textures and other clips keep their bytes).
  Checks: `scripts/bob_line.py`, `sway.py`, `headclear.py`, `gate.py Jog`. Pictures `review/bob_front.png`, `bob_side.png`, `bob_film.gif`, `bob_ingame.png` (`bob_film.py`, `work/bobgame.sh`).
- Backup of c7: `work/before_install_3/` (check with `scripts/backup.py verify before_install_3`). Copy of the state: `work/last_good_c8/`.

## What c7 changed against c6: the dark dashes in the run
- **Cause, proven in the game** (frozen Jog .525 s and Death 1.464 s, forced LODs, `scripts/froz.py`): LOD0 clean, LOD1 torn beside the skirt's opening, LOD2 and LOD3 worse. The shared builder reduces
  each layer alone and only in the rest pose; the rows at hip and knee vanish and skirt, lining and inner robe bend apart. Picture `review/lod_fix_before_after.png`.
- `scripts/posed.py`: edge collapse whose error is summed over poses of all clips. A lining is the reduced outer cloth turned round (same vertices and weights) with its own texture part.
- LOD1 `scripts/layers1.py`: skirt, its lining and inner robe are LOD0's own triangles; cape by `posed.py`. The cape's texture is cut above the hem trim on one side: that cut is held as an edge
  (`seams`), else the hem corner reads unpainted texture. LOD2 `MID`, LOD3 `FAR`, `TWIN`, `SOFT` in `build_far.py`; `transfer_far.py` reads by part in LOD2 as well (else gold and moons on the cape's lining).
- `scripts/dash.py <glb> [LODs] [clips]` measures it (LOD0 shows cloth, the LOD shows lining, robe or a hole), `dash_map.py` draws it. Marks c6 -> c7: LOD1 Jog .46 -> .06 %, LOD2 2.3 -> .2, LOD3 3.6 -> .5;
  Death 1.5 -> .3, 4.3 -> .6, 7.9 -> 1.1. LOD0, clips, nodes and binding are byte-identical (compared).
- Order: `scripts/lods.sh` (9 min on a busy PC), `work/fin7.sh`, `work/see_all.sh`, `froz.py`, `lod_fix_picture.py`. Copy of the state: `work/last_good_c7/`; the scripts before: `work/before_layers/`.

## What c6 changed against c5
- LOD3 1,088 -> 1,798 triangles: `build_far.py` (table `FAR`), `transfer_far.py` (own part only, eye sockets kept), `unwrap_far.py` (head 256 px). LOD2 has the same triangles, its texture
  differs by .03 of 255. `work/nick.py` searches sleeve and lining budgets; `work/try3.sh <png>` makes a trial LOD3, `work/geo3.sh <png>` only its shape.
- `scripts/notch_fill.py` (run once, not again): two triangles close the left bell's trim, so LOD0 and LOD1 have 2 and 1 more.
- `ingame.py` sends console lines directly; typed ones got lost when the GPU was busy.

## What c5 changed against c4 (the state at the pause)
- **Slits, settled:** the coarse lining cut out through the cape's fold troughs (12 to 14 mm standing). Those are back faces: the game never draws them (`review/ingame/c4_back`, made
  before the fix, shows none), but Cycles let them shadow the cape black (`review/slit_map.png` beside `slit_cycles.png`). `scripts/lining_in.py write` pulled 60 lining vertices inwards;
  `work/slit2.py` counts what is left (0 to 4 px, Walking f14 144 px). The same crossing had been baked into the ambient occlusion as soft dark streaks: `compose.py` fills them.
- **Braids:** ran through the rope collar and looked cut off. `scripts/braid_root.py write`: they leave the beard's flank below the collar and move with it. LOD2 has budgets for them
  (`build_far.py`), LOD3 has none.
- Both changed `work/rig.npz`, `geo_Body.npz`, `geo_Head.npz` and the frozen copies (positions, braid weights; no vertex, face or UV). Do not run the two scripts again.
- **Death:** `settle()` in `cloth.py`: cape and left sleeve come to rest; the cape used to bunch into shards, the staff cut its own sleeve. `ONLY=Death` in front of `clips.py` redoes one clip.
- **Collar flecks:** gold paint left on the cape's cloth, recoloured in `compose.py`; it had also turned the bright end of tier A's cape ramp orange.
- Blender 5.3.1 on this PC cannot start Vulkan since the reboot, so Workbench crashed in the LOD audit: `scripts/shim/blender` runs it with OpenGL (`lods.sh` only).
- Go back to c4: `work/last_good_c4/`. `work/last_good/` is c5, `work/last_good_c6/` the first install, `work/last_good_c7/` the second, `work/last_good_c8/` the installed state.
- Chains: `bash work/final3.sh <name>` (LOD0 to game shots, pictures and gates), `work/final2.sh` (with the Death clip first), `work/far.sh` (far LODs only), `work/pics.sh`, `work/sheets.py <name>`.
  `ingame.py --turn=180,150,210` turns the bodies.

## Files (source of truth)
| What | File | Note |
|---|---|---|
| High shape | `work/frozen/high.blend` | frozen |
| Game mesh, weights | `work/rig.npz` = `work/frozen/rig.npz` | frozen, 4 weights a vertex |
| Collar ring round the neck | `work/geo_plug.npz` | 34 triangles, added by `scripts/export.py` |
| UVs | `work/frozen/geo_Body.npz`, `geo_Head.npz`, `work/geo_Staff.npz` | frozen |
| Clips | `work/clips.npz`, written by `scripts/clips.py` | may change |
| Paint sources | `references_repaint/<set>_<side>.png`, 7 sets x 4 sides, 28 of 28, none missing | from Codex |
| Merged paint, maps, tiers | `work/repaint/`, `work/maps/`, colours in `scripts/tune.json` | |
| LOD0 | `work/lod0.glb` | |
| Export | `export/mm7_m274.glb` (2026-12-23 09:36), `export/mm7_m274_staff_opus.glb` | c8, installed |
| Last good copy of all this | `work/last_good/` (compared byte for byte) | go back to it if a step goes wrong |

## How to run (absolute paths; no environment to set, every script sets `TMPDIR=work/tmp` itself)
Blender 5.2 here (`/snap/bin/blender`), 5.3.1 on the server; Python with scipy: `../claude_shared/gltf_venv/bin/python`. Times without queueing.
1. Clips changed: `bash work/clips.sh` (3 min; refuses if `rig.npz` is not the frozen one; results `work/logs/gate.log`).
2. Paint, colours or clips to LOD0: `bash scripts/build.sh compose` (1.5 min), `merge` instead of `compose` if a painted picture or `merge.py` changed.
3. `bash scripts/lods.sh` (3 min), then `bash scripts/candidate.sh` (1 min; cooks into `work/cand`, installs nothing).
4. `bash scripts/shoot.sh <name>` (2 min): game shots in `review/ingame/<name>*`: standing, fight, look, LOD2, LOD3.
   LOD1: `python3 -B scripts/ingame.py <this folder> <name>_lod1 --world mm7 --ids 292,293,294 --cand --lod 1`.
5. `bash work/see_all.sh` (3 min on this PC): see-through on all LODs, gait gate, skinning test; skips logs newer than the export.
   `scripts/gates.sh <glb> LOD0 ...` does the same on the server and adds `check_glb.py`, but waits long when the server is full.
6. Pictures: `bash scripts/view.sh <out.png> <tiers> clip:frame:azimuth:elevation:x,y,z:size ...`; `work/final.sh` runs 2 to 5 with the strips.

## Open list
1. Cape slits: closed, see above.

From the lead's STOP A review and later messages:
2. Skin "one even, living skin tone over face, ears, neck and hands, no clay look": done. Median face 206,136,104, ears 187,120,91, neck 144,94,70 (in the beard's
   shadow), hands 175,114,87 and 183,119,91; luma sd 24-29; 87-127 % of the fine detail kept (85 needed). Measured before the crown change, which touches hair only.
3. "Hair, beard, brows and braids one colour per tier": done, one dye region.
4. "The cape's moons and stars must be sharp and follow the folds; the gold trims are part of the design, so give them enough texels": done.
5. "The white tier must keep the shadows between the strands in the game: brow, hair and beard share the dye, check it in daylight": done, `review/g_heads.png`.
6. "The place the spell comes from should be as clear as the flare at the staff in the sprite; check staff contact and the timing of the cast apart from the melee
   blow": done. Attack lights only the right palm, Cast only the staff head. The native sprite always flares at the staff head; the lead accepted the palm.
7. `check_glb.py`: no FAIL. The 34 doubled faces are the closed fold between the lips, opposite sides, harmless.
8. `see_through.py`: LOD0 below .07 %, Death .55 %; LOD1 below .1 / .17 %; LOD2 below .19 / .17 %; LOD3 below .14 / .16 % (the lead's aim of .3 / 1 % is met).
9. `gait_gate.py`: PASSED. Walking x1.14/1.25/1.37, Jog x1.20/1.32/1.44, floor ok in all tiers. `verify_glb.py` at most .4 mm: six braid vertices lose a .5 % weight in the export, all others 0.0.

Astra tips: 8 (blow time / native .625 s): Attack .85, Strike .96, Cast 1.17, done. 16 (weak texels): Head 33 %, Body 30 %, mostly linings, trim edges and flanks,
`review/B_weak.png`, shown but not improved. 19, 21: done. 20: done in `README.md`; no other row uses the model itself, only the old staff.

Flaws left in the clips (mm): Attack left sleeve 23 (f22), shoulder in mantle 11. Strike shoulder in mantle 27 (f17), skirt 6 under the floor. Cast shoulder 23, leg 6. The lining lies closer to the robe now: up to 20 in every clip, hidden between robe and cape. Hit and Fidget robe in cape 20 and 19. Walking sleeve 8, leg 6. Jog leg 4. Death: staff through its own sleeve 72 (f41, corpse free), leg through robe 69 (f32), beard 63 (f49),
robe in the cape's lining 86 (hidden), cape folds crossing at f42, shoulder in mantle 100 lying, up to 17 under the floor (f57-59), corpse -7. Wrists at most 32 degrees; no foot slide (Hit 1.9).
Small: a slight dent in the left bell's gold trim; LOD3: pointed fingers, no braids, a thin line between shoe and sole seen side-on, two or three dark specks at the knee's gold trim and a ragged hem over the shin in Death; ragged end of the nape hair, only seen from above (`review/B_crown.png`).
Triangles 11,929 / 6,591 / 2,994 / 1,799 (limit 12,000 without staff), staff 1,048.

## Next steps
None until the user has looked at it. The lead accepted all clip crossings listed above, the corpse's shoulder in the mantle, weak texels on linings and the nape hair.

## Traps
- `work/e*.py`, `f*.py`, `h*.py`, `n*.py`, `q*.py`, `t*.py` are one-off edits, already applied. Do not run them again. Nor `head`, `high`, `low`, `rig_mesh`, `uv`, `inner_weights`, `cut_inner`.
- Never replace `mm7_m274_staff.glb`: two Xeen rows and one Rise of Baa row use it. The new staff is `mm7_m274_staff_opus.glb`.
- Strides are model units (1.294, 1.846); the engine scales them. 1.409 and 2.018 were scaled twice.
- `crown.py` keeps the merged paint as `col0` and always starts from it; it blends by surface direction. An earlier blend by paint quality left a straight seam.
- Belt, medallion, stone and collar vanish in LOD2/3 without `build_far.py`; with their hidden dark sides kept, the belt turned brown.
- The staff is in the LEFT hand, so every donor clip is mirrored. Look yaw 25, not 35: the beard meets the collar.
- Stopping a local task does not stop its job on the server. Check with `../opus_wave/on_server.sh ps -eo pid,etime,args`.
- Game runs named `c2` failed because of an old binary, not the model.

## Binding
`scripts/bind.py <actors.yml in> <out>` makes it from the live file (tested at the pause: 3 rows). Result for comparison: `work/cand/actors_new.yml`, never copy that over the live file.
Ranged Attack .533 s (glow and release palm_right), melee Strike .60, Cast .733 (staff_head, glow_scale 1.0), strides 1.294 / 1.846, look yaw 25.

## Pictures
`review/lod_fix_before_after.png` (LOD1-3 before | after c7), `review/installed_old_new.png` (c6, installed files in the game, old | new), `review/g_lod3.png` (LOD3 enlarged), `review/B_compare.jpg` (old left, new right), `B_turn.png`, `B_cape.png`, `B_death.png`, `B_heads.png`, `B_crown.png`, `B_hands.png`, `B_attack.png`, `B_strike.png`, `B_cast.png`, `B_weak.png`,
`B_lodback.png`, `trajectory.png`, `g_heads.png` (game heads, LOD0/2/3), `g_lod.jpg` (LOD0-3), `g_fight.jpg`, `g_death.jpg`; `ingame/c5*` (`_back`, `_side`, `_fight`, `_look`, `_lod1` to `_lod3`), `ingame/c4*`, `ingame/m406` (beside `mm7_m406`), `ingame/before*`.
