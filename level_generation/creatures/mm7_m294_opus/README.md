# mm7_m294: Necromancer woman (hand-modelled rebuild)

**Installed 2026-12-24** by the lead with `scripts/install_all.sh`; `python3 scripts/backup.py restore` brings the old model and its three `actors.yml` rows back (`work/before_install/`).

Final model `export/mm7_m294.glb` (`export/SHA256SUMS`), the same file as `assets_source/worlds/mm7/models/mm7_m294.glb`. UVs are frozen (`work/frozen/`). State: `HANDOFF.md`. Contract: `../opus_wave/BRIEF.md`, `../opus_wave/BATCH2_NOTES.md`, `../opus_wave/lead_messages/mm7_m294.md`.

## Decisions
- Outfit exactly as in `references_hd/`: a dignified sorceress, fully covered (user, 2026-10-20).
- One action for melee, ranged and spell; clip names stay as installed (Standing, Walking, Jog, Cast, Hit, Fidget, Death, Dead).
- Budget: LOD0 at most 12,000 triangles, at most 110 joints, 4 influences.
- Route: MPFB body and numpy pipeline after `../mm8_m464_opus/scripts` (vampire townswoman); long hair after `../mm8_m428_opus/scripts/hair.py`.
- 1.70 m standing in high heels, facing -Y, feet at z = 0.

## Scripts (run with `py <script.py>`)
| Step | Script | Writes |
| --- | --- | --- |
| native frames | `native_sheet.py` | `review/inputs/native_*.png` |
| base body (Blender, once) | `dump_body.sh`, `dump_body.py`, `macro.json` | `work/base.npz` |
| head masters in one frame | `face_frame.py` | `references_head/{front,left,tq}.png`, `work/profile.json` |
| face targets | `face_fit.py` | `scripts/face_targets.json` |
| body in the rest pose, on heels | `body.py`, `tune.json` | `work/body.npz`, `work/body_rig.npz` |
| face curves on this body, face targets | `face_from.py 3.0`, `face_json.py` | `work/from.json`, `scripts/face.json` |
| head and hands | `head.py` | `work/head.npz` |
| tunic, panels, leggings, nails | `suit.py` | `work/suit.npz` |
| boots, heels, gold chevrons | `boots.py` | `work/boots.npz` |
| shoulder piece and torn cape | `cape.py` | `work/cape.npz` |
| hair, headband, jewel | `hair.py` | `work/hair.npz` |
| game mesh LOD0 | `low.py` (`reduce.py` in `claude_shared/meshlab_venv`) | `work/low.npz` |
| tunic kept under the shoulder piece in every pose | `tuck.py` | `work/tuck.npz` |
| the four above in order | `mesh.sh` (low notuck, rig, tuck, low, rig) | |
| skeleton and weights | `skel.py`, `rig_mesh.py` | `work/rig.npz` |
| donor clips sampled | `donor.py <source/RIG> ...` | `work/donor_<RIG>.npz` |
| body motion | `clipall.sh [clips]` = `clips.py` + `clips_set.py` (tools `anim.py`, `rt.py`) | `work/clips_body.npz` |
| cape, hair, tunic point | `clothall.sh [clips]` = `cloth.py` | `work/clips.npz` |
| every check and board in one go | `check_all.sh` | `work/logs/`, `review/stopA2/`, `review/checks/` |
| pictures for STOP A2 | `boards2.py [turn head cape walk]` | `review/stopA2/` |
| **textures** | | |
| single points moved after STOP B (shoulder tips, legging under the knee bands) | `move_points.py`, after `rig_mesh.py` | `work/rig.npz`, `work/frozen/final.npz` |
| final mesh, corner normals | `prep.py`, `normals.py` | `work/final.npz` |
| UVs (frozen) | `uv.py Head|Body` | `work/frozen/geo_*.npz` |
| detailed mesh and bake | `high_blend.py`, `bake.py Head|Body` | `work/*_normal.png`, `work/*_ao.png` |
| views, painted by the picture model | `repaint_views.py`, `codex_repaint.sh` | `references_repaint/` |
| paint onto the texels | `project_paint.py` | `work/repaint/paint_*.npz` |
| own paint: hair, cape, shoulder piece, nails, linings, eyes, headband, jewel | `own_paint.py` | `work/repaint/own_*.npz` |
| maps, dye mask, ramps, glow mask | `compose.py`, `paint.json` | `work/maps/` |
| LOD0 with tiers and glowing eyes | `build.sh [nomaps]` | `work/lod0.glb` |
| LOD1-3, their normals, far maps, open faces covered | `final.sh [nomaps|skip]` = `lods.py`, `lod_variants.py`, `lod_normals.py`, `far_maps.py`, `cover.py` | `export/mm7_m294.glb` |
| clips and seconds in the GLB against the clip table | `verify_glb.py <glb>` | printed |
| every gate on the final GLB | `gates_final.sh` | `work/logs/f_*.out` |
| boards for "ready to install" | `ready_boards.py` from the captures `d1_*`, `d2_near`, `d3_near` | `review/ready/` |
| boards for STOP B | `stopb_boards.sh` (`vw.sh`), `headboard.py`, `OUT=review/stopB boards.py traj` | `review/stopB/` |
| candidate for the game | `candidate.sh`, `bind.py` | `work/cand/cooked` |
| install, only by the lead | `install_all.sh LEAD_SAID_INSTALL` (`backup.py`, `bind.py`); back: `backup.py restore` | `work/before_install/` |
| what a pixel of a `view.py` picture shows | `pick.py` | printed |
| pictures in the game | `ingame.py`, textured boards `view.py` | `review/ingame/`, `review/stopB/` |
| detailed clothes, clay and preview | `suitlook.py out.png [views] [z] [size]` | |
| face outline against the master | `face_width.py` | printed |
| numbers | `gates.py`, `see.py`, `stretch.py` | printed |
| pictures | `boards.py` (STOP A), `strip.py`, `rest_cull.py` (back faces in magenta) | `review/stopA/` |
| my Cast beside the installed one | `compare_cast.py` | `review/stopA/11_*.png` |
| one close-up of any frame, back faces magenta | `shot.py out.png clip\|rest frame size z az:el,... [parts]` | |
| clay GLB | `export_clay.py` | `work/clay.glb` |

Donors by key (stand, walk, run, cast, hit, fidget, death) in `work/donor_clips.json`, which git ignores.

## Joints (89 of 110)
Body 45 (20 finger joints, 4 twist joints among them), cape 30 (5 chains of 6), hair 12 (3 chains of 4), point of the tunic 2.

## Choices worth knowing
- Cape strips: width, end, gaps, forks and holes are tables at the top of the long-cape part of `cape.py`; the fold depth follows the width of the strip, else its sheet doubles back at a tear and shows back faces.
- Cape: each torn strip hangs below its gaps on one place across the chains (`cape_tip` in `rig_mesh.py`), so front and back of a strip turn together. Chains are stiff in bending (at most about 50 degrees per piece).
- One-shots go back into the hang of Standing as points (`cloth.py`), so the floor still counts; blended as rotations the cape dipped 38 mm under it. No joint of a chain turns faster than 33 degrees a frame (`capped`).
- The point of the tunic lies between pelvis and both thighs (`lap`), not on the pelvis alone.
- Front locks: made on her right side and mirrored; kept over the shoulder piece by `off_cape` in `low.py`.
- Hit: a gust from below throws the cape up behind her; the hair takes 38 % of it.
- Cast: the donor's blow is slower in the middle (`warp` in `clips_set.py`), the native order (gather low, throw up and out, burst bent forward) is kept.
- Jog: the trunk keeps about half of the donor's sway (`gait_gate.py`).
- `look_check.py` hides meshes named LOD: copy the GLB with the name replaced by one of equal length first.

- Neck: inside the collar it is 4 mm thinner and the shoulder piece drops steeply through the cloth, so a turned head shows no gap.
- Look limits: yaw 35 (from 38 on a front lock kinks; a side lock steps at the shoulder already at 30, seen only from behind, where the player cannot stand while she looks at him: the engine lets go beyond the limit + 20 degrees), pitch 25 up, 12 down (`min_pitch_degrees: -12`; positive is up in the engine): at 25 down the chin goes into the collar, deepest in the Cast where she bows.
- Thin sheets (cape, shoulder piece, hair) have hard normals between outside and inside (`normals.py` `corners`), or the outside takes light from the inside.
- Purple comes from the exact panel fields of `suit.py`, not from the paint: the paint gives light and dark only, the tiers recolour the mask.
- The left half of the mouth is the mirrored right one (`mouth` in `compose.py`): the front and the left picture did not agree at its corner.
- LOD1 keeps LOD0's UVs, so brows and lids keep their vertices (`guard` in `lods.py`); a collapse there bent the left brow.
- After a change of textures only: `KEEP=1 final.sh`; the reduction is not the same twice, new shapes need a new search of the open faces.
- Hair over the headband: a strand field of its own (`crown_look` in `own_paint.py`), from the parting sideways and down to the band; no strand finer than 1.7 mm, a hair texel is 1.07 mm and finer lines turn into dots. The bake's eleven locks are taken out of the normals there, the corner normals are those of one round cap (`crown` in `normals.py`, for LOD2-3 too).
- The eyeball bulges past the lower lid from the side: below the lid's edge it is painted as lid and does not glow (`lids` in `own_paint.py`).
- LOD1 keeps the vertices of the crown; at LOD2-3 `round_crown` in `lods.py` turns edges that cut into the parting.
- Tier colours after the native frames (`native_tiers.py`): A purple, B dark blood red, C near black (`dye` in `paint.json`).
- LOD2-3: the headband is a ring with every second section left out (a collapse broke it), gold bands and stone are kept, nails become part of the mitten.

## Release time
Native release .625 s (contact frame 5 of 8 in `sprite_attack_timing.yml`); the lead's limit for the clip is .81 s (speed-up at most 1.3). The Cast releases at frame 22 = .733 s, ratio 1.17.

## Numbers (installed GLB, `gates_final.sh`)
- Triangles: LOD0 11,911, LOD1 5,647, LOD2 2,548, LOD3 1,621; LOD2-3 lie above the usual aim for the ragged cape, the hair masses and the covered back faces. 89 joints. `check_glb.py`: no FAIL. Clips equal the clip table to 0.0 mm, seconds equal.
- Gaits: Walking stride 1.536 m, playback x1.01 / 1.11 / 1.22 (tiers A / B / C); Jog 2.594 m, x0.86 / 0.94 / 1.03. Both gait gates exit 0.
- Largest joint step per frame: body 33.9 degrees (Cast 9), cape 33.0 (Cast 16, Death 14). Wrists back at most 33, sideways at most 14.
- Floor: lowest -5.3 mm (corpse), cape never under it. One-shots start and end in Standing (0.0 mm).
- Stretch over 2.5: front locks 2.69 (Hit), shoulder piece 2.63 (Cast), nape 2.59 (Death), tunic 2.58 (armpit in the Cast).
- Cape inside the legs: 59.5 mm in Death 23, while she lands; Jog 6; corpse, Walking and Cast none.
- `see_through.py`, holes in 4.2 million rays: LOD0 48, LOD1 422, LOD2 489, LOD3 972.
- Skin (`wax.py`): face sd 42.9, fine 5.26; hands 32.3, 6.86; cheek 32.4, 4.26; neck 21.1, 3.32.
- Weak texels (`weak.py`): trunk 5.0 %, sleeves 8.3 / 5.4, hands 9, head 10.7 (under the chin, inside the collar), boots 7, leggings 6.6, heels about 26, gold bands about 58 (backs and undersides).

- Brightness of the hair in the same Blender light (median, front / side / back): LOD0 160 / 171 / 184, LOD1 157 / 169 / 182, LOD2 155 / 169 / 173, LOD3 150 / 167 / 167.

## Meshy credits
0 of 60 used.

## Cleaned up on 2026-12-24

2.9 GB to 1.2 GB. Gone and written again when needed: `work/repaint/own_*.npz` (`own_paint.py Body`, `own_paint.py Head`: always first), `work/maps/*_part.npz` and `work/lod0*.glb` (`build.sh`), `work/lod/baked.glb` (`final.sh`), `work/high.blend` (`high_blend.py`), `work/cand/` (`candidate.sh`), `work/clay.glb` (`export_clay.py`), unused donor samples (`donor.py`), and the test runs `b3_*`, `d1_*`, `d2_near`, `d3_near` in `review/ingame/` (`shoot.sh`; `ready_boards.py` and `headboard.py` need them shot again). Checked before the deletion: `own_paint.py` and `build.sh` give the same paint, maps and `lod0.glb` byte for byte; `high_blend.py` writes its scene again.

Keep: `work/before_install/`, `work/frozen/`, `work/before_points/`, `work/repaint/paint_*.npz` (projected before `move_points.py`, a new projection may differ), `work/lod/lods*.glb`, `open.npz` and `baked.glb.LOD*.json` (the reduction is not the same twice). In `review/ingame/`, `inst` and `inst_fight` show the installed new model; `before*`, `inst_attack`, `inst_mix` and `inst_old` show the old one. `bind.py` now also accepts rows that are already bound, so `candidate.sh` works after the install.

## `actors.yml` values (all three tiers, applied 2026-12-24 by `bind.py`)

`scale: 120.0`, `yaw_offset: -1.570796327`, `stride_length: 1.5361`, `run_stride_length: 2.5944`; standing `Standing`, walking `Walking`, `run: Jog`, no sprint; `attack_melee`, `attack_ranged` and `cast` all play `Cast` with `impact: 0.733`; hit `Hit`, dying `Death`, dead `Dead`, fidget `Fidget`. Sockets `palm_left: Socket_Palm_L`, `palm_right: Socket_Palm_R`; for ranged and cast both palms glow (`openyamm:fx/casting_sparkles`), release on `palm_right`. `upper_body_root: B_Spine`; look nodes `B_Neck`, `B_Head`, `max_yaw_degrees: 35`, `max_pitch_degrees: 25`, `min_pitch_degrees: -12`. No attachments. Skins `m294_a`, `m294_b`, `m294_c`.

## For the lead: regression case

`HeadlessOutdoorDiagnostics.cpp` has no case for this model yet (searched 2026-12-24: no `m294` in `game/`, `engine/` or `tests/`; `mm8_necromancer_actor_models_keep_tiers_and_dual_cast` is the MM8 necromancer `mm8_m472`). Values for a new one, read from the installed GLB and rows:

- Monsters 307, 308, 309 (Necromancer A / B / C), `worlds/mm7/models/actors.yml`, one shared asset `mm7_m294.glb`, material variants 1, 2, 3 = `m294_a`, `m294_b`, `m294_c`, no attachments.
- Clip table: Standing 3.0, Walking 0.9333, Jog 0.6667, Cast 1.3333, Hit 0.6, Fidget 3.3333, Death 1.4, Dead 1.0. There is no `Running`, `Sprint` or `Attack` clip: the run plays `Jog`, blow and shot play `Cast`.
- `stride_length` 1.5361, `run_stride_length` 2.5944; `impact` 0.733 for `attack_melee`, `attack_ranged` and `cast` (native release .625 s).
- Look limits: yaw 35, pitch 25 up, -12 down (`max_yaw_degrees: 35`, `max_pitch_degrees: 25`, `min_pitch_degrees: -12`).
- Nodes: body `Necromancer` with three LOD meshes, 89 joints, sockets `Socket_Palm_L`, `Socket_Palm_R`, `Socket_Gaze` (on `B_Head`); for the rig check `B_R_Finger52`, `B_CapeC6`, `B_HairC4`, `B_Flap2`.
- Height of the posed Standing 203.7 (1.698 m x 120; native frame 204), for the bounds 204 +/- 3.
- Not run by this agent.

## Lighter far levels and shadows (2026-12-24, candidate, NOT installed)

`work/reduce/mm7_m294.glb` = the installed file with new LOD1-3 and four new shadow meshes; visible LOD0, clips, skin, sockets and variants byte for byte the same. Triangles: LOD1 5,647 -> 5,027, LOD2 2,548 -> 2,238, LOD3 1,621 -> 1,455; shadows 11,899 / 5,557 / 2,370 / 1,451 -> 1,782 / 1,373 / 930 / 553.

- **`final.sh` still builds the heavy levels and shadows.** After any rebuild of the paint run `bash work/reduce/scripts/far_paint.sh <full glb> <out.glb>` (about 7 minutes): it takes LOD0 and its maps from that file, puts in the kept shapes of `work/reduce/keep/`, bakes the far maps of LOD2-3 again (`far_maps.py`), covers the open faces (`cover.py`, LOD2 in two rounds) and adds the shadows. The input must be a full GLB (LODs and shadow meshes in it), with the frozen mesh and UVs.
- After a change of mesh, weights or clips the kept shapes are worthless: `work/reduce/scripts/sh.sh <name>` (shadows from `work/final.npz` and `work/clips.npz`), then `SHADOW=<name> FROM=<full glb> work/reduce/scripts/far_final.sh <name>` (budgets are in that script).
- `work/` is git-ignored: keep `work/reduce/keep/` and `work/reduce/scripts/`.
- Head, hair, front locks, hands, headband and jewel hold the installed triangles; the cape too, except LOD2 (300 instead of 350). Tunic, leggings, boots, knee bands and shoulder piece went down. With a cape of 400 instead of 540 at LOD1 or 220 instead of 260 at LOD3 the trailing strip gets broad and slits open in the Cast seen from behind.
- Shadow meshes: position, joints and weights only. The cape is one middle sheet cast from both sides; it needs 560 of the 1,782 triangles, or its torn strips go.

## Torn costume, closer to the sprite (second task of 2026-12-24, NOT used: the user chose the mix, see "Final outfit")

Task: last section of `../opus_wave/lead_messages/mm7_m294.md`. State: LOD0 painted, shown in the game, waits for the user. Mesh, UVs, rig and clips unchanged; everything lies in `work/outfit/`, boards in `review/outfit/`.

- `outfit.py`: the whole costume as functions of the place on the body in metres, not of the atlas. Lists to edit: `FRONT` (tears of the tunic drawn by hand; about 95 smaller ones are sown), `HOLES` (left sleeve), `KNEE` (stockings), `HEM`, `STRIP`, `BAND` (heights of black cloth, bare thigh and band). `check` prints where skin lies.
- Rule: skin only on the right arm from the armhole out, in the holes of the left sleeve, on the thighs between .757 and .799 m (the hem is at .802) and in the torn spots of the stockings. Behind every tear of the tunic, under the hem and inside the tunic: opaque black cloth.
- `OUTFIT=1` switches `own_paint.py` (pentagram) and `compose.py` (costume, old seams grown over in the normal map) to `work/outfit/`; without it both build the installed maps as before (checked: all five body maps identical).
- `outfit_build.sh [own] [Body|Head]` makes `work/outfit/lod0.glb`, `outfit_candidate.sh` the private candidate `work/outfit/cand/cooked`, `outfit_shoot.sh` and `outfit_poses.sh` the game shots, `outfit_boards.py` the boards, `outfit_view.sh` a quick Blender picture, `outfit_skin.py` the numbers of the skin.
- `outfit_pose.py`: any moment of a clip from any side in the game, also from below (paused debug model, purple tier only).
- Skin numbers (0-255): hands 163, sd 32; right arm 152, sd 25; thighs 125 (shadow of the hem); holes of the sleeve 109.
- The thong round the right wrist covers the step where the sleeve tube ends about 7 mm off the wrist. Without it about 28 rim vertices would have to move in.

## Final outfit: untorn tunic and stockings (third task of 2026-12-24, ready to install, NOT installed)

User: tunic and sleeves as in the installed model, stockings of the torn version but untorn. Candidate with every level: `work/outfit/viewer/mm7_m294.glb`; boards in `review/outfit_final/`.

- `outfit_final.sh` (`nopaint` = without painting again): paints with `STOCKINGS=whole` (no torn spots, straight edge under the hem), then `outfit_mix.py` takes the installed maps and from the paint only leggings, boots and jewel, writes `work/outfit/final/maps` and `lod0.glb`. Region mask, tier ramps and eye glow are the installed files.
- `cape_shift.py`: the long cape goes back by up to 11.3 mm behind the right upper arm (25 points of LOD0, 12 mm in the function). One smooth function of the place in the rest pose, applied alike to `work/rig.npz`, `work/final.npz`, `work/frozen/final.npz`, LOD0-3 and the shadows. **These three sources are already shifted**; the ones that fit the installed model are in `work/before_cape/` (`cape_shift.py undo`). `work/reduce/keep/` is untouched, the shifted copies are in `work/outfit/final/keep/`.
- `outfit_levels.sh`: cape shift, lighter levels and shadows, new far maps -> the candidate (14 minutes). `outfit_gates.sh <glb> "0 1 2 3"`, `outfit_final_checks.sh <glb>` (gait, look limits), `outfit_proof.py <glb>` (texels against the installed file), `cape_arm.py` (cape in the arms), `net_test.py` (flicker of the net), `outfit_cook.sh <glb> <mount>` and `MOUNT=<mount>` for all game shots, `outfit_boards.py <full> <poses> review/outfit_final`, `outfit_levels_board.py`.
- Contact of cape and right arm below the shoulder piece, before -> after (deepest point, mm): Standing 4.4 -> 0, Cast 5.4 -> 0.4, Hit 19.5 -> 10.7, Death 24.2 -> 18.5, Fidget 21.5 -> 15.2, Walking 30.4 -> 29.9, Jog 30.5 -> 29.5. In the gaits the arm swings back through the hanging cape, as before.
- Net: 24 consecutive frames (1/60 s) of Walking and Jog, front and side, at 230, 380, 550 and 800 units, LOD0 and LOD1, each against the same frames with a flat stocking. The slow part (moire) stays below 0.9 of 255 levels, the tone of the leg changes by at most 0.2 from frame to frame, the pattern fades from sd 9 near to 3 far. Nothing softened. Film frames: `review/outfit_final/10_net_in_motion.png` (`net_strip.py`).
- Known: at one moment of Walking (.27 s) the top edge of the right stocking has a small tooth at the front, from the skin weights there, which the all-black leggings hid.
