# M406 · Astra · 2026-12-19

Stage 6 is ready for lead review. The [shoulder report](review/STAGE6_REPORT.md) covers the new
skin weights, the raised arms and the private fight. The installed Stage 5b source is frozen at
`work/s5b/attack.glb`. Its [Attack report](review/STAGE5B_REPORT.md) covers the sword arm and balance.
The [Stage 5 reduction](review/STAGE5_REPORT.md) is frozen at `work/s5/reviewed.glb` with 10,560 triangles.
The [eye report](review/STAGE4C_REPORT.md) compares the private
candidate with the installed stage 4b. See [the stage 4b report](review/STAGE4B_REPORT.md) for the
revised steel, brass, in-game comparisons and fixed greave crop limitation. The lead owns installation.
See [Stage 4](review/STAGE4_REPORT.md) for the hem,
paint, measurements, trial meshes and limitations. The [stage 2b attack](review/STAGE2B_REPORT.md)
and [stage 3 layouts](review/STAGE3_REPORT.md) remain the inputs. The other nine clips and original
frozen UV coordinates are unchanged.

Use `export/mm7_m406_astra.glb` with the original MM7 sword. The [viewer](review/viewer/index.html)
uses a separate sword on the joint at each level. Serve the repository or the creatures folder over
HTTP so the local Three.js import map resolves. The viewer has twelve colour and four shadow choices.

Open `work/s6/m406.blend` for the shoulders, `work/s5b/m406.blend` for the installed Attack,
`work/s5/m406.blend` for the accepted reduction
or `work/s4c/m406.blend` for the full input. The two slots default to `m406_a` and
`m406_head_a`. Switch the body slot to `m406_b` or `m406_c` to see the other tiers. Head materials
are identical. Choose one of the ten saved actions on `Astra` in the Action Editor. The scene opens
at bind. The unchanged separate sword follows `Sword` in the motion review renders.

Keep `work/m406_astra.blend` (construction), `work/stage2.blend` (rig), `work/bound.npz` (bind
triangles and weights), `work/uv.blend` (frozen layout), `work/{body,head}_uv.npz`, the static uploads
and the Meshy returns. `work/candidate.glb` is the bare motion probe. The static GLBs in `work`
are UV diagnostics. The installed model, binding and sword are untouched.

## Replay

Run `bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m406_astra/scripts/rebuild.sh stage6`
for the offline shoulder fit, checks, packed scene, comparisons and viewer. Keep the 5b export and
scene, Stage 5 mesh data, Stage 4 samples and reduced faces, original sword, and compiled clay and
contact helpers. The export guard accepts only Stage 5b or the identical replay. The first command
below needs a fresh run name. The second uses the saved review run. Check frame indices on a new tour.

```bash
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m406_astra/review/inputs/test_candidate.sh RUN /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m406_astra/export/mm7_m406_astra.glb s6
python3 -B /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m406_astra/scripts/game5b.py s6cuff_fight 455,234,1200,575 40,41,42 fight_2x.png s6
```

### Previous stages

Run `bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m406_astra/scripts/rebuild.sh stage5b`
to replay the Attack fit, export, packed scene, checks, sheets and viewer. Keep the frozen Stage 5 file,
reduction data, packed scene, original rig and motion samples, local clansoldier donor, original sword
and compiled triangle and clay helpers. The export guard accepts the Stage 5 file or the identical replay.
For a private fight, replace `RUN` with a fresh name. The second command reproduces the saved
crop sheet. Inspect new captures before choosing indices for a different run.

```bash
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m406_astra/review/inputs/test_candidate.sh RUN /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m406_astra/export/mm7_m406_astra.glb s5b
python3 -B /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m406_astra/scripts/game5b.py s5bcut_fight 455,85,945,752 33,45,50 fight_2x.png
```

Run `bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m406_astra/scripts/rebuild.sh stage5`
to replay this reduction offline. Keep the packed 4c master, `work/s4c/reviewed.glb`, stage 4 poses, the
4b and 4c maps and the original sword. The separate private tour command is
`bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m406_astra/review/inputs/test_candidate.sh NEW_RUN /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m406_astra/export/mm7_m406_astra.glb s5`.
Use a fresh run name. Run `scripts/game5.py NEW_RUN` for the comparison crops against the saved installed tours.
The default rebuild without a stage argument replays construction through stage 4c.
Use `stage4c` to replay the eyes, far averages, GLB, packed master, reimport and viewer. Keep
`work/s4b/reviewed.glb`, the stage 4b receipt and the matching stage 4b maps at all resolutions.
`eyes4c.py` measures each cap in bind space and restricts changes to the lid outlines plus three
texels. The two head images and their LOD2 and LOD3 versions are the only six substitutions.

Use `stage4b` for the earlier metal pass. Keep `work/s4/reviewed.glb`, the stage 4 receipt, the frozen
cuts in `work/s4` and the stage 4 maps. The export checks the original file hash before replacing
just the nine embedded PNGs. The older `stage4` option replays the hem, paint, cuts, export, sheets,
checks and viewer from stage 3 and leaves the earlier version in export. Use `stage2b` for the
model, rig, checks and attack pictures or `stage3` for paint from the frozen files. Use `review`
for validation and review sheets from existing textures. Keep the prior surfaces under `work/s1`
and `work/s2` intact. The approved stage 2 body outside the lower face comes from `work/s2/surface.npz`.
Neither atlas generation nor paid submissions are part of a replay. `atlas.py` and the neutral
`static.py` pass are one-time steps before freeze. Keep the UV cuts unchanged after painting.

For a new private game series use a fresh name in place of `RUN` in the following command.

```bash
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m406_astra/review/inputs/test_candidate.sh RUN /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m406_astra/export/mm7_m406_astra.glb s4c
python3 -B /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m406_astra/scripts/measure4c.py RUN
python3 -B /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m406_astra/scripts/receipt4.py RUN s4c
```

The desktop cook and binding live under `output/mm7_m406_candidate/`. It shares unchanged assets
through hard links. Only replace candidate files atomically. The script checks installed file hashes.
The stage 4c run is `s4ceyes`. Keep the `s4bfinal` shots and `s4bportrait` (installed 404 alone at
`--size 0.62 --clear`) for comparison. Check the [sample boxes](review/s4c/samples.png) after a new
run because the look camera runs in real time. Match the eye positions during Fidget before
interpreting the readings. Stage 4b used `s4b` as the last tour argument and `measure4b.py report RUN` for
the armour samples. Its HUD-free baselines are `before_clear` and `s4_clear` in `review/ingame`.

Blender 5.3.1 runs headlessly under `tools/heavy.sh 16`. The review renderer uses a local C++20
rasterizer, NumPy, SciPy, Pillow and the evaluated Blender corner normals. Keep the original
`work/before_install` inputs. The lineup reads the two neighbouring Astra GLBs and the small peasant
comparison reads his stage 4d head strip. The body and sword hashes must agree with the source files.

- `inputs.py` reads Standing at zero and the local Sword transform. The installed dome measurement excludes
  the narrow spike within 21 mm of its axis. The new dome measurement uses the upper edge of the steel gores.
  Distances in scripts and JSON are millimetres unless otherwise marked. The blend uses metres and faces −Y.
- `stage1.py` builds the head first, then the continuous body. The portrait started from the Astra male
  face loops. The eye, jaw, nose, beard, helmet and coif are fitted to 06–10. Neither old M406 body supplied
  vertices. The leg and arm loops, digital plates, tabard panels and coif boundaries are indexed in
  `work/sections.json`. Indices change on rebuild after topology edits.
- `work/mesh.json` holds triangle counts by material, shell checks and the landmark vertex IDs.
  `work/views.json` holds every pick in original pixels. Cameras use one uniform scale, a rigid rotation
  and translation per master. The profile picks reflect the lead's mirrored 08. The head crop stops at
  the coif binding. Body overlays include all of the A-pose. Solid tints label regions. The flat review and the textile mask use
  the same three diagonal bands. Tier IDs checked in both data and GLB are green 70, blue 74 and red 409.
- `trials.py` and `fit.py` set section transforms and local correctives. `probe.py` reopens the saved blend,
  tests the armature and discards it. See `work/probes.json` and `work/measure.json`. The two sides of the
  wrist share the bend in the low cut. The brow, face, beard and helmet move together. The coif edge stays
  on the yoke while the return under the chin follows the head. Looking down uses 30 mm of lift.
  Those offsets apply only to the A-pose trials. The rigged look test uses the actual game rotations.
- `skin.py` fits the donor rest axes, grip and weights. `donors.py` reads the MM9 actions.
  `motion.py` reconstructs world transforms, foot plants, grip and panel motion. `rig.py` bakes each
  action, checks the evaluated surface at half frames, saves it and checks the reopened file.
- `candidate.py` writes the GLB for the shared probes. `audit.py actual` checks triangle contacts.
  `verify.py` measures both linings on each leg, rigid sections, the weapon frame, floor and attack.
  `gates.sh` runs the external checks. `windup.py` checks the wrist, elbow, peak, blade and follow-through.
  `chop.py` compares the accepted torso and new sword arm to the previous motion. `encode.sh` counts
  decoded frames after encoding. The rig and candidate writer follow the MM6 guard scripts. The wrist
  and foot probes use the MM6 cleric and MM7 m426 scripts.
- `freeze.py` rejects any mismatch in positions, assignments or weights before attaching the two
  layouts. `paint.py` validates the downloaded files and triangle UVs, then grades the Meshy returns.
  `mail.py` fits the guard's riveted links in bind coordinates. `tier_ramps.py` fits the MM7 palette
  ramps. `paint_check.py` tests the mask against the panels and chevrons, verifies the maps and
  measures the face detail against the raw paint. `swatch.py` uses the shared linear tier calculation
  with studio lights. `materials.py` reopens the packed master and checks every half frame.
- Meshy receipts are in `creature_3d_progress.json`. Two 10-credit jobs succeeded, 20 of 60 spent.
  The claim was released. Preserve `requests/` and `meshy/`. No further generation is required.
- The lead's proposed binding values remain scale 119, impact 0.75 s, look yaw 45° and pitch +25°/−18°,
  and walk, run, sprint strides 1.70, 2.08 and 2.71 m. The run slot uses Jog.
- `hem4.py` edits only the 76 paired edge vertices. `finish4.py` grades the stage 3 maps.
  `base4.sh` builds the packed Blender master and level zero. `cut4.py` tests collapses on moving
  surfaces. The close cut locks the centre seam and pupils. `maps4.py` combines the head and body,
  fits the glove to the coarse sword and averages the far maps. `means4.py` fits UVs and tests colour.
- `sweep4.py` checks the three chosen body and sword pairs. `runtime4.py` adds the meshes, material
  variants and shadows, checks clip times and runs the floor audit. `validate4.sh` runs the external
  checks. The review sheets use the evaluated Blender action samples and the actual sword meshes.
