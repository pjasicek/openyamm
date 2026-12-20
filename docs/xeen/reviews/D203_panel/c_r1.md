# D-203, member C, round 1: Darkside's town doors and openings

Written without reading the other members' files.

## Evidence (all measured on the installed `assets_dev` maps, 2026-11-27)

Scratch: `output/xeen_fb/p7_d203_c/`. Exports of D1–D6 and X1–X7 (`exp/`), one row per upright clickable face
(`inv.tsv`, `inv_x.tsv`; script `inv.py`), captures at the three pins and around Necropolis on the current build
(`shots/d3/`, `shots/d6/`, sheet `shots/d6_sheet.jpg`), the door pictures (`door_pictures.png`) and the Sandcaster
gate wings in both orders beside the pin (`t30a03_pairs.png`).

**None of the three pins is fixed on the current build.** D-196 changed only the towers' doors; the captures at the
pins' poses (`shots/d3/01-p1_east_gate.png`, `04-p2_guild_gate.png`, `shots/d6/01-p1_pin.png`) match the pictures.

### D3 p1, Sandcaster's east gate: the two wings are hung the wrong way round

- `t30a03b1` and `t30a03b2` are MM8's two wings of **one** round-arched double door: b1 has the arch's left half and
  its handle at its right edge, b2 the right half and its handle at its left edge. Side by side as b1|b2 they make one
  arch with both handles in the middle (`t30a03_pairs.png`, left).
- `d3/places.py` hangs them b2|b1 as seen from the side that is looked at. Measured on the outward faces (normal
  pointing out of town; leaf order along the viewer's right): the east gate's outer pair has b2 on the left (16512 to
  16640 along the wall, u running 0→128 left to right, so not mirrored) and b1 on the right (16640 to 16768). The inner
  pair, seen from inside, is the same, and so are both pairs of the south gate. All **8 leaves, 4 pairs** are swapped. Swapped, each leaf shows its arch's frame at the meeting
  edge with the stone of the picture's corner between them: two arched doors side by side, exactly the pin. The
  player's "mirror the doors into one big door" is literally the fix.
- Why no check saw it: `t30a03b1/b2` are classed `feature` without `door` in `engine/models/texture_classes.yml`, so
  `door_check.py` skips them, and its `group_doors` pairs faces only within one model while each leaf is its own
  `thing:*_gate_*_l|r` model. The studio audit's `pairLeaves` does pair across models, but skips unclassed pictures.
- Height is fine: the leaves are 320 with 64 under the road, 256 showing, the picture once.

### D3 p2, the guild gate: half of a whole double-door picture, at twice its size

- `hclgdr` (MM6's hc set, the same family as the quarter's `hcwall`) is one 256 × 256 picture of a whole double door:
  its two columns, the carved crown, two leaves with stained-glass fanlights.
- The `doorway` `thing:dd19_gate` is 256 × 256 and lays it with **u 0..128 over 256 units: 0.50 of the picture across,
  stretched 2×** (the left column and the left leaf: the pin). The studio lays a door picture at its own width only
  when the classes know it as a door (DOORS.md, D-91 §3); `hclgdr` is classed `tile` without `door`, so it falls back
  to 128 texels. `doors.part_picture` (door_check and the audit) would have failed it at 0.50 had it been classed.

### D6 p1, Necropolis: three door bays in one small town

| Building(s) | Door now | Why |
| --- | --- | --- |
| guild, temple (walls 512, under D-180 (b)'s 640) | pair 256 × 288, round arch, `xvtdoorw` | gen.py `door_height: 288`, `leaves: 2, arch: round` |
| market, embalmer, tavern (one storey) | pair 256 × 256, square, `xvtdoorw` | stand-in wing `t09a03a` → `house_doors.double_doors_sketch` made a pair → kit WINGS |
| six tombs | single 118–122 × 256, `xvtdoor` | `t09a03c` single, bay laid by rule |

### The same in the other towns (building doors of district plots)

| Map | Singles (width) | Pairs | Out of 112–144 × 256 |
| --- | --- | --- | --- |
| D1 Castleview | 16 (126–144) | **33** (houses 18, drawkcab 4, gemsmith 3, alchemist, armour, bank, inn, stables, tavern, training, weapons; town hall) | — |
| D2 Sprite trees | tree hollows `tavsmdr` 99–187 (unclassed; not kit houses) | — | not kit buildings |
| D3 Sandcaster | 39 (128–138) | 0 | wizard towers `wq_houses` 3 × **190** (D-196's fit stretches `xvdoor` 1.48×) |
| D4 Lakeside | 2 | **13** (houses 9, smithy, tavern, yachts; guild 256 × **288**) | guild 288 |
| D6 Necropolis | 6 (118–122) | **5** (2 at 288, arched) | guild, temple 288 |
| X1–X7 (Cloudside) | ~170 (100–144) | **1** (Vertigo Town Hall, the user's approved pilot) | X1 armour shop 106, X2 Barok's hut 100, X4 Carlawna's hut 100, X5 Glom's burrow 132 × **192** (picture cut to 0.75 down) |

So Cloudside's towns are already one door each (a single kit door) except the approved town hall; Darkside's pairs
are accidental, inherited from the MM7/MM8 stand-in wing pictures (`7hhr1d1` on D1/D4's rich houses, `t09a03a` on D6)
that F2 turned into pairs before the kits came. D1 and D4 mix pairs and singles in one town just as D6 does, so they
would be pinned next. All D-180 rows on D1, D4, D6 are house scale (door walls 256–562 high): no building in these
towns falls under D-180 (b).

## DECISION

**One door bay for every house-scale building of a Xeen town: the kit's single door, one leaf 128 × 256, square-headed,
the picture laid once. Pairs only where a door is a gate, a town hall or a D-180 big building, and a pair is always the
two wings of one door, the left wing on the left as seen from its side. Fix the two Sandcaster gates; rebuild D1, D3,
D4, D6; three new door checks.**

1. **The town door (all kits, all maps, in `common/classic_kit.py` + `classic_kit.yml`).** A district plot's door that
   is not big by D-180 (b) (door wall ≥ 640 and a type word or a front ≥ 1,024), does not lead into a BLV (D-180 (a)),
   and is not a town hall (`town_hall` in the building id or title) is a **town door**: the kit drops the door's
   `leaves` and `arch` and the part's `door_height`, and lays the kit's single door (`xvdoor`, `xvsdoor`, `xvtdoor`),
   never the WINGS, on one leaf. Its height is the storey (256). Add to `classic_kit.yml`:
   `town_door: {width: 128, height: 256, pair_words: [town_hall]}` and one comment line naming D-203. The kit already
   runs after `double_doors_sketch` in every generator, so this one place undoes the stand-in pairs everywhere.
   - Town halls keep the kit's wing pair, 256 × 256 (X1's approved pilot; D1's `cv_town_hall`).
   - D-180 (a)/(b) and D-190 doors are unchanged. D-196's fit stays for towers' single leaves wider than 128.
   - Sites: D1 32 pairs → singles (town hall stays), D4 13 → singles (the guild's 288 too), D6 5 → singles (guild and
     temple lose `door_height: 288` and the round arch in `d6/gen.py`'s `hall` branch; delete them there too so the
     generator says what is built). The tombs stay.
2. **Leaf width on facets and narrow fronts.** A town door's leaf is 128 (112–144 where the studio lays the wall by
   rule). Where it comes out otherwise, the generator lists the door wall's bays round `['door', 128]` (as D6's pods
   do on a round facet: `{'<facet>': [['wall', a], ['door', 128], ['wall', b]]}`): D3's three wizard towers
   (`wq_houses`, 190 now) in `d3/places.py`'s `house_parts` for `tower` kind. Cloudside's four (X1 armour shop 106,
   X2 Barok's hut 100, X4 Carlawna's hut 100, X5 Glom's burrow 132 × 192) at each map's next rebuild (below).
3. **Sandcaster's gates (`d3/places.py`, the gate loop).** Hang the wings so that, seen from the side each pair faces
   (outer pair from outside, inner pair from inside), `t30a03b1` is on the left and `t30a03b2` on the right: one arched
   double door per side. The east and the south gate both (8 leaves). Sizes, clicks and conditions unchanged. Fix the
   side arithmetic (its comment "the outer pair's left is along -al" is wrong for the face that is seen), not a swap
   of names only, so the inner pair comes out right too.
4. **The guild gate.** Keep `hclgdr` (the hc family of the quarter's walls; ornate, as a guild gate should be) and lay
   it **whole, once, over the 256 × 256 doorway**: half its present scale, which is what the player asked first. At the
   source: `tools/xeen/texture_classes_overrides.yml` `hclgdr: {class: feature, door: single}` (its 256 × 256 size from
   the picture), regenerate the classes; the studio then lays it at its own width. If the rebuilt capture still shows
   0.50, write `textures: {door: {texture: hclgdr, fit: true, size: [256, 256]}}` in `places.py` instead.
5. **Door pictures the checks must see (overrides, regenerate `texture_classes.yml`).** `t30a03b1: {class: feature,
   door: wing, hand: left, twin: t30a03b2}`, `t30a03b2: {class: feature, door: wing, hand: right, twin: t30a03b1}`,
   `hclgdr` as above, `tavsmdr: {door: single}` (D2's tree doors), `c1d1`, `xkportc` `{door: tile}` (grate,
   portcullis). New field `hand: left|right` (the hinge side of a wing as painted) on every wing used on a Xeen outdoor
   map: `xvdoorw`, `xvsdoorw`, `xvtdoorw`, `chb1dl`, `gkp103a`, `t09a03a`, `xdgiantd`, `xdpyrdor` (left, to be
   confirmed on their pictures; all installed pairs show the left leaf unmirrored and the right mirrored, so they pass).
6. **The check (`tools/xeen/door_check.py`), three rules, errors:**
   - `doors.town_leaf`: a door of a district plot (`building:` model of a sketch plot) that is a town door by rule 1 and
     is not one leaf 112–144 wide and 248–264 high. Plots on `classic_kit.yml`'s `leave_walls` (D2's tree hollows) are
     not town doors. Cloudside's four sites are listed in a `TOWN_LEAF_LATER` set and print as warnings until their
     map's rebuild removes them (D-142's "at the map's next rebuild").
   - `doors.wings_swapped`: a pair (grouped **across models** in one plane within 16, as the studio's `pairLeaves`
     does; `group_doors` gains that, which also stops the gate leaves reading as lone wings) whose leaves, seen from the
     face's front, show a right-hand wing unmirrored on the left or a left-hand wing unmirrored on the right (hand from
     the classes; u direction from the face's `texture_us` along the viewer's right). Fails D3's 4 pairs today.
   - `doors.unclassed`: an upright clickable face of the built map whose texture the sketch names as a door picture (a
     `textures.door` of a plot, part or structure, a `doorway`'s door, or the wall picture of a gate leaf: a `wall`
     structure whose effects hide itself) and that has no `door` class, flat black faces excluded (D-189). The studio
     lays such a picture at 128 texels and every door rule skips it: `hclgdr`, `t30a03b1/b2`. After rule 5 nothing on
     the 13 outdoor maps fails it.
   - The orchestrator adds `door_check.py xeen_x1 … xeen_x7 xeen_d1 … xeen_d6` to `tools/xeen/regressions.sh` as its own
     block once it is 0 (as D-195 did for campfires).
7. **Rebuild with bakes: D1, D3, D4, D6** (D3 and D6 carry the pins; D1 and D4 because their towns mix the same
   way). Checks per §5.1 plus `door_check.py` 0, `oymap audit` `doors.*` 0, `towns.py --strict`, `house_signs.py`
   (signs hang on bay 0, unchanged), `town_feel.py`, the playtests. Captures at the three pins' poses and one street
   view per town (`render hud off`); resolve D3 p1, D3 p2, D6 p1 with them.

## WHY

- **What the player asked.** D3 p1 asks for one big door: the picture already is one, hung backwards. D3 p2 asks for a
  smaller picture or another door: the picture is shown at twice its size and half of it. D6 p1 asks for one opening
  everywhere: Necropolis has three. All three are the same family as D-196 and F74: a door picture whose class or
  hanging is wrong, which the checks could not see.
- **Why singles, not pairs.** By sites the single is the world's town door (~230 singles against 52 pairs, all of them
  on Darkside but one, and those pairs are leftovers of stand-in pictures, not a choice). D-180 already says "town
  houses keep 128 × 256 (MM6–MM8's leaf)" and D-190 "house-scale temples and guilds keep 128 × 256". The kits come
  from Clouds of Xeen's town, whose houses have one door. Cloudside needs no change; Darkside follows it.
- **Why one place.** The pairs are made by `double_doors_sketch` from the stand-in wings and turned into kit wings by
  the kit; the kit already runs last on every town and owns the door picture. Rule 1 there fixes D1, D4, D6 and every
  future town together, and the check keeps it.
- **Why the town hall exception.** The user approved X1's Town Hall pair in the Vertigo pilot; D1's is the same. Two
  buildings; a landmark door on the town's seat reads as intended, not as noise.
- **Why keep `hclgdr`.** It is the quarter's own family (`hcwall`), whole it is the ornate guild door the place wants,
  and it costs one class row. Rejected: the stone kit's wing pair (`xvsdoorw`): a sandstone kit door in a pink hc
  frame is a family mismatch on the one gate meant to look special.
- **Why a `hand` field.** No other rule can tell b2|b1 from b1|b2: both are two wings, mirrored or not. The hinge side
  is a fact of the picture; written once in the overrides, it guards every pair, including self-twins hung the wrong
  way round.
- **Options rejected.** (a) Pairs on every town building: 170+ Cloudside doors and D3's 39 change, against the
  approved Cloudside look. (b) Necropolis only: leaves D1 and D4 mixed, the next pins. (c) Studio change to lay a
  single door's bay at exactly 128 on walls laid by rule: an A1 build for drift of 116–144 that nobody sees; the few
  real outliers are fixed by listing bays in their generators. (d) Fixing the gate by hand on the L4: lost on the next
  generator run.

## Cost and risk

- Rebuilds and bakes: **D1, D3, D4, D6** (four outdoor bakes under `bake.lock`, about a day for A6 with captures).
  D3 and D6 are needed for the pins anyway; D1 and D4 add two. Cloudside: none now; four sites at their next rebuild.
- What changes for play: door events, houses and bay positions stay (a pair's 256 bay becomes a 128 bay at the same
  middle); walls laid by rule re-lay their windows round the narrower door. Rebuilt maps reset their saved state as
  usual. No engine change, no MM6–MM9 effect (classes feed only the studio and the checks; the gates' textures are
  data).
- Risk: the class rows also feed the studio's laying rules (that is how `hclgdr` gets fixed). Classing `t30a03b1/b2` as
  wings does not make the studio pair the gate leaves (they are `wall` structures, not building doors). After the
  overrides, run `oymap audit` on every Xeen outdoor map: any new `doors.*` finding is fixed, not kept.

## WHO ACTS

- **A6** (Darkside, the kit and the overrides' reviewer): rules 1–5, the D3/D6 generator edits, D1/D3/D4/D6 rebuilds
  with bakes, captures, pins resolved. About a day.
- **A5** (`door_check.py`, as D-190/D-197): rule 6's three checks and cross-model grouping, `TOWN_LEAF_LATER`. Half a
  day. Then the Cloudside lanes (A5) fix the four listed sites at each map's next rebuild.
- **Orchestrator:** the regressions.sh block once 0; the DECISIONS row.

## REVERSIBLE

Yes: one kit rule, a few class rows and generator lines, four rebuilds. Confidence **75 %**. Least certain: that the
player meant "one door kind" rather than "one bay size" (both are met: every town door 128 × 256, one picture per
kit); and whether a 128 × 256 door looks small on Necropolis's two-storey guild and temple (512 walls). If the captures
say so, those two take the town hall's 256 × 256 pair by adding `guild`/`temple` to `pair_words` for D6 only. Not
investigated, seen in passing: a flat black rectangle on the ground near the camera in `shots/d6/07-house1.png`
(13,900, −10,496) for the outdoor lane to look at.

## SUMMARY ROW

`| D-203 | 2026-11-27 | Darkside's town doors and openings (D3 p1, D3 p2, D6 p1; panel of three) | One town door: every house-scale district building (not D-180 (b), not into a BLV, not a town hall) takes its kit's single door, one leaf 128 × 256, square, picture once; classic_kit.py drops stand-in pairs (D1 32, D4 13, D6 5 incl. the 288 arched halls), town halls keep the wing pair; D3's wizard towers list a 128 door bay (190 now). Sandcaster's east and south gates hang t30a03b1 left, t30a03b2 right (all 4 pairs were swapped: two arches); the guild gate's hclgdr laid whole (was 0.50 at 2×) via a door class. door_check: doors.town_leaf, doors.wings_swapped (new hand: field, cross-model pairs), doors.unclassed; regressions.sh once 0. Rebuild D1, D3, D4, D6 with bakes; Cloudside's 4 outliers at next rebuild. 75 % | A6; A5 (door_check); orchestrator |`
