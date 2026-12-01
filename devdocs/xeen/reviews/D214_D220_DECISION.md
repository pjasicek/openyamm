# D-214 to D-220: the sixth pin round's design questions (decider, 2026-11-30)

Brief: [DECIDER_BRIEF_20261130.md](DECIDER_BRIEF_20261130.md). Round: [PLAYER_FEEDBACK_20261130.md](PLAYER_FEEDBACK_20261130.md).
Read-only answer. I made five captures on the current `assets_dev` maps (binary `build/game/openyamm`, HEAD) under
`output/xeen_fb/p10_decider/`: `x1_water_reflector.png` (X1 p32's pose), `x5_earth_reflector.png` (X5's Reflector
from 750 north), `d6_p6.png` and `d6_p7.png` (the two D6 pins' poses). I also made two texture contact sheets,
`mm6_chests.png` and `mm7_chests.png`, and `hull_vs_swll.png` (`xahull`, `xahullbn`, `swll4dk`).

---

## D-214: X1 p32 and X7 p9, the Reflectors (M37)

**Facts.** X1, X6 and X7 build their Reflector as a studio `obelisk` (8 sides, 384 high, the map's rubble stone):
`x1/gen.py` 1482, `x6/places.py` 676, `x7/places.py` 452. X5 builds a different thing, a `portal` 256 in radius with
a bronze `xngong5` disc (`x5/gen.py` 1307). Nothing on any of the four maps changes when the Reflector is switched on:
the hook (`m37.reflector_<el>`) sets the qbit and prints a line. The `portal` form is also what Xeen's Magic Mirrors
use (radius 112, every town), and it is MM8's look for an elemental plane gate. So X5's disc already reads as a
mirror or a gate. A fountain would read as one of Xeen's 30-odd drinkable stat fountains. Xeen already has the right
art for this: four element "core" panels (`xcorefire`, `xcoreair`, `xcoreearth`, `xcorewater`; 128 × 256, Castle
Xeen's cores, D-51). Each is a window of fire, violet lightning, green earth or blue water in the same riveted teal
hull metal (`xahull`) as the rim wall each Reflector stands beside. The water text says "The creek beside it runs
backwards", but X1's Reflector at cell (102, 96) has no creek beside it. Pitchfork Creek is in the west and centre.

**DECISION.** One form for all four, built from one shared kit function and existing art. No Meshy, no new model.

1. **The machine.** A square column of Ancient metal at each map's present Reflector spot (X5's on its ledge in place
   of the portal, X1, X6, X7 in place of the obelisk):
   - a plinth 320 × 320, 64 high, `xahull` on its sides and top;
   - on it, the column 192 × 192 and 384 high (top at 448 above the ground). Each of its four sides shows exactly one
     whole element panel at 1.5× (192 × 384), with the frame visible on all four edges (`fit`);
   - a cap 224 × 224, 32 high, `xahull`, about 480 high in all.

   The column must be its own structure, separate from the plinth and the cap, so that `set_texture` changes only the
   panels. The click (the M37 hook, D-144 status line) is on every face of all three parts. The title stays
   "<Element> Reflector". Keep 320 clear round the plinth: no props, no scatter.
2. **Off and on.**
   - **Cold** (before `m37.<el>`): the panels show a dark copy of their own core, `xcdfire`, `xcdair`, `xcdearth`
     and `xcdwater`. There is no light and no hum.
   - **On** (`m37.<el>` set): `set_texture {of: <column>, from: xcd<el>, to: xcore<el>}`, show the element's glow
     decoration (light), and switch the hum on.
   - A load event (condition the qbit) puts the On state back on every load. The click applies the same three
     effects at once, after the hook, when the qbit is set (X7's `evt:cleft_state` / `x7.orc_outpost` pattern).
3. **The four dark panels** (A6, free, no generation): a PIL script under `level_generation/projects/xeen/common/`.
   It reads `assets_source/worlds/xeen/textures_x4/xcore<el>.png` and leaves the riveted frame untouched. Inside the
   window it sets brightness to 30 % and saturation to 40 %, and adds one soft diagonal sheen of about +8 luma, so the
   element can still be made out behind dark glass. Register the four in `texture_classes.yml` like the cores
   (feature, 128 × 256) and cook them like the other x4 textures. Until they exist, the column is built with the lit
   cores and only the light and hum change. That stand-in ends when the textures land; it is not left in.
4. **Light.** Four Xeen decoration rows, 4071–4074: `xeen_reflector_fire`, `_air`, `_earth` and `_water`, hint
   "Reflector". Each has no sprite and only its light, like engine row 669 `outlight1`: radius 0, height 0,
   LightRadius 320 (the engine doubles outdoor decoration light to 640). The colours follow the panels:
   - fire 255,120,40;
   - air 180,130,255;
   - earth 150,230,70;
   - water 80,180,255.

   Each map places one at the column's centre, 192 over the plinth top, `hidden: true`. A hidden decoration's light
   is already dropped outdoors (`OutdoorSpatialFxRuntime::syncDecorationEmitters`). No Xeen map bakes lamps, so
   nothing needs renewing.
5. **Sound.** One bed entry per map in `level_generation/projects/xeen/common/beds/<map>.yml`, D6's `sound:alamar_hum`
   pattern: `{id: sound:reflector_hum, at: <the column>, sound: humming, radius: 1536, inner_radius: 384, volume:
   0.4}`. It is switched by its map variable `AmbientSound<key>`: 2 (off) while cold, 1 (on) in the load event and the
   click. The source's line is "The Reflector hums quietly", and the engine already has row 202 "humming".
6. **Text** (A3, `source/quests/m37.yml`): `reflector_water.text` becomes "The Reflector hums quietly. Behind its
   glass the water starts to run, backwards for a moment, then thinks better of it." The other three texts and every
   fail and else text stay.
7. **Check.** `tools/xeen/check_reflectors.py` (A5) reads the four installed maps' L4 and ids.lock. For each map it
   needs the column with `xcd<el>` (or the cores until step 3 lands), the glow decoration hidden at start, the load
   event on the right qbit, and the click running the hook and then the three effects. The four maps' walk playtests
   (`gen_walk.py`, which already click their Reflector before M36) get one step after setting `m36.started`: click,
   then assert the glow decoration is shown and the qbit set. The check joins `tools/xeen/regressions.sh` at 0.

**WHY.**
- The player asked for "a fountain" and "a fire fountain". What they meant is that a plain obelisk does not say
  "machine of the element" and never changes. The core panels say both: they are the Ancients' own vocabulary, in
  the same hull metal as the rim the player is looking at, and they read from a distance.
- Rejected:
  - fountains (they would be mistaken for Xeen's stat fountains, and there is no fair "earth" or "air" liquid);
  - X5's portal disc for all four (it reads as a Magic Mirror or an MM8 plane gate);
  - the planes' element pedestals or daises beside the obelisk (indoor-only models; the dais's sign would sit under
    the column, and the obelisk would still not say "machine");
  - a recipe-built model (S time for what four textures already show);
  - an element "beam" from the `wayup` models (there is no water one, and they mean "a way up" on D7 and the planes).
- The four dark textures are the only new art: small, free, derived. They are within the texture budget.
- Precedents: D-201 (existing pieces first); D-144 (the click and the status line); X7's load-state events; D6's hum
  switched by its map variable.

**WHO ACTS.**
- A6: the four dark textures; X5's Reflector.
- A5: the shared kit function `reflector()` in `tools/xeen/kit_pieces.py`, X1, X6 and X7, the check.
- S: rows 4071–4074 (data only, no model).
- A3: the one water text.
- About one session for A5/A6 together, then four rebuilds and bakes.

**REVERSIBLE.** Yes. 75 %.

**SUMMARY ROW.** `| D-214 | 2026-11-30 | X1 p32 / X7 p9: what a Reflector looks like, off and on (decider) | One form for all four (X5's portal and X1/X6/X7's obelisks replaced): an Ancient column 192 × 192 × 384 on a 320 × 64 xahull plinth under a 32 xahull cap, each side one whole element core panel (xcore<el>, fit at 1.5×); cold it shows a darkened copy xcd<el> (4 free derived textures; lit cores meanwhile), on (m37.<el>) set_texture to xcore<el> + a hidden-until-on light row 4071–4074 in the element's colour + the `humming` bed sound via AmbientSound<key>; load event and click; X1 text loses the non-existent creek; check_reflectors.py + walk steps. No fountain (reads as a stat fountain), no portal (reads as a mirror/gate). 75 % | A5 (kit, X1, X6, X7, check), A6 (textures, X5), S (rows), A3 (text) |`

---

## D-215: DD-16 p1, a wooden chest in Corak's Pod: chests on Xeen's machine maps

**Facts.** DD-16's two chests (`chest:locker`, `chest:stores`, both described as lockers in their notes) have no
`kind`, so they take the world's default, MM7's wooden `7gt002`. The studio's chest kinds are MM6's `ch1` to `ch5`,
MM7's `7gt002`, MM8's `gt002` and the sloped `ch001` to `ch006` (`core/ChestKinds.cpp`), indoors and outdoors. Xeen
maps already use MM6's `ch1` to `ch4`, so MM6's chest textures load in Xeen. MM6's **`ch5`** is the orange Ancient
chest with a red button and green lights, and MM6 shipped it on `sci-fi.blv`, the Control Center: the Ancients' ship.
It is exactly the convention for this. MM8's `ch003`/`ch004` are plain steel chests, metal but not "futuristic".
Hesper's `hh_pod_chest` is a Kreegan hive model, the wrong makers, and it belongs to another world's package.

**DECISION.**
- **Look.** A chest on a machine floor of Xeen is MM6's Ancient chest, `kind: ch5` (`chest_kind: ch5` outdoors). Its
  size, lid and the rest of its behaviour stay as now. No new texture, no re-skin.
- **Where (the rule a check enforces).** A chest takes `ch5` when the room it stands in is a machine room. A machine
  room is one where at least 50 % of its wall face area carries textures of the Ancients' machine family:
  - names starting `sf` (MM6's Control Center);
  - names starting `sw` (the Control Center kit Xeen's ship maps use: `swll4dk`, `swgirder`, `swdoora` and the rest);
  - names starting `xa` (Xeen's Ancients: `xahull`, `xaenergy` and the rest);
  - `trek*`, `gn_mtl*`, `xfgrid`.

  By today's sources that covers every chest of DD-16 Corak's Pod, DD-17 Castle Alamar, FD-01 Alamar Depths and
  DD-22 Sheltem's Pod, plus the machine rooms of FD-04, XD-19 and DD-15 (the check decides room by room). Outdoors,
  D6's `thing:ancient_locker` (on the Ancient field) takes `chest_kind: ch5` too.
- **What stays wooden or iron.** Every other chest: stone dungeons, caves, pyramids' stone halls, Castle Xeen's stone
  rooms, towns and every other outdoor chest keep their present kind.
- **Check.** `tools/xeen/check_chest_kinds.py` (A7) reads each L4's chests and the built BLV's room walls. It reports
  `chest.machine_wood` (a machine room's chest that is not `ch5`) and `chest.machine_out` (a `ch5` outside a machine
  room) as errors, and joins `regressions.sh` at 0. Then the affected maps are rebuilt at their next rebuild in this
  round (DD-16 and DD-17 are open in the dungeon agent's pins anyway: DD-17 p1's sunk chest takes `ch5` when it is
  re-placed).

**WHY.** The rule reuses MM6's own answer to the same question (the Ancients' chest in the Ancients' ship), it costs
no art, and its family test is mechanical. Rejected:
- MM8's steel chests (metal, but medieval in shape and straps);
- a free re-skin of the Xeen chest in `xahull` (a new kind or a `surface` override on every chest, and it would still
  be a plank chest's shape with a metal picture);
- Hesper's pod chest (Kreegan art, and another world's package: it would need a copy and bindings for a worse fit);
- a rule by map list (FD-04, XD-19 and DD-15 mix stone and machine rooms).

If the orange looks garish against DD-16's bronze rooms in the dungeon agent's capture, it is still MM6's chest in
MM6's Ancient rooms. Keep it, and note it for the user rather than re-skinning.

**WHO ACTS.** A7/A8 (the dungeon agent): the check and the `kind` on each map at its rebuild. A6: D6's locker. Small
(a script plus one line per chest).

**REVERSIBLE.** Yes. 85 %.

**SUMMARY ROW.** `| D-215 | 2026-11-30 | DD-16 p1: chests on Xeen's machine maps (decider) | MM6's Ancient chest kind ch5 (the Control Center's, sci-fi.blv; already a studio kind, textures load in Xeen) for every chest in a machine room: ≥ 50 % of the room's wall area in sf*/sw*/xa*/trek*/gn_mtl*/xfgrid (all of DD-16, DD-17, FD-01, DD-22; FD-04, XD-19, DD-15 room by room; D6's outdoor Ancient locker); every other chest keeps its kind. check_chest_kinds.py chest.machine_wood / chest.machine_out → regressions.sh. No re-skin, no Hesper model. 85 % | A7/A8 (check, maps), A6 (D6 locker) |`

---

## D-216: D6 p6, "the mirage looks strange"

**Facts.** No mirage exists in D6's design: none in `d6/gen.py`, NOTES.md, the L1 decision D-49 or any DECISIONS row.
The only "mirage" in Xeen is XD-10's cave rock. At the pin's pose, looking west-north-west, my capture (`d6_p6.png`)
shows the same thing as the pin: **Castle Alamar itself**, whole (`set:alamar`, before `m33.done`), on its mesa
beyond the lava moat. The keep is 1,536 square and 2,560 high, the towers 768 square and seven storeys, about
8,500 away. It is built of plain blocks whose walls are `swll4dk`, a 128 × 256 tile with a heavy panel frame, so the
walls read as a fine grid. In D6's haze (view_distance 1.8; ash on 40 % of days thickens it) that grid fades to the
grey of the sky, so the castle reads as a pale, see-through stack of boxes. D-49 asked for "Alamar in teal Ancient
steel"; the ruin is already `xahullbn`, the burnt version of `xahull`, but the whole castle is not `xahull`.

**DECISION.** No mirage, and no engine work. Castle Alamar should read as a solid castle of the Ancients:
1. In `d6/gen.py` `ALAMAR_TEX`, set `wall`, `post_left`, `post_right` and `gable` from `swll4dk` to **`xahull`**. Set
   the curtain wall's `wall_tex['wall']` to `xahull` too. Keep the `xaenergy` storey panels, the `gn_mtl03` trim, roofs
   and bands, and `swdoora`. The whole and the ruin then match (`xahull` / `xahullbn`), as D-49 meant.
2. Silhouette: in `square_tower()`, the `crown` part (keep and the four towers) is set back 128 on every side (size
   −256, centred). Each top then steps in instead of ending in a flush box.
3. Rebuild D6 and bake (A6, §5.1). Check against captures at the p6 pose and at D6's signature view, on a clear day.
   At the p6 pose, the castle's wall pixels must differ from the sky behind them by at least 25 in mean luma (0–255).
   The lit panels show on the keep at the signature view. On ash days the castle fades further: that is the designed
   haze, not a fault.

**WHY.** The "translucent" look is distance fog over a low-contrast, fine-grid wall, not a rendering fault: nothing is
drawn translucent. `xahull`'s large dark-teal plates (`hull_vs_swll.png`) hold their colour in haze, as the rim hull
does on every map. A stepped crown is the cheapest change that stops the towers reading as boxes. Rejected:
- a real mirage (translucency, shimmer, fade on approach): an engine feature for a thing the design never had, and
  it would make Alamar, the Act V goal, look unreal;
- thinner fog (the distance is tuned for the signature views, D-49);
- leaving it as is (the player read it as broken).

**WHO ACTS.** A6 (D6: two texture lines, the crown set-back, rebuild, bake, captures). Small.

**REVERSIBLE.** Yes. 80 %.

**SUMMARY ROW.** `| D-216 | 2026-11-30 | D6 p6: "the mirage" (decider) | There is no mirage: it is Castle Alamar whole (set:alamar), 8,500 away in D6's haze; its swll4dk fine-grid walls fade to the sky's grey and read as see-through boxes. Walls, posts, gables and the curtain wall → xahull (D-49's teal Ancient steel; matches the ruin's xahullbn); xaenergy panels and gn_mtl03 kept; every crown set back 128 a side; rebuild + bake; captures at the p6 pose (castle vs sky ≥ 25 mean luma, clear day) and the signature view. No engine work. 80 % | A6 |`

---

## D-217: D7 p2 and p10, flyers over the void; the rule for open-air BLVs

**Facts.** D7 is one room (`room:air`) over a safety floor far below (X8's fall zone), so the void under the roads is
part of the room. Its placed groups are griffins (12), Cloud Dragons (8) and two golem rows (30). Every L4 post is an
`[x, y]` that the studio drops to the floor under it. A post over the void therefore lands on the safety floor, far
below the roads, which is where the pins see dragons and griffins. The golem pins are the same fault, already being
fixed. The engine's leash is horizontal only (`tacticMoveLeavesLeash`). A flyer climbs or sinks only toward a target
(`GameplayActorAiSystem.cpp` near line 2658), so a flyer with no target stays at whatever height it was left. Fly is
restricted in Xeen, so a party on a road can only shoot at what is not beside it. MAW's "Cleared n / m" counts every
hostile placed monster.

**DECISION.** Rule for every open-air BLV (D7, X8, X9, P1–P5, and any later one):
1. **Posts on floor.** Every placed monster's post, flyers included, lies on a walkable floor face the party can reach
   (the audit's reach graph), never over the void.
2. **Flyers stay near the floors.**
   - Flyers (`fly: Y` rows) get `leash: 1536` on these maps.
   - Horizontally a flyer may go out over the void, but no more than 1,536 from the nearest walkable floor.
   - Vertically it stays between 128 below its post's floor and 1,024 above it. It never goes under the road deck,
     where the cloud slab hides it and blocks shots.
   - A flyer pursuing the party comes to the party's height (the engine already does this). A party that cannot fly
     can always melee or shoot it. The leash band keeps a fleeing flyer from going out of reach.
3. **No exemption in MAW's counter.** A flyer that strays is a fault the check catches. The counter stays as it is.
4. **Check.**
   - Static (A5, extending `tools/xeen/check_arrivals.py` or a new `check_open_air.py`): `post.void`, a post not
     over a party-reachable floor; `flyer.unleashed`, a flyer without leash ≤ 1,536.
   - Dynamic (`playtest_flyers.yml` on every open-air map with flyers): the party is immortal and does not attack. It
     stands on the road 1,500 from each flyer group for 40 s, then moves 6,000 away for 40 s. Every flyer is sampled
     each second, and the playtest fails if one is more than 1,664 from the nearest walkable floor (plan distance),
     lower than its post's floor − 128, or higher than + 1,024. At the end each flyer must be within leash + 256 of
     its post.
5. **Engine (A1), only if needed.** If the dynamic playtest fails once posts and leashes are right, A1 adds, test
   first and for every world: a flying actor with a post leash also keeps to the height band (post z − 128 to post
   z + 1,024). Outside it, the actor steers its vertical move back toward the band whether or not it has a target.
   A doctest, plus D7's playtest as the closing test. MM6–MM9 flyers without a leash are unchanged.

**WHY.** MM6–MM8's flyers (outdoors and MM8's open planes) circle near what they guard and come down to the party;
they are never parked out of reach. The fault is data (posts dropped onto the safety floor), so data and a check come
first; engine work only on evidence (as D-192). The 1,536 band keeps flyers in bow and spell range of a road without
pinning them over it, which would make them walkers with wings. Rejected:
- forbidding flyers over the void (they are the map's sky life);
- a counter exemption (it hides faults);
- a Lua teleport-back net (a hack over data that should be right).

**WHO ACTS.**
- A5/A6 (the open-air maps' outdoor agent): posts and leashes on D7, X8, X9 and P1–P5, the static check, the
  playtests.
- A1 only if step 5 is needed.
- Orchestrator: `regressions.sh`.
- About half a session.

**REVERSIBLE.** Yes. 70 %. The band numbers are judgement; the playtest may show 1,536 is tight on the widest gaps.
Widening to 2,048 is acceptable without asking.

**SUMMARY ROW.** `| D-217 | 2026-11-30 | D7 p2/p10: flyers over the void; the rule on open-air BLVs (decider) | Every post on a party-reachable floor (posts over the void drop to the safety floor: the pins' dragons and griffins). Flyers on D7, X8, X9, P1–P5: leash 1,536; may go over the void ≤ 1,536 from the nearest walkable floor, never lower than post floor − 128 or higher than + 1,024; pursuit brings them to the party (a party without Fly can always hit them). No MAW counter exemption. Checks post.void, flyer.unleashed + playtest_flyers.yml (40 s near, 40 s away, sampled each second). A1 adds a vertical leash band for flyers only if the playtest fails with correct data. 70 % | A5/A6 (maps, checks, playtests), A1 (only if needed), orchestrator |`

---

## D-218: XD-17 p4, Shangri-La's rim

**Facts.** XD-17 is an open-air BLV valley. Its cliffs rise from the foot ring (0) through a mid ring to a crest of
2,333–3,304 (`xd17/geo.py`). The profile climbs about 1.26–1.42 up per 1 across, i.e. 52–55°, so the cliff faces'
normal z is about 0.6. The party's indoor slope rule (`IndoorSlopeRule::Party`) walks any floor face with normal
z ≥ 0.1, so the whole cliff is a slope the party can walk up. That is how the player reached z 3,264 and looked down
on the roofs. Just over the crest is the sky ceiling, and behind it only a back slope.

**DECISION.** Block the climb: a sheer band the party can see, not an invisible wall.
1. In `xd17/geo.py`, the cliff profile begins with an upright riser at the foot ring. The rock goes from 0 to
   `max(640, 0.25 × crest)` within 48 of the foot (normal z < 0.1, a wall to the engine). Above it, today's slope and
   crest continue unchanged in look.
2. The two bluffs, the throat and the falls' notch keep their designed shapes. Where a designed way leaves the
   valley, the riser stops at that way's walls. The falls' lip at about 1,900 sits above the riser.
3. **Rule for every open-air BLV with a rock rim** (XD-17 today; P1, P3 and any valley or crater BLV built later):
   no floor face the party can reach from the map's arrivals may be more than 128 above the highest designed
   walkable floor of the room it rises from, unless the face is in a room or path listed as designed. The rim is
   reached only where the map means it.
4. **Check.** Extend the reach audit (A1's `oymap audit --reach`, or `tools/xeen/check_open_sky.py` if simpler; the
   lane picks): walk the built BLV's floor faces by the engine's party rule (normal z ≥ 0.1, steps ≤ the engine's
   step-up). Report `reach.rim` for any reachable face above that limit. XD-17 must be at 0. P1 and P3 are run and
   their findings fixed at their next rebuild (P1 p1's and P3 p1's stuck pins are on rock edges and may be the same
   fault). The check joins `regressions.sh`.

**WHY.**
- MM6–MM8 dungeons' rock walls are walls. A valley that can be climbed shows its roofs from above (XD-17 p1/p2's
  "strange roofs" come largely from this view) and runs into the sky ceiling and the void.
- Rejected:
  - an unseen wall (the round's FD-04 p3 already complains of one; it feels broken);
  - a ledge rule in the engine (it would change MM6–MM8's indoor slope behaviour for one map);
  - making the top worth reaching (it needs a path, dressing and a reason, and it ends at the ceiling just over the
    crest; the valley is meant to be enclosed).
- A visible sheer band is the simplest change and needs no new art (the cliff rock continues down the riser).

**WHO ACTS.** A5/A6 (XD-17 is an open-air BLV of the outdoor agent): `geo.py`, rebuild, bake, captures of p1, p2 and
p4. A1 or A5: the `reach.rim` rule. Half a session.

**REVERSIBLE.** Yes. 80 %.

**SUMMARY ROW.** `| D-218 | 2026-11-30 | XD-17 p4: Shangri-La's climbable rim (decider) | Block it visibly: the cliff profile starts with an upright riser at the foot ring, 0 to max(640, 0.25 × crest) within 48 (normal z < 0.1), today's slope above; designed ways (bluffs, throat, falls' lip) kept. Rule for open-air BLVs with rock rims (XD-17; P1, P3 checked): no party-reachable floor more than 128 above its room's highest designed floor except listed paths; reach.rim in the reach audit → regressions.sh. No unseen wall, no engine ledge rule, no summit content. 80 % | A5/A6 (XD-17), A1 or A5 (reach.rim) |`

---

## D-219: D6 p7, the mine mouth: the size and look of entered mouths outdoors

**Facts.** The pinned mouth is DD-10C's adit (`thing:dd10c_adit`, `d6/gen.py` 1388), a `cave_mouth` 1,024 square
with no `mouth` and no `floor` given. So it takes the default 512 × 384 arch, and its floor comes from the land under
it, a crag foot that rises 896 over two cells. The timber frame beside it (`thing:adit_frame`, posts 384 high) is a
separate building. My capture (`d6_p7.png`) matches the pin. A gravel slope (land, by its texture) rises inside the
mouth in front of the dark face and hides all but a strip about 80 high at its top. The opening is not too small;
it is choked. The previous round's 448-deep frames are the two **boarded** mines beside it: they are doors (D-189,
D-203) and are not this question.

**DECISION.**
1. **Size of a mouth the party enters** (a `cave_mouth` or `hatch` wedge with `into`), on every outdoor map: the
   opening is at least **384 wide and 384 high** above the floor at its front, two party heights. Adits with a timber
   frame use **512 × 448**: `mouth: {width: 512, height: 448, depth: 256}`. The frame's posts stand 32 outside the
   opening on each side (inner span = width + 64), are as tall as the opening, and the lintel sits on them. D6's adit
   gets exactly this: give the adit `floor: 2688` (the ledge), and move and resize `thing:adit_frame` to the
   opening.
2. **Clear throat.** Inside the mouth's outline, from the front to the dark face and across the middle 80 % of its
   width, neither the land nor the shell rises more than 32 above the front's floor. From 1,024 in front on the
   mouth's axis, at eye height (floor + 160), the whole dark face is in view.
3. **What fills it.** Black, as D-189 ruled for cave mouths and adits. No door picture and no lit throat (a lit
   throat invites a walk the map cannot give).
4. **Check** (A5's `door_check.py`):
   - `mouths.small`: an entered mouth under 384 × 384, or a timbered adit under 512 × 448;
   - `mouths.choked`: from the built ODM, terrain samples on a 32 grid inside the throat (as in 2) above front floor
     + 32. It also applies to `shelter` and `blocked` forms for the throat part only.

   Errors fixed on every outdoor map: DD-10A's adit on D1, DD-10B's on D2, D6's, X7's XD-16 mouth and cleft, and
   every other `into` mouth the check finds. It joins `regressions.sh` at 0.

**WHY.** The fix the player asked for ("a bit bigger") is mostly a clear throat. With the floor flattened, the default
opening already shows 512 × 384. The slightly taller timbered size and the frame matched to it give the adit the
presence of MM6–MM8's mine entrances, which are as tall as two parties. Numbers on the sketch and samples on the
built map are both mechanical. Rejected:
- a door picture (D-189 keeps cave mouths and adits dark);
- a lit throat;
- larger mouths everywhere (X7's 384 × 384 volcano mouth reads well).

**WHO ACTS.** A6 (D6, D1, D2), A5 (the two checks, X maps). Small per map; part of each map's rebuild this round.

**REVERSIBLE.** Yes. 85 %.

**SUMMARY ROW.** `| D-219 | 2026-11-30 | D6 p7: size and look of mouths the party enters (decider) | The adit was choked, not small: land rose inside its 512 × 384 mouth and hid all but ~80 at the top. Rule on every outdoor map: an entered mouth ≥ 384 × 384; a timbered adit 512 × 448 (posts 32 outside the opening, as tall as it, lintel on them); inside the throat (front → dark face, middle 80 % of the width) nothing above front floor + 32, the dark face whole in view from 1,024 at eye height; black (D-189). D6's adit: floor 2688, mouth 512 × 448, frame matched. door_check.py mouths.small / mouths.choked → regressions.sh. Boarded mines are doors (D-189/D-203), not this rule. 85 % | A6 (D6, D1, D2), A5 (checks, X maps) |`

---

## D-220: X7 p8, rain on the volcano; maps where rain or snow does not fit

**Facts.**
- Since D-184 the engine's Rain column is "rain unless `-`", and `gen_maps.py` writes `-` only for `rain: false`.
  X7's row in `source/map_rows.yml` has no `bolster` line, so Mount Firestone rains. So does D6, the Forbidden Zone
  of lava and ash, which has no `rain: false`.
- The engine has **ash fall** (WEATHER_PLAN "Ash fall"): grey, slow flakes and a haze, no wetness, no splashes. The
  studio writes a map's `atmosphere.ash` (a percent of days) as the scene's `ash_chance`. D6 already uses `ash: 40`
  (D-40 (9)).
- X5 snows and never rains, and X6 and D5 never rain (D-184).
- Xeen's `weather.yml` lists only X5. The open-air BLVs (D7, X8, X9, P1–P5, XD-17) get weather only from a
  `weather.yml` entry, and none has one.

**DECISION.**
1. **X7 Mount Firestone:** never rain or snow; ash instead. `map_rows.yml` X7 `bolster: {rain: false}`;
   `x7/gen.py` atmosphere `ash: 50`. Rebuild the tables (`build_world.py --only gen_maps`) and X7 (scene only; no
   rebake needed unless the build changes lighting inputs). No heat haze: the engine has none, and ash brings its own
   haze.
2. **D6 The Forbidden Zone:** `bolster: {rain: false}`; ash 40 stays.
3. **Deserts** (X6, D5): as D-184, dry, no ash.
4. **Snow maps** (X5; D4's and D5's high snow): as D-184.
5. **The planes and the other open-air BLVs** (D7 above the clouds, X8, X9, P1–P5, XD-17): no precipitation. They
   stay out of `weather.yml`. If any has a map row, it says `rain: false`.
6. **Every other outdoor map** keeps rain (meadows, woods, lakes, Darkside's towns).
7. **Check** (A2, `tools/xeen/gen_maps.py --check`):
   - every Xeen outdoor map row states `rain` explicitly (true or false);
   - a map whose sketch atmosphere has `ash` must have `rain: false` and no `snow`;
   - an open-air BLV must not appear in `weather.yml` with rain or snow.

   Together with D-184's `snow: true` ⇒ `rain: false`, rain then has to be chosen for every map instead of being the
   default.

**WHY.** A volcano rains ash, not water, and the engine draws ash already (Hesper, D6), so the fix is two data lines
per map and costs nothing at runtime. Rejected:
- none at all (ash says "volcano" better than an empty sky);
- storms without rain (`dry_lightning` exists but adds strobing to a map the party fights on; not asked for);
- heat haze (would need engine work).

Making `rain` explicit stops the next map from raining by default, which is how X5, X7 and D6 all came to rain.

**WHO ACTS.** A2 (`map_rows.yml`, the `--check` rules, tables). A5 (X7's atmosphere line and rebuild). A6 (D6's row
is A2's, no D6 rebuild needed for rain). Small.

**REVERSIBLE.** Yes. 90 %.

**SUMMARY ROW.** `| D-220 | 2026-11-30 | X7 p8: rain on the volcano; where rain/snow does not fit (decider) | X7: rain: false + ash 50 (atmosphere `ash`, the engine's ash fall and haze); D6: rain: false (ash 40 kept); deserts X6/D5 dry and X5/high snow as D-184; open-air BLVs (D7, X8, X9, P1–P5, XD-17) no precipitation; every other outdoor map keeps rain. gen_maps.py --check: every outdoor row states rain explicitly, ash ⇒ rain: false and no snow, no open-air BLV with rain/snow in weather.yml. No heat haze, no dry storms. 90 % | A2 (rows, check), A5 (X7 atmosphere, rebuild) |`

---

## Summary rows

| D-214 | 2026-11-30 | X1 p32 / X7 p9: what a Reflector looks like, off and on (decider) | One form for all four (X5's portal and X1/X6/X7's obelisks replaced): an Ancient column 192 × 192 × 384 on a 320 × 64 xahull plinth under a 32 xahull cap, each side one whole element core panel (xcore<el>, fit at 1.5×); cold it shows a darkened copy xcd<el> (4 free derived textures; lit cores meanwhile), on (m37.<el>) set_texture to xcore<el> + a hidden-until-on light row 4071–4074 in the element's colour + the `humming` bed sound via AmbientSound<key>; load event and click; X1 text loses the non-existent creek; check_reflectors.py + walk steps. No fountain (reads as a stat fountain), no portal (reads as a mirror/gate). 75 % | A5 (kit, X1, X6, X7, check), A6 (textures, X5), S (rows), A3 (text) |
| D-215 | 2026-11-30 | DD-16 p1: chests on Xeen's machine maps (decider) | MM6's Ancient chest kind ch5 (the Control Center's, sci-fi.blv; already a studio kind, textures load in Xeen) for every chest in a machine room: ≥ 50 % of the room's wall area in sf*/sw*/xa*/trek*/gn_mtl*/xfgrid (all of DD-16, DD-17, FD-01, DD-22; FD-04, XD-19, DD-15 room by room; D6's outdoor Ancient locker); every other chest keeps its kind. check_chest_kinds.py chest.machine_wood / chest.machine_out → regressions.sh. No re-skin, no Hesper model. 85 % | A7/A8 (check, maps), A6 (D6 locker) |
| D-216 | 2026-11-30 | D6 p6: "the mirage" (decider) | There is no mirage: it is Castle Alamar whole (set:alamar), 8,500 away in D6's haze; its swll4dk fine-grid walls fade to the sky's grey and read as see-through boxes. Walls, posts, gables and the curtain wall → xahull (D-49's teal Ancient steel; matches the ruin's xahullbn); xaenergy panels and gn_mtl03 kept; every crown set back 128 a side; rebuild + bake; captures at the p6 pose (castle vs sky ≥ 25 mean luma, clear day) and the signature view. No engine work. 80 % | A6 |
| D-217 | 2026-11-30 | D7 p2/p10: flyers over the void; the rule on open-air BLVs (decider) | Every post on a party-reachable floor (posts over the void drop to the safety floor: the pins' dragons and griffins). Flyers on D7, X8, X9, P1–P5: leash 1,536; may go over the void ≤ 1,536 from the nearest walkable floor, never lower than post floor − 128 or higher than + 1,024; pursuit brings them to the party (a party without Fly can always hit them). No MAW counter exemption. Checks post.void, flyer.unleashed + playtest_flyers.yml (40 s near, 40 s away, sampled each second). A1 adds a vertical leash band for flyers only if the playtest fails with correct data. 70 % | A5/A6 (maps, checks, playtests), A1 (only if needed), orchestrator |
| D-218 | 2026-11-30 | XD-17 p4: Shangri-La's climbable rim (decider) | Block it visibly: the cliff profile starts with an upright riser at the foot ring, 0 to max(640, 0.25 × crest) within 48 (normal z < 0.1), today's slope above; designed ways (bluffs, throat, falls' lip) kept. Rule for open-air BLVs with rock rims (XD-17; P1, P3 checked): no party-reachable floor more than 128 above its room's highest designed floor except listed paths; reach.rim in the reach audit → regressions.sh. No unseen wall, no engine ledge rule, no summit content. 80 % | A5/A6 (XD-17), A1 or A5 (reach.rim) |
| D-219 | 2026-11-30 | D6 p7: size and look of mouths the party enters (decider) | The adit was choked, not small: land rose inside its 512 × 384 mouth and hid all but ~80 at the top. Rule on every outdoor map: an entered mouth ≥ 384 × 384; a timbered adit 512 × 448 (posts 32 outside the opening, as tall as it, lintel on them); inside the throat (front → dark face, middle 80 % of the width) nothing above front floor + 32, the dark face whole in view from 1,024 at eye height; black (D-189). D6's adit: floor 2688, mouth 512 × 448, frame matched. door_check.py mouths.small / mouths.choked → regressions.sh. Boarded mines are doors (D-189/D-203), not this rule. 85 % | A6 (D6, D1, D2), A5 (checks, X maps) |
| D-220 | 2026-11-30 | X7 p8: rain on the volcano; where rain/snow does not fit (decider) | X7: rain: false + ash 50 (atmosphere `ash`, the engine's ash fall and haze); D6: rain: false (ash 40 kept); deserts X6/D5 dry and X5/high snow as D-184; open-air BLVs (D7, X8, X9, P1–P5, XD-17) no precipitation; every other outdoor map keeps rain. gen_maps.py --check: every outdoor row states rain explicitly, ash ⇒ rain: false and no snow, no open-air BLV with rain/snow in weather.yml. No heat haze, no dry storms. 90 % | A2 (rows, check), A5 (X7 atmosphere, rebuild) |
