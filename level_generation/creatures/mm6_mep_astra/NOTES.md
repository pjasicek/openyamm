# Mep clay master

Use the repository Python environment and Blender 5.3.1. From any directory run

```bash
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_mep_astra/scripts/rebuild.sh
```

This replays the input checks, MM9 auditions, construction, reload, comparisons, fit tests and collision checks.
The script writes to this project’s `work` and `review` directories. The master is `work/mep_astra.blend`.
A replay replaces that file. Keep edits in the generators. The lead owns the README, progress record and lease.

## Sources and coordinates

- `scripts/inputs.py` checks the nine registered master hashes and reads MM6 sprites and the source GLBs.
  Coordinates are metres facing Blender −Y with +Z up. Mesh construction and fit controls use millimetres.
  The right hand is at negative X. The original staff stays external with the source origin in the grip.
- `scripts/audition.py` samples the four MM9 actors at their own key times, including world transforms
  of parents. It fits joint directions to fixed lengths and estimates a grip frame for the actual staff.
  Source rows inherit wrist rotation. The fitted rows use shoulder, forearm and reach to choose which
  end leads. Mint is a visibility overlay. The proxy’s head-distance column measures from the head
  pivot to staff vertices. It cannot certify turban clearance. No playable motion lives in the master.
- `scripts/stage1.py`, `portrait_baa.py`, `coat.py` and `sandals.py` generate the mesh. The male face grid,
  ear and palm generators, mesh operations, numerical fairing, topology checks, pad rotations and C++ clay
  raster come from the sibling `mm6_pmn2_astra/scripts`. Both projects must be present. No prior Mep body
  or painted geometry is a construction input.

## Topology

The closed surface runs from the corneas through the temple and ears to the wrap, from the lips through the
beard return to the throat, and from each armhole through the rolled cuff to the fingertip caps. The scarf
tails share a fold. The sash knot has a bridge to the pleated waist. Buttons occupy openings in the coat.
Sandals share the two strap borders and sole perimeter with the foot. The cheek, mouth and jaw section data
are taken just before the beard is grown. The covered skin is absent from the finished surface.

The angle test uses Blender loop triangles within smooth material regions, including the hair to beard transition.
Sharp fold boundaries are explicit. The broad cheeks below the orbit and lower jaw are included. Tiny features
such as the lip aperture, nostril, ear relief, lids, brow, knuckles and toe webbing have their own detail geometry.
Other deliberate edges include the turned collar, shirt folds, placket, button rims, sash pleats and fringe,
turned tail, trouser roll, straps and sole. See `review/gate.json` for exactly which regions were measured.
Neutral gray material values identify regions. Custom corner normals follow the clumps and soften the cheek planes.
These temporary material slots have no production UVs or textures.

## Review and tests

`scripts/gate.py` renders directly from Blender’s evaluated neutral triangles and split normals. The depth
raster uses two samples per axis and a common neutral key and rim. `scripts/measure.py` holds the reference
observations. Full-resolution outputs use the view number, with `features`, `overlay`, `diff`, `rest` or
`pair` prefixes for additional sheets. Red crosses mark observations, mint circles the model, amber reference
edges. In the mask difference red means missing and cyan extra. The gear and face sheets are clay comparisons.

For each body master the script records both the neutral comparison and the matching A-stance comparison.
`scripts/stance.py` rotates each arm and leg around its joint with a short transition across the bending loops.
Each side uses shoulder X/Y, elbow X/Z and hip X rotation-vector components in degrees, then a shared mirrored
hip Y component. The first side is +X. Body cameras store yaw, pitch, roll, pixels per metre, principal x/y
and inverse distance. Portraits use yaw, pitch, pixels per mm and crown-frame x/y. No image warps or per-axis
scaling are used. The four head masks stop just above the shoulders at rows 890, 886, 830 and 820.
The reference crops cut the beard. Check its length on the bodies. The uncut overlays show the entire bust.

`scripts/trials.py` works on disposable arrays, with section controls for the grip and shoulders and independent
drape below the jaw and wrap roots. The reference actors are at Standing time zero, LOD0. The comparison uses
equal projected scale at the face plane and labels the distance. `scripts/verify.py` uses Blender BVHs on
nonadjacent triangles, tests the full prop against the closed fist pose and samples pad distances. Surface
distances are upper bounds from a barycentric grid. Only the neutral surface is saved.


## Stage 2 rig and actions

For a clean replay, run the clay command above first. Then run

```bash
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_mep_astra/scripts/stage2.sh
```

This replaces `work/stage2.blend`, builds a disposable single-mesh gait and arm fixture in
`work/candidate.glb`, and regenerates `review/s2`. The two commands share the neutral data and the
three reference meshes in `work`. There is no dependency on a paid service. The rig file opens in
the bind pose. Pick the Astra armature and a saved action to see the performance. Time starts at zero,
with linear positions and hemisphere-continuous quaternions at half frames in a 30 fps scene.

- `skeleton.py` starts with the accepted right grip, spaces the raised sleeve loops and opens both
  underarms for binding. The same transform moves the palm, finger roots and staff frame. Bone weights
  are normalised at generation time. The actor has one armature modifier. The separate wood is a
  bone-parented preview made directly from the source shaft vertices. +Z in the shaft frame points
  toward the short end. The actor and rig use Blender metres and the fixture converts to glTF axes.
- `performance.py` samples the MM9 joint curves in world space with the bone list from `audition.py`.
  It remaps donor time, separates root travel, preserves trunk rotation and fits ankle plants to the
  binding speeds. The ankle stays fixed through the supporting phase of each blow. The knee plane
  follows the donor with a smoothed transition near full extension. Cloth controls separate the
  moving coat edge, pleats and tassels. `reach.py` fits the elbow plane, turns sleeve sections around
  the bend, distributes roll below the cuff, and fits the captured motion to the other striking end.
  The fingers open during the backward fall and the released shaft settles independently.
- `candidate.py` packs the same fitted transforms used by `rig.py`. Blender checks evaluated vertex
  positions against the calculated skin and transformed wood at all 960 samples. It saves and reopens
  the rig, tests the bind and reloads all actions. `contact.py` checks non-neighbouring triangles and
  the complete wood surface using Blender BVHs. `surfaces.py` measures distances on the moving mesh.
- `stats.py` uses the line between the index and little finger roots and the centre of the middle
  finger root for the wrist tests. `audit.py` compares the captured and fitted motion on the same
  time map. The strength columns give hip excursion, shoulder yaw span, right wrist excursion and
  left ankle excursion, in mm except yaw in degrees. Linear excursion uses the diagonal of the
  joint's travel bounds. Rotation measures use 60 Hz world increments and the change between them.
- `look.py` applies the equal quaternion shares from ActorModelAim about successive world pivots after
  animation sampling. Each limit has a moving sweep at every half frame. S2B checks the eight
  cardinal and diagonal extremes at every half frame on all actions at ±40°/16°, and every
  0.2 s for the two wider limits. Death and Dead decay the last target. `proof.py` checks action times, material-point rigidity,
  event axes and the results of the two shared gates in `gates.sh`. `plates.py` and `evidence.py`
  generate the clay review from evaluated positions. The grip columns isolate the hand and wood
  so that the back, sleeve or turban cannot obscure the pads.

### S2B rig review

The stage 2 command now builds the S2B rig. It preserves the neutral clay file. The two beard
controls follow the neck in the action. The tip retains a small share of the spine during additive
look. The only new bind edits are four cross sections of the nape panels. The rig uses the same
split normal transport on those panels as the clay renderer. The fringe joins the coat in stages
as the hips land. The last Death pose still supplies Dead.

For the comparison sheets and measurements, retain the original S2 poses in `work/s2b_before.npz`.
This local snapshot contains the pre-review posed surfaces for the paired views and the original
joint tracks for the motion comparison. After the stage 2 replay run

```bash
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_mep_astra/scripts/rebuild.sh py review2b
env worker=clearance bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_mep_astra/scripts/rebuild.sh blender
```

The two commands write `review/s2b`. The reference pose is on the left of each pair. The clearance
tests use nearest triangles at selected cloth and beard vertices. The separate contact gate tests
nonadjacent triangle pairs and the complete staff at the sampled times.

## S3 texture master

`work/stage3.blend` contains the accepted S2B rig, the frozen head/body UVs, the twelve actions
and eight packed maps. The default slots are `mep_a` and `mep_head_a`. To inspect another tier in
Blender, change the suffix on **both** slots to `b` or `c`. Keep the separate staff external.
The review renderer reads its UVs and matching material directly from the source staff GLB.

For a local replay starting from the frozen files and the two completed returns, run

```bash
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_mep_astra/scripts/stage3.sh
```

This replaces the S3 maps, packed master, measurements and sheets. It makes no requests.
Keep `review/s3/freeze.json` and all files listed there, the local receipts and downloads, the
S2B pose arrays, `work/sections.json`, `work/actions.npz` and the S2 comparison inputs together.
Earlier stage generators replace files whose hashes the S3 replay checks. Preserve that snapshot.
The replay uses the existing heavy-job wrapper, the same Blender and Python as the rig, and the
shared texture helpers. Sampling caches under `work` are disposable.

- `prepaint.py`, `atlas.py`, `face_uv.py`, `hand_uv.py`, `freeze.py` and `prepare.py` describe the
  one-time setup. Leave the UVs frozen. The two `*_pack.json` files describe the initial PartUV
  runs. Use `*_before.json`, `*_overlap.json` and `*_after.json` for the layouts actually used.
- `returns.py` checks the frozen files, requests, downloads and per-corner correspondence.
  `paint.py` samples the locked bind triangles at 4K. `tier_ramps.py` reads palettes 804–806.
  `textures/mep_ramps.json` lists the channels in order. Evaluate each 16-stop ramp against
  original linear luminance. Read the channels independently, including body alpha.
  The two `*_material_classes.png` files are audit labels. Their zero background is intentional.
- `maps_check.py` verifies every padded map and measures detail, colours and the join.
  `static.py paint` creates two **static measurement probes** in `work`. `uv_check.py after`
  checks them. `materials.py` saves and reopens the editable master, checks packed bytes and
  compares the 960 evaluated poses to S2B. `company.py`, `lit.py` and `sheets.py` make the
  local review sheets with no change to the saved scene. See `review/STAGE3_REPORT.md`.

## S4 and S4B export

The lead review starts in `review/STAGE4_REPORT.md`. The candidate is `export/mm6_mep.glb`.
`export/mm6_mep.blend` contains the selected 10,300 triangles, the bind pose, editable skin,
12 actions and eight packed maps. `export/mm6_mep_full.blend` retains all 11,908 triangles
with the same final paint. The tier slots work as in S3. The staff in the masters is a reference
for posing. The game uses the unchanged external MM6 staff. The viewer has its own baked copies.

From the preserved S3 project, with the current workspace lease in `CREATURE_3D_TOKEN`, run

```bash
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_mep_astra/scripts/stage4.sh
```

This replaces the S4 output locally. No Meshy request, runtime installation, cook, binding change
or game run is part of the command. I ran the stages individually while iterating. The script also
accepts the stage names in its default sequence. To repeat just the browser test, use

```bash
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_mep_astra/scripts/stage4.sh browser
```

- Preserve the frozen S3 inputs, S2B candidate, rig, `bound.npz`, pose caches, look cache, company
  and staff inputs from the earlier stages. `touchup.py` works from `textures` in a new
  `work/s4/maps` directory. The full master uses the frozen `work/uv.blend` with
  Walk2, Jog and Sprint loaded from the current `work/stage2.blend` by `materials.py finish`.
  The Stage 3 freeze hash for stage2.blend refers to `work/before_gait/stage2.blend`.
  For this animation-only revision the output accessors for those three clips were updated
  from `work/candidate.glb` in the existing LOD files. All other animation data stayed identical.
- `export4.py` builds the full reference from the accepted motion data and corner attributes.
  `reduce4.py` uses Pmn2’s posed reducer on eleven poses including bind. Numbers name LOD0 trials.
  The four named runs use the selected 10300 source. Only `final` locks floor supports and
  protects LOD1 UV corners, neckline and facial features, and reserves LOD2 button vertices. Files named `Mep.glb` in scratch have empty distance slots.
- Shared LOD helpers unwrap and transfer maps. `guard4.py` checks and repacks the charts before
  transfer. `balance4.py` filters within regions, restores area means and fills gutters last.
  `unpack4.py` and `trialmesh.py` bring the resulting corners back into the studio. The GLB is
  generated by the scripts. A plain Blender GLB export would lose the engine LOD and dye data.
- `gate4.py` verifies the serialized candidate before copying it into `export`. Reimport, gait,
  arm, winding, caster and look tests read that file. `viewer4.py` builds review-only GLBs.
  Serve the viewer with the repository as the HTTP root so shared Three.js and sprites resolve.
  `check_viewer4.py` starts a temporary loopback server and calls `tools/run_creature_review.py check`.
  The port in the check receipt belongs to a completed test.
