# Kore's two outdoor maps

Lane W of the Kore baseline, 2026-12-04, revision 2 (K-11) and revision 3 (K-33: both decks on a 180-cell grid):
Firstleaf and Lastleaf as buildable ground. The Rind is
no longer an outdoor map; it is the arrival map `kr_rind.blv`, an indoor map open to the sky, described in
`dungeons.md` (R00). Here: zones, heights, how each of the eight map edges is closed and what the player sees there, walking times, the monorail, sky, weather,
mist, water, lighting, vegetation and a performance budget. The numbers are in `outdoor.yml`; the tables under
"Generated tables" are written from it by `tools/build_docs.py`. Edit the YAML or `tools/heads/outdoor_head.md`,
never this file.

Cells are 512 units, x east and y south, on the 180-cell grid of K-33 (`kore_data.py`'s concept tables are still on
160); a cell's map units are `x = (cell_x - 90) * 512`, `y = (90 - cell_y) * 512`. Heights are map units.

## The short answers

- **What is seen beyond the map's bounds: nothing of another map, and no end of the land.** Each deck is a closed
  room. A hull wall 3,072 to 4,096 tall stands four cells inside the line where the engine stops the party; the land
  behind it is raised above anything the party can stand on and is never in view; above the wall the sky itself
  paints the ship's ribs. The Rind, as an indoor map, has walls of ice ridge and hull, and one overlook where the
  hull ends and stars lie below the parapet.
- **Two outdoor maps, both on a 180-cell grid** (K-33; see "How big a deck is"). No 180 map has been built yet:
  slice 0 builds, bakes and loads one first (`SLICE_0.md`, P14).
- **Outdoors nothing is dived in and breaking things needs a workaround or a few days of engine work**: both are in
  `breakables.md`.
- **No flying (K-7) is what makes this hold.** With Fly the party rises to 4,000, level with a deck wall's top, and
  sees the raised border. On foot the highest eye on a deck is the Arrival Terrace, 2,300 under the nearest wall top.
- **Walking is still short.** A deck is 125 cells across inside its walls: 83 seconds at a run, 51 with Fleet Foot.
  No site is more than 34 cells from a monorail halt, and a handcar ride is one click.
- **Fourteen halts, fourteen Cradles.** Seven halts a deck, each with one Cradle beside it and a handcar; five of
  them also have a type bed. The numbers are lane S's (`systems/cradles.md`). The gate ring on the Rind and a
  beacon lamp on each deck are the Web's arrival points and the way home.
- **The concept's sizes do not fit the map and are restated.** One unit is about a centimetre (Kreegfall's
  "25 m" Gate Mesa stands 2,496 units over its plain). A kilometre of glass would be 100,000 units on a grid 92,160
  wide, and a tree 300 m tall would be 30,000 units under a height limit of 8,160. The Skylight is 9,216 across;
  the First Tree's crown tops out 6,400 over its hill; the deck walls are 4,096. They read as vast because the
  party is 192 tall.

## The format, checked

| Fact | Value | Source |
| --- | --- | --- |
| Grid | 180 by 180 cells of 512 units: 92,160 across (K-33) | `openyamm-studio/core/OutdoorGrid.h:33` |
| Where the engine stops the party | 34,048 units either side of the middle (cells 23.5 to 156.5), at any height. The map's `map_navigation` row says so by hand: Studio's own grid grows the classic square with the side (23,143 x 180 / 128 = 32,544, nodes 27 to 153) and writes that into `build.json` | `map_navigation.txt` per map; `game/outdoor/OutdoorMovementController.cpp:3594`; `openyamm-studio/core/OutdoorGrid.cpp:27` |
| The border | 23.5 cells on every side: ordinary drawn terrain, never walked | Hesper's `gen.py` computes all 160 by 160 nodes; Kore's computes 180 by 180 |
| Heights | 0 to 8,160 in steps of 32 | `game/outdoor/OutdoorMapData.h:256` |
| A slope as a wall | not certain: a tile is steep past 512 of height range and the party slides, but walking uphill "still gains ground" | `OutdoorMovementController.cpp:2097`. So the decks' edges are solid structures backed by terrain. |
| How far the eye reaches | 16,192 units (31.6 cells) by default, times the map's `view_distance`; fog over the last quarter; sky haze from 55 % | `game/outdoor/OutdoorGameView.cpp:328`, `OutdoorFogProfile.h:55`. The player's own setting can raise it to unlimited |
| Party speed | walk 384, run 768 units a second; Fleet Foot +25, +50 or +75 % by mastery, a quarter more of that while no enemy is near | `OutdoorMovementDriver.h:70`, `game/party/WorldSpells.cpp:28` |
| Game time | half a game minute per real second | `game/outdoor/OutdoorPartyRuntime.cpp:13` |
| Moving the party inside a map | `evt.MoveToMap` with no map name: at once, no reload | `game/app/GameApplication.cpp:18019`; Hesper's `hh_d10.lua:202` |

How Hesper closes its eight edges (from the constants in its `gen.py`; Hesper allows Fly):

| Edge | What stands there | Cells inside the engine's stop |
| --- | --- | --- |
| Kreegfall north, west | Sheer ridges rising to 3,000 and 3,300 over a plain at about 1,100, climbing on into the border | 3.5 to 3.7 |
| Kreegfall south | The Ember Sea: lava out to the grid's edge | 5.5 to 10.5 |
| Kreegfall east | The Rift: a chasm with its far wall outside the walkable square | 3.9 |
| Vharakesh west, north | The Glass Teeth and the Ashen Heights, to 3,200 and 3,300 | 3.9 to 4.1 |
| Vharakesh south | The Sulphur Scarp's crest, 900 over the land, then the lava sea | 3.9 |
| Vharakesh east | Heights over 3,000, then the Burning Sea | 10 to 16 |

Hesper's notes record no complaint about seeing past an edge. Kore keeps its distance of four cells and replaces
rock with built walls.

## How a deck is closed

The same on all eight deck edges; the table of each edge is below.

1. **A wall the party cannot pass.** Hull panels as wall structures in modules six cells long (one GLB, about 120
   faces a module, 84 placements a deck), their face on cells 27.5 and 152.5. A structure is solid whatever the
   slope rule does.
2. **Land behind it, out of sight.** Behind the wall the terrain lies 32 under the wall's top to the grid's edge
   (5,088 behind a 4,096 wall). Land lower than a wall's top never shows over it from below it, and nobody stands
   higher than 2,816 on a deck. (Land higher than the top would show over a wall from across the deck: lane O's
   correction of wave 0; the first two nodes behind the face keep the land in front of it.)
3. **The sky above it.** The preset's horizon ring is a painting of the hull ribs rising from the wall into the
   vault (Hesper's `hh_ring_*` textures do this for its mountains). At a distance the real wall fades into haze and
   the painted one takes over in the same colour.
4. **The other deck is not there.** The Season Lock is a gate in the wall. Walking into it is a map change, as a
   dungeon door is. Before Spring's Almanac its door faces are shut; afterwards an event hides them.

The Season Lock wall is 3,072 tall, the other three 4,096. It is lower because the lamp sits "just above" it: its
shadow is 7 cells long on Firstleaf (lamp at 40 degrees) and 10.4 on Lastleaf (lamp at 30 degrees). Shadow length is
wall height divided by the tangent of the lamp's elevation; raise the lamp in the bake to shorten them.

## How big a deck is

K-11 asked whether an outdoor map can be larger than 160 cells; K-17 kept the decks at 160; the user then asked for
more room ("the 'garden' map can be bigger if that helps something, e.g. 180x180 cells") and K-33 put both decks on
a 180-cell grid.

- **It can, on paper.** The game's loader and Map Studio both take any even side from 32 to 256
  (`game/outdoor/OutdoorMapData.cpp:122`, `openyamm-studio/core/OutdoorGrid.cpp:56`). Kore keeps a border of 23.5
  cells and its walls four cells inside the engine's stop, so a 180 deck walks 133 cells and has 125 between its
  walls: 1.42 times the ground of a 160 deck and 1.93 times the walked ground of an MM6 to MM8 map (90 cells).
- **Nobody has built one.** Every map is 128 or 160; the tests cover 160 only (`tests/OutdoorMapV2Tests.cpp`). No
  bake time, memory or frame time is recorded for 180. Slice 0's proof field is built at 180 for that reason
  (`SLICE_0.md`, P14): Studio's build, the bake, the load, the minimap and automap, the plant ceiling and the frame
  time, before wave 1 touches a deck. If it fails, the decks go back to 160 by the inverse of the scale below.
- **How the decks grew.** Both decks, because they are two halves of one nacelle sharing the Season Lock wall. The
  layout scaled by 62.5 / 52.5 (1.19) about each deck's middle (cell 80 became 90): zones, fields, woods, water,
  roads and the distances between sites. Built things kept their size and moved with their middle: walls, gates,
  halts, the Parterre's maze, the Combine, the silo ring, the First Tree, the Aviary's dome, Old Share's floor and
  the White Hart's square. Heights did not change. Partners kept their distance: a Cradle and a type bed stand 2.2
  cells from their halt as before. `CHANGES.md` (revision 3) lists every re-placement.
- **What it costs.** Walks are 19 % longer (the handcar carries them), the bake about 27 % larger (the grid's area),
  and every deck miniature is cut smaller to fit its view room ("The look down"). Every spot of a deck is still
  within 62.5 cells of a wall, inside the 76 cells the eye reaches, so a deck still reads as a closed room.

## Firstleaf

The spring deck, held at morning. The lift from the Lock opens on the Arrival Terrace, 1,792 above the valley floor
on the west wall, with the lamp straight ahead over the far wall.

- **Ground.** Valley floor at 1,024, the First Tree's hill to 2,560 in the middle, land rising 300 toward the north
  wall. The Sluice falls 1,536 from an aqueduct in the north wall and winds to the Lilymere.
- **Water is shallow everywhere.** The party wades the river and the lake; nothing on Kore's outdoor maps drowns.
  Outdoor water is the engine's opaque water with waves and reflections: see-through water exists only on indoor
  faces (`assets_dev/engine/liquids/liquids.yml`), so the clear pools are in the Glasshouse and the cisterns.
- **The First Tree.** A hill of terrain, a trunk structure 2,048 across and 4,096 tall that the party walks round,
  and a crown model above it without collision. Heartwood's door is between two roots.
- **View distance 5** (ruling K-37, amending K-36's 4: 80,960 units, 158 cells, haze from about 44,500): from the
  terrace the Tree is 60 cells away and clear; the far wall, 122 cells away, is a pale band in the haze (its centre about
  54 % sky colour) under the painted ribs, with the lamp above it. At 4 the wall stood inside the last fog band and its
  corners beyond the clip.

## Lastleaf

The autumn deck, held at late afternoon. The party comes out of the Season Lock into the wall's shadow with the lit
plain ahead and the Sun Rail tower beside the gate.

- **Ground.** Nearly flat grain at 1,056 to 1,120 round the Combine; five paddy steps in the north-west; rolling
  forest floor in the south; the Midden's mounds to 1,792 in the east.
- **The Combine.** One structure 6,144 long, 3,072 wide and 3,584 tall at the east end of a mown swath four cells
  wide. The swath is the road from the Lock to the Threshing Hall's door.
- **Grain** is a plant-card family 128 tall, under the party's eye at 176: a wolf is hidden in it, a Tiller is not.

## Landmarks: what each is made of

| Landmark | Terrain | Structure (solid, from a GLB or a Studio kind) | Decoration model |
| --- | --- | --- | --- |
| Hull walls, both decks | raised land behind | wall modules; the stern's loading doors are a variant | |
| Arrival Terrace and ramp | a shelf and a ramp | balustrade | |
| The First Tree | the hill | trunk and roots | crown (no collision) |
| Glasshouses, the Aviary's dome | | iron frame with translucent panes | |
| The Apiary's three spires | | spires, 3,584 tall | hung hives (lane C's rows) |
| Aqueduct and the Sluice's fall | | arch, and Studio's `waterfall` | |
| The Season Lock | | gate house; door faces hidden by event after Spring's Almanac | |
| Monorail | | halt platforms | pylons, beam, handcars |
| The Parterre | | hedge walls | cypresses, a dew basin |
| The Fall | a frost circle | | a column of falling snow (a shell with a scrolling texture) |
| The Combine, the seven silos, the Sun Rail tower | | one GLB each; the Combine up to 2,000 faces | |
| The Midden, the paddies, the Byre's mound | mounds, steps and dikes | hatch, stair mouth, yard gate | vents |
| Canisters, Cradles, taps, basins, posts | | | models with clips and states |

The outdoor lighting bake refuses maps with moving mechanisms (`tools/lighting/baked_outdoors/README.md`), so
nothing outdoors slides or turns: gates open by hiding faces, which the bake handles as land-shade states.

## Held time and light (K-2)

The engine cannot hold a map at one hour today. The smallest change that can, and what the turned year does to
lighting, are specified in `ENGINE_WORK.md` W-1 and W-2. In short:

- A map's entry in the world's `weather.yml` gains `hold_time`. While it stands, the sky, the daylight weights, the
  weather's day and night and the rules that ask the hour all read the held hour. The calendar clock runs on.
- The ending's QBit moves the entry to its `then` stage, which has no `hold_time`: the clock is released.
- One lighting bake per map, with the lamp where it has always been. After the ending the baked sunlight fades at
  dusk and returns at dawn, exactly as on every MM6 to MM8 map, and the sky preset keeps the lamp's direction
  pinned, so light and shadow always agree. The lamp does not cross the sky: it dims in its dock and the panels
  clear to stars.

| Map | Held hour | Lamp in the sky and in the bake | Baked sun weight while held | After the ending |
| --- | --- | --- | --- | --- |
| The Rind (`kr_rind.blv`) | 00:00, for good | none | an indoor map: night ambient, never under 0.18, and its own lamps | unchanged |
| Firstleaf | 08:30 | due east, 40 degrees up | 0.80 | day and night; summer sky; no petals; thunderstorms |
| Lastleaf | 17:00 | due west, 30 degrees up | 0.63 | day and night; winter sky; falling snow |

## The look down

Five set pieces look onto a deck from somewhere that is not that deck's map: the Great Skylight, the Lock's window,
the crown of the First Tree, the Sun Rail's gantries and Midsummer's bridge. The engine draws one map at a time.

| Option | What it is | Looks right from | Cost | Verdict |
| --- | --- | --- | --- | --- |
| Painted panel | One flat face with a painting or a top-down picture of the deck | straight on only; flat from any slant; cannot be walked over | hours | Fallback for the Lock's window |
| Deck miniature | One mesh per deck made by a script from the deck's own heights, with its landmarks and tree blobs and a top-down picture of the built map as its texture. Placed small (0.135 to 1:16) under glass or in a sky room | every angle the five set pieces use; parallax is real | about a week once: the script, two meshes, three proofs. Then each use is a placement | **Recommended, for all five** |
| The deck again as an open-air BLV | Build each deck a second time as indoor terrain (`devdocs/INDOOR_OPEN_SKY.md`, "Terrain") | everywhere | each deck built twice; 68,096 units of terrain in a format that ends at 32,767 either way | No |
| Draw a second map | New engine feature | everywhere | a rendering system | No |
| Stand on the real map | Put the set piece on the deck itself | perfect | only possible where the viewer is on that deck | Free, and already there: the Arrival Terrace |

The miniature in each place (details and the three proofs in `ENGINE_WORK.md` W-3):

| Set piece | Map | Scale | How it is seen |
| --- | --- | --- | --- |
| The Great Skylight | `kr_rind.blv` | 0.135 (9,216 across, the well's width) | walked over on glass, 1,792 above the well's floor, lit from within |
| The Lock's window | `kr_d01.blv` | 1:4.5 (15,132 in a view room 16,384 square) | through a glass wall 2,560 by 1,088 whose sill (64) is below the eye |
| The crown of the First Tree | `kr_d06.blv` | 1:4.5 (15,132 in 16,384), a copy without the First Tree | below and east of the boss platform, 1,536 below; the lamp level with the eye |
| The Sun Rail | `kr_d13.blv` | 1:10, both decks (6,810 each) either side of the Season Lock wall's line under the rail, in 15,104 by 14,336 | under the gantry floor's glass strip and past its parapets, 1,280 below; the lamp ahead |
| Midsummer's bridge | `kr_d14.blv` | 1:16, both decks (4,256 each, side by side in 8,704 by 8,192) | through three panes in the bridge's south wall, glass to the floor, looking south along the Lock wall |

The scales are K-33's: a 180 deck's walked square is 68,096 across, and at 160's scales (0.16, 1:4, 1:8) it would
overrun the Skylight's well, both 16,384 view rooms and D13's view room. The rooms did not change.

Revision 4 (the intended views): every copy lies with its deck's north at the map's north, except D13's, which is
laid along the Sun Rail; every copy lights itself; the land outside the walls is flattened in the mesh
(`ENGINE_WORK.md` W-3). There is one lamp: it hangs over the Season Lock wall above the gate, so Firstleaf sees it
east and Lastleaf west, and the Sun Rail runs south to it along the wall's top (`dungeons.md`, "Light, view rooms
and the lamp").

With the Rind indoors all five are now built the same way, in maps of one kind: a translucent platform or pane, and
a decoration model behind it. That is easier than the first pass's outdoor Skylight, which needed a translucent
structure over a model on an outdoor map and that map's far clip.

A sixth view costs nothing: the Driver's cab of D12 has window sills at 512, above the party's eye, so its
windows show only sky.

## Sky, weather, mist

Per map in `outdoor.yml`. What exists and what does not:

- **Sky presets, themes that change by QBit, a pinned sun**: exist (`SKY_RENDERING.md`; Hesper's `sky.yml` pins
  `sun_direction` in every preset and swaps themes with `when_qbit`).
- **The built sky** (panel seams, one broken panel, ribs): a painted cloud layer that does not move, and the
  horizon ring. Data, to be tried in slice 1. The lamp's rail is painted into the same layer: the engine's orbit
  ring fades with the stars and is a ghost by day.
- **The aurora** (the arrival map's sky): the theme's `rim_glow`, fixed in the north.
- **Petals and leaves**: the weather's flake looks are coloured discs without a texture
  (`hesper_hive/lanes/E.md`). Pink discs read as petals and amber ones as leaves at flake size. Data.
- **Weather that changes at the ending**: exists (`until_qbit` and `then` in `weather.yml`).
- **Snow that settles, taller grass, a ground tint that changes at the ending**: do not exist. The baseline's
  turned year changes sky and weather only (CHANGES.md).
- **Mist**: at most four layers a map and the six nearest volumes drawn (`devdocs/MIST.md`). Each deck uses one
  layer and three to six volumes.

## Vegetation

Meshy makes no trees or hedges; none are asked of it.

- **Trees** are 3D models bound to decoration names, as on every MM6 to MM8 map
  (`assets_dev/engine/models/decorations.yml`). They are made by Blender scripts that exist:
  `level_generation/decorations/mm6_new_sorpigal_3d/trees/scripts/build_tree.py` (a skeleton, leaf clumps and cards,
  an impostor card as the last level of detail) and MM8's `conifer_build.py`. The Russetwood uses MM8's autumn
  maples as they are. Kore adds four skeletons (blossom, willow, cypress, poplar), two leaf atlases (blossom; the
  autumn one exists) and a giant mushroom. They go in Kore's own world package
  (`devdocs/WORLD_DECORATION_CONTRIBUTIONS.md`).
- **Hedges** are wall structures 256 thick and 384 tall with a leaf texture whose top edge is cut by alpha (outdoor
  faces cut texels at alpha 0.1 and below). Solid, cheap, and over the party's eye so the maze is a maze.
- **Meadow, clover, reeds and grain** are plant cards (`level_generation/terrain/MEADOW.md`): families in a Kore
  atlas of sixteen cells, placed by terrain material and a mask of one pixel per cell (`density_mask`), which is how
  the Nursery's rows, the swath and the fords stay bare. A rule's plants may be 256 tall; grain is 128.
- **Orchards in rows** are tree placements on a grid from the map's `gen.py`.

## Performance budget

The project's documents set no frame-rate target, so the rule is: a Kore deck costs no more than the dearest
shipped map of its kind. Reference numbers are at 1600 by 900 on the project's test card.

| Item | Budget | Kore | Reference |
| --- | --- | --- | --- |
| Tree models a map | 1,500 | Firstleaf 684, Lastleaf 1,482 | MM8 Murmurwoods has 1,480 and costs 0.80 ms of GPU a frame (`decorations/mm8_3d/README.md`) |
| Triangles in a tree's nearest level | 3,000 | | MM8's trees; four levels, the last an impostor |
| Trees in one view | 500, at most 60 of them in the two nearest levels | to measure | Murmurwoods' frame is 331,000 triangles |
| Plant cards a map | 115,000 placed | to measure; the ceiling is New Sorpigal's on a 128 map, so slice 0 measures it again at 180 (P14) | New Sorpigal: 116,185, about 0.1 ms with clumps (`MEADOW.md`) |
| Grass distances | near 3,072, far 16,384 (the system's own) | | `GRASS_LOD.md` |
| Hedge faces | 2,400 | about 2,000 | |
| Faces in one structure | 2,000 | the Combine | Studio's default budget is 1,000; Hesper's Hall of Sins has 1,368 |
| Mist | one layer, six volumes in view | | `devdocs/MIST.md` (not yet measured on hardware) |
| View distance | 5 on both decks (K-37, amending K-36's 4) | P9 at 4: frame 498 to 769 us, vegetation at most 245; 5 estimated about +70 us at E | Vharakesh ships 1.4. A failing station takes the order below first, then that deck alone steps to 4, 3.4, then 2.4 |
| Vegetation, GPU time | 1.2 ms a frame | to measure | trees 0.8 + meadow 0.2 + grain 0.2 |

Measure in slice 1, before the rest of either deck is planted, at these stations (the method is
`tools/PERF_PROFILING.md`): the Arrival Terrace looking east (the widest view), the West Lawns (meadow), and three
test patches built for the purpose: a block of 150 Russetwood trees, ten cells of grain, and a quarter of the
Parterre. If trees fail, thin the Russetwood from one tree in 3.6 cells to one in 4.5 (935 trees) before touching
the view distance. Slice 0's proof field is itself a 180 map (P14), so its frame times are a 180 deck's.
