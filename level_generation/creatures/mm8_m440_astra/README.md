# mm8_m440_astra: MM8 ogre with spiked club (Ogre Warrior A, B, C), rebuilt by hand in Blender

Lead F with one Astra worker (Codex `gpt-6.3-astra`, xhigh), started 2026-12-26. Rules: `../opus_wave/BATCH6_NOTES.md`. Task and reviews: `../opus_wave/lead_messages/mm8_m440.md`. Installed 27 December 2026 and committed 28 December on the user's word.

| Step | State | Files |
|---|---|---|
| Set-up, task | done 26 Dec | `lead_briefs/S1.md`, `review/lead_native/` |
| STOP A (Astra, shape, rig, clips) | replaced by the Claude round below | `review/stopA/REPORT.md` |
| STOP A2 (second shape and motion pass) | reviewed 26 Dec, motion accepted | `review/stopA2/REPORT.md` |
| STOP A3 (fit and armour) | body, harness and motion accepted | `review/stopA3/REPORT.md` |
| STOP B (textures, LODs, game pictures) | reviewed 26 Dec, shape, rig, clips and mail accepted | `review/stopB/REPORT.md` |
| STOP B2 (paint, cloth and far levels) | reviewed 26 Dec, accepted except for skin and oak hue | `review/stopB2/REPORT.md` |
| STOP B3 (skin and oak hue) | replaced by the Claude round below | `review/stopB3/REPORT.md` |
| Claude round, STOP A (new body, gear, rig fit, clips) | accepted by lead F, 26 December | `CLAUDE_FIXES.md` F1 to F19 |
| Claude round, STOP B (UVs, paint, near model, game pictures) | reviewed by lead F 26 December, three final reviewers running (`review/final/`); no far levels, no shadows, not installed | `CLAUDE_FIXES.md` F20 to F47, `review/claude/`, HANDOFF.md first section |
| Claude round, final review | three reviewers and the merged fault list | `review/final/merged_1.md` |
| Claude round, STOP C1 (faults of the review, grey) | reviewed 27 December: head, chest line, helmet, attack, hit, corpse accepted; harness, hips, skirt sent back | `review/final/lead_answer_C1.md`, F48 to F64 |
| Claude round, STOP C1b (X harness, hips, skirt, grey) | accepted 27 December with six corrections | `review/final/lead_answer_C1b.md`, F65 to F74 |
| Claude round, STOP C2 (corrections, new UVs, new paint, near model) | reviewed 27 December by three reviewers: six points to repair | `review/final/merged_2.md`, `review/claude/c2/`, F75 to F84 |
| Claude round, STOP E (the six points, far levels, shadows, `ready/`) | accepted by lead F, 27 December, `ready/` is final; not installed | `ready/INSTALL.md`, `review/claude/e/`, F85 to F92 |
| Shown to the user | Astra's version, not accepted: neck and chest marked | `review/user1/user_marks.png` |

Session id: `01a2b070-9238-78f0-8f67-1cb03385441c` (also in `work/session_id`). Rounds: `../opus_wave/leadf_run.sh mm8_m440 <round> <brief>`; log `astra_run_s<round>.log`, PID `astra_s<round>.pid`, last answer `astra_last_message_s<round>.md`.

The user kept the installed ogre on 3 December. Keep his bulk and the long anticipation
and recovery. Use the four existing head references
in mm8_m440_claude/references_hd for detail. Follow the bitmap for stance, horns, wraps and build.

## What reads at ten metres

1. The back rises behind the head almost to the helmet rim.
2. The chin projects well ahead of the chest, with almost no neck visible from the front.
3. Pale eyes under a dark bar and two tusks frame the broad flat muzzle.
4. The thin horns turn down beside the cheeks.
5. Three spikes stand on his left harness strap, opposite the club; two rise, the lowest points forward.
6. The dark X spans a rounded chest above a wide belt with a bright oval centre.
7. Only the torn front flap and forearm wraps change colour. Mail cups the back.
8. The open fingers hang by the knee, below a wide steel cuff.
9. Thick thighs, shaggy greaves and splayed bare toes make a low, wide base.
10. The iron-bound club lies across his belly, rises behind him and smashes down after the stamp.

## Motion study

The proxy in scripts/audition.py tests the ogre limb lengths from front and side using work/sources.json.
The three rows of work/Attack.png are Orc, Troll and Trellborg. Cross.png holds the other cuts.
The weapons in these studies show the forearm plane only. No donor wrist goes into the rig.

| Clip | Source | Decision on the proxy |
|---|---|---|
| Standing | LoMM Orc | Braced stance and slow breath. The Troll hangs both hands too low. |
| Walking | LoMM Orc | High heel, clear transfer. The Troll dives down at each plant. |
| Running, Jog, Sprint | LoMM Orc | Charge with separate steps. The Troll bounds. Scale the support time for each speed. |
| Attack | MM9 Trellborg and LoMM Troll | Highest one-handed lift and deep finish respectively. The Orc cuts across. Add the knee and stamp from the sprite. |
| Hit | MM9 Trellborg | Opens the chest without the other rigs' high flail. |
| Death, Dead | LoMM Troll | Keep the recoil and ankle timing. Replace the donor’s seated landing with staggered kicks and a fall onto the back. |
| Fidget | LoMM Troll | Shoulder shrug and low grunt. The Orc raises both fists. Add the club gesture. |

The lead supplied the installed game shots in review/ingame (size 1.6). Only physical melee for 31–33.
The three live rows use Club, B_Spine, B_Neck and B_Head, 25/15 look, impact 0.955. No row changes here.

## Claude round: build and checks

The sections below this one describe Astra's build. The current shape comes from `scripts/claude/`:

**Since the round after STOP C1b** the grey build is `bash scripts/claude/full.sh 4430` (about 12 minutes; 11,986 triangles, 106 joints). New: `settle.py` (last cloth step, on the drawn mesh, reads `cloth_fit.npz`, writes `cloth.npz`; `settle.py <clip …>` for single clips), `clear.py` (true distance cloth to skin), `rim.py` (helmet rim in the neck), `clubbands.py` (narrow club bands, run once), boards `c2greypics.sh`, gates `gates_c2grey.sh`. A change of clip or cloth alone never touches the UVs or the paint: run `settle.py`, then export again. After a change of the mesh everything from `scripts/paint/freeze.py` on has to be repeated.

**The grey model of STOP C1b** is built by one command, about 4 minutes: `bash scripts/claude/full.sh 4540` (`body.py`, `cloth.py rig`, `hipline.py`, `cloth.py rig`, `cloth.py sim`, gear and reduction, `export.py`, `gap.py`). Result `export/c/`. The number is the triangles of the skin; the whole must stay under 12,000. `cloth.py sim repair` repeats only the last fitting of the cloth.
`scripts/claude/c1bpics.sh` makes the boards, `scripts/claude/gates_c1b.sh` runs all checks, `scripts/claude/fixpics7.sh` the picture pairs F65 to F71. `scripts/claude/beside.py` lays the outline of any sprite frame over the model (every frame in the scale of the standing one; `sprite= role= frame=`, `sx=` moves the sprite sideways, 225 to 315 degrees use the mirrored drawings).
`ready/` and `export/t/` hold the finished model of STOP E (UVs and paint of STOP C2, positions and weights of `pass2.py`). The painted state of STOP B is kept in `work/t_stopB/`. The numbered steps below made the mesh of STOP B.

### Which native frame proves the harness

Frames `../mm8_m440/native_variants/m440<frame><view>_441.png`. Nothing speaks against two crossed straps.

| Frame | What it shows |
|---|---|
| Hit, front: na0, nb0, nc0, nd0 | whole X; eight gold studs in pairs (one on each upper strap, two over and two under the crossing, one on each lower strap); bare breast at the arms, bare flanks, a small bare triangle of belly over the buckle. ne0: club in front |
| Attack, front: aa0, ac0 | whole X with studs; ab0 upper half; ad0 V and studs; ae0 to ah0 bent forward, only the V and a row of studs: no proof of the lower straps |
| Fidget, front: fa0, fb0, fc0 | whole X; fd0, fe0 partly behind the club |
| Walk, front: wa0, wc0, we0, wg0 | V, crossing, lower straps close over the belt, all studs. wg0, wc0: mail and brown hem lie over the raised thigh, the loincloth hangs only between the legs |
| Standing, front: sa0 | the club hides the crossing, two or three studs: the reason why everybody took it for a vest |
| Death: da0 to dd0, da1, dd1, xa0 | studs on top of the chest, seen from below or the side: neither for nor against |
| Back: sa4, nb4, nd4, wa4, fc4 and sa3, nb3, nd3, fc3, wc3 | straps from the shoulders to the spine, touching there, then apart to the belt at the flanks; small bare triangles over the belt |
| Three-quarter and side: nb1, nd1; nb2, nd2, wc2, fc2 | lower strap round the flank to the belt; one strap over the shoulder |

1. `work/c/all.sh 4960` builds everything: `body.py` (skin, rig, weights), `cloth.py rig` and `sim`, then `work/c/low.sh`, `export.py` and pictures.
2. `work/c/low.sh 4930 850` with `export.py` rebuilds gear, reduction and GLB only (used for the present export). Result: `export/c/mm8_m440.glb`, `export/c/mm8_m440_club.glb`.
3. (STOP B) `scripts/claude/final.sh` runs all gates and copies the painted pair (`export/t`) into `ready/`; `scripts/claude/pictures.sh` makes the grey pictures of STOP A. Both write to `review/claude/`.

Astra's pair is kept in `work/before_claude/`. The high mesh for the later bake is `work/c/high.npz`; low.sh does not refresh it, pictures.sh does.

### Known (seen or measured, left as it is)

- In the blow (about frames 26 to 40) the skirt stands off the raised left hip with one sharp corner; a small mail corner stands up at the belt in two frames of the walk (f22, f50). Two repairs tried, the better one stays.
- In walk, run and sprint the raised thigh comes 4 to 11 mm through the loincloth beside the buckle, two or three of the frames looked at, at most 16 cm2; the thigh pushes 4 mm through the skirt in the attack. In the gaits the tufts of the shin pelts touch the hem at the heel swing (one frame).
- In the wind-up the club almost rests for one or two frames where it turns behind the shoulder (0.7 m/s at f38).
- Corpse: horns 78 mm, upper arms 55 to 78 mm above the floor; head, both hands, club, feet and skirt touch (2 to 5 mm). The head comes down last, about .5 s after the back.
- Helmet rim up to 12 mm in the neck, the same as at rest. The back behind the helmet is about 30 mm lower than on the sprite (decision of the lead).
- A faint edge in the stubble under the left ear. Single small parts (bones, cords, spike feet) have tone steps, seen only from below one metre. Club bands look bluish where they mirror the sky. By day he is a little lighter than the sprite.
- Game pictures by day (`game/day`): the floor shadow lies apart from the feet. The installed ogre shows the same there (`game/old_day`): a picture tour holds the world still, so they stay at the height they were put at, a little over the ground. On uneven ground the toes of a foot can dip into the earth (`game/fight`, frame 31).
- Far levels: LOD2 loses the studs of the harness as shapes, its shin plates have dark ends; LOD3 has a flat-topped helmet (37 mm lower) and fingers in one piece. See-through places per level: `review/claude/e/holes_lod0.txt` to `holes_lod3.txt`.
- His right upper arm is 15 % wider than the sprite's, left wrist 18 % and right lower shin 11 % thinner (accepted).

### Far levels and shadows (STOP E)

Scripts in `scripts/lod/`, work files in `work/lod/`. After a change of the near mesh or paint run all of it, in this order:

1. `reduce.py body 1=3400 2=1401 3=795 s0=1050 s1=880 s2=510 s3=300` and `reduce.py club 1=400 2=180 3=100 s0=150 s1=120 s2=90 s3=66`: edges collapse by the error over six poses; weights only from the near model. Horns and club spikes are rebuilt as thin tubes and pyramids. The loincloth of LOD2 and LOD3 gets its back side again afterwards.
2. `../claude_shared/xatlas_venv/bin/python scripts/lod/unwrap.py`, then `maps.py`: own small textures per level (sizes in `unwrap_size.py`), read from the near model's maps.
3. `export_lod.py`: the whole pair with all levels, shadows, clips and looks into `export/t/`.
4. Checks: `holes_all.py <glb> <level>` (every frame of every clip), `holes_where.py` (which part), `scripts/claude/gates_e_shape.sh`, `scripts/claude/gates_e_glb.sh`, `scripts/claude/guard.py`; pictures `pick.py` and `stills.sh`, boards `scripts/claude/boards_e.py`, `game_board.py`.
5. In the game: `game.py cook` (the private copy was removed on 27 December, this makes it again), `game.py shoot levels`, `scripts/paint/levels_board.py` -> `review/claude/e/9_game_levels.png`, `game_levels.txt`.

Seen in the game on 27 December (green ogre, front and back, 1600 x 900, 60 degrees): going away, the level changes between 680 and 729, 1,469 and 1,591, 3,438 and 3,743 units. No hole, no black patch, no jump in colour or height. The club takes the level of the living body, so both change together. A resting corpse is different, by the engine's code and not looked at in the game: the body changes at about 610 / 1,260 / 2,860 units, the club by its own size at about 520 / 1,120 / 2,620.

### Paint (STOP C2)

All in `scripts/paint/`, work files in `work/t/`, near model only. The mesh and the UVs are frozen (`work/t/mesh.npz`); do not rerun `freeze.py`, `uv.py` or `low.sh`, or every picture has to be painted again.

1. `freeze.py`, `uv.py`, `join_uv.py`: frozen mesh and four atlases: skin 2048, gear 2048, head 1024, club 1024.
2. `detail.py`, `bake.py <Skin|Gear|Head|Club> [ao]`, `matcol.py`: detailed mesh, normals, material map, cavity.
3. `base.py` (sets and views), `repaint_views.py <set ...> [only=<view>]`: inputs for the painter; brief `references_repaint/CODEX_BRIEF.md`; `codex_repaint.sh <set>` paints a set, `codex_edit.sh <set_view> <change>` corrects one picture. 94 pictures, one view each.
4. `project.py <set ...>`, `merge.py`: pictures to texels, sets to one tone, unseen places filled with the grain of their own material.
5. `compose.py` with `tune.json`: grade, sheen, relief, tier mask and ramps (A green, B blue, C red; only the cloth changes). Body and head skin share one grade.
6. `export_tex.py`: `export/t/`. `game.py cook`, `game.py shoot day dark day_back dark_back fight` (fight = blow and corpse): private game pictures. `stills.py <spec.json> <folder>`: lit close-ups with normal maps, any clip and frame (Blender, Cycles).
7. Checks: `seams.py`, `normal_sign.py`, `../claude/under_cloth.py`, `../claude/openings.py`, `../claude/speed.py`, `../claude/materials.py`; `../claude/gates_c2.sh` runs all gates on `export/t` (results `review/claude/c2/`), `../claude/corpse.py` the height of every part of the corpse, `../claude/sums.py` writes `ready/sha256.txt`.

A new timing of a clip goes into `fit.py`, `frames()`, and then `cloth.py sim <clip>` must run before the export.

## Rebuild the STOP B3 export

The starting point is the verified STOP B2 pair in work/b2, the B2 sample and projection files,
the frozen layouts, the unchanged maps in work/paint and the same geometry and motion inputs.
Keep review/stopB2 for the identical crops, installed game frames and original cameras.
Run the following command only when a rebuild is requested. It replaces export/, ready/ and
the B3 pictures. The earlier build.sh below generates the historical B2 version.

```bash
env LOCAL=1 /home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave/leadf_heavy.sh mm8_m440 6 env TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m440_astra/work/tmp OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m440_astra/scripts/hue.sh
```

scripts/paint.py --hue checks the reconstructed atlas against B2, then grades only Skin and Oak
after the distance filter. A smooth blend in the rest pose carries the body colour through the
neck into the face. The pass holds 8-bit Rec. 709 luma constant to rounding accuracy. The normal
maps, roughness, masks and all other images stay frozen. scripts/hue_check.py checks the
non-colour buffer bytes and all other GLB content against B2. scripts/colors.py uses the brighter
60% of each crop on shape.jpg. The private tours cover only day and tomb at this stop.

## Historical STOP B2 export

From the repository root, use one slot. The full review uses local ffmpeg and the live actor data.

```bash
env LOCAL=1 level_generation/creatures/opus_wave/leadf_heavy.sh mm8_m440 10 env TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m440_astra/work/tmp OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m440_astra/scripts/build.sh
```

Keep the frozen work/{head,body,club}_uv.npz, work/a4, work/b, review/stopB, the six painted projections in
work/paint and the generated mesh, detailed sculpt and motion inputs. scripts/build.sh
bakes the high detail, projects the art, embeds the maps and writes the two GLBs.
scripts/game.sh cooks the local overlay, writes ready/ and runs seven main tours
plus eight isolated level comparisons. scripts/tables.sh compares the ready exports with the UV audit, scripts/evidence.sh
makes the tier sheets and verifies the freeze, and scripts/gates.sh tests the full export.
The wrapper above reserves the bake cap for this whole sequence. Running the final stages
separately uses cap 6, including the game. Keep work/film/lead exclusively for the lead.
Only rebuild in an authorised round because the review and ready files get replaced.

The local audition data in work/motion.npz is required. To regenerate it use the same wrapper
with python3 and scripts/audition.py. The exact source list lives in work/sources.json.
The source mesh in work/sculpt.blend has closed surfaces, vertex groups and the separate hidden club.
scripts/export.py writes the skinned body and rigid attachment. scripts/rig_view.py imports both
into work/rig.blend for review, checks the club against glTF at three poses and opens on Attack.
The rig is hidden in the viewport. Unhide it to change the active action. Axes in the generators
are X to his left, Y up, Z forward. The sculpt is dimensioned in millimetres, the export in metres.

The deliberate roll exceeds the ordinary side and bob limits. The report lists each exception.
The right fist holds a 56 mm grip. The foot targets use 377 / 347 mm links,
a flat support interval and the donor ankle arc. The step and the roll onto the back use their own keys.
scripts/build.sh runs the gates and makes the comparison boards from the exports.
scripts/contact.py tests both arms, head, club and gear at every key and all four live gaze limits.

## Round 1 review

The original measurements and faults are in review/stopA/REPORT.md. The lead returned that
round for a continuous skin, revised gear, a wider wind-up, heavier steps, new fall and far
coverage. work/before contains the two first-pass GLBs used for comparison. The current
exports are export/mm8_m440.glb and export/mm8_m440_club_astra.glb.

## For the lead — regression case

The source rows use scale 154.31227443749754, offset 0, skins m440_a, m440_b, m440_c.
Keep M440, Club, B_Spine, B_Neck, B_Head. The new prop is mm8_m440_club_astra.glb.
Standing 2, Walking 0.96, Running 22/30 (spare), Jog 0.74, Sprint 0.63, Attack 1.600,
Hit 0.5, Fidget 2.4, Death 1.45, Dead 1 s. Strides in metres are 1.654336, 2.37, 2.7509,
3.5983 respectively. Both attacks use Attack at 0.955. Eight native holds of 0.125 s
give a factor of 0.955 with 0.645 s left for follow-through and return.

The “mm8 Ogre actor bindings resolve merged monster ids and the fitted club” regression
still names the old club path in tests/ScriptedMapRegressionTests.cpp.
ModelAnimationTests.cpp also loads the old club, samples at 26/30 and expects
41/30 total, club displacement over 0.4 m and Death to join Dead. Revisit the old path only
at an authorised install. S4 and S5 use temporary private overlays. The engine and tests stay untouched.

## Round 2 shape and motion

S2 follows the 18 points in the lead review. The base is the CC0 MakeHuman mesh with MPFB's
standard joint positions and weights. scripts/dump_body.py and face_ids.json are adapted from
mm6_natm_opus and mm8_m656_opus. Keep work/before for the original unpainted comparison.
To rebuild work/base.npz, use the same local wrapper as above with
BLENDER_USER_EXTENSIONS=/home/pjasicek/.config/blender/5.2/extensions and run Blender
background with factory settings, five threads and scripts/dump_body.py. The main review
command uses this generated base. Use the same Blender version for identical reduction
results. Blender 5.3.1 was used for this review.

The A2 export uses the retained 59 joints. The A pose opens both arms by 36°.
The subdivision in scripts/body.py produces 53,514 skin points. scripts/sculpt.py reduces
the continuous skin and fitted kit separately. scripts/detail.py builds work/detailed.blend
with displaced skin, stitched edges, strands, nail beds and individual scales. scripts/compare.py
uses the exported skeleton on that detailed source for the grey study. The other views read
the GLBs directly. All material colours remain provisional.

Walking support is 56.4% per foot with two handovers per cycle. The charging clips have a
steadier club. Attack keeps the 0.955 s marker and extends recovery to 1.600 s. Death is
1.450 s with separate kicks and a delayed helmet and club landing. Fidget is 2.400 s.
Review the existing hardcoded 41/30 s expectation before any later installation.

The second pass uses 11,960 / 3,962 / 1,566 / 764 body triangles and
1,612 / 806 / 402 / 180 club triangles. The spikes share the chest mesh in the
two far levels. The distant horns grow out of the head. All four shadow meshes use
the same construction. The coverage test recorded 0 / 1 / 1 / 0 uncovered rays.
See review/stopA2/coverage.jpg and see_through.txt. No thigh crossings were found
in the cloth test over 731 keys. All 42 boards were decoded on the final build.

Compare detailed.png, before_after.jpg and victim.jpg in review/stopA2 first.
The 45° shoulder measurement is 38.2% of height, the club 79.6%. Chest rotation
is 92° against 141° installed. The walk uses deliberate extra vertical, lateral
and pelvic travel. The charge uses extra vertical and lateral travel. See the report
for the values and the remaining profile, armpit and cloth concerns. Wait for the
lead's review before freezing UVs.

## Round 3 body and gear

Read review/stopA3/REPORT.md for the eleven review points and gate results. Start with
profile.jpg, detailed.png and before_after.jpg. The first tracks the spine in Walking and
the Attack wind-up, with the installed figure, A2 and A3. shape.jpg gives the sprite
comparison. one_metre.jpg compares the face. View switches.jpg at 100% for the actual
pixel transitions in both directions. coverage.jpg enlarges the same levels for inspection.

Keep both accepted A2 exports in work/a2. scripts/sculpt.py takes the approved near helmet
from that body. scripts/compare.py needs the pair for the A2 column. scripts/seams.py checks
the club file, time arrays, non-cloth rotations, helmet and vest against the exports. The
model now has a lower head 100 mm nearer the hump. scripts/anatomy.py shapes both the game
and detailed surfaces. scripts/leather.py cuts the vest on the skin and shares its weights.
The lining-to-skin correspondence is in work/panels.npz. The ten measured bounds in
review/stopA3/harness.csv include the 0.5 mm inset.

The A3 body uses 11,922 / 3,840 / 1,598 / 888 triangles. The four shadow levels use
1,124 / 936 / 566 / 338 and the original A2 club uses 1,612 / 806 / 402 / 180. The far
models carry the armour and harness colours on the body. The separate closed mail and
rag follow the three garment joints. The shader colours are temporary. Keep the same
material regions for the future shared UV layout. UVs remained unfrozen at STOP A3.

## Round 4 · STOP B

The approved A3 exports live in work/a3. The four a4_ boards capture the changes before
paint. The crest runs over the brow, the reduced horns and tusks are closed forms, and
the raised dark loin panel is part of the continuous body. The cuffs narrow at both ends.
Standing tips the club off the mouth. The knee lifts two asymmetric cloth layers.
scripts/drape.py fits 36 mail controls to the moving seat and presses the rear rows
onto the ground in the fall. scripts/fold.py adds FrontFold for the late ninth point.
It shares Front's influences, turns the rag over the buckle and fits the hanging edge
to the resting belly. Compare settling.jpg to the original a4_skirt.png. The last
Death sample and the entire Dead clip agree. The final rig has 96 joints.

scripts/sculpt.py reduces the skin and fitted pieces separately, uses dedicated horns
and tusks at the middle distances, and keeps closed garment silhouettes and simpler
shadow meshes. At the two far distances scripts/paint.py takes the harness outline
from the fitted panels and paints the front plate over brown calf wraps. The body uses
11,924 / 3,996 / 1,598 / 888 triangles, shadows 1,124 / 936 / 566 / 338 and club
1,612 / 806 / 402 / 180. The master cloth colour and mask serve all three PAL ramps.
PartUV and Sparrow packed head 80.80%, body 74.03% and club 83.68%. Each level has
its own islands in those same three layouts. Do not rerun scripts/freeze.sh or a4.sh
on the accepted layouts. The late change uses only cloth weights and transforms.

ready/actors_rows.patch changes only the three proposed club paths. Archived STOP B hashes in work/b

```
8b675f4f7870b8499d556ca94f349cb81b01110983940c81e11d9dbadebdcbc7  actors_rows.patch
1ebe92136a70aedcc5b44f5008e8dfd7a3f1174795a9789e282ded802118ee3a  mm8_m440.glb
9c05500d51c25cf37d66f38c9633a3065ff3d341cbbe98cf27283f266d199baa  mm8_m440_club_astra.glb
```

See review/stopB/REPORT.md for exceptions, measurements and the private game comparison.
Keep the original asset trees and regression expectations unchanged at this stop.

## Round 5 · STOP B2

Read review/stopB2/REPORT.md first. The comparison with the frozen STOP B source uses
work/b for the unmodified exports and vertex order. Keep that folder as a build input.
The S5 colour pass reuses the same six projections and the same three UV layouts.
scripts/paint.py halves the broad skin variation, softens the flush, keeps the tier dye
off the wrists, narrows the fingernails, darkens the helmet and removes the spike stains.
It transfers corrected LOD0 colour to LOD2 and LOD3 by surface area in rest coordinates,
with separate filters per material. The last helmet uses one steel tone.

The two geometric fixes are narrowly scoped. scripts/fold.py uses projected intersections
between fabric and supporting triangles in Dead to adjust FrontFold weights on both layers.
The fold and all its animation channels are unchanged. scripts/anatomy.py tucks two inside
mouth vertices forward on the last reduced head. work/M440_LOD3.npz includes the fix.
scripts/frozen.py checks the changes against STOP B. No repack, new rig or clip edits.
scripts/gates.sh also builds the paired colour crops, right horn ray check and far detail
comparison. The private tours use the same camera scripts as STOP B.
The supplemental ray run used the local copy work/tmp/each5.py with every key at two angles.
work/tmp/calf5.py replays its one pre-existing left calf hit on the old and new GLBs.

The STOP B2 candidate is now in work/b2. The proposed patch changes the club path only for 31–33.
Attack is still 48/30 s and the marker is 0.955 s. Leave the old 41/30 s expectation
and installed model bindings to the user. Nothing installed. STOP B2 SHA-256 values follow.

```
8b675f4f7870b8499d556ca94f349cb81b01110983940c81e11d9dbadebdcbc7  actors_rows.patch
dbe7a2cd3dab7c06d0a31ccb2203fec06a09ca532cc266061689fceef8a69971  mm8_m440.glb
807af54104b391e31eed5526af3535d334514d119c43da296199d86168b635ae  mm8_m440_club_astra.glb
```

## Round 6 · STOP B3

The hue-only review is in review/stopB3/REPORT.md. The data in colour_only.txt, luma.txt and
boxes.csv refer to the current pair in ready/. The 48/30 s attack and 0.955 s marker remain
unchanged. No install or regression edits. Current SHA-256 values follow.

```
8b675f4f7870b8499d556ca94f349cb81b01110983940c81e11d9dbadebdcbc7  actors_rows.patch
e50c86711b73dba31a77a2fc81b626bbb7f87be6d4b078491438eb444002b408  mm8_m440.glb
5d21e0484d6352626dafbc7dc2ab296cec700cd8735bb4d06c43b21f2e7c9e42  mm8_m440_club_astra.glb
```
