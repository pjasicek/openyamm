# Spells

Summary:

- Three schools only Kreegans have, 11 spells each: **Hellfire** (attack), **Brood** (defence and healing) and
  **Void** (movement and control). Each is one skill, one page of the spell book and 11 books.
- 26 spells are an existing mechanic renamed with new numbers; seven need a little more. Spell ids are 201 to 233.
- Rank follows the place in the book: spells 1 to 4 Basic, 5 to 7 Expert, 8 to 10 Master, 11 Grandmaster.
- Three damage types: claws are Physical, Hellfire is Fire, and two Hellfire spells are Dark.
- Every Kreegan can heal (Basic), fly and gate home (Expert). Raising the dead, the shroud and the beacon are Master.
- The Keeper of Whispers sells the books: Basic at once, Expert from Act 2, Master and Grandmaster from Act 3.

Ranks are written B, E, M, G. "Per point" means per point of the school's skill. Numbers follow
[BALANCE.md](BALANCE.md), "Final numbers".

## How Kreegan magic works for the player

- There are three magic skills: Hellfire, Brood and Void. The Flamekeeper, the Broodwarden and the Voidseer teach
  them. A Kreegan has no other magic, and no other race can learn these.
- A spell is learned from a book. The character must have the school's skill at the book's rank. The book is used
  up, so each character needs a copy.
- Casting costs spell points. A higher rank makes the same spell stronger or longer; the tables give the numbers.
- Caps (README.md): Spawn Basic, Warrior and Warlord Expert, Herald Master, Hierarch Grandmaster.
- The fighter path therefore gets spells 1 to 7 of each school. They are built to be worth its few spell points:
  a claw enchant, a ranged attack, a cheap heal, armour, flight, the way home.

What the engine does today:

- A school is a range of spell ids tied to a skill name: `game/party/SpellSchool.cpp` (`resolveMagicSkillName`).
- There are two rank gates. Learning from a book goes by the spell's place in an 11-spell school, counted from the
  school's first id (`requiredMasteryForSpell` in `game/items/InventoryItemUseRuntime.cpp`). Casting goes by the
  `RequiredMastery` column of `assets_dev/engine/data_tables/spells.txt`. Both are set to the same rank here.
- Data, per row of `spells.txt`: name, text, cost and recovery per rank, damage base and dice, damage percent and
  projectile count per rank, required rank, damage type (the `Res` column), sound and effect.
- Code, per spell id in `game/party/PartySpellSystem.cpp`: what the spell does (`resolveBackendSpellRule`), how
  long a buff lasts and how strong it is, the heal formulas, the indoor and outdoor rules. Control effects on
  monsters are matched by spell **name** (`tryApplySharedSpellEffect`, `game/gameplay/GameplayActorService.cpp`).
- So damage numbers are free to set; buff length and strength are quoted unchanged from the base spell.

## Names and ids

No Kreegan spell shares its name with an existing spell, a school or a graft kind (README.md). All 33 names were
checked against the name and short-name columns of `spells.txt`. The ones a reader might look for under another
name:

| Name | What it is | The name it could not have |
|---|---|---|
| Hell Bolt, Fire Orb, Meteor Rain, Cremate | The four spells devils cast | Fire Bolt, Fireball, Meteor Shower, Incinerate: Fire spells 2, 6, 9, 11 |
| Furnace | The indoor fire storm | Inferno is Fire spell 10; Hellfire is the school |
| Chitin | The armour spell | Carapace is a graft kind |
| Hot Blood | The haste spell | Frenzy is a graft power (GRAFTS.md) |
| Soar | The flight spell | Flight is spell 124, the Dragon's |

The code needs the rule too: of two rows with one name the later wins a lookup by name (`loadFromRows` in
`game/tables/SpellTable.cpp`), monsters name their spells in `monster_data.txt`, and a character's quick spell is
saved by name (`quickSpellName`, `game/party/Party.h`).

Ids, as IMPLEMENTATION.md reserves them: Hellfire 201–211, Brood 212–222, Void 223–233. Nothing found limits a
spell id:

- `SpellId` is a 32-bit enum (`game/party/SpellIds.h`). Known spells are a set of 32-bit ids, saved as such
  (`Party.h`, `game/maps/SaveGame.cpp`). Co-op sends 32 bits (`game/coop/ReplicaWorldCalls.cpp`).
- A book takes any number after its `S`. Spell book pages carry their own first id
  (`game/ui/SpellbookUiLayout.cpp`). No table, MAW's patch included, has a row above 132.
- Two places count schools in blocks of 11 from spell 1: MM6 guild stock (`generateGuildSpellbookStock`,
  `game/gameplay/HouseServiceRuntime.cpp`) and the shop ledger (`game/ui/HouseShopLedger.cpp`). See Books.

## Hellfire (attack)

| # | Spell | Rank | SP | What it does | Built from |
|---|---|---|---|---|---|
| 1 | Burning Claws | B | 1 | One Kreegan's claws do extra Fire damage equal to the caster's skill. 1 hour per point. Whole party at G | Hammerhands (73); **New work (S)**: the bonus as Fire |
| 2 | Hell Bolt | B | 2 | One enemy: 1–3 Fire per point | Fire Bolt (2) |
| 3 | Black Flame | B | 4 | One enemy: 1–4 Dark per point | Fire Bolt (2) mechanic, Dark type |
| 4 | Cinders | B | 6 | A fan of three cinders at every rank, each 2 + 1 Fire per point. Rank shortens the recovery | Sparks (15), fewer pieces |
| 5 | Hot Blood | E | 5 | The party recovers faster after every action. 1 hour + 1 minute per point (3 at M, 4 at G) | Haste (5) |
| 6 | Fire Orb | E | 8 | A blast: 1–6 Fire per point to everything in it | Fireball (6) |
| 7 | Fire Trap | E | 10 | A trap on the ground that bursts when an enemy comes near: 1–6 Fire per point (1–8 M, 1–10 G). 5 / 7 / 9 traps at once | Fire Spike (7) |
| 8 | Black Sun | M | 15 | A blast: 12 + 1–8 Dark per point to everything in it | Fireball (6) mechanic, Dark type |
| 9 | Meteor Rain | M | 20 | Outdoors only. 16 meteors (20 at G), each 8 + 1 Fire per point | Meteor Shower (9) |
| 10 | Furnace | M | 25 | Indoors only. Every enemy in view: 12 + 2 Fire per point | Inferno (10) |
| 11 | Cremate | G | 30 | One enemy: 15 + 1–15 Fire per point | Incinerate (11) |

- Hell Bolt, Fire Orb, Meteor Rain and Cremate are the spells MM6 devils cast (`monster_data.txt`, rows 499 to 504
  and 646). They keep the Fire rows' place in the book, cost, rank and damage.
- Hell Bolt and Black Flame are the fighter's only ranged attacks: a Kreegan has no bow.
- The Dark spells have "Black" in the name. A spell has one damage type: the engine has no mixed one (the Dark
  Elf's type word `DarkFire` is unknown to `parseCombatDamageType`, `game/gameplay/GameMechanics.cpp`).
- Burning Claws is Fire so that claws can hurt creatures immune to Physical. Hammerhands today adds plain melee
  damage (`applyCharacterBuffBonuses` in `game/party/Party.cpp`); the spell can ship that way first.
- Fire Trap is made for the defence battles. Meteor Rain and Furnace follow `isSpellOutdoorOnly` and
  `isSpellIndoorOnly` in `PartySpellSystem.cpp`.

**Cinders is not a copy of Sparks.** The rule: at its best range no Basic or Expert spell does more than about
twice Cremate's damage per spell point, which is 5.3 at skill 18 (159 for 30). Sparks throws 3 / 5 / 7 / 9 pieces
by rank for 4 spell points, and at point-blank range every piece hits the same enemy: nine pieces would do 180
damage, 45 per spell point, and more per cast than Cremate. Cinders throws three at every rank and costs 6: 60
damage, 10 per spell point, 1.9 to 1, and under half of Cremate per cast.

The others at skill 18, per spell point: Black Flame 11 (2.1 to 1), Fire Trap 9.9 (1.9), Fire Orb 7.9 a target
(1.5), Hell Bolt 18 (3.4). Two numbers differ from the draft BALANCE.md read: Cinders (was 3 / 5 / 7 / 9 pieces for
4 spell points) and Black Flame (was 3 spell points). Hell Bolt is Fire Bolt's row and stays: 3.4 to 1 is accepted
for the cheap single-target bolt.

## Brood (defence and healing)

| # | Spell | Rank | SP | What it does | Built from |
|---|---|---|---|---|---|
| 1 | Mend | B | 2 | Heals one Kreegan 5 + 3 per point (5 at E, 7 at M, 9 at G). Wakes the unconscious | Heal (68), own numbers |
| 2 | Purge | B | 3 | Cures one Kreegan. B: weak, asleep, afraid. E: also poisoned, cursed. M: also diseased, paralysed, insane. G: also turned to stone | **New work (S)**: one case over the existing cures (67, 23, 57, 72, 49, 74, 61, 64, 40) |
| 3 | Chitin | B | 4 | Party armour class + 5 + 1 per point, for an hour or more | Stone Skin (38) |
| 4 | Ward | B | 4 | Party resistance to Fire, Air, Water, Earth, Mind and Body: + 1 per point (2 at E, 3 at M, 4 at G). 1 hour per point | The six resistance spells (3, 14, 25, 36, 58, 69); **New work (S)**: one cast for all six |
| 5 | Regrow | E | 5 | One Kreegan regains 5 hit points every 5 minutes (15 at M, 50 at G). 1 hour per point | Regeneration (71) |
| 6 | Deflect | E | 8 | The party takes half damage from arrows and other missiles. 1 hour + 5 minutes per point (15 at M) | Shield (17) |
| 7 | Hatch | E | 10 | A Broodling fights for the party. E: one, 5 minutes per point. M: up to three stronger ones, 15 minutes per point. G: up to five of the strongest | Summon Wisp (82); **New work (S)**: its creatures |
| 8 | Raise | M | 15 | Raises a dead Kreegan with 5 hit points per point, weak | Raise Dead (53) |
| 9 | Spines | M | 20 | An enemy that hits a party member takes the same damage back. 1 hour + 5 minutes per point (15 at G) | Pain Reflection (95) |
| 10 | Immunity | M | 25 | Blocks conditions thrown at the party (poison, disease, paralysis and the like). 1 hour per point | Protection from Magic (75), `blockConditionWithProtectionFromMagic` in `Party.cpp` |
| 11 | Brood Tide | G | 30 | Heals the whole party 15 + 9 per point | Power Cure (77), own numbers |

- Mend at Basic keeps healing possible in the field for both paths. It heals more than Heal because the Warrior
  path has up to twice a Knight's hit points (BALANCE.md). Heal numbers are code today (`standardHealAmount` and the
  Power Cure case in `PartySpellSystem.cpp`), so Mend and Brood Tide get theirs there.
- Purge replaces nine MM6 cures, each one condition per spell today (`applyCharacterRestoreSpell`). It also removes
  the weakness Raise leaves.
- **Broodlings** are the campaign's own monster rows, not the Devil rows: level 15 / 23 / 38 with 67 / 121 / 258
  hit points and hits of 2D4 / 3D6+3 / 4D8+7 by rank. The limit is per caster; at the limit the cast is refused and
  costs nothing (`summonWispLimit`). The creature ids are constants in `PartySpellSystem.cpp` today, but the world
  call takes any monster id (`summonFriendlyMonsterById`). They count against a staged battle's 16 allies
  (BATTLES.md).
- Raise is Master, so only the caster path has it. A party of fighters uses the Brood Pool (README.md).

## Void (movement and control)

| # | Spell | Rank | SP | What it does | Built from |
|---|---|---|---|---|---|
| 1 | Sight | B | 1 | Light in the dark, nearby creatures on the map, soft landings. 30 minutes per point (1 hour at M, 2 at G) | Travelers' Boon (101): Torch Light, Wizard Eye and Feather Fall in one |
| 2 | Dread | B | 2 | One enemy flees for 3 minutes + 1 per point (5 + 1 at E). M: also everything close to it. G: everything in view | Fear (122) |
| 3 | Grasp | B | 3 | One enemy moves at half speed and acts half as often. 3 minutes per point (5 from E). Quarter speed at M, an eighth at G | Slow (35) |
| 4 | Blink | B | 4 | The party darts forward 8 m (10 at E, 12 at M, 15 at G). Walls stop it | **New work (S)**: a cast case on `dashParty` |
| 5 | Unbind | E | 5 | Strips every spell from every creature in view | Dispel Magic (80) |
| 6 | Soar | E | 8 | Outdoors only. The whole party flies for 1 hour per point | Fly (21) |
| 7 | Hive Gate | E | 10 | Opens the gate list: the Hive and every nest and landing the party has opened | Town Portal (31); **New work (S)**: its own list and a way to shut it |
| 8 | Shroud | M | 15 | The party is unseen for 10 minutes per point (1 hour per point at G). The first attack or spell ends it | Invisibility (19) |
| 9 | Hold | M | 20 | One enemy cannot move or act for 3 minutes per point. A named boss or one of the Four is held for only a few seconds (BALANCE.md) | Paralyze (81) |
| 10 | Beacon | M | 25 | Marks a place to return to later. Five marks; a mark lasts 1 week per point | Lloyd's Beacon (33); **New work (S)**: marks by Void rank |
| 11 | Dominate | G | 30 | One living enemy fights for the party for 10 minutes per point. Never a named boss or one of the Four | Enslave (66) |

- Dread, Grasp, Hold and Dominate all get the Mind type in the `Res` column, so one rule holds: control works on
  the living and fails on what is immune to Mind (undead, elementals, constructs).
- **Bosses.** Named bosses and the Four carry the `boss` monster modifier, which already cuts hard control on its
  bearer (`devdocs/MONSTER_MODIFIERS.md`). Refusing Dominate outright is **New work (S)**.
- **Soar.** Fly is a party buff, and `spellWorldAvailabilityFailure` in `PartySpellSystem.cpp` refuses it on every
  indoor map: the Hive and the dungeons are indoor, the regions and towns outdoor.
- **Blink.** The solo talent of the same name already moves the party 15 m with collision (`dashParty` in
  `game/gameplay/GameplayRuntimeInterfaces.h`; 1,600 units in `data_tables/talents.yml`).
- **Hive Gate.** [HUB.md](HUB.md) owns the destinations: the Hive, the nests and the landings, one QBit each. Town
  Portal's destinations are data: groups in `data_tables/town_portal_switch.txt`, each row with a map, an arrival
  point, an icon and the QBit that unlocks it. The spell gets its own group that repeats HUB.md's rows. Engine
  rules it inherits: below Grandmaster the cast fails while enemies are alerted, there is no success roll, and it
  works indoors (`townPortalBlock` and the Town Portal case in `PartySpellSystem.cpp`).
- **The gate is shut.** One quest bit in the campaign's range refuses both Hive Gate and Beacon while it is set.
  The battle helper sets it during the defence of the fourth crystal and the siege (BATTLES.md); the Castle Alamos
  script sets it while the party carries that crystal inside the castle. The engine's own ban is per map and
  permanent (`world.yml` `noTeleportMaps`), which a home and a nest cannot use. Outside the siege, a return home
  in Act 5 lands at the Hive door (HUB.md).
- **Shroud.** The town bell does not ring while it holds (README.md); the bell script can ask with
  `evt.HasPartyBuff("Invisibility")` (`game/events/EventRuntime.cpp`). The engine ends the buff on any spell or
  attack (`castSpell`, and `clearInvisibility` in `GameplayActionController.cpp`) and refuses the cast while
  enemies are alerted: a way past a garrison, never a way out of a fight.
- **Beacon.** `lloydsBeaconMaxSlotsForCharacter` in `game/party/LloydsBeaconRuntime.cpp` reads the Water Magic
  rank, so a Void caster would get one mark: a small fix. A scene can forbid beacons (`allow_lloyds_beacon`).

## What each path can cast

| Class | Top rank | Hellfire | Brood | Void |
|---|---|---|---|---|
| Spawn | B | Burning Claws, Hell Bolt, Black Flame, Cinders | Mend, Purge, Chitin, Ward | Sight, Dread, Grasp, Blink |
| Warrior, Warlord | E | and Hot Blood, Fire Orb, Fire Trap | and Regrow, Deflect, Hatch (one Broodling) | and Unbind, Soar, Hive Gate |
| Herald | M | and Black Sun, Meteor Rain, Furnace | and Raise, Spines, Immunity | and Shroud, Hold, Beacon |
| Hierarch | G | and Cremate | and Brood Tide | and Dominate |

The Warrior line is the fighter path's ceiling: 21 spells, all Basic and Expert.

## Books

| Rank | Price each | Books per school | On sale |
|---|---|---|---|
| Basic | 250 | 4 | From the start |
| Expert | 750 | 3 | From Act 2. Soar and Hive Gate are here |
| Master | 2,000 | 3 | From Act 3 |
| Grandmaster | 5,000 | 1 | From Act 3. Only a Hierarch can learn it, so it waits for the second Molt |

How: fixed stock rows in the campaign's `vendor_stock` table (`game/tables/HouseTable.cpp`), each needing 0, 1 or 2
of the world's objectives done. The objectives are the four act starts (STORY.md); GRAFTS.md uses the same list.

- Prices are BALANCE.md's. One school costs 14,250 for a caster, a fighter's 21 books 9,750, all 33 books 42,750.
- The Keeper of Whispers is the only seller. Books are never loot and no human shop has them.
- 33 items in the campaign's item range, one per spell, made like MM6 books: a row with the type `Book` and `S`
  plus the spell id (MM6 Fire Bolt is item 1903, `S2`, in `data_tables/items.txt`). The MM6 book icons by tier can
  be reused.
- All 33 stock rows go on one page: a shop with such rows shows one page's worth of the earned ones at each restock
  (`deterministicStockItems`, `game/gameplay/HouseServiceRuntime.cpp`). The ledger list view holds them; its school
  tabs and rank line know spells 1 to 99 only (`HouseShopLedger.cpp`): **New work (S)**.
- MM6 guild stock is not used: its formula cannot reach id 201.

Scrolls: none. A scroll is cast at Master with skill 7 whatever the reader's rank (`ScrollSpellSkillLevel` in
`InventoryItemUseRuntime.cpp`), which would hand Master spells to the fighter path.

## What enemies resist

The party deals three damage types: **Physical** (claws), **Fire** (Hellfire) and **Dark** (Black Flame, Black
Sun). A resistance gives up to four chances to halve the damage, each with odds of resistance / (resistance + 30)
(`GameMechanics.cpp`); "immune" takes nothing. Figures are from `data_tables/monster_data.txt`, MM6 rows 475 to 652.

- **Humans.** Peasants, thieves, mages and Baa clergy resist nothing. Guards, soldiers, archers and sorcerers
  have 5 to 30 against Fire (the Magyar up to 50) and 0 to 30 against Dark and Physical. None is immune to any of
  the three. Control works on all of them but Master Monks.
- **Undead.** Skeletons: Fire 0, Physical 0, Dark 20. Ghosts: 10 to 20 to all three. Liches are immune to Dark and
  have Fire 10 to 20. All are immune to Mind. Fire and claws; no Black spell on a lich; no control.
- **Elementals.** Immune to Mind, Dark 50, Physical 10. The fire kind is immune to Fire; the others have Fire 10.
- **Dragons and their kin.** Red Dragon: immune to Fire, Dark 50, Physical 50. Blue Dragon: Fire 30, Dark and
  Physical 70. Gold Dragon: 90 to everything. Flame Drakes, Fire Lizards and Hydras are immune to Fire with Dark
  10 to 30: the Black spells are for them.
- **Odd ones.** Oozes and Diamond Gargoyles are immune to Physical (Fire 0 to 10): the reason Burning Claws is Fire.
  The Terrible Eye is immune to Fire and Dark: claws only. Titans and the guardians of VARN are immune to Mind.

The party's Kreegans are not immune to Fire as monster devils are. They have the race's fire resistance: 20 at
hatching, 30 and 40 after the Molts (CLASSES.md). Ward adds to it.

## Art and sound needed

| Need | Candidate to reuse |
|---|---|
| Three spell book pages: page, tab and 11 icons in two states each, 75 images | The route and file set of the Arcane page, `level_generation/ui/arcane_school_20261207/` (25 files per school) |
| Book items | MM6 book icons by tier (`book1`, `6book2`, `book3`, `book4`, `book5`) |
| Hellfire effects | `fire_bolt`, `fireball`, `meteor`, `incinerate`, `fire_spike`, `inferno`, `dark_fire_bolt` and `dark_fire` for the Black spells, `flame_gout` for Cinders, `haste`, `hammerhands` (`effects/authored/projectile_library.yml`) |
| Brood effects | `heal`, `creature_heal`, `stoneskin`, `party_ward`, `shield`, `pain_reflection`, `party_buff`; `acid` or `poison` bursts tinted for Hatch |
| Void effects | `fear`, `enslave`, `paralyze`, `dispel`, `party_utility`, `mass_distortion`; Arcane shapes (`arcane_burst`, `arcane_cage`, sprite `arcane_rune_circle`) recoloured, because violet belongs to the Arcane school |
| Broodling, three strengths | The Devil Spawn model, smaller, three sizes or tints |
| Hive Gate screen | The Town Portal screen (`ui/gameplay/town_portal.yml`) with a map of Enroth and one icon per destination |
| Sounds | Every reused spell keeps its base spell's sound (the sound column of `spells.txt`). New: Blink, Hatch, Hive Gate, by the route in `level_generation/sounds/arcane_school_20261207/` |

## New engine work

The E numbers are IMPLEMENTATION.md's.

| Item | Size | Where | Why |
|---|---|---|---|
| E7 Three magic skills | M | IMPLEMENTATION.md | Kreegan-only skills with class caps and teachers |
| E8 Spell ids and rows | S | `game/party/SpellIds.h`, `SpellSchool.cpp`, `spells.txt`, `english/spells.txt`, `spell_fx.txt` | 33 rows, ids 201–233 in three ranges of 11 |
| E11 "Casts as" link | M | `PartySpellSystem.cpp` (every switch on spell id), `Party.cpp` (the Regeneration tick tests the buff's spell id), `GameplayActorService.cpp` (name matching), and the systems in section 3 of `devdocs/plans/SPELLBOOK_EXPANSION_STUDY.md` | A row names the spell whose mechanic it uses and keeps its own name, cost, numbers, rank and type. Without it, every reused spell needs its cases copied. Mend's and Brood Tide's heal numbers are part of it |
| E12 Spell book pages | M | `game/ui/SpellbookUiLayout.cpp` (a fixed list of 12 schools), `GameplayUiController.h`, `ui/gameplay/spellbook.yml` | Three more 11-spell pages; a Kreegan's book shows only these three |
| Books | S | The campaign's item table | 33 rows |
| E9 Keeper's ledger | S | `game/ui/HouseShopLedger.cpp` | School tabs and rank line for the new ids. The stock is data: `vendor_stock` rows, `world.yml` objectives |
| E13 Hive Gate list | S | `town_portal_switch.txt`, `game/ui/GameplayUiRuntime.cpp` (`ensureTownPortalDestinationsLoaded`) | The screen picks its group by continent; this spell needs its own group |
| E14 The gate is shut | S | `townPortalBlock` and the two `allowsLloydsBeacon` checks in `PartySpellSystem.cpp` | One quest bit that refuses Hive Gate and Beacon while it is set |
| E15 Blink | S | `PartySpellSystem.cpp` | New cast case on `dashParty` |
| E15 Purge | S | `applyCharacterRestoreSpell` | Several conditions by rank in one spell |
| E15 Ward | S | Party buff case, as Day of Protection's | Six resistances in one cast |
| E15 Burning Claws as Fire | S | `applyCharacterBuffBonuses` in `Party.cpp` | Hammerhands adds untyped melee damage |
| E15 Hatch creatures | S | `PartySpellSystem.cpp` constants, three monster rows in the campaign's range | Creature per spell and rank |
| E15 Beacon marks | S | `LloydsBeaconRuntime.cpp` | Mark count reads Water Magic |
| Dominate on bosses (no E number yet) | S | `game/gameplay/GameplayActorModifiers.cpp`, `game/rules/SpellRules.cpp` | A `boss` monster refuses it; today it is only held for less time |

About five weeks in all. No saved field is added: known spells are saved as ids and skills by name. Monsters need
nothing new: devils keep casting the four Fire rows.

**Cheapest version.** If only one school were built: Hell Bolt, Mend, Chitin, Sight (B); Fire Orb, Soar, Hive Gate
(E); Raise, Meteor Rain, Shroud (M); Cremate (G). It still needs one skill, the "casts as" link, one book page, 11
books and the Hive Gate list. With all three schools, ship the 26 reused spells first, the seven with new work
after.
