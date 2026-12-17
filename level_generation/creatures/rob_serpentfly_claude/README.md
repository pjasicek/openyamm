# rob_serpentfly: Rise of Baa Serpentfly, Venom and Plague Serpentfly (724-726), R route (lane B2)

Installed the B2 repaint on 2026-12-12. Earlier L8 notes follow the current build record.

## T2R build record

The original T export is `work/before_t2r/rob_serpentfly_t.glb` with SHA256
`da91db9260e21429953003e3861347f17baba96266e907ce09d7607caa969407`. The new export keeps all three skin names and the draft
bindings. The base file remains unchanged. The engine model has no active actor binding yet.

The body uses `work/uv_rob3.npz` with 65.5% coverage, p90 stretch 1.067, body density
spread 1.132 and 1.0% fragment area. Meshy 7 used the accepted front, left, back and
right views with original UVs at 4K. Total spend was 40 credits. The inputs are in `creature_3d_progress.json`.

- body a `01a26a3c-4a8f-7277-8a18-901a19d814c4`
- body c `01a26a3c-608a-712a-bdaa-ded25ff3e1c4`
- wing a `01a26a3c-76d5-7709-91fd-3f6ae3b301cc`
- wing c `01a26a3e-aa5c-7381-8376-8f41fa0d1ba5`

The B2 scripts in `rise_of_baa/lanes/b2` compose the 2K base colour and 1K maps, grade the regions and
fill the gutters last. B uses A's paint with its own ramps.

The wings have their own `uv_wing1` layout with eight islands, 64.9% coverage against a 65% target
and p90 stretch 1.001. `b2_build_serpentfly.sh` applies the body and wing atlases separately.
`b2_wing_ramps.py` assigns the wing masks their own ramps and connects the normal map to A and B.
C has separate body and wing paints. The underlying shape remains the user's chosen MM9 dragonfly.
The low-angle head views show bright reflections from the three.js lighting. The game uses metallic
and specular factors of zero for these materials. `wingproof.py` draws C's actual front-facing
triangles from above and below with the skin ramps baked and the lights off. All four wings keep their
turquoise bands at every LOD in `review/wing_albedo.png`.

### Intermediate LOD checks before repairing the UVs

The far meshes passed r25_12 in run `rob_serpentfly_20261212_211334`. C's separate wing paint
needed the transverse bands visible in xm1030. `b2_touch.py` measures each wing along its own span and
uses `scripts/tier_wc.json` only within the band to keep the fine veins on both sides. After the adjustment,
`fix_variant_maps.py --all --param` refreshed the far maps. The initial LOD1 projection flagged 158 body
triangles and no wing triangles, compared to 145 and zero on the historical mesh.

### Final checks

The final `b2_lod1.py` pass retracts coarse UV corners that cut across a concave island. Each shadow
uses the corresponding colour triangles' UVs. No triangles were added or removed. The final audit found
zero escaping faces at every level. The LOD1 comparison is `review/lod1_before_after.png`.

Triangle counts from LOD0 through LOD3 are 5867 / 2930 / 1466 / 731. `b2_verify.py` checked
18 clips, skin joints and inverse binds against the base, then compared the indexed positions, normals,
joints and weights at LOD0/1 to the staged geometry. All four levels keep the tier ramps.

`rise_of_baa/scripts/install_batch.sh` used `tools/install_model.py --engine`, kept the existing normal-map
sidecar and cooked Android. Winding passed on the export and both source and desktop copies.
Validation across all worlds reported 1382 descriptors on 420 models, 0 refused. The installed viewer switched
54 times without a failure and the composite check passed.
The Android cook resumed from saved receipts. Both profiles passed the hash check for all 164
textures in this group. The logs are in
`rob_rat_claude/work/install_batch.v8Oj5CTA/`.

- Export and installed source SHA256 `bc39e3ac44c06089bc5f0248335efc10b79f9d8158953bb2b322f7db59f14945`
- Desktop SHA256 `f55eac22fc05bb30ad53d8670950886c95145c58af449629b3a49e91dcdfed0c`
- Review files include `review/before_after_t2r.png`, `review/tiers_vs_maestro.png` and `review/shots_sheet_*.png`.

## Historical T build

Orchestrator: [rise_of_baa/ORCHESTRATOR.md](../rise_of_baa/ORCHESTRATOR.md) §5 (wave 2, T); lane brief
[rise_of_baa/lanes/L8.md](../rise_of_baa/lanes/L8.md), worker brief
[lanes/L8_batch3_workers.md](../rise_of_baa/lanes/L8_batch3_workers.md). First review as a **candidate** (2026-12-10), not
installed; pending row `work/row.json`.

## Base changed

The first run planned MM6's dragon (`mm6_drg1`) and was flagged before tiering: a four-legged dragon with bat wings,
where Maestro's serpentfly is a legless serpent hanging in an S under four dragonfly wings. **The user decided on
2026-12-10** to tier MM9's dragonfly instead, which has exactly that shape. Files of the flagged run carry an
`old_flagged_` prefix in `work/`; `review/silhouette_vs_maestro.png` is that first check (against the dragon),
`review/silhouette_alt_mm9_dfly.png` the check against this base.

## Base

- `assets_source/worlds/mm9/models/mm9_dfly.glb` (MM9 dragonfly), sha256
  `90e40e65e8c14e51bb92f7c6a3acaea6ca7c48b7507c222138cb4add100f6a69`; cooked `assets_dev/worlds/mm9/models/mm9_dfly.glb`
  sha256 `3af6fd53c3cbe60f918c08625b711fe768e7a768f82528a2b0fb5afefa30195b` (differs by design: the cook). Read only.
  No cook sidecar.
- Installed later by lane L8 as an engine copy `rob_serpentfly.glb`: the export is self-contained (every image in the
  GLB's buffer, no URIs, only `KHR_materials_variants`).
- Body material (`Dfly_*`, one 2K atlas for every LOD): region 0 scales, 1 belly, 2 eyes, 3 mouth. Wing material
  (`DflyWing_*`): region 0 the membrane. Skins `dfly_a/b/c` (blue, ochre, orange-red) stay in the copy, but their
  mouth now shows the shared base colour (below).

## Silhouette check (`review/silhouette_alt_mm9_dfly.png`)

Same S-shaped serpent under four dragonfly wings, head on top. Maestro's back spines (A pale green, B and C red) are
a part the base lacks; MM9's wings carry dark oval spots where Maestro's are finely veined. Tiered.

## Colours (Maestro stand frame a, view 2, `scripts/measure.sh`)

× 1.3 with hue filters (`rob_rat_claude/scripts/maestro_colours.py`), the darkest half for the dark parts; the used
colour sits between the two. Round 1 A #4e6c2c and B #5a1c1e read lighter and brighter than Maestro beside his frames;
round 2 took them down, C's green a shade, and gave the wings `lift` 0.45 (their unlit side and MM9's spots read dark
grey).

| Skin | Row | Scales (0) | Belly (1) | Eyes (2) | Head + tail end (3) | Wings |
|---|---|---|---|---|---|---|
| rob_serpentfly_a | Serpentfly 724 (xm1028) | #405a26 (#5d7a36 / #405728) | #56702e | #38c030 | #405a26 (as the scales) | #e2d0ce (#e6d8d7 measured) |
| rob_serpentfly_b | Venom 725 (xm1029) | #461619 (#712b2d / #441418) | #561d1e | #e02a20 | #461619 (as the scales) | #e2d0ce |
| rob_serpentfly_c | Plague 726 (xm1030) | #26721c (#308b2e / #216e10) | #2c7a24 | #8a60e8 | #2c1c98 blue-violet (head #755ccd / #4227a2, tail #101587 / #090a79) | #6cdcec (#65cad8 measured) |

Contrast 0.8 on the body (MM9's scales have black gaps), 0.6 on the wings.

## Regions: the head and the graded tail (C)

The Plague Serpentfly needs a purple head and a body that fades from green to dark blue towards the tail; the body
mask already used all four channels.

- `scripts/drop_channel.py` frees channel 3 (MM9's mouth) in the body mask and drops its ramp: the mouth then shows the
  shared base colour (pink gums, pale teeth), the same on every tier.
- `scripts/head_tail_region.py` writes channel 3 = (scales ∪ belly) × max(tail, head) and its ramp on the body
  materials only (add_region.py refuses this model: the wing material has one region against the body's three). Tail
  weight: smoothstep of the bind-pose height, none at y −0.10, full at −0.35 (the body hangs in an S, head on top).
  Head weight: smoothstep of z (none 0.15, full 0.19: the head points +z) × smoothstep of y (none 0.0, full 0.08: the
  lower S loop also reaches +z). Coordinates are rasterised per texel in UV space with `gradient_channel.py`'s own
  rasteriser. One channel carries both, so C's head and tail end share one blue-violet; on A and B the channel takes
  the scale colour.

## Build (`scripts/build.sh`)

`drop_channel.py` → `xeen_tiers.py` (`spec_serpentfly.json`: scales, belly, eyes; wings through `by_material`
`DflyWing`) → `head_tail_region.py` (`body_serpentfly_headtail.json`) → `export/rob_serpentfly.glb`.
`scripts/round.sh` runs the build and every gate.

## Viewer

`scripts/viewer.py` builds the review viewer with the shared `rob_review_viewer.py`'s `build()` from the pending row:
the shared script reads the published row in `viewer/families.json` first, which still names the base
(`viewer_source`, from the flag). The dragonfly hovers 0.85 above its bind pose in every clip (`Scene Root`
translation), so the row has `"head_lift": ["Standing", "Scene Root"]`; the shared focuses lift only the head by it,
and `viewer.py` lifts the other focuses (body, arms ...) by the same offset (round 1's body shots showed only the
tail).

## Gates (2026-12-10)

- LOD0 5,867 triangles (body 4,907, wings 960; unchanged); 4 body regions + 1 wing region; cover 96 % of the front
  silhouette.
- `check_winding.py`: 0 inverted. `clips_unchanged.py`: 18 clips, 1,674 channels, 1 skin, 12 primitives identical.
- Viewer `review/viewer/`, `check_viewer.mjs` exit 0 (3 tiers, 54 switches, none failed). Shots `review/shots/`
  (Standing, Walking, AttackMelee, Hit, Death, head), sheets `review/shots_sheet_{a,b,c}.png`, read;
  `review/tiers_vs_maestro.png`, read over two rounds.

## Installed (2026-12-10)

- `python3 tools/install_model.py level_generation/creatures/rob_serpentfly_claude/export/rob_serpentfly.glb --engine` (through `rise_of_baa/scripts/install_t_batch.sh` and heavyslot).
- Source `assets_source/engine/models/rob_serpentfly.glb` sha256 `da91db9260e21429953003e3861347f17baba96266e907ce09d7607caa969407` (= export); cooked `assets_dev/engine/models/rob_serpentfly.glb` sha256 `b538d3b2b904c7e76fc3ebc53746f8c62064bc9ce2eba99028bf26f96b3fb240`.
- Draft binding: `rise_of_baa/bindings_draft.yml`, block `L8 serpentfly` (`scripts/bindings_l8.py`: the base's binding, Rise of Baa MonList height and radius). Not bound in any actors.yml yet.
- `openyamm --headless-validate-actor-models --all-worlds`: 1378 descriptors on 416 models, 0 refused (no complaint about the unbound model).
- Review viewer rebuilt from the engine source; `check_viewer.mjs` exit 0 on it and on the composite.

## Open

- No back spines (a part MM9's dragonfly lacks): A's pale green row and B's and C's red rows are missing.
- Wings keep MM9's dark oval spots; Maestro's are pale with fine dark veins. C's dark blue wing bands are a pattern:
  the wings are cyan throughout.
- C: head and tail end share one blue-violet (Maestro: a purple head, a deep blue tail, a purple tip). The mouth is
  MM9's pink on every tier; MM9's eyes are large orbs.
- A thin strip under the throat (texels in none of MM9's regions) keeps MM9's blue; it shows in the close head shot of
  B only.
