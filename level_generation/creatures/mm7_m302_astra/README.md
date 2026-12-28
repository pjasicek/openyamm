# mm7_m302 · Astra · lead E · 2026-12-26

Brief: [astra_prompts/mm7/B04_mm7_m302.md](../astra_prompts/mm7/B04_mm7_m302.md). Task and reviews: [lead_messages/mm7_m302.md](../opus_wave/lead_messages/mm7_m302.md). Rules: [BATCH5_NOTES.md](../opus_wave/BATCH5_NOTES.md).

| Item | Round 6 |
|---|---|
| Codex session | `01a2b070-cc3f-74d1-bfa9-147e277a2dab` (gpt-6.3-astra, xhigh), also in `work/session_id` |
| Rounds | `lead_briefs/s<n>.md` -> `astra_run_s<n>.log`, `astra_last_message_s<n>.md`; started with `bash level_generation/creatures/opus_wave/astra_round.sh mm7_m302 <n> <prompt file>` |
| State | INSTALLED 28 Dec 2026 on the user's word: body 393f3854 with far levels, shadows and rows; the club keeps its file name; back-up in work/before_install |
| Installed | no. Nothing goes into `assets_dev` or `assets_source` until the user says so |
| Inputs | Reviewed the six enlarged sheets, the previous game shots, masters and reference turnarounds. The sprite sets proportions, cap curl, leg seams and gestures. |
| Motion | The approved separate club stays at Sword. Retargeted the second approved walk and the run, tried both dwarf attacks and built an overhead cut. No spells in monster_data 322–330. |
| Stop | [STOP D report, measurements and picture index](STOP_B.md). Await instructions. STOP_A.md and STOP_A2.md are historical. The bind and sculpt pictures in review/stop_a were refreshed at B2. |

## Claude round: current model (STOP B2, 27 December 2026)

**Superseded by the final candidate of 27 December 2026: see `HANDOFF.md` (top) and `ready/INSTALL.md`. Walking is .875 s with stride 1.0354 m, Jog .680 s with 1.6052 m; Death is new; far levels and shadows exist. The table below is the state of STOP B2.**

Candidate: `export/mm7_m302_p.glb` (painted, LOD0 only) with the club `export/mm7_m302_club_p.glb`; the same files with checked rows, patch and `sha256.txt` are in `ready/`. 11,982 triangles, 2 primitives, 85 joints, at most 4 weights. Nothing is installed; far levels and shadows come after the reviewers. Shape and clips: `export/mm7_m302_c.glb` (grey, `scripts/claude/grey_run.sh`); order of the steps in `HANDOFF.md`. `export/mm7_m302.glb` is still the Codex model. Where the sections below disagree with this one, this one is right.

Paint: 60 pictures (15 sets, four single views each) in `references_repaint/claude/`, atlases body 2048, head 1024, club 1024. Computed: only the ribs of the sleeves, the soft shade at the edge of the beard and the filling beside the tail of the cap (from painted felt). Build, all in `scripts/claude/tex/`: `all.sh` from the pictures to the GLB, `check_b.sh` (grade, GLB, gates, boards, `ready/`; `lane_e.sh local 24`), `game_b.sh` (nine looks in the game by day and in a dungeon beside the original sprites, the blow; `lane_e.sh local 6`). Settings of the grade: `tune.json`. Faults and repairs: `CLAUDE_FIXES.md`; boards: `review/claude/stop_b2/`.

| Clip | Seconds | Now |
|---|---:|---|
| Standing | 1.800 | arms hang as on the bitmap, elbows closer; beard down to the tip on the vest |
| Walking | 1.000 | legs as before, beard swings; stride 1.22 |
| Jog | .700 | new: Legends of Might and Magic dwarf run on his leg length; stride 1.7295 |
| Attack | 1.500 | new: body from a right-hand mace blow of the local RPG humanoid set, hand path authored; hit key 20, .667 s as before; the weight settles until key 28 |
| Fidget | 2.500 | takes the beard under the chin and strokes it down |
| Hit | .625 | club thrown up, left foot 197 mm high and down after .3 s, beard swings a little and falls back |
| Death | 1.200 | as before, legs re-solved, club clear of the legs, beard falls on chest and shoulders |
| Dead | 1.000 | last key of Death: boots, hands, club, head on the floor |

Build: `scripts/claude/hands.sh 780` (hands, Blender), then `scripts/claude/stop_a_all.sh` through `opus_wave/lane_e.sh server 8` (mesh, clips, gates, detailed mesh `work/claude/high.npz`, all pictures). `mesh.py` takes face, nose, ears, eyes, cap, vest, shirt, belt, boots, legs and laces from the Codex mesh `work/shape.npz` and makes the rest new. `clips.py` holds every clip, `motion.py` the rig and solvers, `check.py` contact and speed per key, `ren.py` the renderer for all pictures. Donor names are only in `work/claude/donors.json`.

### Limb thickness

Per cent of body height, horizontal cuts at the same height, right and left limb. The native bitmap alone decides (one pixel is .67 %; its widths are counted by hand in the pixel rows, dark outline included, as the arm lies in front of dark parts). Program `scripts/claude/widths.py`, picture `review/claude/stop_a2/limbs.jpg`.

| Limb (height) | View | Native | STOP A | Now | To native |
|---|---|---:|---:|---:|---:|
| Upper arm, middle (64 %) | front | 8.7 | 12.3 / 12.4 | 8.2 / 8.3 | -6 % / -5 % |
| Upper arm above the elbow (60 %) | front | 7.3 | 11.6 / 10.7 | 7.8 / 7.5 | +7 % / +3 % |
| Elbow (57 %) | front | 7.3 | 8.7 / 8.5 | 7.1 / 6.7 | -3 % / -8 % |
| Cuff, middle (50 %) | front | 6.0 | 7.4 / 7.2 | 6.3 / 6.0 | +5 % / +0 % |
| Wrist (47 %) | front | 5.4 | 6.6 / 6.4 | 5.6 / 5.3 | +4 % / -2 % |
| Thigh (36 %) | front | 12.0 | 13.2 / 13.2 | 12.7 / 12.6 | +6 % / +5 % |
| Knee (28 %) | front | 9.4 | 11.9 / 12.0 | 9.8 / 9.6 | +4 % / +2 % |
| Boot fleece (20 %) | front | 14.0 | 14.2 / 15.0 | 14.1 / 14.1 | +1 % / +1 % |
| Calf, boot shaft (14 %) | front | 10.7 | 10.9 / 10.4 | 11.0 / 10.7 | +3 % / +0 % |
| Ankle (11 %) | front | 9.0 | 9.1 / 8.9 | 9.3 / 9.2 | +3 % / +2 % |
| Boot above the foot (9 %) | front | 8.0 | 8.5 / 8.7 | 8.5 / 8.6 | +6 % / +7 % |
| Upper arm above the elbow (60 %) | side | 8.0 | 11.6 | 8.5 | +6 % |
| Elbow (57 %) | side | 7.3 | 9.4 | 7.2 | -1 % |
| Cuff, middle (50 %) | side | 6.3 | 7.5 | 6.2 | -2 % |
| Rear calf (11 %) | side | 11.3 | 11.6 | 11.8 | +4 % |

The side view hides upper body and thighs behind arm and club, so no native width can be read there for wrist, thigh and knee. The front calf in the side view is boot shaft and heel together.

## Regression case

MM7 322–330 and Rise of Baa's nine descriptors use the same body. Xeen uses 322 and 325 via the stock rows. Keep scale 89.57, yaw offset −1.570796327, upper body B_Spine, look shared by B_Neck and B_Head. Proposed limits are ±30° yaw and ±15° pitch. B_R_Hand carries Sword, with the approved separate club unchanged. Test a step and overhead strike at 0.667 s, then check the planted foot in Hit and each corner of the look while he strokes down the beard. Arms spread at the end of Death and the club lies along his right side.

| Clip | Seconds | Binding or test |
|---|---:|---|
| Standing | 1.800 | standing, cast and unused ranged alias |
| Walking | 1.000 | walk, stride 1.22 |
| Jog | .700 | run, stride 1.7295 |
| Attack | 1.500 | melee, impact key 20 of 0–45, 0.667 s |
| Fidget | 2.500 | left hand rests, strokes the beard, returns to belt |
| Hit | .625 | kick with left leg, raised left arm |
| Death | 1.200 | heel plant, contact at back, legs up |
| Dead | 1.000 | holds last fall pose |

The old MM7 melee alias was Standing. The layer used Jog with impact 0.29 s. In the native descriptors all nine attacks reuse walking (m303w through m311w), eight 125 ms frames. Taking another 0.5 s allows him to recover the weight of the club. The variants stay m302_a1 through m302_c3 in both row proposals. Separate 1K head and body maps are shared across all nine variants at LOD0. Both row sets resolve every clip and node on the painted file.

## Shape and audition

Blender builds a closed shell for each clothing layer, a sculpted face with recessed eyelids, a covered mouth, a centreline crook with three joints and a continuous beard shell with two four-joint chains. 85 joints including 30 finger joints and two eye pivots. Work files are regenerated in work/. The club attaches separately at Sword, as in the live rows.

| Role | Source | Reason |
|---|---|---|
| Standing | Previous MM9-derived shoulder motion with new breathing and stance | Retains his low right wrist and lifted chin |
| Walking, Jog | Approved source cycles, re-solved | Preserve foot travel and cadence. Old walk up 7.7%, tilt 7°. Old jog up 10.7%, quick 1.4%. Both need less bounce for this wave. |
| Attack | MM9 dwarf A | Overhead line reaches forward. LoMM dwarf B draws across his belt and finishes wide. See TryA and TryB, raw auditions on our body. |
| Fidget | Previous MM9-derived turn and custom reach | Stroking needs contact on this shell |
| Hit | Hand keyed from the bitmap | The previous reaction kept both legs down. Plant his right foot, throw the left up and lift the beard. |
| Death | Hand keyed from the bitmap | The previous motion left the club high. The new one drops him on his back, with both legs kicking up and his weapon beside him. |
| Dead | Held end of Death | Matching poses prevent a pop into the corpse. |

## Decisions

The side and rear bitmaps show a centred, open hook. I kept its gap, the short nape and uncovered ears. The front silhouette gets the broad head, narrower thighs and a short strip of shirt above the belt. The X stitches are geometry. The master fills out the breeches, loses those crosses, shifts the hook and gives the club deep ridges. The approved club keeps its original geometry. The clay colours separate surfaces for review. The detailed mesh carries the ribbing, curls and creases. The stock club retains its bark texture and attachment transform.

The two beard chains hang from the spine. The roots follow a blend of chest and head movement and carry the moustache into the beard. This leaves the lower beard free to lag during a look. The long beard stays under the free hand when a look is added. At the old ±45°/25° the beard folds at the chin, the moustache meets the collar and the hook catches a shoulder. I recessed the collar under the jaw up to 15 mm and lowered the wool on the front of each shoulder up to 13 mm. All 1,124 corners at ±30°/15° clear the hook, sideburns, moustache and beard. The row patch narrows both limits. The grip is solved against the club surface. The falling right hand and club share one transform, and the tilt puts the club head on the floor.

## Round 2

- The MPFB hand pose and extraction in scripts/mpfb.py use the local CC0 MakeHuman body and the solver from mm7_m190_opus. Each wrist is cut and capped before reduction. The grip receives another fit against the actual polygonal club. The web of the thumb wraps further round the tapered side after inspection of the wrist films. The fingers keep their joint hierarchy, with no change of grip during the swing or fall.
- The broad crown rolls over into a thicker returning hook. The collar blends into the wider armhole wool. The waist draws in under the shoulder blades. The cuffs are 103 mm deep. Seven X stitches on each leg reach down to them. Boots have a pinched ankle, raised sole arch and a separate heel.
- scripts/sculpt.py subdivides the exported bind shape and displaces geometry in millimetres. scripts/save_sculpt.py saves the bake source in Blender Z-up coordinates with one object per bake group. It has no UVs, textures, animation or club. The detailed plates show that relief on the Standing pose with the approved club. The game GLB remains Y-up. Both versions use the same scale.
- The lead requested the MM9 motion with a bent elbow behind the shoulder. The donor still drives the free arm and contributes to the chest and weapon arm. scripts/move.py now keys the loaded elbow, pronation and descending arc. Walking adds 4.5° of pitch and more counter-turn. The measurements in STOP_A2.md use the exported tracks and skinned surfaces. The attack and release sheets together show 16 keys. The two victim sheets cover every second key from 6 to 26 plus 27, at 30 Hz.

## Earlier build route through STOP A2

Historical route only. This replaces export/mm7_m302.glb with clay. The current build sequence follows below.

```bash
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra/scripts/stop_a.sh shape
```

- Blender runs `mpfb.py`, then `shape.py` with `head.py`. The rebuildable geometry and joint data go to work/shape.npz. The exporter writes metric glTF in Y-up, +Z forward. `move.py` solves the poses in world coordinates, then `export.py` writes local tracks. The club stays a separate attachment. `gates.sh` runs the final checks. `pictures.sh` renders the exported GLB, then builds and renders the high mesh. The live comparison uses the unmodified stock look limits.
- The previous approved source in assets_source/worlds/mm7/models/mm7_m302.glb has SHA-256 `d46ca68683fefc92fb56d3321859a84d1e9acc99af228a7d1e2ca06e164e8395`. It provides motion and the comparison strip. Keep this identity in mind if the source is ever replaced.
- The local, ignored work/donors.json is an ordered JSON list of two [rig stem, animation name] pairs. Recover from the private library if needed. The zero-based entries are 10 of 17 on mm9/DWARF and 11 of 17 on lomm/DWARF under anim_library/rigs. Keep the actual names in work/ only.
- With `shape`, the build repeats TryA and TryB on the current body. It immediately replaces that temporary two-clip export with the full set before any final measurements.
- `contact.py` uses mesh intersections. The vest, sleeve roots, crotch and nape deliberately overlap at their seams. Read the part names in its output. Its signed nearest samples on concave seams are diagnostics, not a penetration gauge.
- `rows.py` reads both production tables and writes two nine-row proposals and their combined patch to ready/. The private cook reads the full generated tables in work/cand/cooked. No production table is written.

Earlier in-game pictures are under `review/ingame/before*/`. The enlarged native bitmaps are under `review/lead_native/`.

## Round 3 · STOP B

1. The elbow, both forearms and the wrist share the turn. Nine extra sleeve joints per arm carry circular cross-sections. The section test samples twelve rings and eleven intervals on every key. The grip and attachment are unchanged. At contact the stance shifts 11 mm laterally, the elbow opens and the wrist bend drops below 40°. The report separates wrist flexion from total rotation measured above the twist.
2. The cap crown and hook have one continuous loft. A raised cord crossed the cap at STOP B. I buried it inside the crown at B2. The deeper moustache flows into the locks. The armhole rings sit against the vest. The collar has a thicker back. A trouser seat under the belt keeps vest leather out of the crotch. Free fingers curl partway, then open for a gesture. Hit returns through .59 s. High relief now breaks the knee and hip creases, leather grain and forehead lines. Rounded pupils and stud highlights finish in paint.
3. scripts/uv.py uses the project copy of uv_atlas with PartUV, seam trials and four Sparrow packs. The bind geometry, per-face indices and UVs are locked in work/frozen/{body,head}.npz with corresponding Blender meshes and chart reports. layout.py checks source corner positions and indices against the frozen data. Keep this directory. The reduced meshes have separate caches far1 through far7, including four shadow meshes.
4. The built-in image generator painted five studies from this mesh. references_repaint/prompts.json and adjacent guides and outputs are the inputs for another bake. compose.py blends de-lit projection detail with surface-space material work. bake.py uses 20 short rays against the matching sculpt and ten longer rays for local surroundings. Neutral knit and hair retain their light and dark strands. Mask red covers knit, green covers hair. palettes.py verifies the nine ACT hashes, matches the native indexed colours and creates the 16-stop ramps in textures/m302_ramps.json. No Meshy use.
5. far.py preserves major layers independently, replaces collapsed rings with connected sections on the distant legs and vest, simplifies the feet and uses a closed trunk hull on the shadow meshes. transfer.py rebakes from LOD0 at every level. Belt hardware, leg crosses and eyes become surface detail. finish.py embeds the separate maps with shared palette variants, writes the expanded vertex index for the gates and copies the unchanged approved club to ready/. The body has no attached club geometry.
6. In-game the hostile peasant ran away. For the camera test I triggered Walking, Attack and Hit with PlayActorClip on an immobile actor. The fall and corpse use actual lethal damage. The old and new parties have identical positions around mm7_m406. The live combat checks follow under Round 5.

## Round 4 · Review 3

- I kept the original triangulation and the complete skeleton and animation samples. After triangulation, shape.py runs refit.py to bend the right thumb and bring all four finger pads against the existing club. The last grip pass tucked the end of the thumb into the finger outline and bent it across the shaft toward the index. The finger pads and the distal thumb are checked separately in refit.txt, contact.txt and round2.txt. The palm web moved less than 0.5 mm. The new beard tapers from under the cap, broadens over the jaw and has a deeper back, partly supported by the chest in the fall. Both sideburns have a check for outward winding. The low rear corners share the turn with the chest so that they clear the collar at the downward limit. The nape and fleece hems have uneven edges. The collar rolls continuously around the neck. The cap cord sits inside the cap to preserve the established vertex order.
- rebind.py takes the approved tracks from work/clay.glb. Only the head was repacked. The right fingers, collar and cuffs retain the existing UVs on the body. The old body correspondence and new head correspondence are checked in layout.py. The face retains the Round 3 sculpt and skin paint recipe. Texels are resampled on the new charts.
- fibres.py follows each row of the beard, brow, temple and nape lofts from root to tip. The bake and paint use the same flow and irregular lock widths. Overlapping curls add small highlights and warm hollows on the white trims. The iris and stud centres are shaded by radius. LOD3 receives matching colour at the exposed scalp and sleeve underneath the bracer. No change to the seven reduction layouts.
- settled.py compares the painted GLB and retained inputs with the Round 3 hashes in scripts/settled.json. It checks all clip samples, nodes, skin description, unmoved positions and weights, body UVs, unaffected body texels, ramps, reduction caches, club and row proposals. space.py measures the visible side gap along the forward axis at Standing key 0. See spaceB.txt and spaceB2.txt in review/stop_b.

## Round 5 · Review 4

- The accepted model changed only in the assignment of the knit and hair ramps. `palettes.py` follows SpriteStanding in monster_descriptors.txt to the matching sprite group in m303.yml through m311.yml. Each standing group must have one palette_id. `rows.py` checks the same sprites and skins on the nine layer descriptors. Row 322 uses ACT 303, purple and black. The green and brown reference uses ACT 58 on 325. See the full table and the game comparison in STOP_B.md.
- `finish.py` uses that mapping on rebuild. For this correction I swapped the existing pairs in the GLB metadata and verified that reversing the swap reproduces B2 byte for byte. `settled.py` checks the original ramp values in ACT order against the historical hash. `seal.py` separately follows every variant mapping and checks the assigned pair for both materials at all four levels. See remap.txt, rows.txt and seal.txt in review/stop_b.
- `ingame.py` uses the private table for 322, replacing its directory entry with a fresh file containing Normal AI. The production Wimp row stays intact. The mounted layer uses the original 14173. Both chose pursuit and Attack. During the close-ups the party stepped in after the AI committed. Damage first appears in shot 08 for both actors. See game_strike.jpg and strike.txt. The earlier staged green films illustrate the same grip and swing. Future staged runs use 325.
- To repeat only the new checks with the existing GLB, use the local 6 GB lane command below with `bash "$P/scripts/game.sh" old oldline new line backs ai baa` in place of the tours_d.sh invocation. Use the server 4 GB lane for `python3 -B "$P/scripts/game_plates.py" rows`, then `python3 -B "$P/scripts/game_plates.py" strike` and `python3 -B "$P/scripts/seal.py"` as separate jobs. A genuine miss can leave HP unchanged. Repeat the affected tour if the strike check reports a miss. Keep the attack stats unchanged.

## Round 6 · Review 5

The accepted STOP C package is preserved as an independent copy in work/ready_stop_c. Its body SHA-256 is `36172dab6fdccb890a2502cd5737b28634bf0caf9c2610581454cbe292dd046b`. Keep that directory intact. The approved rig, motion samples, face, body, hands, club and bindings stay fixed.

- The back of the beard follows the raised vest trim down to the belt. The front blends the existing two chains into the chest and waist over several rows so the locks lift and settle through Hit. The bottom narrows into uneven lengths. The contact checks use the skinned export. drape.py samples the back of each section against the nearest coat surface. space.py measures the projected strip of light along the forward axis, a different measurement.
- The knit follows the bent cap from the folded rim to the tip. Three folds vary in depth and angle along the turn. The same coordinates drive the bake and the paint. Shirt and sleeve folds have darker troughs. Each cloth ramp starts at the darkest native yarn swatch. The original hair ramps remain on the face, beard and nape. Only the beard receives the extra broken highlights and finer strands.
- At LOD1 the taper has room for the tip to flex. At LOD2 and LOD3 the simplified vest trim runs across the hollow below the chest. finish.py shapes the back of the beard around those long triangles. The additional sweep in review/stop_b/distance_contacts.txt checks beard against coat on each painted mesh at all 349 keys and the 1,124 live turn combinations per level. Each line gives the counts and first examples without and with a turn. The two counts are zero throughout. At the extreme downward turn, locks can still fold over one another under the mouth.
- compare_d.py checks the export against STOP C across all eight meshes, including unchanged triangles, UVs and vertex attributes outside the beard. It checks the painted surface samples outside the beard and knit, all 72 material descriptions except cloth ramp values, all clips and bind matrices, the separate club, both sets of rows and the patch. settled.py and remap.txt describe the earlier reviews.

## Rebuild the candidate

Each command uses the shared checkout. Keep work/session_id, work/donors.json, work/a2.png, work/hands.npz, work/clay.glb, work/frozen/, work/ready_stop_c/, work/tmp/distance_contacts.py, both work/tmp/*_bake.npz caches, textures/ and references_repaint/. The caches and textures preserve settled surfaces. fit_d.sh writes a temporary clay export using the accepted tracks. Check refit_contact.txt before baking. Leave the head and body UV archives in place. For paint changes alone start with paint_d.sh. The older prefreeze.sh and move.py solve the clips again and belong to the earlier rounds.

```bash
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m302_astra
L=/home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave/lane_e.sh
bash "$L" server 4 env TMPDIR="$P/work/tmp" OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 bash "$P/scripts/fit_d.sh"
bash "$L" server 16 env TMPDIR="$P/work/tmp" OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 bash "$P/scripts/bake_d.sh"
bash "$L" server 16 env TMPDIR="$P/work/tmp" OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 bash "$P/scripts/paint_d.sh"
bash "$L" server 4 env TMPDIR="$P/work/tmp" OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 bash "$P/scripts/check_d.sh"
bash "$L" server 4 env TMPDIR="$P/work/tmp" OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 /snap/bin/blender -b --factory-startup -t 4 --python-exit-code 1 -P "$P/work/tmp/distance_contacts.py" > "$P/review/stop_b/distance_contacts.txt"
bash "$L" local 6 env TMPDIR="$P/work/tmp" OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 bash "$P/scripts/tours_d.sh"
git -C /home/pjasicek/github/OpenYAMM apply --check "$P/ready/actors_rows.patch"
```

The game wrapper copies the runner, binary and settings, hard-links read-only assets and mounts work/cand/cooked above them. Check the tour pictures in work/film, especially clip timing before using the crops. Remove only the local private_game tree by its literal absolute path after the last game exits. Keep the logs with the pictures. Check the manifest from ready/ using `sha256sum --check sha256.txt`. A changed model requires a fresh cook and a fresh seal. Wait for explicit approval before installation.
