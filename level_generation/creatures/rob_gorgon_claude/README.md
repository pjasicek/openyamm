# rob_gorgon: Blight Gorgon / Gorgon Huntress / Gorgon of Baa (Rise of Baa 805-807, lane L9)

R route ([ORCHESTRATOR.md](../rise_of_baa/ORCHESTRATOR.md) §4.4) on the installed MM7 Gorgon
(`assets_source/worlds/mm7/models/mm7_m282.glb`, sha256 50f7411c…, equal to `mm7_m282_attack_claude/export/`; copies in
`work/before/`, `base/`, `work/before_texpass/`; bow and arrow copied too). Mesh, skin, sockets, clips and LOD0/LOD1
geometry stay the base's. Skins `rob_gorgon_a/_b/_c` (variants renamed from `m282_a/_b/_c`). Maestro: A `xm1100`
(805), B `xm1101` (806), C `xm1102` (807). Masters by L1 (A/B passed; C passed after L1's 02_back fix, grey-green
scales on the tail's back).

## State (2026-12-11): installed

Installed 2026-12-11 (coordinator: "install rob_gorgon") with `rise_of_baa/scripts/l9_install.sh`: `tools/install_model.py export/rob_gorgon.glb --engine` → `assets_source/engine/models/rob_gorgon.glb` (sha256 59a1123178d7ac33c9058a4c1029481b18da10a3e4c0e757fa0caf56a1afab08, equal to the gated export; `review/gates/final/install_sha256.txt`), runtime copy in `assets_dev/engine/models/`. bow and arrow are the installed Medusa's attachments (unchanged); C's hair graded to Maestro xm1102 (hair_c.py gain 0.39: front hair ratio 0.93, body value 1.01) The viewer is rebuilt from the engine copy (`review/viewer/rob_gorgon_<t>_installed.glb`, check_viewer passed, `review/gates/final/check_viewer_installed.log`); composite row published (`work/row.json`, check_composite.mjs: every family ready). Draft binding: `rise_of_baa/bindings_draft.yml` block "L9 gorgon" (the base's scale, clips, events and prop; MonList height and radius equal the base's). Lease released.

Before the install:

- Lease `engine:rob_gorgon` (owner rob_L9).
- UVs: the base's body|head atlas (2080 px, 48.3 %, stretch 1.6, fragments 6.5 %) failed: new layout
  `work/uv_rob1.npz` (head ×1.8): atlas 76.9 %, stretch p90 1.20, fragments 0.2 %. AO `textures/tp_ao_2k.png`.
- Meshy (10 credits each, first time): A 01a26449-67ff-7608-9de1-ddc3fc13246e, B 01a26449-806b-71d8-a195-d6e83f54b824,
  C 01a26449-97f4-7361-b012-63c68c5b2324.
- Compose: gentle grade, `dark_floor` 0.85, `value_gain` A 0.85, B 0.89 (value vs Maestro 0.83/0.88/0.94 before,
  0.95/0.96/0.94 after). B's gold bra against Maestro's cuirass accepted (orchestrator).
- Regions: A scales, belly, skin, hair; B scales, green snake hair, gold, skin; C grey scales, skin, belly, hair.
- Far LODs: lod repair `rob_gorgon_20261211_101853` (r25_12, not worse), `fix_variant_maps.py --all`
  (`rise_of_baa/scripts/l9_final.sh gorgon _L _R a=export/rob_gorgon_bow.glb …`). Bow and arrow: the base's,
  unchanged, as engine copies `export/rob_gorgon_bow.glb`, `export/rob_gorgon_arrow.glb` (nodes `Bow`, `Arrow`).
- `scripts/arm_hand_gate.py` here also takes the gorgon's `Hand_L`/`Hand_R` names (`is_hand`).

## Gates (`review/gates/final/`)

| Gate | Result |
|---|---|
| texture_quality | LOD0 76.9 %, stretch 1.20, fragments 0.2 %; LOD2 38.3 %, LOD3 28.3 % (own maps) |
| winding | 0 inverted (body, bow, arrow) |
| lod_check | LOD1 mean 4.0 p95 22.3 (base 7.2 / 31.6; projected LOD1 before the fix 11.5 / 52.8); LOD2 13.4 / 41.7 (base 7.7 / 25.9); LOD3 16.9 / 50.7 (base 14.8 / 45.6) |
| reduction_uv_audit | LOD0 0; LOD1 428 escaping, colour error > 8 on 178 faces (base 126 / 42; before the fix 492 / 234): the rebuilt LOD1's seam copies extend an island's UVs past its edge into the gutter, which gutter_fill.py fills with the edge colour; far LODs 0 |
| arm and hand | identical to the base |
| shared gates | 110 FAIL rows, the base's 110 (serpent body: no legs in the map) |
| check_viewer | 24 switches, 0 failed |

LOD1 fix (2026-12-11): the base LOD1 projected onto the new layout crossed many chart edges (492 escaping faces, lod_check 11.5 / 52.8). LOD1 is now rebuilt from LOD0 by lod_repair's build_lods.py (`work/lod1_rebuild.sh 0.5`: a subset of LOD0's vertices, each triangle on one UV island, the base LOD1's 4,878 triangles), then fix_variant_maps; LOD2/LOD3 stay the r25_12 repair's. Before copy `work/before/rob_gorgon_pre_lod1.glb`; gates rerun with `SKIP_REPAIR=1 l9_final.sh` (logs `review/gates/final/`, earlier ones in `work/before/*_r25_12.log`): winding 0, texture_quality and the arm and hand gate equal, shared gates 112 FAIL rows = the base's, check_viewer 24 switches, 0 failed. Review: viewer `review/viewer/`, shots `review/shots_sheet_{a,b,c}.png`, Maestro
`review/vs_maestro_{a,b,c}.png`.

## Grip fix (2026-12-11, grip lane; installed)

- Audit (`rise_of_baa/grip_audit_20261211.md`): the bow riser sat in a half-open left hand: 1.0 cm of the riser above
  the back of the hand, fingers 2.1 cm into it, wraps 62-91 deg, thumb 2.1 cm off.
- Fix `work/grip/fist_v1a.glb` (`work/grip/solve.sh v1`): `rise_of_baa/scripts/fist_solve_rob.py --side L --socket Bow
  --radius 0.021 --grip -0.05,0.05 --place --centre --wrap --pack --keep-motion` (riser 0.8 cm back and 0.6 cm into
  the palm channel, closed fist, thumb over the index; the clips' own finger motion kept, so the hand still opens as
  the bow is thrown in Death), then `rise_of_baa/scripts/follow_moved_socket.py --socket Bow --follower Arrow --clips
  Attack` moves the nocked arrow with the bow (1.0 cm while it lies on the bow, faded out as it leaves).
- Gates: `grip_audit_gate.py` held frames 0/431 failing (Death after the throw and Dead are let go); arm and hand
  gate unchanged; prop in body unchanged except Death 0.58 s, where the thrown bow passes a snake lock 2.8 cm deep
  (before 2.3 cm). Sheets: `rise_of_baa/grip_audit/fixes/gorgon_before_after.png` (draw at Attack 0.92 s, walk,
  death start).
- Installed with `rise_of_baa/scripts/install_grip_fix.sh gorgon`: sha256 `a15ff976741e…` in `export/` and
  `assets_source/engine/models/rob_gorgon.glb`; old export kept as `work/grip/rob_gorgon_export_before_grip.glb`;
  actor validation 0 refused; viewer rebuilt, `check_viewer` 24 switches 0 failed; `check_composite` exit 0.

## Bowstring clearance (2026-12-12, audit lane F1)

- Audit row 1 (`rise_of_baa/audit_20261212/gorgon/REVIEW.md`): the string (body skin on `StringNock`/`StringTips`,
  children of `Bow`) ran through the heel of the bow hand at the start of the draw and on the release (Attack 0.6 s and
  1.04-1.17 s: the wrist bends the heel 1 cm past the string's line) and lay on the wrist at Standing/Walking/Hit.
  The string runs in the plane of the hand's long axis, so moving the bow in the hand or along the riser does not
  clear it (`audit_20261212/fix_f1/string_sweep.py`); canting the bow about the riser does.
- Fix (`audit_20261212/fix_f1/gorgon_solve.sh v3 10 --wrap-target 200`): `rise_of_baa/scripts/socket_turn.py --socket
  Bow --axis y --deg 10` on the installed body (every Bow rotation key and the rest), the left fist re-solved with the
  grip lane's settings plus `--wrap-target 200` (the new front-cover limit 35: 31.9 before), then
  `follow_moved_socket.py --socket Bow --follower Arrow --rigid` (the nocked arrow turns and moves with the bow: its
  place on the bow changes by 0.04 cm at most, `fix_f1/arrow_on_bow.py`). `export/rob_gorgon.glb` sha256
  `65a13fe03dce…`; the previous export is kept as `work/grip_f1/rob_gorgon_export_before_f1.glb`.
- Gates: `grip_audit_gate.py --string-joints '^String'` string clearance Attack 0.06 -> 1.25 cm, Standing 1.14 -> 2.06,
  Walking 1.15 -> 2.06, Hit 1.27 -> 2.30; held frames 0/431 failing (front cover 37.5); prop in body as before (Death
  0.58 s snake lock 2.64 cm, before 2.76); arm and hand gate as before (left finger stretch max in Death 2.61, before
  2.38, the hand opening as the bow is thrown). Mesh, UVs and LODs unchanged (node keys only). Proof:
  `rise_of_baa/audit_20261212/gorgon/fix_F1/`.

## F1 installation on 2026-12-12

Installed 65a13fe0 over a15ff976. The bowstring now clears the left hand on all three tiers.
Clearance at contact grew from 0.06 to 1.25 cm. All 431 held frames passed the grip check. The pose change leaves the mesh and detail levels intact.
Winding clean on both copies. Desktop and Android textures checked. Actor validation refused no models.
The viewer switched 24 times with no failures. Composite viewer passed. Logs in
rob_manticore_claude/work/install_batch.5YLAcZGQ/.

The review viewer also includes the Bow and Arrow attachments. All 24 switches passed after the change.
