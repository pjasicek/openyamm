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
  features: {npc_dialogue: 1, map_timers: 1, map_objects: 3, summons: 1}
```

These are additive features of Lua API 1.x. Published stable call forms keep their names, arguments
and results across 1.x. New capabilities get their own feature or a higher revision.

| Feature | Calls and ownership |
|---|---|
| `npc_dialogue` | `evt.MoveNPC(npc, house)`, `evt.SpeakNPC(npc)`, `evt.SetNPCGreeting(npc, greeting)` and `evt.SetNPCTopic(npc, slot, topic)` work on NPCs in your `npcs` range or a required mod's. Use an owned `npc_topics` ID or zero to clear a slot (0–5). House and greeting IDs may reference existing rows. House zero removes the NPC from houses. |
| `map_timers` | `RegisterMapOnLoadEvent` and `RegisterMapTimerEvent` need free event numbers in a map script. `evt.StartTimer(event, delaySeconds)` and `evt.StopTimer(event)` control only your mod's timers on that map. Avoid numbers shared with a global timer. |
| `map_objects` | On a map **your mod adds**, use `evt.SetMonsterBit(actor, MonsterBits.Invisible, true)` or `evt.SetChestBit(chest, ChestFlag.Trapped, false)` in that map's script or a file bound to it. Indices start at zero. Pass one flag. The other flags are `MonsterBits.Hostile`, `ChestFlag.ItemsPlaced` and `ChestFlag.Opened`. |
| `map_objects` 2 | On a map **your mod adds**, call `evt.DamageMonstersInBox(group, minX, minY, minZ, maxX, maxY, maxZ, damage)` once at impact. It returns how many actors lost HP. |
| `map_objects` 3 | `evt.GetMapActorPosition(actor)` returns `x, y, z` of its feet, or nil without such an actor. `evt.IsMapActorHostile(actor)` asks. On a map **your mod adds**, `evt.SetMapActorPosition(actor, x, y, z)` moves it there and makes the point its home. Give a point on the floor. |
| `map_objects` 4 | `evt.GetMapActorHp(actor)` returns `hp, maxHp` (0 for a dead one), or nil without such an actor. On a map **your mod adds**, `evt.SetMapActorHp(actor, hp)` heals or weakens a living one, within 1 and its maximum, and `evt.ReviveMapActor(actor)` makes a dead one stand at its home again with full hit points. Both run in that map's script or a file bound to it, not in a global script or an observer of `damage_applied`. |
| `behaviors` | On a map **your mod adds**, `evt.SetActorBehavior(actor, "<mod>/<name>")` gives one placed monster a [behaviour of your mod](MONSTERS.md#behaviours-the-mods-own-actor-scripts) and `evt.TriggerActor(actor, message)` sends it a message. |
| `party` | `evt.PartyMemberKnowsSpell(slot, spell)`, `evt.RulesetInfo()` (use `id` and `soloRun`), `evt.QuestCompleteFeedback()` (sound and sparkle only) and `evt.FaceAnimation(FaceAnimation.ShakeHeadNo)` for the members `evt.ForPlayer` selects. |
| `party` 3 | `evt.QuestGold(base)` returns a quest's gold as the party's rules pay it: `base` under standard. MAW adds `base * L / 100 + 250 * L`, where L is the levels the party gained on other continents (0 in a new game). |
| `party` 4 | `evt.LearnSpell(slot, spell)` writes a spell of a magic school in a member's book, whatever their skill, and returns true when it is new to them. False: a spell they know, a wrong number, a spell that comes with its skill's mastery (Summoning, Fury, Runes) or a class that learns from no book (MAW's Death Knight, Assassin and Elementalist). Take the teacher's price only after true. They cast it once they have the skill and mastery: ask `evt.GetPlayerSkill` first if your teacher should refuse. `ReputationInCurrentLocation`, for `IsAtLeast`, `AddValue`, `SubtractValue` and `SetValue`, is the reputation where the party is, -10000 to 10000: a crime raises it, so reward a good deed with `SubtractValue`. MAW counts none and reads 0. |
| `npc_dialogue` 2 | A `RegisterCanShowTopic` predicate may return the topic's title as a second result ([below](#a-topic-whose-title-changes)). |
| `observers` 4 | `map` in every payload, and `evt.GetCurrentMapName()`, is the map's file name in lower case (`out09.odm`). Up to v3.29 `evt.GetCurrentMapName()` and `map_enter`, `map_leave`, `monster_killed`, `dialogue_topic` and `time_of_day` gave the name the game shows (`Evenmorn Island`): change a script that compares with that name. A `map` filter that is no file name never matches; `oymap mod check` refuses it and the game's log names it. |
| `summons` | `local placed, actors = evt.SummonMonstersById{monster=1, x=8700, y=-3176, z=32, count=2}` uses a monster row (1–32767). Each monster requested uses one of the handler's 64 queued effects. Check `placed` before using `actors[1]`, a zero-based map actor index. |

For a trap, `evt.DamageMonstersInBox(7, 100, 200, -8, 700, 500, 48, 80)` deals 80 physical damage before
shields to living, shown members of group 7 whose feet lie within those inclusive bounds. Group 0 matches
only group 0. A wall inside the box gives no protection, so fit it to the hazard. Use integer coordinates
and damage of 1–65535. This environmental hit gives no party kill credit and leaves the party untouched.
Call it from an ordinary map event outside hooks. One call counts once toward the handler's queue limit.

The actor functions take the **zero-based index of an actor on the map**, the same number in every one of them:
the place of a placed monster in the map's actor list, an entry of the list `evt.SummonMonstersById` returns, or the
`actor` of a `monster_killed` payload and the `targetActor` of a hit. An NPC is named by its `npcs` number instead, and
these functions do not take that number. In a Map Studio project, `actor_index` in the built `<map>.scene.yml` is the
index of each placed monster.

To heal a boss at a threshold, let its [behaviour](MONSTERS.md#behaviours-the-mods-own-actor-scripts) call
`self:runEvent(event)` in `onHealthBelow`, and call `evt.SetMapActorHp` in that event of the map's script.

`evt.ReviveMapActor` takes a dead monster only. It also shows one that an order hid, and starts its behaviour afresh
(`onStart`). Killing it again pays its experience again, and its loot, `monster_drops` included, falls again (indoors
not after the party searched its corpse): give a unique item by an event instead. Count revivals in a `mod.mapSet`
variable. A summoned monster stands up where it fell indoors, and where it was summoned outdoors. To bring back a
living monster that left or was hidden, call `evt.SetMonsterBit(actor, MonsterBits.Invisible, false)`.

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

### What to call instead of a game script's function

Game scripts use some functions the mod API leaves out. Most have an equivalent.

| In a game script | In a mod |
|---|---|
| `evt.Subtract`, `InventoryItem` | `RemoveItem(item)`, `HasItem(item)`, `evt.CheckItemsCount`, `SubtractValue(variable, value)` |
| `evt.SetMapContextAction` | `contextActions` of `SetMapMetadata`, in the script of a map your mod adds |
| `RegisterGlobalTimerEvent` | `mod.on("time_of_day", ...)` in a global script, or `RegisterMapTimerEvent` on one map |
| `RegisterMonsterDamageHook`, `evt.SetHookDamage` | `mod.modify("damage", ...)` and `mod.on("damage_applied", ...)` ([COMBAT.md](COMBAT.md#changing-a-hit)). They cover hits between the party and monsters, not monsters fighting each other. |
| `RegisterNpcExitHook`, `evt.SetHookBlocked` | None: a mod cannot cancel the game's own behaviour. Use a topic or a QBit check instead of holding the player in a dialogue. |

### Replacing an event of a shipped map

To react after an event of the game, use `mod.on("event_completed", ...)` ([COMBAT.md](COMBAT.md#other-observers-and-queries)).
To run something before it, only sometimes, or instead of it, replace it (feature `event_replacement: 1`, `api: "1.1"`).
Declare the event in `mod.yml` with a reason a reviewer and a player can read. The example below also needs an item of
the mod's own under the alias `letter`:

```yaml
api: "1.1"
lua_api: {version: "1.1", features: {event_replacement: 1}}
aliases: {items: {letter: 14005}}    # an item of your tables/items.yml
replaces_events:
  - map: out09.odm
    event: 452
    reason: "Evenmorn's altar answers a party that broke the Blood Moon's pact"
    expect: "af670290"        # optional: from `oymap mod check`, which then says when a game update changed the event
```

Then register the handler in a script bound to that map. `mod.original()` runs the game's event:

```lua
mod.replaceEvent(452, nil, function()      -- nil keeps the game's title and hint
    if HasItem(mod.item("letter")) then
        evt.StatusText("The altar stays cold.")
        return                             -- the game's event does not run
    end

    if mod.original() then                 -- true: it ran to its end
        evt.StatusText("The altar answers.")
    end
end)
```

- **Find the number** with `oymap flow <map file> --world <world> --assets <root>`, which lists each event with what it
  does. When the event sets quest bits, gives items or leaves the map, `oymap mod check` lists that: a quest of the
  game may need it, and it happens only where your handler calls `mod.original()`.
- **What can be replaced**: an event the player sets off on a map of the game, numbers 1 to 61999. Not one that runs on map
  load, on leaving, on a timer or as a hook, not an NPC's topic and not another mod's own event. The map keeps the
  event's chest, quest marker and map door.
- **Once each time**: `mod.original()` runs the event once each time the handler runs; a second call is an error.
- **When the game's event asks a question**, `mod.original()` returns false at once. The player's answer goes to the
  game's event, not to your handler. A question your own handler asks comes back to your handler as usual.
- **When your handler fails**, it is turned off and the game's event is back from its next use, under your title if you
  gave one, until the map loads again.
- **A question of your own** (`evt.AskQuestion`, `evt.AskChoiceWithAnswerSteps`) names an event of the mod: one it
  registered or replaces, or one of its topics.
- **Two mods that replace the same event** cannot be on together, unless the later one `requires` the first and names it
  in its entry (`supersedes: <mod id>`). Its `mod.original()` then runs the first mod's handler.

Example: `scripts/evenmorn.lua` of [Bloodmoon Isle](../../examples/mods/bloodmoon_isle/README.md).

## Combat, event extensions and player options

- [Equipment and combat](COMBAT.md) covers `combat: 2`, `equipment: 1` and `observers: 3`.
  Use `mod.modify("damage", filter, handler)` for a number and `mod.on` to react after an event.
- [Player options and endings](OPTIONS_AND_ENDINGS.md) covers `mod.setting` (`settings: 1`) and
  `mod.ending` (`endings: 1`), including save behavior and asset paths.

## Where a mod's Lua runs

- **A new map's own script**, `maps/<stem>.lua`: Map Studio writes it from the project's wiring (`wiring.yml`
  indoors, `sketch.yml` events and things outdoors) and `oymap mod pack` copies it.
- **`scripts:` in `mod.yml`**: a file bound to a map (`{file: scripts/isle.lua, map: bloodmoonisle.odm}`) runs on that
  map after its script; a global file (`- scripts/topics.lua`) runs on every map, and is where the mod's NPC topics
  (`RegisterGlobalEvent`, `RegisterCanShowTopic`) live.

The scripts of one place run in the order of `mod.yml` (a new map's own script first), so a script may use at its top
level what an earlier one of the same place defined; `mod check` and the game's start load them the same way. A global
script and a map's do not see each other's names while they load: read them in a handler, or give each place a file of its
own with the shared tables (one file cannot be listed twice).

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
  It also runs each script's registrations beside the shipped map's own events, as the game does before play, and names
  an event number that is taken: use a free one, or [replace the shipped event](#replacing-an-event-of-a-shipped-map).
  The game and Studio also check literal NPC numbers against the mod's ranges. With dependencies,
  Studio warns about unresolved ownership and the game checks the required mods' ranges.
  It also checks literal names against `mod.yml` (`mod.item("x")`, `mod.qbit`, `mod.npc`, `mod.ref`, `mod.setting`,
  `mod.ending`), the fields of an observer's filter, that a filter's `map` is a file name, and that `api` is at least the version each function came with (`"1.1"` for
  those newer than v3.28, `"1.2"` for those newer than v3.29; in a script that asks `mod.supports` this is a warning).
  It names a call that a gameplay observer or a predicate may never make ([COMBAT.md](COMBAT.md#other-observers-and-queries)).
  It does not notice a newer payload field (`hit.maxHp`), a topic title or `ReputationInCurrentLocation`: declare their
  features. It
  cannot know a name built in play, or a set's name: play every handler once and read the log.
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

### A topic whose title changes

With the feature `npc_dialogue: 2` the predicate may return a title after its `true`, already translated. Without a
second result, or with an empty one, the topic keeps the title of its `npc_topics` row.

```lua
RegisterCanShowTopic(Ransom, function()
    return true, tr("Pay the ransom ({gold} gold)", {gold = evt.QuestGold(400)})
end)
```

`evt.QuestGold` (feature `party: 3`) is for a price like this one, and for a reward the game does not raise by itself.
It raises only what a topic or choice the player picks pays in gold and experience together: give the plain amount
there, or the bonus is paid twice. A map event (a chest, an altar), an observer, a typed answer (`evt.AskQuestion`) and
gold without experience get no bonus: give `evt.QuestGold(amount)` there.

## Testing

`$O mod check <mod> --assets assets_dev` (step 9 of [the flow](README.md#the-flow)) for the names and the forms, then
a scenario that plays the script ([scenario steps for mods](../../tests/scenarios/README.md#mods-2026-12-20):
`select_topic` clicks a topic, `expect_contains` reads the log). A mod Lua error shows in the run's log as
`Mod <id>: mods/<id>/<file>:<line>: ...`.
