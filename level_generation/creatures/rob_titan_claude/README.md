# Rise of Baa Corrupted, Fallen and Doom Titan (757–759)

The engine uses the B1 retexture described under [T2R](#t2r). The original L8 build is retained below for comparison.

## Original T build

Orchestrator: [rise_of_baa/ORCHESTRATOR.md](../rise_of_baa/ORCHESTRATOR.md) §4.5, §5 (lightning sword); lane brief
[rise_of_baa/lanes/L8.md](../rise_of_baa/lanes/L8.md), worker brief
[lanes/L8_batch3_workers.md](../rise_of_baa/lanes/L8_batch3_workers.md). Status: **candidate** (batch 3, worker W1),
not installed.

## Base

- `assets_source/worlds/mm7/models/mm7_m414.glb` (MM7 titan), sha256
  `aad98e82544d080c79d480b83cac7388f8d30410bda34906b055a389801ba1c1`; cooked `assets_dev/worlds/mm7/models/mm7_m414.glb`
  sha256 `23b32152dce34da067163afc0f558c0467a4a99c46e3fb904b4ef88ffa264034` (differs by design). Read only.
- Base regions 0 = the blue scale armour (chest, skirt, bracers, greaves), 1 = the crest; skin, helmet and gold trim
  unmasked. Sword attachment `assets_source/worlds/mm7/models/mm7_m414_sword.glb` (node Sword), sha256
  `9f778b562ff7d90c15f6fd3487e52ff0b2d8d3a21cbd567616c6e8e87c00e7fa`; no emission.

## Silhouette check (`review/silhouette_vs_maestro.png`)

Same crested, muscular giant with a sword. A and C are bare-chested (loincloth / skirt), B wears scale armour; the
base's chest armour is tiered as skin on A and C. Maestro's sword is a lightning bolt (see Sword).

## Colours (Maestro stand frame a, view 0, mean × 1.3; darkest half for dark parts)

| Skin | Row | Skin (ch 3) | Chest + greaves (ch 2) | Skirt + bracers (ch 0) | Crest (ch 1) |
|---|---|---|---|---|---|
| rob_titan_a | Corrupted 757 (xm1211) | #a59d99 (#d7c8c1 / #a89f9b) | as skin, contrast 0.3 | #b8645a (red stripes #f4a392, all #fbd3c8) | #6a1512 (#370b0a) |
| rob_titan_b | Fallen 758 (xm1212) | #948c86 (#aea6a0 / #85827d) | #94703f (#bb9a79 / #795b40) | #9a7446 (#c09569 / #8c6848) | #4e3823 (#563f2a / #4e3823) |
| rob_titan_c | Doom 759 (xm1213) | #50668a (#6f88a4 / #50647f) | as skin, contrast 0.3 | #3f4cb8 (#505fcf / #3b44b8) | #3a2f9a (helmet #393f83) |

First round (skin A #b8b0ac, B #a49c96, C #5a7090; B gold #a6814f) read too light in the viewer; taken down once.

## Build (`scripts/build.sh`)

`xeen_tiers.py` (`spec_titan.json`: ch 0, 1) → chest and greaves split out of ch 0 (`body_titan_chest.json`,
`include_channels: [0]`, torso box above the belt and lower-leg box) → skin (`body_titan_skin.json`: warm, low
saturation) → `export/rob_titan.glb`. `scripts/round.sh` runs the build and every gate.

## Sword (`scripts/build_sword.sh`)

`export/rob_titan_sword.glb` (sha256 `b7de418def73aa8c3df2536c68e4730c383a6bf9497e2c545882c8217475feb9`): a copy of
the base sword whose three materials (`Sword_A`, one per base tier) get the blade mask
(`scripts/sword_blade_mask.py`: texels of triangles above the guard, steel by saturation, guard rows excluded, 31 % of
the 256×1024 texture) as emissive texture and `emissiveFactor` [0.4, 0.62, 1.0] (pale blue-white, linear) with
`openyamm_pulse` [0.2, 0.8] (`claude_shared/emission.py`). A static held item: it glows whenever drawn; the
emissive texture makes it bloom. Geometry, UVs and base colour unchanged (`scripts/geometry_unchanged.py`: 4
primitives and the node identical). Preview `review/sword_emission.png` (offline raster; the review viewer draws
the body only). For lane L8: install it as its own attachment and bind it on node Sword in place of
`mm7_m414_sword.glb`; the base's `glow: [sword]` events and socket stay valid (same node).

## Gates (2026-12-10)

- LOD0 8,946 triangles (unchanged); regions cover 80 % of the front silhouette.
- `check_winding.py`: 0 inverted (body and sword). `clips_unchanged.py`: 10 clips, 1,710 channels, skin and 8
  primitives identical.
- Viewer `check_viewer.mjs` exit 0 (3 tiers, 30 switches). Shots `review/shots/` (walk = WalkHeavy, the binding's
  walking clip), sheets `review/shots_sheet_{a,b,c}.png`, `review/tiers_vs_maestro.png`.

## Installed (2026-12-10)

- `python3 tools/install_model.py level_generation/creatures/rob_titan_claude/export/rob_titan.glb --engine` (through `rise_of_baa/scripts/install_t_batch.sh` and heavyslot).
- Source `assets_source/engine/models/rob_titan.glb` sha256 `a4e561f166c9081e0303851bd24ea08ef09c56ebb6901da19c687a4fd098afbd` (= export); cooked `assets_dev/engine/models/rob_titan.glb` sha256 `87325c49cc7f51b18e1a46624ccf71130f4a448cedbcb3faee65c2332eb43a4d`.
- The sword is its own attachment, `engine/models/rob_titan_sword.glb` (the MM7 sword with an emissive blade), installed beside it.
- Draft binding: `rise_of_baa/bindings_draft.yml`, block `L8 titan` (`scripts/bindings_l8.py`: the base's binding, Rise of Baa MonList height and radius). Not bound in any actors.yml yet.
- `openyamm --headless-validate-actor-models --all-worlds`: 1378 descriptors on 416 models, 0 refused (no complaint about the unbound model).
- Review viewer rebuilt from the engine source; `check_viewer.mjs` exit 0 on it and on the composite.

## Open

- Helmet stays dark steel on every tier (Maestro: gold A, gold-bronze B, dark blue-violet C); all four channels used.
- A and C: the chest armour as skin keeps its outline and gold collar trim; A's loincloth has no stripes, its
  bracers share the skirt colour; B's greaves are gold (Maestro dark bronze), C's blue skin (Maestro violet).
- The sword glows in the base sword's shape; Maestro's jagged bolt, sparks and C's off-hand bolt are not modelled.

## Grip check (2026-12-11, lane rob_grip_check; installed the same day)

- Installed sword failed on every frame: handle axis 2.8 cm on the back of the hand, 16-22 handle vertices up to
  6.8 cm above it, fingers bent dorsal (inherited from `mm7_m414`), thumb 3-5 cm off; L7's `grip_sheet.py` back
  excess 33-35 mm in Attack, Death and Running.
- Fix `work/grip/fist_v12.glb` (scripts in `rise_of_baa/scripts/`): `fist_solve_rob.py --place --centre
  --thumb-twist-fix --pack` (socket moved 6.6 cm palmar into the palm channel; skin-based closed fist, fingers packed
  side by side, thumb over the index; thumb's ~19 % B_R_ForearmTwist weight moved onto the hand/thumb on all LODs;
  constant finger keys in every clip), then `arm_clear_rob.py ... Sword R Walking,WalkHeavy,March,Death` (right
  upper arm abducted at most 5.5 deg, Gaussian-smoothed, so the sword clears the right thigh).
- Gates: `grip_gate_rob.py` PASS on every clip at 48 fps; L7 `grip_sheet.py` back excess 0 mm on every frame, wraps
  index 151, middle 201, ring 170, little 75 deg; prop in body 0 in walks (Death and March 0.86 cm, single frames);
  head contact in Attack 3.8 cm and Fidget 2.6 cm existed before (3.4 and 3.0 cm). Arm/hand gate unchanged.
- Review: `review/grip_check/` (`before_after_world.png`, `before_after_handframe.png`, `before_after_l7.png`,
  `viewer/` with before_a and after_a; `check_viewer.mjs` exit 0). Runner: `work/grip/after_v12.sh`.
- Installed 2026-12-11 on the coordinator's "Titan: install": `export/rob_titan.glb` = `work/grip/fist_v12.glb`
  (the previous export kept as `work/grip/rob_titan_export_before_grip.glb`), installed with
  `tools/install_model.py --engine` together with the unchanged `export/rob_titan_sword.glb`
  (`rise_of_baa/scripts/install_titan_grip.sh`, through heavyslot). Sources equal the exports: `rob_titan.glb` sha256
  `b0ba07ff3255502f43cb43197a3c2837703059b35bdb3138e56be966c57c7c26`, `rob_titan_sword.glb`
  `b7de418def73aa8c3df2536c68e4730c383a6bf9497e2c545882c8217475feb9`. Actor-model validation: 1378 descriptors,
  0 refused. Review viewer rebuilt from the engine copy, `check_viewer.mjs` exit 0 (30 switches); `check_composite.mjs`
  exit 0. The sword's head contact in Attack and Fidget predates the fix and stays (coordinator).

## T2R

The original T export is archived in `work/before_t2r/rob_titan_t.glb` (b0ba07ff…). The attached sword remains
byte-identical to the installed source (b7de418d…). The B1 build follows `rise_of_baa/lanes/T2R_PLAN_20261212.md`.

- Layouts: body `work/uv_rob1.npz` 2K atlas 72.1 %, fragments 0.0 %, stretch p90 1.20, spread 1.14; head set 1K
  `work/uv_head1.npz` atlas 73.0 %, stretch p90 1.17, 19 islands.
- Meshy (60 credits), per tier own masters (TIERS.md): body A 01a269d6-6b60-7294-b727-8be995690bbf, head A
  01a269d6-80fc-757c-8b63-0e753bf1414f, body B 01a269d7-d7ef-755d-a820-d2a15c9e9dde, head B
  01a269d7-eeb2-769b-8fd6-4cc034db9153, body C 01a269d8-f2b7-74d6-82a5-fd91a0bc8a2f, head C
  01a269d9-0c8a-72f0-9ede-0dce65e825bf; all SUCCEEDED, downloaded in `meshy/retexture_{body,head}_<t>_v1/`.
- Paint: `t2r_b1_paint.sh titan <t>` per tier, `l6_head_paint.sh titan <t>`. Regions `scripts/tier_regions.json`: one
  identity region per tier (A red cloth, B gold scale, C blue-violet cloth).
- Touch-ups the orchestrator asked for (0 credits): `scripts/head_touch.json` (`l6_head_touch.py` ops recolour and
  copy_tier, clear_mask): A's crest-red dome and the grey-painted cheek/rear guards (head shell 1) to A's helmet
  gold; B's gold-tan face to A's grey stone face, B's red-brown dome cap to gold; C's guards (painted blotched skin
  with violet) to C's helmet blue, violet specks on C's face to its skin. `scripts/body_touch.json`
  (`t2r_body_touch.py`, last step of `t2r_b1_paint.sh`): violet specks on C's bare shoulders and chest. Sheets
  `review/t2r/touch_v6_{a,b,c}.png` (before = the first candidate's shots), `review/t2r/touch_v4body_c.png`.
- First full candidate (before the touch-ups): far LODs repaired (`CHOSEN r25_12`), shots and before/after vs T in
  `review/t2r/` (`before_after_<t>_{body,head}.png`, `shots_sheet_<t>.png`); its gates were not run.
- v7 restricts C's cloth ramp to the lower body and keeps violet out of its face, neck, chest and upper arms.
  At Standing 0 the right arm comes through the torso by up to 4.73 mm on the original mesh. The dark shoulder spot
  fell exactly on that patch (`review/t2r/shoulder_overlap.png`, exposed arm in red). `scripts/shoulder_stone.py`
  after the body paint matches those arm texels to the outer stone on A and C. The geometry is unchanged.
- Replay from the touch-up inputs in `scripts/` with `t2r_b1_paint.sh` and `l6_head_paint.sh` per tier, then
  `scripts/shoulder_stone.py` and `t2r_b1_candidate.sh titan v7 "a b c" a b c a b c`. This v7 uses the accepted
  r25_12 geometry from `rob_titan_20261212_204940`, v7 LOD0 images and ramps, and `fix_variant_maps.py --all --param`
  to transfer them onto its far levels. v6 and v7 have identical animations, weights and all 12 mesh primitives.
  Final LOD0–3 triangles 8,946 / 4,473 / 2,237 / 1,115. Final atlas after splitting the head from the locked body
  layout is 64.5% for body and 73.0% for head. No off-chart LOD0 triangles.
- Orchestrator accepted the v7 images and gate exceptions on 2026-12-12. Winding, texture, reduction UV, LOD, grip,
  model and viewer checks passed. Shared gates produced 1,169 failures against T's 1,155. The comparison flagged
  54 differences (`review/gates/final/vs_base.txt`). All 10 clips, 1,710 channels and the skin are identical to T.
  The four LOD0–1 changes are arm p99 sampling on duplicated UV edges. Weighted positions, faces and unique edges
  match exactly at both levels (4,753 / 8,946 / 13,689 and 2,479 / 4,473 / 6,942, `weighted_edges.txt`).
- At far levels the LOD2 ratio is 0.250056, arm stretch p99 peaks at 2.86, and minimum walking lift improved.
  The LOD3 right foot yaw uses three points in the bottom 5 mm against four for T. At Standing 0.875 s, 74° vs
  24° becomes 27.4° on both over the lower 50 mm, bottom 7.6 mm. At Walking 0.375 s, 98° vs 14° becomes 2° on both,
  bottom 1.7 mm (`sole_sampling.txt`). The LOD2 Death head overlap rises 22.0 → 28.5 mm in colour and 16.4 → 26.3 mm
  in shadow. Five aligned views in `review/t2r/death_peak.png` at 126/48 s and 122/48 s show the inherited arm pass
  and a little more neck under the chin. No visible new intrusion through the face or crest.
- Accounting for which thresholds are minimums leaves 51 worse readings (`directional_deltas.txt`). Three
  concern running contact in the shadow meshes. The largest change was on LOD3, 34.66% → 23.30%.
- The orchestrator approved the exceptions above and the final LOD1 UV adjustment on 2026-12-12.
  After far-level repair, run `rise_of_baa/lanes/b2/b2_lod1.py titan <in.glb> <out.glb>`.
  It removed all LOD1 chart escapes (203 body, 109 head before fitting). All four levels now show zero escapes.
  LOD1 body colour error relative to LOD0 improved from 22.0 to 21.2 at p95 and from 1.91% to 1.69% over 40.
  `review/gates/final/before_fit/` holds the prior measurements. The shared motion gates are from that build.
  After fitting, `fit_equal.txt` confirms byte-identical attributes at all indexed triangle corners except UVs,
  unchanged animations, skin, materials and images. Winding, texture quality and the UV audit were run again.
- Installed with `tools/install_model.py --engine` and the existing cook sidecar. Source SHA256
  `ec2620de55b35b0d8b8caa3e4c466596cd9d6c039cc4a310cca9a41ffa3849e0`, desktop
  `b950ca4b624d371feebfcaa0303ebafea5ad04ac1f09b2a1598547506e41c884`. Logs in
  `rob_titan_claude/work/install_batch.tj56Ht9x/` relative to `level_generation/creatures/`.
- Android cook and desktop verification passed for this batch. Of 36 retired keys, 72 files were removed
  across both profiles after the unreferenced check. No active or retired batch keys in `verify-final.log`.
  Installed viewer switched 30 times with no failures. Composite passed. All-world actor check had 0 refusals.
