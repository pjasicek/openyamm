# Decider brief, 2026-11-27 (follow-up): D-209 and D-210

Two questions the fifth pin round left open ([PLAYER_FEEDBACK_20261127.md](PLAYER_FEEDBACK_20261127.md), "Open after
the round"). One decider answers both. The rules and the answer shape are those of
[DECIDER_BRIEF_20261127.md](DECIDER_BRIEF_20261127.md) ("Rules for every decider": read-only, heavy jobs through
`tools/heavy.sh`, scratch under `output/xeen_fb/p8_decider/`, DECISION / WHY / WHO ACTS / REVERSIBLE / SUMMARY ROW).
Both questions touch shared engine code, so MM6–MM8 behaviour counts as much as Xeen's.

## The questions

- **D-209: outdoor actors walk through a decoration they touch.** Found by xeen-fb6-engine2 during D-208 (Results
  section "D-208: actors held at a wall fixture"): `OutdoorMovementController::resolveOutdoorActorMove` does not stop a
  body again once it overlaps a decoration slightly (`sphereStartsInsideCylinderOverlap` skips it), so a walker passes
  through the fixture; probes in `output/xeen_fb/p7_engine2/` (a tried copy of D-208's rule outdoors in
  `outdoor_try.patch`). Not pinned by a player. Find how MM6–MM8 treat an actor that starts a step overlapping a
  decoration outdoors (`docs/reverse_engineering/RIZIN_GUIDE.md`; `reference/OpenEnroth-git/` as behaviour reference only), how often it
  shows (monsters through trees, statues, fountains on the MM6–MM8 and Xeen outdoor maps), and the party's case.
  Decide: fix (what the rule is: push out of the overlap, refuse steps that deepen it, ...), keep (why), and the tests
  that hold it (doctest, scenarios, MM6–MM8 shards).
- **D-210: water reflections on sloped water are approximate.** The fifth round's RQ-1 fix (Results, "Outdoor agent's
  RQ-1, water without a capture"; `game/render/WaterMath.h` `WaterCaptureReach`, `WaterRenderer::prepare`,
  `OutdoorTerrainMaterials` grouping sloped water by level in steps of 32) removed the dark seams, but a sloped river
  stretch mirrors from the nearest captured plane: D4's far bank shows as a dark arch
  (`output/xeen_fb/p7_engine/water/cmp_water.jpg`). Decide: keep (it reads as water), a cheap improvement (which), or a
  real one (cost in frame time and memory; the FPS rules in `tools/PERF_PROFILING.md`), and whether it applies to every
  world. Say how a player would notice it and on which maps.

## Output

`reviews/D209_D210_DECISION.md`.
