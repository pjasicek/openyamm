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

## Generated tables

From `outdoor.yml` by `tools/build_docs.py`. Distances are straight lines in cells times 1.2 for the way round things. Times are real seconds at a run (768 units per second) and with Fleet Foot at Master while no enemy is near (1248 units per second).

### Firstleaf: zones

| Zone | Cells (east-west x north-south) | Units | Ground height | Ground | What is there |
| --- | --- | --- | --- | --- | --- |
| Arrival Terrace | 3.5 x 21.5 | 1,792 x 11,008 | 2,816 | alloy flagstones, moss | The lift door, a beacon lamp, the first halt with its Cradle and the seed canister, a dew basin. Quiet. The whole valley in view. |
| West Lawns | 26 x 50 | 13,312 x 25,600 | 1,024 to 1,152 | clover lawn, flower meadow | The first open ground. Bloomstags, the first decanting bank. |
| Nursery Rows | 33 x 29.5 | 16,896 x 15,104 | 1,152 to 1,408 | moss, loam, rows | Sapling rows two cells apart and three glasshouses; the Glasshouse dungeon is the largest. |
| The First Tree | 21 x 21.5 | 10,752 x 11,008 | 1,280 to 2,560 | moss, root, flower meadow | The Tree and Heartwood's door between two roots, facing south. |
| North meads and the aqueduct | 42 x 33 | 21,504 x 16,896 | 1,088 to 1,408 | flower meadow, river gravel | The Sluice's upper course from the foot of its fall. Decanting banks 2 and 3. |
| Blossom Orchards | 46 x 35.5 | 23,552 x 18,176 | 1,152 to 1,408 | petal carpet, orchard grass | Trees on a 2.5-cell grid. The Apiary's three comb spires, 3,584 tall. Eight hung hives, 512 over the ground. |
| River Meads | 49 x 23.5 | 25,088 x 12,032 | 1,024 to 1,088 | flower meadow, river gravel, mud bank | The herd road (68.5, 99.5) to (85, 104.5) to (104.5, 106.5). Round (83, 104.5) a square of 8 by 8 cells is flat within 32 and has no tree within 1,024 of the road: the White Hart's ground. Three river pools for koi. |
| The Lilymere | 33.5 x 32 | 17,152 x 16,384 | water 992, bed 896 to 960 | shallows, mud bank | Shallow everywhere: the party wades. The Islandback grazes it. |
| Aviary cliff | 13 x 14.5 | 6,656 x 7,424 | 1,792 | moss, flagstones | A bluff over the lake with the Aviary's dome, 5,120 across. Sealed until D07 is built. |
| Lock Approach | 18 x 29 | 9,216 x 14,848 | 1,024 | clover lawn, flagstones | A paved forecourt in the Season Lock wall's shadow. The river leaves through the Lock's sluice. |
| The Parterre | 21.5 x 21 | 11,008 x 10,752 | 1,088 | hedge, gravel walks | A hedge maze 9,216 across (18 cells; it kept its size in K-33, so a gravel walk 1.5 to 2 cells wide runs round it inside the zone): four rings and four spokes. Hedges 384 tall, walks 768 wide. A dew basin and a chest in the middle. |
| The Fall | 14.5 x 14.5 | 7,424 x 7,424 | 1,024 | frost grass, snow | A frozen circle 7 cells in radius under a broken sky panel. A column of falling snow. A canister. |

### Firstleaf: the four edges

| Edge | What stops the party | Where | Height | What stands beyond | Seen on foot |
| --- | --- | --- | --- | --- | --- |
| West | Hull wall of alloy panels (a wall structure in 6-cell modules), with the Arrival Terrace shelf on it between cells 68.5 and 90 | x 27.5 | 4,096 over the valley floor (top at 5,120) | Terrain behind the wall 32 under its top (5,088) to the grid's edge. Lower than the wall's top, it is never in view from the ground or the terrace | A white wall with a rib every eight cells, moss on its lower third, the terrace's balustrade |
| North | Hull wall; the aqueduct's mouth 1,536 up it at cell 68.5, the Sluice falling from it | y 27.5 | 4,096 (top at 5,120) | As west | The wall behind the Nursery Rows and the orchards, the waterfall, mist at its foot |
| East | The Season Lock wall: a lower, thicker hull wall with the Lock's gate (4 cells wide, 2,048 tall) at cell 90 and the river's sluice beside it | x 152.5 | 3,072 (top at 4,096) | As west. Lastleaf is another map: nothing of it is drawn | The wall in its own shadow, the shut gate, the lamp on its rail directly above |
| South | Hull wall, unbroken | y 152.5 | 4,096 (top at 5,120) | As west | The wall behind the Parterre and the lake. The broken sky panel is above the Fall, in the sky, not in the wall |

### Firstleaf: walking times

| From | To | Cells | At a run | With Fleet Foot | Note |
| --- | --- | --- | --- | --- | --- |
| Lift door from the Lock | D04 The Glasshouse | 49 | 33 s | 20 s |  |
| Lift door from the Lock | D06 Heartwood | 72 | 48 s | 30 s |  |
| D04 The Glasshouse | D06 Heartwood | 67 | 45 s | 28 s |  |
| D06 Heartwood | D05 The Apiary | 59 | 39 s | 24 s |  |
| D05 The Apiary | The Season Lock | 64 | 43 s | 26 s |  |
| D06 Heartwood | The Season Lock | 78 | 52 s | 32 s |  |
| The Season Lock | D07 The Aviary | 41 | 27 s | 17 s |  |
| Lift door from the Lock | The Season Lock | 148 | 98 s | 61 s | the longest walk on the deck; the handcar makes it one click |
| Parterre halt | The Fall | 31 | 21 s | 13 s |  |

### Firstleaf: halts, and how far everything is from one

| Site | Kind | Cell | Nearest halt | Cells | At a run |
| --- | --- | --- | --- | --- | --- |
| Lift door from the Lock | gate | (30, 78) | Terrace halt | 4 | 3 s |
| D04 The Glasshouse | dungeon | (45, 40) | Glasshouse halt | 6 | 4 s |
| D05 The Apiary | dungeon | (128, 42.5) | Apiary halt | 8 | 5 s |
| D06 Heartwood | dungeon | (90, 73.5) | Tree halt | 14 | 9 s |
| D07 The Aviary | dungeon | (145, 123.5) | Lakeside halt | 25 | 16 s |
| The Season Lock | gate | (152.5, 90) | Lock halt | 7 | 5 s |
| The Islandback | boss | (123.5, 131.5) | Lakeside halt | 28 | 19 s |
| The White Hart | boss | (83, 104.5) | Tree halt | 24 | 16 s |
| The Parterre's middle | mark | (73.5, 130.5) | Parterre halt | 18 | 12 s |
| The Fall | mark | (42.5, 133) | Parterre halt | 31 | 21 s |
| The Sluice's fall | mark | (68.5, 29) | Glasshouse halt | 32 | 21 s |

The loop of 7 halts is 332 cells long. The longest walk from any site to a halt is 32 cells (21 s at a run).

### Firstleaf: Cradles and type beds

One Cradle beside every halt; the bed number is lane S's (`systems/cradles.md` section 9).

| Bed | Halt | Cradle's cell | Cells from the halt | Type bed at this halt |
| --- | --- | --- | --- | --- |
| 1 | Terrace halt | (29.5, 84.25) | 2.9 |  |
| 2 | Glasshouse halt | (48, 47) | 2.2 | Type bed 1 (Mantis) at (49, 45) |
| 3 | Tree halt | (88.5, 87) | 2.2 |  |
| 4 | Apiary halt | (124.5, 49) | 2.2 | Type bed 2 (Queen) at (121.5, 46) |
| 5 | Lock halt | (146, 89.5) | 2.2 |  |
| 6 | Lakeside halt | (131.5, 111) | 2.2 | Type bed 4 (Phoenix; with D07) at (129.5, 111) |
| 7 | Parterre halt | (65, 120.5) | 2.2 |  |

### Firstleaf: beacons, arrival points and death points

| What | Cell | Position (x, y, height) | Faces | Note |
| --- | --- | --- | --- | --- |
| Web beacon and death point: the Arrival Terrace | (30, 79) | -30,720, 5,632, 2,816 | east | lit on first reaching Firstleaf (QBit 121054); death point of Firstleaf and D04 to D07 (the arrival map and D01 to D03 use the Dock; Lastleaf has its own, K-20) |
| Seed canister (a chest) | (28.25, 85.75) | | | a thing to click |
| Beacon lamp (Arrival Terrace) | (28.75, 75.6) | | | a thing to click |

### Firstleaf: pools with a radius (for lane C's leashes)

| Pool | Middle | Radius | Note |
| --- | --- | --- | --- |
| The Lilymere | (128, 125.5) | 6,080 |  |
| River pools | (75.5, 90); (92.5, 98.5); (106.5, 104.5) | 1,024 | the Sluice widened to 4 cells; one koi serpent each |

### Firstleaf: trees and hedges

| Where | Kind | Count | Model | Note |
| --- | --- | --- | --- | --- |
| Blossom Orchards | blossom tree | 241 | new: a broadleaf skeleton with a pink and white leaf atlas | 2.5-cell grid, rows broken where the Apiary stands |
| Nursery Rows | sapling | 85 | the same skeleton at a third of its height |  |
| West Lawns | broadleaf | 57 | existing engine broadleaf (MM6 New Sorpigal set) |  |
| River Meads and banks | willow | 71 | new: one skeleton from build_tree.py | on the banks only; none within 2 cells of the herd road. A line: grows with the river's length (x 1.19) |
| Lock Approach | cypress avenue | 29 | new: conifer_build.py | a line: grows with its length (x 1.19) |
| The Parterre | cypress | 40 | as above | the maze kept its size (K-33) |
| Lilymere shore and Aviary cliff | broadleaf | 48 | existing | along the shore: grows with its length (x 1.19) |
| scattered | broadleaf | 113 | existing |  |
| **Total** | | **684** | | budget 1500 |

### Lastleaf: zones

| Zone | Cells (east-west x north-south) | Units | Ground height | Ground | What is there |
| --- | --- | --- | --- | --- | --- |
| Lock Forecourt | 10 x 38 | 5,120 x 19,456 | 1,024 | flagstones, orchard grass | The Season Lock's east gate, the Sun Rail tower's door, the first halt with its Cradle, a beacon lamp. Quiet. In the wall's shadow. Lane C's placement.yml calls it Season Lock gate. |
| Sunken Terraces | 38 x 35.5 | 19,456 x 18,176 | 896 to 1,152 | paddy shallows, mud, dikes | Lotus paddies on five steps. The cisterns' stair in the third dike. |
| The Fallow | 40.5 x 31 | 20,736 x 15,872 | 1,088 | ploughed earth, stubble | Bare ground the Tillers keep turning. Gleaners. |
| The Granary | 16 x 16 | 8,192 x 8,192 | 1,280 | tiled plinth, seed drifts | Seven silos in a ring 16 cells across: the plinth and the ring kept their size in K-33. |
| Gold Fields | 85.5 x 45.5 | 43,776 x 23,296 | 1,056 to 1,120 | standing grain, stubble in the swath | Grain 128 tall, under the party's eye. The mown swath is 4 cells wide from the Lock road to the Combine. Tiller lanes, sensor posts, the Regard. |
| The Midden | 21.5 x 40.5 | 11,008 x 20,736 | 1,152 to 1,792 | compost, mud | Steaming mounds, leachate pools, the Rot's hatch. |
| Tiller Yard | 19 x 33.5 | 9,728 x 17,152 | 1,024 | alloy plate, ploughed earth | Parking bays 2 cells wide in three rows. Between the rows a clear floor of 10 by 8 cells (5,120 by 4,096) round (142.5, 128): Old Share's ground; the floor, the bays and the hulks kept their size in K-33. Eight dead hulks in the bays, solid, 512 by 768 and 448 tall. Six parked Tillers in the north row. |
| The Russetwood | 107 x 38 | 54,784 x 19,456 | 1,024 to 1,536 | red and gold leaf litter | One tree to 3.6 cells with rides 3 cells wide between blocks. The Byre's mound on its north edge. Eight seed pods hung 448 over the rides. A pond 7 cells across at (125.5, 123.5). The Sire's hollow, a clearing 12 cells across ringed by 24 trunks 256 thick, about 800 apart: the only cover from its breath. |

### Lastleaf: the four edges

| Edge | What stops the party | Where | Height | What stands beyond | Seen on foot |
| --- | --- | --- | --- | --- | --- |
| West | The Season Lock wall, with the gate at cell 90 and the Sun Rail tower built onto it at cell 68.5 | x 27.5 | 3,072 (top at 4,096); the tower passes 8,160 | Terrain 32 under the wall's top (4,064) to the grid's edge. Firstleaf is another map: nothing of it is drawn | From outside its shadow: a dark wall with the lamp's glare directly above it, the tower climbing into the sky beside the gate |
| North | Hull wall; the river's culvert from the Lock runs along its foot to the paddies | y 27.5 | 4,096 (top at 5,120) | As west | The wall in full gold light behind the paddies, the Fallow and the silos |
| East | Hull wall, the ship's stern: the same panels with six sealed loading doors 3 cells wide | x 152.5 | 4,096 (top at 5,120) | As west | The best-lit wall on the deck: it faces the lamp. Steam from the Midden in front of it |
| South | Hull wall behind the Russetwood | y 152.5 | 4,096 (top at 5,120) | As west | Mostly hidden by trees until the party is within ten cells |

### Lastleaf: walking times

| From | To | Cells | At a run | With Fleet Foot | Note |
| --- | --- | --- | --- | --- | --- |
| The Season Lock | D13 The Sun Rail | 26 | 17 s | 11 s |  |
| The Season Lock | D09 The Sunken Terraces | 58 | 39 s | 24 s |  |
| The Season Lock | D12 The Threshing Hall | 65 | 43 s | 27 s | the Lock road, then the mown swath: straight |
| D12 The Threshing Hall | D08 The Granary | 66 | 44 s | 27 s |  |
| D08 The Granary | D10 The Rot | 43 | 29 s | 18 s |  |
| D12 The Threshing Hall | D10 The Rot | 61 | 41 s | 25 s |  |
| The Season Lock | D08 The Granary | 133 | 89 s | 55 s | the longest walk on the deck |
| The Season Lock | D11 The Byre | 49 | 33 s | 20 s |  |
| D11 The Byre | The Sire | 69 | 46 s | 28 s |  |
| Yard halt | Old Share | 18 | 12 s | 8 s |  |

### Lastleaf: halts, and how far everything is from one

| Site | Kind | Cell | Nearest halt | Cells | At a run |
| --- | --- | --- | --- | --- | --- |
| The Season Lock | gate | (27.5, 90) | Lock halt | 6 | 4 s |
| D13 The Sun Rail | dungeon | (27.5, 68.5) | Lock halt | 29 | 19 s |
| D09 The Sunken Terraces | dungeon | (49.5, 47) | Terraces halt | 16 | 10 s |
| D12 The Threshing Hall | dungeon | (92.5, 85) | Combine halt | 10 | 7 s |
| D08 The Granary | dungeon | (128, 42.5) | Granary halt | 10 | 7 s |
| D10 The Rot | dungeon | (142.5, 75.5) | Midden halt | 10 | 7 s |
| D11 The Byre | dungeon | (54.5, 121) | Russetwood halt | 31 | 21 s |
| The Sire | boss | (109, 140) | Yard halt | 41 | 27 s |
| Old Share | boss | (142.5, 128) | Yard halt | 18 | 12 s |

The loop of 7 halts is 307 cells long. The longest walk from any site to a halt is 41 cells (27 s at a run).

### Lastleaf: Cradles and type beds

One Cradle beside every halt; the bed number is lane S's (`systems/cradles.md` section 9).

| Bed | Halt | Cradle's cell | Cells from the halt | Type bed at this halt |
| --- | --- | --- | --- | --- |
| 8 | Lock halt | (32.5, 94.5) | 2.2 |  |
| 9 | Terraces halt | (55.5, 61) | 2.2 | Type bed 3 (Hydra) at (53.5, 61) |
| 10 | Combine halt | (88.5, 80) | 2.2 |  |
| 11 | Granary halt | (122, 49) | 2.2 |  |
| 12 | Midden halt | (136, 73) | 2.2 |  |
| 13 | Russetwood halt | (81.5, 123) | 2.2 | Type bed 5 (Bull; with D11) at (79.5, 123) |
| 14 | Yard halt | (134, 118) | 2.2 |  |

### Lastleaf: beacons, arrival points and death points

| What | Cell | Position (x, y, height) | Faces | Note |
| --- | --- | --- | --- | --- |
| Web beacon and death point: the Lock halt | (31.5, 92.5) | -29,952, -1,280, 1,024 | east | lit on first reaching Lastleaf (QBit 121055); death point of Lastleaf and D08 to D14 (lane S's S-10, ruled in by K-20: world data) |
| Beacon lamp (Lock halt) | (30.5, 93.5) | | | a thing to click |

### Lastleaf: pools with a radius (for lane C's leashes)

| Pool | Middle | Radius | Note |
| --- | --- | --- | --- |
| The paddies | one per paddy step | 2,432 | five pools, one a step; koi are leashed to their own pool |
| Wood pond | (125.5, 123.5) | 1,824 | a pond in the Russetwood where lane C's hydras lie |

### Lastleaf: trees and hedges

| Where | Kind | Count | Model | Note |
| --- | --- | --- | --- | --- |
| The Russetwood | russet maple and beech | 1170 | existing: MM8 autumn maples tree62c and tree63b, the shared autumn leaf atlas | blocks of trees with rides between them; one tree to 3.6 cells (3.3 at 160): the wood takes most of the deck's growth, but x 1.42 would be 1,278 and pass the budget |
| Sunken Terraces dikes | willow | 60 | Firstleaf's willow with the autumn atlas | held at the 160 count for the budget (71 by length) |
| Gold Fields windbreaks | poplar rows | 107 | new: conifer_build.py, narrow | six rows; each row is shade from the Regard. Rows: grow with their length (x 1.19) |
| The Fallow | bare tree | 40 | the maple skeleton without leaf cards | held at the 160 count for the budget (57 by area): bare ground stays bare |
| Byre and Lock Forecourt | orchard tree | 85 | Firstleaf's blossom tree with the autumn atlas and fruit |  |
| The Midden | giant cap | 20 | new: a simple modelled mushroom, 768 to 1,536 tall | held at the 160 count for the budget (28 by area) |
| **Total** | | **1482** | | budget 1500 |

