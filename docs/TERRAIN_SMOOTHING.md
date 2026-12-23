# Terrain smoothing (MM6–MM8 outdoor maps)

The original ODM height maps hold single wrong heights (spikes up to 1,536 units above all their neighbours, most of
them in MM7's Avlee, the Tularean Forest and Mount Nighon) and jagged ground. `tools/terrain_smooth.py` corrects the
stored heights offline. Nothing is done at run time: the triangle count and the file size stay the same.

The rules the tool keeps (what it moves, what it leaves alone, how walkable areas stay as they were) are at the top of
the script. Areas a person wants left as they are go into `tools/terrain_smooth_keep.yml`. Three maps are left alone
because they are rough on purpose: `elemw`, `elemf` and `out15`.

## Files of a smoothed map

| File in `assets_dev/worlds/<world>/maps/` | What the tool changes |
|---|---|
| `<map>.odm` | the height bytes, nothing else |
| `<map>.scene.yml`, `<map>_<overlay>.scene.yml` | z of the decorations, spawns, actors and items that stand on moved ground; `layout_z` beside each keeps its original z |
| `<map>.oldheights` | the original heights: `OYOH`, version 1 (4 bytes), side (u32), side × side bytes |
| `<map>.lighting`, `<map>.bake.json`, `<map>.landshade` | a new bake (the game refuses to load a map whose bake is of other geometry) |

Install them together, each through a temporary file and a rename: `assets_dev` files can be hard links.

## Old saves

A save made on the original ground keeps its state of the map:

- The saved map identity hashes `layout_z` where there is one, so moved decorations do not reset the map
  ([Saved map states](SAVED_MAP_STATE_IDENTITY.md)). An overlay that removes a placement by position finds it by
  either height.
- On entering the map, `putSavedStateOnNewGround` (`game/app/GameApplication.cpp`) puts the party, monsters, their
  homes, items, traps and blood that stood on the old ground (`game/outdoor/OutdoorOldGround.{h,cpp}`) on the new one.
  Fliers and things on bridges stay where they are unless the new ground is above them. Doing it twice changes
  nothing, so the save version did not change.

The same rule moves what a content mod adds to a shipped map: an object without a height stands on the new ground, one
set by hand on the old ground moves with it, and `layout_z` keeps its part of the map identity.

Never delete an installed `<map>.oldheights` or a `layout_z`: old saves need them, and so does the tool. The packer
refuses a map whose scene has a `layout_z` and no `.oldheights`. Writing these scenes again from the original ODM files
would lose both. A map saved in Map Studio keeps `layout_z` for decorations and spawns only, so do not run the tool on
it afterwards.

Change the ground of a released map again only together with the co-op `ProtocolVersion` (or a new save version): two
players on different ground pass admission otherwise.

## Change a smoothed map

1. `tools/terrain_smooth.py report --world mm7 --map out14`: spikes before and after, nothing written.
2. `tools/terrain_smooth.py build --output DIR --world mm7 --map out14`: always starts from the original heights.
3. Bake the lighting of the built map (`tools/lighting/bake_outdoor.py`) with the map's own recipe, on a content root
   that holds the built files. Look at it with `--extra-mount DIR`.
4. Install all files of the map, then run `tools/terrain_smooth.py check --output assets_dev` and
   `tools/lighting/stale_bakes.py`.

Tests: `tests/OutdoorOldGroundTests.cpp`.
