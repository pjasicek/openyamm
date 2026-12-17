# D-250 to D-253: the seventh pin archive's Xeen rulings (2026-12-17)

Three deciders, converged (the coordinator's relay; full answers in `output/pins_fb/p11_20261217/decider_1.md`..`decider_3.md`). The questions are Q10-Q13 of `output/pins_fb/p11_20261217/DECISIONS_BRIEF.md`; the round is [PLAYER_FEEDBACK_20261217.md](PLAYER_FEEDBACK_20261217.md).

## The converged rulings (as relayed)

- **D-250 (Q10)**: every closed, roofed, non-ruined building shows a door on the side facing its street, path, quay or open land (an enterable one its real door; others the kit door as a locked D-189-style door with no event). Exempt: stalls and tents, open-sided sheds and lean-tos, ruins and wrecks, wall towers, chimneys, monuments, parts of a building with a door elsewhere; any other `door: none` states its reason. New error check `buildings.no_door` in `tools/xeen/regressions.sh`. This round: Nystor's boathouse (X4) and a facade on Arnold's Gym's bare end wall (X2); other maps at their next rebuild (the check passes on every map rebuilt).
- **D-251 (Q11)**: X4's falls: a real rock cliff in place of the one-cell 896 step, the tarn spills through a visible lip, the pool flush with the river; Map Studio's waterfall kind clamps the sheet to the gap between its rocks on every map, checks `falls.sheet_past_rocks` and `falls.no_source`. The six void falls stay.
- **D-252 (Q12)**: all 12 temples hang a sign (`xstemple` or MM7's caduceus `sgtempl`); 'temple' leaves `UNSIGNED_OK` in `tools/xeen/house_signs.py`; X4's this batch, the others at their rebuilds (or now when the map is rebuilt anyway).
- **D-253 (Q13)**: props stay on the native triangles; when the terrain mesh is built at load the drawn land yields to the native height under each terrain-standing decoration's footprint and blends back over one mesh step (as `capRenderedTerrainUnderBModels` does under BModels; one function the terrain mesh and grass both read; no per-frame cost; every world). `check_props_support` gains: no prop over a panel that hides, no prop base over a fall of more than 32, slope across the base. MM6-MM8 spot captures before and after (oute3, outd2, out02). X2 p080's chest, XD-27's rubble and XD-03's bowl remain placement fixes.
- **D-254 (Q14)**, converged after a further round (`output/pins_fb/p11_20261217/RULINGS.md`): build X4's own design, a river barge aground on a sandbar at about [78, 91] joined to the nearer bank, a low hull from the barge decorations 4051-4054 or the X3/D1 timber wreck pattern (no new model), the cargo box aboard with the same title, contents and event, passing `check_props_support`.

## Decider 1: Q10-Q13

### Q10 Xeen D-250: houses without doors (Nystor's boathouse and the like)

**Ruling.** Make it a rule, not a one-off.
- **The rule.** A house-shaped building shows a door picture on its side facing reachable ground: a path, street,
  quay or open land at least 256 deep. A building counts as house-shaped when all of these hold:
  - one enclosed body (four walls);
  - a roof (gable, hip or lean-to);
  - walls of 192 or more;
  - a footprint of 256 × 256 or more.

  An enterable building uses its real door. Any other uses its kit's door picture as a locked, non-enterable door
  in the D-189 style: leaf ≤ 128 behind the frame, no event.
- **Exempt.**
  - towers (round, or `kind: tower`);
  - ruins;
  - stalls and market booths;
  - sheds open on one side;
  - chimneys, walls and fortification parts;
  - buildings with no reachable side.
- **Check.** A new `town_fit_check buildings.no_door` (error) goes into `regressions.sh`.
- **First fixes.**
  - **Nystor's boathouse (X4).** A door on its quay/path side.
  - **The named huts and sheds.** sexton_shed, eel_hut, trapper_shed, fruit_hut and saul_hut follow the rule at
    their maps' scheduled rebuilds. This is not a forced rebuild of every map; X4 is in this batch.
  - **Arnold's Gym (X2, p073).** It gets a kit facade (timbers, windows) on its tall bare end in X2's rebuild.

**Why.**
- The player reads a doorless house as unfinished.
- MM6-MM8 towns give their houses doors whether or not they open.
- One rule with a check fixes every case at once and stops it coming back. This follows "studio feedback
  generalises".
- Picture-only doors cost nothing in gameplay and need no events.

**Confidence.** Medium. The size thresholds are judgement.

### Q11 Xeen D-251: the X4 waterfall (088-090)

**Ruling.** Build all three of the brief's options.
- **Cliff.** In the X4 generator, replace the single-cell 896 step (rows 39/40) with a cliff line
  (`heights.cliffs`) that has rock cliff faces, so the drop reads as rock, not a beige slope.
- **Sheet.** The sheet is exactly as wide as the gap between its two rocks: spread ≤ 1.0, with no translucent panes
  outside the rocks.
- **Lip and pool.** A visible lip where the tarn spills over the top. The pool slab sits flush with the river's
  water level, with no raised slab.
- **Studio.** Make the studio `waterfall` kind clamp the sheet width to its rock gap, applied to every falls at its
  map's next scheduled rebuild. This is not a forced rebuild of the six void falls.
- **Check.** Add `falls.sheet_wider_than_gap` and `falls.no_source` (no visible lip or water above) to
  `regressions.sh`.
- **Verify.** Capture X4 at poses 088-090 after the rebuild.

**Why.** All three pins say "something is missing": the cliff, a sheet that fits and the source. Each part is
small, but together they make the falls read. The sheet-width fault is in the studio kind, so per the owner's rule
it is fixed in the studio for every map, not patched in X4.

**Confidence.** Medium.

### Q12 Xeen D-252: temple signs (083)

**Ruling.** Add signs.
- **Signs.** Every Xeen temple hangs a temple sign: `xstemple` where Xeen's own board fits the town's style,
  otherwise MM7's caduceus `sgtempl`. That covers the 8 unsigned of 12.
- **Rule change.** In `tools/xeen/house_signs.py`, drop `'temple'` from `UNSIGNED_OK`, so an unsigned temple becomes
  an ERROR like any other service. `NO_WALL` stays the only exception.
- **Rollout.** Each map takes this at its scheduled rebuild; X4's Chapel of the Crown goes in this batch.
- **MM8 maps.** Unchanged.

**Why.**
- D-92 (a) says "every service house hangs a sign, as in MM7 and MM8". The temple exemption copied MM8's quirk,
  but MM7 hangs the caduceus, and `SIGNS['temple']` already lists both boards.
- 4 of 12 temples signed and 8 not is the worst of both.
- The player could not find the healer, which is the exact problem signs solve.

**Confidence.** Medium-high.

### Q13 Xeen D-253 / all worlds: props on the drawn land

**Ruling.** Neither "props stand on the drawn height" nor a per-world fix. Clamp the smoothing to the native
triangles under props instead:
- **What changes.** When the terrain mesh is built (`OutdoorTerrainMaterials::createMesh`, at load time), drawn
  land is native under every prop that stands on terrain, and smoothing blends back to full over a 64-unit ring.
  Props covered: solid decorations, chests and small BModels whose base touches terrain, by footprint radius or
  bounds.
- **Scope.** Shared, every world. There is no per-frame cost. Plants keep using the drawn height.
- **Placements.** Prop placements are not moved.
- **Checks.** `check_props_support` keeps sampling native land, which now equals what is drawn under props, and
  goes into `regressions.sh`. Also add its hidden-event-panel rule (XD-03 bowl).
- **Separate placement fixes.** The p080 chest's 48-unit native fall, the XD-27 rubble and the XD-03 bowl remain
  placement fixes.
- **MM6-MM8 re-check.** It reduces to a capture spot check on a few maps with props on slopes, for example oute3,
  outd2 and out02, looking for dimples at the 64 ring, not a placement re-audit.

**Why.**
- Props, BModels, monsters and collision all live on the native triangles. Moving props onto the drawn land
  would shift every MM6-MM8 decoration off its authored z.
- That shift is the costly re-check the brief warns about, and it is wrong where a decoration's z is authored
  above terrain.
- Under props, the clamp makes the drawn land match vanilla, which draws the native triangles. It is one shared
  place and fixes floats in every world.

**Confidence.** Medium.

## Decider 2: Q10-Q13

**Q10 Xeen D-250: houses without doors**
- **Ruling: give them doors, under a rule.**
  - **Which buildings:** every closed building with a roof (walls on all sides, any kit: timber, plaster, stone) shows at
    least one door on the side that faces its street, path or quay.
    - The door is a D-189 kit door picture with its leaf no more than 128 behind the frame.
    - It needs no event unless the content gives one (MM6-MM8 style facade door).
  - **Exempt:**
    - stalls and tents, and sheds or lean-tos open on one side;
    - ruins and wrecks;
    - wall and gate towers and walls reached from the wall walk;
    - parts of a building whose other part has a door (chimneys, bell towers, lean-tos).
  - **The check:** `door: none` must carry a `door_reason` from that list, and a new `town_fit_check buildings.no_door`
    error enforces it (into `regressions.sh`).
  - **Nystor's boathouse:** a land-side door (a water gate is optional), built with X4's rebuild.
  - **Arnold's gym (073):** a kit facade on its bare tall end, built with X2's rebuild.
  - **Other maps:** they take the rule at their next scheduled rebuild. Don't force rebuilds for it.
- **Why:**
  - A house with no door reads as unfinished, which is what the player read.
  - D-189 already settled what a built door looks like.
  - A check-backed rule fixes the generator and the process, not just one map ("studio feedback generalises").
- **Confidence:** med-high.

**Q11 Xeen D-251: the X4 waterfall (088-090)**
- **Ruling:**
  - **The X4 generator:**
    - Replace the one-cell 896 step (rows 39/40) with a `heights.cliffs` rock cliff face across the falls' line.
    - The tarn spills through a visible notch at the lip, which the pool's shore shows at eye height.
    - The pool's water sits at the river level, with no proud slab.
  - **The studio `waterfall` kind (shared):**
    - The sheet is never wider than the gap between its rocks: spread clamped to 1.0 of the gap, or the rocks placed to
      the sheet's width. This removes the pale panes beside the pillars.
    - Add a check, `falls.sheet_past_rocks`.
  - **The six void falls (D1, D2, D3 ×2, D4, X1):** unchanged by design (D-112 governs rim falls). They take the studio
    clamp only at their next scheduled rebuild.
  - No capture pass of all seven falls is needed before building.
- **Why:**
  - All three pins say "something missing": there is no cliff, no visible source and sheets spill past the rocks.
  - The sheet width is a studio fault, so it is fixed in the studio for every map. The cliff and lip are X4's own land.
- **Confidence:** med.

**Q12 Xeen D-252: temple signs (083)**
- **Ruling:**
  - All 12 Xeen temples hang a temple sign: the board the four signed temples use, so all match.
  - Remove `temple` from `UNSIGNED_OK` in `tools/xeen/house_signs.py`, so an unsigned temple is an error under D-92 (a).
    The only exception is a `NO_WALL` entry with its reason.
  - Build the signs at each map's next rebuild. X4's Chapel of the Crown goes in with X4's rebuild.
- **Why:**
  - D-92 (a) says every service house hangs a sign, as in MM7 and MM8.
  - The temple carve-out ("MM8's temples hang none") is a code comment, not a decision. MM7 hangs the caduceus.
  - Today 4 of 12 temples have a sign, so the world is inconsistent either way. The player needed one to find the healer.
- **Confidence:** med-high.

**Q13 Xeen D-253 and all worlds: props on the drawn land or the real triangles**
- **Ruling: props stay on the native triangles; the drawn land yields to native under them.**
  - Collision, the party and the monsters keep using the native triangles.
  - **One function:**
    - In the shared smoothed-height function (`outdoorSmoothedTerrainHeight` or a wrapper that both the terrain mesh and
      the terrain decorations call), the smoothing falls to 0 under every solid, ground-standing decoration's
      footprint.
    - The footprint is the decoration's collision radius, and the smoothing blends back over one mesh step.
    - This parallels `capRenderedTerrainUnderBModels`. It runs once at load and costs nothing per frame.
  - **Where it applies:** every world's outdoor maps. No prop moves.
  - **MM6-MM8 check:** a capture sample on a forest map and a town map, looking for visible pads. Placements don't need
    re-checking.
  - `check_props_support` keeps sampling native ground, and it gains two rules:
    - no prop over an event panel that hides;
    - no prop whose base spans more than 32 of native fall.
  - The fixes it finds go to the generators: the X2 island chest p080, XD-27's rubble, XD-03's bowl.
- **Why:**
  - It fixes the cause (the visual terrain leaving the truth) in one place for every world, and keeps gameplay height
    and drawn props consistent.
  - Moving props onto the drawn land would split props from the party and the BModels that stand on native ground, and it
    would force a placement re-check of every world.
  - The engine already caps the drawn terrain under BModels, so this follows existing practice.
- **Confidence:** med.

## Decider 3: Q10-Q13

**Q10 Xeen D-250 houses without doors**
- **Ruling:** One rule for every outdoor Xeen map. Every **closed, roofed, non-ruined building** shows at least one
  door picture on a side the party can reach, preferably the side facing the nearest path. That covers houses, huts,
  sheds, barns, boathouses and free-standing closed towers. The door is the kit's `town_door` leaf (128 × 256, D-203).
  A door that opens nothing gets no event (as non-entered houses in MM6-MM8). A building counts as having a door if any
  of its parts has one.
  **Exempt:** anything open on at least one side (stalls, tents, pens, open lean-tos, pavilions), ruins and wrecks,
  towers set in a curtain wall, chimneys, monuments and wells. Any other exception needs `door_exempt: <reason>` in
  the sketch.
  **Gate:** `town_fit_check buildings.no_door` as an ERROR, at 0 in `regressions.sh`.
  **Sites:** Nystor's boathouse gets its door on the land side. The house-shaped huts and sheds (sexton_shed, eel_hut,
  trapper_shed, fruit_hut, saul_hut and the rest the check lists) get doors at each map's next rebuild.
- **Why:** A closed house with no door reads as a fault, and MM6-MM8 towns put doors on houses you cannot enter. It
  extends D-189 and D-203: built doors show their kit's picture, one leaf each. A rule plus a check stops the
  next map repeating it, which beats a one-off fix of the pinned boathouse.
- **Confidence:** medium-high.

**Q11 Xeen D-251 the X4 falls (088-090)**
- **Ruling:** Rebuild X4's falls as a readable fall:
  1. **Cliff.** Replace the single-cell 896 slope (rows 39/40) with a rock cliff line (`heights.cliffs`, an upright
     face with normal z < 0.3 in the cliff texture). It spans the fall's width and runs at least 2 cells each side
     until it meets the existing slopes.
  2. **Sheet.** Make the sheet as wide as the clear gap between its two flanking rocks: `spread: 1.0`, with the rocks
     covering the sheet's edges by 32. No pale panes beside the rocks.
  3. **Lip.** Cut the tarn's water through to the cliff edge across the sheet's width, so the spill shows from the
     pool. Shorten `back` until the water reaches the lip.
  4. **Pool.** One water surface at river level, with no slab standing above the river.
  Studio `waterfall` changes only if (2) cannot be done in data. The six void falls (D1-D4, X1) are not pinned and
  stay as they are under D-112. Check with captures at the 088, 089 and 090 poses.
- **Why:** All three pins say the same thing: no cliff, no source and sheets wider than the gap. Each has a clear data
  cause (a one-cell slope, spread 1.3, back 768). A full falls redesign or a new model is not needed.
- **Confidence:** medium.

**Q12 Xeen D-252 temple signs (083)**
- **Ruling:** Every Xeen temple hangs a sign: `sgtempl`, or Xeen's own `xstemple` where the kit is Xeen's. Remove
  `temple` from `UNSIGNED_OK` in `tools/xeen/house_signs.py`, so an unsigned temple is an ERROR as D-92 (a) makes
  every other service. `NO_WALL` stays the only exception, with a reason. The 8 unsigned temples get their sign at
  each map's next rebuild.
- **Why:** D-92 (a) says "every service house hangs a sign", and a temple is a service (healing). The temple
  exception sits in a tool comment, not in a ruling. 4 of 12 temples already hang `sgtempl` (the X1, X2 and X4 generators place it),
  so today's state is inconsistent. A sign texture exists for both kits. The player pinned it as missing.
- **Confidence:** medium-high.

**Q13 Xeen D-253 / all worlds: props on the drawn land**
- **Ruling:** No, not that way round. **Props keep standing on the native triangles. The drawn terrain gives way
  under them.** At terrain mesh build, next to `capRenderedTerrainUnderBModels`, add
  `capRenderedTerrainUnderDecorations`:
  - For every placed decoration that stands on terrain (3D or sprite, chests and crates included), take a footprint
    of its collision radius, or its model bounds × scale where it has no radius.
  - Inside that footprint the drawn height equals the native height.
  - It blends back to the smoothed height over the same 1.5 grid-step reach the BModel cap uses.
  - Plants keep using the smoothed surface.

  This is shared code for every world, load time only.
  - **Checks:** `check_props_support` keeps sampling native land and gains a "fall across the base" rule (native land
    under a prop's footprint varies by no more than 24). That catches X2 p080's island chest, which also needs moving
    or levelling in the generator. Then add it to `regressions.sh`.
  - **MM6-MM8:** no placement changes. A capture spot-check of a few busy outdoor maps (oute3, out01, out02) is enough.
- **Why:** Collision, actors, the party, events and walls all live on the native triangles (materials README: the
  smoothing is "softly capped ... so collision, actors and walls stay on the ground"). Moving props to the drawn
  height would split each prop from its own collider and from the party's feet, and would mean re-checking every
  MM6-MM8 placement. Making the drawn land yield follows the precedent the engine already set for BModels. It is one
  place, data-free, and fixes every world at once.
- **Confidence:** medium-high.
