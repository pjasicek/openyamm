# rob_horned_demon (Rise of Baa N2, Maestro xm1022, MonList 670, 676-678)

## F2, F3 and F5 after the release

The bracers cover the grafts, the elbows show bare skin and the tail settles with the body. Run
scripts/f3_rebuild_hd.sh, scripts/finish_audit.sh and scripts/repair_far.sh. The result is
work/f3/f5/clean.glb. LOD1 chart escapes fell from seven to zero. The 1,116 non-death channels are
unchanged. Shared checks in work/f3/far_shared flagged 1,114 rows with 240 unverified, versus 1,106 and 244
at r10. The extra flags concern the distant meshes, including the LOD3 ratio of 12.48%, sole and heading
estimates. The last UV pass preserved positions, weights, normals, textures and all 1,435 channels.

Source 3228eb1f. Runtime 8573bf56.
Winding and desktop and Android textures checked. Active actor validation refused no models.
The viewer passed all 45 switches. The composite viewer passed. Logs under
`rob_wraith_claude/work/install_batch.RtEoKGnU/` in the creatures directory.

Earlier build notes refer to their individual revisions.

Lane L3 pilot (`../rise_of_baa/lanes/L3.md`). Output: `export/rob_horned_demon.glb`. **Installed 2026-12-10** (user
approved r10): `scripts/install.sh` -> `assets_source/engine/models/rob_horned_demon.glb` (sha256 `4f6c6643...`, the
export) and its cooked copy in `assets_dev/engine/models/`; winding 0 inverted on the export and both installed files;
`--headless-validate-actor-models --all-worlds` 1378 descriptors, 0 refused (`work/validate_actor_models.log`).
Draft binding: `../rise_of_baa/bindings_draft.yml` (L3 horned_demon block, skins hd_a/hd_b/hd_c, scale 100).

## Route: donor (MM9 GEZZAMPT rig and clips)

Same body kind as MM9's GEZZAMPT (goat head, horns, digitigrade HorseLink legs, hooves), so the mesh goes onto its
skeleton and its MM9-quality clips (the rework lesson: MM9 clips over procedural or Mixamo ones).

1. Masters `references_hd/` (passed, reviews r1-r3); uploads in `uploads/` with the RGB under transparency zeroed.
2. Meshy Smart Topology (`hd_smart_v1`, 5 cr) -> clean, fit to `source/donor/gezzampt1_true.glb`.
3. MPFB claw hands grafted (the masters' cupped fingers fused), `finish_hd.py` (wrist ramp, `_h` half-rotation helpers).
4. Tail chain Tail1..7 added; `tail_keys.py` + `tail_hd.json` (lag follow-through, floor clamp, seamless loops).
5. `neck_soften.py` (`work/uv_v2.blend`): neck band weights relaxed; head-region deformation in Fidget2/Death2 from
   21 % to 17 % (MM9's own: 15-16 %).
6. Clips (`clips_mm9`): MM9 clips by role (`roles_hd.json`); AttackMelee = Hattack1 + `head_pitch.py` head butt
   (Neck 14°, Head 22°, contact 0.433 s; Maestro's attack frames are a head butt). `arm_bump.py` per `arm_jobs.txt`.
7. UVs `uv_hd.py` (uv_atlas PartUV + sparrow, tusks added on the head); body 2K, head 1K set.
8. Meshy retexture body and head (`retexture_body_v1`, `retexture_head_v1`, 10 cr each), 4K -> 2K/1K, grade, Maestro
   darkening (his frames are the colour authority: near-black skin, black leg fur), neck-seam feather, `compose_hd.py`.
9. Tiers by region mask (R gold armour, G molten pauldrons, B skin) and ramps; A = Maestro's colours; B (bronze,
   crimson fire) and C (pale steel, blue fire) are our choice: all four MonList rows share one uncoloured sprite set.
10. `build_runtime.sh`: export, LODs, region variants, floor fix, winding fix, emission, checks.

Rebuild after a paint change: `scripts/tex.sh compose_hd.py --stage final`, then
`BLEND=work/uv_v2.blend scripts/rebuild_all.sh <rev>`, then `scripts/all_shots.sh`.
Numeric gates: `scripts/gates_py.sh` -> `review/gates/summary.txt`; `scripts/rungates.sh [glb] [outdir]` (shared
run_gates, `gates.json` maps the Bip01 bones); `scripts/gates_vs_mm9.py` compares with MM9 GEZZAMPT's own run;
`scripts/clip_lows.py <glb> <clip>` for floor contact (`floor_check.py` also counts the shadow LODs).

## Round 2 (r10, the candidate)

Before/after sheets (r8 against r10): `review/before_after/ba_{stand,clips,clips2,head,shoulders}.png`; the tiers
and a leg close-up: `review/before_after/tiers_r10.png`. Script: `scripts/ba_sheets.sh`. No new Meshy job.

- Posture (`scripts/posture_layer.py`, after `head_pitch`): a pose layer from Standing's first key toward the bind
  pose (Maestro's frames stand straighter): pelvis/spine 0.7, neck 0.5, head 0.4, thigh/calf/HorseLink 0.75,
  foot 0.6. Full weight on Standing; ramped in and out over 0.3 s on Fidget, Fidget2, Taunt, Aware, the attacks and
  hits; at the start only on Death/Death2. Standing: pelvis 1.15 m (r8 crouched lower), spine lean 0°.
- Running leg IK (`scripts/leg_ik.py`): contacts from MM9's own foot joint (within 2 cm of its low), pelvis bob scaled
  to 2.5 cm (MM9: 2 cm; r8: 8 cm) and dropped by the median contact height, two-bone IK on thigh and calf to the
  hock with the HorseLink's world rotation kept. Every contact key on the floor; the flight phase lifts the hooves up
  to 6 cm (`review/gates/running_lows.txt`). Walking: grounded on every frame, pelvis 1.15-1.18 (3 cm bob).
- Fur by paint and normal only (no shell, no cards): line-integral strands that follow the world-down direction per UV
  chart (48 steps each way), clump noise, darker roots and desaturated tips in the albedo, strand gradients added
  to a 2K normal map (Meshy's normal flipped to glTF +Y first). Hooves excluded.
- Metal: a material-class map (`textures/hd_material_classes.png`, head: `hd_head_material_classes.png`) goes
  through `material_classes_to_orm.py`; vest and bracers are class 9 (metallic 1, roughness 0.38, the shared table's
  metal value, close to the asked 0.3). B and C base colours raised into the Khronos metal range. The viewer has an
  environment map now (PMREM gradient, intensity 0.6) so metal reads as in the engine.
- Pauldron rim: rim texels darker than v 0.45 within 10 px of a pauldron island border take the nearest good plate
  colour (1,410 texels). The wedges are gone; a thin red-orange slit stays at each pauldron's inner top corner where
  the plate geometry meets the trapezius (a geometry gap, not paint).
- LODs: seam vertices are protected per level (`SEAM_WEIGHTS=0,0.3,0.6` in the project's `build_actor_lods.py`).
  reduction_uv_audit escapes: LOD0 0, LOD1 body 147 -> 10 (head 0), LOD2 138 body / 58 head, LOD3 134 / 45. LOD2-3
  sit at 1,875 and 623 triangles, where the reduction must cross chart seams; 0 there would need a coarser UV
  layout per LOD. Re-projecting the escaping faces (`lod_uv_fix.py`) made it worse and is not in the build.

## Numbers (r10)

LOD0 10,428 tris (LODs 5,212 / 1,875 / 623); atlas 66.9 % body / 74.7 % head, stretch p90 1.19; winding 0 inverted;
bone stretching 0; arm and hand gate 0 frames over 1 cm on every clip (Fidget L 0.2 cm); 0 detached parts;
check_viewer exit 0 (3 tiers x 15 clips). Credits left 25.

Motion against MM9 (r10, `review/gates/summary.txt`): Standing 0.77, Walking 0.73, Running 0.68, AttackMelee 0.68,
Death/Death2 0.82. The posture layer and the IK move the legs and spine away from MM9's poses, so the idle and run
ratios fell a little against r8. run_gates: FAIL 1106 against MM9's own 1198 (`gates_vs_mm9.py`); new against r8:
`rest_sole_tilt_deg` 16 (MM9 2), the hooves of the straightened Standing pose tilt more.

## Numbers (r8, before round 2)

LOD0 10,428 tris (LODs 5,212 / 1,875 / 623); atlas 66.9 % body / 74.7 % head, stretch p90 1.19; winding 0 inverted;
bone stretching 0; arm and hand gate 0 frames over 1 cm on every clip (Fidget L 0.2 cm); 0 detached parts;
check_viewer exit 0 (3 tiers x 15 clips). Credits 25.

Motion against MM9 GEZZAMPT (`review/motion/`): the identical Standing clip reads 0.75 (body proportions: MM9's
arms are longer and its tail swings freely), so every clip's ratio carries that factor; AttackMelee 0.67 (0.89 of
Standing's ratio). Pitching the spine too reached 0.72 but bent the spine past MM9's (24 % bad), so not taken.
Worst region beyond Standing: head 16.8 % in Death2 (MM9's own Death2 head: 15.8 %).

run_gates (`review/gates/run_vs_mm9.txt`): FAIL 1073 against MM9's own 1198 with the same config (humanoid elbow,
wrist, sole and knee limits on MM9's digitigrade clips); ours is above MM9 only in elbow flexion/hyperextension on
AttackMelee2/AttackRanged and Fidget/Fidget2 (one more side) and the hoof "sole height" in Standing.

Running: MM9's run on our longer legs floated 6-15 cm; `--ground-loop Running --smooth-loop Running 0.03
--smooth-hold 0` (floor_ops.txt) grounds every key within +/-5 cm, lift up to 9 cm, pelvis bob 8 cm (MM9: 2 cm).

## Open

- Attack motion ratio 0.68 against the 0.9 target: the body's proportions, not timing. Run on the same Standing
  clip, the ratio is only 0.75, because MM9's arms are longer and its tail swings freely. Accepted by the
  coordinator.
- Thin red-orange slit at each pauldron's inner top corner (geometry gap); small red fleck at the beard tip.
- LOD2/LOD3 UV escapes (see Round 2).
- Standing hoof sole tilt 16° (run_gates; MM9 2°).
- The forked beard of the frames is not modelled.
- Viewer: http://127.0.0.1:8912/level_generation/creatures/rob_horned_demon_claude/review/viewer/
