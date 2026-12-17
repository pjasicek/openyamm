# rob_griffin: Rise of Baa Corrupted, Razorclaw and Fallen Griffin (784-786), R route (lane B2)

Installed the B2 repaint on 2026-12-12. Earlier L8 notes follow the current build record.

## T2R build record

The original T export is `work/before_t2r/rob_griffin_t.glb` with SHA256
`da596a9c40458753bdb4c7b3786ef6ebab7e63104c65e157fc25914213185ce3`. The new export keeps all three skin names and the draft
bindings. The base file remains unchanged. The engine model has no active actor binding yet.

The body uses `work/uv_rob1.npz` with 68.6% coverage, p90 stretch 1.183, body density
spread 1.116 and 0.43% fragment area. Meshy 7 used the accepted front, left, back and
right views with original UVs at 4K. Total spend was 20 credits. The inputs are in `creature_3d_progress.json`.

- body a `01a269d6-0bc7-730d-b613-b00fb5ffc5c9`
- body c `01a269d6-298a-7391-b47e-d235d521ab51`

The B2 scripts in `rise_of_baa/lanes/b2` compose the 2K base colour and 1K maps, grade the regions and
fill the gutters last. B uses A's paint with its own ramps.

A uses a golden ochre feather grade. B shares the same feather and lion-body regions, with lighter
plumage. `b2_touch.py` fills small gaps in the feather mask to stop gold flecks showing through white.
Tiny amber flecks remain near the cheek and wing in the close view. C has a separate paint with a
recoloured lion body.

### Intermediate LOD checks before repairing the UVs

The far meshes passed r25_12 in run `rob_griffin_20261212_132446`. After the local adjustment,
`fix_variant_maps.py --all --param` refreshed the far maps on the same geometry. UV audit found
zero escapes at LOD0, LOD2 and LOD3. Before the final UV pass, 293 of 4593 LOD1 faces crossed a chart
or sampled outside it. The original staged mesh had 245 such faces against its own atlas. The LOD1
switch on the repair pass measured 2.6% outline and 10.1 colour difference.

### Final checks

The final `b2_lod1.py` pass retracts coarse UV corners that cut across a concave island. Each shadow
uses the corresponding colour triangles' UVs. No triangles were added or removed. The final audit found
zero escaping faces at every level. The LOD1 comparison is `review/lod1_before_after.png`.

Triangle counts from LOD0 through LOD3 are 9188 / 4593 / 2297 / 1147. `b2_verify.py` checked
5 clips, skin joints and inverse binds against the base, then compared the indexed positions, normals,
joints and weights at LOD0/1 to the staged geometry. All four levels keep the tier ramps.

`rise_of_baa/scripts/install_batch.sh` used `tools/install_model.py --engine`, kept the existing normal-map
sidecar and cooked Android. Winding passed on the export and both source and desktop copies.
Validation across all worlds reported 1382 descriptors on 420 models, 0 refused. The installed viewer switched
15 times without a failure and the composite check passed.
The Android cook resumed from saved receipts. Both profiles passed the hash check for all 164
textures in this group. The logs are in
`rob_rat_claude/work/install_batch.v8Oj5CTA/`.

- Export and installed source SHA256 `afeca69b11d1b23723d18354ce568ff770bb6f19241aac8614e67543afab6d56`
- Desktop SHA256 `a6d41f88d6b51dbae345de7f66f0f7fb43df8b2fbc590a419a8eb675a295ef1b`
- Review files include `review/before_after_t2r.png`, `review/tiers_vs_maestro.png` and `review/shots_sheet_*.png`.

## Historical T build

Orchestrator: [rise_of_baa/ORCHESTRATOR.md](../rise_of_baa/ORCHESTRATOR.md) §4.5; lane brief
[rise_of_baa/lanes/L8.md](../rise_of_baa/lanes/L8.md), worker brief
[L8_batch3_workers.md](../rise_of_baa/lanes/L8_batch3_workers.md). First review as a **candidate** (batch 3, worker W2), not
installed. Pending row `work/row.json`.

## Base

- `assets_source/worlds/mm7/models/mm7_m258.glb` (MM7 griffin), sha256
  `b6a31e7c2d716c715ee8d5dd192ba33066681eefea2dd25f955345f796f00b80`; cooked
  `assets_dev/worlds/mm7/models/mm7_m258.glb` sha256
  `477d0980a2ae2003b22bf6d92615fe6baecef7fddcb41adfb6b0862e3d0407d2` (differs by design). Read only.
- Base regions: 0 head, chest, wing coverts and tail tuft feathers; 1 wing primaries; 2 the lion body. Beak and claws
  unmasked (yellow, kept: Maestro's are yellow too).
- Clips: Attack, Dead, Death, Fly, Hit (no Standing: Fly is the idle and the default clip).

## Silhouette check (`review/silhouette_vs_maestro.png`)

Same eagle-fronted, lion-bodied griffin. Maestro stands with wings raised; MM7's hovers in Fly. Tiered.

## Colours (Maestro stand frame a, view 2, mean × 1.3 with hue filters; `work/maestro_sa2.png` the enlarged frames)

| Skin | Row | Chest, coverts, tuft (ch 0) | Primaries (ch 1) | Body (ch 2) | Head (ch 3, new) |
|---|---|---|---|---|---|
| rob_griffin_a | Corrupted 784 | #8a4c08 (chest #855207 measured) | #8c3e06 (#823f04) | #7a4216 (#744312) | #845418 (#7c5418) |
| rob_griffin_b | Razorclaw 785 | #d8d8d6, contrast 0.8 (#b2b0af) | #d2d2d0, contrast 0.8 | #7a4216 (#724014) | #d8d8d6 |
| rob_griffin_c | Fallen 786 | #2c2c27, lift 0.2 (#22221e) | #34332c, lift 0.2 (#34332c, darkest half #1c1b15) | #7a4216 (#714015) | #d6d7d6 (#a8a9a9) |

Three rounds against `review/tiers_vs_maestro.png`: the first, at the measured × 1.3, read yellow-gold and orange-tan
in the viewer; A's feathers and every body were taken down twice to Maestro's ochre-orange and tawny brown.

## Build (`scripts/build.sh`)

`xeen_tiers.py` (`spec_griffin.json`; A from `m258_a`, B from `m258_b`, C from `m258_c`) → `add_region.py`
(`body_griffin_head.json`: channel 3 = region 0 inside the head box x ±0.32, y 1.42-2.1, z 0.45-1.3, feather 2) →
`export/rob_griffin.glb`.

## Gates (2026-12-10, `scripts/gates.sh`)

- LOD0 9,188 triangles (unchanged); regions cover 92 % of the front silhouette (`front_coverage.py`).
- `check_winding.py`: 0 inverted. `clips_unchanged.py`: 5 clips, 435 channels, skin and 8 primitives identical.
- Viewer `review/viewer/` (`rob_review_viewer.py griffin`), `check_viewer.mjs` exit 0 (3 tiers, 15 switches,
  `work/check_viewer.json`).
- Shots `review/shots/` (Fly 0 front/quarter/right, Fly 0.5, Attack 0.6, Hit 0.3, Death 1.0, head quarter/front),
  sheets `review/shots_sheet_{a,b,c}.png`, read; `review/tiers_vs_maestro.png`.

## Installed (2026-12-10)

- `python3 tools/install_model.py level_generation/creatures/rob_griffin_claude/export/rob_griffin.glb --engine` (through `rise_of_baa/scripts/install_t_batch.sh` and heavyslot).
- Source `assets_source/engine/models/rob_griffin.glb` sha256 `da596a9c40458753bdb4c7b3786ef6ebab7e63104c65e157fc25914213185ce3` (= export); cooked `assets_dev/engine/models/rob_griffin.glb` sha256 `fc5396ee1e0abe658e27725c42016ab691572c093139ab4405773a7d0f3c97b7`.
- Draft binding: `rise_of_baa/bindings_draft.yml`, block `L8 griffin` (`scripts/bindings_l8.py`: the base's binding, Rise of Baa MonList height and radius). Not bound in any actors.yml yet.
- `openyamm --headless-validate-actor-models --all-worlds`: 1378 descriptors on 416 models, 0 refused (no complaint about the unbound model).
- Review viewer rebuilt from the engine source; `check_viewer.mjs` exit 0 on it and on the composite.

## Open

- Tail tufts: Maestro's are dark grey on all three; ours take the feather colour (A orange, B white; C matches). The
  mask's four channels are used.
- The Fallen Griffin's white-speckled coverts, Razorclaw's pink ear tufts: pattern and part, not carried over.
