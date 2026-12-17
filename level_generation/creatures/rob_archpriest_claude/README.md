# rob_archpriest: Archpriest of Baa (Rise of Baa N3, Maestro `xm1003`, rows 657, 661-663)

Lane L4 pilot, 2026-12-10. Status: **v16 neck fix installed 2026-12-12** (see "Neck fix" below); first installed 2026-12-11 (user approved v12): `tools/install_model.py --engine` ->
`assets_source/engine/models/rob_archpriest.glb` (v12 sha256 34d25526...; v16 now 755de0c5..., the same bytes as `export/rob_archpriest.glb`),
cooked into `assets_dev`; actor-model validation 0 refused. Draft binding in `rise_of_baa/bindings_draft.yml` (block
`L4 archpriest`); composite viewer row `archpriest` (`rise_of_baa/viewer/families.json`, from `work/row.json` by
`publish_row.py`; check_composite and check_viewer exit 0). Family viewer: `review/viewer/index.html` (tiers
ap_a/ap_b/ap_c from the installed source, every clip; `check_viewer.mjs` 0 errors).

| Item | Value |
|---|---|
| Route | donor rig: MM9 EBORA (a winged woman, 21 clips incl. Castspell). Chosen over the source-frame route because the body type matches and the rework found the donor route best on the same kind of body. EBORA's bat-wing chains (Bone*) are dropped: they fold the wings upright while Maestro's stand spread, so the wings have their own chains `Wing_{L,R}1-3` on Spine3 with procedural keys (`wing_keys.py`). |
| Geometry | Smart Topology `ap_smart_v1b` (body, hair, eyes, halo, pendant) + multiview `ap_multiview_v1` (wings, ICP-registered), symmetrised; MPFB hands grafted; inner gown lining below the hips (`finish_ap.py`) |
| Triangles LOD0/1/2/3 | 14,879 / 8,145 / 8,079 / 8,011 (far LODs are mostly shadow and the lod_repair ladder; colour ratios 0.547 / 0.249 / 0.100) |
| Clips | Standing `stand` x2, Walking `walk`, Running `run`, Fidget `fidget1`, AttackMelee `Castspell` x0.85, AttackRanged `Castspell`, Hit `wince1`, Death `die2`, Dead; wing keys on all (breathing idle, spread and forward sweep in the cast, jolt, laid flat in death) |
| Head set | 1K. Face shape from the head-only Meshy pass `ap_head_multiview_v1` (multi-image from the landmark-aligned head masters `references_hd/head/meshy/`, `align_head_views.py`), fitted by landmarks (`fit_meshy_head.py`) and grafted onto the same mesh (`head_graft_ap.py`: positions only; the neck ring, UVs and weights stay; face narrowed x0.92 to sit in the hair hood; eye shells conform). `septum_smooth_ap.py` deletes a back-to-back face pair at the nose tip and untangles the folds the projection left under the nose and at the lids' outer corners. Texture: `clean_head_masters.py` -> `forehead_faces.py` (138 brow and crown hair faces) + `head_uv_ap.py` -> `dump_head_ap.py` -> `project_head_ap.py 0.96` (landmarks `head_landmarks.json`; skin from skin pixels, shadowed and grey pixels rejected, highlights repainted, the parting from the hood's own hair paint). Review: `review/head/render_v20.png`, `nose_under_v16.png`, `eye_corner_v20.png` |
| Weights | face on Bip01 Head (EBORA had the lips and chin on the Neck: the nose smeared over the lip when she nodded); blend to the Neck from 5 cm below to the jaw plane (`face_weights_ap.py`) |
| Textures | one body set at 1K (2K Lanczos down, `gutter_fill.py`); atlas 64.1 %, stretch p90 1.17; feathers graded toward Maestro (hue 22.6, sat 0.45, backs 0.68 of the fronts); tiers by region mask (feathers, gown, hair) + ramps (`textures/ap_ramps.json`) |
| Meshy credits | 55: `ap_smart_v1b` 5 (`ap_smart_v1` rejected, 0), `ap_multiview_v1` 20, `ap_retex_body_v1` 10, `ap_head_multiview_v1` 20 (01a26230-7b21-727d-b580-882fd0b5dce5) |

## Chain (`scripts/`, Blender via `B.sh`, heavy steps through `rise_of_baa/scripts/heavyslot.sh`)
`clean_masters.py` -> Meshy (`requests/`) -> `components.py`, `assemble_np.py` -> `clean_ap.py` -> `fit_ap.py`
(`fit_ap.json`) -> `rig_ap.py` -> `graft_hands.py graft_ap.json` (with `BLENDER_USER_EXTENSIONS`) -> `uv_ap.py` (frozen:
the paint belongs to it; uploads posed like the masters) -> `bake_ao_ap.py` -> `compose_ap.py --stage raw`,
`grade_basecolor.py --fine 1.0 --local 0.15 --ao-strength 0.25 --contrast 1.04 --saturation 1.0`, `compose_ap.py --stage
final`, `gutter_fill.py` -> `finish_ap.py` -> head graft, face weights, septum smoothing and head set (above;
`work/final_v5.blend`) -> `R1=0.45 R2=0.41 R3=0.37 build_runtime.sh work/final_v5.blend <tag>` (export, clips, `death_legs.py`, wing keys, `hand_rest_ap.txt`, `arm_separate_ap.txt`,
`jitter_compare.py` gate, prepare, `lod1_seam_loop.sh` (LOD1 with every face on its chart), shadow fix, tiers, far LODs
by the lod_repair ladder `c0.2499/0.0999`, floor, tiny shadow parts, winding) -> `viewer_ap.py`.

## Checks (v12, export/rob_archpriest.glb)
| Check | Result |
|---|---|
| LOD1 | 8,145 / 14,879 = 0.547 (run_gates lod_ratio PASS); head ratio 0.45, the body sits at its protected collapse floor |
| reduction_uv_audit | LOD0, LOD2, LOD3 0 faces off the charts; LOD1 2 head faces, colour error 0 (build: visible 0) |
| Neck seam (`neck_seam_check.py`, skin band about the jaw plane) | folds <= 51 degrees in every clip but Death 79; stretch <= 2.75 (attacks) |
| Arm and hand gate | hands <= 0.6 cm except Death L hand 6.0 cm into Wing_L2 for 1 frame; Running R forearm 5.3 cm (as v6) |
| Jitter vs source clips | PASS |
| run_gates.sh | FAIL, 1,055 rows: rotation steps and accelerations from EBORA's clips, upper-arm roll, locomotion and 43 head_penetration rows (the long hair's tips at the waist into the back and wings, same in v9); installed mm9_ebora.glb fails 1,691 |
| Winding / texture_quality | 0 inverted / body 1K atlas 64.1 %, stretch p90 1.17; head 1K atlas 73.8 %, 9 islands, stretch p90 1.14 |
| check_viewer | exit 0, 27 switches, 0 console errors |
| Sheets | `review/sheet_v12_face.png` (front, three-quarter, profile, low three-quarter), `sheet_v12.png`, `sheet_v12_neck.png` |
| Floor / gait | floor_fix applied; floor_audit and gait audit need a binding |

## Neck fix (v16, 2026-12-12; installed 2026-12-12 on the orchestrator's word)
Players on Discord found the neck far too short: the chin sat almost on the collarbones and the hood hid the neck
sides. v16 (`export/rob_archpriest.glb`, master `work/final_v6.blend` = `work/neck/neck_c1.blend`) lengthens it to
the masters' proportions.

Measured (`scripts/neck_measure_ap.py`; masters by hand on `references_hd/clean/`, px). Crown is the top of the hair
at the midline; chin is the lowest point of the chin; notch is the sternal notch, where the neck front meets the
chest; shoulder is outer deltoid to outer deltoid. Model values are in metres, measured vertically at the rest pose;
posed values track the same vertices.

| | neck / head | neck / shoulder | neck / height | neck width / shoulder | chin-notch |
|---|---|---|---|---|---|
| master front (head 86, neck 41, shoulder 182 px) | 0.48 | 0.225 | 0.053 | 0.30 | |
| master three-quarter / left / right profile | 0.38 / 0.35 / 0.38 | | | | |
| v12 installed, rest | 0.077 | 0.040 | 0.011 | 0.315 (trapezius) | 0.021 |
| v12 Standing 1.0 s / AttackRanged 0.75 s / Fidget 2.0 s | 0.066 / 0.007 / 0.086 | | | | 0.018 / 0.001 / 0.023 |
| **v16, rest** | **0.367** | **0.189** | **0.050** | **0.203** | **0.100** |
| v16 Standing / AttackRanged peak (bow) / Fidget | 0.352 / 0.392 / 0.383 | | | | 0.098 / 0.075 / 0.102 |

The master mean neck/head is about 0.40. The model's head is relatively larger than the masters' (head/height 0.141
against 0.111), so on neck/height v16 matches the front master within 6 %. The neck width at mid-neck is 0.20 of the
shoulders (masters 0.30). Against the face it matches the masters in the front close-up: about 0.77 of the cheek
width.

Method (`scripts/neck_lengthen_ap.py DZ=0.075 HN=0.45 HB=0.045`, from `final_v5.blend`):
- The head set's skin, the eye shells, the halo (100 % on Bip01 Head) and the hair (in proportion to its Head
  weight) rise 7.5 cm, and so does the Bip01 Head joint (head and tail; its keyed translations come out of
  `clips_mm9.py` as the new rest plus the clip offset, so there is no snap-back: all Head/Neck keys equal the new
  rest in every clip).
- The neck skin band between the head ring and the shoulders/trapezius (z < 0.805 + 0.5 x back offset, or radius
  > 11 cm) stretches by a graph distance t = 0 at the base to 1 at the head. Band edges taller than 8 mm get 3 cuts,
  with UVs and weights interpolated, which gives 464 band vertices and 0 orphans. The column is pulled toward the
  head ring's radius so the neck stays a column instead of a cone.
- Triangle repair: the cuts' n-gons are triangulated with beauty, then the edges in the neck zone are rotated by
  `beautify_fill`. Only UV-continuous skin edges are touched, so UVs and paint are unchanged. Without this, the
  zero-angle slivers' normals flipped in motion (v13: fold 145 degrees).
- Hood: the hair below the jaw, beside the neck (|x| > 6 cm, in front of y 0.26), narrows by 45 % and moves 4.5 cm
  back. It blends to zero above the jaw and toward the hair tips, so the neck and the shoulder line show from the
  front.
- The UVs are kept. The front neck's texel density goes from 286 to 221 texels/m (the body median is 649; Meshy's
  layout already gave the neck little). No repaint: the stretched skin shows no streaks in the close-ups.
- `wing_keys.py` gained `WING_DEATH=r,s,tw,bd`. The raised head put the halo, the corpse's lowest point, 3.2 cm
  lower, and the free solve then laid the left wing over the left hand for all of Dead. Build with
  `WING_DEATH=34,36,0,-23` (v12's solve): the hands are as in v12, and the wings' lowest point lies 3 cm above the halo.

Build: `WING_DEATH=34,36,0,-23 TOKEN=.. R1=0.45 R2=0.41 R3=0.37 scripts/build_runtime.sh work/final_v6.blend v16`
(far LODs and all tiers' far maps from the lod_repair ladder `c25_10`). `export/rob_archpriest.cook.yml` is a copy of
the installed sidecar (unchanged; install_model leaves it in place).

| Check (v16) | Result |
|---|---|
| Neck seam (`neck_seam_check.py DZ=0.075`; v12 in brackets) | stretch / fold: AttackMelee 2.13 / 48.2 (2.72 / 47.9), AttackRanged 2.15 / 48.8 (2.75 / 48.5), Dead 1.87 / 38.3 (2.08 / 40.7), Death 1.94 / 39.8 (2.18 / 78.6), Fidget 1.31 / 14.5 (1.43 / 30.4), Hit 1.75 / 37.2 (2.03 / 51.0), Running 1.44 / 16.9 (1.58 / 30.2), Standing 1.29 / 11.4 (1.40 / 23.9), Walking 1.17 / 8.3 (1.24 / 15.3). Squash is lower, as a longer neck folds more in a bow: attacks 0.34 (0.50), Death 0.30 (0.38). The full neck down to the shoulders (`LO=0.135`, v14 build, same mesh) gives folds <= 49 degrees and stretch <= 2.33 |
| Head penetration | chin to notch >= 7.5 cm in every sampled pose (AttackRanged bow, AttackMelee, Death, Hit), so the chin stays clear of the chest. The run_gates head_penetration rows are the halo ring's sides against the wing tops, as in v12. There are 38 rows (v12: 43). The worst is 37.6 mm (v12: 33.9), as the ring rides 7.5 cm higher. New is Standing at 0.69 s: 11.7 mm, against a 10 mm limit |
| run_gates.sh (`review/gates_v16/`; `gates_compare_ap.py` against `work/neck/gates_v12_baseline/`) | FAIL 1,052 rows (v12: 1,055) and no new row types. The worst values are the same for rotation steps, accelerations, upper-arm and wrist roll, palm-thigh and arm stretch. arm_body_penetration has 40 rows (36), with the same worst value per clip (the extra rows are LOD copies) |
| Arm and hand gate | as v12: Death L hand 6.0 cm into Wing_L2 for 1 frame, Dead 0; Running R forearm 5.3 cm; others <= 0.6 cm |
| reduction_uv_audit | LOD0, LOD2, LOD3 0 faces off the charts; LOD1 2 head faces (as v12) |
| texture_quality | body 1K atlas 64.1 %, stretch p90 1.18 (1.17); head 1K 73.8 %, 9 islands, p90 1.15 |
| Winding | 0 inverted |
| Height | crown +7.5 cm (2.006 m from the floor; was 1.931); the wing tops are still the highest point (bounds unchanged, 2.424) |

Sheets (`scripts/neck_sheet_ap.py`; renders by `neck_views_ap.py`, masters cropped to the same framing with crown and
floor matched by `neck_master_frames.py`):
- `review/neck/sheet_neck_bust.png`: front, three-quarter and profile for rest, Standing, AttackRanged at its peak (0.75 s, the bow; rendered without the wings, which hide the head from the side) and
  Fidget, plus the masters.
- `review/neck/sheet_neck_close.png`: the face and neck close-up.
- `review/neck/sheet_neck_wide.png`: AttackMelee and Hit; `sheet_neck_dead.png`: Dead.

Scripts: `neck_lengthen_ap.py`, `neck_probe_ap.py`, `glb_pose_dump_ap.py`, `neck_measure_ap.py`, `neck_views_ap.py`,
`neck_master_frames.py`, `neck_sheet_ap.py`, `gates_compare_ap.py`, `glb_images.py`, `install_v16.sh`, `remove_own_stale.sh`.
`neck_seam_check.py` gained `DZ=` (band shift),
`LO=` (band depth) and the fold's rest position.

Install (`scripts/install_v16.sh`, logs in `work/install_v16/`): `install_model.py --engine`; the cook sidecar is kept.
- sha256: export = assets_source 755de0c5, assets_dev 6b243e14, cook.yml 1ddccc8c.
- Winding 0 on the export and on both installed copies.
- Actor validation: 1382 descriptors on 420 models, 0 refused.
- Review viewer rebuilt: check_viewer switched 27, failed 0; check_composite exit 0.
- Android cook. The replaced v12's 12 own stale Android textures were removed (its old LOD2/LOD3 maps, listed in
  `work/install_v16/stale_own.txt`). cook --verify still exits 1 with 18 other sessions' files and none of this model's.

## Open
- Crown height: the head sits 7.5 cm higher (crown 2.006 m above the floor). The bounds are unchanged because the wing
  tops stay highest, so the binding scale is unaffected. It may still want a look in game.
- Profile close-up: with the hood tucked back, the nape and trapezius below it show as a dark lump. It was there in
  v12, but the hair hid it.
- Face at close zoom: a faint darker band on the cheek's edge under the hood; the mouth corners are a little dark.
- AttackRanged: the right arm keeps 1.7 cm of the 6.5 cm separation it needs (as in v6).
- Death: left hand through the left wing for one frame mid-fall.
