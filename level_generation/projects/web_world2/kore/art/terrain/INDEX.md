# Kore terrain grounds (lane T)

[`world.yml`](world.yml), written by `art/tools/kr_terrain.py write` (never by hand), is the offer of grounds lane O
chooses each deck's eight layers from (plan 10.12). Lane W's build installs it as
`worlds/kore/terrain_materials/world.yml`. First version 2026-12-05 (T0-2): every ground stands on a stock library
row of `engine/terrain_materials/library.yml`, tinted to its target colour; Kore's own layers (`kr_*` library rows
in `library_kore.yml`, derived from Codex masters) replace the stock rows from T0-8 under the same ground names, so a
map never renames a ground. Swatches: `output/kore/review/T/terrain_swatches.jpg`.

**T0-8 (2026-12-05): Kore's rows.** [`library_kore.yml`](library_kore.yml) (written by `kr_terrain.py library`) holds
four layers painted by Codex and packed by `kr_terrain.py derive` (sources in
`assets_source/engine/terrain_materials/kr_*/`, cooked into `work/cooked/engine/terrain_materials/` by `cook` with
the Kore cooker): `kr_clover`, `kr_flagstone`, `kr_stubble`, `kr_leaflitter`, each dry (specular 0.06 to 0.15,
`wet_sheen` 0), keeping its painted colour (tint 1); and three dry rows over stock layers (no copies):
`kr_pebbles_dry` (road_pebbles at 0.12), `kr_cliff_dry` (rock_cliff at 0.2), `kr_soilstony_dry` (soil_stony at 0.08),
because the stock rows glint "wet" under a low lamp (Hesper's V-T lesson). Lane W merges the rows into the root's
engine library and copies the cooked layers (`deliveries.yml` `engine_rows`). Every MM8 tile resolves on both decks
and no transition tile is refused (a dry run of the weight tool's colour split over all 239 tiles); the full
`tools/terrain_materials.py check --world kore` waits for `kr_p1.odm`'s weights (lane O).

**Tile table:** lane W's world.yml `terrainTileset: mm8`. The game draws no tile art; Studio shows MM8's while lane O
paints, so the table says which MM8 tile to paint for which ground. An ODM holds dirt, two more land families (those
with a transition to dirt: grass `grdrt*`, rock `rk*`, volcanic `vol*`, red rock `rc*`), water and a road family;
every other ground is a layer lane O's `materials.py` paints. Plants follow the tiles' grounds, never painted layers.

## The grounds

| Ground | Paint (Firstleaf, the default) | Paint (Lastleaf) | Library row | Kore's own (from) | Covers |
| --- | --- | --- | --- | --- | --- |
| `meadow` | grass `grastyl` | | `grass_meadow` (variant `meadow_patchy`) | | flower meadow, orchard grass |
| `clover` | rock `rktyl` | | `kr_clover` | painted | clover lawn |
| `moss` | red rock `rctyl` | | `kr_moss` | painted (wave 1) | moss, root ground |
| `loam` | dirt `dirttyl` (variant `loam_stony`) | | `soil` | | loam, planted rows, mud banks; slope ground; Firstleaf's shore |
| `gravel` | dark stone `gstyl`, dunes `plsatyl` | | `kr_pebbles_dry` | road_pebbles, dry | river gravel, gravel walks |
| `flagstones` | grey dust `gdtyl`; roads `drsr*`, `gdrd*`, `plrd*` | roads `drsr*`, `plrd*` | `kr_flagstone` | painted | alloy flagstones, flagstones, tiled plinths |
| `petals` | hardpan `plntyl` | | `kr_petalfall` | painted (wave 1) | petal carpet |
| `frost` | volcanic `voltyl`; on Firstleaf `dirt2` (K-35) | | `kr_frost` | painted (wave 1) | frost grass, snow round the Fall |
| `stubble` | | rock `rktyl` | `kr_stubble` | painted | standing grain's ground, stubble |
| `furrow` | | volcanic `voltyl` | `kr_furrow` | painted (wave 2, 2026-12-05; stock `soil` until lane W installs the layer) | ploughed earth |
| `litter` | | hardpan `plntyl` | `kr_leaflitter` | painted | red and gold leaf litter |
| `dry_grass` | | grass `grastyl` | `grass_patchy` | | orchard grass, dry |
| `mud` | | red rock `rctyl` | `soil` | | paddies' bed, mud, dikes; Lastleaf's shore |
| `compost` | | dirt `dirttyl` | `kr_compost` | painted (wave 2, 2026-12-05; stock `soil` until lane W installs the layer) | compost; Lastleaf's slope ground |
| `seed_drift` | | dunes `plsatyl` | `sand_flat` | | seed drifts |
| `ice` | painted (Rind) | | `kr_rindice` | painted (wave 1) | blue ice |
| `snow_crust` | painted (Rind) | | `kr_crust` | painted (wave 1) | wind-carved snow crust |
| `hull_plate` | painted (Rind) | | `kr_hullplate` | painted (wave 1) | bare alloy plate |
| `heated_track` | painted (Rind) | | `kr_hullplate` | painted, dark shade (wave 1) | the heated track |
| `cliff` | steep slopes | steep slopes | `kr_cliff_dry` | rock_cliff, dry | cliffs (tinted per ground by `cliff_from`) |
| `sand` | shore | | `sand_ripples` | | beaches, beds under shallow water |

The default rules are Firstleaf's reading of the families; `maps: {kr_lastleaf.odm: ...}` gives Lastleaf its own.
`kr_p1.odm` uses the defaults: paint grass for meadow and rock for clover (its patch A). The Rind's grounds are
lane D's ground drawn as terrain on `kr_rind.blv` (its `atmosphere.yml` `ground`).

The rock transitions `rk*` are `[clover, meadow]` on every Firstleaf-reading map and on kr_p1 (2026-12-05, lane O's
look note): Studio lays a dirt line between the two land kinds (the rock tiles' `rk*` ring, then the grass tiles'
`grdrt*` ring), which drew a brown band round every clover lawn; the rock ring's dirt part is meadow now. The lawns
are brighter and warmer since the same day: meadow's target (124, 138, 54), clover's (128, 136, 54) (the clover ground
drew [66, 76, 48] against `first_v2`'s sunlit lawn [126, 129, 46]).

**Wave 1 (2026-12-05): six more painted rows** in `library_kore.yml`, cooked into `work/cooked/`: `kr_moss`,
`kr_frost`, `kr_petalfall` (Firstleaf: its west third's moss and frost grass first, then the orchards' petal carpet)
and `kr_rindice`, `kr_crust`, `kr_hullplate` (the Rind; the plate's low tones flattened per channel so its four
plates a tile do not checker). Until lane W's build installs their layers, `world.yml` keeps the stock rows under
the same ground names (`kr_terrain.py write` checks the root); rerun `write` after the build. Seen in the game on a
scratch root with `kr_p1`'s tiles mapped onto them (`output/kore/review/T/grounds_w1.jpg`). Tints may reach 8 now
(a white ground over a dark reference tile was clipped: the crust drew gold, frost a sixth too dark); the Rind's
four grounds have four distinct reference tiles (`gdtyl`, `rktyl`, `plsatyl`, `gstyl`), so any two can share a
transition.

### The Rind's ground (lane D, `kr_rind.blv`)

The Rind is an open-air BLV: its ground is drawn as terrain through `atmosphere.yml` `terrain: {materials:
kr_rind_blv.yml, textures: [...]}` (`devdocs/INDOOR_OPEN_SKY.md` "Terrain"), a material file of the outdoor format
in `worlds/kore/terrain_materials/` with lane D's weight image over the map frame. Its layers come from this lane's
rows; use these values (tint is the layer's own multiplier in a BLV material file, not a `tint_scale`):

| Layer | `library` | `tint` | `repeat` | Other keys | Where |
| --- | --- | --- | --- | --- | --- |
| `ice` | `kr_rindice` | [1, 1, 1] | 900 | `height_contrast: 0.3`, `cavity: 0.2` | the Limb's shelves, the Drift's floor, round the blisters |
| `snow_crust` | `kr_crust` | [1, 1, 1] | 640 | `height_contrast: 0.35`, `cavity: 0.2`, `normal_strength: 1.4` | the Dock's and courts' snow, the field round the masts |
| `hull_plate` | `kr_hullplate` | [1, 1, 1] | 1024 | `height_contrast: 0.4`, `cavity: 0.7`, `normal_strength: 1.4` | the cleared way (`rind_v4`), bare plate |
| `heated_track` | `kr_hullplate` | [0.76, 0.76, 0.75] | 1024 | as `hull_plate` | the heated track (`rind_v2`): the same plate darker, no ice |

## Lane O's choice, per map (copied from `lanes/O_STATE.md` "Ground and plants", 2026-12-05)

`world.yml` `maps` carries each deck's rules (written by `kr_terrain.py write`, `MAPS`); `art/plants/plants.yml`
carries its plants. The weight tool splits transition tiles by each ground's world-level colour (never a map's
override), so a ground that moves to another family takes its own name: `kr_p1`'s dirt is `field` (stubble's look on
the dirt tile; stubble itself stays rock-coloured for Lastleaf).

| Map | Eight layers | Tiles: ground (plants) | Painted (lane O's `materials.py`) | Slope, shore |
| --- | --- | --- | --- | --- |
| `kr_p1.odm` | meadow, clover, field, loam, flagstones, gravel (six) | grass `grastyl`: meadow (meadow, flowers); rock `rktyl`: clover (clover); dirt `dirttyl`: field (grain, by lane O's mask) | flagstones (terrace, ramp), gravel (maze walks) | loam, loam |
| `kr_firstleaf.odm` | meadow, clover, moss, loam, gravel, flagstones, petals, frost | grass: meadow (meadow, flowers); rock: clover (clover); dirt: loam (reeds, sparse, lane O masks the rows and walks); `dirt2` (direct tile id 4): frost (frost grass; ruling K-35) | moss, gravel, flagstones, petals | loam, loam |
| `kr_lastleaf.odm` | stubble, furrow, litter, dry_grass, mud, compost, flagstones, seed_drift | rock: stubble (grain, by the mask); grass: dry_grass (dry orchard grass); dirt: furrow (short stubble: the swath and the Fallow) | litter, mud, compost, flagstones, seed_drift; ferns by undergrowth in the Russetwood | compost, mud |

Checked on a scratch copy of the root (2026-12-05): `terrain_materials.py weights` and `check` pass on `kr_p1.odm`
with this file, the map loads windowed with its terrain and plants (`output/kore/review/T/p1_ground_r2.jpg`).
Plant cards: 227,291 on the whole 180 square with 9 candidates (the walkable square about 54 % of it); lowered to 8
for meadow and clover (about 6.4 cards a cell), and lane O's density mask can drop the land behind the walls.
