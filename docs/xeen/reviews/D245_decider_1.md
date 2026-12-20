# D-245 decider 1: engine picking fix (2026-12-02)

**DECISION:** I'd refute the visible-sector cause. Leave `inspectAtCursor` and `pickKeyboardGameplayWorldHit` alone. The empty `hover()` at the lower stop is almost certainly a headless-harness artefact. The actual defect is in the scenario driver, not in indoor picking.

**WHY:**
- **The cages belong to the lower core, not the upper one.** In `xeen_xd11.blv`, lift b's faces 1887-1892 have room and room-behind 4 (core1, z 544..1184). Lift a's are in sector 3 and lift c's in sector 5. The scene's door records agree (`sector_ids: [4]`, `xeen_xd11.scene.yml:516`), and so does `objects.yml:72-73` (`lift:b room: room:core1`). The BLV stores the deck at the closed, lower pose (z 648). The offsets hold the open, upper pose (z 1288), and state 0 means Open, distance 0 (`MechanismDistance.cpp:11`).
- **At the lower stop the sector filter has nothing to reject.** The deck sits in its own sector, and the eye sector is 4 (`IndoorPartyRuntime.cpp:205` looks it up after the carry). At the upper stop the faces are core1's but drawn in core2, and they pass because the floor-hole portal 1712 lies right behind the deck. So the mask explains neither result.
- **The renderer uses the same rule.** It culls batches by the same face-sector test (`IndoorRenderer.cpp:4651`, `indoorGeometrySectorsVisible`). There is no separate mechanism rule to borrow.
- **The real cause is stale pick geometry in headless runs.** `ScenarioRuntimeDriver::advanceIndoorScene` (`ScenarioRuntimeDriver.cpp:1400-1410`) calls `IndoorSceneRuntime::advanceSimulation` directly. It never calls `IndoorRenderer::advanceWorldSimulation`, which is the only place `m_renderVertices` follow a moving door (`IndoorRenderer.cpp:4013-4110` → `updateMechanismRenderVerticesForDoorIds`). Every pick reads `m_renderVertices`. All three lifts start `up`, so headless picks only ever find them at the upper stop, which matches every result you saw. A drawn frame rebuilds the vertices (`rebuildDerivedGeometryResources`, line 13884), which is why the screenshot looks right.
- **In the real game the cage should be pickable at the lower stop.** The game's frame updates the vertices (`GameApplication.cpp:14198`), and the faces are in the eye's own sector. The "Call the cage" button (event 29) is a static face and works either way.

**WHO ACTS:**
- **Engine (harness):** in `advanceIndoorScene`, advance through `indoorRenderer(m_application).advanceWorldSimulation(session, deltaSeconds, true)` instead of the direct scene call. It makes the same `advanceSimulation(ms, !turnBased)` call, plus the door-vertex update (with the Noop renderer that is only the vertex array, a revision bump and a cache clear). It also honours a held world time, as the game does. Keep a fallback to the direct call for when the renderer has no scene runtime bound.
- **Tests:** add `tests/scenarios/xeen/xd11_lift_lower_stop_pick.yml`:
  - Set `gate2_open`, then ride lift b down from core2 with `click(28)`.
  - Assert `hover()` == "Brass cage" standing on the deck at pitch -60, and from the core1 floor.
  - Assert `hover()` == "Call the cage" at the button.
  - Press use: the party rides back up and ends with z in 1280..1296 and `eye_sector_current`.
  - Send the empty cage down and assert the hole no longer hovers "Brass cage". This step proves the vertices are no longer stale.
- **First, a discriminating check with no code change:** send the empty cage down, then hover the empty hole from core2. If it still says "Brass cage", stale vertices are confirmed.
- **Map generator:** an inside lever for each gate (or a gate that opens from inside) is warranted as a safety net, not as the fix. The player was most likely trapped in a bolted core and missed the deck and the call button; Unstuck only lifts the party (`GameplayActionController.cpp:2641`), so it can't help there. That fits "stuck… Unstuck does not resolve it". If possible, ask for the player's save or pin to confirm.

**REVERSIBLE:** Yes. It is a one-function harness change plus a new scenario. Engine picking and rendering are untouched.

**RISKS:**
- No risk to MM6-MM8 gameplay, since game code doesn't change.
- Headless door scenarios on every world now pick against moved doors. A scenario that passed only because of stale picks will surface, so run all scenario shards.
- With a real renderer in a headless run, mid-ride geometry updates cost a little per step.
- If the player was really caught by the hole rim while riding (the 256 deck fills the 256 hole), that is a separate collision issue the inside lever would only paper over.

**SUMMARY ROW:** XD-11 lift pick | not the sector mask (decks are in the lower core's sector) | headless driver skips the renderer's door-vertex update, so picks are stale | fix `ScenarioRuntimeDriver::advanceIndoorScene` + add `xd11_lift_lower_stop_pick.yml`; inside gate levers optional as a UX safety net | low risk.
