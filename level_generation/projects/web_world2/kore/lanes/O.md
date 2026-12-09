# Lane O: outdoor maps (`kr_p1.odm`, `kr_firstleaf.odm`, `kr_lastleaf.odm`)

Written 2026-12-04 from the baseline and brought in line with `PLAN.md`; nothing is built yet. The long tables
(every site by wave, who makes what you place, placement as sketch entries, review cameras, the `built.json`
schema) are in [O_INVENTORY.md](O_INVENTORY.md). Paths without a folder are under
`level_generation/projects/web_world2/kore/`. "Rule n" and "item n" are `PLAN.md` section 5 and section 10.

## 1. Mission

You build Kore's three outdoor maps in Map Studio from generator scripts: slice 0's proof field, Firstleaf (its
west third first, then the rest) and Lastleaf. Each map goes from the baseline's YAML to an installed, baked and
measured map that passes its walk and lane W's route inside the vegetation budget. Its look is judged side by side
with the concept paintings, not by fit numbers.

## 2. Read first

1. `AGENTS.md` and `CLAUDE.md` at the repository root; `PLAN.md` sections 5, 7, 8 and 10.
2. In `baseline/world/`: `outdoor.md` and `outdoor.yml` (the source of every cell, height and count),
   `SLICE_0.md`, `breakables.yml` (`rules`, maps `first` and `last`), `environment.yml`, `ENGINE_WORK.md` (W-1,
   W-2, W-3, W-4, W-9), `CHANGES.md`.
3. In `baseline/combat/`: `placement.yml` (`rules`, `party_near`, `slice0`, `sweeps`, the two decks),
   `placement.md` section 1, `AMBUSH_TABLE.md` (F-1 to F-4, L-1 to L-4, "Rules common to all"). Then
   `baseline/systems/cradles.md` section 9 and rulings K-2, K-7, K-15, K-17, K-18, K-30 in `DECISIONS.md`.
4. `openyamm-studio/README.md` from "Outdoor projects (S4)" to "A larger map: ODM v2";
   `devdocs/map_studio/OUTDOOR_REBUILD_PROCEDURE.md` ("Tree spacing", "Dungeon entrances that read as entrances").
5. Hesper, the precedent, in `level_generation/projects/hesper_hive/`: `maps/vharakesh/gen.py` and the files it
   writes, `maps/kreegfall/tools/`, `maps/bake.py`, `build.py` (`install_map`), `lanes/K9.md`, `lanes/V-O.md`,
   `lanes/K8.md`, `CALIBRATION.md`.
6. `tools/lighting/baked_outdoors/README.md` (land-shade states, lamps, stale bakes); in
   `level_generation/terrain/`: `MEADOW.md`, `GRASS_LOD.md`, `materials/README.md` ("Adding a map or world");
   `devdocs/MIST.md`, `level_generation/lighting/WEATHER_PLAN.md`, `tools/RUN_GAME.md`, `tools/PERF_PROFILING.md`,
   `devdocs/SAVED_MAP_STATE_IDENTITY.md`.

## 3. What you own, and what you never touch

You own:

- `maps/p1/`, `maps/firstleaf/`, `maps/lastleaf/` (the map's key is the folder's name): in each, `gen.py` is the
  source of `project.yml`, `plan.yml`, `sketch.yml`, `atmosphere.yml`, `heights.json` and `built.json`. One file
  there is lane P's: `landmarks_p.py`, the hook your `gen.py` calls to swap shells for models.
- `maps/deck.py` (shared generator code), `maps/deck_tools/` (`materials.py`, `minimap.py`, `tour.py`, `sheet.py`,
  `gen_playtests.py`, `bake.py`, each taking a key) and `maps/cycle.sh`. None exists: Hesper's are Hesper-only
  (paths, `hh_` names, its own slots), so you write Kore's from them in wave 0.
- In the baseline: `baseline/world/outdoor.yml` and the decks' entries (`first`, `last`) in `breakables.yml` and
  `environment.yml`. A site that cannot stand where it is drawn, or a fallback a proof takes, is changed there,
  with the reason in your state file; then run `python3 baseline/world/tools/build_docs.py` and ask lane W to run
  `derive.py`.
- What `build.py --maps` installs for your maps in `assets_dev/worlds/kore/` (the stem is the file name without
  `.odm`): `maps/<stem>.odm`, `.scene.yml`, `.studio.yml`, `.lighting`, `.bake.json`, `.lamps`, `.landshade`;
  `events/maps/<stem>.lua`; `terrain_materials/<stem>.yml` and its two weight images;
  `terrain_decorations/<stem>.yml` and its density mask; `icons_x2/<stem>.png`, the minimap.
- `output/kore/O/` (logs, captures, a stage), `output/kore/review/O/` (sheets) and `lanes/O_STATE.md`.

You never touch: any other baseline file (ask its owner, rule 17); Kore's world files (`world.yml`, `weather.yml`,
`sky.yml`, tables, `kore_*.lua`); models, textures and monster rows; Studio and engine source; indoor maps.

## 4. What you get from other lanes, and what they wait for from you

| From | What | Until it lands |
| --- | --- | --- |
| E | W-1, the held hour (first thing in wave 0) | P10 waits; captures set the hour with a tour shot's `time` |
| E | Wave 0: `dormant`, `patrol` and a height over the ground on outdoor sketch `actors` (item 6) | `O_INVENTORY.md` E |
| E | W-9, before wave 2: `destructible` on a sketch structure, outdoor trigger volumes with an event, the bake reading destructibles | Lane C's stand-in rows (wave 1 only: 18 panes and the ice block); a 1 s timer for triggers |
| W | `build.py`; `world/NAMES.md`; `world/handoff/<stem>.yml` before each map's wave: the map row (9302, 9303, and 9306 for `kr_p1.odm`; `outdoor_bounds: 34048` on the 180 grid of K-33, spawn slots), its groups with rows and modes, your block of group numbers, chest and canister contents, the Lua call each event makes; the maps' entries in `weather.yml` and `sky.yml`, written from `outdoor.yml`; the route scenario | An event that only says its title |
| T | Terrain materials (you choose each deck's eight ground layers from them, item 12), the plant atlas and its families, sky presets, flake looks, wall and hedge textures, the calibration targets and `look_metrics.py` | Lane T's placeholders of the same names; P11 waits for the sky |
| P | Every decoration row and GLB you place; `landmarks_p.py` | `O_INVENTORY.md` D |
| C | Bodies on lane W's rows; slice 0's stand-in rows (`kr_standins`) | A row wears lane C's stand-in body; you place rows, never models |
| D | Each dungeon door's size and the arrival inside it, in that map's `built.json` | The baseline's door; the dungeon's start |
| L | Sound names for scene emitters (the fall, Midden steam, the shears of F-2) | No emitter |

`gen.py` looks every name up in the installed package. What is missing is built as its stand-in and printed, so
delivered art appears at the next run without an edit.

| For | What you deliver |
| --- | --- |
| W, C | `maps/<key>/built.json` after every install: what the map really contains. Its schema is yours, for every map, lane D's too (`O_INVENTORY.md` G). Map hooks as events titled `hook:<name>` |
| D | One named arrival per door of `outdoor.yml` (`entrance:lift`, `entrance:d04`, ...) in `built.json`, and the deck installed before a dungeon's exit is built against it |
| P | `heights.json`, the built `sketch.yml` and the ground preview of each deck, for `tools/mini_deck.py`; each landmark shell's id, cell, footprint and door. A shell is a plain Studio structure of a landmark's size that lane P's model replaces under the same id |
| T | The captures of every look round |
| Orchestrator | The six outdoor proofs P9 to P14, each passed or on its written fallback |

## 5. Work, wave by wave

Logs and captures go to `output/kore/O/<key>/`. A task is done when its check is linked in your state file. The
walk is `maps/<key>/walk.yml`, written by `gen_playtests.py`: the party goes from the arrival to every door and
site, and into every wall. A station is a fixed place and direction where the frame is measured.

**Wave 0: tools and `kr_p1.odm`** (`SLICE_0.md`, map 2; `O_INVENTORY.md` A). The map is built once lane P's pieces
and lane E's first binaries are in.

| Task | Done when |
| --- | --- |
| Write `deck.py` (hull wall, terrace, hedges, tree stands, sites, fault tags, the placement reader), `maps/p1/gen.py`, `deck_tools/` and `cycle.sh`; agree with lane W how `build.py --maps` calls your tools. Firstleaf reuses all of it | `oymap validate` is clean; `oymap render-sketch` shows the five parts |
| Install `kr_p1.odm` with its bake (lamp due east, 40 degrees) | The windowed load is clean; the walk stops at the wall |
| Run P9 to P14 (P14: the 180 grid itself, K-33; no deck work of wave 1 before it passes), and one check of your own: does a decoration the size of the First Tree's crown draw from 60 cells away? | Each has a log and captures; a fallback taken is written into `outdoor.yml` before wave 1 |
| Choose each deck's eight ground layers and the two land sets that carry plants (section 6, "Ground and plants") | In your state file, and in its Requests for lane T |

While you wait for W-1, the package or art: write Firstleaf's land, water and walls.

**Wave 1: Firstleaf's west third** (`outdoor.yml` `maps.first`; `O_INVENTORY.md` B, second column).

| Task | Done when |
| --- | --- |
| The whole deck's land, water, four walls, terrace, monorail and landmark shells: the first sight from the terrace is the whole valley | `oymap audit --reach` reaches every site; the walk is stopped by all four walls |
| Dress the west third: the zones Arrival Terrace, West Lawns, Nursery Rows and The Fall, with 2 halts, 2 Cradles, type bed 1, 2 banks, two doors, F-1 and F-3, 19 stand-in rows and 14 placement groups. East of them nothing is placed | `gen.py`'s placement asserts pass; `built.json` is published |
| Air: mist, `view_distance` 2.4; check the held 08:30, the sky and the petals; try rain beside petals (W-4) | Captures from the terrace |
| Ground, plants, bake, lamps, minimap | The cycle ends clean |
| Measure on the terrace looking east and on the West Lawns | 1.2 ms, or the fallback taken in wave 0 |
| Look rounds against `f01_terrace` and `f03_the_fall` | The orchestrator accepts the sheet |
| Lane W's route | It passes to the Pale Lady and home (gate G1) |

**Wave 2: the rest of Firstleaf** (`O_INVENTORY.md` B, third column). The eight other zones; 5 halts, 5 Cradles,
type beds 2 and 4; D05, D06, the Season Lock, the sealed Aviary; 8 banks, 8 hung hives; F-2 and F-4. With W-9
in, all 38 structures become destructibles, the 19 stand-in rows go, and the deck is baked again. Measure every
station; rounds against `f02` and `f04` to `f07`. Done at G2: seven halts, seven Cradles and three type beds work
in lane W's route, and no row stands in for a structure. While you wait: Lastleaf's land and walls.

**Wave 3: Lastleaf** (`outdoor.yml` `maps.last`; `O_INVENTORY.md` C). The whole deck in one wave, the lamp due
west at 30 degrees: 8 zones, 7 halts and Cradles, type beds 3 and 5, 26 rows that stay, 23 destructibles, L-1 to
L-4, six Tiller lanes, the Regard's 14 shade discs, 1,482 trees (1,247 if the Russetwood was thinned). A
destructible that casts a shadow is a land-shade state and at most four may overlap: space the six crust plates so
that no more do (item 21). Measure on a Russetwood ride, in the swath and from the Lock Forecourt looking east.
Rounds against `l01` to `l07`. Done at G3.

**Wave 4: the turned year.** No new geometry, no second bake (W-2). With QBit 121060 set and each deck reloaded,
the hold is released, sky theme and weather change, and the baked sun fades at dusk: capture both decks against
`s04` to `s06`. Done at G4: both decks load in their after-ending state from a save. Give lane P the final
`heights.json` for the miniatures.

**Wave 5.** Re-place what lane W's balance moves, then install and bake again. If D07 and D11 are built, open
their sealed exteriors and type beds 4 and 5. Final measurement, walk, route and stale-bake check on both decks.

## 6. How

**From YAML to an installed map.** `maps/cycle.sh <key>` runs steps 1 to 5 and stops at the first failure.
`oymap` and `<game>` are `output/kore/bin/oymap` and `output/kore/bin/openyamm` (rule 6).

1. `python3 maps/<key>/gen.py`. It reads `outdoor.yml`, `breakables.yml`, the groups' cells of `placement.yml`
   and `world/handoff/<stem>.yml`, and never retypes a cell. The land is computed node by node (one
   `heights.nodes` block of 180 by 180, as Vharakesh's `land()` does at 160), with `terrain: {side: 180}` (K-33): the
   valley, the walls on cells 27.5 and 152.5, land at 6,144 behind them to the grid's edge, all water shallow
   (K-18).
2. `oymap fmt maps/<key>`, then `oymap validate maps/<key> --assets assets_dev`.
3. To try a risky change first, stage it: `cp -al assets_dev output/kore/O/stage_root` (hard links: replace a
   file with a real copy before a step writes it), then build, install with `--root`, bake and walk there.
4. Install, holding the map's lock: `flock output/kore/locks/<stem>.lock python3 build.py --maps <key>`. It is the
   only way into the package (rule 11, item 1), and one run does all of this: `oymap build` (twice when events
   name cogs the first build wrote to `ids.lock.yml`), `oymap install`, `deck_tools/materials.py` (weights from
   `tools/terrain_materials.py`, the painted layers, the plants file and its mask of one pixel a cell),
   `deck_tools/bake.py`, `minimap.py` and last `gen.py --built` (`built.json`, `O_INVENTORY.md` G).
5. The windowed load of rule 11 and the walk (`tools/heavy.sh 6 <game> --asset-root assets_dev --user-data <dir>
   --headless-run-scenario <absolute path of walk.yml>`), with Kore mounted (rule 9).
6. By hand after it: the capture tour and sheet, the measurement, the state file.

**The bake.** `bake.py` is Hesper's recipe: `tools/lighting/bake_outdoor.py` under Blender with
`--python-exit-code 1`, then `tools/lighting/bake_lamps.py`. Profile: 64 samples, 32 units a texel,
`decoration_shadows`, sun energy 2.6, sky 0.35. Azimuth runs from east toward north: Firstleaf 0, Lastleaf 180.

**Ground and plants.** An ODM holds dirt, two more land sets, water and a road set; a deck blends eight ground
layers, the others painted by `materials.py` (Hesper's creep and obsidian). Plant rules follow the two land sets,
one density mask covers the map, and plants do not follow painted layers. Firstleaf wants meadow, clover, frost
grass and reeds; Lastleaf grain, stubble, orchard grass and ferns. If slice 0 shows two sets cannot carry four
kinds, send it to the orchestrator for a decider (item 12). Trees: an even stand (`spacing`, `close_share`,
`edge_thin`), never `clusters`; orchard and windbreak rows as lines.

**Events** are yours (item 5). A site's click is the one-line call its hand-off names. One 1 s timer a deck calls
lane W's deck clock, which asks `Kore.partyNear`; your Lua never calls `evt.GetPartyPosition` (K-30). Number
groups inside lane W's block. Write hides with literal cogs: the bake reads them for land-shade states.

**Measuring** (P9 and every station; ask for the slot, rule 5). Run each station twice, visible:
`./tools/run_game.sh --isolated <name> --binary <game> --visible --world mm6 --map <stem>.odm --position X Y Z
--yaw-radians R --pitch-degrees 0 --set video.resolution=1600x900 --set video.vsync=false --warmup 5 --seconds 15`. Read
`gpu_p50_us` on the `[FramePerf]` lines of the run's `measurement.log`. Repeat with plants off (`--set
video.terrain_decorations=false`), then also with tree models off (the console's `render deco_models off`, from a
tour shot's `commands`). Vegetation is the difference.

**Judging the look** (rule 13, K-34). `gen.py` holds one camera per intended view: the shots of
`views/tours/first.tour.yml` and `last.tour.yml`, copied unchanged (`O_INVENTORY.md` F); the paintings are
`views/raw/<id>.png`, their index `views/README.md`. `tour.py` writes the
tour; capture with `--set debug.screenshot_tour_path=<absolute path>`. `sheet.py` puts painting, this round and
the last round side by side in `output/kore/review/O/<key>-r<N>.jpg`, with the numbers of lane T's
`look_metrics.py`. Round 1 is land, water, walls, sky, light and ground, before any dressing; round 2 vegetation
and landmarks; later rounds follow the reviewer's list. Read every capture yourself first. The intended views were drawn
from the baseline, so they should agree with it; where one still disagrees (grain height, the number of spires, the
Tree's size), the baseline wins, lane T's paint-over of your block-out is the target, and you tell the orchestrator,
who repaints the view.

**What went wrong on Hesper.**

- A decoration 25,600 across did not draw from 100 cells away: hence wave 0's crown check.
- Moving a keep-clear zone moved every scatter entry and put a skull on a road: keep scatter 1.4 cells off roads,
  8 cells out of doors and off every camera line, in tiles of 8 cells.
- The user found the arrival crowded; it was thinned to two monsters. Nothing hostile within 6 cells of one.
- A door sill 190 over the land stopped the walk; a bridge head without a level pad dropped the party.
- New actors go at the end of the list, so that earlier indices hold.
- A function defined in a load event is unseen by other handlers and by the world's Lua: inline it, or use hooks.
- Cameras moved in round 7 made later sheets compare different framings: fix them in round 1.
- Lamps left as dynamic lights halved the frame rate: every bake ends with `bake_lamps.py`.
- A rebuilt map resets its saved state. Firstleaf is rebuilt at least twice: only QBits survive.

## 7. Checks before you say done

- The map and its bake came from one `build.py --maps` run; `tools/lighting/stale_bakes.py --check` lists no Kore
  map.
- `oymap audit --reach` is clean; the walk reaches every door, halt, Cradle and beacon.
- No eye over a wall: captures from every high place (the terrace, the Tree's hill, the aqueduct's walk, a
  silo's roof walk, the Midden) toward the nearest wall show wall and sky only.
- Every breakable has its fault tag and the placement rules hold (`O_INVENTORY.md` E; `gen.py` refuses otherwise).
- Vegetation is within 1.2 ms at every station, or on a fallback written into `outdoor.yml`; both runs logged.
- The round's sheet exists and you have read each capture.
- `built.json` and the state file are current.

## 8. Budget and logging

No Meshy and no ElevenLabs: this lane spends nothing and has no row in `SPENDING.md`. Codex image generation only
if lane T asks you for a paint-over of a capture, through `level_generation/creatures/claude_shared/codex_slot.sh`.

## 9. Your state file

`lanes/O_STATE.md`, in rule 20's shape. Beside it, under **Done**: the proofs P9 to P14 with their evidence, each
station's measurement, and every change you made to the baseline with its reason.
