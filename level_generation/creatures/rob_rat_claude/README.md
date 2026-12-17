# rob_rat: Rise of Baa Blackfang, Blood and Plague Rat (727-729), R route (lane B2)

Installed the B2 repaint on 2026-12-12. Earlier L8 notes follow the current build record.

## T2R build record

The original T export is `work/before_t2r/rob_rat_t.glb` with SHA256
`dc2e07932e316c0d7423d604a7e1e13c76968bf57f2d1acb920b3ee75fd69e55`. The new export keeps all three skin names and the draft
bindings. The base file remains unchanged. The engine model has no active actor binding yet.

The body uses `work/uv_rob1.npz` with 76.6% coverage, p90 stretch 1.203, body density
spread 1.151 and 0.56% fragment area. Meshy 7 used the accepted front, left, back and
right views with original UVs at 4K. Total spend was 20 credits. The inputs are in `creature_3d_progress.json`.

- body a `01a269d5-a98f-7081-9971-4fced582dffa`
- body c `01a269d5-c104-7121-8780-2e9297b13979`

The B2 scripts in `rise_of_baa/lanes/b2` compose the 2K base colour and 1K maps, grade the regions and
fill the gutters last. B uses A's paint with its own ramps.

The staged MM6 mesh keeps the T collar removal. `scripts/remove_collar.py` removes the separate studs
and the masters paint the band as fur. A uses the dark fur, grey skin and pink skin regions from
`scripts/tier_a.json`. B uses the Maestro ratio for fur and grey skin with red eyes. C has its own paint
with a blue-black ramp. `b2_touch.py` isolates the central tooth shell before gutter fill and restores ivory
on A and B. The MM6 body remains bulkier than Maestro's rat.

### Intermediate LOD checks before repairing the UVs

The far meshes passed r25_12 in run `rob_rat_20261212_125435`. After the local adjustment,
`fix_variant_maps.py --all --param` refreshed the far maps on the same geometry. UV audit found
zero escapes at LOD0, LOD2 and LOD3. Before the final UV pass, 191 of 2066 LOD1 faces crossed a chart
or sampled outside it. The original staged mesh had 289 such faces against its own atlas. The LOD1
switch on the repair pass measured 1.9% outline and 8.7 colour difference.

### Final checks

The final `b2_lod1.py` pass retracts coarse UV corners that cut across a concave island. Each shadow
uses the corresponding colour triangles' UVs. No triangles were added or removed. The final audit found
zero escaping faces at every level. The LOD1 comparison is `review/lod1_before_after.png`.

Triangle counts from LOD0 through LOD3 are 4178 / 2066 / 1044 / 518. `b2_verify.py` checked
11 clips, skin joints and inverse binds against the base, then compared the indexed positions, normals,
joints and weights at LOD0/1 to the staged geometry. All four levels keep the tier ramps.

`rise_of_baa/scripts/install_batch.sh` used `tools/install_model.py --engine`, kept the existing normal-map
sidecar and cooked Android. Winding passed on the export and both source and desktop copies.
Validation across all worlds reported 1382 descriptors on 420 models, 0 refused. The installed viewer switched
33 times without a failure and the composite check passed.
The Android cook resumed from saved receipts. Both profiles passed the hash check for all 164
textures in this group. The logs are in
`rob_rat_claude/work/install_batch.v8Oj5CTA/`.

- Export and installed source SHA256 `580a0d17000935641dfa060ddb5c40c953189c89c283b69a1b3790d352f32ae6`
- Desktop SHA256 `78d6b60a03f20ebc9c5d5c077aae90283df3771d20f6bc1657a951a393f110e3`
- Review files include `review/before_after_t2r.png`, `review/tiers_vs_maestro.png` and `review/shots_sheet_*.png`.

## Historical T build

Orchestrator: [rise_of_baa/ORCHESTRATOR.md](../rise_of_baa/ORCHESTRATOR.md) §4.5; lane brief
[rise_of_baa/lanes/L8.md](../rise_of_baa/lanes/L8.md). Status: **installed** in the engine 2026-12-10 (user approved the T pilot: "Approve, install T families"). Redone 2026-12-10 to the
user's choice "darker T, collar removed" (decision `rat_collar`). Shown in the composite viewer
`rise_of_baa/viewer/index.html#rat`.

## Base

- Installed source `assets_source/worlds/mm6/models/mm6_rat.glb` (MM6 rat), sha256
  `e681b5a92d06c9ef07f091810cdd93d544448aefa320351a73d064d617f40462`, = `mm6_rat_reduce_claude/export/mm6_rat_sprint.glb`.
- Cooked runtime copy `assets_dev/worlds/mm6/models/mm6_rat.glb`, sha256
  `1ac9d5d9a44c6069ab66dde121b5f0fc47c29cb97ec9db3378adc15274c92b67` (differs by design: the cook).
- Read only. Base regions: 0 bare skin (face, ears, paws, legs, tail), 1 fur, 2 eyes.

## Collar removal (`scripts/remove_collar.py`, on a copy)

- MM6's spiked collar is ten separate closed stud parts around the neck (`scripts/collar_parts.py` lists every welded
  part with bounds, colour and joints). Every primitive drops the parts that lie inside the box x ±0.08, y 0.03-0.175,
  z 0.295-0.33 and have under 200 triangles: LOD0 382 of 4,560, LOD1 214, LOD2 42 (its studs are 2-6 triangle cards),
  LOD3 none (already gone); the four shadow meshes the same. Vertices, joints and weights stay; only the index
  accessors are rewritten.
- Weights: the studs weigh on Head, Neck1, FrontPaw_R and FrontPaw_L, which the body also uses; 23 joints carry
  weighted vertices before and after (the script fails if any joint loses its last one).
- The black band the studs sat on is body surface outside every region: its texels go into the fur channel of each
  LOD's mask, and its painted stud dots are flattened to the band's median in the base colour, so every tier draws an
  even fur-coloured neck.

## Maestro and colours

Sets `rise_of_baa/native/xm1187` (A), `xm1188` (B), `xm1189` (C), stand frame a, view 2 (side). The redo samples the
darkest third of each box by luminance (`scripts/maestro_colours.py --darkest=0.333`), × 1.3, not the whole-body mean
that made batch 1 too light:

| Box | A | B | C |
|---|---|---|---|
| fur (body) | #191918 | #2a2928 | #25243d |
| legs, belly | #373534 | #4c4a48 | #47435c |
| face | #1e1d1d | #322e2d | #343148 |
| tail (mean) | #342927 | #3d3332 | #3d3440 |

| Skin | Row | Fur (ch 1, contrast 0.85) | Face, legs, belly (ch 3, contrast 0.85) | Tail, ears (ch 0) | Eyes |
|---|---|---|---|---|---|
| rob_rat_a | Blackfang Rat 727 | #1c1b1a near-black | #3a3433 | #68504c | #857c3a |
| rob_rat_b | Blood Rat 728 | #2e2620 near-black, warm brown | #463b3a | #856863 | #9a221c |
| rob_rat_c | Plague Rat 729 | #25243d blue-black | #3c3750 | #7d697a | #4a5ad0 |

The skin channel keeps a slight pink cast (Maestro's toes and ears are pink); the tail stays MM6's pink-brown, as in
his frames.

## Build (`scripts/build.sh`)

1. `remove_collar.py` base → `work/build/0_nocollar.glb`.
2. `xeen_tiers.py` → `work/build/1_tiers.glb` with `spec_rat.json` (all three skins from `rat_a`).
3. `add_region.py` with `body_rat_skin.json`: channel 3 = region 0 in front of the tail root (z > -0.125) plus the
   face box (ears excluded), so region 0 keeps only the tail and ears.
4. Output `export/rob_rat.glb`; `rat_a/b/c` stay in the copy, only `rob_rat_*` are bound.

## Numbers and gates (2026-12-10, redo)

- LOD0 4,178 triangles, LOD1 2,066, LOD2 1,098, LOD3 570; regions cover 99 % of the front silhouette
  (`rise_of_baa/scripts/front_coverage.py`).
- `check_winding.py`: 0 inverted closed parts.
- `claude_shared/reduction_uv_audit.py` vs the base: LOD0, LOD2, LOD3 0 escaping faces; LOD1 289, all of them MM6's
  own (the base against itself has 310 on LOD1; the removal adds none).
- `rise_of_baa/scripts/clips_unchanged.py --triangles-removed` vs the base: 11 clips, 759 channels and the skin
  byte-identical; vertex attributes identical, the copy only drops 1,276 of the base's triangles.
- Viewer `review/viewer/` (`rise_of_baa/scripts/rob_review_viewer.py rat`), `check_viewer.mjs` exit 0 (3 tiers, 33
  clip switches); the composite page with no hash, `#rat` and `#imp` also exit 0.
- Shots read: `review/shots/` (`CREATURE_3D_TOKEN=<lease> scripts/shots.sh`), sheets `review/shots_sheet_{a,b,c}.png`;
  Maestro comparison `review/tiers_vs_maestro.png`.

## Installed (2026-12-10)

- `python3 tools/install_model.py level_generation/creatures/rob_rat_claude/export/rob_rat.glb --engine` (through `rise_of_baa/scripts/install_t_batch.sh` and heavyslot).
- Source `assets_source/engine/models/rob_rat.glb` sha256 `dc2e07932e316c0d7423d604a7e1e13c76968bf57f2d1acb920b3ee75fd69e55` (= export); cooked `assets_dev/engine/models/rob_rat.glb` sha256 `2aa14a146a189ccc62ace4f5ad76487266ebc1b2e8b4d6c0e7afb15efbacf20f`.
- Draft binding: `rise_of_baa/bindings_draft.yml`, block `L8 rat` (`scripts/bindings_l8.py`: the base's binding, Rise of Baa MonList height and radius). Not bound in any actors.yml yet.
- `openyamm --headless-validate-actor-models --all-worlds`: 1,378 descriptors on 416 models, 0 refused (no complaint about the unbound model).
- Review viewer rebuilt from the engine source; `check_viewer.mjs` exit 0 on it and on the composite.

## Open

- Plague Rat's glowing blue flecks, back spikes and tail band are not carried over (pattern and parts).
- Eyes are MM6's large eyeballs (Maestro's are small).
