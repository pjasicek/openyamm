# Lane E: state

Kept by lane E's worker (PLAN.md rule 20). Newest first in each section.

## State

- **Orchestrator note, 2026-12-06 17:19 (during the pause):** release 3.11 (session openyamm-38) committed SaveVersion 208
  (MAW sync) without Kore's event box heading. The orchestrator moved `SaveVersionEventBoxHeading` to **209** and set
  `SaveVersion = 209` in `game/maps/SaveGame.cpp` (so 3.11's 208 saves read right), changed the heading test's
  comment in `tests/EventScriptingTests.cpp` to 209, and changed `CHECK_EQ(version, 208u)` to
  `CHECK_GE(version, 208u)` in `tests/MawSync37601b87SpellstrikeTests.cpp` and
  `tests/MawSync37601b87RepairIdentifyTests.cpp`. Not built: first thing at resume, build and run the unit suite
  (the save tests above), then the full proof; the next save field takes 210. Also left out of 3.11: the
  ActorModelManifest attack_timing change and ScriptedMapRegressionTests' attack_timing case.

- 2026-12-05 21:5x (stint 6, **PAUSED by the orchestrator: the user paused all Kore work**): nothing of lane E's
  runs, nothing built or published this stint, **no source file edited** (the tree is as batch 7 left it). The one
  game run of this stint (a diagnostic, below) was still queued for a heavy slot and was stopped before it started.
  Published binaries unchanged (batch 7). Resume only on the orchestrator's word, from In flight's first entry.
- 2026-12-05 21:46 (stint 5, end): **batch 7 published**: `openyamm` `3c2795ec...67f21a4d20a` (an actors.yml entry's
  `attack_timing: clip | sprite`; a weather.yml map entry's `snow_look`). Proof `output/kore/E/proof/batch7/`: unit
  tests 3317, runtime tests 147, 16 release scenarios without Kore, Hesper's two, Xeen regression scenarios 53 of 53,
  `proof=0`. Nothing of lane E's runs. A fresh worker continues from Next.
- 2026-12-05 20:02 (stint 5): **batch 6 published**: `openyamm` `defa0751...ff94c074` (flake `clouds`, E-3
  `onChargeEnd`, sky `moon_phase`), `oymap` `bee0cac5...` 19:48 (W-7 `follows`, W-6 `spin`/`bodies`). Written after
  it, not yet built: the per-actor `attack_timing` (lane W's item a) and the map `snow_look` (In flight).
- 2026-12-05 19:3x (stint 5): **W-9 part 4 (the bake) landed** in `tools/lighting/` (no binary); **W-9's "done when"
  passes on a Studio fixture deck** (`kore/tests/engine/w9_deck.yml`), all but a guest (CO-228). Next: lane T's flake
  `clouds` key (orchestrator), then E-4.
- 2026-12-05 19:10 (stint 5): **`oymap` published** (`5551d0c8...81255c3c`): W-9 part 3 (Studio `destructible`,
  `trigger_volumes`, `trigger: called`). K-24's Warden: no engine fault (Done). Next: W-9 part 4 (the bake).
- 2026-12-05 18:48 (session openyamm-37, stint 5): **`oymap` published** (`3b07e94b...7571d02c`): atmosphere.yml
  `view_distance` now takes up to 6 (was 3; K-36's 4 for the decks). Next this stint: W-9 part 3 (Studio
  `destructible`, trigger volumes), part 4 (the bake), E-4, wave 2's W-7, W-6, E-3.
- 2026-12-05 18:37 (session openyamm-37, stint 4): **batch 5 published** (`openyamm` `85e73723...a19f130`, `oymap`
  `edf57345...0bbfcd11`): W-9 parts 1 and 2, `evt.SetMapActorHp` outdoors, `evt.VoiceQueueBusy()`,
  chest `refill: false` (game and Studio). Earlier this stint: **M-2 published** 17:55; E-1 indoors resolved (a test
  fault); the S-4 sheet made. Open: W-9 parts 3 (Studio) and 4 (bake), E-4.
- 2026-12-05 17:3x (session openyamm-37, stint 3): stopped at a clean point (everything built is published; state
  current). Published this stint: S-3 (14:04), Studio `tile:` (17:10), batches 2 and 3 (17:30). Open: E-1 indoors
  (its runtime case fails, below), the S-4 sheet beside the mock-ups on the Kore root, lane W's note (4), M-2, wave 1
  (W-9, E-4).
- **Published binaries** (`output/kore/bin/`; run them from there, never from `build/`):
  - `openyamm`, 2026-12-05 21:46, sha256 `3c2795ecab004122...6db267f21a4d20a`: batch 7 (`attack_timing` per actor
    entry, `snow_look`), and everything below.
  - (earlier) `openyamm`, 2026-12-05 20:02, sha256 `defa0751a47a4743...b15bef67fa3ceb8ff94c074`: batch 6 (flake `clouds`, E-3
    `onChargeEnd`, sky `moon_phase`), and everything below.
  - (earlier) `openyamm`, 2026-12-05 18:37, sha256 `85e73723...56d1957a19f130`: batch 5 (W-9 parts 1 and 2, SetMapActorHp
    outdoors, VoiceQueueBusy, chest `refill`), and everything below.
  - (earlier) `openyamm`, 2026-12-05 17:55, sha256 `9b0af676...fe8bde23`: M-2, and everything below.
  - (earlier) `openyamm`, 2026-12-05 17:30, sha256 `5b404303...68798a63`: batches 2 and 3 (lane C's held clip, S-4, S-10,
    E-1, shields for a second world, S-8, E-5, the turn-based fall's pace, `evt.KillMapActor` outdoors, `peaceful`
    summons, the scenario `lua_event` fix), and everything below. Earlier: 14:04 `66e232e2...34ad2c` (S-3), 13:32
    `5976f544...39ee88ca` (W-1, the mount switch, S-5, S-13, W-12, S-1, S-2, S-11, the turn-based fall and queue
    fixes, the voice queue's passing remarks), 12:56 `1c5f303c...`, 12:48 `ec5ae59c...`, 12:41 `d1dff45c...`, 11:4x
    `aca23a46...`.
  - `oymap`, 2026-12-05 19:48, sha256 `bee0cac562bb1b8f...f9d7ff0c0178a`: W-7 water `follows`, W-6 turn `spin` and
    `bodies`, and everything below.
  - (earlier) `oymap`, 2026-12-05 19:10, sha256 `5551d0c898eaae5e...4934281255c3c`: W-9 part 3, and everything below.
  - (earlier) `oymap`, 2026-12-05 18:48, sha256 `3b07e94b2230956c...9f096e822ddf7571d02c`: atmosphere `view_distance`
    up to 6, and everything below.
  - (earlier) `oymap`, 2026-12-05 18:37, sha256 `edf57345...0bbfcd11`: objects.yml chest `refill: false`,
    `oymap flow` answers `evt.VoiceQueueBusy`, and everything below.
  - (earlier) `oymap`, 2026-12-05 17:10, sha256 `1c8fb172...78c5b506`: ground zone `tile:` (K-35).
    Earlier: 13:01 `721374b3...41c5e8aa`: W-10's words (indoor `dormant`; sketch actors'
    `dormant`, `height`, `patrol`), the mount switch, the new `evt` names for `oymap flow`. Earlier: 11:44
    `2eec9f6f...` (unedited).
  - `openyamm_model_texture_cook`, 11:4x, unedited sources, sha256 `9b1b0447...fd280983d`.
  - The game reads compiled shaders from `build-kore/runtime/shaders` whichever copy runs.
- **Does a binary hold the mount switch?** `<binary> --help 2>&1 | grep -c -- --mount-world` prints 1 (it has it)
  or 0 (it does not, and would mount Kore). `nm` finds nothing (the binaries are stripped). Today (14:05):
  `output/kore/bin/openyamm` 1; `build/game/openyamm` (12-04 22:48), `build-hesper` (11-30), `build-xeen` (12-01)
  all 0.

## Done

- **Batch 6 (contracts; stage in the entry's last line, updated when published):**
  - **Flake look `clouds` (lane T, game):** a weather.yml `flakes` look (engine or a world's) takes `clouds: <0..1>`,
    the share of the spell's cloud cover (0.6 + 0.4 x peak) its flakes bring; default 1 (as before: Hesper's ash keeps
    its clouds). Example (Kore's world weather.yml): `flakes: {kr_petals: {..., clouds: 0}}` with `maps: {kr_firstleaf.odm:
    {always: ash, ash_look: kr_petals, ...}}`: the petals fall from a clear sky, so the baked sun, the sky light and the
    ladder stay as on a clear day. Test `tests/WeatherModelTests.cpp` "a flake look's clouds share: petals from a clear
    sky keep the sun, ash keeps its clouds (Kore)". Code `game/outdoor/WeatherModel.{h,cpp}` (`WeatherFlakeLook::clouds`,
    `sampleRolledWeather`).
  - **E-3 `onChargeEnd(self, s, hit)` (game):** a scripted actor's handler runs at its next step after each end of its
    `charge` modifier's dash: `hit` true when it struck the party, false on a miss (blocked, a ledge, its length);
    `self:position()` is where it stopped; indoors and outdoors (turn-based too: the same charge code). Example:
    `onChargeEnd = function(self, s, hit) if not hit then self:say("It crashes into the wall") end end`. The engine's
    behavior library (`assets_dev/engine/behaviors/behavior.lua`) accepts the name. Tests
    `tests/ActorBehaviorRuntimeTests.cpp` "actor behaviour hears how its charge ended ...", runtime
    `tests/MonsterModifierWorldTests.cpp` "a charger's script hears its hit and its miss ...". Code
    `game/gameplay/ActorBehaviorRuntime.{h,cpp}` (`chargeEnded`), both world runtimes' `handleChargeEvent`.
  - **Sky preset `moon_phase` (optional item, game):** a sky preset takes `moon_phase: <0..1>` (0.5 full): the moon
    keeps that phase whatever the calendar says (default: the calendar plus `moon_phase_offset`, as before). Test
    `tests/SkyStateTests.cpp` "a preset's moon_phase holds the moon's phase ...". Code `game/render/SkyPresets.{h,cpp}`,
    `SkyState.cpp`.
  - **W-7 water `follows` (Studio):** objects.yml `water[].follows: <door or mover id>` writes the scene volume's
    `mover_door_id` (the door's number in ids.lock.yml `doors`): the surface rises and falls with that door's or mover's
    first vertex (the engine's DrainWater rule). Test `openyamm-studio/tests/CoreTests.cpp` "W-7 (Kore): water `follows`
    a mover ...". Game fixture `kore/tests/engine/w67_room/` + `w67_room.yml`.
  - **W-6 turn `spin` and `bodies` (Studio):** `movers[].turn` takes `spin: {degrees_per_second (signed), spin_up_seconds,
    spin_down_seconds (1 default), start_on}` (the scene mover's `spin` about the turn's line; `degrees` may be left out:
    no swing, no travel; corners checked all the way round) and `bodies: ignore | hold | reverse | push`. A script
    switches it with `evt.SpinMover(<door number>, "on" | "off" | "toggle" | "reverse")`. Test `CoreTests.cpp` "W-6
    (Kore): a turning mover's `spin` keeps it turning ...". Game fixture as W-7's.
  - Stage: **W-6 and W-7 PUBLISHED 19:48** (`oymap` `bee0cac5...`; proof `output/kore/E/batch6/`: `oymap_tests` 579 of
    579, four classic examples byte-identical with the baseline oymap (`parity_194609`), `gen.mjs --check` clean). **In
    the game** (`kore/tests/engine/w67_room/make_mount.sh` with the new oymap and game: the fixture room built, installed
    into the mount `output/kore/E/W-67/mount` by `oymap install --mount`, `w67_room.yml` run): the sweep bar spins from
    the start (rate 1), the party wades in the 48-deep pool, the gauge block opens (rises 200) and the party's eye is
    under water, it closes and the party wades again, `evt.SpinMover(2, 'off')` stops the bar
    (`output/kore/E/W-67/run.1796496469.log`). Not asserted in the game: the push (`bodies: push`; the engine's own
    mover tests cover it) and the turn-based swimmer. Game
    items (clouds, E-3, moon_phase): **PUBLISHED 20:02** (`openyamm` `defa0751...`). Proof (`proof.sh batch6`,
    `output/kore/E/proof/batch6/`): unit tests 3316, runtime tests 147, 16 release scenarios without Kore, Hesper's two,
    Xeen regression scenarios 53 of 53, all pass; lane E's engine scenarios on it: 15 pass (W-9 deck, W-6/W-7 room,
    E-4, K-24, held hours, M-2 ...; the two `*.arena.yml` the runner tried as scenarios are fixtures, now skipped:
    `output/kore/E/batch6/engine_scenarios.log`).
- **E-4, the `mm9_ai` flier on a row that is not MM9's, outdoors: PASSES, no engine change (2026-12-05 19:4x).**
  `kore/tests/engine/e4_pruner_outdoor.yml` with the arena `e4_pruner.arena.yml` (Kore root, `kr_p1.odm`, Kore's Pruner A
  12010 with `mm9_ai: {archetype: flier, movement: fly}` from Kore's modifiers.yml, the party on the terrace): in 20 s it
  notices with its taunt, then six times over pursues, passes the party striking (`fly_pass`, `attack_melee`), backs
  off upward and swoops back (`back_off up`, `swoop`), never `wait_cooldown` (log `output/kore/E/E-4/probe1.log`; the
  asserts pass on the published binary: `output/kore/E/E-4/run2.log`). Lane W's first Pruner may use the loop as
  written; the fallback (the native melee flyer) is not needed.
- **W-9 part 4, the bake: LANDED 2026-12-05 19:3x** (`tools/lighting/bake_outdoor.py`, `land_shade.py`; used from the
  repository, nothing to publish).
  - Contract: `bake_outdoor.py` reads the scene's `destructibles`. One that is not `thin` is a hide run of the cogs of
    its models' standing faces (`land_shade.destructible_runs`), so `hide_groups` makes it a land-shade state that the
    game lays when its faces are all hidden, which a break does: its shade leaves with it. Each such face needs a cog
    and none of its cogs may lie on another model (Studio's `destructible` gives each its own); else the bake stops and
    names it. A `thin` one is charted and lit but casts nothing (its faces bake from a companion object of the page that
    no other surface's rays see). At most four breakables (with the script's hide groups) overlapping in one cluster,
    else the bake stops (the existing `MAX_CLUSTER_GROUPS`, PLAN 10.21). A map without destructibles bakes as before.
  - Proof: `tools/lighting/test_land_shade.py` (new "destructibles are runs of their cogs and thin ones their faces")
    and `test_bake_geometry.py`: 26 pass. **A map without destructibles bakes to its installed bytes**: xeen_x7 (its
    recipe's producer is the pre-change `bake_outdoor.py`, sha256 `34af2d3d...`, reconstructed exactly in
    `output/kore/E/W-9/bake/bake_outdoor_before.py`), baked in scratch with the new producer and its installed profile:
    the `.lighting` differs from the installed one only in the 8-byte digest of its recipe entry (the recipe hashes the
    producer) and the `.landshade` only in its 8-byte lighting hash (`compare_bake.py`, `xeen_x7_compare.txt`).
    `stale_bakes.py --check`: 0 stale (`stale_check.log`).
  - Docs: `tools/lighting/baked_outdoors/README.md` ("Faces an event hides"), `FORMAT.md`.
- **W-9 "done when", on a fixture deck: PASSES 2026-12-05 19:3x** except a guest. `kore/tests/engine/w9_deck/` (a
  Studio project from odm_v2_vale: a glass pane `thin`, a stone block, a box, `trigger: called` events),
  `w9_deck/make_mount.sh` (builds it with the published oymap, bakes it with the new producer in a scratch root of
  links, assembles the test mount `output/kore/E/W-9/deck/mount` with a map_stats row 9990 through MM8's world.yml
  contribution, runs the scenario). Scenario `kore/tests/engine/w9_deck.yml` passes on `openyamm` 18:37
  (`output/kore/E/W-9/deck/run.1796494806.log`): the pane's hits run `on_damaged` twice and its break `on_destroyed`
  once; the block's shade: before the break direct sun 0 at (-11770, 9722), after it the land-shade state is laid and
  direct sun 0.53, the same after a save and a load and after a refill (800 days away; the map variable reset, both
  stay broken, no event ran again); the thin pane never shaded the land (0.53 beside it); the box ran its event on each
  of two walks in. Bake log: `LAND SHADE GROUP [2] 5 faces`, `THIN DESTRUCTIBLE FACES 5`.
  - Not done: a guest (a two-game scenario; CO-228 in `devdocs/plans/MULTIPLAYER_OPEN_ITEMS.md`, the co-op lane's);
    the inspect title on the deck (the scene carries it, Studio's test checks it, part 1's runtime case shows it; no
    desktop capture on the deck).
- **W-9 part 3, Map Studio (for lane O): PUBLISHED 2026-12-05 19:10** (`oymap` `5551d0c8...`).
  - Contract (free now): a sketch structure built of faces (any kind but `decoration` and `building`; not with `hidden`)
    takes `destructible: {hp (required, whole, from 1), material: stone|wood|glass|metal (default stone: the effect
    openyamm:fx/destructible/<material> and the default sound Events/stonecrumble.wav, shatterwood02.wav,
    glass_smash.wav, metalbreak03.wav), sound, effect_scale (0 to 8], damage (default true; false: only once a script
    allows it), trigger_only, title (default: the structure's `title`), description, thin, on_destroyed, on_damaged}`.
    The build writes the scene's outdoor destructible (W-9 part 1's keys) bound to every model named after the
    structure (the first its `bmodel_index`, the rest `auxiliary_bmodel_indices`), its number in ids.lock.yml
    `destructibles` under `destructible:<structure id>` (from 1, in sketch order: the number evt.DestroyDestructible
    takes); every face of its models carries its own cog `cog:<structure id>` (the number `HideThing` uses, and what
    the bake groups by). Words: effects `{destroy: thing:x}`, `{breakable: thing:x}`, `{unbreakable: thing:x}`,
    condition `{destroyed: thing:x}`. `on_destroyed` / `on_damaged` name an entry of the sketch's `events` (evt:<id>)
    or a structure's own event (evt:thing:<id>, a structure that carries an event: lane O's hook structures work).
    `events[].trigger: called`: a handler nothing runs by itself (no load, timer or click). Sketch `trigger_volumes:
    [{id: volume:<name>, at: [x, y] cells, size: [width, depth, height] map units, bottom: over the land at `at`
    (default 0), event: evt:<id> | evt:thing:<id>, on: true}]`: the scene's trigger volume (middle at land + bottom +
    height/2, half extents, `{action: event, event: N}`), its event run each time the party walks in. `oymap audit` counts
    destructible and volume events as run by the engine. Example (Firstleaf's pane): `{id: thing:lm_glasshouse_s_1_pane1,
    kind: model, ..., title: A glasshouse pane, translucent: true, destructible: {hp: 40, material: glass, thin: true,
    on_destroyed: evt:pane_1_broken}}` with `events: [{id: evt:pane_1_broken, trigger: called, lua: ...}]`.
  - Test: `openyamm-studio/tests/OutdoorTests.cpp` "W-9 (Kore): a structure's `destructible`, `trigger: called` events
    and trigger volumes reach the scene" (a full build: the game's scene loader reads both destructibles and the
    volume back with every key; the cogs are the structures' own and on every face of their models; the Lua tests
    and breaks by the scene number; called events are not load events; refused: a decoration, a hidden one, a missing
    event, a volume without its event); "the event words of this batch ..." now counts six triggers.
  - Proof (`output/kore/E/W-9/studio/`): `oymap_tests` 577 of 577 (`oymap_tests2.log`); four classic examples
    byte-identical with the baseline oymap (`parity_191016`); `gen.mjs --check` clean.
  - Code: `openyamm-studio/schema/sketch.schema.json`, `core/OutdoorEvents.{h,cpp}` (`outdoorDestructibleKey`,
    `destructibleNumber`, the words), `core/OutdoorThings.{h,cpp}` (`OutdoorDestructiblePlan`,
    `OutdoorTriggerVolumePlan`, `raiseDestructibles`, `raiseTriggerVolumes`, `calledEvent`, `trigger: called`),
    `core/OutdoorBuild.cpp` (`outdoorBreakableNodes`, the scene writer), `core/Audit.cpp`, `README.md`.
  - Not yet: the bake (part 4: until it lands, bake a map with a non-thin destructible and its shade stays on the land
    after the break; thin ones still cast); a fixture deck played in the game.
- **K-24, the Hatch Warden in turn-based mode (lane C's finding, orchestrator 18:5x): NO ENGINE FAULT, 2026-12-05 19:2x.**
  The Wardens fire and hit in turn-based mode on the published binary (`openyamm` 18:37). Proof: `kore/tests/engine/
  k24_warden_tb_damage.yml` and `k24_warden_rt_damage.yml` (kr_d01 on the Kore root, no arena and no Immortal cheat,
  every map actor that can be hurt killed but the Wardens 9 and 10, the party at lane C's point (4600, -1000)): turn-based,
  the party is full when the mode starts, the two Wardens launch 8 Lasers in 3 turns, all 8 strike the party
  (`OPENYAMM_INDOOR_PROJECTILE_DEBUG`: `resultDirectParty=1`), and it ends at 204/340, -19/274, 213/213, -2/152; real
  time 3 Lasers in 4 s, 3 strikes (logs `output/kore/E/K-24/tb_damage2.log`, `rt_damage2.log`). The decision trace
  (`k24_warden_tb.yml` with the arena `k24_warden.arena.yml`, `output/kore/E/K-24/run1.log`) shows `attack_ranged` on each
  of its turns, as in real time (`rt1.log`).
  - Why lane C saw no shot: its headless check (`output/kore/C/tb/warden_tb.yml`) runs `setup_shortcut: {kind:
    immortal}` (the Immortal cheat: the party takes no damage, so its health never moved after the real-time second) and
    counts live 12109 missiles only between turns (a Laser at 6,000 lives about 0.2 s). The windowed captures (26 per
    phase) most likely missed the attack: it lasts 0.875 s.
  - Not the one-second limit: a granted actor's attack is waited for up to 3 s (`ActorTurnActionMaxTicks` 384 ticks,
    `game/gameplay/TurnBasedCombatRuntime.cpp`); the wait stage's 1 s (`ActorActionResolutionMaxTicks`) applies to an
    attack still running when the movement wait ends. `anchored` and the immobile turret are not the cause either.
  - Seen, for lane C (data, no remedy needed for K-24): the row's stand-in sprite is MM8's `m389` (monster_descriptors),
    whose attack is 0.875 s with `contact_frame: 3` (`engine/rendering/sprite_attack_timing.yml`), so the Laser leaves
    at 0.367 s of the action and the Charge clip's wind-up (its 1.017 s key) is compressed into those 0.367 s
    (`resolveActorAttackTiming`, `WorldFxSystem` "Marked actions"): the Charge plays fast, in real time too. A row whose
    sprite has no contact frame and an action of at least 1.017 s would let the clip's key time the shot.
- **Studio `view_distance` cap (orchestrator, for lane O and K-36): PUBLISHED 2026-12-05 18:48** (`oymap`
  `3b07e94b...`). atmosphere.yml `view_distance` 0.5 to 6 (was 0.5 to 3); the game takes any positive scale (no
  engine change). Test `openyamm-studio/tests/OutdoorTests.cpp` "atmosphere view_distance takes up to 6 (Kore's decks
  hold 4, K-36) and is the scene's scale" (4 and 6 pass the schema, 6.5 and 0.4 are refused, a build at 4 writes
  `view_distance_scale: 4`). Proof (`output/kore/E/studio_vd/`): `oymap_tests` 576 of 576; four classic examples
  byte-identical with the baseline oymap (`parity_184845`); `gen.mjs --check` clean. Code: `schema/atmosphere.schema.json`.
- **Batch 5 (W-9 parts 1 and 2, `evt.SetMapActorHp` outdoors, `evt.VoiceQueueBusy()`, chest `refill: false`):
  PUBLISHED 2026-12-05 18:37** (`openyamm` `85e73723...`, `oymap` `edf57345...`; copies in `output/kore/E/W-9/after/`).
  - **W-9 part 1 (contract, free once published):** an ordinary (classic) outdoor map's scene may carry
    `destructibles` (a whole BModel each, the outdoor entry: `source_object_index`, `runtime_object_id`,
    `source_name`, `binding: {target_kind: odm_bmodel, bmodel_index, bmodel_name, auxiliary_bmodel_indices}`,
    `initial_hp`, `initially_damage_enabled` (default false), `trigger_destroy_only`, `destruction_sound`) with the
    indoor contract's additions: `effect`, `effect_scale`, `destroyed_event` (once, at the next world update after it
    breaks), `damaged_event` (after every damaging hit), `title`, `description` (right-click inspect outdoors, as
    indoors), `thin` (read by the bake, part 4). Blows, missiles and blasts break it (the existing outdoor path); it
    stays broken over a save and a load and **over a refill** (outdoor destructible state is now kept through a
    refill; no shipped scene has outdoor destructibles). An outdoor scene overlay may carry `destructibles` and
    `trigger_volumes` (each replaces the base scene's). Doc: `devdocs/INDOOR_DESTRUCTIBLES.md` "Outdoor maps".
  - **W-9 part 2 (free once published):** classic maps take `trigger_volumes`; a new output
    `{action: event, event: <map event>}` (no target) runs the event each time the party walks in.
    `OutdoorWorldRuntime::partyInsideTriggerVolume` is the one test of "the party is inside" (for CO-111).
  - Tests: runtime `tests/OutdoorClassicMechanismTests.cpp` "classic outdoor scenes accept typed mechanisms,
    destructibles and trigger volumes (Kore W-9)" and "a classic outdoor map's destructible breaks with its effect,
    title and saved state (Kore W-9)"; scenario `kore/tests/engine/w9_outdoor_destructible.yml` (fixture
    `w9_outdoor_destructible.mount`: New Sorpigal's tavern sign as destructible 901, a road volume): the hit runs the
    damaged event, the break the destroyed event once, broken after a save and a load and after a refill (the map's
    variable reset, the sign did not, its event did not run again), the volume ran its event on each walk in
    (log `output/kore/E/engine_runs/w9_outdoor_destructible.1796490956.log`).
  - Not done: a fixture deck built by Studio (part 3), the bake (part 4), a two-game scenario; a guest's debris
    outdoors is CO-228 in `devdocs/plans/MULTIPLAYER_OPEN_ITEMS.md`.
  - **`evt.SetMapActorHp` outdoors** (orchestrator, for lane W): as indoors, the living actor's hit points become hp
    within 1 and its maximum. Runtime `tests/MonsterModifierWorldTests.cpp` "outdoors evt.SetMapActorHp sets ...";
    lane W's `kore/tests/w1_mister_fight_out.yml` passes with this binary on the Kore root
    (`output/kore/E/W-9/mister_out_*.log`).
  - **`evt.VoiceQueueBusy()`** (lane W's note 4): true while a spoken line plays or waits, or one was asked for since
    the queue last took the lines (earlier in this event or frame); the screen runtime mirrors the queue into
    `EventRuntimeState::voiceQueueBusy` each frame (runtime only, not saved). Example:
    `if not evt.VoiceQueueBusy() then evt.PlayVoiceLine(text, sound, seconds) end`. Test `tests/VoiceLineQueueTests.cpp`
    "evt.VoiceQueueBusy says whether a line plays or waits, or was asked for this frame (Kore)". `oymap flow` answers
    false.
  - **Chest `refill: false`** (orchestrator, for lane D): a loot container of a map's item source with `refill: false`
    keeps its record, its opened flag and its opened items through a map refill, indoors and outdoors (default true:
    refills as before; MM9's `should_repopulate` is still not read). Map Studio: objects.yml `chests[].refill: false`
    writes it (refused with `random_levels`: that chest is the game's own record). Tests: `tests/MapItemSourceTests.cpp`
    "a chest that says refill: false keeps ..." (the parser and the kept entries), Studio `tests/CoreTests.cpp` "a
    chest with `refill: false` ...". Not run: a refill scenario with a real canister (lane D's Rind can, once it uses
    the key).
  - Proof (`proof.sh batch5`, `output/kore/E/proof/batch5/`): unit tests 3313, runtime tests 146, 16 release scenarios
    without Kore, Hesper's two, Xeen regression scenarios 53 of 53. Studio: `oymap_tests` 575 of 575; four classic examples
    byte-identical with the baseline oymap (`output/kore/E/W-9/studio_parity_182921`); `gen.mjs --check` clean.
- **M-2 the star chart with every planet: PUBLISHED 2026-12-05 17:55** (`openyamm` `9b0af676...`).
  - Contract (free now): every planet of the mounted worlds' `web_of_worlds.yml` (those the ruleset offers) is drawn
    with its thread; a click on a disc chooses it and the panel shows that planet; the chart opens on the planet the
    party stands on, else the last one chosen (this session), else the first. New planet keys, all optional (a planet
    without them looks and reads exactly as before): `named_qbit` with `unnamed: {name, epithet, status, icon,
    message}` (until the QBit is set the planet shows these; travel stays open); `message`, `cleared_message` (one line
    under the status, two at most: the art and texts move up to make room); `course_to: <known world>` (while named
    and not cleared, the thread to that world runs as a course: dashes from the planet to it, in the planet's colour);
    `colour`, `cleared_colour` (six hex digits: halo, thread, badge and bar); `progress_label` (the bar's label instead
    of "Purged"). The legend lists the known worlds, each planet's status words in its colours (a planet without colours:
    "Infested" and "Cleansed" as before) and "Signal". A signal inside another planet's disc is that planet's and is
    hidden while the planet is on the chart (Hesper's Signal II where Kore stands). `tools/l10n.py` extracts
    `cleared_message` and `progress_label` too. Lane W's Kore data (`world/.../web_of_worlds.yml`) already carries all
    of it.
  - Tests: `tests/WebOfWorldsTests.cpp` "a second planet's unnamed state, line, course, colours and bar label (Kore
    M-2)"; scenario `kore/tests/engine/m2_kore_travel.yml` on the Kore root (`--asset-root output/kore/root`): the
    chart opens on Hesper, a click on Kore (unnamed) and Travel land on kr_rind.blv; on Kore the chart opens on Kore, a
    click on Hesper and Travel land on Kreegfall (log `output/kore/E/M-2/travel_*.log`).
  - Drawn: Kore absent, Hesper's chart before and after (`tours/m2_chart.tour.yml`, captures
    `output/kore/E/captures/m2_before/`, `m2_after/`, compared with `kore/tests/engine/compare_pairs.py`): cleansed
    and signal states identical (0 pixels over 8); infested differs in 184 pixels, all on the live thread's running
    dashes (their phase depends on the clock; crop `m2_thread.png` showed the same dashes shifted), nothing else. Kore
    mounted (`tours/m2_kore.tour.yml`, `output/kore/E/captures/m2_kore/`): both planets, Kore unnamed, named with the
    course, fallow. Sheet beside paintings i01 to i03: `output/kore/review/E/m2_sheet.jpg`.
  - Proof (`proof.sh M-2`, logs `output/kore/E/proof/M-2/`): unit tests 3311, runtime tests 144 (with E-1 indoors), 16
    release scenarios without Kore, Hesper's two, Xeen regression scenarios 53 of 53.
  - Code: `game/tables/WebOfWorldsTable.{h,cpp}`, `game/ui/GameplayWebOfWorlds.cpp`, `game/ui/GameplayUiController.h`
    (`webPlanet` optional), `game/ui/GameplayUiRuntime.{h,cpp}` (ruleset filter, last chosen planet), `tools/l10n.py`.
  - Seen, not changed: a halo is sometimes missing in one frame (`unnamed_a`, `fallow_a`: Hesper without its glow);
    the glow's translucent texture is made per alpha value as the pulse runs, so it predates M-2.
- **E-1 indoors: RESOLVED 2026-12-05 17:5x.** The runtime case "missile_spawn ... indoors (Kore E-1)" never moved the
  missile: it stepped `IndoorSceneRuntime::advanceSimulation` (doors, timers), and missiles move in
  `IndoorWorldRuntime::updateWorld`, which the game loop runs. With the world update in its loop the case passes (the
  sprout stands on the floor between the sower and its target); the engine was right. `missile_spawn` may be used
  indoors. Test: `tests/MonsterModifierWorldTests.cpp` (both E-1 cases pass, `output/kore/E/E-1/case_fixed.log`).
  No indoor scenario was written (the runtime case runs the real indoor update).
- **S-4 sheet: MADE 2026-12-05 17:5x** (`output/kore/review/E/s4_sheet.jpg`): mock-ups 02_plant and 03_plant7 | the
  Kore root (kr_p1, `kr_box_cradle`) | MM6. Title and picture as the mock-up; eight rows fit under the picture. On
  the Kore root the HUD's panel skin is missing (a root fault, Requests).
- **Batches 2 and 3: PUBLISHED 2026-12-05 17:30** (`openyamm` `5b404303...`). Proof (`proof.sh batch2` on the
  batch's first binary, `output/kore/E/proof/batch2/`): 16 release scenarios without Kore, Hesper's two, Xeen
  regression scenarios 53 of 53; the published binary's own suites (`output/kore/E/proof/final/`): unit tests 3310 of
  3310, runtime tests 143 of 144 (the one failure is E-1's new indoor case, below). The published binary differs from
  the first only in E-1's landing on a bounce (inert without `missile_spawn`) and test fixes. Lane E's six engine
  scenarios pass (`output/kore/E/batch2/engine_scenarios.log`). Note: `proof.sh` reported PASS for its unit and
  runtime parts from grep's status, not the suite's; fixed this stint (earlier proofs' lines showed 0 failed).
  Contracts (free now):
  - **Lane C's held clip:** `evt.PlayActorClip(actor, clip, loop, true)`: the fourth argument plays the clip over the
    actor's motion (a hovering flier, a walker) until it ends or is released; without it a body with a gait still
    shows its gait while its AI walks it (cause of lane C's finding). Desktop proof `output/kore/review/E/
    held_clip_sheet.jpg` (top: three arguments, the Pruner keeps flying; bottom: four, it plays Death and holds it).
  - **S-4:** `evt.AskChoiceWithAnswerSteps(id, step, text, answers, {Title = "Cradle", Picture = "kr_box_cradle"})`
    on an event's own box: the title heads the panel, the picture (126 by 146) sits in the portrait's frame; an empty
    answer list shows the message under the same heading. Saved (version 207). Desktop tour on MM6
    (`output/kore/E/captures/s4_mm6/`): title and picture as the mock-up 02_plant; eight rows fit under the picture;
    clicks on rows six and seven land; the row-eight click of that run was 17 px off its row (my coordinate, not the
    layout: rows' centres measured 513, 563, 617); a rerun at the measured centres timed out in the slot queue. The
    sheet beside 02_plant and 03_plant7 on the Kore root is still to make.
  - **S-10:** world.yml `deathPoints: [{area: 9303, map: kr_lastleaf.odm, position: [-29952, -1280, 1024], yaw: 0}]`.
  - **E-1 (outdoors proven; indoors open):** modifiers.yml `missile_spawn: {attack1: <monster id>, attack2: <id>,
    max_alive: 4}`: where the attack's missile first lands (a strike, or its first bounce) a monster comes 64 back
    along the flight, of the shooter's hostility and group, while fewer than `max_alive` it brought stand. The
    outdoor runtime case passes; **the indoor one (hive.blv, `MonsterModifierWorldTests.cpp` "... indoors (Kore
    E-1)") does not: the shot is fired but no monster appears within 4 s.** Not yet found: whether the missile ends
    by lifetime, hits the party, or the exact-point spawn finds no floor. Until fixed, use it on outdoor maps only.
  - **Shields:** a second world's shields.yml may repeat the first's `rules`, sounds and grades word for word (merged
    by name); a difference is refused. Kore may now carry Hesper's rules and its own grades and work alone.
  - **S-8:** world.yml `tableContributions: [{table: reagent_settings, idDomain: items, mode: append, path:
    data_tables/reagent_settings.txt}]` (rows keyed by the reagent's item id, in Kore's item range).
  - **E-5:** `worlds/kore/effects/projectiles.yml`: `schema: openyamm.projectileEffects.v1` with an `objects` map
    only; an object another file binds is refused. Lane W's shared writer can go.
  - **Turn-based fall (lane D):** a dropped body falls at the real-time pace while the turns of others run.
  - **`evt.KillMapActor` outdoors** works (no experience); **`evt.SummonMonstersById{..., peaceful = true}`**: no
    hostility until provoked (`hostile = false` still keeps the row's hostility, as a placed monster's).
  - **Scenarios:** a `lua_event` run while a map event's choice box waits leaves the box open (lane W's note 3;
    `kore/tests/engine/lua_event_keeps_choice.yml`).

- **Map Studio ground zone `tile:` (K-35): PUBLISHED 2026-12-05 17:10** (`oymap` `1c8fb172...`).
  - Contract (free now, for lane O): a `ground` zone takes `tile: dirt2` (mm8 names `dirttyl`, `dirt1`, `dirt2`;
    mm7 `7dirttyl`, `7dirt1`, `7dirt2`; mm6 `6dirttyl`; or a row 1 to 12) in place of `material`. Its corners are
    dirt (as a `material: dirt` zone's), each of its cells whose four corners are its dirt carries the tile (its edge
    cells lead over from the land round it, as dirt's do), and the tile is laid nowhere else: where the plain dirt's
    random variants would pick it (`dirt2` is one of the three frequent ones, about one dirt cell in twenty), the
    plain tile is laid. A zone with both words or neither is refused, as is a name the plain ground lacks.
  - Proof: `oymap_tests` 574 of 574 (new: `OutdoorTests.cpp` "a ground zone's tile lays one named tile ... (K-35)";
    the schema case now expects `oneOf` material/tile); four classic examples (odm_v2_vale, goblinwatch_vault,
    new_sorpigal_wells, s6_breakwater) build byte-identical with the baseline oymap (`output/kore/E/studio_tile/
    parity.sh`, outputs `parity_171012/`); `node schema/rpc/gen.mjs --check` clean.
  - Code: `openyamm-studio/core/OutdoorGround.cpp`, `schema/sketch.schema.json`, `README.md`.

- **S-3 eight rows in an event's choice box: PUBLISHED 2026-12-05 14:04** (`openyamm` `66e232e2...`).
  - Contract (free now): an event's choice box (`evt.AskChoiceWithAnswerSteps`, every button an answer) shows up to
    eight buttons (five before); every other dialog (houses, NPC topics, transitions) still shows up to five. With
    more than five rows the rows are drawn smaller, in steps of 5 % down to 70 %, until they fit the height the panel
    leaves them (at 1600x900 with no title or picture, eight Cradle rows fit at 80 %, most on one line). Lane W may
    drop the "Other seeds" / "Further halts" paging for boxes of up to eight.
  - Code: `game/events/EventDialogContent.{h,cpp}` (`eventDialogVisibleActionCount`),
    `game/ui/GameplayDialogueRenderer.{h,cpp}` (`layoutEventTopicRows`: one layout for the panel and its input twin),
    `game/gameplay/GameplayOverlayInputController.cpp` (the twin uses it).
  - Tests: `tests/HouseDialogueRegressionTests.cpp` "an event's choice box shows up to eight buttons, every other
    dialog five (Kore S-3)". Desktop tour `kore/tests/engine/tours/s3_choice_click.tour.yml` (runner
    `kore/tests/engine/menu_tour.sh`; the test mount's `kore_engine_probe.lua` registers events 64990/64991): clicks
    on rows six, seven and eight each give their own row's step ("Row 6", "Row 7", "Row 8" in the status line); the
    pointer highlights row seven. No change elsewhere: the five-row box's panel and a house screen
    (`tours/s3_house.tour.yml`, the Temple) are pixel-identical with the "before" binary (0 pixels over 8).
    Captures `output/kore/E/captures/s3_click_after/`, `s3_click_before/`, `s3_house_*`; sheet beside the mock-up
    `output/kore/review/E/s3_sheet.jpg`.
  - Proof (`proof.sh S-3`, logs `output/kore/E/proof/S-3/`): unit tests 3301, runtime tests 141 (the runtime test
    binary of the previous build: S-3 touches only the panel's drawing and input, which they do not reach), 16
    release scenarios without Kore, Hesper's two, Xeen regression scenarios 53 of 53.

- **Turn-based fixes for lane D's P4 (K-24) and the voice queue's passing remarks: PUBLISHED 2026-12-05 13:32**
  (`openyamm` `5976f544...`). Proof (`proof.sh tb`, logs `output/kore/E/proof/tb/`): unit tests 3300, runtime 141,
  16 release scenarios (11 of them turn-based) without Kore, Hesper's two, Xeen regression scenarios 53 of 53.
  - **For lane D: rerun P4 and P5 in turn-based mode.** A living walker in the air (dropped from a broken slab, or
    put there by `evt.SetMapActorPosition(..., true)`) now falls while the others take their turns, indoors, at the
    real-time fall speed (`IndoorWorldRuntime::updateTurnBasedPausedActorAnimations`). Outdoor maps: not changed.
  - A hidden (Invisible bit) or resting (`dormant`) hostile monster stays out of the turn queue; it joins when shown
    (`show_actors`) or woken (evt.WakeGroup, a blow) at the queue's next look for arrivals
    (`actorCanEnterTurnQueue`, `GameplayRuntimeActorState::dormant`). Tests: `TurnBasedCombatRuntimeTests.cpp` "a
    hidden or resting hostile stays out of the turn queue until shown or woken (Kore K-24)"; runtime
    `IndoorActorFlyingRuntimeTests.cpp` (the W-12 case also drops a walker under `ActorTurnBasedMode::Hold`).
  - Voice queue: `evt.PlayVoiceLine(text, sound, seconds, delay, follows, true)`: the sixth argument marks a passing
    remark, dropped (not queued) while another line plays or waits; otherwise as before. For lane W's `Kore.react`.
    Tests: `VoiceLineQueueTests.cpp` "a passing remark is dropped while another line plays or waits ..." and
    "evt.PlayVoiceLine's sixth argument marks a passing remark (Kore)". Code: `game/gameplay/VoiceLineQueue.h/.cpp`,
    `game/events/EventRuntime.h/.cpp`, `game/gameplay/GameplayScreenRuntime.cpp`.
  - `tools/lighting/bake_indoor.py`: a see-through liquid without a bitmap takes texture alpha 1; a texture with
    neither a bitmap nor a liquid albedo stops with a clear message.
- **S-5, S-13, W-12, S-1, S-2, S-11: PUBLISHED 2026-12-05 12:56** (`openyamm` `1c5f303c...`). Proof
  (`proof.sh s1`, logs `output/kore/E/proof/s1/`): unit tests 3297, runtime tests 141, 16 release scenarios without
  Kore, Hesper's two, Xeen regression scenarios 53 of 53 (holds `mm9/mm9_no_teleport_maps.yml`, the cast's own
  Town Portal check): all pass.
  - **S-5** `sharedScripts: [<path under engine/scripts/shared/>, ...]` in a world's `world.yml` (each a `.lua`, no
    `..`, not absolute). Those scripts load before the world's own `events/common/` scripts, on every map of the world
    (map events, `evt.SetSprite` names in them load their models, a scenario's `lua_event world_common`). A missing
    file is skipped with a log line. Example: `sharedScripts: [web_guide.lua]` reads
    `assets_dev/engine/scripts/shared/web_guide.lua`. Tests: `ContentManifestTests.cpp` "a world may name shared
    common scripts that load before its own (Kore S-5)" and "the shipped worlds name no shared scripts";
    scenario `kore/tests/engine/shared_scripts.yml`. Code: `game/content/ContentManifest.{h,cpp}`
    (`sharedScripts`, `worldSharedScriptPaths`), `game/data/MapScriptSources.{h,cpp}`, `GameDataLoader.cpp`,
    `ScenarioRuntimeDriver.cpp`, `game/maps/DecorationModelManifest.cpp`.
  - **S-13** `evt.TownPortalRefusal()`: returns the refusal text when a Town Portal would be refused here and now
    (the map forbids it: "Spell failed"; the ruleset refuses it with enemies near, MAW's Beyond Madness: "Madness is
    not a place for cowards"), or nil. The cast asks the same function (`PartySpellSystem::townPortalRefusal`); the
    cast's own skill rule (below Grandmaster with enemies near) is the caster's and not part of it. Example:
    `local refusal = evt.TownPortalRefusal(); if refusal then evt.StatusText(refusal) return end`. Test:
    `EventScriptingTests.cpp` "evt.TownPortalRefusal says why ... (Kore S-13)".
  - **W-12** `evt.SetMapActorPosition(actorIndex, x, y, z, true)` (indoors): the walker is put at the point however
    high over the floor, ungrounded, and falls from there at its next steps; without the fifth argument (or `false`)
    as before (refused more than 16 over a floor). Outdoors the fifth argument is refused (returns false). Tests:
    runtime `IndoorActorFlyingRuntimeTests.cpp` "evt.SetMapActorPosition in the air puts a walker over the floor and it
    falls (Kore W-12)"; `EventScriptingTests.cpp` "... fifth argument true ...".
  - **S-1** `evt.GetPartyMemberName(index)` (from 0): the member's name, or nil. `oymap flow` answers
    "Member <index + 1>".
  - **S-2** `evt.SetMapNote(id, x, y, text[, mapFile])` and `evt.RemoveMapNote(id[, mapFile])`: an event's pin on the
    journal map of the current map (or of `mapFile`); set again it moves; saved with the party (as the bounty pins).
    Ids 1 to 999999 (1000000 up are the player's own notes and are refused). Kore uses 121100 + N. Both return
    whether they did it. Tests: `EventScriptingTests.cpp` "evt.GetPartyMemberName names a member; evt.SetMapNote ...
    (Kore S-1, S-2)"; scenario `kore/tests/engine/map_notes.yml` (the pin survives a save and a load). Co-op: the pin
    lands in the journal of the party whose event set it (the host's party for a host event); a guest's own events
    run on its own game. No capture of the map with a pin yet.
  - **S-11** `first_open` in more than one world's `web_of_worlds.yml`: the first in load order wins (worlds load by
    id: Hesper before Kore); a malformed one is still refused. Test: `WebOfWorldsTests.cpp` (the case that expected
    the error).
- **W-10: Studio words PUBLISHED 2026-12-05 13:01** (`oymap` `721374b3...`); the game reads all three already.
  - Indoors: `dormant: true` on a monster of `objects.yml` (needs `group`; not with `hidden`): written as the scene's
    `dormant`; it stands in view, resting until hurt or `evt.WakeGroup(<group>)` (a `lua` effect).
  - Outdoors (sketch `actors`): `dormant: true` (needs `group`, not with `hidden`); `height: <0..8192>` (game units
    over the ground at `at`); `patrol: [[x, y], ...]` (2 to 16 waypoints in cells, each at `height` over the ground
    there; written as the scene's `patrol`).
  - **The engine's answer to the height** (scenario `kore/tests/engine/w10_outdoor_actors.yml`, an overlay on
    New Sorpigal): a flyer placed 300 over the ground (immobile) stays there; a walker placed as high falls to the
    ground. So a hung row must be a flying row (and `immobile` or a stationary kind) to stay up. If walkers must
    hang, that is an engine item (ask). Dormant outdoors stays put with the party 500 away and comes when woken;
    a patrol walks.
  - Tests: `openyamm-studio/tests/CoreTests.cpp` "W-10 (Kore): a dungeon monster's `dormant` ...",
    `OutdoorTests.cpp` "W-10 (Kore): outdoor actors rest (`dormant`), stand `height` over the ground and walk a
    `patrol`"; `oymap_tests` 573 pass; the RPC contract suite fails the same 21 steps as the baseline `oymap`;
    examples `odm_v2_vale` and `goblinwatch_vault` build byte-identical with both. Code:
    `openyamm-studio/schema/{objects,sketch}.schema.json`, `core/IndoorLowering.{h,cpp}`, `core/IndoorBuild.cpp`,
    `core/OutdoorThings.{h,cpp}`, `core/OutdoorBuild.{h,cpp}` (`outdoorSceneActorNode`), `core/EventFlow.cpp`,
    `README.md`, `schema/rpc/contract/expected/tool_methods.json`.
- **Mount and release switch: PUBLISHED 2026-12-05 12:48** (game binary; `oymap` follows with W-10). Proof
  (`proof.sh switch`, logs `output/kore/E/proof/switch/`): unit tests 3292, runtime tests 140, 16 release
  scenarios without Kore, Hesper's two, Xeen regression scenarios 53 of 53: all pass.
  - Contract (free once published): a world's `world.yml` takes `mount: on_request`. Such a world is not mounted in
    a default run: not in `worlds/`'s listing (so no manifest, table, map stats row, weather entry or script of its
    is seen), its maps, events, textures, sprites, audio, music and videos folders not merged, and its own
    `worlds/<id>/...` files not read. It mounts when the game is started with `--mount-world <id>` (repeatable;
    `tools/run_game.py --isolated ... --mount-world kore` passes it through; scenarios too:
    `openyamm --mount-world kore --headless-run-scenario ...`) or when it is the active world (`--world kore`).
    `tools/package_runtime_assets.py` refuses to package such a world (a release ships it only once the key is gone
    and `tools/packaging/packs.yml` names it; it does not today). Any other value, or no key, mounts as before.
  - For lane W: Kore's package may move to `assets_dev/worlds/kore` with `mount: on_request` in its `world.yml`
    once this is published AND the binaries of the other sessions (`build/game/openyamm`, `build-hesper`,
    `build-xeen`) have been rebuilt from sources that hold it: an older binary ignores the key and would mount Kore.
    Check with `nm -C <binary> | grep -c collectUnmountedWorldIds` (non-zero: it has the switch).
  - Code: `engine/AssetFileSystem.{h,cpp}` (`m_unmountedWorldIds`, `collectUnmountedWorldIds`,
    `dropUnmountedWorldPaths`, the listing filter), `engine/AssetPackIndex.h` (`requestedWorlds`),
    `game/app/main.cpp` (`--mount-world`), `game/scenario/ScenarioRunner.cpp` (passes it on), `tools/run_game.py`,
    `tools/package_runtime_assets.py` (`released_worlds`).
  - Tests: `tests/AssetFileSystemTests.cpp` "a world whose world.yml says mount: on_request mounts only when
    requested or active (Kore)" and "the shipped worlds mount by default"; `tools/test_package_runtime_assets.py`
    `check_on_request_worlds`; `kore/tests/engine/run_on_request_world.sh` (16 release scenarios pass on a root
    with a stand-in on-request Kore whose manifest needs a missing package; with `--mount-world kore` the game
    refuses it: logs `output/kore/E/switch/on_request.log`).
- **W-1 a held hour per map: PUBLISHED 2026-12-05 12:41** (`output/kore/bin/openyamm` sha256 `d1dff45c...`).
  - Proof (`kore/tests/engine/proof.sh W-1`, logs `output/kore/E/proof/W-1/`): unit tests 3290 pass (the three
    baseline SoloTalent failures excluded), runtime tests 140 pass, 16 release scenarios without Kore pass, Hesper's
    `weather_and_sky.yml` and `web_of_worlds.yml` pass, Xeen regression scenarios 52 of 53 in the parallel run and
    the 53rd (`xeen/outdoor_actor_d2_mushrooms.yml`, a timed AI walk) passes twice when rerun alone with W-1 and with
    the baseline (`output/kore/E/W-1/rerun/`): flaky under load, not W-1.
  - Drawn: New Sorpigal at 12:00, 02:00 and 08:30 with the baseline and the W-1 binary: the same picture (mean
    difference under 0.6 of 255, under 0.8 % of pixels over 8: wind and clouds); with the test mount's hold the
    02:00 shot is the 08:30 picture. Sheet `output/kore/E/captures/w1_sheet.jpg` (rows: before, after, after held).
    Note: on a held map a weather change after a clock jump (rest, `time set`) fades in over the sky's transition
    instead of snapping, since the shown clock does not jump.
  - Contract (free once published): a map's entry in a world's `rendering/weather/weather.yml` takes
    `hold_time: "HH:MM"` (00:00 to 23:59; quoted or not). While the stage of its `until_qbit` chain that holds the
    key stands, the map shows that minute of the clock's day: sky, sun, night, fog, the baked sun and sky weights,
    windows' night glow, and `currentHour()` (Sunray's daylight, MAW's vampire night, the greeting voice). The clock
    itself runs on (`gameMinutes()`, `evt.CurrentGameMinutes`, rest, buffs, timers, calendar, rolled weather). A stage
    without the key lets the clock show; `then: {}` (empty) and an entry with no weather of its own parse. Indoor
    maps (open-sky or not) take the same key; the hold is re-read when an event sets a QBit. Example:
    `kr_firstleaf.odm: {hold_time: "08:30", always: ash, ash_look: kr_petals, peak: 0.35, until_qbit: 121060,
    then: {rain: 25}}`; `kr_rind.blv: {hold_time: "00:00"}`.
  - Code: `game/outdoor/WeatherModel.{h,cpp}` (key, `heldGameMinutes`, `findWeatherMapEntry`,
    `weatherEntryHoldsClock`, `weatherEntryHoldMinute`), `OutdoorWorldRuntime::shownGameMinutes()`,
    `IndoorWorldRuntime::shownGameMinutes()` / `setHeldClock()`, `GameDataLoader::heldClockEntry()`, the sky inputs of
    `OutdoorRenderer.cpp`, `OutdoorBillboardRenderer.cpp`, `IndoorRenderer.cpp`; scenario assert `shown_hour: N`.
  - Tests: `tests/WeatherModelTests.cpp` "a map's weather entry holds an hour per stage of its until_qbit chain (Kore
    W-1)"; `tests/HeldHourRuntimeTests.cpp` (runtime tests); scenarios `kore/tests/engine/held_hour_outdoor.yml`
    (MM6 oute3 held at 08:30: shown hour 8 at clock 02:30 and 14:30, Sunray cast at clock 02:30, QBit 121060
    releases, then Sunray fails at night) and `held_hour_indoor.yml` (Xeen X8, open-air BLV, held at 00:00: Sunray
    fails at clock 12:30, shown hour 0 past midnight, QBit 121061 releases, Sunray cast), both with the test mount.
- **Pre-step (baseline), 2026-12-05.** Trees `build-kore/` (Release, cooking off, deps in `build-kore/_deps_src`) and
  `openyamm-studio/build-kore/` (Ninja, Release). Unedited sources built; copies of the "before" binaries in
  `output/kore/E/baseline/` (`openyamm`, `openyamm_unit_tests`, `openyamm_runtime_tests`, `oymap`, `oymap_tests`,
  the cooker). Baseline results (logs `output/kore/E/baseline/logs/`):
  - `openyamm_unit_tests`: 3 failures, all other sessions' (`tests/SoloTalentTests.cpp`: its table file is missing,
    and "solo archetypes: the first rank in a path closes the other two" crashes with SIGSEGV and ends the run). With
    `--test-case-exclude='solo talents*,solo run*,solo archetypes*'`: 3289 passed, 0 failed.
  - `openyamm_runtime_tests`: 139 passed.
  - `oymap_tests`: 571 passed.
  - `openyamm-studio/tests/build_map_parity.sh`: 0 of 7 identical before any change (every source fingerprint is
    stale; four Hesper sources skipped). Studio items are therefore proven against the baseline `oymap`'s output, not
    against this script.
  - Release scenarios (`tests/scenarios/release/scenarios.txt`, 16) on the no-Kore root: 16 pass.
  - `kore/tests/engine/run_without_kore.sh` written (release scenarios on `output/kore/no_kore_root`, a view of
    `assets_dev` without `worlds/kore`; default binary `output/kore/bin/openyamm`; logs
    `output/kore/E/no_kore_runs/`). `kore/tests/engine/run_engine_scenarios.sh` runs lane E's own scenarios with the
    test mount `kore/tests/engine/mount/`.

## In flight

- **Stint 6 (21:47 to 21:5x), PAUSED at the orchestrator's word; resume only when told.** Stint 6's order (the
  orchestrator's brief): (1) headless pick-up of a ground item (lane W), (2) a script getter for a spinning mover's
  angle, (3) a sketch structure's `chest` takes `refill: false` (lane O), (4) lane D's three (Next 3), (5) wave 3's
  first real uses and E-6, (6) CO-228 if the co-op lane has nobody. Where it stopped, item (1), reading only:
  - Repro: lane W's `output/kore/W/diag/ground_pick_mm6.yml` (MM6 `d06.blv`, item 5 summoned 256 ahead, `pick_up`
    fails: the hit is the face "Leave the Regnan Pirate Outpost" at 383, the sword at 263).
  - Read so far: `pick_up` is `ScenarioRuntimeDriver::pickUpWorldItem` (turns the camera at the item, then
    `pressKeyboardInteract` -> `pickCenterInteractionTarget` -> `GameplayInteractionController::pickKeyboardUseTarget`):
    first the centre ray (`pickMouseInteractionTarget` -> `IndoorRenderer::pickGameplayWorldHit` -> `inspectAtCursor`,
    whose object loop picks an item by its ground model's box, `intersectWorldItemPickBox`, ~line 15955), and only if
    that hit cannot be activated the keyboard pick (`pickKeyboardGameplayWorldHit`), which found the exit face. The
    reported hit point (-64,-768,128) is not on the centre ray toward the item, so it is the keyboard pick's answer:
    **the centre ray misses the item or the ray pick returns nothing headless.** Candidates to check, in order:
    `inspectGameplayWorldHit`'s early return (`m_isRenderable` false headless?), `buildRuntimeSpriteObjectBillboards`
    skipping the summoned object (its `sectorId` or an object entry with `spriteId == 0` / `ObjectDescNoSprite`), the
    item's ground model box (`ItemTable::groundModel`), and the camera position the ray starts from.
  - The diagnostic to run first on resume (written, never ran): `output/kore/E/ground_pick/diag1.yml` (hover at seven
    pitches toward the item, from 256 and from 100 away, then `pick_up`). Command:
    `D=output/kore/E/ground_pick; (cd $D/run1 && SDL_AUDIODRIVER=dummy timeout 900
    level_generation/projects/web_world2/kore/orchestrator/heavy_slot.sh 6 output/kore/bin/openyamm --user-data
    $PWD/user --headless-run-scenario <absolute path of diag1.yml> --scenario-no-color) > $D/run1.log 2>&1` (use
    absolute paths: a relative scenario path fails as "bad file"). If no pitch shows the item in `hover()`, the ray
    pick is the fault (fix in the shared pick path, both runtimes, with a runtime test); if a pitch does, the fault
    is `pickUpWorldItem`'s aim (eye at foot + 160 against the camera's own eye height).
  - Item (2), read only: `RuntimeMechanismState::spinDegrees` lives in `EventRuntimeState::mechanisms` (keyed by the
    door number), so a getter needs no scene context: `evt.GetMoverSpin(door)` (name not settled) reading it through
    `readableRuntimeState` as `luaIsDestructibleDestroyed` does, beside `luaSpinMover` (`EventRuntime.cpp` ~10471,
    registered ~11188); then rebuild Studio and update `openyamm-studio/schema/rpc/contract/expected/tool_methods.json`
    and `oymap flow`'s evt names (as `VoiceQueueBusy` was). Items (3) to (6) not started.
- **Batch 7 PUBLISHED 21:46** (the proof below ended `proof=0`); stint 5 ended. Was: **Stint 5 stopped 20:5x at a clean point** (context): the tree compiles; batch 7's proof was still running in its
  own background shell (`bash .../proof.sh batch7`, it writes `output/kore/E/proof/batch7/summary.txt` and ends with
  `proof=<code>`): unit tests 3317 and runtime tests 147 had passed, the release scenarios were at 13 of 16 (queued
  behind Blender jobs in the heavy slots). Next worker: read that summary; if `proof=0`, publish batch 7; if it never
  finished, rerun it. Nothing else of lane E's runs.
- Stint 5 (20:2x): **batch 7 built and unit-tested, proof running** (`output/kore/E/proof/batch7/`): (a) an actors.yml
  entry's `attack_timing: clip | sprite` wins over the file's (`game/maps/ActorModelManifest.{h,cpp}`,
  `actorEntryClipsTimeAttacks`; test `tests/ScriptedMapRegressionTests.cpp` "an actor binding's own attack_timing: clip
  ..."); (b) a weather.yml map entry's `snow_look: <named flakes look>` (as `ash_look`; drawn and with its `clouds`),
  `game/outdoor/WeatherModel.{h,cpp}`, `OutdoorRenderer.cpp`, `OutdoorWorldRuntime.cpp`; test `tests/WeatherModelTests.cpp`
  "a flake look's clouds share ..." (now also the snow look). If the proof passes: publish `build-kore/game/openyamm`
  (copy to `output/kore/bin/openyamm.new`, rename), note the hash here, and tell C (the Warden's `attack_timing: clip`)
  and T/O (`snow_look`).
- Stint 4 ended clean (18:4x): everything built is published, nothing of lane E's runs or waits. Lane E's seven
  engine scenarios pass on the published binary (`output/kore/E/W-9/engine_scenarios.log`).
- Stint 3 (session openyamm-37, 13:35 to 17:3x) ended clean: nothing of lane E's runs or waits in the slot queue.
- **E-1 indoors**: the failing runtime case is the reproduction; first step: print the projectile's end (expired by
  lifetime, struck, warded) and the spawn request's result in the case, then fix.
- **S-4 sheet**: on the Kore root (`tours/s4_box_heading.tour.yml`, PICTURE=kr_box_cradle, ROWX=1237 ROW6Y=513
  ROW7Y=563 ROW8Y=617, `menu_tour.sh ... kore kr_p1.odm ... -- --assets output/kore/root`) beside
  `baseline/systems/captures/02_plant.jpg` and `03_plant7.jpg`.
- **Lane W's notes:** (3) published 17:30: a scenario's `lua_event` run while a map event's choice
  box waits keeps the box (`ScenarioRuntimeDriver::runLuaEvent` restores the pending prompt and its dialogue context
  when the scenario's Lua asked nothing of its own); scenario `kore/tests/engine/lua_event_keeps_choice.yml` (event
  64992 of the test mount's probe script). (4) not started, not blocking: a voice line is queued after its event
  ends, so `evt.PlayVoiceLine` cannot say at the call whether a remark will be dropped; the way is a mirror of the
  queue's busy state in `EventRuntimeState` (an `evt.VoiceQueueBusy()`), set each frame by the screen runtime.
- **`--cooker` for `tools/install_model.py`: DONE, proven 14:2x.** A real install of `kr_antenna_mast_s.glb` (a copy of
  its own source) into `output/kore/root` with `--cooker output/kore/bin/openyamm_model_texture_cook` (unchanged:
  the cook found it up to date), and into two scratch roots, where the cook ran: the given cooker was called (a
  logging wrapper saw its two calls, `output/kore/E/cooker_install/cooker_calls.log`) and wrote the GLB and both
  textures byte-identical to the installed ones. Logs `output/kore/E/cooker_install/`. Kore's lanes:
  `python3 tools/install_model.py <glb> --world kore --root output/kore/root --cooker
  output/kore/bin/openyamm_model_texture_cook`. The published cooker is lane E's own build-kore build of 11:4x
  (`9b1b0447...`); lane E changed none of its sources, so it was not rebuilt (a rebuild would only take in other
  sessions' changes).

## Next

1. Batch 6 (in flight): prove (`proof.sh batch6`, lane E's engine scenarios, `oymap_tests`, Studio parity, `gen.mjs
   --check`) and publish `openyamm` (flake `clouds`, E-3 `onChargeEnd`, sky `moon_phase`) and `oymap` (W-7 water
   `follows`, W-6 turn `spin`/`bodies`); run `kore/tests/engine/w67_room/make_mount.sh` (the fixture room in the game).
2. **Lane W's three (orchestrator 20:0x), in this order:** (a) a per-actor attack-timing key: **written** 20:0x
   (actors.yml entry `attack_timing: clip | sprite`, winning over the file's; `game/maps/ActorModelManifest.{h,cpp}`;
   test `tests/ScriptedMapRegressionTests.cpp` "an actor binding's own attack_timing: clip ..."), to build, test and
   publish after batch 6's proof; lane C then sets it on the Warden's entry (`kr_rail_turret` binding). (b) Headless
   pick-up of a ground item fails even for MM6's sword (`output/kore/W/diag/ground_pick_mm6.yml`: hover empty, the use
   key hits the wall behind): fix the scenario path or give scenarios a pick-up of the item they aim at. (c) With W-6: a
   way for a script to read a spinning mover's angle (`RuntimeMechanismState::spinDegrees`; an `evt.` getter through the
   indoor scene context).
   (d) The flake `clouds` key reaches ash looks (`ash_look`) and the engine's snow look only: Lastleaf's after-ending
   snow (a snow spell) still brings its clouds and so a light ladder fog. Next: a map entry `snow_look: <named look>`
   (as `ash_look`), so a world's snow can say `clouds: 0` without changing every world's snow.
3. **Lane D's requests (D_STATE.md Requests, 19:10, 18:55, 19:2x):** (a) **decoration sprite keys
   collide** indoors: a breakable (or event-hidden) decoration's SetSprite key is its cog from ids.lock.yml `cogs`
   (numbered from 1: `IndoorLowering.cpp` `decorationHullCog` ~16893, `readDestructibles` ~16923, ~11747/11805), every
   other decoration's key is its entity index (`IndoorMapData.h` `spriteOverrideKey`), so D02 has 17 pairs and D04 9.
   Plan: a decoration key (a cog used as `eventIdPrimary`) never equal to another decoration's entity index: new
   numbers from the entity count up, and a locked one that collides renumbered by the build (an explicit lock
   migration with a warning); prove with lane D's `maps/d02/playtests/sprite_keys.yml` and `d04`'s, Studio parity on the
   classic examples. (b) P7 on kr_p0: Sunray cast on the Glass court's rim fails after `SetQBit(121060)` released the
   held hour (`output/kore/D/p0/r11/play_p7_held.log`): check whether the cast needs an open-sky sector there or the
   held hour's release does not reach the spell's daylight test indoors. (c) `bake_indoor.py` charts coplanar faces of
   two emitters as one patch, lit by the first (D05; worked round).
4. W-9 across Firstleaf (wave 2) is lane O's use of the published words; on call for faults. A guest's view (CO-228)
   stays with the co-op lane.
5. Wave 3: first real uses (W-7 in D09, W-6 in D08 and D12, E-3 with Old Share, S-10 on Lastleaf, W-9 on Lastleaf);
   E-6 on lane C's Seven-Crowned.
6. Lane T's open question (P10, lane O): a pinned sun direction still lets the hour darken the sky? (not started).

## Requests

- To T and O (20:02, free now on `openyamm` `defa0751...`): a flake look's `clouds: 0` (weather.yml `flakes`) makes Kore's
  petals and leaves fall from a clear sky (no cloud cover: the baked sun, the sky light and the ladder as on a clear
  day); Hesper's ash keeps its clouds. The after-ending snow needs the map `snow_look` (written, not yet published).
  A sky preset's `moon_phase: 0.5` holds the moon full.
- To W (20:02, free now): `onChargeEnd(self, s, hit)` in a behavior script (Old Share's hulks and fuel cells, the First
  Bull); Studio's `water[].follows` (D09 via lane D) and `movers[].turn.spin`/`bodies` with `evt.SpinMover`.
- To C (via the orchestrator, K-24): the Hatch Warden fires in turn-based mode (your headless check had the Immortal
  cheat on and counted live missiles between turns; Done). Its Charge is squeezed by the borrowed MM8 sprite `m389`'s
  contact frame (the shot at 0.367 s): **free since 21:46** (`openyamm` `3c2795ec...`): set `attack_timing: clip` on
  the Warden's actors.yml entry and its Charge (impact key 1.017 s) times the shot and the attack's length.
- To T and O (21:46, free): a weather.yml map entry `snow_look: <named flakes look>` (as `ash_look`): Lastleaf's
  after-ending snow can name a look with `clouds: 0` (a named look starts from the ash look's defaults: give it the
  snow's colour, size and fall speed).
- To D (20:02): `oymap` 19:48 has `water[].follows: <door or mover>` (W-7) and `movers[].turn.spin`/`bodies` (W-6);
  your three requests of 18:55 to 19:2x (sprite keys, P7's Sunray, coplanar emitters) are in Next 3, not started.
- To the orchestrator and O (K-37, 19:4x): the published `oymap` (18:48 and 19:10) takes `view_distance` up to 6, so
  the decks' 5 validates; nothing more to publish for it.
- To O and C (19:3x): W-9 is complete for the engine, Studio and the bake: the 18 panes (`thin: true`) and the Fall's
  ice block can be Studio `destructible`s and baked with Firstleaf (`build.py --maps` uses `tools/lighting/
  bake_outdoor.py` from the repository: nothing to wait for). Lane C's eleven structure stand-in kinds are retirable
  once lane O's maps use the word (W-9's guest view, CO-228, stays open with the co-op lane).
- To W (19:2x): W-9 part 3 is published (`oymap` 19:10, contract in Done); E-3 and W-7 follow after W-9 part 4 and E-4.
- To O (19:10): `oymap` `5551d0c8...` has W-9 part 3: the 18 panes and the Fall's ice block can be `destructible`
  (contract in Done; the panes `thin: true`), their events `trigger: called` or your hook structures (evt:thing:<id>).
  The bake (part 4) is next: until it is published a non-thin destructible's shade stays on the land after it breaks
  (no error), so the ice block may go in now and be rebaked once part 4 lands.
- To O (18:48): `oymap` `3b07e94b...` takes `view_distance: 4` (cap now 6): drop `deck.STUDIO_VIEW_DISTANCE_MAX`
  and rebuild Firstleaf at 4 (map and bake together).
- Noted (lane O, low priority, not started): `oymap audit --reach` skips outdoor maps; lane O's walk stands in as
  Firstleaf's reach proof.
- To W: keys free now: weather.yml `hold_time` (W-1); world.yml `mount: on_request` (see below) and `sharedScripts`
  (S-5: drop the `world_common.lua` copies once the library sits in `engine/scripts/shared/`); `evt.TownPortalRefusal()`
  (S-13); `evt.SetMapActorPosition(i, x, y, z, true)` (W-12); `evt.GetPartyMemberName(i)` (S-1);
  `evt.SetMapNote(id, x, y, text[, map])`, `evt.RemoveMapNote(id[, map])` (S-2); a second `first_open` (S-11).
- To W, D, O (the move into `assets_dev`): Kore's package may move from `output/kore/root/` to
  `assets_dev/worlds/kore` with `mount: on_request` in its `world.yml` only once every running binary of the other
  sessions holds the switch (an older one ignores `mount:` and mounts Kore). Check `<binary> --help 2>&1 | grep -c -- --mount-world`
  (1: it holds the switch; `nm` finds nothing in the stripped binaries) for `build/game/openyamm`, `build-hesper/`,
  `build-xeen/`: all three were 0 at 14:05. Kore's runs then add
  `--mount-world kore` (or start with `--world kore`); `tools/run_game.py --isolated` takes `--mount-world kore` too.
- To D and O: Studio words free (`output/kore/bin/oymap` 13:01): indoor monster `dormant`; sketch actors `dormant`,
  `height`, `patrol`. Outdoors a walker placed over the ground falls; only a flyer keeps its height.
- To C (via the orchestrator): a hung row (hives, pods) that must stay up over the ground outdoors must be a flying row
  (Fly: Y) held by `immobile` or a stationary kind; a walking row falls to the ground.
- To W (free since 17:30): `evt.AskChoiceWithAnswerSteps(..., {Title, Picture})` (S-4; boxes
  of up to eight rows need no paging since S-3, free now); world.yml `deathPoints` (S-10); `reagent_settings`
  contributions (S-8); `worlds/kore/effects/projectiles.yml` with `objects` (E-5; the shared writer can go);
  modifiers.yml `missile_spawn` (E-1); shields.yml may repeat Hesper's `rules`, sounds and grades word for word
  (10.18); `evt.SummonMonstersById{peaceful = true}`; `evt.KillMapActor` outdoors.
- To C (free since 17:30): `evt.PlayActorClip(actor, clip, 'hold', true)` holds a clip on a moving or
  hovering body (the fourth argument); without it a body with a gait shows its gait while its AI walks it. A lineup
  that must not attack: `SummonMonstersById{..., peaceful = true}` (`hostile = false` keeps the row's hostility).
- To O (free since 17:10): ground zone `tile: dirt2` for K-35's circle; `dirt2` is otherwise one of the
  plain dirt's frequent random variants (about one dirt cell in twenty), which the key now keeps off the rest of the
  map. To D (since 17:30): dropped bodies fall at the real-time pace in turn-based mode.
- To W (18:37, free now): `evt.SetMapActorHp` outdoors (your `w1_mister_fight_out.yml` passes with it);
  `evt.VoiceQueueBusy()`; classic outdoor scenes may carry `destructibles` (with `title`, `destroyed_event`,
  `damaged_event`, `effect`) and `trigger_volumes` (`{action: event, event: N}`), outdoor overlays too.
- To D (18:37, free now): objects.yml `chests[].refill: false` (oymap `edf57345...`); the game keeps such a chest's
  contents through a map refill. Please run a canister refill in your Rind proof (none of mine uses a real canister).
- To O (18:37): the engine side of W-9 parts 1 and 2 is published; Studio's `destructible` word (part 3) and the bake
  (part 4) are not, so the 18 panes and the ice block still wait (a hand-written scene entry works, Studio's does not
  exist yet).
- To W (17:55): `missile_spawn` works indoors too (E-1 indoors was a test fault). M-2's chart keys are live (your
  data has them); `townportal web` is no longer needed to reach Kore.
- **Answered (orchestrator, 19:2x): lane W fixed it** (the root's folders were symlinks, which PhysFS does not list;
  now real folders of hard links). Was: to W and the orchestrator (17:55): on `output/kore/root` every cooked engine HUD texture fails to load (game log:
  `[UiAssetLoadPerf] kind=hud_texture name="obsidian_frame_top" ... result=failed`, also `obsidian_hud_topbar_flat`,
  `obsidian_party`...), so Kore-root captures show no panel skin, no Town Portal backdrop and no title plates
  (`output/kore/E/captures/s4_kore/plant3.png`, `m2_kore/`). The same binary draws them from `assets_dev`. The root's
  `engine/*` folders are directory symlinks into `assets_dev` (PLAN rule 9 asks for hard links, as Hesper's root);
  the PNG icons load, the `.oytex` ones in `engine/icons_x2` do not. Rebuilding the root with hard links (or the
  engine folders as real folders of hard links) is the likely fix; I did not change it.
- To the orchestrator: the other sessions should rebuild `build/` (and their own trees) from the current sources before
  Kore moves into `assets_dev` (lane E changed `engine/AssetFileSystem.{h,cpp}`).

## Shared sources lane E changed (all opt-in by data; proofs above)

- Engine: `engine/AssetFileSystem.{h,cpp}`, `engine/AssetPackIndex.h`.
- Game: `game/gameplay/TurnBasedCombatRuntime.cpp`, `game/gameplay/GameplayRuntimeInterfaces.h`,
  `game/gameplay/VoiceLineQueue.{h,cpp}`, `game/gameplay/GameplayScreenRuntime.cpp`, `game/events/EventRuntime.h`,
  `game/outdoor/WeatherModel.{h,cpp}`, `game/outdoor/OutdoorWorldRuntime.{h,cpp}`,
  `game/outdoor/OutdoorRenderer.cpp`, `game/outdoor/OutdoorBillboardRenderer.cpp`,
  `game/indoor/IndoorWorldRuntime.{h,cpp}`, `game/indoor/IndoorRenderer.cpp`, `game/data/GameDataLoader.{h,cpp}`,
  `game/app/GameApplication.cpp`, `game/app/main.cpp`, `game/scenario/ScenarioRunner.cpp`,
  `game/scenario/ScenarioYamlLoader.cpp` (assert `shown_hour`), `game/scenario/ScenarioRuntimeDriver.cpp`,
  `game/content/ContentManifest.{h,cpp}`, `game/data/MapScriptSources.{h,cpp}`, `game/maps/DecorationModelManifest.cpp`,
  `game/party/PartySpellSystem.{h,cpp}`, `game/events/EventRuntime.cpp`, `game/events/ISceneEventContext.h`,
  `game/tables/WebOfWorldsTable.cpp`.
- Map Studio: `openyamm-studio/schema/objects.schema.json`, `openyamm-studio/schema/sketch.schema.json`,
  `openyamm-studio/core/IndoorLowering.{h,cpp}`, `openyamm-studio/core/IndoorBuild.cpp`,
  `openyamm-studio/core/OutdoorThings.{h,cpp}`, `openyamm-studio/core/OutdoorBuild.{h,cpp}`,
  `openyamm-studio/core/EventFlow.cpp`, `openyamm-studio/README.md`,
  `openyamm-studio/schema/rpc/contract/expected/tool_methods.json`.
- Tests: `tests/WeatherModelTests.cpp`, `tests/HeldHourRuntimeTests.cpp` (new), `tests/CMakeLists.txt`,
  `tests/AssetFileSystemTests.cpp`, `tests/ContentManifestTests.cpp`, `tests/EventScriptingTests.cpp`,
  `tests/IndoorActorFlyingRuntimeTests.cpp`, `tests/WebOfWorldsTests.cpp`, `tests/TurnBasedCombatRuntimeTests.cpp`,
  `tests/VoiceLineQueueTests.cpp`, `openyamm-studio/tests/CoreTests.cpp`,
  `openyamm-studio/tests/OutdoorTests.cpp`.
- Tools: `tools/lighting/bake_indoor.py`, `tools/install_model.py` (`--cooker`), `tools/run_game.py` (`--mount-world`), `tools/package_runtime_assets.py` (`released_worlds`),
  `tools/test_package_runtime_assets.py`.
- Stint 3 (2026-12-05, S-3 published; batches 2 and 3 not yet): `game/events/EventDialogContent.{h,cpp}`,
  `game/ui/GameplayDialogueRenderer.{h,cpp}`, `game/gameplay/GameplayOverlayInputController.cpp`,
  `game/events/EventRuntime.{h,cpp}`, `game/gameplay/GameplayRuntimeInterfaces.h`, `game/gameplay/CinematicRuntime.cpp`,
  `game/gameplay/ActorModelPresentation.h`, `game/fx/WorldFxSystem.cpp`, `game/fx/ProjectileEffectBindings.{h,cpp}`,
  `game/maps/SaveGame.cpp` (version 207), `game/content/ContentManifest.{h,cpp}`, `game/data/GameDataLoader.{h,cpp}`,
  `game/app/GameApplication.cpp`, `game/tables/MonsterModifiers.{h,cpp}`, `game/tables/MonsterShields.{h,cpp}`,
  `game/gameplay/GameplayActorModifiers.{h,cpp}`, `game/gameplay/GameplayMonsterSpawn.h`,
  `game/indoor/IndoorWorldRuntime.{h,cpp}`, `game/outdoor/OutdoorWorldRuntime.{h,cpp}`, `devdocs/MONSTER_MODIFIERS.md`;
  Studio `openyamm-studio/core/OutdoorGround.cpp`, `schema/sketch.schema.json`, `README.md`; tests
  `tests/HouseDialogueRegressionTests.cpp`, `EventScriptingTests.cpp`, `CinematicRuntimeTests.cpp`,
  `ContentManifestTests.cpp`, `MonsterModifierTests.cpp`, `MonsterModifierWorldTests.cpp`, `EnergyShieldTests.cpp`,
  `EffectDefinitionLoaderTests.cpp`, `IndoorActorFlyingRuntimeTests.cpp`, `openyamm-studio/tests/OutdoorTests.cpp`;
  lane E's own `kore/tests/engine/menu_tour.sh`, `tours/s3_choice_click.tour.yml`, `s3_house.tour.yml`,
  `s4_box_heading.tour.yml`, `held_clip_flier.tour.yml`, `mount/engine/scripts/shared/kore_engine_probe.lua`.

- Stint 4 (2026-12-05, all published 17:55 and 18:37): `game/tables/WebOfWorldsTable.{h,cpp}`,
  `game/ui/GameplayWebOfWorlds.cpp`, `game/ui/GameplayUiController.h`, `game/ui/GameplayUiRuntime.{h,cpp}`,
  `game/outdoor/OutdoorMapData.h`, `game/maps/OutdoorSceneYml.cpp`, `game/outdoor/OutdoorWorldRuntime.{h,cpp}`,
  `game/outdoor/OutdoorGameView.cpp`, `game/app/GameApplication.cpp` (outdoor refill: destructibles; both refills:
  kept chests), `game/events/EventRuntime.{h,cpp}` (`voiceQueueBusy`, `evt.VoiceQueueBusy`),
  `game/gameplay/VoiceLineQueue.{h,cpp}`, `game/gameplay/GameplayScreenRuntime.cpp`, `game/maps/MapItemSourceData.h`,
  `game/maps/MapItemSourceYml.cpp`, `tools/l10n.py`, `devdocs/INDOOR_DESTRUCTIBLES.md`,
  `devdocs/plans/MULTIPLAYER_OPEN_ITEMS.md` (CO-228); Studio `schema/objects.schema.json`, `core/IndoorLowering.{h,cpp}`,
  `core/IndoorBuild.cpp`, `core/EventFlow.cpp`, `schema/rpc/contract/expected/tool_methods.json`, `README.md`; tests
  `tests/WebOfWorldsTests.cpp`, `tests/MonsterModifierWorldTests.cpp`, `tests/OutdoorClassicMechanismTests.cpp`,
  `tests/VoiceLineQueueTests.cpp`, `tests/MapItemSourceTests.cpp`, `openyamm-studio/tests/CoreTests.cpp`; lane E's own
  `kore/tests/engine/m2_kore_travel.yml`, `w9_outdoor_destructible.yml` (+ `.mount/`), `compare_pairs.py`,
  `tours/m2_chart.tour.yml`, `tours/m2_kore.tour.yml`, `mount/engine/scripts/shared/kore_engine_probe.lua` (events
  64994 to 64996).

- Stint 5 (2026-12-05): Studio `openyamm-studio/schema/atmosphere.schema.json`, `schema/sketch.schema.json`,
  `schema/objects.schema.json`, `core/OutdoorEvents.{h,cpp}`, `core/OutdoorThings.{h,cpp}`, `core/OutdoorBuild.cpp`,
  `core/Audit.cpp`, `core/IndoorLowering.{h,cpp}` (water `follows`, turn `spin`/`bodies`), `core/IndoorBuild.cpp`,
  `README.md`, tests `tests/OutdoorTests.cpp`, `tests/CoreTests.cpp`; tools `tools/lighting/bake_outdoor.py`,
  `land_shade.py`, `test_land_shade.py`, `baked_outdoors/README.md`, `FORMAT.md`; game `game/outdoor/WeatherModel.{h,cpp}`
  (flake `clouds`), `game/gameplay/ActorBehaviorRuntime.{h,cpp}`, `game/indoor/IndoorWorldRuntime.cpp`,
  `game/outdoor/OutdoorWorldRuntime.cpp` (E-3), `game/render/SkyPresets.{h,cpp}`, `game/render/SkyState.cpp`
  (`moon_phase`); engine data `assets_dev/engine/behaviors/behavior.lua` (the handler name `onChargeEnd`, written by
  rename); docs `devdocs/MONSTER_MODIFIERS.md`, `devdocs/ACTOR_SCRIPTING_INVESTIGATION.md`; tests
  `tests/WeatherModelTests.cpp`, `tests/ActorBehaviorRuntimeTests.cpp`, `tests/MonsterModifierWorldTests.cpp`,
  `tests/SkyStateTests.cpp`; lane E's own `kore/tests/engine/` (w9_deck/, w9_deck.yml, e4_*, k24_*,
  run_engine_scenarios.sh).

## Stand-ins (fallbacks other lanes use because an item is not published)

- Hung rows outdoors: a flying row held by `immobile` (a walking row falls; no engine item yet).
