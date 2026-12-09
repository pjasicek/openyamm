# Lane S: changes to the concept, and how each flag was resolved (2026-12-04, rulings K-15 to K-30)

Every change to `kore_data.py`'s design made by this lane, with the reason. `kore_data.py` itself is not edited; the
orchestrator merges. K-1 to K-10 are built on, none reopened.

## Changes

| # | The concept said | Now | Why |
| --- | --- | --- | --- |
| C-1 | 21 Cradles, scattered: 9 on Firstleaf, 12 on Lastleaf | 14, one beside every monorail halt, with no exception (lane W's seven halts a deck) | The deciders' flag (21 beds, two trips each) and second-pass ruling 1. A bed at every halt is one rule to learn, the handcar loop is the harvest loop, and every main-line dungeon but the Sun Rail has a halt at its door |
| C-2 | One fruit a tree on Firstleaf, two on Lastleaf (33 fruit, +165) | Four fruit a tree everywhere (56 fruit, +280) | Fewer beds bearing more. Four is one for each member of an MM6 or MM7 party. The total stays under Hesper's casks (+352 a visit) |
| C-3 | Two days on Firstleaf, four on Lastleaf, five for a type seed | One day for everything | The same flag. One day is about one dungeon visit: plant on the way in, eat on the way out. One number to learn |
| C-4 | "A seed eaten raw: +10 until rest" | Removed. A seed's only use is a Cradle | The flag: no real choice, and a way to waste a permanent gain |
| C-5 | Who eats: not stated; K-8 "feeds a character at the tree" | A second box lists the members by name with what each has eaten | The flag. Verified: Lua reads the selected index and classes, not names; `evt.GetPartyMemberName` is a few lines (S-1). The cask rule (whoever is selected) stays only as the fallback's numbering |
| C-6 | Cap: ten of each kind per character | Kept, and derived: +50 is a black potion's size. Held in player bits | It also bounds a co-op character that visits several hosts |
| C-7 | Type seeds go in any Cradle; the fruit "feeds the whole party" | Each holotype's seed has its own type bed at that dungeon's halt; a ripe type tree feeds every character once, with no box | Stat seeds and type seeds can then never compete for a bed, a type seed can never be stranded without one, and "each character once, by its own bit" is what makes it reach every player in co-op (the flag) |
| C-8 | K-8's example button: "Ironwood nut: +5 Might, ripe in 2 days" | Button: "Ironwood nut: +5 Might". The day and the four fruit are on the sheet, once | A button is 140 units wide, about 19 characters a line; the full sentence wraps to three lines. Not a change to K-8's intent: every result is still stated before the click |
| C-9 | One button per seed carried | At most five until S-3 (now a needed item: the handcar has six destinations with seven halts); with more, the fifth is "Other seeds" | The panel draws five rows (`GameplayDialogueRenderer.cpp:2022`) |
| C-10 | Map pins "in place of" the Lantern's list (three deciders) | Both | The journal map shows only the map the party stands on; the list answers for the other deck and needs no engine work. Pins need S-2 |
| C-11 | The monorail runs once every decanting bank on the deck is shut | A handcar runs between halts the party has walked up to, from the first minute; a ride takes ten game minutes. Closing the banks pays in its own right (nothing new decants, three seeds, 100,000 or 200,000) | K-7; lane W's halts |
| C-12 | No Web beacon on either deck | Three beacons: the gate, Firstleaf's terrace, Lastleaf's Lock halt | The flag |
| C-13 | Star chart: "a dashed course line and a countdown the party never sees finish" | The course line, no countdown | A number counting down reads as a time limit, and Kore has none |
| C-14 | Directives start with Answer the Hail, then Look Down | Look Down first: it is on the straight track from the gate, 21 seconds in. The dish is the second, on the way to the Lock's hatch at the Antenna Field's north end | The key image comes first and names the planet; each Directive then points at the next place |
| C-15 | 17 main Directives, 8 optional | 18 main (Through the Season Lock added) and 9 optional (Seal the Hull added: the eight leaks) | The first lights Lastleaf's beacon and points at the Combine and the tower; the second answers lane W's "what does plugging a leak pay" |
| C-16 | "A Full Orchard: harvest all 21 Cradles" | "Grow a tree in every Cradle, fourteen in all": complete at the fourteenth planting | No wait and no last walk for a counter |
| C-17 | The Almanacs as loot | QBits the Lantern keeps | An Almanac that can be sold or dropped can lock the ending |
| C-18 | Marked hunts each pay "a relic" | Three carry a living graft instead (K-4); Old Share, a machine, keeps a relic | A boss holds one scene item (H-106) |
| C-19 | Primal reagents "each worth several of Enroth's" | Four herbs of power 100, twice the best ordinary reagent | Needs S-8 (no world can add a reagent today); without it a picked herb gives two of Enroth's best |
| C-20 | Dew lance: "a blaster that fires water under pressure" | A Blaster with the Blaster Rifle's damage and a water-jet projectile; no Water damage type | A damage type on a gun is a new item flag; not asked for |
| C-21 | "Engine work: None" for Cradles; "The Lantern and Directives: Unchanged" | Two small Lua calls (S-1, S-2), a shared library (S-5), and co-op's choice box (M-1) | See `ENGINE_WORK.md` |
| C-22 | "Web of Worlds chart: a second planet is data" | M-2: the chart draws and selects one planet | The engine decider's flag, confirmed |

## Flags, one by one

| Flag (DECISIONS.md) | Resolution |
| --- | --- |
| 21 Cradles with two trips each is a chore | C-1, C-2, C-3 |
| A seed eaten raw | C-4 |
| Who eats | C-5: a box by name. `ENGINE_WORK.md` S-1; the fallback is stated |
| Type fruit reaches only the acting player in co-op; gains travel between hosts' worlds | C-7 and C-6. `cradles.md` section 8 |
| Cradle state must outlive a refill | QBits and saved named globals, the look rebuilt on every load and by a timer. `cradles.md` section 7 |
| No Web beacon on either deck | C-12 |
| The chart draws one planet with two states | M-2, with the data it reads already in `directives.yml` |
| "The Lantern and Directives: unchanged" is not so | `progression.md` section 7: what moves into one library, Kore's own row for the Lantern, the two arrival lines, planet-to-planet travel |
| Three shipped texts change with K-3 | `progression.md` section 6.3, old and new side by side |
| Sunray's daylight check (W, S) | `currentHour()` answers with the held hour (S-6). `progression.md` section 5 lists every hour rule in the game and what it does on Kore |

## Decided where a K ruling left the choice to this lane

| Ruling | Choice | Where |
| --- | --- | --- |
| K-4: the graft teaches Implants 1, or a text says where to learn it | The graft teaches | `progression.md` section 9 |
| K-8: map pins if they can do it, otherwise the Lantern lists | Both; pins need S-2 | `cradles.md` 3.4 |
| K-7: what a party without Fly has | Handcars from the first minute; Fly scrolls cast Fleet Foot at Expert's speed | `progression.md` section 4 |

## Blocked decisions

None. Two rulings are built with a stated adjustment, not blocked: K-8's button wording (C-8) and its "one button
per seed" above five kinds (C-9).

## Second pass: changes made to agree with lanes W and C

| # | First pass | Now | Why |
| --- | --- | --- | --- |
| P-1 | 12 Cradles, 48 fruit, +240 | 14 Cradles, 56 fruit, +280 | Ruling 1: lane W's fourteen halts, one Cradle each |
| P-2 | "About 24 seeds", kinds by family listed in `items.yml` | Exactly 28: four of each kind, two fixed and two from the field; 14 planted, 14 spare. The table is `cradles.md` section 2.1. Kinds by family are lane C's | Ruling 2 |
| P-3 | Directives pay 3.45 M (3.75 M with the K-5 pair) | 6.2 M (6.65 M): the Rind and Firstleaf almost as before, Lastleaf about doubled, the last two 700,000 and 1,200,000 | Ruling 8. Counted for one member of a party of four (kills are shared, Directives are not), Kore is 99 % of Hesper, stage by stage within three points. `progression.md` section 2.1 |
| P-4 | The ending: "the lamp runs its rail again" was left to the concept | The Lantern cannot move the lamp; it turns it down. Night comes by dimming. The Directive's line, `night_first`, a new `dawn_first` | Ruling 9 |
| P-5 | "A spring valley a kilometre under the glass"; "the Skylight's rim" | No size in any line; the party steps from the rim walk (flush, no parapet) onto the glass | Ruling 10; lane W's changes 1 and 2 |
| P-6 | Food left to lane W; a free way home as optional engine work (S-9) | A rest on either deck costs no food (a hook that exists). The gate ring and every lit beacon lamp send the party home at no cost (a choice box). S-9 withdrawn | Ruling 11 |
| P-7 | Package dependencies left open (O-2) | Kore needs only the engine, MM6, MM7 and MM8; a body from MM9 or Xeen is a new model file in Kore's package | Ruling 7. `progression.md` section 11 |
| P-8 | Handcar: five destinations, exactly the panel's rows | Six with seven halts: S-3 (eight rows) moves from optional to needed; until then a `Further halts` button | Lane W's seven halts |
| P-9 | S-6 (held hour for `currentHour()`) | Withdrawn: it is lane W's W-1 | One item, one owner |
| P-10 | Boss keys `thawed`, `sire` | `the_thawed`, `the_sire` | Lane C's row keys |
| P-11 | Nothing for the leaks | Directive Seal the Hull (optional, 100,000) and the line `Leak plugged. {count} of 8.` | Lane W asked what plugging a leak pays |
| P-12 | The Lantern's first-sweep line | Extended, and three more lines: a watched kill, another side's last blow on a boss, the first Regard | Lane C's and lane W's rules need words (rulings 6 and lane C's asks) |
| P-13 | QBits for lane C not numbered | `seeds_carried` 121062, the First Griffin 121071, the Islandback 121072, leaks 121401-121408, sensor posts 121411-121416 | Lane C's and lane W's lists |
| P-14 | The Catalogue counts party kills | It counts deaths the kill hook sees, the party's or watched | Lane C, abilities.md section 6 |

## Open after the second pass

| # | Question | For |
| --- | --- | --- |
| O-1 | A solo run reaches 81 % of Hesper's experience on Kore, and MAW's own scaling of Directive experience is not modelled | Slice 5 |
| O-2 | The Lantern's lines need voice clips (about 90 after revision 2, five of the ship's, and the reworded first greeting). Not spent by any pass | Production |
| O-3 | With fourteen spare seeds a party always "carries seeds" once its orchard is full, so lane C's gleaners stay hostile for good | Lane C (see REVIEW.md) |
| O-4 | Hesper has the same two gaps ruling 11 closes for Kore: no food and no free way home | The orchestrator |

## Revision 2 (rulings K-11 to K-14)

| # | Before | Now | Why |
| --- | --- | --- | --- |
| V-1 | The Rind an outdoor map walked for minutes; the first hour reached Firstleaf at 0:35 | The Rind is the arrival map `kr_rind.blv`, eleven rooms round the glass; the gate to the glass is eleven seconds, Firstleaf at about 0:30. The first hour is rewritten | K-11; lane W's R00 |
| V-2 | Third pass: "the hatch at the north end of the field, north of the dish" | "The hatch under the dish" again, in three lines and two hints | Lane W's R-3 closed the item in this lane's favour |
| V-3 | Hints named compass places on a big map ("the Drift, east of the Skylight") | Hints name rooms and arches ("at the east end of the Drift, through the arch east of the Skylight") | The Rind is rooms now |
| V-4 | Beacon and death point on `kr_rind.odm` | On `kr_rind.blv`, lane W's pad at (0, -13,312, -352), facing north; the two deck beacons carry lane W's heights | K-11 |
| V-5 | Leak QBits set by the kill hook of ice-shelf rows | Set by each shelf's destroyed event through `Kore.leakPlugged` | The shelves are indoor destructibles (lane W's R-5) |
| V-6 | Read the Manifest: one long line from the Lantern | Three short sentences at the click, then the ship's "Unscheduled reader" and lane C's ambush; the rest of the Lantern's reading after that fight | Lane C's ambush D02-3. The Directive still completes on the click |
| V-7 | Nothing said about breaking | Said outright once, at the first leak (`break_first`, `break_rule`) | K-12. MM6 to MM8 never let a party break scenery, so this is the one new verb that needs a sentence |
| V-8 | Nothing said about ambushes | Nothing before one, ever. One line after the first ceiling drop, one after the first wall burst, one when the party first breaks in itself. Five kinds get no line at all | K-14; the user liked the surprise. The tells are lane W's and the world's |
| V-9 | The ship's voice: one line in the concept | A second speaker, shown as `The ship: "..."`, at the five ambushes where Gardeners arrive; lane C's five lines accepted | K-14 |
| V-10 | Nothing said about water | One line at the first deep water, one at the first thing on a bed; the Breath bar does the rest | K-13 |
| V-11 | "A watched kill pays nothing" | Also said, once each, for a valve that drains what swims and for a hazard's kill | Lane C's rules |
| V-12 | Fleet Foot: "one rule for the three maps" | Stated for indoor maps too: it is cast and works on the Rind and in every dungeon; the Rind takes the outdoor spell rules | The arrival is indoors |
| V-13 | The Drift's four seed canisters, unqualified | Exactly one of the two ice-cased canisters holds one of the four seeds | Lane C's question; breaking should pay once in the planet's own coin |
| V-14 | D02's entry line "Break as little as you can" | "Some of it is still in a temper." | It argued against the new main verb |

Unchanged by revision 2: fourteen Cradles and every number in `cradles.md`; the 28 seeds; every item; the 27
Directives and their 6,650,000 experience (lane C: 98 % of Hesper for a member, each stage within five points);
the star chart's states, counters and three beacons; the mock-up, which shows none of the changed texts.

## Rulings K-15 to K-30

| # | Ruling | Before | Now |
| --- | --- | --- | --- |
| U-1 | K-26 | The Docking Cradle; the Cradle of the Lamp | The Dock; the Lamp Room. Only the planting bed is a Cradle. The beacon reads "The Dock · The Rind" |
| U-2 | K-16 | The arrival faced north | It faces east, over the Limb: a moon first, then (on the glass) a ship |
| U-3 | K-25 | "What is cracked breaks" | "What wears a fault tag breaks. Nothing else does." `break_first` points at the plate; `burst_after` names the tag |
| U-4 | K-15 | Every tagged thing was said to break under anything | One more line, `spell_wasted`: hung hives, hung seed pods and sensor posts ignore spells |
| U-5 | K-20, S-12 out | A pin on every Cradle the party had clicked, its line giving the state | A pin on a ripe tree only, `Ripe: Skyseed, Tree halt (4 fruit)`, gone with the last fruit. "I have marked it on your map" at planting became "I will tell you when it is ripe"; the ripe lines now say "It is on your map" |
| U-6 | K-20, S-4 in | A title and a picture as an optional extra | Each of Kore's five boxes has both (`cradles.md` 3.5); eleven pictures |
| U-7 | K-20, S-8 in | Four herbs of power 100, twice the best | Capped at the best existing reagent of their kind: 50, 50, 50 and 75, worth 500 each, with MAW powers 30, 30, 30 and 45 |
| U-8 | K-20, S-10 in | A death on Lastleaf woke the party on Firstleaf | It wakes at Lastleaf's Lock halt |
| U-9 | K-22 | The way home on Kore only | On Hesper too, from the shared library, with Hesper's own words; no free rest on Hesper. The gate refuses wherever a Town Portal would be refused (S-13) |
| U-10 | K-24 | "Three breaths", "a quarter of a minute of air" | No line names a number of seconds, so each holds in turn-based mode (two turns; nine turns of breath) |
| U-11 | K-29 | MAW not modelled | Recorded: stage 4 is a quarter to a third over under MAW; slice 5 corrects it with a Directive factor in Kore's MAW balance file. The Standard numbers stay |
| U-12 | K-21 | A solo run "not settled" | Accepted as it is |
| U-13 | K-30 | Deck tests asked where the host stood | They ask `partyNear`, which lives in the shared library |
| U-14 | K-27, K-28 | The concept's five slices | `BUILD_ORDER.md`: the shared library, slice 0, the chart, slices 1 to 5 with the W-9 lane beside slice 1, the K-5 pair last; and the budget request |

Unchanged: fourteen Cradles, 56 fruit, 28 seeds, 27 Directives and their 6,650,000 experience, every item but the
four herbs.


## Production, wave 0 (lane W, 2026-12-05): PLAN.md 10.17

| # | Was | Now |
| --- | --- | --- |
| W0-1 | `no_flight` said "The ship holds everything to the deck it was planted on" at the gate, before Look Down | Interim words that name neither the ship nor a deck; lane L writes the line, and its `script.yml` replaces the text |
| W0-2 | The Sun Rail's door had no key for the short reason (progression.md section 2) | `lantern.voice.manifest_skipped` (L_lantern_triggers.md G `event.manifest_skipped`), with interim words; lane L writes the line |
| W0-3 | Lane L's script voiced 92 keys and 2 twins the baseline did not have (lane L's request of 2026-12-05) | `directives.yml`: `next_interrupted` on manifest (interim words), `missing: 121051` on harvest, `early` twins on winter and on `enter` d03, `enter` d07 and d11 (`built: last`), `voice` return_c, return_fallow_b, leave_b, ripe_a, ripe_b, eight more `ship.lines` (`standin: standing`), `ship.events` (7), and the new `lantern` sections `events` (35), `places` (8), `surprises` (7), `pools` (10, with the ambushes that draw on each), `twins` (known), `hesper` (beacon_home, gate_home), `cut` (event.death_wake). The words of every voiced line are lane L's `script.yml`; this file's texts stand only where the script has none |

## Production, wave 1 (lane W, 2026-12-05)

- W1-1 `directives.yml` `events`: 64221 `pale_hide`, 64222 `pale_strike`, 64223 `archivist_thaw`, 64224 and 64225
  `archivist_shelves_1`/`_2`, 64226 `bank_decant` (calls from actor scripts, the block 64220-64259 of W_INVENTORY.md
  section D). No text changes.
- W1-2 `directives.yml` `events`: 64227 `mister_arrived` (a Mister's flight to a wounded Gardener ends and it mends;
  the orchestrator's ruling on the Mister's reach, `baseline/combat/CHANGES.md` wave 1). No text changes.
- W3-1 `directives.yml` `events` (wave 3, calls from actor scripts and one hook): 64235 `regrow_pass`, 64236
  `mould_grow`, 64237 `mould_heal`, 64238 `hydra_head`, 64239 `hydra_stump`, 64240 `hydra_damage` (the map's monster
  damage hook), 64241 `harvest_tillers`, 64242 `harvest_engine`. No text changes.
