# A stable contract for content mods

Design proposal, 2026-12-19. [Named mods](../NAMED_MODS.md) describes the running game.
The [implementation plan](MODDING_IMPLEMENTATION.md) gives the work order, ID policy and acceptance tests.
All examples below are proposed author syntax. Today's loader will refuse them.

**The first promise should be that two independently written adventures can share a town.** One author puts
a cellar entrance, a new NPC and a quest in New Sorpigal. Another adds a merchant, a sound and an encounter
nearby. Both should work in either order. The cellar author can ship a new reward without copying a town,
a dialogue file or an item table. An engine update fixing a third NPC must reach both players.

Keep three ways to contribute. **Add** a record with its own identity, **attach** a new child to an existing
record, or **patch** a specific published field. Most mods should need only the first two. Reserve Lua for
behavior such as a quest condition or an action. Define content at load time so the game can validate, index,
save and explain it before any action runs.

[The table inventory](MOD_TABLES.md) classifies every current engine table. The first target covers 33 files,
plus existing world contributions such as item effects. That is a roadmap. Publish support per tested operation.

## What an author would ship

A directory during development, the same tree in a ZIP for distribution. One `mod.yml` at the root.

```yaml
format: 2
id: saltwatch
name: Saltwatch
version: "1.0.0"
api: "1.0"
save_schema: 1
worlds: [mm6]
tables:
  - {table: items, append: tables/items.yml}
  - {table: quests, append: tables/quests.yml}
  - {table: npc_topics, attach: tables/topics.yml}
  - {table: map_stats, patch: tables/maps.yml}
maps:
  - {world: mm6, file: saltwatch_cellar.blv, kind: new}
  - {world: mm6, file: oute3.odm, kind: overlay, operations: maps/entrance.yml}
scripts: [events/cellar.lua]
```

The item file defines both a reward and the proof the player brings back. Here `base` names a proposed
catalogue template. Place the seal in the cellar chest by referring to `warden_seal` in its contents.

```yaml
- id: tide_ring
  base: ring
  name: Ring of the Ebb
  rarity: relic
  value: 8000
  icon: saltwatch_ring
  ground_model: saltwatch_ring
  distribution: placed_only
  effects:
    water_resistance: 30
    might: -5
- id: warden_seal
  base: quest_item
  name: Warden's Seal
  icon: saltwatch_seal
  ground_model: saltwatch_seal
  distribution: placed_only
```

The quest item uses the same item registry as the ring. The template supplies a non-equippable type,
zero value and the `QuestItem` flag. Placement and random loot eligibility are separate from that flag.
The seal has one item identity, `saltwatch:item/warden_seal`. Its possession can change independently
of the QBits recording the warden's death and the bounty payment.

Attach the new conversation to Andover Potbello. In this example the catalogue exports a stable name
for NPC 786. The author never needs to know which of his dialogue slots are free.

```yaml
- target: mm6:npc/andover_potbello
  id: ask_about_warden
  title: The cellar warden
  visible_when: ready
  action: collect
  hand_in: warden_bounty
```

In the quest file, give the topic a single source for the checks, reward and marker.

```yaml
- id: warden_bounty
  journal: Bring the Warden's Seal from the cellar chest to Andover Potbello in New Sorpigal.
  bits: [warden_defeated, paid]
  requires: [warden_defeated]
  forbids: [paid]
  consume: [{item: warden_seal, quantity: 1}]
  reward: {item: tide_ring}
  set: [paid]
```

The corresponding map patch below is optional. It illustrates the cost of intentionally changing an existing
value. A mod that just wants a cellar leaves this file and declaration out.

```yaml
- target: world.mm6.map.oute3
  expect: {name: New Sorpigal}
  set: {name: New Sorpigal and Saltwatch}
```

Use names in YAML for hand editing. Support bulk tab-separated input with **published field names** for
spreadsheets and Studio. Both feed the same validation. Omitted patch fields stay untouched. Permit clearing
only where the schema defines it. Reject unknown names, duplicate keys, invalid types, ambiguous targets,
non-finite numbers and lossy conversions. Version template defaults as part of the schema. Never infer them
from the current contents of an arbitrary base item.

## Build on the existing game

| Already there | What needs to change |
|---|---|
| `game/content/NamedMods.cpp`, `engine/AssetFileSystem.cpp`, `mods/enabled.yml`, `mods list/enable/disable` and Studio's `oymap mod pack/install` | Keep enablement, explicit order, restart and installed folders. Add a versioned reader to the existing system. Leave format 1 and loose overrides working as documented. |
| `ContentTableComposer` has keyed and map-keyed rows, item checks, cell patches and column appends. Named mods currently use key column 0 and header row 0. | Describe the actual key, fields and allowed operations once per logical table. Reuse the composers and typed readers. |
| `GameDataLoader::applyActiveRulesetTable` runs ruleset, layers and named mods. Some world rows arrive **after** it. `map_navigation.txt` and `GameAudioSystem::initializeSoundCatalog` read separately. | Apply format 2 at each table's final composition point after shipped contributions. Route every reader of that table through that result, including audio and tools. |
| `WorldManifest::tableContributions` already carries sounds, effects, monsters, items, decorations and more. `ItemTable` checks effect profiles and sets. | Let the same consumers accept owned mod contributions with explicit world targets. Keep package ownership separate from the world where a thing appears. |
| `SceneOverlayPaths` discovers files by name. Some lists append, others are replaced. Studio has `ids.lock.yml`, builds new maps and knows how to import overlays. | Carry independent operations and symbolic references through the final merge. Avoid shipping an author's snapshot of a town list. |
| `ScriptedEventProgram` collects metadata and `EventRuntime` runs handlers. The same source can be evaluated more than once. | Separate registration from play. Expose a tested subset to each mod, with owned handlers and data. |

### One catalogue, a few operations

Put the descriptions beside the loaders that understand the data. A normal table should need one declaration
and a consumer test. The declaration names the logical table, supported API version, record key, normalization,
ID owner, fields with types and defaults, references, allowed operations and the typed consumer. Source column
positions, headers and legacy aliases stay internal. Generate the Studio schema, documentation and a queryable
list of allowed fields from those same declarations.

| Shape | Merge rule | Example |
|---|---|---|
| Unique key | Add one new key, patch named fields of a single match | Map, house, item, journal entry |
| Multiple keys | Compare the entire normalized tuple | Item, doll type and equipment slot |
| Children | Add an owned child ID under a known parent. Validate semantic duplicates and capacity too. | Monster drops, topics, stock, scene objects |
| Matrix | Add one complete named axis or edit an allowed intersection | A voice set is a column. A reaction is a row. |
| Structured data | Let the existing typed reader merge named entries and enforce its invariants | Item sets, monster modifiers, portal groups |

No automatic append to arbitrary TXT or recursive merge of arbitrary YAML. In `map_stats.txt` the header is
the third row and several fields are called `#`. In `monster_death_drops.txt` the repeated first key is intentional.
In `sounds.txt` the first field is a filename. New files get an explicit disposition in a coverage test.
Only genuinely new shapes need new composition code. A typed reader silently skipping the new row is a failure.

### Resolve the whole selection before play

1. Discover packages once at startup. Choose the active world set, ruleset, permanent layers and scenario as
   today. Preserve the fast path when there are no mods. Do final validation when the selected
   combination is known, including when loading a save. Cache only for that combination.
2. Check API versions, world requirements, explicit mod dependencies and ID claims. A required mod must be
   enabled earlier and satisfy its declared version constraint. Diagnose missing dependencies, cycles and bad
   ordering. Never silently reorder the player's list.
3. Build the shipped result using today's order, including world contributions and overlays. Collect all
   declared additions and resolve references before applying attachments and patches in enabled order.
   Allow references only to self, public shipped IDs or declared dependencies. Apply each contribution once.
4. Type-check and cross-check the result with the actual readers. Prepare indices, scene bindings and Lua
   registrations before publishing them. Avoid loading every map mesh at startup. Check map operations against
   a build index at pack time and recheck the actual target before entering a map.
5. On a gameplay conflict, refuse the selected combination with both owners, paths, line numbers, key, field, expected
   and actual values. Keep the prior session usable. A deferred map failure cancels travel before changing the
   current map. Never play with half of a mod. Format 1 can currently drop just one table under a ruleset.

**Conflict policy.** Different fields on one record compose. Different children under the same parent compose.
Two owners of one ID, normalized asset path or exclusive action fail. Two writes to the same field fail, even
if the enabled order is clear. A compatibility mod may explicitly depend on the first writer, name it and
match its expected value to supersede that write. No implicit upsert, row deletion, raw column numbers or
whole-file replacements in format 2. Keep legacy file shadowing visibly labelled in diagnostics. If a loose
or legacy file shadows a required input, report it and revalidate the effective input.

### IDs and saves

See [Continuing an adventure across mod updates](MOD_SAVE_COMPATIBILITY.md) for the proposed upgrade rules,
player recovery options, map rebuild and refill examples, and acceptance tests.

**Name every registered definition once.** Use the same key in data, map placements, dialogue, Lua and
quest markers. The field supplies the kind. In Saltwatch, `item: warden_seal` means
`saltwatch:item/warden_seal`. A second mod can use that qualified key if Saltwatch exports it and the
second mod declares the dependency. A bare name always belongs to the caller. Never search enabled mods
by name or use a translated label. Reject unknown, private, ambiguous or wrong-kind references.

This applies equally to monsters, NPCs, recruits, houses, QBits, topics, sounds, events and assets.
Use existing canonical keys where available, including `world.mm6.map.oute3`. A map added to MM6 belongs
to MM6 for travel. Record its contributing mod separately. Resolve a child such as a chest within its
declared map. A reference grants no right to change another package's record.

See the [ID ownership rules](MODDING_IMPLEMENTATION.md#id-ownership) and
[collision audit](MODDING_IMPLEMENTATION.md#collision-audit).
For fully symbolic references, allocate compact numbers for the selection and preserve the bindings in saves.
For embedded numbers, extend Studio's project lock to publish exact fixed claims. A format 2 author may
optionally reserve a block with `idRanges`. Keep that option for imported content or coordinated packs.
Check actual records and reservations, including layers and every available ruleset. Custom QBits start at
10000. Check the narrowest consumer and dense table size before allocating.

Refuse conflicting fixed assignments before play and report both owners. Never renumber a saved item
because a mod moved in the list. Keep a domain fixed until every reference path supports symbolic binding.
Retire removed published IDs permanently.

- Record ordered mod IDs, release versions, API requirements, save schemas, content fingerprints and ID bindings
  in modded saves. Keep existing unmodded and legacy saves readable under their current rules.
- Initially require the same gameplay packages and order to resume. On mismatch show what to reinstall or
  enable before touching the live game. Keep the old file intact. This protects a carried relic even when the
  party saved in a stock town. Do not silently drop it, reset its quest or substitute the new owner of a number.
- Permit an upgrade only with declared compatible save schemas, unchanged existing bindings and checked map
  layouts, or an explicit migration on a copy. A matching version with different gameplay bytes needs a diagnostic.
  Distinguish compatibility of an old mod with a new **engine** from compatibility of two **mod releases**.
- Keep [saved map identity](../SAVED_MAP_STATE_IDENTITY.md). An overlay changing a visited layout may reset
  doors, chests and map variables. The special outdoor case already preserves a pure tail of extra BModels.
  Never promise arbitrary mid-campaign enablement. Keep permanent quest progress in campaign state.
- For co-op, extend `GameApplication::coopContentIdentity`. It already sends mod order and versions and checks
  gameplay directories. Include contributed rows, files outside those directories and resolved bindings.
  Require matching gameplay content and host-owned event execution before advertising co-op support.
  Exclude [translation add-ons](#translations) and bundled PO files from both gameplay comparisons.

## Maps, people and rewards

**New dungeon or outdoor map.** Let Studio produce the normal BLV or ODM, scene, entry points, map row,
presentation and events. Check a route in and a return destination, including arrival position, world and
transition text. Offer a simple entrance object on an existing map that binds to a named destination.
A usable cellar needs no rewrite of the surface map.

**Existing maps.** Collect entries by map, kind and owner-local ID. Append once after the shipped scene.
Resolve references to actors, chests, doors, events and placements after composing all additions. Assign
physical indices then. Never let a second mod accidentally bind to the first mod's monster number. For a
change to a shipped object require a published anchor or a Studio import reference with an expected identity.
A missing or changed anchor fails with its map and name. Never guess the nearest object.

| Scope | Target |
|---|---|
| First | Decorations and clickable entrances, NPCs, actors, spawn points, ground items, chests, ambient sounds, lights, hints, map notes and event bindings. Validate sectors or terrain, reachability and links. |
| Next | Ladders, destructibles, water, triggers, cinematic tracks and named edits of existing placements. Preserve all unrelated entries even where today's Studio exports a whole list. |
| Buildings | Start with a visible prop and clickable entrance to a separate interior or house service. For a walkable outdoor structure add a Studio-built BModel fragment at the tail. Resolve faces, collision, picking, minimap, lighting and navigation against the combined map. Check overlaps. |
| Outside the initial contract | Cutting through existing indoor walls, joining sectors or portals, reshaping terrain and replacing baked geometry. A separate interior reached through a door is much cheaper to support. |

**Monsters.** A new species needs matching stats and descriptor, an existing AI family, faction relations,
art and animations, sounds, attack/projectile references, optional existing modifiers, drops and a placement
or encounter pool. Check the encounter generator's family and variant assumptions separately from a single
placed actor. Reuse [monster modifiers](../MONSTER_MODIFIERS.md) before considering a script. Since 2026-12-22 a mod's
[actor behaviours](../modding/MONSTERS.md#behaviours-the-mods-own-actor-scripts) run over the native AI in a Lua
state of the mod's own.

**Quests and dialogue.** Add a journal entry, owned QBits, NPC or topic, optional greeting, visibility rule,
hand-in requirements and reward. Treat a topic attached to a stock NPC as an extra child. Never overwrite
a numbered topic slot. Reject a full destination until the UI can present it. Reuse the same requirements
for dialogue, [quest markers](../QUEST_MARKERS.md) and reward checks. Support alternate responses based on
class, existing skills, stats, party inventory and quest state. A simple delivery quest should need no Lua.

**PCs and dolls.** Distinguish a recruitable adventurer (`roster` plus join offer), a selectable portrait
(`character_data`, race, class, voice, face frames, hands and body) and a new equipment layout. Check creation
filters, recruitment rules, equip, paperdoll, speech and save/load separately. Start by reusing an existing
body layout with new art. `ItemTable.cpp` currently restricts placements to doll types 0–5. New shapes require
data-driven coverage of worn equipment, hand layers and offsets for existing items as well as new ones.

**Items, artifacts and relics.** Lower named effects to the existing `item_effects` contribution and
`ItemContentEffect`. Derive a unique matching profile for the item. Support signed attributes, HP/SP, armor,
attack, damage, resistances, existing skills, regeneration and supported elemental damage ranges. Publish
only flags with tested consumers. Use `item_sets` for piece thresholds. Rarity, effects, distribution and
uniqueness are independent. `placed_only` must exclude random generation, including rare rolls. Explicit
world pools respect [loot rules](../LOOT_POOL.md). Track unique grants across drops, scripted rewards and
save/load. Check tooltips, stats on equip and removal, broken items and MAW scaling. A special case keyed to
an existing artifact number in `ItemEnchantRuntime` does not become public by copying its rarity or name.

**Assets.** Keep assets under their owner's namespace, allow references to documented stock assets and cook
source art through Studio for release packs. Include 3D ground bindings, inventory footprints and doll
placements. Resolve sound IDs and names to actual clips. Support music and voice cues without replacing the
engine catalogue.

## Translations

Write the mod in English. Follow the game's [localization rules](../LOCALIZATION.md) and translate whole
strings at display time. Authors can put `languages/cs/text/mod.po` inside Saltwatch. A community translator
can ship the same path in a separate ZIP with just this `mod.yml` at the root and one or more PO files.

```yaml
format: 2
id: saltwatch_cs
name: Saltwatch Čeština
version: "1.0.0"
api: "1.0"
translation_for: saltwatch
```

For example, a Czech translator could supply just the item name and the quest's full-inventory message.

```po
msgctxt "item:warden_seal.name"
msgid "Warden's Seal"
msgstr "Strážcova pečeť"

msgid "Make room in your pack for the ring."
msgstr "Udělej si v batohu místo na prsten."
```

Use the normal installer and enabled list. `translation_for` names one format 2 gameplay mod. Resolve it
after selecting gameplay mods, independent of list order. Leave the add-on inactive with a reason when
its target is missing or disabled. It cannot enable the target, claim IDs, declare gameplay content,
run Lua, mount assets or supply a language pack. Use the interface language and its existing fonts.

**Who owns the text?** The package that supplied the displayed field. Saltwatch owns its new topic on
Andover, while the NPC's untouched greeting keeps its original translations. A patch owns just the fields
it changes. Keep that origin when carrying the seal into another world. A translation add-on may translate
only its target's text. An identical phrase in another mod or the game stays independent.

**Which translation wins?** For the active language, match the owner, generated context (`msgctxt`) and
exact English (`msgid`). Try the specific context first, then the same owner's context-free entry.
At each step prefer a valid add-on entry over a bundled one. Merge disjoint entries. If add-ons give
different translations for the same key, report the files, skip all add-on values for that key and continue
with the bundled entry. Fall back to the original English. Skip fuzzy, empty, stale or invalid entries.
One broken PO file cannot prevent the adventure from loading.

Generate a POT template from the target mod with source locations and optional contexts. Derive field
contexts from stable names such as `item:warden_seal.name` so renumbering has no effect. Translate only
the entries you want. Keep named placeholders and formatting codes intact. A translator can update or
remove the add-on between runs and resume the same save. No repack of Saltwatch is required.

## Lua 1.0

See the [full Lua event catalogue](MOD_LUA_API.md) for the proposed stable, stable-ish and internal tiers,
including the current signatures, shared helpers and hook payloads. The shortlist here is the starting point.

Publish a small allowlist. Keep the familiar `evt` names where the semantics already fit. Bind only the listed
signatures in the mod environment. The full internal `evt` table remains free to change. New functions below
are proposals. They call shared gameplay operations and must respect existing rules and failure conditions.

### Existing bindings worth keeping

| Calls | Contract to test |
|---|---|
| `evt.GetPartyMemberCount()`, `evt.GetCurrentPlayerIndex()`, `evt.GetPartyMemberName(i)` | Count, active zero-based slot or −1, display name. Slots are valid for this call only. |
| `evt.GetPlayerSkill(i, skill)` | Base level and mastery 0–4 for a known skill. Untrained returns 0, 0. |
| `evt.GetPartyPosition()`, `evt.CurrentGameMinutes()`, `evt.IsTurnBased()` | Rounded map x, y, foot z, whole game minutes and combat mode respectively. |
| `evt.RandomBetween(lo, hi)` | Inclusive integer bounds using event RNG. Validate range first. No promise of identical random sequences across engine versions. |
| `evt.StatusText(text)`, `evt.SimpleMessage(text)`, `tr(text)` | Whole messages and display-time translation. No mutable window or renderer handles. |

### New public operations or restricted forms of existing ones

Use qualified content references or local names in a typed argument. Validate declared references before
play. Numeric runtime indices stay private except for transient party slots. Do not expose a generic setter.

| Proposed calls | Contract |
|---|---|
| `mod.on(event, filter, fn)`, `mod.action(id, fn)`, `mod.condition(id, fn)` | Register at load only. Multiple observers, one owner per action or predicate. A predicate returns a boolean and cannot mutate state, display UI or draw randomness. |
| `mod.get(key, default)`, `mod.set(key, n)`, `mod.mapGet`, `mod.mapSet` | Owned signed 32-bit integers using named global and map variables. Default zero. Campaign values persist. Map values follow that map instance's reset and refill rules. |
| `evt.HasQuestBit(ref)`, `evt.SetQuestBit(ref)`, `evt.ClearQuestBit(ref)` | Read published or owned bits, write only the mod's bits. Use normal journal updates and feedback. |
| `mod.stat(i, stat)`, `mod.class(i)`, `mod.count(item)` | Effective stat, class key, total accessible quantity in carried bags and shared pouches counted once. Exclude equipment, held items, remote stashes and absent members. |
| `mod.eligible(hand_in)` | Read the hand-in's quest and cost conditions, ignoring reward space. A full pack must still let the player ask about the reward. |
| `mod.complete(hand_in)` | Recheck prerequisites, items and space. Apply authored costs, item, gold, XP, award, note and QBit changes together once. Return `true` or `false, reason`. |
| `mod.supports(feature, revision)` | Check an optional stable-ish capability. Missing required revisions prevent activation before play. |
| `mod.openChest(ref)`, `mod.setDoor(ref, state)`, `mod.spawn(group)` | Operate on owned or explicitly exported scene targets. Use named door states and declared encounter groups. |
| `mod.travel(destination)`, `mod.speak(npc)`, `mod.enterHouse(house)` | Request one terminal action at the end of the interaction. Resolve authored targets and respect normal restrictions. Acceptance is distinct from arriving. |
| `mod.sound(ref)`, `mod.play(clip)` | Play a declared sound or cinematic in the current scene. |

Use declarative hand-ins for rewards. The current `evt.GiveItem` has several overloads and no success result.
`GivePartyMemberItem` can grant to a different member. Neither alone is a safe quest transaction.

```lua
mod.on("monster_killed", {map = "saltwatch_cellar", actor = "warden"}, function(event)
    evt.SetQuestBit("warden_defeated")
end)

mod.condition("ready", function()
    return mod.eligible("warden_bounty")
end)

mod.action("collect", function()
    local ok, reason = mod.complete("warden_bounty")
    if not ok and reason == "inventory_full" then
        evt.StatusText("Make room in your pack for the ring.")
    end
end)
```

The topic binds `ready` and `collect`. For a standard hand-in, omit both bindings and use the built-in
eligibility and collection behavior. The hand-in requires the defeated bit, an unpaid bounty and one seal.
It consumes the seal, grants `tide_ring` and sets `paid` together. The engine rechecks the hand-in even
if the topic was visible a moment ago.
Failure spends nothing. Include stable reason codes such as `inventory_full`, `requirements_unmet` and
`already_completed`. An invalid reference or wrong argument type is an author error with file and line.

### Events and boundaries

- First observers are `map_enter` after a playable scene is ready (cause `new_game`, `travel` or `load`),
  `map_leave` on actual departure,
  `map_refill` after population and before entry, `monster_killed` on a live death, and `chest_opened` on
  successful opening once that signal exists. Today's chest hook only sees requests. No replay of deaths
  on load. Supply immutable snapshots with canonical map and
  relevant named target, never a mutable engine object. Owned triggers, NPC topics and interactions dispatch
  actions. Add named game-time timers later, once pause, rest, travel and save behavior have tests.
- Run shipped behavior first, then observers in enabled and registration order. Reactions enqueue further
  events rather than recursively dispatching. Limit work per dispatch. Observers cannot cancel other handlers.
  A script error stops that handler and reports mod, event and source. Only explicit operations such as
  `complete` guarantee atomicity. A failed predicate hides its own topic and reports the error.
- Version each event's filter and payload together. For example, `monster_killed` provides `map`,
  `monster` and an optional `actor` placement ID. A filter matches all specified fields. Publish a list
  of safe actions, predicates and observers per context. Travel and dialogue require an interaction.
- Keep the registration pass free of gameplay effects. Use isolated environments with their own library
  tables and a restricted source-only loader in both metadata and execution paths. Exclude file, network,
  native modules, dynamic loading, unsafe reflection and unrestricted global mutation. Bound memory, execution
  and event queues. Do not treat `LuaStateOwner::openApprovedLibraries` alone as isolation. Use the same
  restrictions in Studio validation. Validate the package without executing arbitrary install code.
- Keep internal `evt.map`, `evt.global`, `evt.meta`, arbitrary hook context, raw party variables, damage
  interception, frame callbacks, custom spells, skills, classes, input, rendering and networking outside 1.0.
  They expose implementation details or make two mods compete to decide one outcome.

## Compatibility and distribution

`format` versions packaging. `api` selects the required major and minimum minor of the content and Lua
contract. `version` identifies the author's release. `save_schema` versions its persisted data. Reject
unsupported requirements before activating a mod. Within a major, add optional fields or functions only.
Keep old defaults, symbols, units, event phases, return values and failure behavior. Preserve a renamed key
through an explicit versioned mapping. Publish breaking changes as a new major with a migration guide and
keep the old reader until its announced retirement. Never silently reinterpret an old mod.

Ship ZIP import first. Validate paths, duplicate names including case variants, symlinks, file counts and
expanded sizes. Stage and verify the whole package before installing it into the existing named folder layout.
Keep the previous version for rollback. Installing and enabling are separate. A later GitHub release link
can download the same pinned ZIP into the same installer. Show source and version, record its digest and
require explicit updates. No branch tracking, executable installers or downloads during gameplay.

## Release checks

1. **Smallest vertical slice.** Package a dungeon, an entrance in New Sorpigal, one extra topic, one
   journal quest and a placed relic. A second package adds a different NPC and light to the same town.
   Test either alone, both orders, and neither. Prove a shipped update to a third NPC survives.
2. **Prove the contract.** Keep those released ZIPs unchanged as fixtures. Test discovery, validation,
   composition, travel both ways, death, hand-in with a full pack, retry, equip, reload in town and in the
   dungeon, no duplicate reward and refusal with a missing mod. Test duplicate IDs, same-cell conflicts,
   missing assets, changed anchors, ruleset conflicts, invalid Lua and unchanged live state after failure.
3. **Expand by feature.** Add paired monster data and drops, custom audio, recruit, selectable portrait,
   voice and paperdoll cases. Run the same fixtures through Studio and a packaged release, Standard and
   MAW, party and Solo where applicable. Include a stock-game control and a no-mod startup check.
4. **Publish only passing operations.** Extend `oymap mod` with a check that uses the game's descriptors
   and reports each added record, changed value, provenance and affected map layout. Ship reference tables,
   Lua editor declarations, example mods and migration notes alongside it. Gate each engine release on the
   unchanged older fixtures. Add buildings and new body types after their separate geometry and equip tests.
