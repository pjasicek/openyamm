# rob_blooddrinker: Rise of Baa Blooddrinker (739), V of mm8_m468 (lane L5, 2026-12-11)

**Shoulder fix installed on 2026-12-13.** See the F4 section below.

Original build by rob_L5. Masters passed the reviewers 2026-12-11
(`references_hd/reviews/r1-r3.md`). Base: installed `assets_source/worlds/mm8/models/mm8_m468.glb` (sha 1cd4f6b9...),
copied to `work/base/mm8_m468.glb`; 61 joints, clips Attack, Cast, Dead, Death, Fidget, Hit, Running, Standing,
Walking, Walk2, Jog, Sprint; LOD0 6,776 triangles.

## Earlier coordinator notes (2026-12-11)

- Clear alpha < 16 and zero RGB under it before every upload (`scripts/clean_upload.py`).
- Wings mount on the back as briefed; check the wing rig's motion against Maestro's.
- Scaled hands are against the brief: repaint them skin.
- Tone the glowing red eyes toward Maestro's pale face (paint grade).

## Maestro's motion (`review/native/`)

- Walk (`walk0.png`): Maestro turns into a bat and beats its wings with a large up/down range (frames wa-wf).
- Attack (`attack2.png`): the wings rise over the shoulders, then sweep forward and down around the target.
- Stand: the wings spread level at shoulder height (they hang from the arms in Maestro).

## Jobs

| Job | Kind | Credits | Result |
|---|---|---|---|
| `wings_st_v1` | Smart Topology of `references_hd/prop_wings/00` (cleaned: `texturing/wings_st_00.png`), target 6000 | 5 | one symmetric wing pair, 6,500 triangles, finger bones and membrane |
| `body_retexture_v1` | 4K retexture of `texturing/body_upload_v1.glb` (new UVs) from `texturing/views_v1` (01, 03, 02, 04; `prep_views.py`: hands smoothed to blood-red skin, eyes toned pale) | 10 | used (`textures/rob_bd_body_*`) |
| `wings_retexture_v1` | 4K retexture of `texturing/wings_upload_v1.glb` (own UVs), style image prop 01 front | 10 | used (`textures/rob_bd_wings_*`) |

## Build so far

- `scripts/stage1_inner.sh v1` (one heavy slot): base renders (`review/base/`), `bd_build.py` (body UVs atlas 69.6 %;
  wings reduced 6,500 -> 3,000 triangles, 1.35 m before a 12 degree back sweep (1.28 m wide), root plate 2.5 cm
  behind the back at height 1.36 m; bones Wing_<L|R>_1..3 under B_Spine2 along the leading edge; wing atlas 65.6 %),
  uploads, `work/skinned_v1.glb`, renders `review/build_v1/`.

## Runtime candidate v1 (2026-12-11, not installed)

`scripts/build_runtime_bd.sh v1` (0 credits): `splice_bd.py` (base nodes, skin and 12 clips byte for byte; six wing
joints with procedural keys per clip from `wing_motion.py`; Body and Wings primitives; wings welded 9,000 -> 2,110
vertices) -> prepare_actor_glb -> `wing_gate.py` -> LOD1 (`lod1_seam_loop.sh`) -> `shrink_shadow_lods.py` (now
reverts any closed part whose volume flips or collapses: the first run left 6 inverted fins in shadow LOD1) -> ladder
`c0.2499/0.1249` (run `rob_blooddrinker_20261211_101748`, step c25_12) -> `shadow_feet.py` -> winding 0.
Export `export/rob_blooddrinker.glb` (sha256 892cb85c...): LOD triangles 9,776 / 5,500 / 2,443 / 1,216.

Checks (`scripts/run_checks_bd.sh v1`, log `work/checks_v1.log`):
- run_gates vs the base mm8_m468: 2 new faults, both LOD1 ratio 0.563 > 0.5 (the wings keep 2,113 of 3,000 triangles
  at LOD1); no inherited fault worse.
- motion_audit: worst region equal to the base on every clip (Attack spine 13.2 %, Cast arm 17.2 %, Hit spine 18.5 %).
- Wing gate PASS on all 12 clips (no wing triangle through the body, wings above the floor; Dead wings ~17 cm up).
- Texture: body 2048 atlas 69.6 %, stretch p90 1.24; wings 65.6 %, stretch p90 1.14.
- reduction_uv_audit: LOD1 body 14 faces escape (colour error > 8 on 3); LOD0, LOD2, LOD3 none.
- Lowest joints within 3 mm of the floor on every clip.
- Viewer `review/viewer/index.html` (check_viewer clean, 12 clips); shots `review/sheet_a_v1.png`.
Draft binding: `rise_of_baa/bindings_draft.yml` block "L5 blooddrinker" (monster 739, Vampire A's fields).

## Installed (2026-12-11, v2)

The user chose to keep the back wings. Departures from Maestro's xm1217 the user accepted: back wings instead of
Maestro's arm membranes, the base's snarling face, the torn shirt and the cropped trousers.

Before the install the coordinator asked for the Dead wings on the floor (v1 left them ~17 cm up). `wing_motion.py`:
- `DEAD` per side (a symmetric pose cannot reach the floor without cutting an arm, clavicle or hip): L
  (-45, 44, -60, 40), R (-30, 34, -30, 60) (raise, sweep, fold, wave), from the per-side grids
  `work/tune/dead_10L.json` and `dead_13R.json` (`scripts/dead_grid.py`, `regrid_other.py`, `tune_wings.py`, which now
  prints the frame of the lowest point and, with `TRACE=1`, the body and each wing's lowest point per frame).
- Death eases (damps) the wings onto the floor: R settles at 0.85 of the clip, L at 0.9 through a less swept key at
  0.76 (-45, 30, -60, 40), because the left arm lands where that wing lies and a direct path cuts it; settling the left
  wing early (0.75) left it 2 cm under the floor while the body was still coming down (`work/tune/both_3-5.json`).
- Final file: wing gate PASS on all 12 clips, Dead lowest wing point +4 mm, Death +2 mm, no wing triangle through the
  body (`review/wing_strip_final_v2.png`).

Rebuilt with `scripts/build_runtime_bd.sh v1` (log `work/runtime_v2.log`; ladder run `rob_blooddrinker_20261211_123053`,
c25_12; LOD triangles 9,776 / 5,500 / 2,443 / 1,216 as v1; winding 0; the v1 export kept as
`work/rob_blooddrinker_v1_wings17cm.glb`); shots `review/sheet_a_v2.png`. Installed with `scripts/install_bd.sh`:
`tools/install_model.py --engine` -> `assets_source/engine/models/rob_blooddrinker.glb`, actor-model validation,
composite row `work/row.json` (kind V, tier a, Maestro xm1217) published, review viewer rebuilt from the engine copy,
check_viewer (12 clips, 0 failed) and check_composite exit 0 (`review/gates/check_composite_install.json`); sha256 2d40c124... equal to the export; actor-model validation 1378 descriptors, 0 refused; lease `engine:rob_blooddrinker`
released. Never re-export from the installed files.

## Audit F4 (2026-12-12) · shoulder fins removed

The four remaining shoulder panels on the original Vampire mesh accounted for 408 triangles.
`scripts/splice_bd.py` removes those panels by UV island and clavicle influence. Both back
wings and all 12 clips are retained. The other triangles, positions, normals, UVs, weights
and all six original body and wing images match the installed pre-F4 version in `export/pre_f4/`.
The approved snarling face, shirt and trousers and the blood-red hands stay as in v2.

To regenerate, set `CREATURE_TOKEN` to the active lease and run `bash scripts/f4_blooddrinker.sh`.
It runs the original and new gates in one slot. The first reduction protects the chart seams.
`rise_of_baa/lanes/b2/b2_lod1.py` fits the remaining UVs inside their charts before the shadow tuck.
The far ladder chose `r25_12`. LOD triangle counts are 9,368, 4,683, 2,335, 1,170. All four levels have zero
escaping faces. Both wing gates pass. Gate comparisons in `work/f4_gates_diff.log`,
`work/checks_pre_f4.log` and `work/checks_f4.log`. See `review/f4/` for the shoulder,
body, motion and reduced mesh comparisons.

Both cooks, stale texture checks, engine validation, 12 installed viewer switches and the
composite viewer passed. Receipts in `rob_skeleton_claude/work/install_batch.OJADIhNU` relative to `level_generation/creatures/`.

- Source `32d3387996554252cd9427dec46504342e5e18b0bf9ef1ed5b6814e7334a2998`.
- Desktop `4c243d294ba17ea8dc7c41f925e4cd965a23e41a24255233f162c7a07fad42bb`.
