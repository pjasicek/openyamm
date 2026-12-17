# rob_outlaw: Outlaw / Cutthroat / Master Assassin (Rise of Baa 736-738), lane L9

## F1 and F5 installation on 2026-12-12

Installed b2421ae7 over 689e8f6b. Both hands close around the daggers during attacks. B has a continuous hood lining and cleaner wrist edges.
Run bash scripts/finish_audit.sh on the pre-F1 export. close_fingers.py follows the original visibility keys and leaves the rest of each clip intact. hood_patch.py repairs B and wrist_patch.py retouches the two cuffs. All 3,096 animation channels match the grip solve after that last paint pass. The original shared checks had 1,126 failing and 192 unverified rows. The new comparison in work/resume/final_shared has the same failure set. AttackRanged still brushes the torso. At the 1 cm threshold the left hand went from four to five frames and the right from three to two. Close-ups in fix_F1finala, fix_F1finalb and fix_F1finalc.
Winding clean on both copies. Desktop and Android textures checked. Actor validation refused no models.
The viewer switched 36 times with no failures. Composite viewer passed. Logs in
rob_recruit_claude/work/install_batch.pQanspp8/.

Earlier build notes below describe their individual revisions.

R route ([ORCHESTRATOR.md](../rise_of_baa/ORCHESTRATOR.md) §4.4) on the installed `mm6_thf.glb` (sha256 5031254a…, equal to
the lod_repair_claude/export; copies in `work/before/`, `base/`, `work/before_texpass/`; `rise_of_baa/scripts/l9_copy_base.sh`). Mesh, skin,
sockets and clips stay the base's; one new body layout, a 4K Meshy body paint per tier, region mask and ramps from the
new paint (`rob.json`, `scripts/tier_regions.json`; the lane L7 scripts with L9's `dark_floor`/`value_gain` additions).

## State (2026-12-11): installed, reinstalled with the collar fill

Installed 2026-12-11 (coordinator: "install rob_outlaw"; A and B read right against xm1208/xm1209, values 0.87-0.89
accepted) with `rise_of_baa/scripts/l9_install.sh outlaw <viewer props>`, then reinstalled the same day with the collar
fill (below): `tools/install_model.py export/rob_outlaw.glb --engine` -> `assets_source/engine/models/rob_outlaw.glb`
(sha256 689e8f6b9b359591fae4c6c3a9ed2e5f8f0798ff84e6b559778815961f1a26c9, equal to the gated export;
`review/gates/final/install_sha256.txt`; the first install was 3dbc3bb0..., `work/rob_outlaw_capesplit.glb`), runtime
copy in `assets_dev/engine/models/`. The daggers are installed the same way: `rob_outlaw_dagger.glb` (sha256
e3287ec3..., Ybasesword) and `rob_outlaw_dagger_left.glb` (dcf8f0b3..., Ybasedagger). The viewer is rebuilt from the
engine copy (`review/viewer/rob_outlaw_<t>_installed.glb`, check_viewer passed); the lease is released. Bindings: the
block `# >>> L9 outlaw` in `rise_of_baa/bindings_draft.yml` (`rise_of_baa/scripts/l9_bindings_outlaw.yml`: Outlaw 736,
Cutthroat 737, Master Assassin 738, scale 93.26, the BThief clips and events, both daggers as attachments; the header
carries the new sha). Composite row published (`work/row.json`), check_composite passes (54 rows ready, no console
errors; `rise_of_baa/work_l9_check_composite.txt`).
All-worlds validation after both installs (`rise_of_baa/scripts/validate_after_build.sh`,
`rise_of_baa/work_l9_validate_outlaw_trog.log`): 1378 descriptors on 416 models, 0 refused.

Coordinator's word on the open items: the sheath overhang filled with vest paint and the ragged dark shoulder tops (they
read as the mantle hem) are accepted; the background sliver between the mantle hem and the collar in side close-ups gets
a collar fill.

### Collar fill (2026-12-11, after the first install)

`scripts/collar_fill.py` (in `work/step4_build.sh` after `hide_cape_ab.py`; on its own `work/collar/collar_build.sh`
from `work/rob_outlaw_capesplit.glb`, then `l9_final.sh outlaw SKIP_REPAIR=1`). A closed band round the back of the
neck (60-300 degrees from the face, 7.5 cm below to 2.8 cm above the Bip01 Neck joint in Standing), one primitive per
LOD and shadow mesh (LOD0 25x5 grid, 496 triangles; LOD1 152; LOD2 52; LOD3 36):

- Shape: per angle and height just inside (0.8 cm) the first surface a ray from the neck axis meets, the vest below and
  the mantle above (body primitive or the head set past the neck skin), at least 0.5 cm off the neck skin; the gap
  heights take the nearest height's radius; a running minimum keeps it inside. The inner surface is 4 mm in along the
  outer surface's vertex normals (moved radially, the two slid along each other on steep steps and the background
  showed through thin wedges in the side view).
- Skin: per grid point (outer, inner and cap vertices share it) the inverse-distance blend of the 6 nearest LOD0 body
  and head-set vertices, head+neck lifted to at least 0.25 (the band belongs with the neck and the hem; a band cut at
  the gate's 0.2 head-obstacle mask is an open shell to the head-penetration gate).
- Paint: one vest texel per LOD layout (the vest straight behind the neck, 3 cm below the band), the body material and
  its tier mappings; tier C maps the band to the LOD's hidden material (C keeps its cloak). Shading normals point out
  and 10 degrees down (it sits in the hem's shade; straight out, the key light picked it out through the hem's teeth).
- Shots from the installed viewer (`work/collar/installed_shots.sh <lease token>`): `work/collar/before_after_crop.png`
  (first install, A, B in the back, left and right views), `work/collar/fill_sheet.png` (A, B close-ups; C unchanged),
  `work/collar/motion_a.png`, `motion_b.png` (Hit, Fidget, Attack2, Running, AttackRanged),
  `work/collar/death_sheet.png` (Death at the gate's frame 39, Dead). No background between hem and collar in
  any view; in the right view the mantle's underside now shows behind the band.
- Gates (`review/gates/final/`): winding 0 inverted (body and both daggers); shared gates 1126 FAIL rows against the
  base's 1146 and the first install's 1127 (`work/collar/gates_precollar/`), no new FAIL row (one fewer: Dead shadow2
  arm_stretch_p99); arm/hand gate as the first install; LOD1 0 body faces off their charts; check_viewer passed.
  The two head_penetration_mm rows (Death frame 39, LOD0 and its shadow mesh, 11.2 mm against 10) were already in the
  first install; the base's same frame is 9.4 mm.

## Candidate (2026-12-11): three-tier candidate with per-tier heads and the dagger prop

- Lease `engine:rob_outlaw` (owner rob_L9).
- Body UVs: Thief #0: 58.3 % → `work/uv_rob1.npz` 76.4 %, stretch 1.19, fragments 0.0 %. AO `textures/tp_ao_2k.png`.
- Meshy body retextures (10 credits each, all succeeded first time): A 01a2644e-4bdc-7259-9658-21213347533f, B 01a2644e-64c6-769f-9174-327fe70424cc, C 01a2644e-7d1c-76c7-888c-4e750794d30f.
- L1 released the fixed masters (04 cloak closed in every tier, C 02 black gloves). `value_gain` B 0.62 (value vs Maestro 0.58 → 0.97; A 0.90, C 0.91 unchanged). Regions: A cloak, leather, black, skin; B leather, purple leggings, mail and hood; C cloth, grey, skin.
- Head set before: ThiefHead_A (1K, 54.6 %, one material for every tier, no mask). The hands are in the BODY set (Thief #0,
  1533 triangles dominated by hand/finger joints); the head primitive (1510 triangles) is face, hood and neck only.
- Viewer `review/viewer/`, shots `review/shots_sheet_<t>.png`, Maestro `review/vs_maestro_<t>.png`.

## Per-tier heads (2026-12-11, coordinator decision 4: the Soldier route)

- Masters: L1's `references_hd/head/`, `head/tier_b/`, `head/tier_c/` → `scripts/prep_head_masters.py` →
  `requests/head_masters_<t>/` (alpha < 16 → 0, RGB zeroed under alpha 0).
- Layout (`texpass_head.json`, `work/head_uv.sh` through heavyslot): `work/uv_head1.npz` 1024, 11 charts, atlas 64.8 %,
  stretch p90 1.10, fragments 1.9 %. Three runs (default; sparrow 120 s × 8 runs; partuv_threshold 1.4) all gave the
  same 11 charts at 64.7-64.8 % (earlier runs in `work/before/uv_head1_v0*`, `uv_head1_v1/`): 0.2 points under 65 %.
- AO `textures/tp_head_ao_1k.png` (`work/head_ao.sh`). Upload `texturing/uv_head1_body_upload.glb` (head only).
- Meshy head retextures (`work/head_submit.sh`, 10 credits each, all succeeded first time; balance 7512 before, 7482
  after): A 01a264cd-922f-713d-a63c-2afcb4312e05, B 01a264cd-aca8-7744-bbd4-dc1cc282dac7,
  C 01a264cd-cb91-75fb-9c82-518cb6011065.
- `scripts/compose_head.py <t> meshy/retexture_head_<t>_v1` (normal tilt matched to `thf_head_normal_1k.png`),
  `scripts/head_tier_regions.py` (one region "cloth": hood and mask, identity ramps; skin, hair and eyes unmasked),
  `scripts/finalize_head.py` (gutter fill), in `scripts/build_candidate.sh`.
- `scripts/add_tiers.py ... heads=a:a,b:b,c:c`: ThiefHead_B/C cloned from A (and _LOD2/_LOD3 far clones), each with its
  own maps, mask and ramps; the four head primitives get KHR variant mappings (rob.json `head_material`).
- Hands (body set): `scripts/hands_tone.py a b c` on `textures/rob_<t>_raw_graded.png` (originals in
  `work/before/hands/`): A/B the skin of `hands_ref.png` (219,169,147 / 222,173,154), C black gloves (36,36,36).
- Value vs Maestro (`value_vs_maestro.py`, torso and legs): A 0.91, B 0.95, C 0.91: no grade needed.

## Dagger prop (2026-12-11)

- L1's masters `references_hd/prop_dagger/` → `scripts/prop_atlas.py` → `props/dagger_atlas.png`;
  `scripts/build_dagger.py` (Blender headless, L1's `build_dagger` dimensions, low poly, faces projected from the
  profile or front master) → `props/dagger_raw.glb`; `scripts/prop_lods.py` → `props/dagger_v1.glb` (Dagger, LOD
  triangles 540/324/188/108).
- The base thief held two daggers INSIDE its body mesh (126 triangles each, rigid on the joints Ybasesword (right hand)
  and Ybasedagger (left), scaled to 0.001 outside Attack/Attack2/AttackRanged). `scripts/fit_dagger.py` puts the new
  dagger on each joint's old dagger frame (tip direction, guard centre, guard width), so the base's solved fists hold
  it: `export/rob_outlaw_dagger.glb` (Ybasesword) and `export/rob_outlaw_dagger_left.glb` (Ybasedagger).
  `scripts/drop_old_daggers.py` removes the old dagger triangles from every body LOD and shadow mesh (in
  `build_candidate.sh`). Joints and their show/hide keys stay; the props should be bound to both joints.
- Grip gate (`scripts/grip_sheet.py`, from rob_devil_claude): right hand and left hand back of hand 0.0 mm in every clip
  (`review/grip/grip_dagger_v1.png`, `grip_dagger_left_v1.png`). Winding 0 on both props.
- Viewer props: rob.json `viewer_props` "<glb>@<joint>+<glb>@<joint>" (viewer_rob.py takes several props per tier).

## Final build and gates (2026-12-11, `rise_of_baa/scripts/l9_final.sh outlaw " L " " R " a=... b=... c=...`)

- Far-LOD repair run rob_outlaw_20261211_124907, step r25_12 accepted; `fix_variant_maps.py --all` gave every far
  material (body and head, B and C included) its own maps. Log `work/final.log`, results `review/gates/final/`.
- Winding 0 (body and both daggers). texture_quality: Thief_A 2048 75.8 %, stretch 1.19, fragments 0.0 %;
  ThiefHead_A 1024 64.8 %, stretch 1.10, fragments 1.9 %. lod_check LOD1/2/3 mean 3.4/4.1/4.7, p95 15.4/15.1/16.5.
  reduction_uv_audit: LOD0/LOD2/LOD3 0 escaping faces; LOD1 (projected onto the new layout by apply.py) Thief_A 331
  escaping (base 111), ThiefHead_A 15 (base 22): the lane-wide R-route LOD1 pattern (troll 210, soldier 162, gorgon 428). Shared gates FAIL 1144 against the base's 1146 (nothing new). arm_hand_gate
  as the base (Attack/Attack2 hand 0.0 cm where the base's old daggers gave 0.4-0.5 cm; Walk2 left hand 5.9 cm vs the
  base's 5.3 cm, same frame and frame count, the base's cloak contact). check_viewer passes.
- Shots `review/shots_sheet_<t>.png`, `_close.png` (head close-ups), `review/shots/dagger_<t>_*.png`, Maestro
  `review/vs_maestro_<t>.png`.
- Open: head atlas 64.8 % (0.2 under the target after three layouts); B's hood lining paints pale grey inside the
  opening (the masters show it in shadow); bind the dagger props to Ybasesword and Ybasedagger at install
  (actors.yml `sockets: dagger: Ybasedagger` stays the ranged release point).

## Review round 2 (2026-12-11, coordinator "not yet")

Texture steps after compose (in place on the `_raw_graded` paints, originals in `work/before/{hands,skin,lining}/`):
`hands_tone.py a b c` → `skin_grade.py a=85 b=85` → `hood_lining.py b 1.0 46` → `build_candidate.sh "a b c" a b c`.

- Arms (A, B): `scripts/skin_grade.py`: forearm/hand/finger triangles of the body set, skin-like or pale texels (bracers
  stay), scaled in linear RGB to the face paint's hue (median of the head paint's skin) at sRGB luminance 85. The face
  paint itself is pale (A 235,170,144) and renders at ~102 only in the hood's shade, so texture-to-texture matching left
  the arms at 2× Maestro; the luminance is set from the render. `scripts/skin_measure.py <t> <maestro>` (front shot,
  face rows 4-16 %, arms rows 22-62 %): see the report numbers below.
- Hood lining (B): the head primitive is the face, the black mask and the hood's inside (no back-facing hood faces);
  the hood's outside and rim are body component 0. `scripts/hood_lining.py` grades every head-set hood texel (not the
  mask) and the body hood triangles facing the hood's axis (294) to the master's interior hue at luminance 46 (A's
  lining paint is 47).
- Cloak (A, B), investigated, NOT changed (`scripts/cloak_probe.py`, `scripts/cloak_test.py`, shots
  `review/shots/cloaktest_{a,b}_*.png`, sheet `work/cloak_test/sheet.png`):
  - Geometry: the cloak is connected component 0 of Thief #0 (2589 of 8128 triangles; LOD1 1637), one piece with the
    hood's outside and neck. Cutting by dominant joint (Head/Neck stay) keeps a 990-triangle hood with a short mantle
    (down to y 1.45) and removes 1599 cape triangles. The body under it is closed: rays from the body axis at
    y 0.95-1.45 hit body first in all 36 directions; the torso, shoulders and upper arms are complete (LOD0 and LOD1
    have the same components).
  - Paint: missing. Every L1 body master of A and B shows the cloak (conformed to the base silhouette), so Meshy
    painted the back, shoulders and upper arms blind: A's back and upper arms are a brown-orange smear, B's back a
    purple smear. No master shows them, so neither projection nor grade can paint them from the masters.
  - Cost to do it properly: new L1 body masters for A and B without the cloak (Codex, no Meshy credits), then one Meshy
    body retexture each on the existing upload (A, B: 10 credits each, 20 credits), then the per-tier hidden cape
    material (as rob_dwarf_claude/scripts/hide_horns_c.py) on every LOD and shadow mesh; C keeps the cloak.

Round 2 build and gates (`work/final2.log`, lod repair run rob_outlaw_20261211_132943, r25_12 accepted, export sha256
4acb4d04… before the repair): winding 0 (body, both daggers); texture_quality unchanged (Thief_A 75.8 %, ThiefHead_A
64.8 %); lod_check LOD1/2/3 mean 3.2/4.0/4.5, p95 15.3/15.0/16.2; reduction_uv LOD1 Thief_A 331 escaping (base 111),
ThiefHead_A 15 (base 22), far LODs 0; shared gates FAIL 1144 vs base 1146; arm_hand as base (Walk2 left hand 5.9 vs 5.3 cm);
check_viewer passes. Value vs Maestro (torso and legs): A 0.95, B 0.99, C 0.91. Skin (`skin_measure.py`, front shot,
arm sample 33-34 px): A arms lum 102 vs face 102 (arms/face 1.00; Maestro arms 90, ours/Maestro 1.14; before 184,
2.05); B arms 102 vs face 106 (0.96; Maestro 80, 1.28; before 179, 2.24).

## Cloak removal, step 1 (2026-12-11, user approved: A and B lose the cloak, C keeps it)

- Cut: `scripts/cloak_cut.py` (one definition for the renders and step 4's hidden-cape material). The cloak is the
  LOD0 body component holding the Cloak_* joints (2589 triangles, one piece with the hood's outside and the neck); a
  vertex is hood when its dominant joint is a Head/Neck joint; a triangle is cape unless its three corners are hood.
  Far LODs and shadow meshes take each vertex's label from the nearest LOD0 body vertex. Head-set primitives (face,
  mask, hood inside) are never cut. Cape triangles: Thief 1599 (of 7876 without the old daggers), LOD1 1117, LOD2 891,
  LOD3 446; Thief_Shadow 1600, LOD1 shadow 1111, LOD2 shadow 892, LOD3 shadow 447. Kept: the hood and a short mantle
  (990 triangles, down to y 1.45 m).
- Cameras: the base masters (`mm6_thf_rebuild_claude/references_hd/`, 1024 x 1536) are Codex images the base mesh was
  built from; no camera exists. `scripts/nocloak_fit.py` fits one orthographic camera per view on the masters' alpha
  (outline_fit.py's own scale/offset fit) at the true directions Meshy's multiview retexture reads (front 0, back 180,
  left +90, right -90, level; the three-quarter's azimuth searched: -30): `work/nocloak/cameras.json`, helpers
  `scripts/nocloak_cam.py`. Silhouette IoU of the base mesh against its own masters: 00 0.950, 01 0.935, 02 0.899,
  03 0.849, 04 0.822. A free search of azimuth and elevation per view (`--free`, `work/nocloak/cameras_free.json`)
  reaches only 0.963/0.957/0.916/0.871/0.866 with contradictory angles (front -9 deg from 10 deg above, back 181 deg
  from 6 deg below): the side masters differ from the mesh in shape (hood, hem, feet), not in camera.
- Renders: `scripts/nocloak_render.py` (Blender Workbench, studio light, the GLB's own paint, bind pose, LOD0 colour
  meshes, transparent) of `work/nocloak/base_nocloak.glb` (base, old daggers dropped, cape cut) into
  `references_hd/nocloak_base/` and of the uncut base into `work/nocloak/uncut/`; `work/nocloak/render.sh`.
  Gate: `scripts/nocloak_gate.py` (sheet and json in `references_hd/nocloak_base/`, alphas `<view>_alpha.png`).
- Gate (`references_hd/nocloak_base/gate_sheet.png`, `gate.json`): the cut removes pixels only inside the cape area
  (0 px outside it in every view) and the no-cape outline equals the cloak render's outline everywhere outside the
  cape area (0 px differ). The cloak render against the base master (the mesh against its Codex image): IoU 00 0.950,
  01 0.934, 02 0.899, 03 0.849, 04 0.822; largest outward deviations per band 9-63 px (feet 43-63 px in every view;
  hood and shoulders 46-51 px in the side views, whose hood the mesh has taller and pointed). Blender's alpha matches
  the fit's raster (same IoU to 0.001), so the camera conversion is exact.
- What the renders show without the cape: the base paint under it was never meant to be seen. Front: the vest's upper
  half (chest and shoulders) is a dark green-black smear without studs; the sleeves are plain green. Back: a black
  blob over the shoulder blades and a brown smear over the hips. The cut leaves the hood with a short mantle whose
  lower edge is a ring of ragged triangles round the neck and shoulders. L1 should paint the new A/B masters from
  Maestro (A: sleeveless leather vest, bare tanned arms; B: leather harness), not from these colours; the arms are
  the mesh's sleeved arms (no sleeve geometry to remove: bare arms are paint).

## Round 3 (2026-12-11): grip audit thumb, pale seams and specks

- Thumb (grip audit rows 22/23, `rise_of_baa/grip_audit_20261211.md`: thumb 1.2 cm R / 1.4 cm L off in Attack2,
  limit 0.8 cm). Attack, Attack2 and AttackRanged (R) and Attack and Attack2 (L) all failed, at the ends of the window
  where the daggers show (the dagger nodes' STEP scale keys: 0.067-0.667 s, Attack2 0.067-0.533 s): the thumb closed
  after the dagger appeared and opened before it was hidden, and at the held pose it lay over the index (sunk 0.6 cm
  into it) 0.7-1.0 cm off the grip, so it lost the index when the fingers opened. `scripts/thumb_solve.py` (held pose,
  Attack2 0.3 s): one extra Thumb1 rotation onto the grip, R 9.5 deg (grip gap 0.72 -> 0.08 cm, index penetration
  0.58 -> 0.00), L 12.7 deg (1.01 -> 0.13 cm, 0.65 -> 0.08), in `thumb_delta.json`. `scripts/thumb_hold.py` (in
  `build_candidate.sh` after drop_old_daggers): Thumb1-3 held within 4 deg of the held pose on the keys bounding the
  shown window, constant-speed close from the clip's first key and open to its last key (both kept), and the extra
  rotation at full strength on the window, ramped to nothing at the clip ends. Only the thumbs of those five clips
  change (every other joint and clip identical); thumb tip speed 65 -> 64 cm/s, peak acceleration 17 -> 28 m/s2 (R
  Attack; the close fits in the two keys before the dagger shows).
- Pale seams: hands_tone/skin_grade/hood_lining edited texels whose centre lies in a selected triangle, but
  gutter_fill counts every texel a triangle touches as island, so the chart-border texels kept the old pale paint
  (A body arm borders +78 luminance, B body +27, B head lining +45): dashed pale lines along every hand seam and B's
  hood-lining seams (the "pale flaps beside B's mask" of round 2). `scripts/border_fill.py body|head <tiers>` (last
  texel edit): every touched, uncentred texel takes the nearest centred texel's colour.
- Pale specks: skin_grade.py's opening dropped the 1-2 px tips of thin hand triangles (left at the old 178-220
  luminance); it now drops only pieces under 12 texels whose triangle is not mostly skin. Hand and finger triangles
  brighter than their neighbours by > 25: 113 -> 0 (A; 11 forearm triangles remain, bracer paint).
- Texture order now: `hands_tone.py a b c` -> `skin_grade.py a=85 b=85` -> `hood_lining.py b 1.0 46` ->
  `border_fill.py body a b c` -> `border_fill.py head a b c` -> `build_candidate.sh "a b c" a b c` -> `l9_final.sh`
  (`work/retex3.sh` redoes the edits from the round-2 backups, `work/rebuild3.sh` the build and gates).
- Candidate rebuilt with the thumb fix and the seam/speck fill: `export/rob_outlaw.glb` (sha 09ef82fa...), gates in
  `review/gates/final/` (winding 0, texq Thief_A 75.8 % / ThiefHead_A 64.8 %, LOD1/2/3 p95 15.2/14.9/16.1, LOD1
  escaping 331 body / 15 head, shared FAIL rows 1145 vs base 1147, arm-hand Attack/Attack2 hand 0.0 cm, viewer check
  passes); grip audit `run_one.sh outlaw_R|outlaw_L` PASS; Attack2 close-ups `review/grip_audit/outlaw_{R,L}_attack2_closeups.png`.
- Found on those close-ups after the rebuild: A's wrists show a pale band below the bracer (Meshy's pale forearm patch,
  luminance 109 after the single-gain grade against the hands' 85). `skin_grade.py` now also flattens the broad
  lightness (local mean pulled to the target): the largest pale forearm patch went from 1225 texels to 46. Applied to
  `textures/` (retex3.sh) but NOT yet in the export; the textures that match the export are in `work/before/round3/`.
  A's upper arms (not in the grade region) are still Meshy's pale paint; hidden by the cloak now, they are repainted
  in step 4.

## Step 4: no cloak on A and B (2026-12-11)

- Masters: `references_hd/nocloak_a/`, `nocloak_b/` (B hashes checked before upload: 00 5209ea77, 01 7ea42bef,
  02 6bf7b439, 03 23eeb9eb, 04 60d28e7c), prepared by `scripts/prep_nocloak_masters.py <tier> [views|none]` into
  `requests/masters_<tier>_nocloak/`: alpha < 16 -> 0 with RGB zeroed; A's painted sheath overhang (views 00 01 03,
  about 30 px past the mesh sheath; mesh sheath rasterised with `work/nocloak/cameras.json`) filled from the vest
  around it (membrane fill), not made transparent: the overhang lies inside the figure's silhouette, so a hole would
  have been wrong there. B's sheath already matched the mesh (8 px), so B ran with `none`.
- Upload: `texturing/uv_rob1_body_nocloak_upload.glb` (`scripts/nocloak_upload.py`: the body upload minus
  cloak_cut.py's cape, hood and short mantle kept; 6529 of 8128 triangles), original UV.
- Jobs (meshy-7, 4K, PBR, views 01 03 02 04): `retexture_body_a_nocloak_v1` task 01a265a3-5723-7777-9899-2610af4c6b92,
  `retexture_body_b_nocloak_v1` task 01a265a8-109b-7573-9615-cc9fc493827a; 10 credits each, balance 7262 -> 7242.
- Texture steps (`work/step4_compose_a.sh`, `work/skin_by_joint.py a`, `work/step4_compose_b.sh`; the cloaked sets
  are in `work/before/cloak_a/`, `cloak_b/`): compose_tier (rob.json value_gain a 0.94, b 0.47) -> B only
  `scripts/hood_value.py b 1.319` (hood and mantle back at 0.62: the B gain had turned Maestro's light grey hood dark)
  -> hands_tone -> skin_grade (`a=85+upper`: A's bare upper arms and clavicles join the grade; `b=85`) -> B only
  hood_lining 1.0 46 -> border_fill body (and head for B).
- `skin_grade.py` now sets each skin texel to the target colour times its own detail (local level flattened 85 %,
  chroma detail at half strength) instead of one gain: with the upper arms in, the single gain had turned A's hands
  pink. Pale greys count as skin on hand triangles only. A skin luminance by part: hand 89, forearm 84, upper arm 84,
  clavicle 84.
- `scripts/hide_cape_ab.py` (after the far-LOD repair): every primitive with cape triangles (LOD0-3 and the four
  shadow meshes) split into the rest and the cape; the cape's default material and its A and B mappings are a hidden
  copy of its own material (Thief_Hidden, Thief_LOD2_Hidden, Thief_LOD3_Hidden: MASK, base colour alpha 0, dropped in
  the colour and shadow passes), C keeps its cloak. Cape triangles: LOD0 1599, LOD1 885, LOD2 859, LOD3 422; shadow
  1600, 1111, 860, 423.
- `scripts/lod1_rebuild.py` (in `build_candidate.sh` after thumb_hold; MeshLab venv): LOD1's body rebuilt from LOD0,
  split by (position, UV) so every chart is its own piece, MeshLab's texture-aware collapse with the borders locked
  (3986 triangles as before), corners mapped back to LOD0 vertices. LOD1 body faces off their charts 331 -> 0.
- Build: `work/step4_build.sh` (build_candidate, l9_final REPAIR_ONLY, hide_cape_ab, l9_final SKIP_REPAIR);
  `work/step4_round3.sh` is the last run (build, B shots, grip close-ups).
- Export `export/rob_outlaw.glb` sha256 3dbc3bb0... Gates (`review/gates/final/`), candidate vs base: shared FAIL rows
  1129 vs 1148; winding 0 (body and both daggers); texq Thief_A 75.8 %, ThiefHead_A 64.8 %; lod_check LOD1/2/3 mean
  1.5/2.8/3.7, p95 7.2/11.2/15.1; reduction_uv LOD1 body 0 (base 111), head 15 (base 22); arm-hand: hand 0.0 cm in
  Attack and Attack2 (base 0.4-0.5), other rows as the base; check_viewer passes (36 switched, none failed).
  reduction_uv's rows for Thief_LOD2_Hidden / LOD3_Hidden (859 / 422 "escaping") are the never-drawn A/B cape checked
  against the rest's footprint; before the split (`work/nocloak/reduction_uv_presplit.log`) LOD2 and LOD3 have 0
  escaping, which is what C draws.
- Grip: `run_one.sh` outlaw_R PASS (worst Attack 0.126), outlaw_L PASS (worst Attack 0.105); textured close-ups
  `review/grip_audit/outlaw_{R,L}_sheet.png`: thumbs over the grip, even skin from hand to bracer.
- Value vs Maestro (value_vs_maestro.py, maestro/ours): A 0.89 (front 0.83, quarter 0.76, right 0.75, rear 1.05, back
  1.08), B 0.87 (0.79 0.71 0.81 1.03 1.03), C 0.91. The front views are brighter than Maestro's, the back views
  match; a lower gain would push the back views past 1.1. Skin below the face (`work/nocloak/skin_px.py`): A 0.96 of
  Maestro, B 1.17 (B's set also counts boots and belts).
- Open: from a level side view (head close-up) a sliver of background shows between the mantle's jagged hem and the
  vest collar; the shoulder tops of A carry ragged dark vest paint where the cape lay.
