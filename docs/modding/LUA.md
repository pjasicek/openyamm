# A content mod's Lua

Back to the [modding root](README.md). What the tables cannot say goes in the mod's Lua. This page is the modder's
guide: where scripts live, what they may call, how each call is checked, and the call forms that trip people up. The
full list of functions, each with every call form spelled out, is generated from the contract
(`game/events/ModLuaApi.yml`) into [the mod Lua API](../plans/MOD_LUA_API.md#the-functions-and-their-forms); the same
forms print with `$O event-functions --mod` (one line per form) and `$O event-functions --mod --reference` (with each
parameter's meaning). `$O` is `openyamm-studio/build/oymap`.

## Stock event functions in a mod

Check `oymap event-functions --mod --reference` for the exact build you target. The general
`script-reference` command also lists helpers for game scripts. Only its **Mod Lua API** section applies
to format 2. The proposal tables below the [generated list](../plans/MOD_LUA_API.md#the-functions-and-their-forms)
include candidates that the sandbox does not expose.

Declare the features your scripts need in `mod.yml`. Use only the entries you need. A game that lacks
one of them refuses the mod at startup. For optional behavior, leave the feature out of the manifest
and guard the code with `if mod.supports("summons", 1) then ... end`.

```yaml
lua_api:
  version: "1.0"
  features: {npc_dialogue: 1, map_timers: 1, map_objects: 1, summons: 1}
```

These are additive features of Lua API 1.0. Published stable call forms keep their names, arguments
and results across 1.x. New capabilities get their own feature or a higher revision.

| Feature | Calls and ownership |
|---|---|
| `npc_dialogue` | `evt.MoveNPC(npc, house)`, `evt.SpeakNPC(npc)`, `evt.SetNPCGreeting(npc, greeting)` and `evt.SetNPCTopic(npc, slot, topic)` work on NPCs in your `npcs` range or a required mod's. Use an owned `npc_topics` ID or zero to clear a slot (0–5). House and greeting IDs may reference existing rows. House zero removes the NPC from houses. |
| `map_timers` | `RegisterMapOnLoadEvent` and `RegisterMapTimerEvent` need free event numbers in a map script. `evt.StartTimer(event, delaySeconds)` and `evt.StopTimer(event)` control only your mod's timers on that map. Avoid numbers shared with a global timer. |
| `map_objects` | On a map **your mod adds**, use `evt.SetMonsterBit(actor, MonsterBits.Invisible, true)` or `evt.SetChestBit(chest, ChestFlag.Trapped, false)` in that map's script or a file bound to it. Indices start at zero. Pass one flag. The other flags are `MonsterBits.Hostile`, `ChestFlag.ItemsPlaced` and `ChestFlag.Opened`. |
| `summons` | `local placed, actors = evt.SummonMonstersById{monster=1, x=8700, y=-3176, z=32, count=2}` uses a monster row (1–32767). Each monster requested uses one of the handler's 64 queued effects. Check `placed` before using `actors[1]`, a zero-based map actor index. |

For a summon, `count` is a positive integer (default 1). The position defaults to the origin and
`radius` to 256. Set `nearActor` to place beside an actor instead. Use `peaceful=true` to prevent
attacks until provoked, or `hostile=false` to use the row's disposition. `loot` defaults to true.
Only the [listed options](../plans/MOD_LUA_API.md#the-functions-and-their-forms) are accepted.
A placement can return zero and an empty list.

For a one-time quest change, set the [NPC's initial state](HOUSES_AND_NPCS.md#npcs) in tables, then
call the NPC actions inside the quest handler. House, greeting and topic changes are saved.
Setting a greeting also resets how many times the NPC has greeted the party.

For a map-bound script, this rings a bell once, five game seconds after the first load. The saved
variable prevents a second start on a later visit or a reload.

```lua
RegisterMapTimerEvent(5101, 60, function()
    evt.StatusText("The watch bell rings.")
    evt.StopTimer(5101)
end)

RegisterMapOnLoadEvent(5102, nil, function()
    if mod.get("watch_started", 0) == 0 then
        evt.StartTimer(5101, 5)
        mod.set("watch_started", 1)
    end
end)
```

Timers repeat in **game seconds** with a minimum interval of 30 seconds. The optional fourth, fifth
and sixth arguments are title, hint and initial delay. Pass `nil` for unused title or hint.
Omit the delay in `evt.StartTimer(5101)` to restart one interval from now. The
[Evenmorn fixture](../../tests/scenarios/mods/fixtures/content_lua/fl_watch/scripts/evenmorn.lua)
combines both hooks with a summon. For an arrival's cause use `mod.on("map_enter", ...)`.

## Where a mod's Lua runs

- **A new map's own script**, `maps/<stem>.lua`: Map Studio writes it from the project's wiring (`wiring.yml`
  indoors, `sketch.yml` events and things outdoors) and `oymap mod pack` copies it.
- **`scripts:` in `mod.yml`**: a file bound to a map (`{file: scripts/isle.lua, map: bloodmoonisle.odm}`) runs on that
  map after its script; a global file (`- scripts/topics.lua`) runs on every map, and is where the mod's NPC topics
  (`RegisterGlobalEvent`, `RegisterCanShowTopic`) live.

Every chunk of a mod shares one environment of its own. It holds the contract's names, the library (`assert`,
`error`, `ipairs`, `next`, `pairs`, `pcall`, `select`, `tonumber`, `tostring`, `type`, `xpcall`, `string`, `table`,
`math`) and the mod's own globals: nothing else of the game's. A name the game's own scripts use but the contract lacks
(a bare `GiveItem`, `Season.Winter`, `IsQBitSet`) is nil there, so the call fails in play. Map Studio writes only
contract names: `evt.GiveItem(<item>)` indoors (builds made before 2026-12-21 wrote a bare `GiveItem`, which a mod
cannot call: build and pack the map again) and `evt.CheckSeason(<0-3>)` for a season (0 spring, 1 summer, 2 autumn,
3 winter).

## Call forms, and how calls are checked

Every function of the contract has one or more call forms: each parameter named and typed, the optional ones with the
value they take when left out, and what it returns. A declaration reads like this:

```lua
evt.StatusText(text: string, seconds?: number = 2)
evt.GetPlayerSkill(slot: integer, skill: integer) -> level: integer, mastery: integer
```

`name?: T = v` is an optional argument (left out or nil, it is `v`); `T?` is a value that may be nil but must be
given; `{T}` a list, `{a: T, b?: T}` a table with those fields, `A|B` either. Types named like `Players` or
`const.Damage` are integers of that constant table.

- **The game** checks each call a mod makes against the forms, when it runs: a call whose argument count or types fit
  no form is a mod Lua error naming the function and its forms (for example `evt.MoveToMap: no call form takes
  (integer, integer, string); its forms: ...`), written to the log with the file and line; the handler stops and is
  off until the map loads again. The game's own scripts are not checked.
- **`oymap mod check`** reports, before anyone plays, a name outside the contract (`maps/x.lua:4: GiveItem is not in
  the mod Lua API`) and a call whose argument count or literal arguments fit no form, with the game's own message.
  The game and Studio also check literal NPC numbers against the mod's ranges. With dependencies,
  Studio warns about unresolved ownership and the game checks the required mods' ranges.
  It knows the kind of a literal (a number, a string, `true`/`false`, `nil`, a table constructor, a `function ...
  end`); any other expression (a variable, `mod.qbit("seal")`, `a + 1`) fits every type and is checked only in play.
  A call whose last argument may stand for several values (another call, `...`) is not counted.

## Forms that are easy to get wrong

**`evt.MoveToMap`** takes the map's file name in exactly two places. Anywhere else a string is an error, never a quiet
move on the current map:

```lua
evt.MoveToMap(x, y, z, yaw, "out09.odm")                    -- to another map: the name 5th and last
evt.MoveToMap(x, y, z, yaw, 0, 0, 0, 0, "out09.odm")        -- the legacy tuple: the name 9th
evt.MoveToMap(x, y, z, yaw, 0, 0, 0, 0, "out09.odm", {direct = true, keepHeight = false})
evt.MoveToMap(x, y, z, yaw)                                 -- on this map
evt.MoveToMap(0, 0, 0, nil, "bloodmoon.blv")                -- x, y, z all 0: that map's start
```

`yaw` is the facing (2048 a full turn; nil keeps it). A move out of a dungeon, or one with a house text or an icon
(6th to 8th of the tuple), asks first; `direct = true` does not ask. It works from an NPC topic too: the dialogue
closes and the party travels. A `MoveToMap` in a script also gives a new map its MAW band
([RULESETS_MAW.md](RULESETS_MAW.md)).

**`evt.GiveItem`**: `evt.GiveItem(item)` gives that item; `evt.GiveItem(level, kind)` a random one of a treasure level
(1-6) and kind (0 any); `evt.GiveItem(level, kind, item)` that item (0: a random one of the level and kind), with
`{enchant = true}` rolling the level's enchantment on it; each takes an options table last (`{identified = true}`).
`RemoveItem(item)` takes one.

**Arcomage.** Add `arcomage: 1` to `lua_api.features` in `mod.yml`. `evt.HasArcomageWin(house)` checks the
party's saved victories by house number, even after a reload. The game handles the inn's first-win gold.
Keep a QBit for any extra reward. The [Red Lantern example](HOUSES_AND_NPCS.md#copy-a-working-inn-or-shop)
uses the following check on the barrel outside the inn.

```lua
local paid = mod.qbit("wager_paid")
if not evt.HasQuestBit(paid) and evt.HasArcomageWin(mod.ref("houses", "red_lantern")) then
    evt.SetQuestBit(paid)
    AddValue(Gold, 250)
end
```

**Followers** (feature `followers` 1: add `followers: 1` to `lua_api: {version: "1.0", features: {...}}` in
`mod.yml`, so a game without it refuses the mod instead of the script failing in play):
`evt.AddFollower(npc)` makes an NPC of the mod's own `npcs` range (or a required mod's) follow the party: no
profession, no fee. It returns false, and nothing changes, when the party already has its four followers, its world
has none, or the NPC follows another player's party in co-op; true when it joined or already follows.
`evt.RemoveFollower(npc)` sends it away, `evt.HasFollower(npc)` asks. The followers are saved with the party. A topic
that recruits:

```lua
-- scripts/wren.lua, a global script (mod.yml: scripts: [scripts/wren.lua]); 61006 is a topic of the mod's
-- npc_topics range (tables/npc_topics.yml, text 0) attached to Wren (tables/npc_topic_slots.yml)
local Wren = 7003
local ComeWithUs = 61006

RegisterCanShowTopic(ComeWithUs, function()
    return not evt.HasFollower(Wren)
end)

RegisterGlobalEvent(ComeWithUs, "Come with us", function()
    if evt.AddFollower(Wren) then
        evt.StatusText("Wren shoulders his pack and follows you.", 4)
    else
        evt.StatusText("Wren looks at your company: there is no room for him.", 4)
    end
end)
```

The example mod does this with Wren in Vela's Hut
(`examples/mods/bloodmoon_isle/mods/bloodmoon_isle/scripts/wren.lua`).

## Testing

`$O mod check <mod> --assets assets_dev` (step 9 of [the flow](README.md#the-flow)) for the names and the forms, then
a scenario that plays the script ([scenario steps for mods](../../tests/scenarios/README.md#mods-2026-12-20):
`select_topic` clicks a topic, `expect_contains` reads the log). A mod Lua error shows in the run's log as
`Mod <id>: mods/<id>/<file>:<line>: ...`.
