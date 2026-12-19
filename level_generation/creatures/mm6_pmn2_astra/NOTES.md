# PMN2 • Astra • model and motion

The Stage 1 master is `work/pmn2_astra.blend`. The painted master is `work/s3b/stage3.blend`. The two mesh objects are Mage and Staff.
Keep the staff origin at the middle of the grip. Its scene offset puts it beside the body
for inspection. Its local +Z will be +Y after axis conversion.

## Stage 1 rebuild

```sh
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_pmn2_astra/scripts/rebuild.sh
```

This overwrites the generated master, measurements and review pictures here. The script runs
Blender 5.3.1 headless through the 16 GB wrapper. Python needs NumPy, SciPy and Pillow. The
review rasterizer builds with g++. The master comes from the scripts, independent of the four
read-only GLBs used for comparison. No Meshy workspace or credits were used.

## Geometry

- The arm and head builders adapt the Astra male peasant's loops. The section controls for
  closing the hand use the shaft study from the guard route. Body, boots, layers, mantle,
  beard, locks, attachments and staff were shaped here. The installed mage supplies a scale
  and posture comparison and the original clip timing.
- Positions in the builder are in millimetres. Blender stores metres. The body faces −Y.
  The head shares its lower boundary with the throat. The mantle turns under at the hem
  and meets the armholes. The skirt turns into the leg openings. There is no buried second
  body. The belt, the two tied pouches and the two free ends each have a closed surface.
- Neutral materials identify regions for clay inspection. Fine detail uses the eyelid,
  ear, lip, web and nail geometry and split normals. The 35° test uses triangle normals
  on the broad face planes, hair, beard, hairline, neck, mantle, arms, cuffs, jerkin, skirt,
  pouches, trousers, boots and staff. It excludes intentional turns at hems, bindings,
  collar folds, hard soles and staff ends, the five-sided rope and small anatomical details.
  The gate independently counts every shared hair and beard edge. Interior faces are
  tested by three-ray parity of face centres against the other shells, with a separate
  BVH test for crossings of triangles without shared vertices.

## Reading the evidence

- The alpha cutoff is 128/255 throughout. Each body render uses its own height and box
  centre with a single uniform scale. Views 00 and 04 have perspective and shifted lenses. The other
  views are orthographic. For bust comparisons the script removes the mantle and collar
  on an in-memory copy and clips horizontally through the neck. Each portrait uses one
  camera for the render, alpha and projected landmarks. Height for landmark errors runs
  from crown to beard, excluding the neck. The feature sheets trace the master in amber
  with coral crosses at the hand-picked observations and green rings at the vertices.
- The clay pass reads Blender's evaluated triangles and corner normals, with key, fill,
  rim, local depth shading and 2× sampling per axis. The neighbouring LOD0 bodies in
  the line-up share the same metre scale and floor at Standing time zero. The guard's
  separate weapon is omitted. Both mages carry their own staff.
- The fit armatures are disposable. They transport cross-sections of the arms and fingers
  and lift the mantle over the deltoids. Head turns distribute twist down the neck and
  shift the pivot with pitch. The head and shoulder studies are independent static tests.
  The raised pose uses the right grip and an open guiding left palm. Grip distances test
  filled triangles against a 19 mm radius cylinder and also check the actual staff mesh.
  Thumb-to-index and guiding-hand distances are nearest vertex-to-surface samples.
  The permanent rig has separate motion and head-look checks.

## Stage 2

Run the stage 1 rebuild first on a clean checkout. Then run the following command.

```sh
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_pmn2_astra/scripts/stage2.sh
```

The optional stage arguments in order are `source animate rig check arm gait pictures`. The stage 2 scene is
`work/stage2.blend`. The selected armature is Astra, with ten actions. The file opens in bind with the prop
attached. Select Standing at frame zero to see the in-game stance. The mesh object for the prop is Ash staff,
leaving Staff free for the attachment bone. The scratch LOD0 file `work/candidate.glb` supplies the exact
skeleton and skinned body to the shared arm and gait tools. It has no runtime materials or prop geometry.
The prop vertices are evaluated separately from the Staff transform and verified against Blender.

### G1 • motion choices

The comparison sheets in `review/s2/audition0.png` through `audition3.png` show the installed mage, fitted
male peasant, MM9 pmale and Relax in that order. Each row samples a clip in front and profile. I authored
the curves on this body. The winners supplied timing, balance and gesture. Copying joint tracks would lose
the shaft fit and the clearance above the eye line.

| Role | Source and reason |
|---|---|
| Standing | The native front sprite and installed mage set the wide staff line. The peasant has the calmer shoulders. The right arm uses the measured carry, with the left fingers curled and a small weight shift. |
| Walking | The mage establishes the staff plant. The fitted peasant gives a measured counter-swing without the high foot pickup of the MM9 runs. The staff advances with the left foot. |
| Jog | The installed Jog sets chase timing. The fitted peasant gives the shorter landing and relaxed free hand. The stick clears the ground through the cycle. |
| Running | The installed Running sets cadence. MM9 run2 suggests a higher trailing foot and a clearer flight interval. I reduced the lift so the soles stay inside the floor tolerance. |
| Attack | The sprite's brow-level bar and the stage 1 lift won over the installed arm crossing. I kept its release time, lowered the knees and aimed the club end down the line of fire. |
| Cast | The same sprite and rig trial retain the open guide hand. The cast reaches the brow earlier and releases higher than the attack. The installed crossing would hide the face. |
| Hit | The native wince and installed Hit give the backward recoil. MM9 wince1 and wince2 have no planted support. Here the shaft takes the recoil. |
| Death | MM9 die1 gives the backward fall and the mage supplies the duration. RelaxFall spreads the arms too far. He keeps the staff so the contact survives the landing. |
| Dead | I held the last Death pose. It retains the mage's staff and the asymmetry seen in the fitted peasant, leaving the hem closed from the feet. |
| Fidget | The fitted peasant's quiet sideways glance fits the standing role. The larger MM9 gestures would draw attention away from the face and the fixed support. |

### Construction

`motion.py` transports the measured carry and lifted sections, resolving elbow bend before roll. The six
shoulder attachment points on each side share the local hem weights. The front and rear cloth, hair ends,
skirt, pouches and rope ends have separate controls. The finger chains have three joints per digit.
`neutral.py` fits neutral ring spacing over the sampled arm range and rebases all keys to that bind.
The grip keeps its closure throughout. The A-pose master remains separate. The moving mesh uses the
triangulation frozen with the fist closed, so diagonals do not change as the knuckles bend.

The neck and head rotation centres straddle the throat. The pair gives a small lift when the engine
splits a large pitch across the two rotations. These are control pivots, so derive gaze height from
the eyes if a later tool needs an anatomical landmark. `look.py` exercises both yaw signs, both pitch
signs and their combinations, including the dying actor's decaying gaze and a forced extreme test.

The local grip test in `audit.py` uses the guard gate's angular bins with the mage's names and 19 mm
radius. It also checks filled triangle clearance and the long fingers' coverage of the far side of the
shaft. `contact.py` checks the actual wood against every body triangle. No body regions are masked off.

## Stage 3 review and Stage 4 · 18 December 2026

The lead accepted the rig, clips and UVs. Keep the renewed freeze in `work/s3a` with its evaluated
vertex samples, the two original paint receipts and the packed `work/s3b/stage3.blend`. The updated
local paint lives in `textures/`. The previous 19 sheets are in `review/s3b_before/`. The replacement
sheets and paint tests are in `review/s3b/`. Run `scripts/stage3b.sh` through bash only to repeat the
local paint from the existing receipts. It needs no new generation.

To make both runtime candidates, test them and refresh the review from that paint, run

```sh
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_pmn2_astra/scripts/stage4.sh
```

The steps are `build bake publish audit check gait viewer distance browser`. Here `publish` writes
the two files in this project's `export/` directory. The script uses the house LOD and glTF environments,
Blender and the existing viewer checker. It keeps scratch meshes under `work/s4/`. Run the full sequence
if the embedded colour, geometry or ramps change. The viewer depends on the checkout's shared modules.
It loads separate previews for each tier and detail level from `review/viewer/manifest.json`.

`scripts/levels.json` controls the paint. `scripts/runtime_levels.json` sets the provisional in-game
levels at export. Keep the base skin and the underlying collar colour together at the atlas boundary.
Use `review/STAGE4_REPORT.md` for the six proposed bindings, diagnostic expectations, tests, pictures
and lighting caveats. No actor table changes or installation are part of this delivery.

## Stage 5 · colour and grain · 18 December 2026

The lead installed Stage 4 and accepted the motion, geometry and switches. The uninstalled revision
is `export/mm6_pmn2_astra.glb`. The staff stays byte-identical. See `review/STAGE5_REPORT.md`.
The original project export is preserved under `work/s5/base/worlds/mm6/models/mm6_pmn2.glb`.
Keep it for the approved far-map pixels and for the before/after comparison. The skin setting in
`scripts/runtime_levels.json` includes the earlier 1.115 lift. The two wool ramps use the R and G
channels of one mask. LOD1 uses the same maps as LOD0. The viewer previews use the ramps at all levels.

To repeat this round while the installed source and desktop cook still match Stage 4, run

```sh
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_pmn2_astra/scripts/stage4.sh build bake publish audit check gait viewer browser surfaces
```

The `surfaces` step compares against the installed Stage 4 files and checks scratch desktop cooks in
`work/s5`. It expects that installation as its baseline. The shared Stage 4 validation files and
viewer now correspond to Stage 5. The lead owns reinstallation and the actual in-game crop readings.

## Round 6a · MM9 motion review · 18 December 2026

The review is in `review/STAGE6A_REPORT.md` and `review/s6a/`. The ten editable actions live in
`work/s6a/motion.blend`. The staff mesh is attached to the existing Staff node in the light preview.
Keep the separate production staff and the approved texture set for any later export.

`scripts/donors6.py` reads the MM9 GLBs. `scripts/retarget6.py` is the final motion source.
`scripts/transfer6.py` contains the first library pass and the shared limb, sole and grip solves.
Its standalone entry point writes the earlier takes. The comparison rows use the preserved first pass
in `work/s6a/library/`. Retain those images, the rough takes, the stage 3a rig and the two stage 5
viewer models saved in `work/s6a/stage5/`. `work/before_install/` supplies the old comparison.

To rebuild the review in place, run

```sh
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_pmn2_astra/scripts/stage6a.sh
```

The proposed event times and strides exist only in the scratch rows for the house gate. The production
files and bindings have not changed in this round.

## Round 6b · runtime export · 18 December 2026

The candidate is `export/mm6_pmn2_astra.glb`. Keep the separate staff unchanged. See
`review/STAGE6B_REPORT.md` for the six actor rows, head-look adjustment and offline checks.

The accepted MM9 sources in `scripts/retarget6.py` are guard Walking for Walking and guard
Running for Jog and Running. Attack mirrors the lichking AttackMelee coil. Cast combines
evilsorcerer AttackRanged with the lichking ResurrectSpell thrust. Hit uses dookmilitia Hit2.
Death uses dookmilitia Death and Dead holds its final pose. Standing and Fidget stay from stage 5.

With the stage 5 source in `assets_source/worlds/mm6/models/`, keep the accepted
`review/s6a/preview.glb`, `work/s6a/motion.blend`, stage 3a rig and stage 4 UV index maps.
Run the following command to regenerate the project export, tests, pose sheet and viewer.

```sh
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_pmn2_astra/scripts/stage6b.sh
```

`scripts/export6b.py` copies eight clips from the preview and applies the compensated Neck
pivots in `scripts/pivots6b.py` at 60 Hz. It checks every protected byte against stage 5.
The Blender comparison still uses the original 6a master. The proposed binding files under
`review/s6b/` contain local test paths. No installation or actor-table edits are part of the rebuild.

## Round 7 · mesh reduction · 18 December 2026

The two mage options and common staff are in `export/s7/`. B is the selected 9,000-triangle
trial. See `review/STAGE7_REPORT.md` and `review/s7/`. The round 6b files in `export/` remain
the inputs. Keep the 6b evaluated samples, original stage 4 split indices and stage 3a rig.

```sh
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_pmn2_astra/scripts/stage7.sh
```

The build simplifies the original weighted mesh across nine poses. Both neck sides share
each collapse. The distant maps for both options come from the full 6b model. The replay
uses the house transfer and scoring tools, then checks B's reduced triangles on the original
poses after verifying the exact surviving positions, skin data and animation bytes.
