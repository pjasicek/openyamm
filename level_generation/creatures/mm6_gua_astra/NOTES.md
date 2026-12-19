# New Sorpigal guard · Astra · Model, animation and materials

`work/gua_astra.blend` is the textured animated master. Select Astra in the Action Editor to play a role from frame zero.
Its rest state has no action assigned. `work/model.blend` holds the Stage 1b model alone. The named grey materials
identify surface regions. Use material colour in solid mode. The A-pose faces −Y with the character's right at −X.

## Replay

Run the following command on the modelling workstation. It replaces this project's generated work and review
files. It uses Blender 5.3.1 in the background under the 16 GB wrapper and system Python with NumPy, Pillow and SciPy.
The CPU clay renderer for the action sheets also uses g++.

```sh
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_gua_astra/scripts/rebuild.sh
```

- `inputs.py` measures the installed actor at the Standing keys using the shared GLB evaluator. It takes the
  approved pole through the same Xbase transform. Only the halberd GLB is copied. The comparison geometry
  in `work/reference.npz` supplies the old actor for the static comparison and the halberd for both stages.
- `stage1.py` builds the closed, mostly quad mesh in millimetres and saves it in metres. The surface turns in at garment
  edges. Around the skirt the lining turns up behind the split and meets the trouser hips. The lid margins,
  eye caps, brow ridges and exposed bridge end at the coif. No concealed head or anatomy is required.
  The hands adapt the pfem construction with new proportions, finger bends, pads, thumb webs and bevelled nails.
- `mesh.py` and `fairing.py` constrain the adjacent triangle angles within each broad smooth region. The
  solver protects edge lengths and triangle areas, keeps paired edits symmetric and checks Blender's actual
  tessellation again. The rim, strip relief, studs, turned edges, cuff returns, underarm crease, buckle,
  split, shoe soles and small anatomical details have their own edge treatments.
- `check.py` checks connectivity, manifold incidence, orientation, volume, cuts through the ten digit bases
  and non-adjacent triangle intersections. Each review batch reopens the saved mesh and checks vertex positions
  and triangle indices against the measured surface.
- `render.py` uses orthographic Cycles cameras. The scene copies for 06–10 terminate at the studio crop in
  each portrait. See `collar.png` for the whole coif. `cameras.py` records the camera fits and manual picks.
  The coif bottom picks are on the horizontal portrait cut. Its centre uses the vertical head axis. Brow peaks
  under the brim and partly occluded eye corners are estimates. The file records the bridge, eye, window and
  nasal features separately. Distances are normalised by the occupied height of each supplied portrait.
- `grip.py` and `study.py` use a temporary armature with rigid cross-section controls for the finger rings.
  The gauges share the transverse axis of the palm. The test projects every hand and nail triangle onto the
  plane normal to the axis and measures the closest point of the filled triangle. A second check looks for
  hand self-intersections. Wrap counts occupied 15° bins within 35 mm of the axis. The second fixture uses
  the circumradius of the measured shaft. In the static study the approved weapon is straightened
  to vertical, rolled −31° around Z to clear the back spike, translated to the right fist and grounded. The arm placement
  is a one-off geometric pose. It establishes no bind transforms or animation weights.
- `gate.py` reads the raw render alphas, produces the pictures and writes `review/gate.json` with the vertex
  picks, per-view pixel errors, row widths, hand measurements, per-material counts and master SHA-256.
  The amber lines come from gradients on the masters. Red crosses mark the manual picks and green circles
  mark projections.

## Inputs checked

`dsft.bin` gives 748, 749 and 750 for guastaa, gubstaa and gucstaa, matching the Guard A/B/C binding.
The native tiers distinguish the sleeves, trousers and mail. The clay carries no tier colour.
The upright pose leaves the left hand open beside the skirt and seats the right fist low beside the body.

For individual full-resolution batches, pass `full` followed by the two-digit view numbers, `collar`,
`open`, `grip` or `stand` to the same script. Run `stand` last so the trial record includes actual pole contact.
The no-argument command runs all batches and checks the results.

## Animation

Pass `stage2` to replay the rig, tests and review sheets from the measured inputs. The Stage 1b model
and its pictures stay available for comparison. The first submission is in `work/stage1.blend` and
`review/before_1b/`.

- `stage1.py tailor` rebuilds the bind mesh from the same measurements with the bottom of the mail
  turned into a narrow bound edge that meets the trousers directly. The front opening has a trouser
  insert. This removed 186 triangles and the lining that was visible from the feet during die1. The
  separate mesh and topology audit are under `work/tailored/`. Use this mesh's vertex indices for the rig.
- `anatomy.py` reads GUARD's frames from `guard1_true.glb` and samples the eleven already retimed
  MM9 motions from the installed guard source at 60 Hz. `bind.py` uses each new body surface's label
  and construction loops for the weights. The clavicles follow Spine2 to keep the look rotation
  on Neck and Head clear of the arms and Xbase. `look.py` tests the additional rotations separately.
- `fingers.py` fits three phalanges per digit to the trial grip. `stance.py` handles the axial pose,
  shoulder caps, forearm roll, cloth at the knees and six two-joint skirt panels with split and seat
  adjustments. `carry.py` fits the elbow positions, palms and prop together over each motion. The hand
  uses the measured shaft. `motion.py` places the body and weapon on the floor during the fall.
- `rig.py` creates the armature and actions in Blender. It checks every half frame against the offline
  solve, reopens the file and tests each saved action again. The halberd remains a separate attachment
  as in the binding. `candidate.py` makes temporary LOD0 fixtures for the house tests. `candidate.glb`
  is the body alone. `weapon.glb` includes the whole halberd in one primitive. `shaft.glb` groups its
  original 48 grip triangles first and retains all 364 other triangles in a second primitive so the
  older gate can fit the shaft axis. These are local test inputs only.
- `rebuild.sh gates` runs the BVH contact and skirt checks, floor and rotation measurements, both
  grip fixtures, the full attachment grip audit, arm and hand gate and house gait gate.
  `rebuild.sh pictures` redraws the review sheets. The clay renderer uses the evaluated Blender vertices
  with fixed bind triangles and a perspective camera. The two rows of every strip use the same times.
  The close-ups isolate the hands or hide the weapon as labelled. All strips and the turntable have
  the complete weapon attached.

## Texture sets and replay

- The accepted rig is preserved as `work/stage2.blend`. The `prepaint` target replays the stud and fold changes,
  the bind, look and contact checks and the clay close-ups. The result is `work/rig.blend`. Weights and triangle
  order in `work/bound.npz` must match both saved layouts.
- Keep `work/body_uv.npz`, `work/head_uv.npz`, `work/body.glb`, `work/head.glb` and both `meshy/` returns.
  `atlas.py` and `static.py` produced those layouts and neutral static uploads before the freeze.
  PartUV and Sparrow packed the body at defaults. The head used two seam rounds and five 18-second searches
  after the default four-island layout used too little of the square. Packing is stochastic. Do not repack.
- The `stage3` target reuses these inputs offline. It verifies both uploads, transfers UVs onto the gated
  triangles with their split normals and groups, and saves `uv.blend`. `bake.blend` isolates each set for
  Cycles AO with 35 mm reach, with both sets in the scene. The `paint` target reprocesses the receipts,
  builds all six materials and reopens the saved master to compare every half frame. The `lit` target
  renders the comparisons at Standing frame zero. No Meshy operation is part of replay.
- The face attribute `part` indexes the comma-separated `parts` property on the mesh. The two slots default
  to `gua_a` and `gua_head_a`. Change both suffixes to b or c to preview the other ranks. All six materials
  use the eight packed PNGs. The class maps and the AO bakes are production inputs.
- `mail.py` fits continuous millimetre coordinates across UV cuts. Each panel starts on a cylinder and relaxes
  toward local isometry. The coif, shirt, short sleeves and skirt use the same staggered 16.4 mm repeat.
  The narrow turned edges use local projections. Meshy's value and fine grain modulate the wire. The tangent
  relief accounts for each normal map's texels per metre. Mail covers the collar except for a narrow V. Waist, lining, sole, hem binding,
  leather, face and helmet stay outside the tier masks.
- `paint.py` verifies the returned UV triangles, converts the normal convention, builds masks by supersampling
  face labels and applies the class table. R controls specular response, G roughness and B metallic fraction
  (0.26 mail after the game review, 0.86 plate and brass, zero elsewhere). The grade includes AO. `finish.sh` pads all eight maps.
  `tier_ramps.py` keeps the approved cloth stops, sets warm and dark mail stops from the colour review
  and fits the ranges on the graded body. The coif uses the same ramps. `maps_check.py` checks padding, masks, colour, metal, normal handedness and receipt hashes.
- `compare_source.py` supplies the two LOD0 parts of the old guard from the lead's source backup in `work/before_install`
  and the approved halberd. It evaluates the old Standing keys for the comparison and uses the new
  contact-tested Xbase sample for the new pole. `lit.py` uses each model's own specular settings and ramps.
  The distance row uses a 52° vertical field of view, 1160 px height and party eye height (176 / 107.27 m).

## Lead paint review and Stage 4

- The first paint review lives in `review/s3_before/`. Keep its `work/before/` archive for the even-light
  comparison. `hem.py` starts with the frozen bind and fits the inner turn and upper thighs under the skirt.
  `work/hem.npz` holds the new coordinates. `poses.py hem` replays the same weights and motion into
  `work/raised/`. The `stage3` target checks poses and visibility before baking fresh AO and repainting.
  The original Meshy source triangles and frozen atlases remain the sampling reference. The raised turn is
  painted as the dark interior of the hauberk. `mail_gate.py` records full-resolution chest crops and luma.
- Run `bash scripts/rebuild.sh stage4` from this project for the standalone candidate. No target installs it.
  `export.py` doubles key coordinates and sample rate together in memory, retaining the half-frame contacts
  at the original 30 fps timing. The approved halberd stays external. The runtime has two sets, with blue
  in each mask driving the mail ramp. The head only uses this channel. Region masks and ramps are embedded.
- `build_runtime.sh` uses the shared glTF environment and the LOD repair environment. `near.py` protects the
  skirt panels, turned edge, sleeve and visor window from Blender's first reduction. The last two levels are
  rebuilt by `lod_repair_claude` in `work/far/`. The file named `installed.glb` in that scratch directory is
  a private copy of this build's `variants.glb`. `far_mail.py` integrates the near wire in linear light and
  keeps low-frequency variation on each far atlas. It filters the normals and ORM within the mail mask
  and records linear luminance and the mean of each tier after ramp evaluation.
  `publish_review.py` reruns the switch gate, verifies only far levels changed, then copies the candidate to
  `export/mm6_gua_astra.glb`.
- `validate` checks the GLB and compares every posed corner and attachment against the authoring samples.
  It runs the floor audit on `work/scratch_bindings.json`, reimports in Blender and repeats the grip and gait
  gates with the final GLB. The existing scale, strides, look and events pass. See `review/STAGE4_REPORT.md`.
- `viewer` generates colour previews with both sets recoloured, plus grey shadow meshes. The static viewer
  loads the approved halberd onto Xbase, uses the shared Three.js vendor files and references the original
  tier sprites. Serve the repository root over HTTP and open
  `/level_generation/creatures/mm6_gua_astra/review/viewer/`. Click a preset for a fresh camera after
  orbiting. Switching tiers preserves the view and time. The 60 fps control steps through half frames.
  `check_review.py` serves the checkout temporarily on loopback and runs the shared viewer checks and
  captures. `switches.py` compares the captures at 450, 180 and 72 px. The browser uses its own lights and
  precomputed tier colours. Runtime shading and mip filtering can differ.

## In-game review

- The old MM6 reference for the bind and retarget is the original source GLB saved by the lead under
  `work/before_install/`. The installed name now selects Astra. `work/s4first/` retains the first Stage 4
  motion, GLB and paint. `audit.py actual export` uses that motion to check the unchanged shaft line and
  actor joints, and compares world rotation steps at 60 Hz with the first export.
- `carry.py` rolls Xbase after the hand solve. Rebuild the motion, then use the existing bake, refine and
  freeze steps to propagate its actions. The unchanged fitted geometry needs no new UVs or AO.
  Use Blender's `contact.py -- paint hem full` and the `hands` target for contacts, then
  `python3 scripts/hem_check.py roll` for the six motion sheets. Replay paint, stage4 and the game checks
  from the installed candidate. `game_mail.py` takes three tour directory names in natural, forced 2,
  forced 3 order and writes the comparison and measurements only if all three tiers pass.

## Lighter distance levels · 2026-12-18

The approved install is frozen in `work/before_light/mm6_gua_astra.glb`. The current `export/` and
`review/viewer/` show the lighter candidate. The earlier Stage 4 build recreates the old budgets.
Use `bash scripts/stage6.sh` from this project for the distance pass. Its steps are `build`, `maps`,
`bake`, `render`, `check`, `review`. Run individual steps by name to reuse work in `work/light/trim/`.
Keep the source hash check. The repack relies on the accepted GLB's accessor and buffer layout.

The colour budgets are 11,948 / 5,040 / 2,200 / 1,200. The casters have matching counts. Each
reduction starts from LOD0. Keep the 40-point neck join fixed, collapse split corners together
at LOD1, and retain sole contacts across the whole motion. The buckle and gripping fingers need
extra samples. The distant maps use the Stage 4 linear wire average and glint correction. Compare
mail after applying this same filter to LOD0. Raw per-link colours are recorded separately.
See `review/LIGHT_LODS_REPORT.md` for the switch pictures, measurements and limits. Nothing in
this pass installs a model or changes a binding.
