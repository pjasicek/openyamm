# Quest markers (MM6, MM7, MM8)

Implemented 2026-12-08. Where a journal quest is handed in, the game shows a `?`: grey while the quest is open, gold
once the party can hand it in. MM9 has its own markers ([MM9 NPC quest markers](mm9/MM9_NPC_QUEST_MARKERS_GOAL.md));
both share the marker states, the glyphs (`engine/sprites/quest_marker_*.png`, tinted per state) and the setting
(Interface > Exploration > Quest markers, `gameplay.quest_markers`).

## Where it shows

- Over the door of a house on the current map whose resident shows a hand-in topic, on the journal's Map view only
  (both map styles). Not on the minimap (user, 2026-12-08), and no longer floating over the door in the world
  (user, 2026-12-12: a `?` hanging in the sky over a distant house read as a glitch).
- Over a placed NPC (a map actor with an `npc.txt` id), as MM9's head markers.

On the journal map the `?` is about a house wide at the map's zoom (640 world units), kept between 6 and 14 logical
pixels, so zoomed out it does not hide the town. Hovering it shows a popup beside it inside the map: the house, then
for each quest its resident, the quest's journal text and "Ready to hand in" or "Not ready to hand in yet" in the
marker's colour (style `JournalMapQuestPopupText` in `journal.yml`).

Only the current map: a hand-in house on another map shows once the party is there (the journal text names the place).
The journal map shows a marker even where the party has not explored yet.

## Where the data comes from

Nothing is authored. The Lua exporter writes one more field into `Global.lua`'s `SetGlobalMetadata`:

```lua
questHandIns = {
[28] = { { clears = {3, 221}, items = {741} }, },                    -- Fellmoon takes Dadeross' letter
[20] = { { clears = {85}, notQBits = {3} }, },                       -- Dadeross ends "Find Dadeross"
[181] = { { clears = {113}, itemCounts = {{200, 204, 4}, ...} }, },  -- Thistle's ingredients
[756] = { { clears = {513, 514, 515, 516, 517, 518}, unknown = true }, },
},
```

For each global (topic) event, `collectQuestHandInPaths` in `tools/LegacyLuaExport.cpp` walks the legacy steps and
records every way to a step that clears a journal quest's QBit (a `quests.txt` row with quest text), with the checks
taken on the way: QBits set or not (`qbits`, `notQBits`), items carried or not (`items`, `notItems`) and item range
counts (`itemCounts`, `notItemCounts`, from `evt.CheckItemsCount`). A check it cannot state (a class, a skill, a
random jump) does not matter when every outcome reaches the clear (the promotions' per-member class checks); when
some outcome does not, the way is `unknown`: it still marks where the quest is handed in, never gold. Ways with the
same checks merge; past eight ways (a chain of independent turn-ins) the event becomes one `unknown` hand-in.
Regenerate with `tools/regenerate_lua_events.sh` after a change to the exporter or to which `quests.txt` rows have
text. Hand-written Lua (the MMerge overlays, MAW's `Global_maw.lua`) has no hand-ins. A content mod's hand-in that
clears QBits gets its entry from `contentModTopicsLua` (`game/content/ContentModHandIns.cpp`), built from the same
`hand_ins` record as its check and its topic's visibility (`evt.meta.global.questHandIns[<topic>]`). A held item
counts toward `itemCounts` as it does in `evt.CheckItemsCount`.

At export time (2026-12-08), 182 topic events hand in quests; 11 are unknown.

## Runtime

- `ScriptedEventProgram::questHandIns(eventId)` reads the metadata.
- `game/gameplay/QuestHandInMarkers.*`: an NPC's marker from the topics it shows now (`npc.txt` slots with the saved
  `SetNPCTopic` overrides, then the topic's own `canShowTopic`): `Ready` when a hand-in of an active journal quest
  (`JournalQuestTable::isVisible`) has its checks met, else `InProgress`. A house door takes the highest of its
  residents (`collectSelectableResidentNpcIds`, so NPCs sent away or moved count as the house dialogue counts them).
- `IGameplayWorldRuntime::houseDoors()` (`game/gameplay/HouseDoors.*`): the current map's doors, from the map
  script's `enter_house` context actions and the faces and decorations carrying those events (centre, top, facing).
  A decoration counts by the event its click runs (`scriptEventId()`), never by its cog number: MM7 fruit trees and
  flowers have cogs equal to house events (39 doors on seven MM7/MM8 maps were pulled off their houses until
  2026-12-11).
- `GameSession::updateQuestHandInMarkerCache` runs each gameplay update next to MM9's. It rebuilds only when its stamp
  changes (the party's dialogue revision, which now also counts NPC topic, house and availability changes in
  `CampaignState`; the map; its NPC actors) or when an item a hand-in checks comes or goes (its count is watched).
  Each door keeps the quests behind it (`QuestMarkerDoor::handIns`: resident, QBit, state) for the popup.
  Measured on Dagger Wound: about 4 µs a frame, 0.3 ms a rebuild; the first rebuild that needs a topic's
  `canShowTopic` loads the global script into the cache's own Lua state once (about 10 ms).
- Drawing: the actor batches of `OutdoorBillboardRenderer`/`IndoorRenderer` (`QuestMarkerGeometry.h`) and the
  journal map in `GameplayPartyOverlayRenderer` (`renderJournalQuestMarkerDoors`,
  `renderJournalQuestMarkerPopup`), with the `quest-marker` HUD icon (`engine/icons_x2`, the `?` sprite downscaled
  to 32 px).

## Checks

- Unit tests: `QuestHandInMarkerTests.cpp`, and the exporter case in `LegacyLuaExportTests.cpp` (real MM8
  `Global.EVT`).
- In the game: `--world mm8 --map out01.odm`, console `qbit set 85` gives a gold `?` over Dadeross' hall on
  the journal map (event 197, about 9471 6464); `qbit set 3` turns it grey. A menu tour with `action: map_book` and
  `pointer_move: [808, 413]` shows the journal popup. Indoors: `d17.blv`, `qbit set 157` and `qbit set 158`,
  Jerin Flame-eye's door (event 131).

The journal's [Quests page](QUEST_JOURNAL.md) calls a quest ready by the same checks
(`QuestHandInMarkerCache::takesNow`, `Mm9QuestMarkerResolver::takesNow`), for every map at once.
