# Astra · MM7 m322 · Model, animation and paint

The open stage 1 source is `work/model.blend`. The open A-pose has one object, Elf.
Blender units are metres, Z is up and forward is −Y. Material slots are grey sculpt regions. The
editable rig is `work/m322_astra.blend`. The read-only staff attaches to Sword for testing and review.

## Replay

Run inside the lead's active lease on this machine. The command replaces the local stage 1 build
and its review images. Save any manual sculpt experiments separately first.

```bash
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m322_astra/scripts/stage1.sh
```

Run stage 2 after stage 1 to restore the animated file. Stage 1 alone replaces it with the open model.

The script uses system Python with NumPy, SciPy, Pillow and DejaVu Sans, g++ and isolated Blender 5.3.1.
It runs the stages serially. Both Blender calls use the 16 GB wrapper. All paths below are relative
to the project folder.

1. `study.py` compares the 84 m322 frames with the earlier native reference folder byte by byte.
   It samples the MM9 commoner FHP library through the shared GLB reader. The unmodified MM7 staff
   hangs vertically from the midpoint of the left wrist and palm effector. Each row samples six
   times, the final row holds the last Die1 key. `review/donor.json` contains min/max elbow bend
   in degrees, head height and relative butt height in metres across the original keys.
2. `stage1.py` creates a new figure from sections in millimetres. It imports the pfem construction
   primitives, facial loop generator, hand builder, digit test and hair fairing solver read-only.
   `elf_head.py` sets the proportions, pointed folded ears, part, crown, nape and long fall.
   `figure.py` and `legs.py` build the neck through the soles, stitching the armholes into the
   shoulder rings and the wrist into the hand. The front eyelets are recessed into the binding.
   The crossing cords, exposed skin between them, leather and cloth share edges. There is no
   hidden body inside the clothes. No earlier m322 body is loaded.
3. `shape.txt` stores the fitted coefficients of the symmetric controls in `shape.py` in declaration
   order. These act once on the half-figure and its mirror. The fit used the signed distance to the
   five alpha contours and a penalty on large changes. `finish.py` sculpts the face, chest and
   cloth folds, chooses narrow quad diagonals, broadens thin triangles and combs corner normals.
   Only the trouser creases are deliberately asymmetric. Hair smoothing bounds dihedrals on a fixed
   triangulation. Only edges with both endpoints on the last two closing rows count as hair ends.
4. `grip.py` takes the left hand from the build. In local coordinates X runs from index to little
   finger, Y points out of the back of the hand and Z points down the fingers. The staff is rigidly
   oriented across the palm, including its bend and flared rings. The opposed thumb follows an arc.
   Each finger is bent by its cross sections. This trial checks static reach, without bones or skin
   weights. A bounding-box test selects nearby triangle pairs. The distance test checks segment
   piercing, vertex to face and edge to edge. `verify.py` independently tests the trial surfaces
   with Blender BVHs and reopens the blend to compare positions, triangle order, materials and normals.
5. `compare.py`, `features.py` and `details.py` use the pfem depth rasterizer, the model's corner
   normals and two samples per pixel axis. `gate.py` combines the measurements and checks limits.

## Reading the review

- `review/clay_*.png` and `review/overlay_*.png` follow the supplied HD numbers. Orange is the
  master alpha boundary at 128 and turquoise is the model. Body views use uniform scaling to
  bounding-box height and align the box centres. Each camera has azimuth, elevation, inverse
  distance in metres⁻¹ and roll. The body and pose stay fixed. Portrait cameras store azimuth,
  elevation, pixels/mm, centre X, crown row and inverse distance. Zero inverse distance means
  orthographic. For busts 07, 09 and 10 the comparison truncates the figure below the collar to
  approximate the cut of the master. `above_chin` additionally scores the untrimmed upper portion.
- `review/features_*.png` marks manual picks in coral and projected vertices in turquoise.
  Gold traces mesh boundaries on the source portrait. The depth test requires visible surface
  within one pixel and 1.5 mm of the projected vertex. `review/landmarks.json` retains all picks
  and flags four occluded profile points separately. Euclidean errors use the portrait crown to
  chin height of 791, 643 and 717 px. The back view has no facial landmarks.
- `review/gate.json` includes the triangle counts by region, topology, reflection across X,
  minimum area and angle, maximum longest-edge to altitude ratio, hair angles and camera values.
  For each horizontal facial slice, only Face and Lip triangles enter the width measurement.
  Y depth starts at the most anterior surface of that slice. The collar is the highest strap vertex.
- `review/lineup.png` uses the actual mm6_pfem and mm6_dru1 GLB rest positions and a single
  orthographic scale of 0.54 pixels/mm with common ground. `review/portraits.png` uses a camera
  one metre from the face target, with level and 35° elevated rows. `review/hands.png` uses the
  open pose. `review/grip.png` shows four sides of the temporary wrap. `review/details.png`
  enlarges the clothing and boots.

## Observations for review

The native fronts and motion frames show a walking staff on her left, a compact stance and a
free right hand. The A-pose follows the wider HD stance for editing. All three native palette
groups share the same geometry. The old in-game closeups showed discontinuities at the neckline,
lip colour and eyes. The new eyelids, eye surface, lip seam, neck and shoulders have continuous
topology. The original model, scripts, comparisons and gate results are saved in
`work/original_s1`. The stage 1 replay reads the original portrait for the comparison at 1 m.
The lease, budget and stage approvals belong to the lead.

## Stage 2 replay

```bash
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m322_astra/scripts/stage2.sh
```

This uses the revised open model and the same isolated Blender launcher. Open `work/m322_astra.blend`,
select Astra and choose an action in the Action Editor. The saved pose has no action assigned. The
preview `export/mm7_m322_astra.glb` contains the skinned Elf and the Sword node. The staff remains
a separate attachment. All review images in `review/s2` use the actual MM7 staff wherever it is shown.

1. `bind.py` registers FHP to the model in millimetres. Positive X is her left. On FHP this side
   has the R label. The shoulder, elbow, knee and ankle pivots follow the centres of the sculpted
   sections. The earlier trial hand touched the shaft with too little skin on the far side.
   The final closed left hand has an extra 24.7% of the original long-finger arc distributed
   across each chain. This is a fixed grip. The open study and free hand retain their original
   proportions. The thumb clears the index. The wrist ramp overlaps the cuff.
2. `motion.py` samples the donor library in world space, maps rotations onto fitted frames and
   levels the neutral lean. FHP's skirt omits thighs. Two-link chains retain the swinging
   heel and toe direction while the support foot rolls on a track moving at the target stride.
   The arm solve uses actual staff vertices relative to the wrist. The pole follows the fist
   without an independent motion track. The free hand curls from the knuckles.
3. `preview.py` writes one primitive with split normals and neutral vertex colours. `sample.py`
   reads it back through glb_pose, checks seam duplicates and evaluates interpolated half-frames.
   `rig.py` builds the same source frames, mesh, weights and editable quaternion actions at 30 fps.
   It compares evaluated Blender vertices with the preview on every key, reopens the file and
   tests the first, middle and last keys again.
4. `contact.py` tests all disjoint triangle pairs selected by Blender BVHs, including the staff.
   `plates.py` renders the donor and evaluated clips. `look.py` calls the shared look_check.py
   against the preview in isolated Blender. `audit.sh` runs the numerical checks, the fitted
   skeleton X-ray, the shared gait gate, the Rise of Baa grip audit and the gua arm and hand audit.
   Measurements and review guidance are in `review/STAGE2_REPORT.md`. These checks use the
   unpainted preview. No game run or install is part of this stage.

## Stage 3 · Textured LOD0

The accepted stage 2 rig, preview and modelling scripts are archived in `work/original_s2/`.
The stage 2 command above writes the clay rig and preview to the usual paths. The current paint
replay below includes the stage 4 corrections and writes the preview to `work/lod0.glb`.
Run the stage 4 chain to rebuild the final export. Both stages use the same seven clips and external staff.
The current `work/m322_astra.blend` has the packed A1 materials selected. In Material Properties
switch both slots to the matching `body_m322_*` and `head_m322_*` materials for other colours.

```bash
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m322_astra/scripts/stage3.sh
```

With the argument `review`, reuse the finished maps and repeat the palette fit, export, checks,
sheets and saved Blender file. Neither command contacts Meshy. They read the two completed task
receipts and downloaded files in this project, the accepted rig, frozen UVs, staged motion
samples and original HD and indexed sources. The sample caches in `work/*_samples.npz` can be recreated.

### Frozen inputs

- `atlas.py` used the shared unwrap defaults on the triangulated bind. The first head layout
  split the face and used only 58.6%. `face_chart.py` re-flattened the entire face front with
  Blender minimum stretch and separated the tip and crown from the long locks. The initial body
  packing process exited with status 143. Its completed PartUV and seam-pass output was retained
  from the packer input in `work/body_default.npz`. Two charts held 86% of the body.
  `pack.py` split these at the arms, waist and legs and re-packed both revised sets with
  Sparrow at four-pixel spacing, five short four-second searches per set.
- `upload.py` exported the unrigged open pose from stage 1 with matching triangulation and UVs.
  `check_layout.sh` ran the shared quality audit, exact area union and spacing check in the
  Sparrow environment and a checker review. `freeze.py` applied the layouts to the accepted
  animated file and saved `work/uv.blend`. The two `work/*_uv.npz` arrays are the authoritative
  per-corner layouts. These one-time scripts are excluded from replay because packing is stochastic.
- `requests/body.json` and `requests/head.json` document the uploads. The project record has
  input and download hashes and all three receipts, including the first rejected submission.
  The two successful jobs are `body_retry` and `head`. No new submission is needed.

### Finish and review

1. `paint.py` checks the downloads and per-corner correspondence. `texels.py` samples the open
   surface at 4K. `finish_head.py` uses the 06 landmark fit to place one set of features
   and adds strand direction in object space. `garments.py` locates the actual cord ends and panel
   boundaries. The class maps are editor inputs. ORM red is specular strength, green roughness,
   blue zero. Normal-map green is corrected from measured slope correlation. Colour is reduced
   directly to delivery size. Nearest covered texels fill all runtime gutters last.
2. `palette.py` reads hash-checked archived standing and walking indices and palettes 323–331.
   It fits each region's linear luminance interval from covered texels and derives the native
   hues, reserving highlight range for light hair. `texture_export.py` carries the original
   skin and animation data through the UV splits and checks exact corner and track parity.
3. `proof.py` reads the embedded PNGs and actual material mappings. The diffuse sheets use the
   stage 2 pose samples and shared engine ramp formula. `seams.py` compares chart boundaries
   and control strips where there is no chart cut. `materials.py` reopens the packed blend
   and verifies 1,117 evaluated samples. `studio.py` renders the packed Blender shaders in
   Cycles. See `review/STAGE3_REPORT.md` for the original results.

## Stage 4 · Corrected paint, colour and shadow levels

Use the project lease inherited from the lead for the wrappers. The full local replay is

```bash
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m322_astra/scripts/stage4.sh
```

The script also accepts the following individual steps in sequence. No step submits a paid job,
launches the game or installs files. All coordinates in the GLB are metres.

- `paint` reruns the paint chain. `regrade` starts with the existing PNGs. Both save the packed
  `work/m322_astra.blend`, `work/lod0.glb` and the corrected sheets under `review/s4/`.
  The original blend, preview, scripts and maps are in `work/original_s3/`. Keep the original
  `review/s3/brightness.json` as the offline baseline. `palette.py` scales it by the requested
  changes measured from the lead's game captures. Recheck those inputs with
  `python3 review/inputs/measure.py review/ingame/before review/ingame/s3` in this directory.
  The predicted values in the new brightness report assume the same lighting response.
- `reduce` builds four colour levels and their opaque casters with the house LOD utilities.
  LOD1 preserves chart boundaries. A local retry pins any patch where collapse would invert UVs.
  LOD2 and LOD3 preserve the neck ring and use their own xatlas layouts. The requested 1,000
  triangles at 72 px take precedence over the generic 12% target. Keep `work/reduced.glb`
  and `work/bake/lod{2,3}.npz` together for exact texture replays. Packing can vary on a new run.
- `bake` transfers LOD0 by UV correspondence at 4×. `publish` applies area-weighted filtering
  within each material, verifies the unchanged near levels, then fits the reduced fists and
  their shadows to the existing staff levels. This runs after transfer so that every sampled
  corner still has its original LOD0 correspondence. The staff remains separate and read-only.
- `check` tests winding, gait with the approved strides, shadow leakage, floor, variants, keys,
  Blender reimport, body/staff intersections and Workbench switch scores. `roundtrip` repeats
  the Blender checks and switch renders. `review` renders before/after and posed comparisons
  from both exports. Mip tests average in linear light with four independent mask channels.
- `viewer` prepares display copies with baked ramps for the existing Astra viewer. It attaches
  the original matching staff level to Sword and uses `tools/run_creature_review.py` for a full
  switch check and normal/half-speed A1 playback. The temporary server uses loopback only and
  exits with the check. Open `review/viewer/` through a repository-root HTTP server for review.
  The editable file contains LOD0. All reduced meshes and casters live in the exported GLB.

See `review/STAGE4_REPORT.md` for measurements, remaining visual limits and the integration values.

## Stage 5 · Offline texture revision

Use this chain for the revised source. The earlier chains above still produce their own stages and
will replace newer working files if run. Keep the lead's installed snapshot in `work/original_s4/`
and the frozen `work/reduced.glb`, `work/bake/lod2.npz` and `work/bake/lod3.npz` unchanged.

```bash
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m322_astra/scripts/stage5.sh
```

The inherited lease is required for the project wrappers. The command accepts these individual steps
in order. All inputs are local. It never submits jobs, runs the game or installs files.

- `head body` recomposes both sets from the verified 4K downloads. The original `paint.py` path
  remains the default for stage 4. In stage 5, `complexion.py` uses the 06 landmark fit, 10 profile,
  09 back and the mm coordinates of each texel in the open pose. It transfers skin deviations from
  each return's own base colour, rejects misplaced cloth and hair, and lets the same throat colouring
  cross the atlas join. The front portrait places the collarbones and neck tendons. Soft contact
  follows the mesh's leather edges. Skin-side wisps use root shadow. Only hair receives the hair dye.
  The original nine ramps stay fixed. Specular strength is in ORM red, roughness in green, blue zero.
  Raw normal gain varies with material confidence, with skin slopes limited near mismatched features.
- `near` loads the backed-up LOD0 and the frozen reduction separately. It replaces the embedded PNGs
  in `work/lod0.glb` and in a new `work/transfer5.glb` for the far bake, then checks seams and masks.
- `bake` reuses the saved per-corner correspondence at 4× and the same area filtering for both far
  levels. It updates `work/bake/` PNGs and `work/balanced/`. The latter supply the final far maps.
  `repaint_glb.py` starts with the installed source in the snapshot so the final reduced hands and
  casters stay intact. It reads the temporary GLB back before replacing the export. Every non-image
  buffer view must match byte for byte. All JSON must match except offsets and storage lengths.
- `blend` packs the eight near PNGs into the editable rig and compares their bytes after reopening.
  It renders the same four Cycles views as stage 4. `review` reads the finished exports for matched
  diffuse comparisons and measurements. `viewer` refreshes the 40 display copies and runs the local
  browser check through the project wrapper. The stage 4 motion recordings remain historical.
  See `review/STAGE5_REPORT.md` and `review/s5/` for the offline review.

## Stage 6 · Upper lip

Replay from the lead's `work/original_s5/` snapshot with the inherited lease and the existing UV caches.

```bash
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m322_astra/scripts/stage6.sh
```

`lip.py` adds a feathered colour adjustment above the red lip edge in the original head atlas.
It transfers the old and new heads through the same 4× UV bake and adds only the local filtered
difference to the stage 5 distance maps, including their nearest-edge padding. The installed snapshot
supplies every other GLB payload. The script repacks and checks the export, repacks the editable
Blender file, renders matched views and refreshes the viewer. See `review/s6/` for comparisons
and the byte check. Installation and game review stay with the lead.

## Stage 7 · Jaw, hair roots and facial light

Replay offline with the inherited lease, the lead's `work/original_s6/` snapshot and the existing
motion and UV caches. The earlier stage commands rebuild their own versions.

```bash
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m322_astra/scripts/stage7.sh
```

- `near` measures left and right light on the same flat face projection, filters their difference
  and feathers the hair roots. `jaw.py` edits paired rest positions in millimetres and updates
  local normals on all colour and shadow levels. The original vertex numbering in `motion.npz`
  stays fixed. `work/jaw7.npz` holds the new editable surface and `transfer7.glb` the bake input.
- `bake` reuses the saved 4× UV correspondence for pigment so the inner hair cannot pick up the
  nearby nape. It transfers tangent normals on the revised surface. Only local head map differences
  are applied to the balanced stage 6 maps. The final GLB keeps the approved hands and clip tracks.
- `check blend` verifies the export, poses the two look pivots in hierarchy order, updates the
  packed rig and checks contacts. `review viewer` renders the exported meshes and updates the
  existing display copies. See `review/s7/REVIEW.md` and `review/s7/gate.json` for the offline results.
