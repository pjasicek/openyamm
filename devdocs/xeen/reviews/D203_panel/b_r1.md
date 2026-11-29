# D-203, member B, round 1: Darkside's town doors and openings

Decided independently (I have not read a_r1.md). Read-only. Every number was measured on 2026-11-27 from the
**installed** maps (`oymap export` of `assets_dev/worlds/xeen/maps/xeen_*.odm`; D7 is not installed) and from 13
shipped MM6-MM8 outdoor maps, with my own scripts beside the captures in `output/xeen_fb/p7_d203_b/`
(`doors_table.py`, `door_fronts.py`; tables `doors_darkside.txt`, `doors_cloudside.txt`, `doors_shipped.txt`;
picture sheet `door_pictures.png`; captures at the pin poses `shots/d3/*.png`, `shots/d6/*.png`).

## What is there now

**D3 p1, Sandcaster's east gate: the wings are hung swapped (a data fault, unchanged since the pin).**
`d3/places.py` 478-503 hangs MM8's gate pair `t30a03b1` (the left wing: frame on its left, the ring at its right
edge) and `t30a03b2` (the right wing) on four `kind: wall` leaves of 128 x 320 per gate. MM8 painted b1 + b2 as one
round-arched double door in a stone surround (sheet, first two pictures). On the built east gate both visible faces
show b2 on the viewer's left and b1 on the right (export: outer pair normal +x, `east_gate_outer_l` b1 at along
16640-16768, i.e. right; inner pair the same). Each wing's frame then stands at the middle, and the gate reads as two
arched single doors whose frames meet: exactly the pin, and exactly the player's "mirror the doors into one big
door". The south gate's visible faces are correct; the generator's comment ("seen from outside the outer pair's left
is along -al") holds for the south gate's `al` and not for the east one. Each leaf is also 128 x 320, so the 1:2
picture is stretched 25 % tall. `door_check.py` saw none of it: t30a03b1/b2 have no `door` class
(`engine/models/texture_classes.yml` 2373-2374), and `group_doors` only pairs faces of one model (each leaf is its
own model).

**D3 p2, the guild gate: half of the picture.** `thing:dd19_gate` (`places.py` 535) is a 256 x 256 doorway with
`door: hclgdr`. The face shows **0.50** of the picture across (export `texture_us`; capture `04-guild_gate_pin.png`:
the left column, the two left panes, cut at the door's middle). hclgdr is MM6's whole guild double door made for a
256 x 256 face (shipped MM6 lays it once, copies 1.00, on `IrHall`, `TempleS`, `TempleW`), and DD-19 lays it once
inside (`dd19/geo.py` 37). Its class row is `class: tile` with no `door` role, so the studio (which reads door
pictures from rows with a `door:` role, `parseOutdoorDoorPictures`) did not know to lay it once, and `door_check`
never looked at it. "Make the texture smaller" is right: shown whole it is the right door.

**D6 p1, Necropolis: three openings in a town of eleven buildings.** Installed D6: the five service buildings are
pairs of the tower kit's wing `xvtdoorw` (two halls 256 x 288 under a cut round arch, three cottages 256 x 256 flat),
the six tombs are one `xvtdoor` 118-122 wide (squeezed) and 256 high. The pin is the embalmer's pair. The single
picture has its own frame and arched head painted in; the wing has none: so the "opening" differs in size, in head
(arch cut / none / painted), and in surround.

**The same holds in every Darkside and Cloudside town**, and the cause is history, not design:

| Map | town building doors | what they are |
|---|---|---|
| D1 Castleview | 50 | 34 pairs 256 x 256 (xvdoorw, xvsdoorw), 16 singles 126-144 wide |
| D3 Sandcaster | 48 | 42 singles 128-138, 3 singles 190 (stretched 1.48x), stalls 118-122 |
| D4 Lakeside | 15 | 12 pairs 256 x 256, guild pair 256 x 288 arched, 2 singles 128 |
| D6 Necropolis | 11 | as above |
| X1-X7 | 160 | singles 100-160 wide (16 of X1's 41 at 128), one house pair on X1 |

- **Pair or single** was set by the MM8/MM7 stand-in picture each house had before the kits: F2
  (`house_doors.double_doors_sketch`) turned every stand-in wing (t06a03, t09a03a ...) into a pair, and
  `classic_kit.apply` then hung the kit's wing on it. The kits replaced the pictures and kept the accident.
- **Odd widths** (100-190) are Map Studio's default bays: `bayEdgesOf` (`openyamm-studio/core/OutdoorBuildings.cpp`
  428) divides a wall with unlisted bays into equal bays, so the door bay is wall / bays wide (1072 / 8 = 134), and
  the kit picture is squeezed or stretched to it.
- **Heights** 288 come from D4's and D6's `hall` plots (`door_height: 288`, `arch: round`).

**MM6-MM8 towns** (13 shipped outdoor maps, every door-class face with an event): every leaf is **exactly 128 wide**
(or one 256 picture, or a 2 x 128 pair) and **256 high** (the only exceptions: MM6 one 128 x 160 hatch, MM7 two
96 x 224). No shipped door is 118, 134 or 190 wide. Single and double are mixed by role (Harmondale 25 singles + 5
pairs, Ravenshore 8 pairs + 3 singles, MM6's outc2 23 x 128 + 18 x 256 service doors), which is the one thing I do
not copy (below).

## DECISION

**1. The town door, every kit town on both sides (D1, D3, D4, D6; X1-X7).** Every building of a town that D-180
(a)/(b) and D-190 do not size (house scale: homes, shops, services, guilds, temples, halls with door walls under 640)
has the same door bay: **one leaf, exactly 128 wide and 256 high, the building kit's single door picture laid once
(`xvdoor` house kit, `xvsdoor` stone kit, `xvtdoor` tower kit), centred in its wall, with no `arch`, `hood`, `frame`
or `door_height`.** The kit picture carries its own frame and head; the wall cuts nothing more. No pairs on
house-scale buildings: F2's pairs come off where the kits replace the picture. The picture follows the wall's kit (as
MM6-MM8's guild and house doors differ); in Necropolis, one kit, every door is then identical. Signs (D-92) tell a
shop from a home. Big buildings keep D-180/D-190 (kit wing pair 384 x 384/448, or one slim leaf with D-196's fit);
town gates are rule 3. Stalls and tents (`leave_walls`) keep their tent pictures but take the 128 bay too.

**2. Map Studio, the cause of the odd widths (A1, generic).** A door bay whose width the plot does not list is
**128 per leaf** (256 for a pair), centred where the default bays put it; the other bays of that wall share the
rest. Where the wall is narrower than the leaf + 2 x 16, the bay keeps the old share and door_check reports it.
Listed widths (`['door', 384]`) are unchanged. This touches only studio-built maps at their next build (Xeen, and
Hesper/LoMM when rebuilt; A1 names which), no engine or MM6-MM9 runtime behaviour. A doctest: a 1072 wall of 8
unlisted bays gives the door bay 128 and the others 134.86.

**3. Gates in town walls (D3 now; any later town gate).** A gate is a pair of handed twin wings, the **left wing on
the viewer's left on each visible face**, each picture whole on its leaf at its own aspect. Sandcaster: swap
`t30a03b1`/`t30a03b2` on both pairs of the east gate (left/right computed from each pair's own facing, not the
comment; the south gate stays), and make each leaf **160 x 320** (GATE_W 320, GATE_H 320; the 1:2 picture no longer
stretched; the leaf line `GATE_W / 2 / 512` cells, not 0.25). If the gate towers then leave under 64 of wall beside
the arch, take 144 x 288 (GATE_W and GATE_H 288) instead.

**4. The guild gate (D3).** Keep hclgdr (it is DD-19's inside picture, D-180 (a), and MM6's own guild door):
`'door': {'texture': 'hclgdr', 'fit': True, 'size': [256, 256]}` in `places.py`, so the whole picture shows once on
the 256 x 256 face inside the hcwall frame (its grey ashlar edge matches the frame).

**5. Texture classes (the source of the blind spots)** in `tools/xeen/texture_classes_overrides.yml`:
`hclgdr: {class: feature, door: single}`; `t30a03b1: {class: feature, door: wing, twin: t30a03b2}`;
`t30a03b2: {class: feature, door: wing, twin: t30a03b1, hand: right}`. New field `hand` (left | right) on wing rows:
the wing as painted, left = frame or hinge on its left, meeting edge on its right. Left is the default; every wing
now hung in Xeen is left-handed (xv*doorw, chb1dl, gkp103a, t09a03a, xdgiantd, xdpyrdor, egydrlgl, hkm1dl;
measured: each pair's left leaf plain, right leaf mirrored). A6 sets `hand: right` on the right halves of the named
twins (7cddr, cddr, ceb1dr, chb1dr, ckdr, cwdr, egydrlgr, egydrsmr, hkm1dr, hnrdr, hwr1dr, t65*r, t66b03r, t6s1dr,
t31b03b, 7hhr1d2, t06b03 ...) from its twins sheet.

**6. The check: `tools/xeen/door_check.py`**, errors on every Xeen outdoor map (both sides), in
`tools/xeen/regressions.sh` once the maps pass:
- `doors.house_size`: a building door not sized by D-180 (a)/(b)/D-190 is not one leaf 128 +- 2 wide and 256 +- 2
  high, or its sketch door has `arch`, `hood`, `frame`, `leaves: 2` or a `door_height` other than 256.
- `doors.swapped_wings`: in a pair, the leaf on the viewer's left of a visible face does not show a left wing (a
  `hand: left` picture plain, or a `hand: right` one mirrored; mirrored = U falling to the viewer's right, read from
  `texture_us`). Pairs group across models (`group_doors` without the same-model condition: two leaves in one plane
  touching within 16), so wall-thing leaves pair; faces whose back is closed off by the other pair are skipped
  (the hidden back faces of a double gate).
- `doors.unclassed`: a built door's evented face (a `doorway`, a building's door bay, a leaf with a door's open
  effect) whose texture has no `door` role in texture_classes: the picture is unchecked (hclgdr, t30a03b1/b2 today).
  With item 5 in place, the existing `doors.part_picture` catches the guild gate (0.50).
- `--list` prints each door's height and front, and a per-town line "house-scale doors: n, sizes {...}".

## WHY

- The player's three pins are one complaint: the door does not read as one designed thing. Two are plain faults
  (wings swapped, half a picture), found on the built model, invisible to the check because the textures lacked a
  door role. The third is the absence of a rule: the pair-or-single choice and the widths are leftovers of F2's
  stand-in pass and the studio's equal bays, not anyone's decision.
- **Single, not pair, for the town door:** singles are already the majority of the world's house doors (Cloudside
  160 of 161, Sandcaster all; Darkside 68 singles to 52 pairs), so the fewest buildings change; the kits' single
  pictures carry their own frame and head (the wings are bare planks), so the opening reads finished without cut
  arches; 128 fits every house front (the narrowest Darkside front is Sandcaster's wizard-quarter towers at 190;
  Cloudside's round huts at 132), so the rule needs no fallback; and D-180 already says town houses, shops and
  house-scale temples keep MM6-MM8's 128 x 256.
- **Rejected:** a pair 256 x 256 everywhere (the 190 and 132 fronts cannot hold it, so the rule would need a
  fallback, i.e. two openings again; bare wings read plainer); one size per town chosen by each town (keeps the
  arbitrary origin and the towns differ from each other for no reason); MM6's role split (pairs or 256 doors on
  services, 128 on homes) is MM6-MM8 practice, but it is the exact mix the player asked to remove, and signs already
  mark the services; a general "picture stretched" check (it would overrule D-196's accepted fit on the slim towers);
  "use another door" at the guild gate (hclgdr whole is the right picture and matches DD-19 inside).
- The width fix belongs in the studio, the source: listing 128 bays in every generator would be dozens of sites and
  leaves the default wrong for the next map. Exactly 128 is MM6-MM8's leaf on every shipped town (13 maps measured).
- Swapped wings are a world-wide class of fault (any pair of handed twins on separate leaves), so the check is by
  face, not by map.

## WHO ACTS

- **A6** (half a day): item 5's class rows and `hand` field; `classic_kit.py` item 1 (on the buildings it re-kits:
  door wall under 640 and not a D-180 (a)/(b) site -> one leaf of the kit door, drop `leaves`, `arch`, `hood`,
  `frame`, `door_height`; D4's and D6's `hall` plots lose `door_height: 288` and `arch: round` in their generators);
  D3 `places.py` items 3 and 4; rebuild and bake D1, D3, D4, D6 (D2 and D5 have no town houses), captures at the
  three pin poses and one street view per town.
- **A5** (half a day): item 6 in `door_check.py` (the before table on the installed maps first); X1-X7 rebuilt and
  baked after A1's merge point (their widths come right with the studio change; X1's one house pair goes).
- **A1** (a merge point, small): item 2 in `bayEdgesOf` and its door-bay callers, the doctest, rebuilt `oymap`;
  name the studio-built maps of other worlds whose doors change at their next build.
- **Orchestrator**: the DECISIONS row; one line under "Double doors" in `lanes/README.md` ("A town's house-scale
  doors are one 128 x 256 leaf of the kit door; pairs only on D-180 (b) buildings and gates; a pair's left wing on
  the viewer's left").
- Not in scope: F81's DD-01 p3 floating door (a dungeon item for A7).

## REVERSIBLE

Yes: generator data, one class file, one studio default and a check; no spending. Confidence **70 %** (the faults in
items 3-5 about 95 %; single rather than pair for the town door is the taste call).

## SUMMARY ROW

| D-203 | 2026-11-27 | Darkside's town doors and openings (D3 p1, D3 p2, D6 p1) (panel of three) | Every house-scale building (not D-180 (a)/(b)/D-190) in every kit town, Darkside and Cloudside: one leaf exactly 128 x 256 of its kit's single door picture, no arch/hood/frame/door_height, no pairs (F2's stand-in pairs and D4/D6 hall arches go); Map Studio gives an unlisted door bay 128 per leaf (the 100-190 widths were equal bays). D3: east gate wings were swapped (b2 on the left) -> swap, leaves 160 x 320; guild gate hclgdr laid whole (showed 0.50). Classes: hclgdr door single, t30a03b1/b2 wings, new `hand`. door_check: doors.house_size, doors.swapped_wings (pairs across models), doors.unclassed. 70 % | A6, A5, A1, orchestrator |
