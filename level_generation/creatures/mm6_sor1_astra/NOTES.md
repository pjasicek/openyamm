# Sorcerer A, B and C · Astra

## Stage 1 source

Open `work/sor1_astra.blend` in Blender 5.3.1. The subject faces −Y with his left hand at +X. The two objects are
`Sorcerer` in an A-pose and `Staff` parked beside him with its origin at the grip. The source uses metres. The procedural
construction and inspection data use millimetres. Material slots identify regions in grey clay. There are no UVs,
textures, armatures, actions or shape keys in the saved file.

To regenerate the scene, all disposable tests, the numbers and the review sheets from this checkout, run

```bash
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_sor1_astra/scripts/rebuild.sh
```

This overwrites the stage 1 outputs. Keep source changes in the scripts. The wrapper compiles the small local
rasterizer with g++, uses the system Python with NumPy, SciPy and Pillow, and runs headless Blender through
`tools/heavy.sh`. Installed GLBs serve only as read-only comparison inputs.

## Construction and checks

- `head.py`, `portrait.py`, `arms.py`, `mesh.py` and the test tools adapt the earlier Astra procedural work,
  principally the mage. `likeness.py` shapes this portrait, including the point of the beard and the short nape.
  `body.py`, `trim.py` and `staff.py` build the robe, lower body, ornaments and staff. No installed mesh is in the source.
- `stage1.py` writes the blend, the construction indices in `work/sections.json` and `work/rings.json`, and the evaluated
  rest triangles in `work/surface.npz`. `fairing.py` limits bends in the smooth regions. `check.py` tests closed volume,
  winding, intersections, interior faces, symmetry and separated finger branches.
- `review.py` reopens the source and checks coordinates and triangulation against the saved measurements.
  `study.py` and `grip.py` build the test fists. `trials.py` uses temporary section controls and local cloth shaping
  to test the shoulder, collar and lower robe. The trial scene is discarded. `lineup.py` reads the installed LOD0
  samples prepared by `inputs.py`. `render.py` shades evaluated Blender triangles and interpolates grey at hair boundaries.
- `cameras.py`, `gate.py` and `sheets.py` contain the portrait correspondences, acceptance tests and plate layout.
  `review/stage1.json` retains all measured points, including misses. See `review/STAGE1_REPORT.md` for interpretation.

The standing fit draws the lower robe in from the master flare. The belt and both slit edges have distinct vertex
rows. Preserve the lead's straight-hip requirement when eventually testing the moving robe. The allowable half-width
increase over Standing at 0.75–1.05 m is 10 mm. No moving gait was produced or evaluated in this stage.

## Stage 1b and Stage 2

The revised unrigged scene replaces the stage 1 build. The original pictures, report and measurements are in
`review/before_1b/`. See `review/STAGE1B_REPORT.md` for the new measurements. The rigged source is
`work/s2/sor1_rig.blend`, with ten named actions and the separate Staff object. The current binding recommendations
and review risks are in `review/STAGE2_REPORT.md`. Runtime packages and actor bindings are untouched.

After a complete stage 1b rebuild, regenerate the animation phase with these commands, in order.

```bash
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_sor1_astra/scripts/stage2.sh
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_sor1_astra/scripts/verify2.sh
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_sor1_astra/scripts/gait.sh
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_sor1_astra/scripts/look.sh
/home/pjasicek/github/OpenYAMM/tools/heavy.sh 6 python3 -B /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_sor1_astra/scripts/acceptance.py
```

- `source.py` samples the MM9 GLBs. `rig.py` fits rest axes, weights and finger pads. `motion.py` transfers donor
  movement, handles time and IK, and drives the sleeves and robe through `drape_arm.py` and `cloth.py`.
  `relax.py` and `seat_motion.py` project contact corrections onto the animated sections.
- The authoritative pose caches are `work/s2/<Clip>_bake.npy` in Blender mm. Integer frame numbers in Blender
  are array indices divided by two. `candidate.py` emits the scratch GLB for the gait, wrist and look tools.
  `contacts.py` evaluates the mesh including staff at all the retained poses. When iterating on Death,
  include Dead in the same run and keep it last. After a rig change regenerate all ten clips.
- `bake.py` saves and reopens the Blender file and checks evaluated body and staff vertices.
  `plates.py` draws the posed LOD0 and the actual skinned donor side by side. The hand inspection plate isolates
  the hand and bracer and includes the portion of the staff near the grip. `look.sh` uses the shared Cycles
  look check on each clip. `acceptance.py` checks the resulting review set against the gate data.

## Stage 4 candidate · 2026-12-19

The current editable source is `work/stage3.blend`, with all ten actions and packed maps. The two
source GLBs for lead review live in `export/`. See `review/STAGE4_REPORT.md` and `review/ACTORS_ROWS.yml`.
The top of the upper-body blend starts at `Bip01 Spine2` so the chains under Spine1 stay with the gait.
The attachment itself has an identity root. Keep the right-hand joint and gem socket in its +Y frame.

- `review/before_4/` and `work/pre4/` preserve the preceding paint and rig. The only modified motion
  samples are the two wing controls. `crest.py` reads that archived bake, fits each shoulder in the
  chest frame and smooths subject to contact checks. `crest_gate.py` compares the other 108 tracks.
  `rig.py` refits only the lower edge of the collar. The two upload meshes and responses stay
  unchanged. `work/uv.blend` contains the refitted bind and the same UVs.
- For a repeat build from this freeze run `bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_sor1_astra/scripts/stage3.sh`
  only if repainting, then `bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_sor1_astra/scripts/stage4.sh`.
  Both are local. Do not regenerate the pre-paint inputs or run the stage 2 motion solve over this bake.
- `runtime.py` packs the shared tier materials on the verified pose file. `levels.py` selects from the
  original mesh independently at each level. It reserves both chest trims. Each reduced level gets
  its own UVs, with 2×2 sampling at LOD1 and 4×4 at the two smaller levels. `ladder.sh` checks the grip, hips and turned hem before and
  after the house UV transfer. `far_maps.py` measures surface colours after filtering and quantisation.
  `contract.sh` validates the proposed rows against the actual exports and checks the archived binding
  against the unchanged live descriptors. This comparison applies before installation.
- Serve the creatures directory or a parent over HTTP. The review entry is `mm6_sor1_astra/review/viewer/`
  under the creatures root. It uses shared vendor scripts and local sprite paths. `viewer.sh` builds
  the review copies and runs a temporary loopback check. The viewer GLBs bake tier colour for Three.js.
  Use the two files in `export/` for the engine.

## Stage 4B · installed colour and collar revision

- The Stage 4 files and viewer above describe the previous round. The installed pair and current
  measurements are recorded in `review/STAGE4B_REPORT.md`. The placement uses the lead's existing
  binding, including the body name `mm6_sor1.glb` and the separate `mm6_sor1_staff_astra.glb`.
- For this revision the frozen inputs are `work/pre4b/`, `work/balanced/`, the original atlas data
  and the untouched clip bakes. `scripts/candidate.py prepare` records the four corrected points
  from `rig.py` in the local rig. `scripts/build4b.sh` paints from that baseline and updates the
  existing mesh splits and shadow copies. It checks winding and leaves installation separate.
- `scripts/check4b.sh` verifies pose data, frozen geometry, weights, UVs and A/B dye preservation,
  then runs the LOD, hem, reimport and shadow checks. `scripts/measure4b.py` reads the saved tours.
  `scripts/sheets4b.py near heads corners far` rebuilds the review boards and five portraits.
  Run all heavy jobs through the project memory guard as above.
