# Classes

Summary: every party member is a Kreegan (race 12) that hatches as a Spawn and molts twice. The fighter path
(Warrior, Warlord) gets 10 then 12 hit points a level, Unarmed to Grandmaster, Dodging to Master and magic held at
Expert. The caster path (Herald, Hierarch) gets 4 then 5 spell points a level and Hellfire, Brood and Void to
Master, then Grandmaster. Claws are the engine's unarmed attack with the Talons graft as the weapon; they recover
like a one-handed sword. A Kreegan has 17 skills; weapons, armour, human magic, Repair and Stealing are out. The
First Molt is a choice per character in the Queen's chamber; each Second Molt task takes a promotion from one of
the Four. Six teachers teach every rank. Numbers are BALANCE.md's "Final numbers"; ids are IMPLEMENTATION.md's.

Short paths are under `assets_dev/engine/data_tables/` (tables) or `game/` (code). E-numbers are the engine work
items of [IMPLEMENTATION.md](IMPLEMENTATION.md).

## The Kreegan race

Race id 12, offered only on this campaign's start card. A new race touches what the Lizardfolk commit `c2e0f2d733`
touched (E3); its `character_data.txt` rows start at 83. It needs no `race_skills.yml` rule: the five classes
belong to this race only, so their caps say everything.

| Stat (`class_starting_stats.txt`) | Kreegan (12) | + add |
|---|---|---|
| Might | 14/30 | 2 |
| Intellect | 11/25 | 1 |
| Personality | 7/20 | 1/2 |
| Endurance | 11/25 | 1 |
| Accuracy | 11/25 | 1 |
| Speed | 14/30 | 2 |
| Luck | 7/20 | 1/2 |

The shape is the Goblin's: two up, two down. Intellect feeds spell points for all five classes, so it stays at the
human value.

**Fire resistance** is 20 at hatching and rises by 10 at each Molt. The Molt script sets it: base resistances are
event variables (`events/EventRuntime.cpp:1899`). Resistance 20 takes about 25 % off a fire hit on average, 40
about 40 % (`gameplay/GameMechanics.cpp:2398`). There is no racial weakness: a resistance of 0 or less does
nothing in that function.

**The body.**

- Doll type 6, a new row of `doll_types.txt`, refuses bows, armour, helmets, belts, boots, cloaks, weapons and,
  through a new column, gauntlets (E5; `gameplay/GameMechanics.cpp:894`).
- Six rings and one amulet stay (`party/CharacterState.h:41-59`).
- Six graft sockets: Talons, Carapace, Sinew, Ganglion, Gland, Crown ([GRAFTS.md](GRAFTS.md)).
- A Spawn hatches with Grafting 1, Soft Talons and Soft Carapace. The Hive's on-load event gives them once, by
  script, as Hesper's lectern gives Implants (`assets_dev/worlds/hesper/events/common/hesper_common.lua:1194`).

## Claws

A Kreegan never holds a weapon, so every attack takes the engine's unarmed branch (`gameplay/GameMechanics.cpp`,
line numbers in brackets). The four multipliers are for Basic, Expert, Master, Grandmaster.

| Value | The engine today | For the five classes |
|---|---|---|
| Dice | 1 to 3 (1366-1397) | The fitted Talons' dice and bonus; 1 to 3 with no Talons |
| Damage from skill | Unarmed level x (0, 1, 2, 2) (1135); Armsmaster none | Unarmed level x (0, 1, 1, 2); Armsmaster none |
| Attack bonus | Accuracy bonus + Unarmed level x (1, 1, 2, 2) + Armsmaster level x (0, 1, 1, 2) (1017, 1093) | The same, plus the Talons' bonus |
| Recovery | 60 ticks - Speed bonus - Armsmaster level (doubled at Grandmaster); floor 30 (32, 452, 1952) | 90 ticks - Speed bonus - Unarmed level from Expert - Armsmaster level (doubled at Grandmaster); floor 30 |
| Armour class | Speed bonus + Dodging level x (1, 2, 3, 3) + items (1319) | The same; the Carapace is the item |
| Evasion | Grandmaster Unarmed: Unarmed level in % against melee hits (`rules/CombatRules.cpp:125`) | The same |

The right column is the natural attack profile of the five classes (E6, **New work (M)**). MM6 to MM8 Monks keep
the left one.

**The recovery rule.** A claw recovers exactly like a one-handed sword in the same hands: the sword's base of 90
ticks (line 457), less the Speed bonus, less the Unarmed level from Expert (Sword takes its level off from Expert,
line 1945), less the Armsmaster level (doubled at Grandmaster), never below 30. Sixty ticks are one second.
Reason: at the engine's 60 ticks a claw does 1.3 to 2.3 times the damage per second of a Knight with sword and
shield.

Checkpoints of the Warrior path. Skill levels, claw hit, armour class and hit points are BALANCE.md's, as are the
Knight and the Speed bonuses of 1, 3, 6, 8 and 9; the recovery and the share per second follow from the rule.

| Level | Class | Unarmed, Armsmaster | Claw hit | Recovery (at 60 ticks) | Damage per second, share of the Knight (at 60 ticks) | Armour class | Hit points |
|---|---|---|---|---|---|---|---|
| 5 | Spawn | 4 E, none | 12 | 1.42 s (0.98) | 157 % (226 %) | 13 | 67 |
| 15 | Warrior | 7 M, none | 20 | 1.33 s (0.95) | 137 % (192 %) | 47 | 346 |
| 30 | Warrior | 11 M, 4 E | 31 | 1.15 s (0.83) | 123 % (170 %) | 83 | 676 |
| 50 | Warlord | 15 G, 8 M | 60 | 0.98 s (0.73) | 97 % (130 %) | 123 | 1,237 |
| 50 | Warlord | 15 G, 10 G | 60 | 0.78 s (0.53) | 128 % (188 %) | 123 | 1,237 |
| 70 | Warlord | 19 G, 11 G | 78 | 0.67 s (0.50) | 117 % (156 %) | 174 | 1,626 |

- The Knight's shield and plate slow him to 1.98 s at level 5 and 1.52 s at 15. That weight is the claw's early
  lead; against a bare sword at the same skill the recovery is equal by rule.
- Grandmaster Armsmaster needs skill 10. BALANCE.md's level 50 Warlord has 8 (first row); the second row is the
  same Warlord with 10 and the rank. At Grandmaster the attack bonus is 69 at level 50 and 86 at level 70.
- A level 70 Warlord is at 40 ticks. Quickening Coil alone gives 36; a 10-tick unique graft puts him on the floor.
- A Herald's claw hit is 4, 7, 14, 19 and 28 at the same levels (BALANCE.md).

## The five classes

Rows for `class_extra.txt` and `class_multipliers.txt` (E4). Ids 53 to 64 and kinds 17 to 20 are MAW's.

| Id | Class | Kind | Step | Parent | BaseHP | HPPerLevel | BaseMana | ManaPerLevel | ManaStat | Training tier |
|---|---|---|---|---|---|---|---|---|---|---|
| 65 | Spawn | 21 | 0 | none | 35 | 4 | 10 | 2 | Intellect | 1 |
| 66 | Warrior | 21 | 1 | Spawn | 35 | 10 | 10 | 2 | Intellect | 2 |
| 67 | Warlord | 21 | 2 | Warrior | 35 | 12 | 10 | 2 | Intellect | 3 |
| 68 | Herald | 21 | 1 | Spawn | 35 | 4 | 10 | 4 | Intellect | 2 |
| 69 | Hierarch | 21 | 2 | Herald | 35 | 5 | 10 | 5 | Intellect | 3 |

**Parent** is a new column of `class_extra.txt` (part of E4, **New work (S)**). Today a promotion is "same kind,
next step" (`tables/ClassSkillTable.cpp:580`), which would offer a Warrior the Hierarch, and `IsAtLeast` compares
kind and step only (line 839), which would take a Hierarch for a Warrior. With the column both follow the parent
chain: a Warrior's only promotion is Warlord; a Hierarch is at least a Herald and a Spawn, never a Warrior.

Formulas as coded (`gameplay/GameMechanics.cpp:2194-2273`):

- Hit points = BaseHP + HPPerLevel x (level + Endurance bonus) + HPPerLevel x Bodybuilding level x (1, 2, 3, 5).
- Spell points = BaseMana + ManaPerLevel x (level + Intellect bonus) + ManaPerLevel x Meditation level x (1, 2, 3, 5).

Existing rows for comparison, base/per level:

| | Knight | Champion | Paladin | Archer | Cleric | Sorcerer | Arch Mage |
|---|---|---|---|---|---|---|---|
| Hit points | 35/5 | 35/8 | 30/4 | 30/3 | 30/2 | 20/2 | 20/3 |
| Spell points | none | none | 5/1 | 5/1 | 15/3 | 15/3 | 25/6 |

The Kreegan rows give, with no bonuses, skills or grafts:

| Level | Fighter path | Caster path |
|---|---|---|
| 12 | Warrior 155 HP, 34 SP | Herald 83 HP, 58 SP |
| 30 | Warrior 335 HP, 70 SP | Herald 155 HP, 130 SP |
| 50 | Warlord 635 HP, 110 SP | Hierarch 285 HP, 260 SP |
| 65 | Warlord 815 HP, 140 SP | Hierarch 360 HP, 335 SP |

With skills, grafts and the Molt Crown a level 50 Warlord has 1,237 hit points and a level 50 Hierarch 682 spell
points (BALANCE.md, "Checkpoints").

- **Spawn.** The hatchling. Expert at best in the body and mind skills, Basic in magic: four spells a school.
  Hatches with Unarmed, Dodging and Grafting, and picks two more skills from Bodybuilding, Regeneration,
  Meditation, Perception, Learning, Disarm Trap, Identify Item, Hellfire, Brood and Void.
- **Warrior.** Unarmed, Dodging and the body skills open to Master; hit points per level go from 4 to 10. Magic
  opens to Expert: seven spells a school, Soar (flight) among them.
- **Warlord.** The front line: 12 hit points a level, and Grandmaster Unarmed evades. It has no ranged attack of
  its own and uses its Basic and Expert spells.
- **Herald.** The three schools open to Master and spell points per level double. It still hits like a Spawn.
- **Hierarch.** Grandmaster in the three schools and in Meditation, 5 spell points a level. The weakest body in
  the party.

No Molt lowers a number.

## Skills

Skill ids are positions in a fixed C++ list (`party/SkillData.cpp:122`). Cells as in `class_skills.txt`: B Basic,
E Expert, M Master, G Grandmaster.

| Skill (id) | What it does for a body with no weapon and no armour | Spawn | Warrior | Warlord | Herald | Hierarch |
|---|---|---|---|---|---|---|
| Unarmed (33) | Claw attack, damage, recovery, evasion | E | M | G | E | E |
| Dodging (32) | Armour class | E | M | M | E | E |
| Armsmaster (35) | Claw attack from Expert, recovery; no damage | B | M | G | B | B |
| Bodybuilding (27) | Hit points | E | M | M | E | M |
| Regeneration (30) | Level x rank hit points every five game minutes (`rules/SkillRules.cpp:164`) | E | M | G | E | M |
| Perception (29) | Finds hidden things, avoids trap damage | E | M | G | M | M |
| Disarm Trap (31) | Opens trapped chests safely | E | M | M | M | M |
| Meditation (28) | Spell points and their slow return | E | E | M | M | G |
| Learning (38) | 9 % + level x (1, 2, 3, 5) % more experience (`party/Party.cpp:1361`) | E | E | M | M | G |
| Identify Monster (34) | Shows a monster's numbers | E | E | M | M | G |
| Identify Item (24) | Identifies rings, amulets and loot | E | E | E | M | G |
| Merchant (25) | Better prices from the Renderer and the quartermaster | E | E | E | E | E |
| Alchemy (37) | Mixes potions from the quartermaster's reagents | B | E | E | M | G |
| Hellfire, Brood, Void (49 to 51) | Attack; protection and healing; movement and control | B | E | E | M | G |
| Grafting (48) | Level 1 opens all six sockets; each level up to 50 strengthens grafts | B | B | B | B | B |

- **Grafting has levels and no ranks** (`tables/ClassSkillTable.cpp:358`). It is raised with skill points like any
  skill. Nobody teaches it.
- **Dodging stops at Master**: Grandmaster only adds leather armour (`gameplay/GameMechanics.cpp:1319-1325`).
- **The Warlord's Bodybuilding stops at Master** (BALANCE.md). His Armsmaster reaches Grandmaster (README.md).
- **Master Bodybuilding needs 50 Endurance, Master Learning 50 Intellect**
  (`gameplay/MasteryTeacherDialog.cpp:397-423`). A Kreegan starts with at most 25; worn items count, so Elder Sinew
  or Ganglion and a ring reach 50 by about level 30 (BALANCE.md).
- **The three schools** are new skills (E7). [SPELLS.md](SPELLS.md) owns their spells.

Skills a Kreegan cannot learn (`-` in all five columns):

| Skills (ids) | Why |
|---|---|
| Staff, Sword, Dagger, Axe, Spear, Bow, Mace, Throwing (0-6, 39) | Need a weapon |
| Blaster (7), the four technology skills (40-43) | The Ancients' tools, not the Hive's |
| Shield, Leather, Chain, Plate (8-11) | Need armour |
| Fire to Dark Magic (12-20) | Human magic; the three schools replace it |
| Dark Elf, Vampire, Dragon Ability (21-23) | Other races |
| Repair Item (26) | Only rings and amulets could break |
| Stealing (36) | No shop serves the party; what a human carries is looted anyway |
| Cover, Mana Shield, Enlightenment, Retaliation (44-47) | MAW only |

## The two Molts

The Voice gives a Molt task; the Queen grants the Molt in her chamber (README.md). Each task is a dungeon entry:
the dungeon chapter owns the Voice's lines, the fight and the other rewards; this chapter owns the chamber.

| | First Molt | Second Molt, fighter path | Second Molt, caster path |
|---|---|---|---|
| Given by the Voice | When the first meeting with the Four ends | When Act 3 begins: the second meeting with the Four has ended | The same |
| Place | Dragoons' Caverns `6d06`, from `outd3` | Warlord's Fortress `6d16`, from `outd1` | Corlagon's Estate `6d11`, from `outd3` |
| Item | Dragoons' Strongbox, a new item in the campaign's range | Discharge Papers, item 2128 | Crystal of Terrax, item 2077 |
| Entry | "The First Skin", DUNGEONS_EARLY.md | "The Name", DUNGEONS_MID.md | "The Mind in the Crystal", DUNGEONS_MID.md |
| Experience, each character | 15,000 | 40,000 | 40,000 |
| Cost to the Four (STORY.md) | None | Zoltan never becomes a Champion and loses a signature power at the siege | Alexis never becomes an Arch Mage and loses hers |
| Change | Spawn to Warrior or Herald | Warrior to Warlord | Herald to Hierarch |

What the Queen says at a Molt (the other chapters copy these):

- First Molt: "That shell is too small for you. Choose what you become. We do not ask again."
- After it: "You are not little ones now."
- Warlord: "A soft one wore this name. It is ours now. Carry it to their walls."
- Hierarch: "A dead mind was in the stone. It is quiet now. Speak for us."

### How the choice works

Promotions today are event Lua: `evt.SetPlayerClass(member, class)` changes the class and recomputes hit points and
spell points (`events/EventRuntime.cpp:8985`, `party/Party.cpp:8115`). MM6's Path of Light and Dark topics already
act on the selected character and ask first (`assets_dev/worlds/mm6/events/Global_mm6_mmmerge.lua:546-654`).

1. The Queen has two topics, "Molt as a fighter" and "Molt as a caster" (HUB.md). A topic shows while its task
   has ended and a character in the party can use it.
2. The player selects a portrait and clicks a topic. It acts on that character (`evt.GetCurrentPlayerIndex()`)
   and compares the exact class.
3. On a Spawn, the Queen's text gives the path in numbers. Three buttons follow (`evt.AskChoiceWithAnswerSteps`,
   `events/EventRuntime.cpp:9368`): "This one", "All Spawn", "Not yet". The choice is final.
4. On a Warrior, "Molt as a fighter" makes a Warlord; on a Herald, "Molt as a caster" makes a Hierarch. There is
   nothing to choose, so one click molts every character of that class.
5. The script sets the class, the fire resistance, the Crown graft and the body.

Rules:

- A party that wants one path clicks one topic and "All Spawn". Nothing forces a mix. The other path's task then
  gives only its dungeon reward and what it costs the Four.
- A character who waited molts later through the same topic.
- A Molt is never lost (README.md). When its task ends, won or lost, the Queen grants it; only the extra reward
  is gone. If the Four reach the papers first, Warriors still molt and Zoltan is a Champion.
- There is no level test. The second Molt tasks are given when Act 3 begins (STORY.md, "What starts each act").
- The Molt reads the task's quest bit, not the item, so the crystal is free to become a graft.

## What a Molt changes

| | First Molt | Second Molt |
|---|---|---|
| Caps | The path's skills open to Master; a Warrior's magic to Expert | The path's skills open to Grandmaster |
| Hit points per level | Warrior 10; Herald stays 4 | Warlord 12; Hierarch 5 |
| Spell points per level | Herald 4; Warrior stays 2 | Hierarch 5; Warlord stays 2 |
| Fire resistance | 30 | 40 |
| Crown graft, given (GRAFTS.md) | Warrior's Horns: +10 % hit points. Herald's Crest: +10 % spell damage, +20 spell points | Warlord's Horns: +20 % hit points, regeneration. Hierarch's Crest: +20 % spell damage, +40 spell points, spell point regeneration |
| Spell books | Expert books are on sale: Act 2 begins with the first character's Molt | Master and Grandmaster books are on sale from Act 3; a Grandmaster book needs a Hierarch to read it |
| Travel | The Hive Gate reaches the Supreme Temple of Baa: Baa tutors and quartermaster | |
| Training tier | 2 | 3 |

The new rates count for every level already gained: a level 12 Spawn with 83 hit points is a Warrior with 155,
and 170 with the Horns.

The look, as visual reference only (art is out of scope). The MM6 monsters already carry the names
(`assets_dev/worlds/mm6/models/actors.yml`):

| Class | Reference | Model and skin |
|---|---|---|
| Spawn | Devil Spawn, a walker | `mm6_demon.glb`, `demon_a` |
| Warrior | Devil Worker, a walker | `mm6_demon.glb`, `demon_b` |
| Warlord | Devil Warrior, a walker | `mm6_demon.glb`, `demon_c` |
| Herald | Devil Captain, a flyer | `mm6_wdm.glb`, `wdm_a` |
| Hierarch | Devil King, a flyer | `mm6_wdm.glb`, `wdm_c` |

Wings are a look; flight stays the Void spell Soar. A Molt must swap face, paperdoll body and voice together. Only the
Lich change does that today, in C++ (`party/Party.cpp:1157`). **New work (S)**: a script call that sets a
character's `character_data.txt` row.

## Teachers

Rank rules as coded, Standard rules:

- Skill level 4 for Expert, 7 for Master, 10 for Grandmaster (`rules/SkillRules.cpp:85`), within the class cap.
- Grandmaster Unarmed needs Dodging 10, and the two statistic rules above
  (`gameplay/MasteryTeacherDialog.cpp:350-456`).
- Prices are BALANCE.md's. They equal the engine's built-in table (`MasteryTeacherDialog.cpp:137`), which the MM6
  teachers' own lines quote (`npc_topic_text.txt` 1916, 1917, 1940, 1941).

| Teacher | Where | Skills | Expert | Master | Grandmaster |
|---|---|---|---|---|---|
| Talonmaster | Hive | Unarmed, Dodging, Armsmaster | 2,000 | 5,000 | 8,000 |
| | | Bodybuilding, Regeneration | 500 | 2,500 | 6,000 |
| Lorekeeper | Sweet Water | Learning | 2,000 | 5,000 | 8,000 |
| | | Meditation, Perception, Identify Monster | 500 | 2,500 | 6,000 |
| Baa tutors | Supreme Temple of Baa | Merchant | 2,000 | none | none |
| | | Identify Item, Disarm Trap, Alchemy | 500 | 2,500 | 6,000 |
| Flamekeeper | Hive | Hellfire | 1,000 | 4,000 | 8,000 |
| Broodwarden | Hive | Brood | 1,000 | 4,000 | 8,000 |
| Voidseer | Hive | Void | 1,000 | 4,000 | 8,000 |

- A teacher goes no higher than the pupil's class cap.
- The teacher of a skill sells the skill itself (Basic, 500 gold) and every rank. Nobody else sells it (README.md).
- The Baa tutors are reached by the Hive Gate from the First Molt. Until then Disarm Trap and Identify Item come
  only from the choice at hatching; Merchant and Alchemy wait, as the quartermaster does.
- The Fleshwright teaches nothing.

**One teacher, every rank.** Today a topic is one skill at one rank (`teacher_topics.txt`) and a person has six
topic slots (`npc.txt`, Event A to F). The new topic kind "teach the next rank of this skill" names only a skill
(**New work (S)**, also in HUB.md). It offers the selected character the next step: Basic if the skill is missing,
else the next rank. The existing `applySkillMasteryTraining` (`gameplay/MasteryTeacherDialog.cpp:627`) checks cap,
level, special requirements and gold. The row carries its prices, because the new schools have none built in. One
topic per skill means at most six skills a teacher; the Talonmaster has five.

## Training

Levelling is the Training house service, unchanged. Price = level x house value x class tier
(`items/PriceCalculator.cpp:376`); the level limit is per hall (`tables/HouseTable.cpp:781`). Values and limits are
BALANCE.md's.

| Where | Value | Level limit |
|---|---|---|
| Pit Warden, the Hive | 20 | None |
| Baa nests | 30 | `6d02` 15, `6t1` 30, `6t7` and `6t6` 60 |
| Fallen towns | 30 | New Sorpigal 15, Act 2 towns 30, Act 3 towns 45, Silver Cove, Free Haven and Castle Ironfist 60 |

At the Hive a level 12 Spawn pays 240 gold, a level 30 Warrior 1,200, a level 50 Warlord 3,000. The tier is a
hard-coded list of class names (`PriceCalculator.cpp:73`), so today all five classes would pay tier 1.
**New work (S)**: take the tier from the class's step.

## New engine work

| Item | Size | Where | Why |
|---|---|---|---|
| Race 12 (E3), five classes with the Parent column (E4), doll type 6 with a Gauntlets column (E5), three skills (E7) | S, S, S, M | IMPLEMENTATION.md | Listed there |
| `IsAtLeast` follows the parent chain | S, part of E4 | `tables/ClassSkillTable.cpp:839` | Kind and step alone take a Hierarch for a Warrior |
| Claw rules in the natural attack profile: the Talons' dice, Unarmed damage x (0, 1, 1, 2), recovery from 90 ticks less Unarmed from Expert | Part of E6 (M) | `gameplay/GameMechanics.cpp:1135, 1366, 1864` | They differ from the unarmed branch, which Monks keep |
| "Teach the next rank" topic kind | S | `gameplay/MasteryTeacherDialog.cpp:627`, `teacher_topics.txt` | One topic per skill, every rank |
| Training tier from the class step | S | `items/PriceCalculator.cpp:73` | New classes pay tier 1 otherwise |
| Set a character's body row from a script | S | `party/Party.cpp:1157` | The Molt's new look |

Fire resistance, the Molts, the hatching skills and the Crown grafts are script and data.

## Open questions

None.
