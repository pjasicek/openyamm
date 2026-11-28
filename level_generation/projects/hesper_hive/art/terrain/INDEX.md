# Hesper terrain materials (lane T)

Cinder Reach has charcoal cinders on terraced basalt, violet-black obsidian in Glassfall and brighter compacted ash on the roads. Hot fissures run below the shelves. The exposed banks and narrow dry seams use Hesper’s original painted lava crust.
Made by `art/tools/hh_terrain.py` (do not edit its outputs by hand). Swatches: `art/terrain/work/swatches.png`.

## How a world picks its tileset and materials

1. The world's `world.yml` names the native tileset its maps are painted with: **`terrainTileset: mm8`** for Hesper
   (lane W). Studio then offers MM8's tiles, and the map stores MM8 tile names.
2. `worlds/hesper/terrain_materials/world.yml` (this folder's `world.yml`, lane W installs it) maps each MM8 tile
   family to a Hesper ground. The game draws no tile art: the weight tool turns the painted tiles into blend weights
   (`tools/terrain_materials.py weights --world hesper --map hh_cinder.odm --assets <root>`, run by W's build after
   O's map changes; `check` afterwards).
3. Cinder’s [material build](../../maps/cinder/tools/materials.py) uses the resulting native liquid cutouts to paint two to three cells of cooled crust at each edge. Short ash crossings retain their road mask. Its fine dry seams continue across the plain, the Gate Mesa and the split beneath the Derelict.
4. The library materials named there come from `engine/terrain_materials/library.yml`. Three are not in the shipped
   library: their rows are in `library_hesper.yml` (merge into the root's library) and their cooked layers in
   `work/cooked/engine/terrain_materials/` (copy into the root; or `hh_terrain.py cook --output <root>`).

## What to paint (lane O)

| Paint this MM8 tile | Hesper ground | Library material | Look |
| --- | --- | --- | --- |
| `dirttyl` (also `grastyl`, `plsatyl`) | **ash** | `gravel_volcanic` | crushed charcoal ash with cinders across the lowland |
| `rktyl`, `rctyl` | **ash_basalt** | `rock_ground` | thin ash over dark rock shelves, mesa tops |
| `voltyl` | **basalt** | `slag_crust` (Hesper only) | black fractured basalt |
| `gstyl` | **obsidian** | `glass_obsidian` (Hesper only) | violet-black glass with faint red veins: Glassfall |
| `plntyl`, and the ground of every lava-edge tile (`lv*`) | **crust** | `hh_ember_crust` (Hesper only) | black crust plates split by glowing ember cracks (emissive: glows day and night) |
| `gdtyl`, road tiles (`drsr*`, `gdrd*`, `rd*`) | **rubble** | `soil_stony` | lighter, compacted ash and stone on the roads |
| `lavtyl` and the lava-edge tiles' liquid | lava (liquid) | the liquid renderer | no beach, no seabed (`shore: false`) |
| steep slopes (automatic) | **cliff** | `slag_crust` | black basalt cliff faces |

Transition tiles blend their two grounds (`vol*` basalt over ash, `rk*` ash_basalt over ash, `gs*` obsidian over
rubble, `plsa*` ash over crust, road tiles rubble over ash). Use `dirttyl` as the base everywhere, lava rivers with
their MM8 lava-edge tiles (they become crust beside the lava, no shore), `gstyl` for Glassfall, `voltyl`/`rktyl` for
shelves and the Gate Mesa, roads for the Kreegan tracks. No grass anywhere: `grastyl` is ash too.

Seven layers of the eight the shader blends. Tints are fixed per ground whatever the MM8 tile's own colour
(`tint_scale` in `world.yml` is computed from the tile so the ground gets its target colour).

## Files

| File | What |
| --- | --- |
| `world.yml` | the hesper world's `terrain_materials/world.yml` (install as is) |
| `library_hesper.yml` | library rows of `slag_crust`, `glass_obsidian`, `hh_ember_crust` (merge into the root's `engine/terrain_materials/library.yml`) |
| `work/cooked/engine/terrain_materials/<id>/*.oytex` | their cooked desktop layers (BC7) |
| `assets_source/engine/terrain_materials/hh_ember_crust/` (was `work/src/`, lane HR) | the original `hh_lava_crust` colour and relief repacked into the terrain arrays |
| `work/swatches.png` | each ground's albedo times its tint |

The native lava shader lights the liquid surface. The terrain shader emits against its authored warm fissures. Hot scoria rocks cast warm light onto nearby rock and glass, with rising sparks and wisps of smoke along selected banks and underneath the broken hull. The breached fissure in Glassfall uses a longer light radius on one rock. The other twenty scoria sources keep a shorter radius.

## Status

The ash-to-rubble bank beside the natural arch is recorded from two positions in the native client. At its sharp
lip, neighbouring triangles formerly selected different texture projections. The renderer now interpolates
the projection continuously across that edge. Two matching views of a New Sorpigal grass bank cover the stock
terrain. [Bank comparisons](../../../../../output/hesper_hive/E/uv_review/bank-native-comparison.jpg)

The Cinder build generates its weights and liquid masks from the native ODM. The installed seven layers distinguish ash, basalt, the fallen pod's crust, Glassfall obsidian, rubble, cliffs and patchy ash over basalt. The native tour shows the corresponding ground at the gate, crater, bridges and Glassfall. [Round 1 terrain and landmark views](../../../../../output/hesper_hive/review/calibration/r1-tour.jpg) · [Ground coverage](../../../../../output/hesper_hive/O/ground.png)

## Map 2, Vharakesh (lane V-T)

Three new grounds (H-68) made from Codex face masters (`art/textures/finished/hh_sulphur_crust`, `hh_glass_cliff`,
`hh_hull_buried`) by `hh_terrain.py derive` (colour, Codex depth pass as height, normals and cavity from it), in their
painted colours (tint 1). Vharakesh also reuses Kreegfall's ash, ash_basalt, basalt, crust, rubble and obsidian.

| Paint this MM8 tile on `hh_vharakesh.odm` | Ground | Library | Look |
| --- | --- | --- | --- |
| `grastyl`, `grastyl2`; `grdrt*` (over ash) | **sulphur** | `hh_sulphur_crust` | lumpy yellow sulphur patches on violet-black crust: the terraces of s1 and l02 |
| `rctyl`, `rctylx`; `rc*` (over ash) | **hull_plates** | `hh_hull_plates` | pale Ancient hull plates half sunk in ash, red veins out of the gaps: the Ruins of the Eaten |
| steep slopes (automatic, map 2 only) | **glass_cliff** | `hh_glass_cliff` | black volcanic glass, violet facet edges: the Glass Teeth and the terrace risers |
| everything else | as Kreegfall (table above) | | |

These rules are `world.yml` `maps: {hh_vharakesh.odm: {tiles, slope}}`, so map 1 is unchanged by them. Map 2 uses at
most eight layers: crust, ash, ash_basalt, basalt, rubble, sulphur, hull_plates, glass_cliff (obsidian only if `gs*`
tiles are painted too; a painted extra layer like Kreegfall's creep would be a ninth).

**Dry ground (K9's "wet" Gate Mesa).** Hesper has no rain, so the terrain's rain wetness is zero and `wet_sheen` was
not the cause. The gloss was the library `specular` of the stock rows: gravel_volcanic 0.5 and rock_ground 0.6 under
the low red sun, and the stage's slag_crust 0.6. The world now uses Hesper rows over the same stock layers:
`hh_ash_dry` (gravel_volcanic, specular 0.08) for ash, `hh_ashrock_dry` (rock_ground, 0.12) for ash_basalt, slag_crust
at 0.25; every Hesper row has `wet_sheen: 0`. slag_crust's change shows at once; ash and ash_basalt reach Kreegfall
when its weights are next written (`maps/kreegfall/tools/materials.py`, part of `build.py --maps kreegfall`), because
the generated `hh_kreegfall.yml` names the library row. `build.py` links a row's stock textures (no copies).
Under the Gate Mesa's fire bowls the remaining "wet" streak was the crust: `hh_ember_crust` glinted at specular 0.4 in
the bowls' light grid; it is 0.12 now (shows at once, the slot file already names that row).
Captures: `output/hesper_hive/V-T/terrain-final.jpg` (root | dry rows | map-2 grounds and storm on Kreegfall).
`hh_terrain.py derive` resizes the 1024 masters to the 2048 layers over three repeats (`wrap_resize`), so the layers
keep their seamless edges (a plain resize had left a seam at every terrain repeat, ember crust included); 3x3 checks in
`output/hesper_hive/V-T/tiling/tiling-terrain.jpg`.
