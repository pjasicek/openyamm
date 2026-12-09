# Implementation

Summary: the campaign is the world package `assets_dev/worlds/kreegan/`: its own start card, id ranges, death
rule and 55 map rows named `kg_` plus the MM6 stem. A normal MM6 game reads none of it. M0 to M2 use plain copies
of the nine maps they need, the Hive among them; M3 brings the **base map** feature (a row that borrows another
map's geometry), the full set of maps and the rebuilt Hive. Friend and foe is one declaration in the campaign's
shared script. All chapters' engine work is merged here: 36 items, 10 of size M and 31 of size S, none L; 24 are
required. Shared Lua and tools are 9 pieces; content is about 1,100 table rows. Seven milestones, each playable,
about 54 weeks in all; M1 is the first that answers "is this fun".

Paths are relative to the repository root. Line numbers are those of 2026-12-08. This chapter decides ids and
file names.

## Requirements

| # | Requirement | How it is met |
|---|---|---|
| 1 | Same MM6 maps, another story, chosen at New Game by a card | Own map rows on MM6 geometry; own card |
| 2 | Standard rules now, MAW later | It is a world, not a ruleset; a ruleset lists the worlds it supports |
| 3 | A normal MM6 game is unaffected | No file under `worlds/mm6/` changes; Kreegan files have other stems |
| 4 | Unmounted or unused, no meaningful cost | Unmounted: nothing loads. Mounted: 55 map rows and small tables |
| 5 | Saves stay valid | No save format change; Kreegan map states have their own keys |

## Packaging

Decided in README.md: a world package. The options that were compared:

| Option | Why not |
|---|---|
| Ruleset | A game has one ruleset, kept in the save (`game/maps/SaveGame.h:52`), so MAW could never be played with it |
| Quest-bit gates inside MM6 | Every gate sits in the normal game's scripts; scene overlays have no condition (`game/maps/SceneOverlayPaths.cpp`); both stories share one saved state per map |
| Named mod | Chosen per launch, not kept in the save, engine-table rows only, no Android (`devdocs/NAMED_MODS.md`) |
| `rulesets/maw/worlds/<w>/` | One ruleset's numbers for a world. It is what MAW adds later for this world |

- **How a map row finds its files.** `MapStats::findByFileName` gives the row. `MapAssetLoader` looks for the
  row's file name in `worlds/<worldId>/maps` (`game/maps/MapAssetLoader.cpp:4419`) and builds every side file from
  the same stem (lines 4780 to 4802). The script is `events/maps/<stem>.lua`. There is no alias today.
- **Plain copies first.** M0 to M2 copy the nine MM6 maps they use (about 60 MB with three outdoor lighting
  bakes). All of MM6 would be 292.5 MB and would miss later MM6 fixes.
- **Base map (E1) before the full set**, in M3. `map_stats` gets column 35, `base_map`. The `.odm` or `.blv`,
  and each of `.nav`, `.render`, `.lighting`, `.lamps`, `.landshade` and `terrain_decorations/<stem>.yml`, come
  from the base unless the row ships its own. Scene, overlays, cinematics, script, saved-state key and layout
  identity are always the row's own. Lookups keyed by the map's world (textures, palettes, sky, tile set, the
  MM6 light fix at `MapAssetLoader.cpp:211`) use the base's world. Errors at load: base missing, other
  extension, a base with a base, base's world not in `dependencies`.
- **Stems.** `kg_` plus the MM6 stem. Never an MM6 stem plus a suffix: `hive_x.lua` is read as an overlay of
  MM6's `hive`, because all mounted worlds' `maps/` and `events/` folders are merged
  (`engine/AssetFileSystem.cpp:1705`). MM6's own overlays therefore do not reach the `kg_` maps.
- **`kg_hive`** in M0 to M2 is a plain copy of MM6's `hive.blv`, with the cast placed by its story script. In
  M3 the Map Studio rebuild (`devdocs/map_studio/briefs/mm6_hive`) with HUB.md's doors and rooms replaces it under
  the same name; it has no base map. HUB.md's battle markers are needed only by M4 (the five on `6t6`) and M6
  (three on `outa1`, three in the Hive). MM6's `hive.blv` is untouched.

### Where scenes and scripts come from

`tools/kreegan/build_world.py` (T1), like `tools/xeen/build_world.py`, writes for each map:

| File | Made from | Edited by hand |
|---|---|---|
| `maps/kg_<stem>.scene.yml` | MM6's scene and overlays, plus the map's **change file**: who is placed, groups of placed actors and spawn points, chest contents, markers | The change file only |
| `events/maps/kg_<stem>.lua` | MM6's exported script and overlays, exits pointed at `kg_` stems, human houses and talk dropped | Never |
| `events/maps/kg_<stem>_story.lua` | Written by hand: the entry's events (`ReplaceMapEvent`, `RegisterMapOnLoadEvent`) | Yes. This is the "overlay script" of the dungeon chapters |

### Models

MM6's devil and human models are used as they are: the package depends on `mm6`. Each `hh_` model that HUB.md
gives the Hive's cast (`hh_pitlord`, `hh_forgemaster` and the rest) is installed a second time from its accepted
source GLB, under this world's own name:
`tools/install_model.py assets_source/worlds/hesper/models/hh_<name>.glb --world kreegan --name kg_<name>.glb`.
The tool writes the source to `assets_source/worlds/kreegan/models/` and the cooked runtime copy to
`assets_dev/worlds/kreegan/models/` (`tools/install_model.py:4-13`); each attachment GLB goes the same way, and
the binding goes in this world's `models/actors.yml` (`devdocs/agents/ASSET_GENERATION.md`, "Installing 3D
models"). Nothing is copied from `assets_dev/worlds/hesper`, and nothing then needs Hesper mounted.

No new art is made before M1 is judged: the party's look in the world is MM6's own devil models, the cast is
Hesper's, and icons, spell pages and portraits are borrowed existing ones.

## Friend and foe: one mechanism

**`SetLocalFactionRelations`, called once at the top level of `events/common/kreegan_common.lua`.**

- A world's common scripts are put in front of every map script of that world: `kreegan_common.lua` first, then
  the other `kreegan_*.lua` of that folder by name (`game/data/MapScriptSources.h:62`,
  `game/data/GameDataLoader.cpp:5771, 5806`). One call covers every `kg_` map and no other map.
- The game reads the cells when the map loads, before actors take their starting hostility, and they replace
  `hostile.txt` while the map is loaded, toward the party and between factions (`GameDataLoader.cpp:5822`,
  `game/tables/MonsterTable.cpp:1561-1645`). A faction is (monster id - 1) / 3 + 1; any id works, the
  campaign's own rows included.
- The list: relation 0 toward the party for factions 164 (Baa clergy, 490-492), 167 and 168 (devils,
  499-504), 205 (Baa's followers, 613-615), 216 and 218 (the Queen and the Reactor) and the campaign's Hive rows; a
  positive cell for every human family the table has at 0 (peasants, the MM7 and MM8 defenders) and for the
  campaign's own enemies. Wild monsters are hostile in `hostile.txt` already. T1 writes the list from one file.
- **It is a declaration, not a call.** It is read once from the script's metadata
  (`game/events/ScriptedEventProgram.cpp:671`). Calling it in an on-load event, or behind a quest bit, does
  nothing, and no map calls it again.
- **What changes in play** uses run-time calls, repeated by the map's on-load event from quest bits:
  `evt.SetMonGroupBit(group, MonsterBits.Hostile, on)` for a lair or a garrison, `evt.SetMonsterRelation` for a
  whole family (saved with the map, `game/maps/SaveGame.cpp:3646`), `evt.TurnGroup` for allies in a battle.
  Monsters from a spawn point keep the point's group (`game/outdoor/OutdoorWorldRuntime.cpp:4529`,
  `game/indoor/IndoorWorldRuntime.cpp:27575`); the change file gives a lair's points and placed actors one group.
- `relations.yml` is not used: it accepts only ids of the world's own monster range
  (`game/tables/MonsterRelationAddOns.cpp:141`), and devils and Baa's people are MM6 rows.

## What the package contains

```
assets_dev/worlds/kreegan/
  world.yml              id kreegan, dependencies [mm6], idRanges, tableContributions, terrainTileset mm6,
                         partyDeath {map kg_hive.blv, keepGold, when, otherwise}, autosave arrival,
                         objectives [122001, 122002, 122003, 122004], noTeleportQBit 122005 (E14),
                         mount: on_request until release
  data_tables/
    map_stats.txt        55 rows; base_map filled from M3
    continent_settings.txt, new_game_continents.yml      continent 10 and the card
    town_portal_switch.txt                                the Hive Gate group
    monster_data.txt, monster_descriptors.txt, english/place_mon.txt
    items.txt, item_effects.txt, implants.txt, vendors.txt, vendor_stock.txt
    house_data.txt, npc.txt, npc_topic.txt, npc_greet.txt, teacher_topics.txt, sounds.txt
    english/quests.txt, awards.txt, autonote.txt
  modifiers.yml, behaviors.yml, behaviors/               boss scripts
  maps/                  kg_<stem>.scene.yml; geometry only for kg_hive and plain copies
  events/common/         kreegan_common.lua (L1), kreegan_battle.lua (L2, the battle helper of BATTLES.md),
                         kreegan_towns.lua (L3), kreegan_queen.lua (L4), kreegan_grafts.lua (L5)
  events/maps/           kg_<stem>.lua (generated), kg_<stem>_story.lua (by hand)
  models/, icons_x2/, audio/
```

Engine scope, in `assets_dev/engine/`: the race, the five classes, the three skills and the 33 spells.

**The `objectives` list** in `world.yml` is the four act starts, in order (STORY.md, "What starts each act").
A `vendor_stock` row waits for a count of them (`min_objectives`), and the count is the act less one. The second
Molt is not in the list.

| Count | Quest bit | Set when | Opens |
|---|---|---|---|
| 1 | 122001, Act 2 begins | The first character takes the first Molt | Expert books, Hardened grafts |
| 2 | 122002, Act 3 begins | The second meeting with the Four has ended | Master and Grandmaster books, Elder grafts |
| 3 | 122003, Act 4 begins | The defence of the fourth crystal has ended | Royal grafts |
| 4 | 122004, Act 5 begins | The Queen's topic "Let them come" is taken | Nothing in a shop |

## Ids

| Domain | Kreegan range | Nearest taken |
|---|---|---|
| maps | 9401-9499 | Kore 9301-9399 |
| continent | 10 | Kore 9 |
| qbits | 122000-122999 | Kore 121000-121999 |
| monsters | 13000-13999 | Kore 12000-12999 |
| items | 14000-14999 | Kore 13000-13999 |
| objects | 25000-25999 | Kore 24000-24999 |
| decorations | 6001-6999 | Kore 5001-5999 |
| sounds | 47000-48999 | engine ends 46801; 50000-65535 is full |
| placed monster names | 701-899 | Kore 601-699 |
| awards | 701-799 | Kore 601-699 |
| autonotes | 7001-7999 | Kore 6001-6999 |
| npcs | 6201-6599 | Kore 6101-6199 |
| npc topics | 52000-53999 | Kore 51000-51999 |
| transitions | 6201-6299 | Kore 6101-6199 |
| houses | 5001-5199 | Xeen 4001-4999 |
| race | 12 | Lizardfolk 11 |
| classes | 65 Spawn, 66 Warrior, 67 Warlord, 68 Herald, 69 Hierarch; kind 21 | MAW 53-64, kinds 17-20 |
| skills | 49 `HellfireMagic`, 50 `BroodMagic`, 51 `VoidMagic` | Implants 48 |
| spells | Hellfire 201-211, Brood 212-222, Void 223-233 | engine 1-132 |
| `character_data.txt` rows, NPC pictures, voice sets | 83+, 8047+, 98+ | Lizardfolk 79-82, 8043-8046, 97 |

Blocks inside the ranges:

| Range | Block | Use |
|---|---|---|
| items | 14000-14199 | Grafts, in GRAFTS.md's order (its `K` is 14000) |
| | 14200-14299 | Trophies and prizes |
| | 14300-14332 | Spell books: 14300 + spell id - 201 |
| | 14400-14449 | Quest items: 14400 Dragoons' Strongbox, 14401 Sulman's Seal, 14402 the Evil Crystal |
| monsters | 13000-13059 | Broodlings (13000-13002), Hive people, scenery |
| | 13060-13299 | Town commanders, generals, elites |
| | 13300-13399 | The Four, Falagar, siege and wave rows |
| | 13400-13499 | Dungeon bosses |
| qbits | 122000-122049 | 122001-122004 the act starts; 122005 "the gate is shut" (E14); Molts, battle results |
| | 122050-122099 | Hive Gate destinations |
| | 122100-122299 | Towns: fallen, each boss dead, stables, council seats |
| | 122300-122599 | Dungeon quests, choices, Voice lines said |
| houses | 5001-5019 Hive; 5020-5049 Baa nests and `6t6`; 5050-5149 town nests; 5150 Temple Baa in a standing town | |

A monster family is three ids starting at 3k + 1 (13000, 13003, ...), because the faction comes from the id. Monster
ids must stay below 32768 (`game/gameplay/GameplayActorService.h:216`). A door that pays once is a map variable,
not a quest bit.

## What the engine already does

| Need | How | Path |
|---|---|---|
| A start card from a world | `new_game_continents` table contribution | `assets_dev/worlds/xeen/world.yml`, `engine/ui/gameplay/continent_selection.yml` |
| Start indoors at a set place | The continent row's death map 1 and position; MM9 starts in `bootcamp.blv` | `game/app/GameApplication.cpp:16293` |
| A dead party wakes at the Hive | `partyDeath` in `world.yml` | `GameApplication.cpp:19115` |
| It keeps its gold | `partyDeath.keepGold` | `game/content/ContentManifest.h:46`, `GameApplication.cpp:19326` |
| A death that loses the game (the siege inside) | `partyDeath.when` and `otherwise`, with `autosave: arrival` | `ContentManifest.h:36-49, 229` |
| Kreegans need food | A rest costs food in every world; Tavern rows sell it | `game/gameplay/GameplayScreenRuntime.cpp:4061` (`restFoodRequired`), HUB.md |
| Human houses barred | The generated script has no `evt.EnterHouse` for them | T1 |
| Training with no level limit | A `Training` row with 65535 in Notes(2), as Xeen's house 4804 | `game/tables/HouseTable.cpp:781` |
| Classes as data | `class_extra.txt` rows (id, Kind, Step) | `game/tables/ClassSkillTable.cpp:208` |
| Molts | `evt.SetPlayerClass` from a topic | `game/events/EventRuntime.cpp:8985` |
| The Voice without recordings | `evt.PlayVoiceLine(text, "")` shows the line and queues it | `EventRuntime.cpp:6984` |
| The Hive Gate list of 19 | The Town Portal table takes a world's group and has no limit of six: the loader keeps every row and the screen draws every row at its own place | `GameDataLoader.cpp:3851`, `game/tables/MergedBaseTables.cpp:2922`, `game/ui/GameplayPartyOverlayRenderer.cpp:5155` |
| One quest bit per destination | The row's QBit column | `assets_dev/engine/data_tables/town_portal_switch.txt` |
| Maps where the gate never works | `noTeleportMaps` in `world.yml` (Town Portal and Lloyd's Beacon) | `ContentManifest.h:318` |
| Fixed shop stock opened by story points | `vendor_stock` rows with `min_objectives`; `objectives` in `world.yml` | `HouseTable.cpp:1018`, `ContentManifest.h:239` |
| Grafts as items | A world's `implants` table over items of its own range | `devdocs/hesper/IMPLANTS_SPEC.md` |
| Waves, allies, orders | `evt.SummonMonstersById`, `evt.TurnGroup`, `evt.MoveActorTo` | BATTLES.md |
| Up to five characters | `Party::MaxMembers = 5` | `game/party/Party.h:1232` |
| No save format change | Class and skills are saved by name, spells as ids, race as a number | `Party.h:89, 105, 149, 165` |
| MAW later | The ruleset's `worlds:` list; `rulesets/maw/worlds/kreegan/balance.yml` | `engine/rulesets/maw/ruleset.yml` |
| Hidden until ready | `mount: on_request`, `--mount-world kreegan` | `engine/AssetFileSystem.cpp:259`, `game/app/main.cpp:70` |
| Translation | A world's text goes to its own template, `kreegan.pot` | `devdocs/LOCALIZATION.md` |

Keeping gold on death and needing food are therefore not new work.

**The Hive Gate, sized.** Twenty rows (the Hive and HUB.md's 19 destinations) fit one 640 by 480 page; no paging
is needed. Data: one group for continent 10 with 20 rows. Art: one map of Enroth and 20 hover icons. Code: E13 only. Without E13 the group would
get a button on every other game's Town Portal screen, because the screen offers every continent that has
destinations (`game/ui/GameplayUiRuntime.cpp:606-724`), and a Kreegan's screen would offer the other continents.

## New engine work

Save version stays 209 (`game/maps/SaveGame.cpp:30`): no item below adds a saved field.

### Engine code (C++)

"Required" has no free fallback. The other cells name the fallback. N numbers are GRAFTS.md's. Numbers are never
reused: E25 (a graft's ranged attack) left with GRAFTS.md's N10.

| Id | Item | New work | Where | Needed by | Required? |
|---|---|---|---|---|---|
| E1 | Base map | **M** | `game/tables/MapStats.cpp`, `GameDataLoader.cpp:2287`, `MapAssetLoader.cpp` (4419, 4780-4802, 211, 1466), `game/maps/TerrainTileData.cpp:115`, `tools/lighting/stale_bakes.py` | This chapter | From M3; plain copies before |
| E2 | Card limits: a card names its only races and classes; a race shows only on cards that name it. Opt-in: the engine cards carry lists that are ignored today | **S** | `game/ui/screens/NewGameScreen.cpp:784`, `MergedBaseTables.cpp:786` | README | Required |
| E3 | Race 12 | **S** | Data of commit `c2e0f2d733`; `game/coop/CoopBodies.cpp`, `game/gameplay/GameMechanics.cpp` | CLASSES | Required |
| E4 | Five classes; a Parent column in `class_extra.txt` that promotions and `IsAtLeast` follow | **S** | `game/party/SkillData.cpp`, `ClassSkillTable.cpp:580, 839` | CLASSES | Required |
| E5 | Doll type 6 with a Gauntlets column (N5) | **S** | `doll_types.txt`, `game/tables/CharacterDollTable.cpp:162`, `GameMechanics.cpp:894` | CLASSES, GRAFTS | Required |
| E6 | Claws. For the Kreegan race the unarmed blow uses the fitted Talons' dice and bonus (N2), adds Unarmed level x 0/1/1/2 and recovers like a one-handed sword (90 ticks). Claw hit effect and arms as the dragon's | **M** | `game/rules/ClassRules.cpp`, `GameMechanics.cpp:1135, 1366, 1864`, `game/gameplay/GameplayActionController.cpp:246`, `game/render/FirstPersonViewModel.h:154` | CLASSES, GRAFTS, BALANCE | Required |
| E7 | Skills 49 to 51 | **M** | `SkillData.cpp/.h`; 35 files list the nine schools | CLASSES, SPELLS | Required |
| E8 | Spell ids 201 to 233 and their rows | **S** | `game/party/SpellIds.h`, `SpellSchool.cpp`, `spells.txt`, `spell_fx.txt` | SPELLS | Required |
| E9 | Shop ledger: school tabs and rank line for the new ids | **S** | `game/ui/HouseShopLedger.cpp:20, 128` (nine schools, spells 1 to 99) | SPELLS | From M2; before it the books are listed without tabs |
| E10 | Graft sockets by race: an `implants` table may name a race; panel, button and skill show for that race only (N8) | **S** | `game/party/Party.cpp:2090, 2356`, `GameDataLoader.cpp:5078` | GRAFTS, README | Required |
| E11 | "Casts as": a spell row names the spell whose mechanic it uses | **M** | `game/party/PartySpellSystem.cpp`, `Party.cpp`, `game/gameplay/GameplayActorService.cpp` | SPELLS | Required |
| E12 | Three spell book pages; a Kreegan's book shows only these | **M** | `game/ui/SpellbookUiLayout.cpp`, `ui/gameplay/spellbook.yml` | SPELLS | Required; two pages in M1, the third in M2 |
| E13 | Hive Gate: a private Town Portal group (shown alone, offered to no other game), opened by the spell and by a map event | **S** | `GameplayUiRuntime.cpp:606`, `MergedBaseTables.cpp:2922`, `EventRuntime.cpp` | SPELLS, HUB | Required |
| E14 | "The gate is shut": one quest bit, named by `world.yml` (`noTeleportQBit`, 122005). While it is set the Hive Gate spell and Beacon refuse; the Hive's ring checks the same bit in its script. Scripts set and clear it; there is no other switch | **S** | `townPortalBlock` and the two `allowsLloydsBeacon` checks, `PartySpellSystem.cpp:339, 1925, 2706`; `ContentManifest.h:318` | BATTLES, SPELLS, DUNGEONS_LATE | Required |
| E15 | Six spell cases: Blink, Purge, Ward, Burning Claws as Fire, Hatch's creatures, Beacon marks by Void | **S** each | `PartySpellSystem.cpp`, `Party.cpp`, `game/party/LloydsBeaconRuntime.cpp` | SPELLS | Required, each with its spell: Purge and Ward in M1, Blink and Hatch in M2, the other two in M4. Until then Burning Claws adds plain damage |
| E16 | Topic kind "teach the next rank of this skill" | **S** | `game/gameplay/MasteryTeacherDialog.cpp:627`, `teacher_topics.txt` | CLASSES, HUB | Required |
| E17 | Training tier from the class's step | **S** | `game/items/PriceCalculator.cpp:73` | CLASSES, BALANCE | Else all five classes pay tier 1 |
| E18 | Script call that sets a character's face, doll and voice | **S** | `Party.cpp:1157` | CLASSES | Else the look does not change at a Molt |
| E19 | Graft part `flat`: a fitted graft applies its `item_effects` row (N1) | **M** | `Party.cpp:72, 10196`, `game/tables/ItemTable.h:88` | GRAFTS | Required |
| E20 | Claw hits take added damage and slaying from fitted grafts (N3) | **M** | `game/items/ItemEnchantRuntime.cpp:2182` | GRAFTS | From M3; such grafts are not sold before |
| E21 | Graft names and panel art from the package (N4) | **S** | `SkillData.cpp:310`, `game/party/ImplantSocket.h:29`, `ui/gameplay/character.yml:1887` | GRAFTS | Required |
| E22 | The Fleshwright as a fixed-stock vendor: a scenario, and what it shows missing (N6) | **S** | `HouseTable.cpp:961`, `game/gameplay/HouseServiceRuntime.cpp:991` | GRAFTS | Required |
| E23 | `NoSell` item flag (N7) | **S** | `HouseServiceRuntime.cpp:1667` | GRAFTS | Required |
| E24 | A kill that gives no experience grows no graft (N9) | **S** | `IndoorWorldRuntime.cpp:16480`, `OutdoorWorldRuntime.cpp:19745` | GRAFTS | Else bell kills grow grafts |
| E26 | `experience` field on `evt.SummonMonstersById` | **S** | `game/gameplay/GameplayMonsterSpawn.h` | BATTLES, TOWNS | Else wave rows with no experience |
| E27 | Spawn points of a fallen map roll Baa's people | **S** | Map spawn code | TOWNS | Optional. The plan is the script: on load it hides and replaces them. Decided after M1 |
| E28 | Summoned families that no map places get their models: check, else a preload list | **S** | Actor model loading | TOWNS | Required if the check fails |
| E29 | A ward that heals allies | **S** | `game/gameplay/ActorBehaviorRuntime.cpp` | TOWNS | Else two bosses lose a signature |
| E30 | Outdoor actors with a script order join the active set first | **S** | `OutdoorWorldRuntime.cpp` (`selectOutdoorActiveActorMask`) | BATTLES | Else spawn within 4,500 units |
| E31 | A health floor for a boss | **S** | `ActorBehaviorRuntime.cpp` | BATTLES | Else the kill hook is the recall |
| E32 | Objective bar on the HUD | **M** | HUD draw list (`devdocs/HUD_RENDERING.md`) | BATTLES | Else status text |
| E33 | Order "attack that actor" for MM6 monsters | **M** | Both world runtimes, `game/gameplay/GameplayActorAiSystem.cpp` | BATTLES | Else `evt.TurnActor` |
| E34 | Monsters damage a destructible | **M** | Both world runtimes | BATTLES | Else meters |
| E35 | Arena opponent pool as a list | **S** | `game/gameplay/ArenaRuntime.cpp`, `zarena_1.scene.yml` | DUNGEONS_MID | Else an id range without devils |
| E36 | Map Studio: a prop as an event source; talkable friendly actors in a project | **S** | `openyamm-studio/` | HUB | Required from M3, for the rebuilt `kg_hive` |
| E37 | A `boss` monster refuses Dominate. Hold needs nothing: the modifier already cuts it to a few seconds | **S** | `game/rules/SpellRules.cpp:210`, `game/gameplay/GameplayActorModifiers.cpp:1345` | SPELLS, README | Required, with Dominate in M4 |

Merged duplicates: the gauntlets switch (CLASSES, GRAFTS N5) is E5; the claw rules (CLASSES, BALANCE, GRAFTS N2)
are E6; "teach the next rank" (CLASSES, HUB) is E16; the training tier (CLASSES, BALANCE) is E17; the gate bit
(BATTLES's map switch, SPELLS's own bit, the Alamos flag of DUNGEONS_LATE) is E14; the gate list and its opening
(SPELLS, HUB) are E13.

### Shared Lua and tools (written once, no engine change)

| Id | Piece | Size | Needed by |
|---|---|---|---|
| L1 | `kreegan_common.lua`: the stance, quest-bit names, the Voice, act gates, hatching gifts | S | All |
| L2 | `kreegan_battle.lua`: stages, orders, meters, the 24-enemy limit (about 300 lines) | M | BATTLES, TOWNS |
| L3 | `kreegan_towns.lua`: bell, barred doors, loot once, posts, bosses dead for good, stables, fallen state | M | TOWNS |
| L4 | `kreegan_queen.lua`: Molts, waiting rewards, siege orders | S | CLASSES, HUB |
| L5 | `kreegan_grafts.lua`: drops, conversion topics, ten kills for a boss | S | GRAFTS |
| L6 | A yield behaviour: a leader stops the fight and talks; vassal state | S | DUNGEONS |
| L7 | Clocks: timed quests | S | DUNGEONS |
| T1 | `tools/kreegan/build_world.py` and the change-file format | M | All |
| T2 | Checks: id ranges, stale outputs, the stance list, every map has a script (without one it gets no stance), every exit leads to a `kg_` map | S | This chapter |

### Content

| Kind | Rows | Source |
|---|---|---|
| Map rows | 55 (15 outdoor, 40 indoor); MM6's 11 test rooms are left out | Dungeon chapters, HUB |
| Generated scenes and scripts, change files, story scripts | 55 of each | T1 |
| Monster rows | About 100: 50 town bosses and elites, 17 for the Four and Falagar, about 8 siege rows, about 12 new dungeon bosses (the other bosses are MM6 rows with a placed name), 3 Broodlings, about 10 Hive people | TOWNS, BATTLES, dungeons, SPELLS, HUB |
| Placed names | About 110 | The same |
| Boss behaviour scripts and `modifiers.yml` entries | About 60 | TOWNS, dungeons |
| Items | About 180: 102 grafts, about 31 trophies, 33 books, about 12 quest items | GRAFTS, SPELLS, dungeons |
| `item_effects`, `implants` rows | About 100, about 150 | GRAFTS |
| Vendors, stock rows | 4; about 80 (27 grafts, 33 books, the Renderer, the quartermaster) | GRAFTS, SPELLS, HUB |
| Houses | About 70: Hive 6, three Baa nests 12, `6t6` 5, eleven town nests 44, Temple Baa 1 | HUB, TOWNS |
| NPCs, topics | About 25 new; about 80 topics, 16 of them "teach the next rank" | HUB, CLASSES, dungeons |
| Spells; classes; race | 33; 5 rows in five tables; 1 | SPELLS, CLASSES |
| Hive Gate rows | 19 | HUB |
| Quest bits | About 300 of 1,000 | All |
| Journal quests, awards, autonotes | About 40, 10, 20 | Dungeons, STORY |
| Voice lines | About 110, text only at first | Dungeons |
| Town data | 11 bell zones, 14 circles with the castles, about 250 doors, 9 stables | TOWNS |
| Battles | 11 bells, 4 meetings | BATTLES |
| Map work | `kg_hive`: a plain copy with a scripted cast in M0 to M2; the rebuild's 12 edits, about three weeks, in M3. Markers on `6t6` (M4), on `outa1` and in the Hive (M6), and on 11 towns | HUB |
| Art, not sized here, none before M1 is judged | Race dolls, faces and voices; 75 spell page images; about 135 graft icons; 15 portraits; the gate map and 19 icons; the card; films | SPELLS, GRAFTS, HUB |

### Totals

| | S | M | L | About |
|---|---|---|---|---|
| Engine, required (24 items; E15 is six pieces) | 22 | 7 | 0 | 11 weeks |
| Engine, with a free fallback (12 items) | 9 | 3 | 0 | 5 weeks |
| Shared Lua and tools (9) | 6 | 3 | 0 | 4 weeks |
| Content | | | | About 1,100 table rows, 300 quest bits, 110 hand-written scripts and change files, 60 boss scripts |

## Build order

Each milestone ends in something a person can play. Weeks are one person's, art not counted.

| | The player can | Engine | Lua, tools | Content | About |
|---|---|---|---|---|---|
| **M0** Walking skeleton | Pick the card, make one to five Spawn, wake in the Hive, hear the Queen, take one topic, walk out among friendly devils at Sweet Water, fight a few placed test monsters with the engine's plain unarmed blow (claws are E6, in M1), die and wake at home with the gold | E2, E3, E4 (Spawn), E5 | L1 | Package, card, continent row; `kg_hive` and `kg_outa1` as plain copies with hand-edited scenes; the Queen placed by script; the cast's models installed from Hesper's sources | 2 weeks |
| **M1** Act 1 without Molts | Claws that grow with Talons; buy, fit and grow Soft grafts; learn the Basic spells of Hellfire and Brood, Mend among them; train, heal, eat and sell at home; "The lost letter" and "First nest"; raid New Sorpigal, ring its bell, kill its captain, see it fall and use it as a nest | E6, E7, E8, E10, E11, E12 (two pages), E15 (Purge, Ward), E16, E19, E21, E22, E23, E28; if wanted E24, E26 | L2, L3, L5, T1 for three maps | `kg_oute3`, `kg_6d01`, `kg_6d02` as plain copies; the cast and the six Hive houses placed by script in the copied Hive; three teachers; 20 Soft grafts; eight books; about 12 monster rows; the Queen's gate is a plain map move until E13; no new art | 11 weeks |
| **M2** First Molt and the Four | Walk to Castle Ironfist's region, open the second nest, meet the Four on the road and be driven off, win the strongbox, choose Warrior or Herald; Void, and all three schools to Expert; the Hive Gate list | E4 (Parent), E9, E12 (third page), E13, E15 (Blink, Hatch); if wanted E17, E18, E31 | L4 | `kg_outd3`, `kg_6t1`, `kg_6d03`, `kg_6d06` as plain copies; Hardened grafts; the 13 spells beyond M1's eight | 6 weeks |
| **M3** Act 2 | Every map of Enroth can be entered. The rebuilt Hive with its doors and rooms. The Supreme Temple as second home, Soar, landings, the Arena, three council counters, the circus and the second meeting, Mist, Bootleg Bay and Darkmoor | E1, E20, E36; if wanted E27, E35 | L6, L7, T1 for all 55 maps, T2 | The rebuilt `kg_hive` with HUB.md's 12 edits replaces the copy; the other eight copies become base-map rows; Act 2's entries and three towns | 13 weeks |
| **M4** Act 3 | Second Molt, the three castle crystals, the Superior Temple, four more towns, the defence of the fourth crystal | E14, E15 (Beacon marks, Burning Claws as Fire), E37; if wanted E29, E32, E34 | | Act 3's entries; Master and Grandmaster books, Elder grafts; HUB.md's five markers on `6t6` | 9 weeks |
| **M5** Act 4 | VARN, Free Haven's fall, the Oracle, the Control Center, Archibald, Castle Ironfist | None new | | Act 4's entries; Royal grafts; the generals | 7 weeks |
| **M6** The siege | "Let them come", the battle at Sweet Water and inside the Hive, three endings, play after victory | If wanted E30, E33 | | HUB.md's markers on `outa1` and in the Hive; films; `kreegan.pot`; remove `mount: on_request` | 6 weeks |

**M1 is the first milestone that answers "is this fun".** It has the three things the design stands on: a body
that fights with claws and grows by grafts, a home, and a town raid from first bell to fall. It costs about 13
weeks with M0 and needs 16 of the 24 required engine items and two of E15's six pieces. It is judged on borrowed
art. If it is not fun, stop there: nothing after it changes how the game plays, only how much of it there is.

Order rules that the table follows:

- E1 lands with T1's full run, so no map is brought in twice.
- E7 is done once for all three skills in M1; only pages, books and art come school by school.
- The rebuilt Hive opens M3: E36, then HUB.md's 12 edits. Nothing in M0 to M2 waits for Map Studio.
- The world keeps `mount: on_request` until M6, so no release ships a half-built campaign.

## Test plan

Unit tests (doctest, `openyamm_unit_tests`):

- Base map: the column parsed; each error refused; state key and layout identity are the row's own.
- Card limits: the Hive card offers only Kreegan and Spawn; every other card offers what it did before.
- Classes: Spawn leads to Warrior and Herald; Warrior to Warlord only; a Hierarch is at least a Herald, never a
  Warrior.
- Doll type 6 refuses gauntlets and accepts rings and an amulet (pattern: `tests/InventoryEquipRegressionTests.cpp`).
- Claws: damage and recovery at CLASSES.md's five checkpoints; a Monk's and a dragon's numbers unchanged.
- Grafts: `flat` at both stages; sockets by race; Hesper's cases in `tests/ImplantTests.cpp` unchanged.
- "Casts as": a renamed spell has its base spell's effect and its own cost, rank and damage type.
- The Town Portal table: a private group is offered to no other continent.
- Dominate is refused by a `boss` monster; another monster's result is unchanged.

Headless scenarios in `tests/scenarios/kreegan/` (steps as in `tests/scenarios/README.md`):

| Scenario | Checks |
|---|---|
| `new_game_hive.yml` | `new_game_flow` on `kg_hive.blv`; class Spawn; hatching gifts given once |
| `stance.yml` | Devils and Baa's clergy not hostile, peasants and guards hostile on `kg_oute3` (pattern: `mm6_new_sorpigal_local_faction_relations.yml`) |
| `death_wakes_in_hive.yml` | Killed on `kg_oute3`: on `kg_hive` with the same gold |
| `map_states.yml` | Change `kg_oute3`, save, load: kept; MM6's `oute3` in the same save untouched |
| `teach_next_rank.yml`, `molt_paths.yml`, `training_no_cap.yml` | One each |
| `fleshwright.yml` | Buy a graft, fit it, grow it; a unique cannot be sold |
| `bell.yml`, `fall.yml` | Bell rings in the zone and not under Shroud; reserve; the fall hides the humans and opens the nest doors |
| `gate.yml` | Ring and spell open the same list; a destination shows with its quest bit; with quest bit 122005 set the spell, the ring and Beacon refuse |
| `battle_turn_based_runner.yml`, `battle_turn_based_allies.yml` | BATTLES.md's two unchecked cases |
| Every map (generated) | Load, one second, leave by the first exit to a `kg_` map |

MM6, MM7 and MM8 regression, with the world mounted and again without it:

- `tests/scenarios/mm6/` whole, `mm6_new_sorpigal_local_faction_relations.yml`, `worlds/*_roundtrip.yml`,
  `release/scenarios.txt`, `scene_overlays/run.sh`.
- An MM6 game: no Kreegan doll at creation, no Kreegan page on the Town Portal screen, no graft panel.
- `implants_hidden_without_hesper.yml` on a root that has neither Hesper nor this world.
- Startup time and memory at the title screen, both ways.
- The MM6 story playthrough once after E1 (a long check, `devdocs/agents/PLAYTHROUGHS.md`).

## Risks

| Risk | Note |
|---|---|
| Content is the larger half | About 1,100 rows and 55 maps against 11 weeks of required engine work. M1 limits the bet |
| Generated files fall behind MM6 fixes | Rerun T1; T2 lists stale outputs |
| A borrowed lighting bake does not match a changed scene | Ship an own `.lighting` for that map (about 15 MB) |
| Fixed lists of classes, skills and schools in many files | E7 is sized for it; one test per list |
| Stance depends on scene data | A placed actor's own hostile bit and the reputation code for groups 38 and 55 (`game/gameplay/ReputationRuntime.cpp`) decide over the declaration. T1 clears the bits and regroups the guards (TOWNS.md) |
| 48 active actors a party | BATTLES.md keeps 24 enemies and 16 allies |
| One more start card can shrink every card | When the cards are wider than their band, all shrink alike (`continent_selection.yml`); an approved screen changes |
| The rebuilt `kg_hive` depends on Map Studio | M0 to M2 use the copy and do not wait; E36 opens M3; the project is edited by hand (its `NOTES.md`) |
| A new actor in a scene resets that map's saved state | Place everyone from the start and hide by script (HUB.md); matters after release only. Replacing the copied Hive in M3 resets it once, before any release |
| MAW replaces `character_selection.yml` whole and has its own class and race files | Kreegan under MAW needs MAW's files; nothing here blocks it |
| Co-op | On-load events run for the host only (CO-111), which is how the Voice speaks; quests do not travel with a character (CO-50); "the party is at a place" must mean any player. Not designed here (`devdocs/plans/MULTIPLAYER_OPEN_ITEMS.md`) |

## Open questions

None. Decided by the lead: for M0 and M1 a Spawn borrows the dragon's doll picture, faces and voice in
`character_data.txt`. Its doll type (5 in `doll_types.txt`) already shows no equipment, and no new art is made
before M1 is judged.
