# M352 · Astra · Stage 2c

Run `bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m352_astra/scripts/rebuild.sh`.
Use the project machine with Blender 5.3.1, g++, Python, NumPy, SciPy and Pillow. The wrapper limits the
headless Blender runs through `tools/heavy.sh 16` and runs the review under a 4 GB limit.
It needs the HD masters, the native sprites, the before-install backup and the four MM6 comparison actors.
Generated work and review images stay local. Keep the blend, masters, backup and review together.

## Source

The frozen UV rig is `work/uv.blend`. The editable quad source is `work/mm7_m352_astra.blend`. The construction scripts use millimetres and write metres.
I adapted the MM6 pman and pmn2 scripts, including their face grid, hand loops and triangle checks.
`townsman.py` fits the portrait, jaw and beard. `locks.py` joins the fall to the crown and splits only the last six rounded ends. `body.py` and `arms.py` build the garment, legs,
shoes, belt, sleeves and hands. The two openings have 18 edges each, shared by the tunic and sleeve panels.
The turned sleeves return to the arm above the cuff. The loose strap has four through holes and its own closed shell.
Keep the split normals on the locks. Brow belongs with Beard and Forelock with Hair when making masks.
Forelock includes the upper ear region. Cloth stitching and individual hairs are paint details.

`stage1.py` reopens the saved scene and checks for one mesh with no UVs, rig, modifiers or animation.
`check.py` tests winding, edge and vertex topology, triangle intersections and face centres inside another
component by majority ray parity. It also checks ten distinct fingertip components after cutting proximal rings.
Lengths follow the centres of successive rings. `fairing.py` measures actual triangle normals including quad
diagonals. The 35° test covers the broad facial planes, hair shell and roots, beard, neck, arm, smooth garment
panels, trousers and shoe uppers. As in pman, fine anatomy and hard details are outside this test. These include
the eye sockets and lids, nose, lips, ears and overlying forelock, hands and digits, turned edges, soles and hardware.
The outer edges and return around the six ends are creases. The crown and outer ridges are smooth.
The 12° flow check ends where the five slits begin. The full bend lists in `gate.json` include the
three terminal turns too. Measure each notch along Z to the midpoint of the two neighbouring lips,
width in the horizontal plane between the centres of the two edges, thickness between paired
outside and inside points, and gap at the cloth-facing edge. `silhouette.py` compares the lower
outline to the dark mass of 02 at the same camera as the body test, using both directions.

`grow_beard` keeps the growth offsets on the facial loops. The clean-shaven construction surface in
`work/surface.npz` uses the final vertex positions less those offsets. It is an estimate under the hair.
There is no buried second face in the blend. The cuts in `measure.py` exclude throat, scalp and ears and
measure each side separately from the midline, at depths relative to the most forward skin point at each height.
The FMP table supplies a lower bound against hollow cheeks. The man's lower jaw is deliberately broader.

## Review

`review.py` projects the same A-pose for every master. Cameras use uniform scale and separate alignment for
each painting, including a −1.54° roll on 04. There is no local image warp. The CPU raster uses Blender's
triangulation and corner normals, two samples per axis and grey region values blended at the beard and hair
roots. Reference alpha is thresholded at 50%. The head crop applies to both masks, leaving the full pictures
intact. `cameras.py` records manual observations. Amber traces master gradients, coral crosses mark the
observations and green circles show the projected mesh vertices. Errors use crown-to-chin height.

`trials.py` opens the saved model in a separate process and adds a disposable section armature.
It evaluates the controls and refits the elbow, shoulder, hair and throat loops where necessary.
The pose pictures and intersection tests use those same corrected positions. The solve includes neck lift at
extreme pitch and local relaxation where cloth bunches. Those clearances will need fresh tests on a weighted rig.
`sheets.py` draws posed surfaces with recalculated normals. The comparisons use identical neutral clay lighting.
The perspective camera is at M352's eye plane and estimates that plane from crown and nose for the MM6 men.
The lineup uses the bindings for pman_v2, pfem, gua, cle and the old and new M352 on one ground line.
In Stage 1 only these comparisons read GLBs. The new mesh is generated entirely from the scripts.

## Lead revision and animation

`review/STAGE1B_REPORT.md` supersedes the first report. The later change to the lower hem puts the split
between the legs. The inside and outside of each tab share their root weights. Its free edge follows the
corresponding thigh panel. The posed reach in the first report used a temporary armature. Use the actual
`Fidget` action for the cuff now.

After rebuilding Stage 1, run

```sh
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m352_astra/scripts/rebuild.sh stage2
```

This needs the MM9 source actors, `../mm7_m352_rework_codex/work/01_pmale.glb`, the shared GLB readers
and gate scripts, and FFmpeg. Individual steps after `stage2` are `sample animate rig contact gait arm look
aim audit audition pictures`. Run them in order after changing the mesh. The contact results feed the audit
and the Fidget detail. Intermediate data under `work` is shared by the scripts in this project.

Open `work/stage2.blend`. The rig starts at rest with no action selected. Select Astra and pick one of
the seven preserved actions in the Action Editor. Scene rate 30 fps. The files in `work` use Blender
millimetres for mesh checks and metres for joint translations in the pose archive.
`work/candidate.glb` is the unpainted single-mesh test for the shared gates. Keep it out of the game.
The earlier no-rig assertions apply to the A-pose file only.

`takes.py` samples donor worlds. `bind.py` uses the peasant's axes, fits the rest centres and blends
the neck influence down the hair and into the inside of the collar. The three chains descend from B_Head. Two additional supports under
Spine3 move the ends with recoil and landing and keep them on the back during a level look.
`motion.py` retains the source beats, refits the leg poles and support phase and seats the right fingers.
`rig.py` evaluates Blender's modifier at half frames, checks against the skin calculation, saves and reopens.
`contact.py` tests all triangle pairs except pairs sharing a vertex. The tab statistic uses every free-end
corner against trouser triangles. `audit.py` uses 61 uniform time samples per take for travel and speed.
It uses the cleric wrist equations with M352 bone names on both sides. `aim.py` reproduces the extra neck
and head half turns on all half frames of Standing and Walking for `review/look_contacts.txt`.
The grid checks the head, neck and yoke through 45° yaw and 20° pitch each way. The 60° and 35°
static trials remain separate. `audit.py` also checks the stretch of every triangulated garment edge.

See `review/STAGE2B_REPORT.md` for the revised checks and `review/STAGE2_REPORT.md` for the original donor choices.
## Stage 2c

Open `work/uv.blend` for the two-material rig. See `review/STAGE2C_REPORT.md` and `review/freeze.json`.
Both neutral GLBs and ordered JSON requests are local in `requests/`. No claim, submission, install or binding edit.

After the model and motion checks, the local sequence in a fresh build is
`scripts/rebuild.sh stage2c plates`, then `stage2c body` and `stage2c head` independently after inspection,
then `stage2c export check masks prepare`. Invoke the shell scripts with bash. Keep the current
`work/uv.blend` and upload coordinates frozen. Sparrow packing varies between runs. On this freeze,
`bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m352_astra/scripts/rebuild.sh stage2c check`
rechecks all seven actions without changing the UVs.

`atlas.py` starts with weighted PartUV charts. `tailor.py` preserves detail charts and uses construction
edges for the main panels. `density.py` biases the continuous facial chart toward the eyes.
`uv_overlap.py` checks the final packed coordinates including the free corner inside the buckle.
The exact saved triangles keep their original diagonals. `static.py` reimports the uploads and
`uv_check.py` measures them through the shared texture checker. `regions.py` writes RGB weights in tunic,
hair, beard order with alpha zero. `uv_review.py` samples the saved masks on the mesh. `prepare.py`
tests local file expansion using the wrapper module and records hashes. It does not submit requests.

## Stages 3 and 4

The accepted Stage 2c sources and the two archived retextures are the inputs for the local candidate.
Keep the upload UVs and `textures/raw/` intact. The outputs are selected in `creature_3d_progress.json`.
Both replay commands are offline, using the existing working files and the house environments.

```sh
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m352_astra/scripts/rebuild.sh stage3
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m352_astra/scripts/rebuild.sh stage4
```

Stage 3 starts with an unlit check. `ao.py` bakes both material sets together. `grade.py` and
`wool.py` edit in bind space, then downsample and fill the gutters. `ramps.py` uses the MM7 ACTs.
`colour_gate.py` records estimates and coverage checks. `plates.py` uses the same lookup as the
tier baker. The measured daylight reference is `review/inputs/luma_before.txt`.

Stage 4 exports the same joints and motion. `reduce4.py` favours the eyes, cuffs, hands and buckle,
then `unwrap4.py` lays out only the reduced levels. The house bake supplies surface correspondence
and `balance4.py` averages maps and measures each dyed region before publication. Run `stage4` with
a step name to isolate a check. `parity` precedes `audit`, and `viewer` precedes `browser`.
Serve the checkout over HTTP for `review/viewer/index.html` so its shared Three.js imports resolve.
The test uses a temporary loopback server and closes the browser and server on exit.

See `review/STAGE3_REPORT.md` and `review/STAGE4_REPORT.md`. This round ends with the GLB and
binding proposal for review. No installation, runtime changes or in-game captures.

## Stage 4b · Local paint and distance levels

`review/STAGE4B_REPORT.md` describes the second candidate. The original measurements, maps and
GLB used by the colour and freeze comparisons are in `work/s4b/`. Keep that baseline with the
original raw downloads. The lead's daylight readings are in `review/inputs/luma_candidate.txt`.

For offline replay from the signed-off UVs, poses and existing AO, run the following from the
creature folder. The first command checks the 4K detail before reviewing the final 1K head.
The second compares the decoded motion with the first candidate and replays the reduced ankles.

```sh
bash scripts/stage3.sh grade detail4 wool colour_gate plates
bash scripts/stage4.sh build reduce bake balance publish audit switches viewer browser
```

## Stage 4c · Head paint and chest shading

The comparison uses candidate 2 in `work/candidate_v1/mm7_m352_v2.glb` and its saved
head set in `work/s4c/graded/`. Preserve those along with the prior 4b inputs. The 4c
scripts now compare against the second candidate. See `review/STAGE4C_REPORT.md`.

Offline replay uses the existing UVs, body bake, motion caches and AO. The head transfer
uses the three candidate 2 atlas layouts already in `work/s4/bake/`. Run from this folder.

```sh
bash scripts/stage3.sh grade detail4 colour_gate plates4c
bash scripts/stage4.sh build geometry heads balance publish check4c switches viewer browser
```

The game sheet uses the archived v2 paint, the current grade and masters 06 and 07 at the same scale.

## Stage 4d · Brow options A and B

`bash scripts/stage4d.sh` replays the two grades, distance transfers, export comparison
and four requested sheets. The baseline is the local `work/candidate_v1/mm7_m352_v3.glb`
with its unchanged 4c maps in `textures/graded/` and `work/s4/balanced/`. The brow
pass uses the raw head and the 4K grades in `work/s4b/` and `work/s4c/`. The two
sets of replacement head base colours and masks are in `work/s4d/A/` and `work/s4d/B/`.
The viewer still shows candidate 3. See `review/STAGE4D_REPORT.md` before selecting.
