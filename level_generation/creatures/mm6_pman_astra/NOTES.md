# Astra · New Sorpigal villager

## Stage 1 source and replay

Run `bash level_generation/creatures/mm6_pman_astra/scripts/rebuild.sh` from the repository root.
It reads the three animation libraries and the comparison models, builds the mesh in Blender 5.3.1,
saves and reopens `work/pman_astra.blend`, renders the studies and runs `scripts/gate.py`.
Blender runs in background batches under the 16 GB wrapper. All output stays here. Preserve the Stage 3 inputs listed below. The editable source is in `scripts/`.
The blend contains one mesh called Peasant with grey region materials. No armatures, actions, UVs or textures.

I adapted the woman's eye and mouth loops, the guard's hand construction, curvature solver, pose fixtures and
checks. The male profile, jaw, crown, ears, neck, yoke, tunic, sleeves, arm sections, belt, legs and shoes
were built for this man. The installed model contributes only motion candidates and a separate comparison render.

## Scale and identity

The five 1024 × 1536 body masters have occupied heights 1436, 1464, 1457, 1438 and 1450 px at alpha above
half. The portraits have no metric reference either. I used the brief's 1.750 m to the top of the hair,
with feet on zero, facing Blender −Y. The 253 px standing sprite at 0.699997 gives 177.099241 units.
The provisional binding is **101.199566 units/m**. Recalculate from the final Standing height.
The line-up shares a ground plane and one metric camera. The two neighbours are their LOD0 Standing poses
at zero seconds, 1.66129 m and 1.86727 m. The original installed man stands 1.69523 m in the comparison.
The three standing records in dsft.bin select palettes 798, 799 and 800 for pmansta, pmbnsta and pmcnsta.
Keep the tunic colour change separate from the cuffs, belt, shoes, hair and skin.

## G1 motion choices

The four `review/G1_candidates_*.png` sheets pair the animated source skeleton with a villager proxy
at four times and angles. `review/G1.json` measures all source keys. Excursions below use the largest
single-axis range relative to the hip in the audition's approximate metre scale. They help compare motion.
They are neither stride measurements nor contact checks. These are choices for the next stage only.

| Role | Source | Source seconds | Reason |
|---|---|---:|---|
| Standing | installed Standing | 3.000 | Small weight shift and quiet hanging arms distinguish him from the guard. Peak shoulder difference 8.7 mm versus 12 for stand1 and 18 for RelaxIdle. The MM9 man's knees stay bent and his wrists hang forward. |
| Walking | installed Walking | 1.167 | Clear heel lead and opposite arm swing. The head moves 35 mm versus 100 in walk3. RelaxWalkForward looks short and pitched forward. |
| Jog | installed Jog | 0.760 | Compact civilian run with 420 mm wrist travel. The MM9 runs have 745 and 550 mm, and RelaxRunForward raises the knees and swings the arms farther. |
| Fidget | installed Fidget | 3.200 | A gentle neck stretch. Wrists move 55 mm and head 40 mm. Of six MM9 alternatives even the smallest wrist motion is 238 mm in fidget3. |
| Hit | installed Hit | 0.500 | A readable short recoil. Both MM9 winces overrun the 0.75 s limit, at 1.033 and 2.533 s. |
| Death | MM9 die1 | 1.466 | A controlled backward fall. Peak shoulder offset 100 mm versus 342 in the installed roll. RelaxFall has no useful settled pose. |
| Dead | last pose of die1 | 0.033 proposed | Hold the chosen fall's exact endpoint. The old Dead belongs to the old roll. |

Plan a fitted hierarchy for the winning civilian motions, reserving B_Spine2, B_Neck and B_Head as
the upper-body, neck and head names. The clip lengths above are inputs. Final frame counts, joint names,
planted strides and in-game look checks depend on Stage 2. No attack or carried prop.

## Geometry and tests

The face and throat share vertices. Hair ends at a welded skin boundary including both sideburns.
The swept ridges use relief in the mesh and combed corner normals. Keep those normals through further processing.
The turned openings join the material on the other side at the inner margin. The belt and buckle are continuous
with the waist. The knee and ankle folds and the crown are intentionally asymmetric.
The curvature check compares triangles including quad diagonals across all internal hair edges and the
smooth planes listed in gate.json. Facial detail, fingers, trim, sole edges and intentional folds need tighter turns.

The four body tests use the same rest pose and a uniform bounding-box height fit with centred boxes.
The right photo shows the far hand, so its camera is slightly oblique with a small roll. Study 00 uses perspective.
Body 03 faces image-left and 04 right. Portrait 08 faces right and 10 left. Bust shots use one horizontal
cut through a render copy at the portrait crop. The original remains intact. No hair mask or image warping.
In the feature panels amber traces the master's gradients, coral crosses mark manual observations, and green
circles show projected mesh landmarks. Error uses crown to chin, excluding the neck.

The tests use disposable Blender armatures, one control per moving section. The sleeve cap rolls progressively
from the yoke and shifts out with the upper arm. The reach adds 60° of forward rotation to the hanging pose.
Five neck controls distribute yaw and pitch over the upper rings. Flexion pivots toward the compressed side of
the neck, with the collar fixed. Both yaw signs are tested at each pitch. Overlap counts use non-adjacent
triangles on Blender's evaluated mesh. The 38 mm cylinder is a hand gauge used only in the fist study.
The section tests demonstrate available clearance. Validate the eventual weighted rig separately.

## Stage 1b through Stage 2b replay

The current `scripts/rebuild.sh` builds the revised head and body, including the paired head sheet and
the new hairline, expression, profile and sleeve checks. The first review is archived under `review/s1/`.
The model-only file remains `work/pman_astra.blend`. The two stages share the same bind vertices and faces.

After the model build, run `bash level_generation/creatures/mm6_pman_astra/scripts/stage2.sh` from the
repository root. To replay a subset, pass stage names in order. `source` samples the two winning rigs,
`animate` fits the movements and builds the look samples and local LOD0 test fixture, and `rig` saves,
reopens and evaluates `work/stage2.blend`. Select Astra and pick any of the seven actions from frame 0.
`check` tests contacts, stance, endpoints, stretch and joint motion. `arm` and `gait` run the shared
checks on `work/candidate.glb`. This file has no UVs, textures, variants or reduced meshes. `pictures`
builds the review renderer, renders the Standing lineup and 2 m portraits in Blender and makes the strips,
close-ups, landing sequence and turntable.

The final Standing scale is 101.19956 units/m at frame zero. The measured strides are 1.883 and 2.060 m.
See `review/STAGE2B_REPORT.md` for the current results and limits of the offline tests.

## Stage 3 source and offline replay

Open `work/stage3.blend` in Blender 5.3.1. On Peasant, change the first material slot from `pman_a` to
`pman_b` or `pman_c` to see the other tunics. Leave the second slot on `pman_head`. The seven sampled
images are packed. The class maps and the linear stops for each native palette are in `textures/`.

From the repository root, `bash level_generation/creatures/mm6_pman_astra/scripts/stage3.sh` runs offline.
Pass a subset of the following steps in order to repeat just those steps. The Blender wrapper reads
`CREATURE_3D_TOKEN` during an active claim. Replay after release works without it.

- `check` verifies the requests, receipt hashes and UV correspondence, measures both uploads, checks
  triangle intersections in UV space and records the three chest samples from the lead's game capture.
- `ao` bakes both sets in `work/bake.blend`, each with the other present for occlusion.
- `paint` resamples the returns at their original 4K in bind coordinates, grades at output resolution,
  unifies the neck and fills gutters. It fits the tier ramps to the finished cloth.
- `pack` tests the maps and materials, saves and reopens the textured rig, compares all half frames
  against Stage 2b and measures two local static paint probes with the shared UV tool.
- `pictures` renders all views into `work/lit3/` and assembles `review/s3/`. The last views use a
  checker on a disposable copy. The two neighbours use the Standing positions from `inputs.py` and
  the first two primitives of their final GLBs. They keep their own UVs, textures, normals and ramps.

### Frozen inputs

Keep the Stage 2b files including motion samples, `work/bound.npz`, both `*_uv.npz` layouts,
`work/uv.blend`, `work/bake.blend`, `work/body.glb`, `work/head.glb`, `requests/`, `meshy/`,
`references_hd/`, `creature_3d_progress.json` and the lead's original `review/ingame/before/`.
The Sparrow search is timed. Repacking would invalidate correspondence. The single-use preparation
was `prepaint.py`, `atlas.py` per set, `uv_overlap.py` (including a one-time opening of the body waist
seam), `static.py`, `uv_check.py before` and `freeze.py`. Replay starts from that freeze.

| Input | SHA-256 |
|---|---|
| Accepted Stage 2b | `8d5cbaab6732d94cf3fc5a929d82b5db573a5cacf9afe2bb2b43465a6f1dd3f8` |
| UV rig | `c340241cb39010af0d2a762c4dbf8876e05e58a4f2690ed97332141ed54417cb` |
| Body upload | `f19d2ac3e018a4206e3318525330bba86d326a9ef649f33f37939e0be9d3d38e` |
| Head upload | `c39ae2646dee5e6ed9f928f25ca249085ff907189ec4f949702753a097a1098d` |

The Stage 3 output digest and the per-clip motion comparison are in `review/s3/master.json`.

## Lead paint review and Stage 4

The original Stage 3 pictures and measurements live in `review/s3/before_fix/`. The matching packed
rig and maps are in `work/before_fix/`. Leave those copies in place for the crown comparison.
The current `work/stage3.blend` and `textures/` contain the corrected paint. The Stage 2b rig, UVs,
two returned textures and AO remain the inputs. No further service calls are needed.

Run the following from the repository root with the frozen inputs above. Both scripts allow named
steps. The Stage 4b default order is `recolour publish check review`.

```bash
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_pman_astra
bash "$P/scripts/stage3.sh" paint pack pictures
bash "$P/scripts/stage4.sh"
```

- `portrait.py` and `tailoring.py` share one tan. `neck.py` grades the auburn hair after the AO pass
  and blends the common border in bind space. `tier_ramps.py` contains the three exposure gains.
- `recolour` starts with the accepted Stage 4 copies in `work/before_s4b/`. Keep the original
  export, both intermediate GLBs, old paint and original textures there. The step repacks the
  seven near maps and B/C ramps, then regenerates the far maps on the existing charts in
  `work/locked/bake/lod{2,3}.npz`. The masks and the A ramp match the approved file.
- The earlier `build` and `reduce` steps are outside the colour replay. `build` opens the
  packed master, samples the half frames and prepares the near meshes, shadows and variant mappings. `reduce` preserves neck boundaries, restores the near hem normals and makes
  the two low-resolution UV sets and texture transfers in `work/locked/bake/`.
- `publish` filters within material regions, checks switch scores and compares the near meshes
  and all non-image data against the frozen Stage 4 export in `recolour.verify`
  before copying the candidate into this project's export folder. It runs the winding check there.
- `check` uses `colour_gate.py` and `brightness.py` to estimate exposure from the lead's
  installed Stage 4 crops and the ratios of matching albedo samples. `paint_gate.py` records
  the earlier studio brief, whose hue and saturation targets predate the game measurements.
  The remaining checks verify final bytes, skin, motion and floor, reimport the GLB in Blender
  and run the house gait test. The proposed scale requires scratch descriptors because the gait CLI only
  overrides animation fields. Use the final measured strides **1.8988 / 2.0602 m** for this GLB.
- `review` generates the 16 viewer files, checks all seven clips per file over a temporary local
  HTTP server, captures the frames and makes the tier sheet. Serve the repository root over HTTP
  to open `review/viewer/`. The checker closes its test server on exit.

See [Stage 4](review/STAGE4_REPORT.md) for measurements and the proposed binding. The lead owns
the installation, game captures and duration check in the town peasant scenario.
