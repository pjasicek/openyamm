# Named mods

This page describes the implemented format 1, and at its end the part of format 2 (content mods) built so far. For
format 2 see the [implementation plan](plans/MODDING_IMPLEMENTATION.md), the
[content design](plans/CONTENT_MODS.md) and its [table inventory](plans/MOD_TABLES.md).

A named mod is a folder in the player's `mods` folder with a manifest, its own files and the rows it adds to or
changes in the engine tables. The game mounts the mods that are switched on, in a fixed order, at its start. The Map
Studio packs and installs them (`oymap mod pack`, `oymap mod install --layout named`; `openyamm-studio/README.md`).
Game change G3 of the Map Studio's S6 (`docs/map_studio/S6_PLAN.md`); approved on 2026-11-15.

Code: `game/content/NamedMods.{h,cpp}` (manifest, enabled list, choice and order, id ranges, table rows, the start),
`AssetFileSystem::mountNamedMods` and `setNamedMods` (`engine/AssetFileSystem.cpp`), the rows in
`GameDataLoader::applyActiveRulesetTable`, the start in `GameApplication::loadGameData`, the `mods` console command and
the save check in `GameApplication::quickLoadFromPath`. Tests: `tests/NamedModsTests.cpp`, the named-mods case in
`tests/AssetFileSystemTests.cpp`, `tests/scenarios/mods/`.

## Layout

```
<user data>/mods/
  enabled.yml                  the mods that are on, in mount order
  <id>/
    mod.yml                    the manifest
    engine/...                 files as the engine package holds them (engine/data_tables/x.txt)
    worlds/<world>/...         files as a world package holds them (maps, scenes, scripts, overlays, cinematics)
    tables/<table>.override.txt, <table>.append.txt
                               the rows it changes in and adds to engine/data_tables/<table>
  engine/, worlds/<world>/     the loose layout (packaging/MODDING.md): unchanged
```

`<user data>` is the installation folder of a release (`packaging/RELEASE.md`), the `--user-data` folder, or the
working directory of a development run. The loose `mods/engine` and `mods/worlds/<world>` folders work exactly as
before: mounted over a release's packs only, every file logged. The Map Studio's merged installs
(`oymap mod install --layout merged`) write that loose layout and keep their records in `mods/studio_mods.yml` and
`mods/studio_mods/`, which the game ignores; `studio_mods` has no `mod.yml`, so it is never a named mod.

## Manifest

`mod.yml`, the Map Studio's `openyamm-studio/schema/mod.schema.json`:

- `format: 1`, `id` (lower case letters, digits, underscores; the folder's name; not `engine` or `worlds`), `name`,
  `version`; optional `author`, `description`, `worlds`.
- `maps`: `{file, world, kind: new|overlay}` (and the studio's `project`, `source_revision`, `files`, not read).
- `tables`: `{table, override, append}`: `table` below `engine/data_tables/`, the files inside the mod.
- `map_numbers`: the map_stats numbers its new maps take; `idRanges`: `{domain: {begin, end}}` as world.yml and
  ruleset.yml declare theirs (`maps` for map numbers; any domain is compared with the same domain elsewhere).

A key the schema does not know, a wrong format, an id that is not the folder's name, a table file outside the mod or
missing: the mod is refused (when it is listed as on) with the reason in the log and in the console's `mods`.

## The enabled list

`mods/enabled.yml`, as the studio's named install writes it:

```yaml
format: 1
enabled: [s6_demo, other_mod]
```

- A mod the list does not name is **off**: an installed mod never plays until someone switches it on. That is the
  safer reading: a folder copied in by hand, or left from an earlier install, changes nothing by itself. An off mod is
  read as its `mod.yml` alone (`NamedModEntry::metadataOnly`): it is listed, and its tables, map operations and
  folder are read and checked only once it is on, so installed mods that are off cost the start next to nothing (a
  broken file of an off mod shows when it is switched on).
- The order is the mount order: each mod mounts in front of the ones before it (its file wins) and its table rows apply
  after theirs. When two mods clash (below), the earlier one stays and the later one is refused.
- A missing file switches nothing on. A malformed file is logged and switches nothing on; the console refuses to
  rewrite it. A listed mod that is not installed is logged and listed by `mods`.

A file in the mods folder rather than a setting in `settings.ini`: it travels with the mods (the studio writes it),
the player edits it beside them, and Settings → Defaults cannot switch mods off by accident.

The self-updater and the release packages never touch `mods/`: the updater only writes `app/<version>/`, `assets/`,
the pack store and its own update folder (`engine/update/AppUpdater.cpp`), and no release archive carries a `mods`
folder (`tools/package_runtime_assets.py`, `packaging/`). Saves, settings and mods are user data in the same folder.

## Mount order

At the start (`GameApplication::loadGameData`, before anything is read from the assets) the game reads the mods
folder once (`mountNamedMods`):

1. the catalog: every folder with `mod.yml`, its manifest and table files, and `enabled.yml`;
2. the id ranges (below); refused mods are logged (`Mods: <id> is refused: <reason>`);
3. the mods that are on are mounted (`AssetFileSystem::setNamedMods`, which mounts everything again as a world switch
   does), then their table rows are tried on the tables as mounted; a mod whose rows do not apply is refused and the
   rest mounted again without it;
4. `Mods: <id> <version> is on (<name>)` for each, and each mod's files as the loose folder's are logged
   (`Mods: <id>: engine/data_tables/x.txt replaces the game's file`, at most 100 lines, then the count).

Where they mount:

- Over a release's packs: each mod's `engine/` at `/engine` and `worlds/<world>/` at `/worlds/<world>`, as the loose
  layout's, in front of the packs and the language pack, and **behind the loose folders** (a player's loose file wins).
- Over a development root (`assets_dev`): each mod as an `--extra-mount` folder is mounted (its root, its `engine/` and
  active world, every world's `maps`, `events` and `textures`), in front of the root and **behind `--extra-mount`** (a
  map build played from its folder wins). Named mods work on development roots so that they can be tested
  headless; the loose layout still does not.
- Android has no folder for format 1 mods.

The choice is made once per start and kept: a world switch mounts the same mods again; a new game or a load keeps the
mods of this start. Mounting at another time would change files under a running game and its loaded tables.

With no `mods` folder nothing is read beyond one directory check, nothing is mounted again, and no world or ruleset
manifest is read for mods: the start is the same as without this feature. With only the loose layout the folder is
listed once (the loose layout listed it already) and nothing else changes.

## The switch

The debug console's `mods` command (a player-facing Mods page in the menus is not built: the menus follow the approved
Carved Obsidian design, so a page is a design task of its own):

- `mods` / `mods list`: the mods on at this start, in order, with name and version; the others as off, refused (with
  the reason) or listed but not installed; and what `enabled.yml` now says for the next start.
- `mods enable <id>`: adds an installed mod to the end of `enabled.yml`. `mods disable <id>`: takes it out.
  The reply says the change takes effect at the next start of the game, and that until then this start's mods stay,
  also for a new game or a load.

The command only reads or writes `enabled.yml`: it does not mark the playthrough as assisted.

## Table rows

A mod's `tables` entries are composed with the rulesets' machinery (`game/content/ContentTableComposer.h`):

- `override`: the rulesets' override format, a `key<TAB>column<TAB>value` header and one changed cell per line. The key
  is a row's first cell; the column is `#<index>` (what the studio writes) or a name from the table's first row.
- `append`: whole rows in the table's own layout; each key must be new.

They apply wherever a ruleset's table contributions apply (`GameDataLoader::applyActiveRulesetTable`: `map_stats.txt`,
`decoration_data.txt` and every table read through `loadTextTableRows`), after the active ruleset's own, mod by mod in
the enabled order. Two mods adding map_stats rows therefore compose instead of replacing each other's table; two mods
adding the same key, or changing a row that is not there, refuse the later one.

The start checks the rows against the tables as mounted without a ruleset (and parses a changed `map_stats.txt` as the
game does). A ruleset that is chosen later can still make a mod's rows fail (it adds the same key): the game then
leaves that mod's rows of that table out, logs `Mods: rows left out of <table> under ruleset <id>: <id>: <reason>`,
and goes on.

A mod may also bring a whole table file under `engine/data_tables/`; it replaces the table like a loose file, and the
mods' rows then apply on top of it. Rows for a world's own tables (`worlds/<world>/data_tables/`) are not supported.

## Id ranges

Each mod that is on is checked, in the enabled order, against:

- every mounted world's `world.yml idRanges` and every available ruleset's `ruleset.yml idRanges` (all rulesets, so
  the result does not depend on which one a game later picks): an overlap in a domain refuses the mod;
- its own `idRanges.maps`: a `map_numbers` entry outside it refuses the mod;
- the mods before it: an overlapping range, a map number another mod takes or whose range holds it, a range that holds
  another mod's map number, or the same new map (world and file) refuses it.

A refusal is never silent: one log line (`Mods: <id> is refused: its monsters ids overlap those of world mm9`) and
the console's `mods` list.

## Saves

- A shipped map that a mod changes (a scene overlay that adds, moves or removes spawns, destructibles, movers and the
  like) has another layout identity with the mod on than off: its saved state is reset when the party enters it, as for
  a rebuilt map (`docs/SAVED_MAP_STATE_IDENTITY.md`). A script overlay or table cell does not change the identity.
- A new map a mod brought is gone while the mod is off (no map_stats row, no files). Its saved state stays in the save
  as data and is used again when the mod is back on. A travel into it fails as any travel to a missing map does: the
  party stays where it was.
- A save made **on** such a map is refused before anything of the game in progress changes: the status line says
  `Quick load failed: this save was made on <map>, a map that is not installed (a mod that brought it may be off)` and
  the log `Load refused: the save's map <map> is not installed`. Switching the mod on again and restarting loads it.
  (Before this change such a load replaced the game in progress and then failed to build the map.)

A save does not record which format 1 mods were on; one made with such a mod loads without it as described.

A save **does** record its content mods (format 2). It can go on when some were added or removed since: the Load
screen says what will happen, keeps a copy of the save, moves a party off a removed mod's map and puts the mod's items
away until it is back. `allow_add_to_save: false` and `allow_remove_from_save: false` in `mod.yml` (API 1.3) forbid
it. Rules and code: [Switching content mods in an existing adventure](plans/MOD_ADD_REMOVE_SAVES.md).

## Scenarios

Scenarios play no mods unless they say so with a root key `mods`:

- `mods: {fixture: <folder beside the scenario>}`: the folder is copied into a temporary folder of the run (removed at
  its end), so `mods enable`/`mods disable` in the run change only the copy; `enabled: [ids]` beside `fixture`
  replaces the copy's `enabled.yml`. Fixtures: `tests/scenarios/mods/fixtures/mods/` (hand-written: a map_stats.txt
  cell and a script overlay of Goblinwatch, a mod refused for MM9's monster ids, a listed mod that is not installed),
  played by `tests/scenarios/mods/named_mod_on.yml` and `named_mod_off.yml`.
- `mods: {user_data: true}`: the mods folder of `--user-data`, as the game reads it (end-to-end runs of a studio
  install).

The scenario runner mounts the mods first, for its own table loader, and the game's start then reads the same folder
and keeps the same mounts; so a scenario's log names the mods twice.

## Not built yet (format 1)

Format 2 content mods, below, have `requires` and run on Android.

- Switching mods without a restart.
- `requires` (dependencies between mods) and mod versions compared with what a save was made with.
- Rows for a world's own tables, and named columns from a header row other than the first.
- Checking a mod's rows under each ruleset at the start (they are checked without one; see table rows).
- Named mods on Android.

## Content mods (format 2), as built so far

Steps 1 to 5 of the [implementation plan](plans/MODDING_IMPLEMENTATION.md) (step 5 in part). The playable reference
mod is `examples/mods/bloodmoon_isle/` ([its README](../examples/mods/bloodmoon_isle/README.md)). A content
mod that is on plays from the next start; saves record the content mods they were made with. Co-op is refused while
one is on.

- **Same folder, same list.** A content mod is a folder of `mods/` with a `mod.yml` of `format: 2`, switched on and
  off in `mods/enabled.yml` like a format 1 mod. `mod.yml`'s `format` decides the reader
  (`readModManifestFormat`); a format this game does not read is refused by name. The envelope:
  `game/content/ContentModManifest.{h,cpp}`, schema `openyamm-studio/schema/mod2.schema.json`, examples from the
  design in `tests/fixtures/content_mods/`.
- **Private folder.** It is never mounted over the game's files: a folder with `engine/` or `worlds/` is refused, and
  `AssetFileSystem::setPrivateMods` mounts each mod at `@mods/<id>/` where only its declared files, its PO catalogues
  and its `assets/` folder can be read (`AssetFileSystem::privateModPath`). Links, paths that leave the folder and two
  paths that differ only by case are refused before anything is mounted again. What is served is one inventory
  (`contentModServedFiles`, package EF2-D) for the mount, the save's fingerprint and the installer: a file named twice
  (a script declared under `assets/`, a new map's companion such as `maps/<stem>.lua` also declared as a script) is
  served once, so a folder the installer accepts no longer puts the selection aside at the start. The unrestricted `setNamedMods` refuses
  a format 2 folder. The installer's file rules (`engine/ModFileRules.h`: the allowed types, 16384 files, 256 MiB a
  file, 4 GiB a mod) hold at load too: `readContentModFolder` refuses a folder copied in by hand that breaks them,
  and the private folder serves no file of another type. Every reader a mod's files reach is bounds-checked and
  fuzzed ([mod security](modding/SECURITY.md)).
- **Cooked models.** `tools/install_model.py --mod <mod folder> <source.glb>` cooks a GLB from the author's own
  source folder into `assets/models/<name>.glb` (served as `@mods/<id>/assets/models/<name>.glb`) with every texture
  it uses in `assets/models/textures/`: a mod's model reads its textures only from its own folder, never from the
  game's ([Installing 3D models](agents/ASSET_GENERATION.md#installing-3d-models)).
- **Mobile textures.** `tools/cook_mod.py` cooks desktop files in `assets/` and Android and iOS files under
  `cooked/android/assets/`. The only hand-authored [map face](modding/TEXTURES_AND_PROPS.md#new-face-textures)
  input is `assets/textures_x4/<stem>.png`. The desktop cook is x4 BC7 and the mobile cook x2 ASTC.
  `Engine::modMobileTexturePath` changes the tier folder for map faces. Other relative paths match.
  `Engine::isAllowedModFile` allows only `cooked/android/assets/**.oytex` below `cooked/`.
  `AssetFileSystem` selects the mobile file with `InstalledContentOptions::contentModAndroidOverlay`.
  The save fingerprint hashes both profiles as stored through `readPrivateModFile`, independent of the platform.
  `oymap mod zip` and the fingerprint both omit portrait frames after the first when covered by an atlas,
  cooked loading pictures' PNGs and face masters with both platform files (`contentModCookedSourcesLeftOut`).
  The HUD reads a face atlas and its frame manifest in `assets/icons_x2/`. `oymap mod check` and `oymap mod zip`
  reject incomplete or stale cooks. See [Cooking](modding/TEXTURES_AND_PROPS.md#cooking).
- **Tables.** [The operation list and patch example](modding/TABLES.md) explain `oymap mod tables [table]`.
  Each of the 54 logical tables has a descriptor in `game/content/ContentModTableCatalog.cpp` for its
  key, published fields, types and operations. This includes journal and dialogue text, house animations,
  travel, voice sets, item weights and positions, objects and missile tokens. Fixed numbers use the
  declared ranges. Supplementary rows refer to existing records. Private [face textures](modding/TEXTURES_AND_PROPS.md#new-face-textures)
  are available to both the game and Studio through `Data/bitmaps`.
  `map_navigation` (append, `engine:map_navigation/<map file>`) gives a mod's own new outdoor map its edge box
  (`min_x`..`max_y`) and, per edge (`north`, `south`, `east`, `west`), `<edge>_map` (another of the mod's new maps,
  0 none), `_days`, `_heading` and an arrival point `_x`, `_y`, `_z` (all three or none: the map's start); it is the
  mod's edge travel too. For classic bounds and side arrivals use `outdoor_travels`. A house of the mod takes `picture` (an icon of the
  mod drawn over the video area whenever no video frame shows), `enter_sound` (a sound by name) and `sound_base` (base
  + 1 greets, + 2 too little gold, + 3/+ 4 goodbyes), cells a shipped house takes from its house_animations row and
  so not patchable; a numeric `video` names a `house_movies.txt` row for every house, and the door, entering sound
  and greeting play whether a video shows or not. The house_rules section tables (`ContentModHouseRuleSections`:
  `weapon_shop_standard`/`_special`, `armor_shop_*`, `magic_shop_*`, `alchemist_*`, `spellbook_shops`,
  `training_halls`, `arcomage_taverns`, and `boat_routes`/`stable_routes` by append) add rows for the mod's own
  houses, each composed on its section of `house_rules.txt` after the ruleset's patch and before the worlds' rows,
  numbered inside the mod's `houses` range; a house's `type_index` names its row. See
  [inn and shop examples](modding/HOUSES_AND_NPCS.md#copy-a-working-inn-or-shop) for prices, stock refresh,
  custom Arcomage rules and the saved victory query `evt.HasArcomageWin(house)`. An NPC's portrait is drawn from
  `npc<number>.png`: the game's, or the mod's own `assets/icons_x2/npc<number>.png` (126 x 146) under a number of its
  own `npcs` range; every other icon of a mod is named `<mod>_<name>` (`contentModIconNameProblem`, the rule
  `oymap mod check` shares), and a new outdoor map's minimap is the mod's `<mod>_<map stem>` icon unless its scene
  names another of the mod's own.
  `append` adds a record with a new key and new lookups, `patch` sets published fields and must `expect` each one's
  current value; two mods writing one field are refused unless the later one requires the first, names it in
  `supersedes` and expects its value. `attach` (`{target: <key>, <group>: <number>}`) puts a number into the first
  free cell of a group of the record (`ContentModSlotGroup`: an NPC's six `topics`, a boat's or stable's four
  `destinations`); a cell is free when it is empty, `-`, 0 in a group without a number 0 (an NPC's topics;
  transport location 0 is a real destination and stays) or repeats an earlier cell of the group. A number already in
  the group or a full group is refused, and the record's other cells are never touched. The attached number names a
  record of the game (its own rows and the rows the mounted worlds add: Xeen's destinations 401-499 too), of the mod
  or of a mod it requires (`checkContentModAttachments`). A typed value a mod writes names a record that exists, and
  when that record is another mod's, the writer (the mod that patched the field, else the record's adder) requires it
  (`checkContentModReferences`, `contentModRosterPictureOwnerProblems`, package EF2-D): a topic's `text`, a transport
  location's `map`, an adventurer's or item's `picture`, an encounter's family (from the picture field when set, else
  from the monster field). A value is a YAML scalar,
  or a list of scalars for a list field (`NumberList`, the hand-ins' QBits); a paragraph field (`Paragraph`: topic
  answers, journal lines) keeps its line breaks. The
  composition (`composeContentModTable`, `game/content/ContentModTables.cpp`) runs on the table's effective rows right
  before the typed reader (after the ruleset's, the layers' and the worlds' rows), all additions first, then the
  patches; any problem refuses the whole table and leaves the rows as they were. Each record and written field keeps
  its mod, file and line, and a displayed field its owner and translation context (`map:oute3.name`). A record keeps
  the mod that added it; each field a patch wrote is the patching mod's (`fieldOwner`): a patched hand-in text is
  translated by the patcher's catalogue, and a character's face stays its adder's when another mod renames it. The
  game's own faces and doll layers are its rows as shipped, before any patch.
- **Selection** (`game/content/ContentModSelection.{h,cpp}`, `resolveNamedMods`). A gameplay mod is on when this
  build plays its `api` and its tables, has the mod Lua API its `lua_api` names, its `worlds` are mounted, each mod
  it `requires` is on before it at a version inside the requirement's bounds, and its fixed numbers and `idRanges`
  are clear of every world's (both range forms, MM9's top-level `qbits` included), every ruleset's, every layer
  package's, the format 1 mods' and the earlier content mods', and of every number the game's own tables hold
  (`collectContentShippedIds`: each numbered table mods add to, the awards and the autonotes). A world's range is
  kept in the lookup of each numbered table its contributions add rows to (`findContentModTableOfWorldFile`):
  Xeen's `transport` 401-499 under `transport_locations`, its `npc_topics` 40000-49999 under `npc_texts` too. A range
  never makes a mod the owner of a record the game ships: a range that holds one is refused ("overlaps 1-104 of game
  awards.txt"), so declare numbers after the game's. Every record a mod appends lies in an `idRanges` block it
  declares for that lookup ("needs a range of the mod's own: declare idRanges items"), so its declared ranges are all
  the numbers it takes (what the registry's allocation list compares); a patch of the game's rows needs none. A requirement is `{mod, version}` (that version or a later
  one) or `{mod, version, below}` (from `version`, below `below`: `{mod: saltwatch, version: "1.2", below: "2.0"}`
  takes any 1.x from 1.2). At most 256 gameplay mods are on (a save records no more): the next one is refused. A
  lookup is compared only with itself, and the two placed-name spellings are one lookup. A refusal names the lookup,
  the number, both owners and a free number. A refused mod refuses the mods that require it; a requirement cycle is
  named as one. A translation add-on (`translation_for`, only `mod.yml`, `languages/<language>/text/mod.po` and,
  optionally, its Mods page listing: `listing.yml` and `listing/<name>.png`, name in lower case letters, digits, `-`
  and `_`, at most 64 characters; at most 512 entries) is on when its target is and otherwise waits; nothing depends
  on it. Its listing is read by the Mods page alone and never mounted; anything else in an add-on is refused.
  Every lookup has limits (`contentIdLimits`): maps, placed names, monsters and NPCs 1-32767, QBits 10000-999999
  (custom QBits start at 10000), every other lookup (items, topics, texts, houses, transport locations, decorations,
  `sprites`, sounds, ...) 1-65535. An `npc_topics` range may not reach 62000-64899, the events of map additions, and
  a mod's topics lie in the `npc_topics` range it declares. A mod id is at most `ContentModIdMaxLength` (48)
  characters. `contentModOwnedRecordProblems` refuses an `item_effects` row for an item outside the mod's `items`
  range, a `kill_credits` row for a map that is not one of the mod's new maps, a QBit a kill sets or clears outside
  its `qbits` range, and an entrance to a house neither the mod's nor a required mod's.
- **Before a change.** `GameDataLoader::preflightContentMods` composes every table the mods touch, with the readers
  of play, in a loader that is thrown away. The start, `activateRuleset` and a save load that switches rulesets call it
  before anything is cleared or a world is switched; a selection that does not compose under the start's ruleset is
  put aside whole with its reason.
- **Numbers for symbolic records** (`assignContentIds`): a save's numbers first, as saved, then the lowest free
  aligned group per lookup in the order of lookup and key, never a split monster family and never a wrap-around.
  Nothing calls it yet: it waits for the first table whose references are all symbolic.
- **Saves** (save version 236; since 237 the mods are in the save's summary, so the Load screen reads them without
  the whole save, and the record at the save's end keeps the numbers). Each save records the gameplay content mods in their order, with version, API,
  save schema and a SHA-256 fingerprint of `mod.yml` and the files the mod's private folder serves (its PO
  catalogues left out), and the numbers bound to their symbolic records (`ContentModSaveRecord`). Version 238 adds
  the owners of fixed records and active script flags, including player bits at the inn. It also stores each
  visited map's local revisions and placement bindings. Gameplay mods must stay in
  the same order. By default their versions and bytes must match. See [updating a mod](modding/README.md#updating-a-mod)
  for author-approved upgrades. Adding or removing a
  content mod needs a new game until a migration exists. A translation add-on is no part of the record. The writer
  holds a save to the reader's limits before it writes (`saveDataWriteProblem`: the record as
  `contentModSaveRecordProblem` reads it, at most 256 mods, the file within 512 MiB) and writes beside the old file,
  renaming over it, so a refused or failed save leaves the old one as it was. A game is neither started nor loaded
  while a mod that is on has other files than the start mounted (`changedActiveMods`: a same-version update, a
  rollback, an edit by hand); the player is told to restart. For a modder's own test saves, `settings.ini`
  `[debug] allow_changed_mods = true` (console `config set allow_changed_mods true`) loads a save whose mods differ
  only by a mod at the same version and save schema with other files (`savedContentModsAcceptingChangedFiles`), with a
  log line and a status line naming the mod; records the edit removed may then be missing. Another version or save
  schema, a mod off or added and another order still refuse, and it never applies in a co-op session. Saves from
  before content mods load as before while none is on. A save of another ruleset is refused when the mods that are
  on do not compose under it (`GameApplication::contentModLoadProblem`); a co-op guest's load is checked before it
  leaves its session.
- **Renumbered topics** (`renumbered: {npc_topics: [{begin, end, to}]}`, API 1.3;
  [for authors](modding/README.md#when-numbers-clash-or-a-block-is-full)). `renumberSavedMods`
  (`game/maps/ModSaveChange.cpp`) runs on the save as read, before anything judges it, in `GameApplication::loadSaveData`
  and the Load screen's preview. For a mod whose release in the save the mounted one takes over
  (`contentModReleaseTakesOver`), or one put away that is back, it changes the numbers the save says are that mod's
  (`ContentModSaveRecord::owners`, `SavedContentModFacts::ranges`), so another mod that took the old numbers keeps
  them. A save holds topic numbers in: the owners and facts, `npcTopicOverrides` (campaign and every map state), the
  open dialogue offer, `clearedQuestBits` and what `dormantMods` keep. A new saved field that names a topic must be
  added there. Other lookups are refused: their numbers are in far more places.
- **Items no table defines** (a map or script names a number the mod never added). A map loads without those its
  monsters carry or that lie on its floor, and a save's load takes them off its maps, corpses, events' gifts to
  monsters and NPCs (`dropUndefinedMapItems`, `dropUndefinedWorldItems`), each with a log line. One the party owns
  (packs, chests, stores, dropped items) still refuses the load: "save references missing item definition".
- **Continuing an older save.** Load Adventure shows the release changes and known map resets. Choose **Back up
  and load** to keep an exact recovery copy under the same playthrough. Quickload and Continue send you to this
  screen for approval. The next ordinary save uses the new versions. Maps are checked when entered. Rebuilt maps
  may lose stored items and beacons. A release update alone never forces a refill. Recovery saves are listed last,
  count towards archived mod retention, and stay until deleted. They cannot be overwritten. Load Adventure stays
  available even when only recovery points remain. Restoring a release protects that playthrough's autosave and
  newest remaining quicksave if they belong to different releases. Use **Find originals**
  from the title menu to restore the saved releases and restart. You may need the original files if neither the
  local archive nor the registry has them.
- **Co-op** is refused while a gameplay content mod is on (`CoopSession::contentModsAllowCoop`): hosting and joining
  say which mod to switch off. A translation add-on does not count. A co-op character file (`coop character save`)
  names the mods the character carries something of, and joining with it needs them on, so a mod's portrait or item
  does not reach games without the mod.
- **A new map** (`maps: [{world, file, kind: new}]`): the mod ships `maps/<file>` and may ship its companions beside
  it (`<stem>.scene.yml`, `.lua`, `.lighting`, `.lamps`, `.landshade`, `.nav`, `.render`), and appends the map's
  `map_stats` row in the same mod (`world` set; `bindContentModMaps` refuses a row without its map and a map without
  its row, and sets `MapStatsEntry::contentOwner`). Every file of the map is read from the mod's folder alone
  (`MapAssetLoader::findMapFile`): no world sidecar, no ruleset or layer overlay. Its script is `maps/<stem>.lua`,
  with the support and world common scripts before it, as for any map. Event scripts (every map's and the global
  one) have no `load`, `loadfile`, `dofile`, `require` or `string.dump`, a binary chunk is refused, and a chunk run
  or a handler call ends with an error naming its map and event after 100 million Lua instructions
  (`Engine::LuaStateOwner::openEventLibraries`), so an endless loop does not freeze the game. `oymap mod pack <project> --format 2` turns a
  Studio new-map project into such a mod (`openyamm-studio/core/Mods.cpp` `packContentMod`): the map, its script and
  scene, and its `map_stats` row as `tables/maps.yml` (Studio tools, below).
- **Mod Lua (API 1.0, package R).** A mod's Lua runs in an environment of its own that holds only the contract
  `game/events/ModLuaApi.yml` (`oymap event-functions --mod`, `oymap script-reference`). It cannot see the game's
  globals or another mod's (`game/events/ModLuaSandbox.*`). `scripts:` entries are global (`events/a.lua`) or bound
  to one map (`{file: events/b.lua, map: out09.odm}`); a new map's own `maps/<stem>.lua` runs the same way. A bound
  script's map is one the game knows, of the game, of the mod or of a mod it requires (`bindContentModMaps`), and a
  mod whose only map content is such a script is checked with that map's program like any other.
  The map's game script and the generated additions and kill credits run first (`composeMapLuaSource`). Then
  come the owner's map script and the mods' map-bound scripts, in enabled order (`contentModMapScriptChunks`,
  `game/data/MapScriptSources.cpp`). Global scripts run after `Global.lua`. A chunk whose top level fails is
  left out, and the log names the mod and its file:line. A handler that fails goes to the log once and stays off
  until the map loads again. Caps: 100 million instructions per call, 32 MiB of growth and 64 queued effects per
  handler call. A mod writes only QBits, awards and autonotes it owns (its ranges, a required mod's, or
  `writes_qbits: [{qbit, reason}]`). The preflight (`checkContentModScripts`) and `oymap mod check` refuse a
  literal write of another QBit. `replaces_events: [{map, event, reason, supersedes?, expect?}]` (`api` 1.1) lets
  `mod.replaceEvent` take the place of an interaction event of a shipped map (feature `event_replacement: 1`,
  [LUA.md](modding/LUA.md#replacing-an-event-of-a-shipped-map)). Two enabled mods that replace one event conflict
  (`event_clash`) unless the later requires the earlier and names it in `supersedes`. `aliases: {items: {seal: 14002}}` names numbers of the mod's own ranges for
  `mod.item("seal")`, `mod.qbit`, `mod.npc` and `mod.ref`. Observers (`mod.on`): `map_enter` (its payload's
  `cause` is `new_game`, `travel` or `load`, feature `observers: 2`), `map_leave`, `monster_killed`,
  `dialogue_topic` and `time_of_day`. Typed questions `evt.AskQuestion` (feature `questions: 1`) and player bits
  (`PlayerBit`, `IsPlayerBitSet`, `SetPlayerBit`, `ClearPlayerBit`, feature `player_bits: 1`) are in the contract;
  a mod sets and clears only bits of its `idRanges player_bits` (20000-65535, above every shipped bit) or a
  required mod's, and the preflight and `oymap mod check` refuse a literal write of any other. Followers (feature
  `followers: 1`): `evt.AddFollower(npc)` (`JoinFollowerNpc`) makes an NPC of the mod's `npcs` range or a required
  mod's follow the acting party (a co-op player's own) with no profession or fee, and returns false with nothing
  changed when the party has four followers, its world has none or another party has the NPC;
  `evt.HasFollower` and `evt.RemoveFollower` ask and send away. Global scripts' observers run before the map's, each in
  enabled order, on events 64900-64999. `tr()` and the mod's message texts and event titles translate through
  the mod's own catalogue. Details: [the mod Lua API](plans/MOD_LUA_API.md#as-built-api-10-package-r-2026-12-20).
  [Stock Lua calls](modding/LUA.md#stock-event-functions-in-a-mod) are available at revision 1 of
  `npc_dialogue` (owned NPCs and topic slots), `map_timers` (map load, registration and timer controls),
  `map_objects` (actor and chest flags on maps this mod adds) and `summons` (spawn by monster ID).
  Revision 2 of `map_objects` adds `evt.DamageMonstersInBox` for traps on the mod's own maps, revision 3 an actor's
  position and hostility. Revision 4 (`api` 1.2) reads and sets an actor's hit points and revives it, `npc_dialogue` 2 takes a topic's title
  from its predicate, `party` 3 is `evt.QuestGold`, `combat` 2 gives a hit the target's hit points and `observers` 4
  the map's file name as `map`. `party` 1 adds spell, ruleset, face and quest feedback calls, and `behaviors` 1 the
  mod's own [actor behaviours](modding/MONSTERS.md#behaviours-the-mods-own-actor-scripts).
  Not built: an `item_picked` observer. `lua_api: {version: "1.0", features: {observers: 1}}` in `mod.yml` names
  the mod Lua API its scripts need (`version` of `game/events/ModLuaApi.yml`: same major, its minor or a later one;
  each feature at its revision or a later one); a game without it refuses the mod before it goes on. Without
  `lua_api` the mod needs no more than its `api`. The preflight also builds the programs as play builds them, every
  mod's scripts together (`checkContentModPrograms`): the global program with the mods' topics and hand-ins, and each
  map a mod adds to or scripts. A script that loads alone but not beside the others (two mods registering one event,
  a script registering its own mod's topic again) refuses the selection instead of being left out in play.
- **Additions to a shipped map** (`maps: [{world, file, kind: overlay, operations: maps/<stem>.yml}]`): a list of
  named additions (`game/content/ContentModMapAdditions.h` has the grammar): `decoration` (a decoration by internal
  name; a brazier or a torch is a light), `entrance` (a decoration with a `hint` and `to: {map, at, facing}` or `to:
  {house}`), `actor` (a monster by its `monster_data.txt` picture, hostile as the monster is), `chest` (a decoration
  as its look, `items: [numbers]`, `level` 1-6 with `random_slots` for random items rolled when it is first opened,
  `trapped`, a `hint`, "Chest" by default), `item` (`item: <number>`, lying on the ground until taken) and `spawn`
  (`monster` a picture or a family, `Goblin` for Goblin A, B and C, each monster's tier fixed by the mod, the
  addition and its index; `count` 1-16 round `at` at `radius`, default 256). The maps of the game, outdoor or indoor,
  or of a mod the adding mod requires. `at: [x, y]` on an outdoor map stands on the ground (terrain, or a floor at
  the terrain's height) when the map loads; an indoor addition gives `[x, y, z]`, and each point (each of a spawn's)
  must lie in a sector of the map (`MapAssetLoader::findContentModAdditionSector`). The loader checks every name,
  item, monster (a mod's from the mod or one it requires), point and destination before play (`bindContentModMaps`:
  an outdoor point within the terrain, an indoor one in a sector, an entrance to a map the registry holds and, on an
  indoor map, to a point in a sector; `checkContentMapActors`; `checkContentMapItems`: an item of the game, the mod
  or a mod it requires, and a ground item the object table draws; all in the preflight too) and gives the entrances,
  chests and kill hooks map events from 62000 to 64899 in the order of the mods and their additions; the map's script
  gets their handlers appended (`contentModMapAdditionsLua`, which stops with the mod's name if the map already has
  that event; a hint reads `_ModText(mod, "map_addition:<map stem>/<id>.hint", hint)`). The map's scene gets the
  entities, actors, chests (loot containers after the map's own chests, `MapAssetInfo::contentModFirstChest`, which
  the chest handlers' `evt.OpenChest` numbers follow) and ground items (taken once, by the key `mod:<mod>/<id>`)
  after every shipped overlay, so the map's own numbers do not move; its layout identity includes them, which
  can change the event and actor bindings of other mods. Raise the local revision for incompatible changes.
  A mod has one `maps` entry per file name, so
  all it adds to a map is in one operations file. `facing` is in degrees and takes negative ones (-90 is 270): a
  decoration, chest or entrance keeps it as the map's own decorations keep theirs, an actor turns to it. Additions
  are records of the map's scene file: a mod's new map without `<stem>.scene.yml` takes none, and a mod that adds to
  one is refused at preflight. A map no mod adds to loads as without mods. `on_killed:
  {set_qbits, clear_qbits}` on an actor or a spawn is a kill hook on an actor group of 30000-32767
  (`numberContentModMapAdditions`) that every placed actor of the addition carries; a spawn's acts when the party
  kills its last monster. The handlers are also written on a mod's own map that a requiring mod adds to
  (`composeMapLuaSource`). The preflight refuses a map whose own script already has an event the mods are given
  there, by mod and map (`checkContentMapEvents`), instead of the map failing to load in play. `ambient_sound`
  (package MA) places a sound: `sound` by name (the game's clip, `audio/<name>.wav`, or a mod sound of the adding mod
  or one it requires, `contentModAmbientSoundProblem`), `radius` 64-16384, optional `inner_radius`, `volume`,
  `loop`, `wait: [min, max]`, `day_only` or `night_only`; it is appended to the scene's `ambient_sounds` with keys
  from 70000 up (`appendContentModAdditionRecords`). Sounds are no part of a map's saved-state identity
  ([saved map states](SAVED_MAP_STATE_IDENTITY.md)), so this addition never resets a save's map.
- **Quest and dialogue tables** (step 5): `quests` (journal lines), `items`, `houses`, `npcs`, `npc_topics` and
  `npc_texts` append records under fixed numbers inside the mod's `idRanges`; `npcs` attach puts a mod's topic into
  a free topic place of any NPC. Each reader composes them at its own table (`GameDataLoader::applyContentModTables`
  in the typed loaders). The preflight of any of these tables loads the whole common data, because vendor stock,
  routes and hand-ins are checked against other tables. A topic's click runs the global event of its number; for
  each topic a mod adds, `contentModTopicsLua` (`game/content/ContentModHandIns.cpp`) appends that event to the
  global script: it says the topic's answer, or runs its hand-in. It stops with the mod's name if the event exists.
- **Hand-ins** (`hand_ins`, one record per topic, no table of the game): `requires_qbits`, `forbids_qbits`,
  `consume_item` and `consume_count`, `reward_item`, `reward_gold`, `reward_experience`, `set_qbits`, `clear_qbits`,
  `text`, `not_ready_text`, `show` (`always`, `quest_state`: offered while the QBits allow it, `eligible`: also
  needs the item) and `recruit` (an adventurer who joins: "Player characters" below). The topic must be one the mod
  adds, with text 0; items must exist and be the game's, the mod's or a required mod's; the QBits it sets or clears
  lie in its own `qbits` range
  (`loadContentModHandIns`). At play `evt._ContentHandIn` checks everything first, then takes the items, gives the
  item (to the hand when the dialogue closes, or the waiting list when the hand is full),
  the gold to the party, the experience to each member and changes the QBits; a failure changes nothing. The items
  are counted and taken by one plan (`Party::planItemTake`, `applyItemTake`): the one on the cursor, the members'
  bags, the shared pouches once, then what they wear; never an item that still waits for room or that an event is
  giving. The reward comes only once the item is taken; a hand-in that went through says so on the status line ("<item>
  handed in", or "Quest updated") with the quest sound. A hand-in that clears QBits also writes its quest marker
  metadata (`questHandIns`, [Quest markers](QUEST_MARKERS.md)) from the same record, so the `?` shows where its topic
  is offered and turns gold when its check would pass. The journal map draws a house's `?` on a door only when the
  map's script declares that door's house (an `enter_house` context action in its `SetMapMetadata`); Map Studio's
  outdoor build writes one for every door or sign with `house:`. Every message of the generated Lua goes through
  `_ModText(mod, context, english)`, which the mod's own catalogue translates when the event runs (Translations,
  below).
- **Translations** (`engine/ModTextCatalogs.{h,cpp}`, `Engine::localizeOwned`, `localizeRecord`). A mod translates
  its texts in `languages/<language>/text/mod.po` in its folder (the game's language ids; the game must have that
  language). The catalogue's `msgctxt` is the text's context: `<kind>:<number>.<field>` for a displayed field of its
  tables (`item:14002.name`, `item:14002.unidentified_name`, `item:14002.description`, `npc:7001.name`,
  `npc:7001.title`, `npc_topic:61001.title`, `npc_text:61001.text`, `house:2001.name`, `house:2001.proprietor_name`,
  `house:2001.proprietor_title`, `qbit:140001.text`, `hand_in:61003.text`, `hand_in:61003.not_ready_text`,
  `transport_location:900.name`, `placed_name:162.name`), `map:<stem>.name` for a map's name
  (`map:bloodmoonisle.name`), `map_addition:<map stem>/<id>.hint` for an entrance's hint, and the literal context of a
  `_ModText` call; an entry without `msgctxt` covers that English wherever the same mod shows it. The kind is the
  table's (`ContentModTableDescriptor::textKind`) and the context is the one `ContentModFieldOrigin::textContext`
  records and `oymap mod pot` writes. When the tables are bound (`GameDataRepository::bind`), every displayed field a
  mod appended or patched is indexed by its context with the mod that wrote it last, and the catalogues of the mods
  that are on are read for the interface language (again at each language activation). The inventory, item popups,
  dialogue (house, NPC and topic names), the journal's quests, the save list's and journal's map names and the
  generated Lua's messages look a mod's text up in that mod's catalogue alone: its `msgctxt` entry, then its entry
  without one, else the English (`qps` marks it). A mod's entry for a text it did not supply (a game item's name,
  another mod's topic) is never used, and identical English in the game or another mod is translated apart. A
  translation add-on's entries (`translation_for`) go into its target's catalogue and come before the bundled ones;
  two add-ons that translate one key differently are both reported and skipped, so the bundled entry stands. Fuzzy and
  empty entries translate nothing; an entry that loses a placeholder, story or colour code, a plural entry and a key
  a package gives twice are logged with file and line (`Language: mod <file>:<line>: refused, ...`) and left out; a
  file that does not parse is left out whole. The add-ons that are on reach the catalogues through
  `GameDataRepository::setContentModTranslations`, never the loader: they compose nothing and stay out of the save's
  content-mod record and fingerprint. Not yet: placed monster
  names and boat destinations (their display sites no longer know the record).
- **Kill hooks**: `evt.GetHookContext()` of a monster-killed hook has `group`, the actor's group, indoors and
  outdoors, beside `actorIndex`, `monsterId` and `byParty`.
- **Travel** (step 5): `transport_locations` appends destinations (map, days, arrival, weekdays, label), and
  `boat_routes` and `stable_routes` attach one into a free destination place of a boat or stable
  (`engine:boat/<n>`, `engine:stable/<n>`: the route sections of `house_rules.txt`,
  `GameDataLoader::applyContentModRouteSections`). The fare is the boat's own.
- **Every new map's continent** (package DF): each new map of a mod is on a continent (a row of
  `continent_settings`: 1 Jadame, 2 Antagarich, 3 Enroth, 5 Chedian, or a world's own). A party defeated there wakes
  on that continent's death map, and the journal, news and MAW's levels follow it. The continent is the map's
  `bolster_maps` row's; a map without a row, or with continent 0, is on its world's continent: that of the world's
  start map (`world.yml` `start`; MM7's 7out01.odm is on Antagarich). This rule keeps the releases packed before
  2026-12-20 loading with their saves: Bloodmoon Isle 1.0.0 to 1.1.0 have a row for the isle and none for the
  dungeon. `GameDataLoader::checkContentBolsterMaps` resolves it once at load (`m_contentMapWorldContinents`, read by
  `findMergedContinentSettingsForMap` and `MapStatsEntry::mergedContinentId`); such a map gets no bolster row, so
  its monsters are not bolstered, as before. Refused (load, preflight, `oymap mod check`) only when neither gives a
  continent, or the continent has no `continent_settings` row; `oymap mod check` notes a map on its world's
  continent. `oymap mod pack` writes a row for every new map: the project's install row (outdoor maps, or indoor ones
  with `map_stats.bolster`), else a plain one on `map_stats.continent` or the world's continent with bolstering off
  (`bolster_kind: 0`).
- **A new outdoor map's look**: `bolster_maps` appends the row of the mod's own new map (continent, weather), checked
  by `checkContentBolsterMaps`; the terrain material file is `assets/terrain_materials/<stem>.yml` in the mod with its
  weight and shore images beside it (`MapAssetLoader`, when the scene names none). `oymap mod pack` packs the
  project's `bolster_maps` row. Its sky theme comes from the `sky` binding (below).
- **Sky** (`bindings: [{kind: sky, file: rendering/sky.yml}]`): a file in the sky library's own format with
  `version: 1` and only `presets`, `themes` and `maps`, composed after the worlds' sky files in the enabled order
  (`readContentModSkyTexts`, `composeSkyLibraryYaml`). Its `maps` rows are for the mod's own `kind: new` maps only; a
  row for a shipped map or another mod's, a preset, theme or map name that exists already (in any case), `aliases`
  and a texture outside `engine/rendering/sky/` are refused. The game reads and checks the files at start beside the
  selection's preflight: a file that cannot be read, is refused or keeps the library from loading puts the selection
  aside with the reason, naming the mod. The outdoor sky gets the texts from the game (`SkyRenderer` reads no mod).
- **Defeats** (`defeats` in `mod.yml`, API 1.3; `game/content/ContentModDefeats.{h,cpp}`): where a party defeated on the
  mod's own new maps wakes and the movie shown, the first rule for the map whose QBits hold
  ([format](modding/MAPS.md#where-a-defeated-party-wakes)). `GameApplication::partyDefeatModRule` asks after Guardian
  Angel's temple and before `world.yml` `partyDeath`, `deathPoints` and the continent's death maps; in an Arena it asks
  for the map the party came from. A rule that holds also means the defeat is not MM9's game over.
  `contentModDefeatProblems` checks maps and cutscenes for the loader and `oymap mod check`; the loader checks the point.
- **Item flags, item effects and kill credits.** An item's `content_flags` takes only the flags the item code reads
  (`contentModItemContentFlags`: QuestItem, NoRandom, NoShop, NoDrop, EquipWithoutSkill, SkillLearning,
  ExtraProjectileAtGrandmaster, ScatterBlaster), joined by `|`. `item_effects` (append, one row per own item: signed
  stat, resistance and skill bonuses; the profile `<mod>:item_effect/<item>` is the game's) and `kill_credits`
  (append, a mod's own new map: `map`, `group`, `set_qbits`, `clear_qbits`). The loader
  defaults new mod items to `NoRandom`. Positive `random_items` weights opt eligible items into loot in the
  declared worlds unless explicitly marked `NoRandom`. The item keeps its mod as package
  (`ItemDefinition::packageId`, `composeContentModItems`). An `item_effects` row must be for an item the same mod adds
  and gives that item its bonuses. A kill credit's hook goes into the owner's map script with an event after the
  additions' on that map; a group the game gives a requiring mod's added actor there is refused. A mod house whose
  type takes its service from `house_rules.txt` (shops, guilds, training halls, boats, stables; a tavern when its
  `type_index` is not 0) must name a row of that type's section (`checkContentModHouses`).
- **Bindings** (`bindings: [{kind, file}]`, kinds `actor_models`, `actor_sounds`, `relations`, `modifiers`, `shields`,
  `behaviors`, `decoration_models`, `indoor_decoration_models`, `item_models`, `sky`; one file per kind): the files are declared,
  so the private folder serves them. A path inside one is resolved by `resolveContentModAssetPath`: `assets/...` is
  the mod's own file (`@mods/<id>/assets/...`), `engine/...` and `worlds/...` reuse a file of the game, anything else
  is refused. The sky reader takes `sky`, the monster readers take `actor_models`, `actor_sounds`, `relations`,
  `modifiers` and `shields`, the actor behaviour catalogue takes `behaviors`
  (`ActorBehaviorCatalog::addContentMods`; checked by `contentModBehaviorProblems` in the preflight and `oymap mod
  check`), and the decoration models take `decoration_models` and `indoor_decoration_models`
  (below), and the item table takes `item_models` ("Item art" below). `maw_items` and `maw_balance` are MAW's
  ("Rulesets (MAW)" below).
- **Item art** (step 8): a mod's icons are its `assets/icons/<name>.png` (logical size = pixels) and
  `assets/icons_x2/<name>.png` (twice the logical size, as the game's icons; the scale the game prefers wins). The icon
  lookup (`AssetFileSystem::privateModIconPaths`, `ImageAssetPaths.cpp`) finds them by name for every icon user
  (inventory, shops, tooltips, the doll), only for a name no icon of the game has: a mod adds icons and never
  replaces one. A name is `<mod>_...`, and no icon of the game or of another mod has it. A mod item's `picture` names
  an icon of the game, of the mod or of a mod it requires. `bindings: [{kind: item_models, file:
  world_items/items.yml}]` binds the mod's own icons to ground models in the game's format
  (`openyamm.itemModels.v1`: `{icon, model, length, bounds}`, a model `assets/...` of the mod or a game model;
  `tools/item_model_shapes.py --mod <mod folder>` writes `bounds`). A mod item drawn by its own icon with no binding
  lies on the ground as the loot satchel, never the magenta cube of a missing binding; one that names a game icon
  takes that icon's model. All checked when the item table loads, also in the preflight
  (`GameDataLoader::bindContentModItemArt`).
- **Player characters** (step 8, [PCs and paperdolls](modding/PCS_AND_PAPERDOLLS.md#a-pc-in-a-content-mod)):
  `character_data` (`character_data.txt`, append and patch, `engine:character/<n>`) adds a portrait inside the mod's
  `idRanges characters` (the game's are 1-89, 5001-5024, 9001-9059) on an existing `doll_type` (0-5): every doll layer
  is a layer of a game row or an icon of the mod's own, and `face_prefix` is the mod's `<mod>_<name>` whose frames
  `<prefix>01.png` ... `56.png` (118 x 158) are among its icons (frame 01 required; a missing frame shows frame 01,
  `oymap mod check` warns) or a game row's prefix. `roster` (`roster.txt`, append and patch, `engine:roster/<n>`) adds
  an adventurer inside `idRanges roster` (the game's are 1-52, Xeen's 401-499): name, a class of the game, `picture` =
  a portrait's number - 1, level, stats, resistances, `<skill>_mastery` (B, E, M, G) and `<skill>_level`,
  `<school>_spells` (the skills newer than MM8's, such as Runes, Fury, Summoning and Arcane, since API 1.3: optional
  columns after the original's, which `RosterTable` finds by the header of `roster.txt`),
  `item1`-`item10` (game items below 1000), `blurb`, and `unlock_qbit` (a QBit of its own that
  sends it to the Adventurer's Inn). A hand-in's `recruit: <roster number>` (the mod's adventurer or a required
  mod's) brings the adventurer in through the game's own recruit once the hand-in succeeds
  (`EventRuntimeState::pendingRosterRecruit`, taken by `GameplayDialogController`'s `recruitRosterAdventurer`, the
  same as an accepted MM8 join offer): into the party, the offering NPC leaving; with a full party or in Solo to the
  Adventurer's Inn, where the NPC moves too. While the adventurer is with the party or at the inn the hand-in waits
  (`already_recruited`) and says its `not_ready_text`. Checked in play, in the preflight and by `oymap mod check`
  (`contentModCharacterProblems`, the class by `checkContentModCharacters`; masteries and ownership by the
  selection). A save with a mod's adventurer needs the mod,
  as every content mod save.
- **Sounds** (step 8): `sounds` (`sounds.txt`, append, `engine:sound/<n>`) adds `{number, name, positional}` rows: a
  number inside the mod's `idRanges sounds` and from 30000 up (an event script plays a lower number as an engine
  sound), a name `<mod>_...` of lower case letters, digits and underscores that no sound of the game or another mod
  has, `positional` 0 (default) or 3D. Its clip is the mod's `assets/audio/<name>.wav`, which must exist; the game
  has no clip of that name (`contentModSoundProblem`). The game reads them at start (`loadContentModSounds`, also in
  the preflight) into the sound catalog's world scope: `evt.PlaySound(<number>)`, and by name `actor_sounds`
  (`sound: <mod>_roar`) and `evt.PlaySoundName`. Map Studio places them by name in a project's `sounds` when the
  build is given the staged mount (`oymap mod stage`, then `--mount`): [AUDIO.md](modding/AUDIO.md).
- **Music and loading pictures** (package MA, `game/content/ContentModMedia.*`): `music` (mod-only table, append,
  `engine:music/<n>`) adds `{number, name, description}`: a number inside the mod's `idRanges music`, 100000-999999
  (above every track the game ships, so no mod replaces one), a name `<mod>_...` whose file `assets/music/<name>.mp3`
  the mod holds. An `.mp3` is a mod file type only directly in `assets/music/`, at most 24 MiB
  (`engine/ModFileRules.h`, `Engine::modFileSizeLimit`, also at install); `MusicStream` reads a mod track with FFmpeg's MP3 demuxer and decoder only
  (`MusicContainer::Mp3`) and checks every frame's layout and rate before it resamples (fuzz target
  `openyamm_fuzz_music`). A map's `map_stats` `music_track` of 100000 up must be a track of a music table, on a new
  map of the track's mod or of a mod that requires it (`contentModMapMusicProblem`); `GameAudioSystem` plays it from
  `@mods/<id>/assets/music/<name>.mp3` (`musicTrackVirtualPath`). `loading_pictures` (mod-only, append, row-keyed)
  adds `{map, picture, description}`: the map one of the mod's own new maps, the picture a mod icon
  (`assets/icons_x2/<picture>.png` or its cooked `.oytex`) named `<mod>_...` that no game or other mod icon has, at
  most 8 a map (`contentModPictureProblem`). `GameApplication::loadingPagesForMap` shows them in place of the
  continent's pages (`GameDataLoader::contentModLoadingPictures`, which a continent mod's pages can reuse);
  `tools/cook_mod.py` cooks them as the game's pages. Both are checked at start, in the preflight and by `oymap mod
  check`. Scenario keys `assert: {music_file}` and `{loading_pictures}`.
- **Decorations** (step 8): `decorations` (`decoration_data.txt`, append, `engine:decoration/<n>`) adds `{number,
  name, hint, radius, height, light_radius, light_red, light_green, light_blue, sound, flags, sprite}` rows: a
  number inside the mod's `idRanges decorations` and past the engine table's last row (a map entity places it as
  `decoration_list_id` = number - 1, or by its name), a name `<mod>_...` no decoration has, flags 0 or words from
  `MoveThrough, DontDraw, FlickerSlow, FlickerAverage, FlickerFast, Marker, SlowLoop, EmitFire, EmitSmoke,
  SoundOnDawn, SoundOnDusk`, and a sprite of its own inside the mod's `idRanges sprites` from 30000 up (the game's
  sprites end below), which the game gives a one-frame `pending` placeholder: the model is found through it
  (`contentModDecorationProblem`). The rows compose after the world's and the ruleset's in
  `GameDataLoader::ensureDecorationRows`, the rows map loads, the gameplay registry and map additions read. The
  model bindings are the fixed files `models/decorations.yml` (`decoration_models`, outdoor maps) and
  `models/indoor_decorations.yml` (`indoor_decoration_models`, dungeons) in the engine manifests' format, read after
  the game's (`DecorationModelManifest`): each entry binds a decoration the mod adds, models as `assets/...` or a game
  model; the preflight loads each model. A mod decoration is placed on the mod's own maps and by map additions of
  the mod or a mod that requires it. `collision: mesh` in an outdoor binding (package DM) makes the decoration solid
  by its model's own collision mesh instead of its cylinder: nodes named `collision_*` in the source GLB, which
  `install_model.py --mod` cooks into the model's `openyamm_collision` asset extra. On outdoor maps the placed mesh
  joins the BModel faces of party and monster movement, floor support, the path planner and missiles (walls block,
  floors up to about 45 degrees carry; a decoration hidden by its decor var drops its faces, also after a save and a
  load), MM9's baked-navigation maps included; indoors it stays a cylinder. At most 512 polygons per model and 8192
  per map; the preflight and `oymap mod check` refuse a binding without a mesh, past a cap, with a degenerate
  polygon, with `mount: wall` or `swing`, or in `indoor_decoration_models`
  ([Walkable decorations](modding/TEXTURES_AND_PROPS.md#walkable-decorations-collision-meshes)).
- **Monsters** (step 8): `monster_stats` (`monster_data.txt`: name, picture, level, hp, attacks, spells,
  resistances, ...) and `monster_descriptors` (`monster_descriptors.txt`: internal name, size, sounds, the eight
  billboard sprites, which name the game's sprites of a donor monster: they size the model and draw it when models are
  off) append rows under one number each, inside the mod's `idRanges monsters`. `fly`, `move` and `ai_type` take
  only the words the monster table reads. `GameDataLoader::checkContentModMonsters` (in play and in the preflight)
  refuses a number with one of its two rows only or both from different mods, a picture that is not the descriptor's
  internal name, a family that is not three numbers from one past a multiple of three named `<Family> A`, `B` and
  `C` by one mod, a missile that is no token of `monster_projectiles.txt` and a monster no model of the mod draws.
  `monster_drops` (`monster_death_drops.txt`, keyed `engine:monster_drop/<monster>/<item>`, so one monster has
  several drops) names a monster of the game, of the mod or of a mod it requires, and an item that exists and is the
  game's, the mod's or a required mod's; at death each drop rolls its `chance`. An encounter of a mod's `map_stats`
  row or patch names a family whose A, B and C exist. The mod's `actor_models` file (the `actors.yml` format) binds
  only descriptors the mod adds, never one another file binds, gives its `scale` (no `scale_reference`) and names
  its model and attachments as `assets/...` (its own, cooked by `install_model.py --mod`) or a game model; its
  `actor_sounds` file joins those bindings (`ActorModelManifest::ModBindings`). The preflight loads each model with
  its textures and checks its skins and named clips (`ActorModelManifest::checkBindingFiles`); a map's load builds the
  whole binding. `relations`, `modifiers` and `shields` are the worlds' files (`openyamm.monsterRelations.v1`, ...),
  read over the mod's monsters range, which they need.
- The `mods` console command lists content mods with their requirements, waiting add-ons and why a selection was put
  aside.
- **The Mods page** (title menu, Mods; `game/ui/screens/ModsScreen.cpp`, `ui/menu/mods.yml`). Its Installed tab lists
  every mod folder of `mods/` (format 1 and 2) and every ZIP put into `mods/`: the mods that are on in the enabled
  order, then the others by name. It turns mods on and off, moves them (arrows; on touch screens Move up and Move down
  in the details), installs a ZIP from the folder or a file dialog, updates from a newer ZIP of an installed mod,
  removes a mod to `mods/.previous/` and rolls back, all through the installer and the enabled-list functions. A
  change counts from the next start (`ModsFolderState`: the enabled list, the versions, and a stamp of the files of
  each mod that is on, so an update to the same version or a rollback counts too): the page says "Restart required"
  and offers Restart now; back at the title menu the Mods row is marked, and Continue, New Game, Load Game and
  Multiplayer ask to restart first. That check compares each mounted gameplay mod by the fingerprint saves record,
  taken of its folder again (about 200 ms for the 53 MB example), so an edit of the same size under kept file times
  counts and a translation catalogue does not; the menu's mark compares the stamps alone. Every install of a ZIP (the
  file dialog, a ZIP in `mods/`, Update, Browse; the console prints it) asks one question first
  (`modInstallQuestion`) when there is something to say: a downgrade or the same version again always, an update when
  saves were made with the installed version, what else the release needs, and the state the mod is in afterwards. A
  fresh install of an id that `enabled.yml` lists already says it is on from the next start. After an install the
  page says the state the mod keeps: a new mod is off unless the list names it, an update stays on or off as it was.
  While a game is played, the console's `mods install`, `mods restore` and `mods registry install` refuse to replace
  a mod that is on (save, go to the main menu, do it there): its files are read again as the party travels. An install, rollback or removal the game was closed in the middle of is told
  once when the page opens. A refusal is shown
  as the player's sentence from its code (`ContentModRefusal::code` and `args`, `ContentModProblemCode`, through
  `tr()` in `game/ui/ModsPageText.cpp`). The log keeps the English `reason`. Load Adventure lists each save's mods
  and offers **Review mods** for blocked saves. **Find originals** checks the archive and registry (below,
  "Releases older saves need"). Before an update or removal, the confirmation lists saves made with the
  installed version. A button at the header's right (under "No mods yet"
  when the folder is empty) opens the registry's website, https://mods.jasicek.net/; where the browser does not open,
  it shows the address.
- **Browse** (the Mods page's second tab; `game/mods/ModRegistry*.cpp`, design and rules in
  [the mod registry](plans/MOD_REGISTRY.md), "As built"). Nothing is fetched until the player presses Check for mods
  (or Refresh); the signed `index.json` is verified with the registry's key (slot 3) and kept with `comments.json`
  and the pictures in `mods/.registry/`, which the catalogue skips like every dot folder. Cards show the preview,
  name, author, summary, likes, downloads, "Example" and whether the newest release fits this game; a card opens to
  its pictures, description, bullet points, versions and newest comments. Install downloads the release (https,
  allowed hosts only, size and SHA-256 from the signed index checked before the installer runs) and installs it
  through the same installer: **a new mod stays off** until it is turned on under Installed, an update keeps its
  state. Before the download the details and the Install dialog list what the resulting selection lacks
  (`previewModRegistryInstall`): a required mod that is not installed or is installed outside the release's range
  (`requires` `{mod, version, below}` in the index), and an installed mod whose own range would not take this
  version; the player installs those, nothing is installed along. The preview counts only the mods that are on: a
  required mod installed but off is "installed but off: turn it on as well" (or its version, when that is outside
  the range). A release whose `lua_api` (in the index since RX2: null or `{version, features}`) this game's mod Lua
  API lacks is judged as activation judges it (`contentModLuaApiProblem`) and never offered. For modders: the card's text
  and pictures come from the mod's `listing.yml` through the registry's CI, and the api range in `mod.yml` decides
  the badge (same minor fits, an older minor is "Untested" and installs, a newer one does not). The console's
  `mods registry check | list | install <id> [version]` does the same without the page;
  `mods registry fixture <folder> <key>` is for tests only.
- **Listing** (`listing.yml` beside `mod.yml`, optional; schema `openyamm-studio/schema/listing.schema.json`, reader
  `game/content/ContentModListing.cpp`): `summary` (one line, 10-120 characters), `description` (paragraphs), `tags`
  from the schema's list, `preview` and `gallery` pictures under `listing/`, `adds` (one line each), `links.source`
  (https) and `example: true` for an example mod, which the page marks "Example". Keys the reader does not know are
  left out, so a listing for a newer game still shows; a listing that breaks a rule is left out with the reason in
  the log, and the mod is listed without it.
- **Installing** (`game/content/ContentModInstaller.{h,cpp}`, in `openyamm_core`: the one installer of
  `oymap mod install --layout named`, the Mods page and its Browse tab). Input: a mod folder or a ZIP with
  exactly one root `mod.yml`, at the top or under its one folder (`__MACOSX/` and `.DS_Store` are ignored). Refused
  before anything is written: absolute paths, `..`, backslashes and drives, two names that differ only in case,
  links and special files, a type outside `ContentModFileExtensions` (yml, lua, blv, odm, lighting, lamps,
  landshade, nav, render, po, png, wav, glb, oytex, txt, md), more than 16384 files, a file over 256 MiB (an MP3
  over 24 MiB), 4 GiB in all, ZIP64, encrypted or multi-disk archives. Then the files go to `mods/.staging/<id>-<n>/`, the game's reader
  (`readContentModFolder`) checks a format 2 mod there, every file its manifest declares (tables, map operations,
  new maps, scripts, bindings: what the game mounts) included, and renames publish it under a journal
  (`mods/.staging/<id>.publish`): the older `mods/.previous/<id>` out, `mods/<id>` to `mods/.previous/<id>`, the
  staged folder to `mods/<id>`. `enabled.yml` is never written: a new mod stays off, an update keeps its state.
  `rollbackContentMod` (`oymap mod install --rollback <id>`) swaps the previous version back, and a removal moves the
  mod to `.previous`, each under a journal too. A failed install leaves the installed folder and `enabled.yml` as they
  were. An interrupted one (the process ended between two renames) is put right at the game's next start, and by the
  next install, rollback or removal of that mod (`recoverContentModPublications`): an install not yet in place is
  undone (the installed folder back, the kept version back), one in place is finished; a rollback is undone before the
  earlier folder moved in and finished after; the enabled order never changes. A folder that cannot be moved back is
  named in the error and the log, the journal stays, and installs of that mod are refused until it is put right. The
  catalogue skips every dot folder (`.staging`, `.previous`). `oymap mod enable|disable <id> --mods <folder> --layout named` edits
  `enabled.yml` (`setNamedModEnabled`); the merged layout refuses a format 2 mod before copying anything.
- **Releases older saves need** (`game/content/ContentModArchive.{h,cpp}`; the installer's `.archive` half in
  `ContentModInstaller`). A save loads only with its exact releases, so the game keeps every release a save still
  names: when an install, a removal or a restore pushes the older folder out of `.previous/<id>`, it goes to
  `mods/.archive/<id>/<version>-<first 16 hex digits of the save fingerprint>/` if a save in `saves/` (slots,
  quicksaves, autosaves) names that version and fingerprint, and is deleted otherwise (`contentModArchiveHooks`; the
  move is journaled like the others and finished or undone by `recoverContentModPublications`). At each start, when
  the archive holds anything, releases no save names are pruned. A scan of the saves that does not finish (no saves
  folder, a folder that does not list, a file whose type cannot be told, a save that does not read:
  `SaveContentModsScan::complete`) prunes nothing and keeps every release that leaves `.previous`; a release a save
  may need whose fingerprint cannot be taken stops the install, removal or restore before anything moves. An archived
  folder is trusted by its files, not its name: the plan, the restore and a second copy under the same name all take
  its full fingerprint again (a copy whose files differ is replaced by the good one).
  The saves are read by `loadSaveContentModsFromPath`: the header only for saves before version 236, the summary
  without its 500 KB picture for current ones (100 saves: see "As built" in the implementation plan). A folder's
  fingerprint is taken from the folder as the game would serve it (`contentModFolderFingerprint`, the same digest
  as the mounted mod's), only for a release whose version a save names. On the title menu's Load screen a greyed save
  offers **Restore mods**: the plan (`planContentModRestore`) takes each of the save's releases from `mods/<id>`,
  `.previous` (a rollback), the archive or, kept nowhere, the mod registry by exact version (only when the player
  presses Download and restore; the download's SHA-256 is checked against the signed index and the installed folder's
  fingerprint against the save before anything is published), switches off the gameplay mods the save lacks and
  writes `enabled.yml` in the save's order (other entries stay where they are); then Restart now. Every release it
  replaces stays in `.previous` and, while a save names it, in the archive, so the set that was on is restored the
  same way from one of its saves. A restore of several mods gets every release ready first (downloads staged and
  checked) and publishes nothing until all are; then it publishes them one by one under a set journal
  (`mods/.staging/restore.set`: the enabled list before and after, each release), and a failure, a Cancel or an ended
  process ends with the whole old selection or the whole new one (`recoverContentModRestore` at the next start). The
  Load screen's Cancel holds for the whole restore, the registry's list included, and leaving the screen or quitting
  cancels it and waits for its worker. A removal journals the enabled list before it changes anything. Studio's
  `oymap mod install` keeps no archive (it passes no hooks). Console: `mods install <folder or zip>`, `mods archive`,
  `mods restore <save> [download]`. Saves still need the exact releases: no migration between versions.
- **Studio tools** (`openyamm-studio/core/Mods.cpp`). `oymap mod pack --format 2` writes only the files a pack owns:
  maps with their scripts and companions, an outdoor map's terrain material file and images
  (`assets/terrain_materials/`, from its install or `--mount`), `tables/maps.yml`, `tables/bolster_maps.yml` and the
  outdoor maps' sky themes (`rendering/sky.yml`, `version: 1` and `maps`). Each of those files starts with a line
  holding `(oymap mod pack`; one without it was written by hand and is never overwritten without `--replace` (the
  pack is refused first). `mod.yml` is written only when the folder has none, with the tables, maps and the
  `{kind: sky, file: rendering/sky.yml}` binding; a hand-written one is kept and what it fails to declare is named.
  `--builds <folder>` keeps each project's build in `<folder>/<project id>/`; `--build --mount <folder>` builds the
  projects in order, each installed into the mount for the next one's arrivals. `oymap mod check <mod> --assets
  <root> [--mods <folder>] [--json] [--scenario <file>]` runs the structural checks with the game's functions (files,
  reader, API, tables, selection against the root's worlds, rulesets and layers, composition on the root's tables,
  hand-ins, map additions, catalogues) and reports contributions, owned numbers, maps, conflicts with the other
  content mods of `--mods` and undeclared files; `--scenario` writes the headless game check
  (`tests/scenarios/mods/check_template.yml`). `oymap mod stage <mod> --assets <root> --mount <dir>` composes the
  mod's tables into a mount's engine tables. Pass the mount to the map build. Indoor and outdoor projects can
  use the mod's monsters in placements and relations. Outdoor ground items and decoration changes also read
  the staged tables. `oymap mod pot` writes its
  translation template with the game's contexts, `map_addition:<map stem>/<id>.hint` for entrance hints, and the
  literal texts of `_ModText(owner, context, text)` and `tr(text)` in its Lua, found by lexing it;
  `tools/l10n.py extract|update|report|check --mod <folder> [--workspace <dir>]` wraps it and merges into
  `languages/<language>/text/mod.po`.

Tests: `tests/NamedModsTests.cpp` (envelope, composition, catalogue, loader), `tests/ContentModSelectionTests.cpp`
(selection, collision audit, references, numbers, the MAW preflight), the private-folder case in
`tests/AssetFileSystemTests.cpp`, `openyamm-studio/tests/ContentModTests.cpp` (schema and shared reader), the
save record and fingerprints in `tests/ContentModSelectionTests.cpp`, the map rows, additions and their handlers
in the same file, and the scenarios `tests/scenarios/mods/content_mod_maw_failure.yml` (a MAW save refused while a
mod that fails under MAW is on, the game in progress kept, twice and across a world switch) and
`tests/scenarios/mods/content_map_additions.yml` (two mods' entrances on Evenmorn Island travel, a goblin stands
once, after saves, loads and second visits). Chests, ground items, spawns, the ground's height, indoor maps and
destinations, and item art: `tests/ContentModMapAdditionTests.cpp` and
`tests/scenarios/mods/content_map_operations.yml` (a chest looted, an item picked up and a spawn killed on Evenmorn
Island and in the Temple of the Moon). The step 5 tables: the cases "content mod quest tables" and "content
mod hand-ins" in `tests/ContentModSelectionTests.cpp`, the hand-in transaction, its markers and the kill hook's group
in `tests/ContentModHandInTests.cpp`, and `tests/scenarios/mods/bloodmoon_isle.yml` (the example mod from Evenmorn's
boat to the hand-in's reward, across a save and a load, Vela's quest marker on the isle's map door, the reward
waiting while the hand is full, the mod's ghouls and named Revenant, its script's observer, Ysolde recruited). A mod's sky: the two content mod cases in `tests/SkyStateTests.cpp`. The format's limits, flags, new
tables, additions grammar, bindings and asset paths: `tests/ContentModFormatTests.cpp`. Monsters:
`tests/ContentModMonsterTests.cpp` and `tests/scenarios/mods/content_monster.yml` (a mod's monster with the mod's own
model on its own map, killed, drops the mod's item). MAW: `tests/ContentModMawTests.cpp` and
`tests/scenarios/mods/content_maw.yml`.

## Rulesets (MAW)

MAW keeps data of its own per item (a base: rung, dice, hands, armour; or an artifact's budget) and per map (a level
band). A content mod's items, new maps and monsters get it from two optional bindings, or from derived defaults
(`game/content/ContentModMaw.{h,cpp}`, in `openyamm_core`; modder's page [RULESETS_MAW.md](modding/RULESETS_MAW.md),
every hook in [MAW_MOD_AUDIT.md](plans/modding_finish/MAW_MOD_AUDIT.md)).

- **Files.** `{kind: maw_items, file: rulesets/maw/items.yml}`, a world's `item_bases.yml` format (`bases`,
  `artifacts` with `drop: 0`), read by `MawItemData::loadWorldBases`, only for the mod's own items (package = mod).
  `{kind: maw_balance, file: rulesets/maw/balance.yml}`, a world's `balance.yml` format read by
  `MawMapLevels::loadWorldBalance`: `maps` (the mod's new maps, each with its `band`, and `excluded_affixes` for the
  affixes its bosses never have), `bosses` and
  `madness_map_level_exclusions` (the mod's own monsters); `band_overrides`, `implants` and the top-level `density`
  and `completion_exclude` are refused.
- **Derived.** A plain weapon, armour piece or jewel without an entry borrows the base of the nearest MM6-MM8 item of
  its equip stat and skill (weapons by Standard average damage, armour by mod1 + mod2, jewellery by value); other
  items play their Standard row. An item of material `artifact` or `relic` becomes a MAW artifact: weapon (rung 6,
  its dice count, two-handed for Weapon2), armour (printed and reference AC = mod1 + mod2) or flat, MAW's slot
  multiplier, and a budget of 3 units split over its item_effects bonuses in proportion (a skill point weighs 4 stat
  points; a relic's drawbacks become negative shares). Spirit resistance, or drawbacks without a bonus, are refused.
  A new map without a band takes the lowest band (and Beyond Madness level) of the maps leading to it: map additions'
  entrances, boat and stable routes, house exits, its mod's map scripts' `MoveToMap`, and the `MoveToMap` of the
  mod's `scripts:`: a script bound to a map leads from that map, a global one from the map of each house where an
  NPC offering one of the mod's own topics stands; without one, the world's start map's, with a warning. Monsters follow the band as the game's do. The Emerald of Power never upgrades into a
  NoRandom item.
- **When.** `GameDataLoader::applyContentModMaw` after the runtime tables of a MAW load; `checkContentModMaw` in the
  preflight under any ruleset, so a mod MAW refuses is named before a switch to it ("(under MAW)").
  `contentModMawReport` keeps each item's and map's origin; the console's `ruleset mod <item id> [power] | <map>` and
  `oymap mod check`'s `MAW:` lines print it.
