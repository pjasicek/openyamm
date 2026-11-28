# Lane LW: Lava Walk on outdoor lava (2026-11-28)

The user (`output/hesper_hive/SP/lavawalk_user.png`, save `saves/autosave_f489857c24fa9540ada65e646a429d10.oysav`):
"lava walk not doing anything": on Kreegfall's lava with the buff on, "You are drowning!".

## Cause

Outdoor lava tiles carry the tile table's water and burn flags (`lavtyl` 0x0003, MM8's data): the party standing in lava
takes burning damage and water (drowning) damage. LavaWalk (lane KI, H-59) skipped only the burning
(`OutdoorMovementDriver::burningHere`), so a buffed party still drowned, and the status said so. Not lane HR's world
liquids file: the pre-HR binary (`HR/bin/openyamm.before` on the root) fails the same way. Indoors there is no
drowning on lava (`IndoorPartyRuntime::burningHere` skips LavaWalk first; every Hesper `lavatyl` floor has the Lava
face flag), and ichor, tar and bile are map events, untouched.

## Fix

`OutdoorMovementDriver::drowningHere`: no drowning on burning ground while LavaWalk is on. Without the buff, lava
burns and drowns as before (MM8's tile, status "You are burning!"); Water Walk still stops only the water part. Only
LavaWalk changes, so MM6-MM8, Xeen and MM9 play as before. No data change: no cook or bake.

## Tests

- `tests/lw_lava_walk.yml`: Kreegfall's Ember Sea and Vharakesh's lava (outdoor terrain), D09's and D14's lava floors
  (indoor), each without and with LavaWalk; Water Walk alone on Kreegfall still burns. Fails on the old binary at
  Kreegfall with LavaWalk (health 100 to 2 in 4 s).
- Unit test "outdoor Lava Walk keeps lava from burning or drowning the party" (`tests/GameplayRuleRegressionTests.cpp`).
- `output/hesper_hive/LW/user_save.yml` (the user's save) loads, but its god party heals to full within the 6 s with or
  without the buff, so it shows no damage either way. Health tells nothing there; lw_lava_walk is the check.
- D14's Throne (1031, 3059) hurts a party with Lava Walk and Levitate both on (probe `LW/d14_probe2.yml`): the Queen
  and her egg sacs, not the lava. The scenario uses D12 instead.

## Builds (one working-tree build, shared with lane CV)

- `output/hesper_hive/LW/build.sh`: build-hesper (game, unit, runtime tests) under `cmake_build.lock`; the new game
  goes to `LW/openyamm.new` (build-hesper keeps the old one until the install); marker `LW/build.done`.
- `output/hesper_hive/LW/build_user.sh`: then build/ (game), same lock; marker `LW/build_user.done`.
- Landed: build-hesper 11:14:41 (game linked 11:07, `LW/openyamm.new`; unit and runtime tests in build-hesper/tests),
  build/ 11:22:22 (`build/game/openyamm` in place). Both from the working tree as of about 11:00: lane CV can reuse
  them if its sources are older than that.
- Installed: build-hesper/game/openyamm = LW/openyamm.new at 11:44:38 (world_install.lock, copy and rename). No data to install.

## Checks (LW/openyamm.new on assets_dev, 2026-11-28 11:2x-12:3x; logs `output/hesper_hive/LW/logs`)

- lw_lava_walk passes (fails on the old binary). Unit 3,295/3,299: the new test passes; the 4 failures are effects,
  projectile bindings, MAW Blaster Shotgun (other lanes' working-tree data) and the known mmmerge overlays. Runtime
  138/138. Release 16/16 + MM6 smoke. Parity 24/27 (the 3 known Xeen inn shots).
- Hesper suite (`ES/LW_suite`, now 87 entries) 79/87: ki_lava_walk, k10_fonts, k10_black_pool pass; the 8 failures
  (floor_traps.py, bl_boss_corpse_loot, ki3_implant_sources, cv_cannon_spares_party, en_kreegfall/vharakesh_entrances,
  fn_pool_traps, vharakesh_route) never turn Lava Walk on, the only case the fix changes: other lanes' work in progress.
