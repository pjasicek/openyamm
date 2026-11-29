# D-203, member B, round 2: converging with A and C

Read a_r1.md and c_r1.md. New evidence this round, all in `output/xeen_fb/p7_d203_b/`: the gate leaves' vertical
extent from the export of the installed D3, a capture of Sandcaster's **south** gate from both sides
(`shots/d3_south/01-south_gate_outside.png`, `02-south_gate_inside.png`), the user's ruling on the Vertigo Town
Hall (DECISIONS U-14), and the door fronts on D1, D4 and D6 (`door_fronts.py`).

## Point by point

| Point | Round 1 | Round 2 | Why |
|---|---|---|---|
| Per town (A) or one rule (B, C) | one rule | **keep one rule** | See (1) |
| Studio 128 per leaf (B) or listed bays (C) | studio change | **concede to C** | See (2) |
| Gate leaves 160 × 320 (B) or 128 (A, C) | 160 × 320 | **concede: 128 × 256 showing** | See (3) |
| `hand` (B, C) or `meet` (A) | `hand`, left as the default | **merge: `hand`, written on every wing, none assumed** | See (4) |
| D6 guild and temple keep a pair (C's fallback) | no | **keep: no fallback** | See (5) |
| Town halls keep the wing pair (C) | not raised | **merge: accept C's exception** | See (6) |
| Which Sandcaster gates are swapped | east only | **keep: east only (2 pairs); south is right** | See (7) |

1. **One rule, not per town (keep).** A's per-town setting does work mechanically: the pair towns have no slim fronts
   (the narrowest town-building door wall is D1 384, D4 896, D6 832), so my round 1 "fallback" argument against it is
   withdrawn. Two other reasons still hold.
   - It keeps an accident as a design. D1's, D4's and D6's pairs come from F2 turning MM8 stand-in wings (`7hhr1d1`,
     `t06a03`, `t09a03a`) into pairs before the kits replaced the pictures. Nobody chose pairs for those towns. A
     setting per town would turn that leftover into a rule that has to be maintained.
   - It makes the towns differ from each other for no player-visible reason. The world is ~230 singles to 52 pairs,
     all of the pairs but the town hall on Darkside, and D-180 and D-190 already say house-scale buildings keep
     MM6-MM8's 128 × 256.

   A's point that the player pinned a pair without calling it wrong is fair. But a single also answers the pin ("the
   same for every building"), and the single kit pictures carry their own frame and head where the wings are bare
   planks. Two of three members chose the single.
2. **Width drift: concede to C.** Over 95 % of the drift is 116-144 (at most 12 % squeeze or stretch on a picture
   that keeps its frame), which no capture of mine shows as wrong. A studio default is an A1 build that would also
   re-lay Hesper's and LoMM's doors at their next builds for a cosmetic gain. The real outliers are few and named:
   - D3's three wizard towers (190);
   - X1's armour shop (106), X2's Barok's hut (100), X4's Carlawna's hut (100);
   - X5's two Glom's burrows (132 × 192).

   Their generators list the door bay (`['wall', a], ['door', 128], ['wall', b]`), as D6's pods already do. The check
   tolerance is A's and C's: one leaf 112-144 wide and 248-264 high.
3. **Gate leaves: concede.** The leaves are 128 wide and 320 high in the export, but 64 of the 320 are under the road.
   The east leaf runs z 1440-1760 with v 0-320, and the road at the pin is 1505. So 256 shows, with the picture
   once and not stretched. I misread the 320 in round 1. The south gate's capture shows the target: one arched double
   door, b1|b2, filling the 256 arch, with the right proportions. Sizes are unchanged; only the east gate's order
   changes.
4. **`hand`, merged with A's listing rule.** `hand` (the hinge side of the wing as painted) and A's `meet` (the
   meeting edge) carry the same fact; `hand` is the word two members chose. I drop my round 1 "left by default": a wing
   on a Xeen outdoor map without `hand` is listed by `--list` and, as A says, not failed. A6 writes `hand` on every
   wing in use now: `xvdoorw`, `xvsdoorw`, `xvtdoorw`, `chb1dl`, `gkp103a`, `t09a03a`, `xdgiantd`, `xdpyrdor` and
   `egydrlgl` left, `t30a03b1` left and `t30a03b2` right. The measurements agree with those hands: every self-twin pair
   on the 13 maps shows its left leaf plain and its right leaf mirrored.
5. **No pair fallback for D6's guild and temple (keep).**
   - Their walls are 544 high, under D-180 (b)'s 640, and D-190 already ruled that house-scale guilds and temples keep
     128 × 256. MM8's Temple of the Sun (1,792 high) has a 128 × 256 door (D-180's survey).
   - A pair on the two civic halls is exactly the mixture of the D6 pin, on the square where it was pinned.
   - If a 128 door looks small on a 1,920 front, the remedy is the building's own dressing (steps, a porch, a sign),
     or a D-180 (b) threshold change for every map, not a third door on one town.
6. **Town halls keep the kit's wing pair (merge C's exception).** U-14 records the user's own approval of the Vertigo
   Town Hall's double door ("the town hall MM7's carved double door gave way to the original's (`xvdoorw`)"). That is a
   user ruling, so it stands over the panel's taste. It covers two buildings: X1's town hall and D1's `cv_town_hall`.
   It does not reopen (5): guilds and temples are not town halls.
7. **Only the east gate is swapped (keep, with a capture).** C says all four pairs. A says the east two, with the south
   inner pair right. The south gate's two captures show one round-arched double door on both sides (b1 left, b2
   right). The export agrees: for the outer face, normal pointing south, `south_gate_outer_l` (b1) lies at x
   -14208 to -14080, which is the viewer's left. The east gate shows b2|b1 on both visible faces. The generator fix is
   still C's and A's (left and right taken from each pair's outward normal, not the wall line), and
   `doors.wings_swapped` then confirms all four pairs. So the outcome is the same either way; only the count in the row
   changes.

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
