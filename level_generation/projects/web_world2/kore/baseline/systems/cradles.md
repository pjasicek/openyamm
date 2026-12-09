# Cradles: final rules, words and states (lane S, 2026-12-04, rulings K-15 to K-30)

A Cradle is a round planting bed with a watering arm. The party gives it a seed, a tree grows, and the tree bears
fruit that raises a character's attribute for good. This file fixes the rules, every text the player reads, and what
the engine needs. The ruling it follows is K-8.

The mock-up: `cradle_ui.html` is the game's canvas with thirteen states (one self-contained file; `#eat-bare`
opens a state at full size). `viewer.html` is the page around it, published with the stills of `captures/` at
https://claude.ai/artifact/ErKzNnLLbzeWtP2Ewz8CjM (private to the user until shared). Both are built by
`mockup_src/build_cradle_ui.py`; `mockup_src/capture.sh` takes the stills with headless Chrome.

Verified against the code on 2026-12-04. Every "the engine can" names its source; everything else is listed in
`ENGINE_WORK.md` with a size.

## 1. The rules in six lines

1. **Seeds** drop from Kore's creatures. There are seven kinds, one per attribute.
2. **A Cradle stands beside every monorail halt,** with no exception: seven on Firstleaf, seven on Lastleaf,
   fourteen in all (lane W's halts, `world/outdoor.yml`).
3. **Click an empty Cradle** and pick a seed. A Cradle grows one tree, once, for good.
4. **One day later the tree is ripe** and holds **four fruit**.
5. **Click the ripe tree** and pick who eats. Each fruit gives that character **+5** to the tree's attribute, for good.
   A character can eat at most **ten fruit of one kind** (+50).
6. **The tree stays.** Fruit never spoils, in any number of days, on any map, through any save.

A second, rarer bed uses the same clicks: a **type bed** at the door of each "first of its kind" dungeon takes only
that boss's **type seed**. Its tree feeds **every character once** (section 5).

## 2. Numbers and where they come from

| Number | Value | Rule used |
| --- | --- | --- |
| Cradles | 14 (7 + 7) | One per monorail halt, every halt (second-pass ruling 1; lane W's seven halts a deck). The concept had 21 scattered beds; the deciders' flag asked for fewer beds bearing more |
| Fruit per tree | 4 | One for each member of an MM6 or MM7 party. An MM8 party of five shares four |
| Gain per fruit | +5 to one base attribute | A Hesper cask gives +4 (`hesper_common.lua`, `Hesper.drinkCask`), an MM barrel +2 (`assets_dev/engine/events/Global.lua`) |
| Fruit in a full orchard | 56, so +280 attribute points | Hesper's 88 casks give +352 a visit, and they refill under Standard (H-93). The concept had 33 fruit, +165 |
| Cap per character | 10 fruit of one kind, +50 | The size of a black potion: Pure Might is +50 once per character (`assets_dev/engine/data_tables/potion_effects.yml`, row 270) |
| Ripening | 24 game hours | About one dungeon visit with one rest. At the game's rate (30 game seconds a second) it is 48 minutes of play, or three rests |
| Type trees | 3 on the main line, 5 with the Aviary and the Byre | One per holotype (K-5: no total depends on D07 or D11) |
| Type fruit | Each character once: +15 skill points or +15 to one resistance | Hesper's Font of the Hive Mind gives +40 skill points and five years of age; its Furnace +20 fire resistance at half the drinker's life (`Hesper.FONTS`) |
| Seeds in the world | 28 stat seeds: 4 of each of the 7 kinds. 14 are planted, 14 are spare | Twice the beds, so every planting is a choice among kinds. Section 2.1 says where each one is |
| Type seeds in the world | 3 (5 with the K-5 pair), one for each type bed, none spare | One per holotype |

Trips. The concept needed 21 beds times two walks. Now a bed stands at each halt, and every dungeon on the main line
has a halt at its door except the Sun Rail. Plant before going in; with a 24-hour wait the tree is ripe, or nearly,
when the party comes out. Beds away from the current dungeon are one handcar ride apart (`progression.md`, "Travel").

### 2.1 Every seed in the world

There are exactly four seeds of each kind: two at fixed places and two from the field. Lane C makes its drop tables
add up to the last column and nothing more (second-pass ruling 2).

| Kind | Terrace canister | First Planting (given) | The Drift's canisters | Close the Banks: Firstleaf (given) | Close the Banks: Lastleaf (given) | Field | Total |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Ironwood nut (Might) | 1 | | | 1 | | 2 | 4 |
| Quickpod (Speed) | 1 | | | | 1 | 2 | 4 |
| Skyseed (Intellect) | | 1 | 1 | | | 2 | 4 |
| Stonefruit pit (Endurance) | | 1 | | | 1 | 2 | 4 |
| Pearl seed (Personality) | | | 1 | 1 | | 2 | 4 |
| Clover seed (Luck) | | | 1 | 1 | | 2 | 4 |
| Aim-grain (Accuracy) | | | 1 | | 1 | 2 | 4 |
| **All kinds** | **2** | **2** | **4** | **3** | **3** | **14** | **28** |

- **Fixed, 14:** two in the canister beside the first Cradle, two given by First Planting, one in each of four loot
  canisters in the Drift on the Rind, three given by each Close the Banks Directive.
- **The Drift's canisters (revision 2).** The Drift is a room of the arrival map now, with eight loot canisters,
  two of them cased in ice that the party must break (lane W). Exactly one of the two cased canisters holds one
  of the four seeds; the other three seeds are in plain canisters. Breaking ice then pays a seed once, and with
  28 seeds for 14 beds a party that leaves the ice alone loses nothing it needs. The six canisters that steam are
  lane C's ambush and hold no seed.
- **Field, 14: two of each kind, no more.** A party kill of a family that carries the kind may leave one. The first
  of each kind comes from the first such kill, so "the creatures grown here drop seeds" is learned at once; the
  second comes by lane C's chance (2 to 5 % by tier) and for certain by the 25th such kill (`combat/monsters.yml`,
  `seed_drops`), so a party that has cleared both decks once holds all 28.
  Each kind's count is a saved global, so a map refill gives no third.
- **Bosses and single banks give no stat seed.** Lane C's first proposal (about 40 on bosses, 22 on banks) is cut
  to this table: a boss already pays a relic or a graft, and for five of them a type seed.
- **Spare, 14.** A full orchard uses half the seeds. No kind can be planted more than four times (16 fruit); one
  character can use ten of a kind. Spare seeds are worth nothing and do nothing.
- **Kinds by family** are lane C's (`combat/monsters.yml`, `seed`). Every kind has a family on the Rind or
  Firstleaf, so all seven can be met before the Season Lock (lane C moved pollinators to Clover for this).

## 3. What the player sees, state by state

The bed's lamp gives the state at a distance; the hover text gives it up close; a click always answers in words.

| State | In the world | Lamp | Hover text (decoration hint) | A click |
| --- | --- | --- | --- | --- |
| Empty | Dark soil, the arm folded | White | `Cradle (empty)` | With a seed: the planting box (3.1). Without: what a Cradle is and where seeds come from (3.2) |
| Planted (first 6 hours) | A sapling, the arm watering it | Cyan, pulsing | `Cradle: growing` | Status line: `Ironwood sapling. Ripe in 23 hours.` |
| Growing (6 to 24 hours) | A young tree in leaf, the arm at rest | Cyan, pulsing | `Cradle: growing` | Status line: `Ironwood tree. Ripe in 9 hours.` |
| Ripe | The tree with four glowing fruit in the seed's colour | Gold | `Ironwood tree: ripe` | The eating box (3.3) |
| Harvested | The grown tree, no fruit | Green | `A tree of yours` | Status line: `Ironwood tree. It has given its fruit. It stays.` |

Time left is always in words (K-2): days above 48 hours, hours down to one hour, then minutes, rounded up.

### 3.1 The planting box (an empty Cradle, the party carries a seed)

The game's choice box (`evt.AskChoiceWithAnswerSteps`, `game/events/EventRuntime.cpp:9221`). The text is on the
reading sheet; each seed kind carried is one button in the right-hand panel.

> A Cradle. Plant a seed and a tree grows here for good. In 1 day it bears 4 fruit. Each fruit raises one attribute
> of one character by 5, permanently. Which seed?

Buttons (only the kinds the party carries, the most numerous first):

| Button | Seed | Attribute | Fruit colour |
| --- | --- | --- | --- |
| `Ironwood nut: +5 Might` | acorn | Might | red |
| `Skyseed: +5 Intellect` | winged seed | Intellect | blue |
| `Pearl seed: +5 Personality` | pearl | Personality | white |
| `Stonefruit pit: +5 Endurance` | black pit | Endurance | dark purple |
| `Aim-grain: +5 Accuracy` | ear of grain | Accuracy | gold |
| `Quickpod: +5 Speed` | green spiral | Speed | green |
| `Clover seed: +5 Luck` | silver clover | Luck | silver |

- **Five buttons at most.** The panel draws five rows (`game/ui/GameplayDialogueRenderer.cpp:2022`, and its input
  twin `game/gameplay/GameplayOverlayInputController.cpp:4684`). With six or seven kinds in the bags the fifth
  button reads `Other seeds` and shows the rest. `ENGINE_WORK.md` S-3 lifts the limit and removes that button
  (with seven halts a deck the handcar's box needs it too).
- **Why the button is short.** A row is 140 units wide in Lucida, about 19 characters a line
  (`assets_dev/engine/ui/gameplay/dialogue.yml`, `DialogueTopicRow_1`). K-8's example ("Ironwood nut: +5 Might, ripe
  in 2 days") would wrap to three lines. The time and the count are the same for every seed, so the sheet says them
  once and each button says only what differs.
- **Close or Escape** plants nothing (`game/gameplay/GameplayDialogController.cpp:5285`).
- **After a button:** the seed leaves the bags, the sapling stands at once, the box closes and the Lantern says:
  `Planted. One day, then four fruit. The ship has never had volunteers before.`

### 3.2 An empty Cradle and no seed

A plain message on the same sheet, no buttons:

> A Cradle: an empty planting bed. Give it a seed and it grows a tree. In 1 day the tree bears 4 fruit, and each
> fruit raises one attribute of one character by 5, permanently. You carry no seed. The creatures grown on this ship
> drop them.

### 3.3 The eating box (a ripe tree)

> Ironwood tree, ripe: 4 fruit. A fruit gives +5 Might, permanently. Who eats?

Buttons: one per party member, in portrait order.

| Button | When |
| --- | --- |
| `Roderick (0 of 10)` | The member can eat. The count is fruit of this kind already eaten |
| no button | The member has eaten ten of this kind. The sheet adds: `Vetrinus has had all the Ironwood fruit a body can take.` |

After a click the member's portrait plays the effect the engine already shows for a permanent base-attribute
gain, and the same box comes back with the new count:

> Roderick eats. +5 Might. 3 fruit left. Who eats?

When the last fruit goes the box closes and the status line reads `The tree is bare. It stays, and it is yours.`
Close or Escape at any point leaves the remaining fruit on the tree.

- **Who eats is chosen by name, not by the selected portrait.** Hesper's casks feed whoever is selected
  (`evt.GetCurrentPlayerIndex`); a permanent gain on the wrong character is the mistake the box removes. Lua can read
  the member count, each member's class, portrait and skills, and the selected index
  (`game/events/EventRuntime.cpp:6348-6376`, `:8825-8851`), but not a name. `ENGINE_WORK.md` S-1 adds
  `evt.GetPartyMemberName`. Until it exists the buttons read `1 · Knight (0 of 10)`.
- **Five members is the party's maximum** and the panel's five rows, so this box never needs a second page.

### 3.4 Finding a tree later

| Means | What it shows | Engine |
| --- | --- | --- |
| **The Lantern speaks** when a tree ripens while the party is on Kore, and on every return to Kore | `Your tree at the Glasshouse halt is ripe. It is on your map.` / `2 of your trees are ripe. They are on your map.` | Exists: a map timer and the voice queue (`Hesper.say`, `RegisterMapTimerEvent`) |
| **The Lantern's topic "Cradles"** | Every bed on both decks: ripe first, then growing with time left, then how many are empty, then the seeds carried | Exists: a registered topic that sets its text (`Hesper.registerHooks`) |
| **Journal map pins** | A pin on every **ripe** tree of the deck the party stands on, and on no other bed (K-20: one pin glyph, so a Cradle pin always means fruit to eat). The pin's line reads `Ripe: Ironwood, Glasshouse halt (4 fruit)`; the count follows the eating and the pin goes with the last fruit | The pins, their saving and their hover line exist (`game/party/CampaignState.h`, `JournalMapNote`); Lua cannot place one. `ENGINE_WORK.md` S-2 |
| **The lamp and the fruit glow** | Gold lamp, glowing fruit, seen from the halt platform | Decoration models with emissive parts (lane W) |

K-8 asked for map pins "if map pins can do it; otherwise the Lantern lists them". Both are specified, each for what
it does best. The journal map shows only the map the party stands on and has one pin glyph (a second glyph, S-12,
was ruled out in K-20). So the map answers one question, "where is fruit to eat on this deck?", and the Lantern's
list answers the rest: the other deck, what is still growing and for how long, which beds are empty. Planted and
growing trees are not pinned; the Lantern says "I will tell you when it is ripe", and does.

The Lantern's topic, as shown:

> Cradles.
> Ripe: Glasshouse halt (Ironwood, 4 fruit).
> Growing: Tree halt (Skyseed, 9 hours).
> Empty: 4 on Firstleaf, 7 on Lastleaf.
> Bare: 1.
> Seeds you carry: Clover seed, Pearl seed x2.

### 3.5 The title and the picture on each box (S-4, ruled in by K-20)

The choice box's panel shows a title and one picture over the buttons, as a house shows its name and a face. Each
picture is 126 by 146, the size of an NPC portrait, painted for Kore (eleven in all).

| Box | Title | Picture |
| --- | --- | --- |
| Planting, and the message with no seed | `Cradle` | The empty bed with its arm (`kr_box_cradle`) |
| Eating | `{tree} tree` (`Ironwood tree`) | That kind's fruit, one of seven (`kr_box_fruit_<kind>`) |
| A type bed, to plant | `Type bed` | The bed with its brass plate (`kr_box_typebed`) |
| A handcar | The halt's name (`Tree halt`) | The handcar at a platform (`kr_box_handcar`) |
| The way home, at the gate ring or a beacon lamp | `The gate` | The gate ring (`kr_box_gate`) |

The message with no seed is the same box with no buttons, so it carries the same title and picture. A status line
(a growing tree, a bare tree, a ripe type tree) has neither.

## 4. The first five minutes with a Cradle

The party steps off the lift on the Arrival Terrace. The Terrace halt is twenty steps away, in view.

| Step | What happens | Words |
| --- | --- | --- |
| 1 | The party nears the halt. A Cradle and a seed canister stand beside the platform | Lantern: `A Cradle. The ship grows its stock in beds like this. It will grow something for you, if you give it a seed. Try the canister.` |
| 2 | The canister opens (a chest) | Two seeds: an Ironwood nut and a Quickpod. Each item's text says what its fruit does |
| 3 | A click on the Cradle | The planting box, two buttons |
| 4 | A button | The sapling stands, the arm waters it, the lamp turns cyan. Directive **First Planting** completes: 50,000 experience and two more seeds |
| 5 | The Lantern closes the lesson | `Planted. One day, then four fruit. I will tell you when it is ripe. There is a bed like this at every halt.` |
| 6 | The party clicks the sapling (most players do) | `Ironwood sapling. Ripe in 1 day.` |

The player has now seen every verb but eating, and knows where the other thirteen beds are. Eating teaches itself:
the Lantern says the tree is ripe, the tree glows, the box asks who eats.

## 5. Type beds and type seeds

Each holotype (the first of its kind) carries one type seed. A **type bed** stands beside the Cradle at that
dungeon's halt; it is the same bed with a brass name plate.

| Holotype | Dungeon | Type seed | Type bed at | Each character, once |
| --- | --- | --- | --- | --- |
| The Pale Lady | D04 The Glasshouse | Mantis type seed | Glasshouse halt | +15 skill points |
| The Comb Queen | D05 The Apiary | Queen type seed | Apiary halt | +15 Body resistance |
| The Seven-Crowned | D09 The Sunken Terraces | Hydra type seed | Terraces halt | +15 Water resistance |
| The Sunbird (built last, K-5) | D07 The Aviary | Phoenix type seed | Lakeside halt | +15 Fire resistance |
| The First Bull (built last, K-5) | D11 The Byre | Bull type seed | Russetwood halt | +15 Earth resistance |

Clicks on a type bed:

| State | A click says |
| --- | --- |
| Empty, no seed | `A type bed, labelled Mantis candida. It takes one seed only: the type seed of the Pale Lady, who nests in the Glasshouse.` |
| Empty, the seed carried | `A type bed, labelled Mantis candida. Plant the Pale Lady's type seed? In 1 day its tree bears fruit that every one of you may eat once: +15 skill points.` Buttons: `Plant it` / `Not now` |
| Growing | `Mantis type tree. Ripe in 14 hours.` |
| Ripe | No box: every member who has not eaten here eats at once. Status line: `The Mantis type tree feeds each of you once: +15 skill points.` |
| Every member has eaten | `Mantis type tree. All of you have eaten here.` |

- A type tree never runs out: it remembers who has eaten, not how many fruit are left. A character who joins later
  (an MM8 hire, a co-op guest) can still eat.
- Nobody is asked who eats: the fruit is free, once each, and good for everyone, so a box would only add clicks
  (and with five members and an "all of us" button it would not fit the panel's five rows).
- The two beds of D07 and D11 are placed with their halts and say `A type bed. Its plate is blank.` until those
  dungeons exist.
- Lane W places the five type beds beside the Cradles of those five halts (within three cells of the halt, as the
  Cradles) and trims its other seven Cradle sites.
- The concept's "fruit feeds the whole party" is kept in effect and changed in mechanism, which is what makes it
  correct in co-op (section 8).

## 6. What was removed, and why

- **A seed eaten raw (+10 until rest).** Removed (the deciders' flag). A seed is never used from the bags, so nobody
  can waste one on a portrait. A seed's only use is a Cradle.
- **Fruit as an item.** Never (K-8). Nothing to carry, sell, duplicate or lose.
- **Two rules for two decks** (two days and one fruit on Firstleaf, four days and two fruit on Lastleaf). One rule
  everywhere.
- **Raw waits of two to five days.** One day.

## 7. State, saving and leaving

| What | Where it lives | Why |
| --- | --- | --- |
| Bed N planted | QBit 121100 + N (N = 1 to 14) | Directives and the star chart count QBits |
| Bed N's kind, ripe minute, fruit left | Saved named globals `kr_cradle_<N>_kind`, `_ripe`, `_left` (`evt.SetGlobalVar`, `EventRuntime.cpp:6221`) | A map refill resets map variables and sprite swaps (H-93); named globals are in the save |
| Type bed T planted, ripe minute | QBit 121120 + T, global `kr_typebed_<T>_ripe` | The same |
| Fruit a character has eaten of kind K | Player bits 13001 + (K - 1) x 10 to 13010 + (K - 1) x 10, one bit per fruit | Per character, saved, and they travel with the character in co-op (`MULTIPLAYER_OPEN_ITEMS.md` CO-50). Hesper uses 12001-12099, Xeen 11xxx |
| A character has eaten type fruit T | Player bit 13080 + T | The same |
| The bed's look | Set from the above on every map load and by a ten-minute map timer (`evt.SetSprite`) | So a refill, a reload or a ripening while away always shows the truth |

- **Save and load:** nothing is lost; the look is rebuilt from the saved values when the map loads.
- **Leaving Kore:** the calendar keeps running (K-2), so trees ripen while the party trains at home. On return the
  Lantern says how many are ripe.
- **Map refill** (672 days, as Hesper): monsters and seeds come back, trees and eaten fruit do not. A spent Cradle
  stays spent, so the orchard is 56 fruit a world, whatever the refill does. Field seeds are capped by kind in saved
  globals (section 2.1), so a refill gives no seed either.
- **The sprite names are literals.** The engine loads a decoration model only when its name is the literal third
  argument of a `SetSprite(` call in the map's script or the world's `events/common/*.lua`
  (`game/maps/DecorationModelManifest.cpp:168-218`). `kore_common.lua` therefore has one literal call per row
  (15 rows: empty, sapling, young, seven ripe, bare, and four for type beds), not a table of names.

## 8. Co-op and MAW

| Case | What happens | Source |
| --- | --- | --- |
| Co-op: who owns a tree | The world (the host's save). Any player may plant or eat; the four fruit are shared, first to click | "Quest bits ... and event variables are the world's" (`MULTIPLAYER_LISTEN_SERVER_ARCHITECTURE.md`, "Scripts, quests and dialogue") |
| Co-op: whose seed | Seeds are worth nothing and are not gear, so they are quest items and lie in the world's quest pouch, which every player's click can use | The same section; `ItemRules::questItem` |
| Co-op: who eats | A member of the clicking player's own party. Each player's box lists that player's members | "Current and all in an event both mean the acting player's character" |
| Co-op: type fruit | Each character once, by its own player bit: a player's click feeds that player's members, and every player clicks for their own. This resolves the flag "type fruit reaches only the acting player" | Player bits are the character's |
| Co-op: a character visits several hosts | The ten-per-kind cap and the type bits travel with the character, so no world gives it an eleventh fruit | CO-50 |
| Co-op: a guest today | **Cannot answer the box.** A Standard event choice box is not sent to a guest's game (`MULTIPLAYER_EVENT_SWEEP.md` H3, CO-113; only MM9 pages travel, `game/coop/CoopSession.cpp:3148`). Until `ENGINE_WORK.md` M-1 the host plants and only the host's party eats | Xeen's mirrors and genies have the same gap |
| MAW: the gain | Unchanged. `AddValue(BaseMight, 5)` passes no rule hook; MAW's attributes count every 5 points (`game/rules/maw/MawCombatFormulas.cpp:122`), so each fruit is one full step there | The MAW pass of this lane |
| MAW: used-barrel memory | Does not apply (it tracks interactive decorations with a decor variable); Cradle state is in globals anyway | `MawMonsterRules.cpp:1720` |
| MAW: a solo run | One character eats all four fruit of a tree and meets the cap after ten fruit of a kind, so a solo orchard wants at least six kinds (56 fruit, ten of a kind). Seeds lie in the quest pouch | `evt.RulesetInfo().soloRun` |
| MAW: dungeon reset, outdoor refill | Never touches a Cradle | Section 7 |

## 9. What the map lanes build

- A decoration at each halt with a click event that calls `Kore.cradle(<1-14>, <event id>, continueStep)`, and at
  five halts a second one calling `Kore.typeBed(<1-5>, <event id>, continueStep)`. The event handler takes
  `continueStep`, as Xeen's mirrors do (`assets_dev/worlds/xeen/events/common/xeen_common.lua:605`).
- The seed canister at the Terrace halt (a chest with the two seeds).
- Bed ids, in lane W's order (`world/outdoor.yml`, each deck's sites `c1` to `c7`; cells of the 180 grid, K-33):

  | Id | Deck | Halt | Lane W's site and cell | Type bed here |
  | --- | --- | --- | --- | --- |
  | 1 | Firstleaf | Terrace halt | c1 (33, 85) | |
  | 2 | Firstleaf | Glasshouse halt | c2 (48, 47) | 1: Mantis (the Pale Lady, D04) |
  | 3 | Firstleaf | Tree halt | c3 (88.5, 87) | |
  | 4 | Firstleaf | Apiary halt | c4 (124.5, 49) | 2: Queen (the Comb Queen, D05) |
  | 5 | Firstleaf | Lock halt | c5 (146, 89.5) | |
  | 6 | Firstleaf | Lakeside halt | c6 (131.5, 111) | 4: Phoenix (the Sunbird, D07; K-5) |
  | 7 | Firstleaf | Parterre halt | c7 (65, 120.5) | |
  | 8 | Lastleaf | Lock halt | c1 (32.5, 94.5) | |
  | 9 | Lastleaf | Terraces halt | c2 (55.5, 61) | 3: Hydra (the Seven-Crowned, D09) |
  | 10 | Lastleaf | Combine halt | c3 (88.5, 80) | |
  | 11 | Lastleaf | Granary halt | c4 (122, 49) | |
  | 12 | Lastleaf | Midden halt | c5 (136, 73) | |
  | 13 | Lastleaf | Russetwood halt | c6 (81.5, 123) | 5: Bull (the First Bull, D11; K-5) |
  | 14 | Lastleaf | Yard halt | c7 (134, 118) | |

  Lane W's sites c8 and c9 on Firstleaf and c8 to c12 on Lastleaf are not used.
- Models (props lane): the bed with its arm (folded, watering), a sapling, a young tree, a grown tree, a fruit
  cluster tinted seven ways, the type bed's plate and a pale type tree. Lamp colours as section 3.

## 10. Every text in one place

All of these go through `tr()` with named placeholders (AGENTS.md, Localization). Production wave 0 (lane W): the
type beds' and the handcar's texts joined this table in generic form (the build reads it into `kore_data.lua`); the
time words are one key each; `{label}` is the type seed's first word, `{boss}` and `{dungeon}` its holotype and
dungeon.

| Key | Text |
| --- | --- |
| hint_empty | `Cradle (empty)` |
| hint_growing | `Cradle: growing` |
| hint_ripe | `{tree} tree: ripe` |
| hint_bare | `A tree of yours` |
| box_plant | `A Cradle. Plant a seed and a tree grows here for good. In 1 day it bears 4 fruit. Each fruit raises one attribute of one character by 5, permanently. Which seed?` |
| button_seed | `{seed}: +5 {attribute}` |
| button_more | `Other seeds` |
| box_no_seed | `A Cradle: an empty planting bed. Give it a seed and it grows a tree. In 1 day the tree bears 4 fruit, and each fruit raises one attribute of one character by 5, permanently. You carry no seed. The creatures grown on this ship drop them.` |
| status_sapling | `{tree} sapling. Ripe in {time}.` |
| status_growing | `{tree} tree. Ripe in {time}.` |
| box_eat | `{tree} tree, ripe: {count} fruit. A fruit gives +5 {attribute}, permanently. Who eats?` |
| box_eat_again | `{name} eats. +5 {attribute}. {count} fruit left. Who eats?` |
| button_member | `{name} ({eaten} of 10)` |
| line_full | `{name} has had all the {tree} fruit a body can take.` |
| status_last | `The tree is bare. It stays, and it is yours.` |
| status_bare | `{tree} tree. It has given its fruit. It stays.` |
| lantern_first | `A Cradle. The ship grows its stock in beds like this. It will grow something for you, if you give it a seed. Try the canister.` |
| lantern_planted_first | `Planted. One day, then four fruit. I will tell you when it is ripe. There is a bed like this at every halt.` |
| lantern_planted | `Planted. One day, then four fruit. The ship has never had volunteers before.` |
| lantern_ripe_one | `Your tree at {place} is ripe. It is on your map.` |
| lantern_ripe_many | `{count} of your trees are ripe. They are on your map.` |
| pin | `Ripe: {tree}, {place} ({count} fruit)` |
| time_days | `{n} days` |
| time_day | `1 day` |
| time_hours | `{n} hours` |
| time_hour | `1 hour` |
| time_minutes | `{n} minutes` |
| time_minute | `1 minute` |
| typebed_none | `A type bed, labelled {label}. It takes one seed only: the type seed of {boss}, from {dungeon}.` |
| typebed_plant | `A type bed, labelled {label}. Plant {boss}'s type seed? In 1 day its tree bears fruit that every one of you may eat once: {gift}.` |
| button_plant | `Plant it` |
| button_not_now | `Not now` |
| typebed_growing | `{label} type tree. Ripe in {time}.` |
| typebed_fed | `The {label} type tree feeds each of you once: {gift}.` |
| typebed_done | `{label} type tree. All of you have eaten here.` |
| typebed_blank | `A type bed. Its plate is blank.` |
| gift_skill_points | `+{n} skill points` |
| gift_resistance | `+{n} {element} resistance` |
| handcar_box | `A handcar. Which halt?` |
| handcar_alone | `The handcar runs to any halt you have stood on. This is the only one so far.` |
| button_further | `Further halts` |
| status_halt | `{halt}.` |

Tree names are the seed's first word: Ironwood, Skyseed, Pearl, Stonefruit, Aim-grain, Quickpod, Clover.
