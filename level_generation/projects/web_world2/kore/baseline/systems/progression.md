# Progression: the player's route through Kore (lane S, 2026-12-04, rulings K-15 to K-30)

What a first-time player does, in order, and the rules that carry them: the first hour, the gates, where they could
get stuck, travel, the star chart, held time, respawn, and the ids of the world package. Sources are named where the
engine is involved; engine work is in `ENGINE_WORK.md`.

## 1. The first hour, as a player

Times are play time for a party that fights what it meets. Running is 768 units a second (walk 384, run x2:
`game/outdoor/OutdoorMovementDriver.h:70`), so the walks below are short; the fights fill the time.

| Time | Where | What the player does and learns | Told by |
| --- | --- | --- | --- |
| 0:00 | Home | Casts Town Portal, opens the Web of Worlds. Two worlds: Hesper, and a grey disc "Signal II · a frozen moon". Picks it, presses Travel | The chart (section 6) |
| 0:01 | The Rind, the Dock | An indoor map open to the sky. The party arrives facing east, over a parapet where the hull ends and stars lie below it: a moon first (K-16). Black sky, blue ice, gantry walls, a glow to the north. The Lantern joins and speaks three short lines: who it is (or, if they met on Hesper, a dry greeting), that nothing flies here, and to follow the heated track. Nothing is hostile here | `arrival_new` or `arrival_known`, `no_flight`, `first_directive` |
| 0:01 | The heated track | A leak beside the track throws warm air every six seconds. A shelf of ice hangs over it, and on the shelf an enamel plate with a blinking cyan lamp: the ship's fault tag. The party hits the shelf (150 hit points) and it falls in. **The first thing broken**, and the first of eight leaks: the optional Directive Seal the Hull now counts | `break_first`, then `Leak plugged. 1 of 8.` and `break_rule` |
| 0:02 | The Skylight | Eleven seconds from the gate at a run. The party steps from the rim walk onto the glass and looks down: a spring valley under its feet, the black sky over its head: then a ship. **Look Down** completes (50,000). The chart now says "Kore · a nursery adrift". The first enemy is in view from here: a flight of Pruners de-icing the rim's west arc | The cinematic; the Lantern's two lines; `next` points through the west arch |
| 0:03 | The Antenna Field | Webs between the masts, and off the cleared way dark shapes under clear ice that stand up when stepped beside (ambush R-2; nobody explains it). Under the great dish at the west end a hatch crew of Pruners is already fighting weavers: the first three-way fight. **Answer the Hail** completes at the dish (50,000). The Lantern says the ship is hailing Enroth and that the hatch under the dish is the Lock | `next`; the tell of R-2 |
| 0:08 | D01 The Lock | A small dungeon. In its vestibule scan bars sweep the room; when one crosses the party the lit drawers in the ceiling tip open and six weak Pruners drop: the first ambush (a party that shoots out the three emitters first never sees it). Then the Hatch Warden, the long lift, the window | The ship: "This specimen is out of its bed." Afterwards the Lantern's `drop_after` |
| 0:30 | Firstleaf, Arrival Terrace | The whole deck in one view, the lamp over the far wall. **Through the Lock** completes (100,000). A beacon lamp is lit: coming back here is one cast, and going home from it costs nothing | The Lantern; the chart |
| 0:32 | Terrace halt | A Cradle and a canister. Two seeds. The planting box. **First Planting** completes (50,000 and two more seeds) | `cradles.md` section 4 |
| 0:34 | Terrace halt | The handcar: "it runs to any halt you have stood on". Only this halt is lit, so the party walks | `halt_first` |
| 0:36 | West Lawns | The first pruning sweep arrives while stags graze | `sweep_first` |
| 0:45 | Glasshouse halt | The halt wakes: the handcar now runs between two. A second Cradle, a second seed planted. The type bed beside it says whose seed it wants: the Pale Lady's | The box |
| 0:47 | D04 The Glasshouse | The first full dungeon of the garden: a pane that bursts, and the Lily tank, three seconds deep, for a party that wants to try a dive | |

The Rind is no longer a place walked for minutes. It is eleven rooms round the glass, with three doors off it:
the Lock under the dish (west), the Cold Stacks at the Drift's far end (east) and the Rimeworks in the middle fin
(north). Any of them is under 35 seconds from the gate (lane W, `world/dungeons.md`, R00). Its side rooms are the
Spill's canyon with the Thawed's pool and the Limb overlook behind a sheet of ice in the Drift.

By the end of the hour the player has seen the image that sells the world, knows why the ship matters, has two trees
growing, has broken something, has been ambushed once, and knows every system Kore has: Directives, Cradles,
handcars, the three-way fight. Swimming comes later, where it is first needed.

## 2. The critical path and its gates

| # | Step | Opens | Gate | If the player skips it |
| --- | --- | --- | --- | --- |
| 1 | Look Down | The chart's name for Kore | None | Nothing is locked; the Directive stays open |
| 2 | Answer the Hail | Nothing | None | The same |
| 3 | D01 The Lock | Firstleaf | The Hatch Warden holds the lift | It is the only way down |
| 4 | D02 The Cold Stacks, **Read the Manifest** | The reason for the story | None | The Lantern gives the short reason at the Sun Rail's door |
| 5 | D03 The Rimeworks, **Winter's Almanac** | One of three Almanacs | None | The Sun Rail's door names it (below) |
| 6 | D04, D05 (holotypes) | Type seeds, relics | None | Nothing is locked |
| 7 | D06 Heartwood, **Spring's Almanac** | The Season Lock to Lastleaf | None to enter Heartwood | Lastleaf stays shut; the Lock's click says why |
| 8 | D08, D09, D10 | Relics, a type seed | None | Nothing is locked |
| 9 | D12 The Threshing Hall, **Harvest's Almanac** | One of three Almanacs | None | The Sun Rail stays shut |
| 10 | D13 The Sun Rail, **Put Out the Eye** | Midsummer; the Regard ends | All three Almanacs | |
| 11 | D14 Midsummer, **Turn the Year** | The ending (below) | The Lamplighter | |

- **The ending, as lane W can build it (ruling 9).** A map has one lighting bake, so the lamp never crosses the
  sky. The Lantern cannot move the lamp, but it can turn it down: at the helm it cancels the planting and dims the
  lamp in its dock. The clock jumps to the next 21:30, so the first thing the party sees outside is night: the
  panels clear to stars. From then on the lamp brightens at dawn and dims at dusk where it has always stood,
  Firstleaf's sky is summer's, snow falls on Lastleaf (and does not settle), and the Gardeners ignore the party.
  The words: the Directive's line, `night_first` and `dawn_first` in `directives.yml`.
- **Three hard gates only:** the Lock's lift, the Season Lock, the Sun Rail. Everything else can be done in any order
  or left out. The route is a line with side rooms, not a hub.
- **Every shut gate answers a click in one sentence that names the place to go:**
  - Season Lock: `The Season Lock is shut. It opens to Spring's Almanac: the First Tree, on the hill behind you.`
  - Sun Rail: `The Sun Rail opens to three Almanacs. You hold 2. Winter's is in the Rimeworks, on the hull.`
  - A tall drawer in the Cold Stacks (K-6): `Sealed.`
- **Optional and built last (K-5):** D07 the Aviary and D11 the Byre. Their Directives, type seeds, relics and QBits
  are reserved; no counter, total or list includes them until they exist. Their sealed exteriors answer
  `Sealed from inside.`

### 2.1 Experience against Hesper (second-pass ruling 8; revision 2)

What counts is what one character gains, so the two planets are compared for **one member of a party of four**:
kill experience is shared out among the members (`Party::grantSharedExperience`, `game/party/Party.cpp:4050`), and
a Directive's is paid to each member (`pay` in the shared library: `AddValue(Experience)` for `Players.All`).

The table is lane C's, from its tools (`combat/TOTALS.md`, "The two planets, stage by stage"): both planets counted
by one rule, fixtures included on both, half of Kore's sweep and bank budgets counted. The Directive columns are
this lane's.

| Stage | Hesper: kills | Hesper: Directives | Hesper, a member | Kore: kills | Kore: Directives | Kore, a member | Kore / Hesper |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1. The Rind, D01-D03 against Kreegfall's lowlands, D01-D03 | 1.21 M | 0.60 M | 0.90 M | 0.84 M | 0.65 M | 0.86 M | 95 % |
| 2. Firstleaf, D04-D07 against the Creepmire, D04-D07 | 2.74 M | 1.00 M | 1.68 M | 3.02 M | 0.90 M | 1.65 M | 98 % |
| 3. Lastleaf, D08-D12 against Vharakesh, D08-D12 | 10.61 M | 2.75 M | 5.40 M | 8.27 M | 3.20 M | 5.27 M | 97 % |
| 4. The Sun Rail, Midsummer against the Hive-Ship, the Brood Throne | 5.57 M | 0.90 M | 2.29 M | 1.57 M | 1.90 M | 2.29 M | 100 % |
| **All** | **20.12 M** | **5.25 M** | **10.28 M** | **13.70 M** | **6.65 M** | **10.07 M** | **98 %** |

- **Revision 2 changes nothing in the Directives.** Moving the Rind indoors and placing 41 ambushes moved Kore's
  kill experience by under one per cent (12.55 M standing: the Rind 0.36 M, Firstleaf 1.24 M, Lastleaf 3.53 M, the
  dungeons 7.42 M). Every stage is within five points of Hesper's and the whole within two. Lane C's tool also
  confirms this lane's sum of Hesper's dungeons (13.41 M with their fixtures).
- **Why the Directives pay more than the concept's.** Kore's rooms are bigger and its groups fewer (K-9), so from
  Lastleaf on it holds about half of Hesper's kill experience. The Directives carry the rest: the Rind's and
  Firstleaf's keep the concept's steps but for five small rises and Seal the Hull, Lastleaf's about double, and
  the last two pay 700,000 and 1,200,000 where Hesper's pay 400,000 and 500,000.
- **What pays nothing** (lane C's rules, said once each by the Lantern): a kill by the other side, by a hazard or
  by a valve that drains what swims. The body can still be searched. An ambush's occupants are ordinary monsters:
  they pay, and they come back with a map refill.
- **A lone character (K-21).** Accepted as it is: a solo run keeps every kill and leaves Kore with about twice a
  party member's experience, as it does Hesper.
- **MAW (K-29).** Lane C computed both planets under MAW's own formulas (`combat/difficulty.md` section 8). Stages
  1 to 3 are within a tenth of Hesper. Stage 4 is over by a quarter to a third in MAW's two growing modes and
  under by a fifth in its horizontal one, because Kore's last two dungeons pay in Directives (1.90 M against
  Hesper's 0.90 M) and MAW scales a Directive by party level. The ruling: the Standard numbers above stay, and
  slice 5 corrects MAW in Kore's own MAW balance file with a factor the Directive library reads under MAW only
  (`directives.experience_factor`, per stage if needed; Hesper's Lua reads `meteors.damage_factor` the same way).

### 2.2 Three new verbs, and what the player is told (K-12, K-13, K-14)

Nothing here is a tutorial screen. Each verb is met once in a safe place, the world shows it, and the Lantern says
one line, most of them after the fact. The lines are in `directives.yml` (`lantern.voice`, `ship`).

**Breaking things (K-12).** MM6 to MM8 never let a party break scenery, so this one thing is said outright, once.

| What the player must know | Where it is first met | What tells them | Words |
| --- | --- | --- | --- |
| Hitting a tagged thing breaks it | The ice shelf over the first leak, beside the heated track, with nothing hostile near (lane W) | The Lantern, as the party comes level with it, points at the plate with the blinking lamp; then the result: the shelf falls, the leak stops, a count appears | `break_first`; `Leak plugged. 1 of 8.` |
| The plate is the rule, everywhere on Kore | The same moment | The Lantern, once: what wears a fault tag breaks, and nothing else does (K-25) | `break_rule` |
| Which things break | Every map: every breakable carries the tag and nothing untagged breaks (`world/breakables.md`; lane W's check refuses an unmarked one) | The tag itself, which is the ship's and not an interface outline: an enamel plate with a broken ring and a blinking cyan lamp, on walls, slabs, panes, hedge panels and hung things alike. Pointing at a breakable shows its name | No line |
| Three tagged kinds ignore spells | The decks: hung hives, hung seed pods, sensor posts (K-15: a shield guards them from map-wide spells) | The Lantern, the first time a spell is wasted on one. Blows, arrows and blaster bolts break them. Everything else tagged also breaks under spells' missiles and blasts | `spell_wasted` |
| A broken thing may be a short cut, a secret or an edge in a fight | As found | What is behind it | No line. A secret vault holds a chest and nobody (lane C's rule), so breaking a quiet panel is never punished |

**Ambushes (K-14).** The user liked being surprised, so nothing is said before one. The world gives each kind one
tell (lane W's `tells`), the same on every map; reading it is the player's to learn.

| What the player must know | Where it is first met | What tells them | Words |
| --- | --- | --- | --- |
| Things come out of ceilings | D01's vestibule: six weak Pruners from two lit drawers (ambush D01-1), the gentlest on Kore | The lit frames, in view from the door. After the last Pruner is dead the Lantern names the tell, once | The ship: "This specimen is out of its bed."; then `drop_after` |
| Walls burst, and a wall can be opened first | D02's manifest room (D02-3) or D03's ice wall, whichever comes first | The fault tag on the panel and the sound behind it. After that fight the Lantern says the counter, once | `burst_after` |
| Breaking in first buys time | The first ambush wall or slab the party breaks itself | Lane C's rule: the occupants stand shown for three seconds before they turn (two turns in turn-based mode). The line names no number | `broke_first` |
| Cells, floor hatches, thaws, mounds that move, the one rising water | As found | Their tells only: bodies seen behind bars, a plate that differs, a lit seam and meltwater, a mound that moves, dripping and a gurgle | No line, ever |
| Gardeners arriving are announced; stock is not | Five ambushes | The ship's calm voice as the space opens | The five lines of `ship` |

Two things the Lantern never does: warn before an ambush, and list the tells. It also says nothing at a secret, so
a quiet tagged panel stays worth breaking. Since K-25 an ambush's wall or slab wears the same tag as a secret's:
the tag says "this breaks", never what is behind it.

**Turn-based mode (K-24).** No line of the Lantern names a number of seconds, so the same words hold there: the
free window after breaking in is two turns, breath is nine turns, and the Regard's warning is restated by lanes W
and C if it fails in slice 1. Slice 0 and slice 1 play the ceiling drop and the Hatch Warden in that mode.

**Water (K-13).** The engine teaches most of it: a Breath bar appears over the party when the eye goes under
(`renderBreathMeter`, `game/ui/GameplayUiRenderer.cpp:41`), turns pale at a third, and "You are drowning!" follows.

| What the player must know | Where it is first met | What tells them | Words |
| --- | --- | --- | --- |
| Deep water can be swum, and the surface costs no breath | D09's First cistern, where nothing is in the water (lanes W and C) | The Lantern, at the water's edge | `swim_first` |
| Under water air is short; bows do not fire; nothing there outswims the party | The first pool with something on its bed: the Thawed's pool after the fight, the Lily tank, or D09's Second cistern | The Lantern at the shore; then the Breath bar, which counts 15 seconds, or nine turns in turn-based mode, shown as ninths (K-24; lane W's proof P6) | `dive_first` |
| A valve that drains a pool kills what swims in it and pays nothing | D09's cisterns | The Lantern, the first time | `valve_kill` |
| Running out of air hurts, fast | Wherever the player stays down | The bar and the status line; a sixth of each member's health every two seconds. Every pool keeps a way out within nine seconds (lane W's rule) | The engine's "You are drowning!" |

## 3. Where a player can get lost or stuck, and the fix

| # | The trap | The fix | Engine |
| --- | --- | --- | --- |
| 1 | Landing in the dark with nothing to aim at | The Dock has one way out, the heated track, and the glass is eleven seconds along it; the Lantern's third line and the first Directive both say "north, the glow" | None |
| 2 | "Where now?" after any Directive | Every main-line Directive has a `next` line, spoken once, and the following Directive's `hint` stands in the journal and in the Lantern's Directives topic | None |
| 3 | Fly does nothing | The Lantern says so at the gate, before the first cast; the spellbook names the spell Fleet Foot (section 4) | S-7 (art) |
| 4 | Leaving Winter's Almanac on the hull | The Sun Rail's click and the Lantern after Harvest's Almanac both name the Rimeworks and the beacon that goes there | None |
| 5 | Out of spell points and food, far from home, with no shop on the planet | A rest on either deck costs no food, and the gate ring and every lit beacon lamp send the party home at no cost (section 4.4) | None |
| 6 | Death on Lastleaf | The party wakes at Lastleaf's Lock halt (S-10, ruled in by K-20; lane W placed it) | S-10 |
| 7 | A type seed carried away from its bed | The seed's own text names the halt; the Lantern's Cradles topic lists every type bed and whether its seed is in the bags | None |
| 8 | A graft and no Implants skill | The kill that drops it teaches Implants 1 to every member (K-4, section 9) | None |
| 9 | A wait under a sky that never changes | Every wait is in words; the HUD clock runs as always | None |
| 10 | A tree ripens and the player has forgotten it | The Lantern says so when it ripens and on every return; a ripe tree, and only a ripe one, is pinned on its deck's map; the Lantern's topic lists the rest | S-2 for the pin |
| 11 | The last decanting bank cannot be found | The Lantern's ship status counts them per deck (`8 of 10 banks shut`), and a bank is a monster, so it shows on the minimap | None |
| 12 | A co-op guest clicks a Cradle, a handcar or a beacon lamp | Today the guest cannot answer a choice box (CO-113). Until M-1 the host plants, rides, eats and leaves | M-1 |
| 13 | Returning after a week away | The return line, the ripe count, the open Directives | None |
| 14 | Not knowing that scenery breaks, or hitting what does not | Said outright once, at the first leak: what wears a fault tag breaks, nothing else does (section 2.2) | None |
| 15 | Drowning | The Breath bar; no stretch under water longer than five seconds between two breaths, and a way out within nine seconds of any surface (lane W) | None |
| 16 | An ambush that traps | None seals the way back, none stands within six cells of a halt, a Cradle, a type bed or a beacon lamp, none is in a map's first room (lane W's check) | None |
| 17 | The Sunken Terraces' third valve is under water | It is the one dive the main list asks for: four seconds, after its three koi can be killed from the ramp. D09 gates nothing | None |

## 4. Travel

### 4.1 No flight: Fleet Foot (K-7)

Kore's `world.yml` sets `fleetFoot: true`, the switch MM9 ships (`assets_dev/worlds/mm9/world.yml:40`,
`game/party/WorldSpells.cpp`). It is read per world when a map of that world loads (`game/app/GameSession.cpp:1632`).

| What the player has | What happens on Kore | Source |
| --- | --- | --- |
| Fly in the spellbook (Air, Master) | The same slot reads **Fleet Foot**, with its own picture and text. Cost, recovery and the Master requirement are Fly's. A quick-spell slot set to Fly casts it | `partySpellName`, `partySpellTooltip` |
| A Fly already running on arrival | It becomes Fleet Foot for the time it had left | `Party::setFleetFootWorld`, `Party.cpp:6195` |
| A Fly scroll or potion, the Dragon's Flight | Fleet Foot at Expert's speed | `Party::applyPartyBuff`, `Party.cpp:8938` |
| Fleet Foot's speed | +25 % at Expert (and from a scroll), +50 % at Master, +75 % at Grandmaster; a quarter more while no hostile is near | `fleetFootSpeedPercent`, `fleetFootSpeedMultiplier` |
| Fleet Foot's duration | 30 minutes a point of skill at Master, 1 hour a point at Grandmaster | `fleetFootDurationSeconds` |
| Leaving Kore | Fleet Foot ends; Fly is Fly again | `setFleetFootWorld(false)` |

In numbers: a run is 768 units a second; with Grandmaster Fleet Foot and nothing hostile near it is 1,488, almost
the 1,536 of flying (`flyingRunMultiplier` 4). Firstleaf from the terrace to the Season Lock is 63,000 units on the
180 grid (K-33): 82 seconds at a run, 42 with Grandmaster Fleet Foot.

- **The reason, in the fiction,** is the Lantern's second line at the gate (`no_flight`): the ship holds everything to
  the deck it was planted on. One rule for every map of Kore.
- **Indoors too (revision 2).** The arrival map is indoors now. Fleet Foot is cast and works on any map, indoor or
  not: it is exempt from the rule that keeps Fly to outdoor maps (`spellWorldAvailabilityFailure`,
  `game/party/PartySpellSystem.cpp:338`), and its speed is applied to the party whatever the map
  (`game/app/GameSession.cpp:2186`). So it runs on the Rind and in all fourteen dungeons. Fly itself could not be
  cast on an indoor map even under an open sky (the same function), so the Rind loses nothing by the switch.
- **Spells on the Rind.** `kr_rind.blv` is listed in Kore's `openAirMaps` (lane W), so the outdoor spells work
  there (Meteor Shower, Starburst, Armageddon) and the indoor-only ones do not (Inferno, Prismatic Light), as in
  MM9's open-air towns (`assets_dev/worlds/mm9/world.yml`, `openAirMaps`). In the dungeons the indoor rules hold.
- **A party without Fly** has the handcars from its first minute on a deck (4.2), and a Fly scroll if it carries one.
  Nothing else is needed: the two decks are 83 seconds wide.
- **The pictures.** Fleet Foot's spellbook pair and HUD frames are files of MM9's package
  (`assets_dev/worlds/mm9/icons_x2/sba10a.png`, `sba10b.png`, `fleetfoot01-08.png`), found only while MM9 is the
  world. Kore needs its own copies and a line in `engine/icon_packages.txt`: `ENGINE_WORK.md` S-7.
- **Under MAW** nothing changes: Fleet Foot keeps MM9's numbers in every ruleset (`PartySpellSystem.cpp:2004`).

### 4.2 Handcars (changed from the concept, K-7)

| Rule | Detail |
| --- | --- |
| Halts | Seven on each deck (lane W's, `world/outdoor.yml`), the numbering of the Cradles (`cradles.md` section 9) |
| Lighting a halt | Walking up to it lights it for good (QBit 121130 + N). The Lantern explains at the first one |
| Riding | A click on the handcar at a lit halt opens the choice box: one button per other lit halt on that deck, in the loop's order. Six other halts are one more than the panel's five rows: with all seven lit the fifth button reads `Further halts`, until S-3 lets the panel show them all |
| The ride | The party stands on the other halt's platform at once: no fade and no reload (`evt.MoveToMap` with no map name; lane W found the engine's move inside a map has no transition, `game/app/GameApplication.cpp:18064`). A chime plays, the status line names the halt (`Tree halt.`) and the clock moves on ten game minutes (lane W) |
| With one halt lit | `The handcar runs to any halt you have stood on. This is the only one so far.` |

The concept ran the monorail only after every decanting bank on the deck was shut. K-7 asked for handcars early,
because walking is now the only way. Closing the banks keeps its own reward: nothing new decants on that deck, three
seeds and 100,000 experience.

### 4.3 Web beacons

| Beacon | Lit | Why there |
| --- | --- | --- |
| The Dock · The Rind | Always | The arrival: the gate ring's pad on the indoor map `kr_rind.blv`, at (0, -13,312, -352), facing east over the Limb (lane W). Also the way back up to the Rimeworks and the Cold Stacks, each under 35 seconds from the pad |
| Arrival Terrace · Firstleaf | On first reaching Firstleaf | So a trip home to train never replays the Lock |
| Lock halt · Lastleaf | On first reaching Lastleaf | The halt in the Lock Forecourt, lane W's zone inside Lastleaf's gate, where the Sun Rail tower's door is |

Three beacons, all data (`directives.yml`, `web_of_worlds.beacons`; the rail of the chart lists them as it lists
Hesper's four). Each is a signal lamp on a post (the kit has one) which the Lantern lights. Travel to a beacon costs
the Town Portal cast, as on Hesper. This resolves the deciders' flag "no Web of Worlds beacon on either deck".

### 4.4 Food and the way home (second-pass ruling 11)

Kore has no shop, temple or inn, so two things must never strand a party.

| Need | Rule | How | Engine |
| --- | --- | --- | --- |
| Food | **A rest outdoors on Firstleaf or Lastleaf costs no food.** The rest screen shows 0. On the Rind and inside dungeons a rest costs what it costs anywhere | A rest-food hook that sets the cost to 0 on the two decks (`RegisterRestFoodCostHook`, `evt.SetHookRestFoodCost(0)`), as MM7's rebuilt Castle Harmondale has (`assets_dev/worlds/mm7/events/maps/7d29_mmmerge.lua:29`). The cost shown and the cost paid are the same call (`GameplayScreenRuntime::restFoodRequired`) | None |
| The way home | **A click on the gate ring in the Dock, or on a lit beacon lamp, sends the party home at no cost.** The choice box asks first, with one button for each campaign the party has finished: New Sorpigal, Harmondale, Ravenshore | A choice box and `evt.MoveToMap` to that town's own Town Portal arrival (`town_portal_switch.txt`); the buttons follow the Web's unlock QBits 784, 783, 228 | None for the move; S-13 for the refusal |

- **Why free food on the decks and not food to pick up.** It is one sentence the Lantern says once
  (`food_free`), it cannot run out, and lane W places nothing for it. Lane W's windfall stays what it is: a small
  heal. A party short of food in a dungeon walks out to the halt and rests there.
- **Why the gate and not the chart.** Opening the star chart from an event needs engine work; three buttons need
  none, and a party that is out of spell points, or whose only Water caster is dead, wants a town with a temple, not
  a choice of worlds. Coming back to Kore is the Town Portal cast, as always. In co-op the move is a travel vote.
- **On Hesper too (K-22).** The box lives in the shared library (section 7), so Hesper's gate ring on the Gate Mesa
  and its lit beacons send the party home the same way, before slice 1, with one re-run of Hesper's route. Hesper's
  words: the box reads `The gate is open the way you came. Leave Hesper? The hive will keep.`, and the Lantern
  says once, at the first lit beacon, `This beacon answers the gate. Touch it and it sends you home, at no cost.
  Coming back is your spell.` Hesper does not get the free rest: that belongs to the garden.
- **Where it refuses (K-22).** Wherever a Town Portal would be refused now, by the ruleset or by the map, the gate
  refuses too. MAW refuses Town Portal while enemies are near in its harder settings
  (`MonsterRules::teleportBlockedNearEnemies` and `teleportBlockedText`, asked at
  `game/party/PartySpellSystem.cpp:1905`; `devdocs/maw/COMBAT.md`, "No Lloyd/Town Portal near enemies"), and a map
  may forbid it (`worldRuntime.allowsTownPortal()`, `:1882`). Lua cannot ask either today: S-13 adds the question.
  The refusal shows the rules' own words when they give any, otherwise `The gate will not open while something is
  hunting you.` Until S-13 the library refuses whenever the enemy detector is not green
  (`evt.GetEnemyDetectorState`), on every ruleset: stricter than Standard needs, and never wrong.
- **Lane W places** the gate ring as a thing to click (it has the ring on its pad) and the two beacon lamps
  beside the Arrival Terrace's lift door and Lastleaf's Lock halt.

## 5. Held time (K-2)

The sky is held: Firstleaf at morning, Lastleaf at late afternoon, the Rind at night (an indoor map's open sky:
lane W's W-1 covers the indoor runtime too). The calendar runs. The rule
"hour-keyed rules follow the sky a map shows" needs one small thing: the world runtime's `currentHour()`
(`game/gameplay/GameplayRuntimeInterfaces.h:990`) answers with the map's held hour while one is set. That is lane
W's engine item W-1 (`world/ENGINE_WORK.md`); this lane's S-6 was the same thing and is withdrawn. It is the only
helper the three rules below share; every other rule reads the calendar directly, which is what K-2 wants.

| Rule | Reads | On Kore before the ending | After Turn the Year |
| --- | --- | --- | --- |
| Sunray works outdoors from 05:00 to 20:59 (`PartySpellSystem.cpp:2847`, `:3070`, `:4042`) | `currentHour()` | Works at any time on the two decks (held 08:00 and 17:00). On the Rind it may be cast (an open-air map) and fails (held night), as it would under a night sky. Indoors as everywhere (never under Standard, always under MAW) | Follows the clock |
| MAW: a Vampire's Preservation at night or under a roof (`MawClassRules.cpp:604`) | `currentHour()`, open air | On the Rind (open air, but held at night) and in dungeons: always. On the decks: never | Follows the clock |
| The party's greeting to an NPC, evening or day (`OutdoorInteractionController.cpp:1423`) | `currentHour()` | By the deck. Kore has nobody to greet | |
| Weak after two missed dawns (`Party.cpp:5132`) | The calendar, 03:00 | Unchanged: the party still has to sleep | Unchanged |
| "Wait until dawn" on the rest screen (`GameplayOverlayInputController.cpp:1112`) | The calendar, 06:00 | Unchanged. The sky does not change when it ends; the rest screen's date and the HUD clock do | Dawn is a dawn |
| A follower's daily ability, the weather's day (`EventDialogContent.cpp:985`, `OutdoorWorldRuntime.cpp:10436`) | The calendar, 03:00 | Unchanged | Unchanged |
| Lua's `Hour` and `evt.CurrentGameMinutes()` (`EventRuntime.cpp:2004`, `:8690`) | The calendar | Unchanged: Cradles, dew basins and every daily limit count real game time | Unchanged |
| Shop hours, inn and training time (`HouseInteraction.cpp:88-118`, `:742`) | The calendar | Kore has no houses | |
| MAW's night waves in Deyja (`7out05_maw.lua`) | The calendar, one map | Not Kore | |
| Monster AI, detection, spawns | No hour rule exists (checked: `game/gameplay/Actor*`, `MonsterRules`, `MawMonster*`) | | |
| Ambient sound's day hours (`world.yml dayHours`, audio only) | The calendar | Lane W sets them per map with the held sky | |

So the player-visible changes are two: Sunray never fails on a deck, and a MAW Vampire has no Preservation there.
Both read as "it is day on the decks".

## 6. The star chart

### 6.1 What it shows

| State | Disc | Name | Under the name | Status | The line |
| --- | --- | --- | --- | --- | --- |
| Before Look Down | Painting i01, grey | Signal II | A frozen moon | UNKNOWN | A faint answer from far out on the web, beyond any gate the Ancients built. |
| After Look Down | Painting i02 | Kore | A nursery adrift | TENDING | Course set for Enroth. Planting on arrival. |
| After Turn the Year | Painting i03 | Kore | Lying fallow | FALLOW | Course cancelled. Nights again. |

- **Travel is open in all three states** (K-3): the first beacon needs no QBit. It lands on an indoor map now
  (`kr_rind.blv`); a beacon is a map name and a place, so nothing changes in the chart or the table. The chart
  shows the same three states, the same three beacons and the same counters as before revision 2: the Rind was
  never a counter of its own.
- **The course line.** While Kore is named and not fallow, its thread to Enroth is drawn as a course: cyan dashes
  running from Kore toward Enroth, where a planet's thread runs outward. No number counts down. A countdown that the
  game never lets finish would still read as a time limit to a first-time player, and Kore has none.
- **Counters:** Almanacs 0 of 3, Dungeons cleared 0 of 12 (14 when the K-5 pair exists), Directives 0 of 25. The bar
  reads "Year turned" and fills with the three Almanacs, the Eye and the Year.
- **Both planets are on the chart at once.** A click on a planet's disc selects it; the right-hand panel shows that
  planet's state, counters and beacons. The chart opens on the planet the party stands on, else on the last one
  chosen.

### 6.2 What the engine does today, and what it needs

- The table takes any number of planets from the mounted worlds (`WebOfWorldsTable::appendFromYaml`), and the unlock
  is the Web's, not a planet's (`isUnlocked`). So Kore opens with the Web as K-3 rules, by data.
- The chart **draws and hit-tests one planet**: the one at `overlay.webPlanet`, which nothing changes
  (`game/ui/GameplayWebOfWorlds.cpp:112`, `:343`, `:943`). A planet has two states, and its texts for them are partly
  code ("INFESTED", "CLEANSED", "Purged", the legend's "Infested / Cleansed / Signal", `:491`, `:572`, `:594`).
- `first_open` must be unique across contributions (`WebOfWorldsTable.cpp:76`), so only one world may carry the
  greeting.
- Needed (`ENGINE_WORK.md` M-2): draw and select every planet; an unnamed state by `named_qbit`; the course line;
  per-planet colours and the bar's label; the legend from the planets' own status words. `directives.yml` carries the
  data for all of it under `web_of_worlds`, with the new keys marked.

### 6.3 Three shipped texts that change with K-3

| Where | Today | New |
| --- | --- | --- |
| The Web's first opening (Hesper `directives.yml`, `web_of_worlds.first_open`, voiced `hh_lantern_wake`) | Gate network online, what is left of it. One thread still holds. It leads to Hesper. | Gate network online, what is left of it. Not every thread is dead. |
| The Lantern's Signal topic on Hesper (`hesper_common.lua`, `signalText`, and the fallback text of topic 50003) | A second signal answers on the web. It is too faint to follow while this hive lives. / ...It is too faint to follow. | A second signal answers on the web, from far out. The thread holds: the chart will take you. Once the party has been there: `The second signal is Kore: a nursery under ice. You know the way.` |
| Signal II on the chart (Hesper `web_of_worlds.planets[0].signals`) | A "?" disc tied to Hesper, named "Signal II · a frozen moon" only once Hesper is cleansed | The signal entry leaves Hesper's data. Kore's own planet stands at the same spot, [335, 325], as "Signal II · a frozen moon" from the first opening |

- The new greeting names no world and no count, so a third planet will not change it again. Its clip is recorded
  once more (one ElevenLabs line; not spent by this pass).
- All three ship in the release that ships Kore. Until then Hesper's texts stay as they are.

## 7. The Lantern on two planets

How it works today (`assets_dev/worlds/hesper/events/common/hesper_common.lua`):

- The Lantern is NPC 6001 of Hesper's package. It is **added as a follower on every Hesper map's load and removed
  on every leave** (`arrive`, `:672`; the on-leave hook, `:714`). It is never a lasting follower.
- Its topics are five global events registered by Hesper's Lua (`registerHooks`, `:688`); the engine shows five.
- Directives are data (`HesperData`, generated) run by about 500 lines of that file: `say`, `lantern`, `pay`,
  `complete`, the kill hook (`killed`, `group_killed`, `area_cleared`, `bits`, `kills`), `keepDead`,
  `lanternArrival`, `lanternLeaving`, the open-Directives text.
- **Leaving for any map not named `hh_*` counts as going home** (`lanternLeaving`, `:662`): the Lantern says "Go home
  and rest. The hive will not." and notes the party as away.
- A world's common Lua is loaded for that world's maps only, by name (`worlds/<id>/events/common/<id>_*.lua`,
  `game/data/MapScriptSources.cpp:271`).

What Kore needs, in order of size:

| # | What | How | Size |
| --- | --- | --- | --- |
| 1 | The generic half of `hesper_common.lua` as one library both worlds run: `say`, `sayAfter`, the voice lookup, `pay`, `complete`, the kill hook and its `when` kinds, `keepDead`, arrival and leaving, the Directives topic, implant credit, the daily-limit and player-bit helpers | One source file, `web_guide.lua`, parameterised by the world's data table and map prefix. `Hesper.*` keeps its names as one-line aliases, so no Hesper map script changes | S-5 (or no engine work, see `ENGINE_WORK.md`) |
| 2 | Kore's own row for the Lantern | NPC 6101 with the same name, greeting and a copy of the portrait; topics 51001-51005. Kore's on-load hook adds it, its on-leave hook removes it | Data |
| 3 | "The Lantern joins at Kore's gate if the party does not have it" (K-3) | It follows from 2: the first Kore map adds it. Which first line it says depends on Hesper's QBit 120000 (`arrived`): set, `arrival_known`; not set, `arrival_new`, which explains Directives. QBits are global, so Kore's Lua reads Hesper's bit even when Hesper is not mounted (it is then never set) | Data |
| 4 | Planet to planet | The library's leaving hook knows the planets' map prefixes (`hh_`, `kr_`): a move to another planet says no "go home" line and marks nothing as away | In 1 |
| 5 | New `when` kinds and keys Kore uses | `families: all` (the Catalogue), `next`, `next_missing`, `next_after`, `teaches` | In 1 |
| 6 | The way home (K-22) | The choice box, its three buttons by unlock QBit, the refusal, and the one-time line. Each planet gives its own text and its own things to click. Hesper's `hesper_common.lua` calls it from its gate ring and beacons | In 1; S-13 for the refusal |
| 7 | "Is a party near" (K-30) | `partyNear(x, y, radius)`: lane C's helper with forty callers on Kore, and what Hesper's own `partyNear` in `hesper_crown.lua` becomes. Today it asks where the host's party stands; the co-op fix (the per-party test, CO-111) is then made in this one function. This lane's own callers: the Lantern's first-Cradle and first-halt lines, the halts' lighting, the swim and dive lines' plates outdoors | In 1 |

Two rows for one Lantern is one duplicated NPC row and one portrait file. The alternative, moving the row into the
engine's tables, changes the id that saves hold for a follower and needs a migration; it buys nothing a player sees.

## 8. Respawn, refill and bolster

| Subject | Rule | Source |
| --- | --- | --- |
| Refill | Every Kore map 672 days, as Hesper's default; D14 Midsummer never (as Hesper's D14) | Hesper `maps.yml defaults.refill_days` |
| What stays gone through a refill | Every boss and marked hunt whose Directive or kill bit is set; shut decanting banks; plugged leaks and broken sensor posts (lanes W and C name the bits) | The library's `keepDead` (H-79) |
| What a refill never touches | Cradles, type beds, eaten fruit, lit halts, lit beacons, Almanacs, plugged leaks (their QBits; lane W's load event breaks the shelves of plugged leaks again) | `cradles.md` section 7 |
| What a refill gives back | Stock, Gardener patrols, canisters' loot, every other broken thing, every ambush and its occupants, and the water of drained pools (map state; lanes W and C). No seed: field seeds are capped at two a kind for the whole campaign, and the fixed ones are given once | `cradles.md` section 2.1 |
| Death | Three points (S-10, K-20): the Dock's pad for the Rind and D01 to D03; Firstleaf's Arrival Terrace for Firstleaf and D04 to D07; Lastleaf's Lock halt, (-29,952, -1,280, 1,024) on the 180 grid (K-33), for Lastleaf and D08 to D14 (lane W) | `continent_settings.txt` holds two death points today; S-10 adds a point per area as world data |
| Bolster | `LowerToEqual` with spells and summons on every Kore map, as every Hesper map, so a party that comes after Hesper is still met (K-3) | Hesper `maps.yml defaults.bolster` |
| MAW | Kore's maps are not in MAW's never-refill list (`MawMonsterRules.cpp:1611`), so they refill by their own days; a cleared dungeon gets MAW's reset offer at its door. Bands and boss health go in `rulesets/maw/worlds/kore/balance.yml`, as Hesper's (`MawMapLevels::loadWorldBalance`) | Lane C's `difficulty.md` |

## 9. Grafts for a party without the skill (K-4)

K-4 left a choice: the graft teaches Implants 1, or a text says where the skill is learned. **The graft teaches.**

- The skill is taught today only by Hesper's Archive lectern, with one Lua call per member
  (`evt.SetPlayerSkill(member, "Implants", 1, 1)`, `Hesper.archiveTerminal`, `hesper_common.lua:1290`). Kore's
  kill hook makes the same call (`teaches: Implants` on the three hunts in `directives.yml`).
- A text pointing at another planet's fifth dungeon would leave the graft dead in the bags for many hours.
- Implants exist whenever a mounted world brings an `implants` table (`implantsAvailable()`), and Kore brings three
  rows, so the sockets and the overlay work without Hesper.
- The Archive still pays its four implants to a party that learned the skill on Kore; nothing is lost on Hesper.
- The Lantern says it, so it is no surprise: `...I can show you how to wear it.` Then, as on Hesper,
  `Implant: Mycelial Net.`

## 10. Co-op and MAW, system by system

| System | Co-op (host's world, one party a player) | MAW |
| --- | --- | --- |
| Directives | Complete once for the world. Experience to every player (`EventRuntime.cpp:3927`). Kill hooks and timers run on the host | Experience scaled by MAW's event rule, as Hesper's |
| The Lantern | Follows the host's party (on-load has no acting player, CO-111, CO-136). Guests hear and read its lines only if the host's game relays them; they open no topic. As on Hesper today | A solo run adds it too: `AddFollowerNpc` has no solo check (not played) |
| Cradles | `cradles.md` section 8 | The same section |
| Handcars | Each player rides alone (a click's move within the map moves the clicker). The box needs M-1 for a guest | No change |
| Web travel | A travel vote, as Town Portal (`MULTIPLAYER_LISTEN_SERVER_ARCHITECTURE.md`, "Co-op rules") | No change |
| Fleet Foot | A party buff: granted at the cast to those in reach, then each player's own | MM9's numbers in every ruleset |
| Held hour | One clock for everyone | Section 5 |
| Relics and grafts | In the boss's corpse, first to take it. A graft's kill credit counts party kills only | `maw_artifact: 3.6`; evolve at 750 kills with factor 3 in Kore's `balance.yml` |
| Seeds | Quest items in the world's pouch | Quest items in the quest pouch |
| Breaking, ambushes, water | The map's state is the host's: a thing one player breaks is broken for all, an ambush opens once, a drained pool is drained for all. Every deck trigger asks `partyNear` (K-30), so the one co-op fix (CO-111) makes ambushes, sweeps and the Regard fire for any player's party; until then they see only the host. Turn-based mode is off in co-op | No change: occupants are sized as any monster of the map |
| Free rest on the decks | The hook runs on the host: the cost is 0 for every player (a rest's food is the host's ground, CO-135) | No change; the hook is the one MM7's Harmondale uses under every ruleset |
| The way home | A travel vote, as any move to another map that shows text (`MULTIPLAYER_LISTEN_SERVER_ARCHITECTURE.md`, "Map travel"). The box needs M-1 for a guest | No change |

## 11. Ids and ranges of the world package

World id `kore`; every new map, model, texture, sound and decoration file is named `kr_*`. Chosen next to the
ranges in use (`assets_dev/worlds/{mm9,xeen,hesper}/world.yml`, MAW's `ruleset.yml`); Kore's `build_world.py` must
refuse a collision, as Hesper's does.

| Domain | Kore | In use beside it |
| --- | --- | --- |
| maps | 9301-9399 | Xeen 9101-9199, Hesper 9201-9299 |
| continents | 9 | Engine 1-5, Xeen 6-7, Hesper 8 |
| qbits | 121000-121999 | Xeen 110000-119999, Hesper 120000-120999 |
| monsters | 12000-12999 | MM9 9000-9999, Hesper 10000-10999, Xeen 11000-11999 |
| items | 13000-13999 | MM9 10000-10999, Hesper 11000-11999, Xeen 12000-12999 |
| objects | 24000-24999 | MM9 20000-20999, Xeen 22000-22999, Hesper 23000-23999 |
| decorations | 5001-5999 | MM9 2001-2999, Hesper 3001-3999, Xeen 4001-4999 |
| sounds | 64000-65535 | MM9 50000-59999, Hesper 60000-61999, Xeen 62000-63999. Monster sound columns are 16-bit, so this is the last block under 65,536; Hesper's table has 174 rows |
| placed_monster_names | 601-699 | Xeen 401-499, Hesper 501-599 |
| autonotes | 6001-6999 | Xeen 4001-4999, Hesper 5001-5999 |
| awards | 601-699 | Xeen 401-499, Hesper 501-599 |
| npcs | 6101-6199 | Xeen 4001-5999, Hesper 6001-6099 |
| npc_topics | 51000-51999 | Xeen 40000-49999, Hesper 50000-50999 |
| transitions | 6101-6199 | Xeen 5001-5999, Hesper 6001-6099 |
| player bits | 13001-13099 | Xeen 11xxx, Hesper 12001-12099 (not a `world.yml` domain; kept by convention). 13001-13070 fruit eaten, 13081-13085 type fruit, 13091-13099 for lane W's daily marks (honey taps) |
| hook event ids | 64201-64299 | Hesper 64101-64147 |

Maps: `kr_rind.blv` 9301 (the arrival map, indoors and open to the sky, K-11), `kr_firstleaf.odm` 9302,
`kr_lastleaf.odm` 9303; dungeons 9310 + number
(`kr_d01.blv` 9311 to `kr_d14.blv` 9324, with 9317 and 9321 reserved for the K-5 pair). QBits inside the range are
listed at the top of `directives.yml`.

Package notes:

- `dependencies`: `engine`, `mm6`, `mm7`, `mm8`, as Hesper, and nothing else. **Bodies from other worlds
  (second-pass ruling 7):** Kore must play with MM9 and Xeen not mounted. A body reskinned from one of them is a new
  model file in Kore's own package (`assets_source/worlds/kore/models/kr_*.glb`, installed with
  `tools/install_model.py --world kore`), built from the other world's source; a monster row's `borrow`, and every
  sound, icon and effect a row names, may point only at the engine, MM6, MM7, MM8 or Kore itself. Lane C checks
  every row.
- Monster ids stay below 32,768 (lane C: `game/tables/MonsterShields.cpp`); 12000-12999 does. Objects 24001 up
  are lane C's missiles, inside 24000-24999.
- `fleetFoot: true`. `openAirMaps: [kr_rind.blv]` (lane W). No `new_game_continents` contribution (no new-game
  card), as Hesper.
- `completion`: QBit 121060 (Turn the Year), its own certificate, as Hesper's.
- Table contributions: Hesper's list, plus `web_of_worlds`, `implants`, `item_sets`.
