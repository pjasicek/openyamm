# Astra · MM6 chain fighter

[Stage 8](review/STAGE8_REPORT.md) replaces Attack with the MM9 dwarf's downward chop.
The fighter keeps the 0.850 s impact, the shield arm in chest space and the original grip.
The nine other clips, geometry and paint come from [Stage 7](review/STAGE7_REPORT.md).
The installed file stays unchanged.
The local candidate is `export/mm6_figc_astra.glb`. The plate angle still follows the upper arm in
the current chest frame. See `scripts/capture.py`, `scripts/fit_chop.py`, `scripts/steel.py` and `scripts/ease_mail.py`.
The new master has 104 bones, all 58 required names, ten clips and 11,998 triangles at LOD0.

`work/figc_astra.blend` contains FighterChain, the Astra armature and eight packed maps.
It opens in bind with both hands closed. Select Astra and choose an action in the Action Editor.
Set the scene end to the action duration in frames at 30 fps. The axe and shield stay separate.
Use the paired material slots `figc_a` and `figc_head_a` for the Fighter, or switch both suffixes
to `b` or `c` for the Soldier or Veteran. The unpainted Stage 8 rig is `work/s8/rig.blend`.
Blender coordinates are in metres, Z up, facing −Y. His left is +X.
The scripts construct the surface in millimetres. Edit those sources and rebuild to change the model.

## Replay

From the existing checkout run the following command. The default rebuild reads the prior geometry, skin and motion
from `work/s7/`, the original rig and motion from `work/`, the existing paint in `textures/` and the
donor from `assets_source/worlds/mm9/models/mm9_dwarf.glb` in the repository. Keep the prior
masters and the local snapshot of the installed fighter in `work/s7/` for comparison.
The fit writes into `work/s8/`. The rest of the run rebuilds the packed master,
GLB, checks, viewer and inspection sheets.
Keep the existing `work/clay.so` for the silhouette renders and Eigen headers for the clearance check.

```bash
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_figc_astra/scripts/rebuild.sh
```

Use Blender 5.3.1, the repository's heavy-job wrapper, NumPy, SciPy, Pillow, PyYAML, DejaVu Sans,
ImageMagick, Node, Chrome and the existing Python environments in `../claude_shared/gltf_venv` and
`../lod_repair_claude/venv`. The fitted mesh and collision arrays in `work/`, including `pairs.so`,
are replay inputs. To compile the triangle test on another host use
`g++ -O3 -fPIC -shared /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_figc_astra/scripts/pairs.cpp -o /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_figc_astra/work/pairs.so`.

Append one target to the command to run a single part of the chain.

| Target | Work |
|---|---|
| `shirt` | Fit the axe arm with `fit_chop.py`, retarget Attack, fit mail and plates, check motion, stretch, lining and distances, build master |
| `master` | Rebuild the packed master and perform the Blender BVH cross-check from the fitted shirt |
| `inspect` | Check silhouettes, measure the export, render the comparison strips, swing curve and paired camera views |
| `measure` | Measure gaits, swing, wrists, plate rigidity, sync and sleeve distances on the candidate |
| `photos` | Installed and new player views at six times in Attack |
| `stage4` | Update Attack on the archived ladder, check winding, validate and build the viewer |
| `validate` | Sleeve-to-chest walks on all eight meshes, changed vertices, then `gate4.py` with rigid fits, Blender reimport and `gait_gate.py` |
| `viewer` | Colour and shadow previews, browser checks, captures and switch sheet |

The old `paint`, `studio`, `stage3`, `geometry`, `motion`, `rig`, `bound`, `atlas` and `freeze` targets are for authoring.
They can overwrite approved inputs. The Stage 4 gate checks the saved hashes in `work/frozen.json`.
Keep the S3 comparison renders and textures in `work/s3/` and the archived master at `work/figc_s3.blend`.
Keep `work/s4/` for the earlier game-light reference. `work/s4b/` holds the former 4b baseline. Its textures,
filtered far maps, master, studio views and export are inputs for 4c. Keep both sets of game captures in `review/ingame/`.

## Runtime and review

- `candidate.py --paint` emits the fitted half-frame transforms and original inverse binds, splitting vertices
  at UV or normal changes. `export.py` embeds the two material sets. `build_motion.sh` updates animation data
  from that file on the archived Stage 6 export and its pre-bake variant. It checks every unchanged
  accessor and image and runs far-only verification before publishing the local GLB.
  `work/final/mm6_figc_astra/` holds the original 25% and 20% bake. The archived Stage 6
  `build_runtime.sh` describes its construction.
- `balance.py` projects material IDs through the far bake, filters steel and mail on the body and head in linear
  light and checks the region means. `publish_review.py` audits the new far levels and checks that
  only the far levels changed during that step. The geometry identity check in `identity.py` is specific to 4c.
- `gate4.py` uses copies of the three rows in memory. It checks the actual offsets and runs the ground
  rules a second time at zero offset, since the house audit exempts nonzero offsets. No change to bindings.
- The [viewer](review/viewer/index.html) needs HTTP from the checkout root so it can resolve the shared Three.js
  files and native sprites. For interactive review, serve the repository on loopback with
  `python3 -m http.server 8912 --bind 127.0.0.1 --directory /home/pjasicek/github/OpenYAMM`
  and open `http://127.0.0.1:8912/level_generation/creatures/mm6_figc_astra/review/viewer/`. Stop it with Ctrl+C.
  Automated checks use an ephemeral port. The viewer bakes the region ramps into preview copies of the actor
  and both props. The original props in `work/` stay byte-identical to their source files.

## Frozen paint inputs

- The two `work/*_uv.npz` files, `work/bound.npz` and `work/uv.blend` are authoritative.
  Keep `work/bake.blend`, the two AO maps and the original `review/s3/*_before.json` density readings.
- Keep `work/body.glb`, `work/head.glb`, `requests/`, `meshy/` and the job records in
  `creature_3d_progress.json`. These static files and the two painted probe files are for texture
  measurements only. The rig and its animation clips stayed local.
- Append `paint` to regenerate the body from cached returns and AO. `finish.sh` grades the colour.
  `shoulder.py` restricts the result to the two plates and regenerates the gutters. `materials.py` packs the maps, reopens the master, and
  compares its animation against the Stage 2b coordinates. `maps_check.py` validates the receipts,
  masks and material maps. `far_mail.py` checks area averaging at two scales without writing LODs.
- `lit.py` attaches the real props at frame zero. `compare.py` pairs the two packed masters.
  `predict.py` projects the steel onto the lead’s camera using Stage 4 and 4b game captures for calibration.
  It also checks dark wear in millimetres on both plates.

## Skeleton and motion

- `bind.py` assigns weights and joins the solved hand poses to the source wrist loops. Preserve the
  vertex order, including both sleeve and leg ranges. It checks the grip frames against all vertices
  of both prop copies. Their units are millimetres in the measurements and metres in the blend.
- `source_motion.py` records joint targets from the archived actor. `poses.py` contains the bend checks.
  `motion.py` solves the feet, spine, sleeves, cloth, equipped hands and release. It writes the posed
  arrays used in the two independent contact checks. Each sample represents half a 30 fps frame.
- `rig.py` bakes local transforms and checks the actual Blender deformation. `contacts.py` uses that
  skin and both prop meshes. The old gait fixture remains in `work/candidate.glb`.
  `preview_gate.py` compares angular motion at 48 Hz and checks the interpolated equipped pose.
  `strips.py` renders the sheets and turntable with the full approved props. The isolated joint-bend
  study hides the sword and external props for visibility.

## What to preserve

- `references_hd/MASTERS_READY` gives the lead's precedence rules. The 10 full-size files are checked against
  `references_hd/SHA256SUMS`. The source sprite directories are `../mm6_figc/native/` and
  `../mm6_figc/native_variants/`. The standing rows in DSFT give palettes 212, 211 and 210. The A/B/C
  cloth splits are ochre/red, light/deep red and orange/purple. Keep dull steel constant. The serpent
  and mail links are in the shared paint.
- `scripts/inputs.py` samples the archived Standing through the shared glTF pose reader. The three
  archived source hashes in `work/before_install/SHA256SUMS` agree with the source files at handoff.
  `work/inputs.json` lists all 58 joints, parents, bind and Standing positions, ten clip lengths,
  prop axes and joint transforms. The matrices labelled glTF stay in glTF axes and metres. For all
  other measurements the position conversion is (x, −z, y) × 1000.
- The installed fighter, guard and peasant surfaces in `work/reference.npz` are temporary lineup inputs.
  No reference actor geometry goes into the generated fighter. The two unchanged props in `work/`
  are the approved sources. In their Blender frames the axe handle is centred on +Z with radius
  11.500 mm. The fitted shield axis is (−0.45436, −0.43543, 0.77715) through (−0.025, 0.090, 0) mm,
  with radii from 11.039 to 11.472 mm. Keep Axe under the right hand and Shield under the left.
- `mesh.py`, `face.py`, `head.py`, `arms.py`, `legs.py` and `body.py` build labelled surfaces.
  `check.py` audits the resulting mesh. `work/mesh.json` includes the picked vertex IDs and positions.
  `scripts/cameras.py` holds each orthographic camera and the hand-picked source pixels.
- `scripts/study.py` and `grip.py` use a disposable armature after the file is saved. The local frames
  and prop points in `work/Axe.npz` and `work/Shield.npz` are the trial placements. The rig retains the flexed shapes in bind.
  Individual finger joints release both props during Death.
