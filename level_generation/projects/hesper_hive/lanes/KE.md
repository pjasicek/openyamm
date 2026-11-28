# Lane KE: the party falls through a broken destructible (engine)

Bug from V-D1: on hh_d09.blv perch N (destructible 5) breaks under the party, but the party stays at the perch's
height. Fix in the shared indoor code; tell V-D1 (lanes/V-D1.md) when maps/d09/gen.py can drop its lake re-pose
(TODO(engine)). Work and logs: output/hesper_hive/KE/.

## Log

- 2026-11-26: probe on the old binary (output/hesper_hive/KE/probe/verh_before.log): on Verhoffin Ruins a party
  standing at the middle of slab 598 does fall after `destructible 598 destroy`. The floor queries already skip the
  untouchable faces (`evaluateIndoorFloorFace`, and `isWalkable` is false on them, so `holdFootprintSupport` lets go).
- D09 probe (probe/d09_before.log): after the break the party sinks 6 units to -518 and stays. Cause: the nest's eggs
  `deco:eggs_perch_n` stand on the perch with a collision hull (Map Studio `TRIGGER_solid_DECOR_eggs_perch_n`,
  invisible faces, cog 0, z -513..-335). `evt:perch_n_fell` hides the eggs (`hide:`), but a hidden or broken
  decoration's hull stayed solid; the party stood in it. p11's -341 is the top of that hull.
- Fix 1 (Map Studio, every map): `IndoorLowering::decorationHullCog`: a decoration with a hull that an event hides or
  shows, or that a destructible is `of`, gives its hull a cog (ids.lock `cogs`, by the decoration's id); `hide`/`show`
  also set the hull's Untouchable bit, and the destructible's `cog` is the hull's.
- Fix 2 (engine, `IndoorWorldRuntime::destroyIndoorDestructible`): the party standing on its faces is dropped at once
  (`pushPartyPosition(0,0,0)`), actors that never moved (no support face yet) are found by the floor under them, and
  resting items on its faces get a downward nudge so item physics drops them (before, they hung in the air).
- Outdoor: no ODM map has destructibles today; the outdoor support and floor queries already skip untouchable faces
  (`outdoorFaceBlocksMovement`).
- Results (logs in output/hesper_hive/KE/): new runtime test "a broken destructible drops the party, the monsters and
  the items standing on it" passes (logs/runtime_focus.log); new scenario
  tests/scenarios/mm9/destructibles/verhoffin_slab_party_falls.yml passes (regress/verh_new.log); private D09 build
  (d09build/, proot/): party on perch N falls -512 -> -896 (probe/d09_after.log). Regression: unit 3236/3236, oymap_tests
  550/550, runtime 123/127 (the 4 failures are HUD text, New Sorpigal braziers, party creation x2: unrelated); scenarios
  mm6_map_lifecycle, mm7/mm8/mm9 roundtrip, temple_of_tsantsa, celeste_fall, the 3 mm9 destructible ones, save_load:
  pass; mm6/abandoned_temple_cage_trap fails on the old build/ binary too (pre-existing).
- Told V-D1 (lanes/V-D1.md): rebuild + rebake D09, then drop the TODO(engine) re-pose. Done.
- Orchestrator checks (2026-11-26 01:15): (1) Studio parity, build-xeen's oymap vs build-hesper's, scratch copies on
  assets_dev (output/hesper_hive/KE/parity/): mm6_6d01, mm7_7d23, mm8_d20 byte-identical. Every non-Hesper indoor
  Studio project that hides/shows a decoration or breaks one (scan: parity/candidates.txt: Xeen dd07, dd08, dd13, dd19,
  fd04, x8, x9, xd16, xd25, example s6_breakwater; no LoMM or MM9 project) also builds byte-identical (parity/others.txt):
  their decorations have no collision hull. No non-Hesper map needs a rebuild or rebake. (2) Base binary: current
  source without my engine hunk in a scratch tree (KE/basesrc, KE/basebuild): HUD text, braziers, party creation
  caster classes and cage trap fail there too (logs/runtime_base5.log, regress/cage_base.log); race card passed there
  and now passes on build-hesper too (logs/racecard_hesper_rerun.log): it read a data table another session was
  editing mid-run, not my change.
- Bug 2 (dome, 2026-11-26 01:50): not a draw path. Hiding decorations already shares one path (isDecorationHidden: model
  set, collision, FX, billboards; saved spriteOverrides) and a live evt.SetSprite hid the dome. Cause: hooks asked for
  by load events (evt.CallMapHook from Hesper.map2OnLoad) wait in mapHookRequests; an outdoor map's load runs its events
  before the scene runtime and view exist, so OutdoorWorldRuntime::runMapHookRequests dropped them (or they waited for
  the next event). The curtains' collision went by load event 217's facet bits, not the hook. Fix:
  EventRuntime::executeOnLoadEvents runs the requested hooks in the load's own session (chains too, at most 64);
  OutdoorWorldRuntime::runMapHookRequests keeps requests while it has no view. Tests: unit "a map hook asked for by a
  load event runs during the load ..." (EventScriptingTests), unit 3237/3237; scenario tests/ke_crown_load_hook.yml
  fails before (output/hesper_hive/KE/dome/crown_load_hook_before.log), passes after (..._after.log); screenshots
  KE/dome/shots_reload (before) and shots_after; regressions (xeen hooks/sprites/campfire, MM6-MM9 roundtrips,
  save_load, MAW save_load, W/regression.sh): pass (KE/regress/, W/regression/summary.txt).
- Music assertion (02:30): `assert: {music_track: N}` (ScenarioRunner assertMusicTrack, loader key) reads
  GameApplication::musicTrackAt, which shares `musicAreaTrack` (game/content/ContentManifest) with the per-frame
  updateMusicArea: computed only when asked. Unit "world.yml music areas ..." passes (KE/music/unit_music.log);
  tests/ke_vharakesh_music.yml passes (KE/music/vharakesh_music.log); stone_city_inn_rest, mm7/mm9 roundtrip,
  save_load, xeen campfire, verhoffin fall pass (KE/regress/). Told V-O.
