# Maps for a content mod (Map Studio)

Back to the [modding root](README.md). Map Studio (`openyamm-studio/`, command line `oymap`) builds MM6–MM8 style
indoor maps (BLV) and classic outdoor maps (ODM) from YAML project files. A content mod ships the built map; its
Studio project is the source, in the mod repository's `studio/<project>/`, and the repository's `pack.sh` builds
every project into the mod ([the root](README.md), "The two repositories" and "The flow").

Build the tool once: `openyamm-studio/build.sh` (writes `openyamm-studio/build/oymap`). Below, `O` is that binary
and `A` is `assets_dev`; `M` is the mod repository's absolute path and `ID` the mod's id. Every project file has
a JSON Schema with a description per field: `$O schema rooms` (also `objects`, `wiring`, `project`, `common`,
`plan`, `sketch`, `atmosphere`). The files hold no YAML comments; use `notes:`.

## Read first

- `openyamm-studio/README.md`: "Commands", "A project" (indoor vocabulary), "Outdoor projects (S4)", "Overlay
  projects", "MM9 profiles and extras (S6)" (destructibles, ladders, cinematics, mods).
- `docs/map_studio/REBUILD_PROCEDURE.md`: the working method for dungeons: "Textures for a new dungeon", "Tools",
  "Order of work".
- `docs/map_studio/OUTDOOR_REBUILD_PROCEDURE.md`: outdoor tools and measured rules: town feel, tree spacing, wild
  and town density, entrances that read as entrances, monsters by habitat, guards.
- `docs/map_studio/HANDOFF.md`: background, how the studio was calibrated against shipped maps (internal status;
  skip its merge and pin process).
- `docs/INDOOR_BAKED_LIGHTING.md`, `tools/lighting/baked_outdoors/README.md`: lighting bakes.

The two procedures were written for rebuilding shipped maps into `docs/map_studio/briefs/<key>/L4/`. For a new
map, keep your project in your own folder, skip the steps that compare with an original (`oymap compare`,
`calibration/compare.py`), and keep the rest: validate after every few rooms, render, audit, solve, play.

## Example projects

- `openyamm-studio/examples/gatehouse_cellars/`: the reference indoor project: rooms, openings, doors, a lever
  gate, a keyed door, chests, spawns, lights, an exit.
- `openyamm-studio/examples/shapes_gallery/`: every room shape: L-shaped hall, path corridor, stairs, lift, hinged
  closet, ramp, cave.
- `openyamm-studio/examples/s6_breakwater/`, `s6_loft/`: destructibles, a ladder, water, a sky yard, a night sound,
  an arrival cinematic, a leaning ladder.
- `openyamm-studio/examples/s8b_meadow/`: an open-air BLV with ground weights.
- `openyamm-studio/examples/odm_v2_vale/`: an outdoor ODM project (`project.yml`, `plan.yml`, `sketch.yml`): rim,
  heights, water, roads, a town.
- `docs/map_studio/briefs/mm7_7d06/L4/`: a complete dungeon (Temple of the Moon) with `playtest.yml` and
  `NOTES.md`.
- `examples/mods/bloodmoon_isle/studio/isle/`, `studio/house/`: the example mod's outdoor map and dungeon, each
  with a README on how it was made, a `playtest.yml` and (the dungeon) its `lighting.json`.

`openyamm-studio/examples/goblinwatch_vault/`, `new_sorpigal_wells/`, `s6_overlay_goblinwatch/` and
`s8a_isle_extras/` are **overlay** projects: they change a shipped map and pack only as format 1. A content mod
cannot carry them; use named additions (below).

## A new indoor map (BLV)

1. Pick a map number in your mod's range (`idRanges.maps`; `$O mod ids $M/mods/$ID maps` adds one), then create
   the project. The number skips the maps the mods in `--mods` already pack and the projects you name, so name every
   project of the mod not packed yet:

   ```sh
   $O mod map-number --world mm7 --assets $A --mods $M/mods --mod $ID $M/studio/*
   $O new <project> --id <stem> --name "<Map name>" --world mm7 --stats-id <number>
   ```

   Give `project.yml` a `map_stats` block (`id`, `encounter_chance`, `treasure_level`, ...), `neighbours` for its
   exits (`to: <map>`, `arrival: [x, y, z]`, `direction`) and `items` for keys. The packer turns `map_stats` into the
   mod's row.
2. Write `rooms.yml`, `objects.yml`, `wiring.yml`. Copy forms from `gatehouse_cellars` and `shapes_gallery`.
3. Check after every few rooms:

   ```sh
   $O fmt <project>
   $O validate <project> --assets $A
   $O render <project> --assets $A --out output/<stem>/plan.png --view plan
   $O render <project> --assets $A --out output/<stem>/iso.png --view iso
   $O audit <project> --assets $A --reach
   $O solve <project> --assets $A
   $O things <project> --assets $A
   ```

   `audit --reach` lists unreached sectors; `solve` lists the order the map opens and what each step needs. Look at
   the renders yourself. A project that names the mod's own records (its monsters, sounds, NPCs, items) reads them
   from the mount where `oymap mod stage` (or the mod repository's `pack.sh`) put them: add `--mount <mount>` to each
   of these commands (`$M/output/mount` in a mod repository).
4. Textures: one family per area, taken from one shipped dungeon whose purpose fits. Find a family and check every
   texture's source:

   ```sh
   python3 openyamm-studio/calibration/texture_use.py --rebuild-index    # once per checkout: the index is not in git
   python3 openyamm-studio/calibration/texture_use.py <texture>
   python3 openyamm-studio/calibration/texture_use.py --map mm8/d06.blv
   python3 openyamm-studio/calibration/texture_use.py --project <project>
   $O assets <word> --assets $A --world mm7 --mount $M/output/mount --kind texture
   ```

   Rules: `REBUILD_PROCEDURE.md`, "Textures for a new dungeon". For a [new face texture](TEXTURES_AND_PROPS.md#new-face-textures),
   put one x4 PNG in `$M/mods/$ID/assets/textures_x4/` before running `pack.sh`. Use the stem in the map.
5. Decorations, monsters, items and sounds by name: `$O assets <word> --assets $A --world mm7 --kind
   decoration|monster|item|sound`. For wiring `lua`, check `$O event-functions --mod --reference`
   and the [map load, timer, actor and chest calls](LUA.md#stock-event-functions-in-a-mod). In a mod's map, that `lua` runs in the mod's environment, so the mod Lua API (`mod.ref`,
   `mod.get`, `evt.AskQuestion`, `PlayerBit`) works there, and so does a function the mod's global `scripts:` or
   those bound to the map define: `oymap audit` with the `--mount` that `oymap mod stage` wrote (its
   `staged_mods.yml` names the staged mods), or of a map given by its path in the mod's `maps/`, runs them in the
   game's order and environment.

## A new outdoor map (ODM)

Pick a map number as for an indoor map, then create the project: level land with the party's start in the middle.

```sh
$O new <project> --id <stem> --name "<Map name>" --world mm7 --stats-id <number> --kind outdoor
```

The example mod's `examples/mods/bloodmoon_isle/studio/isle/` and `openyamm-studio/examples/odm_v2_vale/` are
finished outdoor maps to learn the words from; do not start from a copy of the isle: it names the example's own
monsters, its dungeon and its house, which your mod does not have. The sketch is in terrain cells (`sketch.yml` `map_cells`; x east, y south). Its words (heights, water, ground, roads,
districts and plots, structures, actors, events, trigger volumes) are listed in `openyamm-studio/README.md`, "Outdoor projects
(S4)", and in `$O schema sketch`.

```sh
$O fmt <project>
$O validate <project> --assets $A
$O render-sketch <project> --out output/<stem>/sketch.png
$O build <project> --assets $A --out output/<stem>/build
$O render <project> --assets $A --out output/<stem>/built.png
```

Apply the measured rules in `OUTDOOR_REBUILD_PROCEDURE.md` (tree spacing, densities, roads and rivers that run to the
map edge, entrances, guards) and judge the result in the game against a shipped town of the same world.

### Minimap

The HUD's map disc and the map screen draw an outdoor map's minimap picture: north up, the whole terrain from edge to
edge (1024 x 1024, like the game's). Without one the disc stays dark. Map Studio makes it for you:

- **Drawn by the build** (the default): `oymap build` writes `<stem>.png` beside the map, a plan of the built terrain
  coloured by its ground (grass, sand, dirt, roads, snow, lava, rock), shaded by slope, with the tops of its models and
  its water. Look at it once (`output/<stem>/build/<stem>.png`).
- **Your own picture**: `project.yml` `minimap: art/isle_map.png` (a PNG in the project's folder, same frame); the
  build copies it as `<stem>.png`.
- **Another picture by name**: `minimap: <name>` (no `.png`) writes `minimap_texture: <name>` into the scene; the
  picture is an icon of the game for an installed map; on a mod's new map it must be one of the mod's own,
  `<mod>_<name>`, or the map does not load ("minimap_texture ... is no icon name of the mod").

`oymap install` copies `<stem>.png` into the world's `icons_x2/`. `oymap mod pack` (and so the mod repository's
`pack.sh`) packs it as one of the mod's icons, `assets/icons_x2/<mod>_<stem>.png`: a mod's icons are named for the mod,
and the game refuses a mod that ships another name, such as `assets/icons_x2/<stem>.png`. The game looks for
`<mod>_<stem>` for a mod's new outdoor map whose scene names no other picture. `oymap mod check` refuses a mis-named
icon or `minimap_texture`, as the game does, and warns when a new outdoor map of the mod has no minimap.

### The edge of an outdoor map

The party walks a square around the map's middle and stops at its edge: 23143 map units on every side of a classic
128-cell terrain (23143 x side / 128 on a larger one), just inside the rim, as on the game's maps. That is the default;
a project changes it, or makes an edge lead to another of the mod's outdoor maps:

```yaml
# project.yml
bounds: [-20000, 20000, -18000, 23143]      # [min_x, max_x, min_y, max_y], map units, x east, y north
neighbours:
  - {id: north_shore, kind: edge, side: north, to: bloodmoonreef, days: 1, arrival: [0, -20000, 0], direction: 90}
```

`oymap mod pack` writes the map's row of the `map_navigation` table into `tables/map_navigation.yml` (and declares it
in a `mod.yml` it writes; a kept `mod.yml` gets a warning with the line to add, `{table: map_navigation, append:
tables/map_navigation.yml}`): the square, and for each edge the map, the days the walk takes, the heading on arrival
(`direction`, degrees, 0 east, 90 north) and the arrival point (`arrival: [x, y, z]`; without one the party arrives at
that map's start). An edge that is not `one_way: true` gives the other map the way back on the opposite side. An edge
leads only to another of the mod's own new outdoor maps: to reach a shipped map use an entrance, a boat
(`transport_locations`) or a script's `evt.MoveToMap` ([LUA.md](LUA.md)), and the pack names an edge it leaves out.
A row is written when the project sets `bounds`, its terrain is larger than classic, or it has such an edge.

For classic bounds you can also [append or patch `outdoor_travels`](TABLES.md#choosing-a-table). That
table sets the bounds and all four edges together. Avoid defining the same map in both tables.
For dungeon and outdoor building faces see [new face textures](TEXTURES_AND_PROPS.md#new-face-textures).

### Cliffs, cuts and waterfalls

These three sketch words make sheer land. Each has its own use:

- **Cliff** (`heights.cliffs: [{line, drop, down}]`): a break between two heights of land along a line, one node
  wide: the land on the `down` side is `drop` lower. Use it for a scarp between a plateau and the plain, a sea cliff,
  the edge of a terrace. The party goes round it or down it (it slides), never up it.
- **Cut** (`heights.cuts: [{polygon, floor, open, slope, ramps}]`): land sunk to `floor` inside an outline whose
  nodes keep the land's height as walls. A cut is meant to be walked into: give it an `open` edge (edge `i` runs from
  point `i` to the next; beyond it the land runs down to the floor over `slope` cells) or a ramp. Use it for a
  quarry, a sunken road, a dry moat with a way down, a slot through a hill.
- **Waterfall** (`structures: [{kind: waterfall, line, top, foot, ...}]`): a stream's sheet off a lip, and its foot
  water. The build cuts the land in front of the sheet down to `foot`, so put the foot where water or open land
  already lies at that height: a lake or the river running on (its pool), or a plain level with it. The cliff it
  falls down is a separate `cliffs` line.

The land is drawn as two triangles a cell. A triangle that rises more than 512 from its lowest to its highest corner
is too steep for the party to step onto from level ground: it slides down one, and the game does not let it walk up.
So a hollow ringed by steeper sides is a trap. The build warns of three kinds (warnings, not errors):

- `<structure>: the waterfall <id> leaves a pit at its foot: the land cut in front of the sheet (down to <foot>)
  rises more than 512 a cell on every side, ...`: the foot lies under the land round it with no water there. Lay the
  foot in its pool (a lake or the river at `foot`), raise `foot` to the land, or bring the land round it down.
- ``heights.cuts[<i>]: no edge of the cut is `open` and its walls stand at least <n> over its floor ...``: a closed
  cut deeper than 512 (a crater, a moat with no way down). Open an edge, add a ramp, or raise its floor.
- `land: a pit the party walks or falls into and cannot walk out of: <n> cells round cell [x, y], its floor at <z>,
  ...`: from the party's start over the whole terrain, land the party reaches and cannot walk back from, by the
  game's slope rules. The check reads the terrain only: stairs, a ramp model or a bridge out of the hollow do not
  count, so answer a warning there by looking at the place.

`$O audit <project> --assets $A --dressing` (the finishing pass, [MAP_FINISHING.md](MAP_FINISHING.md)) also judges
each outdoor model's footprint against the land (`finish.footprint`), its corners and edges, not only its middle: its
base more than 192 under the ground (deeper than a building's `foundation` reaches: the foot of its walls is buried)
or an edge of its base more than 32 over the ground (a gap shows under it). Level the ground under it, move it to
flatter land or turn it along the slope.

## Music, placed sounds and loading pictures

- **Music.** `map_stats: {music: <number>}` in `project.yml` names the map's track: a track of the game, or one of
  the mod's own `music` table (100000 up, `assets/music/<mod>_<name>.mp3`): [AUDIO.md](AUDIO.md#music).
- **Placed sounds.** `sounds:` in `objects.yml` (indoors, per room) or `sketch.yml` (outdoors) loop or repeat a clip
  at a point; a clip of the game or the mod's own (`sounds` table), the latter found through the staged mount:
  [AUDIO.md](AUDIO.md#placed-sounds-on-the-mods-own-maps-map-studio).
- **Loading pictures.** Without any, entering the map shows its continent's loading pages, as the game's maps do. A
  mod gives its own new maps pictures of their own with a `loading_pictures` table (`{table: loading_pictures, append:
  tables/loading_pictures.yml}` in `mod.yml`):

  ```yaml
  - {map: bloodmoonisle.odm, picture: bloodmoon_isle_loading}
  - {map: bloodmoonisle.odm, picture: bloodmoon_isle_loading_night}   # several: one at random each time
  ```

  The picture is a mod icon by name: `assets/icons_x2/<mod>_<name>.png`, 4:3 like the game's pages (1920×1440 is
  what MM7's restored pages are; it is drawn over the whole window, letterboxed), and `tools/cook_mod.py` cooks it
  for both profiles (`<name>.oytex` beside it and in the Android overlay, [Cooking](TEXTURES_AND_PROPS.md#cooking)).
  The map is one of the mod's own new maps (a shipped map keeps its pages), at most 8 pictures a map, and no icon of
  the game or another mod has the name. The loading bar fills the game's default slot over the picture: x 173–472,
  y 459–473 of 640×480 (x 519–1416, y 1377–1419 at 1920×1440), so keep that strip plain (the example frames its
  picture with a dark band and a slot there: `examples/mods/bloodmoon_isle/source/make_loading.py`). `oymap mod
  check` and the game refuse a row that breaks a rule.

## Where a defeated party wakes

Without a rule of its own, a party defeated on a mod's map wakes on the death map of the map's continent (New Sorpigal,
Harmondale, ...). `defeats` in `mod.yml` (`api: "1.3"`, after v3.30) gives the mod's own new maps another place, by QBits
if wanted, and another movie:

```yaml
defeats:
  # Once the town has fallen (and is not retaken): the camp, with the mod's own movie.
  - maps: [exiles_town.odm, exiles_castle.blv]
    wake: {map: exiles_camp.odm, at: [1200, -3400, 96], facing: 90}
    video: assets/videos/exiles_fall.ogv
    qbits: [150010]
    not_qbits: [150011]
  # Any other defeat on a map of the mod: the town, with the movie its continent shows.
  - wake: {map: exiles_town.odm, at: [512, 2048, 160]}
```

- The rules are read in order; the first that lists the map and whose QBits hold wins (every one of `qbits` set, every
  one of `not_qbits` clear; any QBit may be asked, 1 to 16 in each list). So the general rule goes last. When none
  holds, the continent's death map stays. At most 64 rules.
- `maps`: the mod's own new maps; left out, all of them. A shipped map keeps its own death map.
- `wake`: a map of the mod, of a mod it requires or of the game. Indoors the point lies on a floor of a sector; `facing`
  is in degrees, 0 = east, counter-clockwise.
- `video`: a movie of the mod (`assets/videos/<name>.ogv`, the limits of an
  [ending's movie](OPTIONS_AND_ENDINGS.md#ending-presentation)), a cutscene of the game by its name (`7losegame`), or
  `none`. Left out, the movie the defeat would show without the rule.
- What a defeat costs stays the game's and the ruleset's. A party under Guardian Angel still wakes at its last temple.

`oymap mod check` and the game refuse a wake map or cutscene that does not exist; the game also checks the point. Test
it with the scenario step `party_defeat: {knock_out: true, expect_map: ..., expect_movie: ...}`
(`tests/scenarios/mods/content_defeat.yml`).

## Play and test

Install the build into a mount folder and play the project's `playtest.yml` headless (form:
`gatehouse_cellars/playtest.yml`, `examples/mods/bloodmoon_isle/studio/house/playtest.yml`). From the core's folder;
the game's paths are absolute (`$PWD/...`): with `--user-data` it enters that folder before it opens a relative one.

```sh
$O mod stage <mod folder> --assets $A --mount output/<stem>/mount    # the mod's own records, before the build
$O build <project> --assets $A --mount output/<stem>/mount --out output/<stem>/build
$O install <project> --build output/<stem>/build --mount output/<stem>/mount --assets $A
$O audit <stem>.blv --world mm7 --assets $A --mount output/<stem>/mount --strict --reach --solve --dressing
./build/game/openyamm --user-data $PWD/output/<stem>/run --asset-root $PWD/$A --world mm7 \
    --extra-mount $PWD/output/<stem>/mount --headless-run-scenario <absolute project path>/playtest.yml \
    --scenario-no-color
```

The mount holds the map and a copy of the development `map_stats.txt` with your row; it is for testing only. The
mod itself carries the row (`tables/maps.yml`). `pack.sh` leaves the same mount in the mod repository's
`output/mount`. Finish every map with the audits, checklists and player pass of [MAP_FINISHING.md](MAP_FINISHING.md),
then test the mod as a mod ([the root](README.md), "The flow", steps 9 and 10).

To walk it in a window until you close it: `./tools/run_game.sh --isolated <name> --world mm7 --map <stem>.blv
--extra-mount $PWD/output/<stem>/mount --visible --seconds 0 --set video.vsync=true` (without `--seconds 0` the run
ends after 15 seconds; [Game runs](../agents/GAME_RUNS.md)).

## Lighting

A map plays without a bake; a bake makes it look finished. The game reads a new map's bake from the mod's `maps/`,
beside the map: `<stem>.lighting` for an indoor or outdoor map, and for an outdoor map its `<stem>.lamps` (the
decoration lights summed into the bake) and `<stem>.landshade` (shade of faces an event hides) when the bake made
them. The packer never bakes. Keep each accepted bake as a source beside its project, in `<project>/bake/`, with its
recipe `<stem>.bake.json` (a bake records the recipe's hash, and `.json` cannot ship in a mod), and let `pack.sh`
copy it into `maps/`. The example does both: `examples/mods/bloodmoon_isle/bake.sh isle|house` and its `pack.sh`.

The generated `bake.sh` includes the mod’s x4 PNG masters and desktop cooks in its private asset root.
If your script predates this step, add the copy below after staging `assets_dev`. Set `mod` to the
folder containing `mod.yml`.

```sh
stage=$(mktemp -d "$PWD/output/<stem>-bake.XXXXXX")
ln -s "$PWD/assets_source" "$stage/assets_source"
cp -al assets_dev "$stage/assets"
if [[ -d "$mod/assets/textures_x4" ]]; then
    cp -al "$mod/assets/textures_x4" "$stage/assets/engine/"
fi
$O install <project> --build output/<stem>/build --root "$stage/assets"
# indoor (BLV)
blender --background --factory-startup --python-exit-code 1 --python tools/lighting/bake_indoor.py -- \
    --assets "$stage/assets" --profile <project>/lighting.json --output "$stage/bake"
# outdoor (ODM), then its lamps from the bake as installed
blender --background --factory-startup --python-exit-code 1 --python tools/lighting/bake_outdoor.py -- \
    --assets "$stage/assets" --profile <project>/lighting.json --output "$stage/bake"
cp "$stage/bake/<stem>.lighting" "$stage/bake/<stem>.bake.json" "$stage/assets/worlds/<world>/maps/"
python3 tools/lighting/bake_lamps.py --installed "$stage/assets/worlds/<world>/maps/<stem>.lighting" \
    --assets "$stage/assets" --output "$stage/bake"
mkdir -p <project>/bake
cp "$stage/bake/<stem>".{lighting,bake.json} <project>/bake/    # and <stem>.lamps, <stem>.landshade if written
```

- Indoor profile: copy `examples/mods/bloodmoon_isle/studio/house/lighting.json` (world, map, texel size, samples,
  bounces, light size, ambient, emitters by texture). Every field: `docs/INDOOR_BAKED_LIGHTING.md`, "Bake".
- Outdoor profile: copy `examples/mods/bloodmoon_isle/studio/isle/lighting.json` (from
  `tools/lighting/baked_outdoors/profiles/mm6_oute3.yml`) and set `world` and `map`. `azimuth` (degrees from east
  towards north) and `elevation` place the sun, which stays where the bake put it all day (the game fades it at dusk
  and night). Pick it for the map's look: the isle's west-north-west sun at 35 degrees (azimuth 150) lights the
  shrine's north door and the west slopes, and throws long shadows east, a late-day light for its red sky; shipped
  maps mostly use 315/45. `sun_energy` and `sky_energy` set the balance (a lower sun lights flat ground less: the
  isle raised `sun_energy` from 2.6 to 3.0). The sky theme tints the light in play. `decoration_shadows: true` bakes
  the shadows of trees, rocks and other static decorations into the ground. `--samples 16` makes a draft. Rules and
  checks: `tools/lighting/baked_outdoors/README.md`.
- A bake takes seconds to minutes (the isle: under a minute at 64 samples on 16 threads). It needs Blender with
  Cycles, the `assets_source` link beside the root (original textures), and the game built (the baker asks it for
  the decoration placements and lights). `oymap install --root` refuses a stage root named `assets_dev`.
- The `cp -al` root shares files with `assets_dev` by hard link: never edit a file there in place.
- Check before every release, and after every pack: `python3 tools/lighting/mod_bakes.py --mod <mod>
  <project>/bake/<stem>.lighting ...` compares each bake's recorded source hashes with the mod's packed map and scene,
  its recipe, the mod’s PNG masters and the game’s textures, sprites and models. It copies a fresh bake into
  `maps/`, takes a stale or missing one out of `maps/` (an outdoor bake of other geometry would stop the map from loading; an indoor one is
  ignored), names every changed source and exits 1. A map edit, a moved decoration or a game update that changes a
  texture the map uses makes the bake stale: bake again.

## Adding to a shipped map

A content mod never ships a changed copy of a shipped map. It adds named things to a shipped outdoor or indoor map
with an operations file, `maps/<stem>.yml`, declared in `mod.yml` as `{world, file: <stem>.odm, kind: overlay,
operations: maps/<stem>.yml}` (or `<stem>.blv`). The grammar is the comment at the top of
`game/content/ContentModMapAdditions.h`:

```yaml
- id: cellar_door              # your key, unique per map
  add: entrance                # decoration | entrance | actor | chest | item | spawn | ambient_sound
  decoration: dec04            # decoration_data.txt internal name
  at: [9000, -3176, 32]        # absolute map units; [x, y] outdoors stands on the ground
  facing: 90                   # degrees, 0 = east, counter-clockwise
  hint: "Enter the cellar"     # what the cursor reads
  to: {map: mystem.blv, at: [0, 0, 1], facing: 180}
- id: guard
  add: actor
  monster: Goblin A            # monster_data.txt Picture column
  at: [9300, -3176, 32]
- id: sea_chest
  add: chest
  decoration: bag01            # what the chest looks like
  at: [8900, -3700]
  hint: "Sea Chest"            # "Chest" if none
  items: [101, 222]            # items.txt numbers (the mod's own items too)
  level: 2                     # optional: random items of this treasure level (1-6), rolled when first opened
  random_slots: 1              # with level: how many random slots
  trapped: true                # optional
- id: beached_sword
  add: item                    # lies on the ground until taken, once
  item: 2
  at: [8800, -3500]
- id: raiders
  add: spawn
  monster: Goblin              # a family (Goblin A, B and C) or one picture
  at: [9400, -3600]
  count: 3                     # 1-16, round `at`
  radius: 128                  # default 256
  on_killed: {set_qbits: [142101]}   # when the party kills the last of them (QBits of the mod's range)
- id: surf
  add: ambient_sound           # a placed sound (AUDIO.md): no decoration, no hint
  sound: lt waves loop         # the game's clip or the mod's own (its sounds table)
  at: [9000, -3400]            # outdoors 64 over the ground
  radius: 2400                 # 64-16384; inner_radius, volume, loop, wait, day_only or night_only optional
```

- Up to 256 additions per mod per map. Entrances, chests and kill hooks get map events 62000–64899, in mod order;
  the game writes their handlers, and an entrance's or a chest's hint goes into the mod's translation template.
  Every name, item, monster, point and target is checked before play; a bad one refuses the mod with its reason.
  `oymap mod check` names an item that does not exist here and in a new map's scene (carried, on the floor, in a
  chest). The game loads such a new map without the item and says so in its log.
- An addition to an indoor map gives z, and its point (each of a spawn's) must lie in a sector of the map, on or
  over a floor. An entrance into an indoor map must arrive at a point in a sector; one onto an outdoor map within its
  terrain (x and y from -22528 to 22528).
- Find positions and heights on the shipped map: `$O export assets_dev/worlds/<world>/maps/<map>.odm --pretty --out
  x.json` (heights, models, decorations, spawns) and
  `$O render assets_dev/worlds/<world>/maps/<map>.odm --assets $A --out x.png`.
  Check the spot in the game: a scenario `press_interact` with a `pose` next to it, as the example below does.
- What a shipped thing does when the player uses it can change:
  [Replacing an event](LUA.md#replacing-an-event-of-a-shipped-map).
- Not yet: moving or removing a shipped thing, and anchors relative to a shipped object (no package).

Examples: `tests/scenarios/mods/fixtures/content_map_additions/fc_ferry/maps/out09.yml` and its scenario
`tests/scenarios/mods/content_map_additions.yml`; chests, items and spawns on Evenmorn Island and in the Temple of the
Moon: `tests/scenarios/mods/fixtures/content_map_operations/fq_ops/maps/` and
`tests/scenarios/mods/content_map_operations.yml`.
