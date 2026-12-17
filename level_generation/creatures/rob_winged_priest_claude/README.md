# rob_winged_priest (Rise of Baa winged priests, lane L5)

## F3, F4 and F5 cuff and headdress pass

The previous installed A and BC exports remain in `work/f3/*_installed.glb`.
Run `scripts/f3_rebuild_wp.sh f3c a bc` with the project lease. The input bodies are
`work/body_bald_v4.glb` and `work/body_bc_v2.glb`. The two back attachments match their
installed files byte for byte. The original 10 clips, poses and binding sockets stay in use.

- `cuff_bridge.py` joins each sleeve to the existing wrist ring with a turned edge.
  A short transition in the skin weights keeps the cuff closed. The folds near the sleeve
  and robe no longer pull across the wrist. The B hand paint uses the actual hand charts,
  which removes the black stars from both hands. The wrist tone changes a little near the
  left cuff. The forward reach of the open left hand still reflects the old staff pose.
- `headdress_c.py` builds the closed ribbed gold crown on Head for the Ritualist.
  It samples the collar ornament on each colour LOD and stays hidden on the Harbinger.
  The original shared shadow keeps the coif silhouette. The new part adds
  1,024 / 1,024 / 440 / 192 triangles. The viewer keeps the corresponding back attachment
  for each variant. See `review/tall_cap.png` for the whole crown. The old audit framing
  trims the crown top in the head comparison.
- A uses the c25_12 ladder in `rob_winged_priest_20261212_222657`. BC uses r25_12 in
  `rob_winged_priest_bc_20261212_222941`. The old and new proofs are in
  `../rise_of_baa/audit_20261212/winged_priest/fix_F3_{a,b,c}/`. Each proof viewer
  passed all 10 clip switches. No additional paid jobs.

| Body | Triangles LOD0 / 1 / 2 / 3 | Coverage on 2K | Density p10 / p50 / p90 | Spread | Fragment area | Stretch p90 |
|---|---|---|---|---|---|---|
| A | 7,847 / 3,922 / 1,961 / 979 | 68.7% | 1026 / 1097 / 1158 | 1.13 | 0.1% | 1.22 |
| BC including C crown and banners | 10,375 / 5,315 / 2,490 / 1,205 | 72.3% | 1105 / 1188 / 1267 | 1.15 | 0.1% | 1.26 |

`work/f3/checks_f3b_{a,bc}.txt` records motion, seams, floor and UV tests. The seam
gate on both wrists found zero open edges, bare vertices, splits, gaps or exposure
in all ten clips. Maximum stretch at the left wrist was 1.687 on A and 1.703 on BC.
The right reached 1.561 on both. All four colour levels have zero escaping UVs.
Winding, crescent clearance including the cap, banner floor and banner crossing checks passed.

Shared gates remain red. In `review/gates/run_f3b_a`, 725 rows fail against 726 at a4.
The existing Attack and Hit LOD0 arm stretch and triangle budget exceptions remain.
At shadow LOD2 the Dead arm p99 is now 2.324 versus 1.879 and Death is 2.343 versus 2.031.
Another six inherited foot-yaw failures increased on the left foot in Running LOD3,
Standing LOD2 and Walking LOD2, each on colour and shadow. The additional triangles
retain the cuff turn. BC’s separate banner atlas retains its high stretch p90 of 5.3.
The A temple ridge, C banner crescent rim streaks and B facial asymmetry remain minor.

The first BC check exposed an extra skin-weight set imported from the collar onto
the rigid crown at LOD1. `claude_shared/tier_prop.py` now zeros additional joint and
weight sets on rigid parts. `claude_shared/test_tier_prop.py` exercises the case.
Only the crown's secondary LOD1 joint and weight arrays changed. The final BC rerun in
`review/gates/run_f3c_bc` is compared to b10 in `work/f3/diff_f3c_bc.txt`.
All weight sums now pass. BC has 733 failing rows against 747 on b10. The only
worse row outside the LOD0 comparison allowance is the additional LOD0 geometry,
1,024 triangles for the crown and 32 across the cuffs.

### Installed 2026-12-12

`rise_of_baa/scripts/install_batch.sh` ran `tools/install_model.py --engine`, checked winding and source
identity, cooked Android and verified the desktop and Android cooks. Validation across all worlds
reported 1382 descriptors on 420 models, 0 refused. The viewer rebuilt from installed sources completed 30 clip
switches without a failure. The composite check passed. Receipts in `rob_eye_claude/work/install_batch.BxetDvGo/`.

| Model | Export and installed source SHA256 | Desktop SHA256 |
|---|---|---|
| `rob_winged_priest.glb` | `36b24b34277964e835113437a75d1a3c8650cf686a15e28d733c4f40f1b1b540` | `4b1f893e3b8c0abbc8ad4646e619091723aae427153c13b8a25d6be041b1bf69` |
| `rob_winged_priest_bc.glb` | `e04f6fa7d3be5ce6cf4a00bd0d13606791ca4dd842a963af7cc1594e951db65f` | `70d6473683fd53102461b36054b5dfd5b2116be5b9d9f6b53073cd79fbc060c0` |

The Rise of Baa bindings are still drafts. Earlier builds are recorded below.

## Earlier build history

V variant of the user's MM6 Cleric (`assets_source/worlds/mm6/models/mm6_cle.glb`, sha 7a88cc44..., copied to
`work/base/mm6_cle.glb`, never changed). Tiers: A Apostle (`xm1016`, monsters 690-691) installed; B Harbinger (`xm1017`,
692, 694-696) and C Ritualist (`xm1018`, 689) built as one second model, installed 2026-12-11 (`references_hd/TIERS.md`). Draft binding in
`../rise_of_baa/bindings_draft.yml`.

Installed 2026-12-10 (user approved the V pilot, candidate a4) with `tools/install_model.py <export> --engine`:
`assets_source/engine/models/rob_winged_priest.glb` (sha eb38a6fe...) and `rob_winged_priest_crescents.glb`
(sha df7297a7...), both cooked into `assets_dev/engine/models/`. Winding 0 on the sources and the runtime copies;
`--headless-validate-actor-models --all-worlds` log in `review/gates/validate_actor_models_install.log` (no monster
row binds the files until the layer's `actors.yml` exists). Never re-export from the installed files.

## Build order (all scripts in `scripts/`, Blender headless through `tools/run_creature_blender.sh`)

1. `make_bald.py` -> `work/bald_v1.blend`; `uv_v1.py` -> `work/uv_v1.blend` (locked PartUV layout, `Socket_Back` bone).
2. `remove_hair_shell.py` -> `work/uv_v2.blend`: deletes the base's 654-triangle hair shell that make_bald had
   projected onto the scalp (two coincident layers: z-fight lines and AO blotches on the skull).
3. `reshape_skull.py uv_v2 uv_v3 review/skull 0.080 0.094 0.104 2.2 2`: two subdivisions of the cranium, then a
   superellipsoid dome (the bare skull was a narrow egg). UVs and weights interpolated, so the paint keeps its place.
4. `swap_left_hand.py uv_v3 uv_v4 review/hands`: the rig has no finger bones (the base's MPFB hands are posed in the
   mesh), so the staff fist is replaced by the relaxed right hand, mirrored and fitted to the left wrist by trimmed
   ICP over stub and back of hand (6.7 mm rms); UVs shared with the right hand, weights Right* -> Left*.
5. `export_body.py` -> `work/body_bald_v4.glb`; AO bake -> `textures/ao_body_v4.png`.
6. Paint: `prep_views.py` (crescents masked out of the body views, RGB of clear pixels zeroed) -> Meshy retexture
   `body_retexture_a_v1` (10 credits, on `texturing/body_upload_v1.glb`, the same UV layout) ->
   `textures_tier.sh a meshy/body_retexture_a_v1` (2K once, gentle grade, gutter fill last).
7. Crescents: `wings_contour.py`, `wings_texture.py` (plus a plain brushed-silver rim strip), `wings_build.py`
   (`work/uv_v1.blend ... work/wings_v2.blend review/wings head_top=1.5634422302246094`: extruded silhouette with 3 mm
   45-degree chamfers, chamfers and side on the rim strip; sized from Maestro's frames: 1.165 m wide, top 0.172 H
   above the head), `export_wings.py` -> `work/wings_model_v2.glb`.
8. `LADDER="c0.2499/0.1249" build_runtime.sh a=textures/rob_a`: splice into the base copy (clips byte for byte) ->
   prepare_actor_glb -> `fan_clear.py` (clip corrections keep arms and head out of the crescents: Death left arm and
   head, Running right arm) -> LOD1 by `lod1_seam_loop.sh` (Blender collapse with chart borders, soles and elbows
   protected, plus the vertices around any face still off its chart: 0 escaping) -> shadow LOD1 tuck -> far LODs by
   the lod_repair ladder (curvature step, ratio just under 0.25) -> `shadow_feet.py` (shadow feet back on their LOD0
   vertices) -> `wings_attachment.py` -> winding.
9. `run_checks.sh <rev>` (gates, `gates_diff2.py` against the base Cleric's own run, motion audit, texture quality,
   reduction UV audit, `crescent_floor.py`); `make_viewer.py`; `quick_paint_preview.sh` for paint trials.
   `socket_follow.py` shows Socket_Back on the chest (Spine) in every clip.

## State 2026-12-10 (candidate a4)

- `export/rob_winged_priest.glb`: LOD 7815/3907/1953/976, 80 joints, 10 clips; atlas 69.0 %, stretch p90 1.22.
  LOD0 is 454 triangles over the base (skull subdivision +1134, hair shell -654, hand -26).
- `export/rob_winged_priest_crescents.glb`: 1460 triangles, node `Socket_Back`; lowest point 191 mm above the floor
  (Death 1.67 s, lying across the back).
- Winding 0 on both; check_viewer clean; crescent clearance 80/80 rows pass; motion audit equal to the base.
- reduction_uv_audit: 0 escaping faces on LOD0-LOD3.
- Gates against the base run (`gates_diff2.py`): 5 new rows, i.e. Attack/Hit arm_R stretch p99 on LOD0 and its
  shadow (seam sampling: welded edges and weights identical, `review/gates/colour0_arm_R_seam_proof.txt`) and the
  LOD0 triangle count. 37 far rows only repeat the base's own LOD0 value; 12 far foot-yaw/gait rows the base already
  fails are worse.
- Open: the left forearm keeps the base's forward staff pose (now with an open hand).

## Tiers B and C (Harbinger, Ritualist), built and installed 2026-12-11

Installed with `tools/install_model.py <export> --engine`: `assets_source/engine/models/rob_winged_priest_bc.glb`
(sha df98075f...) and `rob_winged_priest_bc_crescent.glb` (sha 20d7bb27...), byte-identical to the exports, cooked
into `assets_dev/engine/models/`. Winding 0 on the sources and runtime copies; validation log
`review/gates/validate_actor_models_install_bc.log` (1378 descriptors, 0 refused; nothing binds the files yet). The
review viewer is rebuilt from the installed sources (`viewer_bc.sh`, atomic writes), and the composite row is
`work/row.json` (published with `rise_of_baa/scripts/publish_row.py winged_priest`; check_composite exit 0,
`review/gates/check_composite_install_bc.json`). Never re-export from the installed files.

One model for both, `export/rob_winged_priest_bc.glb` (variants rob_b, rob_c), plus the banner crescent
`export/rob_winged_priest_bc_crescent.glb` on `Socket_Back`. Masters passed L1's rounds (`references_hd/tier_b|tier_c`).

1. `body_bc.sh`: `restore_hair.py` (the 545 vertices make_bald moved, back on the base's places; from
   `work/uv_v1.blend`) -> `swap_left_hand.py` -> `work/body_bc_v2.glb`, upload `texturing/body_upload_bc_v2.glb`,
   AO `textures/ao_body_bc_v2.png`.
2. `copy_views.py` -> `texturing/views_b|c`; Meshy retexture `body_retexture_b_v1`, `body_retexture_c_v1` (10 credits
   each); `textures_bc.sh` (textures_tier.sh with AO and BODY of the haired body).
3. Back part: `bc_prop_analyse.py` (prop masters -> crescent ellipses, rods, crescent and banner textures,
   `work/bc/prop`), `bc_common.py` (layout from Maestro's xm1017 frames: rod tips +-0.4435 m at 1.95 m, crescent 0.75
   of their span, horns 0.155 m above the hair, embossed face forward, block and rods on the plain face, banners from
   the rods to knee height, tier C's scalloped hem for both), `bc_back_build.py`.
4. `build_runtime_bc.sh`: the tier A chain (splice b, c -> prepare -> `fan_clear.py` against the banner crescent ->
   LOD1 seam loop -> shadow tuck -> ladder -> shadow feet) -> `fix_variant_mappings.py` (LOD1 and shadow copies had
   lost the tier mapping) -> `banner_add.py`: 36 Banner_* bones (3 chains x 6 per banner) under Socket_Back, a verlet
   cloth simulation in the socket's frame baked into every clip (mostly following the torso, gentle sway, kept behind
   body, cape and back part, above the floor; Death without whip, banners draped on his back for Dead; keys in
   `work/bc/banner_sim_keys.npz`), banner primitives on every LOD and shadow mesh.
5. `run_checks_bc.sh <rev>` (gates with `gates_bc.json`, motion, texture, reduction UV, crescent floor, socket follow,
   `banner_check.py` floor, `banner_cross.py` edge-triangle crossings, crescent clearance report);
   `viewer_bc.sh <rev>` (`viewer_variant.py` resolves the variants for the review viewer) and `shots_bc.sh <rev>`.
   Diagnosis: `banner_diag.py`, `banner_diag2.py`, `pose_plot.py`.

State (run b10, sheets `review/sheet_b_bc3.png`, `review/sheet_c_bc3.png`): LOD 9319/4274/2042/1008 (body
7335/3666/1834/916 plus banners 1984/608/208/92), 116 joints, 10 clips; body atlas 72.6 %, stretch p90 1.24; banner
crescent 1574 triangles. Winding 0 on both; reduction UV audit 0 on every LOD; crescent clearance 0 cm on every clip
(fan_clear corrected the Death head, 6.7 cm before); banner crossings 0 on every key; banners and crescent above the
floor; Socket_Back on the chest; motion audit equal to the base. Gates against the base: 11 new rows (arm_R stretch
p99 as tier A, LOD0 triangles), 3 worse (far arm stretch), 23 equal to the base's LOD0.
