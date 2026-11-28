# Lane KD: dungeon builder (D04, D06, D07, D05 L, D01-D03 revisions)

Owner: a Claude agent of the map-1 program (MAP1_PLAN.md). Builds each dungeon from lane K3's plan
(`maps/<key>/PLAN.md`, `plan.py`) to "playable and looks like its paintings"; owns the build-hesper rebuild and the
opt-in liquid `scale`/`crust` engine change K5 asked for.

## State

2026-11-25: engine done (rebuild + liquid scale/crust); D04 built and installed, in its look rounds; D06 generator
validates and builds; D07 delegated to a KD sub-agent (same kit, same scripts). Heavy slots are congested (K7's
Blender jobs): map builds and bakes wait in the tools/slot.sh queue.

## Order

1. D04 Spawning Pits  2. D06 The Gullet  3. D07 Ossuary of the Eaten  4. D05 Hall of Sins to an L
5. D01-D03 revisions (REVISION_D01_D03.md) and K5's remaining texture-share rooms.

## Look rule (beyond K5's numbers)

MM6 Hive pattern: purple-black chitin girders and triangle plates dominant, red flesh only as framed infill panels,
basalt at the base, ribbed ceilings, varied heights, niches; no texture over about 45 % of a room's wall area.
Paint-over loop on 2-3 key rooms per dungeon (block out, capture, Codex paint-over keeping geometry, build to it).

## Done

- **Engine.** build-hesper rebuilt with K1's ODM v2 (12:08); slice route passes, 162 steps
  (output/hesper_hive/KD/route/rebuild1/route.log). Opt-in lava `scale` and `crust` in liquids.yml (LiquidTable,
  MapAssetLoader liquid textures, IndoorRenderer batch -> water vertex layer/shoreline, fs_indoor_water +
  liquid_surface.sh `lavaCrustCover`); only lava faces, validated ranges; unset = the old expression exactly (no
  shipped liquid sets them). Unit test "lava pattern scale and crust are opt-in..." (11/11 liquid cases pass).
- **Kit** `maps/kit.py`: door_spans (where each opening sits on each wall), hive_bays (waisted chitin piers with bone
  flanks as platforms, girder-framed flesh panels, girder frieze, all clear of openings), rib_vault (raised hipped
  vault with bone ribs springing from the piers), dome_ribs, ngon_piers (stepped on slanting sides), horn, arch.
- **Liquids** (art/liquids_hesper.yml): hh_ichor (crimson-red lava kind, scale 0.5, crust 0.3), hh_bile (yellow-green,
  crust 0.45), hh_tar (black tar). bake.py: ICHOR/BILE emitters, d04 profile; MAP_KEYS/choices take d04, d06, d07.
- **World rows** (world/source): maps.yml 9214, 9216, 9217 with slots; monsters.yml families brood (10080, Brood
  Mother 10089), crawlers (10090), eggs (10100, burnable), bloats (10110), ganglia (10120, shield link; Gullet Maw
  10129 requires_link, Ward grade), gloamers (10130), pitlords (10140, Ossuary Tyrant 10149). Factions updated.
- **Stand-in bindings** level_generation/creatures/hh_standins_kd/ (make_binding.py writes binding.yml): see below.
- **D04** maps/d04/{gen.py, project.yml, tour.yml, playtest.yml}: 20 rooms (16 plan rooms + 4 egg niches),
  4,001 faces; paint-overs output/hesper_hive/KD/paint/d04/ (descent, hall, nest).
- **Scripts** output/hesper_hive/KD/: rebuild.sh, route.sh, cycle.sh (gen, validate, build, bake, capture, metrics,
  contact sheet), capture.sh, playtest.sh, paint/make_brief.py (Codex paint-over briefs keeping the geometry).

- **D06** maps/d06/{gen.py, project.yml, tour.yml, playtest.yml}: 28 rooms, 5,665 faces; the Cardia's floor hole
  swallows into the shaft; ganglia (shield links) cut, the Maw, Pylorus, coil with the secret Diverticulum, the spit
  vent. Paint-overs output/hesper_hive/KD/paint/d06/ (throat, stomach, Maw).
- **Sub-agents** (same kit and scripts): D07 Ossuary (maps/d07), D05 L (maps/d05, slice route and d05 playtest updated
  for the pyres by that agent).
- **Fixes to shared tools (2026-11-25 13:20-14:20):** the game quits on an actor binding whose model is not installed
  (GameApplication.cpp ~11248), which K7's early binding.yml files caused for every map with their monsters:
  world/tools/build_world.py now leaves such a binding out (warning), and hh_standins_kd keeps the stand-in until the
  model file is in the root. Pod stand-ins carry attack clips (the engine reads them for attacking rows) and no
  `animation` block (a partial one fails on missing keys). Map 9215 got slot 3 (HH Brood). Sin-Harvester row 10148
  (last family, so no placed-name id moved). build-hesper rebuilt again at 14:15 for main's Party.cpp change.

## Results (2026-11-25 evening)

- **D04 Spawning Pits**: sheet output/hesper_hive/review/calibration/kd-d04.jpg (paint-overs left, game right; metrics
  log output/hesper_hive/KD/logs/kd-d04-metrics.txt): tour 12/12 pass the indoor targets (a8). Scenario
  maps/d04/playtest.yml: hatch waves, secret vault, catwalk, nest waves, Mother's seal, hoard all pass; the acid
  channel now clears by height in the burn timer (a step on a floating platform's top never fired; a9 run).
  Texture share: 13/20 rooms over 45 % (chitin 52-58 % in the hall, bridge, cells; the egg niches are 100 % membrane).
- **D06 The Gullet**: sheet kd-d06.jpg (metrics logs/kd-d06-metrics.txt): tour 9/12 (throat 24.3 mean, liver 22.5,
  gall sat 0.47, tongue pool_std 6.6). Scenario passes (playtest/q7: swallowed, retching crawlers, four ganglia,
  sphincters, Maw, Pylorus, coil, secret Diverticulum, hoard, spit vent). Audit: only K10's two global harvester
  events (64121/64122) unbound and coplanar rib ends. K7's Ganglion (512 high, cords to the ceiling) needed taller
  node rooms (liver/gall nodes ceiling -576) and no `above_floor`.

- **D07 Ossuary of the Eaten** (sub-agent, finished by the lead): sheet kd-d07.jpg; tour 12/12 pass (c9); texture
  share 1/23 rooms over 45 %; scenario passes (playtest/r9: doors, tar plates, lever and Sternum Gate, Gloamers
  rising, the Heart, the Tyrant, loot). Ward II bit moved off 120006 (Burn the Pods' done bit) to qbits.ward2
  120070 (directives.yml); Hesper.wardBroken(n) now sets a Ward bit without a Directive (hesper_common.lua, targeted).
  Open: the Tyrant has no behaviour that drops his Ward shield when Ward II breaks (K10/W, as high_pyre.lua); skull
  props, hh_ossniche (T) missing.
- D04 scenario passes after routing its return walk round the pool (playtest/p11).

## Next

1. D05 from its sub-agent (D05: route blocked upstream by the Web beacon now landing in K9's Kreegfall).
2. D04/D06 texture share: chitin piers + plates still over 45 % in the big rooms; bile/ichor pools read flat.
3. D01-D03 revisions (REVISION_D01_D03.md) and K5's remaining texture-share rooms: not started.

## Stand-ins (H-47; also logged in STATUS.md)

All in level_generation/creatures/hh_standins_kd/binding.yml (generated; K7 removes a family from make_binding.py
when it binds its own, else build_world.py fails on a descriptor bound twice): HH Brood A-D and Brood Mother =
hh_cinderling (scales 122-365); HH Crawler A-C and HH Gloamer A-C = hh_hound without armour (hound_a/ashjaw/hound_c);
HH Egg Cluster A, HH Bile Bloat A-C, HH Ganglion A, HH Gullet Maw = hh_spawn_pod_actor (scales 37-123); HH Pit Lord
A-C = hh_overseer (ov_a, 167-178); HH Ossuary Tyrant = hh_overseer Vharg skin (211).

## Open questions (option taken)

- Step events on whole rooms with low blocks break `oymap build` (missing node TRIGGER_roomtop_*): used floor plates
  instead (Studio bug for K1S/c7, not fixed here).
- Ichor colour: the approved ichor painting (two_maps/art2/ichor_pool.png) is crimson; a crimson emitter turned the
  chitin pink in the bake, so the ichor glows red-orange (235, 52, 36) and its bake light is orange.
- Cask and Black Ichor Pool clicks call `Hesper.drinkCask(stat, key)` / `Hesper.blackIchorPool()`; the hooks are
  K10's and not written yet, so the scenarios never click them.
- Egg clusters' fire weakness: the table has no negative resistance; fire 0 (full damage), everything else 50.

## Requests

- **K10:** `Hesper.drinkCask(stat, key)` (+4 to the clicking member, once per key; the cask decoration's overlay state
  0 after), `Hesper.blackIchorPool()`, `Hesper.wardBroken(2)` for D07, Directives Crack the Clutch / Cut out the
  Gullet / Second Ward / the Tyrant with `d04_cleared` 120034, `d06_cleared` 120036, `d07_cleared` 120037; the ward-II
  bit (KD uses 120006 as proposed by K3).
- **K7a/K7b:** the rows above are yours to bind; delete the family from hh_standins_kd/make_binding.py and rerun it
  when your binding lands. Egg Cluster descriptor is `HH Egg Cluster A`, ganglion `HH Ganglion A`.
- **K1S (Studio):** the TRIGGER_roomtop step-event failure above.
- **Orchestrator:** the three Hesper heavy slots are saturated (30+ queued jobs, mostly K7 Blender); one map
  build + bake + capture cycle takes 60-90 minutes of queueing.
- **K7a/K7b:** bind a model only once it is installed (build_world now leaves it out until then; the game quits on a
  missing actor model).
