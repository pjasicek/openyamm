# M372 · Astra · 19 December 2026

The stage 6 candidate is in `export/mm7_m372_astra.glb`. See `review/STAGE6_REPORT.md` for the
four outline comparisons, wrist checks and remaining visual differences. The installed model was left alone.
The two stage 3 retextures cost 20 credits in total. Stage 4 used the saved paint.

Open `work/uv.blend` for the corrected rest mesh, both frozen UV sets and eight editable actions.
It is upright on Z, faces −Y and uses metres. The separate `textures/` folder holds the two paint sets,
RGBA masks and `m372_ramps.json`. The stage 3 comparison copies of the clay GLB and textures are in
`work/s4/stage3/`. The unmodified downloads remain in `work/meshy_raw/`.

## Lead review follow-up

The stage 6 correction permits p90 stretch up to 3.0 per bell on the frozen UVs. Both pass.
`bell6.py` starts with the 4B surface and actions saved in `work/s5/orig/`. It changes the 312 bell
weights and arm tracks. The old model for outline comparison is in `work/s6/backup/mm7_m372.glb`.
`outline6.py` compares the skinned arm masks in the sleeve cameras. The requested pictures and
wrist and paint results are in `review/s6/`. Motion gates use `review/s2/` and the export audits
use `review/s4/`.

## Reproduction

Run `bash scripts/rebuild.sh stage6` from this project for the offline replay. It checks the hashes
of the frozen UVs, source paint and ramps, restores the archived rest mesh, fits the cloth and runs
the export, audits and viewer check. Earlier stages are historical and can overwrite the candidate.

- `paint.py body head` lifts skin by 1.18 before gutter fill. `dyes.py` estimates cheek luma from the
  first candidate's game measurements and the change in the projected cheek. The previous candidate
  and its review data are in `work/s4b/cand1/`. The source rig, actions, UVs and dye ramps are unchanged.
- `reduce4.py` cuts each level from the same labelled triangles, using the sibling LOD repair environment.
  `bake4.py` transfers the maps by surface region, including a separate frontal projection for the face.
  `export4.py` retains the clay rig and animation data and embeds the colour and shadow levels.
- `means4.py`, `reimport4.py`, the shared gait gate, `contract4.py` and `lining4.py` check the result.
  The proposal uses the measured strides and current descriptors. `sheets4.py` renders the exported levels.
- `viewer4.py` bakes the six looks for Three.js. Serve the repository root over HTTP for the relative
  module imports in `review/viewer/index.html`. `check_viewer4.py` does this on a temporary loopback
  port and runs the shared browser check. The look sheet uses the viewer's AA copy of LOD0.

### Earlier stages

Run `bash scripts/rebuild.sh stage3` for an offline replay from the corrected rig and saved downloads.
It verifies the UV hashes and upload geometry and never calls Meshy. `review/s3/freeze.json` is the
original receipt. Only the two UV archives stay frozen. Use their `which` and `uv` arrays with the
current `work/surface.npz` and `work/motion.npz` for positions and weights. The sleeves in the archives
predate the correction. `work/s3/orig/` preserves the old rig, surface, requests and masks for comparison.
The corrected upload meshes came from `atlas.py` in frozen mode. `freeze.py` saved and reopened the rig.

- `paint.py` verifies each downloaded file against its receipt, reads `work/meshy_raw/`, grades the
  sampled paint and calls the shared gutter fill last on each map. `texels.py` samples the corrected
  triangles on the frozen charts. Keep all four mask channels, including alpha for the bead rows.
- `ramps.py` samples the six ACT palettes. `dyes.py` adapts each ramp to the paint, applies it in
  linear RGB for review and compares the six projected looks with the lead's targets.
  `grain.py` checks the actual texel detail. `paint_view.py`, `colour_sheets.py` and `regions.py`
  generate the pictures. `proof.py` makes a disposable AA Standing clip for the house checks.

In a fresh working copy, `bash scripts/rebuild.sh` runs the chain through stage 2. The optional `raw` and `smooth` stops are for
construction work. With the finished sculpt and stage 1 arrays in place, `scripts/rebuild.sh stage2`
starts at motion capture. It needs Blender 5.3.1, g++, FFmpeg, Python with NumPy, SciPy and Pillow,
the masters, native data, MM9 sources, comparison snapshot and the sibling projects. I exercised the
steps in batches. The scripts keep all products inside this project.

- `capture.py` samples the donors in world space. `bind.py`, `motion.py` and `drape.py` work in mm.
  `work/motion.npz` holds the parent table, rest heads and tails, weights and solved action tracks.
  `rig.py` bakes and reopens the Blender actions. `candidate.py` writes the same tracks in glTF axes.
- `gate2.py` samples the export and stores contact counts and limb measurements. Full crossing witnesses
  are in `work/*_contacts.json` as pairs of sample index and triangle-pair count. `strength.py` and
  `wrists.py` adapt the pmn2 and cleric checks to FHP. `plates.py` reads the GLB for all stage 2 views.

- `portrait.py` uses pfem's accepted `work/bound.npz` and landmark indices. `sleeves.py` uses the
  druidess's hand topology and finger rings. Rebuilding depends on those two donors retaining their
  vertex orders. The gown, sleeve bells, shoes, hair, veil and jewellery are built here.
- `stage1.py` builds the mesh. `smooth.py` and `fairing.py` adjust actual triangle angles.
  `finish.py` seats the beads and seams and refines the cheek planes. `work/surface.npz` holds
  the final mesh in mm with part labels and corner normals. `work/sections.json` maps the loops.
- `studio.py` produces the ten Cycles clays. `review.py` and `clay.cpp` handle camera registration,
  silhouette masks and review sheets. `landmarks.py` records master picks, projections and errors.
  `company.py` reads Standing at time zero from each comparison GLB. The close sheet uses one grey
  per actor, at M372's eye level and an estimated 125 mm below the comparison crowns.
- `trials.py` creates a disposable armature and evaluates static poses. It fits the inside and outside
  of each bell around the elbow and wrist, levels the standing soles and relaxes the cowl lining after
  the head turn. The head moves up and forward at downward pitch. The arrays are clearance studies.
  No pose keys or rig data are carried into the Blender master.

## Colour evidence

Median RGB samples from sa0 indices with the six native ACT palettes. Cross-checks against
`review/inputs/native_tiers.png` and sample positions are in `scripts/check.py`.

| Look | Palette | Gown | Veil | Cuff lining | Hair | Necklace dark | Necklace light |
|---|---|---|---|---|---|---|---|
| aa | 373 | 31 77 26 | 143 167 143 | 149 174 148 | 131 84 86 | 21 40 19 | 116 141 114 |
| ab | 374 | 37 56 97 | 148 155 177 | 153 162 184 | 198 153 116 | 24 32 49 | 120 128 152 |
| ac | 375 | 148 55 38 | 202 161 148 | 212 165 154 | 96 69 70 | 72 31 24 | 180 130 120 |
| ba | 376 | 31 77 26 | 143 167 143 | 149 174 148 | 198 153 116 | 21 40 19 | 116 141 114 |
| bb | 377 | 37 56 97 | 148 155 177 | 153 162 184 | 131 84 86 | 24 32 49 | 120 128 152 |
| bc | 378 | 148 55 38 | 202 161 148 | 212 165 154 | 198 154 117 | 72 31 24 | 180 130 120 |

The native necklace changes even in shadow. Following the brief's conditional rule, reserve a fourth
region for both dark bead rows. Keep the gold spacers, stone, skin, eyes, brows, lips and shoes fixed.
The veil and the inner cuffs share a region. The mask preview and native ramps are in `review/s3/`.
