# TY

Lane TY of the Hesper program (2026-11-27): "the tyrant is invulnerable?" (save OEATEN_1), "the gloamers can climb
stairs up" (OEATEN_2), and the user's follow-up: a visible link from each Ward source to its boss, an inspectable Heart.
Lane files outside the project: `output/hesper_hive/TY/` (bin/, logs/, runs/, proot/, captures/, review/, gloam/).

## Status for the orchestrator

- 22:3x unit tests (MK's question): of the four failures MK saw, three were TY's work in progress and are fixed in
  TY's tree: EffectDefinitionLoader (the effect count, +1 for `openyamm:fx/ward_link`), EnergyShield (TY's new
  ward-link test expectations), PathMap (TY's new stair test before the planner fix was complete). The fourth,
  ScriptedMapRegression "mm6 remaining mmmerge delta overlays", is the known MM6 MMMerge failure, not TY's. Focused
  rerun after the fixes: 138/138 (ward, effects, path map, destructibles, shields, pathfinding).

- 23:1x "damage_actor expected refused but applied" (campaign step 317, vw_bosses, slice_route, d05_playtest): TY's
  first ripple change reported an ignored hit on an invulnerable boss as absorbed (= landed). Fixed in the tree at
  22:5x (`applyActorShieldHit` ripples and still returns a refused hit); any build of the tree since then has it
  (TY/bin/openyamm.new 22:59). Not D05 data: D05's heart edit has been in d05/gen.py since 22:4x ("TY: D05 done").

## Findings

- **OEATEN_1 (the Tyrant):** Ward Heart II stood (destructible 1 at 1000/1000, QBit 120070 unset, map var
  `ward_down` 0). The Tyrant's Ward shell was up (147 546 / 147 546, MAW-sized). The mechanism worked: breaking the
  Heart on that save set the QBit, `ossuary_tyrant.lua` suspended the shield and cleared `setInvulnerable`, and he took
  damage (`TY/probe2.yml`). Lane ES's flat-shield change did not touch it. The cause was readability: hits were
  swallowed by `setInvulnerable` before the shield (no ripple, no sound), nothing tied the Heart to him, the arrival
  text did not say he could not be harmed, and with a hostile in blow reach an attack aimed at the Heart struck him.
- **Other Wards:** the High Pyre (D05, `high_pyre.lua`, QBit 120005) and the Conductor (D10, `conductor.lua`, 120071)
  use the same rule; the Hierarch (D13), the Gullet Maw (D06) and the Hive Queen (D14) are `requires_link` shields fed
  by actor emitters (conduits, ganglia, egg sacs). None was broken.
- **Campaign route:** both routes break the Hearts with `destructible N destroy` and then `clear_hostiles` (a debug
  kill), so they never hit a Ward boss. `tests/ty_ward_bosses.yml` now breaks Ward II by damage and kills the Tyrant
  with damage.
- **OEATEN_2 (the Gloamers):** reading "they cannot climb the stairs up". The path planner rejected D07's 45-degree
  flights (32 risers on 31 treads) for any body radius over 44: the low probe's riser allowance (80) was below what a
  sphere reaches a radius ahead on such a stair, and the upper-body contact probe stopped at the risers. Tier A
  Gloamers in the tar never planned a way up; the movement itself could climb. Two Gloamers in that save still idle at
  their spawn (4486, -930): they never notice the party (no target; the ledge hides it), a separate design point for
  D07's tar spawns (lane BT), not the stairs.

## Changes

- Engine (shared): `GameplayWardLink.h` (new), `GameplayActorShields` (`appendWardLinks`, `wardSources`,
  `rippleRaised`), `MonsterShields` (`link.beam`), `IGameplayWorldRuntime` (`wardLinks`, `actorWardSourceNames`,
  `worldObjectInspectState`), `IndoorWorldRuntime` (destructible ward links, inspect, ripple when invulnerable),
  `OutdoorWorldRuntime` (ripple), `IndoorMapData`/`IndoorSceneYml` (destructible `title`, `description`,
  `ward_link`), `WorldFxSystem::syncWardLinks` (+ `GameApplication`), `IndoorGameView` (right-click on a map object),
  `GameplayUiController` + `GameplayPartyOverlayRenderer` (object popup with a bar, "Warded by ..."),
  `GameplayActionController::crosshairDestructibleOverridesFallback` (a warded fallback loses to the crosshair's
  destructible), `PathMap::traceWalkBody` (riser allowance at least radius + step; upper probes pass climbed risers).
- Effect: `assets_dev/engine/effects/authored/library.yml` `openyamm:fx/ward_link` (in place since 22:3x; unused by
  the old binary).
- Map Studio: objects.yml destructible `title`, `description`, `wards: {group, beam}` (IndoorLowering, IndoorBuild,
  objects.schema.json); `openyamm-studio/build-hesper/oymap` rebuilt 22:0x; oymap_tests 565/565.
- Data: `world/source/monsters.yml` link `beam` on the Queen's egg sacs, the ganglia and the Throne Conduits
  (shields.yml not regenerated yet: build_world.py stops on another lane's world.yml `map_entrances`). Map sources:
  d05/gen.py, d07/gen.py (Heart, ledge text), d10/gen.py (BT carried it). D13 none.
- Tests: unit (EnergyShield ward links and ripple, IndoorDestructible ward_link parse, PathMap D07 stair, crosshair
  rule, effect count 260), scenario `tests/ty_ward_bosses.yml`.
- Docs: devdocs/ENERGY_SHIELDS_AND_RELATIONS.md ("Ward links", "Invulnerable bosses ripple"),
  devdocs/INDOOR_DESTRUCTIBLES.md ("Inspect and ward sources", "Aiming").

## Checks

- Unit 3294/3295 (only the known MM6 MMMerge case), runtime 130/130, Studio 565/565.
- Reachability (D07, `TY/gloam/tier_*`): every Pelvis flight now plans for tiers A, B and C (before: none).
- `ty_ward_bosses.yml` passes on TY's root and binary.
- Review page: `output/hesper_hive/TY/review/index.html`.
- 23:2x Hesper suite on TY's root (`TY/suite/summary.txt`): the refused-hit failures (vw_bosses, slice_route,
  d05_playtest) were TY's first ripple change; rerun with the fixed binary: vw_bosses and d05_playtest pass
  (`TY/rerun/`). Other failures are other lanes' pending installs: mk_entrance_markers (MK), st_stairs and d04 (SP's
  stage), d03 (BT's locker), actor_prop_overlap (map audit). Regression smoke MM6-MM9/Xeen 12/12 with TY's binary.
- Still running: slice_route and ty_ward_bosses rerun (`TY/rerun/`), then both campaign routes on TY's root
  (`TY/run_checks.sh`, results in `TY/logs/checks.txt`, binary `TY/bin/openyamm.check` = openyamm.new 22:59).

## Install (waiting for the orchestrator's go; HR holds)

1. Binary: `TY/bin/openyamm.new` (22:59) into build-hesper (copy and rename). The shared build-hesper since SP's
   22:29 relink carries TY's first, buggy ripple change; any later build of the tree has the fix.
2. `world/shields.yml` (regenerated, only the three `beam` keys differ; the old binary ignores them) into
   assets_dev/worlds/hesper/shields.yml.
3. D05 (SP), D07 and D10 (BT) builds after step 1: their scenes carry `title`/`ward_link`.

- **23:21:18 shared install** (`TY/install_shared.sh`, world_install.lock + locks/build.lock): build-hesper/game/openyamm (= TY/bin/openyamm.new 22:59) and assets_dev/worlds/hesper/shields.yml (the three link `beam` keys). "binary installed" written in MAP_OWNERS.md.

- 23:4x D05 cage (the user: "this one doesnt get blocked?"): the rib cage around Ward Heart I took the pick ("Ward Heart rib cage") and 8 of 12 arrows (`TY/cage/sweep.yml`); the High Pyre's Ward itself held (refused, ripple, "Warded by"). d05/gen.py hangs the cage over the Heart as BT did in D07 (height 400, the Heart no longer inside). Scratch build on TY's root: 7 of 12 hit (the rest blocked by the High Pyre), hover "Ward Heart" (`captures/d05_hung/`). build/ rebuilt 23:26 under cmake_build.lock.
- 23:4x d05/playtest.yml step 42: the "iron rib catches the southwest bolt" assert replaced (the hung cage leaves that line open: the bolt now reaches the Heart). tools/gen_campaign.py rerun (campaign_route.yml picks that up, plus BT's D03 cabinet and SP's D04 steps already in their playtests; map2 unchanged). Final scenarios on assets_dev with build-hesper: slice_route, ty_ward_bosses, d05_playtest, vw_bosses, actor_prop_overlap all pass (TY/final/summary.txt).
- 00:20 both campaign routes pass on assets_dev with build-hesper (TY binary): full (regenerated, 2130 steps, V-Q/campaign/full.1795819702.log) and map2 (1376 steps, map2.1795819654.log). TY done.
