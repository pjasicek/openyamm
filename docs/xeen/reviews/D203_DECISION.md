# D-203: Darkside's town doors and openings (panel converged, 2026-11-27)

Panel of three (rounds in `D203_panel/`: a_r1, b_r1, c_r1, a_r2, b_r2, c_r2). Round 2 left every point at 3 of 3 or 2 of 3, so there was no vote:
- one rule (all three, A conceded); gate leaves stay 128 with 256 showing (all three, B conceded); only the east gate's two pairs are swapped (all three, C re-measured); `hand` on every wing, a wing without it listed and not failed (all three); no pair fallback for D6's guild and temple (all three); town halls (X1, D1) keep the wing pair, per the user's U-14 (all three);
- no Map Studio change; outlier bays listed in their generators (A and B; C had crossed over to B's round-1 studio change, so it is 2 of 3).

The converged text is member B's round-2 DECISION, reproduced below. Confidence 75 %, reversible (kit data, class rows, generator lines, four rebuilds).

## DECISION (converged proposal)

1. **The town door, every kit town (D1, D3, D4, D6, X1-X7).** In `classic_kit.py`, with `classic_kit.yml`
   `town_door: {width: 128, height: 256, pair_words: [town_hall]}`, every district-plot building that is not one of
   the following is a town door:
   - a D-180 (b) big building;
   - a door into a BLV (D-180 (a), D-196);
   - a D-190 slim front;
   - a town hall.

   A town door is one leaf 128 × 256 of the kit's single door (`xvdoor`, `xvsdoor`, `xvtdoor`), square-headed, the
   picture once. The kit drops `leaves`, `arch`, `hood`, `frame` and the part's `door_height`. Delete `door_height: 288`
   and `arch: round` from D4's and D6's `hall` plots as well. Town halls keep the kit's wing pair, 256 × 256. Stalls
   and tents (`leave_walls`, `door: tile`) are exempt.

   Sites: D1 32 pairs become singles (the town hall stays), D4 13 (the guild's 288 included), D6 5 (guild and temple
   included). D3 and Cloudside are already singles.
2. **Outlier bays are listed in their generators, with no studio change.** D3's `wq_houses` now. X1's armour shop,
   X2's Barok's hut, X4's Carlawna's hut and X5's two Glom's burrows at each map's next rebuild; until then they are
   warnings in a `TOWN_LEAF_LATER` set.
3. **Sandcaster's gates.** In the gate loop of `d3/places.py`, left and right come from each pair's outward normal, so
   the side each pair faces shows `t30a03b1` on the left and `t30a03b2` on the right. That changes the east gate's two
   pairs; the south gate stays as it is. The leaves stay 128 wide, with 256 showing above the road.
4. **The guild gate.** `hclgdr` laid whole and once over the 256 × 256 doorway. At the source: the class row
   `hclgdr: {class: feature, door: single}`, so the studio lays it at its own width. If the rebuilt capture still
   shows 0.50, use `door: {texture: hclgdr, fit: true, size: [256, 256]}` in `places.py`.
5. **Classes.** In `tools/xeen/texture_classes_overrides.yml`, then regenerate the classes:
   - `t30a03b1: {class: feature, door: wing, twin: t30a03b2, hand: left}`;
   - `t30a03b2: {class: feature, door: wing, twin: t30a03b1, hand: right}`;
   - `hclgdr` as in item 4;
   - `hand` on every wing listed in point (4).

   After the rows, run `oymap audit` on every Xeen outdoor map and fix any new `doors.*` finding.
6. **The check: three errors in `tools/xeen/door_check.py`.** Each runs on X1-X7 and D1-D6 and goes into
   `regressions.sh` as its own block once it reports 0.
   - `doors.town_leaf`: a town door by item 1 that is not one leaf 112-144 × 248-264, or a town hall that is not a wing
     pair 256 × 256.
   - `doors.wings_swapped`: pairs grouped across models in one plane within 16. Seen from each visible face's front,
     the left leaf must show a left wing. A wing without `hand` is listed, not failed.
   - `doors.unclassed`: a door picture the sketch names (a `textures.door`, a doorway's door, a gate leaf's wall
     picture) that has no `door` class. Flat black faces are excluded (D-189).
7. **Rebuild and bake D1, D3, D4 and D6.** Captures at the three pins' poses and one street view per town, with the
   HUD off.

## WHY

The three pins are one complaint: a door that does not read as one door, and the same across a town. Two of them are
faults the check could not see, because the pictures had no door class and the leaves were separate models. The third
is a leftover from F2's stand-in pass. The rule above answers the pins with the fewest changes, follows D-180, D-190
and the user's U-14, and is held by checks. What I changed from round 1, and why, is in the points above.

## WHO ACTS

- **A6**, about a day: items 1-5 on Darkside; the D3 and D6 generator edits; rebuilds of D1, D3, D4 and D6 with
  bakes and captures; the pins resolved.
- **A5**, half a day: item 6, including cross-model grouping and `TOWN_LEAF_LATER`; Cloudside's outliers at each
  map's next rebuild.
- **Orchestrator**: the `regressions.sh` block once it reports 0, the DECISIONS row, and one line in `lanes/README.md`
  under "Double doors".
- A1 has nothing to do.

## REVERSIBLE

Yes: kit data, class rows, generator lines and four rebuilds. Confidence **75 %**. The east gate and the guild gate
are about 95 %; single rather than pair for the town door is the taste call.

## SUMMARY ROW

| D-203 | 2026-11-27 | Darkside's town doors and openings (D3 p1, D3 p2, D6 p1) (panel of three) | One town door in every kit town: each house-scale district building (not D-180 (a)/(b), not D-190, not a town hall) takes its kit's single door, one leaf 128 × 256, square, picture once; classic_kit.py drops stand-in pairs and hall arches (D1 32, D4 13, D6 5 incl. the 288 halls); town halls keep the kit wing pair (U-14); outlier bays listed in generators (D3 wizard towers now, 5 Cloudside sites at next rebuild), no studio change. D3: east gate t30a03b1/b2 swapped on both pairs (south right), handedness from each pair's outward normal, leaves unchanged; guild gate hclgdr whole via a door class. Classes: t30a03b1/b2 wings, hclgdr single, `hand` on every wing. door_check: doors.town_leaf, doors.wings_swapped (cross-model), doors.unclassed; regressions.sh once 0. Rebuild D1, D3, D4, D6. 75 % | A6; A5 (door_check, Cloudside); orchestrator |
