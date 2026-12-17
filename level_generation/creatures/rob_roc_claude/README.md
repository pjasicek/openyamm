# rob_roc: Rise of Baa Carrion, Corrupted and Fallen Roc (793-795), R route (lane B2)

Installed the B2 repaint on 2026-12-12. Earlier L8 notes follow the current build record.

## T2R build record

The original T export is `work/before_t2r/rob_roc_t.glb` with SHA256
`2351d48dce3ea437bb449b27a057843ac25515b5f20dc4815e4343b4299b27aa`. The new export keeps all three skin names and the draft
bindings. The base file remains unchanged. The engine model has no active actor binding yet.

The body uses `work/uv_rob2.npz` with 71.2% coverage, p90 stretch 1.261, body density
spread 1.083 and 9.78% fragment area. Meshy 7 used the accepted front, left, back and
right views with original UVs at 4K. Total spend was 20 credits. The inputs are in `creature_3d_progress.json`.

- body a `01a269d6-4571-725e-9c73-8979b618f522`
- body c `01a269d6-5f84-7063-b545-df8f70c0718a`

The B2 scripts in `rise_of_baa/lanes/b2` compose the 2K base colour and 1K maps, grade the regions and
fill the gutters last. B uses A's paint with its own ramps.

The folded feather plates on the accepted layout have 9.78% fragments, above the 3% target.
A uses the #4a3410 body grade. C has separate near-black navy paint with finer lightning than Maestro. See
`review/closeups_{a,b,c}.png` for both wings and the tail from six directions, including above and below.

### Intermediate LOD checks before repairing the UVs

The standard ten-step far repair missed the LOD2 outline limit. The c45_30 step measured 6.5% and
lost outer flight feathers at LOD3. The second run `rob_roc_20261212_212713` applied curvature weighting
only at LOD2. We chose c47_30, with 6.5% outline and 13.1 colour difference at LOD2 and 5.9% and 6.4
at LOD3. The older layout with its original far meshes measured 7.4% and 13.8 at LOD2 and 8.4% and 8.3
at LOD3. The coordinator accepted the remaining 0.5 percentage point LOD2 outline excess because the
inherited LOD1 switch itself measures 6.5%. The c48_30 step increased the LOD2 difference to 6.6%.

### Final checks

The final `b2_lod1.py` pass retracts coarse UV corners that cut across a concave island. Each shadow
uses the corresponding colour triangles' UVs. No triangles were added or removed. The final audit found
zero escaping faces at every level. The LOD1 comparison is `review/lod1_before_after.png`.

Triangle counts from LOD0 through LOD3 are 6237 / 3118 / 2928 / 1866. `b2_verify.py` checked
6 clips, skin joints and inverse binds against the base, then compared the indexed positions, normals,
joints and weights at LOD0/1 to the staged geometry. All four levels keep the tier ramps.

`rise_of_baa/scripts/install_batch.sh` used `tools/install_model.py --engine`, kept the existing normal-map
sidecar and cooked Android. Winding passed on the export and both source and desktop copies.
Validation across all worlds reported 1382 descriptors on 420 models, 0 refused. The installed viewer switched
18 times without a failure and the composite check passed.
The Android cook resumed from saved receipts. Both profiles passed the hash check for all 164
textures in this group. The logs are in
`rob_rat_claude/work/install_batch.v8Oj5CTA/`.

- Export and installed source SHA256 `8da09a3b17ad50b6822134faab9d35aa147abb89f38bde792deb1ea8cd975b45`
- Desktop SHA256 `8ffe9dbf83995b0886859a8f3174cf9e0227c39b32c5e4745e8fab5e18511e4f`
- Review files include `review/before_after_t2r.png`, `review/tiers_vs_maestro.png` and `review/shots_sheet_*.png`.

## Historical T build

Orchestrator: [rise_of_baa/ORCHESTRATOR.md](../rise_of_baa/ORCHESTRATOR.md) §4.5; lane brief
[rise_of_baa/lanes/L8.md](../rise_of_baa/lanes/L8.md), worker brief
[L8_batch3_workers.md](../rise_of_baa/lanes/L8_batch3_workers.md). First review as a **candidate** (batch 3, worker W2), not
installed. Pending row `work/row.json`.

## Base

- `assets_source/worlds/mm7/models/mm7_m390.glb` (MM7 roc), sha256
  `498614f55a2b4fef666d0eafe1d5521ce204fda189fc85a1899ea7399f1c64cd`; cooked
  `assets_dev/worlds/mm7/models/mm7_m390.glb` sha256
  `16547f1e965cf1da851a92902e0e5d300fefcf4135d7719f3cdac9a245a67942` (differs by design). Read only.
- Base regions: 0 body, head and wing coverts; 1 primaries and tail. Beak (red-tipped) and claws unmasked.
- Clips: Attack, Cast, Dead, Death (0.625 s), Fly (the idle and default clip), Hit.

## Silhouette check (`review/silhouette_vs_maestro.png`)

Same eagle-shaped roc. Maestro holds the wings raised; MM7's Fly frame 0 spreads them. Tiered.

## Colours (Maestro stand frame a, view 2, region means, × about 1.15: the viewer draws these dark colours lighter)

| Skin | Row | Body (ch 0) | Primaries (ch 1) | Coverts (ch 2, new) | Beak (ch 3, new) |
|---|---|---|---|---|---|
| rob_roc_a | Carrion | #4a3410 (#533f0e measured) | #1c1e0a, lift 0.2 (#0a0d01) | #323c0e (#262e06) | #a89030 |
| rob_roc_b | Corrupted | #94781c (#9f851d) | #b4b00c (#b6b402) | #a09c12 (#817e04) | #c0a432 (#988327) |
| rob_roc_c | Fallen | #0c1230, shadow #06060c, highlight #2a38b0, lift 0.15 (#09132e) | #0e0a14, lift 0.2 (#0c0610) | #100c18, lift 0.2 | #b8a030 |

Two rounds against `review/tiers_vs_maestro.png`: the first read A's body golden and B's body pale cream; both bodies
were taken down to Maestro's brown and gold.

## Build (`scripts/build.sh`; `scripts/round.sh` = build, gates, shots, sheet)

`xeen_tiers.py` (`spec_roc.json`, all three from `m390_a`) → `add_region.py` coverts (`body_roc_coverts.json`:
region 0 at |x| > 0.075 or above the back, feather 2) → `add_region.py` beak (`body_roc_beak.json`: unmasked texels
at the front of the head) → `export/rob_roc.glb`.

## Gates (2026-12-10, `scripts/gates.sh`)

- LOD0 6,237 triangles (unchanged); regions cover 97 % of the front silhouette.
- `check_winding.py`: 0 inverted. `clips_unchanged.py`: 6 clips, 1,116 channels, skin and 8 primitives identical.
- Viewer: the shared `rob_review_viewer.py` fails on the roc (`focuses()`: the upright head rule finds no vertex above
  60 % of the height in front of the centre, because the raised wings set the height, and `np.percentile` of an empty
  array raises). `scripts/make_viewer_copy.py` writes the project copy `scripts/rob_review_viewer_roc.py`: when that
  set is empty the head is the body's front quarter, lifted by the Fly clip's root offset (the roc hovers 0.26 above
  its bind pose). `check_viewer.mjs` exit 0 (3 tiers, 18 switches).
- Shots `review/shots/` (Fly 0 front/quarter/right, Fly 0.5, Attack 0.6, Hit 0.3, Death 0.6, head quarter/front),
  sheets `review/shots_sheet_{a,b,c}.png`, read; `review/tiers_vs_maestro.png`.

## Installed (2026-12-10)

- `python3 tools/install_model.py level_generation/creatures/rob_roc_claude/export/rob_roc.glb --engine` (through `rise_of_baa/scripts/install_t_batch.sh` and heavyslot).
- Source `assets_source/engine/models/rob_roc.glb` sha256 `2351d48dce3ea437bb449b27a057843ac25515b5f20dc4815e4343b4299b27aa` (= export); cooked `assets_dev/engine/models/rob_roc.glb` sha256 `a36a1eb3a71ccd0a17c5104a4dac84cd1102d3afed68686aa60b58fbc17080f1`.
- Draft binding: `rise_of_baa/bindings_draft.yml`, block `L8 roc` (`scripts/bindings_l8.py`: the base's binding, Rise of Baa MonList height and radius). Not bound in any actors.yml yet.
- `openyamm --headless-validate-actor-models --all-worlds`: 1378 descriptors on 416 models, 0 refused (no complaint about the unbound model).
- Review viewer rebuilt from the engine source; `check_viewer.mjs` exit 0 on it and on the composite.

## Open

- The Fallen Roc's lightning streaks (white, pink, blue) are a pattern: black-blue only.
- The Corrupted Roc's gold body spots are not carried over.
- Shared-script fix for lane L8: `rob_review_viewer.py` `focuses()` needs the empty-set fallback above.
