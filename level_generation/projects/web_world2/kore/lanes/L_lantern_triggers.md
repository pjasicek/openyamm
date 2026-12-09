# The Lantern on Kore: every trigger (lane L, 2026-12-04)

The companion of `lanes/L.md`. It lists every moment at which the Lantern or the ship speaks on Kore: when it fires,
how often, how many clips, and what she cannot know yet at that point. Three writers write to it (`lanes/L.md`
section 6.1) and lane W's shared library plays by it. Keys are the baseline's own
(`baseline/systems/directives.yml`); a key marked **new** does not exist there yet and lane W adds it. Nothing here
is final wording. The words are made by the writers' rounds.

The user's ruling (K-32): the Lantern is a character on Kore, "her 'humor' there", speaking on events as on Hesper
and "occasionally on some 'surprises' like the monsters surprising player from walls/ceilings", occasional, varied,
never explaining a surprise before it happens.

## 1. How to read a row

- **Class.** `S` story: always plays, waits its turn in the voice queue. `T` teaching: always plays, once, and must
  keep the fact named in its row. `R` reaction: plays only if she is free (rule 3), otherwise it is dropped.
- **Limit.** `once`: once in a game, kept in a saved global (`kr_said_<key>` in `lanes/W_INVENTORY.md`; never a
  map variable: a refill would replay it, as Hesper's arrival texts did). `in turn`: the variants rotate, counted
  in a saved global. `pool n, 1 in m`: n variants drawn without putting any back; each occasion rolls 1 in m to
  speak at all.
- **Clips.** How many recordings the row needs. A baseline line over 110 characters counts as two clips: it is cut
  or split by the writers (16 of the 87 are over; `lanes/L.md` section 6.1).
- **Not yet.** What she may not say when the row can first fire (section 3). A row that can fire in more than one
  state is written for the earliest, or gets a twin with `needs: <QBit>`.
- **Fired by.** D or O for map events; W for actor and boss scripts, the kill hook and the shared library (PLAN.md
  section 10, item 5). The calls (`lanes/W_INVENTORY.md`, E) are `Kore.lantern(key)` for a line said once,
  `Kore.ship(ambush)`, and `Kore.react(key)`, keyed by an ambush id with its moment (`sprung`, `after`), an `event.*`
  or a `place.*` key. Elsewhere "lane C" and "lane S" mean the baseline's combat and systems designs.

## 2. The talk rules (what keeps her occasional)

Lane W implements these in the shared library; lane L supplies the numbers in `lanes/L/script.yml` (`rules:`), so
they can be tuned at a gate without code.

1. **One at a time.** Every line, hers and the ship's, goes through the voice queue (`evt.PlayVoiceLine`), with no
   status text in the same event (PLAN.md section 5, rule 16).
2. **Story and teaching lines always play.** They wait their turn, and wait for a cinematic or a choice box to
   close.
3. **A reaction needs her free.** Nothing playing or waiting, the last line ended at least 8 s ago, no cinematic
   and no window open. If not, the voice queue drops it (lane E, wave 0; PLAN.md section 10, item 6): a remark
   that arrives late is worse than none. A lost `once` reaction stays unspent for its next occasion.
4. **The reaction gap.** After any reaction, no other reaction for 180 s of the map's clock (the library counts
   its one-second map timer; in turn-based mode that clock moves 1.66 s a turn). Caps for one stay on a map: 3 on
   the Rind, 4 in a dungeon, 6 on a deck.
5. **Nothing is heard twice.** A reaction clip plays once in a game. A spent pool is silent. Only the return,
   leaving and ripe lines repeat, in turn, and the ship's line when a refilled ambush opens again.
6. **Never before.** An ambush line is queued no earlier than 1.5 s after the ambush's open event (after the
   bodies are shown), and after the ship's line where the ship speaks. Nothing fires on a tell, on a plate
   approached, at a tagged thing looked at, or at any of the six secret vaults. No line lists the tells.
7. **Two moments.** `sprung`: 1.5 s after the open, a remark of at most 40 characters. `after`: when the ambush's
   group is dead and the enemy detector is no longer red; it waits up to 20 s for that, then is lost. One ambush
   gets at most one of the two. Where the ship speaks, hers is the `after`.
8. **Boss rooms.** While a boss lives only that room's own row may fire. No reaction at all in the Lamp approach
   (D13) and on the bridge (D14).
9. **No numbers of seconds** in any line (K-24), and no count that assumes an order: the Almanacs, leaks and banks
   fall in any order (Hesper's ward lines had to drop "two left").
10. **After the ending** (QBit 121060) rows marked "until fallow" stop.

## 3. What she knows, state by state

| State | Set when | From here she knows | Before it she may not say |
| --- | --- | --- | --- |
| S0 the Dock | First Kore map load (121000) | A gate on ice under a black sky, a glow to the north, that nothing of the party's flies | ship, hull, deck, garden, Gardeners, Enroth, Kore |
| S1 Look Down | 121001, on the Skylight's glass | A ship with a spring valley under glass; machines tend it; the chart's name Kore | Where it is going |
| S2 the Hail | 121002, at the great dish | It is bound for Enroth and has not said why | Planting, clearing the bed, the manifest |
| S3 Firstleaf | 121003, the deck's first load | Spring held a thousand years; the lamp stalled since the Silence; three Almanacs turn the calendar; Cradles | Lastleaf, the Regard, the sun-works |
| S4 the Manifest | 121004, D02's console. Optional, at any time after S0, or never | Planting on arrival; the bed "cleared, assumed"; nobody told it the Destroyer failed | - |
| S5 Lastleaf | 121011 | Autumn, the Combine, the Sun Rail tower | That the lamp looks for the party |
| S6 the Regard | `regard_first` said | The lamp hunts what stands in the open fields | - |
| S7 the Eye | 121017 | The lamp is only a lamp | - |
| S8 fallow | 121060 | Planting cancelled; nights; the Gardeners pass the party by | - |

Also: she may speak of lit frames only after `drop_after` was said and of tagged panels only after `burst_after`;
of Hesper only when Hesper's QBit 120000 is set (the party met her there), of a quiet Hesper only with 120060.
She is surprised when the party is. She never says "I knew".

Baseline lines that break this today, for the writers to fix: `no_flight` says "the ship" and "the deck it was
planted on" in the Dock (S0); `break_first` and `break_rule` say "the hull" and "the Gardeners" at S0; `enter.d03`
and `directive.winter` name Winter's Almanac, which she learns at S3, though the Rimeworks can be cleared at S1;
`return_first` and `return_b` need S1 and S3; `leave` promises growing trees to a party that may have planted none.

## 4. The inventory

### A. The Web, the gate, coming and going

| Key | Fires when (fired by) | Class, limit | Clips | Not yet |
| --- | --- | --- | --- | --- |
| `web.first_open` | The Web of Worlds first opens (engine; Hesper's data, QBit 120061). Reworded by K-3; the clip `hh_lantern_wake` is recorded again, booked under lane L | S, once | 1 | Any world's name, any count of worlds. At most 6.0 s |
| `voice.arrival_new` | First load of `kr_rind.blv`, Hesper's 120000 not set (W) | S, once | 2 | S0. Must keep: who she is, what a Directive is |
| `voice.arrival_known` | The same with 120000 set | S, once | 1 | S0 |
| `voice.no_flight` | After the arrival line | T, once | 2 | S0; lane W takes "ship" out of the baseline's text in wave 0 (PLAN.md section 10, item 17). Must keep: nothing flies, Fly comes out as Fleet Foot |
| `voice.first_directive` | After `no_flight` | S, once | 1 | What the glow is |
| `voice.return_first`, `return_a`, `return_b`, `return_c` (c **new**) | A Kore map loads after the party left for a map that is neither `kr_*` nor `hh_*` (W) | S; first once, then a, b, c in turn | 4 | Must hold from S0, or carry `needs` |
| `voice.return_fallow`, `return_fallow_b` (b **new**) | The same after 121060 | S, in turn | 2 | - |
| `voice.leave`, `leave_b` (b **new**) | Leaving Kore for home; played as the party arrives (W, the on-leave hook) | S, in turn | 2 | Must hold for a party with no tree planted |
| `voice.leave_fallow` | The same after 121060 | S | 1 | - |
| Planet to planet | A move between `kr_*` and `hh_*` | no line | 0 | - |
| `hesper.beacon_home` and one more (K-22) | Hesper: the first lit beacon; the second is lane W's to name (`BUILD_ORDER.md` counts two) | T, once | 2 | Recorded in Hesper's `hh_vo` delivery, booked under lane L |

18 clips.

### B. First entry of each dungeon

Class S, once a game each, after the map's own arrival text (`after` seconds, 6.0 in the baseline). The line adds a
view; it does not repeat the arrival text (Hesper's draft A lost most rows for that). Fired by lane W's on-load hook.

| Key | Clips | Not yet |
| --- | --- | --- |
| `enter.d01` the Lock | 1 | What the ship will call the party, unless she has heard it; nothing about the ceiling |
| `enter.d02` the Cold Stacks | 1 | The manifest's content |
| `enter.d03` the Rimeworks | 2 (a twin with `needs: 121003`) | The Almanac before S3 |
| `enter.d04` the Glasshouse | 1 | The Pale Lady as "first of her kind" (said at her death) |
| `enter.d05` the Apiary, `enter.d06` Heartwood | 2 | - |
| `enter.d08` the Granary, `enter.d09` the Sunken Terraces, `enter.d10` the Rot, `enter.d12` the Threshing Hall | 4 | What is under the water or the seed |
| `enter.d13` the Sun Rail, `enter.d14` Midsummer | 2 | No joke in d14's |
| `enter.d07` the Aviary, `enter.d11` the Byre (**new**, wave 5) | 2 | - |

15 clips.

### C. Directives

Class S; each fires once, with the Directive (lane W's `complete`). `next` is a second line in the same turn.

| Key | Clips (line + next) | Notes for the writers |
| --- | --- | --- |
| `directive.look_down` | 1 + 1 | Weight. The image of the world. No joke |
| `directive.hail` | 1 + 2 | `next` is 156 characters today |
| `directive.lock` | 1 + 2 | First sight of Firstleaf; `next` names the Almanacs (S3 starts here) |
| `directive.manifest` | 1 + 2, and `next_interrupted` (**new**) 1 | The reading stays word for word (the ship cuts in). When ambush D02-3 interrupted, the first `next` clip is the twin that owns the interruption |
| `directive.winter` | 2 (a twin before S3) | No count of Almanacs |
| `directive.leaks`, `first_planting`, `banks_first`, `banks_last` | 4 | `banks_first` today repeats Hesper's pod line; rewrite |
| `directive.glass`, `directive.hive`, `directive.spring` | 3 + 3 | Holotypes: respect, at most a dry edge |
| `directive.lastleaf` | 1 + 2 | - |
| `directive.terraces`, `silos`, `rot` | 3 | - |
| `directive.harvest` | 1 + 1, `next_missing` 2 | - |
| `directive.eye` | 1 + 1 | Weight |
| `directive.year` | 2 | The finale. The slowest line. No joke |
| `directive.thawed`, `white_hart`, `sire`, `old_share` | 4 | True whether or not the party already has Implants |
| `directive.orchard`, `catalogue` | 2 | - |
| `directive.sunbird`, `first_bull` (wave 5) | 2 | - |

46 clips.

### D. Kills that are no Directive's

`kill.hatch_warden`, `kill.archivist`, `kill.first_griffin`, `kill.islandback`, `kill.husbandman`: class S, once
each, from the kill hook. 5 clips. The Husbandman's is plain: the helm follows.

### E. Teaching lines

Class T, once each. The fact in "Must keep" is lane S's and stays; the voice is hers. Most are said after the
thing has happened.

| Key | Fires when (fired by) | Clips | Must keep |
| --- | --- | --- | --- |
| `voice.break_first` | A plate on the heated track, in sight of the first leak (D) | 2 | The plate with the blinking lamp; hit the shelf |
| `voice.break_rule` | The first thing the party breaks (the Rind's shelves, D01's breakables) | 2 | What wears a fault tag breaks; nothing else does |
| `voice.spell_wasted` | A spell spent on a hung hive, seed pod or sensor post (W) | 1 | It wants a blow or an arrow |
| `voice.drop_after` | The first ceiling drop's last body is dead (in practice D01-1) | 1 | The lit frame, named after the fact |
| `voice.burst_after` | The first wall burst's last body is dead | 1 | The panel wore a tag; it can be opened first |
| `voice.broke_first` | The party first breaks an ambush's wall or slab itself (W, `Kore.brokeIn`) | 1 | They were slow to react. No number |
| `voice.swim_first` | A plate at the first deep water (D) | 1 | The surface costs nothing |
| `voice.dive_first` | A plate at the first pool with something on its bed (D) | 2 | Air is short, the bar counts it, bows do not fire, nothing there outswims the party |
| `voice.valve_kill`, `voice.hazard_kill`, `voice.watched_kill`, `voice.other_side_kill` | Lane C's four rules, the first time each (W, the kill hook) | 4 | No experience; the body can be searched |
| `voice.sweep_first` | The first pruning sweep in sight (W) | 2 | It prunes stock as readily as the party |
| `voice.regard_first` | The first circle of the Regard (W) | 1 | Walk out of it; a roof or a windbreak hides the party |
| `voice.cradle_first` | First Cradle approached (O, `partyNear`) | 2 | A seed grows a tree; the canister |
| `voice.planted` | A seed planted, after the first (W) | 1 | One day, four fruit |
| `voice.halt_first` | First halt lit | 1 | The handcar runs to any halt stood on |
| `voice.food_free` | First rest on a deck | 1 | A rest on the decks costs no food |
| `voice.beacon_home` | First lit beacon lamp | 1 | It sends the party home at no cost |
| `voice.tall_drawers` | D02's optional room (K-6) | 1 | One line; nothing opens |
| `voice.night_first`, `voice.dawn_first` | The first night and the first dawn after the ending | 2 | Weight; wonder under the deadpan |

27 clips. Text only, unchanged in kind: `ripe_one`, `ripe_many` (they follow `voice.ripe_*`), `leak_plugged`,
`sun_rail_shut`.

### F. Surprises: the 41 ambushes

G: Gardeners wait, so the ship speaks as the space opens. S: stock, no ship. A star is lane C's.

| Ambush | Kind | Who | The ship | The Lantern |
| --- | --- | --- | --- | --- |
| R-1 Thawing canisters | thaw | S | - | `pool.thaw`, the first canister of a stay only |
| R-2 Shapes under the ice | hatch | S | - | `pool.hatch`, the first blister of a stay only |
| D01-1 The ceiling drawers | drop | G | `ship.D01-1` | `voice.drop_after` (section E) |
| D02-1 Filed overhead ★ | drop | S | - | `surprise.D02-1` (**new**), after |
| D02-2 The five tubes | thaw | S | - | `pool.thaw` |
| D02-3 Unscheduled reader ★ | burst | G | `ship.D02-3` | `directive.manifest.next_interrupted`, after; `voice.burst_after` first if this is the first burst |
| D03-1 The coolant grates | hatch | G | `ship.D03-1` (**new**) | `pool.hatch`, after |
| D03-2 The shape in the fin | burst | S | - | `voice.burst_after` if first, else `pool.burst` |
| D04-1 The hanging baskets | drop | S | - | `pool.drop` |
| D04-2 The cold frame ★ | burst | G | `ship.D04-2` | `surprise.D04-2` (**new**), after |
| D05-1 Honey rain | drop | S | - | `pool.drop` |
| D05-2 Honey has a price | burst | S | - | `pool.burst` |
| D06-1 The wall opens its eyes ★ | cells | S | - | `surprise.D06-1` (**new**), sprung (the treant never leaves its cell) |
| D06-2 The second knot | cells | S | - | Silence: the player knows |
| D06-3 Cables | drop | G | `ship.D06-3` | `pool.drop`, after |
| D07-1 The nest baskets (wave 5) | drop | S | - | `pool.drop` |
| D08-1 The drift ★ | reveal | G | `ship.D08-1` (**new**) | `surprise.D08-1` (**new**), after |
| D08-2 The chutes | drop | S | - | `pool.drop` |
| D09-1 The sluice grates | cells | S | - | `pool.cells` |
| D09-2 The siphon floods ★ | flood | S | - | `surprise.D09-2` (**new**), after the wheel is turned or the koi are dead |
| D09-3 What waits below | reveal | S | - | Silence: it is in plain view and the party's choice |
| D10-1 The crust breathes | hatch | S | - | `pool.hatch` |
| D10-2 Under the great caps | drop | S | - | `pool.drop` |
| D10-3 The Cull pit | reveal | S | - | `pool.reveal` |
| D11-1 The stalls (wave 5) | cells | S | - | `pool.cells` |
| D12-1 The hoppers | drop | G | `ship.D12-1` (**new**) | `pool.drop`, after |
| D12-2 The rattling grates | hatch | S | - | `pool.hatch` |
| D12-3 The governor | burst | G | `ship.D12-3` | `pool.burst`, after |
| D13-1 The covers | drop | G | `ship.D13-1` (**new**) | `pool.drop`, after |
| D13-2 Under the glass | hatch | G | `ship.D13-2` (**new**) | `pool.hatch`, after |
| D14-1 The cold cell, D14-2 The last baskets | burst, drop | S | - | `surprise.D14` (**new**): one line, after the first of the two, that the ship kept a spare of everything. Then silence |
| D14-3 The Deep Tiller | cells | G | `ship.D14-3` (**new**) | Silence |
| F-1 The fogged house | burst | S | - | `pool.burst` |
| F-2 The shears come close ★ | burst | G | `ship.F-2` (**new**) | `surprise.F-2` (**new**), after |
| F-3 The Fall's ice | thaw | S | - | `pool.thaw` |
| F-4 Rings on the water | reveal | S | - | `pool.reveal` |
| L-1 The field bays | hatch | G | `ship.L-1` (**new**) | `pool.hatch`, after |
| L-2 The Midden breathes | hatch | S | - | `pool.hatch`, the first pit of a stay only |
| L-3 The cracked silo | burst | S | - | `pool.burst` |
| L-4 The leaf drifts | reveal | S | - | `pool.reveal`, the first drift of a stay only |

Own lines (class S, once, they wait their turn): `surprise.D02-1`, `D04-2`, `D06-1`, `D08-1`, `D09-2`, `F-2`,
`D14`: 7 clips. D02-3's is counted in section C.

| Pool (class R, until spent) | Ambushes that draw on it | Chance | Clips: sprung + after | Rules for the words |
| --- | --- | --- | --- | --- |
| `pool.drop` | D04-1, D05-1, D06-3, D07-1, D08-2, D10-2, D12-1, D13-1 | 1 in 2 | 2 + 3 | No lit frame unless `drop_after` was said |
| `pool.burst` | D03-2, D05-2, D12-3, F-1, L-3 | 1 in 2 | 2 + 2 | Fits a wall, a pane, wax and a silo alike |
| `pool.hatch` | R-2, D03-1, D10-1, D12-2, D13-2, L-1, L-2 | 1 in 2 | 2 + 2 | R-2 can fire at S0: two of the four hold there |
| `pool.cells` | D09-1, D11-1 | 1 in 2 | 1 + 1 | - |
| `pool.thaw` | R-1, D02-2, F-3 | 1 in 2 | 1 + 1 | R-1 can fire at S0 |
| `pool.reveal` | D10-3, F-4, L-4 | 1 in 2 | 1 + 1 | Fits compost, water and leaves |
| `pool.broke` (**new**) | The party breaks an ambush open itself, after `broke_first` was said | 1 in 2 | 3 after | Praise, dry. The party did something clever |

22 clips. A pool line names no place and no story fact, since it can play on any map of its kind. With 28
ambushes drawing at 1 in 2 and the gap of rule 4, a full visit hears about ten of the nineteen, never one twice.

29 clips in section F.

### G. Things that happen to the party

Class R and `once` unless the row says otherwise. Each is fired by the script that already runs the thing: a
dungeon's or deck's map Lua (D, O); an actor's or boss's script, the kill hook or the shared library (W).

| Key (all **new**) | Fires when (fired by) | Limit | Clips |
| --- | --- | --- | --- |
| `event.threeway_first` | The first fight between Gardeners and stock in the party's sight; in practice the hatch crew and the weavers under the dish (D) | once | 1 |
| `pool.threeway` | A later kill by the other side in sight (W's kill hook) | pool 3, 1 in 6 | 3 |
| `pool.sweep` | A sweep arrives after `sweep_first` was said (W). Until fallow | pool 2, 1 in 3 | 2 |
| `event.decant_first` | A decanting bank releases young in sight (W) | once | 1 |
| `event.bank_first` | The first bank shut, on either deck (W). No halfway line: Hesper's was cut 3 of 3 | once | 1 |
| `event.post_first` | The first sensor post broken: its Tillers park (W) | once | 1 |
| `event.leak_thrown` | A hull leak throws the party (D) | once | 1 |
| `event.regard_hit` | The Regard burns a member (W). Until 121061 | once | 1 |
| `pool.regard_dodged` | A circle burns with nobody in it (W). Until 121061 | pool 2, 1 in 4 | 2 |
| `event.flour_lit` | The Dust loft burns with the party inside (D08) | once | 1 |
| `event.spore`, `event.mill_sweep`, `event.drum`, `event.flare`, `event.coolant` | The first time a spore sac, the mill's arm, the threshing drum or a belt, D13's flare, the coolant hurts a member (D) | once each | 5 |
| `event.honey_wade`, `event.mist` | First wading in honey (D05); the first spray mist with mantises in it (D04) | once each | 2 |
| `event.breath_out` | Breath runs out, after the engine's "You are drowning!" (D) | once | 1 |
| `event.honey_tap`, `event.sap_tap`, `event.dew_basin`, `event.windfall_drunk` | First drink at each kind; the first fermented pile (D, O) | once each | 4 |
| `event.smoker`, `event.handcar` | The first smoker lit (D05); the first handcar ride (W, `Kore.handcar`) | once each | 2 |
| `voice.ripe_a`, `voice.ripe_b` (**new**) | A tree ripens (`cradle_tick`), or a return finds ripe trees. The baseline's unvoiced `ripe_one` or `ripe_many` follows as text, with the place or the count | S, in turn | 2 |
| `event.fruit_first`, `event.fruit_full`, `event.tree_bare`, `event.type_planted`, `event.seed_first` | The first fruit eaten; a member at ten of a kind; the first tree bare; the first type seed in its bed; the first seed found on a kill (W) | once each | 5 |
| `event.griffin_tube`, `event.thawed_wakes`, `event.shelves`, `event.engine_start`, `event.island` | The thirteenth tube cracks by itself (D02); the Thawed leaves the wall; the Archivist's shelf walls first move; the Combine's engine starts (D12); the Islandback first moves. Sprung, one a boss room (W) | once each | 5 |
| `event.rebirth` (wave 5) | The Sunbird's first rebirth | once | 1 |
| `event.death_wake` | The party died and woke at a death point on Kore. Needs lane W to say whether the on-load hook can tell; cut if not | in turn | 2 |
| `event.manifest_skipped` | The Sun Rail's door (W, `Kore.gate`), with 121004 not set: the short reason (`progression.md` section 2). Lane W adds the key in wave 0 (PLAN.md section 10, item 17) | S, once | 1 |
| `event.fallow_first`, `event.fallow_last` | The first load of the other deck after the ending: summer, and snow that does not settle | S, once each | 2 |
| `event.gardeners_neutral` | The first Gardener that passes the party by after the ending (W) | once | 1 |
| `*_known` twins | At most two rows besides `arrival_known` get a twin that mentions Hesper, played when 120000 is set. The writers choose which | as the row | 2 |
| `place.limb`, `place.glass`, `place.lift`, `place.tree`, `place.fall`, `place.season_lock`, `place.swath`, `place.midden` | A plate or `partyNear` at: the Limb overlook; the Skylight's glass on a later visit; D01's long lift; the First Tree's foot; the Fall's snow; inside the Season Lock; the Combine's swath; the Midden (D, O) | once each | 8 |

57 clips.

### H. The ship

A second voice (`lanes/L.md` section 6.3). Calm, administrative, horticultural. It never jokes, never threatens and
never addresses the party as people: they are specimens, readers, stock. At most 30 characters. Shown as
`The ship: "<line>"`. The humour is in what the Lantern says afterwards.

| Key | Fires when | Limit | Clips |
| --- | --- | --- | --- |
| `ship.D01-1`, `ship.D02-3`, `ship.D04-2`, `ship.D06-3`, `ship.D12-3` | The five lines lane C proposed, as the ambush opens | each time the ambush opens | 5 |
| `ship.D03-1`, `ship.D08-1`, `ship.D12-1`, `ship.D13-1`, `ship.D13-2`, `ship.D14-3`, `ship.F-2`, `ship.L-1` (**new**) | The other eight ambushes where Gardeners wait. Until written they use the baseline's `standing` line | the same | 8 |
| `ship.sweep_a`, `ship.sweep_b` (**new**) | A sweep starts on the deck the party is on (W) | R, in turn, once a stay | 2 |
| `ship.decant`, `ship.season_lock`, `ship.lift`, `ship.flare`, `ship.helm` (**new**) | A bank decants in sight; the Season Lock opens; D01's lift starts; D13's first flare; the Lantern takes the helm | R, once each (`decant` 1 in 3) | 5 |

20 clips.

### I. Text only

No clips: the greeting, the five topics and their live texts, the 27 hints, the counters, the shut gates' sentences,
the way-home box and the Cradle boxes (`baseline/systems/cradles.md` section 10). The writers read them all and
rewrite only what clashes with her voice; the boxes are the ship's furniture, not her speech, and stay plain.

## 5. The count, against 45,000 credits

Rate: Hesper's 65 lines were 5,610 characters, three takes each, 7,764 credits: 0.46 credits a character a take,
1.38 a character for three takes (`hesper_hive/SPENDING.md`, rows `VO`).

| Group | Clips | Characters, about | Credits, three takes |
| --- | --- | --- | --- |
| A to E: arrivals, entries, Directives, kills, teaching (the baseline's 87 lines, rewritten, and 24 more) | 111 | 9,400 | 13,000 |
| F: surprises (9 sprung, 20 after or own) | 29 | 1,800 | 2,500 |
| G: things that happen | 57 | 4,000 | 5,500 |
| H: the ship | 20 | 500 | 700 |
| **First pass** | **217** | **15,700** | **21,700** |
| The ship's casting: two design requests and an audition of three voices | | | 800 |
| Retakes where no take passes the pick (15 % of lines) | | | 3,300 |
| Two more takes for the 25 lines that carry weight (the arrival, Look Down, the manifest, the Almanacs, the ending) | | | 2,100 |
| The user's revision round: a quarter of the set rewritten and recorded again | | | 5,400 |
| **Planned** | | | **33,300** |
| In hand | | | 11,700 |

Lane L tells the orchestrator at 36,000 (four fifths). The 197 clips of the Lantern are three times Hesper's 65.

## 6. Sample lines, for tone only

**These are samples, not the script.** They show the register for the writers' brief: dry, deadpan, a companion,
never cringe; she is surprised when the party is, and the joke is never on the party. The writers' rounds make
the real lines. Each is under 110 characters.

| Kind | Key | Sample | Why it is in voice |
| --- | --- | --- | --- |
| An arrival | `voice.arrival_known` | Lantern online. Nothing here is on fire. After Hesper, I find that suspicious. | Remembers the party; says nothing she cannot know at S0 |
| An arrival, a rule | `voice.no_flight` | Before you try it: nothing flies here. Something holds us to the ice. Your flight will come out as fast legs. | Keeps the fact; "something", because she has not looked down yet |
| A dungeon entered | `enter.d06` | We are inside the First Tree. Spring's Almanac is at the top. Everything between is alive, and has seniority. | The objective, then a view the arrival text lacks |
| A Directive done | `directive.banks_first` | Last bank shut. Nothing more will be decanted on this deck. What is already loose was not informed. | The report first; the turn is the ship's bureaucracy, not a pun |
| A boss dead | `kill.hatch_warden` | The Hatch Warden is down. A thousand years guarding a lift against nobody, and then us. The lift is yours. | Dry about the machine; ends on the fact |
| A holotype dead | `directive.glass` | The Pale Lady is dead: the first mantis, the pattern for all the rest. The ship must garden from memory now. | Weight; one dry clause, no mockery |
| The ending | `directive.year` | Planting cancelled. The ship lies fallow. I have turned its lamp down. Go out and look. | No joke at all |
| A Cradle | `voice.ripe_a` | One of your trees is ripe. It is on your map. No hurry: nothing here has ever learned to spoil. | Useful, then the garden's oddness |
| A ceiling drop, the first | `voice.drop_after` | They were in the ceiling, behind the lit frames. I did not think to look up. I will, now. So should you. | After the fact; she was caught too; the tell is taught once |
| A ceiling drop, later | `pool.drop` sprung | The ceiling was occupied. | 25 characters, said while it happens, explains nothing |
| A wall bursting | `pool.burst` after | On this ship, a wall is a cupboard with patience. | An observation that fits a wall, a pane or a silo |
| A hedge bursting ★ | `surprise.F-2` | A pruning crew, a thousand years behind on one hedge. They seemed glad of something else to cut. | Lane C's own image, seen her way |
| A flood ★ | `surprise.D09-2` | Water in, serpents in, and the drain at the far end. My makers designed that. I have questions for them. | Her own thread on Kore: this is her makers' work |
| A dive | `event.breath_out` | You are drowning. I mention it because you seemed busy. | The one dig at the party's habits allowed in a stage |
| A hazard | `event.flour_lit` | That was the flour. I did mention the dust loft. I accept that I mentioned it quietly. | Calls back her own entry line, at her own expense |
| A hazard missed | `pool.regard_dodged` | It burned the place where you were. It is very thorough about where you were. | Calm observation of a thing trying to kill them |
| A three-way fight | `event.threeway_first` | The machines are pruning the wildlife, and the wildlife objects. I see no reason to interrupt either. | Teaches the tactic without a tutorial |
| A place | `place.limb` (needs 121001) | From here it still looks like a moon. I can see how I made the mistake. | Not a quip; a small admission |
| The ship | `ship.F-2`, `ship.D13-1` | Hedge maintenance: resuming. / Unscheduled daylight. | No "you", no joke, no threat |

Never, whatever the trigger: a warning before the thing ("Careful, lit frames!"), a wink at the player ("Bet you
did not see that coming"), "I knew it", modern slang, a pun for its own sake, an exclamation mark.
