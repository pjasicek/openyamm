# D-245 decider 3: scope and cross-map risk (2026-12-02)

**DECISION:** Ship B now. Hold A until the root cause is confirmed, because the map data contradicts the premise A is built on. If the cause does turn out to be sector-related, fix it in the studio compile rather than in shared picking.

**WHY**
- **The premise is wrong for XD-11.** In `assets_dev/worlds/xeen/maps/xeen_xd11.blv` the cage faces of lifts a, b and c are 1881–1898. Their room and room-behind are sectors 3, 4 and 5, which are `room:core0`, `core1` and `core2`: the lower rooms (`devdocs/xeen/briefs/xd11/L4/ids.lock.yml`). They are stored at the lower stop, at z −24..8 for lift a. The studio builds every lift this way: drawn at the lower stop, in the lower room (`openyamm-studio/core/IndoorLowering.cpp` ~23148 and ~23681). So the upper stop is the cross-sector pose, and it picks fine. At the lower stop the eye and the faces are in the same sector, so the visible-sector filter cannot be what rejects the click.
- **A would change nothing even where sectors do matter.** Drawing culls batches with the same face room / room-behind test as picking (`IndoorRenderer.cpp` 4651 and 12838; `inspectAtCursor` ~14879), so "bypass the filter to match rendering" is close to a no-op. Something else rejects the lower-stop click. That needs a trace before any engine change.
- **If a cross-sector fix is ever needed:** list mover faces in both rooms at compile time. The mechanism already exists for hinged leaves (`extra_rooms`: `core/compile/IndoorSourceGeometryCompiler.cpp` 1370–1430, `IndoorLowering.cpp` ~23629). Extending it to lifts and movers that rise through a hole would fix drawing and picking together, with no MM6–MM8 risk.
- **B makes the room escapable whatever the cause turns out to be.** The cage's condition (`gate{n}_open`) is already true once the player has ridden it. So the room is a trap only because the cage can't be clicked.

**AFFECTED MAPS**
- **Xeen, cages clicked to ride:**
  - XD-11 lifts a, b, c
  - XD-26 hoist
  - XD-12 disc and trapdoors 1–5
  - XD-02 hoist
  - XD-03 cage
  - XD-04 hoist and cages 1–4
  - XD-08 cage
  - DD-09 and DD-20 cages, DD-17 trapdoors t1–t6
  - Lifts on DD-02, DD-07, DD-12, DD-15, DD-22 and FD-01 run only from switches; nobody clicks those cages.
- **Other XD-11-like dead ends:** none found. XD-02 and XD-12 have a ride button on or beside the cage. XD-08 and XD-04 open their gates from the cage's own event. XD-03 and XD-26 gate only by a quest bit that is already set once ridden.
- **Native maps:** I found movers with a clickable face whose door spans more sectors than that face is in. Most are ordinary doorway doors, and doors don't block portal visibility, so those are fine. The vertical, long-travel ones are only candidates for checking:
  - MM7: 7nwc doors 54/55, mdk03 doors 1/2, 7d21 door 1, 7d27 doors 28/29
  - MM6: hive, 6d07, 6d11, sci-fi door 23
  - MM8: no vertical cases found (d19's are horizontal)
- Hesper and MM9 were not surveyed.

**WHO ACTS**
1. **XD-11 map agent:** an inside lever per gate, or a "ride" button on the cage as on XD-02 and XD-12, in `level_generation/projects/xeen/xd11/dress.py`, rebuilt per AGENT_GUIDE §5.1.
2. **Engine agent:** a scenario that hovers and clicks the cage at the lower stop and logs which `inspectAtCursor` / `canActivateWorldHit` check rejects it. Fix in shared picking only once the cause is proven, then run the native candidates above.
3. **Studio, only if the trace shows a sector cause:** extend `extra_rooms` to lifts and movers.

**TESTS**
- **XD-11 (new):** ride lift b down from core2 to core1 with gate1 bolted. With the crosshair on the cage, `hover()` must return "Brass cage", and a `press_action: use` must lift the party back to core2. Model it on `tests/scenarios/xeen/x9_use_through_nest_bones.yml`. `click(evt)`, which `fd01_lift_turn_based.yml` uses, skips picking and cannot catch this bug.
- **Native, if the engine changes:** the same hover-and-use check at both stops of 7nwc door 54 (or mdk03 door 1), plus the coop and turn-based suites.

**REVERSIBLE:** B is fully reversible: one generator edit and a map rebuild. A changes shared picking for every world; it can be reverted, but it can regress unseen.

**SUMMARY ROW:** XD-11 cage stuck | B now (inside lever or ride button) and A held: cage faces are in the lower room and drawing culls like picking, so trace the real lower-stop reject first; cross-sector fix, if any, via studio `extra_rooms` | Xeen map agent, then engine | no MM6–MM8 risk until A.

The survey script is at /tmp/claude-1000/-home-pjasicek-github-OpenYAMM/17263ce7-ef2a-4f1a-a8a7-d06637c96a7c/scratchpad/survey.py.
