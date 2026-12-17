# rob_soldier: Soldier / Guard / Lieutenant of Baa (Rise of Baa family 1, lane L6)

**Installed v8 on 2026-12-12.** See the final section for the 12 December coif, paint and arm changes.

Original R route on the installed MM6 Guard (`assets_source/worlds/mm6/models/mm6_gua.glb`, sha256 658c2531…, equal to
`lod_repair_claude/export/mm6_gua.glb`; copies in `work/before/` and `base/`). Mesh, skin, sockets, clips and LODs are
the base's; each tier gets its own 4K Meshy retexture on one new body layout, with a region mask and ramps from the new
paint on top. Skins `rob_soldier_a/_b/_c` (KHR variants renamed from `gua_*`). Maestro sets: A xm1205 (703), B xm1206
(704), C xm1207 (705). Installed 2026-12-11 (user approved the R pilot; `work/install_l6.sh`): `assets_source/engine/models/`
`rob_soldier.glb` (sha256 0ddfc09f…), `rob_soldier_spear.glb` (9714ec26…), `rob_soldier_glaive.glb` (4aeb19c5…),
cooked into `assets_dev`; review viewer rebuilt from the engine copy (`work/viewers_installed.sh`, check_viewer 36
switches, 0 errors); composite row `work/row.json` (`scripts/write_rows.py`) published, check_composite clean (28
families, `review/gates/composite/`). Draft binding in `../rise_of_baa/bindings_draft.yml`.
v2 installed 2026-12-11 on the coordinator's word (`work/install_v2.sh`; winding 0 inverted): `rob_soldier.glb` is now
`export/rob_soldier_v2.glb` (sha256 cb0fdd79…, the finger curl of "Grip audit" below; `export/rob_soldier.glb` is the
same file, the 0ddfc09f… export is `work/before/rob_soldier_pre_grip.glb`); viewer rebuilt (check_viewer 36 switches,
0 errors), row republished, check_composite clean (33 families, `work/check_composite_v2.json`).
v3 installed 2026-12-11 by the grip lane: `rob_soldier.glb` is now `export/rob_soldier_v3.glb` (sha256 92987fb2…; the
left hand round the haft in Attack and Attack2, clear of both props in AttackThrust; see "Left-hand support fix"
below; the v2 export is `work/grip/rob_soldier_export_before_grip.glb`).
v4 installed 2026-12-11 by rob_POLISH2 on the orchestrator's go (`work/polish/install_emblem.sh`, log
`work/polish/install.log`): `rob_soldier.glb` is now `export/rob_soldier_v4.glb` (= `export/rob_soldier.glb`, sha256
cb7016e2…, cooked 44c99abe…; round e17 of `../rise_of_baa/polish_soldier/`): tier A's griffin in Maestro's indigo
with the quilting through it, B's pale lavender in the tunic cloth without the black halo, the red smear above A's sash
cleaned; meshes, skins, clips and the v3 hand fix byte-equal. Winding 0 on both copies, all-worlds actor validation
1378 descriptors on 416 models 0 refused, viewer rebuilt from the engine copy (check_viewer 36 switches, 0 failed).
Sheet `review/emblem_before_after_e17.png`.

## Original three-tier installation on 2026-12-11

| Tier | Masters | Meshy | Paint |
|---|---|---|---|
| A Soldier | passed round 3, touched up (below) | `retexture_body_a_v1`, 10 credits, task 01a261e3-696d-7326-a8b1-db16c2c19b43 | done; griffin, sash, smears and trouser stripe fixed by texture edits (below) |
| B Guard | passed round 3, touched up (below) | `retexture_body_b_v1`, 10 credits, task 01a261e0-10a1-7652-a4f2-135481b4bb55 | done; griffin, sash and trouser stripe fixed by texture edits (below) |
| C Lieutenant | passed (L1 outline fit applied, `references_hd/tier_c/outline_fit.json`) | `retexture_body_c_v1`, 10 credits, task 01a260f5-2ec7-7503-96c0-5fd9b92466e9 | done; doubled trouser stripe fixed by a texture edit (below), no second draw |
| Heads A/B/C | `references_hd/head/{,tier_b/,tier_c/}clean/`, passed 3/3 with notes (`head/reviews/`) | `retexture_head_{a,b,c}_v1`, 10 credits each, tasks 01a263c0-c194-7155-b990-03ae3f0bab9d, 01a263c0-dc51-7350-88a3-579222702363, 01a263c0-f7c5-740a-a9c4-7d26dba9079f | done; coif projected from the masters (below) |

## Route and scripts (`scripts/`)

1. `copy_base.sh` (base copies), `setup_texpass.sh` (texpass toolkit from `mm7_m258_texpass_claude`, `texpass.json`).
2. Body layout `work/uv_rob1.npz` (LOCKED: the C paint belongs to it): PartUV + seam pass + sparrow, 23 islands,
   atlas 60.9 → 74.4 %, stretch p90 1.20, fragments 0 %. Upload `texturing/uv_rob1_body_upload.glb`. The 1K head set
   has its own layout since 2026-12-11 (`texpass_head.json`, `TEXPASS=texpass_head.json` for dump/uv/bake_ao/apply):
   `work/uv_head1.npz` (LOCKED: the head paints belong to it), 86 charts, atlas 48.7 → 76.7 %, stretch p90 1.14,
   fragments 3.1 %; upload `texturing/uv_head1_body_upload.glb` (Guard #1 only).
3. Masters: `requests/masters_<t>/` (copies of the passed set, RGB zeroed under alpha 0); request
   `requests/retexture_body_<t>.json` (meshy-7, original UV, PBR, 4k, front/left/back/right).
4. `compose_tier.py <t> meshy/<job>`: colour 4K → 2K once, normal (+Y, base tilt), metal/rough with AO, gentle grade.
5. `tier_regions.py <t>` with `tier_regions.json`: region mask from the NEW paint (boots, red cloth, plate and mail)
   and ramps fitted to the tier's masters. Heads: see "Per-tier heads" below (`head_regions.py`, which put ramps on
   the base head paint, is retired).
6. `build_candidate.sh "<painted tiers>" <a> <b> <c>`: regions, head, `finalize_maps.py` (gutter fill last),
   `apply.py` (layout, LOD1 projection, far-LOD map transfer), `add_tiers.py` (per-tier maps and ramps, variant names),
   `export/rob_soldier.glb`, viewer (`viewer_rob.py`: ramps baked, tier prop on Xbase).
7. Final build after A/B: rerun `../lod_repair_claude/scripts/repair.py --source export/rob_soldier.glb`, then
   `fix_variant_maps.py --all` (LOD playbook §7), then the gates again.

Tier C stripe fix (orchestrator 2026-12-10: texture edit before a second draw). The passed masters disagree on where
the stripe runs (front view: front of the leg; side view: middle of the side) and Meshy painted both, about 33 deg
apart round each leg (`stripe_bands.py`). `stripe_fix.py <4K in> <4K out> [theta half]` works on the 4K paint before
the single downsample: per leg (trouser triangles by dominant thigh/calf joint), angle round a height-smoothed leg
centre; both bands repainted as the slice's cloth colour plus a mirrored-tiled weave patch, one clean stripe at 24 deg
(half width 9, 2 deg soft edge) in the clean band's colour; boot leather (hue 8-45, value <= 0.6) and anything below
y 0.215 (boot top, `stripe_cuff_probe.py`) kept. Output `work/paint_c_fix/` (the job's other maps copied), then
`compose_tier.py c work/paint_c_fix` and `build_candidate.sh c c c c`. The boots region gained `val [0, 0.6]` so the
stripe's orange above the boot top stays cloth (it showed as a beige cuff). Old maps in `work/before_stripefix/`.
Shots: `review/stripe_fix_c.png`, `review/stripe_fix_c_close.png`; crops `review/paint_c/stripe_zoom*.png`.

Tier A thrust `AttackThrust` (orchestrator point 3). Search: `anim_library/index.json` (`build_anim_index.py find
--text/--weapon`), LoMM SOLDIER (`work/donor/LoMM_SOLDIER.abc`, stick sheet `review/donors/lomm_soldier.png`: no
two-handed polearm thrust), RPG humanoid_set `2Hand Spear.glb` (`review/donors/rpg_spear_*.png`); chosen
2HandSpearAttack1 (low lunge). Chain `scripts/thrust/build_thrust.sh <v> t0 t1 t2 t3 [yaw]` (job
`work/thrust/thrust_<v>.json`): `donor_attack.py` on the B_* renamed body (`rename_bones.py`; 60 fps keys, the 30 fps
keys let the right foot dip 19 mm between keys), `align_spear.py` (right hand turned so the shaft points forward,
pitch 0, yaw 30 deg toward the body's middle, forearm takes 60 % of the twist), `attack_grip.py` (the base's follow-up 5
solver, patched: left hand 0.28-0.55 m AHEAD of the right fist as Maestro's xm1205 frames, hand targets low-passed,
roll continuity; `GRIP_GAP` env), `retime_return.py` (the clip runs to the end of the thrust, 0.425 s, then plays the
way out backwards with time weights 1 + 5 x tip speed/peak: the donor's own recovery pulled the butt through the hips
and the left forearm into the belly), `floor_fix.py` (pelvis lift at 120 Hz where the soles dip). Accepted (orchestrator, 2026-12-10): v14 (`REACH="0 0.02 0.09 0.05 0.2 0.6 0.8" GRIP_GAP=0.28`, yaw 30, helpers
re-keyed), copied to
`work/thrust/thrust_accepted.glb`; `build_candidate.sh` grafts it onto the export (`claude_shared/graft_clips.py`).
Versions v1-v8, their gates in `review/gates/thrust_v*/`, sheets `review/thrust_v*.png`.

Helper fix (2026-12-10): v8 as first grafted left the half-joint helpers `UpperArm_H`/`Forearm_H` frozen at frame 0
(`scripts/thrust/helper_probe.py`: 23 deg while the upper arm turns up to 100 deg; the chop's helpers follow at half).
`build_thrust.sh` now re-keys them (`scripts/thrust/helper_keys.py`, a copy of the base's rule) and `elbow_solve.py`
keys them by the same rule. With honest helpers v8's left arm edge stretch max is 5.1 (it read 3.7 through the frozen
helper). Earlier exports kept in `work/before/` (v8 stale helpers, v8 re-keyed `thrust_accepted_v8h.glb`).

Elbow solve, orchestrator point (1) (forearm <= 2 cm, no row worse than the chop): not reached with the hand kept on
the shaft. Tried, every candidate gated (`scripts/thrust/gate_one.sh`: shared gates, `vs_chop.py` row comparison,
arm and hand gate; `left_grip_probe.py`: left palm to shaft axis, v8 <= 5.5 cm during the blow):
- `elbow_solve.py` swing of the elbow about shoulder-wrist (v9-v11, v18, v20): the elbow only clears the belly past
  the shoulder's range: unbounded 1.6 cm with upper arm roll 100 and stretch 6.4; bounded (roll <= 58-66) 3-6 cm.
- hold further out (`reach_forward.py`, right wrist moved before the left grip, `REACH` in `build_thrust.sh`; v12-v17):
  v14 (+9 cm forward, yaw 30) forearm 3.9 cm, palm 6.7 cm off the axis; v17 (12 cm forward, 6 cm down, yaw 40)
  forearm 1.3 cm and the wrist flexion rows pass, but the left arm cannot reach the shaft there: the palm is 13.6 cm
  off the axis through the blow (the hand lets go), so it is not taken.
- hinge fix (the upper arm turned about itself so the elbow bends in its hinge plane): fixes both elbow-plane rows
  (v19), on v14 it pushes the left upper arm roll to 63 (v21).

Round-3 touch-ups of the A/B masters (orchestrator 2026-12-10, from `references_hd/reviews/round3/`):
`scripts/touchup_masters.py <references_hd>` starts from `raw/round3_pre_touchup/` (A) and
`tier_b/raw/round3_pre_touchup/` (B), never changes the alpha (asserted), and writes the live masters. One boot-top row
per tier (the median: A 1128, B 1166, `boot_probe.py`) by a per-leg vertical warp; the turned-down cuff on A 02 (from A
01) and B 01 (from B 02); B 02's left-leg stripe straightened (edge-strip copy of the clean rows) and its boots matched
to B 01's brown-red. A 01's ring round each upper arm: removing it left a patched sleeve (attempt kept in
`review/touchup/a01_ring_attempt.png`), so the orchestrator chose to keep it and paint it on A 02-04 (`ring_band.py`:
the 01 ring mapped in each arm's own frame, sleeve pixels only). Hashes in `creature_3d_progress.json`
(`references_hd.touchup_round3`). Sheets `review/touchup/` (`a_rings_four_views.png`, `*_after.png`). Request masters
by `prep_masters.py` (RGB zeroed under alpha 0).

A/B paint fixes (texture edit on the 4K paints before the single downsample, as C's stripe fix): Meshy left out the
chest griffin on both tiers and, on A, smeared the sash red over the quilting and darkened the back hem.
`decal_masters.py <t> meshy/<job> work/paint_<t>_fix` projects the tier's masters orthographically onto the body in
the Standing pose (`master_projection.py`: scale from the soles to the helmet top, side views centred on the body's
depth; overlay of all four views `review/touchup/projection_check_a.png`): the griffin pixels (front master) feathered
onto the chest with half the paint's fine high-pass; paint red where the master has none takes the master's colour
(front and back; the side masters only on the tunic's own cloth above 0.8 m, since their hanging arm and fist cover
the torso); sash red where the paint has none and skirt texels far darker than the master take the master's colour
(front and back only). Arm triangles never take a torso master pixel. Then `stripe_fix.py <in> <out> 24 9 -179 52`:
Meshy scattered stripes over -65..+45 deg and left orange-pink flecks on the calf backs, so everything round the leg
but the front-inner quarter is repainted as cloth, with one stripe at C's 24 deg; boot leather counts only in connected
patches of 4000 texels or more (smaller leather-coloured specks are the flecks). Then `compose_tier.py <t>
work/paint_<t>_fix`. All of it is `work/rerun_ab_fix.sh`. The sash region takes saturation >= 0.65
(`add_ab_regions.py`), which keeps the hands skin (`hand_paint_probe.py`). Leg check `review/touchup/stripe_check_ab.png`.

Far LODs (step 7, 2026-12-11): `work/run_lod_repair.sh` (`LOD_REPAIR_PYTHON` = `lod_repair_claude/venv`, which has
pymeshlab; run `lod_repair_claude/work/rob_soldier_20261211_000038/`, accepted r25_12, triangles
9781/4889/2439/1220), then `fix_variant_maps.py <r25_12.glb> work/rob_soldier_lodfix.glb --all --param
<r25_12.built.glb>` (B and C bodies get their own far maps, the heads follow the default). Pre-repair copy
`work/before/rob_soldier_abc_pre_lodrepair.glb`. `work/final_gates.sh` takes it as the export, rebuilds the viewer and
runs every gate into `review/gates/final/`.

Glaive for tiers B and C (Maestro's xm1206/xm1207): built without Meshy from L1's profile master
(`references_hd/prop_glaive/01_profile_full.png`) by `scripts/build_glaive.py`: turned shaft, butt cap, collar and
socket from the image's radius profile; four-sided diamond top spike (thickness 0.75 of its width, as 03_head_edge);
the crescent blade and the hook as traced outlines with a knife edge and a 20 px bevel to a 6 mm flat; every vertex
UV'd to its own place in the master (2048x512 crop, gutter filled), so the paint, light edge band and collar are the
master's. Frame: the halberd's shaft axis, butt on butt, shaft radius the halberd's (the fist's), crescent towards the
halberd's axe side (the chop's leading side, `scripts/halberd_plot.py`), 1.95 m (native frames read 2.0-2.3 m against
the body). LODs 798/416/224/142 tris (halberd 412/284/104/44). `props/rob_soldier_glaive_v1.glb`
(`props/build_glaive_v1.json`), engine copy `export/rob_soldier_glaive.glb`; sheet `review/props/glaive_v1.png`
(`render_glaive.py`), viewer shot `review/props/glaive_viewer_c.png`.
v2 (reviewer r1, `references_hd/prop_glaive/reviews/r1.md`): two-tone shaft as Maestro's frames (dark iron, the
socket's colour shaded by the pale shaft's light, from 0.53 of the length to the collar, with a 10 px ferrule step of
1.12 x radius where it starts; a second yellow-green ring, half the collar's width, at 0.37); blade lobes 10 % wider off
the socket, their dark face x 50/63 (#3f3f40 to about #323233), the light edge band kept. Length: r1 asked 2.15 m with
the length added at the butt only; with the grip kept that puts the butt 67 mm into the floor in Standing
(`prop_floor_probe.py`: the halberd's butt is 131 mm up), so 0.11 m went in after the butt cap: 2.06 m, butt 22 mm above
the floor in Standing and 6 mm in Hit. LODs 826/452/224/142. `props/rob_soldier_glaive_v2.glb`
(`build_glaive_v2.json`, painted profile `_painted_profile.png`), sheet `review/props/glaive_v2.png`; v1 export copy in
`work/before/rob_soldier_glaive_v1_export.glb`, v1 script `work/before/build_glaive_v1.py`.

Spear for tier A: `props/rob_soldier_spear_v1.glb` = `xeen_orc_spear` (installed) fitted rigidly onto the halberd's
shaft axis, butt on butt (`fit_spear.py`, `props/fit_spear_v1.json`); engine copy `export/rob_soldier_spear.glb`.

## Per-tier heads (2026-12-11)

Masters: `prep_head_masters.py a b c` writes `requests/head_masters_<t>/` from the passed clean/ copies: RGB zeroed
under alpha 0; B 01_front's corner blob (0,0)-(4,4) set to alpha 0; A's vertical dome highlight compressed per row
above the brim (`review/head/prep_a.png`). Test projection of C (`head_projection.py`, `review/head/proj_c_p1.png`,
`proj_c_p6*.png`): at a cosine blend the lame lines double at all four diagonals, at power 6 they step at the front
diagonals; C's request therefore sends its left view flipped as the right view (`work/head_requests.py`; the passed
right master is kept in `work/before/head_route/`). Requests `requests/retexture_head_<t>.json` (meshy-7, original UV,
PBR, 4k) on `texturing/uv_head1_body_upload.glb`; `work/head_submit.sh`.

The coif problem: the head's coif is two sheets and the outer one faces inward, so the engine culls it and shows the
inner sheet. Meshy painted the outer sheet and left the visible one a plain inpainted coif (no quilting, mail or
lames) with the front's eye opening ghosted on the back; the base head has the same fault (`review/head/diag_base.png`).
So:
1. `compose_head.py <t> meshy/retexture_head_<t>_v1`: colour 4K → 1K once, normal 4K → 1K (+Y, base head tilt),
   metal/rough (R head AO, G roughness ≥ 128), gentle grade (fine 1.0, local 0.3, AO 0.5, contrast 1.04, sat 1.05).
   Head AO: `work/head_ao.sh` (bake on the head layout), then `head_ao_fix.py` flattens it on the coif (the culled outer
   sheet occluded the visible one and its openings baked as bright blobs).
2. `head_decal.py <t> 6`: the masters projected onto the visible coif (bind pose; each view fitted on the helmet top,
   brim height and brim width; back faces culled in every depth buffer; weight max(0, n.d)^6 for narrow seams; skin
   pixels never paint; C's sides from its left view) and onto the face below the eyes (y < 1.668 m), replacing the
   Meshy paint there; helmet, face and eyes keep Meshy's. Before/after: `review/head/diag_<t>_v1.png` (Meshy only),
   `diag_<t>_v5.png` (final), unlit renders at 0-315 deg in 45 deg steps with the body round the neck
   (`head_tex_render.py`).
3. `head_tier_regions.py <t>`: R helmet and G coif from the gated base head mask carried texel by texel to the new
   layout (`head_carry.py` does the same for any image), helmet weight dropped on skin-painted texels and on mostly
   non-helmet triangles (the base mask's rivet rule left grey-blue dots on the forehead); ramps per tier and region
   matched to the tier's head masters (coif fitted on the visible sheet only). `finalize_head.py` gutter-fills.
4. `build_candidate.sh` applies the body layout, then `TEXPASS=texpass_head.json apply.py` the head layout with tier A's
   head maps (LOD1 head projected, far maps transferred), and `add_tiers.py` gives GuardHead_B/C their own head maps,
   masks and ramps. Then the far-LOD repair and `fix_variant_maps.py --all` (every tier's head now has its own far
   maps) and `final_gates.sh`: all in `work/head_build.sh`.

Neck seam (`review/head/heads_sheet_abc.png`, `diag_<t>_v5.png`): A's quilted coif meets the gambeson collar, B's mail
coif the silver mail tippet, C's lames the dark riveted collar (reads as a gorget); no gap or colour jump.

## Checks (final three-tier export, 2026-12-11; `review/gates/final/`, sha256 in `sha256.txt`)

| Check | Result |
|---|---|
| texture_quality body | atlas 74.4 %, stretch p90 1.2, fragments 0 %; head set 76.7 %, stretch 1.14, fragments 3.1 % (base 48.7 %); far LOD2 body 48.9 %, LOD3 42.5 % |
| winding | 0 inverted (body, spear, glaive) |
| lod_check (colour vs LOD0, default tier A) | LOD1/2/3 mean 11.2/17.2/21.1 (pre-repair 11.2/16.6/20.5; base 10.1/17.8/26.2). A's white quilting and blue stripes raise LOD1 over the C-only build's 5.6 |
| reduction_uv_audit | LOD0 0 escaping; LOD1 body 162 (base 96), head 59 (31 on the base head layout: 86 head charts give the projected LOD1 more chart edges); far LODs 0 (own maps) |
| shared gates, spear (`final/shared_a/`, `gates_summary.py` against `shared_a/`) | rows of the old clips equal to the earlier spear run (the MM9 clip set's known fails); the extra rows are AttackThrust's, listed below |
| AttackThrust v14 (`final/thrust/`) | as before: blow PASS (peak 0.344 s, impact 0.351), floor PASS. Worse than the chop: L upper arm acceleration 97k deg/s2 (chop 54k), R forearm 67k (64k); L arm into body 39 mm (28); arm stretch max 5.2 (3.65), p99 L 2.46 (2.17); elbow plane L 15 / R 11 deg (0.3/0.6); L wrist flexion 79 (53), roll 55 (32); spear into body 18-20 mm (4.7), the shaft inside the left fist that holds it. Arm and hand gate `review/gates/arm_hand_v14.json`: hands 0, L forearm 3.9 cm at 0.44 s |
| glaive (B/C) (`final/glaive_rows.log` against the installed halberd) | every shared prop row equal or better: Attack 0, Attack2 7.5 (8.7), Death 56.6 (79.2), Dead 25.1 (33.7) mm; lod_ratio 0.55 PASS (0.69 FAIL); the 2 "worse" rows are AttackThrust's, which the halberd run lacks |
| viewer | `run_creature_review.py check` and `check_viewer.mjs`: 36 switches, 0 errors, 0 console errors |

Sheets: `review/shots_sheet_{a,b,c}.png`, `review/shots_sheet_{a,b,c}_close.png`, `review/vs_maestro_{a,b,c}.png`,
`review/shots_sheet_spear.png`, `review/shots_sheet_thrust.png`, `review/touchup/stripe_check_ab.png`,
`review/props/glaive_v2.png`. Viewer: http://127.0.0.1:8912/level_generation/creatures/rob_soldier_claude/review/viewer/

## Grip audit (2026-12-11, after the whip found on the back of a hand in another lane)

`scripts/grip_audit_gate.py <body> <prop> <out stem>` (lib `grip_audit_lib.py`; `grip_audit_run.sh` runs both props and
the sheets): every clip at 48 fps, prop in Xbase space; dorsal normal = hand bone local -Z (`grip_audit_dorsal.py`:
curl test on bind and Standing, vertex normals agree); the shaft fitted from the prop subdivided to 6 mm edges (the
glaive's shaft tube has no vertex for about 1 m). Pass: axis on the palm side; index-pinky wrap >= 150 deg and distal
gap <= 8 mm; thumb wrap >= 90 deg or distal gap <= 10 mm at >= 90 deg round the axis from the fingers; no shaft point
> 3 mm over the back of the hand (dorsal half of palm and proximal segments). Installed body: palm side, thumb and
dorsal pass; pinky wrap 140 fails on 599/654 frames with both props (Running/Jog pass), glaive ring gap 8.4 mm fails.
A re-seat of the prop cannot fix the pinky (`grip_audit_seat.py`, `review/grip_audit/seat_spear.log`). Fix: constant
finger curl offsets on the distal segments in every clip (`grip_curl_apply.py`, `work/grip_curl_v2.json`: Index
0/0/10, Middle 0/0/20, Ring 0/0/20, Pinky 0/10/10 deg; search `grip_curl_search.py`, `review/grip_audit/curl_search.json`;
only those 60 rotation outputs differ, `glb_diff.py`) -> `export/rob_soldier_v2.glb`: every frame passes with both
props. Before copy `work/before/rob_soldier_pre_grip.glb`. Results `review/grip_audit/gate_{spear,glaive}_{installed,v2}.txt`,
own-gate sheets `review/grip_audit/own_sheet_{a,b,c}_v2.png` (`grip_sheet_*_installed.png` = before). Coordinator's
later rule (L7's gate): `scripts/grip_sheet_bip.py`, a copy of `rob_crusader_claude/scripts/grip_sheet.py` for the
Bip01 digits, plus the prop split to 4 mm (measure) / 20 mm (draw) sub-triangles (L7's 8-step grid samples the
glaive's 1 m shaft triangles every ~12 cm and its close-ups dropped the shaft; first run without the split kept as
`l7orig_*`), on viewer GLBs built by `grip_viewer_glbs.sh` (viewer_rob.py; review/viewer restored afterwards, backup
`work/before/viewer_pre_grip/`), run by `grip_sheet_run.sh`: back excess 0 mm on every frame for installed and v2,
spear and glaive; pinky wrap installed 142/138 deg (spear/glaive), v2 156/151; `review/grip_audit/grip_sheet_{a,b,c}.png`
and `.json` = v2 (c = b). Thumb folded over the index finger is accepted, so no thumb change (a thumb search,
`grip_thumb_search.py`, found only 90 deg wraps at the 4 mm depth limit; stopped). Still true: the fist's hole is larger
than the shafts (empty space between shaft and thumb), the thumb sits 2-7 mm off the shaft, and finger skin sinks up to
6.5 mm (spear) / 5.2 mm (glaive) into the shaft, as before the fix.

## Left-hand support fix (2026-12-11, grip lane; installed as v3)

- Audit (`rise_of_baa/grip_audit_20261211.md`): the right-hand grips passed, but the left hand met the haft open. In
  Attack and Attack2 the haft ran over the back of the open fingers. In AttackThrust the hand's own place lay inside
  the glaive's blade and hook.
- Solver `rise_of_baa/scripts/support_hand_rob.py` (docstring has the method):
  - It finds the windows where the left hand reaches the haft.
  - It places the palm channel on the shaft axis by arm IK. The main hand and the prop stay where they were.
  - It closes a fist keyed to the haft radius, with the thumb over the index. The fist is eased in and out.
  - It keeps the free frames clear of the prop surface, sampled every 3 mm.
  - Only the left arm's and fingers' rotation keys in these three clips change; everything else keeps its keys.
- Run `rise_of_baa/grip_audit/fixes/soldier_work/run_v31.sh` (`solve.sh v31`: one pass per clip, Attack2, AttackThrust
  with both props, then Attack). Output `soldier_work/run_v31.out`.
- AttackThrust: the wrist moves 8 cm down and off the glaive's head between 0.13 and 0.66 s, eased in and out over
  0.06 s (`--nudge 0.13,0.66,0.06,-0.04,0.034 --vector-spread`). `nudge_search.py` found no shorter move that clears
  both blade and hook. The glaive tiers (B, C) never play AttackThrust in game; their clip overrides map every attack
  to Attack. Tier A's spear plays it. The review viewer shows the clip with both props.
- Gates:

  | Check | Result |
  |---|---|
  | Support rule (`offhand_verdict.py`): lock frames pass the audit gate, in and out frames have no back or sink | spear PASS (lock 0/6, in/out 0/3); glaive PASS (lock 0/21, in/out 0/5) |
  | Right-hand grips (`grip_audit_gate.py`) | PASS on both props |
  | Free frames touching the prop (`touch_audit.py`: within 3 mm of the surface, or over 8 mm into the shaft core) | AttackThrust 0 with either prop (nearest 1.29 cm spear, 1.45 cm glaive); Attack 0 |
  | Arm and hand gate, left forearm in AttackThrust | 3.9 cm before, 0.0 after |
  | Arm and hand gate, Attack and Attack2 | equal to v23, the version the coordinator read by eye |

- Residuals:
  - Attack2 0.312 s is one release frame, with the hand still on the haft and opening. The left thumb tip is
    1.1-1.3 cm into the shaft there (since v23).
  - The audit gate's "sink" in the glaive's AttackThrust (2.5-3.3 cm at 0.208-0.604 s) is not real contact. Its
    local shaft slab takes in the blade; the hand's surface distance there is at least 1.45 cm.
  - `prop_body_rob.py`'s AttackThrust rows (spear 2.31 cm at the left hand, glaive 4.62 cm at the left thumb;
    before 4.72 / 4.64) come from its nearest-normal inside test on the open hand. The surface distance shows no
    contact.
- Sheets in `rise_of_baa/grip_audit/fixes/`: `soldier_{spear,glaive}_L_before_sheet.png` and
  `soldier_{spear,glaive}_L_v31_sheet.png`.
- Installed 2026-12-11 with `rise_of_baa/grip_audit/fixes/install_soldier.sh` (lease `engine:rob_soldier` taken over
  from L6), log `work/grip/install.log`. The steps:
  - winding check, 0 inverted;
  - `export/rob_soldier_v3.glb` = `export/rob_soldier.glb` = `assets_source/engine/models/rob_soldier.glb`, sha256
    `92987fb2caf0…`; the v2 export is kept as `work/grip/rob_soldier_export_before_grip.glb`;
  - `tools/install_model.py --engine`, cooked with rob_POLISH's `rob_soldier.cook.yml` sidecar;
  - actor validation 1378 descriptors, 0 refused;
  - viewer rebuilt (spear / glaive / glaive), `check_viewer` 36 switches, 0 failed;
  - row republished with the v3 sha (`scripts/write_rows.py`, `publish_row.py soldier`), `check_composite` exit 0;
  - `rise_of_baa/bindings_draft.yml` names the v3 sha.

## Audit F5 · hands, cuffs and sash paint, included in v8

Rows 4, 5, 6 (and 8) of `rise_of_baa/audit_20261212/soldier/REVIEW.md`. Candidate `export/rob_soldier_v5.glb` (sha256
`920c809115d2…`, `review/gates/f5_f1/sha256.txt`), made by `work/f5/f5_round.sh f1` from the v4 export (backup
`work/before_f5/rob_soldier_v4_export.glb`, v4's LOD0 maps in `work/before_f5/v4_lod0/`). The v5 maps are included in v8.

- Causes. Hands: tier C's "red cloth" region rule (hue and saturation only, no height band) took pink skin texels
  (16 % of the hand), and its ramp drew them blood red. Its "plate and mail" rule took pale skin, which drew
  grey-black. A's quilting rule took 3 % (the grey fingertips, row 8). This is the same kind of cause as on
  crimson_lord. Meshy also painted cuff cloth up to 5 cm onto the hands. Cuffs: the sleeve ends in an open, ragged
  rim 1-2 cm before the wrist. Meshy painted skin on the rim's last triangles and dark cloth on the wrist under it,
  and the wrist pokes through the rim in places. Sash: Meshy's flank paint, white gambeson on A and blue tunic on B.
- Fix: `scripts/f5_paint.py` (helpers in `scripts/f5_texels.py`) edits the six LOD0 body maps after the polish
  lane's emblem. A rebuild from `build_candidate.sh` would drop the v3 clips and the emblem, so it runs as a
  post-pass. Per tier it makes:
  - a plain cuff band in the tier's cloth (A grey, B blue, C red), with that cloth's weave and region. It ends in one
    straight ring at the rim's furthest tooth;
  - skin past the cuff, refilled by chroma test from the hand's own clean skin, with no region weight on the hand;
  - the sash on the flanks (|theta| 48-128 deg), copied from the back sash at the same band height. On A, the
    quilting above it is mirrored from below the band. On B, the torn ends under the band take the tunic 3 cm lower.

  Edges are soft by position. Every map is re-padded from the covered islands, then `gutter_fill`. The far LOD maps
  are re-transferred with `fix_variant_maps --all --param`, and the heads keep v4's far maps.
- `scripts/tier_regions.py` takes the same hand rule (no region on hand texels past the sleeve rim; the original is
  in `work/before_f5/`). It has not been rerun: its outputs are not in v5.
- Gates (`review/gates/f5_f1/`), all the same as v4:
  - winding: 0 inverted;
  - texture_quality, Guard_A: atlas 74.4 %, stretch p90 1.2, fragments 0.0 %;
  - far LODs: LOD2 48.9 %, LOD3 42.5 %; heads 76.7 / 41.5 / 27.9 %.
- lod_check: v4 LOD1/2/3 mean 10.9 / 16.9 / 20.7, v5 10.9 / 16.7 / 20.3.
- check_viewer: 36 switches, 0 failed.
- `work/f5/same_but_images.py`: v4 and v5 differ only in 18 body images (LOD0, LOD2, LOD3). Meshes, skins, clips
  and materials are byte-equal.
- Sheets: `rise_of_baa/audit_20261212/soldier/fix_F5/rob_soldier_{a,b,c}_candidate_{hands,body,grip}.jpg`.
- Left: the sleeve rim's silhouette is still slightly ragged (geometry, the open edge's irregular radius). It now
  reads as a cuff of one colour, not torn cloth.

## Orchestrator answers (2026-12-10)

Done: 1 (stripe edit), 3 (thrust, mapped, gated; elbow solve tried, see above), 4 (glaive built). Waiting for tiers A and B: 2, 5, the A/B submit.

1. Doubled trouser stripes: texture edit first, on the 4K paint before the single downsample, then grade and
   gutter_fill; a second draw (10 credits) only if seams or blur show in the shots.
2. Helmets: per-tier head retextures approved. L1 makes head masters per tier on the base helmet-and-hood shape; re-lay
   the 1K head set with uv_atlas first (48.7 % is under target).
3. Tier A spear: find a thrust in anim_library (`build_anim_index.py find`; LoMM SOLDIER/PLAYER BASE spear or polearm
   thrusts, Mixamo spear/thrust) and map it as tier A's Attack; B/C keep the chop. Arm and hand gate on it. No
   purchase without asking.
4. Glaive for B/C: grep every installed actors.yml for a glaive or bill; else the halberd placeholder stays (open).
5. Next family after this pilot: Cerberus 682-684, R on Hesper's hh_cerberus (keep rig, clips, horns; shaggy black fur,
   red eyes, toned-down mouth glow), masters from L1 in `rob_cerberus_claude/references_hd/`, engine install
   `rob_cerberus.glb --engine`, the Hesper file untouched. Masters PASSED (orchestrator, later message): base Hesper's
   hh_cerberus (masters from hh_hound_claude); never edit the Hesper project or its install, work in
   rob_cerberus_claude. Notes: fur reads as rope-like bands along the old muscle layout and the muzzle keeps a faint
   scale grain (grade gently, keep it out of any normal map); tone the untextured MawGlow and its golden emission pulse
   down to a dim red; the two extra heads share the one head's paint. Start only after the Soldier report.

## Initial review before v8

- Heads: the coif's culled outer sheet takes about a quarter of the head atlas for nothing (Meshy's paint, never seen);
  the coif has Meshy's flat normals under the projected pattern (no quilting or lame relief); a short jagged edge
  remains where the coif meets the skin under the eyes (the base mask's triangle edges), and A has a small dark mark on
  the chin under the nose guard. Final export sha256 0ddfc09f… (`review/gates/final/sha256.txt`); head close-ups
  `review/head/heads_sheet_{a,b,c,abc}.png`.
- Paint left as is: a dark band at the back hem of every tier (the base's AO and shading, C has it too); a small orange
  smear where the stripe meets the boot top on A and B (Meshy's paint on the leather).
- Glaive is 2.06 m, not the 2.15 m asked: longer puts the butt into the floor in Standing (see Glaive).
- Tier A AttackThrust (v14 taken): the left forearm still sinks 3.9 cm into the skirt top around 0.44 s, and the rows
  listed under Checks stay worse than the chop. Next try if wanted: a donor where the front hand stays and the shaft
  slides through it. Attack2 (script clip) is still the halberd's second chop for A.
- Attack2 0.312 s (v3): for one release frame the left thumb tip sits 1.1-1.3 cm inside the haft. The
  coordinator accepted it as is on 2026-12-11: it doesn't read inside the fast swing; no further solver pass.

## Initial F1 trials (superseded by v8)

Prior attempts in `work/f1/` are documented in `rise_of_baa/handoff_20261212/F1.md`.

## Initial F4 trial · closed coif, v6, superseded by v7

`scripts/f4_round.sh`: `scripts/f4_coif.py` on F5's `export/rob_soldier_v5.glb` -> `export/rob_soldier_v6.glb`
(sha256 be5e9494232e12ab..., logs `review/gates/f4/`). The coif becomes one closed sheet per LOD with its own
cylindrical texture per tier (baked from the old coif and cap, with fills cloned from the same quilting/mail period),
all-coif region mask, flat normal. The old coif faces are removed, and skin and cap move 2.5 mm behind the sheet.
Renders: `rise_of_baa/audit_20261212/soldier/fix_f4/` (before v5 with the culled coif in red, after v6, opening
close-ups). The torn opening, temple flaps and holes are gone on A, B and C.
- Gates: winding 0, lod_check as v5, check_viewer 0 failed.
- Not acceptable as is: the head atlas fell from 76.7 % to 51 % (LOD2 41.5 to 28.4 %), because the coif's charts left
  the head texture. The sheets are extra materials (one more draw per LOD). Coif sheet stretch p90 is 1.49.
- The follow-up plan was to put the sheet back into the head primitive and repack the head islands plus the sheet with
  `claude_shared/sparrow_pack.py` per level (LOD0/1 share; LOD2, LOD3). Resample every tier's head maps per island
  (affine from old to new UV), then gutter fill.
- v6 also carries F5’s v5 changes.

## Audit F4 and F1 complete · installed v8

The v8 body includes the v5 hands, cuffs and sash. Earlier version notes above are historical.
The original installed body is saved as `export/rob_soldier_v4.glb`. Both attachment sources remain unchanged.

1. `bash scripts/f4_v7.sh` combines the closed v6 coif and the retained face and helmet on a single head atlas.
   `scripts/f4_pack.py` laid out the four panels by edge length and packed them with the retained islands.
   Reuse the archived layouts in `work/f4/pack/` with `scripts/f4_restore_head.py`.
   Body and head LOD1 share the near maps. The final fit clears every chart escape.
2. `bash scripts/f1_round.sh` starts with v7 and the pre-grip free arm. The shoulder comes forward and the torso
   turns while the head keeps its direction. The left arm closes at 0.119 s and releases at 0.692 s.
   `scripts/f1_smooth.py` fits the elbow bend plane and eases the hand into and out of the pose.
   Outside AttackThrust the only animation edits are the right finger rotations.
3. Run the above under the active project lease and a memory cap, then `bash scripts/f1_checks.sh` and
   `bash scripts/f1_review.sh`. With the current lease in `CREATURE_TOKEN`, `bash scripts/f1_shared.sh`
   compares the two runtime configurations under a shared heavy slot.
4. See `review/gates/f1/v8/` for the checks, `review/f4_v7/` for the opening and `review/f1/` for the poses.
   The 72-switch comparison viewer includes all three skins and both versions.
   The extra `levels_{a,b,c}.png` sheets show v5 above and the v8 geometry below, with the preexisting Walk2
   cycle. Tier A shows levels 1, 2 and 3. B and C show 1 and 3. The red LOD1 chest shard on C is gone.

Colour triangle counts 10,487, 5,327, 2,606, 1,279. The four shadow meshes retain the original Guard geometry.
Body atlas 74.4% and head atlas 74.7% (up from 51% in v6). Head stretch p90 1.22 and density spread 1.16.
No inverted closed parts. LOD1/2/3 mean colour errors 10.6, 16.7 and 20.3.
All 28 support samples passed. No free-hand contact. Both right-hand checks passed across all clips.
Maximum wrist angles in the arm gate were 99.8° left and 78.1° right.
The B/C Attack helmet overlap at 0.119 s depends on camera angle. The separating-axis test over 440 samples
per level measures at least 64.99 mm clearance for all of Attack and 119.70 mm at the reported frame.
See `scripts/f1_clearance.py`. The two shared reports record thrust 1613 → 1603 flags, glaive 1392 → 1366 flags.

The generic comparison still reports failures. The thrust run has 32 new and 21 worse rows, with
28 unverified on both versions. The B/C run has 16 new and 33 worse rows, with 97 unverified on both.
See `review/gates/f1/v8_thrust.diff` and `review/gates/f1/v8_glaive.diff`. The review accepted the
following exceptions.

- New head flags correspond to the bottom of the closed coif tucked into the collar. The left underarm
  still folds during the strike. At 0.438 s its most stretched 5.2 mm edge becomes 35.1 mm.
  See `review/f1/collar.png` and `review/f1/shoulder.png`.
- The new tier A prop/body reports are finger contacts. The generic region only excludes the first
  segment of the named right finger chains, and includes the support hand as body. The separate hand and
  grip checks cover all finger segments. The reduced right ring finger has a 3.23 mm gap in Jog and Running.
- The scripted Attack2 still has the brief B/C helmet overlap around 0.22 s. At the 48 Hz sample near
  0.229 s the depth estimate rose from 7.5 mm to 19.1 mm. The overlap also occurs between the sampled
  frames. Compare `review/f1/attack2.png`. AttackThrust with the B/C prop also crosses the torso.
  This pairing is available in the review viewer. The B/C draft bindings use Attack for those actions.

The desktop repair restored 54 textures without changing the model hash. The verifier found no stale or missing
keys for this batch. Both cooks, active actor validation, 36 installed viewer switches with the correct attachments
and the composite viewer passed. Receipts in `rob_wraith_claude/work/install_batch.RtEoKGnU` relative to `level_generation/creatures/`.

- Source `2cd639e695cd2bcef6e6a7230ea82dc35666eb116b746ae4cfdf9465cceb5057`.
- Desktop `705c2845daac309d1ac86e099f1668a40fb888b9dfe76da6808c19a1db3d2cbf`.
