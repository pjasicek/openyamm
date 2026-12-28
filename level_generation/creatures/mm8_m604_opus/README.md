# mm8_m604: ether knight (Ether Knight, Champion, Lord; ids 154-156)

Hand-modelled rebuild. Lead: lead H. Task: `../opus_wave/lead_messages/mm8_m604.md` (wins over brief and masters).

## What makes him recognisable
1. A mummified skull on a thin neck, carried far forward: bald high skull, blank pale eyes deep in dark sockets.
2. A nose hole, cords over hollow cheeks, an open mouth with a few teeth, a strong chin, pointed ears.
3. A few long pale strands of hair over temples, sides and nape.
4. A short torn mantle that stands off the shoulders, with a collar, holes and another colour inside.
5. A narrow pleated strip in front and a wider one behind, to just above the knee; never naked.
6. A dried dark leather-like chest with holes; two gold chains front and back down to a broad gold belt with red stones.
7. Uneven pale bandages on arms and legs with loose ends and dark gaps; tall and thin.
8. Braided gold armlets and ankle rings, star-shaped spiked knee guards tied on with cords.
9. Long bony hands, bare bony feet with toes.
10. A flame-shaped blade with barbs on both edges, gnarled dark red guard, knobbly pommel; held low across in front.

## Steps (all numpy steps by `./py <script>`)
| Step | Script | Out |
|---|---|---|
| 1 body from the MPFB base, fitted to the measured limbs | `dump_body.py`, `body.py` (`macro.json`, `tune.json`) | `work/body*.npz` |
| 2 head, sculpted as a field | `head.py fine` | `work/head.npz`, `head_info.npz` |
| 3 bandages, leather, bare skin | `wraps.py` | `work/skin*.npz` |
| 4 mantle, loin cloth, gold, hair, loose ends | `gear.py` | `work/gear_*.npz`, `chains.json` |
| 5 sword | `sword.py`, `gearlib.py` | `work/sword_*.npz` |
| 6 game mesh, skeleton, weights, grip | `low.py` (`budget.json`), `rig_mesh.py`, `grip.py`, `relax.py` | `work/low.npz`, `rig.npz`, `scripts/grip.json` |
| 7 body motion | `clips.py` with `clip_*.py` | `work/clips_body.npz` |
| 8 cloth | `cloth.py` | `work/clips.npz` |
| 9 clay GLB, gates, pictures | `export_clay.py`, `check_all.sh`, `shared.sh`, `poke.py`, `look_gate.py`, `boards.py`, `scripts/stopa_strips.sh`, `paths_board.py` | `work/clay.glb`, `review/stopA/` |

Order after a change of the shape: `gear.py`, `low.py`, `rig_mesh.py`, **always** `relax.py`, `scripts/run_clips.sh <clips>`, `scripts/run_cloth.sh [clips]`, `check_all.sh`, `shared.sh`, then `boards.py` and `scripts/stopa_strips.sh` for the pictures and `rows.py` for `actors_rows.patch`.

Cloth, in this order (`cloth.py`): pendulum, push out of the body, `drop()` (front strip in Death: a real strip falling on the body), `clear()` (joints carry the drawn cloth out by the shortest way), and in `pose()` `by_width()` and `steady()`: a strip folds about its width, no link twists more than 18 degrees a frame. Without the last two a link that folds back on itself flips by 180 degrees between two frames.
`poke.py` counts the skin seen in front of cloth (cm2 per frame); `G` is the spacing of its rays, not a tolerance.

## Limbs, game mesh against the sprite (mm, narrow and wide side; `boards.py limbs`)
| Place | Sprite | Mesh right | Mesh left |
|---|---|---|---|
| upper arm, middle | 105, 125 | 97-103, 121-125 | 87-101, 118-127 |
| upper arm close to the elbow (the script's place) | | 82, 97 | 80, 100 |
| forearm near the elbow | 80, 90 | 81, 91 | 81, 90 |
| forearm near the wrist | 62, 70 | 59, 67 | 58, 66 |
| thigh | 150, 200 | 149, 182 | 146, 180 |
| calf | 112, 118 | 113, 125 | 111, 123 |
| ankle over the ring | 74, 82 | 85, 97 | 84, 94 |

The ankle is 15 % too thick (the shin fills the ring there). Crown to sole in the stance 1.866 m, sprite 1.872 m.

## Look limits
30 degrees of yaw, 10 of pitch (`actors_rows.patch`); the installed 45 and 30 push the mouth into the mantle.

## The attack: eight points (REVIEW_PANEL.md, 2 A)
Donor `cutC` (key in `work/donor_clips.json`) of three auditioned (`review/stopA/7_audition.png`): the only one whose wind-up lies over and behind the head as in the sprite, and whose cut runs from high right to low left. `cutA` holds the sword out to the side, `cutB` bends the trunk far down and ends behind him, the installed clip turns its back on the victim and stands still twice.
1. Reads as a blow in half a second: wind-up 0 to .42 s, cut .68 to 1.12 s, hit .98 s, in the stance again at 1.733 s. No backhand.
2. Wind-up: sword behind and over the head, elbow bent, chest turned to his right, rear heel up from .4 s, free arm out to the front left.
3. Tip path: one arc from behind the head over his right side down to low left; at the hit the tip is 1.78 m ahead, 10 cm right of the middle, 1.87 m high, one frame later 1.82 m, 32 cm left, 1.27 m high, so the blade crosses the victim from shoulder to hip.
4. Edge: 10, 3 and 2 degrees off its motion at frames 28, 29 and 30; the sword turns at most 30 degrees in a frame.
5. Grip: closed fist, handle in the palm on every frame, wrist -8 to 34 back and -22 to 25 aside.
6. Weight: hips, chest, arm, tip peak in turn; the tip peaks at the hit frame (22 m/s), runs on for five frames and comes back over the low left. The slowest point of the return lasts two frames.
7. Hand and sword pass through nothing (`gates.py`; sword 24 cm from the head, 20 cm from the mantle). The mantle goes at most 6 mm into body or head, 12 cm2 of skin show in front of it for two frames of the wind-up (`poke.py`, frame 10). The upper end of the front strip lies 13 mm in the body, under the belt, in every frame.
8. Hands: the free one is open and flung up at the blow, never under its shoulder's shadow and 8 cm or more clear of the head.
Clip hit time against the native action: .98 of 1.0 s.

## For the lead: regression case
`mm8_ether_knight_actor_models_keep_tiers_sword_and_simulation` looks for the attachment path `mm8_m604_sword.glb` on node `Sword`. If the sword is installed as `mm8_m604_sword_opus.glb` the case needs that name. The nodes `B_R_Hand`, `Sword`, `Socket_SwordTip` and all eight clip names it asks for are in the new GLB (`Walking` and `Running` as second names of `Walk2` and `Jog`).

Three more notes: the cloth materials (mantle, both strips) are double sided and separate materials; the sword is a file of its own under a new name, `actors_rows.patch` carries it; `opus_wave/see_through.py` reads further names after the model as clips, so a mesh name there tests nothing.

## The accepted head (28 December)
`work/face_trial/` (shape.py, paint.py) is the head the user chose. `bash scripts/face_all.sh` puts it into `work/frozen/`, `work/rig.npz`, `work/maps/` and `work/before_reduce/` (face_in.py: always from the state before it, `work/bak_ready_face1/`; 35 unseen triangles of the neck under the mantle left out: LOD0 11,992) and makes the far shapes.
Then `uv.sh 1 2 3`, `bk.sh 1 2 3`, `ready.sh` in `scripts/reduce/`. LOD1 comes from LOD0 with lids as rings (`lidgrid`), LOD2, LOD3 and shadows from the first net of the head (`work/frozen/far_*`). Body, rig and clips are byte for byte the old ones.
Checks: `scripts/jaw_gate.py` (jaw against mantle, before and now), `scripts/eye_gate.py` (lids and eyes), `scripts/look_sweep.py`; board `work/face_trial/finalboard.py` -> `review/face/final_game.png`.

## Far levels (28 December): 3,439 / 1,350 / 881 triangles, shadows 1,200 / 999 / 599 / 386, sword 306 / 154 / 74 (sheets in review/lods/ show the head before the new face)

All numbers are in `scripts/reduce/levels.json`. `PY="../claude_shared/gltf_venv/bin/python -B -W ignore"`, everything from this folder.
1. `$PY scripts/reduce/shape.py <1|2|3> - work/reduce/s<n>.npz` (about 1 min): linings out, one collapse over posed frames with weights and least numbers per part (`qem3.py`), backs behind open cloth (`twins`). `pinch` closes the tunnels behind the cheek cords (without it the head keeps 348 triangles at LOD3). Hair locks are ribbons (LOD1 four segments, LOD2 two, LOD3 paint). `shrink` with `shrink_box` pulls the hips 6 mm in behind the rear strip at LOD3. Stones, chains, eyes and teeth are paint at LOD2 and LOD3.
2. `sword_far.py`: outline and tip first.
3. `LOCAL=1 bash scripts/reduce/uv.sh 1 2 3 sword1 sword2 sword3`, then `bk.sh` with the same names: own charts, textures from LOD0.
4. `shadow.py work/reduce/sh`, then `bash scripts/reduce/ready.sh`: everything into `export/`, `work/cand`, `ready/`. Always end with it. A new LOD0 is copied to `work/before_reduce/` first.
5. Candidates. LOD1 3,399: white dot in the middle lock of the hair (three segments let the skull through); 3,439 closed it. LOD3 800: hips through the rear strip, square head; 900 with more for strip and head: mantle short of backs (2,744 ppm seen through); 883 with more backs: clean (1,556 ppm). 700 not tried, because 800 already showed faults.
6. Tests: films with `private_game.sh`, `run_b.sh a` (films, sheets, see-through), `shadows.sh` (needs `shadows=true`, `model_shadow_quality=3`, it sets them), `switch_sheet.py`, `geomgate.py`. Sheets: `review/lods/`.

Seen through, all 406 frames: LOD0 15, LOD1 511, LOD2 727, LOD3 1,556 ppm. Deleted for space and made again by script: `work/private_game`, `work/repaint/proj_*.npz` (`./py project.py`), films.
