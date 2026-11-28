# Lane E: engine

Owns: C++ and shaders for the Hesper hive slice, `build-hesper/` (the only game build of the hive lanes), the
`web_of_worlds` table format, `level_generation/projects/hesper_hive/tests/`, Web of Worlds / weather / sky / shader interfaces below.

## Derelict mounted machines, 2026-11-24

The Corrupted Sentinel (10051) and Grafted Warden (10052) retain their map or spawn heading on `B_Root`.
The `animation.traverse_node` binding sends the gameplay heading to `B_Head`. The barrel and three recoil-mounted
sockets follow the head. Yaw and elevation work on all four colour and shadow meshes through their shared skeleton.
The installed models held their pedestal matrices exactly at six headings. Head yaw tracked within 0.0001° and
the muzzle traversed from −3.999° to +29.995° in elevation. Both tiers recoil 0.07 m at the attack’s 1/6-second
release marker. At five final headings, 29 samples of the power-down motion stayed between −2.959° and +2.500°.
The barrel rested at −3.000° on the held wreck, with zero pedestal movement on either tier.
[Model contract](../../../../engine/render/MODEL_RENDERING.md#3-runtime-objects) · [Ordinary OpenGL rig measurements and installed model hash](../../../../output/hesper_hive/E/sentinel/final-ordinary-rig-probe.log) · [Private OpenGL measurements](../../../../output/hesper_hive/E/sentinel/final-rig-probe.log)

Version 203 saves an outdoor runtime spawn’s original heading separately from its combat heading. Older saves
keep the last visible heading as the base orientation. The ordinary MM6 cleric head-look test, outdoor summoned
monster and release save/load round trip passed. The ordinary OpenGL game passed the Derelict’s 18-step combat
test and the 57-step MM9 Ravensford walk, including the saved arrival on the Isle of Ashes. The full private unit
suite passed all 3,198 cases and 4,557,858 assertions.
[Full unit suite](../../../../output/hesper_hive/E/sentinel/final-all-unit-tests.log) · [Pose and save migration tests](../../../../output/hesper_hive/E/sentinel/final-focused-tests.log) · [Ordinary game combat](../../../../output/hesper_hive/E/sentinel/ordinary-turrets.log) · [Stock head look](../../../../output/hesper_hive/E/sentinel/ordinary-stock-look.log) · [Outdoor summon](../../../../output/hesper_hive/E/sentinel/stock-summon.log) · [MM6 save/load](../../../../output/hesper_hive/E/sentinel/ordinary-stock-save.log) · [MM9 Ravensford and save/load](../../../../output/hesper_hive/E/sentinel/mm9-save.log)

## Close detail on the horn spire and crashed pod, 2026-11-24

The near meshes of these two landmarks overlay three seamless 512-pixel tiles on their existing paint. Chitin repeats every 124 world units, horn every 140 and basalt every 156. The material supplies a linear texture with two normal slopes, fine colour contrast and a roughness offset. World-space projection keeps the grain continuous across the painted atlas seams. Detail fades from eight to sixteen tile widths, and farther pixels skip the three texture reads. [Model material format](../../../../engine/render/MODEL_RENDERING.md#1-asset-contract-glb)

At a standing position beside the spire, the camera ray hits its surface 368.6 units away. Switching the tile on changes shell pixels by 3.18/255 mean RGB and horn pixels by 2.10/255. At 4,300 units the spire’s 95th percentile difference is zero, with the same near mesh forced for both captures. The static fountain rim and swordstone in New Sorpigal matched their pre-change captures pixel for pixel. The four existing static model fragment shaders compiled to their original bytes. W also placed a 76-unit bone tile on the near Ward cage and trophy skull. [Standing camera at native pixel scale](../../../../output/hesper_hive/E/surface_detail/production/contact/contact-comparison.jpg) · [Native comparisons and test records](../../../../output/hesper_hive/E/surface_detail/README.md)

The private and ordinary OpenGL games passed the stock Kriegspire well and Hesper’s 52-step chest/vent interaction against the installed package. All 3,196 unit cases and 4,557,732 assertions passed on the integrated private build. [Complete unit results](../../../../output/hesper_hive/E/surface_detail/production/all-units.log)

Studio now fits explicit `decoration_feet` at the whole-unit XY written to the ODM. It takes the lowest surface at each rotated bearing across the native triangles and the seven finer meshes, using the renderer’s shared height sampler. The slope test places its foot at 401.666 on subdivision 7, where the native surface alone would be 430. The level control stays at 320. On the installed Cinder map the largest measured gap across all eight settings was 0.35 map units. All 531 Studio cases and 174,629 assertions passed. [Focused controls](../../../../output/hesper_hive/E/rendered_feet/points.log) · [Studio suite](../../../../output/hesper_hive/E/rendered_feet/all-studio-tests.log) · [Measured Cinder clearances](../../../../output/hesper_hive/review/model-quality/work/promote-rendered.log)

Studio beds each bridge abutment and pier 96 units below the lowest native terrain across its full footprint. Its outer cap, inner jambs and side walls meet at that elevation. On Cinder the basalt vault retains 456 units of central clearance and its supports stay embedded by at least 77.08 units at all eight terrain subdivisions. The rib bridge keeps the same vertices on all 18 soffit panels and three upper faces, and its supports stay embedded by at least 4.21 units. The focused slope fixture checks both ends of every support and both open vaults. All 533 Studio cases and 174,683 assertions passed. [Native bridge geometry and ground measurements](../../../../output/hesper_hive/E/bridge_feet/native-bridges.txt) · [Focused bridge cases](../../../../output/hesper_hive/E/bridge_feet/bridge-tests.log) · [Full Studio suite](../../../../output/hesper_hive/E/bridge_feet/all-studio-tests.log)

## Calibration Round 0, 2026-11-24

Hesper opts into continuous bank projection in its terrain materials. The other worlds retain their 32-byte terrain vertex, original triangle projection and byte-identical stock vertex shader. The opted-in 36-byte buffer rejects an invalid projection field before indexing it. Materials with no pulse skip both sine calls. [Stock shader](../../../../output/hesper_hive/E/calibration/stock-shader.log) · [Native New Sorpigal comparison](../../../../output/hesper_hive/E/calibration/stock-qa.jpg)

In New Sorpigal an idle headless scenario opens zero decoration models (previously 29). Eight Town Portal clicks read each of six pin headers once (previously 32 times). Explicit decoration picks still use posed triangles. All six cache, vent and door interactions in the 52-step Cinder scenario reach the same events. Revisiting a dead vent now hits its collapsed mesh. [File reads](../../../../output/hesper_hive/E/calibration/io-counts.log) · [Native Cinder interactions](../../../../output/hesper_hive/E/calibration/hesper/r0-cache-final/game.log) · [Reloaded vent](../../../../output/hesper_hive/E/calibration/vent-post-reload.log)

The pinned OpenGL build passed 3,193 unit cases and 4,557,688 assertions, three focused travel and pin runtime cases, and the four Hesper scenarios now under this project's `tests/`. Both executables gave identical results, including all picks, across 43 stock scenarios. The earlier X2 map passes all 1,444 steps on both. With the current X2 map both reach a floor at z737 where its historical fall test expects z768. [Build digest](../../../../output/hesper_hive/E/calibration/game.sha256) · [Full units](../../../../output/hesper_hive/E/calibration/units-all.log) · [Stock comparison](../../../../output/hesper_hive/E/calibration/comparison.log)

The 162-step slice route now camps on the empty ridge before Miranda casts Town Portal to return. The Hall's Overseer can drain 601 SP in one melee hit. On the saved zero-SP failure the native rest restored 153, and the cast brought her home with 133. The original route assertions remain, with one new 20-SP check before casting. [Combat trace](../../../../output/hesper_hive/E/calibration/return/cause.log) · [Saved failure replay](../../../../output/hesper_hive/E/calibration/return/snapshot-rest/run.log) · [Round 0 repetitions](../../../../output/hesper_hive/E/calibration/return/r0-replays.log) · [Round 1 repetitions](../../../../output/hesper_hive/E/calibration/return/r1-replays.log)

## Slice 1 before calibration, 2026-11-24

The OpenGL build in `build-hesper/` passed 3,186 game unit cases, two travel runtime tests, 43 stock scenarios and four data checks. W’s native 157-step
route passed both personal spell casts, all three Lantern topics, the five maps, bosses, Ward I and the final
save reload. The focused 18-step Web scenario also passed. It opens the locked and unlocked native HUD, selects
Gate Mesa and then discovered New Sorpigal. The same caster pays 20 SP on each selection (100 → 80 → 60).
The real Gate Mesa has an Overseer with DrainSP. The short test lets the caster recover on the western ridge.
The Ember scenario verifies seven persistent attributes from 10 to 25 after drinking and reloading. The integrated
Web, sky and potion unit filters passed 43 cases and 5,898 assertions.

The six OpenGL captures in `output/hesper_hive/E/real_captures/` show the locked tab, unlocked tab, fresh chart,
partially cleared planet, unknown signal and cleared planet with the real artwork. The same directory contains the native ash, cleansed sky, Lantern portrait and live meteor sequence.
The matched Hall pair records the beam before and after Ward I. Regression logs are in
`output/hesper_hive/E/` and W’s finished-save journey is in `output/hesper_hive/W/final_playthrough/native_slice.log`.

Code (tracked files, uncommitted, targeted edits beside other sessions' changes):
- **Web of Worlds** — new `game/tables/WebOfWorldsTable.{h,cpp}` (YAML, unlock rule, planet progress: counters, purge %,
  lit beacons; pure logic), new `game/ui/GameplayWebOfWorlds.{h,cpp}` (tab with glyph/glow/hint, star chart drawn with
  the HUD painter: backdrop + stars, gate rings, threads, live dashed thread, known worlds, planet with pulsing halo and
  art in a disc, signals, legend, title plate, info panel with badges/meter/counters/beacons, Travel/Close, rail; hit
  testing; activate = select / travel / close). Hooks: `GameDataLoader` (`web_of_worlds` world contributions, no engine
  file), `GameDataRepository::webOfWorldsTable`, `GameplayUiRuntime` (Web page appended as the last Town Portal page,
  home on a planet's maps; `webOfWorldsTable()`), `GameplayOverlayTypes.h` (`webOfWorlds` flag, compact button ids,
  pointer target types `TownPortalWebTab`/`WebOfWorlds`), `GameplayUiController.h` (selection fields in
  UtilitySpellOverlayState), `GameplayPartyOverlayRenderer.cpp` and `GameplayPartyOverlayInputController.cpp` (TP block),
  `assets_dev/engine/ui/gameplay/town_portal.yml` (`TownPortalCompactButton1..6`, `TownPortalWebButton`; unused when
  no planet is mounted), CMake lists. Console `townportal [web]` in `GameApplication.cpp` (opens TP free at GM; reports
  "Web of Worlds open|locked"; refuses `web` when locked).
- **Unit tests** `tests/WebOfWorldsTests.cpp` (registered in tests/CMakeLists.txt): table parsing, unlock rule, beacons,
  counters/purge, errors. Run on 2026-11-24.
- **Ash fall** — `WeatherModel.{h,cpp}`: world `rendering/weather/weather.yml` (appendWorldYaml, loaded in
  `GameDataLoader::weatherRules`), flake `density`, `embers`, negative fall speed, `always: ash`;
  `OutdoorWorldRuntime::weatherMapSettings` copies emberLook and always-ash; `WeatherRenderer` ember layers;
  `OutdoorRenderer`, `IndoorOpenSkyWeather` pass emberLook.
- **Cleansed sky** — `SkyPresets.{h,cpp}` map entry `{theme, when_qbit}`, `SkyState` `SkyInputs::hasQBit`,
  `OutdoorRenderer` sets it from the party (BLV open skies not wired).
- **Ember pulse shader** — `TerrainMaterialSet.{h,cpp}` (`emissive.pulse`, uniform `u_terrainLayerPulse`),
  `terrain_material_layers.sh` (`terrainGlowPulse`).
- **Scenarios** `level_generation/projects/hesper_hive/tests/web_of_worlds.yml`, `weather_and_sky.yml` (need a root with the hesper world).
- **Fixture root** `output/hesper_hive/E/fixture_root` (`make_fixture.py`, `web_of_worlds.fixture.yml`): assets_dev
  mirrored + a stand-in `hesper` world (Web table with beacons into MM6 maps, concept planet art, ash and a
  when_qbit sky on oute3.odm). Lane E's checks only; lane W's root replaces it.
- Native capture tour: `output/hesper_hive/E/web_real_tour.yml`, using the 1600 × 900 display and the live planet art.

Decisions taken (cheaper to undo; to add to DECISIONS.md by the orchestrator): **H-E1** the chart replaces the whole
TP page as in the mockup; the way home is the known-world nodes (open that continent's TP page) and Close (back to the
TP pages, or ends the spell on a planet). **H-E2** with the Web tab the continent tabs use a tighter 70-unit row so the
seventh tab fits beside Close (MM6–MM9/Xeen without Hesper keep the old row). **H-E3** all Web data lives in the
planet world's contribution (unlock QBits 784/783/228, known worlds), nothing in assets_dev but layout elements.
**H-E4** the first lit beacon is preselected. **H-E5** the Lantern needs no engine change (data + Lua, below).

## Kreegan combat and motion, 2026-11-24

The gun-carrying Trooper (10011) uses the native `Ener` primary missile for 6D8+18 energy damage. On the open Gate Mesa four ranged attacks took a single knight from 440 HP to 298 in eight seconds. A separate 700-unit desktop encounter captured the bolt leaving the level barrel and dealing 41 damage. The Drudge retains his fire spell and the winged commanders keep their collar rod, pistol and cast. [Native shot](../../../../output/hesper_hive/E/trooper/trooper-energy-sequence.jpg) · [Combat log](../../../../output/hesper_hive/E/trooper/trooper-combat.log)

The selected Drudge strike comes from the MM9 Lesser Demon's `AttackMelee`. His claw reaches 1.341 m at 0.329 seconds against its 0.341-second contact marker. The game uses the original `Drudge_Running` and `Carbine_Running` gaits with run strides of 1.1026 m and 2.946 m. The Overseer and Kennelmaster Vharg use their original three-second `Overseer_Flight` for travel and idle. Across three cooked bodies, all 48 clips and 11,583 animation channels match the chosen sources. The four actor rows match the pre-review bindings except for the Drudge claw and its contact marker. [Drudge claw comparison](../../../../output/hesper_hive/E/mm9_motion/drudge-claw.mp4) · [Fresh native strike](../../../../output/hesper_hive/E/mm9_motion/selected-claw.jpg) · [Source and desktop checks](../../../../output/hesper_hive/E/mm9_motion/selection/verification.log)

The native `trooper_carbine.yml` scenario passed five times on the current Gate Mesa. Each run recorded four ranged attacks, damage to the knight and zero melee decisions. The Trooper stood at least 1,613 units from the knight at both sampled times. The 11-step `kreegan_mm9_motion.yml` encounter passed twice, recording the Drudge's run, claw and melee impacts plus the two commanders' pursuit and flight. The desktop capture shows the carbine discharging two 48-point energy hits. [Travelling bolt](../../../../output/hesper_hive/E/mm9_motion/selection/carbine-shot.jpg) · [Native encounter records](../../../../output/hesper_hive/E/mm9_motion/selection/README.md)

## Integration checks, 2026-11-24

- `townportal cast` casts the active character's own known spell. The existing `townportal` / `townportal web`
  open the Gate Master's window for inspection. In headless play, `hud_click(x,y)` sends native press and release
  events on the 640 × 480 UI. From Enroth use (498,461) for the Web tab and (473,411) for Travel. On Hesper,
  (130,280) selects Enroth, then (520,365) selects discovered New Sorpigal. Follow the pending move using
  `advance_runtime: {seconds: 1, follow_map_move: true}`. Native map pins use their source icon's content
  dimensions, including the logical size of a cooked, padded icon.
- `web_of_worlds.yml` accepts `first_open: {qbit, message, sound}` (one-time party state), a planet's
  `cleared_icon` and each signal's `icon`. The real planet art resolves from `worlds/hesper x2` in W's root.
- T's qualified `worlds/hesper/rendering/sky/...` rings load by path. Optional `eclipse: true` renders a
  dark disc and its corona. The Hesper sky map rule switches the Cinder preset on QBit 120060.
- A world contributes `potion_effects` in append mode with `idDomain: items`; out-of-range IDs and duplicate
  effects are errors. The Crucible Ember adds 15 to the seven persistent stat bonuses. The High Pyre's ward uses
  the actor behaviour's existing `qbit`, `setInvulnerable` and `suspendShield`. The Cinder meteor uses
  the moving Armageddon impact, descending 1,600 world units in 0.5 game seconds.
- `journal_quest` in scenario Lua now reads the running party's journal table after `load_game`; W found that
  queries used the uninitialized fixture loader when the first step loaded a native ending save.
- The checks that passed against the mounted root include `level_generation/projects/hesper_hive/tests/{web_of_worlds,crucible_ember,weather_and_sky}.yml`,
  the real-art Town Portal tour and the Cinder/Lantern tour. `tools/xeen/regressions.sh` runs the full unit suite,
  focused runtime tests, the release scenarios and its cross-world set on normal `assets_dev`.
- `world.yml` can assign a full-screen painting to a destination, for example `mapLoadingScreens: {hh_d03.blv: hh_load_derelict}`. Map names accept mixed case. The native loading screen checks the assignment for ordinary dungeon doors, return trips and cross-world moves. Full-screen transitions without an assignment use the continent, world or engine pool. Ordinary unmapped dungeon doors retain their outgoing scene and hourglass.
- The final game passed all 43 stock campaign and release scenarios and four Xeen data checks. The two world-travel runtime tests passed all 123 assertions. See `output/hesper_hive/E/uv_review/stock_campaign.log` and `output/hesper_hive/E/uv_review/game_travel_runtime.log`.
- A native desktop run entered the hive, returned outdoors and then entered the Derelict. The three actual file opens in `output/hesper_hive/E/destination_native.trace` match `hh_load_hive`, `hh_load_cinder` and `hh_load_derelict` in that order. The package maps five destination filenames to three paintings.
- The matched native Hall images show the red beam disappearing as Ward I (120005) breaks. These and the separate planet-cleansed image (120060) are in `E/real_captures/` under `output/hesper_hive/`. The six live `meteor-*` frames record the empty sky, four stages of descent and impact. `lantern-topics.png` shows the Lantern's portrait and topics in play.
- Outdoor headless play now creates and animates the same CPU decoration placements used by the desktop ray picker. The complete 130-step Cinder walk passes. Its former failure now hits the Brimstone Gap bowl at 268.52 world units and shows its authored text. The separate native chest/vent test opens chest 6, transfers loot, wakes the vent, switches it cold using the interaction key and verifies that state after a save/reload. The complete headless walk, focused bowl and normal desktop Cinder effect runs contain zero missing `pending0`–`pending7`, `m234` or `m262` sprite loads. The focused stock outdoor NPC test still opens its normal dialogue. Three live desktop Trigger presses confirmed the authored bowl text, the open cache and the cold vent, shown together in `E/keyboard-interactions.jpg`. See `E/bowl_interact.log`, `O/walk_final.log`, `W/cinder_props/focused.log` and `E/stock_outdoor_pick.log` under the same output directory.
- A shield row can use `requires_link: true`. The Grafted Custodian’s shield then starts full only with a living allied repair drone in range, breaks on its death pulse, and recharges if the other escort is still protecting it. The optional `link.source_group` on the drone row limits both contributions to Studio group 41. Ambient drones of the same type can walk through the command deck without supplying power or emitting a shield-breaking pulse. A missing source leaves it empty across map loads and saves. The isolated tests also cover pulling out of range, changing allegiance and taking damage before the first actor update. The 32-step `level_generation/projects/hesper_hive/tests/custodian_drone_links.yml` exercises the full bridge with additional ordinary drones present. `level_generation/projects/hesper_hive/tests/outdoor_shield_links.yml` exercises the outdoor runtime, including a death pulse and reload. Their logs are `W/custodian_drone_links/final.log` and `E/outdoor_shield_groups.log`.
- The final Derelict armoury has two flush 96×192 lamp mounts on opposite walls. Each samples U64–160 and V48–240 from the 256×256 hull variant. All four corners meet the adjoining hull at identical texels. [Native lamp capture](../../../../output/hesper_hive/D/joins/d03/lamp-plate.jpg) · [Regression](../tests/texture_joins.py)
- Native texture checks also found a missing half on three exterior door pictures. Both sides of the Kennels’ moving jaw gate meet at exactly V128. The four revised exterior doors sample each complete painting, including the furnace’s 128×128 grate. Studio’s standalone `doorway` now accepts a `textures.door` with `fit: true` and its native texel `size`. The existing default layout and mirrored leaves have regression coverage. Both Studio builds compiled. With W’s wall-alignment option included, all 520 Studio tests passed 172,490 assertions in `output/hesper_hive/O/fit_review/studio-wall-all-tests.log`. Native bounds, corner measurements and comparison captures are in `output/hesper_hive/E/uv_review/`.
- The ash-to-rubble approach at (5632, −960) exposed a shared outdoor terrain projection seam. Its two triangles selected 10.62% and 100% top projection at their common edge. The terrain mesh now stores the flattest adjacent face’s upward normal component at each vertex. Both sides of the lip reach 100%, then interpolate toward the cliff’s side projection. Matched native OpenGL 3.3 captures show the ripple-direction difference in the strips beside the lip fall from 81.5° to 20.4°. Two New Sorpigal controls preserve a flat grassy top and an 832–928-unit bank. The same Cinder approach passed with terrain anti-tiling both off and on. [Four native before/after views](../../../../output/hesper_hive/E/uv_review/bank-native-comparison.jpg) · [Original bank edge against native geometry](../../../../output/hesper_hive/E/uv_review/ash-bank-lip.jpg)
- Six jamb joins on the rotated Derelict hull now agree exactly in native texels. The earlier random horn-spire placements crossed every tested line of sight from the front of the Hall and all 81 eastern stair lines. With W’s final standards installed, all 324 rays are clear. Corner and ray receipts are in `output/hesper_hive/E/uv_review/{phase_measurements,hall_clearance_final}.log`.
- No external spending in E.

## Binary

- The pre-calibration OpenGL build is pinned at `output/hesper_hive/E/openyamm_terrain_bank`, SHA-256 `8e791cb56eef2a4b37257addaf564718e23c584b736c8fb684072d27a65cda3f`. It includes the stale-lighting decoration-export correction.
- Build command (lane E): `flock output/hesper_hive/locks/build.lock level_generation/projects/hesper_hive/tools/slot.sh
  24 cmake --build build-hesper --target openyamm -j16`.

## Interfaces

### Web of Worlds (lane W writes the data; lane T the art)

A world adds planets to the Town Portal's seventh tab through a table contribution in its `world.yml`:

```yaml
tableContributions:
  - {table: web_of_worlds, idDomain: qbits, mode: append, path: data_tables/web_of_worlds.yml}
```

No contribution anywhere: no Web tab, no cost (MM6–MM9 and Xeen unchanged). The file (all text English; localized
where drawn; chart positions in the Town Portal page's 640 x 480 units, the mockup's pixels halved):

```yaml
# Any of these QBits opens the tab (MM6 784 Enroth finished, MM7 783 either ending, MM8 228 the Endgame movie).
# A party standing on a planet's world always has the tab open (it must be able to go home).
unlock_qbits: [784, 783, 228]
locked_hint: "The gate web is silent. Finish the campaign of Enroth, Antagarich or Jadame to wake it."
open_hint: "Travel between worlds through the Ancients' gates."
# The worlds Town Portal already reaches, drawn on the chart; clicking one opens its first continent page that this
# installation has (Town Portal group names of town_portal_switch.txt). A node none of whose groups exist is hidden.
known_worlds:
  - {name: Enroth, subtitle: "Enroth · Antagarich · Jadame", position: [130, 280], radius: 13,
     continents: [TPEnroth, Antagrich, townport]}
  - {name: Xeen, subtitle: "Cloudside · Darkside", position: [75, 195], radius: 9, continents: [TPCloudside, TPDarkside]}
  - {name: Chedian, position: [90, 365], radius: 9, continents: [TPChedian]}
planets:
  - key: hesper
    world: hesper                     # maps of this world have the Web tab as their Town Portal home
    name: Hesper
    epithet: A Kreegan hive world
    cleared_epithet: A dead hive world
    status: INFESTED
    cleared_status: CLEANSED
    icon: hh_web_planet_hesper        # HUD texture (lane T): round planet art, drawn clipped to a circle
    position: [275, 195]
    radius: 20
    thread_from: Enroth               # the known world the live thread starts at (default: the first)
    threat: 4                         # stars on the THREAT badge
    cleared_qbit: 0                   # set: the planet is cleansed (ash-gold, 100 %)
    counters:                         # "label  done / total" rows; done = how many of the QBits are set
      - {label: Regions purged, qbits: []}
      - {label: Dungeons cleared, qbits: []}
      - {label: Directives, qbits: []}
    purge_qbits: []                   # the Purged meter: set / total of these (empty: every counter's QBits)
    beacons:                          # Travel destinations, in list order; the first lit one is preselected
      - name: "Gate Mesa · Cinder Reach"
        travel: "the Gate Mesa, Cinder Reach"   # rail text "Travel to Hesper: <travel>" (default: name)
        map: hh_cinder.odm
        position: [0, 0, 0]           # omitted: the map's start
        direction: 90                 # degrees, optional
        lit_qbit: 0                   # 0: always lit
      - {name: Creepmire beacon, map: hh_creep.odm, lit_qbit: 0}
    signals:                          # unreachable "?" nodes threaded to the planet
      - {name: Signal II, cleared_name: "Signal II · a frozen moon", position: [335, 325], radius: 8,
         epithet: "A faint answer on the web",
         message: "The signal is too faint to follow. Cleanse Hesper and the Lantern can trace it."}
```

Town Portal cast on a planet's map opens on the Web tab (needs no Town Portal group for the planet's continent); the
home continent tabs and the known-world nodes go home. Cost and mastery rules are Town Portal's.

### The Lantern follower (lane W: data and Lua only, no engine change needed)

`evt.AddFollowerNpc(npcId)` adds a free non-combat follower; clicking its portrait in the followers panel opens the
ordinary NPC dialogue with its npc.txt topics. Recipe: one `npc.txt` row (profession 0, Join N, Event A–C = three
topic ids), three `npc_topic.txt` + `npc_topic_text.txt` rows (Directives, Planet status, Signal), contributed via
`world.yml` (`npc`/`npc_greet` in an `npcs` id range, `npc_topic`/`npc_topic_text` in an `npc_topics` range, ids ≤
65535; see Xeen's world.yml); on arrival `if not HasFollowerNpc(N) then AddFollowerNpc(N) end`; per topic
`RegisterGlobalEvent(topicId, "Label", function() evt.SetMessage(...) end)` for live text. Do not set
`npcFollowers: false` in world.yml. Lane E verifies it in the game once W's rows exist.

### Ash fall (lane W writes the world file, lane O picks per map)

A world may carry `worlds/<id>/rendering/weather/weather.yml` (needs no world.yml entry): only `version: 1`, `maps`
and named `flakes` (unset fields take the built-in ash defaults: colour [0.58, 0.56, 0.6], fall 55, size [2.4, 4.8],
alpha [0.85, 0.7], sway 55, sway_rate 0.55, haze [2500, 12000]). New keys: `density` (0–1 share of the flake budget),
`embers: <look>` (another look drawn with it at the same strength), a negative `fall_speed` rises, and a map's
`always: ash` (ash all day, every day, at `peak`). Flakes are shader discs (no texture).

```yaml
version: 1
flakes:
  hh_ash:    {color: [0.5, 0.47, 0.46], fall_speed: 38, size: [2.2, 4.4], alpha: [0.8, 0.65], sway: 45,
              sway_rate: 0.4, haze: [3000, 14000], embers: hh_embers}
  hh_embers: {color: [3.2, 1.3, 0.35], fall_speed: -30, size: [0.9, 1.8], alpha: [1.0, 0.85], sway: 25,
              sway_rate: 1.6, density: 0.05, haze: none}
maps:
  hh_cinder.odm: {always: ash, peak: 0.6, ash_look: hh_ash}
```

### Cleansed sky (lane T presets, lane W/O data)

In a world's `rendering/sky/sky.yml` `maps`, an entry may be `{theme: <theme>, when_qbit: [{qbit: N, theme: <theme>}]}`:
the last rule whose QBit the party has wins. Outdoor skies and open BLV skies read the theme on map entry, a changed
quest revision and a save load. Both use the same sky transition. Pin a
preset with the theme's `preset:` key, e.g. `themes: {hh_cinder: {preset: hh_cinder}, hh_cinder_clean: {preset:
hh_cinder_clean}}`, `maps: {hh_cinder.odm: {theme: hh_cinder, when_qbit: [{qbit: <Ward I / region purged>, theme:
hh_cinder_clean}]}}`.

### Shaders

Proposal (2026-11-23), best value first:
1. **Ember seams that breathe** (done): terrain library `emissive: {color, threshold, pulse: {amount: 0-1, seconds}}`
   makes a layer's glow pulse by ± amount over the period, in slow patches across the ground. Lane T sets it on the
   Cinder lava-crust / ember layers of its library. Steady when absent (no change anywhere else).
2. **Flowing lava**: already in the engine (`liquids.yml` kind `lava`: animated, self-lit, flow along authored
   faces). Lane T/W: give Hesper's lava tiles and textures a `worlds: [hesper]` liquid entry of kind lava.
3. **Wet flesh membrane sheen with pulse** on BLV/BModel surfaces (surface materials class with a world pulse):
   next, if time allows.
4. **Heat haze over lava** (a screen distortion pass): the costliest; only after 1–3.

## Requests

- **T**: `hh_web_planet_hesper` (round planet, ~256 px, x2 HUD icon in the world's icons_x2), the Web tab glyph is
  drawn by code. Terrain library: `emissive.pulse` on Cinder ember/crust layers; a `worlds: [hesper]` lava liquid;
  sky presets + themes for the cleansed swap.
- **W**: world.yml `tableContributions` entry for web_of_worlds; `rendering/weather/weather.yml` and
  `rendering/sky/sky.yml` in the world package (formats above); real QBits for counters, beacons, cleared.
- **W**: the `web_of_worlds.yml` above in the hesper world package with real QBits and beacon positions; the Lantern
  rows and Lua.

## Log

- 2026-11-23: Web of Worlds, ash fall, cleansed sky, terrain ember pulse, console `townportal`, unit tests,
  scenarios and fixture written; untested at the pause (see State).

- 2026-11-23: lane started; build tree configured; interfaces for Web of Worlds and the Lantern published.
- 2026-11-24. W’s live 149-step route from the completed MM6 save passes outbound and return Town Portal casts, the Lantern dialogue, bosses, First Ward and final reload. The isolated Crucible Ember test now compares the character's seven effective attributes before drinking and after reloading the saved game (10 to 25 for each). The live ash and sky test also passes.
- All 3,186 ordinary unit cases and 4,557,267 assertions passed, including the destination loading pages, link-supplied shields and donor groups, and continuous terrain projection. The three terrain cases alone passed 60,561 assertions. See `output/hesper_hive/E/uv_review/{game_all_units,terrain_focused}.log`. The historical missile test mounts the retired world's unchanged tables on the current stock package and preserves all 558 original assertions. The untouched baseline failure and the passing focused and full runs are in `output/hesper_hive/E/{retired_stage_baseline,legacy_retest,units_mount}.log`.
