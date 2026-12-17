# rob_troglodyte: Troglodyte / Infernal / Plague Troglodyte (Rise of Baa 730-732), lane L9

## Grip and motion after the release

The right claw closes around the shaft and clears the body in Taunt, AttackMelee2 and Hit. Start with
work/gripfix_1212/before_taunt.glb and see scripts/taunt_clear.py and scripts/claw_close.py. Minimum
coverage is 38.9% over 1,091 held samples. Run scripts/check_held_grip.py on
work/gripfix_1212/approved.grip.json to exclude deliberate drops 7/30 s into either death and the Dead pose.
The 96 Hz test shows no right-hand or shaft overlap in AttackMelee2 or Hit. Left arm contact in AttackMelee2
and slight floor contact after release remain. The LOD3 spike test still flags Hit at 0.625 s on colour and
shadow even though the butt stays 4.7 cm clear. Hit changes only after 1 s. The LOD1 UV fix preserves all
2,490 animation channels and 74 textures. Normal maps use full resolution on desktop, half resolution on
Android and a relief target of 0.25 (limit 3).

Source 5a44a29c. Runtime 2e3f550e.
Winding and desktop and Android textures checked. Active actor validation refused no models.
The viewer passed all 54 switches. The composite viewer passed. Logs under
`rob_wraith_claude/work/install_batch.RtEoKGnU/` in the creatures directory.

Earlier build notes refer to their individual revisions.

R route ([ORCHESTRATOR.md](../rise_of_baa/ORCHESTRATOR.md) §4.4) on the installed `mm9_troglodyte.glb` (sha256 4ae3a06c…, equal to
the lod_repair_claude/export; copies in `work/before/`, `base/`, `work/before_texpass/`; `rise_of_baa/scripts/l9_copy_base.sh`). Mesh, skin,
sockets and clips stay the base's; one new body layout, a 4K Meshy body paint per tier, region mask and ramps from the
new paint (`rob.json`, `scripts/tier_regions.json`; the lane L7 scripts with L9's `dark_floor`/`value_gain` additions).

## State (2026-12-12): grip fix installed

Orchestrator 2026-12-12: "install rob_troglodyte (the grip fix you built, sha256 1f4d6f55…). Accepted on the sheets:
the claws now wrap the shaft from the palm side." Installed with `scripts/install_gripfix.sh` (modelled on
`rob_dwarf_claude/scripts/install_f4.sh`, HEAVYSLOT_PRIO=1; logs `work/install_gripfix/`): `tools/install_model.py
export/rob_troglodyte.glb --engine` (there is no cook sidecar for this model; the spear is unchanged, not
reinstalled). Hashes: export = assets_source 1f4d6f554c1e133a099156715c56b250b305123ea00b19bec9dacc6d439021ca,
assets_dev cooked eeb2d28527ec8907ade2244e7c9815816de077ffccd74a04627062c42f3bdd18, spear a17f19de… (unchanged).
Winding 0 on export, assets_source and assets_dev. Actor validation (`validate_after_build.sh`): 1382 descriptors on
420 models, 0 refused. Review viewer rebuilt: check_viewer 54 switched, 0 failed; check_composite exit 0 (also after
the families.json row update). Android cook exit 0. Texture URIs before and after are identical (75; only keys and
the socket changed), so no stale textures: `work/install_gripfix/stale_troglodyte_textures.txt` is empty.
`cook_models.py --verify`: 18 problems (9 missing, 9 unreferenced Android textures), none of them this model's.
Bindings header (`rise_of_baa/bindings_draft.yml` block `# >>> L9 troglodyte`, `scripts/l9_bindings_troglodyte.yml`)
and the composite row carry the new hash. Rollback: `work/before/rob_troglodyte_installed_20261211.glb`.

## Grip fix candidate (2026-12-12, rob_fix_anim_trog): installed the same day (above)

User (front view, Standing): "the right hand's claws wrap the shaft from the wrong side; it reads as a
backwards/inside-out grip". Lease `engine:rob_troglodyte` (owner rob_fix_anim_trog; token in
`work/LEASE_fix_anim.txt`). Work in `work/gripfix_1212/`.

- **Cause** (`work/gripfix_1212/probe_hand.py`, `probe_curl.py`, world close-ups `views_troglodyte_gf_before/`):
  `spear_build.py` twisted the right forearm and hand -45 deg each (spear_search's pick for body clearance). From the
  base's hanging hand (palm = the claws' flexion side, hand local +z, facing back-down) that turned the palm OUT: the
  hand sat on the body side of the shaft, its back toward the thigh, the claws wrapped the outer side and Finger1 (the
  index) was at the butt end. The fist itself (curl, shaft in the palm channel) was right relative to the hand, which
  is why grip_audit_gate passed. Maestro (xm1214-16 views 0-3, `work/gripfix_1212/m_front_hand.png`,
  `m_side_hand.png`): back of the hand outward, claws curling round the shaft's front to its inner side.
- **Fix** (`scripts/spear_regrip.py`, run by `work/gripfix_1212/spear_fix_v2.sh` on the pass-3 body
  `work/before/rob_troglodyte_v3_nospikes.glb`): the hand turns exactly 180 deg about its own finger axis in every key
  (forearm +45 / wrist +45 instead of -45 / -45, the hand key solved so its world orientation is the old one turned
  180 deg; the Spear socket turned 180 deg about z), so the tip keeps its world direction in every frame (the point
  still leads in both attacks) and the palm, claws and index face the shaft from the outside. The shaft now runs on
  the body side of the hand, so the right upper arm swings out 9 deg at the shoulder (constant, clavicle frame; 6 deg
  still hit the thigh in Taunt's knee lift). Then `spear_clear.py` per clip, two rounds (max 25 deg, 35/45 where
  needed: AttackMelee2 31.9, Hit2 35.3), `spear_drop.py` (Death and Death2 let go at 0.233 s; Death2 at 0.3 s left
  one let-go frame failing the grip gate), then `work/gripfix_1212/final_build_v2.sh`: spikes, export, `l9_final.sh`
  with SKIP_REPAIR (only keys and the socket changed; LOD meshes and textures are the installed ones).
- Candidate `export/rob_troglodyte.glb` sha256 1f4d6f554c1e133a099156715c56b250b305123ea00b19bec9dacc6d439021ca
  (spear prop unchanged, a17f19de…). Gates in `review/gates/final/` (`work/gripfix_1212/final.log`): winding 0 on
  both; check_viewer rc 0; shared run_gates FAIL rows 1900 vs 1906 installed (`work/gripfix_1212/fail_rows.py`: no
  (clip, check) group rose; AttackRanged arm_body_penetration R went away); grip_audit_gate PASS, 0/1091 held frames
  failing (before: 0/1095, the gate cannot see which side the palm faces); spear_body/spear_floor as installed except
  AttackMelee2 2.45 cm one frame (installed 1.67), Death -1.34 cm under the floor one frame (installed -0.46).
- Open: `spikes_gate` FAIL on LOD3 only, Hit 0.625 s "spear 8.59 into Spike_B": the butt passes 4.7-5.7 cm from the
  nearest back-spike vertex on every tier (`work/gripfix_1212/probe_spike.py`), LOD0-2 report 0; the gate's
  nearest-face sign test on the 108-triangle LOD3 spikes calls it inside. arm_hand_gate: Taunt R claw 2.2 cm into
  the thigh on 2 frames of the knee lift (12 deg abduction leaves 2.1 cm, `work/gripfix_1212/taunt_try.sh`;
  installed 0); wrist turn on top of the clips rose in AttackMelee2 (29.8 deg, was 14.5) and Hit2 (35.3, was 17.0).
- Sheets: before/after `rise_of_baa/grip_audit/fixes/troglodyte_gf_before_after.png`; world close-ups four sides
  `work/gripfix_1212/views_troglodyte_gf_before/` and `views_troglodyte_gf_after/`, Taunt `views_taunt/`.
- Installed state kept: `work/before/rob_troglodyte_installed_20261211.glb` (b7d5350a…), gates
  `review/gates/installed_20261211/`. Rollback of the candidate: copy that file back to `export/`.

Installed 2026-12-11 (coordinator: "the troglodyte reads well against xm1214-16"; spikes, the AttackMelee2 floor clamp,
then "install rob_troglodyte (and its spear)") with `rise_of_baa/scripts/l9_install.sh troglodyte a=... b=... c=...`
(the spear as the viewer prop): `tools/install_model.py export/rob_troglodyte.glb --engine` ->
`assets_source/engine/models/rob_troglodyte.glb` (sha256 b7d5350a23e72ee81d165d3e247b6a392edc4cc5a4bb12dc3089149c7ec6d637,
equal to the gated export; `review/gates/final/install_sha256.txt`) and `rob_troglodyte_spear.glb` (sha256
a17f19de896ac1daeff8d291a967652e566950cc8f6c0103d4b82a9ef8ea06cf), runtime copies in `assets_dev/engine/models/`. The
viewer is rebuilt from the engine copy (`review/viewer/rob_troglodyte_<t>_installed.glb`, check_viewer passed); the
lease is released. Bindings: the block `# >>> L9 troglodyte` in `rise_of_baa/bindings_draft.yml`
(`rise_of_baa/scripts/l9_bindings_troglodyte.yml`: 730-732, scale 80, the spear on the Spear socket, ranged and cast
play AttackMelee2 from the jaw). Composite row published (`work/row.json`), check_composite passes (54 rows ready, no
console errors).
All-worlds validation after both installs (`rise_of_baa/scripts/validate_after_build.sh`,
`rise_of_baa/work_l9_validate_outlaw_trog.log`): 1378 descriptors on 416 models, 0 refused.

Pass 4 (coordinator 2026-12-11), on top of the candidate below:

- Spear (`work/spikes/spear_fix.sh` -> `work/spikes/speared.glb`): the wrist turns the spear out of the head, the legs
  and the floor (`spear_clear.py`, smoothed keys: AttackMelee 20.3°, AttackMelee2 15.3°, Taunt 6.8°, Hit 18.3°, Hit2
  17.0°); AttackMelee2's tip no longer dips under the floor (lowest +1.2 cm, was -3 to -4 cm). In Death and Death2 the
  spear leaves the claw and falls to the floor, and Dead keeps it lying there (`spear_drop.py`, keys on the Spear
  socket; Death dips 0.46 cm under the floor in 2 of 68 frames as it lands). `spear_floor.py`: no other clip under the
  floor except the unused AttackRanged; `spear_body.py`: no body vertex in the shaft in any clip.
- Dorsal spikes (`scripts/spikes_build.py`, `scripts/spikes.json`): B six bone-tan horns on red-brown collars along the
  head and spine (views 1-3 of xm1215), C eight green spines on orange collars with a two-spine head crest (xm1216). Each
  spike is a tapered, curved cone on a collar sunk into the skin, skinned as the skin under its root (the axial joints'
  blend at the root face, top four), one primitive per tier on every LOD and shadow mesh (LOD0 840 / 1,120 triangles,
  LOD1 480 / 640, LOD2 192 / 256, LOD3 108 / 144); default material and tier A a transparent `Spike_Hidden` (as the
  dwarf's horns), B and C their own strip paints (B bone-tan, darker tips; C yellow-green, lighter tips). The spikes are
  no longer a departure from Maestro.
- Spike gates (`review/gates/final/`): `spikes_gate.py` (spike in body, body in spike, spike on spike, spear against
  spikes; every clip, every LOD and shadow mesh) PASS, worst 0.32 cm (B1 on B2 in Death2); `spike_roots.py` (every
  collar ring point inside the skin) PASS. Dead troglodytes lie on their backs, so B's and C's spikes go into the
  ground in Death and Dead, as in Maestro's death frames.
- Final gates (`rise_of_baa/scripts/l9_final.sh` with SKIP_REPAIR: the far LODs are pass 3's repaired ones):

  | Gate | Installed | Base |
  |---|---|---|
  | winding (body, spear) | 0, 0 | 0 |
  | lod_check LOD1 / LOD2 / LOD3 mean, p95 | 2.0, 8.8 / 2.1, 7.4 / 2.6, 8.7 | |
  | reduction_uv LOD1 escaping, body / head | 170 / 65 (spikes 0) | 269 / 118 |
  | shared gates FAIL rows | 1905 | 1910 |
  | check_viewer | pass | |

  The shared gates differ from the base only in arm_body_penetration (11 rows against 16); lod_ratio and
  head_penetration have no FAIL row. arm_hand_gate: the right hand as pass 3 (the claw on the shaft; AttackMelee2's
  hand 6.0 cm into the body as the base's), Hit 0 cm (pass 3: 0.8-1.8 cm), Hit2 0 cm (base 6.0).
- Grip audit (`rise_of_baa/grip_audit/work/run_one.sh troglodyte`): PASS in the 15 clips that hold the spear (offset
  1.71 cm, angle 0.6°, sink 0.11 cm, wrap 156/176/178°); Death, Death2 and Dead let go of it by design, so the audit
  marks them FAIL. Values against Maestro: A 0.95, B 0.98, C 1.00.
- Shots: `review/shots_sheet_<t>.png`, `_close.png`, Maestro `review/vs_maestro_<t>.png`; spike work sheets in
  `work/spikes/`.

## Candidate (2026-12-11, before pass 4)

- Lease `engine:rob_troglodyte` (owner rob_L9). Candidate `export/rob_troglodyte.glb` (sha256 0054e859…) and the spear
  prop `export/rob_troglodyte_spear.glb` (sha256 a17f19de…).
- Body UVs: Troglodyte #0: 56.9 % → `work/uv_rob2.npz` 65.8 %, stretch 1.22, fragments 0.2 %. AO `textures/tp_ao_2k.png`.
- Meshy body retextures (10 credits each): A 01a26445-0313-7534-864f-9db2335ce31a, B 01a26445-1b0f-74dd-aa23-c23b1d657b0d,
  C 01a26445-37f3-706d-92d6-11ecc3d19e73. C 02_back's loincloth hem over the tail root made transparent
  (`scripts/mask_hem.py`). Body regions: A green, orange, yellow; B green, light stripes (val ≥ 0.64 after the grade),
  ochre; C cyan, yellow, green, purple.
- Head set (Soldier route, coordinator 2026-12-11): the open-mouth TrogHead keeps its layout (`work/uv_head_keep.npz`,
  66.5 %, `texpass_head.json`), head AO `textures/tp_head_ao_1k.png`, L1's head masters per tier
  (`scripts/prep_head_masters.py`, alpha < 16 cleared), Meshy head retextures (10 credits each): A
  01a264bc-cb01-7764-9d05-758acd6b7883, B 01a264bc-e8b7-71c3-9c7f-2afd58ac9a80, C 01a264bd-0905-7168-9457-4a2e94ec0774.
  `compose_head.py`, `head_value.py` (head skin × 0.6 on A, × 0.45 on B in linear RGB: Meshy painted the heads about
  twice as bright as the bodies), `head_tier_regions.py` (`scripts/head_regions.json`), `finalize_head.py`.
- Value against Maestro xm1214-16 (`value_vs_maestro.py`, maestro/ours): A 0.95, B 0.98, C 1.00 (`rob.json` value_gain
  a 0.79, b 0.68, c 0.89). `add_tiers.py` sets the base's non-white baseColorFactor (Trog_B, TrogHead_B 0.8/0.86/0.76)
  to white, so the B tint no longer darkens the new paint twice.
- Spear (coordinator: "add the spear socket"; grip audit 2026-12-11: "close the claw onto the shaft surface, no
  sinking"): `scripts/spear_build.py` adds the joint `Spear` under Bip02 R Hand and the prop (the Xeen orc spear, 1.5 m,
  shaft × 2.2), `scripts/spear_paint.py` repaints the wood dark brown with a red binding (Maestro). The claw is solved on
  the finger skin (`curl_mode: surface`): middle and end segments touch the shaft, sink ≤ 2 mm, wrap ≥ 120°; every clip
  holds Standing's finger rotations and translations (Backpedal moved the finger joints 4 mm). Params
  `work/spear/params_accepted.json` (the older joint solve: `params_v6_accepted.json`).
  `rise_of_baa/grip_audit/work/run_one.sh troglodyte`: GRIPAUDIT PASS in all 18 clips (offset 1.71 cm, angle 0.6°,
  sink 0.11 cm, wrap index/middle/ring 156/176/178°, gaps ≤ 0.20 cm); `grip_sheet.py` back-of-hand 0 mm in 18/18
  (`review/grip/grip_spear_final.png`). Spear against the body: 10 of 629 frames within 2 cm (spear_search).
- Ranged and cast: the base's AttackRanged is an overhand throw; with the held spear its tip goes 0.5 m into the floor
  (`work/ranged_sheet.png`). Infernal (731) and Plague (732) have a ranged Water attack and Poison Spray, so the draft
  binding (`rise_of_baa/scripts/l9_bindings_troglodyte.yml`) plays AttackMelee2 for ranged and cast (a thrust with the
  jaws open at 0.4 s) and releases from the jaw node XhalfJaw. AttackMelee2's spear tip dips 3-4 cm under the floor in
  a few frames.
- Final gates (`review/gates/final/`, `rise_of_baa/scripts/l9_final.sh`, far LODs repaired r25_12):

  | Gate | Candidate | Base |
  |---|---|---|
  | lod_check LOD1 mean / p95 | 2.0 / 8.8 | |
  | reduction_uv LOD1 escaping, body / head | 170 / 65 | 269 / 118 |
  | winding (body, spear) | 0, 0 | 0 |
  | shared gates FAIL rows | 1907 | 1912 |
  | check_viewer | pass | |

  arm_hand_gate differs from the base only in the right hand: finger stretch p99 / max 1.11-1.20 / 1.41-2.03 (base
  1.00-1.11 / 1.02-1.54; the claw closed around the shaft) and the hand 0.8-1.8 cm into the body in Hit and
  AttackRanged (base 0; Hit2 6.0 → 0).
- Base-shape departures (candidate): Maestro's B and C spikes were not modelled yet; pass 4 above adds them.
- Viewer `review/viewer/`, shots `review/shots_sheet_<t>.png` and `_close.png`, Maestro `review/vs_maestro_<t>.png`.
