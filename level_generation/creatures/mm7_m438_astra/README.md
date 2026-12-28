# mm7_m438_astra: MM7 zombie (Zombie A, B, C), rebuilt by hand in Blender

Lead F with one Astra worker (Codex `gpt-6.3-astra`, xhigh), started 2026-12-26. Rules: `../opus_wave/BATCH6_NOTES.md`. Task and reviews: `../opus_wave/lead_messages/mm7_m438.md`. Installed 27 December 2026 and committed 28 December on the user's word.

| Step | State | Files |
|---|---|---|
| Set-up, task | done 26 Dec | `lead_briefs/S1.md`, `review/lead_native/` |
| STOP A (shape, rig, clips) | Claude round: STOP C1 (grey, after the first review by three) accepted 26 Dec with eight corrections (`review/final/lead_answer_C1.md`), done; painted, STOP C2 reached 27 Dec; not installed | `review/stopA/REPORT.md` |
| STOP A2 (MPFB anatomy and motion) | reviewed 26 Dec, design and clips retained | `review/stopA2/REPORT.md`, `review/stopA2/SHA256SUMS` |
| Round 3 | Ten fixes complete and shoulder tests clear, UVs frozen | `review/stopB/` |
| STOP B (textures, LODs, game pictures) | reviewed, UV occupancy accepted | `review/stopB/REPORT.md` |
| Round 4 · STOP B2 | reviewed 26 Dec, accepted except for skin colour and contrast | `review/stopB2/REPORT.md` |
| Round 5 · STOP B3 | skin grades and game checks complete, stopped for lead review | `review/stopB3/REPORT.md`, `ready/sha256.txt` |
| Claude round · STOP A | 26 Dec, accepted by lead F with nine corrections, all done | `review/claude/stopA/`, `CLAUDE_FIXES.md` |
| Claude round · STOP B | 26 Dec, near model painted, three tiers, game pictures; review pass 1: not yet (20 points). No far levels, no shadows | `review/claude/stopB/`, `ready/`, `CLAUDE_FIXES.md` |
| Claude round · STOP C1 | 26 Dec, points 1 to 15 (shape and motion) repaired, grey; waits for lead F, then paint (STOP C2) | `review/claude/stopC1/`, `export/`, `CLAUDE_FIXES.md` F35 to F55 |
| Claude round · STOP C2 | 27 Dec, painted near model, points 16 to 20 of the first review, all gates; waits for lead F and the three reviewers. No far levels, no shadows | `review/claude/stopC2/`, `ready/`, `CLAUDE_FIXES.md` F68 to F75 |
| Claude round · STOP E | 27 Dec, second review repaired on the shorter plan (`../opus_wave/lead_messages/leadf_faster_20261227.md`), LOD1 to LOD3 and shadows built; accepted by lead F. Nothing installed | `review/claude/stopE/`, `ready/`, `CLAUDE_FIXES.md` F76 to F85 |
| Shown to the user | open | |

Session id: `01a2b070-8d9f-7263-af27-4be6c7b306bd` (also in `work/session_id`). Rounds: `../opus_wave/leadf_run.sh mm7_m438 <round> <brief>`; log `astra_run_s<round>.log`, PID `astra_s<round>.pid`, last answer `astra_last_message_s<round>.md`.


## Blood spit while idling (28 December 2026, user: "zombie spit blood - sure")

The sprite coughs up blood in its idle clip (frames fc to fe). Now an effect does it: `openyamm:fx/blood_spit` in `engine/effects/authored/library.yml`, played by the clip event `fidget` of the three
Zombie rows on the socket `mouth` (a point on `B_Head`), at the two coughs (0.63 to 0.90 s and 1.10 to 1.24 s). No engine code. An effect has no facing, so the blood falls straight down; at both coughs the
mouth is 6 cm in front of the chest. Scripts: `scripts/spit/` (`build.py mount` for a private test folder, `shoot.py` for pictures). A longer or shorter Fidget needs new times. Pictures: `review/spit/`.
## Claude round, STOP E (27 December): the finished package

`ready/` (sums in `ready/sha256.txt`): body `444fd3aa`, severed forearm `dd840a85`, actor patch unchanged (`e81bb4cd`); how to install: `ready/INSTALL.md`. Accepted by the lead on 27 December; after that only normals of length 0 and doubled faces were repaired (F85), the version before is `work/before_check/`. The version of the second review is `work/before_final2/` (read only).

| Triangles | LOD0 | LOD1 | LOD2 | LOD3 | shadows |
|---|---|---|---|---|---|
| Body | 11,746 | 3,599 | 1,497 | 897 | 1,197 / 997 / 597 / 347 |
| Severed forearm | 1,039 | 519 | 269 | 135 | - |

- Near model: `shape3.py` (shin, knee patches, ankle, limb widths) and `patchfix.py`, both after the UV freeze; order of all scripts on top of `CLAUDE_FIXES.md`.
- **Far levels: `far3.py`**, from the near mesh, never from Astra's old far levels. Small pieces go (teeth, eye, ribs, tendons at LOD2 and LOD3) and are painted onto the surface behind them; every open edge is closed with a lid; one reduction over positions and skin weights with more weight on head, hands, joints, inner thighs, stump and shin; belt as a three-sided tube, 1.3 times thicker at LOD2, 1.9 times at LOD3. Own colour, region mask and ORM pictures, 1024 / 512 / 256 (forearm 512 / 256 / 128), taken from the near model's paint. Three tiers on every level. Shadow meshes lie 2 mm inside. `tx_export.py --ready` writes them all.
- Gates: `review/claude/stopE/*.txt`. New: `clothgate.py` (what comes through whole cloth, every clip at 120 Hz), `corpse.py` (height of each lying part), `farlook.py` (far against near at the size shown). `clear.py` prints millimetres; **its values in earlier reports were centimetres**. Its column "patch through cloth" stops at 25 mm and is not a test.
- `../opus_wave/check_glb.py` on both files of `ready/`: no FAIL. It still notes one doubled face in the head of the near model and two loose fragments in the first shadow mesh; both left as they are.
- Boards: `stope.py`, `farlook.py`, `boards.py`.

### Known (left as they are on the shorter plan)

- Near the player (under about 2 m): the hole in the cheek is a fairly even oval ring; the upper edge of the headband has small jags; a hard ledge at the front base of the neck; the cut shreds on the shin have open ends (the 89 rays at `B_R_Calf` in `see_through.txt`).
- The club arm rises earlier in the walk than on sprite frames c and d (two tries).
- Torn arm 16 % flatter than the sprite from the side; left elbow and forearm 11 to 12 % narrower from the front, the left wrist 19 % wider than the sprite in Attack at .40; right shin half way down 25 % wider from the side in Walk .90, 13 % narrower in Walk .30.
- The upper left arm sinks up to 21 mm into the armpit at Attack frame 30 (skin into skin).
- LOD2 and LOD3: ribs and face are paint only.
- From STOP C2: skin and brown cloth darker than the sprite in the dungeon, wet blood bright in full sun.
- Point 9 only partly: heel of the corpse and rope ends are laid down, the sideways jerk of the forearm at Death frames 11 to 13 was not looked at again.
- `see_through.txt`: 101 of 3.8 million rays at the near model, 0 at LOD1 and LOD2, 3 at LOD3 (left hand).

## Claude round, STOP C2 (27 December)

`ready/` holds the painted near model (sums in `ready/sha256.txt`): body 11,722 triangles (`16e46114`), severed forearm 1,039 (`0620c029`), actor patch unchanged (`e81bb4cd`). **No far levels, no shadow meshes: not to be installed.** The version the first review saw is `work/before_final1/` (read only). Nothing in `assets_dev`.

- Sheets: body 2048 (70.7 % used), head 1024 (70.9 %), forearm 1024 (72.8 %); normals the same, ORM and region mask 1024. One mask (trousers, headband), three ramps; blood stays out of it.
- Materials carry `openyamm_specular_mask`: the red channel of the ORM picture is the strength of the gloss (F72). Without the mark the engine lays a grey film over everything.
- Colours: `scripts/claude/tune.json`, set in the game beside the original sprite. `game.sh day dungeon day_back dungeon_back fight look`, then `boards.py`, `gamelum.py`. The sprite and the installed model once: `game.sh day_sprite day_before dungeon_sprite dungeon_before day_back_sprite dungeon_back_sprite`.
- Shape after the UV freeze: `softplaces.py` moves points only (neck, elbow, waist, ankle bone, hip patch); `tx_collar.py` adds 42 triangles to the forearm.
- Paint: 16 sets in `references_repaint/`; the flesh of the shin was painted three times, the finished stump was the style picture that worked.
- Boards: `boards.py` (game), `stopc2.py <folder> a` (beside the sprite), `tx_zoom.py` (any close-up), `../opus_wave/compare_viewer.sh mm7_m438`.
- Gates: `review/claude/stopC2/*.txt`. Rebuild order: top of `CLAUDE_FIXES.md`.

## Claude round, STOP C1 (26 December)

Shape and motion after review pass 1 (`review/final/merged_1.md`), grey, in `export/` (body 11,980 triangles, forearm 997). `ready/` is still the painted version the reviewers saw; a copy with its scripts and meshes is `work/before_final1/`.

- Shape: head (`headform.py`), stripped shin and stump (`flesh.py`), ribs, flank, band, shin bones (`solids.py`), closed legs in the trousers and soft shoulder weights (`assemble.py`), mirrored shorter club (`common.py`).
- Motion: `blow.py` (Attack), `stance.py` (stand, corpse, thrown club, rope ends, walk knees). Lengths, hit time 0.600 s and strides unchanged.
- Gates in `review/claude/stopC1/*.txt`, made by `clear.py`, `coverage.py`, `energy.sh`, `thickness.py` and the shared `toe_drag.py`, `scan.py`, `gait_gate.py`, `see_through.py`.

## Claude round, STOP B (26 December)

`ready/` holds the painted near model: body 11,986 triangles, severed forearm 1,278, actor patch unchanged. **It has no far levels and no shadow meshes yet**, so it must not be installed. Astra's STOP B3 is kept in `work/before_claude/`. Nothing in `assets_dev`.

- Sheets: body 2048 (71.9 % used), head 1024 (66.9 %), forearm 1024 (70.1 %). One region mask (trousers and headband) with three ramps; blood stains stay out of the mask.
- 70 paint pictures in `references_repaint/`, brief `references_repaint/CODEX_BRIEF.md`. No Meshy.
- Colours are set in the game beside the original sprite: `scripts/claude/game.sh day_sprite day_before day dungeon_sprite dungeon_before dungeon`, then `gamelum.py`.
- Clips changed in this round: Attack (new, F1, F30), Hit (left leg, F31), Standing and Fidget (club hand 18 mm higher, F17; Death only at its start). Lengths, hit time 0.600 s and strides are unchanged.
- Rebuild order: top of `CLAUDE_FIXES.md`.

## Claude round, STOP A (26 December)

`export/` holds the new grey body (11,899 triangles) and forearm (1,248). `ready/` and `assets_dev` are still Astra's STOP B3. No UVs, paint, far levels or shadows yet.

- New: trousers (cloth run, real holes, torn hem), shin, tendons, stump, club end, ribs, rope, headband with knot, wounds and veins in the detailed skin, limb widths, clip Attack.
- Kept: face (at most 1.7 mm changed), topology of head, trunk, arms, hands and feet, skeleton, sockets, all other clips byte for byte.
- Attack: 1.70 s, hit on frame 18 = 0.600 s, both unchanged, so no row and no timing entry changes.
- Rebuild: `scripts/claude/`: `sim.py` (Blender, `leadf_heavy.sh`), `flesh.py` (`claude_shared/partuv_venv`), `skin.py`, `blow.py C`, `assemble.py`, `clay.py`. Needs `work/c/meshopt.so` (meshoptimizer from `build/_deps`) and `work/attack_donors.json`.
- Walk2 is over the general limits for head travel and nod on purpose (the sprite's heave), Jog and Sprint for nod (14 against 7 degrees). Same clips as accepted at STOP B3.

Limbs against the sprite, difference in % (`thickness.py`, one sprite pixel is about 5 %):

| Limb | Before (this round's first mesh) | Now |
|---|---:|---:|
| Neck, back / side | -27 / +5 | -9 / +5 |
| Waist / hips | -15 / -9 | -4 / -3 |
| Left elbow / forearm / wrist | -18 / -15 / -54 | -5 / 0 / -32 |
| Thigh right / left, front | -9 / -6 | -6 / -5 |
| Left knee / calf / hem, front | -12 / not measurable / -29 | -3 / -4 / 0 |
| Right knee flesh / shin / ankle | -20 / +17 / +2 | -7 / +17 / +4 |
| Chest / thigh / knee, side | -5 / -19 / -13 | -5 / -14 / -2 |

Stump, upper arm and rib cage cannot be read from the outline (arm and trunk touch in the sprite). The side view of the thigh contains both legs in the sprite.

## Recognisable at ten metres

1. A shaved dome with a sloping, low rag band and a flash of pale skull on his right.
2. One black socket opposite one chalk-white eye.
3. Missing nose and a slack line of broken teeth below the cheekbone.
4. Broad, drooping chest and narrow, dry waist, with marks on both shoulder blades.
5. A deep red wedge under the right arm crossed by pale, diagonal ribs.
6. Short right stump with just two unequal splinters close together.
7. Left fist low and wide, holding a wrist with the dead fingers trailing behind.
8. Dirty flax cord and two loose ends against trousers dyed to match the band.
9. One long trouser leg beside a ragged knee and twin exposed shin bones, both feet bare.
10. A dragging step, one forward and backward heave per stride, and a high left chop.

The sprite takes precedence over the October portrait's hair, nose and eyes and the single shin in the HD views.
The October review also ruled out a little hand at the stump or a flat block on the club. The new attachment
has its own name because the original is used in Xeen. The local review copy uses the proposed MM7 bindings.

## Motion selection

Proxy trials in `review/stopA/audition_*.png` use our limb lengths, shortened right arm and 46 cm club.
M is LoMM Mummy, Z is MM9 Zombie, O is the installed source, L is LoMM Zombie. Exact source keys stay in
`work/donors.json`. The standing lineup and fight before rebuilding are in `review/ingame/`.

| Role | Selected motion | Reason |
|---|---|---|
| Standing | M | Upright and still. Z pitches the head forward and hunches. |
| Walk2, Walking | Z | Its unequal steps and low drag fit the broken shin. M holds both arms out and high. |
| Jog, Running, Sprint | M | Stronger alternating drive than O. Rein in the side roll and extend the stride for sprint. |
| Attack | Z + M | Z has the long lateral wind-up and slow recovery, M gets the elbow above the shoulder. Refocus the chop on the player. |
| Hit | Z | Throws the arms apart more than O. Extend the backward arch to lose the head in front view. |
| Death, Dead | Z | Drops straight onto the back with a kick. O steps a long way. Solve the release and left knee. |
| Fidget | L | A forward contraction, unlike M raising both arms or Z stretching. Add a second cough. |

The monster table is physical only. Keep the 11 live clip names, the neck/head pair at ±45°/±25°, and the Sword
socket. Strides in the live rows are 1.6091, 2.2022 and 3.5625 m. The installed impact is 1.182 s.

## S1 archive · STOP A clay

The original sources were `scripts/sculpt.py` (closed Blender sections and A bind), `scripts/motion.py`
(retarget, plants, throw and landing) and `scripts/export.py` (GLB). `work/sections.blend` stores the weighted
sections, and `work/zombie.blend` reopens the two exported files together with the arm parented to Sword.
Review the colour-coded clay in material preview. At S1 the full body was 11,356 triangles, the loose arm 1,140.
There are 40 joints, including 15 finger pivots. The diagnostic colour attribute is Clay in Blender and
COLOR_0 on export. UVs, painting, tier variants and production reductions are still open.

Changes during S1 included raising the shoulder shelf and belt against the equal-height comparison, fitting
the ribs and wounds, changing the contact patch of the grip to fit the 42 mm wrist, and changing the initial
velocity on release. The palmar and thumb surfaces receive a triangle-to-shaft check. During recoil the
left shoulder drops out of the ear's path without narrowing the live look limits. All 3,096 turn samples
on the nine living clips cleared the shoulder, weapon and chest test.

Walk2 and Walking deliberately exceed the healthy limits on vertical travel (7.6% against 4%), lateral
travel (6.3% against 4.5%) and nod (46.8° against 6°). The bent-down drag and the backward heave alternate
once per stride pair, and quick motion stays at 0.1%. No exceptions for foot sliding, jitter or the runs.
Native attack contact is 4 × 2 × 8 / 128 = 0.500 s. The proposed impact is frame 18 at 0.600 s, or 1.20×
during preparation and then 1×. The angular speed peaks in the pelvis, chest, upper arm and club at frames
15, 16, 17 and 18.

## Historical clay build

Use the project folder as P. The lead F wrapper is required, even for headless jobs. This command regenerates geometry and replaces the working exports with clay. Keep it out of the frozen texture workflow.

```sh
env LOCAL=1 /home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave/leadf_heavy.sh mm7_m438 6 env PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_astra/work/tmp BLENDER_USER_EXTENSIONS=/home/pjasicek/.config/blender/5.2/extensions bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_astra/scripts/rebuild.sh
```

The same wrapper with `python3 -B <P>/scripts/source.py` redoes the auditions. Keep the donor keys in
`work/donors.json` only. The five adapted gate scripts and the texture probe are local copies in `work/`.
They read this export and use the read-only library data and shared FK. `work/raster.so` is the triangle
projector from the spider project. `scripts/landmarks.py` supplies the native versus clay slice measurements in `landmarks.txt`.
Keep the original installed files, including the forearm shared with Xeen.
The S1 measurements, proxy auditions and images in `review/stopA/` are historical. The S1 crops in
`work/s1crop.png` supply the top row of the comparison. The same scripts now include the S3 changes.

## STOP A2 archive

Reviewed by lead F. See `review/stopA2/REPORT.md` for the remaining faults, all sixteen revisions,
donor table, numbers and absolute paths. The S2 body had 11,990 triangles and the detached
arm 1,140. The historical clay checksums in `review/stopA2/SHA256SUMS` no longer match the exports.

* `scripts/dump_body.py` exports the CC0 MPFB reference, its weights and helper geometry according
  to `scripts/macro.json`. The rebuild reads `work/base.npz`. To regenerate this file use the wrapper
  command above with `/snap/bin/blender -b --factory-startup -t 6 --python-exit-code 1 -P /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_astra/scripts/dump_body.py` in place of the bash command.
* `scripts/anatomy.py` fits the skin, bones and fingers, sculpts the face, trunk and wounds, derives
  the garment from the seat and both thighs, cuts the tears and shapes the bare feet. High surfaces
  for skin, trousers, belt and feet are in `work/*_high.npz`. The skin alone is 130,818 points.
* `scripts/sculpt.py` makes the A bind, fits the grip to the existing wrist, carries the shoulder
  weights over the axilla and adds the belt, splinters, torn ends, shin bones, teeth, eye and band.
  Two three-link cords bring the original 40 joints to 46. The forearm keeps its own export.
* `scripts/motion.py` solves contact, release, the fall and gait timing. `scripts/export.py` makes
  the two clay GLBs. `work/sections.blend` contains the weighted meshes in metres.
  `work/zombie.blend` is the Blender readback with the attachment parented to Sword.
* `scripts/density.py` compares 30, 60 and 120 keys/s at the same 240 Hz sample points. Keep 120
  for the three gaits and their aliases because interpolation at 30 lets the planted sole move.
  All other clips use 30. The gait exceptions are the walk's vertical, lateral and nod ranges,
  and nod in Jog, Running and Sprint. Foot travel and rapid movement have no exceptions.

The proposal keeps the same impact at 0.600 s, with a 225 mm step and a tip within 74 mm of
centre through frames 16–20. The head follows both coughs by two frames. The release starts on
frame 12 of Death. Look limits stay ±45° / ±25°. The walk's vertical, lateral and nod ranges
are 9.6%, 8.2% and 68.6°. The run nod range is 14°. The raw bob check exits 1, and passes with
these exceptions. Movement windows and the stride gate pass for all three tiers.

No UV freeze, painting, production reductions, install or git writes.

## STOP B archive · form and motion accepted

The shape and motion changes precede the UV freeze. Each side now has a cap and deltoid helper.
The clavicle rises and protracts, then relaxes after the chop to clear the jaw at the deepest turn.
Weights run across the chest, shoulder blade and arm. The club hand and forearm form one skin.
See `review/stopB/a3_*.png` for the two sets of lifts, frames 10–30, profile, high surface and face.
The clay checks are in `review/stopB/a3/`. The final checks read the textured exports.

| Asset | LOD0 | LOD1 | LOD2 | LOD3 |
|---|---:|---:|---:|---:|
| mm7_m438.glb | 11966 | 3400 | 1350 | 900 |
| Shadow | 1200 | 1000 | 600 | 350 |
| mm7_m438_forearm_astra.glb | 1140 | 570 | 284 | 136 |

All eleven clips and the Sword attachment are retained. The actor has 50 joints and at most
four influences. The patch changes the two impact times in each zombie row and binds only those
three rows to the new forearm. The old file stays with Xeen. The band and trousers share the
red channel of a region mask, with separate 16-stop linear ramps for m438_a, m438_b and m438_c.
The base colours include local occlusion and cavity. The engine reads the normal and roughness
maps on the close mesh. Far levels use reprojected colour and cloth masks.

## STOP B2 archive · painting and the last part of the fall

Five new Codex paintings in `work/s4/` use the same orthographic guides. The broad slate and
violet marks follow the shoulders, sides, low back, feet and forearms. Short creases come from the
original projections, concentrated near the tendons, neck and joints. The asymmetric chest stain
extends across his right clavicle. Ribs, shins and splinters carry separate root and crack patterns.
The leg has pale tendon strands. Worn cloth takes a softer grey ramp in B and more lift around the
knees and hem in C. The rope has a dirty flax colour. No paid retexture.

In the raised arm, the two projections used to meet at the edge of the arm labels. The skin
now uses one continuous field across the upper arm and chest. Occlusion from the folded bind pose
is lighter in the hollow. `scripts/axilla.py` reads Attack 8–16 at +45° from the GLB and compares
frame 12 to STOP B in `armpit_pair.jpg`. The two STOP B GLBs were temporary inputs for the paired
images and byte comparisons. Their SHA-256 digests are recorded in `changes.txt`. The full report
in `review/stopB2/REPORT.md` includes the skin samples, cloth, visibility and contact measurements.

In `scripts/motion.py`, `settle_leg` rolls the bent leg around the line from ankle to hip after
frame 29, relieves twist in the two trouser sections and lets the outer foot down. A straight roll
folded the cloth at the crotch. See `rejected_roll_shared.txt` and `rejected_roll.txt` in the review
directory. `scripts/rollcheck.sh` repeats the focused roll test and writes both working exports.
Dead holds the last key. The released prop continues in world space. Check the original and new accessors in `review/stopB2/changes.txt` and the floor contacts
in `settle.jpg` and `fall.csv`. The two skin rows in `skin.jpg` use the same cameras at 1 m and 3 m.

### Historical STOP B2 build

Keep the wrapper and environment in the historical command, replacing the final script. Use cap
10 for bake or painting and 6 for Blender, exports, checks and game runs. Run each step separately.
Keep all captures local. No step installs into the shared game.

1. For a new geometry round only, `scripts/a3.sh` builds the clay and `scripts/recheck.sh` tests it.
   The current surface, bind and UV arrays are recorded in `review/stopB/frozen.sha256`. Keep them.
   `scripts/unwrap.sh` checks the surface hash before reusing a layout and bakes the high surfaces.
   The production rebuild uses the frozen arrays from the bind. The projection reads the corresponding bind geometry from the clay or textured export.
2. The S4 Codex paintovers in `work/s4/*_paint.png` use the matching `work/*_guide.png` and
   `work/s4/*_prompt.txt`. `python3 -B <P>/scripts/project.py` projects these into `work/s4/*_samples.npz`
   with depth rejection. Keep the original `work/*_samples.npz` too, for local creases and woven detail. Meshy spend was zero.
3. `bash <P>/scripts/maps.sh` projects and grades the paint in bind space, measures 8 cm neighbourhoods
   and writes the LOD0 maps under `textures/`, then transfers paint to the existing LOD1–3 UVs with
   `levels.py --paint-only`. The reduced geometry and shadows stay frozen. Use the S5 instructions below for base colours alone.
4. `bash <P>/scripts/finish.sh` checks the freeze, exports, verifies,
   prepares `ready/`, cooks into `work/cand/`, runs the private game tours and writes checksums.
   The game tree in `work/private_game/` contains hard links. Delete only this private directory
   by absolute path after the tours. Never edit a linked file. `scripts/ingame.py` enables
   video.keep_corpses for the fight tour and VSync for every run.
5. `bash <P>/scripts/readback.sh` measures the final GLBs, renders strips and runs the gates.
   `metrics.py` summarises the traces and `verify.py` checks the ready files against the export, cook inputs and tours. `review/stopB2/REPORT.md`
   is the B2 review index. This older sequence would replace the current candidate in `ready/`.
6. `scripts/wrists.py` overwrites three sheets in `work/film/`. The lead's subfolder is separate.
   `scripts/compare.sh` was the one-off STOP B comparison using the earlier GLBs in `work/s4/before/`.
   Those scratch copies were removed after comparison. The normal rebuild requires neither of them.

### STOP B2 checksums

| Ready file | SHA-256 |
|---|---|
| `mm7_m438.glb` | `9339ebc78ac2ba0689a9f46a7d0cc9d4ab0f8a38f37e3d1e104d8e52230c1a53` |
| `mm7_m438_forearm_astra.glb` | `5cbc4904ad6d97f1e60cad0d40a357b9176160aea783b79935c1ae22e3543862` |
| `actors_rows.patch` | `e81bb4cd03bd2101886f236fc97754986014a67539d85ba9ec41905c0d4d2351` |

## STOP B3 · skin grading

Read `review/stopB3/REPORT.md` for the colour table, gate results and remaining faults. The face
median reached 84.19, with R−B 11.93. Torso fine detail is 3.538. The spot contrast measurements
are 48–51% of B2. Compare `skin.jpg` and `game_faces.png` in the same folder.

The input is the accepted B2 surface. This pass only changes the nine base colour images in the body
and detached forearm. Five are embedded in the body and four in the forearm. No new painting or Meshy.
The B2 source masks protect the blood, tears, bone, clothing and belt. The facial lift is confined to
skin around the socket, nasal cavity and mouth. The back and arms have warmer midtones. The lower back,
forearms and feet keep half the previous chroma. The smoothing uses millimetres in bind space to cross
UV seams. Its longer axis follows the arm. Pores and creases come from the earlier texture layers.

### Reproduce B3

Use the `LOCAL=1` wrapper above with the absolute script paths. Keep the existing B2 sources in
`work/` and `work/s4/`, the frozen geometry and all non-base maps. No B2 tour or paintover is needed.

1. With cap 10 run `python3 -B <P>/scripts/paint.py --skin-samples`. This evaluates the existing
   paint layers and saves temporary selections in `work/tmp/grade5/` without writing any maps.
2. With cap 8 run `python3 -B <P>/scripts/skin_grade.py`, then `python3 -B <P>/scripts/levels.py --base-only`.
   They write only the close and reduced base colours. With cap 6 run `python3 -B <P>/scripts/export.py --final`.
   Check the two export digests against the table below.
3. For the one-off paired comparison in this round, `scripts/grade5.sh` ran step 2, the native board
   and `skin_check.py` against temporary copies of the SHA-checked B2 GLBs in the selections directory.
   The comparison records in `review/stopB3/changes.txt` and `colour.txt` retain the results. Those copies
   are unnecessary to reproduce the graded GLBs.
4. With cap 6, `bash <P>/scripts/check5.sh` checks the exported hashes against the comparison, updates
   `ready/`, cooks into `work/cand/`, captures day and dungeon in a private game, and runs the final
   checks. The script sets `M438_REVIEW=stopB3`. Remove only the temporary directory `work/private_game/`
   by absolute path after the tours. The actor patch stays identical. Leave the lead's films untouched.

### STOP B3 checksums

| Ready file | SHA-256 |
|---|---|
| `mm7_m438.glb` | `17da1ce0edc15ac68a3f321dc5b602c4cc5f1c1bba42d720d3551e848dbb1e42` |
| `mm7_m438_forearm_astra.glb` | `8fd59a2b49836560f6c4593b3ee1379d886a68c1bd4ff11f0faa3c076aa2d8f0` |
| `actors_rows.patch` | `e81bb4cd03bd2101886f236fc97754986014a67539d85ba9ec41905c0d4d2351` |

### For the lead: regression case

The model is mm7_m438.glb. Only Zombie A, B and C in MM7 bind the body, using m438_a/b/c.
The three Xeen rows reference the original mm7_m438_forearm.glb. Keep that file. Socket Sword
uses mm7_m438_forearm_astra.glb in the proposed rows. The look nodes are B_Neck and B_Head,
±45° yaw and ±25° pitch. B_Spine stays the upper body root. Scale 125.1 and yaw −π/2 are unchanged.

Standing 2.40 s, Walk2 and Walking 1.20 s, Jog and Running 0.80 s, Sprint 0.60 s, Attack 1.70 s,
Hit 0.80 s, Fidget 2.20 s, Death 44/30 s and Dead 1.00 s. Strides 1.6091, 2.2022 and 3.5625 m.
Both attack events move from 1.182 to 0.600 s on the clip. This gives native contact at 0.500 s.
The authored frame is 18. The first 18 frames play at 1.2×. The remainder plays at 1×.

### UV and reduction notes

The LOD0 body uses 65.44% of its 2048² map, head 64.93% of 1024², forearm 64.99% of
1024². Their p90 stretches are 1.22 / 1.19 / 1.32, density spreads 1.15 / 1.13 / 1.15,
fragment shares 1.1% / 0.7% / 0%. All three layouts used PartUV and Sparrow without
fallback. The head and forearm narrowly miss the 65% target. The painted UVs are locked.
The body packing margin was 3 px. Keep these details with the candidate.

The 700-triangle distance test lost the shin strips. An 850-triangle revision had four
back-face hits. The final 900-triangle level uses a closed triangular cord, closed rib
sections and a relaxed grasping hand. Read the failed trials through `rejected_*`.
`work/film/lead/` is the lead's inspection directory.
