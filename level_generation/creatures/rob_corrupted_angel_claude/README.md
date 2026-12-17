# Rise of Baa Corrupted Angel (658–660)

The engine uses the B1 retexture described under [T2R](#t2r). The original L8 build is retained below for comparison.

## Original T build

Orchestrator: [rise_of_baa/ORCHESTRATOR.md](../rise_of_baa/ORCHESTRATOR.md) §4.5; lane brief
[rise_of_baa/lanes/L8.md](../rise_of_baa/lanes/L8.md), worker brief
[lanes/L8_batch3_workers.md](../rise_of_baa/lanes/L8_batch3_workers.md). Batch 3, worker W1. One skin: Maestro draws one set (xm1002w) for all three rows.

## Base

- `assets_source/worlds/mm7/models/mm7_m150.glb` (MM7 angel), sha256
  `4188bfa7275880aeb43c6b9924d8cc4b0d1e3efcd9f70745377a1882665aea04`; cooked `assets_dev/worlds/mm7/models/mm7_m150.glb`
  sha256 `c81167897deae88940666256e99b9db5d59e6b2b8fa26ae0977987d2247e3be1` (differs by design). Read only.
- Base region 0 = the skirt only; wings, steel armour, hair and skin unmasked. Attachments in the base binding
  (`assets_dev/worlds/mm7/models/actors.yml`): `mm7_m150_sword.glb` (Sword), `mm7_m150_shield.glb` (Shield),
  `mm7_m150_helmet.glb` (Helmet).

## Silhouette check (`review/silhouette_vs_maestro.png`)

Same winged, kilted warrior. Maestro's angel hovers with one knee raised, is bareheaded and bearded, and carries a
round blue shield and a lightning whip; the base walks, wears a crested helmet (attachment) and carries a flamberge and
a heater shield. Tiered; props and the helmet go to the binding (see T2R).

## Colours (Maestro xm1002w stand frame a, view 0, mean × 1.3 with hue filters; `--darkest=0.5` for the dark parts)

| Region | Channel | Measured (mean ×1.3 / darkest half ×1.3) | Used |
|---|---|---|---|
| Skirt | 0 (base) | #552a25 / #4e231d | #52251f, contrast 0.9 |
| Wings | 1 (`body_angel_wings.json`) | #dacdc8 / #c3b7b3 | #cdc1bb, contrast 0.9 |
| Cuirass, bracers, greaves | 2 (`body_angel_armour.json`) | cuirass #4f508e / #3f407f; bracers #5d5e9e; greaves #3c3e6d | #33357a, contrast 0.85 |
| Hair and beard | 3 (`body_angel_hair.json`) | hair #4f3d34 / #35261d; beard #745a4d | #45332a, contrast 0.85 |

Cuirass: first set at #40429a it read bright royal blue in the viewer against Maestro's deep blue; taken down twice.
Wings: HSV (blue-violet, bright) inside boxes behind the back and beyond the shoulders. Armour: low-saturation
blue-grey below the wings and on the torso; the gold trim stays out by hue. Hair and beard by place (crown, temples,
back of the head; jaw, chin and upper lip below y 1.562), any hue.

## Build (`scripts/build.sh`)

`xeen_tiers.py` (`spec_corrupted_angel.json`) → wings → armour → hair and beard → `export/rob_corrupted_angel.glb`.
`scripts/round.sh` runs the build and every gate below. `scripts/tiers_vs_maestro.py` is a project copy of the shared
script that also finds this set's stand frames (`xm1002wa<view>.png`, not `<set>sa<view>.png`).

## Gates (2026-12-10)

- LOD0 7,828 triangles (unchanged); regions cover 66 % of the front silhouette (the rest is bare skin and gold).
- `check_winding.py`: 0 inverted. `clips_unchanged.py`: 7 clips, 1,365 channels, skin and 8 primitives identical.
- Viewer `check_viewer.mjs` exit 0 (1 tier, 7 switches, no console errors). Shots `review/shots/`, sheet
  `review/shots_sheet_a.png`, `review/tiers_vs_maestro.png`.

## Installed (2026-12-10)

- `python3 tools/install_model.py level_generation/creatures/rob_corrupted_angel_claude/export/rob_corrupted_angel.glb --engine` (through `rise_of_baa/scripts/install_t_batch.sh` and heavyslot).
- Source `assets_source/engine/models/rob_corrupted_angel.glb` sha256 `24399c804477669de0cc56c9a654bfac281f409ff81cc93467a552386bcb104d` (= export); cooked `assets_dev/engine/models/rob_corrupted_angel.glb` sha256 `cc8f52a899327e2fb17d37ce50a1bbabe7b2789bbd0e023e8a70533cf8843e93`.
- Draft binding: `rise_of_baa/bindings_draft.yml`, block `L8 corrupted_angel` (`scripts/bindings_l8.py`: the base's binding, Rise of Baa MonList height and radius). Not bound in any actors.yml yet.
- `openyamm --headless-validate-actor-models --all-worlds`: 1378 descriptors on 416 models, 0 refused (no complaint about the unbound model).
- Review viewer rebuilt from the engine source; `check_viewer.mjs` exit 0 on it and on the composite.

## Grip fix (2026-12-11, grip lane; installed)

- Audit (`rise_of_baa/grip_audit_20261211.md`): a loose fist round the flamberge, the same rig and prop as the fallen
  angel. The fingers stood 0.7-0.9 cm off the grip (wraps 137/126/137/117 deg against 150) and the thumb 0.9 cm off
  it, on all 581 held frames.
- Fix `work/grip/fist_v2.glb` (`rise_of_baa/grip_audit/fixes/round2.sh`, through `solve_fix.sh corrupted_angel v2
  corrupted_angel`): `rise_of_baa/scripts/fist_solve_rob.py --radius 0.0108 --grip -0.07,0.07 --wrap --pack
  --keep-motion --thumb-min-flex 15`. The fingers close round the grip, keyed to its radius, and the thumb curls over
  the index. Every clip's motion is kept.
- Gates: `grip_audit_gate.py` held frames 0/581 failing (wraps 158/141/222/149 deg, thumb 0.05-0.09 cm). Prop in
  body and the left arm unchanged. Right-hand finger stretch p99 1.44-2.96 before, 1.01-1.17 after. Sheet:
  `rise_of_baa/grip_audit/fixes/corrupted_angel_before_after.png`.
- Installed with `rise_of_baa/scripts/install_grip_fix.sh corrupted_angel` (`grip_audit/fixes/install_round3.sh`), under
  rob_L8's lease: sha256 `4a853269b7bf…` in `export/` and `assets_source/engine/models/rob_corrupted_angel.glb`. The
  old export is kept as `work/grip/rob_corrupted_angel_export_before_grip.glb`. Actor validation 1378 descriptors,
  0 refused. Viewer rebuilt, `check_viewer` 7 switches, 0 failed; `check_composite` exit 0.

## T2R

Plan: `rise_of_baa/lanes/T2R_PLAN_20261212.md` (pilot family). Scripts in `rise_of_baa/scripts/t2r_*`.

- Before: the installed T export kept as `work/before_t2r/rob_corrupted_angel_t.glb` (SHA256SUMS_T), its shots with
  the R's shot list in `work/before_t2r/shots/` (`t2r_before_shots.py`), old review shots in `work/before_t2r/review_t/`.
- Source: `work/source_mm7_m150.glb` = base `mm7_m150` (4188bfa7…) + the T export's weights, finger and node rests and
  all 7 clips (the grip fix; `t2r_carry_t.py`; `clips_unchanged` T vs source IDENTICAL), staged as
  `work/before_texpass/mm7_m150.glb`.
- Body layout `work/uv_rob1.npz` (PartUV + sparrow, 2K, head factor 1.0): atlas 74.7 %, fragments 3.0 %, stretch p90
  1.20, spread 1.11, 0 zero-area (was 46.1 % / 15.2 % / 1.94 on the base).
- Head set (`scripts/head_split.json`, v2): 1489 tris; `fill_max_tris 40` keeps piece 27's -x shin and foot (edge
  islands, joined by vertices only) in the body. The v1 split (1741 tris) had filled them into the head, so the head
  paint painted the -x greave as skin; v1 layout and paint kept in `work/before/head_v1/`. Head layout
  `work/uv_head1.npz` 1K: atlas 73.6 %, stretch p90 1.21, spread 1.08, fragments 9.2 % (the seven hair locks).
- Meshy (lease rob_t2r_B1): `retexture_body_a_v1` 01a26948-c8a6-731d-988e-f8f0f1850d1c (10), `retexture_head_a_v1`
  01a26957-d31f-72af-8a72-703c5b385b73 (10, void: v1 split), `retexture_head_a_v2`
  01a2698a-c052-71ca-90a1-f99a3d4bdbdd (10, M1's current head masters, front moved 9 -> 3 px). 30 credits.
  Uploads and their sha256: `requests/uploads_a.json`, `requests/uploads_a_v2.json`.
- Paint: `t2r_b1_paint.sh` (l6_compose 4K -> 2K + gentle grade, chart levelling, skin smoothing); head
  `l6_head_paint.sh ... meshy/retexture_head_a_v2`. Regions (`scripts/tier_regions.json`): R blue armour and G dark red
  kilt tabs identity; B gold trim to the masters' warm gold (paint came out lemon, hue ~50 against 41). The kilt is
  white with red tabs as in the accepted masters (T had a dark red kilt).
- Build `t2r_b1_build.sh` (body 2K + 1K head set, one paint for 658-660), far LODs `l6_lod.sh`, viewer
  `t2r_viewer.py`, shots `t2r_before_shots.py corrupted_angel after` (`review/t2r/`), gates `l6_gates.sh`
  (`review/gates/final/`): `t2r_b1_candidate.sh corrupted_angel v3 a a a a`.
- The orchestrator approved v3 on 2026-12-12 after the far LOD and grip review. The binding omits the helmet and
  keeps the MM7 shield and sword in place of Maestro's round blue shield and lightning whip.
- Winding, texture, LOD, reduction UV, model, grip (581 frames) and viewer checks passed. The T skin and animation
  data are identical across 7 clips and 1,365 channels. LOD0 retained all 5,176 weighted positions and 7,828 triangles.
- Shared checks in `review/gates/final/vs_base.txt` report 711 failures against 708 on T. All 12 worse measurements
  are on regenerated far levels. The LOD2 left sole yaw sample used four points within 5 mm of the floor against six
  on T. At 50 mm the values are 17.2° and 14.6° against 16.3° on LOD0. The left foot bottom during Walking at
  0.25 s stayed at 497 mm despite the sampled lift changing 56 mm. LOD3 arm intrusion increased by 3 mm in Death
  and 1.8 mm in Hit. The LOD3 triangle ratio is 0.120 against a gate of 0.10.
- `tools/install_model.py --engine` installed the export with the existing sidecar. Source SHA256
  `d372c4861c66de9cf7538af4ed7004db363ed29bec7d1e16940b839941b75a0e`, desktop
  `236eb708ee64bc76f7371fa4c6d811f006baeb4299d8e34ec31ad2bc84ae977c`. Review log in
  `work/install/check_viewer_f3.json` (7 switches), comparisons in `review/t2r/`.
- Android cook completed all 22 textures. The 12 retired texture keys were verified unreferenced and removed from
  both profiles. No current or retired Angel keys appear in the final verify log
  `work/install/verify_android_b1_after.log` (13 unrelated reports during other installs). The concurrent all-world
  actor check after this desktop install covered 1,382 descriptors on 420 models, 0 refused (`work/install/actors.log`).
- The orchestrator approved the exceptions above and the final LOD1 UV adjustment on 2026-12-12.
  After far-level repair, run `rise_of_baa/lanes/b2/b2_lod1.py corrupted_angel <in.glb> <out.glb>`.
  It removed all LOD1 chart escapes (243 body, 66 head before fitting). All four levels now show zero escapes.
  LOD1 body colour error relative to LOD0 improved from 65.7 to 60.4 at p95 and from 7.70% to 7.40% over 40.
  `review/gates/final/before_fit/` holds the prior measurements. The shared motion gates are from that build.
  After fitting, `fit_equal.txt` confirms byte-identical attributes at all indexed triangle corners except UVs,
  unchanged animations, skin, materials and images. Winding, texture quality and the UV audit were run again.
- Installed with `tools/install_model.py --engine` and the existing cook sidecar. Source SHA256
  `be3780d096ba740ea21a86ce94dba6f19c59173c26dc09c30bf495da30568743`, desktop
  `c73b9df20360d1320534706d38842c6f1644e7910df9c84876b945f2804d19e1`. Logs in
  `rob_titan_claude/work/install_batch.tj56Ht9x/` relative to `level_generation/creatures/`.
- Android cook and desktop verification passed for this batch. Of 36 retired keys, 72 files were removed
  across both profiles after the unreferenced check. No active or retired batch keys in `verify-final.log`.
  Installed viewer switched 7 times with no failures. Composite passed. All-world actor check had 0 refusals.
