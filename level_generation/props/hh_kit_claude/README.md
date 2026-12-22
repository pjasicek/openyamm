# Hesper hive kit props (lane M, slice 1)

The Kreegan architecture kit and landmarks of the Hesper rework (`level_generation/projects/hesper_hive/`, PLAN.md
lane M; design: `concept/site/index.html`, kit sheet `concept/art/raw/s02_kit.png`, paintings o00, o01, d01-d05).
Registry: `props.json` (identity, materials, binding height, triangle budget, glow). Lane record:
`level_generation/projects/hesper_hive/lanes/M.md`. Binding fragment for lane W: `binding.yml`.

## Route (every Meshy prop)

1. `scripts/kit.py master <prop>`: concept crop (+ the kit sheet as house style) and a Codex brief; `kit.py codex
   <prop>` makes five HD views in one session (`00_three_quarter` first, then `01_front`, `02_back`, `03_left`,
   `04_right` from it), transparent background, flat neutral light.
2. `kit.py st-request` + `scripts/meshy_job.sh <prop>_st_v1 image-to-3d 5`: Meshy Smart Topology (meshy-t2,
   untextured, target 1.5 x the budget), 5 credits.
3. `scripts/prep_uv.py` (Blender): join, scale to the binding height (80 units per metre), origin bottom centre, drop
   specks under 0.05 % of the surface, triangulate and simplify to the budget. PartUV and the seam pass produce
   the charts. Where small islands meet along a real mesh edge, `repack_fragments.py` stitches them after an
   overlap check. Sparrow packs the final charts. A revised layout gets a separate upload and paint job.
4. `run_prop.sh` checks `texture_quality.py` on the upload before ordering paint. Atlas use must reach 65%,
   stretch p90 must be at most 1.5, density spread at most 1.3 and fragmented surface at most 3%.
5. `<prop>_retex_<version>` requests a Meshy 4K PBR paint on the locked UVs from the master views for 10 credits.
6. `scripts/finish.sh`: AO bake (Cycles, ground plane), `maps.py` (colour 4K -> the prop's selected resolution, gentle grade, soft dark
   floor, emission from the paint's own hot texels, normal converted to glTF +y up, MR with binary metal),
   **`gutter_fill` last on every map**, LOD1-3 by collapse (0.5 / 0.25 / 0.12), emission strength and pulse,
   `link_static_model_lods.py`, `check_winding.py`, `texture_quality.py`, a review strip (`review/<prop>_tex.png`).
7. Install: `python3 tools/install_model.py level_generation/props/hh_kit_claude/export/<prop>.glb --world hesper
   --root output/hesper_hive/root` (lane W's root, never `assets_dev`).

`run_prop.sh <prop>` runs steps 3–6. The cook uses the layout version in `props.json`.
Blender runs take a hive slot (`level_generation/projects/hesper_hive/tools/slot.sh 16`).

The spire, crashed pod, rib arch, chimney, Ancient gate, ward cage, giant skull and bone kennel retain their
original 4096² paint and normal masters. `surface_pixels` in `props.json` selects this export, and their
`assets_source/worlds/hesper/models/*.cook.yml` recipes keep 4096² on desktop, 2048² colour and 1024²
normals on Android. The two largest emitters also retain their vein masks at 4096² on desktop and
1024² on Android. The UV charts, palette, glow colours, pulse and animated smoke use the original setup.

The spire and fallen pod also use a near detail material. `scripts/landmark_detail.py` samples chitin,
striated horn and basalt from the Hesper surface paintings and their height maps. The 512² repeating tiles
carry local slope, colour contrast and roughness. They cover 124, 140 and 156 game units respectively and
fade as the viewer moves away. The near mesh shares its original vertex attributes across three material
regions. The distant meshes use their original paint layouts.

The Ward cage and keeper's trophy use a 76-unit detail tile from the giant skull's full-size side master.
It gives their dry ivory the fine pits and fractures visible in the painting. Wet tendon and shaded cavities
keep their original material.

To update the surface on an accepted export, run `scripts/maps.py <prop>` and then
`scripts/refresh_surfaces.py <prop>` with Python. This preserves the existing distance meshes and their
silhouette repairs. The refresh command accepts `--source` and `--output` for a private comparison.

The spent Imp Vent is the dead state of the living vent. Its compressed centre and splayed horns stand 38 native units high. Each of its four distance meshes uses cooled charcoal paint. `scripts/collapse_vent.py --repair` builds and repaints them from the live master. The four levels contain 3,997, 3,113, 2,267 and 1,320 triangles. Native-size silhouette differences across the three switches measure 4.5%, 5.5% and 7.4%. [Crucible vent before and after the saved missile hit](../../../output/hesper_hive/D/d01_final/vent-states.jpg)

The Ward Heart has dark red facets above a glowing core. `scripts/build_heart.py` writes the per-facet colour and
its emission ramp. The upper facets catch the hall lighting while the lower core follows the 1.6-second pulse.
The chimney and fire bowls use native animated flame cards. The chimney and crashed pod have rising smoke.
Obsidian, horn, bone and chitin use dielectric reflections. The three Ancient alloy pieces use their painted
metal mask. Their material class is recorded as `has_metal` in `props.json`.
The rooted pod combines the intact and burst models on separate joints. Its death clip swaps them between
frames 8 and 10. `scripts/pod_lods.py` evaluates the intact and broken states at each draw distance.

## Animated loot chests

The [finished models and game photographs](../../../output/hesper_hive/review/chests/viewer.html) use the Spoils Cage and Breach Cache from the [selected artwork](../../projects/hesper_hive/concept/kreegan-chests-claude/viewer.html). The Cage has a fixed chitin bowl on four horn feet and two opposing 99° rib banks. Its ember comes through the red membrane. A steady amber decoration light sits above the centre of the bowl as the ribs swing open. The row in `binding.yml` supplies its colour and reach. The Derelict capsule has a recessed cargo well, an alloy hatch with a separate rigid hinge, and a single emissive cyan strip interrupted by the red growth.

After tuning the Cage light, stage the world tables with `python3 level_generation/projects/hesper_hive/build.py` and refresh the four affected maps with `python3 level_generation/projects/hesper_hive/maps/bake.py d01 d02 d05 cinder`. The dungeon floors receive the light through their baked lightmaps.

Meshy generated the bowl, rib bank, cargo shell and cargo liner. Each received a 4K PBR paint on its own locked PartUV charts packed with Sparrow. The Breach hull and hatch combine the two paints on independently packed 2K atlases. Their tangent-space normal maps follow the new charts. The exported Cage bowl uses 65.8% of its 2K atlas, its rib banks 74.9%, the Breach body 76.9% and the hatch 77.5%. The four geometry jobs and four paints cost 60 [Meshy credits](../../projects/hesper_hive/SPENDING.md).

The Cage is assembled with `scripts/fit_spoils_cage.py` after finishing the bowl and hollowed leaf. Its three exports install with `tools/install_model.py <model> --world hesper --root output/hesper_hive/root`. The [Breach rebuild](BREACH_CACHE.md) uses `scripts/finish_breach_cache.sh` to fit, paint and install both parts from the archived Meshy returns. Run `python3 level_generation/props/hh_kit_claude/scripts/check_chest_parts.py` from the repository root to measure the finished atlases and compare the forward and reverse clips.

## Props and measures

`work/<prop>/upload_quality.json` measures each locked upload and `work/<prop>/quality.json` measures the rendered
materials at export. The furnace body, flame and smoke have separate materials. `review/<prop>_tex.png` shows
front, three-quarter, side, rear and elevated views at a common scale.

The weapon locker's 7,804 triangles include bevelled back and rack plates rebuilt from its master. Its UVs fill
77.6% of the atlas. Fragmented charts account for 1.7% of the surface.

| Prop | LOD0 triangles | Atlas coverage | Stretch p90 | Density spread | Fragment surface |
| --- | ---: | ---: | ---: | ---: | ---: |
| Ancient gate ring | 9,000 | 66.8% | 1.12 | 1.07 | 0.7% |
| Horn-crowned spire | 8,999 | 66.9% | 1.18 | 1.12 | 2.1% |
| Bone-cage kennel | 6,999 | 69.6% | 1.30 | 1.17 | 0.3% |
| Spawning pod cluster (intact) | 5,999 | 66.3% | 1.16 | 1.09 | 0.9% |
| Spawning pod cluster (burst, dead) | 5,999 | 75.4% | 1.20 | 1.10 | 0.6% |
| Crucible chimney | 8,000 | 73.4% | 1.28 | 1.19 | 0.5% |
| Rib-arch gate | 7,998 | 72.8% | 1.21 | 1.13 | 0.6% |
| Membrane banner | 3,500 | 67.9% | 1.27 | 1.16 | 0.0% |
| Horn fire bowl | 3,999 | 65.1% | 1.23 | 1.18 | 2.0% |
| Crashed hive pod | 10,000 | 72.5% | 1.39 | 1.19 | 2.9% |
| Black glass spire (tall) | 3,000 | 75.1% | 1.24 | 1.14 | 0.9% |
| Black glass spire cluster (small) | 2,499 | 69.6% | 1.27 | 1.16 | 0.0% |
| Imp vent | 3,997 | 74.7% | 1.36 | 1.21 | 0.2% |
| Ward Heart rib cage (altar) | 7,999 | 71.9% | 1.26 | 1.13 | 0.0% |
| Horn palisade segment | 4,498 | 70.7% | 1.20 | 1.13 | 0.4% |
| Giant beast skull | 6,000 | 73.0% | 1.20 | 1.09 | 0.0% |
| Kreegan pod chest | 3,999 | 77.8% | 1.21 | 1.16 | 0.0% |
| Ancient weapon locker | 7,804 | 77.6% | 1.34 | 1.08 | 1.7% |
| Ancient control console | 4,997 | 72.3% | 1.27 | 1.12 | 2.2% |

## Spending

Every job is also logged in `level_generation/projects/hesper_hive/SPENDING.md`.

The 19 master sets and Smart Topology returns are local project inputs. The current installation and checks are
recorded in the [prop lane](../../projects/hesper_hive/lanes/M.md).
### Cinder's basalt outcrops

`scripts/build_scoria.py` constructs four weathered basalt fragments with different fracture planes and stable soles. The cluster has 624, 368, 200 and 128 triangles across its four native distances. Its colour, normals and roughness use Poly Haven’s CC0 `dark_rock` scan, also used on the terrain. The cold variant dresses steps in the Gate Mesa overlook. The low hot variant carries a red-orange light and particles on molten banks, in Glassfall and beneath the split hull.

Run the script in background Blender, link `work/hh_hot_scoria/basalt.glb` with `tools/link_static_model_lods.py`, then cook `worlds/hesper/models/hh_hot_scoria.glb` through the Hesper project’s normal targeted model build.

### Native collision

The kit marks fixed structural meshes with `collision: model` in its indoor and outdoor binding. Map Studio fits them at the rendered pose and writes their invisible solid faces into the BLV sector or ODM model. The 624-triangle Glassfall scoria uses its render mesh. The remaining fixed pieces use a lower-polygon glTF in the same local coordinate system. Native doors, chests, breakable vents, the Ward Heart and moving actors retain their own interaction and state.

Rebuild the local collision glTFs with `python3 level_generation/props/hh_kit_claude/scripts/collision.py output/hesper_hive/root`. The fitter takes the opaque near-mesh surface and the complete bounds used by the renderer, including smoke, closes its voxels, smooths the shell and simplifies to a budget per object. The kennel entrance, gate ring, rib arch and Ward cage keep their openings. Roofed ground space that a walker (radius 40, 120 tall) cannot reach from outside becomes solid up to its roof: the cave under the horn spire's trunk, walled in by roots closer together than any body, held Kreegfall's Ashgate Drudge out of reach (2026-12-02); the chimney's foot, the rib legs, the space under the cage's plinth and a slot in the locker filled the same way. `level_generation/projects/hesper_hive/tests/actor_prop_overlap.py` reports a monster or spawn point walled in under a solid (`sealed`). Only the six named permanent rocks, fossil, wreck, banner and spire families request collision on their scattered placements. The scattered hot scoria and basalt talus are solid by their row's `radius` (OY-864, 2026-12-22): a cylinder the game adds at run time, without new map geometry.
