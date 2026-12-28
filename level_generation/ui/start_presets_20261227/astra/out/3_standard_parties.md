# Standard ready-made parties

**Recommendation:** Give a new player one recommended party for their chosen continent, ready to edit and play. Five adventurers cover the essentials while leaving a sixth place for a discovered companion.

## 1. The Wayfarers

**Enroth (MM6), Antagarich (MM7), Chedian (MM9)**

*Explore confidently with two bows, a sturdy swordswoman, a treasure hunter and a complete pair of spellcasters.*

| Name | Race | Sex | Class | Attribute increases | Points spent | Two skill picks |
|---|---|---|---|---|---|---|
| Mara | Human | F | Knight | Might +6, Endurance +6, Accuracy +3 | 6+6+3 | Bow, Repair Item |
| Pip | Goblin | M | Thief | Might +4, Speed +6, Endurance +4, Accuracy +6 | 2+3+4+6 | Disarm Traps, Identify Item |
| Fen | Elf | M | Archer | Accuracy +12, Endurance +4, Intellect +2 | 6+8+1 | Spear, Perception |
| Ada | Human | F | Cleric | Personality +10, Endurance +5 | 10+5 | Spirit Magic, Merchant |
| Orren | Human | M | Sorcerer | Intellect +8, Endurance +7 | 8+7 | Air Magic, Water Magic |

**Why these five:** Mara and Fen shoot immediately after equipping their bows. Fen also has free Air Magic. Pip handles treasure and benefits from the Goblin's increased Disarm mastery cap. Ada starts with Body Magic and can learn Heal and Bless. Orren's free Fire Magic completes the three essential elemental schools.

**Weakness:** Pip cannot promote locally in Enroth. His starting class already supports Master Identify Item and, with his racial bonus, Grandmaster Disarm Traps. His combat progression suffers until the party travels. Orren is vulnerable early, and Ada is the only dedicated healer.

## 2. The Island Company

**Jadame (MM8)**

*Survive the islands with two strong melee fighters, a Dark Elf marksman and two advanced spellcasters.*

| Name | Race | Sex | Class | Attribute increases | Points spent | Two skill picks |
|---|---|---|---|---|---|---|
| Tomas | Human | M | Knight | Might +6, Endurance +6, Accuracy +3 | 6+6+3 | Bow, Repair Item |
| Brann | Minotaur | M | Minotaur | Might +8, Endurance +6, Accuracy +5 | 4+6+5 | Disarm Traps, Perception |
| Sera | Dark Elf | F | Dark Elf | Accuracy +8, Endurance +4, Intellect +3 | 4+8+3 | Fire Magic, Identify Item |
| Iona | Human | F | Priest | Personality +10, Endurance +5 | 10+5 | Spirit Magic, Merchant |
| Venn | Human | M | Necromancer | Intellect +8, Endurance +7 | 8+7 | Air Magic, Water Magic |

**Why these five:** Every member has a local promotion. Sera supplies the bow and Fire Magic that make this composition work. Venn starts with Dark Magic and can concentrate on travel magic. Brann brings free Spirit Magic as backup.

**Weakness:** Brann's Disarm stops at Master. Sera can eventually take over at Grandmaster after promotion, but must learn it separately. The party also has fewer ranged attackers than a dedicated missile party.

## What the parties cover

| Need | Wayfarers | Island Company |
|---|---|---|
| Early ranged damage | Mara, Fen, Orren | Tomas, Sera, Venn |
| Torch Light | Orren | Sera |
| Wizard Eye, Feather Fall | Fen, Orren | Venn |
| Water Walk, Town Portal, Fly, eventually Lloyd's Beacon | Orren | Venn |
| Healing and Bless | Ada | Iona, with Brann supporting Bless |
| Light Magic after promotion | Ada or Orren, subject to path | Iona |
| Disarm / Identify / Merchant | Pip / Pip / Ada | Brann / Sera / Iona |
| Repair / Perception | Mara / Fen | Tomas / Brann |

**Checked:** Starting equipment and the first two available spellbooks per selected school are granted into inventory (`GameApplication.cpp`, `SpellSchool.cpp`, both engine and MM9 `items.txt`). Include a short tip in the party description: **Equip your bows and read your Heal and Torch Light books.**

Travel spells require later books and training. Sorcerer needs promotion for Master Air and Water. Necromancer already has those mastery ceilings.

- **MM6:** Wizard, Master Wizard and High Priest provide local magical progression.
- **MM7:** Recommend the Light path for beginners who want advanced Light Magic.
- **MM8:** Priest can become Priest of Light while Necromancer becomes Lich.
- **MM9:** Scholar and Healer advance the two casters. Mercenary advances all three other Wayfarers. Rober's Magic in Lindisfarne sells Fly and Town Portal.

Checked against `Global_mm6_mmmerge.lua`, `Global_mm7_mmmerge.lua`, `Global_mm8_promotions.lua`, `mm9_common.lua`, `class_skills.txt`, `spells.txt` and `MM9_VENDOR_SHOP_INTEGRATION_GOAL.md`.

## The seven product decisions

These are my recommendations.

| Question | Decision and reason |
|---|---|
| One feature or two? | Two. **Ready-made party** beside the party roster. **Saved starts** on the continent screen. They serve different decisions. |
| What is saved? | Continent, ruleset, scenario, all rule options and preferences, Doomfall, party mode, ordered heroes with identities, voices, portraits, classes, attributes and chosen skills. This reproduces the player's decisions. |
| One click? | Restore the completed party screen, with a compact adventure summary and **Begin Adventure** focused. A mistaken selection remains reversible. Confirm before replacing an edited party. |
| Creation and management? | **Save start** beside Begin Adventure when complete. Suggest an editable name such as “Jadame · Iona's company”. Save immediately with that name if accepted. Rename, replace and delete from Saved starts, confirming destructive actions. |
| Missing content? | Reload the required ruleset and scenario, then validate every selection against current tables. Explain the first incompatibility by hero and choice. Preserve the original preset and offer editing where possible. Never silently substitute classes. |
| What to exclude? | Sharing, cloud sync, a build planner, generated compositions, saved equipment, fixed random seeds and another main-menu entry. |
| Worth building? | Ready-made parties, yes. Ship these two first. Add named local starts afterward if repeat players still want them. |

## Validation

I checked all ten builds against `character_selection.yml`, `character_data.txt`, `class_starting_stats.txt`, `class_starting_skills.txt`, `class_skills.txt` and `race_skills.yml`. Every row has an available portrait, two legal optional skills, valid race increments and exactly 15 points spent.

I also checked `bonusPoolForState`, `tryIncreaseStat`, `refreshSkillChoices` and `startingCasterClassId` in `NewGameScreen.cpp`, plus `ClassSkillTable.cpp` and `PartyCreationSheet.cpp`. Standard restricts the two caster families by continent. The other classes follow race availability.

Offer these compositions under Original and compatible Rise of Baa starts. Hide them for Mandate of the Hive. Give MAW separately balanced compositions.

## Three strongest recommendations

1. **Ship two carefully authored Standard parties**, with one appropriate recommendation per continent.
2. **Keep the sixth slot open** for recruitment and discovery.
3. **Restore saved starts into editable party creation**, retaining the continent and every intentional choice.

**Biggest doubt:** Whether named starts justify their maintenance cost once ready-made parties remove most repetitive creation work. I verified legality and progression from source and data only. Combat balance remains untested.