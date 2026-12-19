# Cleric of Baa · Astra

## Stage 1 replay

Run the following command on the modelling machine. It recreates the two unrigged Blender files, performs the
temporary pose studies, renders the clay and runs the checks. It replaces the generated files in this project.

```bash
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_cle_astra/scripts/rebuild.sh
```

The script uses Blender 5.3.1 in the background under the 16 GB wrapper and system Python with NumPy, SciPy
and Pillow. The input files are the ten PNG masters in `references_hd/`, the old actor and staff saved in
`work/before_install/`, the base MM6 sprite table and the adjacent pfem, pman and gua Astra LOD0 exports.
The old meshes and neighbouring characters appear only in measurements and comparison pictures. No Meshy job
or game run is involved. Keep the two original GLBs for repeatability.

## Construction and coordinates

- I adapted the Astra male peasant's procedural modelling and hand studies for the cleric. The face is
  built from lid, brow, lip, nose, jaw, ear and hairline loops. The convex eyes use the lid boundaries.
  The hair shares its 86 boundary edges with the head. Front and back views use the same head.
- `head.py`, `body.py`, `arms.py`, `cloth.py` and `ornaments.py` describe the sections. `mesh.py` and
  `fairing.py` round their transitions and supply split normals for the hair, cloth and smaller forms.
  The cloak carries a continuous edge from the bib over both arms and around the hem. The inner and outer
  rails have paired indices in `work/sections.json`. Both sides of the hip slits have closed returns.
  The double cross and ring follow the bib surface. The two cuff rims are about 64 mm apart at game scale.
- The construction frame is in mm at 1,750 mm crown height. `stage1.py` bakes 1,578/1,750 into the model
  before saving. `work/cle_astra.blend` has a single mesh object named `Cleric`, in metres, +Z up, facing
  −Y, left hand at +X. Its object matrix is identity. Do not apply a second height correction.
- `staff.py` builds `work/cle_staff_astra.blend` directly in the attachment frame with +Z along the shaft.
  Grip centre is zero, ring centre +0.4705 m and bar roll −30.363°. The grip has 24 sides, with a maximum
  0.133 mm radial deviation from the test cylinder. The Wood and Gold slots separate the two surfaces for review.
- `verify.py` reopens both files. `photos.py` uses temporary scenes in the construction frame, scaling both
  models and the cylinder together. `study.py` uses disposable controls for the finger sections and
  `trials.py` tests the shoulder opening, neck and hip. The pitch test distributes the turn down the neck
  and shifts the head as it tips. These are isolated fit tests. There are no production weights or clips here.

## Measurements

`review/gate.json` includes the saved-file hashes, part counts, point coordinates, vertex IDs, 24 silhouette
samples per view, test results and checks on the reopened meshes. `work/surface.npz` uses construction mm.
For a check against the current raw renders alone, run the following command.

```bash
/home/pjasicek/github/OpenYAMM/tools/heavy.sh 4 python3 -B /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_cle_astra/scripts/gate.py
```

The silhouette threshold is alpha ≥128. The body fit matches occupied height and centres the bounding boxes,
with a single scale for both axes. The head uses the fixed camera and horizontal bust cut for each master in
`cameras.py`. Head landmark errors use crown to chin, excluding the neck. No local image warps are used.

The smoothness check uses final triangle normals on the large skin planes, smooth ear roots, hair, neck,
sleeves, tunic, legs, boots, belt, cuff walls and both cloth surfaces. The 16 sharp forehead root edges,
facial details, fingers, trim, sole edges and intentional creases have tighter turns. All internal hair
edges count. The interior test checks polygon centres for enclosure by another closed component with three
ray directions and a majority vote. It keeps legitimate lining and cloth hidden by other layers.
The triangle overlap test skips pairs sharing a vertex. Mirror distances use the nearest reflected vertex.
Regional values give median, 99th percentile and maximum within that region.

See `review/STAGE1_REPORT.md` for the results and visual review.

## Stage 1b and Stage 2 replay

The current `scripts/rebuild.sh` produces the revised Stage 1b model and pictures. The original Stage 1
review is archived in `review/before_1b/`. The unrigged model, staff and trial armatures are independent
of the animation file. Run the following after Stage 1b to regenerate Stage 2.

```bash
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_cle_astra/scripts/stage2.sh
```

This uses the local Mixamo FBX files `Spell Cast` and `Dying (7)`, the frozen installed cleric, the
Astra peasant and the shared pose, arm and stride tools. Keep motion data and test files local. The
script rebuilds the scratch GLB, checks the Blender mesh against the numerical skin at each half frame,
reopens the saved file and renders the strips from the evaluated positions. The small C++ rasterizer
is for clay review. `review/head_game.png` also uses the evaluated split normals.

In `work/stage2.blend`, select the Astra armature and choose an action in the Action Editor. The saved
scene opens at rest with no active action. All nine actions use fake users and start at frame 0, at
30 fps with half-frame keys. The bind has the staff fist closed, its middle web triangulated for
flexion, each cuff set about 9 mm farther up the forearm, and a depth offset on the lower skirt lining.
The Stage 1b open hands stay in `work/cle_astra.blend`.

The prop stays in `work/cle_staff_astra.blend`. The review applies the Staff pose to the prop at its
grip origin. In Blender coordinates the rotation to apply is the Staff pose matrix times the inverse
of its rest rotation, with translation at its posed bone head. For a point expressed in staff-local
metres, this is `R @ point + X` using the Staff entries in `work/motion.npz`. The bar roll of +30.363°
in the action cancels the authored −30.363°. The scratch `work/candidate.glb` is a body-only audit
fixture and has no UVs, textures, tiers or LODs. Never install this fixture.

See `review/STAGE1B_REPORT.md` and `review/STAGE2_REPORT.md` for current results.

## Stage 4 review and replay

Use `work/stage4.blend` for the rounded hands, final material sets and nine 30 fps actions.
`work/stage3.blend` keeps the earlier packed maps for comparison. The runtime files are
`export/mm6_cle.glb` and `export/mm6_cle_staff_astra.glb`. Keep the old staff for Xeen.
The candidate rows in `review/s4/actors.yml` belong to this review only.

Run the whole offline sequence with

```bash
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_cle_astra/scripts/stage4.sh
```

The same command takes individual steps in order. It runs each heavy job through the repository wrapper.
Keep the frozen Stage 3 UVs, the original packed body albedo in `work/s3_packed.png` for the contrast check,
the verified downloads recorded in `creature_3d_progress.json`, baked AO,
the existing painted staff, Stage 2b motion and contacts, and the saved input copies in `work/before_install`.
There is no network retexture or installation step.

- `paint` regenerates both texture sets and the four tint ramps.
- `hands` starts with `work/uv.blend`, adjusts the hand surfaces, reruns the contact and outline tests,
  and renders the close-ups and hand strips. `work/rounded.blend` is the input to the material pass.
- `build` constructs the staff levels, packs the body, exports all half-frame keys at their original
  times and builds the first reduction. `Staff` has identity bind rotation in glTF.
  Attach the staff root at the joint with no extra transform. Its origin is the centre of the grip.
- `reduce` preserves both sides of the cloth, fits the grip on the reduced meshes and rebakes the far levels.
  `publish` verifies the candidate, then writes the body into this project's export folder.
- `check` renders the calibrated daylight comparisons and runs GLB, LOD, Blender, arm, gait, UV and winding checks.
- `review` rebuilds the interactive copies under `review/viewer` and checks all 144 combinations with a temporary
  loopback server. Serve the repository root for interactive use so the shared Three.js files, sprites
  and `work/staff_lod0.glb` through `work/staff_lod3.glb` resolve. The viewer bakes the region ramps
  into temporary copies. Its lights differ from the calibrated daylight images.

See `review/STAGE4_REPORT.md` for measurements, name changes and review images.

## Stage 4b replay

[Stage 4b](review/STAGE4B_REPORT.md) is the installed material pass. Keep the two original Stage 4 exports and maps
in `work/s4b/original/`, the UV and bake data in `work/` and the earlier local texture returns.
The offline sequence below rebuilds the project exports and checks the frozen data, then renders the heads.
The last command checks the saved close-shot measurements and recreates the comparison sheets.

```bash
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_cle_astra/scripts/stage4b.sh
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_cle_astra/scripts/stage4b.sh heads
python3 -B /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_cle_astra/scripts/measure4b.py after test1 test2 after2 sheets
```

These commands leave the installed files alone. The older Stage 4 build writes the same export filenames.
The Stage 4b report identifies the installed pair by hash.

## Stage 5 replay

[Stage 5](review/STAGE5_REPORT.md) replaces the arm motion on the Stage 4b pair. Use the archived GLBs,
`motion.npz` and the old pose code in `work/s5/` as the baseline. Keep the existing Stage 4 bind,
UVs, Blender samples in `work/s4_*.npy`, combined staff samples in `work/*_combined.npy` and local
Mixamo tracks. The old packed Blender scene predates the accepted material pass.

```bash
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_cle_astra/scripts/stage5.sh
```

The stages run in order as `motion export wrist glb mesh contract viewer strips`. Pass a subset as arguments
to rerun individual checks on an existing build. The last step produces the before and after comparisons
and a silent 60 fps MP4. The temporary server in the viewer test stops when the check ends.
Serve the repository root to use the interactive viewer, as in Stage 4. Replay leaves the game install alone.
