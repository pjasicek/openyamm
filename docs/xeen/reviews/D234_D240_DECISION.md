# D-234 to D-240: the round's checks and gates, a second look (decider K, 2026-12-01)

Brief: [DECIDER_BRIEF_20261201.md](DECIDER_BRIEF_20261201.md), part K (rules from
[DECIDER_BRIEF_20261130.md](DECIDER_BRIEF_20261130.md)). Sources: the dungeon agent's DECIDE 5-7, the outdoor
agent's DECIDE 3, 5, 6, 7 and the outdoor follow-up's "Slot traps" in
[PLAYER_FEEDBACK_20261130.md](PLAYER_FEEDBACK_20261130.md); the gates in `tools/xeen/` and their kept lists; D-100,
D-185, D-217, D-218. Read-only: nothing edited but this file; scratch, scripts and captures in
`output/xeen_fb/p11_decider_k/`.

**What I ran.** No map, script or gate file changed after the follow-up agent's whole `regressions.sh` run of
2026-11-30 17:04 (121 PASS on release 4; `find -newermt` over `assets_dev/worlds/xeen/maps` and `tools/xeen`), so its
PASS lines stand for the installed state. Own measures: `oymap export` of D7, X8, X9, P1-P5 and XD-17 and two scratch
readers (`arrival_dist.py`: each open-air arrival's distance to the void, by `check_open_air.py`'s own functions;
`scree_tops.py`: P1's tops whose low edge stands between a step and a jump over the lava). Gates run again read-only on the installed maps (through `tools/heavy.sh 4`,
outputs in `output/xeen_fb/p11_decider_k/*.txt`): `check_slots.py` 69 maps, 5 slots, 0 open, 5 kept; `check_doorway_clear.py --all` 0 blocked, 28
beside; `check_open_air.py` 0 errors, 5 kept; `check_arrivals_outdoor.py` 0 errors, 22 `off_name` warnings;
`check_bake_glare.py --check` 0 rooms over; `indoor_bake_brightness.py --world xeen`. Captures on release 4
(`build-xeen/game/openyamm`, one run at a time through `tools/heavy.sh 6`, minimised, HUD off; tours in
`output/xeen_fb/p11_decider_k/tours/`, sheets `output/xeen_fb/p11_decider_k/shots/<map>_sheet.jpg`): D7's arrivals, FD-02's rooms, D6's camp before and after the burn,
P1's pin and scree, XD-02's and XD-01's doorway pieces.

---

## D-234: `slot.wedge` as a map rule, and its five kept lines

**Kept.** WHY: the slot is MM6-MM8's own movement (the floor is read under the party's centre, the body is a radius-37
cylinder, a wall over a step stops it), so a slot 37-80 wide beside a walked top is a fault of the geometry, not of
the engine; an engine rule ("never walk the centre out over a gap the body cannot fit down") would change the party's
movement in every world, needs MM8 parity work first (`docs/reverse_engineering/`), and would hide map faults instead of fixing them
(AGENTS.md: no fixes that mask broken data). The map rule is fixed at the source (the generator closes the gap to 8 or
opens it to 128), checks every mover at both ends of its travel, and found the pinned site (FD-03 7 -> 0). The five
kept lines are honest: XD-06's slot lies behind a 256-high cabinet top (walk and jump reach 120); P1's bridge-end
wedge and the vent crescent (two lines) were walk-probed and let the party out; D7's temple parapet lies 1,168 over
the highest floor any of D7's 18 arrivals reach. Its reason says the Jump spell could chain up the capitals in an
estimate that ignores walls: that is the one soft line, and a party trapped there still has Town Portal and Lloyd's
Beacon; close it (parapet to within 8 of the roof) only if D7 is rebuilt for another reason. Not covered and not
needed now: outdoor BModels (the ODM party drops to the land under a slot; no pin of this kind outdoors).
Confidence 85 %.

**SUMMARY ROW:** `| D-234 | 2026-12-01 | slot.wedge as a map rule (check_slots.py, 37-80 beside a walked top, both ends shut) and its 5 kept lines (decider, second look) | kept: map rule, not an engine rule; the 5 kept lines are honest (D7's parapet line is the soft one: close it at D7's next rebuild for another reason) | none (A5 notes D7's parapet for its next rebuild) |`

---

## D-235: `doorway.blocked` counts a decoration only when it leaves under 128 on both sides

**DECISION: kept as the error; one warning added for the doorway's mouth.**
- `doorway.blocked` stays as built (both sides under 128: the party is 74 wide, a capped monster 120; the XD-19
  brazier left 106 and 106 and is the only site the world had).
- New `doorway.pinched` in `tools/xeen/check_doorway_clear.py` (lane A7, small), a **warning** printed in the gate's
  normal output: a blocking floor decoration of radius 24 or more whose centre stands within its radius plus 128 of
  the opening's plane (inside the opening's span) and leaves under 128 on one side. This is the indoor twin of the
  outdoor audit's line "any other floor prop of radius 24 or more within its radius plus 128 in front of a house door"
  (DRESSING.md, outdoors), which indoors has no counterpart today. On today's list it names 6 of the 28:
  XD-01 `shaft_trash` (trash heap r 56, 68 in front, 25 free on one side), XD-02 `blue_grotto_108` (Memory Crystal
  r 52, 84 in front of a door, 34 free), XD-02 `foot_drift_37` (rock, 124 in front, 75 free), XD-03 `stalagmite_3`
  (154 in front, 103 free), XD-27 `ledge_skull` (160 in front, 108 free) and XD-03 `flambeau_far_2` (a standing torch
  100 inside the jamb of a 768-wide arch, 120 free: a set piece, fine to keep with a line). The Memory Crystal is a
  set piece too (it stands by the grotto's pool in the capture): moved or kept with a line, the lane's call; the trash
  heap, the rock, the stalagmite and the skull are clutter and move.
- The map lanes (A7/A8) move those five pieces of dressing in their generators **at each map's next rebuild** (no
  rebuild for this alone: XD-01, XD-02, XD-03, XD-27 would each be a rebuild and a bake for cave clutter nobody
  pinned); the warning list is what the next session reads.

WHY: the error's rule is right: it is the user's word "block", it found the one pinned fault, and the 28 it lets
pass (`check_doorway_clear.py --all`, run today: 69 maps, 0 blocked) are mostly cave bones, rocks, crystals and
stalagmites 150-300 out from wide cave mouths with 200-1,150 free; Alister the lizard stands on FD-04's centre line on
purpose (D-224, 220 free each side). But six stand at the mouth itself and narrow one side to 25-120: not blocked,
yet exactly "in front of its door", which the user's dressing rule forbids outdoors in so many words and which the
indoor audit forbids only for containers. A warning closes that gap without a rebuild wave; making it an error now
would cost four dungeon rebuilds and bakes for no player report. Captures: `output/xeen_fb/p11_decider_k/shots/doorway_sheet.jpg` (my poses mostly met walls; the crystal beside XD-02's door and the corner of XD-01's trash heap show). REVERSIBLE: yes.
Confidence 75 %.

**SUMMARY ROW:** `| D-235 | 2026-12-01 | doorway.blocked counts a decoration only when it leaves under 128 on both sides (decider, second look) | kept as the error; new warning doorway.pinched (a floor decoration r ≥ 24 within r + 128 of the opening that leaves < 128 on one side, the outdoor audit's rule indoors): 6 of the 28 today (XD-01 trash, XD-02 crystal and rock, XD-03 stalagmite and torch, XD-27 skull), moved at each map's next rebuild | A7 (check), A7/A8 (dressing at the next rebuilds) |`

---

## D-236: FD-02's and XD-15's bake profiles at `rendered_limit.mean` 80, against D-100's 90

**Kept, with D-100's wording made exact.** WHY: D-100's 90 is a cap that scales a map down only when it draws over it;
it was set on The Sphinx (XD-15, the user's own "WAY too bright", F23), and the same family came back as FD-02 p1 "the
dungeon is so bright". Both are the two Sphinx maps whose sandstone is the brightest texture family in the world: a
whole-map mean of 90 still left FD-02's entrance hall and Home on the 0.85 ceiling (39 % and 54 % blown, plain
yellow), which is what `check_bake_glare.py` now measures per room. Lowering the cap on those two maps (with the
lights resized to their rooms) is the smallest change that fixes it; lowering every profile to 80 would change nothing
on the maps already under 80 and dim the ones between 80 and 90 that no player and no gate faults. Measured today
(`indoor_bake_brightness.py --world xeen`, 60 baked BLVs): 11 maps draw over 80, eight of them at the cap (92-93 by
the tool's sampling: DD-03, DD-05, DD-06, DD-07, DD-08, DD-15, DD-26, XD-20; texture albedo 88-126), and
`check_bake_glare.py --check` finds no room over 15 % blown on any of the 60 (DD-06's straw and XD-04's painted sky kept
with reasons). FD-02 draws at 80 and XD-15 at 83 with the highest albedos in the world (143, 146); FD-02's captures
after the fix (`output/xeen_fb/p10_dungeon/b/fd02/after/sheet.jpg`, `output/xeen_fb/p11_decider_k/shots/fd02_sheet.jpg` on release 4, the same look) read as warm shaded sandstone,
no longer plain yellow, and are still far brighter than MM6-MM8 dungeons (30-45).
D-100's row should read "at most 90" (the orchestrator's DECISIONS.md), with this row as the note: a profile goes
under 90 only when `check_bake_glare.py` or a player's pin shows a room on the ceiling, and the generator's lights are
sized first. Confidence 85 %.

**SUMMARY ROW:** `| D-236 | 2026-12-01 | FD-02's and XD-15's bake profiles at rendered_limit.mean 80 against D-100's 90 (decider, second look) | kept: D-100's 90 is a world cap ("at most 90"); a map goes lower only when check_bake_glare.py or a pin shows a room on the ceiling and its lights are already sized (today FD-02, XD-15: the two Sphinx maps) | orchestrator (D-100's wording) |`

---

## D-237: `arrival.edge` at 512, and five D7 arrivals kept nearer

**Kept.** WHY, from the distances (`arrival_dist.py`, `check_open_air.py`'s measure in rings of 32, every arrival of
the nine open-air maps): the two pinned returns stood at **64** (P3's, p14) and **480** (P2's, p15) from the void,
both at the cloud's corners with the void on two sides; both now stand 1,120 off, P1's and P4's 1,056. Every other live
arrival the player used without a word stands at 512 or more (D7: DD-06's and DD-08's roofs 640, DD-26's stair 704,
DD-07's roof 800, DD-05's 832; X8's start and XD-11's landing 512; P5 672; X9 736 and 896), and the five kept ones are
the designed exceptions: the rope's head (D7's start, 416, the rope hangs from the rim; every party arrives there
first and the player did not pin it), the Pyramid's sky door (416: the door is in the capstone's face, the arrival is
in front of it), Lucio's jetty (320: a jetty stands over the void by nature), Blackfang's hatch island (384, not live)
and the start's duplicate. So 512 separates what the player called "too close" from what they accepted, the kept
reasons are true, and none hides a fault. A higher bar (768) would flag five live arrivals nobody complained of and cost
a D7 rebuild with P1-P4's and the dungeons' Lua. One note for new work, not a gate change: a new or moved arrival on an
open-air map aims at 1,024 from the void, as the returns now do; 512 is the floor. Captures: `output/xeen_fb/p11_decider_k/shots/d7_sheet.jpg` (each arrival facing, back and from above; the two pin poses). Confidence 75 %.

**SUMMARY ROW:** `| D-237 | 2026-12-01 | arrival.edge at 512 and five D7 arrivals kept nearer (decider, second look) | kept: 512 lies between the pinned returns (64, 480) and every accepted live arrival (512-896); the five kept are designed (rope head 416, sky door 416, jetty 320, hatch 384 not live, start); new or moved open-air arrivals aim at 1,024 | none |`

---

## D-238: `staged.shade` kept lines ("burned things as scorch marks") against RQ-4

**DECISION: changed.** None of the 13 `staged.shade` lines in `tools/xeen/check_faces.yml` is a look the map wants:
each is the bake's black shade of a model an event hides, left on open ground. The fix is RQ-4, at the source, once
for all of them:
- `tools/lighting/bake_outdoor.py` (lane A1, with the lighting tool's owner): a BModel cog that any event of the
  map's script hides (`evt.SetFacetBit(<cog>, FacetBits.Invisible, 1)`, the cogs `check_faces.staged_states` already
  reads) casts no shadow onto the terrain page, as the bake already does for decorations whose model changes
  (`decoration_model_casters`, `changing`). Its own faces are still charted and lit. Faces hidden at load and shown
  later stay as today (they never cast).
- Re-bake only, no rebuild: D2, D5, D6, X3, X5, X7 (six outdoor bakes, about 16 GB each through `tools/heavy.sh 16`
  under `bake.lock`), then `tools/lighting/stale_bakes.py --check` 0 and `check_faces.py --check` with the 13 lines
  deleted. MM8's `out02` and MM6's `oute3` are the other outdoor bake profiles; `out02`'s script hides cogs, so its
  next bake gets a before/after capture of those cogs' ground (a shared tool: MM6-MM8 must not change by surprise).
- Until RQ-4 lands the 13 lines stay listed, but their reasons say what they are ("the bake's shade of a hidden model:
  ends with RQ-4"), not "reads as its scorch mark"; nobody fixes them one by one (a cover face per tent is 13 local
  patches for one bake rule).
- A burned camp may show a burn on purpose afterwards, from existing art, as a face or decoration the same event
  shows (the D6 ruin floor's way); that is the map lane's choice, not this gate's.

WHY: the pictures (`output/xeen_fb/p10_outdoor/odm/before/d6_sheet_c.jpg`, 18 and 19; `output/xeen_fb/p11_decider_k/shots/d6_sheet.jpg`, the same on release 4 after D6's rebuild) show square,
near-black patches with straight edges where the archers' tents stood; no burn looks like that, and on X3, X5 and D5
the lines' own reasons already say "not a burn". Keeping them as scorch marks hides a bake fault behind a story the
picture does not tell; the user's rule is the fix at the source, then every site. RQ-4 is medium (the engine agent's
estimate) and ends every line; per-map covers would each need a rebuild and a bake. REVERSIBLE: yes (a bake option
and re-bakes). Confidence 85 %.

**SUMMARY ROW:** `| D-238 | 2026-12-01 | staged.shade kept lines (burned things as scorch marks) against RQ-4 (decider, second look) | changed: no line is a scorch mark; all 13 are the bake's shade of a hidden model and end with RQ-4 (bake_outdoor.py: cogs an event hides cast no shadow on the terrain page, as changing decorations already do); re-bake D2, D5, D6, X3, X5, X7, delete the lines; meanwhile their reasons say "ends with RQ-4"; MM8 out02 checked at its next bake | A1 (bake tool), A5/A6 (re-bakes, lines) |`

---

## D-239: the 22 `arrival.off_name` warnings

**DECISION: changed (a gate now, the by-name reading at each dungeon's next rebuild, no rebuild for it).**
- `tools/xeen/check_arrivals_outdoor.py` (lane A5, small): the 22 dungeon returns that land off their outdoor map's
  named arrival are recorded in a new `tools/xeen/check_arrivals_outdoor.yml` (`{map, dungeon, name, offset: [dx, dy,
  dz], reason}`, the offset of the landing from the named arrival as measured today). `arrival.off_name` becomes an
  error when a move lands off its name and has no line, or when its offset differs from its line by more than 16 in
  any axis (one of the two points moved without the other: D1's jail, F90). A line that matches nothing any more is
  named, to be deleted. The reason is one phrase per line ("lands before the door, facing out", "F45: 0.75 cell south
  of the coffin" for XD-24's 1,305).
- A dungeon generator that is rebuilt for any reason reads its outdoor landing from the outdoor map's studio file by
  name plus its recorded offset (one shared helper beside `dd02/gen.py`'s `d1_named_arrival`, which the dungeon lanes
  A7/A8 move to `level_generation/projects/xeen/common/`), and its line in the yml goes. New dungeon exits use the
  helper from the start. No dungeon is rebuilt only for this.

WHY: the warnings are not faults today (each lands before its door, in the open; the `arrival.inside`/`in_wall` rules
pass on all 13 outdoor maps), but each is one return point spelled twice, which is exactly how D1 p8 happened: D1's
jail moved half a cell and DD-02's numbers stayed. The landing rules catch only a stale point that ends inside a solid;
one that ends in the open far from its door passes silently. Recording the offsets catches every drift at the next
build of either map, costs one small tool change and no rebuild, and the by-name reading then follows the maps'
normal rebuilds instead of a 20-dungeon lane job now. Leaving them as warnings keeps a printed list nobody reads.
REVERSIBLE: yes. Confidence 80 %.

**SUMMARY ROW:** `| D-239 | 2026-12-01 | the 22 arrival.off_name warnings: every dungeon generator reads its outdoor arrival by name? (decider, second look) | changed: the 22 offsets recorded in check_arrivals_outdoor.yml; off_name fails on a new one or an offset that moved > 16 (a stale return, D1 p8's kind); a dungeon reads its landing by name + offset (shared helper from dd02/gen.py) at its next rebuild, no rebuild for this alone | A5 (check, yml), A7/A8 (helper, at each rebuild) |`

---

## D-240: skirt and talus feet on P1 and P3 "until RQ-5"; P1's walkable scree tops

**DECISION: changed in one word: the feet are the rule, not a stopgap.**
- A steep top (normal z 0.1-0.7077) on a walked floor stands on an upright foot of at least 56 (the built 60-76 on P1
  and P3, 108 and 104 sites), or reaches the floor as a walkable slope. `check_slopes.py slope.low_lip` holds it on
  every BLV, as today. P1's and P3's NOTES and `check_slopes.py`'s docstring say so in one line each (today only the
  round report ties the feet to RQ-5).
- RQ-5 (no body under a steep floor face) becomes a survey only: count MM6-MM8's steep faces over floors with a
  low side (the request's first step). An engine change follows only if MM6-MM8 maps have such sites where their
  parties get stuck; otherwise RQ-5 closes. It is not owed for Xeen.
- P1's walkable scree tops (`scree_tops.py` lists P1's walkable tops whose low edge stands 50-130 over the lava; the
  scree among them stand on 62-74 feet and climb to 140-695 over the lava, the highest face 1568 at (-5584, -1626),
  about 16 of them past 300): kept unflagged, written into P1's NOTES (A6) as
  known: the party reaches them only by jumping out of burning lava over a 60-76 foot, they end at most half-way up
  rim walls 1,400-2,800 high, lead nowhere, and the Sleeper's Hall stays shut (its walls 2,376 over its floor;
  `playtest_bypass.yml`). `reach.rim` stays a walking rule (D-218's complaint was a rim walked up to; counting jumps
  would flag every jumpable ledge in the world for no player harm).

WHY: the feet fix the pins at the source with MM6-MM8's own movement (a wall over a step stops the party), they read as
the rock's natural lip in the captures (`output/xeen_fb/p10_outdoor/blv/shots/p1_before_stage.jpg`,
`p3_before_stage.jpg`; `output/xeen_fb/p11_decider_k/shots/p1_sheet.jpg` on release 4), and the gate keeps them. RQ-5 as written is large, touches every world's indoor
movement and has no Xeen site left to fix; tying the maps to it ("until") invites a later agent to strip the feet for
an engine change that may never be needed. No rebuild. REVERSIBLE: yes. Confidence 80 %.

**SUMMARY ROW:** `| D-240 | 2026-12-01 | skirt and talus feet on P1/P3 as upright bands 60-76 "until RQ-5"; P1's 14 walkable scree tops 65-74 over the lava (decider, second look) | changed: the feet are the standing rule (steep top on a floor: foot ≥ 56 or a walkable slope; slope.low_lip), "until RQ-5" dropped; RQ-5 becomes an MM6-MM8 survey only; P1's scree tops kept unflagged and noted (reached only by a jump from the lava, lead nowhere, P-2 holds) | A6 (P1/P3 NOTES), A5 (check_slopes docstring), A1 (RQ-5 survey) |`

---

## Summary rows

| D | Date | Question | Decision | Who acts |
| --- | --- | --- | --- | --- |
| D-234 | 2026-12-01 | slot.wedge as a map rule (check_slots.py, 37-80 beside a walked top, both ends shut) and its 5 kept lines (decider, second look) | kept: map rule, not an engine rule; the 5 kept lines are honest (D7's parapet line is the soft one: close it at D7's next rebuild for another reason) | none (A5 notes D7's parapet for its next rebuild) |
| D-235 | 2026-12-01 | doorway.blocked counts a decoration only when it leaves under 128 on both sides (decider, second look) | kept as the error; new warning doorway.pinched (a floor decoration r ≥ 24 within r + 128 of the opening that leaves < 128 on one side, the outdoor audit's rule indoors): 6 of the 28 today (XD-01 trash, XD-02 crystal and rock, XD-03 stalagmite and torch, XD-27 skull), moved at each map's next rebuild | A7 (check), A7/A8 (dressing at the next rebuilds) |
| D-236 | 2026-12-01 | FD-02's and XD-15's bake profiles at rendered_limit.mean 80 against D-100's 90 (decider, second look) | kept: D-100's 90 is a world cap ("at most 90"); a map goes lower only when check_bake_glare.py or a pin shows a room on the ceiling and its lights are already sized (today FD-02, XD-15: the two Sphinx maps) | orchestrator (D-100's wording) |
| D-237 | 2026-12-01 | arrival.edge at 512 and five D7 arrivals kept nearer (decider, second look) | kept: 512 lies between the pinned returns (64, 480) and every accepted live arrival (512-896); the five kept are designed (rope head 416, sky door 416, jetty 320, hatch 384 not live, start); new or moved open-air arrivals aim at 1,024 | none |
| D-238 | 2026-12-01 | staged.shade kept lines (burned things as scorch marks) against RQ-4 (decider, second look) | changed: no line is a scorch mark; all 13 are the bake's shade of a hidden model and end with RQ-4 (bake_outdoor.py: cogs an event hides cast no shadow on the terrain page, as changing decorations already do); re-bake D2, D5, D6, X3, X5, X7, delete the lines; meanwhile their reasons say "ends with RQ-4"; MM8 out02 checked at its next bake | A1 (bake tool), A5/A6 (re-bakes, lines) |
| D-239 | 2026-12-01 | the 22 arrival.off_name warnings: every dungeon generator reads its outdoor arrival by name? (decider, second look) | changed: the 22 offsets recorded in check_arrivals_outdoor.yml; off_name fails on a new one or an offset that moved > 16 (a stale return, D1 p8's kind); a dungeon reads its landing by name + offset (shared helper from dd02/gen.py) at its next rebuild, no rebuild for this alone | A5 (check, yml), A7/A8 (helper, at each rebuild) |
| D-240 | 2026-12-01 | skirt and talus feet on P1/P3 as upright bands 60-76 "until RQ-5"; P1's 14 walkable scree tops 65-74 over the lava (decider, second look) | changed: the feet are the standing rule (steep top on a floor: foot ≥ 56 or a walkable slope; slope.low_lip), "until RQ-5" dropped; RQ-5 becomes an MM6-MM8 survey only; P1's scree tops kept unflagged and noted (reached only by a jump from the lava, lead nowhere, P-2 holds) | A6 (P1/P3 NOTES), A5 (check_slopes docstring), A1 (RQ-5 survey) |
