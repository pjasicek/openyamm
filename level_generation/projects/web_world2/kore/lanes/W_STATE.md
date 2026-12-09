# Lane W: state

Plan rule 20. Updated at every step; a new worker resumes from this file alone.

## State

- Stint 1 (session openyamm-37, 2026-12-05): wave 0, tasks 0.1 to 0.8, in the order 0.1, 0.8, 0.6, 0.2, 0.3, 0.4,
  0.5, 0.7.
- Stint 4 (session openyamm-37, 2026-12-05, 14:48 to 17:15): 0.4 closed, the Mister and the Snap Pod, wave 1's five scripts, the first sweep, wells, S-2 and S-3 taken up, the routes; stopped at a clean point (context). Last root rebuild 17:15 (lane T's newest liquids.yml; `--check` 0 differ).
- Stint 5 (session openyamm-37, 2026-12-05, 17:15 to 17:5x): D13/D14 ruled into maps.yml; the Mister flies to the
  wounded (indoors proven; outdoors waits on lane E); ambushes say "after" by themselves; `w1_ambush_lines` passes;
  lane T's wave 3 delivery and lane E's 17:30 items taken up; wave 2's scripts, gates, banks, honey tap and hand-offs
  written. Last root rebuild 17:50 (`build_root_1750.log`; 17:48's `--check` 0 differ). Stopped at a clean point (context).
- Stint 6 (session openyamm-37, 2026-12-05, 17:53 to 18:4x): route_slice1 now plays the whole slice (the chart, D02,
  D01, Firstleaf, D04, home from the beacon lamp); the burst half of `w1_ambush_lines`; the first sweep's real drop and
  the decks' rail drop points; `lock`/`lastleaf` on first load; `w2_scripts.yml` passes; lane T's delivery and
  world.yml's completion block; wave 2's hazard poll and smokers. Last root rebuild 18:21 (`build_root_1821.log`;
  `build.py --check` and `hesper_hive/build.py --check` 0 differ, `derive.py` passes, `guide_stub.lua` passes).
  Stopped at a clean point: nothing of mine runs or waits for a slot.
- Stint 7 (session openyamm-37, 2026-12-05, 18:4x to 20:1x): the root's HUD fault (orchestrator, first), lane O's
  weather rows, lane E's batch 5 (VoiceQueueBusy, refill: false, W-9's data), route_slice2's D05 leg, wave 3's first
  script. Last root rebuild 19:55 (`build_root_1955.log`). Stopped at a clean point. **The root's layout changed at 18:49: no symbolic
  links; every folder real, every file a hard link of assets_dev's** (below, In flight).
- Stint 8 (session openyamm-37, 2026-12-05, 19:14 to 19:5x by `date`): continent 9's three-entry sky list; lane P's
  wave 1 merged (its game check blocked by the engine); wave 3's nine scripts, `kore_lastleaf.lua` (the Regard, lanes,
  wakes, gleaners, the D08-D12 halves), hand-offs, `w3_scripts.yml` passing; route_slice2's D06 and D03 legs; lane C's
  decant clip; the bad fallbacks. Last root rebuild 19:53 (`build_root_1953.log`; `build.py --check` 0 at 19:49).
  Stopped at a clean point: nothing of mine runs or waits for a slot.
- Stint 9 (session openyamm-37, 2026-12-05, 19:59 to 21:2x by `date`): (1) `build.py --maps` stages: done; (2)
  route_slice2's Firstleaf east leg passes, the handcar finds its halt by the party's place, W-9's retiring reported
  by every build (no built.json destructibles yet); (3) wave 4's data written and proven on kr_w0 and Firstleaf
  (`w4_year.yml` passes; the after-Year save kept); lane E's batch 6 E-3 (Old Share's charge into a fuel cell) wired;
  (4) no clip from lane L yet. Last root rebuild 21:00 (`build_root_2100.log`; `build.py --check` 0 differ after).
  Notes in In flight, "Stint 9".
- Stint 10 (session openyamm-37, 2026-12-05, from 21:42 by `date`): (1) the fallow chart by a menu input tour that
  closes the certificate first; (2) W-9's row retirement as lane O's round 2c lands (rows 12580, 12572), the pane
  checks, route_slice1 and route_slice2 rerun on 2c; (3) wave 4 data as lanes D and O build (D13, D14 not built);
  (4) wave 5's balance tooling (Kore against Hesper per stage, Standard and MAW; K-29's Directive factor). Notes in
  In flight, "Stint 10". **Paused about 21:55 by the orchestrator (the user's pause):** (1) done; (2) not started
  (round 2c not installed); (3) nothing to do yet; (4) half done, files consistent; resume list in In flight.
- Binary of every stint 9 run: `output/kore/bin/openyamm` 20:02 (batch 6, sha256 `defa0751...`; lane E replaced the
  18:15 one at 20:02, before stint 9's first run). Binary in use since stint 6: `output/kore/bin/openyamm` 17:55 (M-2) for most runs; the last batch (18:38) ran on the binary
  lane E put in `output/kore/bin/` at 18:37 (sha256 `85e73723...`, batch 5: W-9 parts 1-2, outdoor `evt.SetMapActorHp`,
  `evt.VoiceQueueBusy()`, chest `refill: false`).
- Install target: the private root `output/kore/root/` (plan rule 9) until lane E's mount switch lands
  (`build.py` constant `TARGET = "root"`; set it to `"assets_dev"` then).
- Game runs: `--asset-root /home/pjasicek/github/OpenYAMM/output/kore/root` (the flag is `--asset-root`, not
  `--assets`). Helper: `output/kore/W/load_check.sh <label> <root> <scenario.yml>` (heavy slot, cap 6, log in
  `output/kore/W/runs/`).

## Done

### 0.1 Mounting, packaging, the skeleton and build.py (2026-12-05)

**How worlds mount (finding for lane E).** Every folder under the asset root's `worlds/` that has a `world.yml` is
mounted: `loadMountedWorldManifests` (`game/content/ContentManifest.cpp`) enumerates `worlds/` through the asset file
system; a development root is mounted whole (`AssetFileSystem::mountSearchRoot(assetRoot)`), and a packaged root
mounts every `assets/worlds/*.zip`. No switch exists (no enabled list, setting or environment variable). `--world`
picks only the active world; `--extra-mount` puts a folder's `engine/` and `worlds/<id>/` in front of a development
root (it does mount a world found there, untested for a whole package). So lane E's switch is needed (E_ITEMS
"A world kept out of the default mounts").

**How packaging picks worlds.** `tools/packaging/packs.yml` `worlds: [mm6, mm7, mm8, mm9, xeen, hesper]` is the list a
release ships (`tools/package_runtime_assets.py`, default of `--world`), and the CI sparse checkout in
`.github/workflows/packages.yml` lists the same six world folders. `tools/cook_models.py`'s full cook takes only
worlds with a `world.yml` in `assets_dev`; `tools/cook_surface_textures.py` and `tools/surface_materials.py` name
their worlds. Kore stays out of releases by being in none of these lists; nothing needs to change. Not checked:
`tools/l10n.py` reads every `assets_dev/worlds/*` (only once Kore moves there).

**The skeleton** (all under `level_generation/projects/web_world2/kore/` unless the path starts elsewhere):
- `world/world.yml` (ids of progression 11, `fleetFoot: true`, `openAirMaps: [kr_rind.blv]`, no completion block
  until lane T's certificate art), `world/source/maps.yml` (continent 9, every map row, proof maps 9305/9306, test
  map 9399, held hours of 10.15 kept as data), `world/source/objects.yml` (the five missiles 24001-24005),
  `effect_bindings.yml` (empty), `sound_ids.yml` (the agreed blocks, below), `deliveries.yml` (lane T's places).
- `../shared/planet_build.py`: the generator parts both planets share (task 0.2 moves Hesper onto it).
- `world/tools/build_world.py`: 174 monster rows on their `borrow` bodies (each checked against derive.py's
  `ROWS.md`), 47 items, five missile objects and tokens, relations, shields (grades, no rules), modifiers,
  behaviors (only scripts that exist), quests, the Lantern as NPC 6101 with topics 51001-51005, `web_of_worlds.yml`,
  `kore_data.lua`, bindings from lane C's and P's fragments, `NAMES.md`, `handoff/<stem>.yml` for every map and both
  proof maps.
- `build.py`: builds the root (folders are symbolic links to assets_dev, files hard links: the game cannot read a
  file through a symbolic link, "could not read worlds/hesper/world.yml"; `engine/` a folder of links where only
  Kore's row files are real), copies the package, writes Kore's engine rows into the root (icon package line, MAW ruleset line, MAW
  balance and item bases), Fleet Foot's pictures and the Lantern's portrait. `--maps <key>` contract: below.
- Checks: `python3 build.py --check` exits 0 after a build. Package load: `shared_fx/mm6_map_lifecycle.yml` passes
  on the root with Kore mounted (log `output/kore/W/runs/load_mm6_1796467952.log`). Fixed on the way: the engine
  refuses an empty `kin: []` with no message (`MonsterRelationAddOns::loadWorldYaml`, `factionList` returns false on
  an empty list), so the build writes only non-empty kin lists.
- Not yet: "a game started with Kore named loads a Kore map, one without it does not mount Kore" waits for a Kore map
  (my `kr_w0.blv`, task 0.5) and lane E's switch.

**`build.py --maps <key>` contract (for lanes O and D).** Run as `flock output/kore/locks/<stem>.lock python3
build.py --maps <key>`. `maps/<key>/project.yml` is the Studio project (`id: <stem>`, `world: kore`).
`maps/<key>/steps.yml` (the map lane's) lists commands for three phases, each an argument list run from the
repository root with `{root}`, `{build}`, `{oymap}`, `{game}`, `{stem}`, `{key}`, `{project}` filled in:
`generate` (before the build), `after_build` (after each build; if a project file changes the map is built again,
at most twice), `after_install` (materials, bake, minimap; last the command that writes `built.json`). build.py
runs `oymap fmt`, `validate --assets {root}`, `heavy_slot.sh 8 oymap build`, `oymap install --root {root}`, checks
the engine's map tables before and after, refuses a run without a fresh `built.json`, then rebuilds the world tables.
A bake takes its own slot (`orchestrator/heavy_slot.sh 12`).

### 0.8 The baseline's corrections and the sound id blocks (2026-12-05)

Changed (logged in `baseline/combat/CHANGES.md` and `baseline/systems/CHANGES.md`, "Production, wave 0"):
- `baseline/combat/placement.yml`: `party_near.clock_seconds: 1` (was 0.5; a run covers 768 units a tick). The
  rind.rime.sentries note no longer asks for six more blisters ("R-3" withdrawn; they stay revealed by distance, 900).
  `ambushes.yml` and `abilities.md`: "half-second clock" now "one-second clock". The reveal rings of 400 to 700 are
  under a tick's run: `Kore.partyNear` (task 0.3) will test the party's way since the last tick, not its point.
- `baseline/combat/monsters.yml`: Cull tiers B (12471) and C (12472) carry their own `body` `kr_cull_wyrm.glb`
  (`from: mm6, glb: mm6_wyrm.glb, descriptor: DragonLand A`), both `scale_x: 0.45`; the Great Cull's `size: 1.2`
  makes it 0.54 once (it was 0.55 and size 1.2 on top).
- R-2: already a floor-level dome in `ambushes.yml` (third pass); nothing to change.
- `baseline/combat/tools/derive.py` writes `implants: {evolve_factor: 3.0}` into `maw_balance.yml` (version 4).
- `baseline/systems/directives.yml`: `lantern.voice.no_flight` interim words with no "ship" or "deck"; new key
  `lantern.voice.manifest_skipped` (sound `kr_lantern_manifest_skipped`) with interim words. Lane L writes both lines.
- `derive.py`: 174 rows, 20 bosses, no error; ROWS.md and BODIES.md unchanged.

**Sound id blocks** (agreed with lane L per 10.19; the source lane L reads is `world/source/sound_ids.yml`; the build
refuses an id outside its kind's block or a name without `kr_`):

| Block | Ids | What |
| --- | --- | --- |
| voice | 64000-64399 | The Lantern's lines and the ship's voice (400: 217 first-pass clips, later rounds, pools; a retake keeps its id) |
| beds | 64400-64499 | Ambience beds and placed loops (12 beds, 10 loops) |
| monsters | 64500-65099 | Ten a family: 64500 + (its `monsters.yml` block - 12000) + n; n 0 attack, 1 death, 2 wince, 3 fidget, 4-9 its own. Named `kr_<family key>_attack` etc. (`kr_pruners_attack`), the build binds them by that name |
| things | 65100-65399 | Missiles, hazards, breakables, Cradle, handcar, gate, beacon lamp; the grafts' `kr_implant_evolve`, `kr_implant_fit`, `kr_implant_remove` |
| reserve | 65400-65535 | Handed out by lane W on request |

Music is no sound id: tracks 94001-94099 (`music/<track>.mp3` from `lanes/L/*/install.yml` `music:` rows).

### 0.6 Slice 0's data (2026-12-05)

- Stand-in rows (placement.yml `slice0`), placed by descriptor as `world/handoff/kr_p0.yml` and `kr_p1.yml` list
  them with the Lua each proof's events call: Rime Walker `KR Rime Walker A` 12320 (P4, P5), Pruner `KR Pruner A`
  12010 (P4 flyer run), Koi Serpent `KR Koi Serpent A` 12280 (P6), Hung Hive `KR Hung Hive A` 12560 (P12), Thin Hedge
  Panel `KR Thin Hedge Panel` 12570 (P13). Lane C's `kr_standins` and `kr_breakable_actor_claude` fragments bind them.
- KoreTag: grade in `world/shields.yml` (no `rules` block, 10.18); rows 12550-12555 (sensor posts), 12560-12561 (hung
  hive, hung seed pod) carry `{shield: 1, grade: KoreTag}`.
- `world/behaviors/koi.lua`: the leash (1,024 from its place, set on start and load); bound to 12280-12282 and
  12500-12502 by `behaviors.yml`.
- `world/events/common/kore_common.lua`: `Kore.spring(group)`, `Kore.brokeIn(group)` (shown at once, hostile three
  deck-clock ticks later; a save inside the window turns it hostile on load through `Kore.onLoadAmbushes`),
  `Kore.dropSecondForm(group, slab, box)` (the waiting group inside box moves under the slab, spread over it). The deck
  clock is event 64211 (30 game seconds = one second); 64212 is the seeds clock (`directives.yml` `events`).
- Loads: `shared_fx/mm6_map_lifecycle.yml` passes with Kore mounted and koi bound (`output/kore/W/runs/
  load_mm6_koi_1796468305.log`). The Lua is syntax-checked (`output/xeen_tools/lua`); it first runs on a Kore map.
- Waits: the held hour's key (W-1 not published yet); how the free window behaves in turn-based mode (proof P4).

### 0.2 The shared generator module (2026-12-05)

- `level_generation/projects/web_world2/shared/planet_build.py` holds what both planets' generators share: readers,
  `Table`, `Context` (world folder, id, generator path, display name as parameters), the row maths, `build_items`
  (implant sound ids as an argument; new: a reagent's `power`, `evolve_ii`, MAW artifact bases for worn armour, swift
  and regenerating artifacts), `build_maps` (new: the `openAirMaps` check), the Lantern's NPC rows, the Web,
  `build_bindings` (prefix, offset, stand-in prefix, model root, Hesper's pod expansion as parameters), objects,
  sounds, map entrances, `write_changed`.
- Moved, not copied: `hesper_hive/world/tools/build_world.py` went from 1,522 to about 620 lines and imports them
  (its own: monsters, MAW balance text, directives, the voice check, implant drops, pods). Before the change
  `hesper_hive/build.py --check` exited 0; after it exits 0 again (22 tables, 930 rows, 0 differ): no Hesper file
  differs. A copy of the file before the change: `/tmp/claude-1000/s/286130397853/scratchpad/hesper_build_world_before.py`
  (scratch, may be gone).
- `baseline/combat/tools/derive.py` imports `curve_at`, `level_hp`, `clean_hp`, `dice_for` from the module; its five
  outputs are byte-identical.

### 0.3 The shared Lantern library (2026-12-05)

- `level_generation/projects/web_world2/shared/web_guide.lua`: `WebGuide.new{world, prefix, planet, data, unknown,
  after, reaction_cap}`; a guide's `say`, `sayAfter`, `lantern`, `lanternOnce` (saved global `<prefix>said_<key>`),
  `isDone`, `pay`, `teach` (K-4), `carriedImplants`, `sayWithImplants`, `complete` (with `next`, held by
  `next_after`; `sayNext`; `teaches`), `checkBits`, `callMapHook`, `tick`/`partyNear` (K-30: the party's way since
  the last one-second tick, so a ring smaller than a tick's 768-unit run is not crossed unseen), `react` (K-32 talk
  rules: free 8 s by the library's own clock until lane E's busy queue, 180 s gap, stay caps 3/4/6, the pool's
  chance, each clip once), `clockTick`, `newStay`, `home` (the box of finished campaigns from the Web's unlock
  QBits, each to its town's Town Portal arrival resolved by the build; refuses while the enemy detector is not green
  until S-13), `onPlanet`/`leavingForHome` (a move between `hh_` and `kr_` is no trip home), daily marks. Until S-5
  each build installs it as `worlds/<id>/events/common/world_common.lua` (loaded first).
- Kore: `world/events/common/kore_common.lua` on the library: the aliases, the kill hook (Directives by kill, kill
  entries once, rows' `sets_qbit`, bits), `keepDead`, the Lantern's arrival (arrival_new or arrival_known by Hesper's
  QBit 120000, no_flight, first_directive; returns; dungeon entries) and leaving, topics 51001/51002/51005, the free
  rest on the decks (hook 64204, `food_free` once), the deck clock (partyNear's ticks, the free window). Kore's
  `kr_rind`... map names come from `kore_data.lua`.
- `kore/tests/guide_stub.lua` passes (`output/xeen_tools/lua level_generation/projects/web_world2/kore/tests/
  guide_stub.lua`: 27 Directives, 5 kills, 6,650,000 experience; arrival, home and back, Hesper and back, partyNear
  across a tick, the way home and its refusal, the free rest).
- Hesper (K-22, narrow): `hesper_hive/world/events/common/hesper_common.lua` makes `Hesper.guide` and its `say`,
  `sayAfter`, `lantern`, `isDone`, `complete`, `callMapHook`, `checkBits`, `pay`, `carriedImplants`,
  `sayWithImplants` are one line on it (new: `Hesper.home`, `Hesper.partyNear`); `hesper_hive/build.py` packages the
  library as `world_common.lua`; `hesper_hive/tests/directives_stub.lua` loads it and stubs the voice queue and
  globals. Hesper's stub prints the same output before and after the move (it has 12 failures of its own, stale
  expectations from before this stint; not fixed).
- Hesper's 12 `k10_*` and `vw_*` scenarios pass unchanged on the test root `output/kore/W/hesper_lib_root` (assets_dev plus Hesper's two new Lua files; binary `output/kore/bin/openyamm` of
  11:41); logs `output/kore/W/hesper_lua_checks/*.log`, summary `summary.txt`. Then installed by
  `hesper_hive/build.py` (the installed hesper_common.lua was byte-equal to the source before the edit, so no other
  session's work was overwritten): `assets_dev/worlds/hesper/events/common/hesper_common.lua` and the new
  `world_common.lua`; `hesper_hive/build.py --check` exits 0 again. No Hesper map was built or installed.

### 0.7 Engine rows (2026-12-05; the in-game picture check waits for kr_w0)

- `build.py` writes into the root's engine: `icon_packages.txt` + `worlds/kore x2`; MAW's `ruleset.yml` `worlds:`
  + `kore`; `rulesets/maw/worlds/kore/balance.yml` (derive.py's `maw_balance.yml`) and `item_bases.yml` (the build's
  MAW artifact rows: the relics' budgets, worn armour on MAW's `armor` base, `attack_delay: 0.9` for swift ones). The
  package carries Fleet Foot's ten pictures (copied from `assets_dev/worlds/mm9/icons_x2`) and the Lantern's portrait
  (`npc6101.png`, Hesper's `npc6001.png`).
- `kore/tests/w0_maw_load.yml` passes: a MAW game loads with Kore's MAW files (`output/kore/W/runs/
  w0_maw_load_1796468742.log`).

### Lane L's requests of 2026-12-05 (orchestrator's message), answers

- (3) Done: boss sound sets from the reserve, `world/source/sound_ids.yml` `boss_sets` 65400-65427 (Hatch Warden
  65400, Miller 65404, Lamplighter 65408, Winter Warden 65412, Spring Warden 65416, Harvest Warden 65420, Comb Queen
  65424; four each: attack, death, wince, fidget), named `kr_<boss key>_<part>`; the build binds them. Reserve now
  65428-65535.
- (4a) The on-load hook cannot tell a death: its context has no such field (`luaGetHookContext`: kind, npcId,
  actorIndex, monsterId, ..., destinationMapName, baseRestFoodCost). Cut `event.death_wake`, or lane E adds a flag
  (small; not requested).
- (4b) `musicAreas` serve indoor maps: `GameApplication::musicTrackAt` takes the active world's areas by map file,
  whatever its kind; Hesper's own `hh_d14.blv` Queen's arena is the precedent. The turned year as a whole-map area
  with `qbit: 121060` works as Hesper's cleansed theme does.
- (4c) The second Hesper way-home clip (lane L's script key `hesper.way_home_2`): Hesper's `lantern.voice`
  key `gate_home`, said once at the first click on the Gate Mesa's gate ring, before the box opens (the first,
  `beacon_home`, at the first lit beacon). Lane L writes its words; they may not repeat `beacon_home`'s.
- (5) If round two shortens the ship's `standing` line, `directives.yml` `ship.standing` and `D01-1` follow.

### Lane L's requests (1) and (2) (stint 2, 2026-12-05)

- (1) **The new keys are in the baseline** (`baseline/systems/directives.yml`; `baseline/systems/CHANGES.md` W0-3).
  How keys derive (the header of directives.yml lists them): `directive.<key>` and `.next`, `.next_missing`,
  `.next_interrupted` (new field on manifest, interim words); `early: {unless, sound}` twins on winter and
  `enter` d03; `missing: 121051` on harvest (next_missing instead of next while it is unset); `voice.<name>`
  (return_c, return_fallow_b, leave_b, ripe_a, ripe_b added, each `{sound, text: ""}`); `enter` d07 and d11
  (`built: last`); `ship.<ambush>` (eight more, `standin: standing`) and `ship.<name>` (new `ship.events`); new
  `lantern` sections `events` (35, `event.<name>`), `places` (8, `place.<name>`), `surprises` (7,
  `surprise.<ambush>`), `pools` (10: `pool.<name>.<moment>` for each of `moments`, else `pool.<name>`; each with the
  ambushes that draw on it), `twins` (`twin.known`: needs 120000, at most 2), `hesper` (`hesper.beacon_home`,
  `hesper.gate_home`), `cut` (`event.death_wake`). Every script key is now a baseline key except `hesper.way_home_2`
  (lane L renames it `hesper.gate_home`) and `web.first_open` (Hesper's).
- (2) **`build.py` reads `lanes/L/script.yml`** (`world/tools/build_world.py` `build_lines`): `KoreData.lines[key]`
  = `{speaker, class, limit, chance, moment, until_bit, needs_said, standin, choices}`, each choice `{needs, unless,
  variant, twin, parts {{text, sound}}}`. Words from the script; where a key's first clip has none, the baseline's
  text stands in (listed). A clip's sound only once installed (`lanes/L/*/install.yml`), its seconds from the WAV;
  an installed clip whose job words (the `jobs.yml` beside it) differ from the script's is an error. Errors also: a
  script key not in the baseline (cut keys are left out), a voiced baseline key with no clip, clips of one key that
  disagree on limit/class/chance/moment/until/needs_said, a limit or condition other than the baseline's, an early
  twin whose `unless` is not the baseline's. A twin with no words: the other plays in every state (listed).
  `KoreData.ambushes[id] = {kind, ship, sprung, after}` from `ambushes.yml` and the pools and surprises.
  `KoreData.lantern.rules` = lane L's talk-rule numbers.
- The library (`../shared/web_guide.lua`, Hesper's path unchanged when a planet has no `lines`): `speak(key)` (twins
  by QBit, a pool's unheard variant at random, every part through `evt.PlayVoiceLine`, part 2 `follows`), `inTurn`
  (rotations skip lines with no words), `lanternOnce` (`kr_said_<whole key>`), `sayNext(key, interrupted)`
  (`next_interrupted` then `next` from its second clip; `next` and `next_missing` by their QBits, own clips),
  `react` (free, gap, stay cap, 1 in `chance`, once / once_a_stay / pool), `newStay` (each map entered).
  `kore_common.lua`: `Kore.ambush(id, moment)` (the ship where Gardeners wait, else the sprung line; after: the held
  `next`, the first drop's or burst's teaching line, its surprise or pool; one of the two a stay), `Kore.ship(key)`
  (`"sweep"` rotates sweep_a/b), `Kore.sayNext(key)`; arrival and leaving rotate return_a/b/c, return_fallow/_b,
  leave/leave_b; enter lines with their early twins.
- **Lane L's final script (FINAL_SCRIPT.md v1, orchestrator's note of 12:55), applied 12:58:** the build skips
  `status: cut` clips; `twin: known` clips ride on their row's key (event.gardeners_neutral, directive.leaks; the
  build checks needs 120000, the row's `unless: 120000`, at most `twins.known.most`); a key with one worded twin
  left plays it in every state. Final words in the baseline: `no_flight`, `manifest_skipped`, the ship's
  `standing` and D01-1 ("Specimen out of its bed."), Hesper's `gate_home` (in `hesper:`; Hesper's own file in 0.4).
  The ten text changes: greeting without a pronoun; topic 51002 "Status" with `status_unknown` before 121001 and
  `status_steps` (each fact from its state); the gate box "The gate is open the way you came. Go home?"; catalogue
  hint; "Seal the Leaks"; Winter as "The Fin Crown" until 121003 (`early_name`, `early_text`, its own journal row
  121230, the list in `kore_common.lua`); `cradles.md` `lantern_planted`. Logged as part of W0-3. `guide_stub.lua`
  checks the status before Look Down and the early name.
- Checks: `kore/tests/guide_stub.lua` passes with new checks (parts, twins, pool without repeats, gap, cap,
  rotations, the interrupted next, the ship on a Gardener ambush, one moment an ambush); Hesper's
  `tests/directives_stub.lua` prints its same 12 stale failures; `hesper_hive/build.py --check` exits 0 after
  installing the library copy `assets_dev/worlds/hesper/events/common/world_common.lua` (no Hesper map touched);
  the MM6 load above. Today: 183 line keys; 200 clips with words and no clip installed; 12 with no words.

### Lane O's requests, W-1, the mount switch (stint 2, 2026-12-05 13:05)

- **Terrain (O's (1), plan 10.10):** `world/source/deliveries.yml` `engine_folders` copies lane T's cooked layers
  (`art/terrain/work/cooked/engine/terrain_materials/`) into the root's `engine/terrain_materials/` beside the merged
  library rows (`engine_rows`); `build.py` and `--check` refuse a ground that `terrain_materials/world.yml` names
  without a library row and both cooked files (`check_terrain_layers`; tested with a missing layer). The four `kr_*`
  layers are installed; `kr_p1.odm` loads.
- **Sky and weather (O's (2); W-1 published 12:48, key `hold_time`):** `build_world.py` writes
  `rendering/sky/sky.yml` (lane T's presets and themes, then each map's `theme` from `maps.yml` `held.sky`; the decks
  turn to `kr_first_summer` / `kr_last_winter` on 121060) and `rendering/weather/weather.yml` (lane T's flakes, then
  each map's entry: `hold_time` for every held map; the decks' weather from `outdoor.yml` until 121060, then their
  after-ending weather with the clock running; `kr_p1.odm` 08:30 with `kr_air_snow` at 0.25). The rain beside the
  petals waits for W-4 (left out). Held hours are no longer a stand-in.
- **Kill hooks (O's (3)):** `monsters.yml` row key `kill_hook` (rows 12560 `p12_hive`, 12570 `p13_panel`); the kill
  hook calls the map's `hook:<name>` once a death (a per-actor stamp on the deck clock keeps the second program's
  call out).
- **Lane T's other rows:** `art/plants/` (`kr_plants.png`, `families_v2.yml`, `plants.yml`) to
  `terrain_decorations/`; `art/weather/flakes.yml` merged as above.
- **Kore map load (0.1's and 0.7's in-game check):** `kore/tests/w0_kore_map_load.yml` passes: a game started on
  `kr_p1.odm` with Kore loads it, shows 08:30 at the clock's 20:30, the Lantern joins and her first line (lane L's
  words, through `KoreData.lines`) is spoken. Binary `output/kore/bin/openyamm` of 12:56 (lane E's switch build); log
  `output/kore/W/runs/w0_kore_map_load_1796472338.log`. Fleet Foot's picture on a Kore map is not asserted yet.
- **Mount switch:** published, but the package stays in `output/kore/root` (orchestrator). Check of 13:05:
  `nm -C | grep collectUnmountedWorldIds` gives 0 for every binary, lane E's too (the symbol is not visible), so
  the usable test is the option string: `grep -c -a -- --mount-world <binary>`: `output/kore/bin/openyamm` 3;
  `build/game/openyamm` (2026-12-04 22:48), `build-hesper/game/openyamm` (11-30), `build-xeen/game/openyamm`
  (12-01) 0: none of the three has the switch yet.

### 0.5 Kore's Lua on the test room `kr_w0.blv` (stint 2, 2026-12-05 13:20)

- **The test room** `maps/w0/` (lane W's own): `gen.py` (one closed Rime Alloy room on lane D's kit; Cradles 1 and 2
  and type bed 1 as decorations, the halts `h_terrace` and `h_glass` by Firstleaf's site ids, events 1-6: Cradle 1,
  Cradle 2, the gate, handcar 1, handcar 2, type bed 1, each a `lua` effect calling `Kore.cradle`, `Kore.home`,
  `Kore.handcar`, `Kore.typeBed` with `eventId, continueStep`), `built.py` (its `built.json`: sites with each bed's
  sprite number), `steps.yml` (no bake: a test room). Installed by `flock output/kore/locks/kr_w0.lock python3
  build.py --maps w0` into `output/kore/root/worlds/kore/maps/kr_w0.blv`. `maps.yml` w0: `deck: true`,
  `sites_from: first`.
- **New Lua** `world/events/common/kore_cradles.lua` (cradles.md, progression.md 4.2): `Kore.cradle` (planting box,
  a button a carried kind, "Other seeds" past five; sapling and growing times in words; the eating box by member
  name, `evt.GetPartyMemberName`, the cap of ten by player bits, +5 by `AddValue(Base<Attr>)`; bare), the fifteen
  literal `SetSprite` rows (`Kore.showBeds`, on load and every Cradle tick, 64210 every ten game minutes),
  `Kore.announceRipe` (ripe_a/ripe_b in turn, then `ripe_one`/`ripe_many` as text, once a tree), `Kore.typeBed`
  (Plant it / Not now; feeds each member once), `Kore.lightHalts` (the deck clock: 768 of a platform by
  `Kore.partyNear`; `halt_first` once), `Kore.handcar` (the deck's other lit halts in loop order, "Further halts"
  past five, a move inside the map, ten game minutes, `event.handcar`). Every text is `cradles.md` section 10's (the
  type beds' and the handcar's joined it). Seeds leave the bags by `RemoveItem` (`evt.RemoveItems` removed nothing
  from a scenario's event). The build adds `KoreData.cradles` (kinds, type beds, each map's sites from its
  `built.json`, texts, bits) and `KoreData.decks` (the free rest and the deck cap now read it).
- **Scenarios** (`kore/tests/`, each a save, a load and a refill trip: away to another Kore map past 672 days, a map
  variable proving the refill), all pass on `output/kore/root` with `output/kore/bin/openyamm` of 12:56:
  `w0_cradle.yml` (plant, sapling through the load, ripe after the refill and announced, the cap refuses a member at
  ten, four fruit eaten by name +20 Might, bare; the type tree +15 skill points to each member once; the first
  planting's Directive and its two seeds) log `runs/w0_cradle_1796473137.log`; `w0_handcar.yml` (halts lit by
  walking up, one lit halt refused, the ride through the real event and its box: `click(4)` and `select_topic`,
  ten minutes) `runs/w0_handcar_1796472931.log`; `w0_home.yml` (refused while a Rime Walker hunts; a button per
  finished campaign; the gate's box sends the party to New Sorpigal, Kore's goodbye queued, the return line back on
  Kore) `runs/w0_home_1796473098.log`; `w0_rest.yml` (a rest on the deck costs no food, said once; on the Rind it
  costs food; free again after the refill) `runs/w0_rest_1796473083.log`; `w0_two_planets.yml` (from Hesper:
  arrival_known, never arrival_new; no goodbye and no return line between the planets) `runs/w0_two_planets_
  1796473122.log`. Logs under `output/kore/W/`.
- Also: `w0_kore_map_load.yml` (above) is 0.1's "a game started with Kore loads a Kore map". Not yet: "one without it
  does not mount Kore" (waits for the package's move and `--mount-world`), and 0.7's Fleet Foot picture on a Kore map
  (the pictures are in the package; no scenario looks at the spellbook yet).
- Not tested in a game: the choice boxes' second page ("Other seeds", "Further halts"), `Kore.ambush`'s moments,
  `Kore.brokeIn`'s relation (lane D's P4).

## In flight

- **Stint 10 (from 21:42 by `date`).**
  - **(1) The fallow chart: DONE (21:47, binary `output/kore/bin/openyamm` 20:02, root of 21:00).**
    `tests/w4_chart_fallow.menu.yml` (menu input tour, `--set debug.menu_input_tour_path`: capture the certificate on
    load, Escape closes it (WinGameScreen takes Escape after 0.6 s), `expect: gameplay`, `townportal web`, capture,
    click Kore's disc, capture) on the after-Year save `output/kore/W/saves/kr_after_year.oysav`; log
    `output/kore/W/chart/run4.log` (exit 0). **`output/kore/W/chart/04-chart_fallow.png`**: Kore "Lying fallow", the
    gold FALLOW tag, "Course cancelled. Nights again.", Year turned 100 % in gold, the night-side planet picture
    (`kr_web_planet_fallow`), the gold ring and course line; the counters are the test party's (Almanacs 0/3,
    dungeons 1/12, Directives 1/25: the save only turned the Year on kr_w0). `03-` is the certificate on load, `05-`
    the same chart after a click on Kore's disc. The chart's bottom line is the Web's general text ("One thread still
    holds. It leads to Hesper."), one of Hesper's texts that progression.md 6.3 rewords in the release that ships
    Kore (not now).
  - **PAUSED (orchestrator, about 21:55): the user paused all Kore work.** Nothing of mine runs or waits for a slot
    (checked: no `kore_w_*`, `load_check` or `batch_w1` process). No root rebuild was started this stint; the root is
    still the one of 21:00. Do not resume until the orchestrator says so. Where each step stands:
    - (1) done (above).
    - (2) not started: lane O's round 2c was at its validate step at 21:42 (`output/kore/O/firstleaf/runs/round2c.log`);
      Firstleaf's built.json was still round 2b's (20:31, no `destructibles`). Resume: when its log ends `cycle exit 0`
      and `maps/firstleaf/built.json` lists `destructibles` with no breakable on row 12580 or 12572: in
      `baseline/combat/monsters.yml` family `breakables` tiers C and K drop `kill_hook` and take `retired: W-9`
      (comment: Firstleaf round 2c); `tools/derive.py` leaves `retired` rows out of `completion_exclude` and the shares
      (K-15 table: "retired: a destructible since W-9"), changelog version 5; CHANGES.md "Production, W-9"; rebuild
      the root (`python3 build.py`, then `--check`); write `tests/w2_structures.yml` on the real deck from lane E's
      `tests/engine/w9_deck.yml` (console `destructible <n> damage|state`, `evt.IsDestructibleDestroyed(n)`; a real hit
      with `press_action attack` at a pane first; `kr_f1_open` 1 and group 60 shown once; save, load; 800 days away and
      back: still broken, `kr_f1_open` back to 0, so the event did not run again; pose away from the F-1 gap so the deck
      clock does not set it); then `output/kore/W/batch_w1.sh route_slice1 route_slice2 w2_structures`. Note for the
      orchestrator then: progression.md section 8 says a refill gives back "every other broken thing", while W-9
      destructibles stay broken over a refill (the engine's contract and this test): reword that row (mine).
    - (3) nothing to do yet: lane D has not started D13/D14 (its state, 20:55), Lastleaf not built.
    - (4) **half done, files consistent at the stop:** `baseline/systems/directives.yml` every Directive has `stage:`
      (1-4; sums 0.65, 0.90, 3.20, 1.90 M, as lane S's table; key documented in the header); `world/tools/build_world.py`
      `directive_maw_factors` (maw_balance.yml `directives.experience_factor`, a number or {stage: factor}, 0 to 3),
      refuses a Directive without a stage, writes `stage` and `maw_factor` on each Directive in kore_data.lua, and no
      longer writes `KoreData.maw.experience_factor` (nothing read it). Parses; **not yet run** (no build since).
      Still to do, in this order: `shared/web_guide.lua` `Guide:directiveExperience(directive)` (experience x
      `maw_factor` rounded, only when `evt.RulesetInfo().id == "maw"`; Hesper's data has none, so 1) and `complete`
      paying through it; `tests/guide_stub.lua` checks (Standard pays as written, MAW with a factor 0.5 pays half);
      `tools/derive.py`: Kore's Directive sums per stage from `stage` (drop the Kore constant), and write the
      `directives:` block into maw_balance.yml keeping the values it finds there (start `{1: 1.0, 2: 1.0, 3: 1.0,
      4: 1.0}`); new `baseline/combat/tools/balance.py` writing `baseline/combat/BALANCE.md` (each built map counted
      from the root's `worlds/kore/maps/<stem>.scene.yml` actors, outdoor spawn markers from the scene's `spawns`
      type 3, indoor ones from `maps/<key>/objects.yml` `spawns`, at the slot's middle count and the family's B row;
      a map not built falls back to placement.yml as derive.py counts it; budgets half, as derive.py; Hesper by
      `hesper_xp.py`; Standard per stage for one member of four, and MAW's three modes with derive.py's `maw_map`,
      the root's installed Kore balance.yml and the factor per stage; the factor that closes each stage's gap per
      mode and the one value that keeps the worst mode smallest; `--check` exits 1 over a tenth). Then
      `python3 build.py` and `--check`, `python3 ../../hesper_hive/build.py` (its world_common.lua copy changes) and
      `--check`, `derive.py`, `output/xeen_tools/lua tests/guide_stub.lua`. Note: MAW's horizontal mode is not visible
      to Lua (`evt.RulesetInfo()` has no progression field), so one factor per stage cannot tell the modes apart
      (the desk check: stage 4 +24 %/+32 % in the free modes, -20 % horizontal); a request to lane E if the pass
      needs it.
- **Stint 9 (from 19:59 by `date`).**
  - **(1) `build.py --maps` bakes in a stage and installs map and bake together (orchestrator's grant; rule 11). DONE
    20:05.** Every phase (generate, oymap validate/build/install, after_build, after_install: bake, materials,
    minimap, built.json) now runs with `{root}` = `output/kore/W/stage/<key>/root`, made at the run's start from the
    root under a shared `package.lock` (every folder real, every file a hard link of the root's, the map's own files
    real copies; `assets_source` beside it as a link). The map's own files: worlds/kore's `maps/`, `events/maps/`,
    `terrain_materials/`, `terrain_decorations/`, `icons_x2/` named `<stem>`, `<stem>.*`, `<stem>_*` (all a map's
    tools write: oymap install, both bakes, lane O's materials and minimap; lane O's own `stage` copies the same set).
    After every phase passed and built.json is fresh, the map's changed or new own files are linked beside their
    targets and renamed over them in one quick loop (and own files the run removed, a dropped cinematics or weights
    file, are unlinked): until then the root keeps the old map with its old bake, so it loads for everyone. Anything
    else the run changed in its stage is printed "not installed" (never moved); a write in place through a shared file
    prints a WARNING (it reached the root). The engine table hash check covers assets_dev, the root and the stage. A
    good run removes its stage; a failed one keeps it until the next run of that key. Code: `build.py` `make_stage`,
    `stage_changes`, `install_staged`, `install_map`; docstring updated. Proof: `flock kr_w0.lock build.py --maps w0`
    (`output/kore/W/builds_log/stage_w0_2003.log`: staged 91,555 shared files in 7 s, oymap build in a heavy slot on
    the stage, install, built.json, "moved into the root: nothing changed" (an identical rebuild), no stray write, exit
    0; also the root's rebuild of this stint, map_entrances.txt from the newest built.json) and a scratch test of the
    moves (new, changed, removed own files moved; an engine table written in the stage listed and not moved; another
    map's and a `kr_x_stars` sky file untouched). **Lane O's round 2b run that started at about 20:00 runs the old code**
    (its bake at 20:02 bakes in the root, so Firstleaf does not load until that bake ends, as before); every later run
    stages. Map lanes change nothing: `{root}` in their steps.yml now names the stage.
  - **(3) Wave 4's data, written (20:1x to 20:4x; root not yet rebuilt with it; stub passes):**
    - `world/events/common/kore_midsummer.lua` (new; loads after kore_data.lua): D13's flare `Kore.flare(shadows,
      zones)` (the map's 1 s timer: 20 s cycle, 3 s glow with `ship.flare` once and an effect at the party, 3 s of 40
      Light a second to a party in a zone and in no shutter's shadow, `event.flare`; then the Lamplighter rides to a
      random other `rail_stop_<n>` with a streak beam; stops on 121061); `Kore.turnMirror(n)` (the Lamp Mirror within
      1,024 of `mirror_mount_<n>` to group 990+n, 0 to the party, hostile both ways with the map's Gardener rows, once
      a map life); D14: `Kore.husbandPruners()` (six Master Pruners 12072 while fewer than twelve live),
      `Kore.husbandSow()` (three Seed Pods 12130 round the party, birth clock in map vars), `Kore.podHatch()` (deck
      clock on D14: a pod 6 s old dies and a Greenwolf/Mycoid/Garden Basilisk A comes, six in the map's life),
      `Kore.husbandBloom()` ("ward" while a `bloom_node_<n>` stands, 1 % a node; else "nodes_gone"),
      `Kore.bloomNodeCut(n)`, `Kore.orrery({winter, spring, harvest, fourth})` (`evt.SpinMover` on held Almanacs and
      121070), `Kore.turnYear(eventId[, cinematic])` (needs 121070; `ship.helm`, the cinematic, the clock to the next
      21:30 by `evt.AdvanceGameMinutes`, then `Kore.complete("year")`: 121060, 121044); the decks after the Year
      (`Kore.midsummerTick` on the deck clock: `night_first` on the first night on Firstleaf or Lastleaf, `dawn_first`
      between 05:00 and 07:00 after it); `Kore.moonflower(n)` (after the Year and at night, one a night a plant,
      saved globals `kr_moonflower_<n>`).
    - `kore_things.lua` `Kore.gate`: `opens_all` gates (the Sun Rail): shut, `manifest_skipped` once while Read the
      Manifest is open, then the Lantern's `sun_rail_shut` text with `{count}` and the first missing Almanac's place;
      no status text (rule 16).
    - Behaviours: `lamplighter.lua` (a 2 s `cast` tell, then Light Bolt, every 10 s; the row's spell at chance 0),
      `husbandman.lua` (Prune: Pruners every 30 s; Sow from 70 %: pods every 20 s; Bloom from 40 %: the bloom event
      every 4 s; the ward held down until 40 %, raised on "ward", down for good on "nodes_gone"), `seed_pod.lua` (the
      `hatch` tell 1.5 s before 6 s). All three bound by the build (`behaviors.yml`).
    - Data: `baseline/systems/directives.yml` gates `sun_rail`, events 64243-64245 (`husband_pruners`, `husband_sow`,
      `husband_bloom`), qbits `husbandman_dead: 121070`, a `midsummer:` block (night 21:00, dawn 05:00-07:00, the turn
      to 21:30, the flare's numbers and stand-in effects, the Pruner flight, the pods); `build_world.py`
      `midsummer_data` (refuses unknown rows), `BOSS_SITE_PREFIXES` + `rail_stop_`, `mirror_mount_`, `bloom_node_`,
      `moonflower_`; `MAP_CALLS` `kr_d13`, `kr_d14`, Lastleaf's Sun Rail door and Moonflowers, Firstleaf's
      Moonflowers; `world/handoff/kr_d13.yml`, `kr_d14.yml`, `kr_firstleaf.yml`, `kr_lastleaf.yml` regenerated.
      `baseline/combat/monsters.yml` the Husbandman's `drops.sets_qbit` 121060 -> 121070 (combat CHANGES "Production,
      wave 4": the helm's Turn the Year sets 121060, after the clock's jump). `derive.py` passes.
    - `tests/guide_stub.lua` (loads kore_midsummer.lua; 21 new checks: the Sun Rail's reason, count and opening; the
      flare's glow, burn, shade, ride and end; a mirror turned once; nodes, ward, heal; Pruner flights to twelve; pods
      sown, hatched at 6 s, six at most; the helm held, the jump to 21:30 and the Year; night_first and dawn_first once
      each and only on a deck; Moonflowers by night, one a night a plant). Also fixed: the wave-3 flour check was
      random (a resisted roll could pass under its bound): it now checks the monster was hurt. Passes three runs in a
      row: "27 Directives, 5 kills, 8150000 experience" (the experience sum counts the Year twice now: the stub's own
      sum, not the data).
    - Root rebuilt 20:21 and 20:22 (`output/kore/W/build_root_2021.log`, `build_root_2022.log`; exit 0, 591 package
      files, 34 Lua files parse) with wave 4 and kr_w0's new test sites (`maps/w0/built.py` BOSS_POINTS: `rail_stop_1`
      to `3`, `mirror_mount_1`; built.json regenerated, no map rebuild).
    - **Game check `tests/w4_year.yml`** (validated, 32 steps): on kr_w0 the flare's burn and the Lamplighter's ride, a
      mirror turned once, no flare after 121061; the Husbandman's Pruner flight, pods from 70 % and their hatch, the
      bloom with no node; the helm (the jump to 21:30, 121060 and 121044); `save_game` kept as
      `saves/kr_after_year.oysav` in the run folder, loaded; Firstleaf after the Year: night, `night_first`, no
      Gardener hostile, then `dawn_first`. **PASSES (20:33, binary `output/kore/bin/openyamm` 20:02 = batch 6
      `defa0751...`, root 20:31; log `output/kore/W/runs/w4_year_1796499163.log`, 0 stopped scripts):** the flare
      burned, the Lamplighter rode from stop 1 (its move lands after the event), a mirror turned once; six Pruners; three
      pods at 65 %, three hatched into stock; the clock 09:11 -> 21:30, 121060 and 121044; after the save and load,
      Firstleaf at 21:32, fallow, `night_first` said, 11 Gardeners and none hostile; `dawn_first` at 05:32. Fixed on the
      way: a flare start of 0 read as unset (stored at least 1 now). **The after-Year save is kept:**
      `output/kore/W/saves/kr_after_year.oysav` (MM-less test party, Firstleaf reachable; for windowed looks at the
      decks after the ending).
  - **The queued runs ran (21:4x, binary 20:02, root 21:00):** `w3_scripts` **passes** with the E-3 case ("W3 Old
    Share's charge broke the fuel cell"; `output/kore/W/runs/w3_scripts_1796501157.log`). The after-Year save opened in
    a window shows **Kore's completion certificate** (world.yml `completion`, art `krwinbg`: "The Husbandman is dead and
    the planting is cancelled. The Lantern has the helm...", `output/kore/W/chart/01-chart_fallow_from_save.png`), in
    front of the chart, so the fallow chart itself is still not captured: next, a scripted UI tour (keys) that closes
    the certificate before `townportal web`.
  - **Orchestrator's relay from lane O (21:4x):** (1) D03 is entered from the Rind: nothing of mine expects a Firstleaf
    D03 door or arrival (route_slice2's D03 leg uses D03's own door to the Rind; no hand-off or Lua names
    `entrance:d03`); the stint-7 request that named it is withdrawn. (2) The views' eye height: none of my scenarios or
    tours copies a view's camera (poses use built.json arrivals, sites and beacon points), so nothing to subtract.
  - **Lane E's batch 6 taken up (orchestrator's relay, 21:0x; binary `output/kore/bin/openyamm` 20:02, sha256
    `defa0751...ff94c074`, from here on):** **E-3** Old Share: `old_share.lua` `onChargeEnd(self, s, hit)`: a miss runs
    event `old_share_charge` (64246, `directives.yml`); `kore_scripts.lua` `Kore.oldShareCharged()` breaks the whole
    fuel cell within 300 of where it stopped: a W-9 destructible `fuel_cell_<n>` by `evt.DestroyDestructible` (its
    on_destroyed then blows it), else a stand-in Fuel Cell row 12578 by `evt.KillMapActor` (its kill hook blows it);
    `BOSS_SITE_PREFIXES` + `fuel_cell_`; Lastleaf's hand-off names the cells `fuel_cell_<n>`. Stub checks (the cell
    beside it breaks, once; none beyond 300) pass; a game case appended to `tests/w3_scripts.yml` (validated, 57 steps;
    run pending a slot). Root rebuilt 21:00 (`build_root_2100.log`). The rest of batch 6 is other lanes' (the flake
    `clouds` key and `moon_phase` lane T's, W-7 `follows` and W-6 `spin`/`bodies` the map lanes'); Lastleaf's
    after-ending snow and the fog ladder wait on batch 7's `snow_look` (in its proof); the mill sweep's hurt still waits
    on lane E's spinner-angle getter (its next stint; W-6's `bodies: push` gives the push now).
  - **The star chart's last state (wave 4):** the data is in the root (`data_tables/web_of_worlds.yml`: `cleared_qbit`
    121060, "Lying fallow", FALLOW, `kr_web_planet_fallow` (in `icons_x2`), "Course cancelled. Nights again.", gold
    `d9c27a`). Capture `tests/w4_chart.tour.yml` (kr_p1, binary 20:02): `output/kore/W/chart/01-chart_named.png` shows
    the chart opened by the console with Kore named and tending (Almanacs 0/3, the course to Enroth); the second shot
    set the Almanacs, 121061 and 121060 with the chart still open: only its counters refreshed (Almanacs 3/3), no
    fallow state and no certificate in the shot (`02-kore_certificate.png`), so it proves nothing about the last state.
    Lesson: QBit 784 (MM6's end) in a tour brings up MM6's certificate. Next try (running): the chart opened fresh from
    the after-Year save (`tests/w4_chart_fallow.tour.yml`, `run_game.sh --save output/kore/W/saves/kr_after_year.oysav`).
  - **(2) route_slice2's Firstleaf east leg (lane O's round 2b, built.json 20:31), written:** the five east halts lit by
    walking up (121133-121137), the Apiary halt's handcar (event 459) to the Lakeside halt through its box, Cradles 3-7
    planted through their events and boxes (121103-121107, saplings), type bed 2 with the Queen type seed, the doors
    into D05 (451) and D06 (452) with their OK dialogs. **PASSES** (20:38, binary 20:02, root 20:50; log
    `output/kore/W/runs/route_slice2_1796499471.log`: D05, D06, D03 as before; "handcar to 20736, -9728"; 0 stopped
    scripts).
  - **Batch 20:4x (binary 20:02, root 20:40; `output/kore/W/runs/batch_w1_1796499348.txt`):** pass `route_slice2`,
    `w0_cradle`, `w2_scripts`, `w3_scripts`, `w4_year`, `route_slice1` (on Firstleaf round 2b); `w0_handcar` failed on
    the first handcar rule (two halts equally near in the test room); with the refined rule (the map's number when its
    halt is within 2,048 of the party, else the nearest) **`w0_handcar` and `route_slice2` pass** (20:5x, root 20:50,
    `batch_w1_1796499471.txt`).
    **Found and fixed:** lane O's handcar events call `Kore.handcar(3..6)` in its own order (handcar_3 at the Apiary,
    _4 Lock, _5 Lakeside, _6 Tree) where the data numbers halts as cradles.md (Tree 3, Apiary 4, Lock 5, Lakeside 6):
    `Kore.handcar` now takes the halt whose platform is nearest the party (within 2,048), the number only as the
    fallback (`kore_cradles.lua` `haltHere`), so any map's order works. **The Season Lock's door (event 450,
    `thing:lm_lock_gate_door`) has no handler in round 2b** (a hint only): lane O's request below; the route answers it
    with `Kore.gate` in Lua. Root rebuilt 20:31 and 20:40 (`build_root_2031.log`, `build_root_2040.log`).
    - **W-9's retiring, made mechanical (20:3x):** `build_world.py` `w9_standins` warns at every build which deck
      structure stand-in rows a built.json still places (its `breakables` with `row`) and which none places
      (retirable): today 12572 (Firstleaf 1) and 12580 (Firstleaf 18) placed; 12570, 12571, 12573-12579 placed by none;
      no built.json lists `destructibles` yet (lane O's Next 3 after round 2b). When Firstleaf's built.json lists the
      structures as destructibles and no breakable carries a stand-in row, the rows leave `maw_balance.yml` (and their
      hooks `fl_ice`/`fl_pane` in monsters.yml retire with them). `hesper_hive/build.py --check` 0 differ (20:3x).
- **Stint 8 (from 19:14 by `date`; stint 7's clock labels ran 20 to 45 minutes ahead: its "19:55" log was written
  at 19:09).**
  - **Continent 9's sky list (orchestrator, from lane T's finding), done; root rebuilt 19:20**
    (`output/kore/W/build_root_1920.log`, exit 0, 577 package files): `world/source/maps.yml` continent `skies:
    [kr_first_morning, kr_first_morning, kr_first_morning]`. Why (read in the engine): the fog ladder's length is the
    continent's list (`GameDataLoader.cpp` 6264-6273; a map's custom sky in `bolster_maps` is only the first picture),
    `weatherLadderFog` fogs past a third of it, and `weatherFogLadderPosition` = cloud cover x the overcast step
    (`ladderIndex(0.5, n)`) + rain or snow's share of the 0.72 storm threshold. One entry: threshold 0, so the petals'
    and leaves' 0.74 fogged every day; three: threshold 1, and petals or leaves (no wet share) never pass it.
    Lastleaf is on continent 9 too (same fix). **Note:** Lastleaf's after-ending `always: snow` at peak 0.3 adds
    about 0.42, so its snowy days after the ending pass 1 and get a light fog (fade about 0.16); Firstleaf's
    after-ending rain fogs only when heavy. Lane T's later items were already in the root from another lane's build
    and are byte-equal now: the runtime tree (`kr_ragird`, the drawers v3 `kr_radrawr`/`kr_radrred`, the liquids'
    pictures), `terrain_materials/world.yml` (frost), the sky presets (rim glow; 9 presets, none differs).
    `build_world.py`'s comment on the one-entry ladder corrected. Not run in a game yet (with the next batch).
  - **Lane P's wave 1 (orchestrator), merged; check running (19:3x):** the build globs all four files
    (`props/kr_kit_claude`, `kr_structures_claude`, `kr_trees_claude` `binding.yml`; `kr_items_claude/items_binding.yml`),
    all older than the 19:20 rebuild: the root's `world_items/items.yml` equals lane P's 47 entries (every GLB present;
    the fault tags' empty hints in). New check `tests/w1_ground_items.yml`, written by
    `tests/make_w1_ground_items.py` from P-I's Done table (`props/kr_items_claude/work/WAVE1_STATE.md`, 30 icons) and
    `NAMES.md`: on kr_w0 each item is laid 256 ahead (`evt.SummonItem`), the hover must name it, `pick_up` must bring
    it to the party; the log must show no "has no 3D model" line. Validated (242 steps). `w0_kore_map_load` passes on
    the new sky list (`runs/w0_kore_map_load_1796495188.log`).
    **The hover-and-pick-up check cannot be run with today's tools (19:4x); not lane P's fault.** Headless, a ground
    item is never picked: the hover is empty and `pick_up`'s use key, aimed exactly at the item, hits what is behind
    it, for Kore's monocle and for the engine's own sword alike, on kr_w0 and in MM6's `d06.blv` (control:
    `output/kore/W/diag/ground_pick_mm6.yml`, log `runs/diag_pick_mm6_1796495483.log`: the hit is the face "Leave the
    Regnan Pirate Outpost" 383 away, the sword 263 away; `ground_items()` counts it). A windowed tour cannot show a
    summoned item: the tour freezes the world, so `evt.SummonItem` from a shot's command never lands
    (`output/kore/W/items_tour/01-layout.png`, `02-layout_left.png`: empty floor). Requests to lane E (orchestrator):
    the headless pick of ground items, or a scenario capture step, or a start from a save in a windowed run. Then
    `tests/w1_ground_items.yml` runs as written. Diagnostics: `output/kore/W/diag/ground_hover_diag.yml`,
    `ground_hover_engine.yml`.
    Seen on the way: lane O was reinstalling `kr_p1` at 19:27 (map in, bake still running), so for a few minutes
    `kr_p1.odm` refused to load ("lighting data was cooked for different geometry"): transient, lane O's own run.
  - **Wave 3 written (19:3x to 19:43; root rebuilt 19:43, `build_root_1943.log`, exit 0, 587 package files, 30 Lua
    files parse; `guide_stub.lua` passes with the wave-3 checks below):**
    - Nine actor scripts in `world/behaviors/`, bound by the build: `tiller.lua` (prow 70 degrees at 30 %),
      `heliostat.lua` (mirror dome 320 for 8 s in 13), `mycoid.lua` (death cloud), `regrow.lua` (asks every 4 s once
      rested 6 s; hydras 12400-12402 and now Culls 12470-12472), `old_mould.lua` (a carpet every 20 s, the feed every
      4 s, four Mycoids at 2/3, four Puffcaps at 1/3), `miller.lua` ("brake": shield suspended 20 s, speed 0.7),
      `seven_crowned.lua` (heads by fifths, a stump's 10 s clock, "regrow"/"sealed", speed 0.6 + 0.08 a head),
      `harvest_warden.lua` (the engine at the fight's start; two Tillers at 2/3 and 1/3), `the_sire.lua` (breath
      only told: chance 0, a 1.5 s glow every 12 s, then `castNext`).
    - Map halves `world/events/common/kore_lastleaf.lua` (new; loads after kore_data.lua; kore_scripts.lua now exports
      its helpers as `Kore.tools`): the Regard (`Kore.regardTick` on the deck clock: Lastleaf's Gold Fields and Fallow
      polygons from outdoor.yml, shade discs, 1,024 from the walls, every 25 to 40 s, /1.5 with one Heliostat within
      4,096 and /2 with two, 3 s warning ring and beam, 120 to 240 Light to the party (half beyond 256) and to monsters
      by their Light resistance (MM's four-halvings roll), MAW's `regard_damage_factor`, regard_first, event.regard_hit
      or pool.regard_dodged, hazard_kill; stops on 121061); `Kore.parkLanes` (a post's lane QBit: its Tillers
      immobile, not hostile, relation 0; on load again); `Kore.wakeTick` (placement `wakes` distances: the Sire 600,
      Old Share 2,000); `Kore.gleanerTick` (121062 every 5 s on Lastleaf); `Kore.oldShareTillers` (two of
      `ll.yard.parked` from built.json; else the map's hook); `Kore.regrowPass`, `mouldGrow`, `mouldHeal`, `hydraHead`,
      `hydraStump`, the damage hook 64240 (fire on the Seven-Crowned), `Kore.brazier(n)`, `Kore.valve(n, box)`,
      `Kore.flourBlast(box)`, `Kore.sporeSac(n)` (chain by `evt.DestroyDestructible`), `Kore.harvestTillers`,
      `Kore.threshStart([mover])`, `Kore.thresh(drums, belts)`, `Kore.millBrake(n[, mover])` (sweep restart on the
      deck clock); `Kore.lastleafTick` / `Kore.lastleafLoad` called from kore_common.lua's deck clock and arrival.
    - Data (`build_world.py` `lastleaf_data`): `KoreData.regrow`, `.swimmers` (rows with `S` in Fly), `.groups` and
      `.wakes` and `.lanes` from each map's built.json `group_details` (lane O's schema), `.regard`, `.resist_fire`,
      `.resist_body`; rows now carry `fly`; `BOSS_SITE_PREFIXES` + `carpet_spot_`, `bay_`, `starter_coil_`,
      `brazier_`, `spore_sac_`. `directives.yml` events 64235-64242 (systems CHANGES W3-1); monsters.yml culls'
      behaviour and the carpet tier's none (combat CHANGES "Production, wave 3").
    - Hand-offs: `MAP_CALLS` `kr_d08` (brake levers, spark lamps, the sweep's hurt waiting on W-6), `kr_d09`
      (braziers, valves, swim/dive plates), `kr_d10` (carpet spots, spore sacs), `kr_d12` (bays and coils, start
      lever, drum and belts), `kr_lastleaf` (Regard shade `regard_shade`, lanes, wakes, Old Share's Tillers: no events
      of lane O's needed); `world/handoff/kr_d08.yml`, `kr_d09.yml`, `kr_d10.yml`, `kr_d12.yml`, `kr_lastleaf.yml`
      regenerated by `build_world.py --names`.
    - Stub checks (`tests/guide_stub.lua`, now loading kore_lastleaf.lua): the Regard's countdown with a Heliostat, its
      circle, burn, immune Heliostat, a hydra's resisted roll, no circle on 121061 or in shade; a lane parked by its
      post once; the gleaners' bit both ways; regrowth's rest; the hydra's regrow 20 % then sealed by 160 fire, 10 %,
      then never; a brazier's coals (fire counted, 30 s, never the kill); a valve's swimmers; Old Mould's carpets and
      feed; the flour once and four times on monsters; two hangar Tillers, not the one with a broken coil.
    - **Game check `tests/w3_scripts.yml` PASSES** (19:47, binary `output/kore/bin/openyamm` 18:15 = lane E's batch 5
      `85e73723...`, root 19:43; log `output/kore/W/runs/w3_scripts_1796496252.log`; kr_w0's built.json sites from
      `maps/w0/built.py`, no map rebuild): a hydra at 925 of 1,850 regrew to 1,036 in 16 s; Old Mould grew a carpet in
      23 s, the carpets fed it 3,240 to 3,348, four Mycoids at 2/3 (their deaths' clouds ran); the Seven-Crowned's
      head fell at 70 %, regrew 20 % with no fire (4,860 of 5,400, regrown 1); the brazier's coals counted 196 fire and
      sealed the next stump (no second regrowth); the Harvest Warden started the engine and woke two of three bay
      Tillers at 2/3; the Miller's lever stalled the sweep, refused again while resetting, turned again after 20 s; a
      Tiller, a Heliostat (its ward up) and the Sire ran their scripts; 0 errors in the log.
    - **Regression on the same batch (`runs/batch_w1_1796496252.txt`): pass** `w2_scripts`, `w1_scripts`,
      `w0_scripts`, `w0_cradle`. `route_slice1` stopped at Firstleaf's load (step 66: "lighting data was cooked for
      different geometry"): lane O's Firstleaf round 2 `build.py --maps firstleaf` installed the map at 19:29 and was
      still baking; rerun after it (In flight). Checks 19:5x: `hesper_hive/build.py --check` 0 differ; `derive.py` no
      refusal; `build.py --check` 6 differ, all decoration files (two new rows from another lane's fragments since the
      19:43 build; the next build takes them in).
    - **Root rebuilt 19:49** (`build_root_1949.log`, exit 0, 731 rows, 587 package files; `build.py --check` 0 after)
      once lane O's Firstleaf round 2 had its bake (19:47; built.json 19:48: still the west, no `destructibles`, no
      east sites). route_slice1 and route_slice2 (with its new D06 and D03 legs) running.
    - **Routes pass (19:5x, binary 18:15, root 19:49):** `route_slice1` (`runs/route_slice1_1796496569.log`) and
      `route_slice2` with its new legs (`runs/route_slice2_1796496569.log`): D05 as before; **D06** (lane D's r1): the
      Spring Warden in the crown at 70 %, two Senior Arborists down two of the four real cables, her death sets 121010
      and 121052; **D03** (lane D's r1): the Winter Warden at 70 % docked at real coupling 1, its death sets 121005 and
      121051; `Kore.gate("season_lock")` answers open; out by D03's door (event 23) to the Rind. Firstleaf's east leg
      waits for lane O (round 2 is still the west).
    - **Lane C's items (orchestrator, 19:5x):** (a) the banks' Decant: `Kore.bankDecant` now says "decant" to each bank
      that decants and `bank.lua` plays lane C's `decant` clip (2.5 s). (b) Found with it: `perform`'s fallback must be
      standing, walking, attack_melee, attack_ranged, hit or fidget; `bank.lua` (new) and `unicorn.lua` (since stint 5)
      said "attack", so the Unicorn's script stopped at its first cure ("unknown fallback animation"; `w2_scripts`
      passed regardless): now fidget and attack_ranged; `w1_scripts`, `w2_scripts` pass with 0 stopped scripts
      (`runs/w1_scripts_1796496831.log`, `runs/w2_scripts_1796496831.log`; root 19:53). Every log of this stint's runs
      greps 0 "stopped:". (c) The Archivist's sockets serve its own attacks; no script of mine needs them. (d) **The
      Hatch Warden's attack timing: not changed, needs a decision** (Requests): the engine reads one timing file,
      the engine's `rendering/sprite_attack_timing.yml` (keys `contact_frame`, `sound_delay` only; no action length),
      and `resolveActorAttackTiming` (`game/gameplay/GameplayActorAiTypes.h`) takes a sprite's contact frame before the
      clip's impact unless the world's actor manifest says `attack_timing: clip`, which is one switch for all of
      `worlds/kore/models/actors.yml` (MM9's way).
    - **Note for the orchestrator:** a map lane's `build.py --maps` installs the map before its bake (the bake reads
      the map from the root), so between the two the map does not load for anyone (kr_p1 19:27 to 19:3x, Firstleaf
      19:29 to 19:5x). Fix if wanted: bake from a staging copy and install map and bake together (my build.py); say so.

- **Stint 7 (from 18:4x).**
  - **The root's HUD fault (lane E's report, orchestrator's first item): cause found and fixed, root rebuilt 18:49**
    (`output/kore/W/build_root_1855.log`, exit 0; `build.py --check` exit 0 after). **Cause:** PhysFS lists a folder
    only when `lstat` calls it a directory (`build-kore/_deps_src/physfs-src/src/physfs.c` `PHYSFS_enumerate`, the
    `statbuf.filetype != PHYSFS_FILETYPE_DIRECTORY` test, with `DIR_stat` calling `__PHYSFS_platformStat(..., 0)`, an
    lstat). The root's `engine/*` (and `languages`, `campaigns`, `_legacy`, every other world) were symbolic links, so
    `PHYSFS_enumerateFiles("engine/icons_x2")` returned nothing: files read by name loaded, every asset found by
    listing a folder did not (`Engine::findCookedOrImageAssetPath` lists `Data/icons`: the cooked HUD textures
    `obsidian_*`, the menus' `loadprog`, "MenuScreenBase could not resolve texture: loadprog" x15 a run). The PNG
    icons that did load are found another way. **Fix** (`build.py` `mirror`, `ensure_root`): every folder of the root
    is a real folder and every file a hard link of its assets_dev file, renewed when assets_dev replaced it (inode
    differs), what assets_dev lost removed; a folder still a link is built aside in `output/kore/.root_swap/` and
    swapped in (the link renamed away, the folder renamed in). Kore's own engine files (`icon_packages.txt`, MAW's
    `ruleset.yml`, `balance.yml`, `item_bases.yml`, the terrain `library.yml`, lane T's cooked layers) stay its own.
    Guard kept: nothing is written through a linked folder (`refuse_through_link`), and every writer replaces a file
    by a temporary file and a rename, never writing into a shared inode; `install_map` now hashes the engine's map
    tables in the root too (a rename there would not show in assets_dev). Checked: 0 symbolic links in the root;
    90,265 files share their inode with assets_dev, 3 differ (Kore's rows). **Note for every lane:** the root now
    follows assets_dev only when `build.py` runs (a file another session replaced in assets_dev keeps its old copy
    in the root until the next build); and a tool that writes in place into the root's engine or another world would
    change assets_dev through the hard link (as it did through the old links): write into `worlds/kore` only, by rename.
    Proof: before (current root, 18:46) `output/kore/W/hudfix/before/01-hud.png` (no top bar, no party bar),
    `02-box.png` (a choice box with no panel skin or title plate), `03-chart.png`; **after (18:51): the top bar, the
    party portrait frame, the panel skin and title plates all draw** (`output/kore/W/hudfix/after/01-hud.png`,
    `02-box.png`, `03-chart.png`; 0 "could not resolve texture" lines, 15 before; logs `before/game.log`,
    `after/game.log`). Side by side: `output/kore/W/hudfix/hudfix_sheet.png`. Tour `tour_after.yml`, binary
    `output/kore/bin/openyamm` 18:37. DONE.
  - **Lane O's weather rows (orchestrator, 18:5x), done; root rebuilt 19:05** (`build_root_1905.log`, exit 0):
    the engine reads a bolster row's Rain cell as "allowed unless `-`" and its Snow cell as "only with `x`"
    (`game/tables/MergedBaseTables.cpp` lines 2141-2142, used by `GameDataLoader::applyMergedContinentSettingsToSelectedMap`).
    So Firstleaf's empty Rain cell already allowed its after-ending `then: {rain: 25}`; Lastleaf's after-ending
    `always: snow` could never play. Now `build_world.py` `build_maps` gives each deck explicit flags from
    `baseline/world/outdoor.yml` (yes where a weather stage, before or after the ending, has the kind, else no) and
    `shared/planet_build.py` `flag_cell` writes `x`, `-`, or empty when a row says nothing (Hesper: `hesper_hive/build.py
    --check` 0 differ). Rows: 9302 Firstleaf Rain `x` Snow `-`; 9303 Lastleaf Rain `-` Snow `x`; the Rind unchanged.
    **No before-ending rain:** already none (the decks' `weather` loses its `rain` key in `build_sky_weather`, and an
    `always` entry rolls no rain); the root's `weather.yml` decks: petals / leaves until 121060, then `{rain: 25}` /
    `{always: snow, peak: 0.3}`. **Lane O's built.json format:** `build_world.py` reads `groups` as one number per
    placement id (every map's built.json has that form now) and needs nothing from `ambushes` or `group_details`;
    `build.py --check` passes on today's files. Not proven in a game (a 25 % day roll; Lastleaf is not installed yet).
  - **Batch 5, `evt.VoiceQueueBusy()` taken up (19:1x):** `../shared/web_guide.lua` `Guide:queueBusy()` asks the
    queue (a line plays or waits, or was asked for earlier in the event) and keeps the planet's clock second it last
    did in `busy_until`; `react` refuses while it is busy or within `free_seconds` after; `clockTick` asks it every
    second. `Guide:estimateBusy` (the old estimate in `say` and `speak`) runs only in a game without the call
    (Hesper's library copy on older binaries, the stub tests): feature-tested by `evt.VoiceQueueBusy == nil`, because
    the same file is Hesper's `world_common.lua` in assets_dev. `kore/tests/guide_stub.lua` passes with six new
    checks (busy refuses and keeps its second; free_seconds after it; no estimate with the queue; free again after the
    tick; the tick keeps the busy second); Hesper's `tests/directives_stub.lua` prints its same 12 stale failures;
    Hesper's copy reinstalled by `hesper_hive/build.py` (log `output/kore/W/hesper_build_1910.log`; its `--check` showed
    0 differ before, so no other edit was overwritten; now 0 differ, copy equal to the source).
  - **Batch 5, chest `refill: false` (19:1x):** data: `baseline/combat/placement.yml` `kr_rind.canisters.no_refill:
    [2, 4, 6, 8]` (the seed canisters; `build_world.py` refuses a list unlike the canisters that hold a seed) and
    `kr_firstleaf.canisters.seed_canister.refill: false`; both in `world/handoff/kr_rind.yml` and `kr_firstleaf.yml`
    `canisters`. The chests are lanes D's and O's (`objects.yml`): request below. A seed canister keeps all it held
    (its random loot and gold too). Proof on my test room: `maps/w0/gen.py` two canisters (event 8 `chest:keep`,
    `refill: false`, an Ironwood nut; event 9 `chest:loot`, a Skyseed), installed by `build.py --maps w0` 19:15
    (`output/kore/W/w0_build_2.log`); scenario `tests/w2_canister_refill.yml` (validated) in a batch with the
    regression set on the new root. **Passes (19:2x, `runs/w2_canister_refill_1796493529.log`):** "looted: nut 1, skyseed
    1"; after a save, a load and a refill (the map's variable reset) "nut 1 (kept empty), skyseed 2 (refilled)". The
    first refill run with a real canister (lane E's "not run"). **Regression on the new root layout and the library
    change, all pass** (binary 18:37, root 19:15; `runs/batch_w1_1796493529.txt`): `w0_kore_map_load` (0 "could not
    resolve texture"), `w1_ambush_lines`, `w2_scripts`, `w0_cradle`, `w0_handcar`, `w0_scripts`, `route_slice1`.
  - **Lane C's hooks (orchestrator, 19:1x):** in the package's `models/actors.yml` as lane C wrote them: the Bloomstag's
    `script_clips: {charge_strike: RunAttack}` (the `charge` modifier's clip), the Sower's `sockets: {bowl:
    Socket_Bowl}` with `attack_ranged: {impact: 0.6, release: bowl}`, the Mister's `impact: 0.292, release: muzzle`.
    No script of mine names the Hatch Warden's mast (`hatch_warden.lua` suspends its shield only), so the satchel
    taking it is fine. Waiting: C-20's `decant: Decant` (then `bank.lua` plays it on each decant) and C-10's Archivist
    sockets (then the thaw's effect starts from them).
  - **Batch 5, W-9: the decks' structures, data ready (19:3x).** Lane E's engine side (parts 1-2) is published; Studio's
    `destructible:` word (part 3) and the bake (part 4) are not, so no deck can be built with them by Studio yet.
    `build_world.py` `DECK_STRUCTURES` and `deck_destructibles` write a `destructibles` section into
    `world/handoff/kr_firstleaf.yml` (5 kinds, 38) and `kr_lastleaf.yml` (6 kinds, 23): per kind its count, hit
    points (checked against its stand-in tier), the row it retires (12570-12580), and part 3's words: `title` (the
    row's name), `description` (new right-click texts, one line each), `material` (stone/wood/glass/metal), `thin`
    (panes and the brass fence), `on_destroyed` with the calls it makes (lane O's `hook:fl_ice`/`fl_pane` bodies move
    there: `Kore.brokeIn` + `Kore.ambush` once, `Kore.broke()`; the faces' hide becomes the engine's). The retiring
    itself: once no built.json places a stand-in row, lane W removes its tier from `monsters.yml` and
    `maw_balance.yml` (derive.py's K-15 checks then need the structures' `built: structure` entries to drop their row:
    to do with the retirement). New Lua for it: `Kore.fuelCellBlast(x, y)` (`kore_scripts.lua`: 150 to 300 Fire within
    512 to the party and every living actor; Old Share told "fuel_cell"). Hand-offs written by `build_world.py
    --names` 19:3x.
  - **Wave 2: `tests/route_slice2.yml` started, its D05 leg PASSES** (19:4x, `runs/route_slice2_1796493859.log`, binary
    18:37, root with lane D's D05 r1 of 18:57): slice 1's end as QBits; posed into D05 (Firstleaf's door to the Apiary
    is not in its built.json yet); the honey tap by its real event 37 (gives once a day; the same member refused);
    the Comb Queen at her real site (13,996, 25) set to 60 %: her script opens the six real brood cells, 12 new Brood
    Pollinators; her death is the Hive (121008); out by the Apiary's door (event 31: the `exit` preset's entrance
    window, OK) to Firstleaf. Legs to come: Firstleaf's east (lane O's round 2 built.json: Cradles and halts 3 to 7,
    type bed 2, the Season Lock and its `entrance:d05`/`d06`/`d03` arrivals), D06 (Spring 121010), D03 (Winter 121005),
    then the Season Lock opening on 121052.
  - **Wave 3 data ahead (19:5x), root rebuilt 19:55** (`build_root_1955.log`, exit 0; it also took in lane T's newest
    textures and `kr_ring_aurora`, 573 package files): `world/behaviors/old_share.lua` (bound to 12059: armoured front
    60 degrees at 15 % by `self:setArmoredFront`; "fuel_cell" drops the prow 3 s; at half health event 64234
    `old_share_tillers`, new in `directives.yml` `events`, whose map half calls the map's `hook:old_share_tillers`; a
    load while stalled raises the prow; E-3's `onChargeEnd` not used until published); `Kore.fuelCellBlast`;
    `MAP_CALLS` `kr_lastleaf` (the Tillers' hook, the fuel cell, dew basin 5) in `world/handoff/kr_lastleaf.yml`.
    Not written yet: the other nine wave 3 scripts (`seven_crowned`, `miller`, `old_mould`, `harvest_warden`,
    `the_sire`, `tiller`, `heliostat`, `mycoid`, `regrow`), the Regard's loop, tiller lanes and sensor posts, the swim,
    dive and valve lines, D08/D09/D10/D12 calls.
  - **derive.py's first sweep (19:5x):** lane O's moved Terrace halt (`outdoor.yml`) left `fl.lawns.first_sweep` at
    [40.5, 64] off every design drop point ("a sweep arrives at a rail drop point"): now at [38.2, 63.2], the nearest
    (`placement.yml`; derive.py's refusal now names the nearest point). The real drop the build takes from Firstleaf's
    built.json rail moved with it on the same leg: (-23040, 13312, 1120) to (-23040, 13722, 1094). `derive.py` passes.
    **All pass on root 19:55** (binary 18:37; `runs/batch_w1_1796494185.txt`): `route_slice1` (with the moved first
    sweep drop), `route_slice2`, `w2_scripts`, `w1_seeds`. `build.py --check` and `hesper_hive/build.py --check` exit 0;
    `derive.py` passes; `guide_stub.lua` passes; 0 symbolic links in the root.
  - **Close of stint 7 (20:1x): stopped at a clean point; nothing of mine runs or waits for a slot.**
- **Stint 6 (from 17:53).**
  - **Close of stint 6 (18:3x): every lane W scenario passes.** On lane E's 18:37 binary (`runs/batch_w1_1796492272.txt`):
    `w1_mister_fight_out` (outdoor mend: lane E's `evt.SetMapActorHp` outdoors works; stand-in retired),
    `route_slice1`, `w2_scripts`, `w1_ambush_lines`. On the 17:55 binary, root 18:21 (`runs/batch_w1_1796492203.txt`):
    `w0_scripts`, `w1_scripts`, `w1_seeds`, `route_slice1_tb`, `w0_cradle`, `w0_handcar`, `w0_home`, `w1_mister_fight`,
    `w0_kore_map_load` (the root loads with the completion block).
  - **18:5x: route_slice1 passes with the real thresholds** (`runs/route_slice1_1796492050.log`): the Archivist hit once
    to 1,450 of 2,350, the shelf wall 3 moves (closed before), then 33 % and its death. **`w2_scripts.yml` passes**
    (`runs/w2_scripts_1796492189.log`, binary 17:55, root 18:21): the Winter Warden at 75 % walks to coupling 1, docks
    (dock clock 20-25) and its shield is whole again; at 50 % it docks again and the coupling broken under it leaves it
    with no shield; its death is Winter (121005); the Comb Queen at 2/3 opens three cells (6 Brood, 1 Soldier), Hive
    (121008); the Spring Warden at 75 % brings two Senior Arborists down, Spring (121010); a Unicorn mends a Bloomstag
    235 to 263 of 470 (6 %); on kr_p1 the Islandback, woken, is calm after 64 s with the party 12,000 away. Found on the
    way: `damage_actor` `all: true` repeats until death (threshold tests now hit `actor_index` once); a monster bit set
    by `evt.SetMonsterBit` lands after the event (checks in a later step). Regression batch of the older lane W
    scenarios on this binary and root running (18:5x).
  - **route_slice1 PASSES end to end (18:4x, `runs/route_slice1_1796491638.log`, binary 17:55 with M-2, root 18:21):**
    the MM6 ending save, the chart (Kore's disc, Travel) to the Rind's Dock, Look Down, the Hail at the dish, D02 (the
    manifest read, D02-3 bursts, the ship, then burst_after, next_interrupted and the rest of next; the Archivist's
    bank thaws two Glass Widows 12342 in the stack; 121032), D01 (drop, both turrets, 121031), Firstleaf (121003 and
    beacon 121054 on arrival, the canister's Ironwood nut and Quickpod, First Planting 121006 in Cradle 1, the first
    sweep's seven bodies at its rail drop), D04 (the Pale Lady hid in orchid bank 3, thrown out when it broke, 121007),
    home from the Terrace's beacon lamp to New Sorpigal. Found after: `damage_actor` with `all: true` hits again until
    the actor dies, so the Archivist's 66 % step killed it at once (the shelves still moved on the way down): now single
    hits on actor 0 with its health checked between; rerun with `w2_scripts` (same fix) queued 18:4x.
  - **Lane T's request (orchestrator, 18:2x), done: root rebuilt 18:21** (`build_root_1821.log`, exit 0): lane T's
    runtime tree (409 files, the Sunworks set, `kr_radrawr`/`kr_radrred`/`kr_ghdado` v2, the glass opacities) byte-equal
    in the root; the sky's `kr_rind_stars`, `kr_ring_aurora`, `kr_night_ice`, `kr_moon_skylight` present and equal to
    `art/sky/work/cooked/`; `world/world.yml`: `kr_d13.blv`, `kr_d14.blv: kr_load_sunworks` and the `completion` block
    from `art/ui/certificate/completion_block.yml` (QBit 121060, art `krwinbg`, Hesper's layout); `krwinbg.png` and
    `kr_load_sunworks.png` in the package's `icons_x2`.
  - **18:2x, wave 2 Lua** (root of 18:21; stub passes): `Kore.hazard(key, boxes)` (D03's coolant 15 Water and Cold room
    12 Water every 2 s, by the map's 2 s timer with floor rectangles, an optional top height; numbers from
    environment.yml into `KoreData.hazards` by `build_world.py` `hazard_data`) and `Kore.smoker(n, groups)` with
    `Kore.smokeTick` on the deck clock (D05: groups calm 30 s, a smoker again after 120 s), both in `kore_things.lua`;
    the calls in the hand-offs of D03 and D05 (`MAP_CALLS`). Stub checks both.
  - **18:00, root rebuilt** (`output/kore/W/build_root_1800.log`, exit 0, 562 package files; `guide_stub.lua` passes):
    - The manifest's `next` when D02-3 was fought before the console (the party broke the scratched panel first):
      `Kore.complete` now says it at once, whole (`kore_common.lua`; before, no later "after" ever brought it).
      Stub checks it.
    - Sweeps on a deck with a first sweep wait for it: none before it, the next after its group (198) is dead and
      the sweeps' 8 game minutes (`kore_things.lua` `Kore.sweepTick`; Firstleaf's real rail points made the stub's
      "no sweep while beyond reach" fail: a regular sweep came first). Stub checks the first and a later pruning
      sweep at a rail point.
    - **The first sweep's real drop** (`build_world.py` `first_sweep`, `deck_ground`, `rail_legs`): the rail point
      nearest the design cell (40.5, 64) on built.json's `rail.legs` (the Terrace's halt is off the loop since lane
      O's round 1e): (-23040, 13312), z 1120 from `maps/firstleaf/heights.json` (it was the two halts' middle at z
      2176, 1,056 above the lawn); the herd's point z 1120. Firstleaf's 21 sweep drop points now come from the rail's
      legs (quarter, half, three-quarter points, 6 cells clear of sites), each on the ground. No placeholder left.
  - **18:08, root rebuilt** (`build_root_1808.log`): **`lock` and `lastleaf` complete on their decks' first load**
    (`kore_common.lua` `arrivalDirective`, before `showBeacons`: Through the Lock's bit 121054 lights the Terrace's
    beacon lamp). Nothing called them before (`when: {called: terrace}` had no caller; lane O's events do not either).
    Stub checks it.
  - **`w1_ambush_lines.yml` passes with its burst half** (`runs/w1_ambush_lines_1796490532.log`, binary 17:30, root
    18:08): F-1 springs on the party's step into the fogged glasshouse (Firstleaf's west clock), the Lantern holds
    `voice.burst_after` while the mantises live and says it once after (kill hook), the drop's line not again.
  - **`route_slice1.yml` extended** (94 steps): the Hail now by walking to the dish (lane D's poll; the stand-in is
    gone), D02 (the manifest with D02-3's interruption, the Archivist's thaw and shelves, 121032), D01, Firstleaf (Lock
    and beacon on arrival, the seed canister, First Planting in Cradle 1, the first sweep near the herd), D04 (the Pale
    Lady thrown out of her bank, 121007), home from the Terrace's beacon lamp. Runs: the dish walk stopped 1,802 from
    the dish (walk target moved to (-13200, 0)); the manifest leg passes once the wait after D02-3 is 60 s (the queue of
    text lines runs ~30 s behind: diagnostic `output/kore/W/diag/d02_manifest_diag.yml`, the interrupted line 9 s after
    burst_after, then the rest); **now failing at the Archivist's thaw** (no stock after 28 s in the stack,
    `runs/route_slice1_1796490833.log`): diagnosing with `output/kore/W/diag/d02_archivist_diag.yml`.
  - `tests/w2_scripts.yml` written and validated (the Winter Warden's dock and undock, the brood, the cables, the
    herd's cure on kr_w0; the Islandback on kr_p1); `maps/w0/built.py` `BOSS_POINTS` (two couplings, three brood cells,
    three cable anchors; `built.json` rewritten by hand, no map rebuild); the root needs a rebuild before its run.

- **Stint 5 (from 17:15).**
  - **Close of stint 5 (17:51): every lane W scenario passes on binary 17:30, root of 17:50** (batch
    `runs/batch_w1_1796489305.txt`, then `runs/w1_scripts_1796489450.log`): `w0_scripts`, `w1_scripts`,
    `w1_mister_fight`, `w1_ambush_lines`, `w0_cradle`, `route_slice1`; earlier on the same binary `w0_kore_map_load`,
    `w0_handcar`, `w0_home`. Expected failure: `w1_mister_fight_out` (lane E's outdoor `evt.SetMapActorHp`). Two
    fixes on the way: `bank.lua` asks every 5 s and the map's 40 s of deck clock is the one pacer (two 40 s clocks
    raced and lost a period round a save and load); `w1_scripts.yml` kills its turret before the bank's part (as a
    Gardener it shot the stock young). Nothing of mine is running or queued; no heavy slot held.
  - **Wave 2 written (17:40 to 17:48; root rebuilt 17:48, `build.py --check` 0 differ, 19 Lua files parse,
    `derive.py` passes, `guide_stub.lua` passes with every check below):**
    - Five actor scripts (`world/behaviors/`, bound by the build): `winter_warden.lua` (75/50/25 %: asks
      `winter_dock`; "dock": the dock clip 5 s, then `restoreShield`; "undock": stunned 4 s, no shield),
      `comb_queen.lua` (2/3 and 1/3: `comb_brood`), `spring_warden.lua` (every 30 s the petal vortex: ward 640 for
      12 s with Blades, dome colour 255/184/214; 75/50/25 %: `spring_cables`), `unicorn.lua` (every 8 s `herd_cure`;
      "cast": the Cast clip), `islandback.lua` (leash 4,096; the party beyond the Lilymere's 6,080 a minute:
      `islandback_calm`). Events 64228-64233 in `directives.yml` `events`.
    - Map halves (`kore_scripts.lua`): `Kore.winterDock` (evt.MoveActorTo to the nearest standing `coupling_<n>`,
      arrival `winter_docked`), `Kore.winterDocked`, `Kore.winterCouplingBroken(n)` (map variables
      `kr_winter_coupling`, `kr_winter_until`), `Kore.combBrood` (each standing `brood_cell_<n>`: two Brood
      Pollinators 12223, a Soldier 12222 every two cells), `Kore.springCables` (two Senior Arborists 12021, each on its
      own standing `cable_anchor_<n>`), `Kore.islandbackWake`/`Calm` (Hostile bit). `BOSS_SITE_PREFIXES` gains
      `coupling_`, `brood_cell_`, `cable_anchor_`. `kore_things.lua`: `Kore.herdCure` (the herd faction, the
      Mister's helpers made general; herd rows now in `KoreData.rows`), `Kore.gate(key, eventId)` (directives.yml new
      `gates`: `season_lock` opens on 121052 with the ship's `season_lock` line, `tall_drawer` "Sealed.",
      `sealed_exterior` "Sealed from inside."; the Sun Rail's counting answer is wave 4's), the honey tap in
      `Kore.drink` (active member, daily at each tap, player bits 13091-13095; taps 1 D05, 2-4 the Apiary spires, 5
      the Byre).
    - Directives: `banks_first`/`banks_last` complete themselves (`Kore.banksShut` in the kill hook;
      `KoreData.banks.decks`: Firstleaf's ten shut bits 121151-121160, Lastleaf's twelve 121161-121172; the build
      refuses other counts). `winter`, `hive`, `spring`, `white_hart` complete by kill (no wiring).
    - Hand-offs: `MAP_CALLS` for `kr_d03` (couplings, icicles, ambushes), `kr_d05` (brood cells, honey tap 1),
      `kr_d06` (cable anchors, sap taps 2 and 3) and the rest of Firstleaf (the Season Lock's `Kore.gate`, honey taps
      2-4, the Islandback's canister, the Aviary's sealed door); `world/handoff/kr_d03.yml`, `kr_d05.yml`,
      `kr_d06.yml`, `kr_firstleaf.yml` regenerated.
    - Not written yet in wave 2: Cradles and halts 3 to 7 and type bed 2 need no new Lua (they come from Firstleaf's
      built.json sites); herb pickups (where and how they are placed: not settled); the structures' retiring rows
      wait for W-9; `route_spring.yml` waits for the maps; no game scenario of the five scripts yet (next: a
      `w2_scripts.yml` on `kr_w0` with `coupling_`, `brood_cell_` and `cable_anchor_` sites added to `maps/w0/built.py`).
  - **Lane E's 17:30 items taken up (orchestrator's note), root rebuilt 17:39; binary `output/kore/bin/openyamm` 17:30
    from here on:** **S-10** `world/world.yml` `deathPoints: [{area: 9303, map: kr_lastleaf.odm, position: [-29952,
    -1280, 1024], yaw: 0}]` (`build_world.py` `check_death_points` refuses a point unlike maps.yml `continent.death3`).
    **Shields (10.18)** `baseline/combat/monsters.yml` `shield_rules` = Hesper's (`exposed_energy_multiplier: 1.0`,
    `party.hardened_exposed_multiplier: 1.0`; the engine's defaults with no rules are 1.5 and 1.25, so Kore's shields
    differed with Hesper unmounted), written into `shields.yml`; the build refuses rules unlike Hesper's installed
    file. **S-8** `data_tables/reagent_settings.txt` (the four herbs 13021-13024 brew 222, 223, 224, 221) and its
    `tableContributions` row. **E-5** `build.py`'s guard removed; `build_world.py` writes `effects/projectiles.yml` in
    the package from `source/effect_bindings.yml` when it has bindings (none yet). **E-1** `missile_spawn` out of
    `PENDING_MODIFIERS`: six Sower rows carry it (decks: works; dungeons D04, D05, D06: the shot lands and no pod
    comes, the old stand-in, until lane E's indoor fix). **S-4** titles and pictures (cradles.md 3.5, parsed by
    `build_world.py` `box_headings`; `KoreData.cradles.boxes`, each kind's `box` picture `kr_box_fruit_<kind>`, all
    eleven in `art/ui/install/icons_x2`): `kore_cradles.lua` planting `Cradle`, eating `{tree} tree` with its fruit,
    type bed `Type bed`, handcar the halt's name; the no-seed, no-type-seed and blank-plate messages are the same box
    with no buttons; the gate box from the library (`../shared/web_guide.lua` passes `{Title, Picture}` only where the
    planet's `home` has a title: Hesper's box unchanged; Hesper's copy reinstalled by `hesper_hive/build.py`, `--check`
    0 differ, copy equal to the source). `derive.py` passes; `guide_stub.lua` checks the gate's heading. Peaceful
    summons, `evt.KillMapActor` outdoors and the `lua_event` fix need no change of mine. Mount switch (17:3x):
    `build/` (12-04), `build-hesper/` (11-30), `build-xeen/` (12-01) all 0: the package stays in `output/kore/root`.
    **Runs on the 17:30 binary, root of 17:39 (batch `runs/batch_w1_1796488791.txt`):** pass `w0_kore_map_load`,
    `w0_cradle`, `w0_handcar`, `w0_home` (the boxes with their headings, the reagent and shield tables load);
    `w1_mister_fight_out` fails as expected: the Mister flies in (2,263 apart, then 496) and cannot mend outdoors
    (lane E's item). Earlier on this binary: `w1_ambush_lines` passes (`runs/w1_ambush_lines_1796488363.log`: the ship
    once at 49.5 s as the drop opens, drop_after once after the deaths), `w1_mister_fight` passes
    (`runs/w1_mister_fight_1796488310.log`, indoors 70 to 102, four mends in 20 s), `route_slice1` passes
    (`runs/route_slice1_1796488155.log`, 17:2x binary 14:04 with the automatic after).
  - **Lane T's wave 3 delivery (orchestrator's note), in the root at the 17:24 rebuild** (`build_root_1724.log`,
    `build.py --check` 0 differ): `world/world.yml` `mapLoadingScreens` `kr_lastleaf.odm: kr_load_lastleaf`,
    `kr_d08.blv`, `kr_d11.blv`, `kr_d12.blv: kr_load_granary`, `kr_d10.blv: kr_load_rot`, and `kr_load_lastleaf` in
    `loadingScreens` (the three pictures are in `art/ui/install/icons_x2`); byte-equal in the root: `liquids/liquids.yml`
    (sap settled), `terrain_materials/world.yml` (Lastleaf's furrow and compost), `kr_leaves` `size: [3.8, 6.0]` in
    `rendering/weather/weather.yml`, the texture tree with `kr_ghalga` (textures_x4, surface_materials_x4). Noted: a
    screenshot tour freezes the world update, so a QBit's weather release shows in a tour only after `reload map`.
  - **D13 and D14 after 121060 (orchestrator's ruling), done, root rebuilt 17:18:** `world/source/maps.yml` rows take
    `held.forever: true` (the Rind, D03, D14 Midsummer: never released, K-2) or an explicit `until_qbit` (D13 the Sun
    Rail: `until_qbit: 121060, then: {}`, released with the decks); the header says the rule. `build_world.py`
    `build_sky_weather` now reads `forever` instead of the `kr_rind` theme's name, and refuses a row with both. In the
    root's `rendering/weather/weather.yml`: `kr_d14.blv: {hold_time: '00:00'}` (no release), `kr_d13.blv` `until_qbit:
    121060, then: {}`, the Rind and D03 as before.
  - **The Mister's reach (orchestrator's ruling), written; run queued 17:2x:** `kore_things.lua` `Kore.healPass`: the
    mend stays the most damaged Gardener within 1,024 (6 %); a Mister with none wounded there flies to the nearest
    wounded Gardener within its missile reach 5,120 (`evt.MoveActorTo` to 512 short of it, which overrides its
    target; run) and mends on arrival (`Kore.misterArrived`, event 64227 `mister_arrived` in `directives.yml`
    `events`); one mend a Mister in 5 s (a runtime table). `guide_stub.lua` checks the near mend, the flight, the
    standoff point, the arrival mend, the 5 s, no flight past 5,120 and none with nobody wounded: passes. Scenario
    `tests/w1_mister_fight.yml` (validated): a Mister and a wounded Pruner fight an immortal party freely, nothing held,
    indoors on kr_w0 and outdoors on kr_p1's lawn (trace lines `W1 mister trace` every 4 s); queued with `w0_scripts`
    through `output/kore/W/batch_w1.sh w1_mister_fight w0_scripts`. Logged: `baseline/combat/abilities.md` section 5,
    `baseline/combat/CHANGES.md` wave 1, `baseline/systems/CHANGES.md` W1-2. No clip changes (it flies with its
    walking clip), so nothing for lane C.
    **First run 17:2x** (`output/kore/W/runs/batch_w1_1796487724.txt`): `w0_scripts` passes (the held mend);
    `w1_mister_fight` indoors passes in a free fight, the Pruner 70 to 86 of 140 in 20 s (two mends; apart 1,654 to
    1,278, log `runs/w1_mister_fight_1796487724.log`), then failed at my `load_map` (`pos` must be a string). Fixed, and
    the arrival's mend now counts for the pass that sent it (it blocked the next pass, so a flying Mister mended every
    10 s, not 5); stub updated and passing; rerun queued 17:25.
    **Indoors passes (17:27, `runs/w1_mister_fight_1796487913.log`):** in a free fight the Pruner 70 to 102 of 140 in
    20 s, four mends, one every 5 s (apart 1,654, 1,443, then 995, 831 as the Mister closes). **Outdoors: no mend can
    happen today.** `evt.SetMapActorHp` is indoor only: `OutdoorWorldRuntime` has no `setMapActorHp` override and the
    scene context's default returns false (`game/events/ISceneEventContext.h` line 249), so on kr_p1 the Pruner's health
    never dropped and the outdoor half passed for the wrong reason. Hesper's forge heal is in a dungeon, so it never
    showed. Request to lane E below. Now: `mend` returns false and draws no beam where the set fails (stub checks it);
    the outdoor half is its own scenario `tests/w1_mister_fight_out.yml` (wounds the Pruner with `damage_actor`, tag
    `waits_e`), expected to fail at its last step until lane E's item; `w1_mister_fight.yml` is indoors only. Root
    rebuilt 17:31.
  - **Ambushes say "after" by themselves (17:29):** `build_world.py` `ambush_groups` gives each ambush its map key and
    group numbers (placement.yml groups with `ambush:`, numbered by the map's built.json `groups`):
    `KoreData.ambushes[id].map`, `.groups` (the Rind's R-1 61-66, R-2 67-72; D01-1 60; Firstleaf's F-1 and F-3 empty
    until its built.json). `kore_common.lua` `Kore.ambushesCleared()` in the kill hook: each sprung ambush of this map
    whose groups are all dead (a hidden body counts alive) says its "after"; `Kore.ambush(id, "after")` is handled once
    an opening (saved global `kr_ambush_open_<id>`: 1 sprung, 2 after handled), so a map event's own after call (lane
    D's) and the hook never both speak, and a reaction's chance is rolled once. Firstleaf's events call only
    "sprung": its after lines (the first burst's teaching line) now come with no wiring. Stub checks it.
    `route_slice1` passes with it (17:2x, `runs/route_slice1_1796488155.log`).
  - **`tests/w1_ambush_lines.yml`** (D01-1: no line before; the ship's line once as the drop opens and the Lantern
    silent while the Pruners live; after they die the first drop's teaching line once, the after handled): the first
    run stepped on the plate while the arrival's four lines were still playing (the fourth began at 25.6 s), so the
    ship's line was still queued: now waits 45 s first. The burst half (F-1, `voice.burst_after`) joins when Firstleaf
    is installed.

- **Batch of 17:03 (binary `output/kore/bin/openyamm` 14:04, root `output/kore/root` of 16:37; results
  `output/kore/W/runs/batch_w1_1796482980.txt`, logs `output/kore/W/runs/<name>_1796482980.log`):**
  **passed:** `w0_scripts` (the Mister mends the Pruner 70 to 86 in 11 s, 300 apart; the Snap Pod gone after 45 s),
  `w1_scripts` (a turret's shield down to an icicle; the Thawed loses its tenth; its death sets 121021 and teaches
  Implants; the bank decants two young, keeps its budget through a save and a load, stops at twelve, its death sets
  121151; the Pale Lady stays visible with no bank), `w0_cradle` (with the S-2 pin set on the ripe tree and gone with
  the last fruit), `w0_handcar` (with S-3's eight rows). **Failed, fixed in the tests, rerun queued 17:1x:**
  `w1_seeds` (my assert: a seed drop restarts the kill count, so the count is 0 after the first seed, not 1),
  `route_slice1` (the walk ended 4,400 from the Skylight's middle, outside the poll's 4,352: now walks to (0, -3,200)),
  `route_slice1_tb` (turn-based came on at the ceiling drop as it should; then the walk to the hall found only a
  partial route: the hatch is a door opened by D01's event 12 "Hatch": both routes now click it, and the turn-based
  one asserts turn-based ended once the hostiles were cleared).
  **Reruns, all pass (17:09 and 17:13; `batch_w1_1796486759.txt`, `batch_w1_1796486989.txt`):** `w1_seeds`;
  `route_slice1_tb` (turn-based on at the drop; turn-based does NOT end by itself after the fight: the route
  presses combat to leave it; both turrets in turn-based, 121031); `route_slice1` (MM6 ending save, the Rind 121000,
  Look Down 121001 by walking, Hail stand-in 121002, D01 along the vestibule's middle line, the hatch, both
  turrets 121031, home from the Dock's gate ring to `oute3.odm`). Every wave 0 and wave 1 scenario of lane W now
  passes on the 14:04 binary.
- **Lane T's wave 2 delivery is in the root (rebuild 16:37, `build.py` exit 0, 475 package files):** `world.yml`
  `mapLoadingScreens` `kr_d05.blv: kr_load_comb`, `kr_d06.blv: kr_load_heartwood` (both pictures in `icons_x2`);
  `liquids/liquids.yml` with `kr_coolant`, `kr_honey`, `kr_sap` (copied 16:37); the whole runtime texture tree (335
  files, Heartwood, Comb and the flattened `kr_raice` among them), the sky (`kr_ring_ribs_free`, the after-ending
  presets, `kr_last_afternoon`), `art/terrain/world.yml`, `families_v2.yml`, `plants.yml` byte-equal to lane T's
  sources (most came in with a rebuild between 16:17 and 16:37); the cooked `kr_furrow` and `kr_compost` layers are in the
  root's `engine/terrain_materials/`. T's stint-3 items are in too (checked again: equal to its sources). Lane T's
  night proof: a theme's `when_qbit` is switched by the engine, not by the package; if it does not switch while a map
  is loaded, that is lane E's (the sky entries are written as Firstleaf's).
- **Lane C's death clips (16:2x):** no row, script or derived table of lane W names a death clip (searched
  `world/behaviors/`, `kore_*.lua`, `build_world.py`, `monsters.yml`, `derive.py`); the three copy-body bosses'
  `dying: Death_Boss` / `dead: Dead_Boss` reach the package through lane C's binding fragments as written. Nothing to
  change.
- **Lane O's four Firstleaf requests, done; root rebuilt 16:17** (`build.py` exit 0, 14 Lua files parse):
  (1) `monsters.yml` stand-ins: Ice Block (12572) `kill_hook: fl_ice`, Glasshouse Pane (12580) `kill_hook: fl_pane`
  (in `KoreData.rows`; the kill hook calls your `hook:fl_ice` / `hook:fl_pane` once a death with the dead actor's index
  in `MapVar("kr_hook_fl_ice")` / `("kr_hook_fl_pane")`). (2) **Group numbers: yours.** The "group 95/96/97/98" (and 77,
  91, 99, 100) were design placeholders in `ambushes.yml`'s script texts, not a block of mine: removed (each now says
  "its group"). Number every ambush group inside your hand-off's `ambush` block (60-119) as you do (F-1 60, the rime,
  F-3: whatever your built.json says); the build and the Lua read the numbers from built.json and from your own event
  calls. 180-199 on every map are lane W's script groups (bank young 181-192, the first sweep 198, sweeps 199); the
  hand-off's `group_numbers` now says so (`scripted` is 120-179). (3) **`Kore.drink(key, n)`** (`kore_things.lua`):
  `Kore.drink("dew_basin", N)` cures Poisoned, Diseased and Weak for the party, once a game day a basin (saved global
  `kr_well_dew_basin_<N>_day`); N: 1 the Arrival Terrace, 2 the Tree halt, 3 the Lakeside halt, 4 the Parterre's
  middle (Lastleaf's Terraces halt 5); `Kore.drink("sap_tap", 1)` at the First Tree's foot fills spell points (D06's
  are 2 and 3); both in `handoff/kr_firstleaf.yml` `calls`; `guide_stub.lua` checks them. (4) **The Fall's canister:
  loot only, treasure level 3, no fixed item** (your stand-in chest is the design); the Terrace's seed canister holds an
  Ironwood nut and a Quickpod (`placement.yml` `kr_firstleaf.canisters`, now in the hand-off). Logged in
  `baseline/combat/CHANGES.md` "Production, wave 1"; `derive.py` unchanged. Noted: D01's lower door arrives at
  `entrance:lift` on Firstleaf, cell (30, 79) at 2,816 facing east (route_slice1's next leg).
- **The Mister's heal: no engine cause (16:0x).** Diagnostic `output/kore/W/diag/w0_mister_diag.yml` (log
  `output/kore/W/runs/mister_diag_1796481278.log`, binary 14:04): a spawned Mister gets its behaviour and its event
  64220 runs every 5 s (`kr_heal_at` -100, then 2 at the spawn, 7 five seconds later); the deck clock ticks once a second
  (2 to 15); `Kore.healPass()` itself found no Gardener within 1,024 of the Mister, even called directly. The same
  code with the diagnostic's positions mends in a stub (70 to 78). Cause: the Mister is the one flyer with a missile
  and keeps its range while the Pruner runs into the party, so they drew more than 1,024 apart. `tests/w0_scripts.yml`
  now holds both (`evt.SetActorImmobile`, 300 apart) and prints their distance. **Design note for the orchestrator and
  lane C:** in a fight a Mister may hang back farther than 1,024 from the melee Gardeners it is meant to mend
  (abilities.md "within 1,024"); worth watching in lane D's and O's playtests (the reach could be measured from the
  party's side or widened). No request to lane E.
- **Lane T's delivery is in the root (orchestrator's note, 15:3x; confirmed 15:36):** the new sky (`art/sky/sky.yml`, the
  4096x1024 ring textures `kr_ring_ribs.oytex`/`_w.oytex`), `art/terrain/world.yml`, `families_v2.yml` and `plants.yml`
  (byte-equal to lane T's sources in `output/kore/root/worlds/kore/`), and the runtime tree's hedge faces (`kr_hedgetp`,
  `kr_hedgewl`, `kr_hedgebr` in textures_x2/x4 and surface_materials_x4, byte-equal). Installed by the rebuilds of
  14:52 to 15:32 together with lane D's sky theme and D01 hold; the 15:36 rebuild had nothing left to copy (exit 0,
  0 tables changed). `derive.py` rerun after lane D's slab tag factor: no refusal; ROWS.md, BODIES.md, TOTALS.md and
  maw_balance.yml unchanged.
- **0.4 DONE (stint 4, 15:06): Hesper's campaign route passes** with the way home: `run_campaign.sh full
  output/kore/bin/openyamm` (binary of 14:04), 2,135 of 2,135 steps, `Scenario passed: hesper.campaign_route`, exit 0
  (log `output/hesper_hive/V-Q/campaign/full.1796478434.log`; wrapper log `output/kore/W/hesper04/campaign.log`):
  step 2107 clicks the lit Creep beacon on Kreegfall (event 25), 2109 sees the box "Leave Hesper?" with "New Sorpigal",
  2112 lands on `oute3.odm` with the Lantern (6001) left behind; then the route's ending. `hesper_hive/build.py
  --check`: 22 tables, 930 rows, 0 differ; `tools/lighting/stale_bakes.py --check`: 0 stale. With `kw_home.yml`
  (passed 14:1x) task 0.4 is done for Kreegfall's gate ring and Creep beacon; Vharakesh's Crown beacon stays unwired
  (orchestrator's ruling: an open item on its list).
- **Stint 4, wave 1 written (15:0x; root rebuilt 15:06 with all of it, `build.py` exit 0, 14 Lua files parse):**
  - Actor scripts (`world/behaviors/`, bound by the build from `monsters.yml` `behavior`): `hatch_warden.lua`
    (`onTrigger "icicle"`: `suspendShield(6)`), `the_thawed.lua` (the koi's leash 1,024; `"icicle"`: stunned 4 s by
    `perform{clip = "hit"}`), `pale_lady.lua` (wakes with a party within 2,000; hide, 3 s sway, strike, 12 s fight,
    again; `"thrown"`: stunned 4 s; below a third `setSpeed(1.3)`; a load while hidden shows her), `archivist.lua`
    (a party within 3,000: every 25 s, 20 below a third, `archivist_thaw`; at 66 % and 33 % `archivist_shelves_1/2`),
    `bank.lua` (every 40 s `bank_decant`).
  - The map halves: `world/events/common/kore_scripts.lua` (named to load after `kore_data.lua`): `Kore.icicle(x, y)`
    (40 to 80 to a party within 192; the Thawed loses a tenth and is stunned; a turret loses its shield 6 s; any
    other actor 40 to 80), `Kore.paleHide/paleStrike/paleLadyBankBroken(n)` (the map owns her Invisible bit: a
    behaviour's `leave()` lands after its map events in the same step), `Kore.archivistThaw` (a lit drawer bank, two
    of its row, six alive within 3,000; rows 12331, 12321, 12342, 12331 by bank), `Kore.archivistShelves(n)` (the
    map hook `archivist_shelves_<n>`), `Kore.bankDecant` (per bank: party within 2,500 by `Kore.partyNear`, 40 s of the
    deck clock, six alive within reach, budget 12 in saved globals `kr_bank_<n>_at`/`_young`, `event.bank_first` once).
    `kore_common.lua` `Kore.keepDead` retires a bank whose shut QBit is set.
  - Data: `directives.yml` `events` 64221-64226 (pale_hide, pale_strike, archivist_thaw, archivist_shelves_1/2,
    bank_decant; logged in `baseline/systems/CHANGES.md`); `build_world.py` `bank_data` (`KoreData.banks`: each bank
    row's number 1-22 from its descriptor, shut QBit 121150 + n, young row from `placement.yml` `young`, group 180 +
    its number on the map), bank rows now in `KoreData.rows` with `sets` (the kill hook sets the shut QBit),
    `boss_site_data` (`KoreData.boss_sites[key]`: built.json sites and breakables named `drawer_<b>`,
    `index_lamp_<b>`, `orchid_bank_<n>`), the hand-offs' calls for the Rind and D01 (`Kore.icicle`), D02 (drawer
    sites, lamps, the shelf hooks) and D04 (orchid bank sites, `Kore.paleLadyBankBroken(N)`).
  - **The first lawn sweep** (`placement.yml` `fl.lawns.first_sweep`): `build_world.py` `first_sweep` writes
    `KoreData.sweeps.firstleaf.first` (Pruner B x6 and Sower A, the herd's point, reach 2,000, group 198, drop at the
    middle of built.json's `h_terrace`-`h_glass` leg; until Firstleaf's built.json, its design cell, warned as a
    placeholder); `kore_things.lua` `Kore.sweepTick` runs it once (saved global `kr_first_sweep_firstleaf`), each body
    sent to the herd by `evt.MoveActorTo`, then the ship's sweep line; not counted in the budget.
  - **Engine items taken up (published in the 14:04 binary):** S-3, `kore_cradles.lua` `BUTTONS = 8` (seven seed kinds
    and up to six other halts fit one box: "Other seeds" / "Further halts" no longer show); S-2, the ripe trees' journal
    map pins (`pinCradle` in `Kore.showBeds`: id 121100 + N, cradles.md's `pin` text `Ripe: {tree}, {place} ({count}
    fruit)`, only on the map the party stands on, the count refreshed at each fruit, removed with the last);
    `tests/w0_cradle.yml` asserts the pin after the refill and its removal when the tree is bare. Root rebuilt 15:18.
  - Scenarios written, validated (`--headless-validate-scenario`), not yet run: `tests/w1_scripts.yml` (the turret's
    shield to an icicle, the Thawed's tenth, the bank's two young, its budget through a save and load and its stop at
    twelve, its shut QBit 121151, the Pale Lady visible where no bank stands), `tests/route_slice1.yml` (MM6 ending
    save, arrival on the Rind, Look Down by walking, Hail stand-in, D01's drop and both turrets, 121031, home from the
    Dock's gate ring to New Sorpigal).
- **Stint 4 (session openyamm-37, 2026-12-05, from 14:48).** (a) Hesper's campaign route
  (`run_campaign.sh full output/kore/bin/openyamm`, launched 14:45) only got its heavy slot at 14:47 (queued behind
  lane E's build and lane P's Blender jobs); it runs (log `output/kore/W/hesper04/campaign.log`, scenario log
  `output/hesper_hive/V-Q/campaign/full.1796478434.log`, 2,135 steps). (b) **Lane D's four requests, done, root
  rebuilt 14:5x** (`python3 build.py`, exit 0; log `output/kore/W/build_root_<HHMM>.log`): `maps.yml` rind and d03
  `held.sky: kr_rind` (sky.yml `maps` now gives `kr_rind.blv` and `kr_d03.blv` the theme `kr_rind`, whose `rim_glow`
  is the aurora; D03's boss room is open to the black sky, dungeons.yml); d01 held 08:30 with `kr_first_morning`,
  `until_qbit: 121060, then: {}` (its theme turns to `kr_first_summer` on 121060); the Rind's theme never releases
  the clock (`build_sky_weather`: K-2 "the Rind is always night"; before, any map with a theme was released); the
  hand-off's Look Down call is now "the step onto the Great Skylight's glass from the rim walk" (`MAP_CALLS`,
  `handoff/kr_rind.yml`); kr_p0's `until_qbit: 121060, then: {}` has been in the root's weather.yml since stint 3
  (confirmed 14:5x; lane D's note of 13:30 predates it). Note for the orchestrator: D13 (`kr_sun_rail`) and D14
  (`kr_midsummer`, "black space, no sun") still give their clock back on 121060 as before; say if D14 should stay
  night like the Rind.

- **ROOT REBUILT FOR P9 (2026-12-05 14:06), lane O may start the quiet window on it:** `output/kore/root` carries
  lane T's sky (`art/sky/sky.yml` and its cooked textures), flakes and the wave-1 grounds as delivered by 14:06;
  continent 9's one-entry ladder `[kr_first_morning]` and each outdoor map's custom sky (its held alias: no fog
  day); `kr_p1.odm`'s weather `ash`/`kr_petals`/0.35 held 08:30 `until_qbit: 121060, then: {}`; every map that holds a
  deck's sky turns its theme on 121060 (Firstleaf's themes to `kr_first_summer`, Lastleaf's to `kr_last_winter`:
  `kr_p1`, the decks, D04, D06, D07, D12; D13 and D14 keep theirs) and gives the clock back on 121060; `build.py`
  skips dot and `.tmp` files in delivery folders. Lane T: rerun `kr_terrain.py write` after.

- **0.4, the Vharakesh bake (14:2x): the current bake tool refuses Vharakesh.** `tools/lighting/bake_outdoor.py` stops
  at the land-shade states: "groups [1..12], [15], [17], [19], [21], [23], [25], [27, 29, ...], [54] overlap in one
  cluster of 9 (at most 4); their combined states would be 502 bakes" (`output/kore/W/hesper04/bake_vharakesh.log`
  line 400). The installed bake (2026-11-30) predates that rule; nothing was installed. So the Crown beacon's wiring
  is reverted in `hesper_hive/maps/vharakesh/gen.py` (its project files equal the copies in the scratchpad
  `hesper04/vharakesh/`). A rebuild of the unchanged project still differed from the Dec 2 install (stale), so the
  Dec 2 install is restored (temp file and rename) from its hard-linked copy
  `level_generation/creatures/mm7_m362_rework_codex/work/before_root/worlds/hesper/` (`maps/hh_vharakesh.odm`,
  `.scene.yml`, `.studio.yml`, `events/maps/hh_vharakesh.lua`): **`stale_bakes.py --check`: 0 stale (14:44).**
  Vharakesh is as it was before this stint. Kreegfall keeps its new install (gate ring, Creep beacon; bake not
  stale). **`run_campaign.sh full output/kore/bin/openyamm` started 14:45** (Kore heavy slot 6; log
  `output/kore/W/hesper04/campaign.log`, run folder `output/hesper_hive/V-Q/campaign/full.<epoch>/`). Hesper's way home is the Gate Mesa's gate ring and
  the Creep beacon (Kreegfall); Vharakesh's two beacons (the Gap mouth has no object; the Crown beacon unwired) wait
  until Hesper's map owners split its land-shade groups so the map can be baked again (request below).
- **Stint 3 (session openyamm-37, 2026-12-05, from 13:21): 0.4 Hesper's way home.** Edited: the library
  (`../shared/web_guide.lua` `Guide:home(eventId, continueStep, firstLine)`: the line said once as the box first
  opens), `hesper_hive/world/events/common/hesper_common.lua` (`Hesper.gateRing`, `Hesper.beacon`),
  `hesper_hive/world/source/directives.yml` (`lantern.home`, `voice.beacon_home`, `voice.gate_home`, text only),
  `hesper_hive/world/tools/build_world.py` (`home_box`; a voice line's `sound` optional),
  `hesper_hive/maps/kreegfall/gen.py` (gate ring `lua`; the Creep beacon's lock moved into its `lua`, lit: the box),
  `hesper_hive/maps/vharakesh/gen.py` (the Crown beacon, lit: the box). `gen.py` + `fmt` changed only those three
  things in the two `sketch.yml` (diffed against copies in the scratchpad `hesper04/`). **Installed 13:29-13:31**
  (`heavy_slot.sh 8 python3 hesper_hive/build.py --maps kreegfall vharakesh`, log `output/kore/W/hesper04/build_maps.log`;
  Hesper's own `oymap`, `openyamm-studio/build-hesper/oymap`, which built the installed maps: a newer Studio would
  change Hesper beyond the wiring). `stale_bakes.py --check`: 0 stale before; after, Vharakesh's `.lighting` and
  `.lamps` (its `.odm` and scene: the Crown beacon's new event), Kreegfall's not. **Vharakesh bake running** since
  13:36 (`heavy_slot.sh 12 python3 hesper_hive/maps/bake.py vharakesh`, log `output/kore/W/hesper04/bake_vharakesh.log`;
  the bake's game is Hesper's `build-hesper/game/openyamm`, as every Hesper bake). New Hesper scenario
  `hesper_hive/tests/kw_home.yml` (the ring's event by `click(27)`: the crosshair looks through the ring's hole);
  `hesper_hive/tools/gen_campaign.py` `way_home()` (the lit Creep beacon to New Sorpigal before the route's ending);
  `campaign_route.yml` and `.map2.yml` regenerated 14:0x: the diff against the copies in the scratchpad `hesper04/`
  is that step alone (`vq_kreegfall_refill.yml` unchanged). Hesper's `world_common.lua` reinstalled with the
  library's S-13 and remark changes (`hesper_hive/build.py`; `--check` exits 0). **`kw_home.yml` passes** (14:1x,
  binary `output/kore/bin/openyamm` 13:32, root `assets_dev`, log `output/kore/W/runs/kw_home_1796475247.log`: the
  gate ring's box and gate_home, home to New Sorpigal; the Creep beacon dark, lit, then its box and beacon_home through
  a save and a load). Next: the bake's end, then
  `stale_bakes.py --check`, then `run_campaign.sh full output/kore/bin/openyamm` once.
- Stint 3, the orchestrator's 13:3x notes: (a) S-13: the library's `home` asks `evt.TownPortalRefusal()` where the
  game has it (Hesper's copy also runs in games built before S-13: there the detector fallback holds); under Standard
  the gate now opens while hunted (a Town Portal would). (b) The voice queue's drop: `react` sends its line with
  `evt.PlayVoiceLine`'s sixth argument (the queue drops it while busy); the library's own clock now only decides
  whether a clip is spent. (c) Lane P's four requests: rows numbered by the 13:38 rebuild (the ledger); the state
  twins' literal `SetSprite` in `world/events/common/kore_things.lua` `Kore.showRow`; `world_items/items.yml` from
  `props/kr_*/items_binding.yml` (`build_world.py` `build_item_models`, 47 icons); `kr_seed_canister` is P's own row.
  (d) Lane C: no hung row needs a flag; `PlayActorClip 'hold'` on fliers waits on lane E (fallbacks kept).
- Wave 1 begun: beacon lamps (`Kore.beacon`, `Kore.showBeacons` in `kore_things.lua`, sites `beacon` from each
  deck's `built.json`, lit by `firstleaf_arrived`/`lastleaf_arrived`); `kr_w0` has Firstleaf's beacon lamp (event 7)
  and two fault tags for the hover test (row `kr_w0_blank_tag`, `maps/w0/binding.yml`, never shipped). Root rebuilt
  13:38 and 13:40 (P's rows, items, the library); `kr_w0` reinstalled 13:38. Running: `w0_tag_hover`, `w0_beacon`,
  `w0_home` (updated for S-13).
- Stint 3, other lanes' requests done (root rebuilt with them, last at 14:1x; lane T: rerun `kr_terrain.py write`):
  lane D's P7 (`kr_p0.blv` held 00:00 `until_qbit: 121060, then: {}`, maps.yml `held.until_qbit`/`then`); lane O's
  P10 and lane T's look (`kr_p1.odm`: `ash`, `kr_petals`, 0.35, held 08:30 until 121060, `then: {}`); lane O's
  delivery race (`build.py` skips dot and `.tmp` files in delivery folders and skips, with a warning, a delivery file
  that vanished while copying); lane T's P11: continent 9 `skies: [kr_first_morning]` (one entry: no fog day) and
  each outdoor map's custom sky (bolster_maps column 9) is its held sky alias (Firstleaf `kr_first_morning`, Lastleaf
  `kr_last_afternoon`, kr_p1 `kr_first_morning`), so no Kore map rolls MM8's ladder; indoor maps take their held
  preset through the sky themes; `world.yml` `loadingScreens` and `mapLoadingScreens` (art/ui/INDEX.md). The hand-offs
  of the Rind, D01, D02, D04 and Firstleaf now carry `calls` (each event's Lua; `MAP_CALLS` in `build_world.py`).
  Field seeds (the kill hook's `fieldSeed`), `Kore.leakPlugged`, `Kore.broke`, sweeps (`Kore.sweepTick` on the deck
  clock, `KoreData.sweeps`): written, `guide_stub.lua` checks the leaks and the field seeds. Scenarios passed
  (binary `output/kore/bin/openyamm` 13:32, sha256 `5976f544...`, root `output/kore/root`): `w0_tag_hover.yml`
  (`runs/w0_tag_hover_1796474510.log`: the hinted tag answers "Fault tag"; the blank one lets the hover reach "Thin
  Hedge Panel"), `w0_beacon.yml` (`runs/w0_beacon_1796474723.log`), `w0_home.yml` (`runs/w0_home_1796474535.log`),
  `w0_fleet_foot.yml` (`runs/w0_fleet_foot_1796475155.log`: Fly's slot casts Fleet Foot on a Kore map, indoors too,
  ends leaving Kore). Note: a `lua_event` run while an event's choice box waits drops the pending choice (the
  scenarios assert after the answer).
- Stint 3, actor scripts begun: `world/behaviors/snap_pod.lua` (leaves after 45 s), `world/behaviors/mister.lua` (every
  5 s `self:runEvent(64220)`; `kore_things.lua` `Kore.healPass`: the most damaged Gardener within 1,024 of each Mister
  mends 6 %, beam `openyamm:fx/arc_beam` as a stand-in for a cyan one; `directives.yml` `events.heal_pass: 64220`);
  bound by the build (rows 12033, 12093 snap pods; 12040-12042 misters); `KoreData.rows` now carries every Gardener
  row (the heal pass finds them by faction). **`tests/w0_scripts.yml` fails** (`runs/w0_scripts_1796476848.log`): the
  Pruner is not mended (70 of 140 after 11 s). Not yet found: whether `spawn_actor` attaches behaviors, or
  `self:runEvent(64220)` reaches the `RegisterEvent` in `kore_things.lua` (next: call `Kore.healPass()` from a
  `lua_event` to split the two). The Snap Pod's 45 s is not checked yet (the run stops before it). Not done. Left:
  `hatch_warden`, `archivist`, `the_thawed`, `pale_lady`, `bank` (the bank's lifetime budget across a refill needs a
  saved global: the behavior API has none, so the decant belongs in the map Lua, as abilities.md says).
- Stint 2 (session openyamm-37, 2026-12-05, from 12:40): stopped at a clean point after 0.5 (context). Nothing
  running; no heavy job held. Last rebuild of the root 13:20 (703 rows with the other lanes' new binding
  fragments); `build.py --check` and `hesper_hive/build.py --check` exit 0; `guide_stub.lua` passes; `derive.py`
  passes.
- **THE ROOT IS REBUILT WITH LANE T'S WAVE 0 DELIVERY (2026-12-05 13:11).** `output/kore/root` carries T's
  `liquids.yml` (`water_kore_clear`, `water_kore_deck`), the terrain `world.yml` and its cooked layers (in the root's
  `engine/terrain_materials/`, now a real folder of links), the runtime texture tree, the sky and its cooked
  textures, the plants (`terrain_decorations/`) and the flakes (in `rendering/weather/weather.yml`). `build.py
  --check` exits 0. **`kr_p1.odm` loads** (`kore/tests/w0_kore_map_load.yml` passes, no liquid error; log
  `output/kore/W/runs/w0_kore_map_load_1796472578.log`, binary `output/kore/bin/openyamm` of 12:56). No write goes
  through a linked folder: `engine/rendering` is still a link but Kore writes nothing there, and every write under
  the root refuses a path that resolves into `assets_dev`. Lanes D, O, P: go ahead.
- **THE PACKAGE LOADS AGAIN (2026-12-05 12:50).** `shared_fx/mm6_map_lifecycle.yml` passes on `output/kore/root`
  with Kore mounted, binary `output/kore/bin/openyamm` of 11:41 (log `output/kore/W/runs/load_mm6_lines_1796471296.log`);
  `build.py --check` exits 0 and every packaged Lua file parses. Lanes C, D, O: go ahead.
- **Incident 12:39 to 12:43 (fixed):** lane C ran `build.py` while `build_world.py` was half-edited; the generated
  `kore_data.lua` had `until = 0` (a Lua reserved word as a key), so the package did not load for any lane. Fixed:
  `../shared/planet_build.py` `lua_value` quotes every Lua 5.4 reserved word used as a key (`["until"] = 0`); the
  field is now `until_bit`; `build.py` (and `--check`) compiles every packaged `.lua` with the engine's Lua 5.4.8
  (`output/xeen_tools/lua`, `loadfile`) before anything is copied and refuses a file that does not parse. Rebuilt
  12:43. Also fixed at the same rebuild: lane T's terrain-library rows made `engine/terrain_materials/library.yml`
  one of Kore's files while the root's `engine/terrain_materials` was still a link into `assets_dev`; the build
  stopped before writing (assets_dev's `library.yml` has no Kore row, unchanged since 2026-11-27). The mirror now
  replaces such a link with a real folder of links, and every write under the root refuses a path that resolves
  into `assets_dev`.

## Next

-4. (Stint 9.) W-9's retiring when Firstleaf's (then Lastleaf's) built.json lists the structures under
   `destructibles` and the build's "W-9: stand-in rows still placed" warning shows none for a row: take the row out of
   `maw_balance.yml` (and the `fl_ice`/`fl_pane` kill hooks), rebuild, rerun `route_slice1`/`route_slice2`. The Season
   Lock's real click once lane O wires event 450 (drop the route's Lua stand-in). Wave 3's maps as lanes O and D build
   them (Lastleaf: `KoreData.lanes`, `.wakes`, `.groups.lastleaf`, a `w3_lastleaf.yml`; D08-D12 in a
   `route_autumn.yml`), wave 4's D13/D14 legs in a `route_midsummer.yml` from the after-Year pieces of `w4_year.yml`.
   Lane L's clips when `lanes/L/*/install.yml` appear (`build.py` takes them; a text that differs from its clip is an
   error). The chart's fallow state captured (`tests/w4_chart.tour.yml`; MM6's QBit 784 brings MM6's certificate, so
   the tour sets only Kore's bits).
-3. (Stint 8.) route_slice2's Firstleaf east leg (Cradles and halts 3 to 7, type bed 2, the Season Lock's door and the
   `entrance:d05/d06/d03` arrivals) when lane O's round 2 installs; the Season Lock's opening through its real event.
   Lastleaf (lane O): rebuild the root, check `KoreData.lanes`, `.wakes`, `.groups.lastleaf` fill from its built.json
   `group_details`, then a `w3_lastleaf.yml` (the Regard on the real fields, a post parking its lane, the Sire's wake)
   and Cradles and halts 8 to 14, type bed 3, beacon 3. D08/D09/D10/D12 (lane D): their legs in a `route_autumn.yml`.
   W-9's retiring once a built.json lists the decks' structures under `destructibles` (Studio part 3 is published
   since 19:10). E-3 (Old Share's `onChargeEnd` into a fuel cell), W-6 (the mill sweep's hurt, the drum's mover), W-7
   (D09's water) when lane E publishes them. `tests/w1_ground_items.yml` once ground items can be picked headless.
-2. (Stint 7's close.) Wave 3's other nine actor scripts (inventory F: `seven_crowned`, `miller`, `old_mould`,
   `harvest_warden`, `the_sire`, `tiller`, `heliostat`, `mycoid`, `regrow`; designs in `baseline/combat/bosses.md`),
   each with a `w3_scripts.yml` case on kr_w0 as `w2_scripts.yml` does; the Regard's loop, tiller lanes, sensor posts
   (rows that stay), the swim, dive and valve lines (D09, W-7 when lane E publishes it); D08, D09, D10, D12 `MAP_CALLS`
   and hand-offs; Directives `lastleaf` to `old_share` checked against them; beacon 3; Cradles and halts 8 to 14, type
   bed 3 from Lastleaf's built.json when lane O builds it. `route_slice2.yml` legs as lane O's Firstleaf round 2
   (east sites, `entrance:d05/d06/d03`) and lane D's D06 and D03 install. W-9's row retirement once a built.json lists
   the structures as destructibles (Studio part 3). Old Share's `onChargeEnd` once lane E publishes E-3.
-1. (Stint 6's close; done in stint 7 but W-9's retiring, which waits on Studio part 3.) Lane E's batch 5 (18:37 binary): take up `evt.VoiceQueueBusy()` in the library's `react`
   (drop the own busy estimate where the game has it, as S-13's way), chest `refill: false` for the seed canisters
   (with lanes D and O), W-9's structure rows retiring (wave 2: each deck structure's stand-in row out of
   `maw_balance.yml`, its call on the destructible's `on_destroyed`) once lane E's state lists batch 5 as published.
   Then `route_spring.yml` when Firstleaf's east and D03/D05/D06 install; the Drift's seeds against the Rind's built.json.
0. (Stint 6.) M-2 is published (17:55; binary `output/kore/bin/openyamm` 17:55 in use from stint 6): route_slice1
   reaches Kore by the chart (`townportal web`, Kore's disc, Travel); Kore's chart data already carries M-2's keys;
   Hesper's three texts and Signal II stay until the release that ships Kore (progression.md 6.3). Finish
   route_slice1 (the Archivist's thaw), run `w2_scripts.yml`, then `route_spring.yml` once lane O/D install wave 2.
00. (Stint 5's close.) D02 r1 is installed (17:38; built.json 17:39, calls `Kore.complete("manifest")`, the shelf hooks,
   the D02 ambushes): route_slice1's D02 leg (the Archivist, the manifest, D02-3's interruption) is next, then
   Firstleaf's leg once lane O's round 1c installs (its built.json fills F-1/F-3's ambush groups, the halts and the
   first sweep's drop; add the burst half to `w1_ambush_lines.yml`), then D04. `w2_scripts.yml` on kr_w0 for wave 2's
   five scripts. Rerun `w1_mister_fight_out.yml` when lane E publishes the outdoor `evt.SetMapActorHp`.
1. Wave 1 still open: route_slice1's later legs as lanes D and O install D02 (the Archivist, `drawer_<b>`,
   `index_lamp_<b>`, the shelf hooks), Firstleaf (`entrance:lift` at cell (30, 79); Lock on the terrace, the first
   planting, the beacon lamp home, the first sweep with real halts) and D04 (the Pale Lady's banks); replace the Hail
   stand-in once lane D's dish event exists; `w1_ambush_lines.yml` once lane D's events call `Kore.ambush` (with lane
   L's gate checks, 10.20); the chart once lane E publishes M-2 (S-11 is published). Rerun any scenario with
   `output/kore/W/batch_w1.sh <names>` (one heavy slot for the lot; logs `output/kore/W/runs/<name>_<epoch>.log`).
2. The package's move to `assets_dev/worlds/kore` with `mount: on_request` (plan rule 9) once `build/`,
   `build-hesper/` and `build-xeen/` show `--mount-world` and the orchestrator says so: `build.py` `TARGET =
   "assets_dev"`, `--mount-world kore` in `load_check.sh` and the scenarios' runs; then "a game without it does not
   mount Kore".
3. Wave 1 still open: `w1_ambush_lines.yml` (who speaks after a drop and a burst; with lane L's gate checks, 10.20);
   route_slice1's later legs as lanes D and O install D02, Firstleaf and D04 (the Archivist, the Lock on the terrace,
   the first planting, the Pale Lady, home from the beacon lamp); the seed canister's and the Drift's contents against
   their built.json; the chart (M-2, S-11) once lane E publishes them. `tools/l10n.py` `named_text` for Kore's text
   fields (wave 5 check).
4. When lane O installs Firstleaf (built.json with halts, Cradles 1 and 2, type bed 1, the beacon, the canister): rebuild
   the root; the sweep points and the first sweep's drop then come from it (`KoreData.sweeps.firstleaf`).

## Requests

- **Orchestrator (stint 9):** (1) `build.py --maps` now stages (In flight, stint 9 (1)); please tell lanes O and D:
  nothing changes in their `steps.yml` (`{root}` names the stage); a run's map and bake reach the root together at its
  end; a failed run leaves `output/kore/W/stage/<key>/` until that key's next run; anything a step writes outside the
  map's own files is printed "not installed". (2) Wave 4's data is written ahead (D13, D14, the helm and the Year, the
  first night and dawn, Moonflowers, the Sun Rail's door); the hand-offs `world/handoff/kr_d13.yml`, `kr_d14.yml` carry
  the calls for lane D's wave 4.
- **Lane D (stint 9, wave 4, for when you get there):** `world/handoff/kr_d13.yml` and `kr_d14.yml` `calls`: D13
  `Kore.flare({shadows}, {zones})` from a 1 s timer (it says `ship.flare` and `event.flare` itself: no event of yours
  for them), sites `rail_stop_1`-`3` (place the Lamplighter at one), `mirror_mount_1`-`4` with `Kore.turnMirror(N)` on
  each hand wheel; D14 sites and breakables `bloom_node_1`-`6` with `Kore.bloomNodeCut(N)`, `Kore.orrery({winter,
  spring, harvest, fourth})` on load (W-6 spin movers, off at start), the helm `Kore.turnYear(eventId[,
  "<cinematic id>"])` (the gate to it opens on 121070). The seed pods need room only.
- **Lane O (stint 9, round 2b):** (1) the Season Lock's door (event 450, `thing:lm_lock_gate_door`) is installed as a
  hint only: give it `if Kore.gate("season_lock", eventId) then <open, or the way to Lastleaf> end`. (2) Your handcar
  events number halts in your order (`handcar_3` at the Apiary calls `Kore.handcar(3)`); the data's halt numbers are
  cradles.md's (Tree 3, Apiary 4, Lock 5, Lakeside 6, Parterre 7; `NAMES.md`). Nothing to change now: `Kore.handcar`
  takes the halt nearest the party; matching numbers would still be tidier. (3) Lane D's D05/D06 exits can switch to
  your `entrance:d05` and `entrance:d06` now that built.json lists them (their request).
- **Lane O (stint 9, wave 4):** Lastleaf's Sun Rail door `if Kore.gate("sun_rail", eventId) then ... end` (the Lantern
  answers a shut door: no status text of yours); Moonflowers on both decks: sites `moonflower_<n>`, each click
  `Kore.moonflower(N)` (hand-offs `kr_firstleaf.yml`, `kr_lastleaf.yml`).
- **Lane P (stint 9, wave 4):** a Moonflower plant (`kr_moonflower`), a decoration with a click; open by night is
  optional (the Lua gives the herb only after the Year and at night; by day "A closed bud.").
- **Lane C (stint 9, wave 4):** clips the scripts ask for: `hatch` on `kr_seed_pod.glb` (its body note names it),
  `cast` on the Lamplighter's body (`kr_warden.glb`, the 2 s tell); both fall back to `fidget` until then.
- **Lane L (stint 9):** `sun_rail_shut` stays text (it carries a count); `night_first`, `dawn_first`, `ship.helm`,
  `ship.flare` and `event.flare` are now said by lane W's Lua (the triggers' `by: D` for the flare lines is lane W's).

- **Orchestrator, lane C's turret timing (stint 8):** two ways, both small; say which. (a) Kore's whole manifest
  times attacks by clips: the build writes `attack_timing: clip` at the top of `worlds/kore/models/actors.yml`, so
  every Kore 3D actor's attack lasts its clip and lands at its `events.attack_*.impact` (or the clip's end); lane C
  should confirm every binding's attack clips and impacts first (it changes every Kore monster's cadence). (b) Lane E
  adds a per-entry `attack_timing` key to actors.yml entries; lane C's turret fragment sets `clip`; the build passes it
  through. Not (c): a contact-free sprite name for the rows would be a borrowed sprite picked for its length.
- **Orchestrator / lane E (stint 8):** (1) Headless, ground items are never picked (empty hover; the use key aimed at
  the item hits what is behind it), MM6's sword in `d06.blv` too: `output/kore/W/diag/ground_pick_mm6.yml` on the 18:15
  binary. Lane P's hover-and-pick-up check (`tests/w1_ground_items.yml`) waits on that fix, or on a scenario capture
  step, or a windowed start from a save (a tour freezes the world, so a summoned item never lands). (2) W-6: the mill
  sweep's hurt needs the arms' angle (a call that reads a spinning mover's angle, or a damage-on-contact key); the
  drum's hurt is a box and needs nothing. (3) Lastleaf's after-ending snow passes the three-entry fog ladder (a light
  fog on snowy days); lane E's opt-in "flakes add no clouds" key would decide it.
- **Lane O (stint 8):** Lastleaf's built.json: (1) `regard_shade`, discs {x, y, r} along the six windbreak rows (the
  Regard's shade; halts, the Combine and the lairs are in already); (2) `group_details` with actor_indices for
  `ll.gold.lane1`-`6`, `ll.yard.parked`, `ll.wood.sire`, `ll.yard.share` (your schema has them): lanes park, the
  parked Tillers start at Old Share's half health and the two hunts wake by distance from them, so no event of yours
  is needed for any of these (your `hook:old_share_tillers` only runs when the group is missing); (3) place the Sire
  and Old Share dormant. All in `world/handoff/kr_lastleaf.yml` `calls`.
- **Lane D (stint 8):** the wave-3 hand-offs are written (`world/handoff/kr_d08.yml`, `kr_d09.yml`, `kr_d10.yml`,
  `kr_d12.yml` `calls`): D08 `Kore.millBrake(N[, mover])` on each brake lever, `Kore.flourBlast({x1, y1, x2, y2, top})`
  on each spark lamp; D09 sites `brazier_1`-`4` with `Kore.brazier(N)`, `Kore.valve(N, {x1, y1, x2, y2})` on each
  valve, the swim and dive plates; D10 sites `carpet_spot_1`-`8` (three carpets placed), sites and breakables
  `spore_sac_<n>` with `Kore.sporeSac(N)`; D12 sites `bay_1`-`6`, breakables `starter_coil_<n>`, `Kore.threshStart`
  on the start lever, `Kore.thresh(drums, belts)` on a 1 s timer. The reactions flour_lit, spore and drum are said by
  these calls: no call of yours for them. D06 and D03 r1 play in route_slice2.
- **Orchestrator (stint 7):** (1) the root's HUD fault is fixed (cause, proof and sheet in In flight; root of 18:49
  on). Please tell every lane: the root is now real folders of hard links, so it follows assets_dev only when
  `build.py` runs, and a tool that writes in place into the root's `engine/` or another world's folder would change
  assets_dev through the hard link: write only into `worlds/kore`, by rename. (2) Lane O's weather rows are fixed
  (Lastleaf's Snow flag was the real gap; Firstleaf's empty Rain cell already allowed rain).
- **Lane D (stint 7):** (1) the Rind's four seed canisters (2, 4, 6, 8; hand-off `canisters.no_refill`) as
  `objects.yml` `chests[].refill: false` (lane E's batch 5; refused with `random_levels`, fine with your
  `random_items`); a refill then keeps all they held, loot and gold too. Proven with a real canister on kr_w0
  (`tests/w2_canister_refill.yml`). (2) D05 r1 plays in `route_slice2.yml`: the Comb Queen's script opens all six of
  your brood cells at 2/3 (12 Brood Pollinators), the honey tap (37) and the door (31, the exit window) work.
- **Lane O (stint 7):** (1) Firstleaf's seed canister `refill: false` (hand-off `canisters.seed_canister`). (2)
  `world/handoff/kr_firstleaf.yml` and `kr_lastleaf.yml` now carry `destructibles`: the 61 structures' words for
  Studio's `destructible:` (W-9 part 3, not published yet) and what each on_destroyed calls (your `hook:fl_ice` and
  `hook:fl_pane` bodies move there); list them in built.json `destructibles` by structure id and lane W retires the
  rows. (3) The decks' bolster rows now say Rain/Snow explicitly (Firstleaf x/-, Lastleaf -/x); no before-ending rain.
  (4) Your built.json format reads as is. (5) The first sweep's drop moved on its rail leg to (-23040, 13722, 1094)
  (derive.py's design cell followed your moved Terrace halt). (6) `route_slice2.yml` needs Firstleaf's
  `entrance:d05`, `entrance:d06` arrivals (`entrance:d03` withdrawn in stint 9: D03 opens off the Rind) and the east's Cradles 3-7, type bed 2, halts 3-7 and the
  Season Lock in built.json. (7) Lastleaf's hand-off: Old Share's `hook:old_share_tillers` (two of the six parked
  Tillers start at its half health) and `Kore.fuelCellBlast(x, y)` on each fuel cell.
- **Lane E (stint 7):** nothing blocking. Next uses: W-9 part 3 (the decks' structures), E-3 `onChargeEnd` (Old
  Share's charge into a fuel cell), W-7 (D09's rising water).

- **Lane O (stint 6):** (1) Through the Lock (121003, lighting the Terrace's beacon 121054) now completes on
  Firstleaf's first load by lane W's Lua: no event of yours needed. (2) The first sweep comes down on the rail at
  (-23040, 13312) (the rail point nearest its design cell, from your built.json `rail.legs`; the Terrace's halt is off
  the loop) and walks to the herd; it is lane W's script group 198, so your built.json's `fl.lawns.first_sweep: 120`
  is never used (harmless). Keep `rail.legs` and `heights.json`: the deck's 21 sweep drop points and their heights come
  from them. (3) F-1's after line comes from the kill hook (proven, `w1_ambush_lines`).
- **Lane D (stint 6):** (1) Thanks: the tall drawers' `Kore.gate`, the dish's Hail and the poll's `IsQBitSet` are in
  and proven by route_slice1. (2) New calls in the hand-offs: D03's coolant and Cold room
  `Kore.hazard("coolant", {{x1, y1, x2, y2, top}, ...})` / `Kore.hazard("cold_room", {{x1, y1, x2, y2}})` from a 2 s
  timer event, and D05's smokers `Kore.smoker(N, {group, ...})` on each smoker's click (the dance floor's pollinator
  groups). (3) In D02 the Archivist's drawer bank 1 (`drawer_1`, (12160, -1792)) stands about 3,500 from the
  Archivist, outside its thaw count of 3,000: its stock do not count toward the six alive (the others are within).
  Fine as is; say if bank 1 should move closer.

- **Lane D (stint 5):** (1) D02's tall drawers can answer their click with `Kore.gate("tall_drawer", eventId)`
  ("Sealed.", progression.md section 2) beside your `Kore.lantern("tall_drawers")`. (2) D03, D05, D06 calls are in
  their hand-offs: built.json sites and breakables `coupling_<n>` (D03), `brood_cell_<n>` (D05), `cable_anchor_<n>`
  (D06), each broken coupling calls `Kore.winterCouplingBroken(N)`; honey tap 1 in D05 `Kore.drink("honey_tap", 1)`,
  sap taps 2 and 3 in D06. (3) Ambush "after" lines now play from the kill hook once an ambush's groups are dead
  (built.json `groups` by placement id); your own `Kore.ambush(id, "after")` calls stay valid and are never doubled.
- **Lane O (stint 5):** Firstleaf's rest is in its hand-off: the Season Lock's click `if Kore.gate("season_lock",
  eventId) then ... end`, honey taps 2-4 at the Apiary spires, the Islandback's canister `Kore.islandbackWake()` with
  its chest, the Aviary's door `Kore.gate("sealed_exterior", eventId)`. F-1's and F-3's "after" lines need no event:
  they come from the kill hook once your built.json numbers their groups.

- **Answered (stint 6): lane E's outdoor `evt.SetMapActorHp` works on the 18:37 binary (`w1_mister_fight_out` passes).** Was: **Lane E (stint 5, 17:30): `evt.SetMapActorHp` outdoors.** It is indoor only (`IndoorWorldRuntime::setMapActorHp`;
  `OutdoorWorldRuntime` has no override, so the scene context's default returns false). Kore needs it on the decks:
  the Misters' mend (wave 1, Firstleaf's Gardeners), the Unicorn's herd cure (wave 2), the Regard's Light damage on
  Lastleaf (wave 3, W.md "The Regard hurts monsters in Lua"). Proof waiting: `kore/tests/w1_mister_fight_out.yml`
  (fails at its last step today). Until it lands, a deck Mister mends nothing and shows no beam.
- **Orchestrator (stint 5):** D13 and D14 are written as ruled (maps.yml `forever` / `until_qbit`). The Mister is
  fixed in its script (flies to the wounded Gardener); indoors proven, outdoors waits on lane E's item above.

- **Lane E** (0.1): the mount switch is needed (finding above). Packaging needs no change: Kore is in none of the
  release lists.
- **Lanes O and D** (0.1): `build.py --maps` calls your tools through `maps/<key>/steps.yml` (contract above).
- **Lane L** (0.8, 10.19): take the sound id blocks above (`world/source/sound_ids.yml`); write the words of
  `no_flight` and `manifest_skipped` (interim text in `directives.yml`); `script.yml` rows keyed as the baseline's
  (`voice.<key>`, `directive.<key>`, `kill.<monster>`, `enter.<map>`, `ship.<ambush>`), with `text` and `status`.
- **Lane L** (stint 2, your (1) and (2) done, on the final script): all 75 keys and 3 twins your checker lists are
  in the baseline; `tools/check_script.py` still reads only the old sections. To see them it needs
  `next_interrupted` among the directive fields, `early` twins on directives and `enter` entries, `ship.events`,
  and the `lantern` sections `events`, `places`, `surprises`, `pools` (`pool.<name>.<moment>` per `moments`, else
  `pool.<name>`), `hesper`, `cut`; a `twin: known` row counts as a twin of its key (key forms in the header of
  `directives.yml`). Then drop `new_key` where the key is in the baseline. The build refuses a script key the
  baseline lacks and skips cut clips.
- **Lane D** (0.6): `kr_p0.blv` places its proofs' rows by descriptor and calls the Lua named in
  `world/handoff/kr_p0.yml` (`calls` per proof). P5's call needs the slab's middle at the recess floor and the corner
  box in map units.
- **Lane T** (stint 2): your `art/liquids_kore.yml` does not load: "liquid 'water_kore_clear': opacity below 1
  needs a water or tar liquid of faces only" (every Kore map load prints it; `kr_p1.odm` still loads). Your rows for
  the cooked terrain layers, plants and flakes are in `deliveries.yml` and installed.
- **Orchestrator** (stint 2): mount switch: none of `build/`, `build-hesper/`, `build-xeen/` has it (above); the
  package stays in the private root until all three show `--mount-world`.
- **Lane D** (stint 2, answers): (1) `Kore.brokeIn(group)` now also sets the group's relation to the party to 0
  ("does not engage": `evt.SetMonsterRelation({group = group}, 0, 0)`, a map row that wins over the Gardeners'
  faction, as Xeen's maps use side 0 for the party), and the window's end (`Kore.spring`, also after a load inside
  the window) sets it to 4 (engage at its own range). Untested in a game by lane W: please confirm in P4 that a
  Gardener occupant stands for the three ticks and then attacks. (2) `kr_p0.blv` and `kr_rind.blv` snow
  (`weather: {always: snow, peak: 0.25}` in `maps.yml`, written into `rendering/weather/weather.yml` with their
  `hold_time: 00:00`); say if you want a chance instead of always. (3) `world.yml` `start.map` stays
  `kr_rind.blv`: your stand-in is installed in the root and is the real arrival map's place (the Lantern's arrival
  and the Dock's gate ring live there); `kr_w0.blv` is a test room, never shipped.
- **Lane P** (stint 2, answers to P's notes): (1) map id 9397 is held free for `kr_pfield.odm` (noted in
  `world/source/maps.yml`; never a row there). (2) Fault tag hints: the engine skips, in hover picking, a decoration
  with no event and no hint (`OutdoorInteractionController.cpp` near line 3760, `IndoorRenderer.cpp` line 15204), so
  an empty hint lets the hover reach the breakable behind the tag. Read in the code only so far; lane W confirms it
  in a game on `kr_w0.blv` (0.5) before it says "make them empty". (3) The type-bed hints stay P's wording.
- **Lane C** (0.8): rows 12471 and 12472 now name `kr_cull_wyrm.glb` at `scale_x: 0.45` each (the Great Cull's size
  1.2 applies once).

- **Orchestrator** (stint 3, 0.4): Vharakesh cannot be baked with today's `bake_outdoor.py` (land-shade groups: a
  cluster of 9 where 4 are allowed; log above). Whoever owns Hesper's maps must split its land-shade groups (or the
  tool's limit be revisited) before any Vharakesh change that touches its `.odm` or scene. Until then its Crown
  beacon is not a way home (Kreegfall's gate ring and Creep beacon are). The mount switch: none of
  `build/game/openyamm` (2026-12-04 22:48), `build-hesper` (11-30), `build-xeen` (12-01) has `--mount-world`
  (recheck 14:0x); the package stays in `output/kore/root`.
- **Lane E** (stint 3): `evt.PlayVoiceLine`'s drop has no return value, so a planet cannot know a remark was dropped;
  the library keeps its own estimate to decide whether a clip is spent. A return (or `evt.VoiceQueueBusy()`) would let
  it go. Small; not blocking.
- **Lane P** (stint 3): confirmed in a game (`tests/w0_tag_hover.yml`, log `output/kore/W/runs/
  w0_tag_hover_1796474510.log`): a tag with a hint answers the hover ("Fault tag"); a tag with an empty hint and no
  event lets the hover reach the breakable behind it ("Thin Hedge Panel"). Your choice: empty the tags' hints so the
  breakable's own name shows, or keep "Fault tag" (lane O saw the same on kr_p1). Your four requests are in (rows,
  `SetSprite` literals in `kore_things.lua` `Kore.showRow`, `world_items/items.yml`, the canister row).
- **Lane D** (stint 3): (1) P7's release is in (`kr_p0.blv` `until_qbit: 121060, then: {}`). (2) The Rind's sweeps
  come down at the middles of `room:rimeworks` and `room:antenna` until your `built.json` names two sites `sweep_1`,
  `sweep_2` at the arches (placement.yml `sweeps.kr_rind`). (3) `handoff/kr_rind.yml`, `kr_d01`, `kr_d02`, `kr_d04`
  now list `calls`: the Lua each of your events makes (`Kore.leakPlugged(L)`, `Kore.complete("look_down")`,
  `Kore.complete("hail")` at the great dish, `Kore.lantern("break_first")`, `Kore.broke()`, `Kore.showRow(cog,
  "kr_specimen_tube_broken")`, ...). A destroyed destructible's decorations are hidden: if the broken twin must show,
  call `Kore.showRow` and say whether it shows.
- **Lane O** (stint 3): your three requests are in the 14:06 root (P10's release, the sky's turn on 121060 for every
  held map, the delivery race); `handoff/kr_firstleaf.yml` lists `calls` (Cradles, type bed, handcars, the beacon lamp
  `Kore.beacon` with built.json site `beacon` and its cog). Sweeps on Firstleaf take their drop points from your
  built.json halts (in order) once it exists.

- **Lane D** (stint 4, 15:1x): (1) D01's icicles stand about 572 from the turrets' floor points (icicles at
  (4224, ±512), (5248, ±1152), (6272, ±512); turrets at (3968, 0) and (6528, 0)), so the 192 of your events never
  reaches a turret and bosses.md's "an icicle shot down onto a turret empties its shield" cannot happen: hang one icicle
  over each rail end. (2) Please make every icicle's broken event (the Rind's room 10, D01, D03) call
  `Kore.icicle(x, y)` with its floor point (one rule: the party within 192, the Thawed's tenth and stun, a turret's
  shield for 6 s, 40 to 80 to anything else); the Rind's today never touch the Thawed. (3) The Hail: no Rind event
  calls `Kore.complete("hail")` yet (route_slice1 calls it as a stand-in). (4) D02 and D04 names (their hand-offs'
  `calls`): sites `drawer_<b>` and breakables `index_lamp_<b>` with hooks `hook:archivist_shelves_1/2`; sites
  `orchid_bank_<n>` and breakables `orchid_bank_<n>`, each broken event `Kore.paleLadyBankBroken(N)`; place the Pale
  Lady hidden (Studio `hidden: true`) in the room's middle (she wakes with a party within 2,000, hides and strikes).
  (5) The Rind's seed canisters (2 skyseed, 4 pearl, 6 clover, 8 aimgrain) are chest `fixed_items` with
  `should_repopulate: true`: a refill brings the seeds back; seeds never come back (placement.yml `refill`).
- **Lane D** (stint 4, 17:1x, from the route's run): the Rind's poll (event 40, `evt:rind_poll`) calls
  `evt.CheckQBit(QBit(121400 + k))`, which does not exist: "attempt to call a nil value (field 'CheckQBit')"
  (`output/kore/W/runs/route_slice1_1796486759.log` line 83). Two seconds in six the poll stops there, so the hull
  leaks never blow and Look Down and the reveals of groups 13 and 14 run only in the other four. Use
  `IsQBitSet(QBit(121400 + k))` (or `Kore.isDone`-style checks of the library). Also: the real-time walk through
  D01's vestibule met the fallen D01-1 slab over the plates (stuck at (1,999, 304)); fine for a fight, said so you know
  a party can be walled into the north half until it breaks the slab.
- **Lane P** (stint 4): the orchid bank decoration needs a clip `sway` (the Pale Lady's tell:
  `evt.PlayDecorationClip(cog, "sway", "loop")`, stopped with an empty clip).
- **Lane O** (stint 4): Firstleaf's built.json: sites `h_terrace` and `h_glass` (the first sweep comes down at the
  middle of that leg); the West Lawns herd stands at its design cell (49.5, 73.5) for the first sweep's reach until
  your built.json says otherwise (say if it moves).
- **Orchestrator** (stint 4): D13 (`kr_sun_rail`) and D14 (`kr_midsummer`, "black space, no sun") give their clock
  back on 121060 as before; the Rind and D03 now never do (K-2). Say if D14 should stay night too.

## Stand-ins

- Stint 9: the flare's glow is `openyamm:fx/arcane_pulse` at the party and the Lamplighter's ride a 0.6 s
  `openyamm:fx/arc_beam` (no lamp-flare or streak effect); no Moonflower model (the click works on any decoration);
  the Husbandman attacks no faster below 15 % (no `frenzy` on its row; a balance call for wave 5); pods hatch with no
  effect; the Lamplighter's tell and the pod's hatch fall back to `fidget` until lane C's clips; D13 and D14 are
  not built (wave 4's Lua is proven on kr_w0 and the stub only).

- Stint 8: the Regard's warning ring `openyamm:fx/arcane_pulse`, its burn `mm9:explosion_sparks` and its beam
  `openyamm:fx/arc_beam` from a point 6,000 west and 4,000 up (no sound: no clip yet); the Regard's shade without the
  windbreak rows (lane O's `regard_shade`); Old Mould's feed beam the arc beam (no green one); the Seven-Crowned's
  crests do not drop (no E-6 attach/detach wiring: lane C's crest parts not named); the mill sweep turns without hurting
  (W-6); the brake lever stalls the sweep only when the map passes its mover; the Sire's rear-and-glow is its `cast`
  clip with `openyamm:fx/ember_impact`; route_slice2 still poses the party between maps; lane P's ground-item check not
  run (engine).
- Stint 7: `route_slice2.yml` sets slice 1's end by QBits and poses the party into D05 (no Firstleaf door to the
  Apiary in built.json yet); Old Share's charge breaks no fuel cell (E-3); the decks' 61 structures are still stand-in
  rows (W-9 part 3); wave 3's nine other scripts not written (their rows keep the engine AI). Retired in stint 7: the
  library's own estimate of the voice queue (now `evt.VoiceQueueBusy()` where the game has it; the estimate stays only
  for Hesper's copy on older binaries); the root's symbolic links.

- Stint 6: route_slice1 opens the chart by the console's `townportal web` (no caster in the MM6 save's party is
  assumed), then clicks Kore and Travel (M-2) as a player would; poses still replace the walks between encounters
  (into D02, D01, Firstleaf, D04 and back). Retired in stint 6: the route's posed arrival on the Rind (M-2), the
  Hail called by the route (lane D's dish poll), the first sweep's design-cell drop and the herd at z 0 (built.json's
  rail and heights.json); the indoor Sowers' missing pods (lane E: E-1 works indoors, its test was wrong; D04, D05
  and D06's Sowers root pods as written); a deck Mister that mends nothing (lane E's outdoor `evt.SetMapActorHp`).

- Continent skies: MM8's clear-to-storm list (`plansky3` ... `stormclds`) until lane T's skies.
- `missile_spawn` (the Sowers' pods) left out of `modifiers.yml` until lane E publishes E-1.
- The five missile objects fly with their like-rows' looks (no effect bindings yet).
- Every spoken line plays as text (no clip installed yet); monster rows keep their borrowed bodies' sounds; grafts
  play no implant sounds.
- Actor scripts not written: rows keep the engine AI (`NAMES.md` lists them).
- No music (`music: 0` on every map row).
- Engine fallbacks in the library: the way home refuses whenever the enemy detector is not green (S-13); a reaction
  is held back by the library's own clock, not the voice queue (10.6); `partyNear` sees only the host's party
  (CO-111); two death points, so a death in Lastleaf's area wakes on Firstleaf (S-10); Kore's shield grades with no
  `rules` block (10.18); the free window counted in deck-clock seconds (turn-based to be seen in proof P4).
- The Lantern's portrait `npc6101.png` is Hesper's `npc6001.png` (progression.md 7) until lane T paints another.
- Stint 2: the decks' rain beside the petals and leaves left out of `weather.yml` until W-4 (rain and a flake look
  at once); lines with no words in lane L's script are not said (12 cut or empty clips); the ship's lines with no
  words of their own stand in with `standing`; the choice boxes have no title or picture (S-4) and five rows ("Other
  seeds", "Further halts": S-3); the free window's relation to the party is 0 for three ticks, then 4 (untested,
  lane D's P4); the test room uses Firstleaf's site ids and bed numbers (its QBits and globals are Firstleaf's);
  type beds' texts are generic (`{label}`, `{boss}`, `{dungeon}`) where lane S wrote the Mantis example.

- Stint 3: Hesper's `beacon_home` and `gate_home` are text only until lane L's clips `hh_lantern_beacon_home` and
  `hh_lantern_gate_home` are installed (then their `sound` in `hesper_hive/world/source/directives.yml`); Hesper's
  library copy keeps the detector refusal in games without S-13; the Misters' beam is Hesper's `openyamm:fx/arc_beam`
  (no cyan beam yet); the Rind's sweeps come down at two room middles (no `sweep_<n>` sites yet); `kr_w0_blank_tag`
  is a test row (`maps/w0/binding.yml`, never shipped); reactions' clip spending uses the library's estimate (the
  queue's drop has no return).
- **0.7 done (14:4x):** Fleet Foot's own picture (the winged boot, the package's `fleetfoot01-08`) shows on the HUD of
  `kr_p1.odm` with the buff on: `output/kore/W/fleet/02-p1_fleet_foot_on.png` (before: `01-p1_before.png`; tour
  `tests/w0_fleet_foot.tour.yml`, binary 13:32, root `output/kore/root`); `tests/w0_fleet_foot.yml` passes. The
  movement icons are drawn outdoors only (the first try on kr_w0 showed none).

- Retired in stint 5: two death points (S-10: Lastleaf's area wakes at its Lock halt); Kore's shield grades with no
  `rules` (10.18); `missile_spawn` left out (E-1, outdoors); choice boxes with no title or picture (S-4).
- Stint 5: indoor Sowers (D04, D05, D06) root no pods until lane E's indoor E-1 fix; a deck Mister mends nothing (no
  beam) until lane E's outdoor `evt.SetMapActorHp`; the burst half of `w1_ambush_lines.yml` waits for Firstleaf.
- Retired in stint 4: the five-row choice boxes (S-3) and "the Lantern's Cradles topic alone" for ripe trees (S-2).
- Stint 4: the Archivist's thaw effect is `openyamm:fx/destructible/glass` and the Pale Lady's petal burst
  `openyamm:fx/healing_bloom` (no frost or petal effect yet); the first sweep drops at its design cell
  (-25,344, 13,312) and the herd's reach is measured from the herd's design cell (-20,736, 8,448), z 0, until
  Firstleaf's built.json; route_slice1 poses the party at the Web's arrival (no chart entry: M-2, S-11) and calls the
  Hail itself (no dish event yet); the Archivist's thaw rows by bank are constants in `kore_scripts.lua` (12331,
  12321, 12342, 12331).

## Spent

Nothing (no Meshy, ElevenLabs or Codex work; no `SPENDING.md` row).
