# D-203, member C, round 2

I read a_r1.md and b_r1.md. New measurements were taken on the installed D1 and D3 (`oymap export` in
`output/xeen_fb/p7_d203_c/exp/`, `door_check.py --list`) and from the U-14 row and the Vertigo kit README.

## The differences, one by one

| Point | My r1 | Now | Why |
| --- | --- | --- | --- |
| Which Sandcaster pairs are swapped | all 4 pairs | **concede to A and B: the east gate only (2 pairs, 4 leaves)** | I re-measured by the face that is looked at. On the south gate's outer pair, seen from outside (normal (0, −1)), b1 is at −14208..−14080, on the left. On its inner pair, seen from inside, b1 is also on the left. Both are right. My r1 read the wrong face of each slab for the south gate. |
| Per-town setting (A) vs one rule | one single 128 × 256 | **keep the one rule, with new evidence; merge A's details** | See (1) below. |
| Unlisted door bays: studio change (B) vs bays listed per generator (C) | listed per generator | **concede to B, with a fallback** | See (2). |
| Gate leaves 160 × 320 (B) vs 128 | 128 | **keep 128, with new evidence** | See (3). |
| Wing field: `hand` (B, C) vs `meet` (A) | `hand` | **merge: `hand`, no default** | See (4). |
| D6 guild/temple fallback (a pair if 128 looks small) | fallback | **concede to B: dropped** | Brought back, it would put two openings in Necropolis again, which is the pin. D-180 and D-190 measured 128 × 256 on house-scale temples and guilds in MM6–MM8. |
| Town halls keep the wing pair | yes | **keep, with new evidence**. A (a "single" X1) and B ("X1's one house pair goes") would remove it. | U-14 is the user's own row: "the town hall MM7's carved double door gave way to the original's (`xvdoorw`)". The Vertigo kit README names `xvdoorw` "the original's double door, `ftown2` frame 8". It is the one double door of Clouds of Xeen's town art. Removing it undoes a user ruling. Two sites: X1 `town_hall`, D1 `cv_town_hall`. |

### (1) One rule, not a per-town setting

A's per-town setting is feasible: the narrowest D1 single-door fronts (Lucio's jetty, Reger's cell) are 384, which
holds a 256 pair with 64 jambs. It also changes fewer bays (about 27 against about 50). I still keep one rule:

- **The cost is the same.** Both answers rebuild and bake D1, D3, D4 and D6. The kit rule changes every bay of a map
  in one pass, so the number of bays changed costs nothing extra.
- **The kits' own grammar is a single door.** U-14/U-15 replaced the MM7/MM8 stand-ins with Clouds of Xeen's art,
  whose town has one house door (`xvdoor`, "the plank door") and one double door, the town hall's. D1/D4/D6's pairs
  are not Ravenshore's choice either: they are what F2 made of the stand-in wing pictures before the kits came.
- **Precedent.** D-180 says town houses keep 128 × 256, and D-190 says house-scale temples and guilds keep 128 × 256.
  A pair town would have to amend both rows.
- **One rule is one check and no table.** A per-map table can drift, and a new town would need a decision of its own.
- B reaches the same answer independently (2 of 3).

From A, I take: no `arch` or `door_height` on a town door, stalls and tents exempt, and slim fronts and gates follow
their own rules.

### (2) Studio change, with a fallback

B is right that the drift (100–190) comes from the studio's `bayEdgesOf` equal bays. A 128 door bay on an unlisted
wall is the single-leaf twin of F2's existing studio rule ("laid out round one door bay 256 wide"). It fixes every
studio map at its next build, including D3's 190 tower facets (a 190 facet holds 128 with 31 each side) and
Cloudside's four outliers, with no per-generator lists.

- **Fallback, so the pins do not wait on a merge point:** if A1's merge point is not out when A6 rebuilds D3, D3's
  three wizard towers list their door facet as `[['wall', 31], ['door', 128], ['wall', 31]]` in `places.py`.
- **Check tolerance:** error outside 112–144 wide or 248–264 high. That fails every visible fault today: 100, 106 and
  190 wide, 288 and 192 high. Once a map is rebuilt with the studio change, the build itself makes 128 exact; B's
  ±2 then adds nothing but warnings on maps not yet rebuilt.

### (3) Sandcaster's gate leaves stay 128 wide

B's "1:2 picture stretched 25 % tall" is a misreading of the 320. On the installed D3:

- `texture_vs` runs 0 at the leaf's top (z 1760) to 320 at its foot (z 1440). So the picture is laid at its own scale,
  1.25 copies down, not stretched.
- The road under the gate is at 1504: the pin's party stands at z 1505, and the wall's arch springs above that. The
  visible leaf is 1504–1760: 256, exactly one picture. The 64-unit repeat lies under the road, as the generator's
  comment says ("each leaf is exactly 256 over level ground").
- The east gate capture (`shots/d3/01-p1_east_gate.png`) shows each wing whole, top stone to bottom hinge strap.
- 160 × 320 would widen both arches (`GATE_W` 320) and move the leaves against the gate towers for no visible gain.

### (4) The wing field: `hand`, no default

`hand: left|right` (the hinge side as painted) and A's `meet: right|left` carry the same fact. I take `hand` (two of
three). There is **no default**, as A had it: every wing used on a Xeen outdoor map gets a row. `door_check --list`
names a wing without one, as a warning, so a missing right-hand twin cannot pass silently.

## DECISION (converged from my side)

1. **The town door, every kit town (D1, D3, D4, D6; X1–X7).** A building door that is not big under D-180 (b), does
   not lead into a BLV (D-180 (a), D-196) and is not a town hall (U-14) gets its kit's single door: one leaf 128 × 256,
   picture once, centred, no `leaves`, `arch`, `hood`, `frame` or `door_height`. This goes in
   `common/classic_kit.py` and `classic_kit.yml` (`town_door: {width: 128, height: 256, pair_words: [town_hall]}`).
   - Town halls keep the kit's wing pair, 256 × 256.
   - Stalls and tents (`leave_walls`) and D2's tree hollows are not town doors.
   - D4's and D6's `hall` plots lose `door_height: 288` and `arch: round` in their generators.
2. **Map Studio (A1, small merge point).** On a wall whose bays are not listed, a door bay is 128 per leaf, centred
   where the default bays put it, and the other bays share the rest. A wall narrower than the leaf plus 2 × 16 keeps
   the old share, and door_check reports it. Listed bays are unchanged. Doctest: a 1072 wall of 8 bays gives the door
   128. A1 names the other worlds' studio maps that change at their next build. D3's towers take the listed bay if
   the merge point is not out first.
3. **Sandcaster's east gate.** Hang `t30a03b1` on the viewer's left and `t30a03b2` on the right, on both of its pairs.
   Take left and right from each pair's own outward normal, not from the wall line. The south gate is already right.
   The leaves stay 128 × 320 (256 over the road).
4. **The guild gate.** Keep `hclgdr`, laid whole once over the 256 × 256 doorway:
   `{'texture': 'hclgdr', 'fit': True, 'size': [256, 256]}` in `places.py`, plus its door class below.
5. **Classes** (`tools/xeen/texture_classes_overrides.yml`, then regenerate):
   - `hclgdr {class: feature, door: single}`;
   - `t30a03b1 {class: feature, door: wing, hand: left, twin: t30a03b2}`;
   - `t30a03b2 {class: feature, door: wing, hand: right, twin: t30a03b1}`;
   - `tavsmdr {door: single}`; `c1d1` and `xkportc` `{door: tile}`;
   - `hand` on every wing used outdoors on Xeen (`xvdoorw`, `xvsdoorw`, `xvtdoorw`, `chb1dl`, `gkp103a`, `t09a03a`,
     `xdgiantd`, `xdpyrdor`, `swdoora`, checked on their pictures).
6. **`tools/xeen/door_check.py`.** `group_doors` pairs across models, as the studio's `pairLeaves` does. Three new
   rules:
   - `doors.town_leaf`: a town door that is not one leaf 112–144 × 248–264, or that has `leaves: 2`, `arch` or a
     `door_height` other than 256 in its sketch.
   - `doors.wings_swapped`: in a pair, the leaf on the viewer's left must show a `hand: left` wing plain or a
     `hand: right` wing mirrored; the right leaf the reverse. Hidden back faces of a double gate are skipped.
   - `doors.unclassed`: a face the sketch names as a door picture (a door picture, a doorway's door, a gate leaf's
     wall) that has no `door` class; flat black faces are excluded.

   Cloudside's four outliers are warnings until their map's next rebuild. Joins `regressions.sh` once at 0.
7. **Rebuild and bake D1, D3, D4, D6.** Captures at the three pins and one street per town; resolve D3 p1, D3 p2 and
   D6 p1.

## WHY

See (1)–(4) above and my r1. In short, the three pins are one family: a door picture misclassified or hung wrong,
plus town bays that were never decided. The fix goes at the source: the kit, the studio's default bay and the class
rows. One check per fault keeps it fixed.

## WHO ACTS

- **A6:** items 1, 3, 4 and 5; the D1/D3/D4/D6 rebuilds with bakes; captures. About a day.
- **A1:** item 2 (a small merge point).
- **A5:** item 6, about half a day, and Cloudside's four sites at their next rebuilds.
- **Orchestrator:** the regressions.sh block, the DECISIONS row, and one line under "Double doors" in
  `lanes/README.md`.
- **Outdoor agent:** the black rectangle at D6 (13900, −10496).

## REVERSIBLE

Yes. Confidence **75 %**: the faults in items 3–5 about 95 %; single rather than pair for the town door is the taste
call.

## SUMMARY ROW

`| D-203 | 2026-11-27 | Darkside's town doors and openings (D3 p1, D3 p2, D6 p1; panel of three) | One town door in every kit town: each house-scale building (not D-180 (a)/(b), not a town hall, U-14) takes its kit's single door, one leaf 128 × 256, picture once, no pair/arch/door_height (classic_kit.py; D1 32, D4 13, D6 5 stand-in pairs and the 288 arched halls go; town halls keep xvdoorw pairs). Map Studio: an unlisted door bay is 128 per leaf (A1; D3's 190 tower facets listed if first). D3 east gate: t30a03b1/b2 swapped on both pairs (south gate right) → b1 left, leaves stay 128 × 320 (256 over the road); guild gate hclgdr laid whole (was 0.50). Classes: hclgdr single, t30a03b1/b2 wings, `hand` on every outdoor wing. door_check: doors.town_leaf (112–144 × 248–264), doors.wings_swapped (cross-model pairs), doors.unclassed; regressions.sh at 0. Rebuild D1, D3, D4, D6 with bakes. 75 % | A6; A1; A5; orchestrator |`
