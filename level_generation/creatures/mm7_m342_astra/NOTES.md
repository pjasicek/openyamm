# M342 · Astra · Stage 6 reduction

The review export is `export/mm7_m342.glb`. Start with `review/STAGE6_REPORT.md`,
`review/s6/heads.png` and `review/s6/party_hair.png`. The lead installs. Keep
`work/before_reduce/mm7_m342.glb` as the accepted Stage 5 source and rollback.

Run these steps in order from the frozen Stage 2c–5 work files. They use the
original joint and vertex IDs, the Stage 4 split-corner maps and LOD trials,
and the Stage 5 reference means and game shots. No service requests are needed.

```bash
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m342_astra/scripts/rebuild.sh s6 ladder deviations fit charts scores
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m342_astra/scripts/rebuild.sh s6 parity hair gates checks
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m342_astra/scripts/rebuild.sh s6 switches means viewer
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m342_astra/scripts/rebuild.sh s6 looks browser
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m342_astra/scripts/rebuild.sh s6 sheets game
```

`fit` refines the deepest guarded trial, locks the moving nape and ankle folds,
checks the GLB and writes the project export. `parity` creates the candidate
half-frames. The original bind and weights are evaluated before selecting the
reduced surface for the look checks. The chart tool normally renders only
flagged triangles. With zero failures, `closeups6.py` supplies eight cameras to
the same renderer. The game step expects a fresh `work/output/cook_reduce`
directory and a complete or absent private `work/output/assets_dev` tree.
This run's cook is archived in `work/s6/cook_reduce`. The private links have
been removed. The installed binding and both installed model files are unchanged.

## Stage 5 history

The lead installed Stage 5. Start with
`review/STAGE5_REPORT.md` and `review/s5/wax_before_after.png`.
The lead installed stage 4 and its binding changes. Stage 5 keeps those
bindings and changes only the base colors and normals at all four levels.

Replay the texture pass from `work/s5/installed.glb`, the frozen stage 4
work files and `textures/graded`. Keep that snapshot when installing.
The individual steps are relief, paint, bake, balance, publish, crops,
viewer, browser and game. The last step expects a fresh `work/output/cook_wax`
path. It runs the isolated cook and compares against the lead's `after` shots.

```bash
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m342_astra/scripts/rebuild.sh s5
```

## Stage 4 history

Start at `review/STAGE3_REPORT.md` and `review/STAGE4_REPORT.md`. The current mapped rig is `work/uv.blend`.
`work/stage2.blend` is the approved action source with the old crown. `work/s2b/`
retains the previous bind, UVs, requests, masks, scripts and look sheet.
The approved turn limits are ±45° yaw and ±20° pitch. No game binding has changed.

### Stage 4 candidate and replay

The lead installs. The review source is `export/mm7_m342.glb`. This round made no
binding changes. For the nine MM7 descriptors and four Xeen rows, the proposed
walk and run strides are 1.28 m and 1.799 m. Limit look yaw to 45° and pitch to 20°.

The claim is released. The body and head each cost 10 credits. Their archives in
`textures/raw/` and `textures/raw/head/` contain the original GLBs, four maps,
thumbnails, receipts and checksums. Rebuilds make no requests to Meshy.

From the frozen 2c files and archived downloads, run each line separately.

```bash
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m342_astra/scripts/rebuild.sh s3
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m342_astra/scripts/rebuild.sh s4
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m342_astra/scripts/test_candidate.sh candidate
```

The game check uses a fresh prefix per cook and a private hard-link tree under
`work/output`. It replaces cooked files by rename. Remove only this private tree
after testing. The reports use the `candidate` prefix. The game reads the existing
binding. The isolated gait, floor and look tests apply the proposed settings.

`grade.py` modifies Meshy's 4096 maps in bind space. Every set is extended before
filtering and padded with the house gutter tool after reduction. The original
region maps retained for 2c document the original triangle grouping. The final
masks under `textures/graded` keep the linen panel white and soften brow edges.
All hair is on the head atlas, including its long locks. The only skin join between
the two materials runs around the neck. The seam test compares adjacent pixel rows
across the projected ring in an 87-column central strip at 1.5 m.

`stage4.sh` accepts individual steps. The full sequence starts with the nine
decimation trials. `reduce` selects the middle budget for each distance and
unwraps the retained faces. `bake1`, `bake2`, and `bake3` can run separately.
`balance` filters in linear light by surface area, adjusts the far masks at the
slit and brows, and checks means against LOD0. `publish` writes only to the project
export folder. `parity` precedes `audit`, then `floor`, `switches`, `gait`,
`viewer`, `looks`, and `browser`. The look sheets use the nine viewer copies with
the shader ramps baked into their base color for Blender.

## Crown and UVs

`scripts/crown.py` uses the welded boundary and 145 interior vertices from the 2b
snapshot. Alternate paths from the part define the crests and grooves. Depth compares
each groove with the two adjacent crests at midspan, relative to the smooth scalp.
The paths taper at the ends. The front range covers all crest, groove and part samples
on the first three paths. The forehead and temple step is the perpendicular distance
from each front-view outline point to the chord between its neighbours, excluding
the centre notch. The shared hair and skin edge has zero separation.

`scripts/repose.py` checks the saved weights and motion before refreshing the moved
vertices in the half-frame probes. `verify_uv.py` compares the probes with Blender
and saves the measured rig positions. The 1024 head set covers the face, ears, neck,
hoops and hair. The original 2048 body layout stays fixed. Both neutral uploads use
4096 maps. Red selects the dress, green the hair and blue the brows. Brow interiors use
60% of the corresponding hair ramp. Alpha is unused.

The offline replay below uses the saved head pack. It never submits a job.

```bash
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m342_astra/scripts/rebuild.sh s2c
```

The head-only unwrap used `scripts/uv.sh unwrap` after the clay review and before
freezing. PartUV and Sparrow use the house settings. `tailor.py` keeps the face
continuous and isolates the ears before the second pack. Packing varies by run.
Use the saved layout for painting. `uv_overlap.py` audits the final float32
triangles and `freeze.py` compares the body with stage 2b. `uv.sh check prepare`
reimports the head, runs the shared metrics, rebuilds its mask, expands both
requests locally and records the checked hashes in `review/s2c/freeze.json`.

## Animation source

Open `work/uv.blend` in Blender 5.3.1. It opens at rest. Select the Astra armature
and choose an action in the Action Editor. The scene runs at 30 fps. Use frames 0 through
75 for Standing, 30 for either walk, 21 for Jog, 22 for Hit, 54 for Death, 30 for Dead
and 84 for Fidget. The scripts also key half frames. The earlier `review/STAGE2_REPORT.md`
describes the pre-revision candidate.

The earlier full replay below runs through stage 2b, including the videos. The following
command assumes the pre-crown surface and company snapshots from that study.

```bash
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m342_astra/scripts/stage2.sh
```

- `takes.py` samples both MM9 choices per role at 121 phases. `bind.py` maps the FHP
  rest frames to this mesh. It adds the missing thigh pivots, carries three upper hair guides on
  the neck and the three lower two-joint chains on Spine2, and spreads the load of the armhole and side folds.
  The two side chains use the top guides and two extra joints each to take in the
  outer fold more than the lining. `motion.py` fits world motion, retimes Hit, locks
  shoe pivots, constrains the hands and drapes cloth from hip, knee and shoe travel.
- `rig.py` bakes and reopens the Blender actions. `candidate.py` also encodes those
  transforms into `work/candidate.glb`, a bare LOD0 fixture for the shared tests.
  It has no production materials or UVs. Keep it local to this study.
- `contact.py` checks the saved Blender geometry at each half frame. The `work/`
  files ending in `_contacts.json` contain the pair counts. `fitting.py` takes the
  nearest surface distance from the left and right stocking rings at about 686 mm
  in bind pose. `audit.py` checks the endpoints, floor, rigidity, strength, knees,
  planted shoe drift, arm stretch and hand gap. The scripts use millimetres except
  for Blender scene data, glTF and the translations saved in `motion.npz` (metres).
- `aim.py` applies look rotations at the neck and head on five phases apiece of
  Standing and Walk2, plus all four corners on the remaining half frames.
  `metrics2b.py` measures hair deformation for the full 49 directions on every
  half frame and compares Hit and Jog strength with the installed clips.
  `backfaces.py` depth-tests both orientations in the 17 review views.
  `review/turns.json` holds clip, half-frame index, yaw, pitch,
  rigid-fit error and lower hair displacement. `review/look_contacts.json` lists the
  exceptions. The game settings have not been edited.
- `strips.py` renders the donor trials, action sheets and videos. It uses FFmpeg
  with libx264 for the latter. The donor rows are retimed trials on this body with
  the common leg and cloth constraints. Only the bottom row shows the final fit.
  The installed row uses the installed model's own mesh. A single native direction
  is repeated where the sprite lacks a side view.

## Unrigged study

Open `work/mm7_m342_astra.blend` in Blender 5.3.1. The single object is `M342`, in metres,
facing −Y. Her left is +X. The file opens in the A-pose with grey material values.
The neutral clays identify parts for inspection. No runtime materials, maps, UV layers,
bones, weights or clips are in the file.

## Earlier replay through stage 2b

```bash
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m342_astra/scripts/rebuild.sh
```

This rewrites the study, intermediate arrays, numerical checks and review pictures here.
The supplied masters, native sprites and current game sources are read-only inputs.
The script uses the repository heavy-job wrapper, headless Blender, system Python
with NumPy, SciPy and Pillow, and g++ for the local depth rasterizer. All parts of the
model are generated from the scripts. The installed M342 is used for height and comparison only.

`work/s1/` retains the original mesh, surface, visibility and gate data. Keep those
files for the before/after plates. `compare.py` renders both studies with matching lights,
projection and crop. The three portrait rows use masters 06–08. The high view repeats 06
in the third column because the inputs contain no elevated portrait.

The lead waived the full portrait silhouette threshold on 06 and 07 for this revision.
`profile_masks.py` traces the exposed face and neck to row 820 on the masters, including
ears and ignoring the hoops. It compares with the visible mesh regions, then excludes
pixels occupied by hair in either view. This second comparison only measures the outline
against open background. The first is sensitive to different hair coverage. See
`review/face_masks.png` and `revision2` in `review/gate.json`.

- `company.py` measures each source GLB at Standing frame 0, with its own scale from
  `actors.yml`. It evaluates LOD0 only. `lineup.png` shares a ground plane and camera
  across all six subjects. `close.png` uses uniform clay, a fixed perspective field of
  view and focus at eye level. Each label gives distance, elevation and yaw in that order.
- `stage1.py` builds in millimetres. The head and hand guides started from pfem, with
  the druidess's approach to redistributing finger rings and constraining facial skin.
  `fairing.py` limits bends in the actual triangles. `finish.py` also sets corner normals
  for the broad waves, gathers and softer skin. `check.py` examines the final mesh.
  The builder saves, reopens and checks the object. `work/sections.json` and
  `work/rings.json` record vertex indices for the generated topology.
- The hair, neck, sleeves, finger webs, bodice, belt, overskirt, petticoat, lining and
  stockinged legs all share edges. The slit has two narrow returns into a recessed
  petticoat panel. The inner hem comes back up to the crotch. The hardware on the
  bodice and the buckle grow from the panels. The two hoops and sheathed knife are
  individually closed for rigid motion. The hanger is part of the belt.
- `trials.py` reads the saved file into a fresh process, makes a temporary section
  armature and evaluates 16 independent poses. Shoulder and cuff rings are eased after
  rotation. Continuous cloth sections follow the thigh and knee angles, with extra
  clearance on the inside of the bend. The neck shares pitch and yaw. The head rises
  slightly at the pitch extremes and the lower locks shed twist down the back.
  These positional corrections belong to the trials. The process exits without saving.
- `light.py` computes local ambient visibility for the pictures. `poses.py` and
  `review.py` render the evaluated geometry. Static A-pose pictures use its corner
  normals. Trial pictures use recomputed normals. `dress.png` hides the hair for the
  rear lacing, the near sleeve for the dagger and the skirt for the shoes.
  `drape.png` superimposes a separate leg view in the last column.

## Reading the checks

- `review/gate.json` records all measurements, including exact master picks and mesh
  vertex IDs. `cameras.py` holds the hand picks. `measure.py` specifies individual
  orthographic cameras with uniform scale and a small roll. No per-part image warping.
  Intersections and unions use the original master resolution, alpha above 127 and at
  least two of four covered subpixels. Pictures are resampled after measurement.
- The full portraits compare a full figure within the portrait frame against a cut-off
  bust. The second score stops both masks at the shoulder, excluding the differently
  cut torso and lower hair. The exclusive bottom rows for 06 to 10 are 925, 905, 866,
  800 and 866. The rear view has no landmark or silhouette threshold. The 08 and 10
  images mirror each other. Feature sheets put cyan mesh boundaries on the grey master,
  yellow crosses on the picks, pink circles on their projections and a thin horizontal
  line at the cutoff. Projected landmarks may be partially occluded.
- Errors use straight-line pixel distance divided by master crown-to-chin height
  (631, 632, 591 and 591 px). Face widths come from horizontal triangle sections of
  face and lips only, taking each section's own front as depth zero. Hair, ears and
  neck never supply cheek width. The fmp review is a section reference for a different
  jaw. Finger lengths follow the centres of successive rings, normalized to the middle
  finger on each hand. The pfem reference ratios are 0.8244, 0.9071, 1, 0.9415 and
  0.7684, with tolerance 0.035.
- The smooth-edge check includes cheek, brow, neck, chest, arm, nails, fingers and
  webs, hair, smooth hairline, bodice outside the placket, band, sleeve, chemise,
  overskirt, petticoat and stockings. It omits marked creases, the ear folds, eye
  and lip inserts, lace relief, rims, frills, inside returns and hardware.
  `within_material_including_creases` gives the unfiltered within-part results
  and the hair boundary including the ear pocket. The skirt relief estimate uses
  peak-to-valley distances between consecutive crests on ellipse-normalized rings.
- Closed shells are checked for winding, signed volume, duplicate triangles and
  topology. A Blender BVH counts intersecting triangle pairs with no shared vertex.
  Hidden faces are polygon centres inside another closed shell by majority parity of
  three skew rays. That test does not count occlusion by clothing. The hand gap samples
  opposing vertices. Hardware seating samples the nearest triangle on the supporting
  surface. A rigid least-squares fit measures jaw, eyes, ears and hoops together.
  These measurements cover the unrigged study. The stage 2 tests above cover the clips.

## Stage 1b measurements

`revision.py` intersects the actual triangles at the mouth, chin, cheekbone and
mid-neck (1428 mm). The front master 06 picks in pixels are x 491–810 at y 480 for
the cheekbones and x 497–774 at y 800 for the neck. These exclude ears and hair.
The temple check takes both triangles on each internal hair edge where either
centroid is above the ear (absolute x over 60, y below 55 and z 1535–1610 mm).
The widths of the seven ends follow the bottom edge between successive groove
centres. The wave guide values describe the model before dihedral fitting.

Finger bends compare the palm axis and the three successive centre-line segments
at ring indices 0, 2, 3 and 5. The thumb's first angle includes opposition.
The upper sleeve drop is measured from the highest bare shoulder point to the
upper edge of the frill. Sole thickness is the vertical difference between
corresponding rim stations, heel height includes the sole. The recessed eyelets
turn inwards to the cord under the rim, preserving the closed torso.
