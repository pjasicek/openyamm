# Starport Reach prop audit

Measured on the built expedition map on 2026-11-23. The 34 decoration models account for all 492 scenery placements. Eighteen use a painted atlas, and sixteen use repeating industrial or glass materials. The 16 native map models, including the lander and chests, are listed separately below.

## Receiver Ridge

The relay is 6,266 world units tall and its root skirt spans about 6,400. OpenYAMM Studio samples the ground at the decoration origin. That put the center at elevation 2,080 while the ridge fell away under its roots. Before the correction, vertices in the lowest 64 units of the mesh stood up to 782 units above the terrain. Lowering this placement 928 units puts even the highest-clearance vertex in the bottom 320 units at least 26 units into the ridge. The correction belongs to this instance in the Studio sketch. The original model, its height and other locations using it keep their authored scale. [Placement](sketch.yml) · [Studio ground sampling](../../../../openyamm-studio/core/OutdoorThings.cpp)

The last shot in the native tour uses the reported party position (3138.955, 15778.941, 1526.633), yaw 3.514 radians and pitch 24.924 degrees. Additional captures from the north and south checked the opposite slopes. [Review tour](review_tour.yml)

## What accounts for the softness

Ten of the 18 painted models use less than 15% of their base-colour atlas. Those ten account for **312 placements**. Wire thicket, ash hoodoo and fungus clump alone account for 257. The painted models’ area-weighted 90th-percentile UV stretch ranges from 1.26 to 1.40. Most of the surface is mapped with reasonable proportions, but small islands leave much of the texture unused. The 34 models all have a base-colour texture over their entire measured triangle area.

The installed hoodoo uses 1,080 UV islands. Islands with fewer than eight triangles cover 72.3% of its physical surface. Blender’s pack-only control rotated and rearranged the existing islands with a two-pixel margin at 1024². This raised occupied area from 6.83% to 44.39% while retaining that fragmentation. The old Hesper prep used a 1% Smart UV margin, a problem the original art notes also document for buildings. [Original bake and packer](../../../props/hesper_decorations/scripts/codex_texture.py) · [Decoration art notes](../../../props/hesper_decorations/README.md)

For production, use the shared `uv_atlas.unwrap()` workflow. It creates PartUV charts, merges small charts, checks seams for visibility and distortion, and packs at uniform density with Sparrow. At the target texture resolution it reserves four texels between islands. Before painting, measure atlas use (minimum 65%, aim around 70%), p90 stretch (≤1.5), density spread (≤1.3), fragment surface (≤3%) and zero-area UV triangles (zero). A passing layout must still be rebaked from the original paintings and checked in game. [Accepted layout and gates](../../../creatures/claude_shared/TEXTURE_QUALITY_PASS.md#0-default-pipeline-since-2026-11-12-uv-study)

Two hoodoo trials used the original prepared mesh with the shared defaults. Only atlas size differed. Both ran PartUV, the six-round seam pass and five Sparrow packing trials. Both preserved all 3,000 triangles and had no collapsed UV triangles. Measurements on the exported meshes were:

| Atlas | Occupied | Islands | Density spread | Stretch p90 | Surface on islands under eight triangles |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1024² | 72.7% | 143 | 1.22 | 1.39 | 4.4% |
| 2048² | 77.0% | 143 | 1.22 | 1.39 | 4.4% |

At 1024² the median texel density rose from 171 to 553 texels per model extent (3.23×). Both layouts pass coverage, density spread and stretch. Their 4.4% fragmented surface exceeds the 3% limit, so both are review layouts. The installed decoration still uses its original bake. The saved blends and quality measurements are in `output/hesper_expedition/prop-review/hoodoo-layout{,-2k}/`.

The relay has a second problem. Its 2048² atlas uses 34.1% of its area and supplies a median of only **0.08 texels per world unit** at the installed size. Even taking occupancy to 65% at the same resolution would raise linear density only 1.38×, assuming the same distribution. Its existing 1254² front painting is sampled on a 1024² projection grid during baking. For close-range detail at this scale, use repeating materials on the broad shell and ribs, with separately allocated paint for focal details such as the glowing organs. A hoodoo, by comparison, already has enough painted source detail to justify a tighter layout as the first experiment. [Relay source views](../../../props/hesper_decorations/codex_tex/hes_relay_spire/views.json) · [Texture quality measurements and targets](../../../creatures/claude_shared/TEXTURE_QUALITY_PASS.md)

## Painted models

Atlas use is the union of UV triangles sampled at texel centres on a 1024² grid. Overlapping triangles count once. Equivalent side is the side length of a fully used square containing that many sampled base-colour texels. Density uses the installed model height and the cooked texture’s actual dimensions. The p10 and median are weighted by physical triangle area. Stretch is the ratio between the two directional UV scales, with 1.0 indicating equal detail in both directions. These are top-mip measurements. Viewing distance, mip selection and lighting affect the final screen image. [Measurement definitions](../../../creatures/claude_shared/texture_quality.py) · [Runtime bindings](../package/models/decorations.yml)

| Model | Placed | Height | Atlas side | Used | Equivalent side | Texels per unit, p10 / median | Stretch p90 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Wire thicket | 112 | 147 | 1024 | 4.1% | 206 | 0.32 / 0.35 | 1.35 |
| Salvage heap | 1 | 63 | 1024 | 5.0% | 229 | 0.65 / 0.71 | 1.3 |
| Ash hoodoo | 91 | 380 | 1024 | 6.8% | 268 | 0.42 / 0.45 | 1.26 |
| Fungus clump | 54 | 68 | 1024 | 6.9% | 269 | 1.03 / 1.13 | 1.36 |
| Loader mech | 2 | 221 | 1024 | 7.4% | 278 | 0.37 / 0.42 | 1.32 |
| Egg mound | 11 | 225 | 1024 | 8.6% | 301 | 0.26 / 0.29 | 1.36 |
| Glass tree | 29 | 480 | 1024 | 9.1% | 309 | 0.42 / 0.46 | 1.33 |
| Hive mound | 2 | 605 | 1024 | 10.3% | 329 | 0.14 / 0.15 | 1.34 |
| Resin rib | 9 | 700 | 1024 | 11.4% | 346 | 0.38 / 0.42 | 1.38 |
| Spire great | 1 | 3,000 | 1024 | 12.6% | 364 | 0.10 / 0.10 | 1.36 |
| Spire mid | 1 | 1,600 | 1024 | 19.3% | 450 | 0.31 / 0.35 | 1.39 |
| Kreegan outpost | 1 | 1,600 | 2048 | 23.2% | 987 | 0.27 / 0.30 | 1.31 |
| Fungus tree b | 3 | 420 | 1024 | 23.4% | 496 | 0.73 / 0.79 | 1.27 |
| Spire cluster | 10 | 800 | 1024 | 24.0% | 502 | 0.41 / 0.46 | 1.34 |
| Salvage crane | 2 | 966 | 2048 | 24.4% | 1013 | 0.52 / 0.56 | 1.26 |
| Hatchery tower | 1 | 2,600 | 2048 | 27.3% | 1070 | 0.23 / 0.25 | 1.4 |
| Relay spire | 1 | 6,266 | 2048 | 34.1% | 1196 | 0.07 / 0.08 | 1.39 |
| Fungus tree | 12 | 420 | 1024 | 34.5% | 601 | 0.76 / 0.85 | 1.32 |

## Repeating-material decorations

These meshes reuse rectangular sheets and trim strips. Atlas occupancy would penalize intentional reuse. Their median density is 3.66–4.01 texels per world unit, with all 16 below 1.5 at the 90th percentile for UV stretch. The audit found no equivalent packing bottleneck in this set. Dimensions below are the mip-zero base-colour textures actually referenced by the installed GLBs.

| Model | Placed | Texture dimensions | Texels per unit, p10 / median | Stretch p90 |
| --- | ---: | --- | ---: | ---: |
| Baggage cart | 1 | 512×64 · 512×128 · 512×512 | 3.58 / 3.99 | 1.25 |
| Baggage cart over | 1 | 512×64 · 512×128 · 512×512 | 3.58 / 3.99 | 1.25 |
| Cable spool | 2 | 512×64 · 512×128 · 512×1024 | 3.58 / 4.00 | 1.25 |
| Container | 3 | 512×64 · 512×1024 | 3.58 / 4.00 | 1.25 |
| Crate clean | 1 | 512×64 · 512×512 | 3.58 / 4.00 | 1.25 |
| Crawler wreck | 1 | 512×64 · 512×128 · 512×512 | 3.70 / 4.00 | 1.17 |
| Fallen plates | 10 | 512×1024 | 3.65 / 4.01 | 1.21 |
| Fuel tank | 2 | 512×64 · 512×512 · 512×1024 | 3.36 / 3.78 | 1.41 |
| Gantry segment | 3 | 512×128 | 3.66 / 3.66 | 1.19 |
| Glass boulder blue | 31 | 512×512 | 3.54 / 3.70 | 1.27 |
| Glass shards blue | 84 | 512×512 | 3.55 / 3.83 | 1.26 |
| Light pylon | 2 | 512×64 · 512×128 · 512×1024 | 3.58 / 3.84 | 1.25 |
| Ore crates | 1 | 512×512 | 4.00 / 4.00 | 1.0 |
| Relay post | 3 | 512×64 · 512×512 · 512×1024 | 3.54 / 3.84 | 1.25 |
| Spoil heap | 3 | 512×512 · 512×1024 | 3.38 / 3.80 | 1.39 |
| Vent glow | 1 | 512×64 · 512×128 · 512×1024 | 3.58 / 4.00 | 1.25 |

## Native map models

The ship, its landing gear, the freight buildings, the terminal hatch and the six chests use native face UVs. Each referenced surface name resolves to a cooked x4 texture in the expedition or its dependencies. The table measures the stored face coordinates on the same triangle fans the outdoor renderer draws. Density here is in **native texture units per world unit**, before the installed x4 detail. The ship has the most directional stretch in this set. [Outdoor face mapping](../../../../game/outdoor/OutdoorRenderer.cpp)

| Map geometry | Models | Faces | Surface names | Density p10 / median | Stretch p90 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Freight buildings | 3 | 96 | 4 | 0.99 / 1.00 | 1.03 |
| Terminal hatch | 1 | 20 | 2 | 1.00 / 1.00 | 1.00 |
| Landed ship and drives | 3 | 704 | 9 | 0.75 / 1.00 | 1.80 |
| Landing feet | 3 | 15 | 2 | 1.00 / 1.00 | 1.00 |
| Field chests | 6 | 114 | 5 | 0.84 / 1.00 | 1.41 |
