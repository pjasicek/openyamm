# Astra · MM6 nobleman · 2026-12-18

## Offline rebuild through stage 3

```bash
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_nobl_astra/scripts/rebuild.sh
```

This re-creates the three editable Blender 5.3.1 files, disposable trials and review evidence in this folder.
The approved takes in `work/before_3/`, original UV layouts, baked occlusion, Meshy returns and receipts
are local inputs. The rebuild never submits a job. Run only the paint and review pass with
`bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_nobl_astra/scripts/stage3.sh`.

It needs the repository's original references and source characters, system Python with NumPy, SciPy and Pillow, FFmpeg and ffprobe,
g++, DejaVu Sans and the Blender snap. The script runs Blender headlessly through the 16 GB wrapper and other
jobs through the 4 GB wrapper. All ten HD files matched `references_hd/SHA256SUMS`.

## Construction

- The modelling functions use millimetres and Blender stores metres. The body faces −Y. I adapted the Astra
  cleric's eye, lip and hand loops, the fighter's surface fitting and the shared clay review approach.
  The installed swordsman supplies measurements and the comparison pose only.
- `head.py` joins the face directly to the combed hair. Both 24-sided irises meet the lid margin.
  The moustache is a separate closed volume. `body.py` and `arms.py` share the armhole vertices.
  The two belts are raised bands in the waist surface, with zero stand-off. Their fittings are separate.
  `cloth.py` builds the panel, lining, folded cape, mantle, round cord, collar, clasp and sheath.
  `finish.py` shapes the corner normals. The clay source files use untextured grey materials for inspection.
- `sword.py` keeps local +Y from the socket to the point and +X across the edges. The seven measured
  sections, guard width and tip are checked separately from the body budget.
- The active scale stays 109.874099. No actor, asset package or binding changes belong to stage 1.

## Evidence

- `stage1.py` and `sword.py` reopen the files. `check.py` counts bad edges, vertices, winding, triangle
  defects and intersections between triangles with disjoint vertex sets. Hidden means a polygon centre
  inside another closed shell by majority vote of three ray directions. It excludes ordinary occlusion,
  such as the back beneath the cape. The smooth limit applies within face skin, neck, scalp hair and
  smooth cloth panels. The eye, lip and brow details, moustache, cord, turned edges, leather and metal
  have separate boundaries. The gate recounts every internal face, neck and hair edge on the saved triangles.
- `trial.py` reopens the A-pose, adds temporary section controls and evaluates Blender's armature modifier.
  No controls or actions are saved. The grip uses the rebuilt sword including guard and pommel. Digit
  lengths follow ring centres. Ratios use the pman project's male means from Hsiao et al., *Hand
  Anthropometry of U.S. Firefighters*, table 2. Grip clearances are bidirectional vertex-to-triangle
  samples. Lateral gaps compare the four fingers at five cross-sections.
- `photos.py` projects saved vertices and corner normals with 2× supersampling. `gate.py` measures alpha
  above 127 at the original resolution before reducing the review copies. Each body camera uses one
  uniform scale and translation. View 04 includes a small framing offset. Shoulder error is the largest
  symmetric distance between external outlines at heights 1.30–1.46 m, divided by image body height.
- Head IoU uses the common crown-to-chin band, including the hair. The full bust is also measured and
  shown. The longer mantle follows 01 per `MASTERS_READY`. The two crops disagree below the chin.
  `landmarks.py` records master pixels and projects corresponding vertices, with seven additional
  rear silhouette samples on each profile. Feature images show amber master edges, coral reference
  crosses and turquoise model rings. The comparison actors use LOD0 at Standing time zero.
- `review/gate.json` contains per-part triangle counts, per-point errors, face skin cross-sections,
  shell volumes, pose checks and the SHA-256 digests of the reopened models. A null depth sample
  means the skin section has already ended at the hairline or under the jaw. No hair or neck width
  is substituted.

## Stage 1b and 2 · 2026-12-19 (historical)

- Stage 1 originals are in `review/before_1b/` and `work/before_1b/`. The rebuild leaves the archives alone.
  `outline.py` adds the greave rim check to the existing shoulder comparison. See `review/STAGE1B_REPORT.md`.
- With the rebuilt body, sword and trials already present, run the second stage alone with
  `bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_nobl_astra/scripts/stage2.sh`.
  `work/nobl_rig.blend` reimports the candidate with the separate weapon attached. Standing is active.
- `skeleton.py` retains the nobleman's joint bases and relocates the pivots. `motion.py`, `actions.py`
  and `fall.py` sample MM9 performances in world space, fit the limbs and lock the feet. The walks
  mix nobleman Walking and the highwayman's sword arm. Jog uses nobleman Running. Running and Sprint
  use clansoldier Running. Hit combines the early bow of Hit2 with Hit. Death shortens the kneel in
  lichking Death2 and takes sword-arm motion from lizardorc Death. Dead repeats the end of Death.
  I chose highwayman Fidget2 after comparing it with the higher hand in nobleman Fidget2 and Taunt.
- The 30 fps grid includes exact clip ends. Attack adds a plant key at 0.58333 s. Running and Sprint
  retain midpoint keys where the front panel changes supporting legs. Keep these keys during review.
  The mantle and hem move together. The cape uses seven chains of four. `drape.py` fits the cloth to
  the motion. `gap.py` measures each of three inner panel rows at its nearest sampled leg support.
  The measurement does not bound every point across the free width of the cloth.
- `audit.py` reopens the GLB and compares its skin to the solved motion at keys and between keys.
  `pairs.cpp` excludes faces sharing vertices and pairs internal to the rigid sword. The separate look
  sweep applies the neck and head rotations to Standing. The shared Blender check emits nine views.
  `retention.py` compares the length of the Spine2 XYZ range vector scaled by leg length and the yaw
  range of the line between upper arms. Standing has zero Spine2 travel in both files.
- The table in `review/STAGE2_REPORT.md` uses peak successive sample speeds with a 785 mm tip offset,
  73 evenly spaced samples per comparison clip and 60 Hz plus the exact end for the candidate.
  The shared strength script reports 22.8 m/s for the same right hand on its own sample grid.
  `blade.csv` uses centred differences at 60 Hz on the exported clip to resolve edge direction.
  See `review/media.json` for decoded video durations and counts. All review outputs are local clay.

## Stage 2b · 2026-12-19

- Keep `work/before_2b/` as a rebuild input. The one-time snapshot in `archive_2b.py` also put
  the stage 2 pictures, movies and measurements in `review/before_2b/`. The rebuild never updates either archive.
  `stage1.py` keeps the approved body coordinates from the saved `surface.npz` and `sections.json` after smoothing.
  `retention.py` checks the leg poses against the archived takes. `speed_gate.py` compares the two GLBs.
- The front hair rolls back from the shared skin boundary. The outer lids drop and the cheek hollows are softer.
  The collar joins both surfaces of the mantle. Three extra shoulder rows use the triangles saved on its inside
  and at the cord. `gate.py` measures the width across all 33 cord sections in the reopened body.
- The cut carries the lead foot forward before the turn. Five additional keys between 0.4833 and 0.6167 s
  separate the hip drive, turn and release. `lock_stance` subdivides the intervals where local rotation
  moves the feet off their marks. Keep these keys. `audit.py` checks both plants on the exported clip.
  `speed.sh` runs the lead's script and checks the unrounded speeds on the same 60 Hz grid.
  The speed charts label each interval by its start time. The edge test uses centred differences.
- The 1.65 s fall adds the nobleman's Hit2 bow to the kneel. The thigh keeps its length when switching
  to knee support. The sword settles on the broad end and the cape continues to descend after the body stops.
  Running and Sprint tilt above the joint that parents both thighs. The Standing breath moves Spine2 by 4.98 mm.
- After `media_check.py`, `playback.py` decodes the MP4s locally at 1× and lays out every frame in order
  under `work/playing_*.png`. See `review/STAGE2B_REPORT.md` for current measurements and visual limitations.

## Stage 3 · 2026-12-19

- `archive_3.py` took the one-time Stage 2b snapshot. Keep both `before_3/` directories.
  `stage1.py` starts from the approved vertices and `forelock.py` adjusts only the crown and hairline.
  `hair_check.py` checks forward projection and sight lines. `review/clay3/` holds the new unpainted comparisons.
- One-time layout sequence in Blender 5.3.1 after `bind3.py` was `atlas.py` on body, head and sword,
  then `blade_uv.py` and `static.py`. `uv_check.py before` ran the shared texture quality measurements.
  `freeze.py` saved `work/uv.blend` and `work/uv.sha256`. Keep the three original `work/*_uv.npz` files.
  Subsequent runs validate the same charts, bind vertices, tags and skinning. `bake.py` uses the shared
  short-range AO baker for missing maps.
- The two paid inputs in `requests/` referenced the neutral single-part GLBs and the approved master views.
  `regions.py` uses garment indices and the measured belt-edge position. `paint.py` verifies the raw downloads,
  corrects normal orientation and combines Meshy with local relief and occlusion. `silver.py` and `fabric.py`
  work on the registered parts. `palette.py` measures native colours and the installed texture.
- `candidate.py paint` reads the approved animation keys, splits corners at UV and normal seams, and embeds
  the tier ramps via `materials.py`. `studio.py` and `studio.cpp` draw the GLB and socket sword in a common
  light. `paint_check.py` compares the actual export with the UV freeze, maps, masks and approved animation tracks.
  `review/STAGE3_REPORT.md` lists the matching pictures, measurements and remaining visual limits.

## Stages 3b and 4 · 2026-12-19

- Keep `review/before_3b/` and `work/before_3b/` as the original Stage 3 record. The full offline entry
  point is `bash scripts/rebuild.sh`. With the approved clay, frozen UVs, local 4K returns and Stage 2b
  takes already present, run `bash scripts/stage3.sh` then `bash scripts/stage4.sh` for just these stages.
  Neither script submits jobs or installs anything.
- `panel.py` starts from `work/before_3/` on every replay. It relaxes the six panel translations as a
  function of knee spread and lift. `outline.py` compares the result with palettes 777 and 778.
  `instep.py` fits the two plates on the foot bones in `skeleton.py`. Keep the old bake surface for
  the frozen UVs. `paint_check.py` allows only those 84 position changes and the panel translations.
- `fabric.py`, `silver.py` and `paint.py` apply the local corrections. The curve in `regions.py` owns
  both the painted and masked armhole. `grade_check.py` reads embedded base maps back from the final
  files. Its one-turn cord average is a spatial check only. Temporal aliasing needs a moving game camera.
- `build_runtime.sh` prepares LOD0 with the 1K runtime mask and builds LOD1 in Blender. The shared
  `lod_repair_claude` global trial passed the scores but lost small fittings. `far.py` uses that same
  reduction by connected part and retains corresponding rows on both cape surfaces. `balance.py`
  weights the transferred texels by surface area in linear light and checks the tier ramps.
  `publish_review.py` repeats the shared audit and verifies that the far pass leaves the near levels intact.
  `sword_lods.py` protects blade thickness and the tip during collapse.
- `bash scripts/stage4.sh checks` reruns validation, switch plates and viewer using the existing exports.
  `gate4.py` writes proposed bindings only to `review/s4/bindings.yml`. These use the existing game filenames.
  See `review/STAGE4_REPORT.md` for the measurements and limits. For manual viewer review serve the creatures
  directory on loopback and open `/mm6_nobl_astra/review/viewer/`. The automatic check closes its own server.

## Stage 4b · 2026-12-19

- Replay only this pass with `bash scripts/rebuild.sh stage4b`. Append `checks` to refresh measurements,
  review plates and viewer from the exported files. The no-argument build is the older geometry pipeline.
- `archive_4b.py` took a single snapshot after checking the project exports against the accepted source
  models. Keep `work/before_4b/`, `review/before_4b/` and the Stage 4 correspondence under
  `work/final/mm6_nobl_astra/`. The latter contains the parameterized model and the two frozen UV tables.
- `morning.py` grades the archived Stage 4 maps. The hairline follows edges shared by face and hair.
  The locks use the same flow as Stage 3b. The sleeve, leather, inlay and region masks stay fixed.
  Each tunic stop is scaled in sRGB with a common cap per RGB triplet to preserve hue.
- `maps4b.py` sends the new near maps through the shared 4 × 4 transfer and `balance.py`. It replaces only
  the changed PNGs and tunic ramp colours in the accepted project GLBs. It reads both results back, compares
  each non-image buffer byte for byte with the installed sources and compares the remaining glTF structure
  after excluding PNG sizes, packing offsets and the checked ramp values. See `review/s4b/identity.json`.
- `grade_check.py --4b` measures embedded textures against Stage 4. `colour_review.py --export` uses the
  delivery GLBs and the lead's Stage 4 game crop. `review/s4b/comparison.png` holds the matched studio pairs.
  The frames in `review/ingame/after/` show the installed Stage 4 character. Only the lead can verify the
  new lighting targets after installation.

## Stage 4c · far levels only

Run `bash scripts/stage4c.sh` from this project for the offline pass. Its fixed inputs are the two
Stage 4b GLBs in `work/before_lodcut/`, the matching topology, labels and bind in `work/`, and
the local studio renderer. It leaves the sword file alone. It never writes to the installed sources.

- `cut4c.py` and `cut4c.cpp` collapse welded LOD0 edges with skinning, closed connectivity, per-pose
  collision and orientation tests. The nine snapshots keep the original face indices and vertex identities.
- `charts4c.py` and `means4c.py` fit UVs to the existing images and check the linear area integrals.
  `work/lodcut/mesh<count>.npz` holds each candidate's faces, corner UVs and normals.
- `export4c.py` repacks six meshes. `gate4c.py` reads them back at 30 fps and checks unchanged data
  against the snapshot before publishing the local actor. Shadow vertices share UV splits and retain
  full thickness at the collar, grip, thin pieces and knees.
- `sheets4c.py` draws the comparisons. `reimport.py --4c` checks each mesh in Blender through
  `parity4c.sh`. The shared viewer check and `receipt4c.py` finish the pass.
  Review `review/STAGE4C_REPORT.md` and `review/lods_4c/`. Earlier review folders describe older exports.

## Stage 4d · far faces only

Run `bash scripts/stage4d.sh` from this project for the offline rebuild and checks. Keep
`work/before_lodcut/` and `work/lodcut/` as the 4b and 4c inputs. The no-argument build and the older
stage scripts recreate earlier versions.

- `surface4d.py` reads the earlier exports. `loops4d.py` runs in Blender and selects original LOD0
  points by their indices in `work/bound.npz`. It triangulates around the feature loops, mirrors
  the inner face and matches the outer ring of each 4c patch. Changing the LOD0 vertex order would
  require updating the loop indices.
- `paint4d.py` chooses UVs on the existing head maps. `gate4d.py` compares the result to the complete
  LOD0 surface with an independent sample grid, checks all other corners and repeats the 4c gates.
  `sheet4d.py` renders the exported meshes. See `review/lods_4d/` and `review/STAGE4D_REPORT.md`.
