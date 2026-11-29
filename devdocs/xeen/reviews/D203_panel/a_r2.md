# D-203, member A, round 2: converging with B and C

2026-11-27. Read b_r1.md and c_r1.md. New measurements are from C's export of the installed D3
(`output/xeen_fb/p7_d203_c/exp/xeen_d3.json`): for each gate leaf face I worked out which edge carries u = 0 as seen
by the viewer and where the leaf sits along the wall. Captures are my round-1 ones (`output/xeen_fb/p7_d203_a/tour/`).

## Point by point

| Point | B | C | A, round 1 | A, round 2 |
| --- | --- | --- | --- | --- |
| Town door | one 128 × 256 kit single everywhere, no exceptions | the same, town halls keep the wing pair | one door per town, chosen per town (D1, D4, D6 pairs) | **concede** to the single; **merge** with C's town-hall exception |
| Which gate pairs are swapped | east gate only | all four pairs, east and south | east gate only | **keep**, now with new evidence (below): east only; the south gate must not be changed |
| Gate leaf size | 160 × 320 | keep | keep 128 | **keep 128 × 256 showing** (below) |
| Wing side field | `hand` (default left) | `hand`, written on every wing | `meet` | **concede** to `hand`, written on every wing as C has it; a wing with no `hand` is reported, not given a default |
| D6 guild and temple | single | single, with a pair as fallback | single, 256 high | **single, no fallback** (below) |
| Odd single widths (100-190) | Map Studio default: an unlisted door bay is 128 | list the bays in the few outlying generators; allow 112-144 | list the bays; allow ±16 | **keep, with C**: 112-144, the outliers listed in their generators |
| Where the class rows go | `tools/xeen/texture_classes_overrides.yml` | the same, then regenerate | directly in the world's `texture_classes.yml` | **concede**: the world file is generated ("do not edit"), so the rows go in the overrides file and the classes are regenerated |
| `doors.unclassed` | yes | yes | no (I classed the three textures by hand) | **concede**: adopt the check |
| Pairs grouped across models | yes | yes | not stated | **adopt**: each gate leaf is its own model |
| Guild gate | hclgdr fitted once | a class row first; `fit` only if the rebuilt map still shows 0.50 | hclgdr fitted once | **merge** with C: the class row first, then `fit: true` if needed. Both keep hclgdr |

### Town door: I concede the per-town setting

- My reason for keeping D1/D4/D6 as pairs was "each town's majority, fewest changes". B and C show that the pairs are
  accidents and nobody chose them. `house_doors.double_doors_sketch` (F2) turned the MM7/MM8 stand-in wing pictures
  (`7hhr1d1`, `t06b03`, `t09a03a`) into pairs before the kits came, and the kits kept them.
- D-180 already says "town houses keep 128 × 256 (MM6-MM8's leaf)", and D-190 says "house-scale temples and guilds keep
  128 × 256". My answer contradicted my own precedents.
- B's survey of 13 shipped MM6-MM8 maps found every town leaf exactly 128 wide. Counted by sites, the single is
  already the world's town door.
- Making the choice per town keeps an arbitrary difference between towns that share one kit (D1/D4 against D3 and
  Cloudside), and the next pin would ask about that. The one-line flip I listed as a benefit is not needed when there
  is one rule.
- **Town halls keep the kit's wing pair (C, against B).** U-14 records the user approving X1's Vertigo Town Hall,
  where MM7's carved double door "gave way to the original's (`xvdoorw`)". B's rule would remove a door the user
  accepted. D1's `cv_town_hall` gets the same exception, so a town hall is the one landmark pair in a town.

### Gate swap: east only (new evidence; C's "all four" would break the south gate)

From the installed D3: every gate leaf face has u = 0 on the viewer's left, so no face is mirrored. What decides it is
the order of the halves along the wall, as each pair is seen:

| Pair, seen from | left leaf | right leaf | verdict |
| --- | --- | --- | --- |
| south outer, from outside (facing north) | b1 (-14208..-14080) | b2 | correct |
| south inner, from inside (facing south) | b1 | b2 | correct |
| east outer, from outside (facing west) | **b2** | b1 | swapped |
| east inner, from inside (facing east) | **b2** | b1 | swapped |

My capture `tour/d3/06-d3_south_gate_in.png` shows the south gate as one arch. **The lane fixes the side arithmetic in
`d3/places.py` and lets `doors.swapped_wings` confirm all four pairs.** It must not swap the names on both gates: on
the south gate that would create the fault.

### Gate leaves stay 128 wide (against B's 160 × 320)

- The leaf faces are 320 high with `texture_vs` 0..320 at one texel per unit, and 64 of that is under the road (east
  gate z 1440-1760, the road at 1505). The picture therefore shows once, unstretched, over the 256 that shows, as C
  measured. The captures show the iron foot band at the road and the arch in proportion. B's "stretched 25 % tall"
  counts the buried 64.
- A 160 × 320 gate also does not fit: the east gate sits in the 288-high city wall (`thing:city_wall_east`, its arch
  256 × 256). A 320 gate needs a taller wall and a new arch, and nothing asked for a bigger gate. D-180 (b)'s 384
  starts at walls of 640.

### `hand`, written on every wing

Two of the three members chose `hand`, and it names a fact of the picture (the hinge or frame side as painted). `meet`
was only the inverse. I agree with C rather than B on the default:
- Every wing used on an Xeen outdoor map gets an explicit `hand` in the overrides.
- A wing without `hand` is listed by `--list` and is not checked. Giving it B's default of left would let an
  unlabelled right half (`t30a03b2` before its row existed) pass silently.
- B's list of the named right halves (`chb1dr`, `hkm1dr`, `t06b03`, `7hhr1d2` and so on) is the A6 to-do list.

### D6 guild and temple: single, no fallback

- Their door walls are 512 high, the same as Sandcaster's three guilds (1184 × 512 and 928 × 512), which already have
  a single 128 × 256 door, and nobody pinned them. D1's temple door (wall 1408 × 541) is single too.
- D-190 puts house-scale guilds and temples at 128 × 256. The player's words were "the same for every building".
- C's fallback ("if the captures look small") would bring back the very mixture the pin is about. If a later pin finds
  the Necropolis halls under-doored, that is a new question for D-180 (b)'s 640 threshold, not an exception here.

### Odd widths: no studio change in this decision (with C)

- The studio's equal bays drift only 118-144 on every town door except the five outliers (X1 106, X2 100, X4 100,
  X5 132 × 192 twice) and D3's three wizard towers at 190.
- Those are fixed by listing `['door', 128]` in their generators, and the 112-144 tolerance keeps the drift
  invisible.
- B's studio default is a sound generic improvement, but it needs an A1 merge point and changes other worlds'
  studio-built maps at their next build. It is not needed to answer these pins. A1 may take it up separately.

## DECISION

1. **The town door, every Xeen town (D1, D3, D4, D6; X1-X7).**
   - **Which doors it covers:** every door of a district plot that is not big by D-180 (b), does not lead into a BLV
     (D-180 (a)), and is not a town hall.
   - **What it is:** one leaf 128 × 256 of the building kit's single door (`xvdoor`, `xvsdoor`, `xvtdoor`), square
     head, the picture once.
   - **Where:** in `common/classic_kit.py`, after `double_doors_sketch`. It drops the door's `leaves` and `arch` and
     the part's `door_height`. The data goes in `classic_kit.yml`:
     `town_door: {width: 128, height: 256, pair_words: [town_hall]}`.
   - **Town halls** (X1 Vertigo, D1 `cv_town_hall`) keep the kit's wing pair, 256 × 256.
   - **Unchanged:** D-180 (a)/(b), D-190 and D-196. Stalls keep their tent pictures.
   - **Sites:** D1 33 pairs become singles (34 counted: 25 house, 7 service, bank, town hall; the town hall stays; C counted 33 with it). D4 13 pairs become singles (the guild's 288 head
     goes). D6's 5 pairs become singles; the guild and the temple lose `door_height: 288` and `arch: round` in
     `d6/gen.py`'s hall branch. The D6 tombs stay.
   - **Bays listed in the generators:** D3's three wizard towers, 190 → `['door', 128]` with the facet's remainder as
     wall. Cloudside's five outliers at each map's next rebuild.
2. **Sandcaster's east gate** (`d3/places.py`): take left and right from the face each pair is seen from. `t30a03b1`
   goes on the viewer's left and `t30a03b2` on the right, on the outer pair (seen from outside) and the inner pair
   (seen from inside). The south gate is already right and must come out unchanged. Leaves stay 128 wide and 320 high
   (64 buried, 256 showing). Clicks and conditions are unchanged.
3. **The guild gate:** keep `hclgdr`, whole, once, over the 256 × 256 doorway. Its class row comes first
   (`hclgdr: {class: feature, door: single}`). If the rebuilt face still shows 0.50, write
   `{texture: hclgdr, fit: true, size: [256, 256]}` in `places.py`. DD-19's inside face is unchanged.
4. **Classes** (`tools/xeen/texture_classes_overrides.yml`, then regenerate):
   - `t30a03b1: {class: feature, door: wing, twin: t30a03b2, hand: left}` and
     `t30a03b2: {class: feature, door: wing, twin: t30a03b1, hand: right}`.
   - The `hclgdr` row above.
   - The new field `hand: left | right` (the hinge or frame side of the wing as painted), written on every wing used
     on an Xeen outdoor map: `xvdoorw`, `xvsdoorw`, `xvtdoorw`, `chb1dl`, `gkp103a`, `t09a03a`, `xdgiantd` and
     `xdpyrdor` left, each confirmed on its picture, plus the named right halves.
   - C's `tavsmdr` (`door: single`) and `c1d1`/`xkportc` (`door: tile`) rows, so `doors.unclassed` stays clean.
   - Then `oymap audit` on every Xeen outdoor map, and any new `doors.*` finding is fixed.
5. **Check** (`tools/xeen/door_check.py`; errors on X1-X7 and D1-D6; a `regressions.sh` block once it is at 0):
   - `doors.town_leaf`: a town door (rule 1) that is not one leaf 112-144 wide and 248-264 high. Cloudside's five
     outliers are warnings in `TOWN_LEAF_LATER` until their map's rebuild.
   - `doors.swapped_wings`: pairs are grouped across models (one plane, within 16). The leaf on the viewer's left must
     show a left wing: a `hand: left` picture unmirrored, or a `hand: right` picture mirrored (`texture_us` along the
     viewer's right). Faces closed off behind the other pair are skipped. A wing without `hand` is listed, not failed.
     Today it fails D3's two east pairs and passes the south gate.
   - `doors.unclassed`: a built door's clickable upright face (a plot or part door, a `doorway`, a gate leaf whose
     effects hide it) whose texture has no `door` role. Flat black D-189 faces are excluded.
   - `--list` gives a per-town line: "town doors: n, sizes {...}".
6. **Rebuild with bakes:** D1, D3, D4 and D6. Then captures at the three pins' poses and one street view per town
   (`render hud off`), and `oymap pins resolve`.

## WHY

- There is one rule for the world because the pairs were never chosen, and D-180 and D-190 already gave town houses,
  guilds and temples the 128 × 256 leaf.
- The town hall exception keeps a door the user approved (U-14).
- The gate fix is a measured swap on the east gate only: changing the south gate would break it, and a bigger leaf
  does not fit the 288 wall and corrects a stretch that is not there.
- `hand` is explicit so an unlabelled half is reported, not assumed.
- The class rows go in the overrides because the world file is generated.
- No studio change is needed for drift nobody sees. The listed outliers and the 112-144 tolerance close it.

## WHO ACTS

- **A6:** rules 1-4 (the kit, the D3/D6 generator edits, the override rows and `hand` on every wing). Rebuild and bake
  D1, D3, D4 and D6, captures, pins resolved. About a day.
- **A5:** rule 5 in `door_check.py` (cross-model grouping, `TOWN_LEAF_LATER`), the before-table on the installed maps
  first. Half a day. Then the Cloudside outliers at their rebuilds.
- **Orchestrator:** the `regressions.sh` block once it is at 0, the DECISIONS row, and one line under "Double doors" in
  `lanes/README.md` (B's wording plus "town halls keep the pair").

## REVERSIBLE

Yes. Confidence 75 %: about 95 % on the gate and guild-gate faults and their checks; the single town door is the
taste call, now backed by D-180/D-190 and the shipped maps.

## SUMMARY ROW

| D-203 | 2026-11-27 | Darkside's town doors and openings (D3 p1, D3 p2, D6 p1; panel of three) | Every house-scale district building of every Xeen town (not D-180 (b), not into a BLV, not a town hall) takes its kit's single door, one leaf 128 × 256, square, picture once (classic_kit.py `town_door`; D1 33, D4 13, D6 5 stand-in pairs become singles, D4/D6 288 arched heads go); town halls (X1, D1) keep the wing pair; D3 wizard towers list a 128 bay; Cloudside's 5 outliers at next rebuild. D3 east gate: t30a03b1/b2 swapped on both its pairs (south gate correct, unchanged), the side computed from the viewed face, leaves stay 128 (256 showing). Guild gate: hclgdr whole once (class row, `fit` if needed). Overrides: hclgdr door single, t30a03b1/b2 wings, `hand` on every wing. door_check: doors.town_leaf (112-144 × 248-264), doors.swapped_wings (cross-model), doors.unclassed; regressions.sh once 0. Rebuild D1, D3, D4, D6. 75 % | A6; A5 (door_check); orchestrator |
