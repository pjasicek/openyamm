# Format 2 content mods: engine, format and tooling review and finish plan

Reviewer scope: the engine, format and tooling side of [the implementation plan](../MODDING_IMPLEMENTATION.md):
step 5 leftovers, step 6 (Lua subset), step 7 (packages outside the tree), the release criteria and three open
questions. Step 8 content (monsters, art, map operations, sky, lighting) and the docs and example mod are reviewed
separately; overlaps are named where they touch this scope. Read only, 2026-12-20, against the uncommitted tree on
`main` (HEAD `ae444a867e`). Nothing was built or run: every finding below comes from reading the code, and each one
needs a test before it is fixed.

Size scale (one implementing agent): S = up to a day, M = 2 to 3 days, L = 4 to 6 days, XL = more.

## 1. Summary

The foundation is sound. Selection, collision audit, preflight before ruleset activation, save record and
fingerprint, co-op refusal, private mounts, new maps and the first data-only quest all work, and the
Bloodmoon scenario proves them. The remaining work is in four groups:

1. **Fix first (security and correctness).** Mod map scripts run today in the unrestricted legacy event
   environment, with `load`, `dofile`, `loadfile` and `string.dump`, and no execution cap. Step 6 says this must never
   happen ("Untrusted code must never run through the legacy environment during validation or play"). A small
   hotfix closes the dangerous part now; step 6 does the full design. The plan marks step 5's hand-in box as done,
   but the hand-in can still partly succeed. Seven smaller bugs are listed in section 2.
2. **Step 5 is mostly data plumbing.** Placed-only items, `item_effects`, quest markers, shop service, kill credit
   and PO catalogues each extend an existing path. None needs a new subsystem except per-mod text lookup.
3. **Step 6 should be cut down to what a mod map needs.** That means the map-local functions Studio's wiring
   already emits, owned QBits, the hand-in, one kill observer, isolation and caps. Defer symbolic references and
   persisted deferred text, with reasons (section 5).
4. **Step 7 should put the installer in shared code**, so `oymap` and the game's Mods page run the same
   staging install. Studio's current installer auto-enables mods and corrupts its registry for format 2 in the
   merged layout.

Answers to the questions (details in section 8): **Q1** switch `.gitmodules` to HTTPS; the source-assets repository is
public and CI never fetches it. **Q2** 48 is right; only Studio's message is wrong. **Q3** yes, refuse format 2 in
`--layout merged` before anything is copied.

## 2. Bugs and shortcuts in what is built

Ordered by severity. Line numbers are those of the working tree today.

| # | Where | Problem | Fix |
|---|---|---|---|
| B1 | `engine/scripting/LuaStateOwner.cpp:54-73`, used by `EventRuntime` and `ScriptedEventProgram` | Event states open the full base library: `load`, `loadfile`, `dofile`, `collectgarbage`, `rawset` on `_G`, plus `string.dump`. A mod's `maps/<stem>.lua` runs in it (`GameDataLoader.cpp:7105-7129`). `load` accepts binary chunks by default, and malicious bytecode is a known way to escape the Lua VM. There is no instruction cap, so `while true do end` freezes the game. `ActorBehaviorRuntime.cpp:2634` already removes these functions for actor scripts. | Hotfix now (WP0): remove `load`, `loadfile`, `dofile`, `require` and `string.dump` from both event states, and set an instruction-count hook that aborts a handler after N instructions. A grep of the shipped Lua found these names only in comments. The full fix is step 6. |
| B2 | `game/events/EventRuntime.cpp:10762-10866` (`contentHandInBlocker`, `luaContentHandIn`) | The check counts items through `getInventoryItemCount` (`EventRuntime.cpp:13254-13303`), which includes the held item, items events gave that are still pending (`grantedItems`), `Party::waitingGivenItems`, equipped slots and MAW stored bags (`Party.cpp:6955`). The removal goes through `subtractVariableValue` (`EventRuntime.cpp:4380-4419`): the held item, else `Party::removeItemFromMember` (`Party.cpp:7222-7266`), which never touches pending or waiting items. So a seal that is in a waiting stack passes the check and is not removed, and the reward is paid anyway. The plan's box "a shared hand-in operation ... Never chain unchecked grants and removals" (`MODDING_IMPLEMENTATION.md:256`) is therefore not met. | WP2: add `Party::takeItems(itemId, count, plan)`, which first builds the list of exact locations to take from, then takes them. Count only what that plan can remove, and pay the reward only after the take succeeds. Unit cases are in section 3.2. |
| B3 | `game/data/GameDataLoader.cpp:7117-7124` | Operator precedence: `!contentOwner.empty() ? *luaSource : appendLuaScriptOverlays(...) + contentModMapAdditionsLua(...)`. `+` binds tighter than `?:`, so a mod-owned map never gets the additions Lua. `bindContentModMaps` lets a mod that requires another add to that mod's map (`GameDataLoader.cpp:1612-1617`): its entrance entity appears with no handler. | WP3: `(owner ? source : overlays) + additions`. Unit case: an entrance added to a required mod's new map gets its event. |
| B4 | `game/content/ContentModManifest.cpp:670-695`, `:770` | `scripts:` is parsed, mounted and fingerprinted but never run. A mod that relies on it loads and silently does nothing. | WP1: refuse a non-empty `scripts:` with "needs Lua API 1.x (not in this game yet)" until step 6 lands, then wire it. |
| B5 | `game/items/ItemGenerator.cpp:100-101` (rare picker), `:90-126` | A mod artifact or relic with a value and no `NoRandom` flag enters every world's random rare rolls. `content_flags` is free text (`ContentModTableCatalog.cpp:484`), and its description only mentions `QuestItem`. | WP3: a mod item is `NoRandom` unless it opts in (section 3.4). Accept only an enumerated set of flags. |
| B6 | `ContentModTableCatalog.cpp:418` (npc_topics max 999999), `:600` (hand_ins topic max 999999) | Topic and event ids are `uint16_t` everywhere downstream (`QuestHandInMarkers.cpp:135,176`, `ScriptedEventProgram::questHandIns(uint16_t)`). A topic of 70000 truncates silently. | WP1: maximum 65535. Better: refuse a topic outside the mod's declared `npc_topics` range, and refuse a range that reaches the map-addition band 62000-64899 or the shipped global band. |
| B7 | `ContentModSelection.cpp:169-178` (`contentIdLimits`) | Knows only `maps` and `placed_monster_names`. There is no floor of 10000 for `qbits` (AGENTS.md: custom content from 10000 up), and no limits for `items` (ItemTable sizes its vector to the largest id: `ItemTable.cpp:719`, so an item of 4000000 allocates millions of entries), `npc_topics`, `npc_texts` or `houses`. | WP1: a limit for every domain in `IdDomains` (`ContentModManifest.cpp:27-50`); items at most 65535, matching the descriptor. |
| B8 | `openyamm-studio/core/Mods.cpp:1281-1421` (`installMod`) | The named layout calls `remove_all` on the old folder, copies, then **turns the mod on** in `enabled.yml` (`:1307-1330`). That contradicts "installation alone leaves a new mod off" (NAMED_MODS). There is no staging, no validation and no rollback: a failed copy leaves no mod at all. | WP5 (section 6.2). |
| B9 | `Mods.cpp:1420`, `composeTables` `:220-294` | `--layout merged` with a format 2 folder copies it, writes the registry, then reads `engine/data_tables/map_stats` (a logical name with no `.txt`) and fails after the registry was already written. A logical name that matched a real file would be composed as TSV rows from YAML. | WP5: refuse (Q3). |
| B10 | `Mods.cpp:718` | The message says "2 to 32", but the check is `Game::isValidContentModId` (1 to 48). | WP5 (Q2). |
| B11 | `Mods.cpp:731-732` (`packContentMod`) | `remove_all(result.folder)` before writing `maps/`, `tables/maps.yml`, `map_stats` and `bolster_maps`. Packing into a mod that has hand-written tables deletes them. This is why the example's `pack.sh` packs into a separate folder and copies two files across. | WP5: pack writes only the files it owns, and refuses to overwrite a table it did not write unless `--replace` is given. Or pack into `<mod>/maps/` plus a generated `tables/maps.generated.yml` that the manifest lists. |
| B12 | `ItemTable.cpp:737-743` | Mod items get `packageId "engine"`, because the package column is not published. Anything keyed by package (world loot policy, `ownGameAllows`, statistics) treats them as engine items. | WP3: set it to the mod id at composition. |
| B13 | `GameApplication.cpp` (load refusal), `ContentModSelection.cpp` (all messages) | Refusals are English sentences joined from pieces ("Quick load failed: " + problem). AGENTS.md requires `tr()` with named placeholders. | WP7: problems become `{code, args}` records. The player text goes through `tr()`; the detailed English stays in the log and in `oymap mod check`. |
| B14 | `SaveGame.cpp` (`writeContentModRecord`, record at the end of `GameSaveData`) | The record is not part of `GameSaveSummary`, so the load list cannot show which mods a save needs, or why it will not load, until it reads the whole save. | WP7: add mod ids and versions to the summary (save version 237). |
| B15 | `GameDataLoader.cpp:1662` and the generated `error(...)` in `ContentModMapAdditions.cpp:324-330` | Event collisions between a map's own script and the 62000-64899 band are found only when the map's script loads, which fails that map load in play. | WP3: check during preflight, which already loads the map's script source for bound maps. Or reserve the band in the Lua exporter's check (`check_mm9_map_lua.py` and the MM6-8 regeneration). |
| B16 | `ContentModMapAdditions.cpp:139-142` | `yawUnits(-90)` gives -512: `%` keeps the sign. | WP3: `((x % 2048) + 2048) % 2048`. |
| B17 | `NamedMods.cpp:1034-1109` (`collectNamedModResolveContext`) | Reservations come from declared ranges only, not from the rows a world actually has. A world row outside its own declared range (legacy data) is not protected. | Accept for now: worlds are curated. Note it in NAMED_MODS. |

## 3. Step 5 leftovers

### 3.1 Per-mod PO catalogues

- **Exists.** The manifest finds `languages/<lang>/text/mod.po` and records `translationLanguages` and
  `translationFor` (`ContentModManifest.h:111-123`, `.cpp:284-302`). Composition records provenance `textOwner`
  and `textContext` (`kind:name.field`) for every text field (`ContentModTables.h`). The engine has one global
  `TextCatalog` (`engine/TextCatalog.h:89-110`) and `localize(english, context)`, whose `findTranslation` order is
  context, world context, none, then other worlds' files. **Nothing reads the mod catalogues**: a grep for
  `translationLanguages` outside the manifest and NamedMods finds no consumer.
- **Missing.** Loading, the precedence rules from [CONTENT_MODS.md#translations](../CONTENT_MODS.md), lookup by
  owner, owner-aware text in generated Lua, and validation reports.
- **Smallest design.**
  - `engine/ModTextCatalogs.{h,cpp}`: a map from owner id to `TextCatalog`, built for the active language from
    the mod's bundled PO and then its add-ons. The rules: the bundled entry wins over an add-on; when two
    add-ons give the same key different text, both are skipped and the conflict is reported; an add-on for a
    mod that is not selected is ignored. Parse with `parsePoFile`, and check each entry with
    `translationMismatch` (placeholders, story codes, colours, plural forms). Reports carry file and line.
  - Lookup: `Engine::localizeOwned(english, owner, context)`. If the owner has a catalogue entry for the
    context, return it; otherwise return the English, with the `qps` transform applied when `qps` is active.
    It never falls through to the global catalogue or `findInWorldFiles`, so identical English in a stock row
    and in a mod resolves separately. The global catalogue is unchanged.
  - Display sites need the owner. Mod records live in the mod's id ranges, so the loader builds a small index
    `(table, id) -> owner` from provenance (`GameDataRepository::contentTextOwner(table, id)`). Change only the
    display sites of the tables mods can contribute to:
    - item name and description (`ItemRuntime.cpp:387-433`);
    - NPC name, topic title and answer (`EventDialogContent.cpp:226,656,660,798`);
    - house name;
    - the journal line (quests);
    - map name and hint.
    Each site calls `owner.empty() ? localize(...) : localizeOwned(...)`. With no mods the index is empty and
    the cost is one empty-map lookup.
  - Generated Lua: `contentModTopicsLua` and the additions Lua embed English (`ContentModHandIns.cpp:181,197,202`;
    `ContentModMapAdditions.cpp:324`). Wrap each literal in `_ModText("<owner>", "<context>", "<english>")`, a C
    function that returns the translated text at run time. The text is resolved once, when the event runs,
    which is right for transient messages.
  - Translation files must not change the gameplay fingerprint. Check that `contentModGameplayFingerprint`
    (`NamedMods.cpp:1242-1285`) leaves out `languages/`; add a unit case if it does not.
- **Risk to MM6-8.** Low. The shipped lookup path is untouched; the display sites gain one branch.
- **Tests.** Unit cases in `tests/LocalizationTests.cpp`:
  - "mod catalogue precedence bundled over add-on";
  - "conflicting add-ons both skipped";
  - "identical English in two mods and a stock row";
  - "mod PO placeholder mismatch reported with line";
  - "qps on mod text without PO";
  - "translation add-on leaves fingerprint unchanged".
  Scenario: Bloodmoon with a fixture Czech PO, journal and topic checked through `gameplay.language=cs`.
- **Size.** M to L. The display sites are the long part.

### 3.2 Hand-in transaction (bug B2) and quest markers

- **Exists.** `evt._ContentHandIn` and `_ContentHandInReady` (`EventRuntime.cpp:10717-10870`, registered at
  `:11575`). `QuestHandInMarkers.cpp` reads the `questHandIns` metadata of the global program
  (`ScriptedEventProgram.cpp:523-530,765,965`). The Lua exporter writes that metadata; generated mod Lua writes
  none, so mod topics never show a `?` marker.
- **Missing.** Removal that is checked first (B2). Feedback on success (sound, status line), which the plan
  defers "until success". Marker metadata.
- **Smallest design.**
  - `Party::planItemTake(itemId, count) -> std::optional<ItemTakePlan>` and `Party::applyItemTake(plan)`. The plan
    lists exact locations: the held item, the member's bags, shared pouches (counted once), then equipment.
    `waitingGivenItems` and event-granted items that are still pending are left out on purpose: they are not
    in the party's hands yet. The hand-in check uses the plan, so check and removal cannot disagree.
    `subtractVariableValue` stays as it is for legacy events.
  - On success: one status line through `tr()` and the existing quest-complete sound.
  - Markers: `contentModTopicsLua` appends `questHandIns[<topic>] = {qbits = {...}, notQBits = {...},
    itemCounts = {...}, clears = {...}}`, in the format documented in [QUEST_MARKERS.md](../../QUEST_MARKERS.md),
    generated from the same `ContentModHandIn` record that drives `show:`. "Same conditions for visibility,
    markers and completion" then holds by construction.
- **Risk to MM6-8.** Low, provided the new Party functions are new and legacy removal is untouched.
- **Tests.**
  - Unit cases: "content hand-in waiting seal does not count", "content hand-in held seal",
    "content hand-in pouch counted once", "content hand-in missing seal keeps reward",
    "content hand-in marker metadata".
  - Scenario: extend `tests/scenarios/mods/bloodmoon_isle.yml` with a full hand, so that the reward waits, and
    with a check of the `?` marker on Vela's door.
- **Size.** M.

### 3.3 Shop service for a mod merchant

- **Exists.** The houses descriptor publishes `type` and `type_index` (`ContentModTableCatalog.cpp:439`; its
  description talks only of "a boat's schedule row", which is too narrow). `HouseTable::applyShopStockRules`
  (`HouseTable.cpp:426-470`) finds stock by `houseRuleId(entry)` (`:265`). Stock state is keyed by house id
  (`CampaignState.h:220`), so a mod shop that reuses an existing stock rule row keeps its own stock.
- **Missing.** Proof, a corrected description, and a check that `type_index` names an existing rule row of the
  house's type.
- **Smallest design.** No new code beyond that check. Stock made of mod items is step 8's "Items and shops"
  (overlap with the step 8 reviewer).
- **Risk.** None.
- **Tests.** Unit case "content mod house type_index names an existing stock rule". The scenario is part of the
  two-mod milestone (3.7).
- **Size.** S.

### 3.4 Placed-only items, package id and `item_effects`

- **Exists.** The `items` descriptor appends rows up to 65535. Common mod items already stay out of random rolls,
  because `chooseRandomBaseItem` needs treasure weights (`ItemGenerator.cpp:495-539`) and mods do not publish them.
  Rare items do enter (B5). The world `item_effects` contributions go through `composeKeyedAppendTableRows`,
  with a package id and an id range, in the item load section of `GameDataLoader.cpp:6150-6299`. The columns are
  named: `item_id effect_profile might ...`, and the profile looks like `xeen:item_effect/ruby_gear`.
- **Missing.** A placed-only default, the package id (B12), an `item_effects` descriptor, and the plan's ring
  with signed bonuses.
- **Smallest design.**
  - Every mod item gets `NoRandom` at composition. Random loot of mod items (weights, levels) is step 8's
    "Generated loot" and is deferred there; there is no `distribution` field until then. `content_flags`
    accepts an enumerated list (`QuestItem`, `NoRandom` and the few others the item code reads). The three
    `NoRandom` readers (`ItemGenerator.cpp:100,150,508`, `Mm9BarrelRuntime.cpp:100`) then cover the rare
    picker, the specific picker, the base picker and MM9 barrels. Also audit the arena, bounty and Divine
    Intervention pickers for any picker that bypasses `NoRandom`.
  - Package id = mod id, set where the composed rows are published (`ItemTable.cpp:737-743`).
  - A `item_effects` descriptor (append, keyed by `item_id`; the item must be in the mod's own items range).
    The columns are those of the world file, through the same named-column reader. The effect profile is
    generated as `<mod>:item_effect/<item_id>` and is not authored. Feed the rows into the existing
    `composeKeyedAppendTableRows` call, with the mod as a package. No new consumer is needed.
  - The 3D ground model: bindings are per icon (`assets_dev/engine/world_items/items.yml`, a WIP subtree not
    shipped in release packages). A mod item that names a shipped icon inherits that icon's model. A new icon
    is step 8 art (overlap). Until then, refuse an icon the game does not have.
- **Risk to MM6-8.** None for shipped items: only mod rows change.
- **Tests.**
  - Unit cases: "content mod relic never rolls", "content mod item package id", "content mod item_effects
    signed bonuses", "content mod item_effects refuses foreign item", "content mod item unknown icon refused".
  - Scenario: in the two-mod milestone, the ring is equipped and its bonuses read, then it is removed, saved
    and loaded.
- **Size.** M.

### 3.5 Kill credit for an owned placement

- **Exists.** The Lua side has `RegisterMonsterKilledHook(event, name, fn)` and `evt.GetHookContext()`, with
  `actorIndex`, `monsterId` and `byParty` (used by `mm9_common.lua:332`). In C++, indoor kills run
  `IndoorWorldRuntime::notifyMonsterKilledEventHooks` (`IndoorWorldRuntime.cpp:17250-17291`); outdoor kills are
  queued (`OutdoorWorldRuntime.cpp:20460-20472`) and enabled per program (`OutdoorSceneRuntime.cpp:213-215`).
  The example's maps use `evt.CheckMonstersKilled` in their own Lua.
- **Missing.** A data route that needs no Lua ("mark the owned placement's death through a declared action").
  For actors added to shipped maps, the generated Lua cannot know the actor's index.
- **Smallest design.**
  - Give actor additions an optional `on_killed: {set_qbits, clear_qbits}` block, and give each added actor a
    group number from a reserved band (as events are numbered).
  - `contentModMapAdditionsLua` emits `RegisterMonsterKilledHook(<band event>, ...)`. The hook checks
    `evt.GetHookContext().group == G and byParty`, then sets the QBits, which must be in the mod's range.
    Add `group` to the hook context in both kill paths (one field each).
  - A mod's own map gets the same thing through a `kill_credits` table (`map`, `group`, QBits). It is compiled
    into the same generated Lua, appended to the owned map's script once B3 is fixed.
  - This keeps one C++ path (the existing hooks) and gives step 6's `monster_killed` observer the same context.
- **Risk to MM6-8.** One extra hook-context field. Outdoor maps turn their kill hooks on only when a program
  registers one, so no shipped map changes.
- **Tests.** Unit case "content kill credit generated hook". Scenario `tests/scenarios/mods/content_kill_credit.yml`:
  kill an added actor outdoors, and a group on a mod-owned indoor map; check that the QBit is set once and that
  a reload does not replay it.
- **Size.** M.

### 3.6 Topic attach and NPC capacity

The attach group `topics` already refuses a full group (`ContentModTableCatalog.cpp` with `ContentModSlotGroup`).
Nothing more is needed in this scope, beyond a unit case that refuses a seventh topic on a full resident.

### 3.7 The two-mod milestone

- **Exists.** One mod (Bloodmoon). Map additions can add a decoration (a light) and a travel entrance.
- **Missing.** A second mod with a merchant and a light in the same town, and the ring.
- **Smallest design.**
  - Add `to: {house: <id>}` to entrance additions (`ContentModMapAdditions.cpp`); it generates `evt.EnterHouse`.
    The house must be the mod's own, or one of a required mod's.
  - A small fixture mod `tests/scenarios/mods/fixtures/content_mods/<second>/` with a house (an existing shop
    service), an NPC, the ring with `item_effects`, a brazier and a house entrance on Evenmorn Island. Bloodmoon
    already adds to that island.
  - This is a fixture, not a second example. Overlap with the docs reviewer: the example stays one mod.
- **Tests.** Scenario `tests/scenarios/mods/content_two_mods.yml`, run with neither mod, each alone, both orders
  and both mods together. It covers buying from the shop, the ring's bonuses, the full-pack path of the
  hand-in, a retry, save and reload, drop and recover. Unit case "two mods add to one map in both orders" for
  the event numbering.
- **Size.** M (after 3.2, 3.3, 3.4 and B3).

## 4. Symbolic references: recommendation

The plan's step 5 trace ("different numeric assignments in two new campaigns") and step 6 ("verify symbolic
references round-trip") both depend on `assignContentIds` (`ContentModSelection.cpp:665-822`), which nothing calls.
**Defer it past the first hand-off.** The design's own rule supports this: "keep a domain fixed until every
reference path supports symbolic binding". Every consumer reads numbers today: maps, Studio's id lock, saves, the
Lua exporter and quest markers. The collision audit already proves that fixed ranges are clear. Symbolic keys
would add a second identity to saves and to every table, with no player-visible gain while all mods are
hand-numbered. What to do instead:

- In step 6, accept **named aliases**: the manifest maps `item/seal: 14002`, and the Lua API resolves
  `mod.item("seal")` to that number. This gives readable scripts without changing persistence.
- Strike the "different numeric assignments" test from step 5 and the round-trip box from step 6, and mark both
  "deferred: symbolic ids" with the reason.

## 5. Step 6: the versioned Lua subset

- **Exists.** Nothing public. The `scripts:` key is dead (B4). Mod map scripts run in the legacy environment (B1).
  Studio's wiring writes raw `lua` bodies and checks names against the embedded internal function list
  (`cmake/EmbedEventFunctions.cmake`; `openyamm-studio/schema/wiring.schema.json:245`). The example's map Lua uses
  internal helpers: `MapVar`, `IsAtLeast`, `SetValue`, `AddValue`, `SetMapMetadata`, `evt.SetFacetBit`,
  `evt.SetDoorState`, `SetLight`, `OpenChest`, `MoveToMap`, `SetMonsterRelation`, `CheckMonstersKilled`,
  `DamagePlayer`, `SetTexture`, `EnterHouse`, `StatusText`, `SimpleMessage` and `CameraShake`.
- **The deciding fact.** Every mod-owned map is a Studio map whose script is Lua, so isolation is not optional:
  the subset **must** cover the map-local calls Studio emits, or no mod map can run once the legacy environment
  is closed to it.
- **Smallest design that meets the plan.**
  1. **One contract file**, `game/events/ModLuaApi.yml` (names, argument types, result, context, stability,
     revision). The binding table, Studio's check (replacing `EmbedEventFunctions` for mod projects) and the
     reference page are generated from it. MOD_LUA_API's shortlist is the starting point, trimmed to:
     - map-local actions on the script's own map: doors, lights, chests, facets, textures, map variables, map
       metadata, `MoveToMap`, `EnterHouse`, camera shake and party damage;
     - read-only predicates: QBits, items, map variables, `CheckMonstersKilled`, party class and skill checks;
     - QBit writes only inside the mod's range and its required mods' ranges;
     - messages through `_ModText`;
     - the step 5 hand-in;
     - observers `monster_killed` and `map_entered`.
  2. **Isolation.** Each mod's chunk is loaded with `luaL_loadbufferx(..., "t")` (text only) into its own `_ENV`
     table. Its `__index` is a read-only API table, never `_G`. `RegisterEvent` and the hooks called from that
     environment record the owner on the handler. An instruction hook (`lua_sethook` with `LUA_MASKCOUNT`) is set
     per call, and allocations are counted through `lua_setallocf` on the session state, failing the handler
     above a cap. The queued events of one handler are capped. Registration only records; it acts on nothing.
     This lives in `EventRuntime` and `ScriptedEventProgram`, with the source kept apart from the shipped
     overlays in `game/data/MapScriptSources.cpp`, as step 6 asks.
  3. **Studio codegen** for format 2 projects writes the stable names, for example `evt.GetMapVar` and
     `evt.SetMapVar` in place of `SetValue(MapVar(n))`. Build the example again and check that its 61-step
     playtest still passes.
  4. **Owner through EventRuntime.** Each handler carries `owner`. `SetMessage`, status lines and prompts take
     their text through `_ModText`, so the owner is resolved at that point.
- **Cut or defer, with reasons.**
  - **Persisted deferred text and "resume choices by key or step in every language"** (`MODDING_IMPLEMENTATION.md:307-309`):
    defer to step 8's "More Lua". These matter only once dialogue choices and deferred notes are public, and the
    trimmed subset exposes neither. A message is resolved when it is shown.
  - **Symbolic round-trip**: deferred, see section 4.
  - **The "chest request versus confirmed opening" distinction**: keep `OpenChest` as an action and do not
    publish a chest-opened observer. That removes the need for the distinction.
  - Keep: two observers, no side effects in predicates, errors with source locations, an absent optional
    feature and a missing required revision. These are cheap and prove the contract.
- **Risk to MM6-8.** Medium if shipped scripts share the new state code. Keep it low: the shipped global and
  map programs keep their current environment, and only mod chunks take the new loader. Run the full scenario
  suite and the MM6-8 map-load smoke check.
- **Tests.**
  - Unit cases in `tests/ModLuaApiTests.cpp`: "mod lua cannot reach load or _G", "mod lua binary chunk refused",
    "mod lua instruction cap aborts handler", "mod lua allocation cap", "mod lua qbit outside range refused",
    "mod lua two observers deterministic order", "mod lua predicate has no side effects",
    "mod lua missing required revision refused".
  - Scenario: a scripted variant of the Bloodmoon quest (a fixture mod) in which the hand-in is called from Lua.
- **Size.** XL (L for the isolation and binding table, M for Studio codegen, S for the contract file and docs).

## 6. Step 7: packages outside the development tree

### 6.1 `oymap mod pack --format 2` and `oymap mod check`

- **Exists.** `packContentMod` (`Mods.cpp:714-1046`); `--format 2` (`openyamm-studio/cli/Commands.cpp:4287-4297`).
  The game-side validators live in `core/` (`core/CMakeLists.txt:24-31` adds the `ContentMod*` sources to
  `openyamm_core`).
- **Missing.**
  - Pack: B11 (overwrites hand-written tables), and the lighting bake that `--build` leaves out (step 4 note).
  - Check: no `mod check` at all.
- **Smallest design.**
  - `oymap mod check <mod folder> --assets <root> [--mods <folder>] [--json]` calls the same core functions as
    the game: manifest reading, `readContentModFolder`, the descriptors, composition against the asset root's
    tables, map additions, hand-ins, the PO validation of 3.1 and the B6/B7 limits. Its report lists
    contributions, owners, conflicts with the other mods in `--mods`, and affected maps.
  - These are structural checks. The full typed load comes from `openyamm --headless-run-scenario`, using a
    generated scenario that only selects the mod and loads each affected map. Ship that scenario as
    `tests/scenarios/mods/check_template.yml`, and print the command.
- **Tests.** `openyamm-studio/tests/ContentModTests.cpp`: "mod check reports collision", "mod check reports bad
  PO line", "pack keeps hand-written tables". Run `oymap mod check examples/mods/bloodmoon_isle/mods/bloodmoon_isle`
  clean as a CI step in `studio.yml`.
- **Size.** M.

### 6.2 ZIP install, staging and rollback (shared with the game)

- **Exists.** The Studio installer (B8, B9). The game reads only folders (`AssetFileSystem::PrivateModRoot`).
  PhysicsFS is linked into `openyamm_core` (`core/CMakeLists.txt:84`), and `extractZipFolder`
  (`engine/update/AppUpdater.cpp:801-839`) shows the read pattern.
- **Smallest design.** One installer in shared code, `game/content/ContentModInstaller.{h,cpp}` (in
  `openyamm_core`), used by `oymap mod install` and the game's Mods page:
  1. Input: a folder, or a ZIP with exactly one root `mod.yml` (at the top, or under one directory).
  2. Extract into `mods/.staging/<id>-<n>/`. Refuse absolute paths, `..`, duplicate names that differ only in
     case, links, file types outside `declaredContentModFiles` and the known extensions, more than N files, and
     a total over the cap (the 8 MiB text limit of `readContentModFolder` and a binary cap).
  3. Validate the staged folder with the same reader the game uses (and the `mod check` core).
  4. Publish: rename `mods/<id>` to `mods/.previous/<id>`, then `mods/.staging/...` to `mods/<id>`. Only renames.
  5. **Never touch `enabled.yml`.** A new mod stays off; an update keeps its current state.
  6. Rollback: `install --rollback <id>` swaps `.previous` back. An interrupted install leaves either the old
     folder or the new one, and the same `enabled.yml`.
  7. Never write into `assets/` packs or the updater's store. The installer takes the mods root only.
- **Risk.** None to gameplay. The game's catalogue scan must skip `.staging` and `.previous`; NamedMods
  `privateRoots` should already skip dot folders, but add a case to make sure.
- **Tests.** Unit cases in `tests/NamedModsTests.cpp` (the installer is core, so the game tests reach it):
  - "content mod zip refuses dot-dot path";
  - "content mod zip refuses link";
  - "content mod zip one root manifest";
  - "content mod install leaves new mod off";
  - "content mod update keeps enabled state";
  - "content mod install interrupted keeps previous";
  - "catalogue skips staging folders".
- **Size.** M to L.

### 6.3 l10n mod target

- **Exists.** `tools/l10n.py` (extract, update, report, check and others), with no mod target. Contexts come from
  the descriptors (`textContext`), which `l10n.py` cannot see.
- **Smallest design.** Extraction must use the game's own contexts, and these live in C++ descriptors, so the
  POT comes from `oymap mod pot <mod folder> --out mod.pot`. That command walks the composed records' provenance
  for text fields, the map-addition hints, the hand-in texts, and literal `_ModText` and `tr` arguments found by
  a lexer pass over the Lua; it does not run the Lua. `l10n.py extract|update|check|report --mod <folder>
  [--workspace <dir>]` then wraps `oymap mod pot` and works on `languages/<lang>/text/mod.po` with the existing
  merge and check code. The shipped language tree is never touched. Cinematics text comes with the step 8
  cinematics row (overlap).
- **Tests.** A Python test or scripted check over the example mod: the POT has the seal's name with context
  `items:14002.name`, and `check` flags a broken placeholder.
- **Size.** M.

### 6.4 The player-facing Mods page

- **Exists.** The console command `mods` (list, enable, disable) in `GameApplication.cpp`. The menu style
  reference is Carved Obsidian revision 03 ([UI baseline](../../agents/UI_DESIGN_BASELINE.md):126-131,
  `level_generation/ui/menu_study_20260928/`). The credits screen already has a scrolling-list pattern.
- **Smallest design.**
  - A main-menu Mods screen using the same pattern. A list of installed mods shows name, version, author, on
    or off, and a problem line (from the `{code, args}` problems of B13). Buttons: Enable or Disable, Move up
    or down (the order in `enabled.yml`), Install from file (a file dialog, then the shared installer of 6.2),
    and Details (requirements, affected maps, what it adds).
  - Changes take effect at restart. The screen says so and offers "Restart now".
  - The load list shows a save's mods from the summary (B14) and greys out saves whose mods are missing.
  - Mockups first. AGENTS.md's mockup rule applies: a viewer page, published as an artifact.
  - Leave out the GitHub release import (the plan already defers it).
- **Risk.** Menu-only.
- **Tests.**
  - A scripted UI tour (`debug.menu_input_tour_path`) that installs the fixture ZIP, enables it, reorders it
    and restarts.
  - Unit case "save summary lists content mods".
  - Localization: every string goes through `tr()`; check under `qps`.
- **Size.** L (M for the screen, S for the summary and save version, M for the mockups and review).

### 6.5 Release-cooked pack testing

- **Exists.** `tools/package_runtime_assets.py` builds `index.json` and `packs/` per profile. All mod tests run on
  `assets_dev`.
- **Missing.** A run on a cooked root. Mods resolve engine assets (decorations, monsters, icons, models) by
  name, and the cooked packs rename or transcode some assets (BC7 `.oytex`, a sprite archive).
- **Smallest design.** Add `tests/scenarios/mods/run_cooked.sh`. It builds the desktop profile into a scratch
  root (as `packages.yml` does), copies the example and the fixture mods into its `mods/` folder, and runs
  `bloodmoon_isle.yml`, `content_map_additions.yml` and `content_two_mods.yml` against that root. A heavy job:
  run it through `tools/heavy.sh`, before a release only.
- **Size.** S to M.

## 7. Release criteria (`MODDING_IMPLEMENTATION.md:390-414`)

| Criterion | Status | Plan |
|---|---|---|
| Named-mod on/off scenarios, Studio S6/S6b tests, format 2 scenarios with fixtures, every combination, folder versus ZIP | Partly: three format 2 scenarios exist | WP9 runs the format 1 and S6 tests (`openyamm-studio/README.md:959-971`), adds `content_two_mods.yml` (both orders, neither, each) and `content_conflict.yml`, and installs the same fixture as a folder and as a ZIP through 6.2 before running the scenario on each. |
| Standard and MAW, party and Solo, MM6-MM9 controls, layers, a scenario and a world switch; no-mod startup, map load and memory against a baseline; no preloading | MAW preflight exists | Extend `bloodmoon_isle.yml` with MAW and Solo variants. Add control scenarios with mods off for each world (an existing smoke check per world is enough). Measure startup and map load with the [perf workflow](../../../tools/PERF_PROFILING.md), mods off, against `ae444a867e`. `loadContentModTables` reads only touched tables (`GameDataLoader.cpp:3229-3267`), so expect no change. |
| Localization tests (two mods, identical English, add-ons in conflict, qps, carry across worlds, restart without add-on) | Not started | Covered by 3.1's cases plus a scenario variant. "The Saltwatch scenario" in the plan means Bloodmoon now; rename it in the plan. |
| Co-op fingerprints before enabling | Refused explicitly (`CoopSession.cpp`, `contentModsAllowCoop`) | **Defer co-op with format 2 past the first hand-off.** The plan already allows "until then reject format 2 co-op explicitly", which is built. Lifting it needs host-side gameplay for every mod table, plus language tests on two games, which is a separate project. Record it in [MULTIPLAYER_OPEN_ITEMS.md](../MULTIPLAYER_OPEN_ITEMS.md). |
| Keep released example ZIPs and saves as fixtures; catalogue coverage of new tables and Lua registrations | Not started | At hand-off, pack the example as a ZIP plus one save into `tests/fixtures/content_mods_release1/`, and add a scenario that loads them. Add a unit case "every descriptor has documentation and schema" that compares `contentModTableNames()` with `mod2.schema.json` and MOD_TABLES.md rows. |
| Docs: `packaging/MODDING.md`, NAMED_MODS | Docs reviewer | Overlap: that reviewer owns it. This review only asks that installation, rollback and the "new mods stay off" rule appear there. |

## 8. The three questions

### Q1. `.gitmodules` uses SSH. Switch to HTTPS? **Yes.**

Evidence:
- `.gitmodules` has `url = git@github.com:pjasicek/openyamm-source-assets.git` with `shallow = true`.
- `gh api repos/pjasicek/openyamm-source-assets` answers `"private": false, "visibility": "public"`. An HTTPS
  clone works anonymously; the SSH URL fails for anyone without a GitHub key.
- `tools/ASSET_STORAGE.md:14` still calls the repository "(private, ...)"; that is stale.
- CI never fetches the submodule. No checkout in `.github/workflows/packages.yml` or `studio.yml` has a
  `submodules:` key (grep count 0), and `packages.yml` uses sparse checkouts. `packaging/RELEASE.md` does not
  mention the submodule. Changing the URL affects no build.
- `devdocs/modding/README.md:56-63` already tells modders to override the URL with HTTPS: a workaround for this
  exact problem.

Consequences for the maintainer:
- An existing clone keeps SSH, because `.git/config` and the submodule's remote are not rewritten until
  `git submodule sync`. The user's Xeen source pushes keep working.
- To keep pushing over SSH after a sync anyway, use
  `git config --global url."git@github.com:".pushInsteadOf https://github.com/`.

Follow-ups:
- Fix `ASSET_STORAGE.md:14`.
- The docs reviewer removes the README workaround.
- Note the size: the repository is about 21 GB on GitHub (`size` 22235804 KB). Modders should fetch the paths
  they need (a sparse checkout of the submodule), not all of it.

### Q2. Id limit: 32 or 48? **48.**

The game's reader (`ContentModManifest.cpp:243-251`, 1 to 48 characters, starting with a letter, not reserved),
the schema (`openyamm-studio/schema/mod2.schema.json:53`, `^[a-z][a-z0-9_]{0,47}$`, "at most 48 characters") and
Studio's real check (`Mods.cpp:718`, which calls `Game::isValidContentModId`) all agree. Only the message string at
`Mods.cpp:718` says "2 to 32". No doc states 32.

The fix:
- Add `inline constexpr size_t ContentModIdMaxLength = 48;` to `ContentModManifest.h`.
- Use it in the reader and in the message.
- Add a unit case "content mod id length 48 accepted, 49 refused".

Format 1's `isValidNamedModId` (`NamedMods.cpp:570`) has no length limit; leave it, because format 1 is frozen.

### Q3. Should `oymap mod install --layout merged` refuse format 2? **Yes, outright.**

The merged layout copies into `studio_mods` and composes TSV overrides into `engine/data_tables/` (`Mods.cpp:1420`,
`composeTables` `:220-294`). That is the file-replacing model format 2 exists to avoid. As built, it fails halfway
(B9): the registry is written before `composeTables` fails on the logical table name `map_stats`, and a name that
matched a real file would be composed as TSV from YAML rows.

Refuse it at the top of `installMod` with `Game::readModManifestFormat`, before anything is copied: "format 2 mods
install with --layout named only". Add a unit case "merged install refuses format 2 and leaves the folder
unchanged".

## 9. Over-scope in the plan: cuts and deferrals

The user wants the plan complete, so every cut below has a reason that the plan itself supports or a cost far
above its value for a first hand-off.

| Item | Proposal | Reason |
|---|---|---|
| Symbolic ids and different numeric assignments (step 5 box 5, step 6 box 4) | Defer; named aliases instead | The design's rule "keep a domain fixed until every reference path supports symbolic binding". Every consumer reads numbers, and fixed ranges are already proven clear. |
| Deferred text persistence, resume choices in every language (step 6 box 5, second half) | Defer to step 8 "More Lua" | Only needed when choices and deferred notes are public; the trimmed subset has neither. |
| Format 2 co-op | Defer; the explicit refusal is built | The plan allows it ("until then reject format 2 co-op explicitly"). Enabling it is a co-op project of its own. |
| GitHub release import | Already deferred by the plan | Keep it deferred. |
| Step 4 box 2 (Studio exports overlay projects as named additions; `MapLoad` shows them) | Keep, but schedule it after `mod check`; mostly in the step 8 reviewer's map operations | Without it, additions are written by hand. That works, but the example's brazier shows the gap. |
| Additions to indoor maps | Step 8 | Each entity needs a sector; this is a map-operations row. |
| Android named packages, hot reload | Already outside the first release | Keep. |

Nothing else should be cut. PO catalogues, quest markers, kill credit, the Mods page and the ZIP installer are all
needed for a modder to ship and a player to install.

## 10. Ordered work packages

The packages are cut so that no two running at the same time edit the same file. "After" means the named package
has merged. `GameDataLoader.cpp`, `EventRuntime.cpp`, `ContentModTableCatalog.cpp` and `Mods.cpp` are each owned
by one package at a time, so the chain through them is serial.

| WP | Content | Files | After | Size |
|---|---|---|---|---|
| **WP0** | Lua hotfix (B1): remove `load`, `loadfile`, `dofile`, `require` and `string.dump` from event states; add an instruction hook per handler call | `engine/scripting/LuaStateOwner.{h,cpp}` (an `openEventLibraries` variant), the state setup in `game/events/ScriptedEventProgram.cpp`, the `EventRuntime.cpp` session state setup only (`LuaSessionCache`, around `:4924`); tests `tests/LuaSandboxTests.cpp` (new) | none | S |
| **WP1** | Format and catalogue: B4 (refuse `scripts:`), B6 and B7 limits, `ContentModIdMaxLength` (Q2), a check that houses' `type_index` names a stock rule, an enumerated `content_flags` list, `item_effects` and `kill_credits` descriptors, `on_killed` and `to: {house}` in the addition grammar, B16 | `game/content/ContentModManifest.{h,cpp}`, `ContentModSelection.{h,cpp}`, `ContentModTableCatalog.cpp`, `ContentModMapAdditions.{h,cpp}`, `openyamm-studio/schema/mod2.schema.json`, `tests/ContentModSelectionTests.cpp` | none (parallel with WP0) | M |
| **WP2** | Hand-in transaction (B2), success feedback, quest marker metadata, `_ModText` stub (returns English until WP4), group in hook context | `game/party/Party.{h,cpp}` (new plan and apply functions), `EventRuntime.cpp` (hand-in and hook context), `ContentModHandIns.cpp`, `game/gameplay/QuestHandInMarkers.cpp`, `IndoorWorldRuntime.cpp` and `OutdoorWorldRuntime.cpp` (one hook-context field each), tests in a new `tests/ContentModHandInTests.cpp` (not `ContentModSelectionTests.cpp`, which WP1 owns) | WP0 (EventRuntime), WP1 (ContentModMapAdditions, the house entrance) | M |
| **WP3** | Loader wiring: B3, B5 and B12 (`NoRandom` default, package id), `item_effects` routing, `kill_credits` compiled into generated Lua, B15 at preflight | `game/data/GameDataLoader.{h,cpp}`, `game/tables/ItemTable.cpp`, `game/items/ItemGenerator.cpp` (audit only, if the default covers it), `tests/ContentModLoaderTests.cpp` (new) | WP1 | M |
| **WP4** | PO catalogues and owner-aware text (3.1), `_ModText` made real | `engine/ModTextCatalogs.{h,cpp}` (new), `engine/Localization.{h,cpp}`, `game/data/GameDataRepository.{h,cpp}` (the owner index), the display sites (`ItemRuntime.cpp`, `EventDialogContent.cpp`, journal, house and map name sites), `EventRuntime.cpp` (the `_ModText` body only), `tests/LocalizationTests.cpp` | WP2 (EventRuntime), WP3 (GameDataLoader provenance index) | L |
| **WP5** | Studio tooling: Q3 refusal, Q2 message, B11 pack, `oymap mod check`, `oymap mod pot`, the shared installer (6.2), `l10n.py --mod` | `openyamm-studio/core/Mods.cpp`, `openyamm-studio/cli/Commands.cpp`, `cli/main.cpp`, `game/content/ContentModInstaller.{h,cpp}` (new, in `core/CMakeLists.txt`), `tools/l10n.py`, `openyamm-studio/tests/ContentModTests.cpp`, `tests/NamedModsTests.cpp` (installer cases) | WP1 (limits used by check); the PO checks in `mod check` after WP4 | L |
| **WP6** | Lua subset 1.0: contract file, isolated per-mod environments, allocation and queue caps, owned QBits, observers, wiring `scripts:` (lifting B4's refusal), Studio codegen to stable names, rebuilding the example's maps | `game/events/ModLuaApi.yml` (new) and its generator, `EventRuntime.cpp`, `ScriptedEventProgram.{h,cpp}`, `game/data/MapScriptSources.cpp`, `ContentModManifest.cpp` (scripts), Studio's wiring codegen and `cmake/EmbedEventFunctions.cmake`, `tests/ModLuaApiTests.cpp` (new); the example's `maps/*.lua` rebuilt by `pack.sh` (coordinate with the docs and example reviewer) | WP2, WP4 (EventRuntime owners), WP5 (Mods.cpp) | XL |
| **WP7** | Player side: Mods screen (mockups first), save summary (B14, save version 237), `{code, args}` refusals through `tr()` (B13), load list greying | `game/app/GameApplication.cpp`, `game/maps/SaveGame.{h,cpp}`, `ContentModSelection.cpp` (problem records), a new menu screen under `game/ui/`, its UI YAML, a tour YAML, mockups under `level_generation/ui/mods_page_<date>/` | WP1 (ContentModSelection), WP5 (installer) | L |
| **WP8** | Two-mod milestone: the second fixture mod, `content_two_mods.yml`, `content_kill_credit.yml`, Bloodmoon scenario extensions (full pack, marker, Czech PO) | `tests/scenarios/mods/*.yml`, `tests/scenarios/mods/fixtures/content_mods/*` | WP2, WP3, WP4 | M |
| **WP9** | Release criteria: format 1 and S6 runs, folder versus ZIP, MAW and Solo variants, world controls, no-mod perf against `ae444a867e`, `run_cooked.sh`, the release fixture ZIP and save, the catalogue coverage test | `tests/scenarios/mods/run_cooked.sh` (new), `tests/fixtures/content_mods_release1/` (new), `tests/ContentModCatalogueTests.cpp` (new) | all above | M |

Ways to run in parallel:
- WP0 alongside WP1.
- WP3 alongside WP2 once WP1 has merged: they touch disjoint files. WP2's `ContentModMapAdditions` use comes
  from WP1.
- WP5 alongside WP3 and WP2.
- WP7's mockups can start at once; its code waits for WP5.
- WP6 is last among the code packages, because it rewrites how mod chunks load and needs the owner plumbing
  of WP2 and WP4.

Overlaps:
- **Step 8 reviewer.** New icons and ground models, shop stock made of mod items, random loot weights for mod
  items, indoor additions, chests and spawns, monster rows, sky and lighting, and the pack's lighting bake. This
  review only reserves the hooks they need: the enumerated `content_flags`, the `item_effects` descriptor and
  the generated hook route.
- **Docs and example reviewer.** `packaging/MODDING.md`, the NAMED_MODS and AGENTS index updates, removing the
  HTTPS workaround, the example's README, and rebuilding its map Lua under WP6's stable names.
