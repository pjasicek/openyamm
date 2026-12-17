# rob_fallen_angel: Rise of Baa Fallen Angel (656), V of mm7_m150 (lane L5, 2026-12-11)

Lease `engine:rob_fallen_angel`, owner rob_L5 (`work/lease.txt`). Masters passed the reviewers 2026-12-11
(`references_hd/reviews/r1-r3.md`, one tier). Base: installed `assets_source/worlds/mm7/models/mm7_m150.glb`
(sha 4188bfa7...), copied to `work/base/mm7_m150.glb`: one mesh (body, wings, merged head, LOD0 7,828 triangles),
65 joints, clips Attack, Dead, Death, Fidget, Hit, Standing, Walking (Walking is flight with the legs trailing).
The base's sword, shield and helmet are separate attachments; the Fallen Angel drops the shield and the helmet.

## Coordinator notes to act on (2026-12-11)

- Clear alpha < 16 and zero RGB under it before every upload.
- The robe stops ~25 px short of the far leg in 00, and the feet and forearms are smaller than the base's sandals and
  bracers: fill those edges by nearest-texel extension (`scripts/prep_views.py`: inside the base master's outline,
  below the shoulders). 04's foot ends ~23 px short of the base toe: the same fill covers it.

## Plan (V route, ORCHESTRATOR.md §4.3)

1. `measure_robe.py`, `probe_regions.py`: the robe outline on the masters and the base's colour classes.
2. `build_parts.py` (numpy): deletes the kilt, tabs, thighs, knees and greaves between y 0.22 and 0.965; a robe tube
   from inside the belt to the hem (y 0.155), its top rows on the torso's own cross-section, below the larger of the
   master's outline and the legs + 3.5 cm; a hair curtain from the back of the skull to the shoulder blades. Weights:
   robe pelvis -> legs (left/right by x, thigh then calf), hair head -> neck -> Spine2.
3. `fa_geom.py` (Blender): delete, weld, join parts -> `work/geom_<rev>.blend`; `geom.sh` runs both plus renders.
4. `uv_fa.py`: uv_atlas unwrap (FaceHead x2.0, hands x1.3), upload GLB without linings.
5. Meshy retexture from `texturing/views_v1` (01, 03, 02, 04), 4K.
6. `export_body_fa.py`: linings (inner offset copies of the robe and hair, same UVs and weights), skinned export ->
   `splice_fa.py` into the base copy (clips kept) -> prepare_actor_glb -> LODs -> gates.

## Runtime candidate v1b (2026-12-11, not installed)

Meshy: `body_retexture_v1` (4K retexture, 10 credits), the only paid job.

`scripts/build_runtime_fa.sh v1` (0 credits): splice -> `legs_together.py` (Death and Dead: the leg chains slerped
halfway toward the Standing pose, `PART` 0.5, so the robe stops splitting and tenting; 0.8 raised Death's keys 37 cm)
-> prepare_actor_glb -> floor_fix (Death: 29 keys raised, lowest -0.258 m before) -> LOD1 seam loop (40 faces still
escape) -> shadow LODs -> ladder `c0.2499/0.1249` (run `rob_fallen_angel_20261211_111740`, step c25_12) -> shadow feet
-> winding 0. Export `export/rob_fallen_angel.glb`: LOD triangles 11,156 / 5,578 / 2,785 / 1,373.

Checks (`scripts/run_checks_fa.sh v1b`, `work/checks_v1b.log`):
- run_gates vs the base mm7_m150: 7 new faults, five of them the left arm through the body in Attack on far levels
  (colour1 3.2 mm, colour2 10 mm, shadow1-3 4-40 mm), two UNVERIFIED bone_anatomy rows; one inherited fault worse
  (shadow3 sword through the body 24 mm, base 18.6 mm).
- motion_audit: worst region equal to the base or within 1 % except Death head 30.6 % (base 27.1 %) and Walking leg
  17.6 % (base head 9.9 %: the robe's leg weights move with the trailing legs).
- Robe gate: Dead, Standing and Walking pass; the thighs poke up to 4.2 cm through the robe in Attack, Fidget and Hit
  (2-5 visible faces) and 4.8 cm in Death (14 visible faces).
- Texture: atlas 77.6 %, stretch p90 1.18. reduction_uv_audit: LOD1 40 faces escape (colour error > 8 on 9); LOD0,
  LOD2, LOD3 none. Lowest points within 2 cm of the floor (Dead 0.0, Death 0.0).
- Viewer `review/viewer/index.html` (the base sword attached; check_viewer clean, 7 clips); shots
  `review/sheet_a_v1b.png`.

Open: in Death's fall (about 1.6 s) the robe's back opening shows the legs; a faint centre line on the forehead (the
hair parting of the paint); the blue hem trim; the robe is plain white. Draft binding: `rise_of_baa/bindings_draft.yml`
block "L5 fallen angel" (monster 656, scale 144 from Maestro's frame height, MonList radius 212 flagged).

## Installed (2026-12-11, v1c)

The coordinator compared v1b with Maestro's xm1001 and asked for three paint fixes, then the install:
- `scripts/paint_fix.py` (regions by each texel's rest-pose position, `scripts/posmap.py`; overlay
  `review/paint_fix_overlay.png`): the chest shield's field black -> Maestro's royal blue (40, 42, 158) with the
  griffin kept white; the dark blue and black patches on the shoulder straps beside the neck -> the robe's white
  (feathered edges); the forehead centre line and the hair parting above it -> the skin or hair either side. Then
  gutter_fill on the map. The unfixed map is `work/rob_fa_basecolor_before_fix.png`; the preview `review/sheet_a_fix3.png`.
- The blue hem trim stays (Maestro has it).
- Departures accepted by the user: spread wings where Maestro's hang folded, and the base's silver wavy sword where
  his is golden.
- The far-LOD arm and robe faults above are accepted at those distances.

Rebuilt with `scripts/build_runtime_fa.sh v1` (ladder run `rob_fallen_angel_20261211_122809`, c25_12; checks
`work/checks_v1c.log` as v1b; shots `review/sheet_a_v1c.png`), installed with `scripts/install_fa.sh`:
`tools/install_model.py --engine` -> `assets_source/engine/models/rob_fallen_angel.glb` (sha256 ac5b1c83...,
equal to the export), actor-model validation 1378 descriptors, 0 refused; composite row `work/row.json` published
(`rise_of_baa/scripts/publish_row.py fallen_angel`; `rob_review_viewer.py` now shows a one-tier model without material
variants as it is); review viewer rebuilt from the engine copy with the base sword (check_viewer 7 clips, 0 failed);
check_composite exit 0 (`review/gates/check_composite_install.json`). Lease `engine:rob_fallen_angel` released.
Binding (draft block "L5 fallen angel"): scale 144, radius 100 (the base Angel A's; MonList's 212 is an oddity).
Never re-export from the installed files.

## Grip fix (2026-12-11, grip lane; installed)

- Audit (`rise_of_baa/grip_audit_20261211.md`): a loose fist round the sword. The fingers stood 0.7-0.9 cm off the
  grip (wraps 137/126/137/117 deg against 150) and the thumb 0.9 cm off it, on all 581 held frames.
- Fix `work/grip/fist_v2.glb` (`rise_of_baa/grip_audit/fixes/solve_fix.sh fallen_angel v2 fallen_angel`, the same
  arguments as the corrupted angel in `round2.sh`): `rise_of_baa/scripts/fist_solve_rob.py --radius 0.0108
  --grip -0.07,0.07 --wrap --pack --keep-motion --thumb-min-flex 15`. The fingers close round the grip, keyed to its
  radius, and the thumb curls over the index. Every clip's motion is kept.
- Gates: `grip_audit_gate.py` held frames 0/581 failing (wraps 158/141/222/150 deg, thumb 0.03-0.07 cm). Prop in
  body and the left arm unchanged. Right-hand finger stretch p99 1.51-2.96 before, 1.01-1.17 after. Sheet:
  `rise_of_baa/grip_audit/fixes/fallen_angel_before_after.png`.
- Installed with `rise_of_baa/scripts/install_grip_fix.sh fallen_angel` (`grip_audit/fixes/install_round3.sh`):
  sha256 `93524bd2462e…` in `export/` and `assets_source/engine/models/rob_fallen_angel.glb`. The old export is kept
  as `work/grip/rob_fallen_angel_export_before_grip.glb`. Actor validation 1378 descriptors, 0 refused, on the third
  try: the shared game binary crashed once and was missing once while other sessions rebuilt it. Viewer rebuilt,
  `check_viewer` 7 switches, 0 failed; `check_composite` exit 0.

## Forearm graft fix (2026-12-12, lane rob_fix_fa; candidate, not installed)

The user saw a "grafted" right forearm: a ring and crease below the elbow, and a thicker piece of a different skin
tone. The cause is the base Angel's vambrace, a separate tube over each forearm (R part 16, L part 122), which the
retexture painted as skin with a crease along its rims. It is geometry (cause a). The paint and UV seams are only its
outline, and there is no candy-wrap twist. The left arm has the same fault. Diagnosis renders are in
`review/forearm_fix/diag/`.

The method, for lanes fixing the same fault on other models. Choose one route per model:

- **Deflate** (this model: the Fallen Angel's arms are bare in Maestro and in the HD masters). Use
  `scripts/tube_ring.py` on the body:
  - Straighten each rim into a ring at a constant position t along the forearm, by sliding vertices along the bone
    axis. Put the rings at the far ends of the rims (top at the flange tips, wrist at the lip end) so the hidden
    paint under the tube stays hidden.
  - Lay the tube onto the inner surface plus a ramped margin, and blend the normals near the rings into the inner
    surface's normals.
  - Shrink the inner vertices under the tube so they stay at least `--under` cm below it (`--inner`, `--under 0.15`).
    Without this, the upper arm pokes through at the back.
  - UVs and skin weights are not changed.
- **Paint over the deflate**, with `scripts/rim_paint.py` on the tube's texels (`tube_texmap.py` first). It:
  - matches the whole tube's tone to the upper arm;
  - blends both sides of each ring to the skin colour away from the ring, keeping detail (`--detail`);
  - levels mid-scale blobs (`--blob`);
  - inpaints spots picked with `FA_PICK` in `soft_shots.py` (`--spot u,v,r_cm`);
  - flattens the normal map in the ring zones (`--nm`).
  Then run gutter_fill on the base colour and the normal map.
- **Bracer** (where a bracer fits the costume, e.g. rob_prophet's gold capelet): use `scripts/bracer_paint.py`.
  - It paints the cuff region (t0..t1 along the forearm, found by rest-pose position) as metal with a darker trim at
    both edges, and edits metal/rough to match.
  - `scripts/region_mask_set.py` puts the changed texels in the region-mask channel of the matching costume part, so
    every tier gives the bracer that part's ramp.
  - Then rebuild the far LODs' maps with `lod_repair_claude/scripts/fix_variant_maps.py --all --param <chosen
    step>.built.glb`.
  - Cost: 0 credits.
- Review without Blender: `scripts/soft_shots.py` is a numpy renderer. It draws stored normals and the engine's
  region ramps. Its modes are tex, clay and parts, and it renders poses `rest`, `head` and `Clip@sec`.
  `scripts/soft_compare.sh` makes before/after sheets of both forearms at rest, Standing@0 and Attack@0.9.

Where it stands:

- The deflate is v16: `forearm_round.sh v16`, with the arguments in `work/forearm/`.
- The build is `scripts/forearm_final.sh v16 v3`. It runs build_runtime_fa with the v16 maps and the far LOD ladder,
  then re-solves the grip with fist_v2's arguments (the fist is rebuilt on the new body), runs grip_audit_gate and
  checks the winding.
- The head paint was also checked. paint_fix rule 3 had drawn a unibrow bar, and a brow guard
  (`Y > 1.645`) removes it (`review/forearm_fix/head/head_sheet.png`).
- Sheets: `review/forearm_fix/v16/sheet_R.png`, `sheet_L.png`.
- Pre-fix export (= installed): `work/forearm/before_fix/rob_fallen_angel.glb`.

Candidate `export/rob_fallen_angel.glb` (v16 + fist_v3), sha256 `b461d4ebf107…`, not installed:

- **Far LODs.** The ladder accepted r25_12 (installed: c25_12).
- **Grip.** `grip_audit_gate` held frames failing 0/581.
- **Winding.** 0.
- **Reduction UV audit.** LOD0 0 escapes. LOD1 34 (installed 40), LOD2 0, LOD3 0.
- **Shared gates** against the installed export (`review/gates/run_installed`, `scripts/gates_installed.sh v16`):
  - FAIL 22 (installed 24).
  - New: 4 UNVERIFIED LOD3 left-hand stretch rows.
  - Worse: the inherited Attack 0.75 s sword-in-body (LOD0 19.7 mm, unchanged) at LOD3 (26.5 against 16.6 mm) and
    in the shadow meshes, which come from the new ladder step.
- **Robe gate.** The same 4 clips fail as in v1c.
- **Detail.** `detail_ratio.py` on the tube texels against the raw Meshy paint: fine 1.16/1.23 (R/L), form 1.48/1.46.
  Before the fix: fine 1.85/1.80, form 2.69/2.28. The crease shading is gone, and the paint is still sharper than
  Meshy's raw output.
- **Candidate viewer.** Built in a scratch project dir (`scripts/candidate_viewer_check.sh`): `check_viewer` exit 0,
  7 clips switched.
- **Sheets.** `review/forearm_fix/final/sheet_R.png`, `sheet_L.png`.

Installed 2026-12-12 (orchestrator: "install rob_fallen_angel"), with `scripts/install_forearm_fix.sh`:

- **Model.** `tools/install_model.py --engine` (the desktop cook ran in it). sha256 `b461d4ebf1073019…` in `export/`
  and `assets_source/engine/models/rob_fallen_angel.glb`. The cook sidecar is kept (`1ddccc8c…`).
- **Checks.** Actor validation 1382 descriptors, 0 refused. Review viewer rebuilt from the engine copy:
  `check_viewer` 7 switched, 0 failed; `check_composite` exit 0.
- **Android.** `cook_models.py --profile android --only engine/models/rob_fallen_angel.glb` cooked 8 textures, but
  `--only` does not prune. `--verify` listed the 8 textures of the previous install as unreferenced (their PNG
  hashes match the old GLB's images), so they were removed.
