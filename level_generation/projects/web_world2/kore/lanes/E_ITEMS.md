# Lane E: the work list

Companion to [E.md](E.md), 2026-12-04. Every engine and Map Studio item of Kore's baseline and of `PLAN.md`
section 10, in E.md's order. `kore/` stands for `level_generation/projects/web_world2/kore/`.

Each entry: **Source**; **Files** (checked 2026-12-04; line numbers drift, search for the symbol); **Contract**
(what other lanes may write once it is published); **Test**; **Until it lands** (the written fallback); **Proof**
(the rows of E.md section 6's table; "Any C++" always applies).

## Wave 0

### W-1 · A held hour per map · S · first of all

- **Source**: world list W-1 and its "Revision 2" (the Rind is `kr_rind.blv`, so the indoor half is needed at
  once); K-2; proofs P7 and P10, which have no fallback.
- **Files**: `game/outdoor/WeatherModel.{h,cpp}` (the key in `parseEntry`'s list, kept per stage of the `until_qbit`
  chain; an entry with no weather of its own and an empty `then: {}` must parse).
  `game/outdoor/OutdoorWorldRuntime.{h,cpp}` and `game/indoor/IndoorWorldRuntime.{h,cpp}`: one accessor
  `shownGameMinutes()`, from which `currentHour()` answers; outdoors also `refreshAtmosphereState`, the weather's
  day or night and the sky texture's time rule. The sky's inputs in `game/outdoor/OutdoorRenderer.cpp`,
  `game/indoor/IndoorRenderer.cpp`, `game/indoor/IndoorDaylight.cpp`. Not edited: the callers of `currentHour()`,
  `gameMinutes()` and `evt.CurrentGameMinutes` (rest, buffs, Cradles and the calendar keep running).
- **Contract**: in the world's `rendering/weather/weather.yml`, a map's entry takes `hold_time: "HH:MM"`. A stage
  without the key lets the clock run, so `until_qbit: 121060` with a `then` releases it.
- **Test**: cases in `tests/WeatherModelTests.cpp` (the key; a stage without it; a file without it gives today's
  result), `tests/OutdoorSunlightTests.cpp` (the baked weights at clock 02:00 under a hold of 08:30 equal those of
  08:30), `tests/SkyStateTests.cpp`; `currentHour()`, Sunray and MAW's night rule under a hold. Scenarios
  `held_hour_outdoor.yml` and `held_hour_indoor.yml`: the clock passes midnight and noon, the shown hour stays,
  Sunray is cast under a held morning and refused under a held night, the QBit releases it. Then P7 and P10.
- **Until it lands**: nothing can stand in. The proof maps wait for it.
- **Proof**: a loader; anything drawn (MM6 by day and by night at a fixed clock hour); Hesper's own
  (`weather_and_sky.yml`).
- **Guide**: `level_generation/lighting/WEATHER_PLAN.md`, `level_generation/lighting/SKY_RENDERING.md`,
  `devdocs/INDOOR_OPEN_SKY.md`, `tools/lighting/baked_outdoors/README.md` ("Runtime contract").

### A world kept out of the default mounts and releases · S · only if lane W finds no switch

- **Source**: plan 10.3, rule 9. Every `worlds/*/world.yml` is mounted today (`loadMountedWorldManifests`,
  `game/content/ContentManifest.cpp`); how packaging picks worlds is lane W's finding.
- **Contract and test**: a world is mounted and packaged only when named; a unit case; Kore absent. It lands
  before lane W's skeleton reaches `assets_dev/worlds/kore`.
- **Until it lands**: lane W builds into a private root.

### S-5 · A world may name shared common scripts · S

- **Source**: systems list S-5; K-22; build-order step A.
- **Files**: `game/content/ContentManifest.{h,cpp}` (the list in `world.yml`), `game/data/MapScriptSources.cpp`
  (`buildLuaWorldCommonPathCandidates`: the shared files before the world's own),
  `game/maps/DecorationModelManifest.cpp` (`mapEventSpriteNames` reads the same list, so `evt.SetSprite` names in
  the library load their models).
- **Contract**: `sharedScripts: [<path under engine/scripts/shared/>, ...]` in a world's `world.yml`. Lane W puts
  the library there and names it in Kore's and Hesper's packages.
- **Test**: `tests/ContentManifestTests.cpp`; a case that the candidate list of MM6, MM9, Xeen and Hesper is today's
  without the key; a scenario in which a fixture world calls a function of a shared script.
- **Until it lands**: lane W's build installs a copy of the library as each world's
  `events/common/world_common.lua` (it loads before `<world>_common.lua`), and a build check compares the copies.
- **Proof**: a loader; Hesper's own; Kore absent.

### S-13 · `evt.TownPortalRefusal()` · S

- **Source**: systems list, last table; K-22 (the way home refuses wherever the ruleset refuses Town Portal).
- **Files**: `game/events/EventRuntime.cpp` (the function and its `registerLuaFunction` line);
  `game/party/PartySpellSystem.cpp` (the two tests of the Town Portal cast, `allowsTownPortal()` and
  `teleportBlockedNearEnemies()` with `teleportBlockedText(true)`, moved into one function that both the cast and
  the Lua call use, so they cannot drift).
- **Contract**: returns the refusal text, or nothing when a Town Portal would be allowed now.
- **Test**: `tests/EventScriptingTests.cpp`: a no-teleport map, enemies near under a ruleset that blocks, and the
  free case. The cast itself: `tests/scenarios/mm9/mm9_no_teleport_maps.yml` still passes.
- **Until it lands**: the gate refuses whenever `evt.GetEnemyDetectorState` is not green.
- **Proof**: Hesper's own; a new `evt` function (E.md, "Map Studio").

### W-12 · A walker placed in the air · S

- **Source**: world list W-12; K-19 (both forms of the drop tried in one room); proof P5; wave 0 (plan section 8).
- **Files**: `game/events/EventRuntime.cpp` (`luaSetMapActorPosition`: one optional argument),
  `game/indoor/IndoorWorldRuntime.cpp` (`placeMapActorAt`: with the flag, skip the test that refuses a walker more
  than 16 units over a floor and leave it ungrounded, so the next step drops it).
- **Contract**: `evt.SetMapActorPosition(..., <flag>)`; write the exact form in your state file. Indoors only.
- **Test**: `tests/IndoorActorPlacementTests.cpp`: a walker placed 448 over a floor is accepted with the flag and is
  lower after a step; without the flag it is refused as today. Then P5.
- **Until it lands**: the drop rooms' last resort (`kore/baseline/world/breakables.yml`, `last_resort`).

### W-10 · Map Studio: `dormant`; outdoor `patrol` and height · S, S

- **Source**: world list W-10 (K-20: the key in, the box trigger out); plan 10.6 (outdoor sketch actors, wave 0).
- **Files**: `openyamm-studio/schema/objects.schema.json` (beside `hidden`), `core/IndoorLowering.cpp`,
  `IndoorBuild.cpp`; outdoors `schema/sketch.schema.json` (`actors`) and `core/OutdoorBuild.cpp` (beside
  `leash_radius`). Both scene readers take `dormant` and `patrol` already and `evt.WakeGroup` wakes a group; whether
  an outdoor actor keeps a height over the ground is the engine's one question.
- **Contract**: `dormant: true` on a monster in `objects.yml` or a sketch actor; a sketch actor's `patrol` and
  height (words settled with lane O).
- **Test**: Studio cases (`CoreTests.cpp`, `OutdoorTests.cpp`); fixture maps: a group wakes on the event, a patrol
  walks, a hung row stays up.
- **Until it lands**: `hidden` groups behind bars, or rows not hostile and immobile woken by a `lua` effect;
  outdoors `O_INVENTORY.md` E.
- **Proof**: Map Studio.

### S-1 · `evt.GetPartyMemberName(index)` · S

- **Source**: systems list S-1 (the eating box names who eats, K-8).
- **Files**: `game/events/EventRuntime.cpp`, beside `luaGetPartyMemberPortraitId`; `openyamm-studio/core/EventFlow.cpp`
  (a default answer in its `answers` table, so `oymap flow` can run a handler that calls it).
- **Test**: `tests/EventScriptingTests.cpp`.
- **Until it lands**: buttons read `1 · Knight (0 of 10)`.

### S-2 · `evt.SetMapNote(id, x, y, text)` and `evt.RemoveMapNote(id)` · S

- **Source**: systems list S-2 (a pin on a ripe Cradle; S-12, a second glyph, is out).
- **Files**: `game/events/EventRuntime.cpp`; they call `CampaignState::setJournalMapNote` and `removeJournalMapNote`
  (`game/party/CampaignState.h`) as `game/gameplay/BountyHuntRuntime.cpp` does. Ids stay below
  `PersonalJournalMapNoteIdBase`; Kore uses 121100 + N.
- **Test**: a unit case: set, save, load, remove. A capture of the map with one pin.
- **Until it lands**: the Lantern's Cradles topic lists the ripe trees.
- **Proof**: what a guest sees (whose journal a note lands in; write what you find as a row for the co-op lane).

### S-3 · Eight rows in an event's choice box · S

- **Source**: systems list S-3 (seven seed kinds; six handcar destinations).
- **Files**: `game/ui/GameplayDialogueRenderer.cpp` (the `std::min(..., 5)` of `visibleActionCount`) and its input
  twin in `game/gameplay/GameplayOverlayInputController.cpp`. One shared constant, and eight only for a pending
  event choice, so no house or NPC screen changes.
- **Test**: a capture at 1600 by 900 with eight rows beside `kore/baseline/systems/captures/03_plant7.jpg`; clicks
  on rows six to eight in a tour.
- **Until it lands**: a fifth button, `Other seeds` or `Further halts`, pages the rest.
- **Proof**: anything drawn (an NPC dialogue, a house screen and one of Xeen's choice boxes, before and after).
- **Guide**: `devdocs/agents/UI_DESIGN_BASELINE.md`, `devdocs/HUD_RENDERING.md`.

### S-4 · A title and a picture on an event's choice box · S

- **Source**: systems list S-4. The target is the mock-up: `kore/baseline/systems/cradle_ui.html` and
  `captures/`; the five boxes and eleven pictures are in `kore/baseline/systems/cradles.md` 3.5.
- **Files**: `game/events/EventRuntime.{h,cpp}` (`luaAskChoiceWithAnswerSteps`; `PendingDialogueContext` has
  `titleOverride` and a picture that only C++ sets today), `game/gameplay/GameplayDialogController.cpp`,
  `game/ui/GameplayDialogueRenderer.cpp`.
- **Contract**: an optional fifth argument of `evt.AskChoiceWithAnswerSteps`: `{Title = "...", Picture = "<texture>"}`.
  An empty answer list is a message with the same title and picture.
- **Test**: `tests/EventScriptingTests.cpp`; captures side by side with the mock-up.
- **Until it lands**: the box without title or picture.
- **Proof**: anything drawn; what a guest sees (tell the co-op lane the page's new fields: its M-1 sends them).

### E-1 · A monster where a missile lands · S

- **Source**: combat list E-1 (both Sower families carry it).
- **Files**: `game/tables/MonsterModifiers.{h,cpp}` (the catalogue and the parser, beside `missile_blast`); the
  missile's impact in `game/outdoor/OutdoorWorldRuntime.cpp` and `game/indoor/IndoorWorldRuntime.cpp`, which
  already place an MM9 Lobber's pod through `ActorSpawnRequest` (`game/gameplay/GameplayActorAiTypes.h`);
  `devdocs/MONSTER_MODIFIERS.md` gains the modifier.
- **Contract**: `missile_spawn: {attack1: <monster id>, max_alive: 4}` in a world's `modifiers.yml`.
- **Test**: `tests/MonsterModifierTests.cpp` (parsing, bounds), `tests/MonsterModifierWorldTests.cpp` (a strike
  places one actor at the impact; `max_alive` holds); a scenario outdoors and one indoors with
  `assert: {actor_count: ...}`.
- **Until it lands**: a note only (`sower.lua` would summon beside the Sower with `self:summon`).

### S-10 · A death point per area · S

- **Source**: systems list S-10 (as world data): a third point at Lastleaf's Lock halt for Lastleaf and
  D08 to D14.
- **Files**: `game/tables/MergedBaseTables.{h,cpp}` (`continent_settings` holds two death maps today),
  `game/app/GameApplication.cpp` (where the death map is chosen). A map's area is already `map_stats` column 32.
- **Contract**: a death point keyed by area in the world's own table; settle the exact form with lane W and write
  it in your state file.
- **Test**: `tests/MapStatsRegressionTests.cpp`; a scenario: the party dies on a map of the area and wakes at its
  point; a death on an MM6 and an MM7 map wakes where it does today.
- **Until it lands**: a death on Lastleaf wakes the party on Firstleaf.
- **Proof**: a loader.

### S-11 · The Web's first greeting from more than one world · S

- **Files**: `game/tables/WebOfWorldsTable.cpp` (`first_open`: the first one wins, as `known_worlds` two lines
  below); `tests/WebOfWorldsTests.cpp` (the case that expects the error changes).
- **Until it lands**: only Hesper carries the greeting.
- **Proof**: Hesper's own.

### M-2 · The star chart with more than one planet · M

- **Source**: systems list M-2; `kore/baseline/systems/progression.md` section 6 (three states, the course line,
  both planets at once); K-3.
- **Files**: `game/ui/GameplayWebOfWorlds.{h,cpp}` (draw every planet with its thread; hit-test each; a click sets
  `overlay.webPlanet`; open on the planet the party stands on, else the last chosen; the legend and the status
  words from the planets' data, where the code says "Infested", "Cleansed" and "Purged" today).
  `game/tables/WebOfWorldsTable.{h,cpp}`: `WebOfWorldsPlanet` gains `named_qbit` with the unnamed name, epithet,
  status, icon and message; `message`, `cleared_message`; `course_to`; `colour`, `cleared_colour`;
  `progress_label`. `tools/l10n.py` (it extracts `web_of_worlds.yml`; add the new text keys).
- **Contract**: those keys, documented where the file's format is described today
  (`level_generation/projects/hesper_hive/lanes/E.md`, "Web of Worlds"). A missing key gives today's words and
  colours.
- **Test**: `tests/WebOfWorldsTests.cpp`; `level_generation/projects/hesper_hive/tests/web_of_worlds.yml`; a
  scenario that selects Kore and travels; captures of the three Kore states beside the paintings.
- **Until it lands**: only the first planet in load order is drawn; tests reach Kore by the console
  (`townportal web`).
- **Proof**: anything drawn (with Kore absent, Hesper's chart in each of its states is pixel-identical); a loader;
  Hesper's own; Hesper's status words keep their translations.
- **Guide**: `devdocs/agents/UI_DESIGN_BASELINE.md`.

### A reaction dropped when the voice queue is busy · S · plan 10.6

- **Files**: `game/gameplay/VoiceLineQueue.{h,cpp}` (`push` queues every line but an equal one); `luaPlayVoiceLine`
  in `game/events/EventRuntime.cpp` (one optional argument; its form in your state file).
- **Test**: `tests/VoiceLineQueueTests.cpp`: a marked line is dropped while one plays or waits; others as today.
- **Until it lands**: lane W's library keeps its own clock from each clip's length.
- **Proof**: Hesper's own.

### Shield rules for a second world · S, or a decider · plan 10.18

- **Files**: `game/tables/MonsterShields.cpp` refuses a second world's `rules`; grade names are global.
- **The work**: either a second world may declare rules, or lane W ships Kore's grades through
  `level_generation/projects/web_world2/shared/`. More than small: the orchestrator asks deciders.
- **Test**: `tests/EnergyShieldTests.cpp`: Hesper with Kore, and Kore alone.
- **Until it lands**: Kore declares no rules; without Hesper the engine's defaults apply.

### S-7 · Fleet Foot's pictures · data, lane W's

Lane W's build copies the ten pictures from MM9's `icons_x2` and adds `worlds/kore x2` to `icon_packages.txt`.
Yours: one capture on a Kore map of Fleet Foot's spellbook pair and HUD frames; if they are wrong, a code item.

### On call in wave 0 (built only if a proof asks)

| Item | Asked by | The work | Files |
| --- | --- | --- | --- |
| S-14 the Breath bar in turn-based mode | P6, if breath cannot be read there | The bar shows nine steps while turn-based combat runs | `renderBreathMeter`, `game/ui/GameplayUiRenderer.cpp` |
| The seam overlay (W-4) | P11, if the painted seam layer fails | A small shader overlay for the panel seams, on by sky preset data only | `game/render/SkyPresets.{h,cpp}`, `game/render/SkyRenderer.cpp`, `game/shaders/fs_sky.sc` |
| A textured flake (W-4) | Lane T, if discs do not read as petals | A flake look may name a texture | `game/outdoor/WeatherModel.{h,cpp}`, `game/render/WeatherRenderer.cpp`, `game/shaders/fs_weather.sc` |
| The engine side of W-3 | P1 to P3 | A fault of a large self-lit model under translucent faces (draw order, sector culling, held-night light); none if the proofs pass | Named by the finding |
| The long lift | P8 | A hitch in light or collision over 3,072 of travel | Named by the finding |
| A 180-cell map (K-33) | P14 | A fault Map Studio, the loader, the bake, the minimap or the automap shows at side 180 (none is known; every map so far is 128 or 160) | Named by the finding; likely `openyamm-studio/core/OutdoorGrid.cpp`, `game/outdoor/OutdoorMapData.cpp`, `tools/lighting/bake_outdoor.py` |
| More land sets for plant rules | Slice 0, if two cannot carry four plant kinds a deck (plan 10.12) | An estimate for the decider; no code until ruled | Named by the finding |

## Wave 1

### W-9 · Outdoor destructibles to the indoor contract · M

- **Source**: world list W-9 ("Revision 2"); K-15; `kore/baseline/world/breakables.yml` (`built: structure`:
  eleven kinds, 61 placements, 38 on Firstleaf and 23 on Lastleaf).
- **What exists**: `OutdoorDestructible` (`game/outdoor/OutdoorMapData.h`): a whole BModel with hit points that
  blows, missiles and blasts break; `evt.DestroyDestructible`, `evt.DamageDestructible`,
  `evt.IsDestructibleDestroyed`; saved state. It has no title, no event and no effect; a trigger volume's outputs
  reach destructibles only; no installed scene uses either.

| Part | The work | Files |
| --- | --- | --- |
| 1. The contract | An ordinary outdoor map may carry `destructibles`. Each has hit points, a title, `destroyed_event` and `damaged_event`, a break sound and effect, as `IndoorDestructible` (`game/indoor/IndoorMapData.h`), and its state survives a save and a map refill | `game/maps/OutdoorSceneYml.cpp` (the refusal "require scene_profile bmodel_world" and the keys), `game/outdoor/OutdoorMapData.h`, `game/outdoor/OutdoorWorldRuntime.{h,cpp}` (`destroyOutdoorDestructible`, `applyOutdoorDestructibleDeathOutput`), `game/app/GameApplication.cpp` (the refill) |
| 2. Trigger volumes | The same refusal lifted for `trigger_volumes`, and an event output beside the existing ones. Keep "is a party inside" in one function: the co-op lane's per-party test (CO-111, K-30) will change it | `OutdoorSceneYml.cpp`, `OutdoorWorldRuntime.cpp` (`updateOutdoorTriggerVolumes`) |
| 3. Map Studio | `destructible` on a sketch structure (hit points, title, `on_destroyed`, `on_damaged`), the cog numbering, the scene writer; a trigger volume with its event | To copy: the destructibles block of `openyamm-studio/core/IndoorBuild.cpp`. New keys in `openyamm-studio/schema/sketch.schema.json`; `core/OutdoorBuild.cpp`, `core/OutdoorEvents.cpp`; cases in `tests/OutdoorTests.cpp` |
| 4. The bake | The outdoor bake reads the scene's destructibles: each is a land-shade state of its own, as hidden faces are; a destructible marked thin casts no baked shadow (44 of the 61) | `tools/lighting/bake_outdoor.py` (it refuses the profile today), `tools/lighting/land_shade.py`, `tools/lighting/baked_outdoors/README.md` and `FORMAT.md` |

- **Contract**: the indoor contract's scene keys (`devdocs/INDOOR_DESTRUCTIBLES.md`) on an outdoor scene; part 3's
  sketch words and a mark for a thin panel, settled with lane O and written in your state file.
- **Test**: unit cases beside `tests/OutdoorClassicMechanismTests.cpp` and `tests/IndoorDestructibleTests.cpp`
  (parsing; break by blow, missile and blast; the event once; state over save, load and refill; a volume's event);
  a fixture deck built by Studio and played in a scenario; a two-game scenario after
  `tests/scenarios/coop/net_destructible_facet_bit_outdoor.yml`; `tools/lighting/test_land_shade.py`.
- **Limit**: the bake stops when more than four land-shade groups overlap in one cluster (lane O spaces for it,
  plan 10.21).
- **Until it lands**: lane C's stand-in rows (eleven kinds, proof P13). No deck is released with one.
- **Out of scope** (K-15): rows that stay rows (hives, pods, posts, banks); breaking part of a model or terrain.
- **Proof**: a loader (every `.scene.yml` under `assets_dev/worlds/*/maps`); the bake; Map Studio; what a guest
  sees; saved state (if the format changes: one save version, and a save of the "before" binary still loads).
- **Guide**: `devdocs/INDOOR_DESTRUCTIBLES.md`, `devdocs/SAVED_MAP_STATE_IDENTITY.md`.

### S-8 · A world may add reagents · S

- **Source**: systems list S-8 (needed by wave 2).
- **Files**: `game/data/GameDataLoader.cpp`: `reagent_settings.txt` is loaded with `loadBaseTable`; load it as a
  composed keyed table, as `bolster_maps.txt` a few lines below.
- **Contract**: a `reagent_settings` contribution in a world's `world.yml`.
- **Test**: `tests/AlchemyBenchRegressionTests.cpp`: a world row gives a reagent its base potion; without
  contributions the table is today's.
- **Until it lands**: Kore's herbs are not reagents.
- **Proof**: a loader.

### E-5 · A world's own projectile effect bindings · S

- **Source**: combat list E-5; plan 10.4 (wave 1); `devdocs/PROJECTILE_VFX_ALL_PROPOSAL.md` section 12.
- **Files**: `game/fx/WorldFxSystem.cpp` (where `loadProjectileEffectBindings` reads
  `engine/effects/projectiles.yml`): also read each mounted world's own bindings file when it exists.
- **Test**: `tests/EffectDefinitionLoaderTests.cpp`.
- **Until it lands**: lane W's one writer in `level_generation/projects/web_world2/shared/` puts both worlds' rows
  in the one `objects:` block of `assets_dev/engine/effects/projectiles.yml` (a second key would be a duplicate).
- **Proof**: a loader; Hesper's own (its block stays).

## Wave 2 (built ahead of wave 3)

### W-7 · Map Studio: a water volume that follows a mover · S to M

- **Source**: world list W-7 ("Revision 2"). D09's cisterns and siphon.
- **Files**: `openyamm-studio/schema/objects.schema.json` (`water` has `additionalProperties: false`),
  `openyamm-studio/core/IndoorLowering.cpp` (the `water` list of `objects.yml`) and the scene writer. The engine
  reads `mover_door_id` already (`game/maps/IndoorSceneYml.cpp`, `game/indoor/IndoorWater.h`), as MM9's Verhoffin
  Ruins does.
- **Contract**: `follows: <mover or door id>` on a `water` entry.
- **Test**: a Studio case; a fixture map in the game: the surface rises and falls with the door, a swimmer's state
  follows it, also in turn-based mode.
- **Until it lands**: two liquid faces swapped by `hide` and `show` events (the level drops in one step).
- **Proof**: Map Studio.
- **Guide**: `devdocs/INDOOR_OPEN_SKY.md` ("Swimming"), `devdocs/mm9_rework/MM9_WATER_SWIMMING_DESIGN.md`.

### W-6 · Map Studio: movers that keep turning and push · S

- **Source**: world list W-6. D03's impellers and D14's orrery (look only), D08's sweep and D12's drum (push).
- **Files**: `openyamm-studio/schema/objects.schema.json` (`turn`: today a turn by degrees, with nothing riding
  it), `openyamm-studio/core/IndoorLowering.cpp` and `IndoorBuild.cpp`. The engine has spinners, `bodies:
  ignore | hold | reverse | push` and `evt.SpinMover(door, "on" | "off" | "toggle" | "reverse")`
  (`game/events/EventRuntime.cpp`), so its share should be nothing.
- **Contract**: `spin` and `bodies` on `movers[].turn`; a spin is started and stopped with `evt.SpinMover`.
- **Test**: a Studio case; a fixture map: a spinner turns, pushes the party, and stalls on the event.
- **Until it lands**: wheels turn in steps on a timer, and there are no brake levers. D03 (wave 2) starts this way.
- **Proof**: Map Studio.
- **Guide**: `devdocs/INDOOR_ROTATING_MOVERS_AND_LADDERS.md`. Movers deal no damage: the hurt is lane W's Lua.

### E-3 · `onChargeEnd(self, s, hit)` for actor scripts · S

- **Source**: combat list E-3. Old Share's hulks and fuel cells (wave 3); the First Bull's pillars
  (the Byre, wave 5).
- **Files**: `game/gameplay/GameplayActorModifiers.{h,cpp}` (the charge's phases: where a dash ends in a hit or a
  miss), `game/gameplay/ActorBehaviorRuntime.cpp` (queue the event and call the handler, as `onTrigger`);
  `devdocs/ACTOR_SCRIPTING_INVESTIGATION.md` and `devdocs/MONSTER_MODIFIERS.md` gain it.
- **Test**: `tests/ActorBehaviorRuntimeTests.cpp`; a scenario with `charge_actor` and
  `assert: {charges: {hits, misses}}`, the script recording each call and where the charge stopped; once in
  turn-based mode.
- **Until it lands**: a note only (the script would watch `self:position()` every 0.1 s).

## Tests that are not code

| Item | Wave | Who runs it | Your part |
| --- | --- | --- | --- |
| E-7 a swimmer row of a world that is not MM9 | 0 (proof P6) | Lane D, with lane C's Koi Serpent | The fix if the cause is the engine; else the fallback (koi become shore ambushers) |
| E-8 an unseen-box row | 0 (proof P13) | Lane O, with lane C's Thin Hedge Panel | The same; it serves only until W-9 |
| E-4 the `mm9_ai` flier on a row that is not MM9's, outdoors | 1 | You: an arena scenario on a stand-in row, then lane W's first pruner | The fix, or the fallback (the native melee flyer) |
| E-6 `evt.AttachActorItem`, `evt.DetachActorItem` on a body that is not MM9's | 3 | You, on lane C's Seven-Crowned | The fix, or the fallback (the crests stay on) |

## Not lane E's work, or not built

W-2 (a decision: one bake per map, the lamp where it stands); W-3 (lane P's tool; yours is the on-call row); W-4
(data for lanes T, O and D; yours are the two shader fallbacks); W-5 and E-2 (withdrawn); W-8 (done without);
W-10's box trigger and S-12 (ruled out, K-20); W-11 (the drops hang inside one room); S-6 and S-9 (withdrawn: W-1
covers S-6, the way home is a choice box). M-1 (CO-113), CO-111 (K-30) and CO-222 are the co-op lane's, yours only
if nobody holds that lane when wave 2 starts (plan section 9); none gates a slice.
