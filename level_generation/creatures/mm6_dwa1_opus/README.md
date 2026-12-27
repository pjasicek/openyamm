# MM6 dwarf (`mm6_dwa1`), hand-modelled in Blender

Dwarf, Dwarf Warrior, Dwarf Lord (ids 520-522, descriptors BDwarf A/B/C, skins `dwa1_a/b/c`). Rules: `../opus_wave/BRIEF.md`, `ASTRA_TIPS.md`,
`BATCH2_NOTES.md` to `BATCH4_NOTES.md` (the later wins), task `../opus_wave/lead_messages/mm6_dwa1.md`, brief `../astra_prompts/mm6/B09_mm6_dwa1.md`.
Where the work stands and what comes next: [HANDOFF.md](HANDOFF.md).

## Measures from the bitmaps (222 px = 1.42 m, z above the sole)

Spike tip 1.418, dome 1.345, band 1.276-1.225 (slants to 1.185 at the back), eyes 1.205, mouth 1.13, beard tip .88, collar front edge .945, hair rings
1.086, tail end .93, shoulder 1.06, sleeve hem .85, belt .722-.626, bracers .70-.55, tunic hem .42 (half width .22, depth .32), boot cuff .33-.21,
foot .30 long at x = +-.145.

## Chain (run every chain through `bash scripts/run.sh <chain> [args]`: server first, else heavy3.sh)

| Step | Script | Writes |
|---|---|---|
| body, joints, solved grip | `body.py` (`c_body.sh`) | `work/body.blend`, `body_joints.json`, `grip.json` |
| axe | `axe.py` | `work/axe.npz`, `axe_clay.glb` (origin in the fist, +y along the haft, +x the edge) |
| tunic, skirt, legs, arms | `shape.py`, `cloth.py` | `work/cage.npz`, `cloth.blend` |
| belt, bracers, boots | `parts.py` | `parts.blend` |
| head, helmet, beard, collar, hair | `eyelid.py`, `head.py` | `head.blend`, `head_pts.json` |
| all detailed parts together | `high.py` | `high.blend` (source of the bake) |
| game mesh | `low.py` (`c_low.sh [all]`) | `low.blend`; at most 12,000 triangles; folds, lacing and locks of hair live mostly in the bake |
| skeleton and weights | `rig_mesh.py` | `rig.npz`, `rigged.blend` |
| donor clips | `donor.py` | `donor_*.npz` (clip keys in `work/donor_clips.json`, not tracked) |
| clips | `clips.py` + `clips_set.py` (`c_clips.sh fast/full [ONLY]`) | `fast.npz` / `clips.npz` |
| tunic shares on the clip poses | `tunic_weights.py` | rewrites the Tunic rows of `rig.npz` |
| pictures | `strip.py`, `handcam.py`, `armview.py`, `traj.py`, `shot.py` | `review/` |
| new clips into the finished GLB, meshes and textures byte for byte the same, then all gates | `clips_only.sh` (`swapclips.py`) | `export/mm6_dwa1.glb`, `work/logs/u1_*.txt` |
| spin of the arms, jiggle of the cloth, film strips before and after | `armspin.py`, `clothmove.py`, `c_user1.sh` | text, `review/user1/` |
| gates | `gate.py`, `lookgate.py`, `stretch.py`, `knee.py`, `see_through.py`, shared gait gates | text |
| clay GLB | `export_clay.py` (`c_export.sh`, on this PC only) | `work/clay.glb`; the server's Python cannot load scipy, and `c_glb.sh` refuses a GLB older than rig or clips |
| sprite above, model below | `pair.py` (`c_pair.sh`) | `review/b_turn, b_head, b_attack, b_hit, b_death.png` |
| strips listed in `work/tmp/strips.txt` | `c_strips.sh` | `review/b_*_long, b_dead, b_run, b_tail.png` |
| only front faces, as the game draws | `c_cull.sh` | do not use: it never hid back faces |
| the exported GLB with back faces hidden, on magenta | `glbcull.py` (`c_glbcull.sh`) | `review/b_cull_glb.png` |
| which way every part faces | `winding.py` | exit 1 if a piece is inside out |
| UVs, **frozen 24 Dec 18:03** | `uv.py` (`c_uv.sh`), `geo.py` | `work/uv/geo_*.npz`, `FROZEN` (sums of the mesh; `geo.check()` refuses a changed one). Weights and clips may still change |
| finishing round: belt, soles, beard sheets, corner normals | `finish_mesh.py` | `rig.npz` with moved points and new normals, same triangles and UVs; new sums in `FROZEN` (old ones in `FROZEN_stopB`). **Run it after every `rig_mesh.py` or `tunic_weights.py` that starts from the shape again**; it does nothing on a finished mesh |
| bake of the detailed mesh | `bake.py`, `bake_join.py` (`c_bake.sh`), `matcol.py <set>` | `work/uv/<set>_normal, _ao, _cav, _id, _flat.png`, `<set>_mat.npz` (material and lining per texel) |
| views for the painter, painting | `sets.py`, `repaint_views.py` (`c_views.sh`), `codex_repaint.sh <set ...>` with `references_repaint/CODEX_BRIEF.md` | `work/repaint/`, `references_repaint/<set>_<view>.png` |
| paint to maps, tiers, LOD0 | `c_paint.sh [project, merge, compose]`: `project.py`, `merge.py`, `compose.py` (settings `tune.json`, small corrections in `touch.py`), `axe_glb.py`, `export.py`, shared `region_variants.py` | `work/maps/`, `work/lod0.glb`, `export/mm6_dwa1_axe_opus.glb` |
| the corpse: legs stretched, skirt laid over them | `corpse_skirt.py`, last step of `c_clips.sh full` (`c_corpse.sh` alone, with film) | Death and Dead in `clips.npz` |
| LODs and shadow meshes | `lods.py [level ...]` (`gridparts.py`: belt, skirt, cuffs, bracers and yoke of LOD2 and LOD3 from their own rows; `qem.py`, `transfer_own.py`, shared `lod_repair_claude`) | `export/mm6_dwa1.glb` |
| textured pictures | `c_tv.sh [turnaround faces cloth hands attack other corpse]` (`tview.py`) | `review/stopb/` |
| candidate, private game, shots | `candidate.sh` (`bind.py` = proposed `actors.yml` rows), `private_game.sh`, `stop_b_game.sh <run>` (`ingame.py`) | `work/cand/`, `review/ingame/`, `review/stopb/game_*.png`; delete `work/private_game` afterwards |
| lighter levels (25 December) | `reduce/`: `seen.py`, `build.sh`, `lod0_try.py 3,25,4`, `lod0_swap.py`, `film.py`, `holes.py`, `shadow_films.sh`, `gates.sh`, `report.py`; see "The lighter levels" | `work/reduce/`, `review/reduce/` |
| lighter LOD0 and second clip names | `finish.sh [in out]`, after `lods.py` | `export/mm6_dwa1.glb` |
| maps, LOD0, LODs and candidate in one go | `all.sh [LOD2 ...]` (named levels are collapsed again) | `export/`, `work/cand/` |
| every gate on the final GLB | `final_gates.sh` | `work/logs/fin_*.log` |
| winding of the finished file, every mesh in it | `winding_glb.py <glb> ...` | text, exit 1 on a FAIL |
| package for the install | `ready.sh` | `ready/` |
| **everything for STOP A** | `c_stop.sh [clips]` (run it directly, not through `run.sh`) | all of the above in order; numbers in `work/tmp/stop.txt` |

## Rig

70 joints: pelvis, two spine joints, neck, head; per side clavicle, `Deltoid` (helper of the shoulder, half of the arm's turn), upper arm and forearm with a
twist joint each, hand, thigh, calf, foot, toe; 15 fingers on the left hand; `Beard1-4` and `HairTail1-3` under the neck; skirt 10 strips of two joints;
weapon node `Axe` in the right hand.

## Things that went wrong once

- The bottom of the armhole must lie in the crease of the armpit (x about .207). Farther out, the short sleeve has no underside, its faces fold over and a light shard shows under
  the arm. `cloth.py` must print `turned quads 0`.
- `rig_mesh.py` rewrites `rig.npz`: `tunic_weights.py` has to run after it, and it needs `clips.npz` of the last round.
- Tunic and skirt under the belt carry the belt's own weights (pelvis), or they cut through its edge.
- The knees point where the boots point (`fwd` in `clips.py`; the boots are built 14 degrees outwards). `knee.py` measures it on every frame.
- An elbow solved from "wrist here, elbow towards there" can turn round the arm in three frames while the arm is nearly straight; no gate saw it, the user did (74 degrees in 0.1 s). `evenarm` in `clips.py` keeps
  shoulder, wrist, hand and axe and moves only the elbow on its circle, so that the spin is spread over the swing. The wrist then bends (up to 20 degrees); if the hand follows the forearm instead, the edge of the axe
  no longer leads (53 degrees off its way at the hit instead of 35).
- The corpse's beard is a pose of its own, solved for the last frame (`clips_set.py`, Death); the axe is kept off the floor by the hand, not by lifting the body.
- The arcs of the star on the axe's back bow inwards. With the other sign it becomes a round fan.

- Hair cap and hair rings were inside out: `recalc_face_normals` guesses wrong on a shell with an open end, and no Blender picture shows it, because
  workbench draws both sides. `helpers.outward()` turns such parts; look at `c_glbcull.sh` and at the parts that `see_through.py` names.
- Skin that is cut away as hidden under the moustache is seen from below: `low.py` closes that border again (`close()`).
- Beard, tail and skirt are pushed out of the real cloth after the simulation (`pushout()` in `clips.py`). Only outward faces count, or linings turn the sign.
- The tail came to rest upright on the edge of the simulated back when he bends over the blow; the edge is a slope now (`chest_push`, side > 0).
- The corpse's beard is kept out of the helmet by a cost of its own; without it the beard folded up through the head.
- Death: hips, knees and feet are solved together (feet planted, then knees fixed on the floor). Lifting the body to clear a hand makes it float.
- A script edited on this PC can arrive cut off on the server for a second or two; wait before starting it, and look at the log.

- `CULL=1` of `shot.py` did nothing until STOP A2: the old `z_cull_*` pictures showed back faces. `glbcull.py` was right all along.
- The left thigh of the corpse was drawn up by 64 degrees and turned by 76; no skirt covers that. Legs first, then the cloth.
- Python 3.14 starts worker pools by importing the script again: `get_context('fork')`.
- Far levels: skin and steel that LOD0 hides must stay for 35 mm behind the rim of beard and helmet band (`margin` in `lods.py`), or one looks through the face once the reduced beard draws back.
- The flank of the tunic below the armhole faces the arm and was taken for the lining of the sleeve (dark triangle under both arms); `matcol.py` leaves it out now.
- Black bits at the beard's tip were not paint: its back sheet lay 1 to 3 mm in front of the front sheet, and normals pointed inwards. `finish_mesh.py` looks for places where the nearest face is turned away with a front face just behind it.
- New corner normals number the vertices of LOD0 anew, and the stored triangle lists of the far levels then point at wrong ones. `lods.py` keeps a sum (`work/lod/vertices.sha256`) and collapses all levels again.
- The belt was baked from a round shape onto 20 flat sides: its sewn edge became a scalloped line. `touch.py` lays plain leather over the outer 17 % at both edges.
- Cloth that goes in under the belt swallows a collapsed belt in the far levels: belt from its own rows (`gridparts.py`), the tunic under it left out.

## Donors

Dwarf and dwarf king of Legends of Might and Magic (`../claude_shared/anim_library/donors/DONORS.md`), both short and stout like him.

| Clip | From | Why, and what is ours |
|---|---|---|
| Standing | dwarf, stand | feet and breathing ours |
| Attack | king, overhead chop with a step | the arm at the wind-up is ours: axe beside the head, then laid back over the shoulder as in frames atb and atc |
| Hit | dwarf, flinch | left hand before the face and axe to the side ours (wia-wic) |
| Fidget | king, quiet idle | the axe hand is ours: haft up before the belly, over to the shoulder, down (fia-fif) |
| Death | king, falls on his knees and forward | the second rise left out; arms and axe on the floor ours (dya-dyf) |
| Walk2, Run2, Sprint | king, walk and run | feet on a clean path |

## Winding check on the finished files

`python winding_glb.py ready/mm6_dwa1.glb ready/mm6_dwa1_axe_opus.glb`: **ok**. No triangle turned over inside a surface, no closed piece inside out, no stored normal against its winding, in LOD0 to LOD3, the shadow
meshes and the axe. "Back first" is the share of the outline, from 26 sides, where the nearest surface is one turned away (a gap to look into; the game draws nothing there):

| mesh | triangles | same way | inside out | normals away | back first % |
|---|---|---|---|---|---|
| Dwarf | 10834 | 0 | 0 | 0 | 0.04 |
| Dwarf_LOD1 | 3485 | 0 | 0 | 0 | 2.65 |
| Dwarf_LOD2 | 1500 | 0 | 0 | 0 | 0.75 |
| Dwarf_LOD3 | 904 | 0 | 0 | 0 | 1.71 |
| Dwarf_Shadow | 1200 | 0 | 0 | 0 | 3.43 |
| Dwarf_LOD1_Shadow | 1000 | 0 | 0 | 0 | 3.70 |
| Dwarf_LOD2_Shadow | 599 | 0 | 0 | 0 | 5.09 |
| Dwarf_LOD3_Shadow | 350 | 0 | 0 | 0 | 8.11 |
| Axe | 940 | 42 | 0 | 0 | 0.13 |
| Axe_LOD1 | 276 | 10 | 0 | 0 | 0.32 |
| Axe_LOD2 | 128 | 8 | 0 | 0 | 0.31 |
| Axe_LOD3 | 64 | 14 | 0 | 0 | 0.54 |

"Same way" on the axe are the edges where star, blade and socket meet in the same points; those pieces are closed and face outwards. STOP B had 85 triangles of the beard and the mouth lit from the wrong side; the check found them.

## Install (done 25 Dec)
**INSTALLED 25 Dec 2026** (by the lead, with the user's word); the steps below are the record and serve a later reinstall. Everything lies in `ready/` (git-ignored, filled by `scripts/ready.sh`). All commands from the repository root; `X` stands for `level_generation/creatures/mm6_dwa1_opus`.

| file in `ready/` | goes to |
|---|---|
| `mm6_dwa1.glb`, sha256 `477e4fb3dbb1d8247129e8f4cc29670d0056f808fde20358b6d74cee2d58fa2a` | `assets_source/worlds/mm6/models/mm6_dwa1.glb`, cooked into `assets_dev` by the installer |
| `mm6_dwa1_axe_opus.glb`, sha256 `c1241e107590b6aafd014b3d1826e838bd0cc1dde8606c92548111d2085309dd` | `assets_source/worlds/mm6/models/mm6_dwa1_axe_opus.glb` (a new file), cooked the same way |
| `actors_rows.patch` (rows BDwarf A, B, C) | `assets_dev/worlds/mm6/models/actors.yml` |

`mm6_dwa1_axe.glb` stays: five rows of `assets_dev/worlds/xeen/models/actors.yml` use it. The patch is for reading; `bind.py` makes the same change and stops with an error if the rows were changed meanwhile.

1. Back up into `X/work/before_install/`: `assets_source/worlds/mm6/models/mm6_dwa1.glb`, `assets_dev/worlds/mm6/models/mm6_dwa1.glb`, `assets_dev/worlds/mm6/models/actors.yml`.
2. `sha256sum X/ready/mm6_dwa1.glb X/ready/mm6_dwa1_axe_opus.glb`
3. The axe first, because the rows name it: `tools/heavy.sh 8 python3 tools/install_model.py X/ready/mm6_dwa1_axe_opus.glb --world mm6`
4. `tools/heavy.sh 8 python3 tools/install_model.py X/ready/mm6_dwa1.glb --world mm6`
5. Right after it the rows (`assets_dev` files are hard-linked: a new file and a rename, never in place):
   - `python3 -B X/scripts/bind.py assets_dev/worlds/mm6/models/actors.yml X/work/tmp/actors_new.yml` (prints `bound 3`)
   - `diff -u assets_dev/worlds/mm6/models/actors.yml X/work/tmp/actors_new.yml` (only the three rows, as in `actors_rows.patch`)
   - `install -m 0644 X/work/tmp/actors_new.yml assets_dev/worlds/mm6/models/actors.yml.new`
   - `mv assets_dev/worlds/mm6/models/actors.yml.new assets_dev/worlds/mm6/models/actors.yml`
6. Checks: `build/game/openyamm --headless-validate-actor-models --all-worlds` (0 refused), `python3 level_generation/creatures/opus_wave/cooked_check.py`, the two regression cases below, one look in the game at close range, attack and corpse.
7. Then the State in `../astra_prompts/README.md` and `../astra_prompts/build_ledger.py`. Android textures only when the user asks for a cook.

Attack timing: the blow is at .633 s for `attack_melee` and `attack_ranged` in all three rows. `assets_dev/engine/rendering/sprite_attack_timing.yml` has `dwa1at: {contact_frame: 5}`; it stays.
Way back: put the three files of step 1 back the same way (new file and rename) and leave the new axe where it is; nothing else names it.

| | before the install | installed |
|---|---|---|
| scale | 101.657985 | 102.8 |
| strides walk, run, sprint | 1.0824 / 2.1061 / 3.0936 | .9592 / 1.522 / 2.0055 |
| look | yaw 25, pitch 12 | yaw 25, pitch 6 down, 2 up |
| impact | .836 | .633 |
| axe | `mm6_dwa1_axe.glb` | `mm6_dwa1_axe_opus.glb` |

## For the lead: regression case

`HeadlessOutdoorDiagnostics.cpp` has two cases that concern him, and no new one is needed: `mm6_mm7_mm8_actor_models_build_every_binding` and `mm6_dwarf_actor_model_tiers_follow_sprite_scales` (monsters 520 to 522; heights of the
posed coarsest LOD 135.6 to 151.5, 146.0 to 163.2 and 156.5 to 174.8 units; the helmet spike must stay in the far LODs). Both pass unchanged after the install (lead, 25 Dec). Expected from the file: LOD3 stands 1.418 m high, at scale 102.8
and the frame scales .65 / .70 / .75 that is 145.7 / 157.0 / 168.2 units.
Nodes `DwarfRoot`, `Dwarf`, `Axe`, `B_Spine`, `B_Neck`, `B_Head`. Clips Standing 2.60 s, Walk2 .767, Run2 .533, Sprint .400, Attack 1.467 (blow .633), Hit 1.00, Fidget 2.80, Death 1.50,
Dead 1.00. Walking and Running are second names of Walk2 and Run2, for mods that bind the old names.

## The lighter levels (installed 25 December)

| Triangles | LOD0 | LOD1 | LOD2 | LOD3 | shadows |
|---|---|---|---|---|---|
| body | 10,834 | 3,485 | 1,500 | 904 | 1,200 / 1,000 / 599 / 350 |
| axe | 940 | 276 | 128 | 64 | - |

- **A rebuild keeps them:** `lods.py` takes the triangle lists in `work/lod/` (copy: `work/reduce/final_lod/`) and builds all levels from the full LOD0 (11,927); `finish.sh`, the next step of `all.sh`, puts the lighter LOD0
  (`work/reduce/lod0/L0.npz`, key `tris_10600`) in and gives Walk2 and Run2 the second names Walking and Running with the shared `claude_shared/add_clip_alias.py` (same keys, no copy). It stops if the mesh has changed. `swapclips.py`
  knows the second names, so `clips_only.sh` keeps them too.

- Budgets stand in `LV` of `scripts/lods.py`. The weights in `weights()` say what keeps its triangles; every line there answers a fault that was seen in a film.
- `scripts/reduce/seen.py` counts in how many pixels each face of LOD0 is ever in front (all clips, 18 directions) and writes `work/lod_seen.npy`. `lods.py` leaves out tunic that never shows: it lies under belt and yoke
  and came through both once they were lighter. Run it again after any change of mesh or clips.
- `gridparts.py`: a belt of two rows was built inside out, because the sense of its profile came from the rows used; it now comes from all rows of the part.
- LOD3 takes the buckle of LOD2, and two dark triangles stand 3 cm behind the lips (`plug()`): between moustache and beard one looked through the head.
- LOD0: `lod0_try.py 3,25,4` (3 mm, 25 degrees, 4 mm on the texture) takes triangles only from boots, helmet, legs, cuffs, bracers, the hidden part of the tunic and the upper skirt. The other levels are built from the full LOD0
  first; `lod0_swap.py` (run by `finish.sh`) puts the light one in last.
- The axe: `bevel=False` in `axe.py` gives the far levels a blade that tapers to its edge and a star of one low pyramid per side.
- `scripts/reduce/holes.py <level> name=glb` looks at every frame of every clip from 10 directions: holes, gaps, and pixels where another part shows than in LOD0. It takes 15 seconds and found what the rays did not.
- Shadow films need `set=video.shadows=true set=video.model_shadow_quality=3`; without it the game draws no shadow and the comparison says nothing. `film.py` now says so when the model itself was not drawn.
