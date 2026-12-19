# Warlock · stage 6 workshop

The current pair is in `export/`. See `review/STAGE6_REPORT.md` and `review/s6/`.
The installed Stage 5 pair is backed up in `work/stage5/`. The earlier instructions below are historical.

Keep the existing bind, pose caches, LOD1 and paint. The final `cuts2.npz`, `cuts3.npz`, `head2.npz`
and `head3.npz` in `work/` also have copies in `work/stage6/`. Running `scripts/reduce5.py` starts
a new reduction search and overwrites trial data. To rebuild with the selected triangles, use
`scripts/reproject5.sh` directly. It resamples LOD0, packs the far textures, writes both exports
and checks grip, crown, regional means and texture lookups.

Check all cuts in background Blender with `scripts/contacts5.py --` and `scripts/through.py --`.
Run `compare6.py full`, `faces5.py`, `motion_faces6.py`, `mips6.py`, `freeze5.py` and `plates6.py`
from `scripts/` with Python. Use `work/gait6.sh` for gait and winding and `scripts/publish4.sh`
for the local viewer and switch test. Use `tools/heavy.sh` with 16 GB for Blender and 4 GB for
Python. The shell scripts already wrap their jobs.

# Warlock · stage 5 workshop

The current pair is in `export/`. See `review/STAGE5_REPORT.md` and `review/s5/`.
The previous exports, cuts, scripts, textures and packed source are in `work/s4/`.
The Stage 4 reduction instructions below are historical.

Use the existing bind, pose caches and wand cuts. Build `scripts/collapse.cpp` into `work/collapse.so`
with `g++ -I/usr/include/eigen3 -mfma -O3 -fPIC -shared` and run `scripts/reduce5.py 1 3 2 1`.
For paint, run `ramps.py`, `pigment.py`, then pack with `materials.py` in Blender.
`reproject5.sh` builds both exports and checks texture sampling, faces, means and grip.
Recheck with `check3.sh`, Blender's `contacts5.py` and `through.py`, `gate4.py`, `contract4.sh`
and `freeze5.py`. Use `plates5.py` and `publish4.sh` for review. Run heavy jobs through
`tools/heavy.sh` with 16 GB for Blender and 4 GB for Python.

# Warlock · stage 4 workshop

The current packed Blender source is `work/m426_astra_painted.blend`. The candidates in `export/` are a pair.
The actor owns the moving attachment frame and sockets. The wand file owns the rigid geometry and uses
the same origin at the grip. The source stays 1.77 m tall. Both exports include the 0.972 runtime fit.
The report and proposed bindings are in `review/STAGE4_REPORT.md` and `review/ACTORS_ROWS.yml`.

Use `review/viewer/index.html` through the repository HTTP root. Its shared modules and references
need the repository directory structure. The port in `review/viewer_check.json` belonged to the
temporary check. To recheck the published viewer without rebuilding the models, run

```bash
/home/pjasicek/github/OpenYAMM/tools/heavy.sh 4 python3 /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m426_astra/scripts/check_review.py
```

## Rebuilding the candidate

The current scripts use the preserved stage 3 input in `review/before_4/`, the original paint returns,
the pose caches in `work/` and the installed comparison snapshots in `work/before_install/`.
Keep the source backups in `work/s3_scripts/`. The stage 2b workshop below is historical.

1. `shape4.py` applies the crown change once from the archived surface, checks weights and updates the frozen
   UV vertex positions. `stage4a.sh` rebuilds the preview and clips, checks wrists, contacts, cloth and grip,
   then rebuilds the Blender sources. `bind.py` owns the head pivot and `motion.py` owns the heel and knee changes.
2. For a paint rebuild use `prepare.py head body`, `ramps.py`, `pigment.py` and `wand_paint.py` on the saved
   returns. `materials.py` packs the result in Blender and `check3.sh` reruns the texture checks.
   `plates3.py` produces the portrait, comparison, tier, standing, detail and action sheets.
   `close4.py` refreshes ear and trim crops. `strips.py all` refreshes the motion comparisons.
3. Run `reduce4.py` with the sibling `lod_repair_claude/venv/bin/python`. Then run `grasp4.py` with
   system Python to replace all three fist cuts directly from the bind, checking the cylinder at each collapse.
   Run `export4.py` last to build both GLBs from those cuts. For a body paint iteration with cuts already
   present, `finalpaint.sh` includes the export, packing and texture checks.
4. `contract4.sh` runs the feet, pose, wrist, gait and winding checks. `lead4.sh` runs the original cleric
   wrist checker through a joint name copy. `look4.sh` runs the shared head check. `through.py` checks the
   reduced garments in Blender. `verify4.sh` reads back the files, generates the rows and comparison,
   measures means and renders the switches. `sheets4.py ground compare proportion`, `edge4.py` and
   `stroke4.py` make the other stage 4 comparisons. `final4.py` checks the grip, crown, UVs and vertex
   correspondence and collects the detail pictures. `publish4.sh` rebuilds the local viewer and tests it.

All these scripts live in `scripts/`. Use the repository heavy wrapper with 4 GB for Python and 16 GB for
headless Blender, factory startup and four threads. Use `work/` as TMPDIR. No new texture requests,
asset installation or game configuration changes are part of this stage.

# Warlock · stage 2b workshop

The untextured preview is `work/m426_astra_preview.glb`. The Blender import for posing and inspecting
the 30 fps clips is `work/m426_astra_rig.blend`. The editable neutral surface is `work/m426_astra.blend`.
The previous master and review images are in `review/before_2/`, with its matching sources in
`work/s1b_scripts/`. Keep these two directories. Rebuilding the shape starts with the preserved mesh and
the section indices for that exact version. The stage 2 archive is `review/before_2b/`, with its scripts in `work/s2_scripts/`.
All validation and renders stay inside this project.

Run the commands below in order. The first is only necessary for a surface change.

```bash
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m426_astra/scripts/rebuild.sh sculpt
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m426_astra/scripts/review2.sh
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m426_astra/scripts/audit.sh
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m426_astra/scripts/look.sh
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m426_astra/scripts/finish2b.sh
```

- `shape2.py` opens the 1b master, reforms the seven requested areas and generates the new wand.
  Use `sculpt` to avoid rerunning historical stage 1b pose trials with the new hem.
- `donor.py` reads the four MM9 actors with the shared GLB sampler. `bind.py` defines measured pivots and
  weights on the sculpt. `motion.py` maps reference phase and movement to the bind and solves limb reach.
  `drape.py` moves the gown panels, lining, train and hair, and bounds the half-key sole interpolation error.
  `relax.py` adjusts the knee panels while holding a clearance margin against nearby leg samples.
- `preview.py` builds both GLBs. It converts world transforms to parent-relative channels and reopens the
  files to check inverse binds, clip lengths and loop closure. The pose caches in `work/*.npz` come from this readback.
- `contact2.py` runs the triangle checks. `strips.py` generates `review/s2b/` from those samples.
  Pass `sheets` to `review2.sh` to reuse the current cache. `audit.sh` runs the adapted cleric wrist gate,
  exports a Blender inspection copy and runs strength, foot, range, aim and gameplay gait checks.
  `look.sh` takes any subset of the clip names or checks all nine. It uses the shared head-turn script.
  For Dead it rotates the complete scene in a temporary GLB to bring the face into the fixed camera view.
- `finish2b.sh` runs the lead probe, cloth and grip checks, floor visibility tests and before/after renders.
  See `review/STAGE2B_REPORT.md` for the evaluation. The stage stops before UVs and texturing.

## Editing the source

Open `work/m426_astra.blend`. The neutral, metre-scale object is `M426`. Unhide `Staff` under
`Wand • local frame` to inspect the separate weapon. Its grip is at the origin and local +Z points to
the crystal, corresponding to glTF +Y. The neutral grey material slots identify surfaces for inspection.
The mesh has custom split normals. Edits to the saved file alone will disappear on replay.

- `stage1.py` records the original scene construction. The section controls and surface dimensions in the scripts are in mm.
  `portrait.py`, `sculpt.py`, `arms.py` and the mesh utilities adapt the MM6 women's construction scripts.
  `crown.py` changes the face fit, builds the part and opens the scalp into a closed long fall.
  `body.py` builds from the neck and shared armholes through the gown, then the separate legs,
  returned cloak and jewellery. `wand.py` builds the turned shaft, cup, two wings and stone.
- `mesh.py` and `fairing.py` constrain smooth regions on the actual Blender triangulation.
  `check.py` checks connected components, volumes, parity, winding and independent finger branches.
- `trials.py` writes temporary section controls, including the hand study adapted from the cleric in
  `grip.py`. `evaluate.py` reopens the file, checks both objects against the sampled vertices and triangles,
  evaluates Blender armature modifiers, tests contacts with Blender's BVH and discards the armatures.
  The trial controls are independent of any runtime skeleton. `work/sections.json` indexes the hand,
  hair, cloak and garment rows on this exact build.
- `review.py` and `clay.cpp` rasterize Blender loop triangles with a soft key and fill.
  `landmarks.py` contains HD pixel picks and rear contour probes. `studies.py` renders the pose checks.
  `company.py` reads the installed source GLBs at Standing time zero using the shared LOD0 sampler.
  `studies_1b.py` lays out the extra hair and costume comparisons. `profile_fit.py` sections the fall and
  measures the rear masks and profile curves. `gate.py` validates the review against the master and writes `review/gate.json`.
- See `review/STAGE1B_REPORT.md` for the earlier results and remaining visual risks. The previous
  shape, pictures and measurements are in `review/before_1b/`. Its scripts are in `work/s1_scripts/`.
  The lead’s input sheets, donor comparisons and runtime backups remain separate.
