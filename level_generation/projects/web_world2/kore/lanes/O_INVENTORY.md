# Lane O: inventory (companion to `O.md`, 2026-12-04)

What lane O builds, by wave, with its source and its count; "item n" is `PLAN.md` section 10. Cells are
`[x east, y south]` on the decks' 180 grid (K-33); map units are `x = (cell_x - 90) * 512`, `y = (90 - cell_y) * 512`. The cells
are in `baseline/world/outdoor.yml`: `gen.py` reads them from there and this file never repeats them. Paths
without a folder are under `level_generation/projects/web_world2/kore/`.

## A. Wave 0: `kr_p1.odm`, the proof field (`baseline/world/SLICE_0.md`, map 2)

Map 9306 (item 15), a proof map that is never shipped. On the decks' 180 grid (K-33; `terrain: {side: 180}`, its
`map_navigation` row at 34,048), flat at 1,024, held at 08:30, lamp due east at 40 degrees, `view_distance` 2.4, and
meadow over the rest of the walkable square, so that the plant count is a whole deck's.

| Part | Size | What stands there | Station |
| --- | --- | --- | --- |
| West edge | 6 hull wall modules, 4,096 tall, a terrace shelf at 2,816 | nothing | E: on the terrace, looking east over A to D |
| A Lawn | 20 by 20 cells | flower meadow and clover from Kore's plant atlas; 40 broadleaf trees; one Hung Hive on a bough, 512 over the ground (P12) | A: the middle, looking east |
| B Russetwood block | 22 by 22 | 150 russet maples (`tree62c`, `tree63b`), one tree to 3.3 cells, one ride 3 cells wide; leaf fall | B: on the ride, along it |
| C Grain | 20 by 10 | grain 128 tall by the density mask, a swath 4 cells wide | C: in the swath, along it |
| D Parterre quarter | 9 by 9 | 40 hedge walls 512 long and 384 tall, 10 cypresses; one Thin Hedge Panel stand-in row inside a panel (P13) | D: inside the second ring |
| Extra (this lane's, not a proof) | 60 cells east of station E (the terrace to the Tree on the 180 grid) | one decoration the size of the First Tree's crown | E: does it draw at 2.4? (`O.md` section 6, "What went wrong on Hesper") |

| Proof | Passes when | Method | If it fails (the baseline's order) |
| --- | --- | --- | --- |
| P9 frame rate | vegetation costs at most 1.2 ms of GPU a frame at 1600 by 900 at every station | `O.md` section 6, "Measuring" | the Russetwood thins to one tree in 4.5 cells (1,170 become 935); grain's far distance halves; hedge panels lengthen to 1,024; `view_distance` 1.8 |
| P10 held hour | the clock passes midnight; sky, baked sun weight and weather's day stay at 08:30; Sunray casts at clock night; the QBit releases it and night falls | a headless scenario and two captures (clock 02:00 held, then released) | none: K-2 needs lane E's W-1 |
| P11 built sky | the seam layer stands still; the rib ring meets the wall's top in one colour at 2.4; the lamp sits where the bake's shadows say; lane P's `kr_fall_panel` reads from below | captures from station E, one with a tall post whose shadow gives the bearing; one under the panel | a shader overlay for the seams (lane E, S); no panel over the Fall (item 11) |
| P12 hanging fixture | the row hangs 512 up and stays; a sword cannot reach it, an arrow can; its tag reads from the ground; its kill hook fires once | a scenario with a melee and a bow step; one capture | hives and pods stand on posts 512 tall |
| P13 unseen-box row | the row inside a hedge panel takes blows and arrows aimed at the panel, shows a title and hit points, and its kill hook hides the panel | a scenario; a capture before and after | no stand-ins: structures wait for W-9 and slice 1 has no breakable panes |
| P14 the 180 grid (K-33) | Studio builds and validates side 180; the bake finishes (time and memory beside a 160 map's); the map loads clean; the walk is stopped at cell 156.5 by the row's 34,048 (Studio's `build.json` says 32,544); minimap and automap show the whole square at the right scale; plant cards counted against 115,000; stations A and E within P9's budget | `oymap validate` and the build log; the bake log; the windowed load; a walk scenario east; captures of minimap and automap; the plant count from the built map | the decks go back to 160 (a decider's question): the inverse scale on every deck cell; a plant count over the ceiling alone thins the meadow's rules |

## B. Firstleaf (`kr_firstleaf.odm`, map 9302; `outdoor.yml` `maps.first`)

Whole-deck work, done in wave 1 because the first sight from the terrace is the whole valley (painting
`f01_terrace`): the land of all twelve zones, the Sluice, the Lock stream, the Lilymere and the three river pools
(all shallow, level 992), the four closing walls (west, north and south 4,096 tall, the Season Lock wall 3,072;
about 84 module placements), the land behind them at 6,144, the Arrival Terrace shelf at 2,816 with its ramp, the
First Tree's hill, the monorail loop's pylons and beam, shells for every landmark, the mist layer and its three
volumes, sky and weather bindings, `view_distance` 2.4.

| | Wave 1: the west third | Wave 2: the rest |
| --- | --- | --- |
| Zones dressed | Arrival Terrace, West Lawns, Nursery Rows, The Fall | The First Tree, North meads and the aqueduct, Blossom Orchards, River Meads, The Lilymere, Aviary cliff, Lock Approach, The Parterre |
| Gates and doors | `lift` (to `kr_d01.blv`), `d04` | `d05`, `d06`, `lock` (shut until Spring's Almanac, then its door faces are hidden by an event), `d07` (sealed dome, K-5) |
| Halts with handcar | `h_terrace`, `h_glass` | `h_tree`, `h_apiary`, `h_lock`, `h_lake`, `h_parterre` |
| Cradles (beds, `cradles.md` section 9) | `c1` (1), `c2` (2) | `c3` to `c7` (3 to 7) |
| Type beds | `t1` Mantis | `t2` Queen; `t4` Phoenix, sealed until D07 exists |
| Beacon, arrival, death point | `beacon`; arrival `[-30720, 5632, 2816]` facing east | |
| Chests and canisters | `seedcan` (a chest: an Ironwood nut and a Quickpod); the Fall's canister in its ice block | the Parterre's middle; the aqueduct's walk; loot in four of the six wax caps; the canister on the Islandback's shell |
| Wells (`environment.yml`) | dew basin on the Arrival Terrace | dew basins at Tree halt, Lakeside halt and the Parterre's middle; three honey taps at the spires; the sap tap at the Tree's foot |
| Decanting banks (rows that stay) | `b1`, `b10` | `b2` to `b9` |
| Structures that break (`breakables.yml` `first`) | 18 glasshouse panes, the Fall's ice block: 19, on stand-in rows until W-9 | 12 thin hedge panels, the cracked aqueduct pier, 6 wax caps: 19 more, 38 in all, all real destructibles |
| Rows that break and stay rows | | 8 hung hives, 512 over the ground |
| Ambush spaces | F-1 the fogged glasshouse (3,072 by 1,536), F-3 the Fall's frost circle | F-2 a hedge room 1,536 square behind a thin panel, F-4 a reed bed 4 cells across |
| Fight ground | | the White Hart's square, 8 by 8 cells flat within 32, no tree within 1,024 of the herd road |
| Placement groups (`placement.yml` `kr_firstleaf`) | `fl.lawns.*`, `fl.rows.*`, `fl.fall.*`: 14 groups, 47 fighting bodies placed, 5 spawn markers | the other seven areas: to 176 placed and 21 markers in all |
| Trees (684 in all) | 85 saplings, 57 lawn broadleaf, the scattered ones west of cell 68.5 | 241 blossom trees on a 2.5-cell grid, 71 willows, 29 + 40 cypresses, 48 lake broadleaf, the rest of the 113 scattered |
| Hedges | 48 Nursery hedgerows | about 160 Parterre walls (four rings, four spokes, walks 768 wide) |
| Plants | clover, flower meadow, frost grass at the Fall; rows by the density mask | meadow families, reeds on the banks, none on walks, fords, flagstones or under hedges |

Wave 1's east two thirds are land, water, walls, shells and monorail only: no monster, site, breakable or dressing.

## C. Lastleaf (`kr_lastleaf.odm`, map 9303; `outdoor.yml` `maps.last`), wave 3

| Kind | What | Count |
| --- | --- | --- |
| Zones | Lock Forecourt, Sunken Terraces, The Fallow, The Granary, Gold Fields, The Midden, Tiller Yard, The Russetwood | 8 |
| Edges | west: the Season Lock wall, 3,072, with the gate at cell 90 and the Sun Rail tower at 68.5; north and south hull walls; east the stern wall with six sealed loading doors | 4 |
| Gates and doors | `lock`, `d13` (sealed until three Almanacs), `d09`, `d12`, `d08`, `d10`, `d11` (sealed mound, K-5) | 7 |
| Halts, Cradles | `h_lock` to `h_russet`; `c1` to `c7` are beds 8 to 14 | 7 and 7 |
| Type beds | `t3` Hydra; `t5` Bull, sealed until D11 exists | 2 |
| Beacon, arrival, death point | `beacon`; `[-29952, -1280, 1024]` facing east (K-20, S-10) | 1 |
| Rows that stay | banks `b1` to `b12` (bank numbers 11 to 22); sensor posts `p1` to `p6`; 8 hung seed pods, 448 over the rides | 26 |
| Structures that break (`breakables.yml` `last`) | 2 cracked silo walls, 8 brass fence panels, 6 crust plates, 2 hollow logs, 4 fuel cells, the Combine's side hatch | 23 |
| Ambush spaces | L-1 two field hatches 1,536 by 2,048 over bays 512 deep with a ramp; L-2 three pits 1,024 across and 384 deep; L-3 the cracked silo's inside, 1,536 across; L-4 three leaf drifts in clearings 4 cells across | 4 |
| Fight ground | Old Share's clear floor, 10 by 8 cells, with 8 solid hulks and 6 parked Tillers; the Sire's hollow, 12 cells across, ringed by 24 trunks 256 thick | 2 |
| Hazard ground | six Tiller lanes 3 cells wide; the mown swath 4 cells wide; 14 shade discs for the Regard (windbreak rows, halt canopies, the Combine) | |
| Wells | dew basin at Terraces halt; honey tap in the Byre's yard; 12 windfall piles | 14 |
| Chests | a cracked silo's roof walk; the Combine's tool bay; loot under three of the six crust plates (contents are lane W's) | |
| Water (all shallow) | Lock river, five paddies in steps from 1,152 to 896, paddy drain, five leachate pools, the wood pond | |
| Placement (`kr_lastleaf`) | eight areas | 209 placed, 27 markers |
| Trees | 1,170 Russetwood maples in blocks with rides 3 cells wide, one to 3.6 cells (935 if P9 took its first fallback), 60 willows, 107 poplars in six rows, 40 bare trees, 85 orchard trees, 20 giant caps | 1,482 |
| Plants | grain 128 tall over the Gold Fields by the density mask, none in the swath, lanes and bays; stubble; orchard grass; ferns on leaf litter | |
| Mist | one layer (base 1,056) and six volumes: three of Midden steam, the paddies, two hollows | |
| Air | sky `kr_last_afternoon`, lamp due west at 30 degrees; leaf fall (`kr_leaves`), rain on 25 days in 100; held at 17:00 | |

## D. Things placed by name: who makes what

Lane P's names (`kr_*` decoration rows, GLB files) are in `P_INVENTORY.md` and its state file; `gen.py` builds the
stand-in of what is missing (`O.md` section 4). A landmark is one structure with a fixed id (`thing:lm_<name>`)
that lane P's hook `maps/<key>/landmarks_p.py` swaps for its model, as `hesper_hive/maps/kreegfall/landmarks_k8.py`
did. Every swap is a new `build.py --maps` run, map and bake together.

| Thing | Size in the baseline | Placed as | Stand-in until it exists |
| --- | --- | --- | --- |
| Hull wall module, Season Lock wall, stern wall with loading doors | 6 cells long; 4,096 or 3,072 tall; face on cells 27.5 and 152.5 | structure from a GLB (solid) | Studio `wall` of the same line and height |
| First Tree | trunk 2,048 across and 4,096 tall; crown to 6,400 over the hilltop | trunk and roots: structure; crown: decoration without collision (or a walk-through structure if the extra check of wave 0 fails) | round tower shell; no crown |
| Glasshouses (three), Aviary dome (5,120 across) | D04's the largest; two breakable ones, 3,072 by 1,536 | structure with translucent panes; each breakable pane a structure of its own | frame shell with pane walls |
| Apiary spires (three), aqueduct arch, Season Lock gate house | spires 3,584 tall; gate 4 cells wide and 2,048 tall | structures; the fall is Studio's `waterfall` | tapered towers, an arch, a gate shell |
| Combine, seven silos, Sun Rail tower | 6,144 by 3,072 by 3,584 (at most 2,000 faces); silos 1,536 across and 4,096 tall; tower 1,792 square | one GLB structure each | box shells |
| Hedge wall, thin hedge panel, brass fence panel | 512 long, 256 thick, 384 tall | structures | Studio `wall` with a leaf texture |
| Monorail | pylons 768 tall, one every two cells; halt platform 1,536 by 1,024 with canopy, signal lamp, handcar | pylons, beam, handcar: decorations; platform: structure | pylon posts; a `platform` carrying the handcar's event |
| Cradle (states), type bed, beacon lamp, canister, seed canister, dew basin, honey and sap tap, windfall pile, hulk, fuel cell, crust plate, hollow log, ice block, wax cap | lane P's models | decorations with a click event; the breakable ones are structures | a plain Studio structure of the same footprint carrying the same event |
| Fault tag `kr_fault_tag` | 96 by 128; at 1, 1.5 or 2 times | one decoration at every breakable, placed from `breakables.yml` `tag` | a sign post |
| Trees | `outdoor.yml` `vegetation.trees` | decorations: `scatter` entries, orchard and windbreak rows as lines | engine broadleaf for every missing kind; `tree62c` and `tree63b` are final |
| The Fall's broken sky panel with its snow column (item 11), mushrooms, vents | lane P's | the panel: a structure; the rest: decorations | left out; no panel if P11 fails |

## E. From `placement.yml` to the sketch

| `mode` | Sketch entry | Note |
| --- | --- | --- |
| `placed` | `actors` (`monster` by row name, `count`, `spread`, `group`) | |
| `spawn: {slot, markers}` | `areas` of kind `encounter` with `slot` and `count` | the slots come from lane W's map row |
| `hidden`, `ambush: <id>` | `actors` with `hidden: true` and a group of its own; shown by the ambush's event (`show_actors`), hostile 3 s later when the party broke in first (`AMBUSH_TABLE.md`, "Rules common to all") | its group number from lane W's block (item 2) |
| `dormant` | scene `dormant` | lane E's wave 0 key for outdoor actors (item 6) |
| `patrol` | scene `patrol` | the same; until it lands the path goes into `built.json` for lane W's actor script |
| `herd` | `actors`; the `path` goes into `built.json` | the slow walk is lane W's herd behaviour (item 5) |
| `scripted` | not placed: its point goes into `built.json` | the first sweep, the tower guard |
| Rows that hang | `actors` at a height over the ground | lane E's wave 0 key (item 6); fallback P12's posts |
| Koi | `actors` with `leash` set to the pool's radius | |

Rules `gen.py` asserts after every move (`placement.yml` `rules`): nothing hostile within 6 cells of an arrival;
no placed group within 3 cells (placed with 5) of a Cradle, type bed, halt, beacon lamp or the seed canister; no
marker within 5 (7); no ambush within 6; nothing of another side within 4 cells of a marked hunt; at most 36 bodies
within 5,632 units of one spot; three-way groups 1,000 to 2,000 units apart.

## F. Review cameras

The intended views (K-34; index `views/README.md`, list `views/decks.yml`): one fixed camera each, copied unchanged
from `views/tours/first.tour.yml` and `last.tour.yml` into `gen.py`'s tour in round 1 and never moved. The paintings
are `views/raw/<id>.png`. If the deck legitimately differs from a view, the orchestrator repaints the view; the camera
does not move to make a capture match.

| View | Stand | Look toward |
| --- | --- | --- |
| `first_v0_atlas` | overhead | against `oymap render --view plan` and the minimap |
| `first_v1_arrival` | cell (30, 79), eye z 2992 | east (yaw 350, pitch -8): The arrival: the Arrival Terrace |
| `first_v2_terrace_from_lawns` | cell (50, 84), eye z 1264 | west (yaw 172, pitch 5): The Arrival Terrace and the west wall from the West Lawns |
| `first_v3_glasshouse` | cell (42, 55), eye z 1392 | north (yaw 85, pitch 2): The Nursery Rows and the Glasshouse |
| `first_v4_aqueduct` | cell (74, 47), eye z 1392 | north (yaw 100, pitch 4): The Sluice's fall from the aqueduct |
| `first_v5_apiary` | cell (128, 60), eye z 1392 | north (yaw 90, pitch 4): The Blossom Orchards and the Apiary |
| `first_v6_tree_halt` | cell (84.5, 92), eye z 1232 | north-north-east (yaw 68, pitch 10): The Tree halt and the First Tree |
| `first_v7_heartwood_door` | cell (93, 86.5), eye z 1328 | north-north-west (yaw 104, pitch 18): Heartwood's door: the foot of the First Tree |
| `first_v8_white_hart` | cell (72, 112), eye z 1232 | east-north-east (yaw 28, pitch 3): The White Hart's ground: River Meads |
| `first_v9_lilymere` | cell (108.5, 125), eye z 1200 | east (yaw 2, pitch 2): The Lilymere, the Islandback and the Aviary |
| `first_v10_season_lock` | cell (135, 90), eye z 1200 | east (yaw 0, pitch 15): The Season Lock and the lamp |
| `first_v11_parterre` | cell (73.5, 138.5), eye z 1264 | north (yaw 90, pitch 4): The Parterre's south spoke |
| `first_v12_the_fall` | cell (52, 128), eye z 1200 | west-south-west (yaw 208, pitch 8): The Fall |
| `last_v0_atlas` | overhead | against `oymap render --view plan` and the minimap |
| `last_v1_arrival` | cell (34, 92.5), eye z 1200 | east (yaw 0): The arrival: out of the Season Lock |
| `last_v2_season_lock` | cell (46, 88.5), eye z 1264 | west-north-west (yaw 160, pitch 10): The Season Lock wall, the Sun Rail tower and the lamp |
| `last_v3_sunken_terraces` | cell (62, 61), eye z 1328 | west-north-west (yaw 150, pitch -3): The Sunken Terraces |
| `last_v4_granary` | cell (106, 44), eye z 1264 | east (yaw 354, pitch 3): The Granary from the Fallow |
| `last_v5_combine_halt` | cell (78, 85), eye z 1264 | east-north-east (yaw 15, pitch 4): The Combine halt and the Combine |
| `last_v6_gold_fields` | cell (68, 80), eye z 1264 | south (yaw 270, pitch 2): The Gold Fields, the Regard's ground |
| `last_v7_midden` | cell (131, 78), eye z 1328 | east (yaw 5, pitch 4): The Midden and the Rot's hatch |
| `last_v8_old_share` | cell (135.5, 128), eye z 1200 | east (yaw 0, pitch 6): Old Share's floor: the Tiller Yard |
| `last_v9_byre` | cell (55, 107), eye z 1264 | south (yaw 270, pitch 2): The Byre's mound |
| `last_v10_sire_hollow` | cell (105.5, 136.5), eye z 1200 | south-east (yaw 315, pitch 3): The Sire's hollow |
| `last_v11_ride` | cell (72, 128), eye z 1328 | east (yaw 355, pitch 2): A ride in the Russetwood |
| `last_v12_sun_rail_tower` | cell (36, 80), eye z 1200 | north-north-west (yaw 118, pitch 15): The Sun Rail tower's door |
| `s02_sky_firstleaf`, `s03_sky_lastleaf` (concept) | open ground | the sky and the wall's top |
| `s04_night_garden`, `s05_high_summer`, `s06_first_snow` (concept) | the terrace at clock night and at noon; Lastleaf's stubble | taken with QBit 121060 set and the map reloaded |

## G. `built.json`: the hand-back of every map

One schema for every Kore map, lane D's too, which may keep `ids.lock.yml` beside it (item 2). The last step of
`build.py --maps` writes it from the installed map and `ids.lock.yml` (`gen.py --built` here, lane D's
`built.py`), in map units; a key a map lacks is left out. Lane W's build copies what its Lua needs into its own
tables: a map's Lua and the world's Lua do not share state.

| Key | Holds |
| --- | --- |
| `sites` | every site by its baseline id (`outdoor.yml`, `environment.yml`, `dungeons.yml`) and every named point a script uses: x, y, z and facing as built; for a halt its platform's middle; the cog and event id of what is clicked there |
| `doors` | each door to another map: its cog, clear width and height, and the named arrival it leads to |
| `arrivals` | the map's start, the Web beacon and death point, the named arrival inside each door (`entrance:<door>` on a deck, `entrance:from_<map>` indoors) |
| `events` | every event id by title, the `hook:<name>` events among them; the declared map variables |
| `groups` | monster group numbers (inside lane W's block) by `placement.yml` id; an ambush's group and its trigger space (a circle or a box) |
| `paths` | patrol and herd paths, `scripted` rows' points; Lastleaf's six Tiller lanes with their posts |
| `pools` | each swimmer's pool: centre and radius |
| `rail`, `shade` | decks only: the loop's legs in order, for the sweeps' drop points; Lastleaf's 14 shade discs for the Regard |
| `breakables` | each one's id, cog, hit points and tag; which hold loot |
| `counts` | bodies, markers, groups, breakables, tags, ambushes, secrets and trees as placed, each beside the baseline's number |
| `views` | the review cameras |
| `moves` | every site, door or room that differs from the baseline (cell or size), with the reason |
