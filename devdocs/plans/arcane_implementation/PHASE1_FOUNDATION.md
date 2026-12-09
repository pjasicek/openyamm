# Phase 1: the Arcane school's foundation (brief)

Read first: [plan](../ARCANE_IMPLEMENTATION.md), [code map](CODE_MAP.md), study
[sections 4 and 9](../SPELLBOOK_EXPANSION_STUDY.md), `AGENTS.md` (rules: heavy jobs through `tools/heavy.sh`, never
git add/commit/stash/reset, simple shell commands with absolute paths, scripts for multi-step work, C++ style).
Other sessions have uncommitted work in the tree (about 500 changed files, `house_data.txt`, `character_data.txt`,
languages...): edit shared files in place with exact edits, never rewrite or revert someone else's lines.

Goal of this phase: Arcane Magic exists as a tenth school everywhere a school appears, its eleven spells exist as
data with Standard and MAW numbers and texts, a character can learn the skill, read books, see the Arcane page in the
spellbook, and guilds of type "Arcane Guild" sell its books and teach the skill. Casting the new spells is phase 2:
here a cast of an Arcane spell may do nothing (or be refused cleanly with a status line); it must not crash.

## Work

1. **Skill.** `ArcaneMagic` appended to `CanonicalSkillNames` (id 49), aliases (`arcane`, `Arcane`, `Arcane Magic`),
   display name `trNoop("Arcane Magic")`, the magic skill-sheet group after Dark Magic. Extend every nine-school list
   in the code map (Party seedSpellSkillNames, SoloTalents CasterSkills, creation screens, isStarterMagicSkill,
   IndoorGameView legacy list, teacher costs: price Arcane like Light/Dark, item enchant and follower bonus lists
   where a per-school list exists). Event variables have no free slot: leave them, note it in the plan.
   Update `TechnologySkillTests.cpp`.
2. **Classes** (`class_skills.txt`, Standard): caps from study section 4 "How to make it a school": Grandmaster
   Archmage, Dark Archmage, Master Wizard; Master Wizard, Lich, Warlock, Arch Druid, Patriarch; Expert Sorcerer,
   Necromancer, Druid, Great Druid, Dark Elf, Warrior Mage, Master Archer; Normal Archer, the Cleric line, the Vampire
   line; none for the rest. Map these names to the table's real class columns (MM6/MM7/MM8 promotion names differ:
   read the header and choose the matching column for each line; report the mapping). No starting skill.
   `english/skill_des.txt` row: description plus N/E/M/GM lines in the MM style (what each mastery unlocks: Novice
   spells 1-4, Expert 5-7, Master 8-10, Grandmaster Time Stop; one line each). Race rules (`race_skills.yml`): none
   unless the table needs every skill listed.
3. **Spell ids** 133-143 in `SpellIds.h` (`MagicArrow`.. names prefixed as the file does), `SpellSchool.cpp` ranges,
   `requiredMasteryForSpell` works by position (check). `spells.txt` + `english/spells.txt` rows 133-143 with the
   Standard numbers below, damage type column `Arcane`, short names, a description and N/E/M/GM texts in the MM
   style, built from the study's effect column (numbers per mastery where they change). Sound, display and impact
   object ids: reuse existing violet/arcane objects where a projectile needs one (Magic Arrow and Arcane Missiles:
   find the object the `arcane_bolt` recipe binds to, or the closest existing spell object); phase 4 binds the real
   effects and sounds.

   | Id | Spell | Lv | SP N/E/M/GM | Recovery N/E/M/GM | Damage base + dice | Projectiles |
   |---|---|---|---|---|---|---|
   | 133 | Magic Arrow | 1 | 2/2/1/0 | 100/90/80/70 | 2 + 1-2 per point | 1 |
   | 134 | Force Wave | 2 | 3 | 100 | 0 + 1-1 per point | |
   | 135 | Silence | 3 | 3 | 100 | | |
   | 136 | Arcane Mark | 4 | 4 | 90 | | |
   | 137 | Spell Reaver | 5 | 10 | 100/100/90/80 | 2 + 1-2 | |
   | 138 | Arcane Missiles | 6 | 5 per missile (table value per missile) | 60 (the volley's time is added in phase 2) | 2 + 1-4 per missile | 3/3/5/7 |
   | 139 | Warding Rune | 7 | 10 | 150 | 0 + 1-6 | |
   | 140 | Power Draw | 8 | 15 | 100 | 10 + 1-6 | |
   | 141 | Arcane Cage | 9 | 20 | 120 | | |
   | 142 | Mana Storm | 10 | 30 | 110 | 10 + 1-5 | |
   | 143 | Time Stop | 11 | 50 | 500 (party play; solo play 20 is a phase-2 rule) | | |

   Mana Storm is a Master spell (level 10), Time Stop the Grandmaster spell. The study's tables are canonical where
   the review page's one-liners differ.
4. **Damage type.** `CombatDamageType::Arcane`, parsed from `Arcane`. Monster resistance for Arcane = sum of the nine
   magic columns (Fire, Air, Water, Earth, Mind, Spirit, Body, Light, Dark; not Phys) / 9, an immune column counting as
   200, then the ruleset's normal resistance step (Standard halving rolls; MAW divisor). Both world runtimes and MAW's
   `resistanceFor`. Unit test the average (an all-immune monster resists 200, a mixed one the mean). If playthrough
   statistics count damage by type with a fixed array, add Arcane there.
5. **MAW numbers** (study "MAW numbers" table): costs, delays, damage add + dice per point, in the MAW spell patches
   (check how `patches/spells.txt` is produced before editing; hand rows below the "Written by hand" marker) or
   `content/spells_patch.txt`; `MawDamageSpells` gets the damaging Arcane spells, `mawSpellCategory` a category for
   each (area spells as area). MAW class caps: an Arcane row in `class_skills.append.txt` / `.columns.txt` for MAW's
   classes (same idea as Standard: the Sorcerer line owns it; check MAW's class list), `skill_des` patch if MAW
   rewrites skill texts. Extend MAW's nine-school lists (MawClassRules, MawAuras, MawItemRules, MawSkillFormulas,
   MawSkillRules) where the new school must count; replace `/11` arithmetic with the school range functions where it
   would misread ids 133-143.
6. **Spellbook page.** `SpellbookSchool::Arcane` appended after `Dragon`; its page definition, display name, layout ids
   and the `spellbook.yml` entries: page art `sbar000`, icons `sbar01a/b`..`sbar11a/b`, tab `stard`/`staru`, centres
   from `level_generation/ui/arcane_school_20261207/mockup/page.json` (the study README in that folder explains them).
   Install the runtime x2 icons from that folder's `runtime_x2/` into the engine icon tier the way restored global
   icons are installed (AGENTS.md "Icons"; find the tool or the cook step that produces `.oytex`, lowercase names,
   0644). The page shows when a character has the skill, as the other schools do.
7. **Books and scrolls.** One spellbook item per Arcane spell per world (MM6, MM7, MM8: the guild stock takes the
   first Book for the house's world), item ids after the highest used id, `Mod1 = S<id>`, value and level like the
   same-position books of Light/Dark, a picture: reuse the existing book picture of the nearest school for now (note
   it in the plan; new pictures are phase 4). Scrolls: one per spell, generic scroll picture. MM9 sells books through
   `vendors.txt` `magic_school`: decide whether "All" includes Arcane and say so in the plan.
8. **Guild support in code.** House type "Arcane Guild": `isSpellbookHouseType`, `deriveOfferedSkillsForHouseType`
   (`ArcaneMagic`, `Learning`), `guildMagicSchools`, `resolveHouseServiceType`, no membership requirement, shop
   layout and ledger (an `ArcaneBooks` category). Make guild stock use `spellIdRangeForMagicSkill` instead of
   `school*11+n+1` so a tenth school needs no arithmetic. A `house_rules.txt` "Spellbook shops" rule for an Initiate
   Arcane guild (up to spell 7) and a full one (up to 11), with new rule ids; report them (phase 5 uses them).
9. **Localization.** New player-visible C++ strings through trNoop/tr; table texts stay English. Follow
   devdocs/LOCALIZATION.md for whether templates must be regenerated now (if `tools/l10n.py` has a check that CI runs,
   make it pass).

## Checks

- Build: `tools/heavy.sh 24 cmake --build build --target openyamm openyamm_unit_tests -j16` (one build at a time; see
  AGENTS.md and memory notes on build races: if a layout crash appears after header edits, touch the header and
  rebuild).
- Unit tests for the new pieces plus the existing suites that touch skills, spells, houses and MAW
  (`./build/tests/openyamm_unit_tests --test-case='*pattern*'`); then the whole unit suite once at the end.
- One headless scenario that starts a new game in Standard and one in MAW (an existing scenario is fine) to prove the
  tables load; a new scenario (tests/scenarios/arcane/) that gives a character Arcane Magic, a book, learns the spell
  and checks the spellbook page lists it, if the scenario steps allow it (look at tests/scenarios/README.md).
- At the end, update the plan's phase 1 status with what was done, the files, the class mapping, the new item, rule
  and spell ids, and anything left or decided. Do not commit.
