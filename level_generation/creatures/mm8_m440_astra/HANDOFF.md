# Hand-off of mm8_m440_astra

## Claude round · STOP E (27 December 2026, night), current state

Accepted by lead F on 27 December; change nothing in `ready/`. Left: the install by the lead. The far levels were looked at in the running game (`review/claude/e/9_game_levels.png`): no fault. `ready/` is complete: body, club, rows patch, `INSTALL.md`, `sha256.txt` (same bytes as `export/t/`). Boards `review/claude/e/1_…` to `8_…`, all gate results there.

- Body 11,986 triangles and three far levels and four shadows, club 1,612 likewise; 106 joints, 10 clips, three looks. Lengths of clips, strides and the hit at .955 s are unchanged; the rows only change the name of the club.
- What stays as it is: README.md, "Known". Repairs: `CLAUDE_FIXES.md` F85 to F92.
- To change the near model: UVs and paint are frozen, positions and weights come from `scripts/claude/pass2.py`, clips from `fit.py`, cloth from `settle.py` (3 minutes). After it the far levels (README, "Far levels and shadows"), then the gates, then copy to `ready/` (club under the name `mm8_m440_club_astra.glb`) and `scripts/claude/sums.py`.
- After the install two tests hold old facts: the attack length in `tests/ModelAnimationTests.cpp`, the club name in `tests/ScriptedMapRegressionTests.cpp`.
- States to go back to: `work/g/` (inputs of this round), `work/f/M440_c2.npz` (mesh of STOP C2), `work/ready_stopB/`.
- Never run `scripts/game.sh`: it overwrites `ready/` with an old model. Never write into `work/before_final1/` or `work/before_final2/`.

## Claude round · STOP C2 (27 December 2026, evening), older state

Waiting for lead F. The painted near model stands in `ready/` with matching `sha256.txt` (same bytes as `export/t/`). Boards `review/claude/c2/1_…` to `7_…`, all gate results there.

- 11,986 triangles, club 1,612, 106 joints, 10 clips. Mesh, UVs and paint are frozen (`work/f/M440_c2.npz`, `work/t/mesh.npz`); cloth and clips may change without touching the paint (`settle.py`, then `export_tex.py`).
- A change of colour or sheen: `tune.json`, then `bash work/f/p6.sh` (compose, export, cook, game pictures, stills, file gates; about 15 minutes), then copy `export/t` to `ready/` and run `scripts/claude/sums.py`.
- Next: one Astra recheck, only its high and visible medium points; then LOD1 to LOD3 and shadow meshes, STOP E. Order: `../opus_wave/lead_messages/leadf_faster_20261227.md`.
- What stays as it is: README.md, "Known". Repairs of this round: `CLAUDE_FIXES.md` F75 to F84.
- States to go back to: STOP B model `work/ready_stopB/`, its paint `work/t_stopB/`, its pictures `work/f/old_refs/`.
- Never run `scripts/game.sh`: it overwrites `ready/` with an old model. Never write into `work/before_final1/`.

## Claude round · STOP C1b (27 December 2026), older state

Waiting for lead F. The grey model in `export/c/` has the X harness, the bare modelled breast and belly, new hips, skirt, loincloth, buckle and strap corners. Boards and check results: `review/claude/c1b/`. Faults and repairs: `CLAUDE_FIXES.md` F48 to F74. Evidence for the harness, frame by frame: README.md, "Which native frame proves the harness".

- 11,970 triangles, club 1,612, 96 joints, 10 clips. Attack 1.6 s, hit at .955 s, all clip lengths unchanged.
- Build: `bash scripts/claude/full.sh 4540`. Boards `scripts/claude/c1bpics.sh`, checks `scripts/claude/gates_c1b.sh` (`under_cloth.py` alone takes over ten minutes).
- `ready/` and `export/t/` are still the painted STOP B model: older mesh, vest, other UVs. `scripts/paint/freeze.py`, `base.py`, `bake.py` still name the part `Skirt front`, which no longer exists.
- **No UVs and no paint before the lead's answer.** Then new UVs: fragments at most 3 % (the old atlas had 12.4 %), body at least 68 %, head at least 65 % filled.
- Never run `scripts/game.sh`: it overwrites `ready/` with an old model. Game pictures: `scripts/paint/game.py`. `work/before_final1/` is the reviewed version, never write there.
- States to go back to: `work/before_c1/` (before the C1 round), `work/e/start/` (scripts of the morning of 27 December).

Open:
1. When the head flies back in the hit (frames 9 to 17) the rim of the helmet sinks up to 33 mm into the neck; it looks like pressed skin (`c1b/12_neck_behind_helmet.png`). Less head turn would cure it, but the pose is accepted.
2. The back behind the helmet stays about 30 mm lower than on the sprite (decision of the lead).
3. His right upper arm is 15 % wider than the sprite's (chosen in F51), left wrist 18 % and right lower shin 11 % thinner.
4. Skirt sides stand up to 47 mm off the skin in the sprint, 42 in the walk (limit 30, one or two frames; median 22 to 30).
5. In the sprint (5 frames round f14) the raised thigh comes up to 12 mm through the skirt over the hip, at most 54 cm2; in the attack up to 26 mm on 9 cm2 (f67); walk 5 mm (`c1b/under_cloth.txt`).
6. `contact.txt` still prints helmet and face 40 to 84 mm in the body: false, see `c1b/helmet_inside.txt` (hidden lining subtracted) and `c1b/16_head_turns.png`. The number for the face was checked by eye only.

Next: answer of the lead, UVs, paint set by set, game pictures, far levels and shadow last.

## Claude round · STOP B (26 December 2026), older state

Waiting for lead F. The near model is painted and stands in `ready/` with matching `sha256.txt`. No LOD1 to LOD3 and no shadow meshes: they come last, after the three fresh reviewers. Nothing is installed.
Start with `CLAUDE_FIXES.md` (F1 to F47) and `review/claude/game/day/03-one.png`. Build and paint order: README.md, "Claude round".

- 11,988 triangles near, club 1,612, 94 joints. Tiers A green, B blue, C red.
- Do not touch `work/before_claude`, `work/film/lead`, `work/b`, `work/b2`, `work/a4`; keep `work/t` (frozen mesh, bakes, projections) and `references_repaint`.
- Two 2K atlases (skin, gear) instead of one: the figure has 5.3 m2 of surface, one 2K atlas gives at most about 740 px per metre, the bar is 1,000.

Attack: length 48/30 s and hit .955 s unchanged; the user has to say whether he wants them shorter. The downswing starts .05 s earlier (F33).

Open:
1. The back behind the helmet stays about 30 mm lower than on the sprite (decision of the lead).
2. By day club wood and vest are 3.5 times as light as the sprite, cloth and pelts 2 times; the installed model is lighter still (by eye). In the dungeon they match.
3. A spot of about 2 cm2 of breeches shows through the left skirt in the walk for a few frames (F42).
4. Helmet and face touch neck and shoulders when he looks up 15 degrees; helmet 8 mm in the shoulder at the bottom of the blow (`review/claude/contact.txt`).
5. `contact.txt` names 55 mm helmet against body at frame 43 of the attack: a false hit, the nearest skin is 56 mm away (one sample whose side flips).
6. A floor shadow of its own is still missing (no shadow mesh yet): by day it lies apart from the feet.

## Astra's rounds

1. Read `README.md` (state) and the last section of `../opus_wave/lead_messages/mm8_m440.md`.
2. Is a round running? `ps -o pid,ppid,cmd -p <number in the newest astra_s<n>.pid>`. If yes, wait for it. If no, read `astra_last_message_s<n>.md`.
3. The lead reviews at STOP A, STOP A2, STOP A3, STOP B, STOP B2 and STOP B3, writes the fault list into the lead message file and a brief `lead_briefs/S<n>.md`, and resumes the same session with `leadf_run.sh`.

## S6 · STOP B3

The review is in review/stopB3/REPORT.md. Start with boxes.png, shape.jpg, one_metre.jpg,
near.jpg, level_1.jpg through level_3.jpg, day.jpg and dungeon.jpg. The game rows are installed,
B2, then B3. colour_only.txt proves that the body, head and club base colours are the only
changed payloads. See luma.txt for all levels and boxes.csv for the fixed measurement regions.

The B3 candidate, unchanged row patch and hashes are in ready/. Preserve work/b2 and
review/stopB2 as the frozen inputs for scripts/hue.sh. Keep the existing work/b, work/a4
and the lead's work/film/lead intact. The old LOD3 calf ray at Death key 50 remains accepted.
No install. No Meshy use. Keep the 48/30 s Attack and 0.955 s hit. The old regression
expectation and club path are still for the user to decide. Wait for the lead at STOP B3.

## S5 · STOP B2

All nine points have been applied. The comparison sheets and final checks go in
review/stopB2/. Start with REPORT.md, boxes.png, near.jpg, detail_sets.jpg,
settling.jpg (row three), far.jpg, game_switches.jpg, day.jpg and dungeon.jpg.
wedge.png marks rays reaching the background in cyan. See paths.txt for the full list.
Preserve review/stopB and work/b. The latter holds both comparison GLBs, order maps
and the pre-fix LOD3, used for the cloth fit and freeze check. The new source mesh input
already contains the mouth fix. The accepted head at LOD0, motion, UVs and mail stay frozen.
Keep work/film/lead for the lead. The private test links have been removed.
The 14-angle check is clear including the former LOD3 mouth ray. A separate two-angle
sample at all keys flagged the frozen left calf once in Death at 0.8333 s. calf.txt
reproduces it on both GLBs. See REPORT.md for the other visible limits.

The S5 pair, proposed three-row patch and checksums are archived in work/b2/.
Body SHA-256 dbe7a2cd3dab7c06d0a31ccb2203fec06a09ca532cc266061689fceef8a69971.
The 48/30 s Attack and 0.955 s hit remain fixed. The regression expectation and shared club
path still need a user decision before any install. No Meshy spend or changes outside the
project. Wait for the lead at STOP B2.

## S4 · STOP B

The lead accepted the A4 boards and released the freeze. Late point 9 uses FrontFold
and the existing Front joint in Death and Dead. settling.jpg shows the earlier angle and
the new position. No repack. See review/stopB/REPORT.md for the gate results and paths.
The archived S4 candidate is the pair in work/b/ with actors_rows.patch and sha256.txt. The patch
names a new club for 31–33 only. Nothing is installed. Preserve the lead's work/film/lead.

Start with palettes.jpg, tier_heads.jpg, detail_sets.jpg, settling.jpg, switches.jpg,
game_switches.jpg, day.jpg, dungeon.jpg, fight.jpg and landing.jpg. Compare a4_skirt.png
with settling.jpg. paths.txt lists the review files and candidate. The LOD3 probe has
one head ray in Attack, and the larger transition differences and slight reduced-mesh
floor crossings are recorded in the report.
Keep work/a3 and work/a4, the work/*_uv.npz layouts, the original projection images
in work/paint and the high and reduced mesh data. The build order is in README.md.
No Meshy used. Model and club triangle counts are 11,924 / 3,996 / 1,598 / 888 and
1,612 / 806 / 402 / 180, shadows 1,124 / 936 / 566 / 338. Body SHA-256 is
1ebe92136a70aedcc5b44f5008e8dfd7a3f1174795a9789e282ded802118ee3a.
The attack still lasts 48/30 s with the hit at 0.955 s. Leave the 41/30 expectation
and old path in the regression suite for the lead and user. Wait at STOP B.

## S3 · STOP A3

Review the eleven points in review/stopA3/REPORT.md against lead_briefs/S3.md and the A2
review in the lead message. Start with profile.jpg for the old and new neck and vest in
Walking and Attack. detailed.png has the installed grey row first, game mesh in the middle
and high surface last. Inspect before_after.jpg, shape.jpg, one_metre.jpg and coverage.jpg.
At 100% switches.jpg gives the calculated live transitions at a 960 px focal length.
The actual distances and projected sizes for both poses are in switches.csv.

Work from scripts/anatomy.py for the skin, scripts/leather.py for the vest, scripts/sculpt.py
for the reduced kit and scripts/detail.py for the high surface. The two exports in work/a2
are inputs to the helmet reconstruction and trajectory checks. Do not overwrite them.
scripts/seams.py checks that every lining triangle follows its skin triangle and that A2
joint rotations outside the three garment joints and clip times stay unchanged.
The club file is identical. The head and jaw moved down 29 mm and back 100 mm in rest.
Only those placements, the neck pivot, cloth motion and vertical floor fit were refitted.
Death and Dead still share the exact end pose.

Read harness.csv for all ten clips. The largest skin distance bound is 0.500057 mm.
Check the armpit in recovery, high knee under the rag, narrow space beneath the chin
and change of shin outline at LOD2. The ray counts by level are 0 / 5 / 0 / 1 with
isolated hits on arm and calf wraps and under the head. The accepted roll uses the gait
exceptions in sway.txt. The old regression path and 41/30 s assumption remain unresolved.

Use the command in README.md with a single lead F slot to reproduce the exports and boards.
Leave work/film/lead to the lead. Hold at A3 for the review. No UV freeze, tier painting,
runtime installation, test edits or git writes.

## S2 · STOP A2

The second pass addresses the lead's 18 points. Review the unpainted candidate in
review/stopA2/REPORT.md. The first-pass report and the original exports used for
before/after comparisons remain in review/stopA and work/before.

Start with detailed.png, before_after.jpg and shape.jpg, then victim.jpg, smash.mp4,
cloth.jpg and coverage.jpg in review/stopA2. The ten clip_*.jpg strips show front
and right. wrist_*.jpg shows both hands. The installed model appears in each
comparison. The two gaze boards cover the eight living clips.

The 59-joint rig in work/rig.blend opens on Attack. Its attached prop is
export/mm8_m440_club_astra.glb. The body is export/mm8_m440.glb. Scale and
socket are unchanged. The stamp is at .900 s, the marker at .955, floor at 1.067
and guard at 1.600. Walking has double support. Death ends in the exact held Dead
pose at 1.450 s. The regression length and old prop path need review before any install.

Use the command in README.md through opus_wave/leadf_heavy.sh mm8_m440 6.
Use two concurrent checks within that job. The MPFB source cache is work/base.npz,
the motion cache work/motion.npz. scripts/body.py shapes the continuous skin,
scripts/sculpt.py builds the game surfaces, scripts/detail.py the high mesh,
scripts/fit.py the movement and scripts/export.py both GLBs. Make revisions there.
The generators use X to his left, Y up, Z forward. The sculpt is in millimetres,
motion and export in metres. scripts/build.sh reruns the gates and makes the boards.

The draw still turns less than the installed ogre. Look at the right armpit in the
heft, the rag on the raised knee and the wide side profile. Read sway.txt for the
deliberate gait exceptions, contact.txt for the triangle checks and see_through.txt
for remaining crevices. LOD0 and LOD3 have zero uncovered rays. LOD1 and LOD2 each
have one, at the rear skirt and the neck respectively. The horns and left shoulder
spikes share skin edges at LOD3. The provisional far meshes have very little surface
detail.

Hold for the next numbered review. No UV freeze, tier paint, installation or git writes.
