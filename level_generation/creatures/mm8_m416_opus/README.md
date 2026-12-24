# mm8_m416, pirate woman with crossbow (Opus worker)

State: **INSTALLED 2026-12-24** (review 5), accepted by the user and committed the same day. UVs of Body, Head and Quiver are **frozen** (`work/frozen/`, checksums in `uv.sha256`): never run `uv.py` again.

## Decisions
- Task: `../opus_wave/lead_messages/mm8_m416.md`. The lead's later answer ("Build A") is newer and wins over "both hands in every clip":
  1. Carry: the right hand alone holds the crossbow upright beside the shoulder in stand, walk, run, hit, fidget and death; the gloved left hand hangs free. In the attack the left hand comes up,
     closes round the fore-stock for aim and shot (native frames 3-4) and lets go again; on the stock it holds on every frame, no gap, no finger through it, nothing passed through on the way.
  2. Attack legs as on the sprite: right foot lifts, steps back into a braced stance for the shot, returns. Recoil kept.
  3. Upright crossbow against head, bandanna, hair and shoulder on every frame, also with the head turned in the engine's range; limit the yaw in the proposed binding if needed.
  4. Belt from the sprite: brown leather, round buckle, above the red sash; the quiver hangs from it on two straps at the right hip.
  5. Shoes from the sprite: tan shoes with straps over the instep under darker flared cuffs, two readable tones.
  6. Stand: feet as close as on `review/native_stand.png`, weight on one leg.
- Built at natural size (head top 1.715 m with bandanna); `export_clay.py` scales by K = 1.0751 to the installed 1.8453 m, so the binding scale stays as it is.
- Bow, bolt and strings are the installed ones; only the crossbow's handle is longer, so that the whole hand finds room on it (a new crossbow GLB at the export). The quiver is rebuilt.
- Unbound clips `Running` and `Jog` are left out (checked in all six rows: no row uses them).
- `scripts/warp.py` slims waist, hips and thighs (up to 18 % at the waist, 12 % at hips and thighs) on the game mesh, the quiver, the leg joints and the weights' body; `pack.py` gives the detailed parts the same warp for the bake.
- Hair: five wavy masses and two loose locks (`headgear.py`, LOCKS and `strand`); for the game mesh they are fused into one closed skin by `nets.py` before the reduction.
- Skin: `iron.py` slides and flips the game mesh over the detailed one, `normals.py` gives it the detailed mesh's normals, so nose and forehead shade clean.
- Right fist (review 4): `grip_fist.py` moves the crossbow in the hand 18 mm toward the palm along its normal, 10 mm toward the wrist, 0 mm along the handle, tilted by 3 degrees; all joints of the fingers close round it. `grip_thumb.py` lays the thumb over the
  middle joints of the first two fingers. The pad under the finger roots is about 20 mm thick and held the wood at the finger tips; `hollow.py` (called by `prep.py`) presses 26 hidden vertices of the palm in, only in `work/final.npz`; UVs and maps stay.
  `grip.json`: `R` = the fist, `R0` = the first grip the clips were made for, `L` = left hand on the stock (`grip.py L`: LT 45, LP -33, LZ .238, LG .0025). `carry()` in `anim.py` turns one into the other: the crossbow stays at its place, the hand comes to it.
  Turning the handle in the hand by more than 3 degrees is not possible: the butt of the stock then meets the upper arm or the vest.
- Left wrist: hand rolled round the stock and elbow lowered (`elbow()` in `shots.py`).
- Right hand 20 mm along the handle (review 2): does not work and is dropped: inward the stock hits the first finger, outward the little finger closes past the end.
- Trousers fall straight; the lock in front of the left ear is a soft strand; the scalp over and behind the ear is painted as hair root.
- Colours were darkened after the first look in the game (linen nearly white, shoes like skin, face pale); the numbers are in `scripts/tune.json`.
- Far levels: linings of bandanna and vest stop at LOD1 (reduced ones stick out under the band and at the armholes); instead `cover.py` turns copies of the open faces, so LOD2 and LOD3 leave it about 60 to 120 triangles. The buckle is a drawn ring (`ring()` in `lods.py`), the right hand is a mitten and a thumb. LOD1-3 have normals of their own, split where one would point away from its triangle (`far_normals.py`). The review renders (`view.py`, Cycles) paint a few triangles of LOD1-3 black (tip of the sash, inner left thigh, cuff, lapel); cause not found, normals and UVs are right in the file, `flat=1` and the game show them clean (`review/stopB/7c_game_lod3_sides.png`).
- The carried GLBs are y-up: the `Crossbow` node is turned for that in `export.py`.
- Armpits: skin under the vest moves with the vest (`rig_mesh.py`); the left fold is lifted above the armhole (`low.py`).

## Pictures the design follows
`references_hd/` (masters, `05_boots.png`, `05_belt.png`), `references_head/` (head masters in the working frame), `review/native_*.png` (sprite), `review/ingame/before*/` (old model in the game).

## Build (from this folder; `T=8` sets the threads)
1. `./py body.py`; `bash scripts/face.sh fit` (face fit, marks, head) or `bash scripts/face.sh` (marks and head only)
2. `./py suit.py`; `./py garments.py` (vest, belt, sash, trousers); `./py boots.py`; `./py headgear.py` (bandanna, hair, gauntlet)
3. `./py low.py` (game mesh, budgets in `scripts/budget.json`) -> `work/low.npz`; `./py quiver.py`; `./py rig_mesh.py` -> `work/rig.npz`
4. Only after a change of hands or crossbow: `./py grip_fist.py write top=1 sh=10 dz=18 tz=0 ty=3 a1=35`, `./py grip_thumb.py` (enter the chosen row in `scripts/grip.json`), `./py grip.py L`, then `rig_mesh.py` again. `grip.py R` and `grip_right.py` are older right hands: do not run them (`grip_right.py` is still read by `grip_fist.py`)
5. `bash scripts/allclips.sh [clip ...]` -> `work/clips.npz` (`clips.py` + `shots.py`, cloth in `cloth.py`, mesh test in `clash.py`; Standing runs first, the one-shots start and end in it)
6. `bash scripts/stopa.sh`: clay GLBs `work/clay.glb` and `work/clay_body.glb`, check_glb, see-through, both gait gates, head turns, mesh test, all boards in `review/stopA2/` (`boards.py`, then `boards2.sh`); logs in `work/logs/`. `review/stopA/` holds the pictures of the first stop
   `bash scripts/final_a2.sh` runs steps 5 to 7 with `rig_mesh.py` first (about 3 minutes, start it in the background).
7. Also: `./py pit.py` (back faces at the armpits), `./py ends.py` (ends of clips, loops, planted feet, floor), `./py poke.py` (skin through the vest), `./py see.py` (see-through with the quiver)
8. Done once, not to be repeated: `uv.py` (frozen layouts in `work/frozen/`), `uv_out.py` -> `work/geo_<set>.npz`, `bake.py` (normals, `_cav.png` = near AO of the detailed surface, `_ao.png` whole figure; run through `scripts/bl.sh <cap> <script> ...`).
   Paint: `scripts/views_run.sh` renders 12 sets, `scripts/codex_repaint.sh <set>` has them painted (brief `references_repaint/CODEX_BRIEF.md`, results `references_repaint/*.png`).
9. `./py crossbow_glb.py` -> `work/export/mm8_m416_crossbow.glb`: the installed crossbow with the longer, thinner handle on all four LODs, same name, UVs and texture (only the six rows of this model use it).

10. `./py attach_glb.py` -> bolt (moved to its nock, scaled) and quiver (own 512 maps, LODs 544 / 366 / 161 / 83) in `work/export/`; the string halves stay as installed.
11. `bash scripts/paintmaps.sh [Body Head Quiver]` (2 min): `project_paint.py` (painted pictures onto the UVs) and `compose.py` (grade from `tune.json`, tier ramps from `native_ramp.json`, face and hair in `face_paint.py`) -> `work/maps/`. After an edit of `tune.json` or `face_paint.py` only `compose.py <set>` and then `compose.py ramps`.
    Preview in numpy: `./py relief.py OUT.png paint res=640 front face eyes vest ...`.
12. `bash scripts/final.sh` (7 min): `prep.py`, `export.py`, tiers, LOD1-3 (`lods.py`, budgets inside), normals of the far levels (`far_normals.py`), their maps (`far_maps.py`), open faces covered (`cover.py`) -> `export/mm8_m416.glb`. `KEEP=1` skips the search for open faces when only textures changed.
13. `bash scripts/farboards.sh`, `bash scripts/stopb.sh <name>` (candidate in the game without installing, gates, see-through per LOD), `bash scripts/stopb_boards.sh`, `bash scripts/weak.sh` -> `review/stopB/`; `./py gameboards.py <name>` puts the game shots together there (7 and 8).

Looks: `./py shot.py low OUT.png front,tq,left,back,btq size=1.75 at=0,0,.86 res=900 cull=1` (magenta = back faces); `./py strip.py clips OUT.png <clip> n=8 size=1 res=300 views=0:0,60:10 cull=1 follow=B_Spine1`.

## Clips (30 fps, from t = 0)
The keys are resolved from `work/donor_clips.json` (git-ignored; copies of the rows in `work/backup/`).

| Clip | Seconds | Source | Note |
|---|---|---|---|
| Standing | 3.0 | MM9, key `stand` | feet set as on the sprite, right hand carries the crossbow |
| Walk2 | 1.267 | MM9, key `walk` | stride 1.346 |
| Walking | 0.8 | MM9, key `run` | used as the run of tier A and the Wimpy rows, stride 1.659 |
| Jog2 | 0.767 | MM9, key `jog` | stride 2.266 |
| Sprint | 0.667 | MM9, key `sprint` | stride 3.304 |
| Attack | 1.2 | hand-made on the stand after native frames 1-8 | neither MM9 nor LoMM has a usable crossbow shot; shot at 0.5 s |
| Hit | 0.8 | MM9, key `hit` | crossbow drops to the hip, left arm flies out |
| Death / Dead | 1.7 / 1.0 | MM9, key `death` | legs up and over backwards, like the native frames |
| Fidget | 3.0 | hand-made on the stand after the native frames | left hand sets the buckle straight |

## Results at STOP B, second round (2026-12-24)
| | LOD0 | LOD1 | LOD2 | LOD3 |
|---|---|---|---|---|
| Body | 11,985 | 5,454 | 2,300 | 1,300 |
| Crossbow | 2,342 | 1,183 | 593 | 295 |
| Quiver | 544 | 366 | 161 | 83 |
| Rays seen through the body, of about 4.3 million | 90 | 299 | 1,497 | 2,652 |

- check_glb: no FAIL. Every clip in the GLB has its length and lies 0.0 mm off the solved one (`verify_glb.py`).
- Mesh test, 14 pairs, every frame of every clip: clear, the sash end included.
- Loops and one-shots close to 0.01 mm; lowest point 0.7 mm under the floor (Death); the planted right foot slides 6.2 mm in Attack (`ends.py`).
- Left hand on the fore-stock: at most 0.1 mm off its place on frames 10-16; wrist bent 32 back during the hold, 36 forward for a moment on the way back; Fidget 33.
- Head turned by yaw 40 and pitch 25: clear in all living clips; the yaw limit stays. (Attack: the right lock leans 12 degrees off the stock while she aims.)
- Skin through the vest (`poke.py`): 4.5 mm on two frames of Death, 0.8 mm in Attack, else none (first stop: 24.9 and 13.8).
- Gait: bob gate passes for all four gaits; stride gate passes for all six rows with the runs named below. (`gait.sh` run=Jog2 ends with exit 1 only because it also tests the Wimpy rows A and B with a run they do not use.)
- Textures: Body 2K, Head 1K, Quiver 512. Body atlas 74 %, stretch p90 1.19; Head 70 %, 1.19. `review/stopB/10_weak_texels.png`: red = no picture saw it well (eyes, which are drawn, under the chin, under the band, inner fingers, armpits, soles).
- Waxy-skin check (`wax.py`): hands sd 23.0 (target 14), arms 28.3, face sd 29.2 (20), face detail 5.95 (4.5); all above target.
- Pictures of this round: `review/stopB2/` (right hand from three sides and in the shot, Dead from her right side, figure and shoes, the hand and the figure in the game).
- Colours of this round (`tune.json`): shoes 74/44/22 on the map (luma .188, strap .134, cuffs .212; on the figure the shoes stay lighter than the cuffs), arms and hands one hue (`hue`), sat .55. First setting 122/77/41 was still too light in the game.
- Quiver in Death and Dead: never under the ground (Dead: 14 to 197 mm above it), 6 % of its points inside the trousers; it lies at her right hip and is hidden behind the thigh when one looks from her feet. Nothing changed.
- Black triangles in Cycles at LOD1 to LOD3: also there in `work/lod/baked.glb`, so before `cover.py`; the turned copies are not the cause. Unlit they are gone, the game shows none. Cause still open.
- Mouth and eyes of LOD2 and LOD3 at two times size: clean, no dark blot (`6b_face_lod2.png`, `6b_face_lod3.png`).

## Not good yet
- Right wrist bent sideways 24 to 25 degrees in the stand (28 before), up to 41 for a moment in Hit; bent back 33.
- Under the closed fist up to 4.4 mm of the handle still cuts the roots of the fingers; hidden by fingers and palm.
- The left thumb opens by 40 degrees in one frame when the hand lets go after the shot (Attack frame 16, limit 35).
- Dark pinhole in the hollow of the left ear, a dark wedge at the right elbow bend.
- LOD2 and LOD3: the right hand is a mitten round the handle. Only visible when the level is forced close up.
- The crossbow's handle is a plain dark wood without grain.
- LOD0: 666 triangles have a corner normal that points away from them (thin edges and linings, taken from the detailed mesh); nothing seen in the game.

## Installed (2026-12-24)
- `scripts/install.sh LEAD_SAID_INSTALL`: `mm8_m416.glb`, `mm8_m416_crossbow.glb`, `mm8_m416_bolt.glb`, `mm8_m416_quiver.glb` through `tools/install_model.py`; six rows of `worlds/mm8/models/actors.yml` (`scripts/bind.py`, 16 lines, strides only; diff in `work/installed_diff.txt`).
- Nothing else uses these files: only the six rows in the whole of `assets_dev`. The two string halves stayed.
- Validation: 1,382 descriptors on 420 models, 0 refused. Game runs on the installed files without load errors: `review/ingame/inst_near`, `inst_attack`, `inst_dead`, `inst_fight` (ids 184-186); boards in `review/installed/`. The flaming arrow in the shot is right: `ArrowF` in the monster table.
- Backup: `work/before_install/` (19 files: sources, cooked models, their textures, `actors.yml`).
- **Back to the old model**, from this folder: `../opus_wave/shared.sh python3 -B scripts/backup.py restore`, then the validation (`./build/game/openyamm --headless-validate-actor-models --all-worlds` from the repository root). Other rows of `actors.yml` stay as they are then. The new cooked textures stay behind unused.
- 7 old cooked textures are no longer used by any model in `assets_dev/worlds/mm8/models`; left in place (they are in the backup too).
- Checksums (sha256, source and cooked):
  - `assets_source/worlds/mm8/models/mm8_m416.glb` 2000d0e5341788e33b49b7ab019da708b4944734b59059fe830cc61c3e2110c6
  - `assets_dev/worlds/mm8/models/mm8_m416.glb` 75e1f4b5cdd4ee3ab6c47c2e1de7a090f5b6612decbcfb79942366f874a16dca
  - `assets_source/worlds/mm8/models/mm8_m416_crossbow.glb` ab2d77e4f95bbf5bc2e8e4828fb7ffabd329e6e5834050aa58ae393e85e0ee60
  - `assets_dev/worlds/mm8/models/mm8_m416_crossbow.glb` 149d1819cd9fa1715b1eb8bdbbafe27cd06fd1f9469bacba0863bc4e29958be9
  - `assets_source/worlds/mm8/models/mm8_m416_bolt.glb` e164a24b2a02b20a8a31e2bcef7f851858423559d2d5276e367d5ad47dc57dad
  - `assets_dev/worlds/mm8/models/mm8_m416_bolt.glb` 4e4dd85e78a9a0b37889d0b4a334f78efae20890f2b6de3fb23d5ad064d48463
  - `assets_source/worlds/mm8/models/mm8_m416_quiver.glb` 303b1590f52e5ce5a9c39cfa82496e21a600f9e7ceeefa3e236df022a3d8a0f1
  - `assets_dev/worlds/mm8/models/mm8_m416_quiver.glb` 62bfc4fa8e063ad5d9af547052bc876215c2e54d3bccf2e23b1a6454ebf984ba
- Left to the lead: `cooked_check.py`, `build_ledger.py`, the job list, the regression case below, the commit (the four sources are tracked in `assets_source`).

## Lighter LOD2 (2026-12-24): INSTALLED

Rules: `../opus_wave/REDUCTION_BATCH2.md`. Installed file: `work/reduce/set/mm8_m416.glb` (sha256 source f163d3478b3cedc7..., cooked d7b7be792ea9c1db...; before 2000d0e5... and 75e1f4b5...). Only LOD2 of the body and its shadow differ from the file before; every other mesh, the skin, clips, nodes and LOD0 pictures are byte for byte the same (`scripts/reduce/levels.py`). Crossbow, bolt and quiver stay as installed.

| Level | Before | Tried | Result |
|---|---|---|---|
| Body LOD1 | 5,454 | 4,800 / 4,280 | kept: spot on the cheek, broken buckle ring; at 4,280 a pale crack in the trouser seam. With face, hair, hands, buckle and sash held only about 7 % is left to save |
| Body LOD2 | 2,300 | **1,900** / 1,650 | **1,900**, shadow 2,178 -> 1,801; step from LOD1 13.32 (was 12.37, +7.7 %) |
| Body LOD3 | 1,300 | 1,000 / 850 | kept: 1,000 opens the knee of the trousers (710 see-through hits at the calves instead of 35) and turns a tail of the headscarf inside out; with the small parts held under 8 % is left |
| Crossbow | 2,342 / 1,183 / 593 / 295 | 950, 760, 1,000 / 448, 340, 480 / 220, 160, 240 | kept: loses the lever or the nub of a bow tip; with those held (`scripts/reduce/crossbow.sh`) the front block turns dark and the handle's flat end round |
| Bolt | 194 / 84 / 40 / 16 | 82, 64 / 32, 26 / 14, 10 | kept, a few triangles at most |
| Quiver | 544 / 366 / 161 / 83 | 299, 250 / 126, 102 / 62, 50 | kept: the white vanes or whole arrows vanish |

- Rebuild: `scripts/reduce/build.sh final 5480 1900 1300` (budget `work/reduce/final/budget.json`), then `scripts/reduce/splice.py work/reduce/final/body.glb work/reduce/before/source/mm8_m416.glb work/reduce/set/mm8_m416.glb` with the names `PirateCrossbowwoman_LOD1`, `_LOD1_Shadow`, `_LOD3`, `_LOD3_Shadow` (the decimate is not repeatable to the last bit, so the kept levels are copied from the installed file). `scripts/final.sh` alone brings the heavier LOD2 back.
- Checks: `scripts/reduce/check.sh` -> `work/reduce/set/gates.txt`, `see.txt`; films `scripts/reduce/finalfilm.sh`; sheets in `review/reduce/`.
- See-through of LOD2 over all clips: 2,003 of 4.24 million rays (installed 1,497); a third of the new ones at the thin sash end, the rest spread over trunk and head; none visible in the pictures.
- Install and way back: `../opus_wave/shared.sh python3 -B scripts/reduce/install_reduced.py f163d347`, with `back` in place of the checksum to put `work/before_reduce/` back (source, cooked file, export, 24 pictures, `sha256.json`; never delete). `actors.yml` did not change.
- After the install: 1,382 descriptors on 420 models, 0 refused (`work/logs/validate_reduced.txt`); no jump at the switches (`review/reduce/8_switch.png`); walk, shot and death in motion at LOD2 clean, no holes at the sash end (`review/reduce/6_moving_*.png`).

## Lighter shadow meshes (2026-12-24): INSTALLED
Installed file: `work/reduce/shadow/s.glb` (sha256 source bef0d34bfd9b277f..., cooked 5e20f597ddecc6b4...) = the file of the section above with new shadow meshes of the body: 11,934 / 5,347 / 1,801 / 1,235 -> 1,999 / 1,300 / 850 / 497 triangles. Colour meshes, skin, clips and nodes are the same; crossbow, bolt and quiver keep their own shadows.

- Build: `../lod_repair_claude/venv/bin/python -B scripts/reduce/shadow.py work/reduce/set/mm8_m416.glb work/reduce/shadow/s.glb`. It drops parts that give no outline (eyes, laces, straps, belt, knot, lapels, linings; from S2 also collar and scarf knot, at S3 also loose strands and soles), collapses the rest over 35 poses, then moves corners inwards behind LOD0. Closed pieces that this turned inside out step less far; flat ones go.
- Gates (`work/reduce/shadow/gates.txt`): no FAIL, 0 inverted parts. Points more than 2 mm in front of LOD0: 0.36 / 0.51 / 1.18 / 2.57 %, worst 6.3 / 8.0 / 11.0 / 16.0 mm.
- Films: `scripts/reduce/shadowfilm.sh <run> <time>` (it rebuilds the test models), then `shadowsheet.py`; numbers in `work/reduce/shadow/spots.txt`, sheet `review/reduce/7_shadows.png`. A baked map has one fixed sun whatever the time, so the 8:30 and 16:00 suns need `LM=video.lightmaps=false`.
- Sun of the map: at most 0.15 % of the body's pixels differ, largest patch 29. At 8:30 and 16:00: at most 1.5 %, largest patch 183 pixels (level 2, Death), a thin line along the light border on the trousers. No spots or leaks seen.
- Install and way back: `../opus_wave/shared.sh python3 -B scripts/reduce/install_shadow.py bef0d34b`, with `back` in place of the checksum to put `work/before_shadow/` back (27 files, `sha256.json`; never delete). `actors.yml` did not change. `scripts/final.sh` alone brings the heavy shadows back.
- After the install: 1,382 descriptors on 420 models, 0 refused (`work/logs/validate_shadow.txt`); no jump at the switches (`review/reduce/8_switch.png`).
- Feet: `film.py` freezes the game and puts all bodies at one height (z 62) over sloping ground, so they hang above the grass on `7_shadows.png`. In the normal game (`scripts/reduce/normal.py`, `feet.py <other monster id>`) she stands on the ground and the shadow starts at the boots, as with another installed pirate: `review/reduce/9_feet_normal_game.png`. The dots on the corpse in "death 4" are the loot sack fading in.

## Binding (all six rows, as installed)
Scale, yaw, look nodes and limits, `bolt_tip: Socket_Bolt`, impact and release at 0.5 s and all clip names stay. `stride_length: 1.346`. `run_stride_length`: 1.659 with `Walking` (normal A, Wimpy A, B, C), 2.266 with `Jog2` (normal B, C).
`sprint_stride_length: 3.304`. Clips left out: `Running`, `Jog`.
Installed together: `export/mm8_m416.glb` and, from `work/export/`, `mm8_m416_crossbow.glb`, `mm8_m416_bolt.glb`, `mm8_m416_quiver.glb` (same names as today, new geometry). The two string halves stay.

## For the lead: regression case
`mm8_female_crossbow_pirate_actor_models_keep_tiers_equipment_and_release`: mesh node `PirateCrossbowwoman`; clips and durations as in the table; attachment nodes `Crossbow` (under `B_R_Hand`), `Bolt`, `StringL`, `StringR`, `Socket_Bolt` (under `Crossbow`), `Quiver` (under `B_Pelvis`);
the bolt has scale 0 from 0.5 s until just before 1.05 s, so the samples at 0.3 (shown), 0.7 (hidden) and 1.15 s (shown) hold. The `Bolt` node now sits at the string's nut, not at the crossbow's origin: a check of its rest translation would need the new value.
Triangle counts per level change for the body, the crossbow and the quiver (see Results).
