# Continents from content mods (design study, 2026-12-20)

The user's idea: a content mod provides a whole continent. New Game can start on it, Town Portal has a page for it,
the dimensional travel pedestal can reach it, and an emblem marks it on every screen. This study lists what a
continent is in the engine today, proposes the mod format and the three screens, and cuts the work into packages.
Nothing in code or in other plans changed.

- Mockups (live, every state, captures): `level_generation/ui/mod_continents_20261220/viewer.html`, also as the
  artifact <https://claude.ai/artifact/SFtBXCSof3a2s4GHsKvFQY>. `check_mockups.mjs` there checks and recaptures
  every state; `prepare_assets.py` copies the game's art and paints the stand-ins.
- Inputs: [HANDOFF.md](HANDOFF.md), [FINISH_PLAN.md](FINISH_PLAN.md), [NAMED_MODS.md](../../NAMED_MODS.md),
  [CONTENT_MODS.md](../CONTENT_MODS.md), [the modding root](../../modding/README.md),
  [UI design baseline](../../agents/UI_DESIGN_BASELINE.md), AGENTS.md "Flat Base, World, And Mod Content".

## Verdict on the first direction

The first direction holds, with six changes:

1. **A mod continent lies on a host world.** Its maps keep `world: mm6|mm7|mm8|xeen` (mm9 accepted by the format, refused by `oymap mod check` until Map Studio has its MM9 profile, stage S6; `map_stats` world
   column) and the continent inherits that world's rules: terrain tile sets, Fly and open-air maps, movement, death
   fallbacks, MAW support, statistics. A mod that is its own world would need most `world.yml` keys opened to mods;
   that is a different, later feature (planet mods, see Web of Worlds below).
2. **The block lives in a binding file, not in `mod.yml` itself.** `mod.yml` stays the envelope it is (ids, tables,
   bindings). `bindings: [{kind: continents, file: continents.yml}]`, like `sky` and `actor_models`, and each
   sub-block of an entry reuses a world contribution format (`continent_settings`, `new_game_continents`,
   `town_portal_switch`, `dimension_doors`) with names instead of TSV columns.
3. **Continent ids:** worlds keep 1 to 99, mod continents take 100 and up from the mod's `idRanges.continents`
   (the domain is already accepted, `game/content/ContentModManifest.cpp:49`, and read by nothing).
4. **New Game: a strip under the cards, not a sixth card.** A sixth card shrinks every card to 0.70 of the template
   (0.80 today with Xeen); the strip keeps today's size, names the continents and scales to any number.
5. **Town Portal: the button is also the page indicator.** On a mod continent's page it shows that continent's emblem
   and name, selected; a party standing on a mod continent opens on that page (its home page), like a shipped tab.
6. **The pedestal list is opt-in per continent** (a `pedestal:` block), and it never takes one of the five portals.

## 1. Inventory: what a continent is today

"Today" is the tree at `ae444a867e` plus the uncommitted modding work. "Mod" means a format 2 content mod.

| Per-continent thing | How a shipped world provides it | A mod today | Missing |
|---|---|---|---|
| Identity (id, name) | `continent_settings.txt` row: engine ids 1 Jadame, 2 Antagarich, 3 Enroth, 4 Between time, 5 Chedian; Xeen 6, 7 and Hesper 8 through `world.yml` `tableContributions` + `idRanges.continents`. Composed by `loadComposedKeyedTable` (`game/data/GameDataLoader.cpp:6565`), which already calls `applyContentModTables` | No descriptor for `continent_settings` (catalogue list `ContentModTableCatalog.cpp:1308`); `idRanges.continents` accepted, unused | The `continents` binding, composed into this table |
| A map's continent | `bolster_maps` column 2 (`game/tables/MapStats.cpp:747`), default 1 (`MapStats.h:99`) | Yes: `bolster_maps` descriptor (`ContentModTableCatalog.cpp:673`), but `continent` is limited to 0..100 (`:676`) | Raise the limit; allow only the mod's own continents or a shipped one |
| New game card and start | `new_game_continents` (YAML: classes, races, card title, subtitle, caption, picture), `appendWorldNewGameContinents` (`GameDataLoader.cpp:6158`); the start is the continent's death map 1 (`resolveContinentStartDestination`, `game/app/GameApplication.cpp:17859`); cards laid out in `NewGameScreen.cpp:2744` | No | `new_game:` block; the strip and list (UI) |
| Hirelings and classes per continent | Card classes: `continentBaseClassIds` (`game/gameplay/MercenaryRecruitmentRuntime.cpp:97`); MAW's `mercenaryClassKinds` switch (`game/rules/maw/MawClassRules.cpp:1354`) | No (no card) | From the `new_game:` block; MAW falls back to the host world's continent |
| Death and respawn, skies, loading pictures, death movie, saturation, softness, reputation flags, NPC followers, profession news | `continent_settings` columns; read in `EventDialogContent.cpp:259-296`, `GameplayDialogController.cpp:2044` | No | `settings:` block. Loading pictures: `worldLoadingPages` (`game/content/ContentManifest.cpp:1398`) only takes continents inside the world's own range (`:1416-1422`), so a mod continent falls back to the host world's pictures until it accepts the mod's |
| Town Portal pages | `town_portal_switch` "@" group rows (picture, topic, label, continent) + town rows (map, position, facing, icon, rect, QBit); a world's groups must be new and in its continent range (`GameDataLoader.cpp:6276-6380`). Pages and home page: `GameplayUiRuntime::ensureTownPortalDestinationsLoaded` (`game/ui/GameplayUiRuntime.cpp:607`); drawn at `GameplayPartyOverlayRenderer.cpp:5352`; unlock by QBit (`isUtilityTownPortalDestinationUnlocked`, `:1459`); six fixed tab elements and `TownPortalWebButton` in `assets_dev/engine/ui/gameplay/town_portal.yml` (`:185`) | No | `town_portal:` block, the drop-down, input and gamepad routes |
| Town Portal spell rules | Per map (`allowsTownPortal`, enemies near), per world `noTeleportMaps` | Per map through the mod's own `map_stats` rows | Nothing |
| Dimension doors | `dimension_doors.yml`, engine (`tpglobal4`) and Xeen (`tpglobal5`, five places); the screen with the fewest places that fits all doors (`GameplayUiRuntime.cpp:727`); opened by `evt.OpenDimensionDoor` (`GameApplication.cpp:20428`) | No | `pedestal:` block, list UI |
| Web of Worlds | `web_of_worlds` contribution (Hesper: planets, known worlds with continent lists), `GameDataLoader.cpp:6419`, `game/ui/GameplayWebOfWorlds.cpp` | No | Nothing by default (see 2.5) |
| Boats and stables | `transport_locations`, `boat_routes`, `stable_routes` | Yes (Bloodmoon Isle sails from Evenmorn) | Checks: a route leaves from a shipped town only into the mod's own maps |
| Map edges | `outdoor_travels` (`GameDataLoader.cpp:6613`) | No descriptor | `outdoor_travels` descriptor for the mod's own maps (a continent of two outdoor maps needs it) |
| Lloyd's Beacon | `LloydBeacon` holds a map and a position (`game/party/Party.h:62`); another world's map switches world (`GameApplication::activateWorldForMap`, `:13001`) | Works: the host world is mounted | Nothing |
| Journal quest tabs | One tab per card continent, owner = card `short_title`; empty owner is "Shared" (`QuestJournal.cpp`, `journalOwnerTabs`); trainer tab `GameplayJournalTrainers.cpp:211` | A mod quest is listed on the tab of its `given_in` map's continent; without one it is "Shared" | `owner` in the `quests` descriptor, set to the mod's continent; a tab appears once the party has been there |
| Autonotes, teacher notes | Teacher notes are `continent * 1000 + rank * 100 + skill` (`GameplayDialogController.cpp:867`) | No autonote descriptor | Works for ids 100+ (notes 100000+); an `autonote` descriptor is a separate small package |
| History, reputation, map progress | Generic maps by continent id: `continentReputations` (`game/maps/SaveGame.cpp:2702`), kill progress and rewards (`OutdoorWorldRuntime.cpp:21785`, `:21854`); MM7's history id is fixed (`EventRuntime.cpp:87`) | Works for any id | Nothing |
| News | `news_topics_continent.txt` base table only (`GameDataLoader.cpp:6505`), read by `continentNewsId` (`GenericActorDialog.cpp:445`) | No | A descriptor (rows for the mod's continent) |
| Completion certificate | Per world (`game/content/CompletionCertificates.h:32-61`, `completion.continent` in `world.yml`, `ContentManifest.cpp:606`) | No | Later: a `certificate:` block |
| Playthrough statistics | Keyed by world (`game/party/PlaythroughStatistics.cpp:1206-1237`, begun at `GameApplication.cpp:18015`) | Counted under the host world | Record the start continent so the summary can name it |
| MAW | Five banks: `MawGameState::continentIndex` (`game/rules/maw/MawGameState.cpp:19`) maps 1, 2, 3, 5, 6/7; others fall to bank 0 (`:43`, Jadame's, wrong). Also `MawMonsterRules.cpp:636`, `MawItemRules.cpp:3000`, `MawProgress.cpp:76` | A mod continent banks into Jadame | One helper: a mod continent counts as its host world's continent |
| Save identity and Load screen | `GameSaveData` has no world or continent field; enabled content mods are recorded (version, fingerprint) and must match to load; the Load screen names the continent through the cards (`LoadGameScreen::continentNameOfWorld`, `:1638`) | Recorded like every mod | Load screen: the mod continent's name and emblem |
| Terrain, Fly, Fleet Foot, open air | Per world (`ContentManifest.h:321`, `:352`; `game/maps/TerrainTileData.cpp`) | Inherited from the host world | Nothing (the reason for the host world rule) |
| Music | Per map (`map_stats`) | Per map | Nothing here |
| Co-op | Refused with content mods (settled 2026-12-20) | Refused | Nothing here |

## 2. Design

### 2.1 The format

`mod.yml` declares the range and the binding; `continents.yml` holds the continent:

```yaml
# mod.yml (envelope only)
worlds: [mm7]
idRanges:
  continents: {begin: 101, end: 101}
  maps: {begin: 9701, end: 9706}
  qbits: {begin: 141001, end: 141099}
bindings:
  - {kind: continents, file: continents.yml}
```

```yaml
# continents.yml
continents:
  - id: 101
    key: saltwatch_reach            # stable name for saves, translations and scripts
    name: Saltwatch Reach
    emblem: saltwatch_reach_emblem  # a mod icon: assets/icons_x2/saltwatch_reach_emblem.png
    settings:                       # continent_settings, by column name
      start: {map: sw_out01.odm, at: [3560, 7696, 544], facing: 0}
      death: {map: sw_out01.odm, at: [3560, 7696, 544], facing: 0}
      skies: [plansky3, sky06, sky02, sky03, stormclds]   # shipped or the mod's own
      loading_pictures: [sw_load1, sw_load2]
      death_movie: 7losegame
      saturation: 0.85
      softness: 1.1
      reputation_affects: [guards, shops, npcs]
      npc_followers: true
      profession_news: true
    new_game:                       # new_game_continents, as Xeen's file
      order: 10
      card: {subtitle: Saltwatch Reach 1.0, caption: Begin in Saltwatch}
      classes: inherit              # or a list, like a world's card
      races: inherit
    town_portal:                    # town_portal_switch, by name
      picture: saltwatch_tp         # 1280x960 page (640x480 design units at x2)
      towns:
        - {name: Saltwatch, map: sw_out01.odm, at: [-9200, 4100, 96], facing: 512,
           rect: [179, 285, 62, 46], qbit: 141001}
        - {name: Gullrest, map: sw_out01.odm, at: [7800, 12900, 160], facing: 1024,
           rect: [356, 176, 62, 46], qbit: 141002}
    pedestal:                       # dimension_doors landings; omit to stay off the pedestal
      landings:
        - {map: sw_out01.odm, at: [-9100, 3800, 96], facing: 512}
```

Rules, all checked at load and by `oymap mod check`:

- `id` in the mod's `continents` range, at least 100. `key` unique among mounted mods.
- Maps named anywhere (start, death, towns, landings) are the mod's own new maps; their `bolster_maps` row names this
  continent. A town's `qbit` is in the mod's own range; without one, the engine gives the town an implied QBit
  that the party gets on first entering that map (the shipped behaviour, written once).
- `emblem`, `picture` and loading pictures are the mod's own art under `assets/`, found by name like mod icons (Q);
  never a game picture replaced.
- `town_portal.towns[].icon` is optional: without it the lit state is the page's own rect drawn brighter, which is how
  the shipped lit icons look (they are brightened crops of the page).
- At most 12 towns per page; rects inside 640x480 and not overlapping.
- `new_game.classes`/`races: inherit` copies the host world's card (Antagarich for `mm7`).

The loader turns each entry into rows of the four tables, through the same code paths world contributions use. A
separate descriptor per table (`continent_settings`, `town_portal_switch`, ...) was the alternative; one block per
continent reads better for modders, keeps the parts of one continent together and lets the loader check them as one.

### 2.2 Continent mods versus add-on mods

There is one kind of content mod. A mod with a `continents` binding is shown with its emblem and "Continent" on the
Mods page and in the registry (RG3 filter), nothing more. Save identity is the same rule as every content mod: the
save records the enabled mods; it loads only with the same mods. A continent mod switched off greys every save made
while it was on (including games started elsewhere), with the reason "needs Saltwatch Reach 1.0". That is strict but
honest: the party may hold its items or have QBits from it. The open question 1 asks whether purely additive mods
(continents included) may later join a game in progress; leaving would stay refused.

A save started on a mod continent records the start continent id and key (for the Load screen and statistics);
nothing else changes.

### 2.3 The three screens

All three use the game's own controls: Obsidian tab buttons in gameplay, Carved Obsidian rows and modal on the menu.
Each list row is a button reachable by mouse, touch, keyboard and pad; Escape, the pad's B and a click outside close
a list.

**New Game** (mockups `new_game-*`). With at least one mod continent offered, the card row moves to the top of
`ContinentSelectionCards` and a strip spans the band's foot: "Other continents", up to three fanned emblems, the
names (cut with an ellipsis), "Choose...". The cards scale by `min(width fit, 182.4 / 222.4)`, which with Xeen is
today's 0.80. "Choose..." opens a modal list in the menu frame (480 x up to 370 units): rows of 44 units with a
36-unit emblem, name, "Example" badge where the listing says so, the mod with its version and author, and "Begin in
...". Five rows show; the rest scroll. A continent the chosen ruleset does not support (MAW without a host-world
bank, or a mod that says `rulesets: [standard]`) is dimmed with the reason. A row starts party creation like a card.
The narrow sixth card (first direction) is mocked as `new_game-card` for comparison.

**Town Portal** (mockups `town_portal-*`). "Other continents" (with a chevron) sits under Web of Worlds at
(528, 37, 106, 28), the same size; it moves to the top slot (528, 5) when the Web of Worlds button is hidden, and is
absent with no mod continent. It opens a drop-down right-aligned under it: rows of 28 units (22-unit emblem, name,
"4 of 5 towns" or "not visited"), eight visible, then a scroll bar; it never reaches the tab row (y 449). A row opens
that continent's page: the mod's map, its towns lit when unlocked, the hovered town's name in the destination
label, and the button selected, showing the continent's emblem and name. The six bottom tabs stay as they are (the
free tab slots were rejected: they hold only six and would change with mods mounted). Gamepad: the button is one more
target in the screen's D-pad order (after Web of Worlds); in the list, up and down move, A opens, B closes.

**Pedestal** (mockups `pedestal-*`). "Other continents..." stands left of Close (426, 447, 124, 30), shown when at
least one mounted continent has a `pedestal:` block. It opens a list above itself, right-aligned (270 units wide):
title, rows of 40 units (32-unit emblem, name, "Lands in ..." with the mod and version), five visible, then scroll;
the list stays below the portals' tops. The hovered row's name goes to the destination label as a door's does; a row
travels at once (the first landing whose QBit the party has, as for a door). The five portals never change.

**Capacity.** Every list scrolls, so there is no hard limit. The registry check warns above 12 towns on a page;
nothing limits the number of continent mods.

### 2.4 Emblems

A square PNG with alpha, 512 x 512 recommended (444 like the shipped card pictures also fine), a round globe or seal
inside a frame like the shipped cards' globes; the engine draws it at 120 units on the card list (44 on rows, 36 in
the New Game list, 32 on the pedestal, 22 in the drop-down, 17 in the Town Portal button). The modding page ships a
template (the gilt frame from the card globes, empty) and the `prepare_assets.py` recipe that painted the mockups'
samples. The same emblem is the strip's fan, the Load screen's continent mark and the Mods page's tile badge.

### 2.5 Web of Worlds

Leave mod continents out. Web of Worlds is the planets screen (Enroth's world, Xeen, Chedian, Hesper) with beacons and
progress; a continent of a known world belongs to that world's planet, not to a new one, and a mod adding a "known
world" changes progress counts for everyone who plays with it. Later, two separate opt-ins can be offered:

- `web_of_worlds: {join: enroth}` adds the continent to a known world's continent list (counts only).
- A planet mod: a mod that is its own world with a `web_of_worlds` contribution, like Hesper. Different feature,
  out of this study.

### 2.6 Touch and gamepad

On a 2400 x 1080 phone at 420 dpi (Android captures in the viewer) both the 640x480 gameplay root and the 853x480
menu canvas fill the height, so 1 design unit is about 0.86 dp on all three screens. The desktop rows (drop-down 28
units = 24 dp, pedestal 40 = 34 dp, New Game 44 = 38 dp) are under a 40 dp touch target, so on Android every list
uses rows of 48 units (41 dp): seven visible in the drop-down, four on the pedestal and on New Game. The buttons
(106 x 28 and 124 x 30 units) are the size of the shipped Web of Worlds button and Close. Lists
scroll by drag; every row is a pad target: the screens' D-pad orders get one entry for the button, and inside a list
up/down move, A chooses, B closes.

### 2.7 Localization

`Engine::tr()` for the fixed texts ("Other continents", "Other continents...", "Choose...", "Begin in {town}",
"Lands in {place}", "{unlocked} of {total} towns", "not visited", "Not offered by {ruleset}", "Continents from your
mods", "A game started on one of them needs its mod to load."). The mod's own texts go through its PO catalogues (N):
contexts `continent:<key>.name`, `continent:<key>.card.subtitle`, `continent:<key>.card.caption`,
`continent:<key>.town:<name>`. `oymap mod pot` collects them.

### 2.8 Security

- A mod's town, landing, start and death maps are its own `kind: new` maps; a page or landing pointing at a shipped
  map or another mod's map is refused (another mod's only if it is in `requires:`).
- QBits in the mod's range; pictures and emblems from its `assets/` only, by name.
- A mod cannot change shipped continents' pages, doors, cards or settings (no patch mode in this binding); continent
  ids below 100 are refused.
- The loader checks rect bounds and counts before the UI sees them (Z's reader rules apply to the PNGs).

## 3. Work packages

Sizes: S up to a day, M two to three days, L about a week (one agent).

| Package | Size | Content | Owns (files) | After |
|---|---|---|---|---|
| **CA Continent binding** | M | `continents` binding kind, parser, checks of 2.1, composition into `continent_settings`, `new_game_continents`, `town_portal_switch`, `dimension_doors`; `bolster_maps` continent range; save records the start continent; MAW host-world bank helper; new `tests/ContentModContinentTests.cpp` | `ContentModManifest.*`, `ContentModTableCatalog.cpp`, `GameDataLoader.cpp` (serial), `MawGameState.cpp`, `SaveGame.*` (save version bump), the new test | V (serial files free), R |
| **CB Town Portal pages** | M | Button, drop-down, mod pages, home page on a mod continent, input and gamepad, Android row size; YAML elements in `town_portal.yml`; tour captures | `GameplayUiRuntime.*`, `GameplayPartyOverlayRenderer.cpp`, `GameplayPartyOverlayInputController.cpp`, `town_portal.yml`, a scenario | CA |
| **CC Pedestal list** | S | Button and list, label, landings | the same three files as CB (after CB), `GameApplication.cpp` (open path), a scenario | CB |
| **CD New Game strip and list** | M | Strip, modal list, dimmed rows, emblem drawing, Load screen name and emblem | `NewGameScreen.*`, `continent_selection.yml`, `LoadGameScreen.cpp`, a menu tour | CA |
| **CE Loose ends** | S | Loading pictures for mod continents, quest `owner` in the `quests` descriptor and the journal tab, `news_topics_continent` and `outdoor_travels` descriptors, statistics start continent | `ContentManifest.cpp`, `ContentModTableCatalog.cpp`, `QuestJournal.cpp`, `PlaythroughStatistics.cpp` | CA |
| **CF Studio and checks** | S | `oymap mod new --continent` (skeleton binding, blank parchment page and emblem template), `oymap mod check` rules of 2.1, `oymap mod pot` contexts | `openyamm-studio/core/Mods.*` (serial), `cli/Commands.cpp` | CA, I |
| **CG Example continent** | L | "Saltwatch Reach": one outdoor map with five towns, one dungeon, emblem, Town Portal page, pedestal landing, a Czech catalogue; scenario playing New Game on it, Town Portal and the pedestal | `examples/mods/saltwatch_reach/**`, `tests/scenarios/mods/saltwatch_reach.yml` | CB, CC, CD, CE, T/V pipeline |
| **CI Join a game in progress** | L | An additive mod (no Patch of shipped rows, no map replacement, and no addition on a map the save has visited: an addition changes the map's layout identity and resets its saved state, review R4#1) may be switched on for an existing save, checked against the save's visited maps, on a copy of the save, tested on a cleared map with opened chests and completed quests: the save-side check, the save record gaining the mod, the Mods screen's restart flow offering it; switching a mod off stays refused | `ContentModSelection.*`, `SaveGame.*`, `ModsScreen.*`, `ModsFolderState.*`, tests and a scenario | CA, RG3 (ModsScreen free) |
| **CH Docs** | S | `docs/modding/CONTINENTS.md`, `TABLES.md` rows, NAMED_MODS section | `docs/modding/**`, `docs/NAMED_MODS.md` | X, CG |

**Changes from the Astra reviews (2026-12-20; findings R4#1, R4#9 and R5#4 in
[reviews_astra/FINDINGS.md](reviews_astra/FINDINGS.md)).** They override the rows above where they differ:

- **CA grows to L.** Three things the table took for granted are built and tested in CA, before any screen:
  - a start destination of its own: New Game reads `deathMap1` today (`GameApplication.cpp`, the New Game start), so
    a continent whose start differs from its death map needs the start map and point as separate fields;
  - a separate pedestal collection: appending landings to the shipped door table changes which screen the five
    shipped portals open (`MergedBaseTables.cpp`), so mod landings live in their own list and the shipped table is
    never touched;
  - one host-continent resolver: MAW's progress, experience and monster rules compare physical continent ids
    directly (`MawProgress.cpp`, `MawMonsterRules.cpp`); every such comparison goes through one function that maps a
    mod continent to its host world's continent, and CA lists the call sites it changed.
- **C0 Minimal continent fixture (new, S, after CA, before CB, CD, CE and CG).** A test-only mod under
  `tests/scenarios/mods/fixtures/` with one tiny outdoor map and a scenario that starts a New Game on the continent,
  dies and respawns on it, checks the MAW bank and progress of the host world, saves and reloads. The screens are
  built against it; CG's example comes last and is no longer the first proof.
- **CE is M, not S**: the review's reading of the loading-picture, news and travel paths.
- **CI is a migration project of its own (L, after everything else in this wave), not a switch.** Eligibility is by
  saved-state compatibility, not by "additive": the mod may change no layout identity of a map the save has visited
  or holds an instance of (an addition on a visited map resets its doors, chests, floor items and map variables;
  [saved map states](../../SAVED_MAP_STATE_IDENTITY.md)), may patch no shipped row and may write no QBit or
  variable the campaign already uses. The switch works on a copy of the save, keeps the existing mods' assignments
  and order, and is tested on a save with looted chests, opened doors and completed quests on the maps nearest the
  mod's content. Bloodmoon Isle is the negative fixture: its Evenmorn additions make it ineligible for a save that
  has visited Evenmorn.
- **Estimate: about five agent-weeks** (was four), CI about one of them. Provisional: re-estimate after C0.

**Second review round (2026-12-20 evening; S4#10, S4#11 in
[reviews_astra_2/FINDINGS.md](reviews_astra_2/FINDINGS.md)):**

- **C0 exercises the real start.** The scenario runner reads `deathMap1` and passes continent 0 to the session
  (`ScenarioRunner.cpp` new-game setup, `ScenarioRuntimeDriver.cpp`). C0's fixture therefore has a start map and point
  different from its death map, and CA shares the game's own start resolver with the scenario runner; C0 asserts the
  continent's identity, the start position and both after a reload.
- **CI's eligibility includes scripts.** Mod Lua can write shared map variables and numbered selectors
  (`ModLuaApi.yml`), and a mod's private map integers live in the same named-variable store (`ModLuaSandbox.cpp`), so
  "writes no variable the campaign already uses" cannot be shown from the manifest. CI starts with a restricted,
  migration-compatible subset: a mod is eligible only if its scripts use no shared-state write (map variables,
  numbered selectors, QBits outside its own range); private variable names are reserved at runtime under the mod's
  id. A test switches on an otherwise eligible continent whose map-enter observer writes only private state.

**The modders' page grows with the code (user, 2026-12-20: modders' agents must find the dimensional travel, the
continent definition, Town Portal and every format written down, to know what to provide and what to expect).**
`docs/modding/CONTINENTS.md`, linked from the root README's "What a mod can do" and its lookup list, is written by
the packages themselves, each section in the same change as its code, never ahead of it (an agent must not find a
format the game does not read yet; until CA lands the root's "Not yet" list names continents and links this design):
- CA: what a continent mod is versus an add-on; the host world rule (mm6, mm7, mm8, xeen; mm9 refused until Studio's
  MM9 profile); `continents.yml` in full (every key, type, default, an annotated example); the id range; the
  `settings:` block (death maps, skies, loading pictures, water, reputation flags); what the save records; what
  `oymap mod check` refuses and why; disabling a continent mod with a save on it.
- CB: the Town Portal page: picture size and format (1280x960, 640x480 design units), town rects and icons, the QBit
  that unlocks each town, at most 12 towns, the home page rule, what the player sees with several mod continents,
  touch and gamepad; a template from `oymap mod new --continent` (CF).
- CC: dimensional travel: the `pedestal:` block, landings with QBits, the list entry, `evt.OpenDimensionDoor`, that
  the five shipped portals are never replaced.
- CD: the New Game strip and list: the `new_game:` block (classes, races, `inherit`, start map and point, the
  card's text), the emblem (sizes, transparency, where it shows: New Game, Town Portal, pedestal, Load screen).
- CE: news, map edges and travel between the continent's towns and to shipped ones, quest owner, loading pictures,
  statistics, MAW (the host world's bank).
- CF: the Studio commands and checks with their messages.
- CG/CH: the worked example (Saltwatch Reach) referenced section by section, `TABLES.md` rows, the NAMED_MODS
  section, a "what to provide" checklist (files, art sizes, ids) and a "what to expect" list (what the game does
  with it on each screen, what it refuses), and the test recipe (scenario starting a New Game on the continent,
  Town Portal and the pedestal).
- CI: switching an additive mod on in a game in progress.

Dependencies on the finish plan: CA starts when V has released `GameDataLoader.cpp`, `ContentModTableCatalog.cpp`
and `ContentModManifest.cpp` (they are serial files) and after R (QBit ownership) and Q (mod icons by name, used for
emblems). CD and P share no file but follow P's Mods page look. RG3 adds the "Continent" filter after CA (listing
gets `continent: true` from the binding). Y's release criteria gain "a continent mod mounted: no change to the
shipped continents' screens, no cost with none mounted". Total about five agent-weeks (see the review changes above); CB, CD and CE run in
parallel after CA.

**The example.** A separate small continent beats turning Bloodmoon Isle into one: Bloodmoon Isle is the add-on
example (an island reached by boat from Evenmorn, overlay on `out09`), and V/W are about to finish it as such; a
continent with one town would show an empty Town Portal page. Saltwatch Reach needs a 5-town outdoor map (the cost
is the map, made with Map Studio's outdoor pipeline) and reuses everything V proves. If a second example is too much,
the fallback is Bloodmoon Isle as continent 101 with a two-town page (the isle and the house), keeping the boat.

## 4. Decisions (the user, 2026-12-20: "the recommended stuff looks good, do it")

Every recommendation below was accepted as written: joining a game in progress later (CI), the strip, no Web of
Worlds, a separate Saltwatch Reach example, and a shipped host world.

1. **Joining a game in progress.** May a purely additive mod (a continent mod is the main case) be switched on for an
   existing save? Recommended: yes, as a later package with a save-side check; switching one off stays refused.
2. **New Game entry: the strip or the sixth card?** Recommended: the strip (`new_game-strip`), which keeps the
   shipped cards' size and scales to any number of continents.
3. **Web of Worlds.** Recommended: mod continents stay out; whole planets come later as separate "planet mods".
4. **The example.** Recommended: a separate small "Saltwatch Reach" continent, Bloodmoon Isle stays the add-on
   example.
5. **Host world.** Recommended: a mod continent's maps belong to one shipped world (mm6, mm7, mm8 or xeen; mm9 once Map Studio builds MM9-style maps, user 2026-12-20) and follow its
   rules, instead of letting a mod declare a world of its own.
