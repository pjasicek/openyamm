# rob_hydra: Rise of Baa Plague, Rotting and Doom Hydra (790-792), R route (lane B2)

Installed the B2 repaint on 2026-12-12. Earlier L8 notes follow the current build record.

## T2R build record

The original T export is `work/before_t2r/rob_hydra_t.glb` with SHA256
`50099109c127698daced9126378308235342c9f79d045c524e47750cb5a912e8`. The new export keeps all three skin names and the draft
bindings. The base file remains unchanged. The engine model has no active actor binding yet.

The body uses `work/uv_rob3.npz` with 74.1% coverage, p90 stretch 1.287, body density
spread 1.209 and 3.49% fragment area. Meshy 7 used the accepted front, left, back and
right views with original UVs at 4K. Total spend was 10 credits. The inputs are in `creature_3d_progress.json`.

- body a `01a269d6-786e-7339-ae59-b93290ff3635`

The B2 scripts in `rise_of_baa/lanes/b2` compose the 2K base colour and 1K maps, grade the regions and
fill the gutters last. B uses A's paint with its own ramps.

The accepted layout has 3.49% fragments on crests and spikes, above the 3% target. The five heads
share the body ramps through LOD3. B and C both use A's paint. The MM7 hydra has five heads for all
three skins and lacks the Doom Hydra's wings. See `review/closeups_{a,b,c}.png` for all five heads
from the front, back and both sides. Neighbouring heads overlap in some side views.

### Intermediate LOD checks before repairing the UVs

The far meshes passed r30_16 in run `rob_hydra_20261212_205440`. At the LOD2 and LOD3 switches
the outline differences were 5.3% and 5.7%, with colour differences of 14.0 and 9.4. The LOD1 projection
initially flagged 343 body and 290 head triangles, compared to 204 and 50 on the historical mesh.

### Final checks

The final `b2_lod1.py` pass retracts coarse UV corners that cut across a concave island. Each shadow
uses the corresponding colour triangles' UVs. No triangles were added or removed. The final audit found
zero escaping faces at every level. The LOD1 comparison is `review/lod1_before_after.png`.

Triangle counts from LOD0 through LOD3 are 13946 / 6953 / 4106 / 2204. `b2_verify.py` checked
9 clips, skin joints and inverse binds against the base, then compared the indexed positions, normals,
joints and weights at LOD0/1 to the staged geometry. All four levels keep the tier ramps.

`rise_of_baa/scripts/install_batch.sh` used `tools/install_model.py --engine`, kept the existing normal-map
sidecar and cooked Android. Winding passed on the export and both source and desktop copies.
Validation across all worlds reported 1382 descriptors on 420 models, 0 refused. The installed viewer switched
27 times without a failure and the composite check passed.
The Android cook resumed from saved receipts. Both profiles passed the hash check for all 164
textures in this group. The logs are in
`rob_rat_claude/work/install_batch.v8Oj5CTA/`.

- Export and installed source SHA256 `680d5386bd58ffb885967aa74ccf324af16db26796153795bd08dde0cb37337d`
- Desktop SHA256 `1f0fd5af09b6824346bb03a56dcab3aff19c9cc463fbb25bb55761ceaf179cd5`
- Review files include `review/before_after_t2r.png`, `review/tiers_vs_maestro.png` and `review/shots_sheet_*.png`.

## Historical T build

Orchestrator: [rise_of_baa/ORCHESTRATOR.md](../rise_of_baa/ORCHESTRATOR.md) §5; lane brief
[rise_of_baa/lanes/L8.md](../rise_of_baa/lanes/L8.md), worker brief
[L8_batch3_workers.md](../rise_of_baa/lanes/L8_batch3_workers.md). First review as a **candidate** (worker W3, 2026-12-10), not
installed; pending row `work/row.json`.

## Base

- `assets_source/worlds/mm7/models/mm7_m266.glb` (MM7 hydra, five heads), sha256
  `ec7e3fc8b8bf4c2d00aba1bef08c288e7abe147189326f9d5defb78ba4682cd8`; cooked `assets_dev/worlds/mm7/models/mm7_m266.glb`
  sha256 `c7cbf109491883c8714a78bdb8147e6b68dfc5202ef6fb688243e922d6a07baa` (differs by design: the cook). Read only.
- Two materials per LOD, Hydra (body and necks) and HydraHeads; on LOD0 both use one base colour image and one mask
  image (textures 1/4 and 6/7 point at images 1 and 3). Base region 0 = the scales of the body and heads 1-3; heads 4
  and 5 (grey scales, rust scales and crest), the grey neck and belly plates, the cream spikes, horns and claws and
  the red mouths are unmasked.

## Silhouette check (`review/silhouette_vs_maestro.png`)

Same squat four-legged hydra. Maestro's Plague Hydra (A) has three heads (ours five); the Doom Hydra (C) has dark red
bat wings the base lacks; Maestro's back spines are small and dark (ours large cream spikes, tinted into the body's
hue). Tiered, with those noted.

## Colours

Maestro stand frame a, views 0 and 2, hue-filtered means × 1.3 (`scripts/sample_maestro.sh`, using
`rob_rat_claude/scripts/maestro_colours.py`): the body's darkest half and whole mean bracket it (the dark tiger
stripes are a pattern the base lacks). Round 1 (between the two) read too light in the viewer beside Maestro; round 2
took the bodies about 20 % darker and the plates deeper.

| Box (× 1.3) | A xm1088 | B xm1089 | C xm1090 |
|---|---|---|---|
| body, darkest half (v0 / v2) | #1a2a12 / #28411b | #1d3b19 / #274d20 | #391e15 / #47271d |
| body, mean (v0 / v2) | #335324 / #40682d | #377130 / #458938 | #6e3f2d / #834a35 |
| necks and belly, mean (v0 / v2) | #ad83a2 / #956b84 | #1eb6d9 / #2383a1 | #1eb4d9 / #22819f |

| Skin | Row | Body ch 0 + heads 4/5 ch 1 | Plates ch 2 | Spikes and claws ch 3 |
|---|---|---|---|---|
| rob_hydra_a | Plague Hydra 790 | #2a4418 green | #8a5f80 pink-lavender | #2e361e dark olive |
| rob_hydra_b | Rotting Hydra 791 | #336826 bright green | #1590b4 turquoise-cyan | #486e2e green |
| rob_hydra_c | Doom Hydra 792 | #55301f rust-brown | #1590b4 turquoise-cyan | #3e2418 dark brown |

Head horns, teeth and mouths keep the base's cream and red (Maestro's heads carry pale fins and red mouths).

## Build (`scripts/build.sh`)

1. `xeen_tiers.py` (`spec_hydra.json`, all three skins from `m266_a`) → `work/build/1_tiers.glb`.
2. `body_hydra_heads.json` (ch 1): heads 4 and 5 outside region 0 (grey, rust, dark; horns and bright red mouths
   out), by the heads' model-space boxes (`scripts/prim_parts.py`: HydraHeads parts weighted 1.0 to Head4/Head5).
3. `body_hydra_plates.json` (ch 2): grey low-saturation texels outside 0 and 1.
4. `body_hydra_spikes.json` (ch 3): cream texels below the heads (y < 1.12 or z < 0.35): back and tail spikes, claws.
5. → `export/rob_hydra.glb`; `m266_a/b/c` stay in the copy, only `rob_hydra_*` are meant to be bound.

Steps 2-4 use `scripts/add_region_shared_images.py`, a project copy of `xeen_tiers_claude/add_region.py` that groups
materials by the **image** their base and mask textures use instead of the texture index: the shared tool sees LOD0's
two materials as two groups and stops with "mask texture 7: channel 1 is already used" (same image 3). Lane L8:
the shared tool wants this change.

## Gates (2026-12-10)

- LOD0 13,946 triangles (5,375 body + 8,571 heads, the base's); 4 regions; regions cover 86 % of the front
  silhouette (`front_coverage.py`).
- `check_winding.py`: 0 inverted closed parts.
- `clips_unchanged.py`: 9 clips, 1,941 channels, 1 skin, 12 primitives byte-identical.
- Viewer `review/viewer/` (`rob_review_viewer.py hydra`, through heavyslot), `check_viewer.mjs` exit 0 (3 tiers, 27
  switches, no console errors).
- Shots `review/shots/`, sheets `review/shots_sheet_{a,b,c}.png` (Standing front/quarter/right, Walking, Attack, Hit,
  Death, two head shots), read; `review/tiers_vs_maestro.png`. `scripts/review.sh` runs them all.

## Installed (2026-12-10)

- `python3 tools/install_model.py level_generation/creatures/rob_hydra_claude/export/rob_hydra.glb --engine` (through `rise_of_baa/scripts/install_t_batch.sh` and heavyslot).
- Source `assets_source/engine/models/rob_hydra.glb` sha256 `50099109c127698daced9126378308235342c9f79d045c524e47750cb5a912e8` (= export); cooked `assets_dev/engine/models/rob_hydra.glb` sha256 `81ccbbb7ab72baa67798bcbd75189096b8ed7f0453fec3b5ad33e3c61f84eda6`.
- Draft binding: `rise_of_baa/bindings_draft.yml`, block `L8 hydra` (`scripts/bindings_l8.py`: the base's binding, Rise of Baa MonList height and radius). Not bound in any actors.yml yet.
- `openyamm --headless-validate-actor-models --all-worlds`: 1378 descriptors on 416 models, 0 refused (no complaint about the unbound model).
- Review viewer rebuilt from the engine source; `check_viewer.mjs` exit 0 on it and on the composite.

## Open

- Plague Hydra: Maestro has three heads, ours five; his dark tiger stripes are not reachable by ramps.
- Doom Hydra: Maestro's dark red bat wings are a part the base lacks.
- Maestro's pale head fins (B, C) are not separated: the heads' crests take the body colour; base horns stay cream.
- A few bright red flecks on heads 4 and 5's crests stay red (classified with the mouths).
- Small red-brown specks on the flanks and belly sides: MM7's speckled dorsal texels that sit outside every region.
