# Lane KL: Kreegan loot (Hesper-only random drops)

Owner: a Claude agent of the Hesper program, orchestrated by the main session. The user (2026-11-26): "do we have some
new items from the kreegan world? these items should only drop there. the kreegan shotgun should be one of them i
think", then "or blaster shotgun rather"; then, for the weapons: "blaster shotgun, blaster cannon, blaster cannon = its
attack has the "carnage" but like energy damage (so impact sprite anim + bigger projectile i guess, bigger than 0
recovery)".

No heavy jobs in this lane (no builds, game runs or Blender). Everything is staged in `lanes/KL/staged/`; nothing in
`world/` or the root is touched.

## v2 (2026-11-26, the user's review; staged, data only)

The user: "Items: OK, just make them 20% more powerful, cannon recovery = 50, shotgun = 35, make also dagger, axe,
mace, bow. basically all the items on average 20% more powerful than the strongest ones from mm6-mm8." v1 was installed
by V-Q at 14:43 (data and the BlastBlaster build); v2 is a patch against that state.

- **Patch:** `lanes/KL/staged/v2/world_v2.patch` (world/source/items.yml only; `git apply --check` clean against the
  installed world; a scratch mirror ran build_world.py clean, 22 tables, 884 rows). New icons:
  `lanes/KL/staged/v2/icons_x2/` (four; copy to art/ui/install/icons_x2/). `lanes/KL/staged/items.yml` is the full v2
  items.yml. **No build:** every change is data (the flags `Recovery35`, `Recovery50`, `Coupler36` are read with any
  number).
- **+20 % over the strongest ordinary (non-artifact) MM6-MM8 row of the class:** Ember Blade 3d5+18 (27 vs 22.5),
  Harrower Warglaive 4d6+20 (34 vs 28), Ion Pike 3d7+20 (32 vs 26.5); Chitin Plate 77 (vs 64), Mail 50 (42), Hide 33
  (27), Carapace Shield 26 (22), Horned Helm, Talon Gauntlets, Clawed Greaves 18 (15), Ashwing Cloak 13 (11). Effects
  x1.2: Energy resistance 18/12/12/12, cloak Fire 18, girdle +30 HP, Ember Signet +12 Fire +6 Energy, Ganglion
  `Coupler36`, set 3 pieces +12 Energy res and 5 pieces +12 AC +24 Fire res, Ichor Draught 300 HP, Vent Draught 240 SP,
  Royal Jelly +12. MAW strength 1.25 (the cap). Values unchanged.
- **Guns:** Blaster Cannon `Recovery50` (its +20 %; 6d8+20 unchanged). Blaster Shotgun `EnergyGun|Recovery35`: 35 is
  the whole volley's recovery (EnergyGun's own-recovery rule replaces the blaster's 30 + ScatterBlaster's 20); side
  effect, its bolts strike shields as Kreegan energy; the bolts stay 3d4+6 (decider).
- **Four new weapons** (same pool, same Hesper-only rule; icons by Codex at the like-item's size, checked on the sheet):
  Hive Sting 11206 (Dagger, like 1624, 2d4+11 avg 16 vs Divine Dagger 13; EnergyBlade; 9/22; value 1300),
  Pit Cleaver 11207 (Axe 2H, like 40, 3d8+20 avg 33.5 vs Minotaur Herdsman Axe 28; 6/16; 2700),
  Crucible Maul 11208 (Mace 1H, like 75, 2d6+17 avg 24 vs Trollish Maul 20; EnergyBlade; 9/22; 1300),
  Spinebow 11209 (Bow, like 1648, 6d2+16 avg 25 vs Stellar Bow 21; 9/22; 1300). MAW bases from their like-items' dice.
- **Pool:** 23 items, weights 196 at level 5 and 511 at level 6: on Hesper about 1 in 15 level-5 and 1 in 5 level-6
  random items (6.6 %, 19.5 %); a run about 100. Scenarios unchanged (kl_loot_hesper now expects about 14).
- **Decider (re-run: four weapons pass an MM artifact by 8-14 %):** apply as the user said, with two caps. (1) The
  shotgun keeps 3d4+6 bolts: recovery 35 is already +43 %, and dice too would make about 1.7x, roughly 2.5x the rifle
  at point-blank. (2) MAW strength 1.25 (cap), not 1.38. The artifact overshoot is 2.5-3 damage a hit, noise against
  KB's 210-280 hits, 1,950-3,050 HP and phys 45-65. High (shotgun cap medium-high).
- **Proposed DECISIONS row (v2):** | H-? | 2026-11-26 | Kreegan loot +20 % (the user; decider) | +20 % over MM6-MM8's
  best ordinary row on every item (Ember Blade 3d5+18, Harrower Warglaive 4d6+20, Ion Pike 3d7+20; new Hive Sting
  2d4+11, Pit Cleaver 3d8+20, Crucible Maul 2d6+17, Spinebow 6d2+16; armour, resistances, set, Coupler36, draughts
  300/240 x1.2); four weapons 8-14 % past an artifact, accepted; cannon Recovery50 and shotgun EnergyGun|Recovery35 are
  their +20 % (shotgun bolts stay 3d4+6); MAW strength 1.25 | KL, KB, V-Q |
- Review page regenerated (`lanes/KL/make_review.py`): v2 numbers, the +20 % basis stated, the four weapons, install
  steps for v2.

## State (2026-11-26, v1)

Done and staged; the decider's ruling is in (section "Decider"). Sections 3-5 below show the **final** numbers (the
decider's changes applied). Review page: `output/hesper_hive/review/kreegan_loot/index.html` (written by
`lanes/KL/make_review.py` from the staged items.yml).

Staged (`lanes/KL/staged/`):
- `world.patch`: build_world.py (`damage`, `bonus`, `random`, `set`, `maw` item fields; random_items.txt,
  item_sets.txt and source/maw_item_bases.yml outputs; name-keyed tables skip the id checks), world.yml (the
  random_items and item_sets contributions), items.yml (the `sets` block and the 19 rows), objects.yml (23010, the
  cannon's orb), monster_projectiles.yml (`HHCannonOrb`, `party: 11202`). Checked with `git apply --check`; a scratch
  mirror of the repo ran build_world.py clean (22 tables, 876 rows).
- `items.yml`: the full staged world/source/items.yml.
- `build.py.patch`: installs source/maw_item_bases.yml as rulesets/maw/worlds/hesper/item_bases.yml in the root's
  private engine package (as balance.yml).
- `engine_blast_blaster.patch`: the `BlastBlaster` flag (GameMechanics.cpp/.h, GameplayActionController.cpp,
  MawCombatRules.cpp, a unit test in tests/InventoryEquipRegressionTests.cpp); `-fsyntax-only` clean on all four TUs
  with build/compile_commands.json; applies to the working tree. Not built.
- `icons_x2/hh_kl_*.png`: 19 icons (Codex, `art/tools/hh_kreegan_loot_art.py`; raw attempts in art/ui/raw, prompts in
  art/ui/state.json; Royal Jelly is v3). Contact sheet `art/ui/finished/kreegan_loot_sheet.png`.
- `tests/`: `kl_loot_hesper.yml` (240 Pit Lords on hh_d01: at least 2 Kreegan items; expected about 12),
  `kl_loot_mm7.yml` (150 Red Dragons on 7out01: at least 100 items, none of Hesper's), both generated by
  `make_kl_loot_scenarios.py`; `kl_blaster_cannon.yml` (needs the engine patch). Not run.

Install: apply world.patch and build.py.patch; copy icons_x2/* to art/ui/install/icons_x2/; build_world.py, build.py;
apply the engine patch and build build-hesper (openyamm, unit tests) for the cannon's burst (without it the cannon
fires a plain orb); run the three scenarios on the Hesper root and `--test-case='*BlastBlaster*'`. Requests: lane KB
(MAW bases of the 19, the guns' especially), D08's builder (one placed Blaster Cannon in the armoury).

## 1. How random loot is made, and how an item drops only on Hesper (found)

- Every random item (monster drop `30%80D10+L6`, a chest's random slot, `evt.GiveItem` with a level, a map's random
  treasure) goes through `ItemGenerator::generateRandomInventoryItem` (game/items/ItemGenerator.cpp) with the map's
  world (`request.worldId` = `MapStatsEntry::worldId`: CorpseLootRuntime, ChestRuntime, TreasureRuntime, EventRuntime).
- Base items are weighted by treasure level 1-6 from `random_items.txt`; a world adds weights for its own ids with a
  `random_items` table contribution (GameDataLoader.cpp ~4865; MM9 and Xeen do it; devdocs/LOOT_POOL.md "World
  random-treasure weights"). Without it a world's items never roll.
- `World:<id>` in an item's content flags (ItemTable.cpp ~731, `ItemDefinition::availableInWorld`) is checked by the
  random-loot filter and by shops: such an item rolls only on that world's maps, never in MM6-MM8, MM9 or Xeen, whatever
  the "MM9 loot in MM6-MM8" setting.
- Hesper's `dependencies: engine, mm6, mm7, mm8` make its pools `hesper` + `engine` (`ItemTable::lootPoolsForWorld`),
  so Hesper's maps roll the merged MM6-MM8 base plus Hesper's own weighted items, never MM9's or Xeen's equipment.
- **So no engine change is needed for "only drops on Hesper"**: rows with `World:hesper`, no `NoRandom`, and weights in a
  Hesper `random_items` contribution. MM9's and Xeen's loot is exactly this.
- MAW: the same base pick (shared generator); MAW then rolls rarity, item power and enchantments only for items with a
  MAW base (`rulesets/maw/worlds/<world>/item_bases.yml`, as MM9 and Xeen have; MawItemRules::rollEnchantments returns
  early without one). Hesper needs its own `item_bases.yml` (build.py writes it into the root's private engine package
  beside `rulesets/maw/worlds/hesper/balance.yml`, DECISIONS H-43).

## 2. The Blaster Shotgun 2201 today

- Engine row 2201 (`assets_dev/engine/data_tables/items.txt:2204`, package `engine`, flag `ScatterBlaster`): **it
  drops nowhere**. No `random_items` row (all weights 0, devdocs/maw/ITEMS_DATA.md), no chest, scene, shop, Lua or
  Xeen/MAW reference (grep of assets_dev, the worlds' scenes, scripts and MAW; the scene hits for 2201 are face, sprite
  and vertex ids). Only the console and `tests/InventoryEquipRegressionTests.cpp:911` touch it. MAW has no row for it
  (its blasters 866/867/1666/1667 are fixed "artifact" rows), so under MAW it keeps table damage.
- Options:
  - (A) Flag engine 2201 `World:hesper` and weight it: edits an engine table for a world (the flat-base rule says
    never), and a world's `random_items` rows must lie in its own id range, so it cannot even be weighted from Hesper.
  - (B) **A Hesper twin 11201 "Blaster Shotgun"** (`like: 2201`: same art, sprite, ScatterBlaster volley), `World:hesper`,
    weighted in Hesper's pool. 2201 stays as it is: a save holding one keeps it, the test keeps its item, mods and other
    worlds may still place it. Cost: two rows of the same name (console search shows both). **Chosen.**
  - (C) An engine "per-world weights for engine items" overlay: an engine change for one item, rejected.

## 3. The proposed set (19 items)

Ids: 11010-11019 consumables, 11200-11219 Kreegan arms, 11300-11329 Kreegan armour and jewellery (items.yml's range
note; 11400+ stay implants). Every row `World:hesper`, never `NoRandom`/`NoShop` (Hesper has no shops). Stats against
MM6-MM8's best of the same class (`assets_dev/engine/data_tables/items.txt` rows; artifacts and relics for the ceiling).
Weights are random_items levels 5 / 6 (levels 1-4: 0). Hesper's monsters drop L5 (map 1's Drudges, Troopers,
Pyre-Gogs) and L6 (everything above, bosses), its chests 5 and 6.

Pool share: the engine's random pool weighs 2752 at L5 and 2106 at L6 (non-artifact, non-NoRandom rows). The set's
weights total 163 at L5 and 429 at L6, so on Hesper **about 1 random item in 18 at L5 (5.6 %) and 1 in 6 at L6
(16.9 %) is Kreegan**: a dungeon (about 35 random items) yields some 5-6, a full Hesper run (about 500 L6 items) about
85, each common piece several times, the two guns 6-7 times together (plus D08's placed cannon). Nothing changes
anywhere else.

### Guns (Blaster skill; the user's two, first on the page)

| Id | Item | Like | Stats | Role | L5/L6 |
| --- | --- | --- | --- | --- | --- |
| 11201 | Blaster Shotgun | 2201 | 3d4+6 per bolt, 7 bolts over 60 degrees (Ice Blast's arc), recovery 30+20; classic blaster bolts | close spread | 4 / 20 |
| 11202 | Blaster Cannon | 1667 (raygun2 art) | 6d8+20 (26-68, avg 47) to **every monster within 512** of the impact (Fireball's radius, as a Carnage arrow), never misses; recovery 60; Kreegan energy (Standard shields x1.0) | area burst | 0 / 14 |

Against the Blaster Rifle 867/1667 (5d5+12, avg 27, recovery 30, one target): with a GM Blaster 20 (+20 a shot) the
rifle does (27+20)/30 = 1.57 a tick on one monster; the cannon (47+20)/60 = 1.12 on one, 2.2 on two, 4.5 on four
(Speed shortens the rifle's recovery far more than the cannon's, so the cannon pays from about 2-3 monsters); the shotgun at point-blank lands 3-4 of 7 bolts on one big
target (2.0-2.7) and up to 7 on a close pack, falling off with range. Rifle: single target at range; shotgun: a close
cone; cannon: a pack at range.

The cannon's look and blast use existing data paths plus one opt-in engine flag (section 4): its missile is a Hesper
object `HHCannonOrb` 23010 copied from the engine's Fireball orb 1050 (a bigger, slower, particle-drawn ember orb with
a trail, speed 4000 against the bolt's 6000), with Fireball's explosion object 1051 (sprite animation and burst) as its
impact, mapped to item 11202 in Hesper's `monster_projectiles.yml` `party:` block (loaded for every mounted world, so
it looks the same when the party carries it to MM6-MM8). The ember-orange burst is Kreegan energy's colour (H-3: ember
orange glow). Its recovery is `EnergyGun|Recovery60` (existing: an energy gun's own base recovery, GameMechanics.cpp
~1895).

### Melee (Sword, Spear)

| Id | Item | Like | Stats | MM6-MM8 best | L5/L6 |
| --- | --- | --- | --- | --- | --- |
| 11203 | Ember Blade | 15 Archangel Broadsword | Sword 1H 3d5+15 (avg 24), `EnergyBlade` | 15 Archangel Broadsword 3d4+15 (22.5); Terminus 502 3d4+17 (24.5, artifact) | 9 / 22 |
| 11204 | Harrower Warglaive | 10 Headsman's Reaver | Sword 2H 4d6+16 (avg 30), physical | 10 Headsman's Reaver 4d5+16 (28); Finality 525 4d5+19 (31, relic) | 6 / 16 |
| 11205 | Ion Pike | 840 Mighty Halberd | Spear 1-or-2H 3d7+19 (avg 31), `EnergyBlade` | 50 Labyrinth Grapple 3d6+16 (26.5); Charele 1311 3d9+18 (33, artifact) | 9 / 22 |

`EnergyBlade` (existing): the blow is Kreegan energy, so Standard-grade shields (map 2's Lancers, Nobles, Overseers:
shields.yml) take it at 1.0 instead of physical 0.5, and a shielded monster's exposed body takes x1.5. Against
unshielded monsters it is an ordinary blade. No new skill (the dormant Energy Blades skill stays unlearnable).

### Armour

| Id | Item | Like | Stats | MM6-MM8 best | L5/L6 |
| --- | --- | --- | --- | --- | --- |
| 11300 | Chitin Plate | 880 Noble Plate Armor | Plate 18+52 = AC 70, +15 Energy resistance | 98 Dragoning Plate 64; Zeus 2042 74 (relic) | 14 / 35 |
| 11301 | Chitin Mail | 877 Golden Chain Mail | Chain 6+42 = AC 48, +10 Energy resistance | 877 Golden Chain Mail 42 | 11 / 28 |
| 11302 | Hellhound Hide | 88 Alvarian Leather | Leather 3+30 = AC 33, +10 Energy resistance | 88 Alvarian Leather 27 | 11 / 28 |
| 11303 | Carapace Shield | 885 Phynaxian Shield | Shield 4+21 = AC 25, +10 Energy resistance | 103 Dragon Hunter's Shield 22; Glory Shield 1321 27 (relic) | 11 / 28 |
| 11304 | Horned Helm | 113 Dragon Helm | AC 1+15 = 16 | 1695 Angelic Helm 15; Taledon's 1323 17 (relic) | 11 / 28 |
| 11305 | Sinew Girdle | 120 Steel Belt | +25 hit points | belts carry no AC (120 Steel Belt) | 8 / 20 |
| 11306 | Ashwing Cloak | 126 Vampire Cloak | AC 1+11 = 12, +15 Fire resistance | 911 Glorious Cloak 11 | 9 / 22 |
| 11307 | Talon Gauntlets | 131 Crusader's Gauntlets | AC 1+15 = 16 | 1716 Ultimate Gauntlets 15 | 9 / 22 |
| 11308 | Clawed Greaves | 136 Dragonning Boots | AC 1+15 = 16 | 921 Paladin Boots 15 | 9 / 22 |

All take the usual random enchantments on top (they are ordinary enchantable bases). Energy resistance (existing
`energy_resistance` item effect, GameMechanics.cpp ~3765) is the one stat only Hesper gear gives: it resists the
Kreegan's `Ener` attacks (Lancers', Nobles', Overseers', drones' bolts), which nothing in MM6-MM8 resists.

### Jewellery

| Id | Item | Like | Stats | L5/L6 |
| --- | --- | --- | --- | --- |
| 11320 | Ember Signet | 146 Focal Ring | +10 Fire resistance, +5 Energy resistance (six rings: at most +30) | 10 / 24 |
| 11321 | Ganglion Amulet | 151 Locus Amulet | `Coupler30`: 30 % of an ordinary weapon's hit on a raised shield strikes it as Kreegan energy (existing flag, GameMechanics.cpp ~2931) | 6 / 14 |

### Consumables

| Id | Item | Like | Effect | L5/L6 |
| --- | --- | --- | --- | --- |
| 11010 | Ichor Draught | 253 Divine Cure | restores 250 HP (fixed: a world's potions get no potion power, potion_settings.txt is base-only; Divine Cure about 150 at L6) and cures poison and disease | 14 / 30 |
| 11011 | Vent Draught | 254 Divine Power | restores 200 SP (fixed; Divine Power about 150 at L6) | 10 / 24 |
| 11012 | Royal Jelly | 264 Pure Luck | once per character, +10 to all six resistances permanently (Pure potions: +50 to one stat) | 2 / 10 |

Large permanent gains stay with the bosses (Crucible Embers, H-12) and the casks (H-36).

Values (decider): 1.5x the class's best ordinary row (Ember Blade 1800, Warglaive 3000, Pike 2400, Plate 5700, Mail
3150, Hide 1950, Shield 1500, Helm/Gauntlets/Greaves 1600, Cloak 1650, Girdle 700, Signet 3750, Amulet 2600, draughts
1100, Royal Jelly 3000); the guns 0 like MM7's blasters.

### Set and D08 (decider: yes)

- Set "Kreegan Chitin" (existing `item_sets` contribution; set bonuses parse the item_effects columns by position,
  so `energy_resistance`, column 28, works): Chitin Plate/Mail/Hide, Carapace Shield, Horned Helm, Sinew Girdle,
  Ashwing Cloak, Talon Gauntlets, Clawed Greaves; 3 pieces +10 Energy resistance, 5 pieces +10 AC and +20 Fire
  resistance (cloak and girdle count, so a two-hander without a shield reaches 5).
- A guaranteed Blaster Cannon in D08's armoury (the concept's "racks in the Hellforge"): a request to D08's builder.

## 4. Engine change (staged, not built): `BlastBlaster`

Only the cannon needs code. A Blaster item flagged `BlastBlaster` makes its shot a Carnage-style blast with its own
(Irresistible, the blaster's energy) damage type: `GameMechanics::applyExplosiveArrows` also sets `explosiveArrow` for a
Blaster attack when the flag is worn (the bow keeps turning Fire; the blaster does not), and the action controller's
impact choice gives a flagged blaster shot Fireball's explosion when no world missile names one. Everything else is the
Carnage arrow's existing path: `explosionRadius` = Fireball's 512, `blastMinimumDamage/Maximum` = the shot's range,
never misses. Unflagged blasters and bows are unchanged. Patch and tests: `lanes/KL/staged/engine_blast_blaster.patch`.
MAW's Carnage quarter (MawCombatRules.cpp, `explosiveArrow ? 0.25`) is limited to bows in the patch (decider), so the
cannon's MAW base sizes it whole.

## 5. MAW

`World:hesper` holds under MAW (same filter). MAW gives rarity, item power and enchantments only to items with a base:
staged `lanes/KL/staged/maw_item_bases.yml` mirrors each like-item's MAW base (rung 6) with strength 1.15 (Xeen's
gemsmith gear uses 1.1-1.15, the cap is 1.25). The guns: the shotgun as one die a bolt `[6, 1, 0, 0, 0, 1]`, the cannon
`[6, 4, 0, 0, 0, 1]`; both need lane KB's MAW tool before install (MAW's blasters are otherwise fixed artifact rows).

## Decider

One fresh read-only decider (2026-11-26), converged (every change above is in the staged data):
1. Shotgun option B, same name, classic blaster (not EnergyGun). High.
2. Cannon roles clear; recovery 80 -> 60 (the rifle's recovery shrinks with Speed far more); the ember Fireball look is
   fine as data (H-3); a bigger blaster bolt would be nicer if cheap (it is not: world sprite frames load only for the
   active world, so a scaled bolt would vanish in MM6-MM8; left as later polish). Medium.
3. Ember Blade 3d5+15 and Warglaive 4d6+16 (below Terminus and Finality), renamed "Harrower Warglaive"; helm,
   gauntlets, greaves 16 and cloak 12 (none equal to a relic); plate/mail/hide/shield and energy resistance as
   proposed. High.
4. Share right; one weighted pool, no per-family code; guns 4/20 and 0/14 (the first weights gave about 3 a run);
   Royal Jelly 2/10. High.
5. Set yes, with cloak and girdle; D08 cannon yes. 6. Values 1.5x, guns 0. High.
7. Risks taken: MAW quarter limited to bows; Ember Draught renamed Vent Draught. Noted, not acted on: Energy
   resistance is not on the stats sheet (item text only); `techWeaponDamagePercent` ignores its rates argument
   (harmless while the tech skills stay unlearnable); blast tests for energy-immune monsters and party safety at
   point-blank belong to the building lane's runs.

**Proposed DECISIONS row:** | H-? | 2026-11-26 | Kreegan loot (decider) | 19 `World:hesper` random items (lanes/KL.md)
weighted in Hesper's random_items: about 1 in 18 at treasure level 5, 1 in 6 at level 6. Blaster Shotgun 11201 is a
same-name classic twin of 2201 (engine row untouched), 4/20. Blaster Cannon 11202: 6d8+20 to every monster within 512,
`EnergyGun|Recovery60|BlastBlaster` (one opt-in engine flag), ember orb and Fireball burst, 0/14, one placed in D08.
Melee and small armour slots below artifacts (Ember Blade 3d5+15, Harrower Warglaive 4d6+16, helm/gauntlets/greaves
16, cloak 12); Kreegan Chitin set of nine (3: +10 Energy res, 5: +10 AC +20 Fire res); values 1.5x the class best,
guns 0; MAW bases in rulesets/maw/worlds/hesper/item_bases.yml, MAW's Carnage quarter for bows only | KL, KB, D08 |
