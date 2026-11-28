# Lane FN: monsters trapped in sunken features, stranded on pedestals (2026-11-28)

User reports: "the mobs are very often getting stuck in the embedded fountains" (HS_2, save162, copy
`output/hesper_hive/SP/hs2_user.oysav`: two Brood Spawn standing in D05's Black Ichor Pool at -832, the party on its
rim); at D05 (6494, 5542) "the two mobs on the pedestals aren't doing anything, they can't move down".

## Causes

- Sunken liquid levels 64 below their room's floor (D09's warren nests 128). The indoor path planner steps up 40
  (`IndoorWorldRuntime` `stepHeight`, its `riserHeight` 80), the movement climbs 50 (`IndoorMovementController`
  `MaximumRise`): a monster that steps or drops in never climbs the 64 back out. D05's Black Ichor Pool also had a 40
  kerb, so 104 from inside. The planner's riser 80 is above the movement's 50, so it plans a way through a pool that
  the movement cannot finish (engine, not changed here).
- D05's chapel guards stood `immobile` on 96 pedestals: Wrath's Pyre-Magogs throw fire, but Pride's Drudges and
  Greed's Brood Stalkers fight hand to hand and could do nothing.

## Fixes (map sources)

- D05 (`wings.py`): the Black Ichor Pool 16 deep inside a 24 kerb (drinking stays at the rim prop), the Archive's
  channels 32 deep; Pride's and Greed's guards on the floor before their pedestals and mobile; Wrath's stay as
  sentries (they attack from there). `seams_allow.yml`: the kerb's plates at their new height.
- 32 deep (were 64): D04 Brood Nest pool; D06 the four Stomach bile pools, Liver pool, Gall black pool and bile;
  D07 the nave trough; D08 the Smelting lava channels (crucibles' `floor_height` follows), Quench troughs, Slag pits,
  Cistern black pool; D10 the Breach black pool, Coolant ichor; D11, D12 black pools (D12's pool light follows);
  D13 the Bladder black pool, Nursery and Spawning vats (their egg clusters follow), Bio-forge channels, Digestion
  Sac bile, Ballast tar (the burn timers' floor heights follow). D09 the three warren nests (were 128). D06's
  `seams_allow.yml`: the pools' edges at their new height. BL's `carries` are in every build.

## Checks

- New `tests/floor_traps.py`: joins every floor of each built dungeon as monsters move (up 40, down 100, not through
  a wall at knee or chest height, doors open) and fails on floors reachable from the party start that do not lead
  back to it, on walking monsters placed where they cannot leave, and on immobile melee monsters on a raised floor.
  Before: 43 findings on 10 maps (D04's pits passed, SP's flights); after: 0 on all 14. Run by
  `lanes/ES/hesper_suite.sh`.
- New `maps/d05/trap_test.yml` (pool, channels, the three chapels' guards) and `tests/fn_pool_traps.yml` (one pool
  each on D04, D06, D07, D08, D10, D11, D12, D13): pass on the stage, fail on the old maps (4 Brood left in D05's
  pool, 3 in D04's). D09's nests are left to floor_traps (Brood summoned in a nest never notice the party).
- Stage: seams 0 FAIL on all ten; `oymap audit --reach --solve` stage vs installed the same (D06: fewer coplanar
  warnings, today's oymap); playtests of all ten maps, D05 jump test, k10_black_pool, ki2_archive, k10_fonts pass;
  slice_route fails at "the Embers wait in her corpse" as on assets_dev (BL/CM's D01 work).

## Log

- 09:19:56 D05 installed with its bake; floor_traps, actor_prop_overlap 0, stale_bakes 0.
- 09:4x PF's actor sizes: stage tables refreshed, D05/D07/D11/D12/D13 rebuilt (blv unchanged; the scene is a bake
  source, so D05 re-baked with the rest). 11:03-12:01 bakes of the ten maps (queued on memory until 11:03).
- 12:02 PG's Kreegfall restaged: D04-D07 rebuilt, only D05's Lua changed (return 512 5632 1408, the causeway). New
  `tests/fn_d05_exit.yml` walks out of the Hall onto the causeway.
- 12:16:26 D04-D13 installed with their bakes (`output/hesper_hive/FN/install.sh`, world_install.lock). On
  assets_dev: floor_traps 0 on 14 maps, actor_prop_overlap 0, stale_bakes 0, actor_sizes.py passes; fn_pool_traps,
  fn_d05_exit, d05 trap_test, bl_boss_corpse_loot pass. D09's whelps keep 260 (DZ's row 2 s earlier; DZ rebuilds).
  Nothing cookable changed (maps and bakes only).
