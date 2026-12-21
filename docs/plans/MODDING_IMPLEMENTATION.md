# Implementing additive content mods

Proposed work order, 2026-12-19. Steps 1 to 3 are complete and step 4 mostly (2026-12-20): content mods resolve,
compose, activate, ship new maps, add to shipped outdoor maps and are recorded in saves; co-op refuses them until its
release criterion is met.
This plan covers the desktop game, Map Studio and the release packs. [Named mods](../NAMED_MODS.md) documents current
behavior.
Use the [content design](CONTENT_MODS.md) for author examples, the [table inventory](MOD_TABLES.md)
for individual consumers and the [Lua catalogue](MOD_LUA_API.md) for candidate calls and hooks.
Include [bundled translations and community add-ons](CONTENT_MODS.md#translations) in the first quest.

**First playable milestone.** Install two independently built mods. Saltwatch adds a cellar entrance in
New Sorpigal, a dungeon, a quest for Andover Potbello and a relic. A second mod adds a merchant and a light
to the same town. Both work in either order. Updating a third NPC in the game still reaches the player.
Neither package contains a replacement town, shared script, scene list or engine table.

**First change to implement.** Start with two small format 2 folders and one table, `map_stats`.
One adds a row and both patch different fields on an existing row. Test the actual map registry, then
make both patches target the same field and prove the game refuses the combination. This exercises the
hardest ownership and loading decisions before adding more content types. Keep this in tests until
the save and activation checks are in place.

## What stays and what changes

| Today | Implementation decision |
|---|---|
| Loose files shadow shipped files. Format 1 named folders can also replace files, append rows and patch cells. | Preserve both legacy paths. Add a strict format 2 reader to the existing catalogue. Never feed format 2 files to the unrestricted mount or to Studio's merged installer. |
| `mods/enabled.yml` sets order and a restart applies it. | Keep one list, the console commands and restart semantics. Installation alone leaves a new mod off. Show missing requirements and the next-start state. |
| The ruleset, layers, worlds and format 1 contribute at different points in different loaders. | Leave their order alone. Apply format 2 to the effective result immediately before each typed consumer. A ruleset conflict must never silently discard one table. |
| Scene overlays can replace lists. Lua overlays can replace a handler by number. | Compose named children under a parent. Give each action one owner. Allow many observers. |
| The current save check can detect a missing map. | Also protect an item, follower or quest carried into a stock map. Validate the incoming selection before changing the current game. |

The supported operations are `append` for a new record, `attach` for a new child and `patch` for specific
published fields. Table definitions, maps and bindings are data. Lua runs behavior after registration.
Keep the no-mod path cheap. Do not scan assets, hash packages, load extra maps or create mod Lua states there.

## ID ownership

**Authors normally supply names only.** A mod declares `id: saltwatch` and an item declares `id: tide_ring`.
A reward can name `tide_ring` locally. Another mod uses `saltwatch:item/tide_ring` and declares its dependency.
Two mods can both call an item `tide_ring`. No central number registry, range request or internet connection
is required. A patch targeting an existing item claims only the written fields.

Use three rules for storage.

1. **Keep names where the engine already supports them.** Qualify saved variables, scripts, assets and
   child keys with the owner. Index map placements by canonical map, kind, owner and local key. Resolve
   transient indices after merging. Never expose a list position as the identity of an NPC or actor.
2. **Allocate at selection time when every reference is typed.** Keep symbolic references through packing.
   Assign a compact integer once for the selected game, before constructing the typed tables. Write that
   mapping into the save. On load reserve the saved assignments first and use them throughout the session.
   A new campaign can use different numbers. Never translate existing save integers by guessing.
3. **Reserve fixed numbers for content that already contains them.** Studio records exact claims in the
   package from its project lock when a compiled map or legacy consumer embeds numbers that cannot be
   resolved later. Authors importing an existing allocation may optionally specify `idRanges`. A declared
   inclusive range reserves every number in it, including holes. Without one only the exact fixed IDs are
   reserved. A map-local number reserves space on its map only. Keep released assignments and tombstones
   in the project lock. Never silently rewrite a compiled reference.

A domain starts fixed if any of its reference paths are unknown. Move it to automatic assignment when
the tests prove that changing its number changes **all** consumers, including maps, scripts, saves and
co-op where supported. The first automatic case should be a quest bit used only by symbolic quest data
and the public event API. Next prove an item from definition through grant, equip, drop and reload.

### Collision audit

The key to check is **what the consumer looks up**. A table descriptor must say which fields define
an identity, reference one, or add a child under one. Check each lookup in both directions. Two item
definitions can have distinct IDs and still compete when a script spawns an object by number.

**Checked against development content on 2026-12-19.** Compared 45 `idRanges` entries in world, ruleset
and layer manifests, plus primary numeric keys in engine tables and world contributions. The ranges
themselves were disjoint within each domain after grouping the two placed-name spellings. These are
regression cases for the validator. A static scan cannot certify unused numbers in scripts or binary maps.

| What the current files show | How format 2 should handle it |
|---|---|
| `NamedMods.cpp` checks world and ruleset ranges, earlier mods and explicit map numbers. MM9 declares QBits 90000–99999 under top-level `qbits`. Rise of Baa reserves monsters 14000–14999 and QBits 123000–123999 in a layer. | Read both world range forms and include permanent and scenario layers. Also collect actual keys from effective tables, legacy mods, loose replacements and registered handlers. |
| MAW reserves `npc_topics` 10001–10099. Engine topics 10001–10003 already exist. MAW's `npc_topic_respec.txt` additions start at 10010 and `Global_maw.lua` explicitly replaces handler 10003. | Protect the union from new allocations. Keep the existing definitions and intentional patch. A reservation alone neither creates a row nor authorizes replacing one. Test that MAW still loads and a new claim on 10003 fails. |
| MAW calls its `english/place_mon.txt` range `monster_names`. Xeen and Hesper call theirs `placed_monster_names`. `overlappingContentIdRange` compares domain strings. | Map both legacy spellings to the same lookup before checking. Reject unknown format 2 domains. A fixed placed name 205 conflicts with MAW under either spelling. |
| Xeen uses 401 for Arturius, Vexor the Black, an award and a transport destination. | Accept all four. Roster, placed name, award and transport are independent. A second roster definition at 401 fails. |
| Hesper uses completion bit 120060 outside its journal rows. MM9 map 9080 is in the engine's `map_stats.txt`. | Reserve hidden state and imported rows too. A missing journal entry or world-local row proves nothing about availability. |

### Checks by consumer

Use the [table inventory](MOD_TABLES.md) for the corresponding operations. Include engine content, mounted
worlds, all available rulesets, layers and enabled mods. Reserve shipped pools even when partially empty.
Record legal intervals, indexing base, sentinels, grouping and the narrowest field for each domain.
Check before any cast, array resize or registration. Never wrap, clamp or pick the first match.

| Lookup | Collision and resolution |
|---|---|
| Package and exports | Reserve engine and shipped owner names. Reject duplicate normalized package IDs, duplicate definitions within the same owner, kind and parent, and aliases pointing to different records. Check imported source IDs within their package and kind. |
| Items, quest items, artifacts and relics | One global item definition. Effects, loot, visuals, chest contents and hand-ins reference it. Keep set and profile names qualified. `ItemTable` sizes by maximum ID and `ItemGenerator` clamps artifact IDs to 16 bits. Bound allocations and reject an unrepresentable artifact. `findBySpriteIndex` takes the first match. Require unambiguous reverse lookup wherever a sprite identifies the item. |
| Monsters and placed names | Stats and descriptor share an ID. Check internal names too. `MonsterTable::relationIndexForMonsterId` groups IDs 1–3, 4–6 and so on. Reserve an aligned triplet per independent family, including unused tiers, until relations have explicit keys. Keep the placed name and actual actor separate. Actor monster and NPC IDs in `MapDeltaData.h` are signed 16-bit. |
| Objects and decorations | The item's `spriteIndex` points to a signed 16-bit object ID in both world runtimes. The descriptor index and its sprite ID are unsigned 16-bit. Check internal names and map aliases too. Convert a decoration number to its zero-based list ID once. |
| NPC dialogue and actions | Resolve NPC, greeting, topic, text and news through their respective lookups. A scripted topic also needs its global event slot. Bind visibility to the same topic. Check teacher, guild, join and follower actions first. Reserve teacher topics 300–416 and legacy join topics 601–649. Assign free NPC slots only after checking scripted overrides. |
| Recruits and dolls | `NpcDialogTable` derives legacy join offers from topic minus 600 and two text IDs starting at `198 + 2 * rosterId`. Use explicit recruit and text references for new offers. Check roster, portrait, picture mapping and voice column independently. Reuse doll layouts 0–5 and check item placement by doll and slot. |
| Houses, services and travel | Check house, movie, transition text, continent and transport destination keys separately. A route links a house to destinations. Check schedule capacity. Respect the shared MM9 vendor reservation for vendors and service venues, including source aliases. Stock is a child. |
| Journal and map pins | Custom global QBits start at 10000 after exclusions. Use direct QBit calls above 65535. Awards, autonotes and scoped history have separate keys. `CampaignState` keys pins by map filename and ID. Check existing pins and keep scripted pins in 1–999999, clear of personal, transition and house notes. |
| Maps and sidecars | Check global number, canonical world and stem, lowercase filename and bare stem. `MapScriptSources` and `SceneOverlayPaths` can treat `oute3_cellar.lua` and `oute3_cellar.scene.yml` as overlays of `oute3`. Keep format 2 files private and bind by exact manifest target. Reject ambiguous legacy discovery. |
| Map events and placements | Check local event numbers per map and globals across maps. `EventRuntime` can prefer a local handler and fall back to a global. Reject new bindings that redirect an existing call. Include hints, timers and face triggers. Use 16-bit event IDs. Resolve chest, door, actor, group, light and decoration cog by map and kind. Joining an existing group requires an explicit reference. |
| Saved names and scripts | Qualify actions, predicates, timer names, saved locations and campaign variables by owner. Include map and instance for map state. Keep exclusive actions separate from multi-subscriber hooks. Reject duplicate registrations before running handlers. |
| Audio and assets | `SoundCatalog` checks scoped IDs and looks up clips by folded name. Engine sound 30011 already exists although event playback infers world scope from 30000 up. Bind scope and clip explicitly. Check engine and world fallbacks, voice and music keys, model paths, icon basenames and projectile tokens wherever those are lookup keys. |
| Classes, skills, spells and other positional data | Include layer additions even without ranges. Advanced Classes adds skills 51–52 and spells 155–160. Keep new mechanics private. An empty row or column does not establish support. |

### Resolving conflicts

For a new selection, place fixed claims first, then allocate eligible symbols sorted by domain, scope and
qualified key from legal free slots. Keep this independent of file enumeration and enabled order.
Store assignments on the resolved selection, never in global settings or in a rewritten mod archive.
Recheck at pack time against known packages, at activation against the actual selection and on save load
against its recorded bindings. Only geometry-dependent checks wait for the target map.

| Situation | Expected outcome |
|---|---|
| Both mods use the same local item name | Distinct qualified keys and distinct runtime IDs. |
| An item, its effect and its drop all refer to one ID | One owner, two references. |
| Two compiled packages require one fixed item ID | Refuse that combination. Report both sources and a legal alternative for a rebuild if one exists. Reordering cannot fix it. |
| Two maps each have a chest 7 | Accept both. Two fixed chest 7 definitions on the same map conflict. A second mod adding loot to a published chest references the existing chest. |
| A range has a free last ID but the monster family spans the next reservation | Skip the whole triplet. Fail on exhaustion. Never split the family across owners. |
| A new engine release takes an ID used in an old save | Stop before loading. Preserve the save and require an explicit migration. Reserve supported mod pools from future first-party use before release. |
| Two mods patch separate fields or attach separate children | Compose both. Two writers to one field fail unless the later mod explicitly depends on the first, names it and matches the expected value. |

## Work order

Each numbered step should be reviewable on its own. The examples below are acceptance tests to add.
Keep development fixtures isolated from the player's mods and saves.

### 1. One table working end to end

- [x] Extend `game/content/NamedMods.{h,cpp}` with format dispatch. Keep format 1 parsing and refusal
  behavior unchanged. Define the format 2 envelope in `openyamm-studio/schema/`. Parse the examples in
  the design as fixtures. Reject unsupported operations and versions explicitly.
- [x] Keep format 2 roots private in `engine/AssetFileSystem.cpp`. Resolve only manifest-declared
  contributions and owned assets. Reject escaping paths, duplicate normalized keys and attempts to mount
  replacements under `engine/` or `worlds/`. Preserve source mod, file, line and key for diagnostics.
- [x] Put pure declarations, key normalization, ID checks and merge operations used by both programs in
  the shared build via `core/CMakeLists.txt`. Reuse `ContentTableComposer` where its semantics fit.
  Keep game rules and final typed validation in the game. Do not create a second Studio implementation.
- [x] Implement the first descriptor for `map_stats` with canonical key, map number and filename checks,
  named fields, types and allowed operations. Mark display fields and retain their supplying package
  and context through each merge, including a single patched name on a stock row.
  Resolve additions first, then attachments and explicit patches. In `GameDataLoader::loadMapStats`
  compose after the world's rows and before `loadFromRows`.
  Verify the registry contains the intended result exactly once.
- [x] Extend `tests/NamedModsTests.cpp` and `tests/AssetFileSystemTests.cpp` with the first change above,
  wrong field, duplicate row, stale expectation, zero-mod and format 1 controls. A rejected operation
  must leave the input unchanged.

### 2. Resolve and activate a complete selection

- [x] Split startup discovery from validation under the chosen ruleset and scenario. Check required worlds,
  API major and minimum minor, dependency versions, order, cycles and ID ownership. Reject missing or
  ambiguous references. Keep metadata for disabled packages separate from active content.
- [x] Turn the [collision audit](#collision-audit) into fixtures. Check exact claims against ranges in
  both orders, including unused holes and inclusive endpoints. Verify each failure names the scope,
  key or number, both sources and a remedy. Test exhaustion, wrong-kind aliases and a hidden MM9 QBit.
- [x] Build a candidate result using the same readers as play. Apply it in `GameApplication` and
  `game/scenario/ScenarioRunner.cpp`. Use the same selection for common tables, world-scoped reloads,
  audio, maps and script registration. Keep a single owner of the bindings. Skip work for untouched tables.
- [x] Recognize `languages/<language>/text/mod.po` under private format 2 roots. Accept `translation_for`
  packages with only manifest metadata, one gameplay target and PO files. Reject gameplay files in a
  translation-only add-on. Resolve enabled add-ons after gameplay selection. Report inactive targets.
  Never let gameplay depend on a translation. Apply the same ZIP and path checks to both package types.
- [x] Preflight before `activateRuleset` clears the session, before switching active mounts and before
  a load disconnects a guest. Rebind the repository, party and audio only after validation. If a format 2
  requirement fails, keep the previous session or return a usable menu on cold start with a precise error.
  Do not silently play Standard or omit part of a package.
- [x] Add a failure scenario where the second table fails only under MAW. Check the first table, mounted
  assets, current party and map remain usable. Repeat across a world switch and two successive loads.

### 3. Protect saves before adding persistent records

- [x] Extend `game/maps/SaveGame.{h,cpp}` at the next available save version. Store ordered mod IDs,
  versions, API requirements, save schemas, gameplay fingerprints and numeric assignments alongside the
  existing package schema checks. Fingerprint normalized relative paths and file content, excluding ZIP
  metadata and recognized translation files. Omit translation-only packages from this list, ordering
  and ID allocation. Keep whole-download integrity checks. Bound counts and reject duplicate or illegal bindings.
- [x] Cover ordinary, quick and automatic saves and host snapshots. Check the incoming selection in
  `quickLoadFromPath` and the shared `loadSaveData` path before interpreting item, NPC or map numbers.
  Check the map against the incoming registry. Keep legacy saves readable in their original configuration.
- [x] Initially require matching gameplay packages and order to resume. Require a new campaign to
  add or remove format 2 gameplay mods until an explicit migration exists. Future upgrades must keep
  bindings or migrate a copy. Preserve the original file on every rejection.
- [x] Round-trip a hidden QBit above 65535 and a synthetic item binding. Test a missing mod while on a stock
  map, a missing dungeon, changed bytes under the same version, reordering and a conflicting saved binding.
  Prove the same unchanged package works after an unrelated shipped table update.

As built (2026-12-20), for the steps that follow:

- `ContentModSaveRecord` (`game/content/ContentModSelection.h`) is the record: gameplay mods in order with
  version, API, save schema and SHA-256 fingerprint, plus `ContentIdAssignment` bindings. Save version 236
  (`SaveVersionContentMods`) writes it last; the reader bounds counts and refuses what
  `contentModSaveRecordProblem` names. `contentModSaveMismatch` is the resume rule and its messages.
- `contentModGameplayFingerprint` (`NamedMods.cpp`) hashes `mod.yml` and every file the private mount serves for
  the mod, PO catalogues left out, once at mount (`ContentModManifest::gameplayFingerprint`).
- `GameDataLoader::setContentMods` builds the record; the repository hands it to `GameSession::buildSaveData`, so
  every save, quick, automatic, a co-op guest's own game and a host's snapshot carries it.
- `GameApplication::contentModLoadProblem` checks a save (the record, then a ruleset switch by preflight). It runs
  first in `loadSaveData` and, for a co-op guest, in `quickLoadFromPath` before the guest leaves its session.
- No domain assigns numbers yet (map rows and placed names are fixed), so `assignments` stays empty until step 5's
  first automatic domain: reserve the saved assignments first there (`assignContentIds` already takes them).
- Co-op: `CoopSession::contentModsAllowCoop` refuses hosting and joining while a gameplay content mod is on;
  `coopContentIdentity` already lists their fingerprints for when that is lifted.
- Scenario `tests/scenarios/mods/content_mod_maw_failure.yml` (fixtures `fixtures/content_mods`) uses the new
  `save_game` rewrites `as_ruleset` and `content_mods`.

### 4. Compose maps without copying them

- [x] Support a new Studio-built BLV or ODM with its own scene, map row, entry points and return travel.
  Resolve its files through its owner. Reuse the normal loader and registry.
- [ ] In `openyamm-studio/core/SceneOverlay.cpp` export named additions and anchor checks. Apply them
  after the shipped overlays in `game/maps/MapAssetLoader.cpp` using shared scene operations. Use the
  same result in Studio's `MapLoad.cpp`. Resolve actor, event and chest indices after composing all mods.
- [x] Start with a clickable entrance, an existing actor type and a light. Check exact target identity, sector or
  terrain placement and destination before leaving the source map. Include the composed layout in
  [saved map identity](../SAVED_MAP_STATE_IDENTITY.md). Rebuilding for refill or difficulty must not
  duplicate placements. A missing anchor cancels travel. Never guess a nearby replacement.
- [ ] Test both mod orders, a shipped map update, a missing exit, reload inside the cellar and return to
  town. Verify an existing chest and actor still refer to the correct objects.

As built (2026-12-20):

- New maps: `maps: [{world, file, kind: new}]`, the files under `maps/`, the row in the same mod
  (`GameDataLoader::bindContentModMaps`, `MapStatsEntry::contentOwner`, `MapAssetLoader::findMapFile`). Proven with
  The House of the Blood Moon packed by `oymap mod pack level_generation/projects/bloodmoon --format 2 --build`
  (`packContentMod`): its 61-step playtest passes with the dungeon read only from the mod's folder. Its baked
  lighting is not packed yet: `--build` writes no `.lighting` (step 7 adds the bake to the pack).
- Additions to shipped maps are a mod file of their own (`game/content/ContentModMapAdditions.h`), not Studio's
  scene overlay: named `decoration`, `entrance` (hint and `to`) and `actor` (monster picture), and since package Q
  `chest`, `item` and `spawn`, on outdoor and indoor maps. Names, targets and monsters are checked before play;
  entrances, chests and kill hooks take map events 62000 to 64899 (Rise of Baa's common script has 61205, Kore's
  probes 64990 and up) and get generated handlers. Entities and actors come after every shipped overlay, so no
  shipped index moves; refills rebuild the scene and so add them once. No anchors: positions are absolute; outdoors
  `at: [x, y]` stands on the ground, indoors z is the author's and the point must lie in a sector.
- Still open: box 2 (Studio exports an overlay project's new monsters and decorations as additions, and `MapLoad`
  shows them: with `oymap mod check` in step 7), and box 4's shipped-map update, missing exit and reversed order in
  play (the order is the event numbering, covered by the unit test; the scenario `content_map_additions.yml` covers
  travel, saves, loads and revisits).

### 5. Deliver the first playable quest

- [ ] Add item, NPC, topic, house, journal and effect descriptors. Give the second mod's merchant an
  existing shop service. Let YAML and named-column TSV use one field
  definition. Route contributions to the existing consumers for `items`, `item_effects` and visuals.
  Bind the ring's icon, footprint and 3D ground model. Exclude a placed-only relic from all random rolls.
- [ ] Attach the topic without replacing any resident's dialogue slots. Use the same conditions for topic
  visibility, [quest markers](../QUEST_MARKERS.md) and completion. Validate NPC capacity. Build the first
  encounter from an existing monster and mark the owned placement's death through a declared action.
- [ ] Reuse `parsePoFile` and `TextCatalog` for the active language, with separate lookups per contributing
  mod. Follow the [entry precedence](CONTENT_MODS.md#translations). Keep these catalogues out of
  `findInWorldFiles` and global fallback in `engine/Localization.cpp`. Resolve at display time in inventory,
  dialogue, journal, map labels and hints. Keep English and `qps` working without PO files. Report bad
  placeholders, story codes, colours, plural forms and duplicate keys with file and line.
- [x] Implement a shared hand-in operation that validates costs, room and eligibility, then applies
  inventory, journal, award and progression changes once. Defer sounds and statistics until success.
  Existing multi-item removal can partially succeed. Never chain unchecked grants and removals.
- [ ] Trace `saltwatch:item/warden_seal` from the proposed `quest_item` template through a chest, pickup,
  quest pouch or bag, marker, Lua check, save and exchange for the ring. Resolve the same key everywhere.
  Count a shared pouch once. Test a held seal, a missing seal, a failed exchange that keeps the seal,
  and another mod's unrelated `warden_seal`. Test with different numeric assignments in two new campaigns.
- [x] Complete the two-mod milestone with data alone. Test a full pack, retry, duplicate interaction,
  save and reload, equip and remove the ring, drop and recover it. Check the negative and positive bonuses.

As built so far (2026-12-20):

- Descriptors in `game/content/ContentModTableCatalog.cpp` for `quests`, `npcs` (attach group `topics`, columns
  10-15), `npc_topics`, `npc_texts`, `houses`, `items`, `transport_locations`, `boat_routes` and `stable_routes`
  (attach only, group `destinations`), `bolster_maps` (a mod's own new map only, `checkContentBolsterMaps`) and
  `hand_ins`. Attach (`ContentModSlotGroup`) fills the first free cell of a group and refuses a duplicate or a full
  group. New field types `Paragraph` (line breaks kept) and `NumberList` (a YAML list of whole numbers).
- Records use fixed numbers inside the mod's `idRanges`, not the symbolic keys of the design
  (`saltwatch:item/warden_seal`): the selection's collision audit already proves them clear of every world, ruleset,
  layer and earlier mod, and every consumer reads numbers. `assignContentIds` stays unused until a table with
  symbolic references is needed (the Lua subset of step 6 is the likely first).
- Topic dispatch: a topic's click runs the global event of its number, so `contentModTopicsLua`
  (`game/content/ContentModHandIns.cpp`) appends an event for every topic a mod adds to the global script: the
  topic's answer, or its hand-in.
- The hand-in is `evt._ContentHandIn` in `game/events/EventRuntime.cpp`: every check first (QBits, items in packs
  or hand), then items taken, item given through the event's granted items (a full hand waits in
  `Party::waitingGivenItems`, so room is never a failure), gold, experience to each member, QBits set and cleared.
  `show: quest_state|eligible` drives topic visibility through `RegisterCanShowTopic`.
- Proven by `examples/mods/bloodmoon_isle/` and `tests/scenarios/mods/bloodmoon_isle.yml` (boat route, topics,
  quest, a refused hand-in, the seal from a chest, save and load, the reward once), and the unit cases "content mod
  quest tables" and "content mod hand-ins".
- Still open: shop stock for a mod's merchant, `item_effects` and the 3D ground model of a mod item, placed-only
  items kept out of random rolls, [quest markers](../QUEST_MARKERS.md) for hand-ins, kill credit for an owned
  placement, the mod's PO catalogues (box 3), and the two-mod milestone.
- As built, the format (package B, 2026-12-20): id limits for every lookup (`contentIdLimits`, QBits from 10000,
  16-bit items, topics, texts, houses; topic ranges clear of 62000-64899 and declared), `scripts` refused until
  step 6, the enumerated `content_flags`, the `item_effects` and `kill_credits` descriptors, `on_killed` and
  `to: {house}` in additions (`numberContentModMapAdditions`, `contentModKillCreditsLua`), negative facings, one
  `maps` entry per file, the `bindings` key with `resolveContentModAssetPath` and the `sprites` lookup. The loader
  wiring of `item_effects`, `kill_credits`, house entrances and kill hooks is package H's; the hook's `group` is G's.
- As built, the hand-in transaction (package G, 2026-12-20): `Party::planItemTake`/`applyItemTake` count and take
  the same places (cursor, bags, pouches once, equipment; never waiting or pending given items), so the check and the
  removal agree and the reward follows the take (B2 fixed; the box's tick stands). Success alone gives a status line
  and the quest sound. `contentModTopicsLua` writes the `questHandIns` marker metadata from the hand-in record, and
  every message through the `_ModText(owner, context, english)` stub. The kill hook context has `group` in both kill
  paths. Tests: `tests/ContentModHandInTests.cpp`, the marker and full-hand steps of `bloodmoon_isle.yml`. Open: the
  journal map draws a door marker only where the map script declares an `enter_house` context action, which Studio's
  generated map scripts do not yet (Vela's hut has its marker, but no door on the journal map).
- As built, the loader (package H, 2026-12-20): mod items default to `NoRandom`. Positive `random_items`
  weights now opt eligible items into loot in the mod's worlds. Each item keeps its mod's package (`composeContentModItems`); a mod's `item_effects` rows get the profile
  `<mod>:item_effect/<item>` and go through `composeKeyedAppendTableRows` with the mod's items range; `kill_credits`
  become `ContentModKillCredit` with events after the additions' on the same map, appended to the owner's script;
  additions to a required mod's map get their handlers (B3, `composeMapLuaSource`, also for a map without a script);
  a mod house's `type_index` must name a row of its type's `house_rules.txt` section; a map script event that the
  mods are given is refused at preflight (B15). Box 1 still needs the ring's icon, footprint and ground model (Q) and
  the second mod's merchant (U); box 2's kill credit needs added actors' groups in the scene (Q) and `group` in the
  hook context (G).
- As built, translations (package N, 2026-12-20): `engine/ModTextCatalogs.{h,cpp}` reads each mod's
  `languages/<language>/text/mod.po` with `parsePoFile` and `translationMismatch` (its own lookup per owner, never
  `findInWorldFiles` or the game's catalogue), the precedence of CONTENT_MODS.md (an add-on entry before the bundled
  one, conflicting add-ons skipped) and file-and-line reports; `GameDataRepository::bind` indexes every displayed field
  a mod wrote by its context; `Engine::localizeOwned`, `localizeRecord` and `localizeMapName` at the inventory, item
  popup, dialogue, journal and map name sites; `_ModText` translates. Tests: the mod cases in
  `tests/LocalizationTests.cpp`; proven in play in Czech (Vela's hut, name, title, topics and answer). Add-ons reach
  the catalogues in play through `GameDataRepository::setContentModTranslations`, never the loader. Box 3 stays open
  for entrance hints
  (`_ModText` in the additions' Lua, Q) and placed names and boat destinations.
- As built, the two-mod milestone (package U, 2026-12-20): fixture `tests/scenarios/mods/fixtures/content_two_mods/`
  (the example copied in by the scenarios' `mods.extra`, and `fc_trader`, which requires it: a magic shop on a
  shipped stock row entered from a cask added to the example's isle, a resident with her own topic and a hand-in reading the example's QBit, the Moonstone
  Ring with signed `item_effects`, a new indoor map with a `kill_credits` group). Scenarios `content_two_mods.yml`
  (shop stock bought and saved, the hand-in on full packs with a held item, once; the ring's bonuses on the character
  sheet worn, saved, loaded, removed, dropped and picked up; a save without the second mod refused),
  `content_two_mods_order.yml` and `content_two_mods_required_off.yml` (the refusals of a next start), and
  `content_kill_credit.yml` (the party's kill sets the QBit, a monster's does not, a load or a revisit does not
  replay). Box 2 stays open for `on_killed` actors added to shipped maps (Q gives them their group).

### 6. Expose a versioned Lua subset

- [x] Start with the [Lua catalogue](MOD_LUA_API.md) shortlist. Describe public names, argument and
  result types, contexts, ownership, stability and feature revisions once. Use that list for bindings,
  Studio checks, reference documentation and Lua editor declarations. Studio's current
  `cmake/EmbedEventFunctions.cmake` extracts internal names and cannot define the public contract.
  As built (R, 2026-12-20): `game/events/ModLuaApi.yml`, embedded by `cmake/EmbedModLuaApi.cmake`, drives the
  runtime allowlist, `oymap event-functions --mod`, `oymap script-reference` and `oymap mod check`.
- [x] Load declared source separately from the concatenated shipped overlays in `game/data/MapScriptSources.cpp`.
  Use isolated environments in both `ScriptedEventProgram` and `EventRuntime`. Restrict libraries and
  source loading, cap execution, allocations and queued events, and keep registration free of side effects.
  Untrusted code must never run through the legacy environment during validation or play.
  As built (hotfix WP0, 2026-12-20): both event states drop `load`, `loadfile`, `dofile`, `require` and
  `string.dump`, chunks load as text only, and every outermost chunk run or handler call stops after 100 million
  instructions (`LuaStateOwner::openEventLibraries`, `tests/LuaSandboxTests.cpp`); environments and allocation caps
  are still open. As built (R): mod chunks load apart from the game's text (`contentModMapScriptChunks`), each mod
  in its own environment (`ModLuaSandbox`), with 32 MiB and 64 queued effects per handler call.
- [ ] Bind owned actions, read-only predicates, scoped integers, direct QBits, party checks, messages and
  the same hand-in operation as step 5. Add filtered observers in deterministic order. Test kill credit in
  both map types and distinguish a chest request from confirmed opening before exposing the latter.
  As built (R): owned QBits, awards and autonotes (`writes_qbits` with a reason), `mod.get/set`, predicates
  limited to queries, and observers (map enter and leave, kills, topics, time of day) in enabled order. Open:
  the hand-in operation from Lua, an `item_picked` observer, and a Lua kill credit test indoors.
- [ ] Verify [symbolic references](MOD_LUA_API.md#content-references-in-both-directions) round-trip
  through arguments, nested records, filters and results under different assignments. Check that the
  same local name in another package cannot match a filter or pay a cost. Reject undeclared dependencies.
  As built (R): ids stay fixed numbers (FINISH_PLAN, settled item 3). `aliases:` in mod.yml and `mod.item`,
  `mod.ref` and the like name them.
- [ ] Carry the script owner through `EventRuntime` messages, prompts, choices and saved notes. Resolve
  [Lua display text](MOD_LUA_API.md#display-text) exactly once. Persist the original template, context,
  owner and arguments for deferred text. Resume choices by key or step in every language.
  As built (R): `tr()`, message arguments and event titles of a mod's code go through the mod's own catalogue
  at display. Open: deferred text and saved notes.
- [ ] Make a scripted variant of the cellar. Test two observers, no predicate side effects, errors with
  source locations, an absent optional feature and a missing required revision. Keep raw hook mutation,
  gameplay interception and new skill or spell mechanics private.
  As built (R): `tests/ModLuaApiTests.cpp` (two observers, predicates without side effects, errors at file:line,
  `mod.supports`) and `tests/scenarios/mods/content_lua.yml`. Open: the scripted cellar, and refusing a
  missing required revision at load.

### 7. Make packages usable outside the development tree

- [ ] Extend `openyamm-studio/core/Mods.cpp` and the matching CLI and request handlers. Keep the existing
  format 1 outputs. Add format 2 packing and `oymap mod check` with a report of contributions, owners,
  assignments, conflicts and affected maps. Distinguish structural checks from full validation by the
  game. Provide a headless game check for final typed consumption and test release-cooked assets.
- [x] Accept a ZIP with one root `mod.yml` through the named installer. Stage it privately, reject duplicate
  or unsafe paths, links, unsupported files and oversized contents, then publish the validated folder.
  Keep the old version recoverable. An interrupted update must preserve the prior enabled selection.
  Never write into release packs or the updater's store. Test the complete offline workflow first.
- [x] Extend `tools/l10n.py` extract, update, check and report with a mod target. Generate a standalone
  POT from marked fields in YAML, TSV, maps and cinematics plus literal Lua messages and `tr` calls.
  Use the same contexts as the game. Support an installed target and a separate translator workspace.
  Keep the target and shipped language tree untouched. Surface checks in `oymap mod check` and list
  missing strings by owner, source and line. Do not execute mod scripts for extraction.

As built (2026-12-20, package I):

- `oymap mod check <mod> --assets <root> [--mods <folder>] [--json] [--scenario <file>]` (`checkContentMod`,
  `openyamm-studio/core/Mods.cpp`): the installer's file checks, the folder reader, API, table and scripts refusals,
  the selection against the asset root's worlds, rulesets and layers (`resolveContentModSelection`), each touched
  table composed on the asset root's rows, hand-ins, map additions (map exists, numbering, travel targets), PO parse
  and placeholder checks; reports contributions, owned ranges and record numbers, maps (new, overlay, patched),
  conflicts with every other content mod of `--mods`, undeclared files. `--scenario` writes the headless game check
  (`tests/scenarios/mods/check_template.yml` is the example's). The first box stays open for the release-cooked test
  (package Y, `run_cooked.sh`) and the request handler (`Rpc.cpp` has `mod.pack` only).
- `oymap mod pack --format 2` writes only what it owns (maps, terrain material files, `tables/maps.yml`,
  `tables/bolster_maps.yml`, `rendering/sky.yml`), marks its files `(oymap mod pack ...)` on the first line, refuses
  to overwrite an unmarked one without `--replace`, keeps a hand-written `mod.yml` and names in warnings what it
  does not declare. `--builds <folder>` and `--build --mount <folder>`; the example's `pack.sh` uses them.
- `oymap mod stage <mod> --assets <root> --mount <dir>`: the mod's tables composed into the mount's engine tables,
  rows it leaves alone byte for byte.
- Installer: `game/content/ContentModInstaller.{h,cpp}` (core): folder or ZIP (own central-directory reader, read
  through PhysicsFS), one root `mod.yml`, `Engine::ModFileExtensions`, count and size caps, `mods/.staging/<id>-<n>/`,
  the game's reader, publish by renames with `mods/.previous/<id>`, `rollbackContentMod`, enabled.yml untouched. The
  folder reader and the enabled-list functions moved there from `NamedMods.cpp`; the catalogue skips dot folders.
  `oymap mod install --layout named` (and `--rollback`), `oymap mod enable|disable --layout named`.
- As built (package EF-A): every declared file checked while staging; install, rollback and removal journaled in
  `mods/.staging/<id>.publish` and finished or undone at the next start (`recoverContentModPublications`); a
  same-version update or a rollback of a mod that is on needs a restart (file stamps in `ModsFolderState`), and play
  does not start with changed files; the save writer refuses what the reader refuses. Tests:
  `tests/ContentModLifecycleTests.cpp`.
- As built (package Z, file reader hardening): the type list and caps live once in `engine/ModFileRules.h` and hold
  at install, in `readContentModFolder` and in the private folder serving; the BLV, ODM, companion, scene YAML, GLB,
  image, WAV, PO and save readers refuse crafted files; libFuzzer targets in `tests/fuzz/`
  ([mod security](../modding/SECURITY.md)).
- `oymap mod pot` and `tools/l10n.py extract|update|report|check --mod <folder> [--workspace <dir>]`: contexts from
  the composed provenance, `map_addition:<map stem>/<id>.hint` for addition hints (no game consumer yet), and
  literal `_ModText(owner, context, text)` and `tr(text)` arguments of the mod's Lua by a lexer.
- [x] Provide install, enable, disable, ordering, requirements and failure details through the existing
  console and a player-facing Mods page following the [UI baseline](../agents/UI_DESIGN_BASELINE.md).
  Show restart requirements and affected saves. A later GitHub release import downloads a pinned ZIP into
  this same installer with explicit version selection. No network dependency for installed games.
- As built (package P): `game/ui/screens/ModsScreen.cpp` (title menu row Mods, `ui/menu/mods.yml`), Installed tab
  (RG3 added Browse beside it): folders, installed mods and dropped ZIPs with `listing.yml`
  (`game/content/ContentModListing.cpp`), turn on/off, move, install from file or a dropped ZIP, update, remove and
  roll back through `ContentModInstaller`, restart now (`game/app/GameRestart.cpp`). Refusals carry
  `{code, args}` (`ContentModProblemCode`), shown through `tr()` (`game/ui/ModsPageText.cpp`); the log keeps the
  English. Save version 237 keeps the mods in the summary; the Load screen greys a save whose mods differ.
  Tests: `tests/ModsPageTests.cpp`; tour: `level_generation/ui/mods_page_20261220/native/`.
- As built (package RG3): the Browse tab beside Installed downloads a pinned ZIP from the signed registry index
  (on request only; size and SHA-256 checked first) into this same installer, the newest release that fits or an
  Update; the mod stays off ([mod registry](MOD_REGISTRY.md), "As built"). Tests: `tests/ModRegistryTests.cpp`,
  `tests/scenarios/mods/registry_install.yml`.
- As built (package VR, review R4#3): releases older saves need are kept. `ContentModPublishHooks` (core, empty in
  Studio) lets the game name where a release pushed out of `.previous/<id>` goes: `mods/.archive/<id>/<version>-<16
  hex of the save fingerprint>/` while a save names it (`contentModArchiveHooks`, `game/content/ContentModArchive.*`),
  else deleted; the move is a journal field (`archive`, and `origin` for a restore from the archive) finished or undone
  by `recoverContentModPublications`. `restoreArchivedContentMod`, `pruneContentModArchive`, `setEnabledModList`.
  The game prunes at start when the archive holds anything, never while a save does not read. Saves are read by
  `loadSaveContentModsFromPath` (header, the summary's fields before and after its preview picture: about 4.5 KB and
  two seeks a save; 100 saves of 500 KB pictures scan in 1-4 ms warm; version 236 saves are read whole, older ones
  name no mods). `contentModFolderFingerprint` hashes a folder as the mounted mod's fingerprint does (shared core
  `contentModGameplayFingerprint(manifest, served, readFile)` in `NamedMods.cpp`). The Load screen's Restore mods
  (`planContentModRestore`, `restoreContentMods`: installed, `.previous`, the archive, or the registry by exact
  version with the folder's fingerprint checked before publishing; `enabled.yml` last, in the save's order) and the
  Mods page's removal and update confirmations name the affected saves (`modAffectedSavesText`). Console `mods
  install|archive|restore`. Tests: `tests/ContentModArchiveTests.cpp` (`*content mod archive*`); tour
  `level_generation/ui/mods_page_20261220/native/vr/`. No save version bump.

### 8. Expand coverage by feature

Follow the [table inventory](MOD_TABLES.md). Close a row only when an authored change is visible in the
consumer. These groups can proceed independently after the first quest, subject to the same save checks.

| Feature | Required proof |
|---|---|
| Monsters, loot, projectiles | Pair stats and descriptors, bind models, sounds, factions and modifiers. Test a placed actor, generated encounter, attack, death and two different drops from one species. |
| Sounds, voices and art | Route `GameAudioSystem::initializeSoundCatalog` through the selected contributions. Add a voice column and clip bindings. Check speech, sound by name and ID, music and localization in release packs. |
| PCs and dolls | Recruit a roster member and create a selectable portrait on an existing body. Test speech, gear, travel and reload. Open new body layouts only after removing fixed 0–5 assumptions and checking old equipment. |
| Items and shops | Test set thresholds, signed bonuses, generated loot, stock and uniqueness under both rulesets. Preserve each world's loot policy. |
| More map operations | Add chests, items, decorations, spawns, sounds, cinematics and named edits. Test two additions of the same kind to a previously replaced list. |
| Buildings | First use an entrance prop and separate interior. Then append an outdoor BModel fragment with collision, face events, picking, minimap, lighting and navigation tests. Keep indoor topology changes outside this contract. |
| More Lua | Publish stable-ish timers, dialogue choices, actor movement and effects individually with feature tests. Promote only after documenting failure, timing and persistence. |

As built (2026-12-20, P8): `tools/install_model.py --mod <mod folder> <source.glb>` cooks a model from the mod
author's source folder into `<mod>/assets/models/<name>.glb` with all its textures in `assets/models/textures/`
(`cook_models.py --class` picks the cook class); the engine binding of mod models is still open (monsters row).

As built (2026-12-20, MT): cooked for desktop and Android. `tools/cook_mod.py <mod> [--verify|--force]` cooks what
changed for both profiles: the models `install_model.py --mod` staged (it now cooks both itself) and each portrait
face set of 40 or more frames into one atlas (`assets/icons_x2/faces_<set>.oytex` and `.yml`). Android and iOS
use `cooked/android/assets/...`. [Map face masters](../modding/TEXTURES_AND_PROPS.md#new-face-textures) in
`assets/textures_x4/` produce x4 desktop and x2 mobile cooks. Other relative paths match.
`AssetFileSystem` on mobile selects the overlay
(`InstalledContentOptions::contentModAndroidOverlay`), and the save fingerprint hashes the same bytes on every
platform. Receipts and staged sources stay in `<mod repo>/.cook/<id>/`. `checkModCook`
(`openyamm-studio/core/Mods.cpp`) gives `oymap mod check` and `oymap mod zip` their refusals (a half cook, a stale
or swapped pair, a cooked GLB's missing texture, an atlas older than its frames) and `note:` lines for PNG art, which
stays accepted; the ZIP ships an atlas with its first frame only. The scaffold's `pack.sh` cooks, and `oymap mod
new` writes a `bake.sh` that works in a modder's repository (the example's own works only inside the core). Proof:
`tests/ContentModCookTests.cpp`, `openyamm-studio/tests/ModCookCheckTests.cpp`, the example cooked (its two ZIPs
equal), Ysolde's face drawn from the atlas alone (`output/mt_face_check/`). Open: the example's 1.1.1 release and a
run on an Android device (FINISH_PLAN.md, MT's hand-over note).

As built (2026-12-20, M): tables `monster_stats`, `monster_descriptors` (append, a number in the mod's
`idRanges monsters`) and `monster_drops` (append, keyed by monster and item); `GameDataLoader::checkContentModMonsters`
refuses an unpaired row, a family that is not A, B and C on aligned numbers, a picture that is not the descriptor's
internal name, an unknown missile, an unbound monster, a drop on an unknown or foreign item or monster, and an
encounter whose family lacks a tier. Bindings `actor_models` and `actor_sounds` join `ActorModelManifest` (own
descriptors only, model paths through `resolveContentModAssetPath`, no `scale_reference`; preflight loads each model,
skin and clip), `relations`, `modifiers` and `shields` load over the mod's monsters range. Proof:
`tests/ContentModMonsterTests.cpp`, `tests/scenarios/mods/content_monster.yml` (a placed mod monster with a mod model,
killed, drops a mod item). Open: a generated encounter and an attack in play, projectiles, effect ids at preflight.

As built (2026-12-20, O): table `sounds` (append: a number in the mod's `idRanges sounds`, from 30000 up, a name
`<mod>_...` whose clip is the mod's `assets/audio/<name>.wav`) composed over the engine's and the worlds' sounds by
`GameDataLoader::loadContentModSounds`; the game hands the rows to `GameAudioSystem::initializeMenuAudio`, and
`SoundCatalog` finds them by number (world scope: `evt.PlaySound`) and by name (`actor_sounds`, `PlaySoundName`).
Table `decorations` (append: a number past the engine's rows in `idRanges decorations`, a `<mod>_` name, a sprite of
its own in `idRanges sprites` from 30000 up, which gets a `pending` frame) composes in `ensureDecorationRows`, the one
result map loads, the gameplay registry and map additions read; bindings `decoration_models` and
`indoor_decoration_models` (fixed files `models/decorations.yml`, `models/indoor_decorations.yml`) join
`DecorationModelManifest` after the game's. Additions place a mod decoration of the mod or a required mod. Proof:
`tests/ContentModSoundTests.cpp`, `tests/WorldDecorationTests.cpp`, `tests/scenarios/mods/content_deco_sound.yml`.
Open: voices, music, `OutdoorGameView`'s start-point table (start points are found by name; a mod row is never one).

As built (DM): walkable decorations outdoors. A `decoration_models` binding with `collision: mesh` uses the polygons
the cook extracts from the GLB's `collision_*` nodes (`tools/cook_model_collision.py`, `asset.extras`; 512 per
model, 8192 per map, 3-32 corners) in place of the cylinder; `game/outdoor/OutdoorDecorationMeshCollision.*` places
them with the renderer's placement (`game/maps/DecorationGroundPlacement.*`, shared with Studio) as invisible
BModel-like faces (floors, walls, ceilings by normal) that party and actor movement, projectiles, line of sight and the path maps
(cooked navigation too) read, and that a hidden decoration switches off. Indoors, `mount: wall` and `swing` are
refused by the game's preflight and `oymap mod check`, as are uncooked, oversized and degenerate meshes. Proof:
`tests/DecorationMeshCollisionTests.cpp`, `tests/scenarios/mods/content_walkable.yml`. Cost on 7out02 (6 alternating
isolated runs each, medians): the decoration collision stage of the load 1.2 ms without the mod, 2.9 ms with its two
models (37 polygons); world movement per update 86.5 against 86.0 us; the stock map against the build before DM 1.2
against 1.6 ms and 86.5 against 90.3 us, inside run-to-run noise of 30-50 % on whole loads. Open: frame rate in a
window on a quiet machine (the user); indoor maps (not wanted).

As built (2026-12-20, Q): item art and more map operations. A mod's icons are `assets/icons/` and
`assets/icons_x2/` PNGs named `<mod>_...`, found by name through the icon lookup
(`AssetFileSystem::privateModIconPaths`, `findTieredAssetPath` in `ImageAssetPaths.cpp`)
only when no game icon has the name; a mod item's
picture names a game icon, its own or a required mod's; binding `item_models` (`world_items/items.yml`, the game's
format, models through `resolveContentModAssetPath`, `tools/item_model_shapes.py --mod` for bounds) binds the mod's
own icons, and a mod icon without one lies as the loot satchel (`GameDataLoader::bindContentModItemArt`). Additions
`chest` (fixed items, random slots of a level, trapped; a loot container after the map's chests, opened by its
event's `evt.OpenChest`), `item` (a world item taken once) and `spawn` (a picture or an A/B/C family, 1-16 round a
point, tiers fixed per mod, addition and index); `at: [x, y]` outdoors takes the ground's height; shipped indoor maps
take additions whose points lie in a sector, and an entrance's destination is checked (terrain, sector); every actor
of an addition with `on_killed` carries its group (a spawn's hook waits for the last); hints go through `_ModText`.
Proof: `tests/ContentModMapAdditionTests.cpp`, `tests/scenarios/mods/content_map_operations.yml`. Open: sounds,
cinematics and named edits of the row; a spawn's monsters are placed at load, not respawned by the map's refill
encounters.

As built (2026-12-20, S): PCs and dolls. Tables `character_data` (append, patch; a portrait in the new `idRanges
characters` on doll types 0-5, its layers the game's or the mod's own icons, its face `<mod>_<name>01..56` from the
mod's `assets/icons_x2/`) and `roster` (append, patch; `idRanges roster`, picture = portrait number - 1, skills as
`<skill>_mastery`/`_level`), checked by `contentModCharacterProblems` in the game and `oymap mod check`; a hand-in's
`recruit` sets `EventRuntimeState::pendingRosterRecruit`, which `GameplayDialogController` takes through the game's
recruit (`recruitRosterAdventurer`, shared with the MM8 join offer: the party, or the Adventurer's Inn when full).
`Party::recruitRosterMember` now applies the portrait's identity; a missing face frame shows frame 01; the inn shows
the face when no NPC picture exists. Example: Ysolde in bloodmoon_isle (Codex frames, `source/portraits/`). Proof:
`tests/ContentModCharacterTests.cpp`, `tests/scenarios/mods/content_recruit.yml`. Open: a mod's own NPC picture,
doll layers fitted to equipment art, speech and travel with the recruit beyond the game's own handling.

As built (2026-12-20, MA): music, loading pictures and placed sounds (`game/content/ContentModMedia.*`). Table `music`
(mod-only, append; a number in the new `idRanges music`, 100000-999999, a name `<mod>_...` whose
`assets/music/<name>.mp3` the mod holds); `.mp3` is a mod file type only directly in `assets/music/`, at most 24 MiB
(`engine/ModFileRules.h` `modFileSizeLimit`). `GameAudioSystem::setContentModMusicTracks` (set when the tables bind)
plays a map's `music_track` of 100000 up from the mod's file through FFmpeg's MP3 demuxer and decoder only
(`MusicContainer::Mp3`); `MusicStream` checks each frame's channels, rate, format and size before it resamples
(fuzz target `openyamm_fuzz_music`, seeds `tests/fuzz/corpus/music/`). A mod track plays on new maps of its mod or a
requiring one. Table `loading_pictures` (mod-only, append; `{map, picture}`: one of the mod's new maps, a mod icon
`<mod>_...`, at most 8 a map) replaces the continent's pages in `GameApplication::loadingPagesForMap`
(`GameDataLoader::contentModLoadingPictures`, for CE's continent pages too); `tools/cook_mod.py` cooks them as the
game's pages (BC7 / ASTC 4x4). Map additions gain `ambient_sound` (a game, own or required mod clip; radius,
inner radius, volume, loop, wait, day or night), appended to the scene's `ambient_sounds` from key 70000; sounds are
outside the saved-state identity, so saves of the map stay valid. Map Studio's `sounds` accept the staged mount's mod
sounds (`IndoorLowering` `worldSoundNames`); `oymap mod check` (`checkModMedia`) covers every rule. Scenario keys
`assert: {music_file}` and `{loading_pictures}`. Example: bloodmoon_isle's synthesised track, shore waves and moon hum
(`source/make_audio.py`) and its framed isle capture (`source/make_loading.py`). Docs: `docs/modding/AUDIO.md`,
MAPS.md "Music, placed sounds and loading pictures". Proof: `tests/ContentModMediaTests.cpp` (`*content mod media*`),
`tests/scenarios/mods/bloodmoon_isle.yml`. Open: voices; other music formats (OGG); a mod track on a shipped map.

As built (2026-12-21, M2 of [the modder's report](modding_finish/MODDER_REPORT_20261221.md)): table `map_navigation`
(a mod's new outdoor map's box and edge travel to its other new maps; the merged `outdoor_travels` table is now also exposed); houses'
`picture`, `enter_sound`, `sound_base`, numeric videos through `house_movies.txt` for every house, entry audio
without a video; the house_rules section tables (shop stock, spellbooks, training halls, Arcomage, boat and stable
rows by append) numbered in the mod's `houses` range; one icon-name rule (`contentModIconNameProblem`: `<mod>_...`
or a portrait `npc<number>` in the mod's `npcs` range) and the `<mod>_<stem>` minimap; `[debug] allow_changed_mods`;
`evt.AddFollower`/`HasFollower`/`RemoveFollower` (feature `followers` 1, `JoinFollowerNpc`); MAW bands derived from
the mod's `scripts:` too. Proof: `tests/ModderReportTablesTests.cpp` (`*modder report tables*`),
`tests/scenarios/mods/mr2_house.yml`, `mr2_follower.yml`, `mr2_changed_files.yml`.

As built (2026-12-21, after M1–M3): [the coverage review](modding_finish/HANDOFF.md#table-and-asset-review-after-m1m3-2026-12-21-local-changes)
compares the catalog to the proposed inventory. `oymap mod tables [table]` reads the descriptors. The loader
checks patched item pictures and house rules, and Studio checks item and house picture references and icon headers.

### 9. Ship an example mod and an index for modding agents

Asked for by the user on 2026-12-20. The example is the reference content the steps above are proven against,
and what a modder's agent copies from. Agents will read these pages, so they must name files, commands and
checks, not describe them. Build each part as the step that makes it possible lands (maps: 4, items, quest and
dialogue: 5, scripts: 6, packing: 7, monsters and routes: 8).

- [x] One example content mod (format 2) in the repository, built and tested by a scenario, that covers a bit of
  everything: a new outdoor ODM made in Map Studio (terrain, roads, weather, decorations, monster spawns, chests,
  optionally buildings) with the entrance to a dungeon; that dungeon as a new indoor BLV (start from the Studio
  project `level_generation/projects/bloodmoon/`, The House of the Blood Moon); a new monster (check for an
  existing unused 3D creature first, such as Kore's); new items; a quest with journal entries; house dialogue;
  and a way in from the shipped game, such as a new boat route attached to an existing transport table or a
  named addition to a shipped ODM. Nothing in it replaces a game file.
- [x] Keep the Map Studio sources of both maps beside the mod and document how each was made with the studio
  (outdoor and indoor): the project files, the commands, the checks and the build into the mod.
- [x] An index for agents, one entry page that links: the mod format and tables, the example mod, making maps in
  Map Studio, texturing (Codex image generation or reusing shipped textures), props (Blender, Meshy, reusing or
  changing shipped models), new monsters (both routes as we run them: the Meshy route, and the Astra route built
  in Blender from Codex masters, then UV unwrap and Meshy texturing), and taking donor animations from shipped
  content (MM9 first, then fitting MM6 to MM8 monsters; the private animation library is not in the repository
  and must not be assumed).
- [x] In the same index: player characters and paperdolls. How to generate a doll and a PC, and how to use and
  verify with the paperdoll, PC fitting and equipment fitting tools served on jasicek.net (`tools/paperdoll_review`
  and its relatives), or run them locally.

As built so far (2026-12-20):

- `examples/mods/bloodmoon_isle/` ([README](../../examples/mods/bloodmoon_isle/README.md)): Bloodmoon Isle
  (`bloodmoonisle.odm`, map 9674; terrain, roads, rain and mist, decorations, buildings, spawns, guards, three
  chests) with the door of the House of the Blood Moon (`bloodmoon.blv`, map 9673, a copy of
  `level_generation/projects/bloodmoon/`); Sister Vela in her hut (house, NPC, three topics, a journal, two
  hand-ins); the Moonsilver Blade and the Blood Moon Seal; a route attached to Evenmorn Island's boat and a signal
  brazier added to Evenmorn Island. `pack.sh` builds both Studio projects (`studio/isle/`, `studio/house/`, each
  with a README of how it was made) into the mod. `tests/scenarios/mods/bloodmoon_isle.yml` plays it through.
- The index: `docs/modding/README.md` with `MAPS.md`, `TEXTURES_AND_PROPS.md`, `MONSTERS.md` and
  `PCS_AND_PAPERDOLLS.md`, linked from `AGENTS.md`.
- Box 1 stays open for the new monster: a mod cannot ship a species before step 8's monster row. The island uses
  the game's monsters; `MONSTERS.md` documents both routes and donor clips. Also waiting: the isle's sky theme
  (the engine reads it now, package J; the example declares it with package V) and its outdoor lighting bake
  (Studio's `outdoor_materials.py` needs a fix).
- Sky from a mod (package J, 2026-12-20): the `sky` binding's file (`version: 1`; `presets`, `themes`, `maps`) composes
  after the worlds' (`readContentModSkyTexts`, `composeSkyLibraryYaml`); rows only for the mod's own new maps, no
  redefinitions, engine sky textures only; refusals put the selection aside at start, naming the mod. Checked by hand
  on a copy of the example with the binding: the isle draws `ashen`.
- Testing (package K): `tests/scenarios/README.md` "Mods" documents the `mods:` key and the steps the mod scenarios
  use; `tools/run_game.py --mods <folder>` copies a mods folder into an isolated run's user data and plays with it
  (`tools/RUN_GAME.md` "Mods"), checked with the example's folder on `out09.odm`.
- Rebuildable from a clean clone (package C, 2026-12-20): `pack.sh` needs no `heavy.sh` (`HEAVY=<cap>` opts in),
  builds only under `output/bloodmoon_isle/` (`mod pack` reads copies of the projects holding those builds), keeps
  `bloodmoon.lighting` while the BLV bytes match and otherwise removes it and prints the bake command, and calls
  Studio's fixed `outdoor_materials.py` (the example's copy is gone). Two runs rewrite the mod byte for byte. The
  house README carries the dungeon's design; `studio/*/build/` and `.oymap/` are ignored, `/examples/mods/**` is
  `-text`.
- No private paths in what the index links (package D, 2026-12-20): the step-0 Codex command, the girle PC scripts,
  the bar1/gob2/natm `libpath.sh` and `run_fit.py`, the guard rebuild scripts, the Astra orchestrator command, the
  pmn2 lead scripts and `textures_x4/audit/rowview.py` find the repository root from their own location;
  `libpath.sh` and `run_fit.py` stop with a pointer to MONSTERS.md "Donor animations" when `anim_library/` is absent.
  The creature skill tells an outside modder that `anim_library/` and our Meshy budgets are not theirs.
- The paperdoll bench runs locally (package F, 2026-12-20): `tools/paperdoll_bench/` holds the page, the pack's
  guide and a rebuilt generator, `build_site.py`, that writes the bench data, the 2x doll layers and
  `openyamm_paperdolls.zip` from `assets_dev`, then the PC tabs (`tools/pc_art/build.py`); with the 2026-11 character
  table it reproduces the hosted copy of that date byte for byte apart from icons repainted since. `deploy.sh`
  uploads a build. `PCS_AND_PAPERDOLLS.md` puts the local bench first.
- The example's own art (package T, 2026-12-20): `examples/mods/bloodmoon_isle/source/` (`build.sh`, README) rebuilds
  it from shipped art by script and cooks it with `tools/install_model.py --mod`. The Blood Moon Ghoul (monsters
  20401-20403, `Bloodmoon Ghoul A/B/C`): the MM7 Ghoul's model with three crimson tiers (region mask and ramps on the
  shipped textures, `models/actors.yml`), stats from rows 454-456 tuned for the isle, a Moonstone drop, and the mod's
  own sound 38001 (the ghoul cry lowered with an echo, `aware_sound`, played while it idles). The Moonsilver Blade's
  icon and ground model are the Iron Longsword's recoloured (`assets/icons_x2/bloodmoon_isle_moonsilver.png`,
  `world_items/items.yml`). Decoration 5001, the Blood Moon altar (MM7's orb pedestal recoloured,
  `decoration_models` and `indoor_decoration_models`). For now they stand on Evenmorn Island by additions in
  `maps/out09.yml` (the altar, a Revenant beside it, a spawn of four); on the isle and in the dungeon they come with
  the Studio projects (package V), since a mod's additions do not apply to its own new maps. Box 1's monster part is
  in place; the box closes once the isle carries it and the scenario checks it.
- As built, box 1 closed (package V, 2026-12-20; the example is 1.1.0): the Ghouls are encounter slot 3 of both
  Studio projects (the isle's two packs south-west of the shrine, the dungeon's round the idol), and the dungeon
  places a Ghast and Abbot Corvin, a tier C ghoul named by the mod's `placed_monster_names` row 2001; `pack.sh` first
  stages the mod into the build mount (`oymap mod stage`) so the builds find them. `maps/out09.yml` keeps the altar as
  the example of an addition to a shipped map. Also: the `sky` and `maw_items` bindings (blade 14001 explicit), the
  mod's Lua (`scripts/revenant.lua` observes Corvin's death: QBit 140010 by the alias `revenant_destroyed`, the howl,
  a status line), the Czech catalogue (all 82 strings, S's Ysolde included), and the journal map's `?` on Vela's hut
  (Studio's outdoor build now declares a door's house as its event's `enter_house` context action). The dungeon is
  baked again for its new BLV. `tests/scenarios/mods/bloodmoon_isle.yml` checks the ghouls, the altar, the map door,
  Corvin and the script, and recruits Ysolde; Czech is a desktop run (`--set gameplay.language=cs`).
- As built, the bakes (package W, 2026-12-20): the isle's outdoor bake (`studio/isle/lighting.json`, from
  `mm6_oute3.yml`: a west-north-west sun at 35 degrees for the `ashen` sky, decoration shadows, 64 samples) with its
  six decoration lights as `bloodmoonisle.lamps`, and the dungeon's bake made again byte for byte, each kept with its
  recipe in `studio/<project>/bake/` (`bake.sh isle|house`: a hard-link asset root, `oymap install --root`, Blender).
  `pack.sh` step 4 runs the new `tools/lighting/mod_bakes.py` (tests `tools/lighting/test_mod_bakes.py`): a bake whose
  recorded sources all match the packed map and scene, its recipe and the game's assets is copied into `maps/`; a
  stale or missing one leaves `maps/`, its changed sources and `bake.sh` command are printed, and the pack exits 1.
  The game already read a new map's `.lighting`, `.lamps` and `.landshade` from the mod's `maps/`
  (`MapAssetLoader::findMapFile`), so the engine is unchanged. MAPS.md "Lighting" gives the outdoor recipe; a desktop
  tour at noon, dusk, morning and night was checked against the unbaked map.

## Release criteria

- [ ] Run the existing named-mod on/off scenarios and Studio S6/S6b tests. Add format 2 scenarios under
  `tests/scenarios/mods/` using isolated fixtures. Test neither, each alone, both orders on fresh starts,
  and conflicting selections. Compare the same package as a development folder and an installed ZIP.
- [ ] Run the quest in Standard and MAW, party and Solo where applicable. Include stock MM6, MM7, MM8
  and MM9 controls, active layers, a scenario and a world switch. Measure no-mod startup, map loading
  and memory against the baseline. Do not preload every target map at startup.
- [ ] Extend `tests/LocalizationTests.cpp` and the Saltwatch scenario. Use identical English in two mods
  and a stock row. Test bundled Czech, a partial add-on, a changed source, an invalid placeholder,
  `qps` and an untranslated field. Have two add-ons disagree on the seal's name in both orders. Verify
  its bundled name wins and unrelated translations survive. Carry the seal across worlds, restart without
  the add-on and resume the same save. Verify the journal, NPC topic, failed hand-in and reward.
- [ ] Before enabling co-op with format 2, extend `GameApplication::coopContentIdentity` to compare
  the same gameplay fingerprints, order and resolved bindings as saves. Test different interface languages
  and translation add-ons on host and guest. Send source text and arguments for local display. Execute
  gameplay changes on the host. Test mismatch refusal, joining and reload under the
  [co-op scenario procedure](../../tests/scenarios/README.md) with and without `COOP_LINE`. Update the
  [co-op issues](MULTIPLAYER_OPEN_ITEMS.md). Until then reject format 2 co-op explicitly.
- [ ] Keep the first released example ZIPs and saves unchanged as regression fixtures. Require catalogue
  coverage of new table files and Lua registrations, including private decisions. Publish supported
  operations, known limits, release notes and migration examples with each API revision.
- [ ] Document installation and recovery in [Modding](../../packaging/MODDING.md) and
  [Named mods](../NAMED_MODS.md). Keep Android named-package support, hot reload, arbitrary save
  conversion and general scripting of engine mechanics outside the first desktop release.
