# D-203, member A, round 1: Darkside's town doors and openings

2026-11-27. Read-only. Evidence: `tools/xeen/door_check.py --list` on the installed xeen_d1–d6 and xeen_x1–x7
(`output/xeen_fb/p7_d203_a/doors_d.txt`, `doors_x.txt`; every map 0 errors today), captures at the pins' poses on
the current maps (`output/xeen_fb/p7_d203_a/tour/d3/`, `tour/d6/`, build-xeen binary), the sketches and generators
(`d3/places.py` 476-500, `d6/gen.py` 374-381, D1/D4 plots), texture classes, the door textures side by side
(`output/xeen_fb/p7_d203_a/door_textures.png`).

## What the three pins show now

- **D3 p1, Sandcaster's east gate: not fixed by D-196** (D-196 changed only the towers' doors; the gates are `kind:
  wall` leaves). `t30a03b1`/`t30a03b2` are the left and right halves of one MM8 round-arched double gate (the arch
  rises from b1's left edge; the handles meet at b1's right and b2's left edge). On the east gate both pairs, outside
  and inside, hang them the wrong way round: each half's outer edge (its stone border and the arch's foot) stands in the
  middle, so the gate reads as two arched single doors with a stone strip between (captures 01-03). The south gate's
  inner pair is right (capture 06). The generator's left/right (`places.py`: "seen from outside the outer pair's left
  is along -al") holds for the south wall's direction and not for the east wall's. The player's "mirror the doors
  into one big door" is exactly the fix: swap the halves.
- **D3 p2, the guild gate (`thing:dd19_gate`, doorway 256 × 256, DD-19's way in): unchanged.** `hclgdr` (MM6's grand
  portal: two columns, a carved cornice, a double door with stained-glass fanlights) is laid at about twice its size,
  so the opening shows its left half (one column, one and a half fanlights) and its cornice is cut by the lintel
  (captures 04, 05). It has no door class (`class: tile`), so no door check sees it.
- **D6 p1, the Embalmer in Necropolis: as built.** A 256 × 256 pair of `xvtdoorw` (correct, the rings meet in the
  middle). Around it in the same town: the six tombs have 118-122 × 256 single `xvtdoor` doors, the Guild and the
  Temple 256 × 288 pairs with a round head, the crypt 256 × 256 grille pair, the gate 384 × 384. "Make the opening for
  every building the same" is about this mixture.

## Survey: door bays of the Xeen towns (installed maps, door_check --list)

Town buildings only (district plots, `building:*`); "civic" = guild, temple, bank, town hall, library, jail, storage,
embalmer; "service" = shops, tavern, inn, stables, training, jetty. Width x height in map units; a single's width is
what the studio gave its bay (the kit picture is 128, fitted).

| Map (town) | Houses | Services | Civic | Odd ones |
| --- | --- | --- | --- | --- |
| D1 Castleview | 25 pair 256×256, 5 single 126-143×256 | 7 pair 256×256, 2 single 128/144 | 2 pair 256 (bank, town hall), 9 single 128-144 (5 guilds, jail, library, storage, temple) | mixed in every class |
| D3 Sandcaster | 25 single 128-138×256, 3 wizard towers single 190×256 (fitted, no jambs) | 9 single 128-134 | 5 single 128-132 | 6 stalls tent flaps 118 (tile); gates: 2 × (t30a03b pair 256×256) outside+inside, not seen by the check; guild gate hclgdr 256×256, not seen |
| D4 Lakeside | 9 pair 256×256, 1 single 128 | 3 pair 256 | guild pair 256×288 round, temple single 128 | 2 singles, 1 taller pair |
| D6 Necropolis | 6 tombs single 118-122×256 (walls 512 high) | 2 pair 256×256 | embalmer pair 256×256; guild, temple pair 256×288 round | singles beside pairs |
| D2, D5 | no town | | | |
| X1-X7 (Cloudside) | 161 house/service/civic doors, all single, 100-144 wide | | | X1 106, X2 100, X4 100 (squeezed bays); X5 two 132×192 |

Other bays, already ruled and passing: dungeon doors by D-180 (a)/D-196 (D1 Ellinger 192×320, Western 160×320; D2
Southern 192×384; D3 Eastern 192×320; D4 Isle tower pair 256×320; D6 crypt pair 256×256), big buildings by D-180 (b)
(D1 Kalindra 384×384, D4 Blackfang 384×448, D5 Northern Tower 384×448, D6 Alamar 512×448), D6's Necropolis gate
384×384 `chb1dl` pair. D1's gates are portcullises (`xkportc`, kept by D-196).

Where the mixture comes from: the D1/D4/D6 plots were laid out after MM8's Ravenshore (t06/t09 stand-ins: 256 double
doors on houses), D3's after MM8's desert town (t07: 128 single doors), Cloudside's after MM6/MM7 (128 singles); the
classic kits (U-14, U-15) changed the pictures and kept each plot's bay. Single widths vary because the studio spreads
a wall's leftover length over its bays when a plot lists no bays (D3's 416 fronts: three 138 bays).

## DECISION

**Rule: one town door per town.** Every outdoor town on Xeen gets one door bay for all its house-scale buildings
(houses, tombs, shops, services, and civic buildings under D-180 (b)'s 640 wall: D-190), set per map in
`level_generation/projects/xeen/common/classic_kit.yml` and laid by `classic_kit.py`:

```yaml
# D-203: every house-scale building of a town has the same door bay: pair = two 128 x 256 leaves of the kit's wing
# (the second mirrored) between 64 jambs; single = one 128 x 256 leaf of the kit's door. Big buildings (D-180 b),
# doors into dungeons (D-180 a, D-196), slim fronts (D-190), stalls and gates follow their own rules.
town_doors: {d1: pair, d3: single, d4: pair, d6: pair, x1: single, x2: single, x3: single, x4: single, x5: single,
  x6: single, x7: single}
```

1. **Size classes** (outdoor, every Xeen map):
   - *Town door* (above): pair 256 × 256 or single 128 × 256, flat head, the kit's own pictures (wing pair
     `xvdoorw`/`xvsdoorw`/`xvtdoorw`, single `xvdoor`/`xvsdoor`/`xvtdoor`). The bay is listed in the part's `walls`
     (`[wall, 64], [door, 256], [wall, 64]` or `[door, 128]`), never left to the studio's spread, so the picture is
     not stretched. Tolerance in the check ±16 wide, ±8 high. No `door_height` or `arch` on a town door.
   - *Big building* (D-180 b, wall ≥ 640): unchanged, pair 384 × 384 (448 on walls ≥ 896).
   - *Dungeon door* (D-180 a, D-196): unchanged, sized by the BLV's way out.
   - *Slim front* (a front narrower than the town door + 128): one single kit leaf 128 × 256 between whatever jambs
     remain (D3's wizard towers: 190 → 128 with 31 each side; in a pair town such a building takes the single and a
     NOTES line). D-190's slim rule for big buildings stays.
   - *Stalls and tents* (`door: tile` pictures, tentdor*): exempt.
   - *Town gate* (a way through a town wall): two leaves whose pictures together show one gate (a kit wing mirrored,
     or a matched left/right pair such as `t30a03b1`/`t30a03b2`), each half's outer edge at the outside, the meeting
     edges in the middle; at least 256 × 256, 384 × 384 where the wall is ≥ 640 high (D-180 b). Sandcaster's gates
     (walls 288 and 448) stay 256 × 256.
2. **Per town, which means these changes:**
   - **D1 Castleview (pair):** the 16 singles become pairs: cv_houses#8, #19, gemsmith#4, vespar_house, reger_cell,
     cv_lucio_jetty, cv_magic, cv_temple, cv_jail, cv_library, cv_public_storage and the five guilds (on the round
     guilds the door facet is ≥ 573, room for 384). Stone buildings take `xvsdoorw`.
   - **D3 Sandcaster (single):** already one door; the wizard towers 190 → 128. **The east gate:** both pairs swap
     their halves; fix it in `d3/places.py` by taking left/right from the gate's outward normal (left = the normal
     turned 90° anticlockwise seen from above, per side), not from the wall line's direction, and let the check
     below confirm all four pairs. **The guild gate:** `hclgdr` laid once, whole, over the 256 × 256 opening
     (`textures: {door: {texture: hclgdr, fit: true, size: [256, 256]}, wall: hcwall}`): the player's first
     suggestion; it is the quarter's one landmark door and it then shows both columns, both fanlights and the cornice.
     If the doorway's door role does not take a fitted surface, the fallback is a pair of `xvsdoorw` (`leaves: 2`,
     256 × 256). DD-19's inside face is not changed (F12).
   - **D4 Lakeside (pair):** lk_houses#4 and lk_temple become pairs; lk_guild 256 × 288 round → 256 × 256 flat.
   - **D6 Necropolis (pair):** the six tombs (np_houses#1-6) become `xvtdoorw` pairs 256 × 256 (their 832/1344 fronts
     hold them); np_guild and np_temple drop `door_height: 288` and `arch: round` (256 × 256).
   - **Cloudside (single):** no rule change; the five odd bays (X1 106, X2 100, X4 100 wide; X5's two 132 × 192) are
     made 128 × 256 at each map's next rebuild (errors from then on).
3. **Check** (`tools/xeen/door_check.py`, three additions; run on x1-x7 and d1-d6; added to `tools/xeen/regressions.sh`):
   - `doors.town_mixed`: on a map listed in `town_doors`, every door of a district plot's building that is not big
     (D-180 b), not into a BLV, not a `tile` picture and not a slim front has the town's door (leaves, width ±16,
     height ±8); the error names the building and what it has.
   - `doors.wing_order`: in a pair, each leaf's meeting edge faces the other leaf. Wing pictures get
     `meet: right | left` in their texture class (the edge of the picture as painted that meets the other leaf:
     `xvdoorw`, `xvsdoorw`, `xvtdoorw`, `t30a03b1` right; `t30a03b2` left; the other wings looked at by the lane, a
     wing without `meet` listed under --list, not failed); the face's `texture_us` and its along-wall positions say
     which edge lies toward the pair's middle.
   - Classes so the check sees what it missed (in `assets_dev/worlds/xeen/models/texture_classes.yml`, override rows,
     so no MM6-MM8 audit changes): `t30a03b1 {door: wing, twin: t30a03b2, meet: right}`, `t30a03b2 {door: wing, twin:
     t30a03b1, meet: left}`, `hclgdr {door: single, size: [256, 256]}` (then `doors.part_picture` fails a half-shown
     portal, as now).
   Proof: the check fails today on D3's east gate (2 pairs) and guild gate and on the town-door lists above, and
   passes after the rebuilds; build twice, the second unchanged; door captures at the three pins' poses (render hud
   off) for `oymap pins resolve`.

## WHY

- The player's three pins ask for one thing: a door that reads as one door, the same across a town. A town is where
  the mixture shows (D6: a tomb's narrow single beside the Embalmer's pair across one square; D1: pairs and singles on
  houses side by side); the town is the unit the "town feel first" rule judges.
- **One door per town, not one door per Darkside:** a Darkside-wide pair would rebuild all 42 of Sandcaster's doors
  where nobody asked, and Sandcaster's narrow half-timber houses are the same kit as Cloudside's, which are all
  single; a Darkside-wide single would undo 34 pairs in D1, 12 in D4 and 5 in D6, the MM8 Ravenshore style those
  towns were laid out in, and the player's D6 pin was taken at a pair he did not call wrong. Keeping each town's
  majority is the cheapest consistent answer (about 16 bays on D1, 4 on D4, 8 on D6, 3 plus the gates on D3) and it is
  data (`town_doors`), so the panel or a later pin can flip a town in one line.
- **Civic buildings take the town door:** D-180 (b) and D-190 already say house-scale temples and guilds keep house
  doors; the 288 round heads on D4/D6 are the one size step that makes "every building the same" false on the square.
- **The east gate is a swap, not a new gate:** the MM8 gate halves are one picture made to meet; the wall's own arch is
  256 × 256 and the walls are 288 and 448 high, under D-180 (b)'s 640, so no resize. The fault came from a
  direction assumption in the generator, which the new `doors.wing_order` check catches anywhere (the existing check
  did not see these leaves at all: `t30a03b*` had no door class).
- **The guild gate keeps `hclgdr`, laid once:** the player offered "smaller, or another door"; smaller keeps the
  wizard quarter's one ornate portal (and matches DD-19's notes, "hclgdr once, as outside"). It is a framed picture,
  but D-196's objection to framed pictures was tiling them over a wider leaf; laid once over its own opening it is
  whole. A stone-kit pair is the fallback, not the first choice, because it makes the quarter's gate the same as a
  bank's door.
- Rejected: per-building freedom with only a "no mixed leaves on one street" warning (does not answer "the same");
  bigger town gates (the walls are too low); new door art (no need: every town door uses the kits' existing pictures).

## WHO ACTS

Outdoor lanes: **A5** D3 (`places.py` gate handedness, guild gate surface, wizard tower bays) and `door_check.py`'s
three additions (as D-190, D-197); **A6** D1, D4, D6 (plot door bays and `classic_kit.yml`/`classic_kit.py`
`town_doors`), the three override rows in the xeen `texture_classes.yml`; orchestrator adds the check to
`regressions.sh`. Rebuild and bake D1, D3, D4, D6; Cloudside's five bays at their next rebuilds. About one lane
session each for A5 and A6.

## REVERSIBLE

Yes (data per town, generator edits, no art or spending). Confidence 70 % (least sure: per-town pair/single rather
than one Darkside answer, and dropping the round heads on the two Necropolis civic doors).

## SUMMARY ROW

| D-203 | 2026-11-27 | Darkside's town doors and openings (D3 p1, D3 p2, D6 p1; panel) | One town door per town (`classic_kit.yml` `town_doors`: D1, D4, D6 pair 256 × 256 of the kit wing; D3 and X1-X7 single 128 × 256), for every house-scale building incl. house-scale civic (no 288/round heads); big buildings, dungeon doors, slim fronts, stalls, gates keep their rules. D3 east gate: t30a03b1/b2 swapped on both pairs (generator handedness from the outward normal). Guild gate: hclgdr laid once, fitted 256 × 256 (fallback xvsdoorw pair). D1 16 singles, D4 2 + guild, D6 6 tombs + 2 heads, D3 wizard towers 190 → 128; Cloudside 5 odd bays at next rebuild. Check: door_check.py doors.town_mixed, doors.wing_order (`meet` on wing classes), xeen class rows for t30a03b1/b2 and hclgdr; regressions.sh. 70 % | A5 (D3, door_check.py), A6 (D1, D4, D6, kit, classes), orchestrator |
