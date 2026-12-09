# Engine work for lane S (systems and the player), 2026-12-04, rulings K-15 to K-30

Sizes as the brief defines them: **S** data or a few lines, **M** a contained feature, **L** a system. Nothing here
is L. Every item must cost nothing while Kore is not mounted and change nothing in MM6 to MM9, Xeen or Hesper unless
the row says so.

## Needed

| # | What | Why | Where | Size | Without it |
| --- | --- | --- | --- | --- | --- |
| S-1 | `evt.GetPartyMemberName(index)` | The eating box names who eats (K-8, the deciders' flag) | A sibling of `luaGetPartyMemberPortraitId`, `game/events/EventRuntime.cpp:6369`; one `registerLuaFunction` line | S | Buttons read `1 · Knight (0 of 10)`: usable, clumsy with two of a class |
| S-2 | `evt.SetMapNote(id, x, y, text)` and `evt.RemoveMapNote(id)` for the current map | Journal pins for Cradles (K-8) | They call `CampaignState::setJournalMapNote` and `removeJournalMapNote` (`game/party/CampaignState.h:113`), as `BountyHuntRuntime.cpp:397` does. Saving, drawing and the hover line exist. Ids below `PersonalJournalMapNoteIdBase`; Kore uses 121100 + N | S | The Lantern's Cradles topic alone answers "where is ripe fruit" |
| S-3 | An event's choice box may show eight rows | Seven seed kinds are seven buttons, and with lane W's seven halts a deck the handcar offers six. Five is a constant in the renderer and its input twin (`GameplayDialogueRenderer.cpp:2022`, `GameplayOverlayInputController.cpp:4684`); the panel has room for eight rows (633 pixels at 1600 x 900; a row is 67.5 and a gap 7.5) | Raise it to eight for event choice boxes only, so no house or NPC screen changes | S | A fifth button `Other seeds` or `Further halts` pages the rest |
| S-5 | A world may name shared common scripts | The Lantern and Directives library both planets run (`progression.md` section 7) | `buildLuaWorldCommonPathCandidates`, `game/data/MapScriptSources.cpp:258`: also read `sharedScripts:` of the world's `world.yml` (paths under `engine/scripts/shared/`), before the world's own files. `mapEventSpriteNames` (`game/maps/DecorationModelManifest.cpp:168`) reads the same list | S | No engine work: each world's build installs a copy of the one source file as `<world>_guide.lua` and a build check compares the two. Slice 1 can start this way |
| S-6 | Withdrawn: it is lane W's W-1 (a held hour per map, answered by `currentHour()`), one item owned there | | `world/ENGINE_WORK.md` W-1 | - | - |
| S-7 | Fleet Foot's pictures outside MM9 | `fleetFoot: true` shows Fleet Foot in Fly's slot, but its spellbook pair and HUD frames are MM9's files, found only while MM9 is the world | Copies of `sba10a.png`, `sba10b.png`, `fleetfoot01-08.png` in `worlds/kore/icons_x2`, and a line `worlds/kore x2` in `assets_dev/engine/icon_packages.txt` (which also serves every other Kore icon) | S, data | Fly's picture over Fleet Foot's text, and no HUD indicator |
| M-1 | A co-op guest can answer an event's choice box | Cradles, handcars and type beds are choice boxes. Today only an MM9 conversation's pages reach a guest (`game/coop/CoopSession.cpp:3148`); the sweep's finding H3 and CO-113 | Send the page of a Standard map-event dialogue that holds a pending choice as MM9's pages are sent (`hostSendDialoguePage`), and accept its `EventChoice` back (the command already carries it, `CoopSession.cpp:3052`). Also serves Xeen's mirrors, genies and sundials | M | In co-op the host plants, rides and eats; a guest's click shows the text and no buttons |
| M-2 | The star chart with more than one planet | K-3 puts two planets on the chart; Kore has three states and a course line | `game/ui/GameplayWebOfWorlds.cpp`: draw every planet with its thread and hit-test each (today `model()` takes one, `:112`, `:943`); selection sets `overlay.webPlanet`, opening on the planet the party stands on. `WebOfWorldsPlanet` gains `named_qbit` with the unnamed name, epithet, status, icon and message; `message`, `cleared_message`; `course_to`; `colour`, `cleared_colour`; `progress_label`. The legend and the status words come from the planets' data instead of "Infested / Cleansed / Purged" (`:491`, `:572`, `:594`). `tests/WebOfWorldsTests.cpp` | M | Only the first planet in load order is drawn: Kore cannot be chosen |
| S-11 | The Web's first greeting from more than one world | `first_open` is refused when two contributions carry one (`WebOfWorldsTable.cpp:76`) | First one wins, as `known_worlds` already does two lines below | S | Only Hesper may carry the greeting; a setup with Kore alone has none |

## Optional (each improves the player's first minute; none blocks)

| # | What | Why | Where | Size |
| --- | --- | --- | --- | --- |
| S-4 | A title and a picture on an event's choice box | "Cradle" and a picture of the bed or the fruit over the buttons. `PendingDialogueContext` has `titleOverride` and a picture id that only C++ sets (`game/events/EventRuntime.h:210`); the transition window shows a texture by name the same way | An optional fifth argument of `AskChoiceWithAnswerSteps`: `{Title = "...", Picture = "<texture>"}` | S |
| S-8 | A world may add reagents | `reagent_settings.txt` is an engine-only table (`loadBaseTable`, `game/data/GameDataLoader.cpp:4092`), so a new reagent item has no base potion | Load it as a composed keyed table, as `bolster_maps.txt` a few lines below | S |
| S-9 | Withdrawn (second-pass ruling 11): the gate ring and the beacon lamps send the party home with a choice box and `evt.MoveToMap`, which needs no engine work | | | - |
| S-10 | A third death point | A death on Lastleaf wakes the party on Firstleaf (a continent has two death points) | A death point per area in `map_stats` | S |
| S-12 | Ruled out (K-20): a second pin glyph. Only ripe Cradles are pinned instead | | | - |

## Zero engine work (verified against the code)

| What | How it runs today |
| --- | --- |
| The choice box itself | `evt.AskChoiceWithAnswerSteps(event, closeStep, text, {{Answer, Step}, ...})`: one button per answer; a click runs the same event again at that answer's step; a new prompt from that step shows in the same window (`EventRuntime.cpp:9138-9225`, `GameplayDialogController.cpp:3467`). Xeen's mirrors, sundials and genies use it (`xeen_common.lua:605`, `:825`, `:886`) |
| Reading the party | Member count, selected index, class name, portrait, skills (`GetPartyMemberCount`, `GetCurrentPlayerIndex`, `GetPlayerClassName`, `GetPartyMemberPortraitId`, `GetPlayerSkill`). Attributes and hit points only by comparison (`IsAtLeast`), as Hesper's `currentHealth` does |
| A permanent gain | `evt.ForPlayer(member)` then `AddValue(BaseMight, 5)`; the portrait effect for a base-attribute gain is the engine's (`PortraitFxEventKind::StatBaseIncrease`) |
| Per-character caps | Player bits: a set of numbers per character, saved, the character's own in co-op (`game/party/Party.h:179`; Hesper's fonts use 12001-12010) |
| State that outlives a refill | QBits and saved named globals (`evt.SetGlobalVar`, `EventRuntime.cpp:6221`) |
| Counting and taking seeds | `evt.CountItems(id, id)`, `evt.RemoveItems(id, id, 1)` (`EventRuntime.cpp:8091`, `:10236`) |
| The bed's look | `evt.SetSprite(cog, 1, "<row>")` with literal row names in `kore_common.lua` (`DecorationModelManifest.cpp:168`) |
| Ripening | `evt.CurrentGameMinutes()` and a map timer (`RegisterMapTimerEvent`, as Hesper's meteor clock) |
| The Lantern speaking | The voice queue: the line is the status plate's subtitle and waits while a window is open (`GameplayScreenRuntime.cpp:3805`) |
| The Lantern's topics | Registered global events that set their text (`Hesper.registerHooks`) |
| Teaching Implants | `evt.SetPlayerSkill(member, "Implants", 1, 1)` (`Hesper.archiveTerminal`) |
| Fleet Foot | `fleetFoot: true` in `world.yml` (`game/party/WorldSpells.cpp`) |
| Beacons, counters, the unlock | `web_of_worlds.yml` (`game/tables/WebOfWorldsTable.cpp`) |
| Handcars | A choice box and a move within the map |
| A rest that costs no food | `RegisterRestFoodCostHook` and `evt.SetHookRestFoodCost(0)`; the rest screen shows the same number (`GameplayScreenRuntime::restFoodRequired`, `GameplayScreenRuntime.cpp:4055`). MM7's rebuilt Castle Harmondale uses it |
| The way home from the gate ring or a beacon lamp | A choice box and `evt.MoveToMap` to a town's Town Portal row (`town_portal_switch.txt`) |
| "Seeds carried" for lane C's gleaners | A map timer and `evt.CountItems(13001, 13007)` set or clear QBit 121062 |
| Relics, grafts, sets, the Livery | Rows of `items`, `item_effects`, `item_sets`, `implants` (world table contributions, as Hesper's) |
| Kore's rows for the Lantern | `npc`, `npc_greet`, `npc_topic`, `npc_topic_text` contributions |

## Order

Slice 1 (the proof) needs S-5 or its build-time fallback, S-7 and lane W's W-1; S-1, S-2 and S-3 are a few lines
each and belong with it. M-2 is needed before Kore can be reached from the chart at all (a console
`townportal web` jump serves tests until then). M-1 comes with the co-op lane's CO-113. The optional rows can wait
for slice 5.

## Where the three lanes' lists meet

| This lane | Other lane | What |
| --- | --- | --- |
| S-6 (withdrawn) | W-1 | The held hour and `currentHour()`: one item, lane W's |
| The Dew Lance's jet (`items.yml`) | C's E-5 | A world's own projectile effect bindings: the jet's look is a row there |
| M-1 | - | Also serves lane W's handcar box and any choice box lane W's taps use |
| Player bits 13091-13099 | W's taps | Per-member daily marks, as Hesper's Fury font uses 12001 |

## Revision 2 (K-11 to K-14): nothing new is needed by this lane

The arrival map moved indoors, breaking became a main verb, the party dives, and 41 ambushes were placed. What
this lane adds for them is words and where they are said. Each rests on something that exists.

| What this lane needs | How it runs today |
| --- | --- |
| A Web beacon and a death point on an indoor map | A beacon is a map name and a place (`WebOfWorldsBeacon`, `game/tables/WebOfWorldsTable.h`); a continent's death map may be a BLV, as Chedian's is `bootcamp.blv` (`assets_dev/engine/data_tables/continent_settings.txt`, row 5) |
| Fleet Foot on an indoor map | Exempt from Fly's outdoor rule and applied on any map (`game/party/PartySpellSystem.cpp:338`, `game/app/GameSession.cpp:2186`) |
| Outdoor spell rules on the Rind | `openAirMaps` in `world.yml`, as MM9's towns (lane W lists `kr_rind.blv`) |
| The held night and Sunray on the Rind | Lane W's W-1, which must cover the indoor runtime's `currentHour()` (`IndoorWorldRuntime.cpp:13126`) |
| A line when a leak is plugged, and Seal the Hull | Each ice shelf's `on_destroyed` event calls `Kore.leakPlugged(L)`: a QBit, the count line, the library's bit check. No kill hook |
| A line after the first ceiling drop and the first wall burst | The kill hook and a group check (`evt.CheckMonstersKilled` by group, as Hesper's `checkGroups`): lane C's ambush occupants are a `group` each |
| A line when the party breaks an ambush wall first, or drains a pool | Lane C's events for those already exist (`on_destroyed`, the valve's event); each calls `Kore.lantern(key)`, which says a line once |
| `break_rule` with the first thing broken | Said by the events of the Rind's eight ice shelves and D01's ten breakables, which every party passes. There is no hook for "any destructible was destroyed" and none is asked for |
| The ship's voice with a speaker | The same voice queue; the subtitle is the text `The ship: "..."` |
| The Breath bar and the drowning line | The engine's (`renderBreathMeter`, `game/ui/GameplayUiRenderer.cpp:41`) |
| A swim or dive line at a pool's edge | A `step` trigger on a plate, which Studio writes (lane W) |

Two of the other lanes' items now carry this lane's words and are worth doing for the player's sake: lane W's W-9
(outdoor destructibles: until then 43 breakables on the decks are fixture rows, and pointing at one should read as
a thing, not a creature) and lane W's slice-1 proof of the ceiling drop, on which the first ambush and the
Lantern's `drop_after` rest.

## Rulings K-15 to K-30: where every item of this lane stands

K-20 ruled on the small items; K-22, K-24, K-29 and K-30 add two more and move things into the shared library.
The tables above are kept as written; this one is the current state.

| # | What | State | When | Note |
| --- | --- | --- | --- | --- |
| S-1 | `evt.GetPartyMemberName` | Needed | Slice 1 | |
| S-2 | `evt.SetMapNote`, `evt.RemoveMapNote` | Needed | Slice 1 | Now places and removes one kind of pin only: a ripe tree's (S-12 is out) |
| S-3 | Eight rows in an event's choice box | Needed | Slice 1 | Seven seed kinds, six handcar destinations |
| S-4 | A title and a picture on an event's choice box | **In (K-20)** | Slice 1 | An optional table on `AskChoiceWithAnswerSteps`: `{Title = "...", Picture = "<texture>"}`; an empty answer list is a message with the same title and picture. Kore's five boxes and their eleven pictures are in `cradles.md` 3.5 |
| S-5 | A world may name shared common scripts | Needed | Before slice 1, with K-22 | The shared library is now also Hesper's |
| S-6 | The held hour in `currentHour()` | Withdrawn | | Lane W's W-1 |
| S-7 | Fleet Foot's pictures outside MM9 | Needed, data | Slice 1 | |
| S-8 | A world may add reagents | **In (K-20)** | Slice 2 | `reagent_settings` loaded as a composed table. Kore's herbs are capped at 50 (the catalyst 75) and carry a MAW power of 30 (45): `items.yml` |
| S-9 | Opening the star chart from an event | Withdrawn | | The way home is a choice box |
| S-10 | A death point per area | **In (K-20)** | Slice 3 | As world data: a third point at Lastleaf's Lock halt for Lastleaf and D08 to D14 (lane W's place). Today `continent_settings.txt` has two columns of death map; the area a map belongs to is already `map_stats` column 32 |
| S-11 | The Web's first greeting from more than one world | Needed | With M-2 | |
| S-12 | A second pin glyph | **Out (K-20)** | | Only ripe Cradles are pinned |
| S-13 | `evt.TownPortalRefusal()`: what the rules and the map would say to a Town Portal now | **New (K-22)**, S | Before slice 1, with the shared library | Returns the refusal text or nothing. It asks what the cast asks: `worldRuntime.allowsTownPortal()`, and `teleportBlockedNearEnemies()` with the party's yellow alert, with `teleportBlockedText(true)` (`game/party/PartySpellSystem.cpp:1882`, `:1905`). Until it exists the gate refuses whenever the enemy detector is not green (`evt.GetEnemyDetectorState`) |
| S-14 | The Breath bar in turn-based mode | **To decide after proof P6 (K-24)**, S | Slice 0 | If breath is not readable there, the bar shows nine steps while turn-based combat runs (`renderBreathMeter`, `game/ui/GameplayUiRenderer.cpp:41`). No line of the Lantern depends on it |
| M-1 | A co-op guest answers an event's choice box | Needed for co-op | With the co-op lane | Now also the way home on Hesper |
| M-2 | The star chart with more than one planet | Needed | Before slice 1 can be reached from the chart | |

No new engine work comes from the other rulings:

- **K-22, the shared library.** It gains the way home and `partyNear`. Hesper's `hesper_common.lua` and
  `hesper_crown.lua` call them; `Hesper.*` names stay as aliases. One re-run of Hesper's route.
- **K-25, the fault tag.** Lane W's map generator places it. This lane's part is three lines of the Lantern.
- **K-29, MAW's stage 4.** A key in Kore's MAW balance file (`directives.experience_factor`) read by the library's
  `pay` under MAW only, as Hesper's Lua reads `meteors.damage_factor` (`evt.RulesetInfo().id`). Data and four lines
  of Lua, in slice 5.
- **K-30, co-op on the decks.** The per-party test (CO-111) is the co-op lane's; it lands inside `partyNear`.

