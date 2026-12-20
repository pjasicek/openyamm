# D-209 and D-210: outdoor actors through decorations, reflections on sloped water (decider, 2026-11-27)

Brief: [DECIDER_BRIEF_20261127b.md](DECIDER_BRIEF_20261127b.md) (rules and answer shape from
[DECIDER_BRIEF_20261127.md](DECIDER_BRIEF_20261127.md)). Both are shared engine code: MM6–MM8 count as much as Xeen.
Read-only work, all under `output/xeen_fb/p8_decider/` (released game `build-xeen/game/openyamm` of 2026-11-27 04:56,
assets_dev, `tools/heavy.sh 6` for game runs, `4` for Python).

## D-209: outdoor actors walk through a decoration they touch

### What was measured

- **It happens to every outdoor walker, not only at wall fixtures.** Probe `sc/oute3_tree_bandit.yml` on MM6's oute3
  (New Sorpigal's meadow): an immortal party 700 south of a lone `6tree01` (radius 96, at (-10480, -11168)), a Bandit
  (258, radius 52) spawned 600 north of it, the trunk on the line between them. Every 0.5 s (`runs/*/run.log`,
  `sc/trace.py`): the bandit's axis distance from the trunk went 360, 136, **30** (inside a 96 trunk), 216 on the far
  side; it walked through in about 1.5 s. Offset 40 (`sc/oute3_tree_bandit_off40.yml`): it kept x = -10440 the whole
  way, axis distance 124 at its closest, no deflection at all. **The party is stopped**: `sc/oute3_tree_party.yml`
  (`walk_to`, `plan: false`) halts it at 134 from the axis (96 + 37 + 0.5) until the walker steps aside.
- **Why.** `OutdoorMovementController::resolveOutdoorActorMove` moves an actor exactly to the contact
  (`adjustedMoveDistance`, no `ClosestDistance` back-off; the party backs off 0.5). The next sweep starts at the
  combined radius; when rounding puts it a hair inside, `sphereStartsInsideCylinderOverlap` makes
  `collideOutdoorWithDecorations` and `collideOutdoorWithSpriteObjects` skip that collider, and the rest of the step
  and every later one go straight through. The skip dates from 2026-05-19 (95efd4d0c8). Since 2026-10-04 (856f27d96a)
  `findContactDistance` already answers the overlap the right way (touching or inside: a move inward is stopped at 0,
  a move away or along is free); the skip now only hides that answer. Actor-against-actor collision has no skip and
  works.
- **A second bug in the same function.** In `collideOutdoorWithDecorations`' `collideOnce` lambda, the two `return`s
  after `collideSphereWithCylinder` (no hit, or a hit not nearer than the best so far) leave the whole decoration loop:
  the first decoration in the sweep box that misses ends the search, and a later one on the path is never tested. It
  hits the party too. `collideOutdoorWithSpriteObjects` (a per-object lambda) and `collideOutdoorWithActors`
  (`continue`) are right.
- **How much of the world** (`census/deco_census.py`, `census/census.txt`; colliders as `shouldSkipDecorationCollision`
  decides, engine and Xeen rows): MM6 15 outdoor maps, **6,105** blocking decorations; MM7 13 maps, 3,316; MM8 14
  maps, 6,233; Xeen 13 maps, 10,636. Every one is walked through. Decorations standing within one sweep box of another
  (the early-return bug; body 40, step 16): MM6 20, MM7 24, MM8 286 (out03's stalagmites 216), Xeen 486 (D2 253).
  Gaps narrower than 120 between neighbours (`census/gaps.py`): D2 161 pairs, MM8 out03 329, MM6 outc3 2, MM7 out10 12.
- **MM6–MM8.** `MM8-Rel.exe` (SHA-256 5326d564…, the guide's binary): the decoration helpers `0x46e645` (a pid list,
  type 5: outdoors) and `0x46e474` (a sector's list: indoors), like the actor helper `0x46e143`, accept a collider when
  the lateral distance is within the combined radius and the forward projection is positive, and take the move as
  forward − sqrt(R² − lateral²) **clamped at 0**: a body inside a decoration moving toward its axis does not move; one
  moving away is not hit. No push-out. Response: the actor turns away from the decoration (OpenEnroth's ODM actor
  branch, behaviour reference only). OpenYAMM indoors already does this (`IndoorCollisionPrimitives.cpp`, the
  `horizontalC <= 0` branch with the tangent tolerance from XD-14's kennel pit).
- **D-208's corner then appears outdoors.** Once decorations stop outdoor actors, a wall fixture beside a BModel wall
  can hold a walker as indoors. xeen-fb6-engine2 wrote the outdoor port of `roundColliderDetour` already
  (`output/xeen_fb/p7_engine2/outdoor_try.patch`) but could not prove it while the skip let walkers through.

### DECISION

Fix it in the engine, the MM6–MM8 rule, for actors and the party, every world:

**A decoration or sprite object never lets a step take a body deeper into it. A body that touches or overlaps one may
move away from it or along it, not toward its axis. Nothing pushes it out.**

In `game/outdoor/OutdoorMovementController.cpp` (A1):

1. Delete the `sphereStartsInsideCylinderOverlap` skips in `collideOutdoorWithDecorations` and
   `collideOutdoorWithSpriteObjects`, and the function itself if nothing else uses it.
2. `collideSphereWithCylinder` handles the touching/inside case itself, before `findContactDistance` (which faces and
   edges share, unchanged): with `c <= 0`, no hit when `b >= -CollisionEpsilon * combinedRadius` (away or along, the
   indoor tolerance), otherwise a hit at distance 0; the vertical overlap test and the contact point as now. Actor
   colliders take the same tolerance.
3. In `collideOutdoorWithDecorations`' `collideOnce`, the two `return`s inside the loop become `continue`.
4. Apply `outdoor_try.patch`'s `slideIntoFixtureCorner` (without its `D208DBG` lines) in the same change: an actor whose
   slide along a decoration or sprite object leads into a BModel wall too close to the collider for its body goes
   round the collider's far side, every step, as `roundColliderDetour` indoors.
5. Head-on: if the head-on scenario below holds the bandit more than 10 s against the trunk, the slide after a
   decoration or sprite-object hit takes at least 1/8 of the step's horizontal speed (the floor the face response
   uses) along the tangent on the side of the body's offset from the collider's axis, the actor index's parity on an
   exact tie. Not otherwise.

No data changes, no map rebuilds, no decoration rows changed. The actor's missing 0.5 back-off stays as it is (it
changes every face response; not needed for this rule).

**Tests** (fail on the 04:56 game, pass after):

- Doctests in `tests/OutdoorPathfindingBuilderTests.cpp`, beside D-208's:
  - "an outdoor actor walking at a decoration stops at it and goes round it": collider radius 96, body 52 × 162, way
    at 300 straight at the axis from 600 (0.5 and 40 off the axis), 60 steps of 0.1 s; at no step is the body's axis
    distance under 96 + 52 − 1, and the 40-off walker ends more than 300 past the collider.
  - "a body inside a decoration may leave it but not go deeper": start at axis distance 100; a step toward the axis
    leaves it at 100 − 0.5 or more, a step away gains, a tangent step moves 90 % or more of its length. For an actor
    (`resolveOutdoorActorMove`) and the party (`resolveMove`).
  - "a decoration behind another in the sweep box still stops the body": decoration 0 beside the path (bounding boxes
    overlap, no hit), decoration 1 on the path; actor and party stop at decoration 1.
  - D-208's "an outdoor actor walking into the corner of a wall and a wall fixture gets as far as without the fixture"
    keeps its assertion (it now passes through the detour, not through the fixture); its comment says so.
- Scenarios: `tests/scenarios/mm6/outdoor_actor_tree_oute3.yml` from `p8_decider/sc/oute3_tree_bandit.yml` and
  `_off40.yml`: the Bandit head-on and 40 off; every 0.25 s for 12 s `actor_visible: {far: {x: -10480, y: -11168,
  min_distance: 146}}` (96 + 52 − 2), then the bandit within 300 of the party by 20 s. A Xeen one,
  `tests/scenarios/xeen/outdoor_actor_d2_mushrooms.yml`: a D2 walker driven through the densest stand (`mushrm01` at
  (8928, -13280, 1182) with two neighbours under 60 apart; `census/gaps.py` lists more) gets past within 30 s and never
  inside a collider's radius. Both into `tools/xeen/regressions.sh`.
- Shards: unit tests; `tools/xeen/regressions.sh`; the MM6–MM8 shard D-208 used (`output/xeen_fb/p7_engine2/shard.sh`,
  92 scenarios, old game vs new): no new failure. D-208's three `fixture_corner_*` scenarios,
  `xd14_kennel_pit_monsters_leave.yml`, `mm6/goblins_mixed_close_in.yml` pass.

**Fallback, only if the shard or the D2 stand shows an actor held over 10 s between two colliders:** extend the detour
to a slide that leads into a second round collider (go round the pair's outer side). No per-map data changes for it.

### WHY

- The outdoor skip makes every decoration on 55 outdoor maps (about 26,000) passable for monsters, in every world:
  monsters walk through trees, statues, fountains and rocks, and a player cannot put a tree between the party and a
  melee monster. With 3D trees it is plain to see. MM6–MM8 block it (`0x46e645` clamps the move at 0), and OpenYAMM's
  indoor movement and its outdoor actor-against-actor collision already follow the same rule, so this joins them; the
  party is already stopped and keeps that.
- "Refuse steps that deepen the overlap" is the original's rule and needs no new state. Rejected: a push-out (the
  comment above `resolveActorCylinderOverlaps` says why: it can put a body through a nearby wall; the original has
  none); giving actors the party's 0.5 back-off (OpenEnroth does it, but it changes every face response, and step 2
  alone removes the cause); MM8's "turn away" velocity (the slide gets round a trunk better, and it matches the indoor
  answer and D-208); keeping it (it is a bug, not a choice).
- The early `return` is a plain bug (the other two collider loops do it right) and lets the party through too in
  dense stands (D2, out03).
- The D-208 port must land with it: D-208 found that MM6's wall fixtures hold walkers indoors; outdoors they would now
  do the same.
- Risk: walkers held in front of a gap narrower than their body (D2 161 pairs, out03 329, MM6–MM8 elsewhere a
  handful). The original holds them too; the scenarios measure it and the fallback is named.

### WHO ACTS

A1 (engine): steps 1–5, the doctests and two scenarios, half a day with the shards. Orchestrator: the scenarios into
`regressions.sh`, a line in the MM6–MM8 merge notes ("outdoor actors no longer walk through decorations").

### REVERSIBLE

Yes (a code change, no data). Confidence 80 %.

### SUMMARY ROW

`| D-209 | 2026-11-27 | Outdoor actors walk through a decoration they touch (decider) | Engine bug in every world (MM6 oute3 probe: a Bandit through a 96 trunk at 30 from its axis; 26,290 blocking decorations on 55 outdoor maps; the party is stopped). MM6–MM8's rule (MM8 0x46e645 clamps the move at 0): a decoration or sprite object never lets a step go deeper; away or along is free; no push-out. OutdoorMovementController: drop the sphereStartsInsideCylinderOverlap skips, collideSphereWithCylinder's inside case with the indoor tangent tolerance, the early returns in collideOutdoorWithDecorations become continue, D-208's outdoor detour (outdoor_try.patch) in the same change; head-on minimum tangent only if needed. Doctests (stop and round, inside may leave not deepen, decoration behind another; D-208 guard kept), scenarios mm6/outdoor_actor_tree_oute3 and xeen/outdoor_actor_d2_mushrooms into regressions.sh, MM6–MM8 shard no new failure. 80 %. Detail: reviews/D209_D210_DECISION.md | A1; orchestrator (regressions) |`

## D-210: water reflections on sloped water are approximate

### What was measured

- **Where sloped water exists** (`water/water_census.py`, `water/census.txt`; terrain water tiles from
  `tools/terrain_materials.py`'s tile and height readers): **no MM6, MM7 or MM8 outdoor map has a sloped water cell**
  (42 maps, every water cell flat). Xeen: D2 55 sloped cells (27 groups of 32, plus 11 flat levels from 896 to 2432),
  D4 27 (15 groups, 3 flat levels, 1056 to 2272), X4 7 (1 group). Off-level flat water a capture can serve within the
  160 reach also exists on MM6 outa3 (0 and 96) and outb3 (0 and 128); MM8 out01 has four levels, MM7 7out02/7out04/
  7out13/out14 and MM8 out03/out08 two far apart.
- **What the arch is.** `fs_water.sc` samples the capture through the reflected view-projection (`waterReflection`,
  `u_waterReflectionMatrix`). For water at the capture's plane that is the pixel's own screen position. For water Δ above
  the plane it is the screen position of the point 2Δ below it: content near the water's own distance (its banks) still
  lands right, but the sky lands off by about 2Δ/d radians. D4 p9 (`p7_engine/water/cmp_water.jpg`, bottom right): the
  climbing stretch, Δ up to 160 about 1,500 away, is off by about 12°, so it shows the mirrored bank (the brown arch)
  where the sky belongs. Sampling at the pixel's own position instead would get the sky right and put the banks 2Δ off
  instead: neither is right at that Δ and distance.
- **The fallback.** Water without a capture draws `u_waterSkyColor` (the sky preset's flat `WaterSky` × brightness), the
  colour RQ-1 measured as much darker than the captured sky. That difference made F78's seams, and it would come back
  at any boundary where a capture stops.

### DECISION

A cheap improvement in the shared water shader, every world. Pixels change only where a capture serves water off its
plane, or where water has no capture while reflections are on under the Enhanced sky.

1. **The capture fades out with its error.** A new uniform `u_waterReflectionPlane` (x: the capture's plane height,
   y: 1 when water reflections are on this frame, zw 0) is set in `WaterRenderer::submitSurface` (and
   `renderBillboard`, x 0). In `waterReflection()` (`game/shaders/water_surface.sh`) the capture's share is
   `coverage × (1 − smoothstep(0.02, 0.05, |Δ| / d)) × (1 − smoothstep(96, 160, |Δ|))`, with
   Δ = `worldPosition.z − plane height` and d the camera's distance to the pixel. At the plane Δ is 0 and nothing
   changes; at the reach (160) the share is 0, so a served group meets an unserved one without a seam.
2. **The fallback is the sky the capture would show.** In `fs_water.sc`, when y is 1 and the sky is Enhanced, the
   fallback passed to `waterReflection` is the sky pass's own base colour in the mirrored direction:
   `skyLinearToDisplay(skyGradientLinear(r))`, r the view direction mirrored on the wave normal, `r.z` clamped to 0 or
   more (no clouds; same brightness). Classic sky and reflections off keep `u_waterSkyColor.rgb`, so the look with
   reflections off is unchanged. The fallback's wave shading (the `u_waterParams.y < 0.5` branch) stays.
3. `WaterCaptureReach` (160), the two-capture budget and `OutdoorTerrainMaterials`' 32-step grouping stay as they are.
   Indoor water (`fs_indoor_water.sc`) gets the uniform for the shared function with its plane, so nothing changes there.

**Tests.** `game/render/WaterMath.h` gets `waterCaptureShare(float surfaceZ, float planeZ, float distance)` with the
four thresholds as named constants (the shader's literals cite them in a comment). Doctest "a water capture's share is
whole on its plane and falls with the angle its plane's offset makes, to none at the reach (D-210)": Δ 0 at any
distance 1; Δ 160 at 1,500 0; Δ 32 at 3,000 1; Δ 160 at 10,000 0 (reach); Δ 128 at 10,000 a half. Captures before/after (HUD off, the poses in
`p7_engine/water/after_d4.yml` and `after_d2.yml`): D4 p9, D2 p1/p2/p4, X4's rapid, MM6 outa3 and outb3 beside the
pools at 96/128, MM7 7out04's lake at 1024, MM8 out01; D4 p9 with `video.water_reflections=false` identical before and
after. Pass: no arch on D4 (the climbing stretch shows sky tones), no straight-edged seams on D2/D4, sea and lake views
at their capture's plane unchanged but for animation noise. Frame time: D4 p9 pose, two `tools/run_game.sh --visible
--warmup 5 --seconds 12` runs per binary on a quiet machine (`tools/PERF_PROFILING.md`), median FPS within 2 %; no new
textures, no memory.

### WHY

- How a player notices it: on D4, looking up the Snow River from the bridge and the lake (pin p9's pose), the stretch
  that climbs toward the horizon mirrors a brown arch under a dark band where the sky should be. On D2 the same along
  the Glimmerbrook where it steps down the hill. X4's 7-cell rapid is too small to see. No MM6–MM8 map has sloped water;
  their change is limited to off-level pools in reach (MM6 outa3, outb3) seen up close, and water left without a
  capture (MM8 out01's third and fourth lakes), which turns from the darker flat colour to the sky's.
- Keeping it was rejected: the arch is a wrong picture (land where the sky is) at a pose a player already pinned. The
  per-pixel fade is cheap (a few ALU instructions per water pixel, one uniform) and also removes the darker fallback
  that caused F78's seams.
- Rejected, the real fixes: more captures (each is a whole reflected world pass, and D2 alone has 11 flat levels and 27
  sloped groups); screen-space reflections for water (a ray march per water pixel and history edges, for 89 cells);
  Map Studio river levels on D2 and D4 (rebuilds and bakes, and water away from the capture still needs a fallback);
  sampling at the pixel's own screen position (right sky, banks 2Δ off).
- Every world, because the rule is generic and is a no-op where water lies on its capture's plane.

### WHO ACTS

A1 (renderer): uniform, shader, `WaterMath.h` helper and doctest, captures and the FPS pair, two to three hours.
Orchestrator: looks at the before/after sheet; the doctest is in the unit tests `regressions.sh` already runs.

### REVERSIBLE

Yes (shader and uniform; no data). Confidence 70 %.

### SUMMARY ROW

`| D-210 | 2026-11-27 | Water reflections on sloped water are approximate (decider) | Cheap shader improvement, every world: a capture serving water Δ off its plane samples the sky about 2Δ/d off (D4 p9's arch: Δ up to 160 at about 1,500). The capture's share fades with |Δ|/d (full under 0.02, none over 0.05) and to none at the 160 reach (new uniform u_waterReflectionPlane; waterReflection in water_surface.sh); with reflections on under the Enhanced sky the fallback becomes the sky pass's gradient in the mirrored direction instead of the darker flat WaterSky (Classic and reflections off unchanged). Reach, budget, 32-step grouping unchanged. Sloped water exists only on Xeen D2 (55 cells), D4 (27), X4 (7), none on MM6–MM8. WaterMath waterCaptureShare + doctest; before/after captures D4 p9, D2 p1/p2/p4, MM6 outa3/outb3, MM7 7out04, MM8 out01; FPS within 2 %. 70 %. Detail: reviews/D209_D210_DECISION.md | A1; orchestrator (look) |`
