# Lane S: review of lanes W and C, second pass (2026-12-04)

Read: `world/CHANGES.md`, `world/ENGINE_WORK.md`, `world/outdoor.yml`, `world/outdoor.md` (sites),
`world/environment.md`;
`combat/CHANGES.md`, `combat/ENGINE_WORK.md`, `combat/TOTALS.md`, `combat/difficulty.md`, `combat/placement.md`,
`combat/monsters.yml` (bosses, seeds), `combat/abilities.md` section 6. Lane S went first in this pass, so sections
2 and 3 say what the other two now conform to.

## 1. The totals the other lanes build on

| What | Number | Where it is written |
| --- | --- | --- |
| Cradles | 14: one beside each of lane W's fourteen halts, in lane W's order (its sites `c1` to `c7` on each deck) | `cradles.md` section 9 |
| Fruit | 4 a tree, +5 each: 56 fruit, +280 attribute points a world. Ten of a kind per character | `cradles.md` section 2 |
| Stat seeds in the world | 28: exactly 4 of each of the 7 kinds. 14 fixed, 14 from the field (2 a kind). 14 planted, 14 spare | `cradles.md` section 2.1, `items.yml` `world:` |
| Fixed seeds | Terrace canister 2 (Ironwood, Quickpod); First Planting 2 (Skyseed, Stonefruit); four Drift canisters 4 (Skyseed, Pearl, Clover, Aim-grain); Close the Banks: Firstleaf 3 (Ironwood, Pearl, Clover); Close the Banks: Lastleaf 3 (Aim-grain, Quickpod, Stonefruit) | The same |
| Type seeds | 3 (5 with the K-5 pair), none spare | `cradles.md` section 5 |
| Type beds | Glasshouse halt (Mantis), Apiary halt (Queen), Terraces halt (Hydra); with K-5: Lakeside halt (Phoenix), Russetwood halt (Bull) | `cradles.md` sections 5 and 9 |
| Directive experience | 6,650,000 over 27 Directives (6,200,000 over 25 without the K-5 pair) | `directives.yml`, `progression.md` section 2.1 |
| Grafts | The Thawed: Mycelial Net. The White Hart: Pollinator's Eye. The Sire: Heartwood Graft | `items.yml` |

## 2. Contradictions found, and what was done

| # | Between | The contradiction | Ruling or owner | Done in this lane |
| --- | --- | --- | --- | --- |
| 1 | S and W | Six halts a deck (S) against seven (W) | Ruling 1: W's seven | 14 Cradles, 14 halt QBits, ids in W's order; every number re-derived; the mock-up and its page rebuilt and republished |
| 2 | S and W | With seven halts a handcar offers six destinations; the choice panel shows five | Lane S (UI) | S-3 (eight rows) is now needed; a `Further halts` button until then. `progression.md` 4.2 |
| 3 | S and W | 12 Cradles (S) against 21 sites (W) | Ruling 1 | S takes W's first seven sites a deck. W drops its c8, c9 (Firstleaf) and c8 to c12 (Lastleaf) and places five type beds |
| 4 | S and C | About 24 seeds (S) against about 80 (C: 40 on bosses, 22 on banks, 4 in canisters, up to 14 in the field) | Ruling 2: S | 28, by kind and by source. Bosses and single banks give none |
| 5 | S and C | Seed kind per family listed twice, differently (yetis, pollinators, damselflies) | Lane C owns rows | S's family lists removed from `items.yml`; C's `seed` keys stand. One request in section 3 |
| 6 | S and C | Boss keys `thawed`, `sire` (S) against `the_thawed`, `the_sire` (C) | Lane C owns rows | S uses C's keys |
| 7 | S and C | C's `drops` name items S does not have: `old_share_relic`, `white_hart_relic`, `thawed_relic`, `sire_relic`, `the_seventh_crown`, and three Almanacs as `key_item` | Lane S owns items | Unchanged here; C conforms (section 3) |
| 8 | S and C | Grafts: Thawed, White Hart, Sire (S) against White Hart, Islandback, Sire (C, "suggested"; its bosses.md leaves the placing to S) | Lane S | S's stand: one hunt a map carries one. The Islandback keeps its level-6 canister |
| 9 | S and C | Directives 2.5 M (C's difficulty.md, from the concept) and 3.45 M (S's first pass) against Hesper's 5.25 M; Hesper's dungeons not summed | Ruling 8 | Summed here (13.41 M) and the Directives re-set so that one member of a party of four gains 99 % of Hesper's, stage by stage. Section 4 |
| 10 | S and W | "The lamp runs its rail", shadows that move (concept) against one bake a map (W-2) | Ruling 9 | The Directive's line and `night_first` reworded; `dawn_first` added. The Lantern turns the lamp down |
| 11 | S and W | "A kilometre under the glass", "the Skylight's rim" in S's prose and trigger note against W's sizes and its rim walk, which is flush with the glass and has no parapet | Ruling 10; W owns space | Reworded. No line of `directives.yml`, `cradles.md` or the mock-up gives a size |
| 12 | S and W | The held hour listed twice: S-6 and W-1 | W's flag | S-6 withdrawn |
| 13 | S and W | "The Regard has stopped, on every deck" (S's line) against W's Regard on the Gold Fields and the Fallow only | W owns where | Line reworded; `regard_first` added with W's three seconds and its shade |
| 14 | S and C | The Catalogue counted party kills (S); C rules that a watched death counts | Lane C (kill rules) | S conforms: the family bit is set by any death the hook sees |
| 15 | S and W | Lastleaf's beacon at the first pass's Lock halt (32, 86) against W's (31, 82) | W owns sites | Beacon moved to W's halt |

## 3. What lane S needs from the other lanes

### From lane C

| # | Need |
| --- | --- |
| C-a | Remove `seeds` from every boss's `drops`, and the seed from each shut bank. Field seeds: a cap of 2 for each kind (a saved global per kind, `kr_seed_field_<kind>`), not 14 of any kind |
| C-b | The first party kill of a family that carries a kind drops that kind's first field seed for certain. The second comes by chance with a floor, so a party that has cleared both decks once holds all 14 field seeds |
| C-c | Every kind has a family on the Rind or Firstleaf. Clover has only Lastleaf's mycoids: move pollinators from Quickpod to Clover (Quickpod keeps bloomstags and greenwolves) |
| C-d | Which four of the Drift's eight loot canisters hold the Skyseed, the Pearl seed, the Clover seed and the Aim-grain |
| C-e | `drops` to use `items.yml`'s keys: `old_shares_coulter`, `seventh_crown`; no relic on the Thawed, the White Hart or the Sire (each `graft: mycelial_net`, `pollinators_eye`, `heartwood_graft`); no `graft` on the Islandback; no `key_item` (the Almanacs are QBits 121051 to 121053 the Lantern keeps) |
| C-f | Kill experience per map printed in `TOTALS.md`, and Hesper's fourteen dungeons summed by its tool, so section 4's table can be checked |
| C-g | `difficulty.md` section 2: "the main-line Directives pay 2.5 M" becomes 6.65 M, with the per-member comparison |
| C-h | `bosses.md`: the Husbandman's end and the finale in ruling 9's words (the lamp is turned down; it does not cross the sky) |
| C-i | Gleaners and spare seeds: once the orchard is full the party still carries up to 14 seeds, so `seeds_carried` never clears. Either count only while an empty Cradle exists, or accept it |
| C-j | QBits to use: year turned 121060, Regard ended 121061, `seeds_carried` 121062, the First Griffin 121071, the Islandback 121072, banks shut 121151 to 121172, families killed 121301 up. Each boss's own bit is its Directive's `done` or its `kills` entry in `directives.yml` |

### From lane W

| # | Need |
| --- | --- |
| W-a | Trim the Cradle sites to c1 to c7 on each deck; `environment.md` and `outdoor.md` say 14 |
| W-b | Five type beds, each within three cells of its halt: Glasshouse, Apiary, Lakeside (K-5) on Firstleaf; Terraces, Russetwood (K-5) on Lastleaf |
| W-c | The seed canister beside the Terrace halt's Cradle (a chest: one Ironwood nut, one Quickpod) |
| W-d | Two beacon lamps to click: beside the lift door on the Arrival Terrace and beside Lastleaf's Lock halt. The gate ring in the Dock as a thing to click. All three open the way-home box |
| W-e | A handcar to click at each halt, and the halt's platform as the trigger that lights it |
| W-f | The two death points with heights: the Dock's pad, the Arrival Terrace |
| W-g | `weather.yml`'s `until_qbit` for the ending is 121060; the leaks set 121401 to 121408, the sensor posts 121411 to 121416 |
| W-h | Per-member daily marks for the honey taps use player bits 13091 to 13099 |
| W-i | Nothing for food: a rest on either deck costs none. Windfall stays a heal |
| W-j | The Lantern's `enter` lines wait six seconds; if a dungeon's own arrival text is longer, say so |

## 4. Experience against Hesper (ruling 8)

The table and its sources are in `progression.md` section 2.1. In short:

- Kill experience is shared among a party's members; a Directive's goes to each. So the planets are compared for
  one member of a party of four.
- Hesper: kills 19.40 M (5.99 M outdoors by lane C's count, 13.41 M in its dungeons by this lane's sum) and
  Directives 5.25 M: 10.10 M a member.
- Kore: kills 13.43 M (lane C's 12.71 M and half its 1.4 M of budgets) and Directives 6.65 M: 10.01 M a member,
  99 %. Each of the four stages is within three points of Hesper's.
- Assumptions that lane C can firm: Hesper's spawn markers at the middle of their count and the family's B row;
  Kreegfall's kills half to each of Hesper's first two stages; Kore's dungeon total split by `TOTALS.md` counts.

## 5. Decided here because the ruling left it to lane S

| Ruling | Decision | Engine work |
| --- | --- | --- |
| 11, food | A rest outdoors on Firstleaf or Lastleaf costs no food; elsewhere as everywhere | None: the hook MM7's Castle Harmondale uses |
| 11, the way home | A click on the gate ring or a lit beacon lamp asks, then sends the party to the capital of a campaign it has finished, at no cost. Coming back is the Town Portal cast | None: a choice box and a map move. S-9 withdrawn |
| 7, bodies | Recorded in `progression.md` section 11: Kore depends on the engine, MM6, MM7 and MM8 only; a body from elsewhere is a new file in Kore's package | None |

## 6. Fixes made to this lane's files

| File | Fix |
| --- | --- |
| `cradles.md` | Fourteen Cradles and their ids against lane W's sites; 56 fruit; section 2.1 with every seed; type beds by halt; the solo note |
| `items.yml` | Each seed's `world:` (total, fixed sources, field cap); lane C's boss keys; why the grafts sit where they do |
| `directives.yml` | Experience re-set; Seal the Hull; A Full Orchard at fourteen; the ending's lines; seven new lines for lane C's and lane W's rules, food and the way home; the `home` box; kills for the First Griffin and the Islandback; QBits for lanes C and W; the beacon at lane W's halt; 25 Directives in the chart's counter |
| `progression.md` | Section 2.1 (experience), the ending, 4.2 (seven halts), 4.4 (food and the way home), the stuck table, co-op and MAW rows, player bits, the package rule |
| `ENGINE_WORK.md` | S-3 needed; S-6 and S-9 withdrawn; three more things that need no engine work; where the three lanes' lists meet |
| `CHANGES.md` | Rows C-1, C-2, C-9, C-11, C-15, C-16 brought up to date; the second-pass table P-1 to P-14; what is still open |
| `cradle_ui.html`, `viewer.html`, `captures/` | Rebuilt: the Lantern's list for seven beds a deck, the pins on lane W's Cradle cells, "fourteen" in the notes. Republished at the same link |

## 7. Not settled

- A solo run's experience (81 % of Hesper's) and MAW's scaling of Directive experience: slice 5.
- C-i, the gleaners and spare seeds: lane C's call.

## 8. Third pass (lane W's `world/REVIEW.md` section 8)

| Lane W's item | Fix in this lane |
| --- | --- |
| 1. The Lock's hatch is twenty cells north of the dish, not under it | Three spoken lines and two hints in `directives.yml` reworded (Look Down's and Answer the Hail's `next`, the hints of Answer the Hail and Through the Lock); `progression.md`'s first hour and `CHANGES.md` C-14 follow |
| 4. The Skylight has a rim walk, flush with the glass, no parapet | The trigger note in `directives.yml`, `progression.md`'s first hour, `CHANGES.md` P-5 and row 11 above say so. The trigger itself (stepping onto the glass) is unchanged |
| 6. The handcar's fade | `progression.md` 4.2: the party is on the other platform at once; a chime, the halt's name in the status line, ten game minutes on the clock. No cinematic is asked for |
| 3. "Lock Forecourt" | Used for the place inside Lastleaf's gate in the Lantern's lines, the Sun Rail's hint and the beacon's row. "Season Lock" stays the name of the gate itself |
| 5. "Ice shelves" | This lane uses the name only for the leaks' row (Seal the Hull), as lane W does; nothing here names the ice in the Thawed's pool |

The mock-up shows none of these texts, so `cradle_ui.html`, `viewer.html` and the stills were not rebuilt.

## 9. Revision 2 (rulings K-11 to K-14)

Read: `REVISION_2.md`; K-11 to K-14; lane W's `REVIEW.md` ("Revision 2"), `CHANGES.md` R-1 to R-14,
`breakables.md`, `breakables.yml` (`rules`), `dungeons.md` (the arrival map, R00), `outdoor.md` (beacons); lane C's
`REVIEW.md` ("Revision 2"), `TOTALS.md`, `AMBUSH_TABLE.md`, `ambushes.yml`, `abilities.md` sections 9 and 10,
`placement.yml` (the Rind, sweeps), `monsters.yml` (seeds, drops). Lane S went last.

### 9.1 What lane W asked, and what was done

| Lane W's item | Done |
| --- | --- |
| 1. The arrival is an indoor map; the beacon and the death point are on the pad at (0, -13,312, -352) | `directives.yml` `web_of_worlds.beacons` (map `kr_rind.blv`, the pad, facing north); `progression.md` 4.3 and 8. Both rest on things that exist: a beacon is a map and a place, and Chedian's death map is a BLV |
| 2. "The hatch under the dish" is true again; Look Down on stepping onto the glass; eight leaks, same QBits | The third pass's rewording undone in three lines and two hints. Seal the Hull stands; its bits come from the shelves' destroyed events through `Kore.leakPlugged` |
| 3. What a first-time player must learn, and where | `progression.md` section 2.2: one table for each of breaking, ambushes and water, with the place, what tells the player, and the line |
| 4. The star chart, the first hour and every line that named the Rind as a place walked for minutes | The first hour rewritten (Firstleaf at about 0:30); the Rind's hints name rooms and arches; the chart is unchanged but for the first beacon's map |

### 9.2 What lane C asked, confirmed or corrected

| Lane C's item | Answer |
| --- | --- |
| 1. Experience and seeds stand | **Confirmed.** `progression.md` 2.1 now carries lane C's own table (Kore 98 % of Hesper for a member; stages 95, 98, 97, 100 %). No Directive changed. The 28 seeds stand; lane C's `seed_drops` matches them |
| 1. May a seed sit in an ice-cased canister | **Yes, in exactly one of the two.** The other three Drift seeds are in plain canisters; the six that steam hold none. `cradles.md` 2.1 |
| 2. Leak QBits set by lane W's map events | **Confirmed.** No kill hook. The count line and the Directive's check run from the same call |
| 3. Read the Manifest is interrupted | **Confirmed, and the line is split.** At the click the Lantern reads three short sentences ("Destination: Enroth. Bed status: cleared, assumed. Planting on arrival."), then the ship speaks and the wall bursts. The rest of the reading (`next`) waits for that fight's last body, or follows at once if the party broke the panel first. Lane C's event calls `Kore.lantern("manifest_after")` |
| 4. The ship's five lines | **Accepted as written.** Shown as `The ship: "..."` with its own clips; a Gardener ambush without its own line uses "This specimen is out of its bed." |
| 5. What the Lantern says once | **Written:** `break_first`, `break_rule`, `drop_after`, `burst_after`, `broke_first`, `swim_first`, `dive_first`, `valve_kill`, `hazard_kill`. Lane C's "three free seconds" became "They needed three breaths to understand what you had done. Use them." |
| 6. First lessons, where they are | Followed, with one choice: `dive_first` is said at whichever comes first of the Thawed's pool (after the fight), the Lily tank and D09's Second cistern |
| 7. Nothing new to number | **Confirmed.** No QBit, item or Directive was added in revision 2 |

### 9.3 How the surprise is kept

- The Lantern says nothing before any ambush and never lists the tells.
- It speaks after the first ceiling drop and after the first wall burst, once each, and once when the party first
  breaks in itself. Cells, floor hatches, thaws, moving mounds and the rising water get no line at all.
- It says nothing at a secret vault, so a quiet cracked panel stays worth breaking.
- Breaking is the one verb said outright, because no earlier game in the series lets a party break scenery.

### 9.4 Fixes made to this lane's files

| File | Fix |
| --- | --- |
| `directives.yml` | The Rind's comments, hints and two `next` lines for the indoor map; Read the Manifest split; nine new Lantern lines; the `ship` block with five lines and their ambush ids; D02's entry line; three beacons with lane W's places and facings |
| `progression.md` | The first hour; 2.1 with lane C's table; new 2.2; four rows in the stuck table; Fleet Foot and spell rules indoors; the beacon and the death point; held time on an open-sky indoor map; what a refill gives back; the map list; a co-op row |
| `cradles.md` | The Drift's canisters and the ice; lane C's floor for the second field seed; the Clover request closed |
| `items.yml` | Two comments. No item, number or id changed |
| `ENGINE_WORK.md`, `CHANGES.md` | "Revision 2" sections |
| `cradle_ui.html`, `viewer.html`, `captures/` | Not rebuilt: none of the changed texts or numbers is shown in them |

### 9.5 What still disagrees across the three lanes

| # | Between | What | Whose it is |
| --- | --- | --- | --- |
| 1 | C against W and S | A deck's sweep arrives "from the monorail halt nearest the party" (`combat/placement.yml`, `sweeps`), except the two halts by the gates. Twelve halts have a Cradle, a handcar and at five a type bed beside them, and lane W keeps every ambush six cells from those. Eight Gardeners appearing at the halt is the same thing by another name. Arriving at a pylon between two halts, six cells from either, would keep the picture and the quiet | Lane C |
| 2 | W and C | Which two of the Drift's eight loot canisters are cased in ice. Lane C keeps the seeds in canisters 2, 4, 6 and 8; exactly one of the two cased ones must be among them | Lanes W and C |
| 3 | C and S | `AMBUSH_TABLE.md` D02-3 quotes the Lantern's reading one sentence short. The line is `directives.yml`'s | Lane C |
| 4 | W and C | The 43 deck breakables are fixture rows until W-9. Lane C's E-8 gives each a name and a health bar; some names say what breaks ("Cracked pier", "Thin hedge panel") and some do not ("Fence panel", "Side hatch", "Hollow log"). Pointing at one should read as a thing with a weakness, and none should show on the minimap as a creature. A slice-1 check | Lanes W and C |
| 5 | All | `kore_data.py` and the published concept page still say three outdoor maps, 21 Cradles, a seed eaten raw, a countdown on the chart and a lamp that runs its rail | The orchestrator's merge |
| 6 | All | Hesper has no free way home and no food rule; Kore has both since the second pass. A party that learns them on Kore will look for them on Hesper | The orchestrator |
| 7 | S | About 90 Lantern lines and five of the ship's are written and unvoiced, and the Web's first greeting is reworded. None of it is spent | Production |

Not a disagreement, but resting on proofs that are not done: lane W's ceiling drop (eleven ambushes and this lane's
first ambush lesson), its W-3 view under the glass (Look Down), and W-7 for D09's water.

## 10. Rulings K-15 to K-30

Read: `CONFORM_3.md`; K-15 to K-30; lane W's `REVIEW.md` ("Rulings K-15 to K-30") and `SLICE_0.md`; lane C's
`REVIEW.md` (the same section), its `placement.yml` (sweeps, the Drift) and `AMBUSH_TABLE.md` (D02-3). Lane S went
last.

### 10.1 What the other lanes asked, and what was done

| Asked by | Item | Done |
| --- | --- | --- |
| W 1, C | The Dock and the Lamp Room | Every line and note; the beacon reads "The Dock · The Rind". No line of this lane named D14's first room |
| W 2 | The arrival faces east; a moon first, then a ship | The beacon's facing; the first hour's first row |
| W 3, C 1 | The breaking rule is the fault tag, and must not promise that a spell breaks it | `break_first` points at the plate, `break_rule` states the rule, `burst_after` names the tag, and `spell_wasted` is said the first time a spell is spent on a hive, a pod or a post |
| W 4 | Lastleaf's death point at the Lock halt | `progression.md` sections 3 and 8; S-10 |
| W 5, C 5 | The build order with slice 0 and the W-9 lane | `BUILD_ORDER.md` |
| C 2 | "Three free seconds" and breath in turn-based mode | No line names a number. The Breath bar in ninths is S-14, decided by proof P6 |
| C 3 | MAW's stage 4 | Recorded for slice 5 with the lever lane C proposes: a factor in Kore's MAW balance file that the library's `pay` reads under MAW only |
| C 4 | `Kore.partyNear` belongs in the shared library | It does (`progression.md` section 7, row 7), and this lane's own outdoor tests call it |
| C 6 | Nothing new to number | Confirmed: no QBit, item or Directive was added |

### 10.2 K-20, item by item

| Item | What was written |
| --- | --- |
| S-4 in | `cradles.md` 3.5: the title and the picture of each of Kore's five boxes; eleven pictures |
| S-8 in | `items.yml`: the four herbs at 50, 50, 50 and 75 with MAW powers 30, 30, 30 and 45 |
| S-10 in | Three death points, lane W's places |
| S-12 out | Only a ripe tree is pinned. Rewritten: `cradles.md` 3.4 and its text table, five of the Lantern's lines, the stuck table, and the mock-up's map state, planted line and ripe line. `cradle_ui.html`, `viewer.html` and the stills were rebuilt and republished at the same link |

### 10.3 What still disagrees across the three lanes

The three items of 9.5 that named other lanes are closed: lane C's sweeps now come down between two halts, the
Drift's cased canisters are 6 (the Clover seed) and 7, and `AMBUSH_TABLE.md` quotes the reading in full.

| # | Between | What | Whose it is |
| --- | --- | --- | --- |
| 1 | C and W | Lane C asks that the Regard's loop and lane W's other outdoor triggers choose their target through `partyNear`; lane W's files do not name the helper yet | Lane W |
| 2 | C, for the orchestrator | The decanting banks carry no spell guard, by lane C's choice, so an Armageddon hurts them; hives, pods and posts are guarded | The orchestrator may turn it |
| 3 | W and C | R-2's ice blisters sit over pits a Rime Walker cannot climb out of | Lane W |
| 4 | S, W and C | Whether breath reads in turn-based mode, and whose the fix is if it does not: this lane lists it as S-14, to be decided by proof P6 | Slice 0 |
| 5 | All | `kore_data.py` and the published concept page still describe the first concept: three outdoor maps, 21 Cradles, the Docking Cradle, a seed eaten raw, a countdown on the chart, a lamp that runs its rail | The orchestrator's merge |
| 6 | S | 87 of the Lantern's lines, five of the ship's and three for Hesper are written and unvoiced; the budget is asked for in `BUILD_ORDER.md` | The user |

Nothing else is known to disagree. Thirteen proofs wait for slice 0, and their fallbacks are lane W's.

