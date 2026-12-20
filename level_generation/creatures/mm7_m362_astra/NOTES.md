# M362 · Astra · Through Stage 3

The editable A-pose is `work/mm7_m362_astra.blend`. Open the metric scene in Blender 5.3.1.
It contains one M362 mesh facing −Y. Gray materials distinguish garment panels and facial features.
Preserve the custom corner normals on the swept hair, gathered sleeves and breeches.
The editable rig and its seven actions are in `work/stage2.blend`. The file opens in bind.
Select an action on the armature in the Action Editor. Time starts at frame 0, with 30 fps
and intermediate keys on half frames. The Stage 3 rig with frozen UVs is in `work/uv.blend`.
`work/painted.blend` packs aa for Blender review. No runtime export or install.

## Replay

```sh
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m362_astra/scripts/rebuild.sh
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m362_astra/scripts/rebuild.sh stage2
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m362_astra/scripts/rebuild.sh stage3
```

The wrapper uses the project machine's /snap/bin/blender with factory settings, four threads,
a ten-minute timeout on each Blender invocation and the 16 GB heavy-job limit. The review uses g++,
Python 3, NumPy, SciPy and Pillow. It needs the local masters, the native sprites, the before-install
backup, the M352 export, the four MM6 comparison actors and the shared GLB pose reader.
Keep the local work and review folders with the source. The build replaces its own blend and measurements.

## Construction

I adapted M352's construction and validation scripts and the MM6 pman face and hair loops.
The scripts use millimetres. `stage1.py` builds the mesh in metres and reopens the saved file to
check its triangle indices, normals and absence of rigs, UVs and animation.

- `head.py` fits the brow, lids, nose, cheeks, jaw, ears and nape to 06, 07 and 10.
  The iris has 24 edges and a chord under the upper lid. The hair shares its boundary with the skin.
- `body.py` builds the collar, stepped facings, yoke, belt, two laces and their five pairs of eyelets,
  four skirt panels with returned hems, breeches and boots. Belt and cuff studs grow out of the cloth.
- `arms.py` sews the padded sleeve heads to the yoke and turns each cuff into the wrist.
  `rapier.py` constructs the sheathed blade, grip, pommel, ring, bow and belt hanger on his left.
- `mesh.py` and `fairing.py` limit geometric dihedrals on the final Blender triangles, including
  quad diagonals. The smooth test follows M352's scope. It includes the broad face, palm and neck planes,
  the full hair surface and every hairline edge, including the joins around the ears, and smooth garment
  panels and boot uppers. Anatomical creases and small features such as sockets, lids, nostrils, lips,
  ear folds, digits and nails can bend more sharply, as can turned edges, soles, lining, laces and hardware.
- `check.py` tests winding, manifold edges and vertices, loose and tiny geometry, disjoint triangle
  intersections and face centres inside another shell using three ray directions. Cutting the proximal
  digit loops must yield ten independent tips. Lengths follow successive ring centres. The neighbouring
  finger gaps sample vertices against triangles beyond the webs in both directions.

## Review

`trials.py` opens the source and adds temporary section bones, then reshapes the moving cloth and
relaxes local folds on the evaluated mesh. Those corrections and the test armature live only in that process.
The 14 static fits in `work/poses.npz` use the bind triangulation. The reach rests across the pommel.
Clearances sample left-side vertices against the whole rapier assembly. The independent triangle-overlap
test covers all parts. Head residuals use the best rigid transform of the face, jaw, eyes, ears and hair.

`clay.py` projects at twice the output resolution on each axis. `review.py` uses each master's alpha
above 127 and one camera per picture. There is one uniform scale per view. The front and rear full-body
views use long lenses. The other registration views are orthographic. Compare the complete body and
the portrait through the base of the hair, before the two different collars and shoulder crops take over.
The same horizontal cut applies to both masks. The full-frame portrait results are also in `review/gate.json`.
08 uses the reflected 10 observations. In the feature sheets, gold traces the master's gradients and
cyan follows the visible mesh boundaries. Red crosses mark observed points and green circles their projections.
Landmark errors use the Euclidean pixel distance divided by the observed crown-to-chin height.

`measure.py` sections only face and lip triangles. Each cut uses the frontmost point of that section as
its own depth origin. The proportion comparison uses the front throat V as the collar point. The sprite
measurements are approximate at its native 194-pixel standing height. The sleeve limit assumes a 112 mm
upper arm inside the cloth. The free-sleeve diameter excludes the padded rolls.

`sheets.py` makes the close views at fixed field of view, looking at the eye plane. It uses neutral
monochrome clay for all three heads. The lineup uses Standing frame zero on the comparison actors and
the static hip-width fit for M362. Stage 2 replaces the latter with the baked Standing pose.
The original GLB is read only for comparison.

`likeness.py` records the 06 and 10 calipers in pixels. The frontal pupil baseline is 191 px.
For the hair masks the master's alpha supplies the silhouette, a tracing supplies the inner boundary
and the clay depth buffer excludes occluded hair. `measure.py` checks the frontal overhang against
the welded hairline between the temple recessions. It tests the projected edges at all hairline knots
and at all hair vertices within that span.

## Motion and checks

`rebuild.sh stage2` accepts selected steps in order. With no step names it runs all of them.
Keep the Stage 1 result and rerun the dependent steps when geometry changes.

- `sample` reads both MM9 choices per action and the four Fidgets. The read-only inputs are
  `assets_source/worlds/mm9/models/mm9_*.glb` and the installed backup under `work/before_install`.
- `animate` fits the donor motion to the measured body, with support locks, shoulder and knee
  helpers, damped cloth and the guard's wrist fit. The grip uses the bow as the palm stop and
  the leather as the target for the curled fingers. The output includes `work/candidate.glb`,
  a single-level, unpainted fixture for the shared tools. It has no production variants or LODs.
- `rig` builds the Blender armature, world-to-local quaternion keys and linear skin, then reloads
  the file and checks the saved poses. `contact` evaluates all non-adjacent triangle pairs by BVH
  on the 611 saved samples. Its vertex-to-surface distances are upper bounds. `clearance` checks
  both vertex-face directions and interior edge pairs on the disjoint surfaces, with a second
  winding check on each hand, thumb, middle finger, cuff and sleeve. Dead repeats one held pose.
- `gait` uses proposed strides per complete cycle. `arm` uses 60 Hz with the twist joints as the
  distal forearm and Puff joints as sleeve. The shared tool's frame field still says frame48.
  Its sign comes from one face normal at the nearest point. At shared edges, check the closed
  mesh test and the winding number before interpreting a negative projection as a penetration.
  The same step replays each peak warning directly on the GLB and measures unsigned separation
  between all triangles touching the tested vertices and the selected body faces in `arm_gaps.txt`.
- `look` uses the project's Blender look renderer. `aim` adds 63 combined yaw and pitch offsets
  at half-second intervals including both endpoints of Standing and Walking. `audit` checks the
  gait contacts, head residual, grip, loops, standing dimensions, wrist limits and leg-scaled
  strength. The speed traces in `review/jumps.txt` use the actual tip on the sheathed rapier.
- `audition` shows the candidates on M362 before grip fitting. `pictures` generates the lineup,
  close views, grip, clip strips, player and floor checks and eight movies. It uses ffmpeg and
  ffprobe. The strips use the nearest half frame at each of twelve evenly spaced times.
  The two-angle movies use whole frames at 30 fps. The turntable uses Standing frame 0.

## Head corrections and frozen paint

`refine.py` starts with the accepted fit in `work/base.blend`. The unmodified positions in
`work/base_v.npy` are the inputs to the original weight fit. The seven actions and weights
match `work/accepted/motion.npz` exactly. The lower neck and the collar are fixed. The neck
caliper uses row 810 in 06 and z = 1478 mm on the model. The approved Stage 4 proposal keeps
scale 105.62 with `stride_length` 1.33 and `run_stride_length` 1.9433333 on rows 367–375.

The one-time `stage3 layout` step ran before the claim. It uses PartUV, a continuous face
unwrap and Sparrow, then validates the packed charts and the rig. The neutral static inputs
and their four-view manifests live in `requests/`. Preserve `review/freeze.json`, the
frozen UV files, `work/bake.blend`, `creature_3d_progress.json` and the unmodified downloads
in `meshy/body/` and `meshy/head/`. A fresh packing can rotate islands and invalidate the paint.

`rebuild.sh stage3` is an offline replay from those files. Individual steps are `check`,
`swatches`, `ao`, `grade`, `wool`, `detail4`, `colour_gate`, `plates` and `painted`.
The masks generated before the claim label the triangles. The graded maps in
`textures/graded/` include the final hair and brow transitions, independent channel filtering
and gutter fill. Red selects the vest including the striped rolls and vent returns, green
selects hair and blue selects brows. The fourth channel is empty. The comparison sheets use
the engine's linear ramp lookup, a directional key and sky fill.

## Stage 4 · Runtime review

`bash scripts/rebuild.sh stage4` replays the offline export from the frozen files. The
`paint` step uses the game grade. `build` applies the last correction to the base colours
in `work/s4/primer/`, writes the palette ramps and exports the two skinned primitives.
Stage 3 uses its studio grade for the earlier offline checks. The accepted pre-review maps
are in `work/s4/accepted/`. Rebuild Stage 4 last if replaying both.

`reduce`, `bake`, `balance` and `publish` use the shared LOD tools. Keep the two primitives
separate and lock their common boundary. The last body cut budgets 726 triangles before
the shared cleanup drops 16. The LOD0 UVs and skin stay fixed. All four levels have a
matching shadow mesh. The viewer contains 36 colour and four shadow review copies.

For a new measurement, run `bash review/inputs/test_candidate.sh <fresh-prefix> <absolute-glb> full`.
The private game tree under `work/s4/game/` shares unchanged inputs with the checkout by hard
link. Only replace entries there, never edit a linked file in place. The runs use the proposed
rows and desktop cook. The review run used prefix `candidate`. I removed the private game
tree after checking the hashes. `bash scripts/rebuild.sh stage4 sheets` reads the saved
`candidate_*` and `before_*` pictures and checks the unrounded measurements. The original
boxes, annotations and rounded tables are under `review/inputs/`.
