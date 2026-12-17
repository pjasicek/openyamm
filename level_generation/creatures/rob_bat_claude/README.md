# rob_bat: Rise of Baa Night, Blood and Plague Bat (760-762), R route (lane B2)

Installed the B2 repaint on 2026-12-12. Earlier L8 notes follow the current build record.

## T2R build record

The original T export is `work/before_t2r/rob_bat_t.glb` with SHA256
`361e9633d7712f4bf6ef09b2e0a204b91e28f04c324102cfc96f2df4e172dc1f`. The new export keeps all three skin names and the draft
bindings. The base file remains unchanged. The engine model has no active actor binding yet.

The body uses `work/uv_rob1.npz` with 70.1% coverage, p90 stretch 1.124, body density
spread 1.043 and 0.11% fragment area. Meshy 7 used the accepted front, left, back and
right views with original UVs at 4K. Total spend was 20 credits. The inputs are in `creature_3d_progress.json`.

- body a `01a269d5-da59-77dc-a1e4-8c62d3db88b8`
- body c `01a269d5-f393-73a1-a234-da61f4b81e09`

The B2 scripts in `rise_of_baa/lanes/b2` compose the 2K base colour and 1K maps, grade the regions and
fill the gutters last. B uses A's paint with its own ramps.

The masks use the dominant bones for body, wings and ears. C has its own dark coat grade.
`b2_touch.py` identifies both membranes as connected shells, blends the wing roots into the coat and
keeps C's painted eyes outside the fur ramp. Double-sided materials and `back_faces: keep` preserve
the thin webs on both sides.
The double-sided comparison in `work/lod1_audit_webs/scores.tsv` agrees before and after the UV
repair. Outline differences at 450, 180 and 72 px were 1.0%, 3.0% and 3.7% respectively.
The corresponding colour differences were 7.4, 7.7 and 4.8.

### Intermediate LOD checks before repairing the UVs

The far meshes passed r25_12 in run `rob_bat_20261212_133659`. After the local adjustment,
`fix_variant_maps.py --all --param` refreshed the far maps on the same geometry. UV audit found
zero escapes at LOD0, LOD2 and LOD3. Before the final UV pass, 134 of 1763 LOD1 faces crossed a chart
or sampled outside it. The original staged mesh had 195 such faces against its own atlas. The LOD1
switch on the repair pass measured 1.0% outline and 7.4 colour difference.

### Final checks

The final `b2_lod1.py` pass retracts coarse UV corners that cut across a concave island. Each shadow
uses the corresponding colour triangles' UVs. No triangles were added or removed. The final audit found
zero escaping faces at every level. The LOD1 comparison is `review/lod1_before_after.png`.

Triangle counts from LOD0 through LOD3 are 3537 / 1763 / 883 / 441. `b2_verify.py` checked
5 clips, skin joints and inverse binds against the base, then compared the indexed positions, normals,
joints and weights at LOD0/1 to the staged geometry. All four levels keep the tier ramps.

`rise_of_baa/scripts/install_batch.sh` used `tools/install_model.py --engine`, kept the existing normal-map
sidecar and cooked Android. Winding passed on the export and both source and desktop copies.
Validation across all worlds reported 1382 descriptors on 420 models, 0 refused. The installed viewer switched
15 times without a failure and the composite check passed.
The Android cook resumed from saved receipts. Both profiles passed the hash check for all 164
textures in this group. The logs are in
`rob_rat_claude/work/install_batch.v8Oj5CTA/`.

- Export and installed source SHA256 `a496cce9cd157b73b5c04b7c48db89ba339dd5046fca9e9ed1d718e8cbd5beaa`
- Desktop SHA256 `096047ee7c87c7ea1d2a41048b12b3dd3a599da1fedc0e61cd3654953de4e310`
- Review files include `review/before_after_t2r.png`, `review/tiers_vs_maestro.png` and `review/shots_sheet_*.png`.

## Historical T build

Orchestrator: [rise_of_baa/ORCHESTRATOR.md](../rise_of_baa/ORCHESTRATOR.md) §4.5; lane brief
[rise_of_baa/lanes/L8.md](../rise_of_baa/lanes/L8.md). Status: **installed** in the engine 2026-12-10 (user approved the T pilot: "Approve, install T families").
Composite viewer `rise_of_baa/viewer/index.html#bat`.

## Base

- `assets_source/worlds/mm6/models/mm6_bat.glb` (MM6 bat), sha256
  `b39ba615a0fed10a2a5d8db33c6d32c115e7c081998bff2534253863c44847c5`; cooked sha256
  `558f63bfeab6bd47d0d6b156e6cd612e909584447408b2524589cca5b31724ec` (differs by design). Read only.
- `mm6_bat.cook.yml` (`back_faces: keep`, two-sided wings) is copied to `export/rob_bat.cook.yml`. **At install, put
  it beside the engine source** (`assets_source/engine/models/rob_bat.cook.yml`) before the cook.
- Regions: 0 wing membrane, 1 body fur and wing bones.

## Colours (Maestro stand frame a, view 2, mean × 1.3)

| Skin | Row | Membrane (ch 0) | Body (ch 1, contrast 0.9) |
|---|---|---|---|
| rob_bat_a | Night Bat 760 | #7e7674 grey (#9c918f measured), contrast 0.8 | #29241f (mean #312c29, darkest half #141111) |
| rob_bat_b | Blood Bat 761 | #a8402e red-orange (#bf6552), contrast 0.85 | #251b18 |
| rob_bat_c | Plague Bat 762 | #cfa3a8 pale pink (#e9babf), contrast 0.85 | #3a302f |

Membranes first set at the measured values read too light against Maestro's in the viewer and were taken down.

## Gates (2026-12-10)

- LOD0 3,537 triangles (unchanged); regions cover 95 % of the front silhouette.
- `check_winding.py`: 0 inverted. `clips_unchanged.py`: 5 clips, 127 channels, skin and 8 primitives identical.
- Viewer `check_viewer.mjs` exit 0 (3 tiers, 15 switches). Shots `review/shots/` (Fly, Attack, Hit, Death, head),
  sheets `review/shots_sheet_{a,b,c}.png`, `review/tiers_vs_maestro.png`.

## Installed (2026-12-10)

- `python3 tools/install_model.py level_generation/creatures/rob_bat_claude/export/rob_bat.glb --engine` (through `rise_of_baa/scripts/install_t_batch.sh` and heavyslot).
- Source `assets_source/engine/models/rob_bat.glb` sha256 `361e9633d7712f4bf6ef09b2e0a204b91e28f04c324102cfc96f2df4e172dc1f` (= export); cooked `assets_dev/engine/models/rob_bat.glb` sha256 `daa1a945ee5d790a9cbba827f3216607235a7d383c409a364236d3d816e698e3`.
- Cook sidecar: `assets_source/engine/models/rob_bat.cook.yml` (copy of `mm6_bat.cook.yml`, back_faces keep) was put beside the source before the install (install_model.py copies only the GLB; cook_models.py reads the sidecar). The cooked copy keeps every triangle (3,537 / 1,763 / 883 / 441), as mm6_bat's does.
- Draft binding: `rise_of_baa/bindings_draft.yml`, block `L8 bat` (`scripts/bindings_l8.py`: the base's binding, Rise of Baa MonList height and radius). Not bound in any actors.yml yet.
- `openyamm --headless-validate-actor-models --all-worlds`: 1,378 descriptors on 416 models, 0 refused (no complaint about the unbound model).
- Review viewer rebuilt from the engine source; `check_viewer.mjs` exit 0 on it and on the composite.

## Open

- The Plague Bat's large ears and dark membrane veins (shape and pattern) are not carried over.
