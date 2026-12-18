# PeasantF2 · Blender construction notes

Astra, 18 December 2026. The first review is archived under `review/s1/`. Earlier reviews are archived in
`review/s1b/` and `review/s2b/`. The current master is `work/stage3.blend`. The unpainted bind and clips
remain in `work/stage2.blend`. See the last section of `review/STAGE3_REPORT.md` and `review/STAGE4_REPORT.md`.

## Stage 4 offline replay

`bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_fmp_astra/scripts/rebuild.sh stage4`

This runs paint through the review viewer using the locked UVs, the saved draws and the shared local tools.
It writes only project outputs. The optional steps after `stage4` run in the order given.

- `paint` reruns stage 3 paint, material packing, detail, dye and brightness tests. To refresh the studio
  pictures after a change, use `stage3 studio`. The untouched head views use `stage3 raw`.
- `build` exports the sampled actions, embeds both texture sets, prepares the actor, builds LOD1 and
  applies the region variants. `reduce` runs the far mesh, atlas and transfer steps with the
  `lod_repair_claude` environment. `publish` filters the far maps by region, verifies the near levels,
  scores switches, writes the local export and checks winding.
- `check` tests the GLB and Blender round trip, floor, shadow coverage and candidate gait on scratch
  bindings using the current MM6 descriptors. `review` builds the tier and shadow previews, runs
  the browser checks and captures the panels. The viewer expects the repository tree served over HTTP.
  The check uses a temporary loopback server and shuts it down after the last capture.
- The full rebuild with no arguments also runs the earlier construction and motion stages. For colour
  changes use the stage 4 invocation above so that the original UVs stay fixed.

## Stage 3 offline replay

Run `bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_fmp_astra/scripts/rebuild.sh stage3`.
It reuses the saved inputs and calls no paid service. A full rebuild also continues through this step.
The optional steps after `stage3` are `check`, `paint`, `materials`, `measure` and `studio`.

- The one-time sequence used `prepaint.py`, `atlas.py` for each set, `static.py`, the UV checks and `freeze.py`.
  Preserve `work/bound.npz`, both `work/*_uv.npz` files, `work/uv.blend`, the neutral head and body GLBs,
  `requests/`, `references_hd/`, `creature_3d_progress.json` and `meshy/`. A fresh pack can move islands.
  Replaying the measured, paid layout requires those exact UVs. The static GLBs are local texture probes.
- `check` compares the neutral exports to frozen geometry, inspects seams and intersections and checks
  the two draws against the receipts. Overlap testing uses the shared Sparrow environment.
- `paint` samples the returns at 4K. `pigment.py` and `tailoring.py` use the bind coordinates in mm.
  `finish.sh` grades at final size with zero AO strength, fills gutters and derives the native ramps.
- `materials` packs eight PNGs with six preview materials and rechecks every saved action against the rig.
  Select the same suffix on both material slots to inspect A, B or C in Blender.
- `measure` uses the project's clay rasterizer for visibility, evaluates linear ramps and samples the local
  comparison projects. Keep their final textures, UVs and sample caches as well as the old MM6 source model.
- `studio` uses the three peers' LOD0 sources in the same lights, then builds the inspection sheets.
  The two PNGs with `head_` and a distance in the name use eye height 176 / 105.6564 m.
  The matching colour head pictures use the same orthographic cameras as the clay gate.

## Clay and animation replay

Run `bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_fmp_astra/scripts/rebuild.sh` from any directory.
The wrapper uses the repository's 16 GB limit, headless Blender 5.3.1 with four threads and a timeout per batch.
System Python needs NumPy, SciPy and Pillow. Use the same local master PNGs, motion sources, native data, sibling
LOD0 exports and pfem's `work/mesh.json` as in the review. The script replaces this project's generated work and review
outputs. It leaves the supplied in-game captures alone. Review data lives locally under the repository's existing ignore rules.

1. `inputs.py` reads the MM6 sprite records, alpha bounds and Standing at time zero from LOD0. `mixamo.py` samples FBX
   joints. `audition.py` builds four contact sheets and `review/G1.json` from source key times.
2. `stage1.py` runs the surface construction and saves `work/fmp_astra.blend`, triangle data, landmarks, digit and
   garment grids. `mesh.py` builds each surface from loops in millimetres and converts to metres. `fairing.py` limits
   the angles at smooth edges while penalising displacement and collapsed triangles. `check.py` tests the result.
3. `review.py` reopens the saved mesh and checks vertex positions and triangle indices. It takes the Cycles photographs,
   then creates disposable test controls for the trials. The master has one mesh, no armature, actions, cameras, UVs
   or image textures. Grey material groups make boundaries, eyes, brows and nails legible.
4. `gate.py` reads the raw alphas, measures the projections, builds the evidence in `review/` and asserts the stage limits.
   Recheck existing full-size pictures with `python3 -B scripts/gate.py` from this project directory.
   `bash scripts/rebuild.sh review trial probe` tests the deformations in memory without saving any pictures.

The wrapper continues through the rig and motion checks. To replay only this part, run `bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_fmp_astra/scripts/stage2.sh` on the existing clay.
It needs g++ and the repository's existing arm and gait checks. The command accepts any of the following steps in order.

1. `source` samples the accepted clips. `animate` uses the rigid head binding and writes the retimed poses, the local test GLB
   and the head-turn samples. Distances inside the pose solver are in millimetres. Blender and glTF use metres.
2. `rig` saves seven actions on Astra and checks them in Blender. `check` uses the evaluated half frames for the
   collision, clearance, floor, stretch, shoulder and loop tests. Head-turn samples use the same weights in Python.
3. `arm` and `gait` run the house checks against the test GLB. The proposed stride settings apply to that invocation only.
   `pictures` renders the standing comparison and the portraits in Blender, then the strips and turntable from the
   evaluated mesh positions with the local clay renderer.

## Original stage 1 motion study

The sprite family is `fmpsta` in MM6's `dsft.bin`. The standing records for A, B and C resolve to 789, 790 and 791,
respectively. The native variants show pale lavender, periwinkle and ochre on the cap and apron. The 249 px standing
height gives 174.299 game units at 0.699997. Keep the 105.6564 units/m scale. No weapon, hand socket, attack or
separate Run. The body studies 01–04 set proportions, with 05 reserved for stance. The turned 10b view supplies detail
only. No loose temple locks.

For each of 24 candidates the G1 pictures alternate source skeleton and a proxy with the woman's limb lengths and
skirt envelope. Angles are 0°, 47°, 90° and 25°, sampled at 6%, 32%, 60% and 98% of duration. The source joint
directions drive the proxy. This screens motion and gesture. Foot planting, skirt contact and final hand movement
require the production rig. Source wrist excursions below are the largest single-axis span relative to the pelvis.

| Proposed clip | Starting material | Source seconds | Reason |
|---|---|---:|---|
| Standing | MM9 pfemale stand1 | 2.500 | Use the quiet torso rhythm with her own 05 stance. Shoulder difference peaks at 1 mm and wrist span is 10 mm. The installed idle reaches 14 and 55 mm. |
| Walking | Installed Walking | 0.800 | Purposeful civilian stride. Wrist span 293 mm against MM9 Walk at 493 and RelaxWalkFemale at 434 mm. |
| Jog | Installed Jog | 0.680 | The accepted fleeing motion has less head travel than the original Running (5). Look Behind Run throws an arm too far out. |
| Fidget | Installed Fidget | 0.750 | A small 72 mm gesture. MM9 Fidget3 and Fidget4 reach 203 and 535 mm. |
| Hit | Installed Hit | 0.750 | Short recoil and turn within the cap. MM9 Wince1 takes 2.033 s. |
| Death | Installed Death | 2.000 | Preserves the accepted forward collapse through the knees seen in the dying sprites. |
| Dead | Installed Dead | 1.000 | Reference only. The final hold must match the new Death end pose. |

The table lists source durations. See the stage 2 report for the retimed actions and stride settings.
The sources are the local installed-source GLB, MM9 pfemale, Relax and Mixamo's Female Walk, Running (5) and
Look Behind Run. They supply comparison poses and motion evidence only. No source mesh enters the model.

## Surface and measurements

- Adapted the pfem construction scripts and pman review tools. The face is shaped from the frontal and profile studies
  with a broader malar plane, rounder lower face, reshaped nose, lip border and eyes. Each cornea has a 32-sample
  iris cut by the lids. A single welded surface runs from the mouth, lids and ears through the jaw and neck to the collar.
  The cap replaces the top of the hair surface. Hair continues round the ears and converges at the low tie.
- The blouse, square yoke, bodice and skirt meet along sewn boundaries. There is no buried body or scalp. The hem
  turns into a lining and short visible lower legs. The apron doubles back at the sides and bottom and shares the
  sash at the top. Its 9 × 9 front and reverse grids correspond to skirt rows 0–8 and columns 20–28.
- The exterior is a single closed orientable component with positive signed volume. The inside-face check tests
  enclosure by other closed components. The intersection check uses pairs of non-adjacent triangles. Recesses such as
  the underside of the hem and the reverse of the apron are intentional exposed surfaces. Dihedrals use the actual
  tessellation, including quad diagonals, on continuous smooth regions. Rolled edges, marked creases, the knot,
  buttons, shoe soles and facial relief are outside that smooth-surface test.
- Finger lengths follow the centres of successive joint rings on each finished hand. The female mean ratios and
  0.035 tolerance follow pfem's `review/STAGE1B_REPORT.md` hand comparison (Hsiao et al., Table 2). The ten branches
  are checked separately after cutting the proximal rings.
- The body comparisons centre alpha bounding boxes with one uniform height scale. The heads use calibrated orthographic
  projections straight onto the 1254 px masters. `cameras.py` records the independent master picks and head heights.
  Narrow polygons exclude loose locks from both alphas. The gate preserves the unmasked scores as well.
  The feature overlays use amber master edges, coral reference crosses and green model projections.
- Shoulder trials use ten temporary sections along each sleeve, with separate underarm weights. Forward flexion is measured from the shoulder pivot
  to the elbow loop. The head trial distributes the yaw and flexion down four neck sections. A moving pivot on the
  compressed side, up to 17 mm of lift, up to 27 mm of rearward motion in extension and a separately following tuft
  keep the chin, collar and tail clear. These are fit tests. The rig has its own look tests.
- A 410 mm thigh with a radius tapering from 65 to 54 mm swings forward underneath the skirt. A smooth knee displacement
  moves corresponding garment samples together. Both faces of the apron are tested against the oriented nearest skirt
  triangle, and the complete mesh is checked for intersections at each angle. Independent corner lag belongs to stage 2.
- The line-up uses 106.6034, 105.6564, 101.19956 and 107.27 game units/m for pfem, fmp, pman and the guard. All feet
  share a baseline. The three peers use their LOD0 Standing poses. In `lineup.png` the new woman uses the temporary arms-down pose. In `standing_lineup.png` all four use Standing.
