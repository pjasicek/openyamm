# rob_wraith: Plague Wight / Fester / Tormented Wraith (Rise of Baa 769-771, lane L9)

## F1, F2 and F4 after the release

The robe gathers in the fall, the sleeve bends during Attack and C wears a spiked crown. Run
scripts/finish_audit.sh with the saved pose specifications. The result matches work/joint_fix/wrc4.glb. The
sleeve was included in the arm mask for comparison. The new crown has no off-chart faces.

Source c3512675. Runtime f4c36264.
Winding and desktop and Android textures checked. Active actor validation refused no models.
The viewer passed all 30 switches. The composite viewer passed. Logs under
`rob_wraith_claude/work/install_batch.RtEoKGnU/` in the creatures directory.

Earlier build notes refer to their individual revisions.

R route ([ORCHESTRATOR.md](../rise_of_baa/ORCHESTRATOR.md) §4.4) on the installed MM7 Wight
(`assets_source/worlds/mm7/models/mm7_m430.glb`, sha256 3469c45e…, equal to `mm7_m430_animfix_claude/export/`; copies in
`work/before/`, `base/`, `work/before_texpass/`; `rise_of_baa/scripts/l9_copy_base.sh`). Mesh, skin, sockets, clips
and LOD0/LOD1 geometry stay the base's. One new body layout, each tier its own 4K Meshy paint, region mask and ramps
from the new paint. Skins `rob_wraith_a/_b/_c` (variants renamed from `m430_a/_b/_c`). Maestro: A `xm1223` (769),
B `xm1224` (770), C `xm1225` (771). Masters by L1 (`references_hd/`, `tier_b/`, `tier_c/`, reviews passed).

## State (2026-12-11): installed

Installed 2026-12-11 (coordinator: "install rob_wraith") with `rise_of_baa/scripts/l9_install.sh`: `tools/install_model.py export/rob_wraith.glb --engine` → `assets_source/engine/models/rob_wraith.glb` (sha256 4647671f98fe245048b033c0fd08d5da0d59c7654329e261869065774ad06b78, equal to the gated export; `review/gates/final/install_sha256.txt`), runtime copy in `assets_dev/engine/models/`. Grip gate on the dagger (`grip_sheet.py`, `review/grip/`): with the default 7.5 cm reach the crossguard tips and the pommel cap count as handle and read 27-93 mm over the back (`grip_dagger.png`); with a 4 cm reach (the handle only, `grip_dagger_r40.png/.txt`) 0 mm in every clip, fingers wrapping 118-210 deg. Hand and dagger are the base's, unchanged. The viewer is rebuilt from the engine copy (`review/viewer/rob_wraith_<t>_installed.glb`, check_viewer passed, `review/gates/final/check_viewer_installed.log`); composite row published (`work/row.json`, check_composite.mjs: every family ready). Draft binding: `rise_of_baa/bindings_draft.yml` block "L9 wraith" (the base's scale, clips, events and prop; MonList height and radius equal the base's). Lease released.

Before the install:

- Lease `engine:rob_wraith` (owner rob_L9); the base lease `mm7:m430` was held only for the copy.
- UVs: the base's body|head atlas (2080 px, 56.2 %, fragments 9.8 %) failed: new layout `work/uv_rob1.npz`
  (`texpass.json`: head faces from the old atlas split, head ×1.8; measured head/body density 1.5): atlas 78.7 %,
  stretch p90 1.19, fragments 0.2 %. Upload `texturing/uv_rob1_body_upload.glb` (6,969 triangles). AO
  `textures/tp_ao_2k.png`.
- Master edit: C `03_left`'s see-through holes filled dark, not transparent (`scripts/fill_holes.py` →
  `work/masters_c_fill/`, 2,729 px, `review/masters_prep/holes_03_left.png`). B's collar painted over the base's soft
  hair is accepted (orchestrator). `prep_masters.py` zeroes RGB under alpha < 16.
- Meshy (10 credits each): `retexture_body_a_v1` 01a2643b-7ce8-77b1-80c0-5f26b9d6dced, `_b_v1`
  01a2643b-9322-7318-81df-758dcd2d6e05, `_c_v1` 01a2643b-aaee-7283-b693-1c924aa00b26; all succeeded first time.
- Compose: 4K → 2K once, gentle grade, `dark_floor` 0.85, `value_gain` A 0.93, B 0.69, C 0.85
  (`scripts/value_vs_maestro.py` torso and legs vs Maestro: 0.90/0.68/0.84 before, 0.97/0.94/1.00 after).
- Regions (`scripts/tier_regions.json`): A green robe, flesh, pale hair; B violet robe, light checks, flesh; C grey
  wool, brown sleeves, head (hair and crown band).
- Far LODs: lod repair run `rob_wraith_20261211_095302` (r25_12 accepted, not worse), `fix_variant_maps.py --all`;
  pre-repair copy `work/before/rob_wraith_pre_lodrepair.glb`. All of it: `rise_of_baa/scripts/l9_final.sh wraith _L_ _R_
  a=export/rob_wraith_dagger.glb …`.
- Dagger: the base's, unchanged, as an engine copy `export/rob_wraith_dagger.glb` (node `Dagger`).

## Gates (`review/gates/final/`)

| Gate | Result |
|---|---|
| texture_quality | LOD0 78.7 %, stretch 1.19, fragments 0.2 %; LOD2 50.8 %, LOD3 44.9 % (own maps) |
| winding | 0 inverted (body, dagger) |
| lod_check | LOD1 mean 3.0 p95 11.8; LOD2 5.5 / 21.9; LOD3 6.7 / 28.0 |
| reduction_uv_audit | LOD0 0; LOD1 144 (base 104 on its own layout); far LODs 0 |
| arm and hand | identical to the base (the hands sit inside the wide sleeves in Standing/Fidget: base behaviour) |
| shared gates | 1108 FAIL rows against the base's 1107 (one far-LOD shadow row in Hit) |
| check_viewer | 30 switches, 0 failed |

Review: viewer `review/viewer/`, shots `review/shots_sheet_{a,b,c}.png` and `_close.png`, Maestro
`review/vs_maestro_{a,b,c}.png`. Open: C's crown is only a faint band (its spikes are not in the mesh).

## Grip fix (2026-12-11, grip lane; installed)

- Audit (`rise_of_baa/grip_audit_20261211.md`): the dagger sat in a closed right fist, but the thumb stood 2.6 cm
  off it (held frames 739/739 failing on the thumb).
- Fix `work/grip/fist_v2.glb` (`rise_of_baa/grip_audit/fixes/solve_fix.sh wraith v2 wraith`):
  `rise_of_baa/scripts/fist_solve_rob.py --fingers 0 --radius 0.012 --grip -0.07,0.0 --keep-motion
  --thumb-min-flex 15`: the thumb alone, curled over the index; the fingers and every clip's motion as they were.
- Gates: `grip_audit_gate.py` held frames 0/739 failing (thumb 0.2-0.3 cm); prop in body and arm and hand gate
  unchanged (finger stretch p99 of the right hand 1.29-1.31 to 1.25-1.29). Sheet:
  `rise_of_baa/grip_audit/fixes/wraith_before_after.png`.
- Installed with `rise_of_baa/scripts/install_grip_fix.sh wraith`: sha256 `7ae2acb038f2…` in `export/` and
  `assets_source/engine/models/rob_wraith.glb`; old export kept as `work/grip/rob_wraith_export_before_grip.glb`;
  actor validation 0 refused; viewer rebuilt, `check_viewer` 30 switches 0 failed; `check_composite` exit 0.
