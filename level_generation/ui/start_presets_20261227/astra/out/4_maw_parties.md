# MAW ready-made parties

**I would ship two five-member parties.** One teaches MAW through familiar classes. The other showcases what makes MAW different. Both leave room for a sixth adventurer.

## 1. The Trail Wardens — Recommended

*Two bows, a sturdy shield and a dedicated healer. Explore safely while you learn how MAW works.*

| Name | Race / sex | Class | Role | Attribute spending | Two skill picks |
|---|---|---|---|---|---|
| Borin | Dwarf M | Knight | Tank | Might +14, Endurance +16 | Shield, Body Building |
| Torak | Minotaur M | Ranger | Melee, traps | Might +16, Endurance +6, Accuracy +1 | Leather Armor, Disarm Traps |
| Sira | Dark Elf F | Archer | Ranged damage | Accuracy +14, Endurance +4 | Spear, Leather Armor |
| Elara | Human F | Cleric | Healing, protection | Personality +10, Endurance +4, Speed +1 | Spirit Magic, Meditation |
| Alden | Human M | Sorcerer | Elemental damage, utility | Personality +8, Endurance +6, Speed +1 | Water Magic, Identify Item |

**First steps.** Teach Borin Cover at a training hall. Have Elara learn Heal and Bless from her starting books. Let Alden handle elemental auras as he learns them.

**Weakness.** Elara carries most of the healing responsibility. Both casters are vulnerable, and the party lacks advanced Light and Dark magic initially.

**Why these races?** Dwarves receive Shield and Bodybuilding bonuses, Minotaurs receive Axe, and Dark Elves receive Bow and Spear. These reinforce skills the characters actually start with.

## 2. The Ashen Covenant — Discover MAW

*Four MAW-exclusive classes turn sword blows, elemental magic and stolen life into a fighting force.*

| Name | Race / sex | Class | Role | Attribute spending | Two skill picks |
|---|---|---|---|---|---|
| Hilda | Dwarf F | Seraphim | Shield tank | Might +14, Endurance +16 | Shield, Plate Armor |
| Varek | Minotaur M | Death Knight | Melee, secondary tank | Might +16, Endurance +6, Accuracy +1 | Water Magic (Frost), Body Magic (Blood) |
| Mira | Human F | Shaman | Healing, melee support | Personality +10, Endurance +4, Speed +1 | Spirit Magic, Body Magic |
| Kael | Dark Elf M | Dark Elf | Bow, exploration | Accuracy +14, Endurance +4 | Disarm Traps, Identify Item |
| Lyra | Elf F | Elementalist | Elemental damage | Personality +6, Endurance +4, Intellect +2 | Air Magic, Water Magic |

**First steps.** Teach Hilda Cover and then Body Magic for healing on melee hits. Let Mira learn Heal. Explain that Lyra learns additional spells through combat and Varek unlocks his through mastery.

**Weakness.** More mechanics to understand, one bow, fragile Elementalist and considerably less spare healing mana. Bless reserves 75% of a starting Shaman's mana against 25% of a Cleric's, before Enlightenment. I would label this party **Experienced**.

## What I checked

Every row spends exactly **15 points**. The tables show actual attribute increases.

| Race | Point calculation |
|---|---|
| Dwarf | 7 Might + 8 Endurance |
| Minotaur | 8 Might + 6 Endurance + 1 Accuracy |
| Dark Elf | 7 Accuracy + 8 Endurance |
| Human healer | 10 Personality + 4 Endurance + 1 Speed |
| Human Sorcerer | 8 Personality + 6 Endurance + 1 Speed |
| Elf | 6 Personality + 8 Endurance + 1 Intellect |

- **Creation legality.** Checked all ten combinations against `NewGameScreen.cpp`, `PartyCreationSheet.cpp`, `ClassSkillTable.cpp`, `character_data.txt`, MAW's `character_selection.yml`, `race_skills.yml`, and the merged starting-stat, starting-skill and skill-cap tables. Both picks per member are selectable. MAW Knights already receive Plate. Rangers already receive Bow.
- **Attributes.** `MawClassRules.cpp` counts Personality twice for caster mana. `MawSkillRules.cpp` uses the higher of Personality and Intellect for spell damage. This explains the unconventional Sorcerer.
- **Roles.** `CLASSES_SPELLS_SPEC.md`, `MawCombatRules.cpp`, `MawSkillRules.cpp`, `MawAuras.cpp` and `MawSpellRules.cpp` support the proposed specializations. Cover requires training and intercepts attacks probabilistically. Auras reserve mana and suspend when their holder falls unconscious.

## Difficulty, size and solo

**My recommendation is Normal, Free progression, Original scenario, no challenge or Doomfall modifiers.** Suggest these settings without changing an existing selection.

MAW's `ruleset.yml` describes Normal as beginner-friendly. `BALANCE_MODEL.md` and `MawBalanceModel.cpp` support its gentler monster health and damage. Normal also removes bosses, so advertise MAW difficulty as the next step.

Five members cover tanking, healing, ranged damage, elemental damage and exploration. `solo_sim/CURVE_RESULTS.md` uses a five-member reference and finds the early game particularly difficult for solo characters.

**No introductory solo preset.** Keep Open party, Solo run and Lone hero explicit. `GAME_MODES.md` documents their different recruitment and talent rules. A saved start must preserve that distinction.

## Saved starts

| Decision | Recommendation | Reason |
|---|---|---|
| One feature or two? | Ready-made Parties on party creation. Saved Starts on continent selection. | Beginners and repeat players have different needs. |
| Contents | Continent, ruleset, scenario, every rules option and preference, Doomfall, one-hero mode, ordered heroes, portraits, voices, names, classes, stats and picks. | Reproduce the complete setup. |
| Launch | Fill the party screen. Require Begin Adventure. | Protect permanent choices and accidental starts. |
| Creation | Save Start beside Begin Adventure when ready. Suggest an editable name such as “Enroth · MAW · Borin”. | Avoid mandatory typing. |
| Management | Rename, Save As, confirm replacement and deletion. Protect built-ins. | Preserve deliberate edits. |
| Missing content | Keep the entry, explain each dependency failure and disable launching until valid. | Silent substitutions can ruin a build. |
| Exclusions | No sharing service, character planner, automatic mod activation, equipment snapshots or main-menu changes. | Keep maintenance small. |

`NewGameOptions.h`, `RulesetOptions.h` and `GameApplication.cpp` already separate creation choices from fresh-session initialization. Reuse that boundary. Apply presets through normal creation validation, with localized, controller- and touch-accessible actions. Confirm replacing an edited party.

## Three strongest recommendations

1. Ship the Trail Wardens first, with a short explanation of Cover, Heal and aura reservation.
2. Keep built-in parties independent of continent and difficulty wherever the active tables permit them.
3. Save complete named starts locally, including continent, with one final Begin Adventure confirmation.

**Biggest doubt:** Custom saved starts may still be too niche to justify a management interface. Ready-made parties solve a much larger problem immediately.

Read-only investigation completed. No files changed or game runs started. Creation legality was checked against source and data, but these exact parties remain untested in combat.