# rob_crimson_lord: Crimson Lord (Rise of Baa 740, lane L9)

R route ([ORCHESTRATOR.md](../rise_of_baa/ORCHESTRATOR.md) §4.4) on the installed MM7 Vampire
(`assets_source/worlds/mm7/models/mm7_m422.glb`, sha256 2ae3da46…, equal to `gait_rollout_20261031/h08/export/`;
copies in `work/before/`, `base/`, `work/before_texpass/`; `rise_of_baa/scripts/l9_copy_base.sh`). Mesh, skin,
sockets, clips and LOD0/LOD1 geometry stay the base's. One tier: skin `rob_crimson_lord_a` (variant renamed from
`m422_a`; `m422_b`/`m422_c` dropped). Maestro `xm1218`. Masters by L1 (`references_hd/`, reviews passed). No prop.

## State (2026-12-11): installed

Installed 2026-12-11 (coordinator: "install rob_crimson_lord") with `rise_of_baa/scripts/l9_install.sh`: `tools/install_model.py export/rob_crimson_lord.glb --engine` → `assets_source/engine/models/rob_crimson_lord.glb` (sha256 d1faabb0bbddd508e0ac09296821aa37a75e113b07b93696ddedf985ddac9aaa, equal to the gated export; `review/gates/final/install_sha256.txt`), runtime copy in `assets_dev/engine/models/`. No prop. The viewer is rebuilt from the engine copy (`review/viewer/rob_crimson_lord_<t>_installed.glb`, check_viewer passed, `review/gates/final/check_viewer_installed.log`); composite row published (`work/row.json`, check_composite.mjs: every family ready). Draft binding: `rise_of_baa/bindings_draft.yml` block "L9 crimson_lord" (the base's scale, clips, events and prop; MonList height and radius equal the base's). Lease released.

Before the install:

- Lease `engine:rob_crimson_lord` (owner rob_L9); the base lease `mm7:m422` was held only for the copy.
- UVs: the base's body|head atlas (2080 px, 39.0 %, stretch 2.17, fragments 18.7 %) failed: new layout
  `work/uv_rob1.npz` (head faces from the old atlas split, head ×1.8, measured 1.8): atlas 73.1 %, stretch p90 1.20,
  fragments 1.7 %. Upload `texturing/uv_rob1_body_upload.glb` (8,093 triangles). AO `textures/tp_ao_2k.png`.
- Master edits (orchestrator: head toward Maestro's gaunt grey vampire with black hair; shoes one colour, black):
  `scripts/grade_masters.py references_hd work/masters_a` (hair, one connected mass on the crown, value ×0.42; warm
  skin desaturated to grey; the front's brown boots desaturated and darkened; `review/masters_prep/grade_a*.png`).
- Meshy: `retexture_body_a_v1` 01a2642e-447f-7784-a7fe-239f0602557b, 10 credits, succeeded first time.
- Compose: 4K → 2K once, gentle grade, `dark_floor` 0.85; then `scripts/boots_face.py a`: Meshy still painted the
  boots light grey (plate value to 0.11, desaturated), the face near white (×0.8, grey), and the white belt, cuffs
  and buttons ×0.6 (pale grey). Value vs Maestro (`value_vs_maestro.py`): 0.70 → 0.78; the coat itself matches
  (median 19 vs Maestro 21.5, back views 1.02/0.96); the rest is the masters' white belt, buttons and cuffs, which
  Maestro's tailcoat does not have.
- Regions (`scripts/tier_regions.json`): coat, feather mantle, linen, head.
- Far LODs: lod repair run `rob_crimson_lord_20261211_100904` (r25_12 accepted, not worse), `fix_variant_maps.py
  --all`. All of it: `rise_of_baa/scripts/l9_final.sh crimson_lord _L_ _R_`.

## Audit F5 (2026-12-12) hands, face and cracks

Close-up audit rows 1-3 (`rise_of_baa/audit_20261212/crimson_lord/REVIEW.md`), fixed at the source in
`scripts/boots_face.py` (backups `work/before_f5/`):

- Hands (blocker): the cuff rule (`|x| > CUFF_X` and pale) turned the pale hand texels charcoal, a black/white
  pattern. Skin is now selected by bone weight from `work/lod0_before.npz` (B_Head, B_Neck, Hand, Finger; triangle
  mean > 0.5), grown into the warm neck rim above y 1.3; its broad value goes to SKIN_V 0.54 with the detail kept,
  saturation x0.5 (Maestro: plain pale grey). Hand texels within 3 cm of the sleeve that are not raw warm skin take
  the sleeve value (0.07), so the wrists end in the cuff. `tier_regions.json` head region gained
  `"bones": ["Hand", "Finger"]` (`tier_regions.py`: bone-reserved texels), so the coat ramp no longer covers them.
- Face: the old `y > 1.5` face rule split the face at the upper lip (the lower face fell to linen x0.6); the bone
  selection covers the whole face and neck with one value.
- White cracks: edits after compose change only centre-covered texels; the border texels a triangle touches kept
  compose's pad of the raw paint, and `gutter_fill.py` keeps every touched texel. `boots_face.py` now re-pads
  (`texlib.pad`) after its edit, and `tier_regions.py` pads the region mask before writing it.
- Far LODs and gates: `l9_final.sh crimson_lord _L_ _R_`, lod repair run `rob_crimson_lord_20261212_111710`
  (r25_12 accepted, not worse). Export `export/rob_crimson_lord.glb` sha256 5b955f1a4e66…. texture_quality LOD0
  73.1 %, stretch 1.20; LOD2 41.5 %, LOD3 32.7 %; winding 0; lod_check LOD1 mean 1.6 p95 6.0, LOD2 2.1 / 11.8,
  LOD3 2.6 / 13.7; reduction_uv LOD1 206 (as before), far 0; arm/hand as the base; shared gates 683 FAIL rows, all
  the base's; check_viewer 9 switches, 0 failed. Proof: `audit_20261212/crimson_lord/fix_F5/`.
- Left: row 4 (Death legs, lane F2), rows 5-6 (minor paint, not in the F5 list).

## Gates (`review/gates/final/`)

| Gate | Result |
|---|---|
| texture_quality | LOD0 73.1 %, stretch 1.20, fragments 1.7 %; LOD2 41.5 %, LOD3 32.7 % (own maps) |
| winding | 0 inverted |
| lod_check | LOD1 mean 2.0 p95 6.5; LOD2 2.4 / 13.0; LOD3 3.0 / 15.9 |
| reduction_uv_audit | LOD0 0; LOD1 206 (base 182 on its own layout); far LODs 0 |
| arm and hand | identical to the base |
| shared gates | 683 FAIL rows, the base's 683 |
| check_viewer | 9 switches, 0 failed |

Review: viewer `review/viewer/`, shots `review/shots_sheet_a.png`, `review/shots_sheet_a_close.png`, Maestro
`review/vs_maestro_a.png`.

## F5 and F2 installation on 2026-12-12

Installed aa1f1c1a over d1faabb0. Pale hands, matched face and sealed paint seams. Both legs now settle inside the coat.
The shared checks retain 683 inherited failures. No new failures. The torso rests 6 cm up and the pelvis 8.7 cm up inside the coat. The 14–15% opening is accepted.
Winding clean on both copies. Desktop and Android textures checked. Actor validation refused no models.
The viewer switched 9 times with no failures. Composite viewer passed. Logs in
rob_crimson_lord_claude/work/install_batch.o1fFyJTC/.
