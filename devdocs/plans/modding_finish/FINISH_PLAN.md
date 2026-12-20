# Finishing format 2 content mods: the merged plan

Written 2026-12-20 from three read-only reviews of the uncommitted work:

- [REVIEW_ENGINE.md](REVIEW_ENGINE.md): steps 5-7, release criteria, bugs B1-B17, packages WP0-WP9;
- [REVIEW_CONTENT.md](REVIEW_CONTENT.md): step 8, the example's monster, sky and bake, packages P0-P14;
- [REVIEW_DOCS.md](REVIEW_DOCS.md): the modding pages, the example's hand-off, the paperdoll bench, packages D1-D9
  (its P1-P9, renamed here so they do not clash with the content review's).

The reviews hold the details: file and line, design, tests, sizes. This page holds the decisions and the order. The
goal is the user's: every step of [the plan](../MODDING_IMPLEMENTATION.md) built, and the example mod and the
modding pages handed off complete.

## Decisions

From the user (2026-12-20):

- Every step gets built, step 8 included. Art in a mod waits for step 8; no shipping art as old file-replacing mods.
- Kore's models are not published, maybe never. Nothing depends on them, and every Kore mention leaves the pages.
- The paperdoll bench's web files go into the repository, so modders can run it without our server.

Taken here, on the reviews' evidence:

- **Q1.** `.gitmodules` switches to HTTPS. The source-assets repository is public, CI never fetches it, and existing
  clones keep their SSH remote until `git submodule sync`. Fix `tools/ASSET_STORAGE.md:14` ("private") with it.
- **Q2.** A mod id may be 48 characters long: the game, the schema and Studio's check all use 48. Only Studio's
  message says 32. Add a `ContentModIdMaxLength` constant.
- **Q3.** `oymap mod install --layout merged` refuses a format 2 mod before copying anything. Today it fails halfway
  and leaves a broken registry (B9).
- The example's generated maps, its `.lighting` bakes and its terrain material images are committed: the mod is
  the deliverable and a test fixture, and a bake needs Blender. `studio/*/build/` and `.oymap/` are ignored.
- A save's fingerprint keeps covering the mod's `assets/` folder. A clip's length times its attacks, so art is not
  harmless to saves; an art fix is a new mod version.
- **Fix first**, before any new feature:
  - mod map scripts run with `load`, `dofile` and `string.dump` and no instruction cap (B1);
  - the hand-in can pay the reward and keep the seal (B2; the plan's tick on that box is withdrawn until it is fixed);
  - the `?:` precedence slip that drops additions on a mod's own map (B3).

Waiting on the user (asked 2026-12-20), see the bottom of this page.

## Work packages

Rules:

- One package owns a file at a time.
  - Serial: `GameDataLoader.cpp`, `EventRuntime.cpp`, `ContentModTableCatalog.cpp`, `ContentModManifest.cpp`,
    `openyamm-studio/core/Mods.cpp`, `GameApplication.cpp`.
  - Each package writes its own new test file rather than growing `tests/ContentModSelectionTests.cpp`.
- Heavy jobs go through `tools/heavy.sh`, at most three agents with heavy jobs at once.
- After an engine change: the focused tests, the 12 unit-test shards, `tests/scenarios/mods/*.yml` and the co-op
  `run.sh` (with and without `COOP_LINE`).
- A package ticks its plan boxes, writes its "As built" note, and updates `devdocs/NAMED_MODS.md` and the modding page
  it changes.

| Wave | Package | From | Content | Owns (files) | After |
|---|---|---|---|---|---|
| 0 | **A Lua hotfix** | WP0 | Event states lose `load`, `loadfile`, `dofile`, `require`, `string.dump`; an instruction cap per handler | `engine/scripting/LuaStateOwner.*`, state setup in `ScriptedEventProgram.cpp` and `EventRuntime.cpp`, new `tests/LuaSandboxTests.cpp` | - |
| 0 | **B Format and envelope** | WP1 + P0 | Refuse `scripts:` until step 6 (B4); id limits for every domain (B6, B7), QBits from 10000; `ContentModIdMaxLength` (Q2); houses' `type_index` check; enumerated `content_flags`; `item_effects` and `kill_credits` descriptors; `on_killed` and `to: {house}` in additions; yaw fix (B16); the `bindings:` key, the `sprites` domain, `resolveContentModAssetPath`; refuse two overlay entries for one map | `ContentModManifest.*`, `ContentModSelection.*`, `ContentModTableCatalog.cpp`, `ContentModMapAdditions.*`, `mod2.schema.json`, Studio `ContentModTests.cpp`, new `tests/ContentModFormatTests.cpp` | - |
| 0 | **C Example rebuildable** | D1 + P1 | `pack.sh` runs from a clean clone: no `heavy.sh` unless asked, lighting kept when the BLV is unchanged, no build into `studio/*/build/`; fix Studio's `outdoor_materials.py` and drop the example's copy; self-contained house README; `.gitignore`, `.gitattributes` | `examples/mods/bloodmoon_isle/{pack.sh,README.md,studio/**}`, `openyamm-studio/calibration/outdoor_materials.py`, `.gitignore`, `.gitattributes` | - |
| 0 | **D Private paths out** | D2 | Scripts and playbooks the pages link derive the repository root; `anim_library` absence is reported; an outside-modder line in the creature skill | the `level_generation/**` scripts listed in REVIEW_DOCS P2, `.agents/skills/creature-to-3d/SKILL.md` | - |
| 0 | **E Cook into a mod** | P8 | `install_model.py --mod`, a cook output without shared-texture dropping | `tools/install_model.py`, `tools/cook_models.py` | - |
| 0 | **F Paperdoll bench** | D6 | `tools/paperdoll_bench/` with `build_site.py` from `assets_dev`, README, `deploy.sh`; `pc_art` and doll scripts point at it | `tools/paperdoll_bench/**`, `tools/pc_art/{README.md,build.py}`, `hesper_paperdoll/scripts/paperdoll.py`, `mm6_heather_pc_20261217/bench_check.py`, `PCS_AND_PAPERDOLLS.md` | user's answer on the generator |
| 0 | Q1 by hand | - | `.gitmodules` HTTPS, `tools/ASSET_STORAGE.md` | those two | - |
| 1 | **G Hand-in transaction** | WP2 | `Party::planItemTake`/`applyItemTake` (B2), success feedback, quest marker metadata, a `_ModText` stub, `group` in the kill hook context | `game/party/Party.*`, `EventRuntime.cpp`, `ContentModHandIns.*`, `QuestHandInMarkers.cpp`, the kill paths in `IndoorWorldRuntime.cpp`/`OutdoorWorldRuntime.cpp`, new `tests/ContentModHandInTests.cpp` | A, B |
| 1 | **H Loader wiring** | WP3 | B3, B5 and B12 (mod items `NoRandom`, package id = mod), `item_effects` routing, `kill_credits` in the generated Lua, event clashes at preflight (B15) | `GameDataLoader.*`, `ItemTable.cpp`, new `tests/ContentModLoaderTests.cpp` | B |
| 1 | **I Studio tooling** | WP5 + P3's Studio half + P10 | Q3, B10, B11 (pack keeps hand-written tables, packs the sky row and terrain files, `--mount` for arrivals), `oymap mod check`, `oymap mod stage`, `oymap mod pot`, the shared ZIP installer (staging, rollback, never enables), `l10n.py --mod`, help text | `openyamm-studio/core/Mods.*`, `cli/Commands.cpp`, `cli/main.cpp`, new `game/content/ContentModInstaller.*`, `tools/l10n.py`, Studio tests, installer cases in `tests/NamedModsTests.cpp` | B |
| 1 | **J Sky from a mod** | P3 engine half | `sky.yml` binding for a mod's own maps | `game/render/SkyPresets.*`, `SkyRenderer.*`, the hand-over in `GameApplication.cpp`, `tests/SkyStateTests.cpp` | B |
| 1 | **K Testing docs and tools** | D4 | `tests/scenarios/README.md` mods keys; `run_game.py --mods <folder>` | `tests/scenarios/README.md`, `tools/run_game.py`, `tools/RUN_GAME.md` | - |
| 1 | **L Mods page mockups** | WP7 (design) | Mockups and their viewer page; nothing in code | `level_generation/ui/mods_page_<date>/` | - |
| 2 | **M Monsters** | P4 | `monster_stats`, `monster_descriptors`, `monster_drops`; pairing and family checks; `actor_models`, `actor_sounds`, `relations`, `modifiers`, `shields` bindings; encounter picture check | `ContentModTableCatalog.cpp`, `GameDataLoader.*` (monster parts), `ActorModelManifest.*`, actor-model validation, new `tests/ContentModMonsterTests.cpp` | H |
| 2 | **N Translations** | WP4 | Per-mod PO catalogues, `localizeOwned`, the owner index, display sites, `_ModText` made real | new `engine/ModTextCatalogs.*`, `engine/Localization.*`, `GameDataRepository.*`, display sites, `_ModText` in `EventRuntime.cpp`, `tests/LocalizationTests.cpp` | G, H |
| 3 | **O Sounds and decorations** | P5 + P6 | `sounds` and `decorations` descriptors, mod clips, the shared decoration result for the three callers, decoration model bindings | `SoundCatalog.*`, `GameAudioSystem.*`, `WorldDecorations.*`, `DecorationModelManifest.cpp`, `OutdoorGameView.cpp`, `MapAssetLoader.cpp` (decoration reader), `GameDataLoader.cpp`, `ContentModTableCatalog.cpp`, the `GameApplication.cpp` call | M |
| 3 | **P Player Mods page** | WP7 (code) | The menu screen, save summary (save version 237), refusals as `{code, args}` through `tr()` (B13, B14), greyed loads | `GameApplication.cpp`, `SaveGame.*`, `ContentModSelection.cpp`, a new `game/ui/` screen, its UI YAML, a tour | I, J, L |
| 4 | **Q Item art and map operations** | P7 + P9 | Mod icons, item ground models; `chest`, `item`, `spawn` additions, actor groups, height from the ground, destination checks, indoor targets | `AssetFileSystem.*`, `ImageAssetPaths.cpp`, `ContentModMapAdditions.*`, `MapAssetLoader.cpp`, `GameDataLoader.cpp`, new tests | O |
| 4 | **R Lua subset 1.0** | WP6 | Contract file, isolated per-mod environments, caps, owned QBits, observers, `scripts:`, Studio's code generation to stable names | `game/events/ModLuaApi.yml` and its generator, `EventRuntime.cpp`, `ScriptedEventProgram.*`, `MapScriptSources.cpp`, `ContentModManifest.cpp`, Studio's wiring code generation, new `tests/ModLuaApiTests.cpp` | G, N, I |
| 5 | **S PCs and portraits** | P13 | `character_data` and `roster` descriptors, `recruit:` on hand-ins, portrait frames through the icon lookup | per REVIEW_CONTENT P13 | Q, R (EventRuntime) |
| 5 | **T Example art** | P11 | The Blood Moon family's model (see below), the blade's icon and ground model, a mod decoration, a derived sound, cooked with E | `examples/mods/bloodmoon_isle/source/**`, `mods/bloodmoon_isle/assets/**` | E, M, O, Q |
| 5 | **U Two-mod milestone** | WP8 | A second fixture mod (merchant, ring with `item_effects`, house entrance), `content_two_mods.yml`, `content_kill_credit.yml` | `tests/scenarios/mods/**` | G, H, N |
| 6 | **V Example integration** | P12 + D3 | Every feature in the example: monsters, drops, a boss name, the sky, an indoor addition, a chest addition, a script, a Czech catalogue, a recruit; the scenario plays each | `examples/mods/bloodmoon_isle/**`, `tests/scenarios/mods/bloodmoon_isle.yml` | all code packages |
| 6 | **W Isle bake** | P2 | Outdoor bake of the isle, both bakes kept under `studio/*/bake/` with a staleness check in `pack.sh` | the example's `studio/**`, `pack.sh` | V |
| 7 | **X Docs** | D5 + D7 + D8 | `TABLES.md` generated and tested, `FORMAT.md`, `SCRIPTS.md`, `TRANSLATIONS.md`, `PACKING.md`, `TESTING.md`; every page fix of REVIEW_DOCS section 1; `packaging/MODDING.md` "Content mods"; the AGENTS.md pointer and "Rules for outside agents"; `tools/check_modding_docs.py` | `devdocs/modding/**`, `packaging/MODDING.md`, `AGENTS.md`, `devdocs/NAMED_MODS.md` | V |
| 7 | **Y Release criteria and hand-off** | WP9 + D9 | Format 1 and Studio S6 runs, folder versus ZIP, MAW and Solo, world controls, no-mod performance against `ae444a867e`, `run_cooked.sh`, the release fixture ZIP and save, catalogue coverage test, the REVIEW_DOCS section 5 checklist, the plan ticked | per REVIEW_ENGINE WP9 | everything |

**Z File reader hardening** (user's question on security, 2026-12-20; runs in wave 2 beside M, owns no file another
package of that wave owns):

- A fixed list of file types a mod may serve: refuse anything else, at install and at mount.
- Size caps per file and per mod.
- A bounds-check audit of every reader a mod's files reach: BLV, ODM, `.lighting`, `.lamps`, `.landshade`, `.nav`,
  `.render`, scene YAML, GLB, `.oytex`, PNG, WAV, PO, and the save reader. Every count and offset is checked
  against the buffer before it is used.
- Fuzz targets (libFuzzer with AddressSanitizer) per format, under `tests/fuzz/`, built only on request, each run
  for a fixed time over a corpus of shipped files.
- Owns the reader files under `core/` and `engine/` that the audit touches; it coordinates with Q (which owns
  `MapAssetLoader.cpp`) by reporting, not editing.

Format 1 (file-replacing) mods stay as they are (user, 2026-12-20). They get the Lua sandbox and Z like everything
else.

The mod registry and in-game browser (user, 2026-12-20) are designed in [MOD_REGISTRY.md](../MOD_REGISTRY.md).
Their packages RG1 (listing, after B and I), RG2 (registry repository and CI, after RG1), RG3 (Browse tab, after P
and RG2), RG4 (likes and downloads, VCMI style, no voting in the game) and RG5 (comments through GitHub Discussions) run beside waves 3 to 6.

Parallel lanes: wave 0 runs A, B, C, D, E (and F once answered) together; in wave 1, G, H, I, J, K and L can run
together once A and B are in. `GameDataLoader.cpp` passes H, then M, then O, then Q; `EventRuntime.cpp` passes A, then
G, then N, then R, then S.

**MF Modder flow (added 2026-12-20, user request, running beside wave 3):** `example: true` in listing.yml (badge on
the site and the Mods page, examples sorted last, plain concise demo texts); one layout for a modder's own repository
beside the core clone, shown by the demo repo (a GitHub template, synced from `examples/mods/bloodmoon_isle` by a
script); `oymap mod new`, a reproducible release ZIP command, a submission helper filling the registry's issue form;
`devdocs/modding/README.md` rewritten as the single cold-start root for a modder's agent, proven by a fresh agent
making a tiny mod from the docs alone. Package X later only keeps it current.

**MC Map finishing checks (added 2026-12-20, user request; queued for the next free heavy slot):** Studio output is
about 90 % right and needs a finishing pass. Already there: `oymap audit --strict --reach --solve --dressing`
(walking lines, doors and doorways, walls, roads, clumps, chest placement/facing/entrance, hidden items, stranded
sectors, unbound events) and the review pins (the game's `pin <text>` console command writes pose, text and a
screenshot to `pins_inbox/`; `oymap pins import|claim|reply|resolve|accept`). To add:
- audit rules: decorations and items floating above or sunk below the floor or terrain; props that narrow a corridor
  below the party's width, and light or fire props (braziers, torches on stands) in corridors or doorways; props
  overlapping each other or a wall; spawn points and placed monsters inside geometry, off the floor or unreachable;
  outdoor props on steep slopes or in water; chests and items the party cannot reach. Each rule has a code, a severity,
  the object, the reason and the fix, and a test on a small fixture map; shipped MM6-MM8 maps give no new errors
  (warnings only, counted in the report).
- `devdocs/modding/MAP_FINISHING.md`, linked from the root and MAPS.md: (1) the automated checklist (exact commands,
  what each finding means and how to fix it with `oymap edit`); (2) the visual checklist an agent works through on
  tour screenshots of every room and area (what to look for: floating or clipping props, texture seams and stretched
  textures, dark or overlit rooms, scale, empty or overcrowded rooms, door and switch readability); (3) the player
  pass: play with `run_game --mods`, type `pin <what is wrong>` at each problem, then the agent runs the pins loop
  and answers each pin with a before/after picture; (4) done criteria.

**RM Mod content under MAW (added 2026-12-20, from the user's question; queued):** MAW keeps per-item data of its
own (`rulesets/maw/data/items.yml`: base items with `rung`, dice, armour, `strength`; artifacts with level-scaled
bonuses; worlds add theirs through `MawItemData::loadWorldBases`) and per-map level bands
(`rulesets/maw/data/map_levels.yml`). A mod item has no entry, so `MawItemRules::baseStats` returns nothing and the item
keeps its flat Standard row: no growth with the wearer's level, level requirement 0, MAW's value rules skipped. A mod
map has no band. To build:
- a mod may ship `rulesets/maw/items.yml` (bases and artifacts in MAW's format, only for the mod's own items) and
  `rulesets/maw/map_levels.yml` (bands, only for the mod's own maps), read like a world's MAW data;
- without them, a derived default: each mod item borrows the MAW base of the nearest shipped item of the same
  equipment type and skill (by its Standard dice or armour), so it scales like its peers; a mod map without a band
  takes the band of the map it is reached from; mod monsters follow the band like shipped ones (check);
- artifacts and relics too (user, 2026-12-20): a mod's MAW file may carry artifact entries for its own items; a mod
  item marked artifact or relic without an entry scales like MAW's artifacts from its Standard bonuses; Austerity and
  the other MAW options treat mod artifacts and relics like shipped ones;
- an audit of every MAW hook that reads per-id or per-map content (data files, table patches, runtime rules:
  crafting, dimension maps, promotions, pouches, loot filter, shops, bosses, monster levels, bounties, rewards),
  classified works / derived default / needs a mod-side MAW file / out of scope, in `MAW_MOD_AUDIT.md` beside this
  plan (user, 2026-12-20); small items built in RM, larger ones scheduled from its report;
- docs both ways (user, 2026-12-20): `devdocs/modding/RULESETS_MAW.md` for modders' agents (linked from the root and
  MONSTERS.md) and a "Content mods" section in `devdocs/maw/HANDOFF.md` for MAW developers, cross-linked;
- `oymap mod check` lists what is derived; the registry review also runs the check scenario under MAW; tests: a mod
  weapon's damage under MAW grows with level as its borrowed base's does, an explicit entry wins, a foreign id is
  refused; the example's Moonsilver Blade gets an explicit entry (package V).

**MT Mod texture cooking for desktop and Android (added 2026-12-20, user question: "do the agents have instructions
for texture cooking ... so that it can run on both desktops and androids and dont ship raw pngs"):** today
`install_model.py --mod` cooks a mod's model textures for the desktop profile only (BC1/BC7); Android samples
ETC2/EAC and has no RGBA fallback (ASSET_COOKING_PLAN.md), so a mod's models fail there, and the cookers behind
`tools/cook_android.sh` (models, surfaces, UI and face atlases, effects, sky, terrain materials) know only
`assets_dev`. The example ships 66 raw PNGs (56 portrait frames). To build: one command (`oymap mod cook` or
`tools/cook_mod.py`) that runs every cooker the mod's content needs in a mod mode for both profiles, incremental
with receipts; one release ZIP holding both (desktop in place, the Android overlay in the mod's
`cooked/android/`, preferred by the game on Android; `ModFileRules` and the installer accept it). PNGs stay accepted
everywhere (user, 2026-12-20: "pngs should be accepted tho ... we prefer cooked textures"; ASSET_COOKING_PLAN.md: PNG
in a GLB is a supported input for mods, not a fallback): `oymap mod check` only notes them with their size, memory
cost and the cook command; it refuses a half cook (a desktop BC texture with no Android counterpart, which is what
`install_model.py --mod` writes today and what breaks Android, where the PNG would have worked); `oymap mod check`
notes (PNG in a GLB, uncooked UI art above the threshold our own cook rules use) and refusals (a missing or stale Android
overlay), run by the registry CI and the review; which PNGs get a note (none for listing screenshots or small single icons) decided
from our cook rules and written down; docs: a cooking step in the modders' root and a section in
`TEXTURES_AND_PROPS.md` (command, outputs, refusals, verification); unit tests for overlay selection and decoding;
the example re-cooked and released as 1.1.1. A real Android check needs a release APK on a device: ask the user
before that run. After V and the Studio fix package (SF): it touches the cookers, `install_model.py`, the asset
lookup, Studio's `mod check`/`zip` and the example.

**DM Walkable decorations outdoors (added 2026-12-20, user request: "Outdoors - yes ... for indoors I dont need
it"):** an outdoor decoration model may carry an optional low-poly collision mesh (nodes named `collision_*` in its
GLB), opted in per decoration in its model binding (`collision: mesh`); without it the cylinder stays, so nothing
shipped changes. At map load the placed decoration's collision polygons (moved and rotated with the placement,
walkable by their normal like BModel faces) join the outdoor face list (`OutdoorFaceGeometryData`, fed through
`updateFaceGeometries`) under a synthetic model index, so party movement, floor support (steps, bridges), actor
movement and the outdoor pathfinding builder treat them like BModel faces; projectiles hit them too. Not: indoor
maps, the lighting bake, the minimap. Caps (polygons per model and per map) and `oymap mod check` refusals for a
missing, oversized or degenerate collision mesh; `install_model.py --mod` keeps `collision_*` nodes out of the drawn
mesh. Tests: unit (transform, walkable split, caps), a scenario walking through a mod gatehouse arch and onto a
bridge, a monster pathing round it; usable by our own 3D decorations later. Modders' docs: TEXTURES_AND_PROPS.md
(how to author the mesh in Blender) and NAMED_MODS. About 2-3 agent-days, after V (serial loader files), before
wave 8.

**MA Mod music, loading pictures and ambient sounds (added 2026-12-20, user question: "can they add their own loading
screens? and their own music tracks to the maps? and ambient sound placements (if openyamm studio supports it)").**
State found: a mod map's `map_stats` row has `music_track`, but only a shipped track's number works, and
`engine/ModFileRules.h` allows no music file type; loading pictures come from the host continent's
`continent_settings` row, and only wave 8's CE plans mod pictures, for continent mods; placed ambient sounds work on
a mod's own map as far as the game goes (Studio writes the scene's `ambient_sounds` from objects.yml and sketch.yml
`sounds`, and `SoundCatalog` finds a mod's clip by name in both scopes), but Studio checks the name against the
world's audio folder only, no page mentions it, nothing tests it, and an addition on a shipped map cannot place one.
To build:
- music: `assets/music/<mod>_<name>.mp3|flac` allowed for a mod (the game's own formats; size caps, the decoder
  behind the same bounds and fuzz rules as Z's readers), a `music` descriptor giving each track a number in the
  mod's own range, `music_track` of the mod's own maps may name it; a mod never replaces a shipped track;
- loading pictures: a mod's own maps may name their loading pictures (the mod's art under `assets/`, found like mod
  icons, cooked by MT's cook); without them the host continent's stay; CE reuses this for continents;
- ambient sounds: Studio accepts a mounted mod's clip names in `sounds`; an `ambient_sound` addition for shipped
  maps (through the scene's list, saved-state identity unchanged: check); `oymap mod check` rules; the example gets
  shore waves on the isle and a hum in the ossuary, a track and a loading picture of its own;
- docs: MAPS.md and TEXTURES_AND_PROPS.md sections, NAMED_MODS, the root's "What a mod can do"; tests: unit tests per
  descriptor and refusal, a scenario entering the map (track and picture asserted by name; ambient sounds checked
  with `OPENYAMM_AUDIO_TRACE=1` in a game run, since headless scenarios play none).
After EF-B (the loader files and the catalogue are serial) and SP (Studio); before the example's 1.1.1 release if
it lands in time, else the example parts ship in the next release.

**Review fixes (added 2026-12-20, from five Astra reviews the user asked for):** each accepted finding, its evidence
and its owner are in [reviews_astra/FINDINGS.md](reviews_astra/FINDINGS.md); the owner confirms a finding in the code
before fixing it and adds the regression test the finding names. Four packages:
- **EF Engine fixes** (game/content, GameDataLoader, MapAssetLoader, SaveGame; starts after MT, which changes the
  installer and the fingerprint). Owns `ContentModInstaller.*`, `ContentModSelection.*`, `ContentModTables.cpp`,
  `ContentTableComposer.cpp`, `MapScriptSources.cpp` for its duration.
- **SP Studio and modder path** (openyamm-studio mod commands and scaffold, the commands in devdocs/modding/).
- **RX Registry** (the openyamm-mods repository; the add-on listing's installer half goes to EF).
- **RT Test hardening** (scenarios and unit tests only; a test that fails on a real bug hands it to EF or SP).
EF is split in two that run side by side (orchestrator, resume of 2026-12-20): **EF-A** install, lifecycle, saves and
the Mods screen (`ContentModInstaller.*`, `ModsFolderState.*`, `GameRestart.*`, `ModsScreen.*`, `ModsPageText.*`,
`ModRegistry*.*`, `SaveGame.*`; findings R1#1, R1#2 save half, R1#9, R1#10, R2#8, the add-on listing files, R4#6
Browse half) and **EF-B** data model, loader, maps and scripts (`ContentModManifest.*`, `ContentModSelection.*`,
`ContentModTables.*`, `ContentTableComposer.*`, `ContentModTableCatalog.cpp`, `ContentModCharacters.*`,
`ContentModHandIns.*`, `ContentModMapAdditions.*`, `NamedMods.*`, `MapScriptSources.cpp`, `GameDataLoader.*`,
`MapAssetLoader.*`; findings R1#2 selection half, R1#3-R1#8, R1#11, R1#12, R4#5, R4#6 manifest half, the facing bug).
- **VR Versions a save needs (R4#3; after EF-A, which owns the installer).** Saves require exact versions and
  fingerprints, the installer keeps one previous folder, and Browse takes the newest release, so a player with
  campaigns on three releases of a mod is stranded after the second update. To build: the installer keeps every
  installed release that some save still names (an archive beside `mods/.previous/`, pruned when no save needs it);
  the Load screen's greyed save offers "restore the mods this save needs" and switches the mods folder to that
  exact set and order (restart flow as today); the Mods screen lists the saves an update or a removal would affect
  before it acts. Tests: A, then B, then C installed, then load a save made on A; removal with a dependent save.
  Arbitrary migration between versions stays out.
Then X and Y as planned, with Y's additions in FINDINGS.md (Windows registry transport, the long fuzz run, Android
lifecycle). Wave 8 changes: CI needs eligibility by saved-state compatibility (R4#1); a minimal continent fixture
before CG (R4#9).

**Wave 8: continents from mods (added 2026-12-20, user request; design accepted the same day):** a content mod may
provide a whole continent hosted by a shipped world (mm6, mm7, mm8 or xeen; mm9 once Map Studio has its MM9 profile), reached from New Game (a strip under the cards),
Town Portal (an "Other continents" button under Web of Worlds) and the pedestal ("Other continents..." beside Close);
not in the Web of Worlds. Design, inventory, mockups and the packages CA-CI:
[MOD_CONTINENTS.md](MOD_CONTINENTS.md) (viewer https://claude.ai/artifact/SFtBXCSof3a2s4GHsKvFQY). Order: CA after V
frees `GameDataLoader.cpp` and R/Q are in; then CB -> CC and CD and CE in parallel; CF after CA; CG (example "Saltwatch
Reach", separate from Bloodmoon Isle) after CB-CE; CI (switching an additive mod on in a game in progress) after CA and
RG3; CH docs with X. About five agent-weeks, re-estimated after C0 (MOD_CONTINENTS "Changes from the Astra reviews").

## Settled with the user (2026-12-20)

1. **Buildings: deferred.** The BModel fragment on a shipped outdoor map (REVIEW_CONTENT P14) is not part of this
   hand-off. An entrance prop with a separate interior covers the need. The plan's step 8 row says so.
2. **The example's monster: the Ghoul recolour.** A "Blood Moon Ghoul" family A, B and C: a mod-owned copy of
   `assets_source/worlds/mm7/models/mm7_m470.glb` with three crimson tiers. No Meshy.
3. **Deferred** (the user left it to the orchestrator; the plan's own rules allow each):
   - symbolic ids: named aliases in the Lua API instead;
   - co-op with content mods: the refusal stays, and the open item goes into `MULTIPLAYER_OPEN_ITEMS.md`;
   - saved deferred Lua text and resuming choices in another language: they move to step 8's "More Lua" row.
4. **The paperdoll bench: rebuild the generator.** `tools/paperdoll_bench/build_site.py` regenerates the layers and
   the ZIP from `assets_dev`, proven against `output/pc_bench/original/` (2026-11-26). Code and hand-made guides are
   committed; the generated art is not. No fetch from the server.

## Hand-over notes from finished packages

Each later package reads the notes addressed to it.

- **E done (2026-12-20).** `tools/install_model.py --mod <mod folder> <source.glb> --world <w>` (`--decoration` for
  decorations, with the winding gate); `cook_models.py --class`. For T: the mod folder is
  `examples/mods/bloodmoon_isle/mods/bloodmoon_isle` (not the example's top folder); the binding names
  `model: assets/models/<name>.glb`.
- **C done (2026-12-20).** `pack.sh` runs without `heavy.sh` (`HEAVY=<GB>` opts in, `PACK_OUT=<dir>`), packs from
  copies under `output/bloodmoon_isle/pack_projects/`, keeps `bloodmoon.lighting` only when the BLV is unchanged.
  Studio's `outdoor_materials.py` is fixed; the example's copy is gone; `studio/*/build/` is ignored.
  - For I: add `oymap mod pack --builds <folder>` (each project's build read from `<folder>/<project id>/`, `--build`
    building there with `--mount`), then simplify `pack.sh`. If `mod install` stops enabling mods, give the named
    layout an enable command (`oymap mod enable` handles merged installs only) and fix the example README's "Play it".
  - For X: `devdocs/modding/MAPS.md` still names `level_generation/projects/bloodmoon/lighting.json` (now
    `studio/house/lighting.json`) and calls `outdoor_materials.py` broken; `devdocs/modding/README.md` gives
    `--set debug.console=true` as a game flag, which only `tools/run_game.py` accepts (the game reads `[debug]
    console = true` from `settings.ini`).
- **A done (2026-12-20).** `LuaStateOwner::removeCodeLoading()`, `setInstructionBudget`, `openEventLibraries()`
  (event states: no `load`, `loadfile`, `dofile`, `require`, `string.dump`; text chunks only; 100 million
  instructions per outermost call). Actor behaviours use `removeCodeLoading()` too (done by the orchestrator).
- **B done (2026-12-20).** API for later packages:
  - For H: replace the inline numbering in `GameDataLoader.cpp` (about lines 1639-1669) with
    `numberContentModMapAdditions(set)`, which fills `eventIds` and `groupIds` (actor groups 30000-32767) and
    returns problems.
    - `item_effects`: compose on empty rows, fill `ContentModItemEffectProfileColumn` and the item's column 25 with
      `contentModItemEffectProfile(mod, item)`, then feed `composeKeyedAppendTableRows` with the mod's items range.
    - `kill_credits`: read by `ContentModKillCredit*Column` into `ContentModKillCredit`, give each an event from the
      62000 band, and append `contentModKillCreditsLua(credits)` to the mod's own map script.
    - Check houses' `type_index` against the composed house rules.
    - Call `contentModOwnedRecordProblems` where the selection is checked, if B did not already wire it (verify).
  - For G: add `group` to the kill hook context (generated hooks test `context.group ~= G or not context.byParty`).
  - For Q (`MapAssetLoader.cpp`): set `actor.group = set.groupIds[i]` for added actors, and use
    `contentModYawUnits`.
  - For M, O, Q, J: `ContentModBinding{kind, path}`, `manifest.findBinding(kind)`,
    `resolveContentModAssetPath(modId, path, error)`; nothing reads binding files yet.
  - Optional cleanup for whoever next owns `ContentModTables.h`: an enumerated field type, so that
    `content_flags` is checked by the field rather than by the catalogue.
- **F done (2026-12-20).** `tools/paperdoll_bench/` (sources only; `build_site.py` regenerates layers, ZIP and guides
  from `assets_dev`, byte-identical to the 2026-11-26 copy under the old table except repainted icons);
  `test_site.py` passes on the local build; PCS_AND_PAPERDOLLS.md rewritten for it.
  - For X: `devdocs/modding/README.md`'s hosted-bench line points at the local bench;
    `level_generation/ui/mm6_heather_pc_20261217/README.md:28` still says `output/pc_bench/site`.
- **D done (2026-12-20).** The linked scripts and playbooks find the repository root themselves; `libpath.sh`
  stops with a pointer to MONSTERS.md "Donor animations" when `anim_library/` is missing.
  - For X: drop `devdocs/modding/README.md`'s "hard-code `/home/pjasicek/github/OpenYAMM`" paragraph and
    `PCS_AND_PAPERDOLLS.md`'s "It hard-codes our checkout path in `REPO`" sentence (F may already have touched the
    latter). `/snap/bin/blender` stays hard-coded in the `rebuild.sh` files; say "Blender on PATH or edit
    `rebuild.sh`" in MONSTERS.md.
  - For Y (C's note): REVIEW_DOCS section 5 lists `studio/isle/terrain_materials.py`, which no longer exists. The `notes:` of
    `studio/house/project.yml` still mention `level_generation/projects/bloodmoon` (left so the build stays identical).
- **H done (2026-12-20).** `composeMapLuaSource` (B3), `numberContentModMapAdditions` wired, mod items `NoRandom` +
  package = mod id (each gameplay mod is now a known save package at its `save_schema`), `item_effects`,
  `kill_credits`, house `type_index` check, B15 preflight; `tests/ContentModLoaderTests.cpp`. No picker bypasses
  `NoRandom`.
  - For Q: `MapAssetLoader.cpp` must set added actors' groups (`actor.group = set.groupIds[i]`), or kill hooks
    never fire in play.
  - For O or whoever owns it: `HouseServiceRuntime.cpp` shop stock checks `NoShop`, not `NoRandom`, and weights
    any Mscroll named "... Recipe", so a mod's recipe scroll could appear in an alchemist's stock.
  - Step 5 boxes stay unticked: box 1 needs Q (ring icon and ground model) and U; box 2's kill credit needs Q and G.
- **G done (2026-12-20).** `Party::planItemTake`/`applyItemTake`; `_ContentHandIn(Ready)` check and take through one
  plan, reward only after the take; success line + quest sound; `_ModText` stub with contexts
  `hand_in:<topic>.text`, `npc_text:<id>.text`; `questHandIns` metadata generated from the hand-in record; `group` in
  both kill paths; `quest_marker` scenario assert; `tests/ContentModHandInTests.cpp`. Unit 3835/3835.
  - For H follow-up (small, orchestrator): pass `topic->textId` as a fifth field at `GameDataLoader.cpp:1253` so
    topic answers get their `npc_text` context.
  - For I/V: the journal map finds doors only through `enter_house` context actions declared by a map script; Studio's
    generated scripts (`OutdoorBuild.cpp`, `IndoorBuild.cpp`) declare none, so Vela's door shows no `?` on the map.
  - For K: document the `quest_marker: {npc | house, state, map_door}` assert.
  - A real "reward waits" test needs full packs with undroppable items; not covered.
- **W done (2026-12-20).** No engine change: the game already reads a mod map's `.lighting`, `.lamps` and
  `.landshade` from the mod's `maps/` (`MapAssetLoader::findMapFile`). Profile `studio/isle/lighting.json` (from
  `mm6_oute3.yml`, sun azimuth 150 at 35 degrees, energy 3.0, decoration shadows); `bake.sh isle|house` bakes through
  `tools/heavy.sh 16` into `studio/<project>/bake/`; `pack.sh` step 4 runs the new `tools/lighting/mod_bakes.py`
  (fresh bakes copied into `maps/`, a stale one removed, the changed files and the `bake.sh` command printed, exit 1;
  `tools/lighting/test_mod_bakes.py`). Dungeon bake reproduced byte-identical. Tour shots checked by the
  orchestrator: `output/bloodmoon_isle/bake_w/after/`. Limit: one fixed sun (morning shadows fall east).
  - For MT: `.cook/` inside a mod gets the mod refused; the demo's `pack.sh` (scaffold) has no bake step.
- **V done (2026-12-20).** Ghouls on the mod's own maps (encounter slot 3 on the isle and round the idol in the
  dungeon), Abbot Corvin (a named tier C, `placed_monster_names` 2001) in the ossuary; on Evenmorn only the altar,
  brazier and campfire stay (the "addition on a shipped map" example); sky and `maw_items` bindings;
  `scripts/revenant.lua` (observer on Corvin's death, QBit alias `revenant_destroyed`, the howl, a status line);
  Studio's outdoor build declares a door's house (journal `?`); the dungeon re-baked; Czech 82/82; README and listing
  rewritten; `pack.sh` stages the mod into the build mount first. Bloodmoon Isle 1.1.0 released, reviewed by the
  orchestrator (fresh download, sha256, `mod check` clean, Lua read) and published (registry #7, live index lists
  1.1.0, 1.0.1, 1.0.0).
  - Fixed by the orchestrator after V: Sister Vela had a man's portrait (1153 -> 791, ships in 1.1.1);
    `ModsPageTests` checks the example's listing by presence, not counts; MAPS.md's bake stage root `assets`.
  - For MT: `oymap mod new`'s `pack.sh` lacks the `mod stage` step. For X/CF: `oymap edit` reads no mount (edits
    naming mod monsters need `--allow-issues`). The isle audit's five errors are on the boat copied from Evenmorn
    (Evenmorn's own boat has the same overlaps).
- **SF done (2026-12-20).** `oymap_tests` 602/602. Studio's mod.yml schema matches the game's parser (`scripts`
  entries as a path or `{file, map}`, `writes_qbits`, `aliases`; `propertyNames` support in `core/Schema.cpp`);
  `ContentModTests` checks the example by name, not by counts; `ModReleaseTests` zips a copy, not the live folder.
  `oymap mod zip` was already reproducible. A `pack.sh` run rewrites the maps and the lighting bake, so a release ZIP
  must come from the final pack.
- **MT done (2026-12-20), but for the 1.1.1 release.** The orchestrator postponed the release until EF and SP land,
  so that one release carries everything; the example is still 1.1.0. `tools/cook_mod.py <mod> [--verify|--force]`
  cooks both profiles, incrementally: the models `install_model.py --mod` staged (it cooks both itself now) and
  portrait face sets of 40 or more frames, one atlas each. Desktop textures stay in `assets/`; Android's go to the
  mod's `cooked/android/assets/` at the same paths (`engine/ModFileRules.h` allows only `.oytex` there), and the
  game on Android reads that file in place of its counterpart, never a BC texture. Receipts and staged sources are in
  `<mod repo>/.cook/<id>/`, never in the mod (`.cook/` inside a mod is refused like any stray file). The save
  fingerprint is the same on both platforms and for a ZIP. `oymap mod check` refuses a half or stale cook and notes
  PNG art with its cost (`ModCheckReport::notes`, `note:` lines); `oymap mod zip` refuses the same and ships a face
  atlas with its first frame only. The scaffold's `pack.sh` cooks, stages the mod and checks the bakes; `oymap mod
  new` also writes `bake.sh <project>` (it reads the map, world and kind from `project.yml` and finds the core as
  `pack.sh` does), and `sync_demo_repo.sh` copies it into the demo. Tests: `tests/ContentModCookTests.cpp` (5),
  `openyamm-studio/tests/ModCookCheckTests.cpp` (4: half cook both ways, stale overlay, profile swap, PNG notes,
  face atlas), `oymap_tests` 612/614 (the two failures in SP's new `ModPathTests.cpp`, in progress). Checked in a
  modder's layout under `output/` (the sync's result, the core linked as `../openyamm`): `pack.sh`, `bake.sh house`,
  `bake.sh isle`, `pack.sh`, `mod check` clean; the maps and the dungeon's bake came out byte-identical to the
  example's, the isle's outdoor bake from the same recipe differs in its bytes (Cycles; `mod_bakes.py` found it
  fresh). Docs: `devdocs/modding/README.md` step 7 and the bake commands in step 4, `TEXTURES_AND_PROPS.md` "Cooking", `PCS_AND_PAPERDOLLS.md`, `NAMED_MODS.md`
  "The Android overlay".
  - Fixed on the way: `ModReleaseTests` compared an installed ZIP with the whole source folder; it now leaves out
    the frames an atlas covers.
  - Open, the 1.1.1 release (after EF and SP), in this order: (1) `mod.yml` to 1.1.1, with the pins in
    `tests/scenarios/mods/{bloodmoon_isle,check_template,content_maw,content_two_mods_order,content_two_mods}.yml`
    and line 115 of the example's `README.md`; (2) `tools/cook_mod.py` on the example and every mods scenario;
    (3) `oymap mod zip` twice, equal SHA-256; (4) `sync_demo_repo.sh` into the demo checkout; (5) commit and push the
    demo (the user is the sole author); (6) `gh release create v1.1.1` with the ZIP (notes: Android cook, Sister
    Vela's portrait 791, W's outdoor bake, plus what EF and SP change); (7) `tools/mod_submit.py`, never approve or
    merge. The sync carries W's files: `studio/*/lighting.json`, `studio/*/bake/*`, the READMEs, the mod's
    `maps/bloodmoonisle.{lighting,lamps}`.
  - Open, the user: a real Android check. `tools/cook_android.sh`, a release APK on a device, install the 1.1.1 ZIP,
    enable the mod, look at the Ghoul, the altar, the blade on the ground and Ysolde's face.
  - For RX: in `openyamm-mods` (uncommitted, not pushed) `tools/cook_check.py` and its call in
    `tools/registry_lib.py` `check_release_zip` refuse a half cook, a profile swap, a stray file under `cooked/` and
    a missing atlas from the ZIP alone. `REVIEW_AGENT.md` step 5.1 needs one sentence: `oymap mod check` now carries
    the cook refusals and `note:` lines; notes never block a release.
  - For X: MAPS.md "Lighting" names only the example's `bake.sh`; a modder's is `bash bake.sh <project>`. The
    example's `studio/isle/README.md` and `studio/house/README.md`, copied into the demo, give the bake and pack
    commands by their core paths (`examples/mods/bloodmoon_isle/...`).
  - For EF: MT's only line in `GameDataLoader.cpp` is the `modIconExists` lambda (it counts atlas frames).
    `content_mod_maw_failure` crashed once at step 24 (a load after a refused MAW load) and passed twice after: not
    looked into.
- **DM done (2026-12-20).** As built: an outdoor decoration whose binding says `collision: mesh` gets the polygons
  `tools/cook_model_collision.py` cooked from its GLB's `collision_*` nodes (`asset.extras.openyamm_collision`; caps
  512 per model, 8192 per map, 3-32 corners, no degenerate polygon) in place of its cylinder:
  `game/outdoor/OutdoorDecorationMeshCollision.*` places them with the renderer's own placement
  (`game/maps/DecorationGroundPlacement.*`, shared with Studio's `collision: model` and audit) as invisible faces
  under model index `0x60000 + entity`, split into floors, walls and ceilings like BModel faces, after the BModel faces
  in party and actor movement, projectiles, line of sight and path maps (cooked navigation too); a hidden decoration's
  faces go untouchable and the path maps are rebuilt. Indoor maps, `mount: wall` and `swing` are refused (game
  preflight and `oymap mod check`). Tests: `tests/DecorationMeshCollisionTests.cpp` (7), fixture
  `tests/scenarios/mods/fixtures/content_walkable/` and `content_walkable.yml` (arch, tower, bridge deck, hide and show
  through `evt.SetSprite`, save and load, arrows, a goblin pathing round). Docs: `TEXTURES_AND_PROPS.md` "Walkable
  decorations (collision meshes)", `NAMED_MODS.md`.
  - Cost (7out02, the party at the fixture's gatehouse, isolated minimized runs with vsync, 12 s after a 5 s warm-up,
    6 alternating runs each, medians [min..max]; the fixture's two models carry 16 and 21 polygons): the decoration
    collision stage of the map load 1.20 ms [0.72..1.44] without the mod, 2.90 ms [2.04..3.27] with it; world
    movement per update 86.5 us [58.5..99.5] against 86.0 us [60.5..112.5], gameplay update 1038 us against 1032 us,
    no difference within the noise. Nothing shipped changes: the same build without the mod against the build of
    2026-12-19 before DM (`fa438d1080`) gives a collision stage of 1.20 ms against 1.62 ms and world movement 86.5 us
    against 90.3 us. The whole map load (2.6-4.3 s per run) and actor AI vary by 30-50 % between runs on this shared
    machine, so only the stage times and medians mean anything; the logged frame time is vsync-bound (16.4 ms).
  - Open, the user: frame rate with `--visible` and vsync off on a quiet machine.
  - For EF-B: mod additions write a decoration's facing in `contentModYawUnits` (2048 units) in `MapAssetLoader.cpp`
    `appendContentModAdditions`, but decorations read degrees (the fixture uses facing 0).
  - Later: our own 3D decorations can opt in with `collision: mesh` after a cook; the geometry-only
    `movement_segment` replay does not refresh hidden decorations (cylinders neither; predates DM).
- **S done (2026-12-20).** `character_data` and `roster` descriptors (`game/content/ContentModCharacters.*`, a
  `characters` id range), `recruit:` on hand-ins through `recruitRosterAdventurer` (also the MM8 join offer now; a
  full party or Solo sends the adventurer to the Adventurer's Inn), `Party::recruitRosterMember` applies the
  portrait's face, sex and race, a missing face frame shows frame 01. Example: Ysolde (roster and character 7001 on
  the 7pc07 body, NPC 7002 in Evenmorn's tavern, 56 Codex frames, route in `source/portraits/`).
  `tests/ContentModCharacterTests.cpp`, `content_recruit.yml`. Shots checked by the orchestrator:
  `output/bloodmoon_isle_portrait_tour/`.
  - Open: a mod's own NPC dialogue picture (numbered game icons); the character screen draws the body's own head;
    the hurt frame and the Adventurer's Inn face fallback not seen on screen.
  - Found: Studio's `oymap_tests` 5 assertions (example counts, schema for R's `scripts`/`aliases`,
    `report.languages`, and the release ZIP not reproducible): sent to a small Studio fix package (SF).
- **RG3 done (2026-12-20)**, with the game halves of RG4 and RG5: `game/mods/ModRegistry.*` (index, signature slot 3,
  host rules, compatibility, sort), `ModRegistryClient.*` (fetch only on the player's request, cache in
  `mods/.registry/`, PNG pictures capped, https + allowed hosts with redirects checked by hand, `.part` download,
  size and SHA-256 before `ContentModInstaller`; the mod stays off), the Browse tab in `ModsScreen`, console `mods
  registry check|list|install|fixture`, `tests/ModRegistryTests.cpp`, `registry_install.yml`. Captures in
  `level_generation/ui/mods_page_20261220/native/captures/2*.png`, `3*.png`.
  - Likes drawn with the brass thumbs-up (`engine/hud_x2/menus/omenu_glyph_like.png`, made by
    `level_generation/ui/mods_page_20261220/native/make_like_glyph.py`); "Like or comment on the website" and
    "Comment on the website"; new texts in `engine.pot` (no `update` run). Checked by the orchestrator.
  - Open: required mods are listed, not installed along; `stats.json` unread (likes and downloads from the signed
    index); Windows redirects untested; no network on Android and iOS (the tab says so).
- **T done (2026-12-20).** In `examples/mods/bloodmoon_isle/source/` (rebuilt by `build.sh`, README there): Blood Moon
  Ghoul A/B/C (monsters 20401-20403; `mm7_m470.glb`, one shared texture set + region mask + per-tier ramps; rows
  454-456 tuned to levels 10/14/18, Moonstone drop), Moonsilver Blade icon and ground model (Iron Longsword
  recoloured), Blood Moon altar (decoration 5001, MM7 orb pedestal; winding 0), Howl (sound 38001, deterministic).
  Placed for now by additions on `out09` (altar, a tier C, a spawn of four): additions do not apply to a mod's own
  new maps. Shots checked by the orchestrator: `output/bloodmoon_isle/review_t/`.
  - For V: Ghouls on the isle and a group in the dungeon through the Studio projects, one tier C with a boss name;
    sky binding; Ghoul and altar checks in `bloodmoon_isle.yml` (then step 9 box 1); the example README (no longer
    "no monster of its own"; files `source/`, `models/`, `world_items/`); whether `sync_demo_repo.sh` copies
    `source/` (`source/portraits/` holds S's Codex logs); the demo repo has T's sync uncommitted; bump and release.
    Consider moving the out09 additions to the isle or keeping one as the "addition on a shipped map" example.
  - For X: `ContentModTableCatalog.cpp:868` `aware_sound` help says "when it notices the party", the game plays it
    while idle. The howl is unproven in play (headless runs count no monster sounds).
- **R done (2026-12-20).** Contract `game/events/ModLuaApi.yml` (embedded by `cmake/EmbedModLuaApi.cmake`; `oymap
  event-functions --mod`, `script-reference`, `mod check` read it); one environment per mod
  (`game/events/ModLuaSandbox.*`, 32 MiB growth, 64 queued effects per call, a failing handler is logged once and off
  until the map reloads); QBit writes only own or `writes_qbits:` with a reason; `aliases:` for `mod.item("seal")`;
  observers map enter/leave, monster killed, topic, time of day in enabled order; `scripts:` wired; `tr()` through
  the mod's catalogue; nil handlers accepted (Studio's name-only events). On a mod's own map the generated additions
  run first, then the mod's map script. `tests/ModLuaApiTests.cpp`, `content_lua.yml`.
  - Open: an `item_picked` observer (no pickup hook exists), the NPC in the topic payload, Studio still writes
    `RegisterMonsterDamageHook`, `evt.SetHookDamage`, the `PlayerBit` family and `evt.AskQuestion`, outside the
    contract (`mod check` flags the `evt.*` ones): for V when the example uses them, else Y's release criteria.
  - For X: `game/ui/ModsPageText.cpp` still has a Scripts refusal sentence that can no longer show.
- **BF done (2026-12-20).** (1) `GameMechanics::resolveCharacterDisplayedActualPrimaryStat` returns the sheet's value:
  the event variables ActualMight..ActualLuck counted worn-item bonuses twice (they are in `magicalBonuses` already)
  and skipped ageing. Shipped behaviour changes: stat checks in MM6 outd1, oute1, oute3, outd3(_mmmerge), 6d09,
  pyramid, MM9 guberland, thjorgard, the Xeen hooks and Global.lua's stat games no longer pass on a doubled item
  bonus; Summoner pets' Intellect/Personality inputs drop for wearers of such items. (2) Scenario key `mods.extra:`
  replaces the fixture symlink. (3) The three BMP loads checked (`Engine::bmpHeaderWithinLimits`); I added the same
  check to `SavePreviewImage::decodeBmpBytesToBgra` (shared saves; `std::abs(INT_MIN)` and wrapping row arithmetic)
  with a regression case.
- **Q done (2026-12-20).** Mod icons in `assets/icons/` and `assets/icons_x2/` (named `<mod>_...`, never replacing a
  game icon; `GameDataLoader::bindContentModItemArt`), `item_models` binding (`world_items/items.yml`; without a model
  the item lies as the loot satchel), `tools/item_model_shapes.py --mod`; additions `chest` (fixed items, random
  slots, traps), `item`, `spawn` (1-16 of a picture or a family, mod monsters too), actor groups set, ground height
  from `at: [x, y]`, indoor additions by sector, destination checks, hints through `_ModText`.
  `tests/ContentModMapAdditionTests.cpp`, `tests/scenarios/mods/content_map_operations.yml`.
  - For T (Moonsilver Blade 14001): `assets/icons_x2/bloodmoon_isle_moonsilver.png`, `picture:
    bloodmoon_isle_moonsilver` (check `equip_x`/`equip_y`), keep `sprite: 1`, cook the model with
    `install_model.py --mod` (flat, origin at the footprint's centre), `world_items/items.yml` (`schema:
    openyamm.itemModels.v1`, length and bounds from `item_model_shapes.py --mod`), binding `{kind: item_models, file:
    world_items/items.yml}`.
  - For X: the items `picture` help in `ContentModTableCatalog.cpp` should mention mod icons; the "waits for package
    Q" comment in `content_kill_credit.yml` is stale.
- **U done (2026-12-20).** Fixture `tests/scenarios/mods/fixtures/content_two_mods/` (`fc_trader` requires
  bloodmoon_isle: Dagny's Trading Post via a cask door on the isle, the Moonstone Ring with `item_effects` +5 Might
  -2 melee attack given after QBit 140002, a lantern on Evenmorn, `fc_den.blv` with two guards in group 7 and a
  `kill_credits` row); scenarios `content_two_mods.yml`, `content_two_mods_order.yml`,
  `content_two_mods_required_off.yml`, `content_kill_credit.yml`. All 12 mods scenarios pass.
  - Found: equipped item bonuses counted twice in `GameMechanics::resolveCharacterDisplayedActualPrimaryStat`
    (event ActualMight..ActualLuck, `evt.Cmp` in shipped scripts too); the fixture used a symlink to the example;
    sent with Z's three BMP loads to a small fix package (BF).
  - For Q: `appendContentModAdditions` (`MapAssetLoader.cpp` ~4248-4271) must set `actor.group`; the kill-credit box
    waits for it. Hand-ins that clear no QBit get no quest marker (`ContentModHandIns.cpp:99`), by design for now.
- **MC done (2026-12-20).** Ten `finish.*` rules in `oymap audit --dressing` (`openyamm-studio/core/Audit.*`): sunk
  (the only error: a decoration half its height, at least 24, under the floor), floating, narrow, fire_in_way,
  overlap, monster_in_geometry, monster_off_floor, unreachable (walk and solve both miss it), slope, water; findings
  carry an `object` field. `openyamm-studio/tests/FinishAuditTests.cpp` (11 cases). Shipped MM6-MM8 maps: 0 errors,
  547 warnings (slope 124, unreachable 288, water 91 mostly sea creatures, monster_off_floor 26 cannot tell flyers).
  `devdocs/modding/MAP_FINISHING.md`. The example's maps had nothing to fix.
  - Later: teach `monster_off_floor` which monsters fly, and `water` which live in water, to cut false warnings.
- **RM done (2026-12-20).** Bindings `maw_items` (`rulesets/maw/items.yml`, the worlds' `item_bases.yml` format) and
  `maw_balance` (`rulesets/maw/balance.yml`, the worlds' `balance.yml` format), only for the mod's own items, maps and
  monsters, checked under MAW at preflight whatever ruleset is on. Derived defaults in
  `game/content/ContentModMaw.*` (game and `oymap`): plain equipment borrows the nearest MM6-MM8 base of the same
  slot and skill; artifacts and relics get MAW's level-scaled budget (3 units over their Standard bonuses, relic
  drawbacks as negative shares; Spirit resistance and drawback-only items refused); new maps take the lowest band of
  the maps leading to them; mod monsters follow the band; Austerity treats mod artifacts like shipped ones. Console
  `ruleset mod <id> [power] | <map>`; the Emerald of Power no longer upgrades into NoRandom items. `oymap mod check`
  prints `MAW:` lines. `tests/ContentModMawTests.cpp`, `tests/scenarios/mods/content_maw.yml`. Docs:
  `MAW_MOD_AUDIT.md`, `devdocs/modding/RULESETS_MAW.md`, `devdocs/maw/HANDOFF.md` section 0.9.
  - For V: `rulesets/maw/items.yml` with `bases: {14001: [3.5, 3, 0, 0, 0]}` (plain base, not an artifact) and the
    binding `{kind: maw_items, file: rulesets/maw/items.yml}`.
  - Later (MAW extras, from the audit): mod halberds (~0.5 d), a regeneration column in `item_effects` (~0.5 d),
    special powers for mod artifacts (0.5-1 d), mod maps in the dimension pool (~0.5 d). Out of scope like MM9 and
    Xeen: flight maps, arena and rift pools, promotions, MAW's monster AI patch.
- **O done (2026-12-20).** `sounds` (range, >= 30000, mod-prefixed name, `assets/audio/<name>.wav`, no game number or
  clip name) and `decorations` (past the engine table, mod prefix, own sprite range >= 30000) descriptors;
  `decoration_models`/`indoor_decoration_models` bindings; NoRandom mod items kept out of shop stock;
  `tests/ContentModSoundTests.cpp`, decoration cases in `WorldDecorationTests.cpp`,
  `tests/scenarios/mods/content_deco_sound.yml`. Not covered: mod voices and music, a decoration's own `sound`
  column, literal `SetSprite` names in mod Lua.
  - For T: ranges (decorations past 673, sprites and sounds from 30000, clear of MM9 50000-59999, Hesper
    60000-61999, Xeen 62000-63999), rows, binding `{kind: decoration_models, file: models/decorations.yml}`, WAV at
    `assets/audio/bloodmoon_isle_<x>.wav`; a BLV entity's script event is at offset 0x16.
- **P done (2026-12-20).** `game/ui/screens/ModsScreen.*` + `assets_dev/engine/ui/menu/mods.yml` (Installed tab;
  Mods row between Multiplayer and Settings with restart mark / refused count; "Mods changed. Restart now?" on
  Continue, New Game, Load Game, Multiplayer); `game/app/GameRestart.*`, `game/content/ModsFolderState.*`,
  `game/content/ContentModListing.*` (`example: true` badge and line; unknown keys ignored), refusals as
  `{code, args}` (`game/ui/ModsPageText.*`), save version 237 with the mods in the summary (236 loads), greyed
  loads with Open Mods. `tests/ModsPageTests.cpp`. Tours in `level_generation/ui/mods_page_20261220/native/`.
  Install from file hidden on Android and iOS. Also added `moveNamedMod`, `removeContentMod`,
  `readContentModPackageFiles` to `ContentModInstaller`.
  - User feedback 2026-12-20, done: the panel art grows with the extra row (`stretchDesignElementBand` stretches the
    plain middle band only; `main_menu.yml` panel at 184, 259.53 tall, rows 28.5 apart); "Find more mods at
    {site}" opens https://mods.jasicek.net/ (dialog with the address if `SDL_OpenURL` fails); text pass: body
    contrast 5.5-12.8:1, nothing below Settings' smallest size, checked at 1600x900, 1920x1080, 2560x1440,
    2400x1080 (no real Android run).
  - For RG3: the Browse tab goes beside Installed in `ModsScreen`.
- **MF done (2026-12-20).** Modder layout (core and mod repo side by side), `oymap mod new|zip`
  (`openyamm-studio/core/ZipWriter.cpp`, deterministic), `tools/mod_submit.py`, `sync_demo_repo.sh`, demo repo a
  GitHub template with release v1.0.1 (registry PR #5 from issue #4), `example` flag in schema, site and index;
  `devdocs/modding/README.md` is the 14-step cold-start root; `AGENTS.md` and `README.md` point at it. Proven by a
  fresh agent.
  - For X: `devdocs/NAMED_MODS.md` says "Steps 1 to 5", its Saves section contradicts the root, `preview` not marked
    required; `tests/scenarios/README.md` uses absolute fixture paths.
- **I done (2026-12-20).** `game/content/ContentModInstaller.*` (folder or ZIP, one root `mod.yml`, safety refusals
  before writing, `mods/.staging/`, publish by renames, `mods/.previous/`, `--rollback`, never writes `enabled.yml`;
  the catalogue skips dot folders; the folder reader and enabled-list functions moved here from `NamedMods.*`).
  `oymap mod check|stage|pot|enable|disable`, `install --rollback`, merged layout refuses format 2, pack writes only
  marked files (`--replace` otherwise), `--builds`, sky row with `version: 1`, terrain materials;
  `tools/l10n.py --mod`; `tests/scenarios/mods/check_template.yml`; `pack.sh` is one `mod pack` call. Studio 586/586,
  unit 3844/3844, mods scenarios 7/7.
  - For Y: the release-cooked test and an RPC handler for check (step 7 box 1 open).
  - For V: add the sky binding to the hand-written `mod.yml`; README Files tree and the "cannot carry sky.yml"
    sentence are stale.
  - For P/RG3: use `ContentModInstaller` for Install from file, the dropped ZIP and downloads.
- **N done (2026-12-20).** `engine/ModTextCatalogs.*` reads `languages/<lang>/text/mod.po` per mod; `localizeOwned`
  and friends in `engine/Localization.*`; owner index built in `GameDataRepository::bind` from provenance; contexts
  are `ContentModFieldOrigin::textContext` (`item:14002.name`, `npc:7001.title`, `qbit:140001.text`,
  `hand_in:61003.text`, `map:<stem>.name`); about 25 display sites; `_ModText` real. Add-on beats the bundled
  catalogue (CONTENT_MODS.md rule; two disagreeing add-ons are both skipped). Proven in a Czech desktop tour.
  - Follow-up done: add-ons go to `GameDataRepository::setContentModTranslations` (never the loader, the save
    record or the fingerprint); four map and house name sites in `GameApplication.cpp` localized.
  - For Q: wrap entrance hints in `_ModText(mod, "map_addition:<stem>/<id>.hint", hint)` in
    `ContentModMapAdditions.cpp`.
  - For R: `tr()` in mod Lua needs owner tracking. Not covered: placed monster names, boat destinations,
    `Party.cpp:2229`.
  - For V: ship `mods/bloodmoon_isle/languages/cs/text/mod.po` from `oymap mod pot` (N's starting file:
    `devdocs/plans/modding_finish/handover/bloodmoon_isle_cs_start.po`; delete it once V ships the real one); msgids must equal the composed
    English exactly. Headless scenarios always run in English, so the Czech check is a tour.
- **M done (2026-12-20).** `monster_stats`, `monster_descriptors`, `monster_drops` descriptors (append-only; drops keyed
  by monster and item); `checkContentModMonsters` in play and preflight (pairing, picture = internal name, range,
  aligned A/B/C families, missile, model binding, drop owners, encounter tiers); relations/modifiers/shields over the
  mod's monster range; mod `actors.yml` binds only its own monsters, no `scale_reference`, paths through
  `resolveContentModAssetPath`, `actor_sounds` joins; preflight loads each model. Scenario
  `tests/scenarios/mods/content_monster.yml` with fixture `tests/scenarios/mods/fixtures/content_monster/`.
  - Not covered: effect ids checked only at map load (a bad one quits); donor sprite names unchecked; generated
    encounters and attacks untested; `--headless-validate-actor-models` ignores mods.
  - For T (Ghoul): idRanges monsters on 3k+1; three stats rows copied from 454-456 with pictures `Bloodmoon Ghoul
    A/B/C`; descriptors with matching `internal_name` keeping donor sprites `7m471*`, `m472*`, `7m473*` (quote any
    `null`); `models/actors.yml` copied from `worlds/mm7/models/actors.yml:930` with `model:
    assets/models/bloodmoon_ghoul.glb`, skins `bloodmoon_a/b/c`, `scale: 114.5`; binding
    `{kind: actor_models, file: models/actors.yml}`; a dropped item needs a ground `sprite`.
- **J done (2026-12-20).** `readContentModSkyTexts` (SkyPresets), `SkyRenderer::setContentModTexts`, handed over in
  `GameApplication::loadGameData` (a failure refuses the selection) through a setter in `OutdoorGameView`. Binding
  `{kind: sky, file: rendering/sky.yml}`; the file needs `version: 1`; map rows only for the mod's own new maps; no
  `aliases`; textures only under `engine/rendering/sky/`; names compared without case.
  - For V: add the binding and `version: 1` to the example (checked by hand: the isle draws `ashen`).
  - For I: pack writes `version: 1` and `file:` (sent to I).
- **K done (2026-12-20).** `tests/scenarios/README.md` "Mods" section; `tools/run_game.py --mods <folder>` copies the
  folder into the isolated run's user data (the game has no mods-folder setting); `tools/RUN_GAME.md` "Mods".
  - For I: the example README's "Play it" text (sent to I).
  - For X: K edited only the "Desktop look" bullet and the console line in `devdocs/modding/README.md`.
- **L done (2026-12-20).** `level_generation/ui/mods_page_20261220/` (4 screens, 25 states, viewer, check),
  artifact https://claude.ai/artifact/X5zer3qYTK88jnpVTSZzrT. Open for the user: Mods button placement, a like glyph
  image, touch-size order controls.
- **RG2 done (2026-12-20), with RG4's CI half and RG5's site half.** Live at https://mods.jasicek.net/ (GitHub Pages,
  HTTPS enforced; DNS CNAME at WEDOS). Repos `pjasicek/openyamm-mods` (entries, issue-form bot, `check.yml`,
  `publish.yml` signing in the `publish` environment with the user as required reviewer, `comments.yml`,
  `REVIEW_AGENT.md`) and `pjasicek/openyamm-mod-bloodmoon-isle` (release v1.0.0, the first entry, dogfooded through
  the form). Index key slot 3, public key in the registry's `keys/mod_registry_ed25519.pub`, private key in
  `~/openyamm-keys/mod_registry_ed25519` and the environment secret. Ratings service dropped for GitHub likes
  (MOD_REGISTRY.md section 5); `tools/mod_ratings/` is not deployed.
  - RG1 files already in this repo: `examples/mods/bloodmoon_isle/mods/bloodmoon_isle/listing.yml`, `listing/*.png`,
    `openyamm-studio/schema/listing.schema.json` (the game ignores them today; the scenario passes with them).
  - For RG3: fetch `index.json` + `index.json.sig` from `https://mods.jasicek.net/`, verify with
    `verifyManifestSignature` against a key list holding only slot 3; `stats.json` (likes, downloads) and
    `comments.json` beside it. Allowed download hosts: `github.com`, `release-assets.githubusercontent.com`,
    `objects.githubusercontent.com`, GitLab and Codeberg release storage.
  - User steps left: install the giscus app on the registry repo; create the `Mods` discussion category.
- **RG3 done (2026-12-20), with RG4's and RG5's game halves.** The Browse tab of the Mods page
  (`game/ui/screens/ModsScreen.*`, `ModsBrowse*` in `ui/menu/mods.yml`), `game/mods/ModRegistry.*` (parse, verify,
  rules), `game/mods/ModRegistryClient.*` (fetch on request, cache in `mods/.registry/`, pictures, install through
  `ContentModInstaller`), console `mods registry ...` (`game/mods/ModRegistryConsole.*`) and
  `Engine::HttpTransport::getWithoutRedirects`. Details in MOD_REGISTRY.md "As built". Unit tests `*mod registry*`,
  scenario `tests/scenarios/mods/registry_install.yml`, tours `level_generation/ui/mods_page_20261220/native/
  run_browse_tour.sh` (live and offline comments; captures 20-32).
  - Counts come from the signed index; `stats.json` is not read. Required mods are listed, not installed with a mod.
  - Not run yet: the WinHTTP redirect path on Windows. Android and iOS have no transport (the tab says so).
- **EF-B done (2026-12-20).** Regression cases in `tests/ContentModReviewFixTests.cpp` (`*content mod review*`).
  R1#2: the selection puts at most `SavedContentModLimit` (256) gameplay mods on, code `too_many`. R1#3:
  `collectContentShippedIds` reserves every number the game's numbered tables, awards and autonotes hold
  ("game items.txt"), added to the selection context by `collectNamedModResolveContext`; MAW `bosses` name monsters
  the mod adds. R1#4: `ContentModSlotGroup::zeroIsEmpty` (false for destinations). R1#5: `ContentModManifest::reaches`;
  attachments (`checkContentModAttachments`: owner and existence), hand-in items, entrance destinations, encounter
  families. R1#6: `GameDataLoader::checkContentModPrograms` builds the global program and every affected map's as play
  does. R1#7: `NoHeaderRow` for hand_ins, item_effects, kill_credits. R1#8: `fieldOwner`, `valueBeforePatches`. R1#11:
  additions need the target's scene file (preflight refusal; the map load refuses too). R1#12: no additions pointer
  and no face cache for a map no mod adds to, no item-row scan without mod items. R4#5: `lua_api: {version,
  features}`, codes `lua_api`, `lua_feature`. R4#6: `requires: [{mod, version, below}]`, code
  `requires_version_below`. Decorations' facing in degrees (`contentModFacingDegrees`). Scenarios activate mods
  through `GameDataLoader::activateContentMods` (preflight, sky check, private mounts cleared on refusal).
  - For EF-A: `contentModRequirementProblems(mod, installedVersions)` (ContentModSelection.h) for Browse's preview;
    `GameApplication::loadGameData` can call `activateContentMods` in place of its own preflight and sky check (same
    behaviour). Sentences for `ModsPageText`: `too_many` "{limit} gameplay mods are on already; a save records no
    more.", `requires_version_below` "It needs {mod} from {version} and below {below}; {installed} is installed.",
    `lua_api` "Its scripts need mod Lua API {api}; this game has {game}.", `lua_feature` "Its scripts need the Lua
    feature {feature} at revision {revision}; this game has {game}." (`requires_version` now also has `{installed}`).
  - For SP: Studio's own selection context (`openyamm-studio/core/Mods.cpp`) should add `collectContentShippedIds`
    for its asset root; the scaffold and `mod check` should know `lua_api` and `below` (schema has both keys).
  - For X and the example: no addition of the example relied on 2048-unit facings (its decorations give none). A mod
    map that other mods add to needs its `<stem>.scene.yml` (Studio writes one).
  - For RT: the stable-1 case is a composer test; a scenario that attaches to a shipped full stable is still open.
- **SP done (2026-12-20).** Studio side of the reviews; cases in `openyamm-studio/tests/ModPathTests.cpp` (`mod path:*`,
  10 cases); `oymap_tests` 616/616. `oymap mod check` resolves maps from the whole dependency set (R3#2) and a
  translation add-on's target (RX's isle_target_de case), reserves the game's own numbers (`collectContentShippedIds`,
  EF-B), reads `lua_api` and `below` through the game's reader, and tells a required map without its scene file (a
  problem for the mod that adds to it, a warning for the mod that ships it). `--allocations <file>`: warnings where
  idRanges or map numbers overlap another mod's entry; an unreadable list is a note; Studio never goes on the network
  (the modder downloads the list with curl; the URL answered 404 on 2026-12-20). `--scenario` writes, only for a clean
  check, a fixture of the mod and its required mods (`extra:` by absolute path, `enabled.yml` in order) and a scenario
  with every touched map, a save, a load and the `mods` line again (`mods.check.<id>`, run green for fc_trader and for a
  translation add-on of the example). `oymap mod new --domains a,b` reserves only those blocks (none by default, then
  `idRanges: {}`) and writes `.gitattributes` (`/mods/** -text`, `/studio/** -text`, `*.sh text eol=lf`); `oymap mod
  ids <mod> <domain>... [--dry-run]` adds blocks later; check warns of a declared block no record uses.
  `proposeMapNumber` reads packed format 2 mods' map_stats claims (R3#5). The pack refuses before writing when any
  output it would write, copies included, is not its own or changed since (R3#7), and when map Lua calls outside
  `ModLuaApi.yml` (R4#5). `oymap mod zip` refuses an archive over 512 MiB (R3#12). `oymap edit --mount` and the audit of
  an installed map read the mount (the `<stem>.studio.yml` there too). R3#10: a structure copied from a shipped map
  (`kind: model`, `from: {map, models}`) is compared face by face with those models; the overlaps they have themselves
  are `info` ("as the shipped model ..."), a changed copy's stay errors; `oymap install` writes `model_copies` into
  `<stem>.studio.yml`; shipped maps' strict audits unchanged; the isle audits with exit 0. R3#11: Blender through
  `claude_shared/toolpath.sh` in the scripts MONSTERS.md links, `libpath.sh` checks the donor files,
  `texture_use.py --rebuild-index`, pygltflib in a venv. Docs (commands only): README flow steps 1, 3, 9, 10, 12
  (version before the final checks), MAPS.md (`--mods/--mod` on map-number, `oymap new --kind outdoor`, absolute paths,
  `--visible --seconds 0`), RULESETS_MAW.md, MAP_FINISHING.md, the example's READMEs. The example's maps are unchanged;
  its scenarios (bloodmoon_isle, content_two_mods*, content_maw, content_recruit, content_lua) pass.
  - For EF (contract): Studio still has wiring words whose Lua is outside `ModLuaApi.yml`; the pack refuses them with
    the word to drop. Worth adding to the contract: `evt.AskQuestion` (typed-answer riddles are common MM content) and
    the PlayerBit family (per-character "once each"); the monster damage hook (`RegisterMonsterDamageHook`,
    `evt.SetHookDamage`, `evt.GetHookContext`) better waits for actor scripting's contract.
  - For RX: `tools/review_scenarios.py` can use `oymap mod check --scenario` (fixture, dependencies and save/load are
    generated now); `--allocations` takes a file only.
  - For X: `devdocs/NAMED_MODS.md` "Content mods" does not mention `--domains`, `mod ids`, `--allocations` or the
    check's scenario yet; the RPC contract suite (`schema/rpc/contract/run.mjs --native`) fails 22 steps with the
    binary from before SP too (asset drift and EF-B's schema keys): re-record after checking.
  - For RT and the 1.1.1 release: the example needs no rebuild for SP (README text only) and checks clean with no
    warning under the new rules (shipped numbers, unused blocks, scene files).
- **EF-A done (2026-12-20).** Regression cases in `tests/ContentModLifecycleTests.cpp` (`*content mod lifecycle*`,
  `*content mod save*`, `*content mod translation add-on*`, `mod registry: a requirement's upper bound*`), add-on
  fixtures copied from the registry into `tests/fixtures/mod_addons/`. R1#1: `ModsFolderState::fileStamps` (SHA-256
  of path, size and mtime of every file of a mod that is on, plus `mod.yml`'s bytes; `listing*` left out), so a
  same-version update or a rollback is `Updated`; `changedActiveMods` recomputes them before play, and
  `GameApplication::changedModsRefusal` stops Continue, Load and New Game ("The mod {mod} changed since the game
  started. Restart the game to play."). R1#2: `saveDataWriteProblem` (the reader's `contentModSaveRecordProblem`,
  `SaveFileSizeLimit`) before anything is written; saves go to `<save>.writing` and are renamed over the old file.
  R1#9: `readContentModFolder` checks every path of `declaredContentModFiles`. R1#10/R2#9/R5#3: install, rollback and
  remove write `mods/.staging/<id>.publish` (operation, moved, discard, replaced) before the first rename;
  `recoverContentModPublications` at start (`loadGameData`, before mounting) and at the next install, rollback or
  removal of that id undoes an install not yet in place, finishes one in place, undoes a rollback before the earlier
  folder moved in and finishes it after; a restore that fails keeps the journal, says where the folder waits and
  refuses that mod's next publication. The Mods page tells each recovery once. R2#8: `ContentModInstallResult::enabled`;
  console (`modRegistryInstalledLine`) and page (`modInstalledText`) say "stays off" for a new mod, and "stays on ...
  loads at the next start" or "stays off, as it was" for an update; `registry_install.yml` covers both. Add-ons:
  `listing.yml` and `listing/<name>.png` ([a-z0-9_-], 1-64) allowed, never mounted. R4#6 Browse: the details and the
  Install dialog list `previewModRegistryInstall` (missing, outside the range, installed mods the version would turn
  off); `ModRegistry` reads `below` (IndexError unless above `version`). `GameApplication::loadGameData` calls
  `activateContentMods`. ModsPageText sentences for `too_many`, `requires_version_below`, `lua_api`, `lua_feature`.
  New texts in `engine.pot` (no `update` run). Tour `level_generation/ui/mods_page_20261220/native/ef_a/`
  (`run_preview_tour.sh`, captures 40-43). No save version bump.
  - For VR: `ContentModPublishStop` stops a publication at each rename for tests; one `.previous/<id>` is kept and an
    older one goes through `discard` (journaled). An archive of releases must journal its moves the same way and be
    added to `recoverPublication`.
  - For RT: run_game.py's headless preparation already runs the startup recovery (a tour must start from `--save`
    to see the dialog, as `ef_a/run_preview_tour.sh` does).
  - For X: `NAMED_MODS.md` "Content mods" has the journal, restart, save writer, add-on listing and Browse preview.
- **RT done (2026-12-20).** Runner keys (documented in `tests/scenarios/README.md` "Mods"): `load_game.expect_status`
  (with `expect_failure`: the refusal's player text, printed as `LOAD REFUSED`; `ScenarioRuntimeDriver::loadGameFromPath`
  now returns the reason), play_lua `shop_slot(slot)` (item and price of the open stock screen),
  `actor_count.monster_ids` / `not_monster_ids`, `damage_actor.limit` (with `all`). Strengthened:
  `content_mod_maw_failure` (exact reasons, gold, item, ruleset, mods, house dialog after each refusal),
  `content_two_mods` (reason; shop: refused buy at 0 gold, exact gold and item, slot empty after a save, restock after
  120 days), `content_map_operations` (one raider of the camp, one goblin of the temple: no qbit across save, load and
  travel; reopened chest adds nothing), `content_lua` (counter across loads), `content_walkable` (`actor_ai: false`),
  `content_maw` (exact damage 7-13 at power 1, 11-23 at power 8), `bloodmoon_isle` (ghouls only at the markers,
  Corvin killed, the real exit to (0,-1024), hand-in gold, item, experience, a reload; the public demo copy is made
  from it by `examples/mods/bloodmoon_isle/sync_demo_repo.sh`). New: `content_stable_full` (fixture route on the full
  stable 1: refused, every weekday's MM6 destination still offered), `content_beacon_defeat`, `content_turn_based`,
  `content_coop_refused` (host, direct join, lobby join), `stock_mm7_mods_off`, `tests/StockGameRegressionTests.cpp`
  (MM6 event 226 threshold with ageing and an amulet; MM8 recruit identity across a save), `tests/fuzz/make_seeds.py`
  and `hardening_scans.sh` (seeds on a clean checkout), `tests/TestTempPath.h` (per-process temp paths in 36 test
  files), `tests/mod_registry_publication_check.sh` (publication acceptance, opt-in through
  `OPENYAMM_REGISTRY_PUBLICATION_DIR`; the unit tests use fixtures only). ModRegistryTests says "snapshot", not "live";
  the fixture folder `tests/fixtures/mod_registry/live/` keeps its name (a prepare script, a tour and
  ContentModLifecycleTests use it).
  - Crash fixed: `content_mod_maw_failure` step 24 segfaulted about once in 20 runs. `MapAssetLoader::load` starts
    the common sprite frame table on a `std::async` worker; a load that never collects it (HeadlessGameplay builds no
    billboards, early returns) returned with the worker still reading, and the next `AssetFileSystem::switchActiveWorld`
    remounted PhysFS under it (gdb: worker in `PHYSFS_stat` from `parseCommonSpriteFrameTable`, main thread in
    `switchActiveWorld` from `activateWorldForMap`). `load` now collects the future on every return (a scope guard
    after the `std::async`). Repro: a 12-fold MAW refusal and world switch loop crashed in 1 of 6 runs before, none of
    16 after.
  - KNOWN BUG, failing on purpose: `content_beacon_defeat` last part. A defeat in the example's `bloodmoon.blv` wakes
    the party on MM8's `out02.odm`: the dungeon has no `bolster_maps` row (only the isle has one, continent 2), so
    `resolvePartyDefeatRespawnDestination` finds no continent. Fix in the pack (a bolster row for every new map) or a
    mod map without one takes its entrance map's continent.
  - For an EF/Lua owner: the `map_enter` payload has no `cause` (ModLuaSandbox runs `{map = ...}`), though
    MOD_LUA_API.md says map and cause (new_game, travel, load).
  - Not possible: a save from a separate start with a different mod selection (a scenario mounts mods once per
    process, and no saves are committed); observer counters across a real process restart (checked across loads).
  - `movement_segment` with `actor_ai: false` updates hidden decorations (`refreshHiddenDecorationEntities` runs on
    both paths); `content_walkable` now checks it. The local `coop on` debug command has no mod guard (not reachable
    by a player).
- **MA done (2026-12-20).** Music, loading pictures and placed sounds (`game/content/ContentModMedia.*`, tables in
  `ContentModTableCatalog.cpp`, bound by `GameDataLoader::bindContentModMedia`). `music` (mod-only, append; new
  `idRanges music` 100000-999999, also in `ContentModManifest.cpp` IdDomains, `ContentModSelection.cpp`
  `contentIdLimits`, Studio's `ModIdBands` and `mod2.schema.json`): `.mp3` directly in `assets/music/`, at most
  24 MiB (`ModFileRules.h` `isAllowedModFile`, `modFileSizeLimit`, used by `AssetFileSystem`); `MusicStream` forces
  FFmpeg's MP3 demuxer and decoder for mod tracks (`MusicContainer::Mp3`) and checks every frame's channels (8),
  rate (4-192 kHz), format and size before it resamples; fuzz `openyamm_fuzz_music` (seeds `tests/fuzz/corpus/music/`,
  10 min in two runs, 1.5M runs, clean). `GameAudioSystem::setContentModMusicTracks` is set where the tables bind
  (`GameApplication` after `bindGameplayTables` and after a world's tables reload), not at map start: a window run
  starts the map track before `startMapAmbienceAndMusic`. A mod track plays only on new maps of its mod or a
  requiring mod. `loading_pictures` (mod-only, append; `{map, picture}`, own new map, mod icon `<mod>_...`, 8 a map):
  `GameApplication::loadingPagesForMap` returns them first (`GameDataLoader::contentModLoadingPictures`); `cook_mod.py`
  cooks them as pages (BC7 / ASTC 4x4, `.cook/<id>/pages.json`). Map additions: `ambient_sound` (appended to the
  scene's `ambient_sounds` from key 70000; sounds are outside the saved-state identity, so no save reset). Studio:
  `sounds` take mod sounds from the staged mount's `sounds.txt` (`IndoorLowering` `worldSoundNames`, both kinds);
  `oymap mod check` `checkModMedia`. Scenario keys `assert: {music_file}`, `{loading_pictures}`
  (`ScenarioRuntimeDriver::musicFile`, `loadingPictures`). Docs: new `devdocs/modding/AUDIO.md`; MAPS.md "Music, placed
  sounds and loading pictures"; TEXTURES_AND_PROPS "Cooking"; NAMED_MODS "Music and loading pictures" and the
  additions bullet; AMBIENT_SOUNDS.md "Saves" and "Content mods" (its outdated "ODM scenes have no ambient_sounds"
  line removed); modding README; root README. Example: track 100011 on the isle, sounds 38002 surf (four shore
  emitters) and 38003 hum (ossuary, and the altar on Evenmorn as an `ambient_sound`), the loading picture on both maps;
  `source/make_audio.py` (synthesis, own work), `source/make_loading.py` (a tour capture of the shrine, graded and
  framed, `source/loading/isle_capture.jpg`); `pack.sh` passes `--mount` to the isle too; both bakes redone. Real run
  (`OPENYAMM_AUDIO_TRACE=1`): `music-start track=100011 path="@mods/bloodmoon_isle/assets/music/..."`, the surf, the
  ossuary hum and the altar hum `play ... result=started` from `@mods/bloodmoon_isle/assets/audio/`. Proof:
  `tests/ContentModMediaTests.cpp` (`*content mod media*`), `tests/scenarios/mods/bloodmoon_isle.yml`.
  - For EF-A: `ContentModInstaller.cpp` `checkEntries` still caps every file at `ModFileSizeLimit`; use
    `Engine::modFileSizeLimit(entry.path)` so an install refuses an MP3 over 24 MiB as the private mount does.
  - For CE: a continent mod's loading pages can come from the same `loading_pictures` rows (or call
    `contentModPictureProblem` for its own key); `loadingPagesForMap` already puts a mod map's pictures first.
  - For the example's release: the first `pack.sh` after the pack-record change needed one `oymap mod pack --replace`
    (no `.oymap_pack` record existed); the zip ships the loading PNG beside its `.oytex` (2.9 MiB the game does not
    read once cooked). `content_beacon_defeat.yml` fails at RT's known-bug step (the dungeon's missing
    `bolster_maps` row), not at MA's changes.
- **VR done (2026-12-20).** Releases older saves need (review R4#3). Core: `ContentModPublishHooks` on
  `installContentMod` and `removeContentMod` (`archiveName`: where a release pushed out of `.previous/<id>` goes;
  `checkStaged`: a last check of the staged folder), `restoreArchivedContentMod`, `listContentModArchive`,
  `pruneContentModArchive`, `setEnabledModList`; the journal gains `archive` and `origin` and every archive move is
  finished or undone by `recoverPublication` (cases at each `ContentModPublishStop`). Game:
  `game/content/ContentModArchive.*` (save scan, offline folder fingerprint, hooks, prune, restore plan and restore),
  `SaveGame::loadSaveContentModsFromPath` (summary without the picture; no version bump), Load screen Restore mods
  (plan dialog, download only on "Download and restore", progress, restart), Mods page removal and update dialogs name
  the saves (a ZIP update with no affected save installs at once, as before), `ModRegistryClient::Options::publishHooks`
  and `installNow(..., checkStaged)`, console `mods install <folder|zip>`, `mods archive`, `mods restore <save>
  [download]`, prune at start (`loadGameData`). Layout `mods/.archive/<id>/<version>-<first 16 hex of the fingerprint>/`.
  `NamedMods.{h,cpp}`: `contentModGameplayFingerprint` split into a core over `(manifest, served files, readFile)` that
  the mounted and the folder fingerprint share (behaviour unchanged). Tests `tests/ContentModArchiveTests.cpp`
  (`*content mod archive*`, 9 cases). Tour `level_generation/ui/mods_page_20261220/native/vr/run_vr_tours.sh`
  (captures vr-01 to vr-07). No scenario: the console's saves folder is the working folder's `saves/`, not a
  scenario's run folder, so a scenario would read the user's saves; the tour covers the real flow.
  - Left: a release kept nowhere and absent from the registry (a ZIP from elsewhere) cannot be restored: the restore
    stops there (downloads go first, so only earlier downloads are in place; `enabled.yml` unchanged), the log says
    why. Saves with the same name are listed twice in the
    affected-saves text. Releases archived before VR do not exist: only pushes after it are kept.
- **DF done (2026-12-20).** Small fixes after RT, MA and SP.
  - Continents of new maps: a mod's new map is on its `bolster_maps` row's continent, else (no row, or 0) on its
    world's: the continent of the world's start map (`GameDataLoader::checkContentBolsterMaps`,
    `m_contentMapWorldContinents`, read by `findMergedContinentSettingsForMap` and `MapStats::applyMergedBolsterMaps`
    for `mergedContinentId`). No bolster row is made, so such a map's monsters stay unbolstered. Refused (load,
    preflight, `oymap mod check`) only when neither gives a continent or `continent_settings` lacks it
    (`contentModMapWithoutContinentProblem`). This keeps the published Bloodmoon Isle 1.0.0 to 1.1.0 (no dungeon row)
    loading with their saves; `content_beacon_defeat.yml` also passes against the real 1.1.0 ZIP. A preflight with
    a mod's new map takes the whole load. `oymap mod pack` writes a row for every new map (install row, else
    plain: `map_stats.continent` or `worldContinent(world)`, `bolster_kind: 0`) and refuses continent 0;
    `oymap mod check` notes a map on its world's continent. The example was repacked (version kept; bakes fresh);
    test fixtures with new maps got rows.
  - `map_enter` payload `cause` (`new_game`, `travel`, `load`): `EventRuntimeState::mapEnterCause`,
    `evt.GetMapEnterCause`, set by `GameApplication::mapEnterCause()` before both `executeOnLoadEvents` calls
    (`loadNewGameSessionMap` marks a new game's first map). Feature `observers` is revision 2.
  - Contract: `evt.AskQuestion` (feature `questions` 1) and `PlayerBit`, `IsPlayerBitSet`, `SetPlayerBit`,
    `ClearPlayerBit` (feature `player_bits` 1, id domain `player_bits` 20000-65535, Studio band of 20). The sandbox
    decodes `PlayerBit(n)` and refuses any other packed selector; `modLuaOwnedWriteProblems` (was
    `modLuaQBitWriteProblems`) refuses literal writes of bits not the mod's. Studio's AskQuestion and PlayerBit hints
    are gone; the monster damage hook stays outside.
  - `ContentModInstaller::checkEntries` caps by `Engine::modFileSizeLimit(path)` (an MP3 over 24 MiB is refused at
    install).
  - `contentModCookedLoadingPicturesLeftOut` (`ContentModMedia`): the PNG of a loading picture whose `.oytex` page the
    mod holds is left out of `oymap mod zip` and of the gameplay fingerprint (the example's ZIP drops its 2.9 MiB PNG).
  - `tools/l10n.py extract` and `update` after VR: `engine.pot` changed only in order and lost two texts no source
    has any more; each language gained 232 untranslated entries.
  - Tests: `*map_enter payload*`, `*player bits and typed*`, `*without its own continent*`, `*published Bloodmoon*`,
    `*cooked loading page*`, `*music over its own cap*`; Studio `*a new map on its world's continent*`,
    `*cooked page replaces*`, the pack test's dungeon row.
  - Left: the registry's 1.1.0 ZIP stays as published (it loads under the rule above); the next release of the example
    ships the dungeon's row.
- **EF2-D done (2026-12-20).** Data-model and loader rows of `reviews_astra_2/FINDINGS.md`; cases in
  `tests/ContentModReviewTwoTests.cpp` (`*content mod review 2*`).
  - S1#6: a map-bound script loads the map stats (`loadContentModTables`), and `bindContentModMaps` refuses a script on
    a map the game does not know or on another mod's map the mod does not require; the program check then sees it.
  - S1#7: `contentModServedFiles` (`ContentModManifest.*`) is the one inventory: declared files (a path named twice
    once, `declaredContentModFiles` deduplicates) and the PO catalogues, outside the served `assets/` and
    `cooked/android/` folders. `privateRoots` mounts it, so a script under `assets/` or a companion `maps/<stem>.lua`
    also declared as a script mounts and fingerprints like the archive's `contentModFolderFingerprint`. No installer
    change was needed (it already deduplicates).
  - S1#8: `findContentModTableOfWorldFile`; `collectNamedModResolveContext` keeps a world's range under the lookup of
    each numbered table its contributions add rows to (Xeen `transport` -> `transport_locations` 401-499, `npc_topics`
    -> `npc_texts` 40000-49999, Hesper `npc_texts`); `checkContentModAttachments` reads the worlds' contribution rows
    with the engine file's.
  - S1#9: `checkContentModReferences` (topic `text` exists in npc_texts and its mod is required; transport `map`
    known and its mod required, by the field's writer), `contentModRosterPictureOwnerProblems` (roster `picture`'s
    portrait mod), encounter family source chosen by the effective field (picture when set, else monster).
  - S1#12: `readNamedModCatalog` reads `enabled.yml` first and an off mod as `mod.yml` alone
    (`NamedModEntry::metadataOnly`; `resolveNamedMods` refuses such an entry if listed). Startup, headless scenario
    (new game on out09, one console line), `/usr/bin/time`, 3 runs each: no mods 2.29-2.39 s; Bloodmoon on 3.69-3.83 s;
    plus 20 small mods off 3.76-3.81 s; plus 20 Bloodmoon copies off (1.1 GB) 4.53-4.56 s, the runner's fixture copy.
  - RX2: every appended record lies in a declared `idRanges` block of its lookup (`contentModIdProblems`, also
    `oymap mod check`): the declared ranges are all a mod takes, so the registry's allocation list sees them; no
    claims export. Patches need none. Bloodmoon 1.0.0, 1.0.1, 1.1.0 comply (every record checked), the 1.1.0 ZIP
    passes `content_beacon_defeat` as DF ran it; fixture `fc_cellar` (both copies) gained `maps: 9601`;
    `ContentModSelectionTests` helpers declare their one number.
  - Left for SP2: Studio's `selectionContextOf` should add the world lookup ranges the same way, and could call
    `contentModRosterPictureOwnerProblems`; run `oymap_tests` (inline mods that append without ranges are refused).
- **EF2-L done (2026-12-20).** Lifecycle rows of `reviews_astra_2/FINDINGS.md`.
  - Save scan (S1#1, S2#4, S4#4, S5#3): `SaveContentModsScan::listingProblem`, `complete()`, `incompleteReason()`
    (no saves folder, a listing or file-type error, an unreadable save). `contentModArchiveHooks` keeps every release
    leaving `.previous` while the scan is incomplete, refuses the publication when a release a save may need has no
    fingerprint (hook signature now `bool(id, folder, name&, error&)`), and prune refuses incomplete scans.
  - Archive trust (S1#5, S2#5, S4#5): `contentModFolderIsRelease` (id, version, full fingerprint) in the plan, before
    a restore (phase 1) and as `checkStaged` of `restoreArchivedContentMod`; `finishDiscard` deletes a discard only
    when the archived copy has the same files (`sameContentModFolderFiles`), else the good copy replaces it.
  - Restore (S1#4, S1#2, S2#10): `restoreContentMods` stages every release first (registry downloads through
    `ModRegistryClient::downloadNow` + `stageContentMod`, kept folders re-checked), then publishes under
    `.staging/restore.set` (enabled before/after, steps); failure or cancel undoes, `recoverContentModRestore` at
    start finishes (all in place) or undoes. `ContentModRestoreTask` owns the client and one cancel flag; its
    destructor cancels, stops the client and waits; the Load screen holds it, Cancel for every restore.
  - Removal (S1#10, S2#6, S5#6): journal (with `enabled`, `wasEnabled`) first, folder moves, then off; stop
    `EnabledListWritten`; recovery restores the list when undone.
  - Restart (S1#3, S5#5): `ModsFolderState::fingerprints` from the mounted `gameplayFingerprint`; `changedActiveMods`
    compares folder fingerprints (example: about 200 ms; stamp 1.3 ms), the title-menu hint stamps only. Console
    `mods install`, `mods restore`, `mods registry install` refuse to replace a mod that is On while a playthrough is
    active (deferring would need a pending-publication store with its own journal; the menu routes are title-only).
  - Install question (S1#11, S2#11): `modInstallQuestion` (fresh, update, same version, downgrade; affected saves;
    needs; resulting state) for picker, ZIP rows, Update, Browse and the console text; `readContentModPackageIdentity`,
    `contentModReplacement`; Browse previews against mods that are on (`modRequiredOffText`); fresh+listed texts.
  - S4#6: `ModRegistryRelease::luaApi` parsed (RX2's `null | {version, features}`), `classifyModRegistryRelease`
    applies `contentModLuaApiProblem`. Test over the copy of `client_urls.json` in `tests/fixtures/mod_registry/`.
  - S5#4: archive fixtures have disjoint QBits; the order test remounts, mounts privately, checks each mod's quest
    file and the save's checks.
  - Tests: `tests/ContentModLifecycleReviewTests.cpp` (`*lifecycle review*`, 7 + 1 skipped cost measurement),
    `*lua_api*`, `*shared address cases*`. Tour `level_generation/ui/mods_page_20261220/native/ef2_l/run_ef2l_tour.sh`;
    VR's `vr_mods_tour.yml` Update click moved to y 601 (taller question). 14 texts appended to `engine.pot`.
  - Left: the affected-saves text lists same-named saves twice ("autosave, autosave"); no tour of the Load screen's
    Cancel (timing).
- **SP2 done (2026-12-20).** Studio and modder-path rows of `reviews_astra_2/FINDINGS.md`; Studio tests in
  `openyamm-studio/tests/ModPathSp2Tests.cpp` (`*mod path sp2*`, 7 cases); `oymap_tests` 625/625.
  - S3#3: `oymap mod pack` writes `maps/<stem>.model_copies.yml` for an outdoor map with copied shipped models (the
    `model_copies` of its `.studio.yml`, which the pack leaves out; first line carries the pack mark; the game does not
    read it; `mod check` does not call it undeclared). `oymap audit <map>` reads it beside the map in the mount (or by
    path) and still compares each copy face by face (`markOutdoorPairsAsShipped`), so a false list hides nothing. The
    example was repacked: only this file and the pack record changed (maps and bakes byte-identical). From the 1.1.0
    tree's ZIP, extracted, checked, staged and mounted as REVIEW_AGENT.md does with `.model_copies.yml` added to
    `review_mount.py`'s `COMPANION_SUFFIXES`: isle audit exit 0 (5 boat infos), dungeon exit 0. Registry change needed:
    that one suffix (not made: openyamm-mods is not ours).
  - S3#4: `oymap mod pot` and `mod check` take an add-on's texts from its target (`translatedModTexts`), refuse a
    missing target; `tools/l10n.py --mods` passes the folder; `update --mod <add-on> <lang>` seeds the first catalogue
    (an add-on reads only with one) and removes it again when the target is missing. Flow in the modding README, step 8.
  - S3#5: `openTarget` (project previews: audit, render, solve, ...) builds with the command's `--mount` and installs
    into a copy of it. Modding README steps reordered (records, then maps); MAPS.md and both example project READMEs
    stage first and pass `--mount`; the project READMEs run from the mod repository's root with `OPENYAMM`.
  - S3#6: README step 12 runs `pack.sh` before the final checks; the scaffold's `pack.sh` checks
    `studio/<project>/bake/<stem>.lighting` whenever it or the mod's copy exists (a missing source takes the copy out).
  - S3#7: `mod check`/`mod zip` refuse a loading page whose recorded source hash differs from the PNG the ZIP leaves
    out (`checkModCook`; `contentModCookedLoadingPicturesLeftOut` unchanged). DF's ModCookCheck test page now carries
    the real hash.
  - S3#8: `contentModSoundProblem` and `ContentModSoundFirstId` moved from `game/audio/SoundCatalog.*` to
    `game/content/ContentModMedia.*` (core, so Studio links it; SoundCatalog.h includes ContentModMedia.h, no caller
    changed); `mod check` applies it to the mod's own sounds rows. AUDIO.md lost `evt.PlaySoundName`.
  - S3#9: `cook_models.py --verify --only` that matches nothing fails; TEXTURES_AND_PROPS.md has the mod commands,
    run on a scratch copy of `fc_walkable` (Blender source, install, verify: same bytes as the fixture).
  - S3#10: labelled, not made reproducible: MONSTERS.md says the Astra template needs private donors (MM9 pfemale,
    `anim_library` Relax, HD masters, Meshy downloads); `scripts/source.py` names the missing donor and exits.
  - S3#11/12: demo README Android sentence, `--assets` in MONSTERS/PCS, `mod pot` in MOD_LUA_API.md, the example
    README's `enable` with `--mods --layout named`; every command run.
  - RX2 after EF2-D: `selectionContextOf` adds a world range under the lookup of each table its contributions add
    to (`findContentModTableOfWorldFile`), and `mod check` runs `contentModRosterPictureOwnerProblems`. No claims
    export. The range rule is in the modding README, step 1. Root README capability summary: indoor additions, doll
    slot art, `music` and `player_bits` domains.
  - Scenarios against the repacked example: `bloodmoon_isle`, `content_two_mods`, `content_two_mods_order`,
    `content_maw`, `content_beacon_defeat` pass.
- **RT2 done (2026-12-20).** Test rows of `reviews_astra_2/FINDINGS.md` (S5#7-S5#11, review 5 "Approach"); runner
  keys in `tests/scenarios/README.md` "Mods".
  - S5#8: `mod_scenarios.sh` and `one_scenario.sh` give every run `--user-data <run output>/user_data[/<name>]`;
    `game/app/main.cpp` makes the scenario path absolute before it enters the user data folder (fixtures beside the
    scenario still resolve); console lines take `{scenario_dir}` (`registry_install.yml`'s fixture site). The runner
    forces Quest markers on. Proof: the working folder's `saves/` (365 files), `settings.ini` and `mods/` listed with
    sizes, mtimes and hashes before and after every RT2 run: identical.
  - S5#7: `ScenarioRuntimeDriver::startNewGame` loads the first map through `GameApplication::loadNewGameSessionMap`
    (friend access, no GameApplication change); `content_lua.yml` counts arrivals per cause (new_game 1, travel 1/2,
    load 1). The release list, `turn_based/*` and the co-op suite (123) pass with it.
  - S5#9: `content_turn_based.yml` plays the Attack and Pass keys (play_lua `initiative(kind, index)`, `action`), asserts
    Ana's initiative spent, the ghast's blows (combat log and her hit points), the kill, loot and exit.
  - S5#10: `assert quest_marker` reads the session's cached door markers and actor markers, `hand_ins` checks the
    records; `bloodmoon_isle.yml` asserts them after taking, with the seal, after a load and after the hand-in, and the
    journal lines (`journal_quest`).
  - S5#11: the model scan requires every GLB to load (`KnownModelFailures` empty: none fails today; 3515 models, 21967
    cooked textures, 19234 images, each count checked nonzero).
  - Approach: `tests/ContentModTestReviewTwoTests.cpp` (`*content mod test review 2*`): failed save replacements (the
    temporary name blocked, a full disk through `/dev/full`, a write left half done, the rename refused) keep the old
    save; a map load (early return and headless) collects its sprite table worker before `switchActiveWorld`.
    `assert: {music_playing}` (the audio system's track after its fades) on the isle and back on Evenmorn (track 21).
  - KNOWN BUG, failing on purpose: `mods/content_journal_lines.yml`. A content mod's `quests` rows reach
    `english/quests.txt` with empty Required/Forbidden cells (`ContentModRow(descriptor.columnCount)`, 7 columns), so
    `JournalQuestTable` reads explicit conditions with none: the example's quest and done lines show from the game's
    start. Fix in `questsModTable` or the row writer: the row's own QBit is required.
- **EX done (2026-12-20).** The example mod Bloodmoon Isle shows four more features (README "What it shows"; still
  1.1.0, the orchestrator bumps).
  - Walkable decoration: `source/make_arch.py` (headless Blender, MM7 dungeon stones `twb2`/`tfb05`, `collision_*`
    boxes) → `install_model.py --mod` (`assets/models/bloodmoon_isle_ruined_arch.glb`, two textures per profile);
    decoration 5002 (radius 0), binding `collision: mesh`, `yaw: facing`; placed by `maps/out09.yml` `ruined_arch`
    at (4672, -3516), facing 90, west of the Temple of the Moon. `source/build.sh` runs it (needs Blender).
  - `evt.AskQuestion` and PlayerBit: the isle's altar (`studio/isle/sketch.yml` thing:stone_ring, event 6) has its
    code in the thing's own `lua`: typed yes/no, then player bit 51520 (`idRanges.player_bits` 51520-51539 from
    `oymap mod ids`, alias `moon_mark`), +5 Might, counter `mod:bloodmoon_isle:altar_marks`.
  - `map_enter` cause: `scripts/isle.lua` (bound to bloodmoonisle.odm) counts `landings` and says a line on travel
    (boat, brazier, the dungeon's way out), not on a load.
  - `tests/scenarios/mods/bloodmoon_isle.yml` asserts each (arch walk onto the slab and into the pillar, landings 0-4
    with a load in between, no/yes/refused, Ysolde marked while Ariel is refused). The ten core scenarios naming the
    example pass (content_journal_lines included); `oymap mod check` clean, l10n check clean, cook verify 0, strict
    audits of both maps exit 0 from the output mount and from the zipped and installed fixture; review_standard and
    review_maw from the ZIP fixture pass.
  - Studio gaps, documented in TEXTURES_AND_PROPS.md and MAPS.md: (1) an outdoor project cannot place a mod's own
    decoration: `OutdoorThings.cpp` `loadDecorations()` reads only the asset root, not `--mount` (`oymap validate`:
    "there is no decoration named bloodmoon_isle_ruined_arch in engine/data_tables/decoration_data.txt"); (2) `oymap
    audit` runs a map's script without the mod's map-bound `scripts:`, so a thing's `lua` calling a function defined
    there fails the strict audit ("event 6: the handler stops with a Lua error: map script:2525: attempt to call a
    nil value (global 'BloodmoonAltar')"), although the game runs it.

**Journal lines of mods (orchestrator, 2026-12-20 21:45).** RT2's `content_journal_lines.yml` showed a mod's `quests` rows visible from the start of a game: they were appended with empty Required/Forbidden cells, which `JournalQuestTable` reads as explicit conditions that always hold. `ContentModTableDescriptor::completeAddedRow` (new, optional) lets a table finish an appended row; `questsModTable` puts the row's own QBit first in `required_qbits` unless listed, as the game's own rows do (604 of 613 shipped rows name their own QBit; the rest name another). The fix is in the engine, so the published Bloodmoon 1.0.0-1.1.0 show their lines correctly too. Patches of `required_qbits` still replace the list as written. Test: `ContentModFormatTests.cpp` "an added journal line requires its own QBit"; `content_journal_lines.yml` and `bloodmoon_isle.yml` pass.

**Test order (orchestrator, 2026-12-20 21:47).** Adding a test case moved `mm7 phase1 mmmerge map overlays apply runtime state changes` to the front of shard 10: the shared map loader (`requireRegressionMapLoader`, kept alive through the "shared regression map" suite) held PhysFS when the shared game data was first asked for, its load failed, and the cached failure failed every later test of the shard that needs it (the test failed alone too). `regressionMapLoaderState()` now loads the shared game data first (`tests/RegressionMapLoader.cpp`). The test alone and all 12 shards pass; every mods scenario passed on the same binary.

- **SP3 done (2026-12-20).** Both Studio gaps EX found are closed (notes removed from MAPS.md and
  TEXTURES_AND_PROPS.md).
  - `oymap mod stage` also writes `<mount>/staged_mods.yml` (the staged mods' folders, required first; the game
    ignores it). `openyamm-studio/core/StagedMods.*` (new) reads it: manifests, the mods' decoration bindings (their
    `assets/` paths made absolute), a reader of the mods' files.
  - (1) Decorations: `readWorldTable` reads the mount's composed table first (outdoor `loadDecorations()`, the
    outdoor build, the audit); outdoor collision, drawn reach and dungeon lowering add the mods' bindings after the
    engine's and the world's (`OutdoorDecorationCollision.cpp`, `IndoorBuild.cpp` `appendStagedModBindings`). Indoor
    names already came from the mount; its bindings did not.
  - (2) Scripts: `AssetSession` loads the staged mods (or, for a map given by its path in `<mod>/maps/`, that mod
    and the mods it requires: `contentModsOfMapFile`); `loadMapFrom` builds the game's global and map chunks, a
    mod-owned map with its installed script as the owner's own chunk and an empty map program, as the game does;
    `exploreEventHandlers` runs them in a `ModLuaSandbox` after the map program, errors reaching the explorer.
  - Engine helper (shared, small): `game/data/MapScriptSources.*` `contentModMapScriptChunks` /
    `contentModGlobalScriptChunks` take a `ContentModFileReader` (the AssetFileSystem versions forward to them);
    an own-map script that exists but cannot be read now counts as absent.
  - Fixed on the way: `schema/mod2.schema.json` `aliases` lacked `player_bits` and `music` (the game accepts every
    idRanges domain), so `ContentModTests` failed on the example's `aliases.player_bits`.
  - Tests: `openyamm-studio/tests/ModPathSp3Tests.cpp` (4 cases); oymap_tests 629/629; game unit tests (mods) pass;
    the ten scenarios naming the example pass. The example is unchanged (its altar keeps its code in the thing's
    `lua`; the arch stays on Evenmorn); its strict audits exit 0 with the mods' scripts loaded (10 handlers, 9 before).
