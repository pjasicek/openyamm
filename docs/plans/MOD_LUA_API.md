# Lua event API candidates for content mods

**Writing a mod?** Use [the generated contract](#the-functions-and-their-forms) or
`oymap event-functions --mod --reference`. See [supported stock calls and ownership](../modding/LUA.md#stock-event-functions-in-a-mod)
for NPCs, timers, monsters and chests.

Proposal for [content mods](CONTENT_MODS.md), audited 2026-12-19. These tiers are recommendations.
The candidate tables below the generated reference preserve the original audit, including broader
engine-only forms. The generated list takes precedence for mods. A tier applies to the documented form in a mod environment with ownership checks.
A candidate becomes supported only after the release checks below.

| Surface | Stable candidates | Stable-ish candidates | Internal | Total |
|---|---:|---:|---:|---:|
| Native `evt` bindings | 67 | 136 | 56 | 259 |
| Shared Lua functions, including hook registration | 43 | 51 | 54 | 148 |
| Global `tr` | 1 | 0 | 0 | 1 |

Several helpers call the same native operation. Publish one preferred spelling per operation. The counts
measure source coverage. The intended public library is smaller.

**Start here** for [events and hooks](#events-and-hooks), [what to promise](#what-to-promise),
[argument records](#argument-records), [Lua helpers](#shared-lua-helpers) and [release checks](#release-checks).

## As built (API 1.0, package R, 2026-12-20)

The game now enforces a subset of these candidates. The contract is
[`game/events/ModLuaApi.yml`](../../game/events/ModLuaApi.yml): every name a mod script may call, with its call
forms (signatures), kind, scope, since-version and stability. `cmake/EmbedModLuaApi.cmake` embeds it into
`openyamm_core`, so the game and Map Studio read the same file. `oymap event-functions --mod` lists it, and `oymap script-reference`
prints it in full.

- **Where mod Lua comes from.** `scripts:` in mod.yml lists files under the mod. An entry is global (`file`, or a
  bare path) or bound to a map (`{file, map: out09.odm}`). A map the mod adds runs its own `maps/<stem>.lua` the
  same way. On a map, the map's game script and the generated map additions and kill credits run first. Then come
  the owner's map script and each mod's map-bound scripts in enabled order. The global program runs `Global.lua`,
  then each mod's global scripts in enabled order.
- **One environment per mod.** Each mod's chunks share one table of globals, which other mods and the game cannot
  see. Unknown names read through to a read-only API table: the contract's functions, values (`DoorAction`,
  `Players`, the variable selectors a mod may use) and the safe library (`string`, `table`, `math`, `pairs`,
  `pcall` and the like). There is no `load`, `_G`, `rawset`, `setmetatable`, `os`, `io`, `debug` or
  `coroutine`, and precompiled chunks are refused. A mod can call its handlers only through the contract.
- **Kinds.** `register` calls only at a script's top level. `action` and `draw` (dice) run in a handler only,
  never in a `RegisterCanShowTopic` predicate. `query` runs in a handler or a predicate. `pure` and `text` run
  anywhere. A call against these rules is an error at the calling file and line.
- **Caps.** The instruction budget comes from `LuaStateOwner`: 100M per call from the game. Memory is capped at
  32 MiB of growth per handler call, and queued effects at 64 per handler call (messages, sounds, items, spells,
  summons). Each is an error.
- **Errors.** A failing top level leaves out that chunk whole: the log says `Mod <id>: mods/<id>/<file>:<line>:
  ...`, and the program still loads. A handler error goes to the log once, with the mod and file:line. That
  handler is then off until the map loads again. A predicate error hides its topic. The game never stops.
- **Ownership.** `evt.SetQuestBit` and `ClearQuestBit` (and selector writes through `SetValue`, `AddValue`
  and `SubtractValue`) write only QBits the mod owns: its own range, a required mod's range, or one that
  `writes_qbits: [{qbit, reason}]` names. A mod may read any QBit. A literal write of a QBit the mod does not
  own is refused at load: by the game's mod preflight and by `oymap mod check`. Awards and autonotes follow
  the same rule, without a `writes_*` list. A mod registers only free event numbers on the map. Its global
  events and topic predicates take numbers from its own `npc_topics` range. The observer band 64900–64999 is
  the engine's.
- **Named aliases instead of a second save identity** (FINISH_PLAN, settled item 3). Ids stay fixed numbers.
  `aliases: {items: {seal: 14002}}` in mod.yml names numbers of the mod's own ranges, and
  `mod.item("seal")`, `mod.qbit`, `mod.npc` and `mod.ref(domain, name)` (also `"<required mod>:name"`) resolve
  them. An unknown name is an error.
- **Observers** (`mod.on(event, filter, handler)`): `map_enter` `{map, cause}` (cause `new_game`, `travel` or
  `load`, from feature `observers` revision 2; `EventRuntimeState::mapEnterCause`, set by
  `GameApplication::mapEnterCause` before the load events), `map_leave` `{map}`, `monster_killed`
  `{map, monster, actor, group, byParty}`, `dialogue_topic` `{map, topic}`, `time_of_day` `{map, hour, minute}`.
  `map` is the map's file name in lower case (from feature `observers` revision 4; before, the shown name).
  A filter field must equal the payload field. Observers run after the game's handlers: the global scripts' first,
  then the map's. Within each, they run in enabled order and then in registration order. Not built:
  `item_picked` (no event hook at the pickup), and the NPC in `dialogue_topic`.
- **Saved integers of the mod's own**: `mod.get/set` (global) and `mod.mapGet/mapSet` (this map), stored as
  named variables `mod:<id>:<key>`.
- **Text.** `tr()`, every `text` argument (`evt.StatusText`, `SimpleMessage`, `SetMessage`, answers) and event
  titles and hints of the mod's events go through the mod's own catalogue (`localizeOwned`), never the game's.
  `oymap mod pot <mod folder> --assets assets_dev` extracts those literals.
- [Combat and equipment](../modding/COMBAT.md) documents `combat` 2, `equipment` 1 and `observers` 3
  (damage applied, equipment changes, casts and completed events).
  [Options and endings](../modding/OPTIONS_AND_ENDINGS.md) documents `settings` 1 and `endings` 1.
- **Feature revisions**: `mod.supports("observers"[, revision])` (2: `map_enter`'s cause), `aliases` 1,
  `questions` 1, `player_bits` 1, `followers` 1 `arcomage` 1, `npc_dialogue` 2 (2: a topic's title from its
  predicate), `map_timers` 1, `map_objects` 4 (2: group damage in a box; 3: an actor's position and hostility; 4: its
  hit points and revival), `summons` 1, `party` 3 (2: `evt.ShareGift`; 3: `evt.QuestGold`), `combat` 2 (2: hit points
  in a hit), `observers` 4 (4: `map` is the file name) and
  `behaviors` 1. Keep existing stable forms callable throughout 1.x.
  Add a feature or raise its revision for additions a mod can depend on. See the
  [examples](../modding/LUA.md#stock-event-functions-in-a-mod).
- **Typed questions** (`questions` 1, package DF): `evt.AskQuestion(event, wrongStep, 0, rightStep, question,
  {answer, ...})`, as Studio's `question` writes it. The same risk as `evt.AskChoiceWithAnswerSteps`: one pending
  prompt, the handler resumed at a step. The question goes through the mod's catalogue; typed answers do not.
- **Player bits** (`player_bits` 1, package DF): `PlayerBit(n)`, `IsPlayerBitSet` (any bit), `SetPlayerBit` and
  `ClearPlayerBit` (owned: the mod's `idRanges player_bits`, 20000-65535, above every shipped bit: MM6-MM8 1-99,
  Xeen 10400-11377). The sandbox takes a bare number or `PlayerBit(n)` and refuses any other packed selector, which
  `evt.Add` would read as another variable (a QBit). The preflight and `oymap mod check` refuse a literal write of
  a bit that is not the mod's (`modLuaOwnedWriteProblems`).
- **Map Studio** writes only contract names. QBit wiring is now `evt.HasQuestBit` / `SetQuestBit` /
  `ClearQuestBit`, not `IsQBitSet(QBit(n))`. `oymap mod check` reports an `evt.*` call outside the contract.
  Studio output outside the contract that a mod cannot use: `RegisterMonsterDamageHook` and `evt.SetHookDamage`
  (use `mod.modify("damage")`).
- **Actor behaviours** (`behaviors` 1, 2026-12-22): a mod's own behaviour scripts for its own monsters, in a Lua state
  per mod (`ContentModBehaviorState`). The contract's `behavior` list is the whole of their `self`; the MM9 loop
  functions (`setMm9`, `target`, `attack`, `push`, ...) stay private. `evt.SetActorBehavior` and `evt.TriggerActor`
  work on maps the mod adds. Guide: [Behaviours](../modding/MONSTERS.md#behaviours-the-mods-own-actor-scripts).
- Not offered: `evt.SetHookBlocked` and the NPC exit veto. A mod cannot cancel shared behaviour.

- **Signatures** (MODDER_REPORT_20261221 item L, 2026-12-21). Every function of the contract has explicit call
  forms (`signatures` in the yml: each parameter named and typed, optional ones with their defaults, the result),
  read into `ModLuaApiEntry::signatures`. The sandbox checks each call of a mod against them before anything else
  (`modLuaApiMatchSignature`: the argument count and kinds, then the shape of table arguments): a call that fits no
  form is a mod Lua error naming the function and its forms. The game's own scripts are not checked. An optional
  argument passed as nil counts as left out. `oymap script-reference` prints the forms as Lua-style declarations;
  the list below is generated from the yml by `tools/mod_lua_api_doc.py`.
- **evt.MoveToMap** takes the map name in two places only: 5th and last (`x, y, z, yaw, mapFile`) or 9th (the
  legacy tuple, then an options table). A string anywhere else is an error for every script, the game's included
  (none relied on it), instead of a silent move on the current map.

Tests: `tests/ModLuaApiTests.cpp`, `tests/ModderReportEngineTests.cpp`, `tests/scenarios/mods/content_lua.yml`
(fixture `fixtures/content_lua`) and `tests/scenarios/mods/mr_topic_travel.yml` (a mod NPC's topic changes the map).

### The functions and their forms

<!-- mod-lua-api:begin -->

<!-- Generated by tools/mod_lua_api_doc.py from game/events/ModLuaApi.yml: do not edit. -->

```lua
RegisterEvent(event: integer, title: string?, handler: function?, hint?: string)
```

*register, map scripts, stable.* An interaction on this map (a face, decoration, sprite or entrance bound to the event number). title and hint are shown on hover, through the mod's catalogue.

- `event`: a free map event number, 1-65535
- `title`: the hover name; nil or "" for none
- `handler`: run with the event's step arguments; nil: a hover text only
- `hint`: nil or "" for none

```lua
RegisterMapOnLoadEvent(event: integer, title: string?, handler: function, hint?: string)
```

*register, map scripts, stable.* Runs on map load. Use a free map event number. Feature map_timers 1.

```lua
RegisterMapTimerEvent(event: integer, intervalSeconds: number, handler: function, title?: string, hint?: string, initialDelaySeconds?: number)
```

*register, map scripts, stable.* Repeating timer in game seconds. Positive intervals have a 30 second minimum. Feature map_timers 1.

- `initialDelaySeconds`: nonnegative, defaults to interval

```lua
RegisterGlobalEvent(event: integer, title: string?, handler: function?, hint?: string)
```

*register, global scripts, stable.* A global event: an NPC topic of the mod's own npc_topics range, run on every map.

- `event`: a free number of the mod's npc_topics range
- `title`: nil or "" for none
- `handler`: run with the event's step arguments; nil: a title only
- `hint`: nil or "" for none

```lua
RegisterCanShowTopic(topic: integer, predicate: function)
```

*register, global scripts, stable.* Whether a topic of the mod's npc_topics range shows. The predicate only reads (query calls): an action, a message or a dice draw in it is an error, which hides the topic.

- `topic`: a number of the mod's npc_topics range
- `predicate`: called with no arguments; a true result shows the topic, and a string as a second result is its title this time, already translated (npc_dialogue 2)

```lua
SetMapMetadata(metadata: {onLoad?: {integer}, onLeave?: {integer}, openedChestIds?: table, timers?: {table}, contextActions?: table, levitateTrapEvents?: {integer}})
```

*register, map scripts, stable-ish.* What Map Studio writes at the top of a map's script: the events run on load and on leave, the chests events open, timers, context actions. Merged with the map's other metadata; other keys are refused.

- `metadata`: onLoad, onLeave and levitateTrapEvents list event numbers; openedChestIds maps an event number to its {chest, ...}; contextActions an event number to {kind, source?, houseId?, targetMap?, targetName?, chestIds?, hidden?}; timers lists {eventId, ...} schedules

```lua
mod.replaceEvent(event: integer, title: string?, handler: function, hint?: string)
```

*register, map scripts, stable-ish.* event_replacement 1. Replaces an interaction event of a shipped map that mod.yml replaces_events names. The handler runs in its place and reaches it through mod.original(). An event that runs on map load, on leaving, on a timer or as a hook, and another mod's own event, cannot be replaced. What the event is (its chest, its action symbol) stays. If the handler fails, the shipped event runs again from its next use on.

- `event`: the shipped event's number, 1-61999
- `title`: the new hover name; nil keeps the shipped title and hint
- `handler`: run with the step of an answer to the handler's own question
- `hint`: only with a title

```lua
mod.modify(event: string, filter: table, handler: function)
```

*register, stable-ish.* combat 1 (2: hpBefore and maxHp of the target). Modify damage after resistance, before final absorption. A query-only handler receives a hit and returns one integer from 0 to 10000000 or nil. Zero stops the chain. Global then map handlers run in enabled order. See docs/modding/COMBAT.md for fields and coverage.

- `event`: damage
- `filter`: exact matches on hit identity fields

```lua
mod.on(event: string, filter: table, handler: function)
```

*register, stable.* An observer. Also accepts equipment_changed, spell_cast, event_completed and damage_applied (observers 3, docs/modding/COMBAT.md). filter: a table whose every field must equal the payload's ({} for all); time_of_day takes {hour = 0-23[, minute = 0-59]}. Observers run after the game's own handlers, global scripts' before map scripts', and within each in the order of the enabled mods and of registration. Payloads: map_enter {map, cause}, cause new_game (a new game's first map), travel (any other arrival: a map move, a spell, a defeat's waking) or load (a saved game loaded), from feature observers 2; map is the map's file name in lower case (out09.odm) in every payload, and a filter that names another kind of map is refused (observers 4); map_leave {map}; monster_killed {map, monster, actor, group, byParty}; dialogue_topic {map, topic}; time_of_day {map, hour, minute}.

- `event`: map_enter, map_leave, monster_killed, dialogue_topic, time_of_day, equipment_changed, spell_cast, event_completed or damage_applied
- `filter`: payload fields that must match ({} for every one); time_of_day needs hour (integer 0-23), minute 0-59 defaults to 0
- `handler`: called with the payload table

```lua
tr(text: string, values?: table) -> string
```

*text, stable.* One sentence in the interface language through the mod's own catalogue (its context-free entry), its {placeholders} filled from the table.

- `values`: {name = value}: string keys, string or number values; a value of another type fills in empty, a non-table is ignored

```lua
_ModText(mod: string, context: string, text: string) -> string
```

*text, stable.* A text of the mod's own records by its translation context (item:14002.name). mod must be the calling mod.

- `mod`: the calling mod's id; any other is an error
- `context`: the translation context (item:14002.name)
- `text`: the English text

```lua
evt.StatusText(text: string, seconds?: number = 2)
```

*action, stable.* A status line, 2 seconds unless given (1 to 15).

- `seconds`: how long it shows, held to 1-15

```lua
evt.SimpleMessage(text: string)
evt.SimpleMessage()
```

*action, stable.* A message window the player closes; without text, the one evt.SetMessage set.

- Form 1: Shows the text.
- Form 2: Shows the text a preceding evt.SetMessage set, if any.

```lua
evt.SetMessage(text: string)
```

*action, stable-ish.* The text of the dialogue the event runs in.

```lua
evt.AskChoiceWithAnswerSteps(event: integer, fallbackStep: integer, question: string, choices: {{string|integer}|{Answer: string, Step: integer}|string}, heading?: {Title?: string, Picture?: string})
```

*action, stable-ish.* Answer buttons; a click runs the handler again with that answer's step as its argument.

- `event`: the event to run again: the handler's own, or another of the mod's
- `fallbackStep`: the step when the box is closed without an answer
- `choices`: each {text, step}, {Answer = text, Step = step}, or a bare text (step 0)
- `heading`: the box's title and picture texture, for a box the event opens itself (not a conversation's)

```lua
evt.AskQuestion(event: integer, wrongStep: integer, textId: integer, rightStep: integer, question: string, answers: {string}|string)
```

*action, stable-ish.* A typed answer (feature questions 1): the handler runs again with rightStep as its argument when the answer is one of the answers (as written, without regard to case), else with wrongStep. The question goes through the mod's catalogue; the answers do not.

- `event`: the event to run again: the handler's own, or another of the mod's
- `textId`: 0; the original's question text number, kept but not shown
- `answers`: the accepted answers; non-string items are skipped

```lua
mod.original() -> boolean
```

*action, map scripts, stable-ish.* event_replacement 1. In a handler of mod.replaceEvent: runs the event it replaced from the beginning, with the game's own rights. When that event asks the player something, the call returns false at the question and the answer goes straight to that event, not to the handler. True when the event ran to its end. Once each time the handler runs.

```lua
evt.SetDoorState(door: integer, action: DoorAction)
```

*action, stable.* DoorAction.Open, Close or Trigger.

- `action`: any value but Close and Trigger opens

```lua
evt.GetDoorState(door: integer) -> integer?
```

*query, stable.* Open 0, closing 1, closed 2, opening 3; nil for a number that is no door of the map.

```lua
evt.SpinMover(door: integer, action: string)
```

*action, stable-ish.* A rotating mover: on, off, toggle, reverse.

- `door`: a door with a scene mover.spin; others are left alone
- `action`: "on", "off", "toggle" or "reverse"; anything else is an error

```lua
evt.OpenChest(chest: integer)
```

*action, stable-ish.* Opens a chest of this map; a chest that stays shut (trapped, locked) ends the handler.

```lua
evt.SetLight(light: integer, on: boolean|integer)
```

*action, stable.* Switches a light group of this map.

- `on`: a number counts as on unless 0

```lua
evt.SetTexture(face: integer, texture?: string)
```

*action, stable-ish.* Retextures a face cog of this map; no texture restores it.

- `face`: the face cog
- `texture`: the texture name; left out restores the face's own

```lua
evt.SetFacetBit(face: integer, bit: FacetBits|FaceAttribute, on: boolean|integer)
```

*action, stable-ish.* A face attribute (FacetBits, FaceAttribute) of a face cog.

- `face`: the face cog
- `on`: a number counts as on unless 0

```lua
evt.SetSprite(cog: integer, visible: boolean|integer, sprite?: string)
```

*action, stable-ish.* Shows, hides or changes the decorations of a cog.

- `visible`: a number counts as visible unless 0
- `sprite`: the decoration to show instead; left out keeps it

```lua
evt.CameraShake(strength: number, seconds: number)
evt.CameraShake(strength: number, seconds: number, x: number, y: number, z: number, inner: number, outer: number)
```

*action, stable.* Shakes the view.

- Form 1: Felt the same everywhere.
- Form 2: From a point: full within inner, fading to nothing at outer.
- `strength`: 0 or more; 1 a strong quake
- `seconds`: 0 or more; the shake fades out over them
- `inner`: felt fully within this radius (0 or more)
- `outer`: not felt past this radius (at least inner)

```lua
evt.PlaySound(sound: integer, x?: integer = 0, y?: integer = 0)
```

*action, stable.* A sound by number; the mod's own sounds are in its sounds range.

- `x`: with y not both 0: played from that point

```lua
evt.PlayCinematic(name: string, doneEvent?: integer = 0)
```

*action, stable.* A cinematic of this map's cinematics file.

- `name`: the cinematic's id in <stem>.cinematics.yml
- `doneEvent`: a map event (0-65535) run when it ends, played out or skipped; 0 none

```lua
evt.IsDestructibleDestroyed(id: integer) -> boolean
```

*query, stable.* Whether a destructible of this map is destroyed.

```lua
evt.DamageDestructible(id: integer, amount: integer) -> boolean
```

*action, stable.* Damages a destructible; whether anything changed.

```lua
evt.DestroyDestructible(id: integer) -> boolean
```

*action, stable.* Destroys a destructible; whether anything changed.

```lua
evt.SetDestructibleDamage(id: integer, enabled: boolean|integer) -> boolean
```

*action, stable.* Whether a destructible takes damage; returns whether anything changed.

- `enabled`: a number counts as true unless 0

```lua
evt.CheckMonstersKilled(check: ActorKillCheck, id: integer, count: integer, invisibleAsDead?: boolean|integer = false) -> boolean
```

*query, stable-ish.* ActorKillCheck.Any, Group, MonsterId, ActorIdOe, UniqueNameId or Hostile; count 0 means all of them.

- `id`: the group, monster id, actor index or unique name; ignored for Any and Hostile
- `count`: how many must be defeated; 0 all of them
- `invisibleAsDead`: an invisible actor counts as defeated

```lua
evt.MoveNPC(npc: integer, house: integer)
```

*action, stable.* Move the NPC to a house. Zero removes the NPC from houses. The NPC must belong to this mod or a required mod (npc_dialogue 1).

```lua
evt.SpeakNPC(npc: integer)
```

*action, stable.* Request a conversation with the NPC. The NPC must belong to this mod or a required mod (npc_dialogue 1).

```lua
evt.SetNPCGreeting(npc: integer, greeting: integer)
```

*action, stable.* Change the greeting and reset its display count. The NPC must belong to this mod or a required mod (npc_dialogue 1).

```lua
evt.SetNPCTopic(npc: integer, slot: integer, topic: integer)
```

*action, stable.* Set a dialogue slot to an owned topic or clear it with zero. The NPC must belong to this mod or a required mod (npc_dialogue 1).

- `slot`: 0-5

```lua
evt.StartTimer(event: integer, delaySeconds?: number)
```

*action, map scripts, stable.* Restart with a nonnegative delay in game seconds, defaulting to one interval. Only this mod's map timers (map_timers 1).

```lua
evt.StopTimer(event: integer)
```

*action, map scripts, stable.* Stop until restarted. Only this mod's map timers (map_timers 1).

```lua
evt.DamageMonstersInBox(group: integer, minX: integer, minY: integer, minZ: integer, maxX: integer, maxY: integer, maxZ: integer, damage: integer) -> integer
```

*action, map scripts, stable.* On a map this mod adds, deal physical trap damage to living, visible members of one group whose feet are inside the closed box. Shields apply. No party kill credit. Returns the number that lost HP. Use outside hooks (map_objects 2).

- `group`: exact map group, 0 also matches only group 0
- `damage`: 1 to 65535

```lua
evt.SetMonsterBit(actor: integer, bit: MonsterBits, on: boolean|integer)
```

*action, map scripts, stable.* Change one MonsterBits flag on a map this mod adds (map_objects 1).

- `actor`: zero-based map index
- `on`: zero is off

```lua
evt.GetMapActorPosition(actor: integer) -> x: number?, y: number?, z: number?
```

*query, stable.* Where a map actor stands (its feet); nil without such an actor (map_objects 3).

- `actor`: zero-based map index

```lua
evt.IsMapActorHostile(actor: integer) -> boolean
```

*query, stable.* Whether a map actor is hostile to the party (map_objects 3).

- `actor`: zero-based map index

```lua
evt.SetMapActorPosition(actor: integer, x: number, y: number, z: number) -> boolean
```

*action, map scripts, stable.* Put a map actor somewhere else on a map this mod adds; the point becomes its home. False without such an actor (map_objects 3).

- `actor`: zero-based map index
- `z`: the actor's feet

```lua
evt.GetMapActorHp(actor: integer) -> hp: integer?, maxHp: integer?
```

*query, stable.* A map actor's hit points and its maximum under this party's rules; nil without such an actor, 0 for a dead one (map_objects 4).

- `actor`: zero-based map index

```lua
evt.SetMapActorHp(actor: integer, hp: integer) -> boolean
```

*action, map scripts, stable.* Set a living map actor's hit points on a map this mod adds, held within 1 and its maximum: it heals or weakens, and never kills. False without such a living actor (map_objects 4).

- `actor`: zero-based map index

```lua
evt.ReviveMapActor(actor: integer) -> boolean
```

*action, map scripts, stable-ish.* A dead map actor of a map this mod adds stands again at its home with full hit points and in sight, and its behaviour starts afresh (onStart). A summoned one stands up where it fell indoors. False without such a dead actor. Killing it again pays its experience again (map_objects 4).

- `actor`: zero-based map index

```lua
evt.SetActorBehavior(actor: integer, behavior: string) -> boolean
```

*action, map scripts, stable.* Give a map actor one of the mod's own behaviours (mod.yml bindings: behaviors) on a map this mod adds. Safe on every map load: a running behaviour of that name goes on. False when it could not be attached (behaviors 1).

- `actor`: zero-based map index
- `behavior`: <mod id>/<name>, as the behaviors file names it

```lua
evt.TriggerActor(actor: integer, message: string) -> boolean
```

*action, map scripts, stable.* Send a message to a map actor's behaviour, whose onTrigger runs at the next step, on a map this mod adds. False without a behaviour, or with 64 messages waiting (behaviors 1).

- `actor`: zero-based map index

```lua
evt.SetChestBit(chest: integer, bit: ChestFlag, on: boolean|integer)
```

*action, map scripts, stable.* Change one ChestFlag flag on a map this mod adds (map_objects 1).

- `chest`: zero-based map index
- `on`: zero is off

```lua
evt.SummonMonstersById(options: {monster: integer, x?: number, y?: number, z?: number, count?: integer, radius?: integer, group?: integer, name?: integer, nearActor?: integer, hostile?: boolean, peaceful?: boolean, loot?: boolean, transient?: boolean}) -> placed: integer, actors: {integer}
```

*action, stable.* Spawn by monster row (1-32767) at x,y,z or nearActor. Each requested monster counts toward the handler limit of 64. Returns count placed and a list of zero-based actor indices (summons 1).

```lua
evt.SummonMonsters(slot: integer, level: integer, count: integer, x: integer, y: integer, z: integer, group: integer, nameId: integer)
```

*action, stable-ish.* Monsters of the map's encounter slot.

- `slot`: the map's encounter slot, 1-3; another summons nothing
- `level`: the tier, 1-3 (A, B, C); held to that range
- `count`: 0 summons nothing
- `group`: the actor group they join
- `nameId`: a unique name id; 0 none

```lua
evt.WakeGroup(group: integer) -> boolean
```

*action, stable-ish.* Wakes a dormant group; whether any actor woke.

- `group`: a negative group wakes nothing

```lua
evt.SetMonGroupBit(group: integer, bit: MonsterBits, on: boolean|integer)
```

*action, stable-ish.* A MonsterBits flag (Invisible, Hostile) of a group.

- `on`: a number counts as on unless 0

```lua
evt.SetMonsterRelation(left: integer|{group: integer}, right: integer|{group: integer}, relation: integer)
```

*action, stable-ish.* This map's relation between two monster ids (0 the party) or {group = n}.

- `left`: a monster id (0 the party) or an actor group 1-32767
- `right`: as left
- `relation`: 0 friendly; above 0 hostile

```lua
evt.CastSpell(spell: integer, skill: integer, mastery: integer, x1: integer, y1: integer, z1: integer, x2: integer, y2: integer, z2: integer)
```

*action, stable-ish.* An event spell between two points (a party buff spell goes on the party).

- `skill`: the skill level
- `mastery`: 1 normal to 4 grandmaster; above 4 counts as 4

```lua
evt.MoveToMap(x: integer, y: integer, z: integer, yaw?: integer, lookAngle?: integer, speedZ?: integer, houseText?: integer = 0, icon?: integer = 0)
evt.MoveToMap(x: integer, y: integer, z: integer, yaw: integer?, mapFile: string)
evt.MoveToMap(x: integer, y: integer, z: integer, yaw: integer?, lookAngle: integer?, speedZ: integer?, houseText: integer?, icon: integer?, mapFile: string?, options?: {direct?: boolean, keepHeight?: boolean})
```

*action, stable-ish.* Moves the party, on this map or to another. With a map name and x, y, z all 0 the party arrives at that map's start. A move to another map asks first when it leaves a dungeon or names a house text or an icon. A string anywhere but in the map name's place is an error.

- Form 1: On this map.
- Form 2: To another map, the short form: the map name 5th and last.
- Form 3: To another map, the legacy tuple: the map name 9th, then options.
- `yaw`: the facing, 2048 a full turn; nil keeps it
- `lookAngle`: ignored (the original's look angle); 0
- `speedZ`: ignored (the original's fall speed); 0
- `houseText`: a transition text (trans.txt) the confirmation shows; 0 moves at once
- `icon`: the confirmation's picture; 0 none
- `mapFile`: the map's file name (out09.odm)
- `houseText`: a transition text (trans.txt) the confirmation shows; 0 none
- `mapFile`: the map's file name (out09.odm); nil stays on this map
- `options`: direct: no leave-the-dungeon question; keepHeight: arrive at z in the air

```lua
evt.HasArcomageWin(house: integer) -> boolean
```

*query, stable.* Whether the party has ever won Arcomage at this house number (feature arcomage 1). The win is saved with the party. Use a separate QBit for a prize already claimed.

```lua
evt.EnterHouse(house: integer)
```

*action, stable.* Enters a house: the mod's own, a required mod's or the game's.

```lua
evt.DamagePlayer(who: Players, damageType: const.Damage, amount: integer)
```

*action, stable-ish.* Damages members (Players: a slot, Current or All), reduced by their resistances; const.Damage types.

- `who`: Member0-Member5, Current or All; no such member: the selected ones
- `damageType`: an unknown type is irresistible

```lua
evt.ForPlayer(who: Players)
```

*action, stable-ish.* The members the next calls act on: Players.All, Current or Member0-Member5.

- `who`: another number resets to the default, the active member

```lua
evt.GiveItem(item: integer, options?: {identified?: boolean})
evt.GiveItem(level: integer, kind: integer, options?: {identified?: boolean})
evt.GiveItem(level: integer, kind: integer, item: integer, options?: {identified?: boolean, enchant?: boolean})
```

*action, stable-ish.* An item to the party, by number or a random one of a treasure level and kind.

- Form 1: The item of that number.
- Form 2: A random item of a treasure level and kind.
- Form 3: The item of that number (0: a random one of the level and kind); enchant rolls the level's loot enchantment on it.
- `options`: identified: grant it identified or not
- `level`: treasure level, clamped to 1-6
- `kind`: 0 any, or const.ItemType: Weapon_ 20, Armor_ 21, Misc 22, Amulet 12, Ring_ 40, Scroll_ 43
- `kind`: as above; used only when item is 0

```lua
RemoveItem(item: integer)
```

*action, stable-ish.* Takes one of the item from the party (after evt.ForPlayer, from those members).

```lua
HasItem(item: integer) -> boolean
```

*query, stable-ish.* Whether the party carries the item (after evt.ForPlayer, any of those members); the held item counts.

```lua
evt.HasItemAnywhere(item: integer) -> boolean
```

*query, stable.* The party's packs, equipment and the held item.

```lua
evt.HasEverOwnedItem(item: integer) -> boolean
```

*query, stable.* Whether the party ever had the item.

```lua
evt.CheckItemsCount(item: integer, count: integer) -> boolean
evt.CheckItemsCount(minItem: integer, maxItem: integer, count: integer) -> boolean
```

*query, stable-ish.* At least count of an item on the selected member (the active one by default; Players.All: the party), or of a range of items in the party.

- Form 1: The selected member's items; under evt.ForPlayer(Players.All) the party's.
- Form 2: Items numbered minItem-maxItem, in the whole party.

```lua
evt.GetGold() -> integer
```

*query, stable.* The party's exact carried gold, excluding bank deposits (equipment 1).

```lua
evt.GetPlayerStat(slot: integer, stat: string, mode: string) -> integer
```

*query, stable.* The member's displayed primary stat (equipment 1).

- `slot`: zero-based party slot
- `stat`: might, intellect, personality, endurance, speed, accuracy or luck
- `mode`: base or actual

```lua
evt.PartyMemberHasEquippedItem(slot: integer, item: integer) -> boolean
```

*query, stable.* Whether a member wears an item, even a broken one (equipment 1).

```lua
mod.equippedSetCount(slot: integer, set: string) -> integer
```

*query, stable.* Intact equipped pieces of the calling mod's local set on this member (equipment 1).

```lua
evt.GetPartyMemberCount() -> integer
```

*query, stable.* The party's size.

```lua
evt.GetCurrentPlayerIndex() -> integer
```

*query, stable.* The active member's slot, from 0 (-1 without a party).

```lua
evt.GetPartyMemberName(slot: integer) -> string?
```

*query, stable.* A member's name; nil for an empty slot.

- `slot`: the member's slot, from 0

```lua
evt.GetPlayerClass(slot?: integer = evt.GetCurrentPlayerIndex()) -> integer
```

*query, stable.* A member's class number (a layer class as its line's class), -1 for none.

- `slot`: the member's slot, from 0

```lua
evt.GetPlayerClassName(slot?: integer = evt.GetCurrentPlayerIndex()) -> string
```

*query, stable.* A member's class key (a layer class as its line's class), "" for none.

- `slot`: the member's slot, from 0

```lua
evt.GetPlayerSkill(slot: integer?, skill: string) -> level: integer, mastery: integer
```

*query, stable.* A member's base skill level and mastery 0-4; 0, 0 when it lacks the skill.

- `slot`: the member's slot, from 0; nil: the active member
- `skill`: the skill's name (Perception, Bow, ...)

```lua
PartyMembers() -> {integer}
```

*query, stable.* The members' slots, from 0.

```lua
evt.GetPartyPosition() -> x: integer, y: integer, z: integer
```

*query, stable.* The party's position on the map (its feet), rounded.

```lua
evt.IsTurnBased() -> boolean
```

*query, stable.* Turn-based combat on.

```lua
evt.QuestCompleteFeedback()
```

*action, stable.* The quest sound and the sparkle on every portrait; changes no quest state (party 1).

```lua
evt.ShareGift()
```

*action, stable.* Co-op: what this handler gives characters for good (AddValue of a base stat, a resistance or skill points), and a bonus until rest given to the whole party, every other player gets too (party 2). For a thing one player uses up for everyone and a named map variable marks; a handler that sets a QBit or a MapVar(n) for the first time shares by itself, except by a MapVar(n) it compares with more than 1 (a count of doses). Nothing is shared when the handler also sets a player bit, asks for a class, does damage, sets a condition or takes a payment. Alone it does nothing.

```lua
evt.FaceAnimation(animation: FaceAnimation)
```

*action, stable-ish.* The selected members' face and voice line for a moment of the game (FaceAnimation.DoorLocked, ...); evt.ForPlayer picks the members, and DoorLocked is always the active one (party 1).

```lua
evt.PartyMemberKnowsSpell(slot: integer, spell: integer) -> boolean
```

*query, stable.* Whether a member has a spell in their book (party 1).

- `slot`: 0 is the first member

```lua
evt.LearnSpell(slot: integer, spell: integer) -> boolean
```

*action, stable.* Writes a spell of a magic school in a member's book, whatever their skill: they cast it once they have the skill and mastery it needs. True when it is new to them; false for a spell they know, no such member or spell, a spell that comes with its skill's mastery (Summoning, Fury, Runes), and a class that learns from no book (MAW's Death Knight, Assassin and Elementalist): take a price only after true (party 4).

- `slot`: 0 is the first member

```lua
evt.RulesetInfo() -> {id: string, soloRun: boolean, difficulty: integer, bolsterLevel: integer, dimensionRun: boolean, challengeMode: string, encounterDensity: number}
```

*query, stable-ish.* The rules this party plays: prefer id (standard, maw) and soloRun; the other fields belong to one ruleset and may change (party 1).

```lua
evt.QuestGold(base: integer) -> integer
```

*query, stable.* A quest's gold as this party's rules pay it: base itself under standard; under MAW more, by the levels the party gained on other continents. For a price, or a reward the game does not raise by itself: it raises only what a topic the player picks pays in gold and experience together (party 3).

- `base`: 0-10000000

```lua
evt.AddFollower(npc: integer) -> boolean
```

*action, stable-ish.* An NPC of the mod's npcs range (or a required mod's) joins the acting party as a follower (feature followers 1): no profession, no fee. False, and nothing changes, when the party already has 4 followers, its world has no NPC followers, or the NPC follows another player's party in co-op; true when it joined or already follows. Not saved apart: the party's followers are.

```lua
evt.RemoveFollower(npc: integer) -> boolean
```

*action, stable-ish.* Sends such an NPC away from every party of the session (feature followers 1); true when one had it.

```lua
evt.HasFollower(npc: integer) -> boolean
```

*query, stable-ish.* Whether such an NPC follows the acting party (feature followers 1).

```lua
evt.CurrentGameMinutes() -> integer
```

*query, stable.* Whole game minutes since the start.

```lua
evt.CheckSeason(season: integer) -> boolean
```

*query, stable.* Whether it is that season.

- `season`: spring 0, summer 1, autumn 2, winter 3

```lua
evt.GetCurrentMapName() -> string
```

*query, stable-ish.* The map's file name in lower case (out09.odm). Before observers 4 the name the game shows.

```lua
evt.RandomBetween(low: integer, high: integer) -> integer
```

*draw, stable.* An inclusive event dice draw; low when high is below it.

```lua
evt.HasQuestBit(qbit: integer) -> boolean
```

*query, stable.* Any QBit, the game's included.

```lua
evt.SetQuestBit(qbit: integer)
```

*action, stable.* Sets a QBit of the mod's range, a required mod's or one mod.yml writes_qbits names, with the journal's feedback.

```lua
evt.ClearQuestBit(qbit: integer)
```

*action, stable.* Clears such a QBit.

```lua
HasAward(award: integer) -> boolean
```

*query, stable.* Whether the selected member has the award (the active one by default; several: any of them).

```lua
SetAward(award: integer)
```

*action, stable.* Gives the selected members (the active one by default) an award of the mod's awards range.

```lua
ClearAward(award: integer)
```

*action, stable.* Takes such an award away.

```lua
IsAutonoteSet(note: integer) -> boolean
```

*query, stable.* Whether the party has the autonote.

```lua
SetAutonote(note: integer)
```

*action, stable.* Records an autonote of the mod's autonotes range.

```lua
ClearAutonote(note: integer)
```

*action, stable.* Removes such an autonote.

```lua
PlayerBit(bit: integer) -> selector
```

*pure, stable-ish.* Player bit n as the three calls below take it (they take the bare number too).

```lua
IsPlayerBitSet(bit: integer) -> boolean
```

*query, stable-ish.* Whether the selected member (evt.ForPlayer; the active one by default; several: any of them) has the bit: any bit, the game's included.

- `bit`: a bit number or PlayerBit(n)

```lua
SetPlayerBit(bit: integer)
```

*action, stable-ish.* Sets a bit of the mod's idRanges player_bits (or a required mod's) on the selected members.

- `bit`: a bit number or PlayerBit(n)

```lua
ClearPlayerBit(bit: integer)
```

*action, stable-ish.* Clears such a bit on the selected members.

- `bit`: a bit number or PlayerBit(n)

```lua
evt.GetMapVar(name: string, default?: integer = 0) -> integer
```

*query, stable.* A named integer of this map, shared by every script on it (mod.mapGet for the mod's own).

- `default`: returned when it was never stored

```lua
evt.SetMapVar(name: string, value: integer)
```

*action, stable.* Stores a named integer of this map.

```lua
mod.setting(key: string) -> integer
```

*query, stable-ish.* settings 1. Read the player's saved selection for an option in this mod's settings list. Toggle values are 0 or 1. Choices start at 0. An absent or invalid saved value uses the declared default.

- `key`: the setting id

```lua
mod.ending(key: string)
```

*action, stable-ish.* endings 1. Queue a declared ending once per save. Its still follows the optional movie even on skip.

- `key`: the ending id

```lua
mod.get(key: string, default?: integer = 0) -> integer
```

*query, stable.* A saved integer of the mod's own, for the whole game.

- `key`: non-empty
- `default`: returned when it was never stored

```lua
mod.set(key: string, value: integer)
```

*action, stable.* Stores a saved integer of the mod's own.

- `key`: non-empty

```lua
mod.mapGet(key: string, default?: integer = 0) -> integer
```

*query, stable.* A saved integer of the mod's own on this map.

- `key`: non-empty
- `default`: returned when it was never stored

```lua
mod.mapSet(key: string, value: integer)
```

*action, stable.* Stores a saved integer of the mod's own on this map.

- `key`: non-empty

```lua
MapVar(n: integer) -> selector
```

*pure, stable-ish.* This map's numbered variable n (0-74), for IsAtLeast, SetValue, AddValue and SubtractValue.

- `n`: 0-74

```lua
IsAtLeast(selector: selector, value: integer) -> boolean
```

*query, stable-ish.* Whether a variable (MapVar(n), Gold, HP, a skill, ...) is at least value; a flag, whether it is set; Hour, DayOfWeek, DayOfYear and MonthIs, whether they equal value. Under several members, any of them.

```lua
SetValue(selector: selector, value: integer)
```

*action, stable-ish.* Sets a variable.

```lua
AddValue(selector: selector, value: integer)
```

*action, stable-ish.* Adds to a variable.

```lua
SubtractValue(selector: selector, value: integer)
```

*action, stable-ish.* Subtracts from a variable.

```lua
mod.ref(domain: string, name: string) -> integer
```

*pure, stable.* The number mod.yml `aliases` gives a name in an id domain (items, qbits, npcs, houses, ...); "<mod>:<name>" reads a required mod's. An unknown name is an error.

```lua
mod.item(name: string) -> integer
```

*pure, stable.* mod.ref("items", name).

```lua
mod.qbit(name: string) -> integer
```

*pure, stable.* mod.ref("qbits", name).

```lua
mod.npc(name: string) -> integer
```

*pure, stable.* mod.ref("npcs", name).

```lua
mod.id() -> string
```

*pure, stable.* The mod's id.

```lua
mod.supports(feature: string, revision?: integer = 1) -> boolean
```

*pure, stable.* Whether this game has an optional feature (the contract's `features`) at that revision or a later one.

Values (read-only constants): `DoorAction`, `Players`, `FaceAnimation`, `ActorKillCheck`, `FacetBits`, `FaceAttribute`, `ChestFlag`, `MonsterBits`, `const`, `Variables`.

#### Actor behaviours: the functions of `self`

A mod's behaviour script (mod.yml `bindings: {kind: behaviors}`) has the Lua library, `Behavior` and these, and none of the functions above.

```lua
self:hp() -> integer
```

*query, stable.* Its health.

```lua
self:maxHp() -> integer
```

*query, stable.* Its full health.

```lua
self:hpFraction() -> number
```

*query, stable.* Its health from 0 to 1.

```lua
self:position() -> x: number, y: number, z: number
```

*query, stable.* Where it stands (its feet).

```lua
self:distanceToParty() -> number
```

*query, stable.* Distance to the party it fights.

```lua
self:bearingToParty() -> number
```

*query, stable.* Degrees from its facing to the party, -180 to 180; above 0 the party is to its left.

```lua
self:isHostile() -> boolean
```

*query, stable.* Whether it is hostile to the party.

```lua
self:monsterId() -> integer
```

*query, stable.* Its monster row.

```lua
self:age() -> number
```

*query, stable.* Seconds this behaviour has run on it.

```lua
self:qbit(qbit: integer) -> boolean
```

*query, stable.* Whether the party has a QBit, of any owner.

```lua
self:random() -> number
self:random(high: integer) -> integer
self:random(low: integer, high: integer) -> integer
```

*query, stable.* The only random numbers a behaviour has: saved with the map, so that a fight replays.

```lua
self:say(text: string)
```

*action, stable.* A status line, translated by the mod's own catalogue.

```lua
self:playSound(sound: string)
```

*action, stable.* A sound at it.

- `sound`: the sound's name in the sounds table

```lua
self:effect(id: string, scale?: number = 1, height?: number = 0.5, forward?: number = 0)
```

*action, stable.* A world effect at it.

- `height`: 0 its feet, 1 its head
- `forward`: this far along its facing

```lua
self:effectAt(id: string, x: number, y: number, z: number, scale?: number = 1)
```

*action, stable.* A world effect at a point.

```lua
self:perform(options: {clip?: string, seconds?: number, fallback?: string, sound?: string, effect?: string})
```

*action, stable.* Plays a clip while its own AI waits; onPerformDone follows.

- `options`: 1.5 seconds when left out; fallback is the state shown without the clip: standing, walking, attack_melee, attack_ranged, hit or fidget

```lua
self:isPerforming() -> boolean
```

*query, stable.* Whether a perform is under way.

```lua
self:addWard(options: {id: string, radius: number, seconds?: number, effect?: string, effectScale?: number, effectInterval?: number, visual?: boolean|{color?: {integer}, intensity?: number, rim?: number, noise?: number}})
```

*action, stable.* A ward around it that stops projectiles; the same id replaces the old one. At most 8 at once.

- `options`: no seconds: until removed; visual false draws no dome

```lua
self:removeWard(id: string)
```

*action, stable.* Ends a ward.

```lua
self:hasWard(id: string) -> boolean
```

*query, stable.* Whether a ward is up.

```lua
self:startTimer(name: string, seconds: number)
```

*action, stable.* Runs onTimer once after the seconds; the same name starts over. At most 32 at once.

```lua
self:stopTimer(name: string)
```

*action, stable.* Stops a timer.

```lua
self:hasTimer(name: string) -> boolean
```

*query, stable.* Whether a timer runs.

```lua
self:castNext(spell: {spell: string|integer, skill?: number, mastery?: string})
```

*action, stable.* Its next spell attack casts this spell.

- `spell`: a monster projectile spell by name or number; mastery normal, expert (the default), master or grandmaster

```lua
self:setSpell(spell: {spell: string|integer, skill?: number, mastery?: string, chance?: number})
```

*action, stable.* Replaces its first spell until clearSpell.

- `spell`: as castNext; chance is 0 to 100

```lua
self:clearSpell()
```

*action, stable.* Its own first spell again.

```lua
self:setAiType(type?: string?)
```

*action, stable.* Its temper: suicide, wimp, normal or aggressive; nil its own again.

```lua
self:setNoFlee(on: boolean)
```

*action, stable.* It never flees while on.

```lua
self:setSpeed(multiplier: number)
```

*action, stable.* It moves and attacks this much faster; 1 is its own speed, 10 the most.

```lua
self:setInvulnerable(on: boolean)
```

*action, stable.* No damage reaches it while on.

```lua
self:setArmoredFront()
self:setArmoredFront(degrees: number, share: number)
```

*action, stable.* Hits from within the degrees either side of its facing deal this share of their damage; no arguments: no armoured front.

- `share`: 0 to 1

```lua
self:setLeash(radius?: number = 0)
```

*action, stable.* It stays within the radius of its home and walks back without a target; no argument or 0: no leash.

```lua
self:setRangedBand()
self:setRangedBand(nearest: number, farthest: number)
```

*action, stable.* It keeps this distance to its target between shots; no arguments: its own way again.

```lua
self:moveTo()
self:moveTo(x: number, y: number, z: number)
```

*action, stable.* It walks to the point and holds it while it has no target; no arguments: its home again.

```lua
self:summon(monster: integer, count?: integer = 1, radius?: number = 256) -> boolean
```

*action, stable.* Hostile monsters around it. False when the map is too full for them.

- `count`: 1 to 16

```lua
self:summonAt(monster: integer, x: number, y: number, z: number, count?: integer = 1, spread?: number = 0) -> boolean
```

*action, stable.* Hostile monsters around a point. False when the map is too full for them.

- `count`: 1 to 16

```lua
self:blink()
```

*action, stable.* Blinks away, as the blink modifier does.

```lua
self:suspendShield(seconds?: number)
```

*action, stable.* Its energy shield drops and stays down for the seconds; none: until restoreShield.

```lua
self:restoreShield()
```

*action, stable.* Its energy shield comes back.

```lua
self:leave(effect?: string)
```

*action, stable.* It leaves the map for good, with the effect at it: hidden at once, its wards gone, no death. Its handlers still run.

```lua
self:runEvent(event: integer)
```

*action, stable.* Runs a map event the mod's own script registered on this map.

<!-- mod-lua-api:end -->

## Proposal only

The generated contract ends above. The following tables classify candidates. A “Stable” label here
describes a proposed commitment and does not establish that the call is available.

**Native calls by subject**

- [Quest state, time and location](#quest-state-time-and-location)
- [Party, classes and skills](#party-classes-and-skills)
- [Items, containers and loot](#items-containers-and-loot)
- [Dialogue, houses and followers](#dialogue-houses-and-followers)
- [Travel, timers and encounters](#travel-timers-and-encounters)
- [Actors and factions](#actors-and-factions)
- [Doors, decorations and environment](#doors-decorations-and-environment)
- [Sound, cinematics and effects](#sound-cinematics-and-effects)
- [Engine and exporter internals](#engine-and-exporter-internals)

## What to promise

- **Stable** means a mod written for API 1.0 continues to work on later 1.x engines. Freeze names, types,
  default arguments, return count, nil and failure behavior, units, timing, persistence and target scope.
  Add optional fields only. Keep the old semantics until an explicitly versioned migration.
- **Stable-ish** means documented and useful, with an intent to keep it working. We may change it as the
  underlying system evolves. Never break it in a patch release. Announce a change with a replacement and
  example, warn for at least one minor release when possible, and allow authors to declare a required
  feature revision. Refuse an unsupported required revision at load. Keep optional uses easy to skip.
- **Internal** means unavailable to public mods. Preserve shipped scripts under their own rules. A useful
  idea here can graduate through a narrower operation, for example attaching one topic to one NPC.
- Fixes for data loss and unsafe behavior may need immediate action in either tier. Document them. Balance,
  pathfinding, damage numbers, translations, random sequences and art can evolve without changing a contract.

**What I would ship first.** A stable quest should be playable using only declared interactions, predicates,
journal bits, scoped saved integers, party and skill checks, messages, one-shot rewards, doors and travel.
Next add a stable kill observer, refill observer and owned scene references. Put timers, actor choreography,
prompt continuations, weather, effects and advanced encounters in the opt-in tier. An optional flourish can
disappear without breaking a quest. If the story needs the feature, declare it required.

### Example using existing calls

A lever in an author's own dungeon opens a door if anyone in the party knows Expert Repair Item. The map
must bind the lever to an unused event number (here 401) and have a door numbered 7. A real package
should resolve both from the map's bindings. This example uses the current numeric interface.

```lua
RegisterEvent(401, "Winch", function()
    for _, i in ipairs(PartyMembers()) do
        local _, mastery = evt.GetPlayerSkill(i, "RepairItem")
        if mastery >= 2 then
            evt.SetDoorState(7, DoorAction.Open)
            return
        end
    end
    evt.StatusText("You need an Expert in Repair Item to free the winch.")
end, "Winch")
```

### Example using the proposed API

The following uses **proposed** registration and feature detection. The optional effect can be
omitted on an older engine. Payout remains a separate validated hand-in so opening the same save twice is safe.

```lua
mod.on("monster_killed", {map = "saltwatch_cellar", actor = "warden"}, function(e)
    if not e.byParty or evt.HasQuestBit("warden_defeated") then return end
    evt.SetQuestBit("warden_defeated")
    evt.StatusText("Return to Andover Potbello for your reward.")
    if mod.supports("effects.world", 1) then
        local x, y, z = evt.GetMapActorPosition(e.actor)
        if x then evt.SpawnWorldEffect("saltwatch_sparks", x, y, z) end
    end
end)
```

### Public names and existing calls

Use the [proposed public operations](CONTENT_MODS.md#lua-10) for the places where the raw interface is fragile.
These names are new. Their inclusion here does not imply they are registered today.

| Proposed stable interface | Existing building blocks and required guarantees |
|---|---|
| `mod.on(event, filter, fn)`, `mod.action(id, fn)`, `mod.condition(id, fn)` | Compose observers, bind owned interactions, isolate repeated read-only predicates. Never edit another handler table. |
| `mod.supports(feature, revision) -> bool` | Check a documented stable-ish capability during registration or play. A present Lua function alone gives no information about supported behavior. |
| `mod.get(key[, default])`, `mod.set(key, n)`, `mod.mapGet(key[, default])`, `mod.mapSet(key, n)` | Back with Get/SetGlobalVar and Get/SetMapVar, prefix keys automatically. No arbitrary save objects. |
| `mod.stat(i, name) -> number`, `mod.class(i) -> key`, `mod.count(item) -> int` | Effective stat, class key, accessible quantity in carried bags and shared pouches. Exclude equipment, held items and remote storage. Count each pouch once. |
| `mod.eligible(handIn) -> bool`, `mod.complete(handIn) -> true` or `false, reason` | Recheck and apply costs, rewards and progress once. Failed grants leave the original state untouched. Eligibility ignores reward capacity. |
| `mod.openChest(ref)`, `mod.setDoor(ref, action)`, `mod.spawn(group)` | Owned or published targets. Distinguish an open request from success. Use a declared encounter instead of arbitrary spawn options. |
| `mod.travel(destination)`, `mod.speak(npc)`, `mod.enterHouse(house)` | One terminal request per interaction. Validate destinations. A queued move may still be cancelled. |
| `mod.sound(ref)`, `mod.play(clip)` | Resolve declared names before playback. No raw filesystem access. |

For the last three rows, return `true` for an accepted request or `false, reason` for a refusal.
For `mod.spawn` return the placed count and an array of temporary actor references instead. Zero
and an empty array mean nothing was placed. Keep the direct `evt` names where they already fit. Avoid promising both a helper and the underlying call.

### Content references in both directions

Apply the [same binding rules as data](CONTENT_MODS.md#ids-and-saves) to both public tiers. The signatures
below describe the current engine. Use these rules when publishing a call.

- Resolve local keys in the caller's package and qualified keys through declared exports. Check the
  expected kind and parent even inside lists, option records and hook filters. Check static references
  at activation. Reject invalid computed arguments before any side effect.
- Return canonical keys for registered content in results and event payloads. For example, a held-item
  query returns `"saltwatch:item/warden_seal"` or `nil` for empty. A caller can pass that key back to
  an item query subject to the same access checks. Keep calls private until all possible results have a
  defined representation. Never fall back to a runtime number for an unknown or private definition.
- Keep quantity, coordinates, time, mastery and party slots numeric. Distinguish the monster definition,
  its named map placement and the temporary actor handle for this encounter. Never persist the handle.
- Numeric intervals cannot describe a stable collection of mod items. Keep range overloads private.
  Use explicit item keys and quantities for costs. A future group query must take a declared set of keys.

### Quest item references

Today the native item calls take numeric IDs. In the proposed public API, every item argument accepts
a local key such as `mod.count("warden_seal")` or an exported key from a declared dependency such as
`mod.count("saltwatch:item/warden_seal")`. Resolve the key in the calling mod's scope against the same
binding used for chest contents, monster drops, rewards and quest markers. Unknown keys are errors.
Zero means the item exists but the party has none eligible. Never save a numeric item ID in a Lua variable.
For a standalone grant use `evt.GivePartyMemberItem(0, "warden_seal")`. The zero selects the first
party slot to try. The seal names the item definition shared by every copy, separate from quest progress.

Use `evt.HasItemAnywhere("warden_seal")` for ownership checks including a held copy. For a hand-in,
`mod.eligible("warden_bounty")` checks the declared quantity using the same storage rules as `mod.count`.
`mod.complete("warden_bounty")` rechecks and exchanges it. An item the player is dragging can therefore
block a replacement grant without being consumed by a conversation.

## Events and hooks

Register handlers at script load. No rewards or world edits at top level. The metadata reader and runtime
can evaluate the same source separately. The current event tables are captured when the program is built.
Use only named saved values for progress. A closure's lifetime is not a save contract.

| Public event or binding | Tier | Trigger, arguments and limits |
|---|---|---|
| Interaction | Stable | A named event on a map object or NPC topic. One owning action. In existing Lua, `RegisterEvent` and `RegisterGlobalEvent` handlers receive no argument on first use and a step integer on prompt resumption. |
| Topic visibility | Stable | `RegisterCanShowTopic` calls a no-argument predicate returning boolean. The UI can repeat it. No RNG, writes, messages or travel. |
| `map_enter` | Stable | After a playable scene is ready. Include map and cause (new_game, travel, load). Current global on-load handlers run before local ones. The explicit cause is new. Guard one-time rewards. |
| `map_leave` | Stable | Cleanup on actual departure. Existing on-leave dispatch is map-local. No veto, save guarantee on process exit or chained travel. |
| `map_refill` | Stable | Once per newly processed refill. Proposed order is after population and before entry. Ordinary save reload must not manufacture a refill. |
| `monster_killed` | Stable | One live death. Include map, actor if identifiable, monster definition and byParty. Do not replay saved corpses. Both indoor and outdoor callers supply credit. |
| `chest_opened` | Stable after new dispatch | Emit only after confirmed access to the contents. Include map and chest. Existing ChestOpen observes scripted requests and is insufficient. Opening again can emit again. |
| Timer | Stable-ish | Repeating game seconds, optional initial delay. Keep scoped to an owner and map. Specify pause, catch-up, rest, leaving and reload before promotion. |
| Prompt reply | Stable-ish | One resumed action, a chosen step or fallback. Prefer named answers in a future public form. |

### Current hook registrations

Each name below takes `(eventId, title, handler)`. The first is map-scoped and the second global. The
callback receives one context table. Today `EventRuntime::executeHooks` visits the global list and then the
map list, in registration order. A mod API should dispatch shipped behavior first and then mod observers in
enabled and registration order. Only the listed meaningful fields should be considered for exposure.
The tier describes the **notification**. Raw hook mutation stays private.

| Tier | Current helper names | Relevant current fields | Timing or reason |
|---|---|---|---|
| Stable-ish | `RegisterNpcEnterHook`, `RegisterGlobalNpcEnterHook` | `npcId`, `actorIndex`, `heldItemId` | Conversation starts. Actor is optional. No veto. |
| Stable-ish | `RegisterNpcExitHook`, `RegisterGlobalNpcExitHook` | `npcId`, `actorIndex`, `heldItemId` | Conversation ends. Do not assume one exit per topic. |
| Internal | `RegisterHouseTopicFilter`, `RegisterGlobalHouseTopicFilter` | `houseId`, `houseServiceType`, `menuId`, `heldItemId` | Repeated menu construction. Use a predicate on an attached topic. |
| Stable-ish | `RegisterHouseTopicClickHook`, `RegisterGlobalHouseTopicClickHook` | `houseId`, `houseServiceType`, `houseActionId`, `heldItemId` | Observe selection only. A click may still be refused. |
| Internal | `RegisterRestFoodCostHook`, `RegisterGlobalRestFoodCostHook` | `baseRestFoodCost` | Shared cost calculation, no committed rest. |
| Internal | `RegisterGameplayActionHook`, `RegisterGlobalGameplayActionHook` | `actionId` | Registration exists. No gameplay dispatch site found. |
| Stable | `RegisterMapRefillHook`, `RegisterGlobalMapRefillHook` | No extra fields | Respawn counter advanced. Distinct from ordinary re-entry. |
| Stable-ish | `RegisterMapTransitionHook`, `RegisterGlobalMapTransitionHook` | `destinationMapName`, `boundaryEdge`, `heldItemId` | Request or departure. Destination and edge depend on the caller. Never treat as arrival. |
| Stable | `RegisterMonsterKilledHook`, `RegisterGlobalMonsterKilledHook` | `actorIndex`, `monsterId`, `byParty` | Live death. Filter by placement and credit when required. |
| Internal | `RegisterMonsterDamageHook`, `RegisterGlobalMonsterDamageHook` | `actorIndex`, `monsterId`, `damage`, `damageType`, `byParty`, `attack`, `weaponItemId` | Mutable damage. Found indoor dispatch only. A future after-hit observer needs equivalent outdoor coverage. |
| Stable-ish | `RegisterChestOpenHook`, `RegisterGlobalChestOpenHook` | `chestId`, `heldItemId` | Scripted open request. Success needs a later signal. |
| Stable-ish | `RegisterInventoryOpenHook`, `RegisterGlobalInventoryOpenHook` | `inventorySource`, `inventorySourceIndex`, `inventoryPage` | Opening context only. Source and page follow UI conventions. |

`evt.GetHookContext()` currently makes a table with all fields, including defaults, or an empty table outside
a hook. In particular a missing actor becomes 0, which is also a valid index. Public events should use nil for
absent data, immutable snapshots, scoped references and explicit optional fields. Keep numeric `kind` and
the MM9-specific `promotion` field private. Filters must match every supplied field. A type ID matches a
species, a placement ID matches one authored actor. Raw helpers can replace handlers at the same event
number. Reject collisions before calling them.

**Chest timing matters.** `luaOpenChest` records the request before checking `scriptedChestOpens`.
`executeOpenedChestHooks` iterates recorded IDs after the script. It does not check the final chest UI
result. A trapped or refused chest must never complete a quest merely because a request was queued.

## Native event calls

`i` is a zero-based party slot, `rosterId` is a persistent character identity, and `actor` is currently a
zero-based runtime index on this map. Lua lists start at 1 even when their values are slots starting at 0.
Never save actor indices or reuse them across travel. Public references resolve names owned by the mod or
exported by a dependency, including references in callback payloads. Validate IDs instead of relying on
legacy coercions. Raw numeric flags, file paths and arbitrary indices do not become public through this list.

Square brackets mark optional arguments. No arrow means no result. A comma in the result means multiple
Lua returns. Use true and false for booleans. `class` accepts an ID or class key where indicated, `skill`
is a skill name and mastery 0–4 runs from untrained through grandmaster. Named setters and mutating calls
run only in actions or permitted observers. Only side-effect-free reads belong in a predicate.

### Display text

The current global `tr(text[, args]) -> string` translates immediately. For format 2, the **stable**
candidate is the same call returning an opaque display value. Keep the English template, script owner,
context and named values together until display. This lets a guest see a message in their own language
and keeps translated strings out of gameplay decisions. Leave the existing Lua environment unchanged.

Use `evt.StatusText("Make room in your pack for the ring.")` for a literal or
`evt.SimpleMessage(tr("You found {amount} gold.", {amount = 50}))` for a formatted message. Both use
the [calling mod's translations](CONTENT_MODS.md#translations), even on a stock map. Translate once,
then substitute arguments. Keep player names literal. Use the same rule for prompt labels and notes.
Select answers by key or step. Keep APIs exposing translated strings private until they can return
display values or language-independent data.

### Quest state, time and location

| Tier | Current call | Behavior and public limits |
|---|---|---|
| Stable | `evt.HasQuestBit(bit) -> bool` | Read a published or owned campaign QBit directly. |
| Stable | `evt.SetQuestBit(bit)` | Set an owned campaign bit with normal journal processing. |
| Stable | `evt.ClearQuestBit(bit)` | Clear an owned campaign bit. |
| Stable | `evt.QuestCompleteFeedback()` | Portraits and quest sound only. Does not grant rewards or change bits. |
| Stable | `evt.GetGlobalVar(key[, default]) -> int` | Campaign integer, default 0. Scope the key to its mod. |
| Stable | `evt.SetGlobalVar(key, value)` | Store a signed 32-bit campaign integer. |
| Stable | `evt.GetMapVar(key[, default]) -> int` | Same default, current map state only. |
| Stable | `evt.SetMapVar(key, value)` | Store a signed 32-bit map integer. Subject to map reset. |
| Stable | `evt.SetMapNote(id, x, y, text[, mapFile]) -> bool` | Add or move an owned journal pin. Rounds coordinates. |
| Stable | `evt.RemoveMapNote(id[, mapFile]) -> bool` | Whether an owned pin was removed. Defaults to this map. |
| Stable | `evt.CurrentGameMinutes() -> int` | Whole game minutes. Use differences for deadlines. |
| Stable | `evt.CheckSeason(season) -> bool` | Spring 0, summer 1, autumn 2, winter 3. |
| Stable | `evt.IsTurnBased() -> bool` | Current map combat mode. |
| Stable | `evt.RandomBetween(lo, hi) -> int` | Inclusive event RNG. Require ordered, bounded integers. Actions only. |
| Stable | `evt.GetPartyPosition() -> x, y, z` | Rounded map coordinates at the party’s feet. |
| Stable | `evt.FloorHeight(x, y[, z]) -> number or nil` | Pass z near the intended floor on stacked geometry. |
| Stable | `evt.LineOfSight(x1, y1, z1, x2, y2, z2) -> bool` | Geometry test between two points. |
| Stable-ish | `evt.GetCurrentMapName() -> string` | The map's file name in lower case for a mod, the shown name for the game's own scripts; empty without a world. |
| Stable-ish | `evt.GetCurrentContinent() -> int` | History continent ID, 0 when absent. Multiple worlds can have different conventions. |
| Stable-ish | `evt.GetEnemyDetectorState() -> yellow, red` | Two booleans. Detection thresholds follow gameplay. |
| Stable-ish | `evt.GetActiveEventSpellId() -> spell or 0` | Depends on how the interaction started. |
| Stable-ish | `evt.IsTotalBountyInRange(min, max) -> bool` | Inclusive total under current bounty rules. |
| Stable-ish | `evt.RulesetInfo() -> table` | Prefer id and soloRun. Other fields depend on the ruleset. |
| Stable-ish | `evt.AdvanceGameMinutes(minutes)` | Advances party time. Timers, travel and recovery can interact. |
| Stable-ish | `evt.RestAndHealParty()` | Requests party rest and healing under current rules. |
| Stable-ish | `evt.SetRestAlarm([gameMinute])` | Absolute interruption time. Omit to clear. Shared alarm, require exclusive ownership. |
| Stable-ish | `evt.Debug(...)` | Diagnostic output only. No promise about formatting or destination. |

### Party, classes and skills

| Tier | Current call | Behavior and public limits |
|---|---|---|
| Stable | `evt.GetPartyMemberCount() -> int` | Current party size. |
| Stable | `evt.GetCurrentPlayerIndex() -> i or -1` | Active slot. Recheck after the composition changes. |
| Stable | `evt.GetPartyMemberName(i) -> string or nil` | Display name only. Missing member gives nil. |
| Stable | `evt.CanPlayerAct(rosterId) -> bool` | Takes a roster ID. False for an absent hero (absent as in `HasPlayer`). |
| Stable | `evt.GetClassId(name) -> id or -1` | Resolve the active class table. |
| Stable | `evt.GetClassName(id) -> string` | Class key, empty for an unknown class. |
| Stable | `evt.GetClassDisplayName(class) -> string` | Display only. Accept a class ID or name. |
| Stable | `evt.GetPlayerClass(i) -> classId or -1` | Resolve a member’s current class. |
| Stable | `evt.GetPlayerClassName(i) -> string` | Script class name, empty for no member. |
| Stable | `evt.GetClassSkillCap(class, skill) -> mastery` | Maximum class mastery. Zero if unavailable. |
| Stable | `evt.CanClassLearnSkill(class, skill[, mastery]) -> bool` | Check the class cap. Default novice. |
| Stable | `evt.CanPlayerLearnSkill(i, skill[, mastery]) -> bool` | Check member eligibility under the active rules. |
| Stable | `evt.GetPlayerSkill(i, skill) -> level, mastery` | Base values. Untrained gives 0, 0. |
| Stable | `evt.PartyMemberKnowsSpell(i, spell) -> bool` | Known spell check. |
| Stable | `evt.PartyMemberCanWearArmor(i) -> bool` | Body armor compatibility, not a specific item check. |
| Stable-ish | `evt.GetPartyMemberPortraitId(i) -> pictureId` | Runtime picture number, distinct from the character table key. |
| Stable-ish | `evt.SetPartyMemberPortraitId(i, pictureId)` | Presentation change. Verify body, race and portrait compatibility. |
| Stable-ish | `evt.SetPlayerClass(i, class) -> bool` | Existing class only. A change does not implement a full promotion. |
| Stable-ish | `evt.SetPlayerSkill(i, skill, level, mastery) -> bool` | Existing skills only. A zero level or mastery removes the skill. |
| Stable-ish | `evt.ForgetPartyMemberSpell(i, spell) -> bool` | Removes knowledge. Rules and quick spell handling can evolve. |
| Stable-ish | `evt.CheckSkill(skillCode, masteryCode, level) -> bool` | Legacy selectors. Party-wide skills may use the best member. |
| Stable-ish | `evt.SkillResetCost() -> int` | Active member. Zero when no reset is available. |
| Stable-ish | `evt.ResetSkills() -> ok, status` | Charges the active character’s reset price. Display status only. |
| Stable-ish | `evt.HasPartyBuff(name) -> bool` | Named party buffs. Unknown names can error. |
| Stable-ish | `evt.ApplyPartyBuff(name, seconds)` | Named effect for game seconds. Balance and allowed names may change. |
| Stable-ish | `evt.RemovePartyBuff(name) -> bool` | Was active. Affects the whole party. |
| Stable-ish | `evt.ApplyPartyPrimaryStatBuff(statIndex, power, seconds)` | Legacy primary-stat order and buff stacking. |
| Stable-ish | `evt.AddStatUntilRest(name, amount)` | Signed temporary bonus for selected members. Requires scoped targeting. |
| Stable-ish | `evt.FaceExpression(expressionId)` | Selected members, portrait set dependent. |
| Stable-ish | `evt.FaceAnimation(animationId)` | Selected members, legacy animation mapping. |
| Stable-ish | `evt.DamagePlayer(selector, damageType, amount)` | Requires named targeting and damage types. Resistances follow gameplay. |
| Stable-ish | `evt.SpendAction(seconds) -> bool` | Active member recovery. Turn timing belongs to the ruleset. |
| Internal | `evt.ApplyLichTransformation(i) -> bool` | Specific promotion and portrait rules. |
| Internal | `evt.SetUnscaledExperience(on)` | Changes how subsequent grants are scaled. |

### Items, containers and loot

| Tier | Current call | Behavior and public limits |
|---|---|---|
| Stable | `evt.HasEverOwnedItem(item) -> bool` | Campaign ownership record. Does not test present possession. |
| Stable | `evt.HasItemAnywhere(item) -> bool` | Party inventory including equipment and pouches, plus the held item. Excludes remote chests. |
| Stable | `evt.PartyMemberHasItem(i, item) -> bool` | Carried bags and shared pouches. Excludes worn items. |
| Stable | `evt.PartyMemberItemCount(i, item) -> int` | Includes worn items and shared pouches. Never sum over members to count shared items. |
| Stable | `evt.PartyMemberHasEquippedItem(i, item[, slot]) -> bool` | Omit slot for any worn copy. Publish named slots for the optional filter. |
| Stable | `evt.GivePartyMemberItem(i, item[, quantity]) -> bool` | Starts at i, may fall through to another member. Default 1. No guaranteed recipient. |
| Stable | `evt.SummonGold(amount, x, y, z[, speed]) -> bool` | Whether a gold heap appeared. Default speed 0. |
| Stable-ish | `evt.RemovePartyMemberItem(i, item[, quantity]) -> bool` | Only recommend quantity 1. Can take worn gear or shared items and partially remove a batch. |
| Stable-ish | `evt.CountItems(first, last) -> int` | Candidate only as a count over an explicit set of item keys. Keep the current inclusive numeric interval private. |
| Stable-ish | `evt.CheckItemsCount(item, count) or evt.CheckItemsCount(first, last, count) -> bool` | Only the single-item form follows targeting and is a candidate. Keep the party range form private. |
| Stable-ish | `evt.GiveItem(item[, opts]) or evt.GiveItem(level, type[, item][, opts])` | Fixed or rolled grant. Options identified and enchant. No success result. |
| Stable-ish | `evt.ReplaceItem(from, to) -> bool` | First carried or worn match, retains instance data. Use compatible types. |
| Stable-ish | `evt.GetHeldItemId() -> item or 0` | May read the current hook’s snapshot instead of the cursor. |
| Stable-ish | `evt.SummonItem(item, x, y, z, speed[, count, randomRotate])` | World drop. Default count 1. No placement result. |
| Stable-ish | `evt.SummonObject(object, x, y, z, speed[, count, randomRotate])` | Object catalogue and physics dependent. |
| Stable-ish | `evt.SummonRandomItem(level, kindItem, x, y, z, speed[, count, randomRotate])` | Uses the example item’s equipment kind and current loot rules. |
| Stable-ish | `evt.OpenChest(chest)` | Queues an opening. A shut chest can end the handler. See chest timing below. |
| Stable-ish | `evt.EnsureChestItem(chest, item[, gridX, gridY])` | Queued insertion request. No guarantee of space or placement. |
| Stable-ish | `evt.SearchLootProp(source) -> bool` | Scene loot source, returns whether handled. |
| Stable-ish | `evt.SpawnLootContainer(source) -> bool` | Scene-defined container, returns whether handled. |
| Stable-ish | `evt.ConsumeWorldItem(source) -> bool` | Scene-defined pickup, returns whether handled. |
| Stable-ish | `evt.SetPersistentItemMechanismState(source, visible, solid) -> bool` | Scene-specific persistent pickup mechanism. |
| Stable-ish | `evt.SetPersistentItemMechanismVariant(source, index) -> bool` | Variant numbering follows the asset. |
| Internal | `evt.SetHeldItem(item[, options])` | Overwrites cursor state. Options include instance fields. |
| Internal | `evt.ClearHeldItem()` | Can discard player property. |
| Internal | `evt.ReplacePartyInventoryItems(from, to) -> count` | Bulk mutation of unrelated items. |
| Internal | `evt.RemoveItems(item) or evt.RemoveItems(first, last, quantity)` | No success result. Two arguments do not request a quantity. |
| Internal | `evt.SetChestBit(chest, flag, on)` | Raw flags. The mod contract now allows one named flag on an owned map. |
| Internal | `evt.RefundChestArtifacts()` | Currently a no-op. No refund guarantee. |
| Internal | `evt.CanFitWorkshopMod(i, modId) -> item or 0` | Workshop-specific target selection. |
| Internal | `evt.FitWorkshopMod(i, modId) -> item or 0` | Workshop-specific state. |
| Internal | `evt.CreditImplantKills(kills)` | Implant progression. |
| Internal | `evt.ImplantKills(i, socket) -> kills, stage` | Implant socket vocabulary. |

### Dialogue, houses and followers

| Tier | Current call | Behavior and public limits |
|---|---|---|
| Stable | `evt.StatusText(text[, seconds])` | Localized status message. Default 2 seconds. |
| Stable | `evt.SimpleMessage(text)` | Localized dialogue message. Only the explicit text form. |
| Stable | `evt.NPCText(textId[, fallback]) -> string` | Dialogue text lookup. Supply a fallback. |
| Stable | `evt.IsHouseOpen(house) -> bool` | Check opening hours at the current game minute. |
| Stable | `evt.HasFollowerNpc(npc) -> bool` | Check a hired follower, distinct from a roster member. |
| Stable | `evt.SpeakNPC(npc)` | Request conversation with a declared NPC from an interaction. |
| Stable | `evt.EnterHouse(house)` | Request entry to a declared house from an interaction. |
| Stable-ish | `evt.SetMessage(text)` | May display immediately or buffer until the next dialogue operation. |
| Stable-ish | `evt.Question(text)` | Queues a prompt. No synchronous answer. |
| Stable-ish | `evt.AskQuestionWithAnswerSteps(event, fallback, text, choices[, heading])` | Typed response resumes the event at a step. |
| Stable-ish | `evt.AskChoiceWithAnswerSteps(event, fallback, text, choices[, heading])` | Buttons resume the event at a step. |
| Stable-ish | `evt.GetNPCTopic(npc, slot) -> topic or 0` | Effective slot, including overrides. Slot layout can change. |
| Stable-ish | `evt.SetNPCTopic(npc, slot, topic)` | Owned slots only. Prefer attaching a topic. |
| Stable-ish | `evt.MoveNPC(npc, house)` | Relocate an owned NPC. Affects resident lists and markers. |
| Stable-ish | `evt.SetNPCGreeting(npc, greeting)` | Owned dialogue state. |
| Stable-ish | `evt.SetNPCName(npc, name)` | Owned NPC. Keep identity independent of display text. |
| Stable-ish | `evt.SetNPCPicture(npc, picture)` | Portrait catalogue dependent. |
| Stable-ish | `evt.SetNPCProfession(npc, profession)` | Existing professions only. |
| Stable-ish | `evt.SetNPCItem(npc, item[, give])` | Give by default. Behavior depends on NPC inventory handling. |
| Stable-ish | `evt.SetNPCGroupNews(group, news)` | Group-wide change, restricted to owned groups. |
| Stable-ish | `evt.AddFollowerNpc(npc[, profession, weeklyCost]) -> bool` | Defaults 0, 0. Follow active recruitment rules. |
| Stable-ish | `evt.RemoveFollowerNpc(npc) -> bool` | Explicit follower only. Can change NPC availability. |
| Internal | `evt.RemoveFollowerProfession(profession) -> bool` | Removes first matching follower, potentially another mod’s. |
| Internal | `evt.AskQuestion(event, step[, textId, correctStep, answerIds...])` | Legacy string IDs and continuation conventions. |
| Internal | `evt.OpenMm9Rude(rudeId[, actor])` | MM9 dialogue backend. |
| Internal | `evt.AddMm9Hireling(rudeId) -> bool` | MM9 hiring state. |
| Internal | `evt.RemoveMm9Hireling(rudeId) -> bool` | MM9 hiring state. |
| Internal | `evt.RulesTopic(topic) -> text, offered, confirm or nil` | Ruleset-owned dialogue with possible side effects. |
| Internal | `evt.ReportDirective(id) -> ok, message, followers` | Hive campaign. |
| Internal | `evt.DirectiveState(id) -> state` | Hive campaign. |
| Internal | `evt.ReadyDirectives() -> ids` | Hive campaign. |
| Internal | `evt.UpdateDirectives() -> lines` | Hive campaign. |
| Internal | `evt.TakeDirectiveMail(mapStem) -> items` | Hive campaign. |

### Travel, timers and encounters

| Tier | Current call | Behavior and public limits |
|---|---|---|
| Stable | `evt.HasSavedLocation(key) -> bool` | Test a mod-scoped bookmark. |
| Stable | `evt.SaveCurrentLocation(key)` | Record map, continent and rounded coordinates. No facing. |
| Stable | `evt.ClearSavedLocation(key)` | Remove an owned bookmark. |
| Stable-ish | `evt.MoveToSavedLocation(key[, clearAfterUse]) -> bool` | Request accepted, not arrival. Keep the bookmark until success is known. |
| Stable-ish | `evt.MoveToMap(x, y, z[, yaw])`, `evt.MoveToMap(x, y, z, yaw, mapFile)` | Legacy yaw units, nil for default. The map name goes 5th and last or 9th (extended form below); anywhere else it is an error. |
| Stable-ish | `evt.TownPortalRefusal() -> string or nil` | Present the reason. Never branch on translated text. |
| Stable-ish | `evt.OpenTownPortal()` | Requests free portal selection. Map restrictions still matter. |
| Stable-ish | `evt.OpenDimensionDoor()` | Requests a configured cross-world destination screen. |
| Stable-ish | `evt.SetTransportRouteOverride(house, index, route)` | Named fields below. Reserve the route first. |
| Stable-ish | `evt.ClearTransportRouteOverride(house, index)` | Remove only an owned override. |
| Stable-ish | `evt.PushParty(dx, dy, distance)` | Horizontal displacement subject to collision. |
| Stable-ish | `evt.StartTimer(event[, delaySeconds])` | Resume an owned event’s timers in game seconds. Default one interval. |
| Stable-ish | `evt.StopTimer(event)` | Stop that event’s timers. State follows saved map timers. |
| Stable-ish | `evt.CallMapHook(name)` | Queues a map event titled `hook:<name>`. Require an exported target. |
| Stable-ish | `evt.SummonMonstersById(options) -> count, actors` | Prefer this to numbered encounter slots. Check actual count. See options below. |
| Stable-ish | `evt.SummonMonsters(slot, level, count, x, y, z, group, nameId)` | Uses the map encounter slot. No result or handles. |
| Stable-ish | `evt.CheckMonstersKilled(kind, id, count, invisibleAsDead) -> bool` | Legacy kill predicates vary by kind. Prefer a named group. |
| Stable-ish | `evt.CastSpell(spell, mastery, skill, x1, y1, z1, x2, y2, z2)` | Existing event spells between integer points. Varies by spell. |
| Stable-ish | `evt.FireMissile(token, x1, y1, z1, x2, y2, z2, damage, type, radius[, seconds, strikesParty]) -> bool` | Named projectile and damage type. True means fired. |
| Internal | `evt.Jump(encodedHorizontalVelocity, verticalVelocity)` | Encoded legacy direction and speed. |
| Internal | `evt.ArenaMonster(wave) -> family or 0` | Endless Arena selection logic. |

### Actors and factions

| Tier | Current call | Behavior and public limits |
|---|---|---|
| Stable | `evt.GetMapActorMonsterId(actor) -> monster or nil` | Includes corpses. Monster definition differs from placement. |
| Stable | `evt.GetMapActorPosition(actor) -> x, y, z or nil` | Unrounded foot position. |
| Stable | `evt.GetMapActorHp(actor) -> hp, maxHp or nil` | Current and scaled maximum. |
| Stable | `evt.IsMapActorDead(actor) -> bool` | Includes dying actors. Missing and hidden are not proof of death. |
| Stable | `evt.IsMapActorHostile(actor) -> bool` | Current hostility to the party. |
| Stable | `evt.IsMapActorWithinPartyDistance(actor, distance) -> bool` | Map units. |
| Stable-ish | `evt.ActorSeesParty(actor[, range]) -> bool` | Living actor in range with sight. Default 5120. |
| Stable-ish | `evt.GetMapPeasants() -> actors` | Filters visible living neutral peasants by protection rules. |
| Stable-ish | `evt.MoveActorTo(actor, x, y, z[, arrivalEvent, run]) -> bool` | Starts a move. Arrival callback can be interrupted. |
| Stable-ish | `evt.StopActorMove(actor) -> bool` | Stops scripted movement without its arrival event. |
| Stable-ish | `evt.IsActorMoving(actor) -> bool` | Tracks scripted moves only. |
| Stable | `evt.SetMapActorPosition(actor, x, y, z) -> bool` | Built (`map_objects` 3), own maps only and without `inAir`, whose handling varies by scene. |
| Stable-ish | `evt.SetMapActorHp(actor, hp) -> bool` | Living actor only, clamped to 1 through maximum. |
| Stable-ish | `evt.KillMapActor(actor) -> bool` | Real death with corpse and loot. No normal party kill XP. |
| Stable-ish | `evt.AddMonsterLoot(actor, item[, options]) -> bool` | Dead or dying target. Optional identified flag. Check success. |
| Stable-ish | `evt.ReviveMapActor(actor) -> bool` | Revives at the placement or fallback. Check repeat-loot rules. |
| Stable-ish | `evt.TurnActor(actor[, seconds]) -> bool` | Fight for the party, indefinitely if omitted. |
| Stable-ish | `evt.TurnGroup(group[, seconds]) -> bool` | Whether any member changed allegiance. |
| Stable-ish | `evt.WakeActor(actor) -> bool` | Wake a dormant actor. |
| Stable-ish | `evt.WakeGroup(group) -> bool` | Whether any dormant actor woke. |
| Stable-ish | `evt.SetActorTarget(actor, target) -> bool` | Another actor or the string "party". AI can retarget. |
| Stable-ish | `evt.SetActorImmobile(actor, on) -> bool` | Placement restriction. Saved on the map. |
| Stable | `evt.SetActorBehavior(actor, behaviorId) -> bool` | Built (`behaviors` 1): the mod's own behaviours on its own maps. |
| Stable | `evt.TriggerActor(actor, message) -> bool` | Built (`behaviors` 1): a message to that behaviour, on the mod's own maps. |
| Stable-ish | `evt.SetMonsterGroup(actorId, group)` | Actor group override. Legacy actor IDs require resolution. |
| Stable-ish | `evt.ChangeGroupToGroup(from, to)` | Remap a whole owned group. |
| Stable-ish | `evt.ChangeGroupAlly(group, ally)` | Group allegiance override. Avoid competing faction writes. |
| Stable-ish | `evt.SetGuardEnemyGroup(guard, enemy)` | Guard group 1–32767. Zero enemy clears targeting. |
| Stable-ish | `evt.SetMonsterRelation(left, right, relation)` | Map relation. Each side is a monster ID or {group=n}. |
| Stable-ish | `evt.SetLocalMonsterRelation(left, right, relation)` | Alias of SetMonsterRelation. Publish one spelling. |
| Stable-ish | `evt.SetMonsterItem(actorId, item[, give])` | Give by default. Separate from corpse loot. |
| Stable-ish | `evt.AttachActorItem(actor, model, node) -> bool` | Model socket names must match the rig. |
| Stable-ish | `evt.DetachActorItem(actor[, node]) -> bool` | Target a specific node to avoid clearing unrelated props. |
| Stable-ish | `evt.PlayActorClip(actor, clipOrList[, loopOrHold, overMotion])` | Single clip or sequence. Third argument can be "hold". |
| Stable-ish | `evt.FaceActorTo(actor, x, y[, seconds])` | Face a point. Interacts with movement and presentation. |
| Stable-ish | `evt.ClearActorPresentation(actor)` | Clears the actor’s presentation override. |
| Internal | `evt.SetActorRoutine(actor[, name])` | MM9 scene routine vocabulary. |
| Internal | `evt.SetMm9ActorCanReceiveDamage(actor, on) -> bool` | MM9-specific damage flag. |
| Internal | `evt.SetMonsterBit(actorId, bit, on)` | Raw actor attributes. The mod contract now allows Invisible or Hostile on an owned map. |
| Internal | `evt.SetMonGroupBit(group, bit, on)` | Raw group-wide attributes. |

### Doors, decorations and environment

| Tier | Current call | Behavior and public limits |
|---|---|---|
| Stable | `evt.GetDoorState(door) -> state or nil` | Open 0, closing 1, closed 2, opening 3. No door gives nil. |
| Stable | `evt.SetDoorState(door, action)` | Open 0, close 1, trigger 2. Motion is asynchronous. |
| Stable | `evt.IsDestructibleDestroyed(id) -> bool` | Persistent scene state for a declared target. |
| Stable | `evt.DamageDestructible(id, amount) -> bool` | Whether anything changed. Positive damage only. |
| Stable | `evt.DestroyDestructible(id) -> bool` | Whether anything changed. |
| Stable | `evt.SetDestructibleDamage(id, enabled) -> bool` | Toggle damage acceptance. Returns whether changed. |
| Stable | `evt.SetLight(ref, enabled)` | Toggle a declared indoor light. Publish symbolic references only. |
| Stable | `evt.PlayDecorationClip(cog, clip[, mode])` | Modes once (default), loop, end. Empty clip clears. |
| Stable-ish | `evt.StopDoor(door)` | Stop a moving mechanism. Continuation depends on mover type. |
| Stable-ish | `evt.SpinMover(door, action)` | Rotating brush. Actions on, off, toggle, reverse. |
| Stable-ish | `evt.RegisterOutdoorModelMechanism(id, model, dx, dy, dz, moveMs[, closed, moveParty])` | Runtime outdoor binding. Prefer authored scene data. |
| Stable-ish | `evt.SetOutdoorModelMechanismState(id, action)` | Registered outdoor mechanism only. |
| Stable-ish | `evt.SetSprite(cog, visible[, texture])` | Can address several decorations sharing a cog. |
| Stable-ish | `evt.MoveDecoration(cog, dx, dy, dz[, seconds])` | Offset from authored position. Zero offset returns home. Runtime only. |
| Stable-ish | `evt.AimDecoration(cog, degrees[, degreesPerSecond])` | Rotation relative to authored facing. |
| Stable-ish | `evt.DecorationAim(cog) -> degrees` | Current relative turn. |
| Stable-ish | `evt.RecoilDecoration(cog, distance, seconds)` | Presentation depends on the model. |
| Stable-ish | `evt.SetTexture(ref[, name])` | Face reference, omit texture to clear. Require a published face. |
| Stable-ish | `evt.SetTextureOutdoors(ref[, name])` | Outdoor variant. Face references depend on geometry. |
| Stable-ish | `evt.SetSectorAmbient(sector, level)` | Indoor level 0 brightest to 31 darkest. Negative restores. |
| Stable-ish | `evt.SetFog(r, g, b, near, far[, seconds, sky])` | RGB 0–255, 0 <= near < far, sky 0–1. Real-time fade, unsaved. |
| Stable-ish | `evt.ClearFog([seconds])` | Restore scene fog over real seconds. |
| Stable-ish | `evt.SetMist(amount[, seconds])` | 0–1 share of scene mist. Real-time fade, unsaved. |
| Stable-ish | `evt.SetSnow(0, enabled)` | Legacy mode zero. Outdoor weather interaction. |
| Stable-ish | `evt.SetRain(0, enabled)` | Legacy mode zero. Outdoor weather interaction. |
| Stable-ish | `evt.SetOutdoorSky([texture])` | Omit to reset. Outdoor presentation only. |
| Stable-ish | `evt.SetOutdoorFog([weak, strong])` | Legacy outdoor distances. No arguments reset. |
| Internal | `evt.SetOutdoorModelFacetTexture(modelIndex, faceIndex[, name])` | Physical indices move after rebuilds. |
| Internal | `evt.SetFacetBit(ref, bit, on)` | Raw face fields can affect collision and picking. |
| Internal | `evt.SetFacetBitOutdoors(ref, bit, on)` | Same issue for outdoor faces. |
| Internal | `evt.ChangeEvent(event)` | Mutates the active decoration’s encoded event offset. |

### Sound, cinematics and effects

| Tier | Current call | Behavior and public limits |
|---|---|---|
| Stable | `evt.PlaySoundName(name[, x, y, z])` | Named clip. All zero is nonpositional. |
| Stable | `evt.PlaySound(sound[, x, y])` | Declared sound ID. Both zero is nonpositional. |
| Stable | `evt.PlayCinematic(id[, doneEvent])` | Queue a declared map cinematic. Stabilize the one-argument form first. |
| Stable | `evt.CameraShake(intensity, seconds[, x, y, z, inner, outer])` | Nonnegative intensity and duration. Publish the two-argument form first. |
| Stable-ish | `evt.PlaySoundOnce(sound[, x, y])` | Deduplicates pending nonpositional requests. Positional calls can repeat. |
| Stable-ish | `evt.PlayVoiceLine(text, sound[, seconds, delaySeconds, follows, dropWhenBusy])` | Subtitle and speech queue. Leaving the map can discard lines. |
| Stable-ish | `evt.VoiceQueueBusy() -> bool` | Includes pending speech. Avoid timing quest state by audio. |
| Stable-ish | `evt.ShowMovie(movie, restoreAfterPlayback)` | Presentation and restoration depend on screen state. |
| Stable-ish | `evt.SkipCinematic()` | Limit to the mod’s own active cinematic. |
| Stable-ish | `evt.LightningFlash(x, y, z)` | Scene lighting and weather dependent. |
| Stable-ish | `evt.SpawnWorldEffect(effect, x, y, z[, scale, yawRadians])` | Named effect, scale defaults to 1. |
| Stable-ish | `evt.SpawnWorldModel(path, x, y, z[, scale, yawRadians, clip])` | Restrict paths to declared assets. Presentation only. |
| Stable-ish | `evt.SpawnActorEffect(actor, effect[, socket, seconds, scale])` | Carried effect. Socket depends on rig. |
| Stable-ish | `evt.StopActorEffect(actor[, effect])` | Omission can affect other effects. |
| Stable-ish | `evt.Beam(key, effect, x1, y1, z1, x2, y2, z2[, seconds])` | Mod-scoped beam. Zero duration means until stopped. |
| Stable-ish | `evt.BeamToParty(key, effect, x, y, z[, seconds])` | Tracks the party. Reusing the key replaces the beam. |
| Stable-ish | `evt.StopBeam(key)` | Stop an owned beam. |
| Internal | `evt.VoiceLinesStarted() -> lines` | Scenario instrumentation. |
| Internal | `evt.ReturnToMainMenu()` | Session control. |

### Engine and exporter internals

| Tier | Current call | Behavior and public limits |
|---|---|---|
| Internal | `evt.GetHookContext() -> table` | Unversioned context. Expose a per-event snapshot instead. |
| Internal | `evt.GetCurrentScreen() -> menuId` | Hook menu or zero, not a general screen query. |
| Internal | `evt.SetHookBlocked(on[, text])` | Veto of shared behavior. |
| Internal | `evt.SetHookDamage(amount)` | Competing damage writers. |
| Internal | `evt.SetHookRestFoodCost(cost)` | Shared rest calculation. |
| Internal | `evt.SetHookHouseTopics(actionIds)` | Replaces the topic list. Add a child instead. |
| Internal | `evt.ForPlayer(selector)` | Ambient selector leaks between operations. |
| Internal | `evt.Cmp(selector, value) -> bool` | Variable-specific comparison, including packed selectors. |
| Internal | `evt.Add(selector, value)` | Variable-specific mutation. |
| Internal | `evt.Subtract(selector, value)` | Includes special inventory behavior. |
| Internal | `evt.Set(selector, value)` | Arbitrary variable mutation. |
| Internal | `evt.GetRuntimeVariable(id) -> int` | Internal numeric storage. |
| Internal | `evt.SetRuntimeVariable(id, value)` | Internal numeric storage. |
| Internal | `evt.GetPartyVariable(id) -> int` | Shared campaign slots. |
| Internal | `evt.SetPartyVariable(id, value)` | Shared campaign slots. |
| Internal | `evt._BeginEvent(event)` | Resets execution context. |
| Internal | `evt._BeginCanShowTopic(event)` | Predicate setup. |
| Internal | `evt._PressAnyKey(event, step)` | Exported continuation. |
| Internal | `evt._RandomJump(event, step, targets) -> step` | Exported control flow. |
| Internal | `evt._SpecialJump(horizontal, vertical)` | Encoded velocity. |
| Internal | `evt._IsNpcInParty(rosterId) -> bool` | Same test as `HasPlayer`; older exports only, the exporter writes `evt.CanPlayerAct`. |

## Argument records

- **Dialogue** uses a dense array like `{{Answer = "Enter", Step = 1}, {Answer = "Leave", Step = 2}}`.
  The optional heading is `{Title = "...", Picture = "..."}` for a standalone event box. Use nonzero steps
  1–255 and a separate fallback. End the handler after queuing a prompt. The selected answer arrives on
  re-entry. Global Lua helpers for these calls take only the first four arguments.
- **Summons** use `evt.SummonMonstersById{monster=..., x=..., y=..., z=..., count=1}`. The useful subset is
  `count` (a positive integer for mods), `radius` (default 256), `group`, `peaceful`, `loot` and
  `nearActor`. The last replaces point and radius with checked placement beside an actor. A false `hostile`
  preserves the monster row’s disposition. Use `peaceful=true` to suppress hostility until provoked.
  The engine also accepts tuning, patrol, seed and world-specific fields. Keep these out of the initial
  contract. A failed placement can return zero and an empty array.
- **Travel** also accepts `evt.MoveToMap(x,y,z,yaw,unused,unused,textId,imageId,mapFile[,options])`.
  Options are `direct` and `keepHeight`. The long form has legacy confirmation and start-point conventions.
  Prefer declared destinations. For transport, the route fields are `destinationName`, `mapFileName`,
  `daysAvailable` (seven flags), `travelDays`, `x`, `y`, `z`, `directionDegrees`, `requiredQBit` and
  `useMapStartPosition`.
- **RulesetInfo** returns `id`, `soloRun`, `difficulty`, `bolsterLevel`, `dimensionRun`, `challengeMode`
  and `encounterDensity`. Optional ruleset-specific values should never select a core quest path.
- **Rewards** need a transaction. The current `Party::removeItemFromMember` loops and can return false
  after removing some items. `GivePartyMemberItem` can choose another recipient. Checking both return
  values after calling both operations cannot undo a partial exchange.

## Shared Lua helpers

These are the 148 functions defined on `eventSupport`, with the 24 hook registrations listed
[above](#current-hook-registrations). The following tables use the preferred current global spelling where
available. Positional names follow the Lua source. See the native call for optional arguments and defaults.
Lowercase compatibility aliases and `PlayerVar` (alias of `Player`) inherit no separate public guarantee.
The function tiers indicate which behavior to expose. Use the direct native spelling when the helper only
forwards. For helper-only candidates, provide an explicit target instead of relying on `evt.ForPlayer`.

Do not publish the mutable `evt.map`, `evt.global`, `evt.CanShowTopic`, `evt.meta`, `evt.const`, `Game.NPCText`
or support tables. Freeze a read-only subset of `Season`, `MechanismState` and `DoorAction`. Treat
`ActorKillCheck`, `Damage`, `FaceAnimation`, `ItemType`, `Skills` and `SkillCheck` as stable-ish named
constants only when their consumer is exposed. Keep variable tags, selector packing, raw flags and menu
actions private. In particular `ensurePackedSelector` treats values above 65535 as already encoded. The
direct quest bindings take a QBit ID and avoid that ambiguity.

### Variables and journal

| Tier | Current helper | Behavior or native equivalent |
|---|---|---|
| Internal | `PackSelector(tag, index) -> selector` | Packed variable encoding. Use a typed content reference. |
| Internal | `EnsurePackedSelector(selectorOrIndex, tag) -> selector` | Packed variable encoding. Use a typed content reference. |
| Internal | `QBit(index) -> selector` | Packed variable encoding. Use a typed content reference. |
| Internal | `Award(index) -> selector` | Packed variable encoding. Use a typed content reference. |
| Internal | `InventoryItem(index) -> selector` | Packed variable encoding. Use a typed content reference. |
| Internal | `AutonoteBit(index) -> selector` | Packed variable encoding. Use a typed content reference. |
| Internal | `Player(index) -> selector` | Packed variable encoding. Use a typed content reference. |
| Internal | `PlayerBit(index) -> selector` | Packed variable encoding. Use a typed content reference. |
| Internal | `MapVar(index) -> selector` | Packed variable encoding. Use a typed content reference. |
| Internal | `DecorVar(index) -> selector` | Packed variable encoding. Use a typed content reference. |
| Internal | `Counter(index) -> selector` | Packed variable encoding. Use a typed content reference. |
| Internal | `History(index) -> selector` | Packed variable encoding. Use a typed content reference. |
| Internal | `SelectorIndex(selector) -> index` | Packed variable encoding. Use a typed content reference. |
| Internal | `IsQBitSet(selector) -> bool` | Legacy bit packing. Use the direct quest functions, especially above 65535. |
| Internal | `SetQBit(selector)` | Legacy bit packing. Use the direct quest functions, especially above 65535. |
| Internal | `ClearQBit(selector)` | Legacy bit packing. Use the direct quest functions, especially above 65535. |
| Stable | `HasAward(awardId) -> bool` | Test an award on the selected hero. Require explicit public targeting. |
| Stable | `SetAward(awardId)` | Change an owned award. Require explicit public targeting. |
| Stable | `ClearAward(awardId)` | Change an owned award. Require explicit public targeting. |
| Stable | `IsAutonoteSet(noteId) -> bool` | Test a journal note. |
| Stable | `SetAutonote(noteId)` | Change an owned note. |
| Stable | `ClearAutonote(noteId)` | Change an owned note. |
| Stable-ish | `HasItem(itemId) -> bool` | Selector-dependent item query. Prefer a scoped inventory check. |
| Stable | `HasEverOwnedItem(itemId) -> bool` | See `evt.HasEverOwnedItem`. |
| Stable | `HasItemAnywhere(itemId) -> bool` | See `evt.HasItemAnywhere`. |
| Internal | `RemoveItem(itemId)` | Implicit selector and removal policy. |
| Stable-ish | `GiveItem(...)` | See `evt.GiveItem`. |
| Stable-ish | `eventSupport.anyQBitSet(qbits) -> bool` | Test a list of bits. Rebuild over direct bit reads before exposing. |
| Internal | `eventSupport.tryRecoverLostItem(entries) -> bool` | Recovery heuristics and hardwired dialogue. |
| Stable | `HasPlayer(rosterId) -> bool` | Test active roster membership. A hero at the inn counts only in Solo and Lone hero runs, which cannot take anyone along. |
| Internal | `IsPlayerBitSet(bitId) -> bool` | Member bit selector with implicit target. |
| Internal | `SetPlayerBit(bitId)` | Member bit selector with implicit target. |
| Internal | `ClearPlayerBit(bitId)` | Member bit selector with implicit target. |
| Internal | `IsAtLeast(selector, value) -> bool` | Raw selectors, import mapping or counter storage. |
| Internal | `eventSupport.mergedClassIdToEngineClassId(value) -> id` | Raw selectors, import mapping or counter storage. |
| Internal | `AddValue(selector, value)` | Raw selectors, import mapping or counter storage. |
| Internal | `SetValue(selector, value)` | Raw selectors, import mapping or counter storage. |
| Internal | `SubtractValue(selector, value)` | Raw selectors, import mapping or counter storage. |
| Internal | `AddToCounter(counterSelector, value)` | Raw selectors, import mapping or counter storage. |
| Internal | `SetCounter(counterSelector, value)` | Raw selectors, import mapping or counter storage. |

### Interactions and registration

| Tier | Current helper | Behavior or native equivalent |
|---|---|---|
| Internal | `eventSupport.registerScopeEvent(scopeName, tableName, eventId, title, handler, hint)` | Shared handler tables or replacement. Never remove another owner’s event. |
| Internal | `eventSupport.removeScopeEvent(scopeName, tableName, eventId)` | Shared handler tables or replacement. Never remove another owner’s event. |
| Internal | `RemoveMapEvent(eventId)` | Shared handler tables or replacement. Never remove another owner’s event. |
| Internal | `RemoveGlobalEvent(eventId)` | Shared handler tables or replacement. Never remove another owner’s event. |
| Internal | `ReplaceMapEvent(eventId, title, handler, hint)` | Shared handler tables or replacement. A mod calls `mod.replaceEvent` for an event its `mod.yml` declares. |
| Internal | `ReplaceGlobalEvent(eventId, title, handler, hint)` | Shared handler tables or replacement. Never remove another owner’s event. |
| Internal | `eventSupport.appendScopeEvent(scopeName, tableName, eventId, handler)` | Shared handler tables or replacement. Never remove another owner’s event. |
| Stable-ish | `AppendMapEvent(eventId, handler)` | Append after a handler. Only on declared extension points. |
| Stable-ish | `AppendGlobalEvent(eventId, handler)` | Append after a handler. Only on declared extension points. |
| Stable | `RegisterEvent(eventId, title, handler, hint)` | Register an owned interaction. Reject duplicate IDs before registration. |
| Stable | `RegisterGlobalEvent(eventId, title, handler, hint)` | Register an owned interaction. Reject duplicate IDs before registration. |
| Stable-ish | `RegisterNoOpEvent(eventId, title, hint)` | Reserve an owned no-op with a title or hint. |
| Stable-ish | `RegisterGlobalEventLearnedEffect(eventId, autonoteId, effect)` | Show an effect hint after learning an autonote. |
| Stable-ish | `RegisterGlobalNoOpEvent(eventId, title, hint)` | Reserve an owned no-op with a title or hint. |
| Stable | `RegisterCanShowTopic(eventId, handler)` | A pure visibility predicate for an owned dialogue topic. |

### Travel and event helpers

| Tier | Current helper | Behavior or native equivalent |
|---|---|---|
| Stable | `Point(x, y, z) -> point` | Return a point record with x, y and z. |
| Stable-ish | `MoveToMap(destination)` | Unpacks the legacy travel tuple. |
| Stable-ish | `RegisterOutdoorModelMechanism(mechanismId, modelName, dx, dy, dz, moveTimeMs, closed, moveParty)` | See `evt.RegisterOutdoorModelMechanism`. |
| Stable-ish | `SetOutdoorModelMechanismState(mechanismId, action)` | See `evt.SetOutdoorModelMechanismState`. |
| Stable | `SaveCurrentLocation(name)` | See `evt.SaveCurrentLocation`. |
| Stable | `HasSavedLocation(name) -> bool` | See `evt.HasSavedLocation`. |
| Stable-ish | `MoveToSavedLocation(name, clearAfterUse) -> bool` | See `evt.MoveToSavedLocation`. |
| Stable | `ClearSavedLocation(name)` | See `evt.ClearSavedLocation`. |
| Stable-ish | `SetTransportRouteOverride(houseId, routeIndex, route)` | See `evt.SetTransportRouteOverride`. |
| Stable-ish | `ClearTransportRouteOverride(houseId, routeIndex)` | See `evt.ClearTransportRouteOverride`. |
| Stable-ish | `CastSpellFromTo(spellId, mastery, skill, from, to)` | Two Point records and an existing event spell. |
| Stable-ish | `PickRandomOption(eventId, step, options) -> option` | Event RNG choice from a nonempty array. Prefer direct RandomBetween. |
| Stable-ish | `AskQuestionWithAnswerSteps(eventId, fallbackStep, question, choices)` | See `evt.AskQuestionWithAnswerSteps`. |
| Stable-ish | `AskChoiceWithAnswerSteps(eventId, fallbackStep, question, choices)` | See `evt.AskChoiceWithAnswerSteps`. |
| Internal | `SetMapMetadata(metadata)` | Replaces shared metadata fields. |
| Stable-ish | `SetMapContextAction(eventId, metadata)` | Contextual hint and action metadata on owned interactions. |
| Stable-ish | `AppendMapOnLoadEvent(eventId)` | Append a declared ID to a lifecycle list. |
| Stable-ish | `AppendMapOnLeaveEvent(eventId)` | Append a declared ID to a lifecycle list. |
| Stable | `RegisterMapOnLoadEvent(eventId, title, handler, hint)` | Register a lifecycle handler. See timing below. |
| Stable | `RegisterMapOnLeaveEvent(eventId, title, handler, hint)` | Register a lifecycle handler. See timing below. |
| Stable-ish | `RegisterMapTimerEvent(eventId, intervalSeconds, handler, title, hint, initialDelaySeconds)` | The stock helper replaces an event by ID. The mod API requires a free ID. |
| Internal | `eventSupport.appendGlobalOnLoadEvent(eventId)` | Internal lifecycle list editing. |
| Stable | `RegisterGlobalOnLoadEvent(eventId, title, handler, hint)` | Register a lifecycle handler. See timing below. |
| Stable-ish | `RegisterGlobalTimerEvent(eventId, intervalSeconds, handler, title, hint, initialDelaySeconds)` | Repeating game timer. Registration currently removes the prior event by ID. |

### Party, followers and time

| Tier | Current helper | Behavior or native equivalent |
|---|---|---|
| Stable | `IsFlying() -> bool` | Party movement or invisibility test. |
| Stable | `IsInvisible() -> bool` | Party movement or invisibility test. |
| Stable | `HasFollowerProfession(professionId) -> bool` | Check whether a profession is present. |
| Internal | `RemoveFollowerProfession(professionId) -> bool` | See `evt.RemoveFollowerProfession`. |
| Stable | `HasFollowerNpc(npcId) -> bool` | See `evt.HasFollowerNpc`. |
| Stable-ish | `AddFollowerNpc(npcId, professionId, weeklyCost) -> bool` | See `evt.AddFollowerNpc`. |
| Stable-ish | `RemoveFollowerNpc(npcId) -> bool` | See `evt.RemoveFollowerNpc`. |
| Stable | `CurrentGameMinutes() -> int` | See `evt.CurrentGameMinutes`. |
| Stable | `NPCText(textId, fallback) -> string` | See `evt.NPCText`. |
| Stable-ish | `CurrentContinent() -> int` | See `evt.GetCurrentContinent`. |
| Stable-ish | `AdvanceGameMinutes(minutes)` | See `evt.AdvanceGameMinutes`. |
| Stable-ish | `RestAndHealParty()` | See `evt.RestAndHealParty`. |
| Internal | `GetRuntimeVariable(variableId) -> int` | See `evt.GetRuntimeVariable`. |
| Internal | `SetRuntimeVariable(variableId, value)` | See `evt.SetRuntimeVariable`. |
| Stable-ish | `CurrentEventSpellId() -> spell or 0` | See `evt.GetActiveEventSpellId`. |
| Stable-ish | `CurrentEventId() -> eventId` | Last helper-set event ID, initially 0. No durable identity. |
| Internal | `GetPartyVariable(variableId) -> int` | See `evt.GetPartyVariable`. |
| Internal | `SetPartyVariable(variableId, value)` | See `evt.SetPartyVariable`. |

### Classes, inventory and rewards

| Tier | Current helper | Behavior or native equivalent |
|---|---|---|
| Stable | `GetClassId(className) -> id or -1` | See `evt.GetClassId`. |
| Stable | `GetClassName(classId) -> string` | See `evt.GetClassName`. |
| Stable | `GetPlayerClass(playerIndex) -> classId or -1` | See `evt.GetPlayerClass`. |
| Stable | `GetPlayerClassName(playerIndex) -> string` | See `evt.GetPlayerClassName`. |
| Stable-ish | `SetPlayerClass(playerIndex, classIdOrName) -> bool` | See `evt.SetPlayerClass`. |
| Stable | `PlayerItemCount(playerIndex, itemId) -> int` | See `evt.PartyMemberItemCount`. |
| Stable | `PlayerHasItem(playerIndex, itemId) -> bool` | Uses PlayerItemCount > 0, including equipment. |
| Stable | `GivePlayerItem(playerIndex, itemId, quantity) -> bool` | See `evt.GivePartyMemberItem`. |
| Internal | `ReplacePartyInventoryItems(fromItemId, toItemId) -> count` | See `evt.ReplacePartyInventoryItems`. |
| Stable | `PlayerKnowsSpell(playerIndex, spellId) -> bool` | See `evt.PartyMemberKnowsSpell`. |
| Stable-ish | `ForgetPlayerSpell(playerIndex, spellId) -> bool` | See `evt.ForgetPartyMemberSpell`. |
| Stable-ish | `RemovePlayerItem(playerIndex, itemId, quantity) -> bool` | See `evt.RemovePartyMemberItem`. |
| Internal | `ApplyLichTransformation(playerIndex) -> bool` | See `evt.ApplyLichTransformation`. |
| Stable | `GetClassSkillCap(classIdOrName, skillName) -> mastery` | See `evt.GetClassSkillCap`. |
| Stable | `CanClassLearnSkill(classIdOrName, skillName, requiredMastery) -> bool` | See `evt.CanClassLearnSkill`. |
| Stable | `CanPlayerLearnSkill(playerIndex, skillName, requiredMastery) -> bool` | See `evt.CanPlayerLearnSkill`. |
| Stable | `GetPlayerSkill(playerIndex, skillName) -> level, mastery` | See `evt.GetPlayerSkill`. |
| Stable-ish | `SetPlayerSkill(playerIndex, skillName, level, mastery) -> bool` | See `evt.SetPlayerSkill`. |
| Stable | `PlayerClassMatches(playerIndex, classIdOrNameOrList) -> bool` | Test an existing class ID, key or list of either. |
| Internal | `ApplyPlayerRewards(playerIndex, rewards)` | Broad selector-based rewards. Use one validated transaction. |
| Stable | `PartyMembers() -> slots` | Array of current zero-based party slots. |
| Stable-ish | `PromotePlayers(promotion) -> result` | Batch promotion with optional rewards. Separate eligibility and reward failure first. |
| Stable-ish | `SetLocalFactionRelations(relations)` | Faction triples applied at map load. Publish only named scopes. |
| Stable-ish | `SetNPCName(npcId, name)` | See `evt.SetNPCName`. |
| Stable-ish | `SetNPCPicture(npcId, pictureId)` | See `evt.SetNPCPicture`. |
| Stable-ish | `SetNPCProfession(npcId, professionId)` | See `evt.SetNPCProfession`. |
| Internal | `SetGlobalMetadata(metadata)` | Writes shared global metadata. |

## Release checks

1. Compare every registration and helper declaration to this list. Assign new functions a tier explicitly.
   Check aliases against their real implementations. Keep public wrappers out of the internal helper table.
2. Run an unchanged older mod through a map action, topic predicate, kill, refill, travel, save and reload.
   Test two mods registering on the same map, including a duplicate owned key. Prove that predicate polling
   and loading metadata cannot grant anything. Check disabled and missing optional features.
3. Exercise each stable call’s successful and missing-target cases, units, return arity, write scope and
   failure behavior. Include QBits above 65535, missing actor versus actor zero, shared pouches, full
   inventory, refused chests and interrupted travel. Cover indoor and outdoor maps, Standard and MAW,
   party and Solo. Require host-side execution before claiming co-op support.
4. Keep separate examples for stable-ish features. A call can graduate when its semantics and payload are
   specified, the same tests pass across supported contexts, and a maintainer accepts the compatibility cost.

### Source of the inventory

- [EventRuntime.cpp](../../game/events/EventRuntime.cpp) registers the native calls and dispatches events.
  [ScriptedEventProgram.cpp](../../game/events/ScriptedEventProgram.cpp) reads the metadata.
- [event_support.lua](../../assets_dev/engine/scripts/common/event_support.lua) defines the helpers and aliases.
  [Party.cpp](../../game/party/Party.cpp) implements inventory and recipient selection.
- [IndoorWorldRuntime](../../game/indoor/IndoorWorldRuntime.cpp) and
  [OutdoorSceneRuntime](../../game/scene/OutdoorSceneRuntime.cpp) supply combat notifications.
  [GameplayDialogController](../../game/gameplay/GameplayDialogController.cpp),
  [HouseInteraction](../../game/gameplay/HouseInteraction.cpp) and
  [GameplayScreenController](../../game/gameplay/GameplayScreenController.cpp) supply UI notifications.
- This catalogue covers shared event scripts. Actor behavior `self` methods, world-specific Lua libraries,
  scenario commands and exporter internals outside the event environment have separate lifecycles.
