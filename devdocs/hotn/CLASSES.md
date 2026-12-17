# Advanced classes (from the Advanced Class pack)

Status (2026-12-08): design. Part of [the HotN project](README.md), phases H4 (engine) and H5 (content).

## What the class pack does (source behaviour)

Read from the Advanced Class pack 6.1 (local copy in `reference/hotn_mods/advanced_class_6.1/`; own Lua in
`Scripts/General/zzzHOTN-Skills.lua`, `zzzHOTN-Summoners.lua`, `zzz_HOTN-Promo.lua`).

### The 25 classes

Class kinds 17-41, three steps each (ids 53-127), appended to the class tables. Promotions reuse an existing line's
promotion quests; on a continent without a trainer the class's skills rank up with level. Hotkeys: B summons, C uses
the class's ability.

| Class | Inspired by | Signature | Promotes as |
|---|---|---|---|
| Barbarian | Stronghold | stronger as health drops; dual-wields two-handed weapons | Knight |
| Battlemage | Stronghold | magic stuns; +50 % Air; B: goblin band | Sorcerer |
| Corsair | Cove | hits several enemies at once | Knight |
| Navigator | Cove | +50 % Water; splash; B: the crew | Sorcerer |
| Elementalist | Conflux | Mana Shield; +25 % elements; B: elemental guardian | Sorcerer |
| Beastmaster | Fortress | B: beasts; Grandmaster Identify Monster and Disarm | Archer → Ranger → Dark Elf |
| Trogmaster | Dungeon | melee; B: troglodyte slaves | Knight |
| Demonologist | Inferno | +50 % Fire; B: demons | Sorcerer |
| Diplomat | Harmondale | +100 % Mind; B: mercenaries | Cleric |
| Shaman | MM10, Heroes 5 | unarmed or elemental; +50 % Earth; Rage skill | Druid → Dragon |
| Voodoo Sorcerer | Heroes 6/7 | B: spirits; curses | Sorcerer |
| Mercenary | MM9/MM10 | fatal blow (x3 under 30 % HP); C: net | Knight |
| Runepriest | Deepflame dwarves | rune magic doubles damage | Cleric |
| Jarl | Northlands | hammer in the off hand; double rune damage; C: push | Knight |
| Freemage | MM10 | fatal blow; +25 % elements; C: time stop | Sorcerer |
| Trickster | Cove assassins | fatal blow; C: teleport behind the target | Archer → Thief → Vampire |
| Vindicator | Holy Empire | dual-wields two-handed swords; war cries | Cleric |
| Bone Guard | Heresh | dual-wields two-handed axes; undead | Knight |
| Demoniac | Inferno | an inner demon intervenes in combat | Knight |
| Witch | Fortress | slows on cast, heals on cast; +100 % Body/Mind/Spirit | Druid → Dragon |
| Alchemist | Tower | enchanted armour; chemical creations; lowest HP | Knight |
| Mystic | Sylvan | may drive foes into rage on hit; +100 % Body/Mind/Spirit | Druid → Dragon |
| Bard | Heroes 4 | may charm on hit; +100 % Mind | Archer → Dark Elf |
| Artificer | Factory | random elemental effect on hit; precision bonus | Archer → Dark Elf |
| Elder | Bulwark | shrinks foes on hit; B: kobold guard (a new monster) | Cleric |

The classes are played with new faces from Maestro's character pack (48 faces with 56-frame portraits and
paperdolls), which we may use (README, "Rights").

### How it is built

- **Abilities (C key)**: one key; the current member acts, else the first living Jarl, Freemage, Trickster, Thief,
  Mercenary or Knight. Movement writes positions each tick with no collision check.
- **Summons (B key)**: B casts spell 82 and a handler swaps it for the class's summon: one pet per owner, 50 % of max
  SP less mastery discounts, 30 s cooldown; the pet is a tier B (10 % tier C) existing monster made friendly
  (`Ally = Group = 9999`), attacks what its owner last hit, teleports back beyond 2,800 units, and is deleted on every
  map change or the owner's death. Pets give their owner kill experience.
- **Dual-wielding two-handed weapons**: while the inventory is open, every sword, axe and mace row is retagged as a
  one-handed dagger.
- **On-hit effects**: one damage handler for school bonuses, rage (up to +200 %), fatal blow, rune (x2 and lightning),
  splash, stun, demon possession, slow, berserk, charm, shrink, random bolts, and two defences (Mana Shield, Arcane
  Armor).
- **New skills** 54-77 through MAW's Skillz extension; one asm patch (`0x419AE2`).

### What it changes for parties without a new class

- Dodging: a 5-25 % chance to avoid a hit completely, at any mastery.
- Free ranks with level: Dodging, Stealing, Unarmed, Identify Monster, racial skills, Regeneration on some continents.
- Thieves lose all SP and elemental magic and gain fatal blow and a stun; Knights gain a charge.
- Minotaurs and Trolls dual-wield.
- Summon Wisp is replaced for every caster (35 % SP, one companion).
- Party damage to any allied monster is 0.
- Automatic promotion for the base classes too, across continents.
- Changed skill caps and starting skills for many base classes; more HP/SP for Paladins.
- Monster drops: bosses lose their bonus item; indoor monsters no longer wake when seen.

### Magic and skills in detail (read 2026-12-10)

- **No new spells.** `Spells2.txt` is byte-identical to MMMerge's, and no spell id, school or spellbook page is added.
- **24 new skills (54-77), none of them spells.** Skillz can only file a skill as weapon, armour, misc or magic, so
  all 24 sit in the magic column, but none opens a spellbook page:
  - 15 are passive on-hit or defence effects inside one damage handler: Rage (54), Fatal Blow (55), Rune Magic (56),
    Vicious Strike (57), Skull Magic (58), Mana Shield (59), Demonic Possession (70), Witch Hex (71), Veil Magic (72),
    Melody Magic (73), Unstable Infusion (74), Optical Sight (75), Curse of Vori (76), Alchemical Magic (68) and
    Arcane Armor (69).
  - 9 are summon skills that the B key casts: Crew Command (60), Warband (61), Dominion (62), Diplomacy (63),
    Demonology (64), Voodoo (65), Beast Mastery (66), Elementalism (67) and Kobold Guard (77).
- **Summons hijack existing spells.** B casts Summon Wisp (82), and the handlers take over casts of Light spells 80,
  81, 84 and 88 as carriers for the Novice to Grandmaster pet tiers (`zzzHOTN-Summoners.lua`). The pet costs 50 % of
  the owner's SP, falling to 35 % at Grandmaster and 25 % at 20 points, with a 30 s cooldown.
- **The C-key abilities are not skills.** Jarl push, Freemage time stop, Trickster blink, Thief sap, Mercenary net and
  Knight charge are hotkey scripts that write positions with no collision check.
- **The first four classes take MAW's class slots.** Vindicator, Bone Guard, Shaman and Elementalist are kinds 17-20,
  the columns where MAW has Seraphim, Death Knight, Shaman and Elementalist (MAW's `Class Skillz.txt`). The pack
  ships no MAW scripts, so in MMMerge it replaces MAW rather than adding to it. It brings 21 genuinely new classes.
- **Why it is built this way.** MM8's executable holds a fixed 99-spell table, nine school pages of 11 spells, and
  spell behaviour in a switch on the spell id. MMExtension and Skillz let a mod add skills and react to damage and
  casts, but adding a spell means patching the executable. MAW met the same wall: its Death Knight and Assassin spells
  are existing spell ids shown under class names. We do not have this limit; Arcane Magic (skill 49, spells 133-143,
  its own page, guilds and teachers) was added end to end in 2026-12.

## What the engine has

From an audit of the engine (2026-12-08):

| Area | Have | Missing |
|---|---|---|
| Classes | Data tables (`class_extra`, `class_multipliers`, `class_skills` columns, starting skills, `character_data`); MAW appends classes 53-64 with `append` and `appendColumns` (`rulesets/maw/ruleset.yml:129-170`); party creation lists any number | `CanonicalClassNames` is a fixed 65-entry array; promotion chains are if-chains (`game/party/SkillData.cpp:51, 522-769`); named mods have no `appendColumns` |
| Skills | Ids 0-49 (44-47 MAW, 48 Implants, 49 Arcane); saved by name; teacher topics | Fixed 50-entry array, fixed skill-sheet groups, guild skill lists in code (`HouseTable.cpp:~640-733`), skill lists repeated in about 35 files |
| Promotion | MAW's automatic promotion from qbits (`rules/maw/MawPromotions.h`, `data/promotions.yml`) | Not in Standard |
| Summons | Native Summon Wisp through `summonFriendlyMonsterById` (`PartySpellSystem.cpp:240-283`), summoner saved, timed expiry, ally kill rewards (`ExperienceRules.h:29-32`) | Class summon (monster by class and mastery, SP share, one pet), model preload beyond wisps (`MapAssetLoader.cpp:256`), following across maps, co-op check |
| Abilities | MAW's Knight Charge key and cooldown (`MawClassRules.h:71-98`), solo talents with saved cooldowns, quick spells, Battle Orders; Arcane Force Wave and Time Stop spells | A per-character ability slot with saved cooldowns outside solo mode; Blink, Net, Sap effects |
| Damage | Named damage pipelines and about 40 virtual hooks in `CombatRules` (`rules/CombatRules.h:339-509`): `applyPartyHitEffects`, `characterEvades`, `absorbCharacterDamage` | Only one ruleset is active: no way to add stages over both Standard and MAW |
| Wielding | `ItemRules::wield` (`ItemRules.cpp:129-143`); MAW's racial dual-wield (`MawItemRules.cpp:2043-2079`) | Per-class rules as data |
| Lua | `MonsterKilled`, `MonsterDamage` (indoors only), party calls (`EventRuntime.cpp:11047-11322`) | `MonsterDamage` outdoors; party-damage, on-hit, key and tick hooks for content |

## Our design

### Package

A content layer `advanced_classes` (`assets_dev/engine/layers/advanced_classes/`, mechanism in [README](README.md)):
class rows, columns and starting skills as table patches, abilities and summons as data, art in the layer. It works
over Standard and MAW: its rules come in as an add-on stage list the active ruleset runs after its own (item C4).

**Build decisions (user, 2026-12-11):**

- **No toggle.** The new classes (Summoner included) are always offered; there is no Rules panel switch for them. A
  player who does not want one does not pick it.
- **The class bars need no mockups.** Rage and Runic Power are drawn where the SP bar is, in its place and shape, in
  their own colour (rage red, Runic Power teal), and glow a little when full.
- **No new portraits in this work.** The classes start with existing faces; Maestro's set comes later (C12).
- **Built alongside the Summoner**, on the same files, coordinated with that session
  ([plan](../plans/ADVANCED_CLASSES_IMPLEMENTATION.md)).

The changes to base classes (Dodging, Thieves, Summon Wisp, auto-promotion of base classes, skill caps) are a separate
switch in the same layer, off by default (README, D6).

### Scope: the Summoner, the Jarl, the Barbarian, the Marksman, then maybe the Witch (user, 2026-12-10 and 2026-12-11)

This replaces the earlier "first wave of 6-8" and the three-class draft. The user's direction: quality over quantity,
with content that is tight, testable, fun and satisfying. Most of the pack's 21 classes are a Knight or a Sorcerer with
one added effect, and porting them would water the roster down. A class earns a place only if it plays differently
from every class we have and brings its own page of spells or abilities, not a passive effect. That page is either a
new school (Summoning, Hexcraft) or a class ability page like the Dark Elf's, Vampire's and Dragon's (`spells.txt`
100-125): one skill, a few abilities, the class's own, no guild sells it. Promotions only raise caps.

- **Summoner: yes.** Nobody plays through a commanded ally today (Summon Wisp and Reanimate are side spells). It
  comes with its own school, Summoning. Being built by another session (`devdocs/plans/SUMMONER_IMPLEMENTATION.md`).
- **Jarl: yes (user, 2026-12-11).** Asked for by players on Discord (2026-12-10). A mace in each hand, knockback on
  every blow, a Runes page fed by Runic Power (a teal bar in place of SP). Design draft: "The Jarl" below.
- **Barbarian: yes (user, 2026-12-11; was no on 2026-12-10).** Asked for on Discord too. The earlier no rested on solo
  play's Arms talents, but party play has no talents, so no party class has rage. No magic: a rage bar in place of SP,
  a two-handed weapon in each hand, and a Fury page in party play. Design draft: "The Barbarian" below.
- **Marksman → Sharpshooter → Deadeye (the pack's Artificer): yes (user, 2026-12-11).** The ultimate archer: a bow or blaster
  only, no melee weapon and no shield, no magic, shoots at melee range in party play too, elemental damage on every
  shot. An exception to the page rule: its identity is its weapon rules, not a page. Design draft: "The Marksman" below.
- **Witch: maybe, after these.** Nobody's job is afflicting monsters (curses are scattered single spells). It
  comes with its own school of hexes.
- **Everything else in the pack: no.** That includes its changes to the base classes (README, D6). Players also asked
  for a Ninja (not in the pack; its Trickster is the closest) and a Gnome race (not in the pack); neither is planned.

Order (proposed): the Summoner, the Jarl, the Barbarian, the Marksman, then the Witch is decided.

**One rule for every class ability (user, 2026-12-11).** Monsters die in a few blows, so anything that builds up on a
monster over time (a bleed, an armour cut, a trap that waits) runs out before it pays. An ability kills more now (a
burst, or several monsters at once), feeds on kills (rage back, a longer buff), or keeps its user alive. Rejected on
this rule: Rend and Sunder for the Barbarian. Also rejected: Leap, because the party moves as one and a member cannot
jump to a target alone.

| | Summoner | Witch (maybe) |
|---|---|---|
| Fantasy | a caster who fights through bound creatures | a hexer who rots a pack from afar |
| School (new skill) | **Summoning** (sketch below): one pet (two at Grandmaster) that scales with the summoner; Recall, Empower, Sacrifice | **Hexcraft** (to design): up to three afflictions stacked on a monster (damage over time, slow, shrink and weaker hits); when a hexed monster dies its hexes jump to the nearest one |
| Other skills | Fire, Air, Water and Earth to Master; staff, dagger; leather ("The Summoner" below) | Body and Mind to Master; staff, dagger; leather |
| Promotion (existing quests) | raises skill caps only, no passives; the Beast and the Fiend are two Summoning spells ("The Summoner" below) | the same: caps only; healing from hex ticks and a hex that jumps to two would be Hexcraft spells |
| The satisfying moment | the pet grows from a wolf into a devil; Sacrifice blows a pack apart | a pack wilting as the hexes jump from corpse to corpse |
| Feedback in the UI | pet frame beside the portraits; pet health on its health bar | hex badges on the monster's health bar (`healthBarBadges`) |
| New engine work | the skill and its page, summon table, pet scaling, pets across maps and in co-op | the skill and its page, a monster affliction state with stacks, transfer on death |
| From the pack | Demonologist, Beastmaster, Voodoo, Warband, Elementalism, Kobold Guard | Witch (hex), Voodoo (curses), Elder (shrink) |

Each school is built the way Arcane was (`devdocs/plans/ARCANE_IMPLEMENTATION.md`): its own skill id, a page, books,
guild stock, teachers, effects, sounds, Standard and MAW numbers, and solo rules.

Open questions:

- **Who else may learn each school.** For example Summoning to Expert for Druids, or Hexcraft for Liches. Or does
  each school stay its class's alone?
- **Overlap with Arcane Mark.** Its Grandmaster jump-on-death is close to the Witch's spread. The Witch's identity is
  stacking afflictions, not a damage amplifier.

**The Summoner is done when:**

- it passes its unit tests and scenarios (see Tests);
- it lands in its band in the simulation (see "How to measure and calibrate");
- it has its own faces from Maestro's set, icons, descriptions and translations;
- the user has played a fixed 20-minute route with it and called it fun.

The Witch is decided after that.

### Abilities

Not needed for the current scope (no C-key class ability); kept as an idea for later classes.

### Summons

A class summon generalises Summon Wisp: a row per class gives the monster family per mastery, the SP share, the pet
limit (1) and the cooldown. Pets follow the party across map transitions and are re-placed beside it on arrival
(Wisp-style despawn becomes an option). Kill experience goes to the summoner
(`MonsterKillReward::byPartyAlly`). Every summoned family has a 3D model already (goblins, pirates, elementals,
beasts, troglodytes, demons, mercenaries, ghosts), apart from Elder's kobold; the summon-model preload becomes
data-driven.

Indoors, Summoner pets plan routes and move with at most the party's radius (37) and height (160). They keep their
full size for combat and display.

### On-hit effects, school bonuses, evasion

Not needed for the current scope (the pack's passives are not ported).

### Promotions

MAW's automatic promotion (`rules/maw/MawPromotions.h`) moves to the base as an opt-in rule. The layer's classes name
the line whose promotion qbits they follow. "A skill with no trainer on this continent ranks up with level" is a layer
option for its own classes only.

### Art

Portraits and paperdolls are 2D UI art in OpenYAMM (`assets_dev/engine/icons_x2`), so they stay images. Maestro's
character pack (48 faces, each a 56-frame portrait set and a paperdoll: body, hands, weapon-arm parts; LOD entries
`zhotn01`-`zhotn48` in the pack's `mmmerge.icons.lod`) may be used directly (README, "Rights"):

- Prefer his HD originals (item 3 of [MAESTRO_REQUEST.md](MAESTRO_REQUEST.md)): downscaled once to the x2 tier,
  no restoration. Without them: extract the 48 sets, map each face to the classes and races it suits, and restore
  them to the x2 tier the way the existing portraits were restored (`assets_dev/engine/icons_x2`, lower-case names, rows in `character_data.txt` after
  Kreegan's 83+).
- Paperdolls go into the doll tables (`doll_types.txt`) with the pack's offsets as the starting point; check every
  item slot on every new doll.
- Still ours to make: class and ability icons, and faces for any class the 48 do not cover.

## The Summoner (design draft, 2026-12-10)

A layer class ([game modes](../GAME_MODES.md)): Standard and MAW, a party and a solo run. Numbers are starting
points for calibration, kept in the layer's data.

### Skills

| Skill | Cap | Note |
|---|---|---|
| Summoning (new school) | Grandmaster | the class's core |
| Fire, Air, Water, Earth | Master | own damage and the travel spells; no Grandmaster, so the summoner alone is weaker than a Sorcerer |
| Arcane, Light, Dark, Spirit, Mind, Body | — | Arcane stays the Sorcerer line's; healing the pet is Summoning's Mend Ally |
| Staff, Dagger | Expert | — |
| Leather | Expert | — |
| Meditation, Learning, Identify Item | as the Sorcerer | — |
| Alchemy | Grandmaster | Summoners and Conjurers can train to Master. Archsummoners can train to Grandmaster even in a party. |

HP and SP as the Sorcerer.

**Promotions grant no passives (user, 2026-12-10).** The Sorcerer line's quests; each promotion only raises skill
caps (Summoning Expert, then Master, then Grandmaster), as promotions do for every class. Everything the class does
comes from Summoning's spells. There is no pact to choose: the two kinds of pet are two spells.

### What the pet scales from

The pet is sized against the active ruleset's own yardstick at the summoner's level L, then by the summoner's skill
and two stats. The skill counts its item bonus: a ring or amulet "of Summoning" (special 75; MAW's 82) adds half the
trained skill in Standard and item power / 4 + 5 in MAW, at most the trained skill, as the other schools' specials do;
the two stats count the gear's stat bonuses. Nothing else of the summoner's gear reaches it (a weapon or armour does
not).

| Factor | MAW | Standard |
|---|---|---|
| Anchor | the expected character of level L (`MawBalanceModel`): pet damage = share × Power(L), pet HP = share × Vitality(L), so difficulty acts on the pet as it acts on the hero | the median monster of level L in Standard's monster table (HP and damage per second) |
| Mastery | the pool's tier (below) and a step on the share: N 0.6, E 0.8, M 1.0, GM 1.2 | the same |
| Level | × 0.36 at 1, 0.32 at 5, 0.3 at 10, 0.22 at 50, 0.10 at 200, 0.05 from 500. Damage × 3, armour × 0.4 | At least level 10 for the anchor. × 0.8 at 1, 1 at 10–30 and 0.65 from 60 |
| Several Summoners | each keeps (1 + (n − 1) × 0.4) / n of its pets' HP and damage (`extra_summoner_share`): two Summoners 0.7 each, three 0.6 | none |
| Skill level | +0.25 % per point | +1 % per point |
| Intellect + Personality | +1% per point through 50, +0.3% through 150, then +1% per 80 points | Same through 150, then add the increase in the combined stat's Standard bonus as a percentage |
| Resistances | + E 20, M 40, GM 60 on each of the pet row's resistances (a MAW point halves less: / 2^(res / 100)) | + E 10, M 20, GM 30 (each halving roll at res / (res + 30)) |

Both bonuses cut an average blow by about 14, 25 and 33 % on a resistance the row lacks; a pet is never made immune (a
resistance stops below 200, and a row immune to a type stays immune). They count where a monster's blow meets the pet
(a monster's missile is resisted by no actor) and show in the pet's inspect panel. A monster's hit roll on a pet uses
the summoner's level in both rulesets (`petArmorRollLevel`): (2 L + 5) / (AC + 2 L + 10).

The combined stat multiplier applies to HP, damage, armour, Ward and Mend. For example, 30 Intellect and
20 Personality give the same ×1.5 as 20 Intellect and 30 Personality. A living pet regenerates 0.8% of its maximum
HP per second times that multiplier, capped at 2% per second. Regeneration uses the game clock.

Pets also reduce monster damage, including missiles, before Ward. Add 15 percentage points per mastery above Novice,
two per Summoning point up to skill 15, and 40 times the combined stat bonus as a fraction. At Grandmaster with 15
skill and 50 combined stats, the result reaches the 90% cap. A positive hit still deals at least one damage before
Ward. Inspecting a pet reveals every section even without Identify Monster.

A pet shares its owner's active combat buffs without another cast or mana reservation. Stone Skin and protection
spells add armour and the matching resistances. Heroism and Hammerhands boost melee pets. Haste speeds up recovery
and only the strongest Haste applies, including Empower Ally and Feeding Frenzy. Shield halves physical missile
damage in Standard and reduces non-physical hits in MAW. Regeneration adds to the pet's innate healing. The same
rules apply to Swarm and champions. The owner's boosted Intellect and Personality already count toward scaling.

Training upgrades a living pet's form and keeps its current HP percentage. Changes to stats and equipment also
update living pets.

**Cost.**

- Standard: a one-time SP cost per summon. The pet stays until it is killed or dismissed, and a summon has a cooldown.
- In MAW each Beast and Fiend immediately reserves 20% of maximum SP for as long as it lives. The solo action bar
  and spell inspection show the percentage. Stripes on the SP meter show the total held by pets and auras.
  Ward, Mend and Empower spend 4, 6 and 15 SP per cast.

**Kill rewards** follow each ruleset's rule for a kill by the party's ally.

### The two pets: two spells

| | Summon Beast (Novice) | Summon Fiend (Expert) |
|---|---|---|
| The pet's job | **the body**: melee, high HP, draws monsters to itself | **the gun**: mostly ranged and burst, low HP, never draws monsters |
| Starting shares | HP 3.2 × Vitality, damage 0.28 × Power. Melee skips the target's armour roll. | HP 0.8 × Vitality, damage 0.8 × Power (MAW 0.45: a gun that never draws a monster made a MAW party faster and safer) |
| Pool by mastery (installed models) | N wolf (`mm8_wolf`) → E bear (`rob_bear`) → M griffin (`mm7_m258`) → GM earth elemental (`mm8_m504`) | E imp (`rob_imp`) → M Pit Fiend (`rob_devil`), Magog King at 15 points (fire in the hand; not built) → GM Archdevil (`rob_archdevil`): the Rise of Baa devil family (MODELS_3D, N1), on the layer's own rows |
| How a pull plays | set the pet to Hold at a corner, pull a group with a spell and run back; the pet holds it while the summoner casts | the pet on Assist; pull and fall back, the pet shooting beside the summoner; Spirit Link and Swap when the group reaches the summoner |

A Novice keeps one Beast. From Expert, a Summoner can keep a Beast and a Fiend together. Each pet in a pair gets
75% of the single pet's HP, attack and armour. Grandmaster or Master with Twin Bond also allows two of one kind.
A repeat cast cannot refresh a living pet. A fallen or dismissed pet starts its kind's cooldown.

### The Summoning school (eleven spells; costs and numbers in calibration)

| # | Mastery | Spell | Effect |
|---|---|---|---|
| 1 | Novice | Summon Beast | Calls the melee pet |
| 2 | Novice | Ward Ally | Shields each pet for 30 seconds for 0.85 × the scaled HP anchor |
| 3 | Novice | Mend Ally | Heals each pet for 1.6 × the scaled HP anchor, half the HP of a lone Beast before talents |
| 4 | Expert | Summon Fiend | Calls the ranged pet alongside the Beast |
| 5 | Expert | Empower Ally | timed: the pets' damage and attack speed |
| 6 | Expert | Swap | the summoner and the pet trade places |
| 7 | Master | Spirit Link | timed: a share of the damage the summoner takes goes to the pet |
| 8 | Master | Bulwark | the pet taunts: hostiles within 768 attack it for a few seconds (a boss: half) |
| 9 | Master | Sacrifice Ally | the pet bursts for a share of its remaining HP as area damage; the summon cooldown resets |
| 10 | Master | Conjure Swarm | three lesser minions for 20 s (beasts or imps, by the last pet called): bait for a pull, or extra damage |
| 11 | Grandmaster | Greater Summoning | a champion for 30 s (the Beast's: an elemental lord; the Fiend's: the Archdevil), once per rest |

MM7's Summon Elemental and MM9's Phantom Fighter (the spellbook study's page-2 list) are ideas for this page. Summon
Wisp (Light) stays as it is; a caster's pets share one cap.

### How the pet behaves (user direction, 2026-12-10)

Today an allied monster follows the party and takes on any hostile near it, which in MAW drags the pet, and with it
the summoner, into a fight with a whole region. Pets get their own rules.

**Orders are global.** One order covers all of the party's pets, whoever summoned them. In co-op, each player orders
their own party's pets. Steering pets member by member, with several Summoners, would be a chore.

| Order | Kind | What the pets do |
|---|---|---|
| **Defend** | mode (the default) | fight threats only (below), each kind from its own spot |
| **Aggressive** | mode (Defend pressed again, or `pet_aggressive`) | go after every hostile fighting the party's side within the yellow alert range, seen or not (below) |
| **Stay** | mode | stop where they are and fight the threats that reach them there; no following until another order |
| **Move To** | Shift + right-click | go to the marked spot, then resume the current mode |
| **Follow** | mode | disengage, follow and never attack, even when hit: the order for running away or walking past a group |
| **Attack** | command | every pet attacks the party's target, threat or not: the deliberate pull. When the target dies or passes the leash, the pets go back to the mode |

**Pulling with a pet.** Shift + right-click on visible ground to send the pets there immediately. A green
ring marks the destination for 1.5 seconds. The spot must have a walkable floor within 5,120 units.
The command costs no SP or recovery and clears an Attack order. Each pet walks until it arrives or a hostile
gets within melee range. Monsters can spot pets in rooms the party cannot see. An intercepted pet fights that
enemy unless it is on Follow. Once free, each pet resumes its usual formation or returns to its original Stay point.
Use Follow (`'`) to have it break off and lead the monsters back, or Recall (`[`) to bring the pets back immediately.

Recall has a shared 15-second cooldown. It places each pet beside its summoner, drops its target and keeps its mode.
A pet on Stay guards its new spot beside the party.

**What counts as a threat.** The alert colours (green, yellow, red) only measure distance, so they decide nothing
here. A hostile is a threat only when all three hold:

1. It is after the party or a pet: it is pursuing or attacking one of them, or it hit one in the last few seconds.
   Monsters that are merely near, idle or unaware are never threats, so in a dungeon full of monsters that have not
   noticed the party, pets do nothing.
2. The party can see it, or it is attacking a pet. Pets do not hunt a chaser around a corner; they wait by the party
   and engage when it comes into view. Attacking a pet means in melee with it, or shooting it along a clear line; a
   monster that only chases a pet out of the party's sight is waited for like any chaser, and one behind a wall is
   never shot through it (2026-12-11).
3. It is within the engage radius of the party: 1,536 units, indoors and outdoors (user, 2026-12-12: "like when they
   are near"; it was 1,024 / 1,536).

**Each kind has its own spot.**

- **The Fiend is artillery.** It keeps a spot about 200 units behind and beside the party at all times, even during
  Attack. It assists the party's latest attack or targeted spell against a visible hostile in range. Otherwise it
  shoots a nearby threat, with a small preference for keeping its existing target. It finishes a shot in progress
  before switching. Follow and explicit Attack orders take priority.
- **The Beast is a bodyguard.** It keeps a spot ahead of the party and to the side: about 350 units out (200 plus 1.5
  times its radius, so a big body stands further) and 40° off the way the party faces, or off the nearest threat, on the side
  away from the Fiend's spot (a second Beast takes the other side). It takes:
  - threats that come within the guard radius of the party (1,536, indoors and outdoors; 512 / 768 before 2026-12-12);
  - monsters in melee with a member or a pet, which it pulls off by taunting.

  It never leaves the guard radius on its own, not even for an archer that is hitting the party: running out
  to it would wake the group behind it (user, 2026-12-10). Only Attack sends it further.
- **Neither stands in the crosshair's line.** An idle pet (one fighting no one, not on Stay) within 12° of the party's
  line of sight, its body's width added, walks out of it to its spot; a spot that would fall in that cone is turned to
  the cone's edge. A pet that blocked the view at 150 units straight ahead filled the screen (user, 2026-12-10).

| Situation | Fiend | Beast |
|---|---|---|
| Monsters near, none has noticed the party | holds its spot | holds its spot |
| A monster chases the party in sight | shoots it once in range | meets it inside the guard radius |
| A monster chases the party out of sight | holds its spot; shoots when it appears | holds its spot; meets it when it comes close |
| Melee on a member | shoots the attacker | pulls it off (taunt) |
| An archer or caster shoots from range | shoots it if in range and sight | stays; Attack sends it |
| The party runs away | keeps its spot beside the party | drops the fight at the leash and comes back |

**Pulling one monster out of a group.** Hit it from the furthest range you can and step back out of its sight (round
a corner). The Fiend stops shooting when the party loses sight of it, and the Beast holds by the party. The monster,
and whatever woke with it, comes to the party, and the Beast meets it there. Or set Stay at the corner first. A hit
wakes the monster's group within the ruleset's alert radius whether it comes from the party or a pet. Pets add no
range to that.

**The leash** is measured from the party (from the stay point in Stay): 2,048 units, indoors and outdoors (1,536 indoors
before 2026-12-12). A pet past it drops its target and returns, so when the party runs, the pets come along by
themselves.

**Aggressive** (user, 2026-12-12: "if the party is yellow ... and some monster is directly attacking the party or has
the party as a target, the pets go there and attack"). The Defend button pressed while lit toggles Defend and Aggressive
(red light and its own glyph; `pet_aggressive` sets it directly); Stay or Follow pressed go back as before. It takes any
hostile within 5,120 units of the party (the yellow alert distance) that has the party as its target or is a threat by
rule 1, seen or not. The reach rule for fliers still holds. The Fiend prefers the party's target. Otherwise both kinds
pick the eligible enemy closest to the party. An explicit Attack order takes priority. The Beast charges without the guard
radius. The Fiend walks until it has a clear shot within its range (1,536), then stands and shoots. Its leash is 5,632. Attack keeps
Defend's 2,048. Idle, the pets keep Defend's spots. Defend stays the default (`pets.yml` `aggressive_engage_radius`,
`aggressive_leash`).

**Other rules.**
- **Aggro.** A pet's blows wake no more monsters than a party blow would.
- **Taunt.** Monsters in a Beast's reach prefer it as a target; a Fiend is never preferred.
- **Maps.** Pets go with the party across maps and are placed beside it.
- **Turns.** In turn-based combat each pet acts after its summoner, by the same rules.
- **Co-op.** The host runs every pet.

#### Monsters and pets (targeting audit, 2026-12-11)

- **Whom a monster fights.** A monster hostile to the party takes the nearest target it can see among the party and
  the pets, indoors and outdoors alike and in turn-based combat. It notices a pet only within the range at which it
  notices the party, or once that pet has hit it. A monster can spot a pet in a room the party has yet to enter.
  Indoors it can follow the pet it was fighting around a corner for up to four seconds after losing sight.
  Striking or shooting the pet still requires a clear line. Seeing the pet alone never reveals its owner.
- **Taunt and Bulwark.** A monster under a Beast's Bulwark attacks that Beast first (up to 768 units away, for the
  spell's time, half of it on a boss), then a Beast whose taunt reaches it (512 units), then the nearest of the rest.
  A Fiend never draws a monster but is fought like anyone when it is the nearest.
- **A pet gone.** A pet that dies, is dismissed, runs out, is recalled or is swapped is dropped at once: the monster
  takes its next target in the same step.
- **Relations.** A pet stands with the party, whatever the factions of its own monster row. Monsters at peace with
  the party (peasants, guards, neutral factions, a world's `relations.yml` allies) never fight a pet, even when their
  faction hates its kind (a town's archers, soldiers and peasants hate Devils), and a pet never starts a fight with
  them: Defend ignores them and Attack on one is refused ("Your pets fight only enemies"). Monsters hostile to the
  party fight the pets; a map's relation rows change nothing for a pet.
- **Towns.** A pet's blow rouses no more than the party's would, and since pets never hit a peaceful monster, they
  never turn a town hostile. The party can still anger one itself.
- **Friendly fire.** The party's blows, missiles and spells pass the pets, except under MAW's friendly-fire
  preference, where they hurt them (the ward first) but never turn them against the party. Friendly summons'
  projectiles pass through every player's party, and their blasts spare all players, even with friendly fire on.
  Enemies still take damage.
- **Kills.** A pet's kill is the party's: its experience (phase 2), the loot on the corpse, quests, bounties,
  statistics and MAW's map progress.

#### Flying and water (user question, 2026-12-11)

"What happens when the party or character is flying, what does the summon do?"

- **Flying pets** (their monster row flies, `monster_data.txt` Fly: the Griffins of the Master Beast and the MM6
  flying demons of the Expert Fiend and the Fiend Swarm; the wolves, the earth elementals, the MM7 Devils of the Master
  and Grandmaster Fiend and both champions walk) follow the party into the air and keep their spots at the party's
  height, never below the floor.
- **Walking pets** keep their spots on the floor under the party (the spot projected down). They fight what comes to
  the ground near that point: a walking melee pet (a Beast) ignores a threat whose feet are more than 128 units
  (`pets.yml` `melee_reach_height`) above its head; Fiends shoot up as usual.
- **Distances are horizontal while the party flies** (leash, guard and engage radii, the "near the party" checks), so
  flying high never breaks the leash by itself. On the ground a pet 384 units above or below the party still stands on
  another floor.
- **Catch-up** (also on foot): a pet beyond the leash for 4 s, or with no way to its spot for 4 s (it stays away from
  its spot and comes no nearer, pacing along it: a cliff, deep water, the party flew over a lake or a wall), reappears
  behind the party where possible (in the air for a flier, on the floor below for a walker). In tight rooms it can
  appear to the side. Catch-up shows the summoning circle silently, costs nothing and has no cooldown. It never
  triggers on Stay or during a fight. Recall is instant and plays its own call.
- **Water walking** counts as flying for walking pets: they wait on the shore and catch up once the party is over
  ground (a walker summoned over water appears then too).
- **Attack** on a target no pet of the party reaches (a flier above walking Beasts) is refused: "Your Beast cannot
  reach it"; flying and ranged pets take it, and a walking Beast among them holds its spot.
- **Swap while flying**: the party moves to the pet's place (landing if the pet is on the ground, flying on in the air
  if it is a flier); the pet takes the party's place: a flier stays in the air, a walker drops to the floor below,
  unhurt (refused over water).
- **Landing**: nothing special; walking pets are already under the party.
- **Indoors**: the same rules; the floor under the party is the BLV floor. (Fly is refused indoors, so there it is a
  party on a ledge or a gallery above its walking pet: another floor, caught up after 4 s without a way up.)
- **Co-op and turn-based**: the host applies the same rules; turn-based movement uses the same spots.

**Controls.** Five commands, one key each: Attack, Defend (pressed again: Aggressive), Stay, Follow, and Recall (free, a 15 s cooldown, every pet
back beside its summoner at once). They sit on one global bar, shown while the party has a pet, which does not move
with the selected member. Solo: the same five under the pet frame. Touch: one Pet button beside Attack and Spell (a
tap attacks, a long press opens a ring with the rest). The HUD mockups are in
`level_generation/ui/summoner_hud_20261210/`; the party HUD takes the pet badges on the portraits (proposal A).

### Solo: the Command path

A fourth talent path ([archetypes](../solo_action/ARCHETYPES_BUILD.md)), offered only to a hero with the Summoning
skill: nine talents like the others, with the Any tree and keystones as today.

| Talent | Effect |
|---|---|
| Pack Leader | pet HP and damage +5 / 10 / 15 % |
| Mark Prey | the summoner's hit marks a monster for 5 s; the pet switches to it and deals +10 / 20 / 30 % |
| Feeding Frenzy | active, on a full bond meter (the pet's hits and the hits it takes fill it; the rage arc's look; it drains out of combat as rage does): pet attack speed +50 % for 6 / 8 / 10 s |
| Bloodied Pact | Sacrifice Ally's cooldown resets when its blast kills |
| Swift Return | summon cooldown −20 / 35 / 50 % |
| Kinship | Spirit Link passes 10 / 15 / 20 % more (points added to its share: 30 % becomes 40 / 45 / 50 %) |
| Iron Hide | Bulwark lasts +1 / 2 / 3 s, and the pet takes 10 / 20 / 30 % less while taunting |
| Twin Bond | two pets of the same kind from Master |
| Last Stand | a killing blow on the summoner kills the pet instead, once every 5 / 4 / 3 minutes |

### The Talents page, for every path

With four paths, the page shows one path at a time:

- **Before the first point:** tabs across the top (Arms, Archery, Arcana, and Command when the hero can take it). One
  path's nine talents are shown below; the player browses freely. The first rank in a path locks it, as today.
- **After the lock:** only the chosen path (on the left, rows tall enough for their texts), the Any tree (on the right)
  and the keystones (above, where they were). No tabs. Forgetting the talents (the training hall's "Forget talents
  (free)") reopens the browsing view.
- The talents have no tiers, so there is no left-to-right progression.
- The page opens on the path that suits the class (Command for the Summoner, Archery for an archer).

### Calibration

As in "How to measure and calibrate" below, with the pet as an extra attacker and target in the solo and party
simulations. Targets:

- summoner and pet together inside the spread of today's classes;
- the pet alone below a same-level hero;
- a Beast summoner and a Fiend summoner within about 10 % of each other.

### Open questions

- **The Beast's Expert tier.** It is picked from the installed models.
- **Summoning for other classes.** None for now.

## The Jarl (design draft, 2026-12-11)

A layer class like the Summoner ([game modes](../GAME_MODES.md)): Standard and MAW, a party and a solo run. Numbers are
starting points for calibration, kept in the layer's data.

**Fantasy:** a northern hammer-lord with a mace in each hand who smashes monsters back and burns runes into his
weapons.

**In the pack** (kind 29: Jarl, Thane, Warlord): a hammer in the off hand, Rune Magic (a passive that doubles damage
and adds lightning), Fire Magic, and a C-key push (a 90° cone of 400 units, 15 s cooldown, positions written with no
collision check). Promotes along the Knight line.

### Skills and traits

| Skill | Cap | Note |
|---|---|---|
| Runes (class ability page) | Master | the class's core; its own, like the Dark Elf's abilities; one ability per mastery |
| Mace | Grandmaster | a mace in each hand |
| Fire | — | dropped (user, 2026-12-11): with Runic Power in place of SP there is nothing to cast it with |
| Armour, other weapons, misc | calibration | a front-line fighter; no shield (the off hand holds a mace) |

- **Two maces.** The off hand takes a mace (`ItemRules::wield`). The mace's stun (Standard) or paralysis (MAW) rolls
  once per swing, not per hand (review 2026-12-11: two rolls would lock a monster; MAW already rolls the main hand
  only).
- **Knockback on every blow (user, 2026-12-11; shaped by the review of 2026-12-11).** Each mace blow shoves the
  monster back a short way, through the shared `pushActor` with a new stagger mode:
  - **The push ends inside the monster's own melee reach** (and so inside the party's): it is a visible shove, never a
    lock. A monster pushed out of its own reach would walk back for ever while the party hits it. Each blow pushes
    `min(push, keep - distance)`, as MAW's Dragon push does (`MawCombatRules.cpp`).
  - **No forced stagger on a blow.** Today `pushActor` forces a hit reaction, which skips never-stagger monsters,
    `modifiers.yml` and MAW's limit of one hit reaction per 3 game minutes; with two maces that would lock every
    monster, bosses included. A blow's push uses the ordinary hit-reaction rules. A critical blow may interrupt a
    wind-up: under MAW through the crowd-control diminishing returns (group 3, about 1 s, refused from a 0.15 share),
    under Standard at most once per monster per 6 s. Bosses (`ignoresCrowdControl`) are never interrupted and pushed
    half as far. Interrupt cooldowns belong to the monster, not the attacker (two Jarls do not chain them).
  - **Collision and drops:** walls stop the push. Indoors the knockback step already refuses ledge drops; outdoors the
    actor's inertia step gets the same guard for living walkers (no push over a drop, into water, lava or the void),
    which also fixes Force Wave and the Dragon's push there.
  - The big push and the stun are Thunderclap's.
- **His maces' speed and pair (phase 7's ruling, 2026-12-12).** MAW's Mace row gives no speed a point (Axe +1 % a
  point from Expert), so the Jarl swung about half the Champion's damage a second; under MAW his maces take the Axe's
  row, then the Sword's (+1 % a point from Expert, +2 % at Grandmaster: the Axe's row left him under the floor late),
  paid once for both hands (`maw_skill_speed`, never MAW's Mace row for anyone else). Under Standard two maces
  dealt both dice whole and outran the Knight by 60-80 %; each mace of a pair now deals 0.65 of its damage rows
  (`standard_pair`), with no recovery change, outside the class bonus cap. Measured against the Knight's best
  Standard builds (spear and shield at level 10, two swords from Sword Master at 30 and 60), the page is then 1.41 /
  1.33 / 1.20 (phase 7's last calls).
- **Promotion:** the Knight line's quests; caps only.

### The Runes page (user, 2026-12-11)

One page in party and solo play: the Arms talents have no knockback, runes or maces, so nothing repeats.

**Runic Power instead of SP (user, 2026-12-11).** A teal bar (0-100) in the SP bar's place, on the same class-resource
mechanism as the Barbarian's rage. It drains slowly out of combat.

- **Gained (World of Warcraft's rage rules, user 2026-12-12):** each mace blow that deals damage (a miss or a hit an
  energy shield takes whole gives nothing), 6 per second of the swing's recovery for the main hand and half that, 3,
  for the off hand, so a fixed 9 a second of swinging whatever the maces' speed; a killing blow gives twice its gain;
  nothing for hits taken (the user, 2026-12-12; 3 plus 1 a per cent of HP, at most 25, before: the Barbarian keeps
  that). At most 20 a second (a guard). Out of combat it holds 4 s, then drains 1.25 a second. (Before: 10 a second of recovery for each
  hand, 15 a kill, 4 a hit taken, a 5-a-second drain; invented numbers the user replaced with WoW's.)
- **Spent:** each ability costs Runic Power, and each has its own internal cooldown.

**Three abilities, one per class step (user, 2026-12-11).** The Runes skill's cap rises with the promotions (Novice for
the Jarl, Expert for the Thane, Master for the Warlord), and each ability needs its mastery. That keeps the rule that a
promotion only raises caps.

| Step (mastery) | Ability | Effect | Cost, duration, cooldown (starting points) |
|---|---|---|---|
| Jarl (Novice) | Thunder Rune | blows send lightning to one nearby enemy per Runes mastery rank | 35, 10 s, 15 s |
| Thane (Expert) | Thunder Bolt | a spinning hammer thrown at one monster within 1536: a hard hit and a 1 s stun | 10 (15 before phase 7), 6 s cooldown |
| Warlord (Master) | Thunderclap | a cone that knocks back and stuns (the pack's C-key push, now an ability), the page's capstone | 40 (a full bar before phase 7), 15 s |

Dropped: Ground Rune (a trap that waits, the weakest under the rule above), and Fire Rune (user, 2026-12-11: Thunder Rune
moved to the first slot and a thrown hammer, Thunder Bolt, took the second: "mash mash then thunderbolt then mash
mash"; the rows were renumbered in place: 158 Thunder Rune, 159 Thunder Bolt, 160 Thunderclap).

**Played through battle orders (user, 2026-12-11).** Nothing is toggled by hand in a fight. The Jarl's orders, top to
bottom:

1. Thunderclap: it costs 40, so it fires from 40 with a monster within 407 (and off its cooldown; a full bar before
   phase 7's rulings, 2026-12-12: from a full bar, and then from 80 with the whole bar, it came under once a
   minute).
2. Thunder Rune: skipped while it burns, on cooldown or unaffordable.
3. Thunder Bolt: skipped on cooldown, unaffordable or when the attack's target is beyond its reach.
4. Melee.

How it plays out: Thunderclap goes off whenever its cooldown allows and the bar holds 40; the rune takes the Runic
Power next; while it burns the bolt spends a little on the attack's target. A Jarl who hits fast cycles all three;
a slow one keeps the rune up and claps less often. A player who wants the rune alone takes the others out of the orders.
All three casts recover in a third of his current melee recovery, as Thunder Bolt did from the start (phase 7's
ruling, 2026-12-12: the 1.33-2 s rows of the spell table ate the swings that fill the bar, and Thunderclap came under
once a minute).

**What a point of Runes does (2026-12-11, capped after the review).** Every number is a share of the Jarl's own blow
or a time, so one rule serves Standard and MAW. Each grows slowly and stops at a cap: under MAW the skill passes 60
late in the game, and uncapped shares made a full heal of Second Wind, 7 s stuns and +70 % fire.

| Ability | Per the skill's level s |
|---|---|
| Thunder Bolt | the hammer strikes for (100 + s) % of a blow, at most 150 % (physical), and stuns 1 s (MAW: group-3 diminishing returns; bosses half); not a melee blow: no rune leap, knockback, stun roll or Runic Power from its hit; its recovery is a third of a melee swing's |
| Thunderclap | the cone strikes for 150 % of a blow (the capstone), pushes 300 units, stuns 1.5 s (MAW: through group-3 diminishing returns; bosses half); the skill shortens its cooldown, 15 s - 0.1 s a point, at least 10 s |
| Thunder Rune | Lightning hits the nearest enemies within 512 of the original target, up to 1 at Normal, 2 at Expert, 3 at Master and 4 at Grandmaster. If none are in range, the original target takes one hit. Each hit deals (25 + 0.25s) % of the blow as Air damage, capped at 40 % and outside the class bonus cap. |

**Masteries come by themselves (user, 2026-12-11).** Runes gains each mastery without a teacher at the skill level
the ruleset asks of every skill, but never above the step's cap: Expert waits for the Thane, Master and Grandmaster
for the Warlord. Standard: 4, 7 and 10. MAW: its own requirement for the run's mode (`mawMasteryRequiredLevel`):
4/7/10 with free progression, 6/12/20 with horizontal progression or Doom, 8/16/25 on Road to Insanity, 10/24/40 on
Beyond Madness (user's question, 2026-12-11: "7/12/20 under MAW?"; MAW's own table is the answer, so these skills
follow the difficulty as every MAW skill does).

**Grandmaster (user, 2026-12-11): stronger, not a fourth ability, and not overtuned.** Only the final step reaches it
(the Warlord's and the Chieftain's cap), at skill level 10, granted as the other masteries. It changes the page's
three abilities a little and adds nothing new; the whole step is worth about 5 % of damage (the balance review's
ceiling for it):

| Class | Grandmaster |
|---|---|
| Jarl | Thunder Rune costs 28 instead of 35 and its cooldown is 12 s instead of 15 (it burns 83 % of the time instead of 67 %); Thunder Bolt's cooldown is 5 s instead of 6; Thunderclap's cone widens from 90° to 120° |
| Barbarian | Cleave strikes 3 monsters beside the target instead of 2; Second Wind needs 20 rage instead of 30 and its cooldown floor is 15 s instead of 20; Frenzy's cooldown is 20 s instead of 25 |

Its caps (Thunder Bolt 150 %, Thunder Rune 40 %, Cleave 55 %, Second Wind 0.3 % a point, Frenzy +30 %) do not move, and
the class bonus cap (+60 %) still holds. Calibration (phase 7) checks the step stays near 5 %.

**Turn-based combat (2026-12-11, corrected by the review).** The bar does not drain while turn-based combat runs; gains
are the same. Durations and cooldowns stay in seconds and advance as every engine timer does in turn-based combat
(the world time of each completed turn, `SpellCooldowns.h`): 12 s is about 7 turns. No per-member turn counters.
Class-ability orders work in turn-based combat, as spell orders do.

**Kept apart from SP (user, 2026-12-11).** Runic Power is its own value, not spell points: rest, Magic potions, SP
fountains and shrines, scripts that set SP and SP-draining effects never touch it. After a rest the bar is empty.

**What the battle orders need (both classes; review 2026-12-11):**

- **The abilities are spell rows** (after id 154), not a new order kind. Spell cooldowns are already saved, kept by the
  host in co-op and advanced in turn-based combat; quick-spell keys, the spell menu, Quick Reference, spell orders and
  the upkeep list then work with no new paths. The bar's cost is checked in the shared spell-cast path
  (`castRefusal`), not in each ruleset.
- **Spell orders must skip a spell on cooldown.** Today the order check never asks `spellCooldownRemaining`: the cast
  fails, the press counts as used and the orders below never run. That already hurts the Summoner's cooldown spells;
  fix it for spell orders and the upkeep list. An order is also skipped while its buff is up or when the bar cannot
  pay.
- **No default orders (the user, 2026-12-12).** A Jarl or Barbarian starts with an empty list like every class, at
  creation, `player add` and a hire (MAW's mercenaries too), and a mastery that unlocks an ability adds no order; the
  player writes them. (Before: a class list on the layer's class entries and an order added per unlocked ability; a
  saved game keeps whatever orders it has.) The lists below are suggestions, not defaults.

**Under MAW** the Jarl must play unlike the Death Knight (frost and blood, class spells as a share of a weapon blow):
lightning and the hammer, two maces, knockback.

**New engine work:** maces in the off hand by class, knockback on a weapon blow (with collision, boss rules and co-op),
the Runes page as a class ability skill, Runic Power as a class resource in the SP slot (the same mechanism as the
Barbarian's rage: one class-resource system with per-class colour, gain and drain rules), a timed rune as a weapon
effect, internal cooldowns per class ability, class abilities in battle orders and the upkeep list.

## The Barbarian (design draft, 2026-12-11)

A layer class, as the Jarl.

**Fantasy:** a berserker with a two-handed weapon in each hand who gets stronger the angrier he gets.

**In the pack** (Barbarian): stronger as health drops (Rage, up to +200 %), dual-wields two-handed weapons. Promotes
along the Knight line.

### Rage instead of SP

- **No magic (user, 2026-12-11):** no school and no SP; scrolls and wands still work. A red Rage bar (0-100) takes the SP bar's place. MAW's
  Assassin already runs on energy instead of SP, so a class resource in that slot has a precedent.
- **Filling (World of Warcraft's rage rules, user 2026-12-12; unlike Runic Power, hits taken count):** blows dealt, 6
  per second of the swing's recovery for the main hand and 3 for the off hand (the second two-hander is his off hand:
  9 a second with a pair, 6 with one weapon), and every hit taken 3 plus 1 for each per cent of his full HP it took, at
  most 25 (the user, 2026-12-12: "some minimal value + more if the blow is big"; it was 3 at most once a second);
  nothing for a kill. ×1.5 below half HP (the pack's "stronger as health drops"), at most 20 a second (a guard). After
  a fight the bar holds 4 s before it drains, 1.25 a second, so it carries into the next group. (Before: 6 a second of
  recovery once a swing, 20 a kill, 6 a hit taken, a 5-a-second drain; invented numbers the user replaced with WoW's.)
- **Enrage, from spending (the user, 2026-12-12; World of Warcraft Fury's model):** holding rage gives nothing.
  Every spend (Cleave, Second Wind, Frenzy, Terrify, Whirlwind, a MAW Arms talent's rage cost) enrages him for 10 s:
  the blow's roll +20 % × spent ÷ (spent + 15), so Cleave's 15 give +10 %, Terrify's 20 +11 %, a full bar +17 %, never
  more than the user's +20 %. A spend while enraged renews the 10 s at the larger of the two per cents (they do not
  add up). It replaced the held-rage bonus (0.4 % a point, +40 % at a full bar, and 10 % faster recovery from 50),
  which paid him for not using his abilities: in MAW the plain swing read 1.48 / 1.53 against the party page's 1.29 /
  1.38 at L200 / late. Three deciders chose the curve and gave the two-hander pair 0.74 of each weapon (0.6 before) to
  bring him back into the band. The portrait's running effects show "Enraged: +N% damage" with its seconds.
- **One cap on the class's own bonuses (review 2026-12-11):** Enrage and Frenzy together add at most +60 % to the
  blow's roll before MAW's crit (now never reached: 20 + 20); never to enchantments, auras or legendary bonuses
  (`ClassResources::applyBuiltInBonuses` must scale only the roll).

### Traits

- **A two-handed weapon in each hand (user, 2026-12-11)**: swords, axes and maces. Each hand deals 0.74 of a
  two-hander's rows (0.6 until Enrage replaced the held-rage bonus, three deciders 2026-12-12), Armsmaster halved per
  hand (MAW's dual-wield rule), recovery the slower weapon's +5 % (review 2026-12-11 starting points; unguarded the review estimated the Barbarian at 1.55×, 3.5× and 5.8× the Knight at
  levels 50, 200 and 500; the target is 1.2×, 1.3× and 1.4-1.5×).
- Leather and chain, no plate. High HP.
- **15 % more damage taken (the user, 2026-12-12):** every damage from any source (blows, spells, missiles, traps,
  falls, drains, MAW's leech auras) is 15 % more, after resistances and armour, before shields take their share; the
  rage from a hit reads the increased damage (`damage_taken_percent` in class_weapons.yml; not re-measured).
- **Two-handed swords (user, 2026-12-12: "barbarian should be using dual wield 2h swords"):** the line starts with
  Sword and an Iron Two-Handed Sword (`starter_weapons` in class_weapons.yml), reaches Grandmaster Sword with the
  Chieftain and never Grandmaster Axe (Axe Master, Master, Master; under Standard Expert, Expert, Master, as the Knight
  line's). Any two-handed sword, axe or mace still goes in either hand; the calibration measures two two-handed swords.
  Never a shield (the user). He usually wears leather: Armsmaster and Leather Master, Master, Grandmaster in both
  rulesets (the user), Chain Master, Master, Master. His swords take MAW's own Sword row (the user: no class row of its
  own); the MAW reference adds the Champion with a two-handed sword (three deciders).
- **Promotion:** the Knight line's quests; caps only.

### The Fury page: where talents are not active

Party play has no talents, so the Barbarian brings its own fighter abilities there. They spend rage.

**Three abilities, one per class step (user, 2026-12-11)**, as the Jarl's: the Fury skill's cap rises with the
promotions (Novice, Expert, Master) and each ability needs its mastery. Steps: **Barbarian → Warmonger →
Chieftain** (the pack's names, user 2026-12-11).

| Step (mastery) | Ability | Effect |
|---|---|---|
| Barbarian (Novice) | Cleave | the next few blows also hit the monsters beside the target |
| Warmonger (Expert) | Second Wind | spends rage on an instant heal of the Barbarian; the more rage spent, the bigger the heal |
| Chieftain (Master) | Frenzy | spends the whole bar for faster, harder blows; the fuller the bar, the longer; each kill adds about 1 s |

Dropped: War Cry (the closest to solo's Demoralizing Shout, and a party has other defences).

**What a point of Fury does (2026-12-11, capped after the review):**

| Ability | Cost, cooldown | Per the skill's level s |
|---|---|---|
| Cleave | 15 rage (less than its 3 blows give back), 10 s | the next 3 blows also strike up to 2 monsters beside the target for (32 + 0.25s) % of the blow, at most 55 % (30 before phase 7's calibration, 26 / 50 % before Enrage's L200 ruling) (Sweeping Blows' rule) |
| Second Wind | at least 30 rage, up to the whole bar; 30 s - 0.1 s a point, at least 20 s | heals 0.3 % of maximum HP per point of rage spent (30 % for a full bar) |
| Frenzy | the whole bar; 25 s | damage and attack speed +30 % each for (bar ÷ 10) × (1 + 0.01s) s, at most × 1.5; each kill adds 1 s, at most +5 s |

Enrage's L200 ruling (three deciders, 2026-12-12): Cleave (32 + 0.25s) %, at most 55 %; Frenzy +30 %, cooldown 25 s (GM 20); Whirlwind (55 + 0.25s) %, at most 75 %, cooldown 35 s (26 / 50 %, +20 % 40 s / 32 s and 40 / 60 % 60 s before).

During Frenzy the bar is its timer and drains over the duration. The whole bar spent enrages him (+17 % for a full
bar, 10 s) on top of Frenzy's +30 %. (Before Enrage the held-rage bonus stayed frozen at Frenzy's start, so that
pressing Frenzy did not lower his damage; review 2026-12-11.)

Masteries, turn-based combat and the bar's separation from SP follow the Jarl's rules ("The Runes page"): Expert at
the ruleset's levels (Standard 4/7/10, MAW by mode) once a Warmonger and a Chieftain, no teacher; in turn-based combat no drain,
durations and cooldowns in seconds advanced by each turn's world time; rest, potions and fountains never fill rage.

**Where talents are active (a solo run under MAW), the page is Terrify, Second Wind and Whirlwind (user,
2026-12-11; it was Second Wind only after the first review).** The Arms path already has Cleave, Sweeping Blows,
Charge, Challenge, Battle Frenzy, Heroic Strike and Demoralizing Shout; the Any tree has Onslaught (attack speed
stacked by kills) and Bloodthirst. Frenzy repeats Onslaught, Battle Frenzy and Heroic Strike, and Cleave the Arms
Cleave; stacked with them the kit would sit above the Seraph (solo already runs 1.3-2× a party from level 100). So the
solo page drops both and puts two abilities no talent has in their places. Second Wind stays: no talent heals on
demand, and it keeps the class page alive in every mode.

| Step (mastery) | Ability (solo page) | Cost, cooldown | Effect |
|---|---|---|---|
| Barbarian (Novice) | Terrify, in Cleave's place | 20 rage; 30 s - 0.1 s a point, at least 20 s | a roar: every hostile monster within 1024 flees for 4 s + 0.05 s a point, at most 8 s; no resistance roll, undead too; damage from the party frees it; MAW's fear and control diminishing returns, a boss or an Unstoppable monster half; a dark red ground ring and a short camera shake |
| Warmonger (Expert) | Second Wind | as above | as above |
| Chieftain (Master) | Whirlwind, in Frenzy's place | the full bar; 35 s from the cast | 8 spins (the user, 2026-12-12: "a second more"; 6 before), one each 0.5 s (attack speed does not change them), each striking every monster within melee reach all around for (55 + 0.25s) % of a whole blow, at most 75 %, one damage and crit roll per monster a spin; the full bar spent enrages him (+17 %, 10 s, outlasting the spins); spin hits give no rage (hits taken still do); he walks but neither attacks nor uses an ability, a spell or a talent meanwhile |

Grandmaster on the solo page: Second Wind as above, Whirlwind 10 spins; **Terrify has no Grandmaster step** (user,
2026-12-11: its radius is 1024 at every rank). With the Arms talents: Battle Frenzy and Onslaught apply to the spins,
Bloodthirst leeches from them, a kill counts (Onslaught's stack, Charge's cooldown_per_kill); Sweeping Blows does not
trigger and no per-attack, hit or crit cooldown refund comes from a spin. In turn-based combat Terrify's seconds are
world seconds; Whirlwind is one action, every spin lands at once (one roll each), no movement, then his melee recovery.
First person, the arms sweep a full circle each spin; a red-grey swirl shows at the waist and a whoosh sounds per spin.
A suggested Barbarian list (no defaults since 2026-12-12), for the spells he knows: Second Wind (own HP under 40 %), Whirlwind
(full bar, a monster in melee reach), Frenzy (full bar), Terrify (own HP under 60 %, a monster in melee reach), Cleave,
the blow.

The rule is a fixed mode check (MAW solo run), not a look at the talents learned. The Barbarian is the class made for
the Arms path: its rage bar is the Arms path's rage arc (one meter, `arms_rage`), filling by the Arms rules while on
that path, so Heroic Strike and Demoralizing Shout are always fed. Its blows still grow with rage and its traits still
apply. A solo run under Standard has no talents, so it gets the whole page as a party does.

**The Jarl in a MAW solo run** keeps his whole Runes page (no Arms talent has runes, maces or knockback). On the Arms
path his Runic Power is the Arms rage (`arms_rage: true`, one meter, filling by the Arms rules); Thunderclap, Heroic
Strike and Demoralizing Shout compete for a full bar, and his orders decide.

**New engine work:** a class resource in the SP slot (bar, HUD, regeneration rules, saves), two-handed weapons in both
hands by class, the Fury page as a class ability skill that spends rage, the hand-over to the Arms arc in a MAW solo
run.

Decided (user, 2026-12-11): **scrolls and wands work** (they are items, not the Barbarian's magic). **Second Wind**
replaced Undying (rejected by the user) as the page's fourth ability; its heal per point of rage is calibration.

**A fourth ability for the Barbarian and the Jarl: parked (user, 2026-12-11).** Three abilities each stay, with the
Grandmaster strengthening as built. Ideas kept for later and for the community: the Jarl's Avatar (in the spirit of
Warcraft III's: full bar, 20 s, more HP, armour, resistances and damage, a stone-and-rune portrait filter, an
ElevenLabs sound) and the Barbarian's Bloodrage (full bar, 20 s, unstoppable: condition immunities, no knockback, 20 %
less damage taken). Numbers and placement as the deciders proposed them: ADVANCED_CLASSES_IMPLEMENTATION.md, "Fourth
abilities: proposal, parked".

## The Marksman (design draft, 2026-12-11)

A layer class, as the Jarl. Steps: **Marksman → Sharpshooter → Deadeye** (user, 2026-12-11).

**Fantasy (user, 2026-12-11):** the ultimate archer. Better with a bow than anyone, and useless without one.

**In the pack** (Artificer, kind 40; promotes Archer → Dark Elf): ranged weapons with "unstable enchantments", Self
Magic, and two passives: Unstable Infusion (a chance of a random elemental effect on a hit) and Optical Sight (a flat
bonus to physical damage). The pack's Self Magic and the flask idea of 2026-12-11 are not taken.

### Weapons and the drawback (user, 2026-12-11)

- **A bow or a blaster only.** No melee weapon in either hand and no shield (`ItemRules::wield` by class).
- **It shoots at melee range, in party play too.** Without a melee weapon a monster in reach would otherwise be
  punched. Solo play already shoots point-blank when the bow is drawn (`soloBowDrawn` sets `PartyAttackConfig::preferBow`,
  `game/gameplay/GameplayInteractionController.cpp:1080`); this class sets `preferBow` in every mode, turn-based
  combat included.

### No magic

- **No school and no class page.** Its identity is the weapon rules and the two passives below. If it plays flat in
  party play, a page of shots on cooldowns (party only, like the Barbarian's Fury page) is the fallback; a MAW solo run
  has the Archery path.
- **Under MAW: Mana Shield (skill 45) to Master (user, 2026-12-11)**, because a ranged member with no melee and no
  magic would not survive MAW's hits otherwise. It was Expert until the simulation found the class fragile (below).
  Mana Shield spends SP, so under MAW the class has an SP pool for it (MAW's stat effects); it has no other use. Under
  Standard there is no Mana Shield and no SP.

### The two passives (user, 2026-12-11)

| Passive | Effect |
|---|---|
| Elemental infusion (the pack's Unstable Infusion) | every shot adds 20 % of its damage (25 before phase 7's calibration) as damage of a random element (fire, air, water or earth), against the monster's resistance to it |
| Precision (the pack's Optical Sight) | +15 % damage on every shot |

Both apply to arrows and to blaster shots, under Standard and MAW alike (user, 2026-12-11): +15 % on an arrow's
physical damage and on a blaster's energy damage, and the 20 % random element on top of either.

Both act on each hit, so they meet the rule above. Under MAW both sit in the damage pipeline before MAW's crit ("Under
MAW", Multipliers).

### Skills and traits

| Skill | Cap | Note |
|---|---|---|
| Bow | Grandmaster | the class's core; for the Marksman it also drives blasters ("One skill for both" below) |
| Blaster | Standard: Grandmaster; MAW: — | Standard: the ordinary Blaster skill. MAW: not on the list, his blasters use Bow (user, 2026-12-11) |
| Mana Shield (MAW only) | Master | see above |
| Meditation (MAW only) | Master | Optional at creation. Marksmen can learn Normal, Sharpshooters Expert and Deadeyes Master to replenish Mana Shield's spell points. The line cannot learn Enlightenment or Ascension. |
| Armour, misc | calibration | leather and chain as a starting point; no shield |

- **Promotion:** the Archer line's quests; caps only.

**New engine work:** the class wield rule (no melee weapon, no shield), `preferBow` by class in party play and
turn-based combat, the two passives as an add-on damage stage (C4), MAW's SP pool for a class whose only SP use is
Mana Shield.

### Blasters under MAW (proposal, 2026-12-11; numbers need the simulation)

**The user's aim:** under MAW a blaster is the Marksman's good alternative to the bow. Once he has one, he wants to
switch. A blaster shot deals about what an arrow deals, but the blaster shoots faster, and it never fires two at once.
Hesper's Blaster Cannon and Blaster Shotgun are the variants. The rules below are the Marksman's own (a class rule of
the layer); every other class keeps MAW's blaster as it is, and so does Standard.

**Why MAW's blaster is weak today** (COMBAT_SPEC 4.2, 6.5, 6.6; `MawCombatRules.cpp:1677-1682`, `MawCharacterSheet.cpp`):

| | Bow (Grandmaster) | Blaster |
|---|---|---|
| Delay | 100, scaled by the bow's item level, less 2 % a Bow point (`WeaponSkills`) | a fixed 40; no skill speed, no item-level term |
| Damage | the ranged rows of a base item rolled at the item's power; 2 % a Bow point | the melee rows × 0.4; 4 % a Blaster point; Armsmaster 0 |
| Shots | two arrows from Master | one bolt |
| Resistance | fire arrows: the lower of fire and physical | energy: never resisted |
| Enchantment, Fire Aura | the bow's own | the bow slot's item, not the blaster's |
| Gear | random loot of every rarity, legendaries, the Workbench | MM6-MM8's blasters have no MAW base: the four ancient blasters are artifacts that scale with the party's level, and the Workbench refuses them |

Per tick, 0.4 / 40 equals 1 / 100, so before the bow's skill speed a blaster matches one arrow. The bow then gains
its second arrow, its skill speed and the whole gear chase, so the blaster ends at under half a bow.

**One skill for both: the Marksman only, MAW only (user, 2026-12-11).** Under MAW a Marksman's blaster uses his Bow
skill, and each Bow mastery gives the blaster its own version of what it gives the bow. Every other class keeps the
Blaster skill and MAW's blaster as they are. Under Standard nothing here applies: the Marksman learns Blaster as a
skill of its own and Standard's blaster is unchanged.

| Bow mastery | Bow | Blaster (Marksman) |
|---|---|---|
| Novice, Expert | as today | the bow's skill damage and speed |
| Master | two arrows | recovery ÷ 1.7 (the measured equivalent of the second arrow) |
| Grandmaster | fire arrows: the lower of fire and physical resistance | energy, unresisted, as at every mastery (user, 2026-12-11) |

Why one skill: no split skill points, so a late swap to the blaster is a choice of weapon, not a respec, and the
simulation's assumption (blaster skill equal to the bow's) holds by definition. Hesper's Cannon and Shotgun use Bow
too. Standard needs none of it: its blasters are already strong.

**Proposal: parity by construction.** For the Marksman a blaster is sized as a bow:

1. **Damage.** A blaster shot rolls the ranged rows of a bow of the same item power (the bow's dice, rung and skill
   damage, 2 % a point), not the melee rows × 0.4.
2. **Speed.** The blaster's delay is the bow's delay at the same item level and skill, divided by the arrows the bow
   would fire at that mastery: equal below Master, ÷ 1.7 from Master (not ÷ 2: the simulation, below). One fast bolt
   deals about what two arrows deal.
3. **Resistance. Decided (user, 2026-12-11): "blaster shots should always be energy."** The Marksman's shot is energy
   at every Bow mastery, unresisted as MAW resolves every blaster's, and MAW's energy rules (legendaries, leech,
   Spellstrike, the hit text) treat it as a blaster's. The earlier proposal here (the monster's lowest resistance from
   Grandmaster, physical below it) is dropped; fire arrows keep the lower of fire and physical.
4. **Its own enchantment.** With the bow gone (one or the other), a shot carries the blaster's own enchantment and Fire
   Aura, not the bow slot's.
5. **Gear: blasters become base items.** MM6-MM8's blasters get MAW base rows, as Hesper's guns already have (DECISIONS
   H-97, H-100): item power by level, rarity, enchantments, legendaries and the Workbench, the same chase as a bow. Not
   an auto-scaled artifact: a level-scaled weapon cannot be improved, so it falls behind a crafted bow or outruns a
   poor one. The four ancient blasters stay artifacts that scale with the party (GAPS A2.5).
6. **One or the other.** Equipping a blaster unequips the bow, and a bow unequips the blaster.
7. **Variants.** The Blaster Cannon (a burst, `BlastBlaster`) and the Blaster Shotgun (seven bolts at 0.45 a bolt,
   `ScatterBlaster`, `MawItemRules.cpp:57`) take the same Marksman rules, each on its own base.

With 1-3 a blaster and a bow of equal level and quality deal about the same damage per second. The blaster's
advantages are a smoother single stream, unresisted energy against monsters that resist fire and physical,
and the Cannon and Shotgun. The bow's advantage is that bows are everywhere from level 1.

**Calibration.** Add the Marksman with a bow and with a blaster as builds to the MAW solo simulation
(`devdocs/maw/solo_sim/`), at levels 10, 50, 200 and 500. Target: the blaster within ±10 % of the bow per second against
the same groups, the Marksman inside the spread of today's classes. The lowest-resistance rule is checked against
high-resistance groups.

**Measured (2026-12-11, [MARKSMAN_BLASTER_RESULTS](../maw/solo_sim/proposals/MARKSMAN_BLASTER_RESULTS.md), all eight
difficulties, five seeds):**

- **Today's MAW blaster** falls to 0.08-0.17 of the bow by level 500 (fixed delay 40, × 0.4, nothing from speed, haste
  or skill).
- **The proposal with ÷ 2** overshoots: 1.07-1.45 of the bow, median 1.18. Nearly all of it is the single stream (a
  bolt wastes less on a monster's last hit than a two-arrow volley); the lowest-resistance rule adds only 0-6 %.
- **With ÷ 1.7 from Master:** median 1.00, 19 of 22 cells within ±10 %, every cell from Hard up 0.91-1.03 (the three
  outside are Normal and MAW, up to 1.23). If the second arrow of a volley often hits a neighbour in the game, ÷ 1.75-1.8.
  Keep the lowest-resistance rule ("never resisted" would add up to 18 % late on Doom and Road to Insanity).
  Since overruled: the shot is always energy (user, 2026-12-11), so ÷ 1.7 may need ÷ 1.8 on Doom and Road to Insanity
  (phase 7).
- **The Marksman** stays inside the spread: fast (2nd-7th of 23 by seconds per monster late; only the Dragon always
  faster), fragile (10th-20th by groups beaten whole from Hell up; HP 70-80 % of the Archer's, and Mana Shield at Expert
  does not close the gap). The passives are worth +20-40 % damage.
- Not modelled: Hesper's Shotgun and Cannon (the harness loads only MM8), blasters as base items, the Marksman's own
  caps (the Archer line's were used), range and kiting.

**Where blasters come from (user, 2026-12-11):** as today, at the end of MM6 (the Control Center), MM7 (Lincoln) and
on Hesper. The blaster is the late-game swap, not a path from level 1.

**Keeping a found blaster up to date (proposal, from the user's "Blaster Rifle I → II → III").** Blasters are rare, so
one that is found must climb with the character. MAW already has both tools, so no new mechanic is needed:

- **A blaster ladder.** Blaster and Blaster Rifle each become a ladder of MAW base rows with the same picture and a
  numeral: Blaster I-V, Blaster Rifle I-V (rungs and level requirements as the bow ladder's, `TierLevels`). The
  Emerald of Power climbs a rung (CRAFTING 3.9: enchantments, item power, quality and rarity kept).
- **Item power.** The Crafting Cube raises item power (CRAFTING 3.13, capped by level), Pandora's Cube the quality, the
  Eye and the Hourglass the enchantments, as on a bow.
- The Blaster Cannon and Blaster Shotgun get ladders of their own if Hesper's single rows are too few.

**As built (phase 5, 2026-12-11; ADVANCED_CLASSES_IMPLEMENTATION.md), where it differs from the text above:**

- The ladders are MAW rows 13000-13004 (Blaster I-V) and 13005-13009 (Blaster Rifle I-V), in
  `rulesets/maw/content/items_blasters.append.txt`, with `items.yml` bases at the bow ladder's rungs (3 and 5 dice).
- The found blasters, the MM7 and MM6 Blaster (866, 1666) and Blaster Rifle (867, 1667), keep exactly their MAW
  strength: artifacts that deal the party's level as the top rung, for every class. A script, a map or a monster gives
  them with no item power, so as base rows they would deal next to nothing. The Emerald of Power turns a found blaster
  into the top of its ladder (Blaster V, Blaster Rifle V) at the item power of the party's level when it is used, so it
  deals the same, and from then on it is a base item: the Crafting Cube, Pandora's Cube, the Eye and the Hourglass work
  on it (`emerald_steps` in `items.yml`; orchestrator's ruling, 2026-12-11).
- Rungs I-IV drop as random treasure (phase 7, 2026-12-12; `rulesets/maw/content/random_items_blasters.append.txt`):
  from treasure level 3, about a fifth of the bows' weight at each level (treasure levels 3-6: 4, 4, 4 and 3 against
  the bows' 19, 15, 15 and 10), the low rungs early and the rifles a level after the pistol of the same rung. No shop
  sells a rung (`NoShop`), and V comes only from the Emerald, which climbs them one rung each. Past V, MAW's usual rule
  takes Blaster V to the stronger Blaster Rifle V; Blaster Rifle V is the end.
- The Marksman's blaster shot is energy at every Bow mastery (the user's ruling under 3).

### Items

- **Scrolls: yes. Wands: no (user, 2026-12-11).**

## Magic, MAW and balance (proposal, 2026-12-10; not decided)

### Where the 24 skills go

| Pack skills | Proposal | Why |
|---|---|---|
| The 9 summon skills | **One new school, Summoning** (its own skill and page, as Arcane was built). Summon Beast and Summon Fiend are its two pet spells, each with a pool by mastery | Nine skills that differ only in their monster list become one skill and one data column. A real page gives summons mastery, books, teachers and tooltips |
| Witch Hex, Curse of Vori (and the Voodoo curses) | Ideas for the **Hexcraft** school if the Witch goes ahead: hexes as spells, through the shared crowd-control rules | Afflictions are the Witch's whole job, so they get a school, not a passive |
| Rage, Fatal Blow, Vicious Strike, Rune Magic, Skull Magic, Demonic Possession, Unstable Infusion, Optical Sight, Veil Magic, Melody Magic, Mana Shield, Arcane Armor, Alchemical Magic | Not ported | They belong to the classes left out. Rage, Cleave and execute-style play already exist in solo play's talents, and MAW has its own Mana Shield (45) |

Existing spells already cover several pack abilities:

- The Freemage's time stop is Arcane's Time Stop (143), and the Jarl's push is Force Wave (134), so neither class is
  needed: the Sorcerer with Arcane plays the Freemage.
- The net is close to Arcane Cage. Rune Magic has a home beside Arcane's Warding Rune.
- Only Blink (Trickster) and Sap are new spell mechanics, and the scope needs neither.
- MM7's Summon Elemental and MM9's Phantom Fighter, both on the page-2 list of the
  [spellbook study](../plans/SPELLBOOK_EXPANSION_STUDY.md), belong in the Summoning school.

The Summoning school's spells: "The Summoner" above.

### Class fit

Of the 21 new classes, 7 are melee classes that are a Knight with one effect, 6 are sorcerer variants with a summon,
and 8 are hybrids. Under MAW, the pack's Vindicator, Bone Guard, Shaman and Elementalist duplicate MAW's own classes.
The scope is the Summoner, the Jarl, the Barbarian and the Marksman, then maybe the Witch; see "Scope" above.

### Under MAW

Yes, as a ruleset add-on: classes come in through `append` and `appendColumns`, and abilities through add-on stages
the active ruleset runs after its own (C4). What MAW needs on top of Standard:

- **Class numbers in MAW's terms:** HP and SP from MAW's stat effects, Supreme caps in the skill table, perks in the
  style of `MawClassRules`, and class texts in `texts.yml`.
- **Pets scale with the summoner, not with the monster row.** MAW sizes monsters by level through its balance model.
  A pet taken from a fixed monster row is worthless at character level 200, so a pet's HP and damage are set as a
  share of the owner's expected Power and Vitality (`MawBalanceModel`).
- **Kill rewards:** MAW pays each conscious member an equal share for a kill by an Ally 9999 monster (DEVIATIONS 192),
  where the pack pays the owner. Keep MAW's rule under MAW.
- **Crowd control** (charm, berserk, stun, slow, shrink) goes through `MawRules::diminishedCrowdControlSeconds` and
  the boss immunities.
- **Multipliers** (fatal blow x3, rage up to +200 %, rune x2) stack with MAW's crits, legendaries and Ascension, so
  each is placed in the damage pipeline as one more multiplier before MAW's crit, never after it.
- **Mana Shield, Cover and auras** already exist in MAW, so the pack's versions are not added under MAW.

### Balance issues to expect

| Risk | Why | Guard |
|---|---|---|
| Pets as a free damage source and tank | Neither ruleset's monsters count pets; solo play especially (a pet tanks for a party of one) | Pet power as a share of the owner's, one pet (two at GM Summoning), pets drawn into monster target selection |
| Stacked multipliers | Rage, fatal blow and rune on one hit with a crit | Place each in the pipeline as above; a cap on the combined bonus |
| Full-negate defences | Mana Shield and Dodging chances with MAW's avoidance | Under MAW use MAW's systems only; under Standard cap the combined chance |
| Two-handers in each hand | Twice a two-hander's damage at one-hander pace | Recovery is the slower weapon's plus a penalty; a damage share per hand |
| Proc crowd control on bosses | Charm and berserk end boss fights | Boss immunity, diminishing returns |
| Summoning plus Summon Wisp | Two pet sources in one caster | Pets share one cap per caster |

### How to measure and calibrate

1. **The MAW solo simulation** (`devdocs/maw/solo_sim/`). It runs OpenYAMM's real MAW code (character sheet, attack
   resolver, monster sizing, loot and crafting) against the real monster groups of MM6-MM8 maps, at levels 10, 50,
   200 and 500 and on all eight difficulties. Add each new class as a build and a pet as an extra attacker and target.
   - Target: each class lands inside the spread of the existing classes (tier 2-3 of `RESULTS.md`), never above the
     Dragon and Seraph.
2. **The party run of the same pipeline** (`CURVE_RESULTS.md`, the party-of-five reference). Swap one member for the
   new class and compare clear time and damage taken.
   - Target: within about ±10 % of the member it replaces.
3. **Standard rules**, which have no balance model. Build a DPS and effective-HP table from the same harness with
   Standard's rules, at levels 10, 30 and 60, against the Knight, Sorcerer, Archer and Cleric. Back it with headless
   scenario fights (New Sorpigal, the Goblinwatch, one mid dungeon): time to clear, HP lost, SP spent.
4. **All numbers in one data table per layer** (class traits, summon pools and shares). A tuning pass changes data,
   not code, and the simulation reruns.
5. **Players after release:** the playthrough statistics (`.oystats`) already record damage and kills per member. Add
   a pet-damage share and gather it from testers' saves.

## Work items

| # | Item | Size |
|---|---|---|
| C1 | Class and skill registries from data: no fixed arrays or if-chains, guild skills as data, one skill list | L |
| C2 | Id-range domains for classes, kinds and skills; allocation with MAW and Kreegan | S |
| C3 | Layer table patches with `appendColumns` | S |
| C4 | Add-on stage lists over the active ruleset (damage, on-hit, evasion, wield, absorb) | M-L |
| C5 | Automatic promotion in the base, opt-in | S-M |
| C6 | Ability slot: spells with cooldowns, key and pad binding, HUD, saved cooldowns | M |
| C7 | Ability effects: Blink, Net, Sap, Charge for any class, Push | S each |
| C8 | Class summon: table, pet limit, follow across maps, preload, experience, co-op | M |
| C9 | The on-hit stages of the first wave | M |
| C10 | `MonsterDamage` outdoors; a party-damage hook for content Lua | S-M |
| C11 | Localization of layer text (layer tables in `extract`) | S |
| C12 | Art: Maestro's 48 faces and dolls extracted, restored to x2 and bound; class and ability icons | M (art) |

## Tests

- Unit: class and skill registries load MAW's and the layer's rows; stage maths (rage curve, fatal blow, school
  bonuses).
- Scenarios per first-wave class: create the class, gain levels, promote, use the ability, summon, save/load with an
  active pet and a running cooldown, change maps with a pet.
- Standard and MAW games (every game has the layer): the other classes' skills and damage identical to before it.
- Co-op: a guest with a summoner; pet ownership and kill experience on the host.
