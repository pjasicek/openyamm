# Lane W inventory

The tables behind [W.md](W.md), written 2026-12-04. `kore/` is `level_generation/projects/web_world2/kore/`,
`hesper/` is `level_generation/projects/hesper_hive/`, `shared/` is `level_generation/projects/web_world2/shared/`.

What this file adds to the baseline and the plan is marked **proposed**: fix it in task 0.1, after which the
generated `kore/world/NAMES.md` is the reference. "10.n" is `PLAN.md` section 10, item n.

## A. Folder layout (confirmed by `PLAN.md` section 7)

| Path | What | Writer |
| --- | --- | --- |
| `kore/build.py` | Builds the package into `assets_dev/worlds/kore` and Kore's engine rows | W |
| `kore/world/world.yml` | The world manifest | W, by hand |
| `kore/world/source/maps.yml` | Continent 9, defaults, one row per map (id, stem, name, area, refill, music, held hour, sky; `outdoor_bounds: 34048` on the two decks, 180-cell maps since K-33: Studio's `build.json` reports 32,544 for that side, and the row gives 34,048 by hand). Open-sky indoor maps' held hours: 10.15 | W, by hand; spawn slots are read from `placement.yml` |
| `kore/world/source/objects.yml`, `effect_bindings.yml` | The five missile objects; the effects of five missiles, four strikes and two bursts (10.4) | W |
| `kore/world/source/deliveries.yml` | The delivery folders `build.py` copies, each with its place in the package, and lane T's terrain-library and texture-frame rows (10.10). Lane T keeps Hesper's places under `kore/art/` (`textures/work/runtime/worlds/kore`, `sky/`, `weather/`, `terrain/`, `ui/install`, `liquids_kore.yml`) | W, a row per request |
| `kore/world/source/decoration_ids.yml` | Append-only decoration numbers by name, as Hesper's | The build |
| `kore/world/tools/build_world.py` | Kore's generator | W |
| `kore/world/events/common/kore_common.lua` and `kore_cradles.lua`, `kore_decks.lua`, `kore_hazards.lua` | Hand-written Lua, one file per subject (the engine loads every `kore_*.lua` there after `kore_common.lua`, by name) | W |
| `kore/world/events/common/kore_data.lua` | Generated data: Directives, lines, beds, halts, points, resistances, MAW factors | The build |
| `kore/world/behaviors/kore/*.lua` | 29 actor scripts | W |
| `kore/world/NAMES.md`, `kore/world/handoff/<stem>.yml` | The generated hand-off | The build |
| `kore/tests/` | Scenarios, runners, the stub test (`kore/tests/engine/` is lane E's) | W |
| `kore/maps/<key>/` | Studio map projects with their events (10.5); after each install `built.json` in lane O's schema (lane D may keep `ids.lock.yml` beside it) | O, D (`w0` is W's test map) |
| `shared/planet_build.py`, `shared/web_guide.lua` | The generator module and the Lantern library both planets use | W |
| `output/kore/W/` | Logs, run folders, saves | W |

## B. Generator parts: what Hesper has, and what Kore does with each

Hesper's generator is `hesper/world/tools/build_world.py` with `hesper/build.py`.

| Part of Hesper's generator | What it is | Kore |
| --- | --- | --- |
| `Table`, `Context` (`check`, `other_ranges`, `other_keys`, `check_contributions`), readers, `lua_value`, `dump_yaml`, atomic writes | General | **Shared**: moves to `planet_build.py`, with the world id and generator path as parameters |
| `curve_at`, `band_at`, `level_hp`, `clean_hp`, `dice_for`, `borrowed_rows`, `known_spells` | The row maths | **Shared**. `baseline/combat/tools/derive.py` holds copies of these today: it imports them instead |
| `build_monsters` | Rows, descriptors, bolster rows, placed names, relations, shields, modifiers. Hesper-only inside: the hive's fire-immunity rule, implant drops by caste, the `hesper_` faction prefix | **Kore's own**, on the shared helpers. New keys of `monsters.yml`: `damage_x`, `faction`, `seed`, `sets_qbit`, `behavior`, `tactics`, `body`, `young_of`, `drops`, `arena`, `cut_with`, `hp`. Also writes `behaviors.yml` and `monster_projectiles.yml` (hand-written on Hesper). `shields.yml` rules: 10.18 |
| `build_items`, `maw_artifact_row`, `maw_item_bases_text` | Items, effects, sets, implants, random loot, MAW bases. Hesper-only inside: three implant sound ids as constants | **Shared** once the three ids are data. Kore adds `seed`, `world`, `built: last`, and the herbs' `reagent_settings` rows (S-8) |
| `build_maps` | `map_stats`, `bolster_maps`, `continent_settings`, `map_navigation` | **Shared**. Kore adds a third death point (S-10), the held hour (W-1) and a check that `openAirMaps` names real maps |
| `build_directives` | `quests.txt`, autonotes, `hesper_data.lua`. Shaped round pods, hearts and implant drops | **Kore's own**. Kinds `called`, `killed`, `bits`, `families: all`; keys `next`, `next_after`, `teaches`, `built`; the beds, halts, seeds, boxes, home answers, ship lines |
| `check_lantern_voice` | A missing clip fails the build | **Kore's own**: reads `lanes/L/script.yml` and `lanes/L/*/install.yml`; a missing clip is a listed warning, a text that differs from its voice job an error |
| `build_lantern`, `build_web` | The Lantern's NPC tables, `web_of_worlds.yml` | **Shared**. The Web writer passes M-2's new keys through |
| `build_bindings`, the decoration ledger | Merges `binding.yml` fragments; decoration and sprite numbers. Hesper-only inside: the pod expansion, `hh_standins_`, sprite offset 22000 | **Shared**, with prefix and offset as parameters. Kore's stand-ins are lane C's `level_generation/creatures/kr_standins/binding.yml`; lane P's item block goes to `world_items/items.yml` |
| `build_objects`, `build_sounds`, `build_map_entrances` | General, with the `hh_` prefix | **Shared**, with the prefix as a parameter |
| `rows_markdown` (`--rows`) | The monster table for the map lanes | **Kore's own**, grown into `--names` and the per-map hand-off |
| `hesper/build.py`: `sync_package`, `package_files`, `write_atomically`, the package lock, `install_map`, the engine-table hash check | Package copy and map installs | **Copied and cut down** into `kore/build.py`: deliveries from `deliveries.yml`; no links; `--maps <key>` installs map and bake together, run by the map lane under its lock (rule 11) |
| `hesper/build.py`: `engine_contributions` | Icon package line, terrain rows, texture frame rows, projectile bindings, MAW files | **Kore's own**, plus Fleet Foot's pictures. The projectile block: one writer for both worlds in `shared/` until E-5 (10.4) |
| `hesper/world/events/common/hesper_common.lua`: `say`, `sayAfter`, `lantern`, `pay`, `complete`, `isDone`, the kill hook with `checkGroups`, `checkBits` and `areaCleared`, `keepDead`, `lanternArrival`, `lanternLeaving`, the Directives topic, implant credit, the daily and player-bit helpers | General | **Shared**: `web_guide.lua`, given each world's data table and map prefix. New in it: `home`, `partyNear`, `react`, planet-to-planet leaving, `next`, `teaches`, `families: all`, the MAW experience factor |
| The rest of `hesper_common.lua`, `hesper_crown.lua`, `hesper_derelict.lua` | Pods, wards, founts, casks, meteors, the Crown | Stay Hesper's |

## C. What the build writes, and what it only receives

| In `assets_dev/worlds/kore/` | From |
| --- | --- |
| `world.yml`, `events/common/*.lua`, `behaviors/` | Copied from `kore/world/` |
| `data_tables/`: the tables of Hesper's `tableContributions` list (`hesper/world/world.yml`: monsters, items, implants, NPCs, the Web, maps, quests, autonotes, decorations, sounds), and `reagent_settings` when S-8 lands | Generated |
| `relations.yml`, `shields.yml`, `modifiers.yml`, `behaviors.yml`, `monster_projectiles.yml`, `models/*.yml`, `rendering/sprite_frame_data_world_decorations.yml` | Generated |
| `icons_x2/`, `textures_x*/`, `surface_materials_x4/`, `terrain_materials/`, `liquids/liquids.yml`, `audio/kore/`, `music/` | Copied from the deliveries |
| `rendering/sky/sky.yml`, `rendering/weather/weather.yml` | Lane T's presets and flake looks, merged with each map's entry, which the build writes from `baseline/world/outdoor.yml` and `environment.yml` |
| `maps/`, `models/*.glb`, `world_items/*.glb` | Maps and bakes by `build.py --maps` (the map lane), models by `tools/install_model.py --world kore` (10.1); never deleted by the build |

| In `assets_dev/engine/` | Note |
| --- | --- |
| `icon_packages.txt`: the line `worlds/kore x2` | |
| `rulesets/maw/worlds/kore/balance.yml`, `item_bases.yml` | From `baseline/combat/maw_balance.yml` and `items.yml`; never edited where installed |
| `rulesets/maw/ruleset.yml`: `kore` in `worlds:` | By hand, once |
| `terrain_materials/library.yml`, `data_tables/texture_frame_data.txt` | Lane T's rows from its `deliveries.yml` row (10.10) |
| `effects/projectiles.yml` | Kore's bindings in the one `objects:` block, by the shared writer, until E-5 gives a world its own file |
| `scripts/shared/web_guide.lua` | Only once S-5 exists; before that the copy is each world's `world_common.lua` |

Record the decoration range's sprite ids in `devdocs/WORLD_DECORATION_CONTRIBUTIONS.md` ("Ranges in use").

## D. Ids

The ranges are `baseline/systems/progression.md` section 11; the QBits are listed at the top of
`baseline/systems/directives.yml`. Fixed by the baseline and the plan:

| What | Ids |
| --- | --- |
| Maps | `kr_rind.blv` 9301, `kr_firstleaf.odm` 9302, `kr_lastleaf.odm` 9303, `kr_d01.blv` to `kr_d14.blv` 9311 to 9324 (9317 and 9321 are the K-5 pair); proof maps `kr_p0.blv` 9305, `kr_p1.odm` 9306, never shipped |
| Death areas | The Dock for the Rind and D01 to D03; the Arrival Terrace for Firstleaf and D04 to D07; Lastleaf's Lock halt for Lastleaf and D08 to D14. Refill 672 days; D14 never |
| QBits | 121000 arrived; 121001 to 121029 Directives; 121031 to 121044 dungeons cleared; 121050 to 121062 story state; 121070 to 121072 kills; 121101 to 121114 Cradles; 121121 to 121125 type beds; 121131 to 121144 halts; 121151 to 121172 banks; 121201 to 121230 journal lines; 121301 up families; 121401 to 121408 leaks; 121411 to 121416 sensor posts |
| Hook events | 64201 on load, 64202 kill hook, 64203 on leave, 64210 the Cradle tick |
| The Lantern | NPC 6101, topics 51001 to 51005 |
| Player bits | 13001 to 13070 fruit, 13081 to 13085 type fruit, 13091 to 13099 daily marks |
| Saved globals | `kr_cradle_<N>_kind`, `_ripe`, `_left`; `kr_typebed_<T>_ripe`; `kr_seed_field_<kind>`, `kr_seed_kills_<kind>` |
| Journal map pins | 121100 + N for Cradle N (S-2) |
| Items | 13001 to 13007 seeds, 13011 to 13015 type seeds, 13021 to 13024 herbs, 13101 to 13119 relics, 13201 to 13204 arms, 13300 to 13308 the Livery, 13401 to 13403 grafts |
| Monsters | A block of ten per family from 12000; missiles are objects 24001 to 24005 |

**Proposed** here, because the baseline leaves them open:

| What | Proposal | Check first |
| --- | --- | --- |
| Test map | `kr_w0.blv` 9399; left out of the package at G5 | |
| Decoration sprite ids | Decoration number + 23000, so 28001 to 28999 | Free today: MM9 has 24801 to 24999 and 26001 to 26999, Hesper 25001 to 25999, Xeen 27001 to 27999 |
| Sounds 64000 to 65535 | 64000 to 64299 the Lantern and the ship (217 clips); 64300 to 64899 monsters, ten a family in `monsters.yml` order; 64900 to 64999 beds and placed loops; 65000 to 65299 hazards, breakables, Cradle, handcar, gate; the rest in reserve | Lane L, before its first clip (10.19) |
| Music tracks | 94001 up (MM9 uses 90001 up, Xeen 92001, Hesper 93001) | No `94*.mp3` exists under `assets_dev` today |
| QBits 121420 to 121699 | Bits a map row or a relation must read; nothing else | |
| Said-once flags and counters | Saved globals `kr_said_<key>`, `kr_away`, never QBits | |
| Events 64211 to 64299 | 64211 the deck clock, 64212 the seeds-carried timer, 64220 to 64259 calls from actor scripts | |
| Monster groups | Each map lane numbers its groups inside its hand-off's block (10.2); the hand-off names each group by its `placement.yml` id; the build reads the numbers back from `built.json` | |

## E. Lua calls for the map lanes

Named by the baseline: `Kore.cradle(N, event, continueStep)`, `Kore.typeBed(T, event, continueStep)`,
`Kore.leakPlugged(L)`, `Kore.lantern(key)`, `Kore.partyNear(point, radius)`. The rest are **proposed** names.
Every call is safe to repeat.

| Call | Who calls it | Does |
| --- | --- | --- |
| `Kore.cradle(N, event, continueStep)` | The click event of Cradle N (1 to 14) | The planting and eating boxes, the status lines (`cradles.md` 3) |
| `Kore.typeBed(T, event, continueStep)` | The click event of type bed T (1 to 5) | `cradles.md` 5 |
| `Kore.handcar(H, event, continueStep)` | The handcar at halt H | The box of lit halts; the ride (progression 4.2). Lighting a halt needs no wiring: the deck clock asks `partyNear` |
| `Kore.home(event, continueStep)` | The gate ring and each beacon lamp | The way home, from the library (progression 4.4) |
| `Kore.complete(key)` | `look_down`, `hail`, `manifest`, `year` at their plates, consoles and the helm | A Directive by its key. `lock`, `lastleaf`, `first_planting` and both `banks_*` complete themselves |
| `Kore.leakPlugged(L)` | The `on_destroyed` event of ice shelf L | The QBit, the count line, Seal the Hull |
| `Kore.lantern(key)` | Step plates and `on_destroyed` events named in the hand-off | One line of `lantern.voice`, once |
| `Kore.ship(ambush)` | The opening event of a Gardener ambush | The ship's line for that ambush, or `standing` |
| `Kore.react(key)` | Ambush and surprise events | K-32: an occasional line after the event, from that key's own pool (10.5) |
| `Kore.brokeIn(group)` | The `on_destroyed` event of an ambush's own wall or slab | Shows the group; hostile three seconds later, or two turns (`ambushes.yml`) |
| `Kore.dropSecondForm(group, point)` | A slab-drop event, if proof P5 chooses that form | Moves the hidden group under the slab before it breaks (K-19) |
| `Kore.gate(key, event)` | The Season Lock, the Sun Rail, a tall drawer, a sealed exterior | Opens, or says the one sentence of progression 2 |
| `Kore.drink(key, cog)` | The honey tap, sap tap, dew basin, windfall | `environment.yml` wells, with the daily mark |
| `Kore.partyNear(point, radius)` | Any deck script, indoor hazard or trigger (10.7); never `evt.GetPartyPosition` | True and the nearest party's place (K-30) |
| `Kore.isDone(key)`, `Kore.yearTurned()`, `Kore.regardEnded()` | Map logic | State |

No wiring is needed for what the kill hook does by monster id: bosses and their Directives, relics into the corpse,
type seeds, field seeds, banks shut, sensor posts, the Catalogue's families.

## F. Per wave: engine items, actor scripts, scenarios

Engine items you use, each with what you build until it lands (from `baseline/systems/ENGINE_WORK.md`):

| Item | You need it for | Until then |
| --- | --- | --- |
| S-5 shared scripts | The library | The `world_common.lua` copy and a build check that both copies match the source |
| S-13 `evt.TownPortalRefusal` | The way home's refusal | Refuse while the enemy detector is not green |
| S-1 member names | The eating box | `1 · Knight (0 of 10)` |
| S-2 map pins | Ripe trees on the map | The Lantern's Cradles topic alone |
| S-3 eight rows | Seeds, halts | A fifth button `Other seeds` or `Further halts` |
| S-4 title and picture | The five boxes | No title or picture |
| M-2, S-11 the chart | Reaching Kore | The console (`townportal web`, then a map load); the planet entry is written and stays untested |
| W-1 the held hour | Every map's sky | None: K-2 needs it |
| S-8 reagents | The four herbs | Plain items until wave 2 |
| S-10 a third death point | Lastleaf | Two points: a death on Lastleaf wakes on Firstleaf |
| W-9, W-10, W-12, W-7, E-1, E-3 | Stand-in rows, `dormant`, the second drop form, rising water, the Sower's pods, charges | Each one's fallback in `baseline/world/ENGINE_WORK.md` and `baseline/combat/ENGINE_WORK.md` |
| E-5; 10.3, 10.6, 10.18 | Kore's effects; Kore out of default runs; reactions; Kore's shield grades | The writer in `shared/`; a private root; the library's own clock; no rules |
| M-1, CO-111, CO-222 | Co-op: a guest's box, any party near, a guest's voice line | The host plants, rides and eats; triggers see the host; a guest hears no line |

Actor scripts by the wave their row first stands in (`placement.yml`): wave 0 `koi`; wave 1 `hatch_warden`,
`archivist`, `the_thawed`, `pale_lady`, `snap_pod`, `mister`, `bank`; wave 2 `winter_warden`, `comb_queen`,
`spring_warden`, `unicorn`, `islandback`; wave 3 `seven_crowned`, `miller`, `old_mould`, `harvest_warden`,
`the_sire`, `old_share`, `tiller`, `heliostat`, `mycoid`, `regrow`; wave 4 `lamplighter`, `husbandman`, `seed_pod`;
wave 5 `sunbird`, `first_bull`, `bull`.

Scenarios, all in `kore/tests/` (**proposed** names), never in `tests/scenarios/release/scenarios.txt`:

| Wave | File | Proves | Copy from (in `hesper/tests/`) |
| --- | --- | --- | --- |
| 0 | `guide_stub.lua` | The library loads with each planet's data; every Directive sets its bits, pays and speaks once | `directives_stub.lua` |
| 0 | `w0_cradle.yml` | Plant, ripen, eat by name, the cap of ten, a type bed, across save, load and refill | `k10_fonts.yml` (`lua_event` with `world_common: true`); `vq_kreegfall_refill.yml` for the refill |
| 0 | `w0_handcar.yml`, `w0_home.yml`, `w0_rest.yml` | Lit halts and the ride; the way home and its refusal; a rest that costs no food on a deck | `k10_dungeon_clicks.yml` |
| 0 | `w0_two_planets.yml` | Hesper to Kore says no "go home" line; `arrival_new` against `arrival_known` | `slice_route.yml` |
| 0 | `regression.sh`, `kore_alone.yml`; lane E's `tests/engine/run_without_kore.sh` | Other worlds the same with and without Kore; Kore with no Hesper mounted, shield grades too (10.18) | `regression.sh`, `run_without_hesper.sh` |
| 0 | In Hesper: `kw_home.yml` and the campaign route | The way home on Hesper; nothing else changed | `run_campaign.sh` |
| 1 | `route_slice1.yml`, `w1_seeds.yml`, `w1_ambush_lines.yml` | G1; seed caps through a refill; who speaks after a drop and a burst | `slice_route.yml` |
| 2 | `route_spring.yml`, `w2_wells.yml`, `w2_structures.yml` | G2; daily marks; a broken structure runs its event | `vw_wells_casks.yml` |
| 3 | `route_autumn.yml`, `w3_regard.yml`, `w3_water.yml` | G3; the Regard hurts by resistance and stops on QBit 121061; valves and breath | `vw_storm_crown.yml` |
| 4 | `route_midsummer.yml`, `campaign_route.yml`, `w4_year.yml` | G4; the whole planet; night, relations and the chart after the Year | `campaign_route.md`; `hesper/tools/gen_campaign.py` |
| Each gate | Lane L's copy of `vo_lantern_lines.yml`; the audio-trace check (10.20) | Each line once, no overlap, one reaction for three ambushes | `vo_lantern_lines.yml` |
| 5 | `make_finished_mm7.yml`, `make_finished_mm8.yml`, `fights_<party>.yml`, `maw_route.yml`, `solo_route.yml`, `coop_deck.yml` | G5 | `make_finished_mm6.yml`; `hesper/lanes/KB.md` section 4; `mg_maw_load.yml` for a MAW game; `tests/scenarios/README.md` "Co-op scenarios" |

The finished MM6 save: `output/hesper_hive/review/calibration/r1-play/saves/hh_finished_mm6.oysav` (the one
`run_campaign.sh` copies into its run folder). `output/` is not kept by git: if the save is gone, run
`make_finished_mm6.yml` again. A route loads it with `load_game: {path: saves/<name>.oysav}` from the run's own
`--user-data` folder.

## G. Baseline coverage

| Baseline file | What of it is yours | Wave |
| --- | --- | --- |
| `systems/progression.md` | Ids (11), `world.yml`, refill, death and bolster rows (8), travel (4), the Lantern on two planets (7), the chart's data and Hesper's three texts (6), grafts that teach (9) | 0, 1; the third beacon and death point 3 |
| `systems/cradles.md` | Every rule, state and text; fifteen literal `SetSprite` rows; 28 seeds | 0 on the test map; beds live in 1, 2, 3; beds 4 and 5 in 5 |
| `systems/directives.yml` | 27 Directives, 5 kills, about 95 lines, the home box, regions, the Web entry | Listed per wave in W.md |
| `systems/items.yml` | 47 items, the Livery set, three grafts, MAW bases | Rows in 0; each plays in the wave its source stands in |
| `systems/ENGINE_WORK.md`, `BUILD_ORDER.md` | Requests to lane E; your order | All |
| `combat/monsters.yml` | 174 rows, missiles, factions, relations, shields, modifiers, seed drops, 29 scripts | Rows in 0; scripts as in F |
| `combat/placement.yml` | Spawn slots, `party_near`, sweeps, banks, the hand-off per map | 0, then each map's wave |
| `combat/ambushes.yml` | 41 ambushes: the ship's lines, the free window, the second drop form | 0 (the proof room), then each map's wave |
| `combat/maw_balance.yml`, `tools/derive.py` | MAW bands, bosses and exclusions; the desk check | 0; corrected in 5 |
| `world/environment.yml` | 16 hazards, 4 wells, 15 kinds of thing to use: the Lua of each one whose `state` names Lua, the rows of each that is a `prop` | The wave of its map |
| `world/breakables.yml` | The Lua calls of broken things (the map lanes write the events); the retiring stand-in rows | 1 indoors; 2 on the decks with W-9 |
