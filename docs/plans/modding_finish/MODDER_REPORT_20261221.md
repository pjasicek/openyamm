# A modder's report after v3.27 (2026-12-21): fix package

A player ported a personal content mod (format 2) and listed 13 bugs and suggestions on Discord. Every item was checked
against the code on 2026-12-21; the findings below carry the evidence (file:line as of that day: check them again).
The user asked for all of it as one package, split here into three parts that run at the same time in this tree.
Agents follow [AGENT_BRIEF.md](AGENT_BRIEF.md) (shared tree rules, builds, tests, report), with this file in place of
FINISH_PLAN.md for ownership.

Item 5 (scripts importing `util.map_export` after the `util/` → `tools/mm_export/` move) is already fixed: 122 scripts
import `tools.mm_export.map_export`.

## Parts and file ownership

| Part | Items | Owns |
|---|---|---|
| M1 engine: maps, events, translation, the Lua contract | 1a, 2, 3, 6, L | `game/maps/MapAssetLoader.*`, `game/maps/MapStats.*`, `game/outdoor/*`, `game/events/EventDialogContent.*`, `game/events/ScriptedEventProgram.*`, `game/content/ContentModMapAdditions.*`, `engine/Localization.*`, the `luaMoveToMap` part of `game/events/EventRuntime.cpp`, all of `game/events/ModLuaApi.yml`, `game/events/ModLuaApi.*`, `game/events/ModLuaSandbox.*`, `cmake/EmbedModLuaApi.cmake`, `docs/plans/MOD_LUA_API.md`, new test file `tests/ModderReportEngineTests.cpp`, new scenarios under `tests/scenarios/mods/` named `mr_*` |
| M2 engine: mod tables, houses, followers, saves | 1b, 7, 10, 11, 12, 13 (game side) | `game/content/ContentModTableCatalog.*`, `game/content/ContentModTables.*`, `game/content/ContentModSelection.*`, `game/data/GameDataLoader.*`, `game/tables/HouseTable.*`, `game/gameplay/HouseInteraction.*`, `game/app/GameplayScreenRuntime.cpp` (house entry), `game/ui/GameplayDialogueRenderer.cpp` (house picture), `game/ui/screens/LoadGameScreen.*`, `game/app/GameApplication.cpp` (content mod load checks), `game/app/GameSettings.*`, the follower functions of `game/events/EventRuntime.cpp`, `openyamm-studio/schema/mod2.schema.json`, `docs/NAMED_MODS.md`, new test file `tests/ModderReportTablesTests.cpp`, new scenarios `tests/scenarios/mods/mr2_*` |
| M3 Map Studio, docs, example | 1b (Studio side), 4, 8, 9, 13 (Studio side), L (Studio side), the portrait note, docs for every item | `openyamm-studio/**` except `schema/mod2.schema.json`, `docs/modding/**`, `examples/mods/bloodmoon_isle/**`, `tools/` files it adds |

`game/events/EventRuntime.cpp` is shared by M1 (`luaMoveToMap`) and M2 (follower functions) in separate regions:
read the file again just before each edit. M2's follower contract entries go into `ModLuaApi.yml` through M1: M2
writes them (with their signatures) under "Hand-offs" and M1 adds them; any sandbox change M2 needs (the `npcs` owned
domain) is M1's too. M3 waits for M2's table names and fields and M1's signature format (both written under
"Hand-offs" as soon as they are fixed) before it emits, checks or documents them.

## Items and findings

### 1. Outdoor maps of a mod have no edge (M1 default, M2 table, M3 Studio)
Bounds come only from a `map_navigation` row (`MapStats.cpp:788-806`) or an `outdoor_travels` row (±23143,
`MapStats.cpp:896-914`); mods can write neither (`ContentModTableCatalog.cpp:1465-1470`; a world row naming an unknown
map is a load error, `MapStats.cpp:780-785`). Without bounds the movement controller gets `nullopt`
(`OutdoorWorldRuntime.cpp:5485-5487`), `detectBoundaryBlock`/`clampPositionToBounds` do nothing
(`OutdoorMovementController.cpp:3018-3021, 3598-3601`); past the terrain `sampleOutdoorRenderedTerrainHeight` clamps to
the edge row (`OutdoorGeometryUtils.cpp:288-293`), an invisible floor. ODM v2 stores `terrainSide`
(`OutdoorMapData.h:280-301`); Studio's rule is `23143 * side / 128` (`openyamm-studio/core/OutdoorGrid.cpp:27`).
- 1a (M1): with no row, every outdoor map gets bounds of ±`23143 * terrainSide / 128`, computed in one place every
  consumer reads; the constant moves to `core/` and Studio uses it. First list which shipped outdoor maps (all worlds,
  Xeen, Hesper, arenas) have no row today and would gain an edge; report them, and keep the old behaviour only if one
  relies on it by design (say which and why).
- 1b (M2): a `map_navigation` mod table for the mod's own outdoor maps (min/max X/Y), merged before the navigation rows
  apply; (M3) `oymap mod pack` emits it from the build when a project sets bounds, and stops dropping
  `outdoor_travels` silently if M2 also makes that a mod table (optional: edge travel between a mod's maps; say if
  left out).

### 2. Entrance dialog title in English (M1)
`EventDialogContent.cpp:1269, 1273` take the map's `name`, and line 1313 calls plain `Engine::localize`; only the
"leave" line (1382) uses `localizeMapName` (`engine/Localization.cpp:583-602`, which finds `map:<stem>.name` in mod
catalogues). Use `localizeMapName(title, fileName)` after the video lookup (1291-1309), so "enter", "leave" and
"travel to" follow.

### 3. Map-addition hint in English (M1)
`oymap mod pot` writes `msgctxt "map_addition:<stem>/<id>.hint"` (`openyamm-studio/core/Mods.cpp:3130-3136`); the game
generates `_ModText(mod, "map_addition:...hint", english)` in a plain `RegisterEvent`
(`ContentModMapAdditions.cpp:981-988`), appended with no owner (`GameDataLoader.cpp:2592-2612`); the metadata pass
stubs `_ModText` to the English (`ScriptedEventProgram.cpp:62-69`) and `getHint` looks in the game's catalogue
(`ScriptedEventProgram.cpp:1024-1042`). Record each event's owner and hint/title context in the map metadata and
translate at display time with `localizeOwned(english, owner, ctx)`, so a language switch still works. Same for the
`RegisterEvent` title.

### 4. Indoor wiring writes bare `GiveItem` (M3)
`openyamm-studio/core/IndoorLowering.cpp:11431, 11436-11439` write `GiveItem(N)` / `RemoveItem(N)`; the mod contract
lists only `evt.GiveItem` (`ModLuaApi.yml:92`), so `oymap mod check` refuses the map (`Mods.cpp:2962-2990, 4481`).
Outdoor wiring already writes `evt.GiveItem(1, 0, N)` (`OutdoorEvents.cpp:918-921`). Write `evt.GiveItem(N)` indoors;
refresh `openyamm-studio/schema/rpc/contract/expected/goblinwatch_vault.json` and the tests that match the text. Check
every other wiring verb Studio lowers (indoor and outdoor) against the contract with a test, so no other bare name
slips through.

### 6. `evt.MoveToMap` from a topic stays in the map (M1)
The engine does change maps from a topic (`GameplayDialogController.cpp:4851`, `EventRuntime.cpp:8126-8127`,
`GameApplication.cpp:19267`; MM7 Lord Markham, event 783). `luaMoveToMap` reads the map name only from argument 9 or 5
(`EventRuntime.cpp:8012-8031`): a name elsewhere is silently ignored and the move becomes a teleport in the current map.
Fix: the contract (`ModLuaApi.yml:87`) spells out both exact call forms; a string in another position is a mod Lua error
naming the right form (for shipped scripts too, if none relies on it: check the generated and hand-written Lua);
a scenario clicks a mod NPC's topic (`select_topic`) and asserts the map changed.

### L. Explicit signatures for every function of the mod Lua API (M1, Studio side M3; the user's request)
Today each contract entry has a free-text `args` ("x, y, z, yaw, ..., mapFile", "item | level, kind[, item]"), which
is how item 6 went wrong: an agent or a modder cannot know the exact call. Make every entry's signature explicit, so
an agent knows the call 100 %:
- In `ModLuaApi.yml`, replace `args` with structured `signatures`: one or more call forms per entry (overloads
  spelled out, never `...`), each a list of parameters with name, type (integer, number, string, boolean, function,
  table with its fields, nil-able, or one of a named constant set such as `const.Damage`, `Players`), optional or not
  and the default it takes, plus the result type; a short meaning per parameter where the name does not say it. Check
  every entry against the game function behind it (`impl`, `EventRuntime.cpp`, `event_support.lua`): what it
  really reads, in which positions, what it returns. Every legacy positional tuple (MoveToMap's nine, CastSpell's)
  gets every position named.
- The game checks a mod script's calls against the signatures at the sandbox boundary (count and types; a wrong call
  is a mod Lua error naming the function and its forms), shipped scripts stay unchecked.
- `ModLuaApi.h` exposes the signatures; `oymap script-reference`, `event-functions --mod` print them as Lua-style
  declarations (`evt.MoveToMap(x: integer, y: integer, ..., mapFile: string)`), and `oymap mod check` reports calls
  whose argument count or literal types match no form (M3, from M1's hand-off of the format).
- `docs/plans/MOD_LUA_API.md` (M1) and the modders' Lua reference in `docs/modding/` (M3) show the signatures, from
  the yml (generated, not copied by hand, if a generator exists or is simple to add).
- Tests: every entry has at least one form; every form parses; the runtime check accepts each shipped example mod's
  and test fixture's calls and refuses wrong ones; the Studio check agrees with the runtime.

### 7. Load a save after a mod's files changed (M2)
Saves record id, version, saveSchema and a fingerprint over all served files (`ContentModSelection.h:304-315`,
`NamedMods.cpp:956-999`); same version with other files is `OtherFiles` and refused (`ContentModSelection.cpp:1209,
1239-1300`; Load screen `LoadGameScreen.cpp:680-689, 1986-1991`; `GameApplication.cpp:17049-17059`). Add
`[debug] allow_changed_mods` (beside `allow_incomplete_character_creation`, `GameSettings.cpp:2503`): `OtherFiles`
loads with a logged warning and a status line; `OtherVersion`, `NotOn`, `NotInSave` and `Order` still refuse; never in
co-op (`CoopSession.cpp:601`, guest path `GameApplication.cpp:17007`). Not tied to the debug console (on by default on
Android). Maps whose layout changed already start afresh by layout identity. Document the risk (records the edit
removed load as dangling ids) in docs/modding.

### 10. House sounds (M2)
Sounds are columns 5-7 of `house_animations.txt` (`HouseTable.cpp:1409-1411`), which mods cannot write
(`GameDataLoader.cpp:5803-5827`); the `houses` mod table maps `house_data.txt` only (`ContentModTableCatalog.cpp:
472-500`). The greeting is `houseSoundBaseId + type`, else `roomSoundId` (`HouseInteraction.cpp:1156-1174`). Also: a
house with no video plays no entry audio at all (`GameplayScreenRuntime.cpp:4377-4382`), and a numeric `video` value
silently becomes empty (`HouseTable.cpp:40-43, 772`; numbers resolve through `house_movies` only for houses with an
animation row, 1394-1403) — Bloodmoon Isle's Vela's Hut (`video: "246"`) has neither video nor sound.
Fix: give the mod's own houses their sound fields (`enter_sound`, `room_sound`, `sound_base`; a `house_animations` mod
table limited to the mod's own houses, or fields on `houses`: choose the simpler honest model and say why), checked
against the world's sounds; entry audio independent of the video; numeric pictures resolved through `house_movies`
for every house.

### 11. A still picture for a house (M2)
No still-image path exists (`HouseVideoPlayer.cpp:65-90`; no frame draws a grey box,
`GameplayDialogueRenderer.cpp:2339-2384`); mods cannot ship OGV. Add a `picture` field (`assets/icons_x2/<name>.png`,
found like other mod icons), drawn when there is no video frame, counting as presence for the entry audio; `oymap mod
check` checks it (M3, from M2's hand-off). Fix the `video` field's description ("picture or video").

### 12. Followers from mod Lua (M2)
The game has `AddFollowerNpc`, `RemoveFollowerNpc`, `HasFollowerNpc` (`EventRuntime.cpp:8778-8935`, registered
11886-11889); the contract has none, and a mod's environment holds only contract entries (`ModLuaSandbox.cpp:544-608`).
Add `evt.AddFollower` / `evt.RemoveFollower` / `evt.HasFollower` limited to the mod's own NPCs (`owned: npcs`), a
party-full check (`MaxNpcFollowerCount`) returning false, a new contract feature `followers` revision 1, co-op
targeting the acting player's party. No save change.

### 13. MAW band of a mod map (M2 game side, M3 Studio side)
A mod can already set bands: a `maw_balance` binding to its own `rulesets/maw/balance.yml`
(docs/modding/RULESETS_MAW.md). The warning (`openyamm-studio/core/Mods.cpp:3656-3661`) does not say it means the
mod's own file; reword it to name the binding (or to say "add a maw_balance binding"). The check derives a band only
from map additions, the new maps' own Lua and routes (3527-3604), not from the mod's global scripts (NPC topics):
scan `mod.scripts` too (`contentModScriptMapMoves`), and make the game's `GameDataLoader::applyContentModMaw` derive
the same way (M2), so the two agree.

### 8. Validation of cliffs, cuts, waterfalls (M3)
Cliffs (`OutdoorLowering.cpp:1592-1610`) and cuts (1877-1929) are terrain, so no wall-terrain gap exists for them;
waterfalls lower the land in front of the sheet (`OutdoorFalls.cpp:792-847`) and can leave a pit. Existing checks:
cliff ends (`Sketch.cpp:707-805`), waterfall schema (`OutdoorFalls.cpp:594-771`), audit `finish.sunk/floating/slope`
at a model's middle only (`Audit.cpp:6504-6555, 7234, 7286`); reachability is indoor only. Add: a waterfall foot pit
warning (S); outdoor "pit with no way out" from the party start over terrain cells with the game's slope and step
rules, plus cut floors with no `open` edge deeper than a step (M); model footprint corners/edges against the terrain
(sinking past the foundation, base edges in the air) (M); a "Cliffs, cuts and waterfalls" note in
`docs/modding/MAPS.md` with the intended use of each. The stretched waterfall sheet cannot be judged without the
modder's project: build one in a fixture with a steep drop and check the sheet's texture mapping; fix it if it
stretches.

### 9. Black minimap (M3)
The game uses the scene's `minimap_texture`, else the map's stem (`OutdoorSceneYml.cpp:3161-3170`,
`OutdoorWorldRuntime.cpp:27490-27492`), from the mod's `assets/icons_x2/` (`ImageAssetPaths.cpp:152-176`); missing,
the disc stays `MapSurface` dark. Studio has no minimap support: `minimap_texture` set by hand in a built scene is
overwritten by `oymap build`. Fix: the project can name a minimap picture and the build carries it into the scene;
`oymap build` writes a generated `<stem>.png` for outdoor projects (a north-up plan view of the built terrain, models'
tops and water, in the frame the HUD expects: compare with `level_generation/minimaps/` and the shipped pictures)
unless the project names its own; `mod stage` copies it into `assets/icons_x2/`; `mod check` warns when an outdoor
new map would have none. Document it in `docs/modding/MAPS.md`.

### Portrait note (M3)
Mod NPC portraits work as `assets/icons_x2/npc%04u.png` (126x146), found as a fallback for names no game icon has
(`engine/ImageAssetPaths.cpp:152-176`); the number must be one no mounted world uses (the game's own wins), and two
mods' portraits are not checked for clashes. Docs say only shipped numbers can be used (`docs/modding/README.md:136-137`,
the `npcs` field help in `ContentModTableCatalog.cpp:441` (M2), `docs/NAMED_MODS.md` (M2)). Write the line in all
three places; M3 adds a `mod check` warning when a portrait number collides with a shipped portrait or another
installed mod's file.

### 14. Mod icon names: minimaps and portraits are refused (second modder, 2026-12-21; M2 game side, M3 Studio side)
"If I ship assets/icons_x2/amberisle.png, the game refuses the whole mod ('a mod's icon is named for the mod'), even
though oymap mod check reports the mod as clean." Confirmed: the game requires every mod icon to be
`<modid>_<name>.png` (`GameDataLoader.cpp:9076-9105`), while the outdoor minimap is looked up by the map's stem
(item 9) and an NPC portrait by `npc%04u` (portrait note) — so neither can be shipped by a mod, and the portrait note's
"it works" must be checked again (it may have worked only in a build before this rule, or by replacing a shipped
number). Studio's `mod check` does not apply the rule at all: the two must agree (one rule, ideally one shared
function in `core/` used by both).
- M2: the game finds a mod map's minimap as `<modid>_<stem>` (and the scene's `minimap_texture`, which for a mod map
  must be one of the mod's own icon names), and a mod NPC's portrait through a mod-owned picture name (e.g. a
  `portrait_picture` field on the mod's `npcs`, `<modid>_...`; numbers stay for the game's own portraits); the
  `npcs` field help and `docs/NAMED_MODS.md` say so. Hand off the names to M3.
- M3: `mod check` applies the same icon-name rule as the game (refuses what the game refuses); the generated minimap
  (item 9) is written as `<modid>_<stem>.png`; the portrait docs and the portrait-collision check follow M2's rule
  (a mod picture cannot collide with a shipped one by construction; drop that check if so).

### 15. New shops, taverns, training halls and docks with their own rules (second modder; M2, docs M3)
"A format 2 house has to point at a house_rules row that already exists, and a mod can't add rows to that table. So a
new town can only reuse another town's shop stock and boat routes. Arcomage taverns with their own rules are out too."
Confirmed: `houses.type_index` must name an existing row of `house_rules.txt`'s section for the house's type
(`GameDataLoader.cpp:1802-1880`); the only mod tables on `house_rules.txt` are the Boats/Stables route tables, attach
only (`ContentModTableCatalog.cpp:709-725`). Sections: Weapon/Armor/Magic/Alchem shops Standart and Special,
Spellbook shops, Stables, Boats, Training halls, Arcomage in taverns.
Fix (M2): mod tables that add rows to each section for the mod's own houses (shop stock: quality and item kinds per
standard/special; spellbook shops; training hall max level; Arcomage rules; boat and stable rows with their own
destinations, i.e. `add` besides today's `attach`), numbered inside a declared id range (a new `idRanges` domain, or the
houses range: choose the simpler honest model), composed onto the sections the loader already cuts out; `oymap mod
check`/schema (M2 owns `mod2.schema.json`; Studio check side M3) and docs/modding (M3) cover them; a scenario enters a
mod shop with its own stock and a mod tavern with its own Arcomage rules. If a section's row layout differs between
worlds or is used by MAW's ruleset patches, say how the mod rows apply under each.

### Example mod (M3, last)
Bloodmoon Isle shows the fixes a modder copies: Vela's Hut with a working picture (stem or `picture`) and greeting
sound, its outdoor map's bounds (default or table), a generated minimap, a follower from a topic. The release (1.1.2)
is the orchestrator's.

## Hand-offs

M2 writes the final table names, fields and contract entries here as soon as they are fixed; M3 reads them.

### M1: signature format of the mod Lua API (fixed 2026-12-21)

- **yml** (`game/events/ModLuaApi.yml`, header comment is the reference): `args` is gone; every entry but a `value`
  has `signatures:`, a list of call forms `{params: [{name, type, optional: true, default: "<Lua text>", doc}],
  result: <type> | [{name, type}], doc}`. Types: `integer`, `number`, `string`, `boolean`, `function`, `table`,
  `any`, `nil` (results), `selector`, a constant set (`Players`, `DoorAction`, `const.Damage`, ...: an integer),
  `{T}` list, `{a: T, b?: T}` record, `T?` nil-able, `A|B` union.
- **C++** (`game/events/ModLuaApi.h`): `ModLuaApiEntry::signatures` (`std::vector<ModLuaApiSignature>`, each
  `parameters` and `results` of `ModLuaApiParameter {name, typeText, type, optional, defaultValue, doc}`,
  `requiredCount()`). Checks shared by the game and Studio: `ModLuaValueKind` (Nil, Integer, Number, String, Boolean,
  Function, Table, Unknown = an expression Studio cannot type: fits anything), `modLuaApiMatchSignature(entry,
  kinds)` (the first form a call fits, or null: an argument past the form's parameters must be nil, a missing one
  must be optional or nil-able, nil fits an optional parameter, an integral number fits `integer`),
  `modLuaApiCallProblem(entry, kinds)`
  (empty, or the message the game raises: "evt.MoveToMap: no call form takes (integer, string); its forms: ...").
- **Printing**: `modLuaApiDeclaration(entry, signature)` gives the Lua-style line, e.g.
  `evt.StatusText(text: string, seconds?: number = 2)`, `evt.GetPlayerSkill(slot: integer?, skill: string) ->
  level: integer, mastery: integer`, `evt.HasQuestBit(qbit: integer) -> boolean`; `modLuaApiReference()` prints
  every form of every entry that way. The game also checks the shape of table arguments (records, lists); Studio
  needs only the kinds. M2's follower entries are in (feature `followers` 1).
- **Default outdoor edge (item 1a)**: `OutdoorMapData::ClassicPartyBounds` (23143) and
  `OutdoorMapData::partyBoundsForSide(side)` (`game/outdoor/OutdoorMapData.h`, constexpr); the game gives a map with
  no `map_navigation`/`outdoor_travels` row ±`partyBoundsForSide(terrain side)` in `MapAssetLoader`. **M3**: Studio's
  `OutdoorGrid.h` should use it; `core/compile/OutdoorMapPackageMetadata.cpp` and `core/compile/EditorDocument.cpp`
  still write 23143 by hand.

### M2: tables, fields, contract entries (fixed 2026-12-21)

All in `game/content/ContentModTableCatalog.{h,cpp}` (the descriptors are the authority; API 1.0, no minor bump).

- **New table `map_navigation`** (item 1b), over `engine/data_tables/map_navigation.txt`, **append only**, key
  `engine:map_navigation/<map file>` (lower case), one row per map. Fields: `map` (MapFile, identity: one of the
  mod's own new **.odm** maps), `min_x`, `max_x`, `min_y`, `max_y` (integers -1000000..1000000, **required**, max
  above min), and per edge `north`, `south`, `east`, `west`: `<edge>_map` (text, default `0` = none: another of the
  mod's own new maps), `<edge>_days` (0-365, default 0), `<edge>_heading` (-360..360 degrees, 0 = keep the party's
  own), `<edge>_x`, `<edge>_y`, `<edge>_z` (optional; all three or none = the map's start). The selection
  (`contentModOwnedRecordProblems`, which `oymap mod check` already calls) refuses another map, a non-.odm map, a
  box with max not above min, an edge to a map that is not the mod's own new map, and a partial arrival point.
  **`outdoor_travels` is left out**: `map_navigation`'s edge cells already give edge travel between a mod's own maps,
  so Studio emits edges there and keeps refusing (not silently dropping) `outdoor_travels`.
- **`houses`: three new fields, append only (not patchable: a shipped house's sounds come from its
  house_animations row)**: `picture` (text: an icon of the mod by name without extension,
  `assets/icons_x2/<picture>.png`, starting with `<mod>_`; drawn over the video area whenever no video frame shows;
  the game checks it with `contentModPictureProblem`, like a loading picture), `enter_sound` (text: a sound by name,
  the game's `sounds.txt` or a `sounds` row of the mod or a mod it requires), `sound_base` (integer 0-65535:
  base + 1 greets on entering, + 2 not enough gold, + 3/+ 4 goodbyes; base + 1 must be a sound of the game or of the
  mod or a required mod; 0 none). `room_sound` is not published: it is only another spelling of a base
  (30000 + 100 x room) that no shipped row uses. `video` now says: a number names a `house_movies.txt` row (246:
  human poor house 1), a name a game video; mods ship no video. Numeric videos now resolve for every house. Entry
  audio (door, enter sound, greeting) plays for every house, with or without a video.
- **Contract entries for `ModLuaApi.yml` (M1 adds them; feature `{name: followers, revision: 1}`)**. No sandbox
  change is needed: `owned: npcs` works with the existing owned-argument check (the `npcs` idRanges domain is in
  `ModLuaOwner::ownedRanges` already). `evt.JoinFollowerNpc` is a new game function in `EventRuntime.cpp`
  (registered beside `AddFollowerNpc`), so Studio's `tool_methods.json` "functions" list gains `JoinFollowerNpc` (M3:
  refresh the expected file).

  ```yaml
  - name: evt.AddFollower
    kind: action
    since: "1.0"
    stability: stable-ish
    owned: npcs
    owned_arg: 1
    impl: evt.JoinFollowerNpc
    doc: "An NPC of the mod's npcs range (or a required mod's) joins the acting party as a follower (feature
      followers 1): no profession, no fee. False, and nothing changes, when the party already has 4 followers, its
      world has no NPC followers, or the NPC follows another player's party in co-op; true when it joined or already
      follows. Not saved apart: the party's followers are."
    signatures:
      - params:
          - {name: npc, type: integer}
        result: boolean
  - name: evt.RemoveFollower
    kind: action
    since: "1.0"
    stability: stable-ish
    owned: npcs
    owned_arg: 1
    impl: evt.RemoveFollowerNpc
    doc: "Sends such an NPC away from every party of the session (feature followers 1); true when one had it."
    signatures:
      - params:
          - {name: npc, type: integer}
        result: boolean
  - name: evt.HasFollower
    kind: query
    since: "1.0"
    stability: stable-ish
    owned: npcs
    owned_arg: 1
    impl: evt.HasFollowerNpc
    doc: "Whether such an NPC follows the acting party (feature followers 1)."
    signatures:
      - params:
          - {name: npc, type: integer}
        result: boolean
  ```
- **MAW band of a mod's new map (item 13), the rule `GameDataLoader::applyContentModMaw` uses and Studio's check
  should use too**: besides map additions' travel, the new maps' own `maps/<stem>.lua` and routes, every file of the
  mod's `scripts:` is read with `contentModScriptMapMoves`; a script bound to a map (`{file, map}`) leads from that
  map, a global script from the map of each house (house_data `map` → map_stats file, lower case) where an NPC whose
  composed topics include one of the mod's own `idRanges npc_topics` stands (NPCs with house 0 count for nothing).
- **Mod icon names (item 14), one rule for the game and `mod check`**: `contentModIconNameProblem(mod, stem)` in
  `game/content/ContentModSelection.h` (stem = file name without `.png`, lower case, of `assets/icons/` or
  `assets/icons_x2/`): empty when the icon may stand, else the reason. Allowed: `<modid>_<name>`, or a portrait
  `npc<number>` (four digits at least, exactly as `npc%04u` prints it) with the number inside the mod's own idRanges
  `npcs`. The game also refuses an icon whose name the game or another mod already has (needs the mounted files;
  M3: Studio checks against the shipped icon list as it does for loading pictures). Studio's `mod check` should call
  this function so the two agree; the old message "a mod's icon is named for the mod" still starts the text.
- **Minimap of a mod's new outdoor map (item 14)**: `contentModMinimapName(modId, mapFile)` = `<modid>_<stem>`
  (lower case, `bloodmoon_isle_bloodmoonisle`); the game uses it when the scene names no `minimap_texture`. A scene's
  `minimap_texture` on a mod's new map must start with `<modid>_` (`contentModMinimapProblem(mod, name)`), else the
  map does not load ("Failed to load <map> of mod <id>: minimap_texture ... is no icon name of the mod"). M3: write
  the generated minimap as `assets/icons_x2/<modid>_<stem>.png`.
- **Portrait line** (npcs `portrait` help, written in the catalogue; replaces the earlier note; M3 copies it to
  docs/modding): "The portrait's number, drawn from npc<number>.png (at least four digits: npc0042, npc7001): a
  portrait of the game (as NPC 1's 1465), or the mod's own assets/icons_x2/npc<number>.png (126 x 146) under a number
  of its own idRanges npcs (an NPC's own number suits), which no other mod's range overlaps. The game refuses the mod
  when one of the game's portraits has that number." No `portrait_picture` field: the portrait stays a number all
  through the game (followers, dialogue, overrides), so the mod-owned name is `npc<number>` inside the mod's npcs
  range. Two mods cannot collide (their ranges do not overlap); a collision with a shipped portrait is a refusal
  with a clear message, which M3's `mod check` can report earlier against the shipped icon list.
- **house_rules section tables (item 15)**, all over `engine/data_tables/house_rules.txt`, each composed on its own
  section's rows (the loader cuts the section out; Studio's `Mods.cpp` does so for `*_routes` today and must do the
  same for these). Every row a mod appends is numbered inside its **idRanges houses** (no new domain; the house's
  own number suits, and its `houses.type_index` names it); checked by `contentModOwnedRecordProblems` ("row N of the
  mod's house rules must lie inside its range a-b"). Append only, except the routes. Keys
  `engine:<table>/<number>`. List in code: `ContentModHouseRuleSections` (`ContentModTableCatalog.h`).
  - `weapon_shop_standard`, `weapon_shop_special` (sections "Weapon shops Standart/Special"): `number`, `quality`
    (required, 0-100; the game's shops 1-6), `item_kind_1`..`item_kind_4` (0-255, default 0 = none: 1 any weapon, 2
    two-handed, 3 missile, 23 sword, 24 dagger, 25 axe, 26 spear, 27 bow, 28 mace, 29 club, 30 staff).
  - `armor_shop_standard`, `armor_shop_special`: `number`, `quality` (required; top shelf), `item_kind_1..4`,
    `second_quality` (bottom shelf, default 0), `second_item_kind_1..4` (31 leather, 32 chain, 33 plate, 34 shield,
    35 helm, 36 belt, 37 cloak, 38 gauntlets, 39 boots).
  - `magic_shop_standard`, `magic_shop_special`, `alchemist_standard`, `alchemist_special`: `number`, `quality`.
  - `spellbook_shops` (guilds and Spell Shop): `number`, `quality` (the game's 1-11).
  - `training_halls`: `number`, `max_level` (required, 1-10000).
  - `arcomage_taverns`: `number`, `tower_to_win`, `resources_to_win`, `tower_at_start`, `wall_at_start`, `quarry`,
    `magic`, `dungeon`, `bricks`, `gems`, `recruits` (all required), `ai` (0-2, default 0), `rules_text` (an
    npc_texts number, the mod's own or the game's 137-149; default 0). A tavern without a row has no Arcomage.
  - `boat_routes`, `stable_routes` now also take **append**: `number`, `destination_1` (required, a
    transport_locations number; 0 is a real one), `destination_2..4` (optional, left empty). Attach is unchanged.
  - Under MAW: the ruleset's patch of house_rules.txt (keyed by file row) is applied when the file is read, before
    the mods' rows, so it never touches them; a mod's rows apply the same under Standard and MAW (one engine table;
    the worlds' rows such as Xeen's are appended after). The houses check now names the section's table when
    type_index names no row.
- **`[debug] allow_changed_mods`** (item 7; M3 documents the risk in docs/modding): `settings.ini` `[debug]
  allow_changed_mods = true` (or console `config set allow_changed_mods true`): a save whose mods differ only by a
  mod at the same version and save schema with other files loads, with a log line and the status line "Loaded with
  changed files of the mod <name>: what the edit removed may be missing."; another version, another save schema, a
  mod off or added, another order still refuse; never in a co-op session.

### M3: the shared icon-name rule and the minimap name (2026-12-21)

- **One icon rule (settled)**: M3's `contentModIconNameProblem(modId, file)` is removed from
  `ContentModManifest.{h,cpp}`; `oymap mod check` calls M2's `contentModIconNameProblem(mod, stem)`
  (`ContentModSelection.h`) and reports a name the game's icons already have, as `bindContentModItemArt` does.
- **Minimap**: `oymap mod pack` writes a new outdoor map's picture as `assets/icons_x2/<mod>_<stem>.png` (the scene
  names no `minimap_texture` unless project.yml `minimap` names a picture); `mod check` looks for the scene's
  `minimap_texture`, else `<mod>_<stem>`. M2: the game's lookup for a mod's new map must be that same name.
- **Portraits**: no field; docs/modding/HOUSES_AND_NPCS.md carries M2's portrait line, and `mod check` reports a
  portrait outside the npcs range or with a shipped portrait's number (the icon rule above).

### M2 answers M3 (2026-12-21)

- **One icon rule**: the game calls `contentModIconNameProblem(const ContentModManifest &mod, const std::string &stem)`
  in `game/content/ContentModSelection.h` (written before M3's; both compiled side by side as overloads). It is the
  rule M3's is plus the portrait case, which needs the manifest's `npcs` range: `<mod>_<name>`, or `npc<number>`
  (`npc%04u` spelling) with the number inside the mod's own idRanges `npcs`. **M3: please drop
  `contentModIconNameProblem(modId, file)` from `ContentModManifest.{h,cpp}` and call the ContentModSelection one**
  (stem = file name without `.png`, lower case; prefix the file yourself), so there is one rule. Its text starts
  "a mod's icon is named for the mod: <mod>_<stem>.png" as before.
- **Portraits: no `portrait_picture` field.** The NPC picture is a number everywhere in the game (dialogue, follower
  and roster pictures, `SetNPCPicture`, saves), drawn as `npc%04u` in four renderer places, so a mod-owned name would
  thread a second picture kind through all of them. The mod-owned name is `npc<number>` with the number inside the
  mod's npcs range: two mods cannot collide (ranges never overlap); a collision with a shipped portrait refuses the
  mod at the start ("the game has an icon named npc7001"), which `mod check` can report earlier from the shipped icon
  list. Document it with the portrait line above.
- **Minimap**: the game uses `<mod>_<stem>` for a mod's new outdoor map when the scene names none (the name
  `oymap mod pack` writes), and refuses a scene `minimap_texture` that is not `<mod>_...`.
- **Scenario frames run no house presentation**: `ScenarioRuntimeDriver::advanceRuntime` never calls
  `GameplayScreenRuntime::updateHouseDialoguePresentation`, so no house door, entering sound or greeting plays in a
  headless scenario. `tests/scenarios/mods/bloodmoon_isle.yml:390` (`sound_played 30101` and `38003` on entering
  Vela's Hut) therefore fails; assert the house's media another way (M2's unit test covers `deriveHouseSoundId` with
  `sound_base`). Also: with Wren in house 2001 the hut opens on a choice of residents, so
  `tests/scenarios/mods/content_journal_lines.yml:33` (`select_topic "The Blood Moon"` right after `execute_event 3`)
  now fails; it needs `select_topic "Sister Vela"` first.
