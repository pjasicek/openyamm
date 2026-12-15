# Arcane and Summoning school enchantments (brief, 2026-12-11)

Repo /home/pjasicek/github/OpenYAMM. User (2026-12-11): items have enchantments like "of Body Magic", "of Water
Magic"; Arcane and Summoning need the same, for parity. Artifacts and relics: not now.

## What exists

- `assets_dev/engine/data_tables/special_item_enchants.txt` rows "of Air/Body/Dark/Earth/Fire/Light/Mind/Spirit/Water
  Magic" ("Increases effect of all X spells"; Ring and Amulet columns 10/10, value 2000, level D). The game applies
  them in `game/items/ItemEnchantRuntime.cpp` (`SpecialItemEnchantKind::AirMagic` … `addHalfLearnedSkillBonus(member,
  "AirMagic")`: +half the trained skill level as a skill bonus). Kinds: `game/items/ItemEnchantTables.{h,cpp}`
  (name → kind mapping near line 330). Check also `assets_dev/engine/data_tables/SPCITEMS.TXT` (whether it is a second
  copy, a legacy source or unused) and every reader of the special enchant table.
- MAW patches the special enchant table (`assets_dev/engine/rulesets/maw/patches/special_item_enchants.txt`, values,
  levels, slots) and has its own item rules (`rulesets/maw/data/items.yml`, `game/rules/maw/MawItemData.*`, ITEMS.md
  section 4.2 referenced there; artifacts' `spell_bonus` gives the same half-skill bonus). Find how MAW rolls special
  enchants (pools, budgets, slot weights) so the new rows drop under MAW too with the same weight as the other schools.
- The Summoner's skill already reads its bonus (`SummonerPetRuntime.cpp`: `pSkill->level + member.skillBonus("Summoning")`);
  check every Arcane and Summoning number reads the effective skill (trained + bonus) where the other schools do
  (damage, durations, counts, the Summoner's pets and spells), and fix any that read only the trained level.

## Work

1. Two new special enchants, appended at the end of the table (saves store enchant ids: never insert or renumber):
   "of Arcane Magic" (Increases effect of all Arcane spells) and "of Summoning" (Increases effect of all Summoning
   spells), same slots, weights, value and level as the other school rows, in the engine table and in MAW's patch
   (with the values MAW gives its school rows). New kinds `ArcaneMagic`, `SummoningMagic` applying
   `addHalfLearnedSkillBonus` for `ArcaneMagic` / `Summoning` (use the skill ids the code uses).
2. Item names and descriptions (identify text, tooltip) through the same path as the other rows; the new texts through
   `tools/l10n.py` (drafts in every language as the 3.14 pass did).
3. Drops: random items, shops and treasure levels roll them like the other school enchants, in Standard and MAW (only
   where the class can use them is not a rule for the others: keep parity, no special filter).
4. Coordinate ids: another session (advanced classes, devdocs/plans/ADVANCED_CLASSES_IMPLEMENTATION.md) may add rows to
   the same table for its skills (Fury 51, Runes 52). Before appending, re-read the table and that plan; if it has
   claimed rows, take the next free ones and record the ids in the plan's coordination section and in the Summoner
   plan.
5. Tests: unit tests (the kinds parse, the half-skill bonus applies to Arcane and Summoning, an Arcane spell's damage
   and a pet's numbers rise with the bonus); a scenario each in Standard and MAW: an Arcane caster and a Summoner equip
   a ring of the new enchant and their effective skill and a number rise (`tests/scenarios/arcane/`,
   `tests/scenarios/summoner/`); a generation check that the new enchants appear in random rolls at a sane rate
   (compare with "of Fire Magic"). Unit suite, `arcane/`, `summoner/`, the item scenarios if any exist. Scenario
   suites from a private copy of the binary (other sessions relink).
6. Docs: SPELLBOOK_EXPANSION_STUDY.md / ARCANE_IMPLEMENTATION.md (Arcane), SUMMONER_IMPLEMENTATION.md Progress
   ("School enchantments"), CLASSES.md if it lists the Summoner's gear.

Never run git commands; never revert changes you did not make. Other agents are working on Summoner numbers
(`pets.yml`, solo_sim), monster targeting (world runtimes), co-op (`game/coop/`): stay out of those. Builds only via
`tools/heavy.sh 24 flock -x level_generation/projects/mm9r_common/locks/cmake_build.lock cmake --build build --target
openyamm openyamm_unit_tests -j16` (a SIGSEGV in a destructor after a build means stale objects: touch the struct's
header and rebuild); game runs through `tools/heavy.sh 6`. assets_dev files are hard-linked into mirrors: write a temp
file and rename, never edit in place.

## Report (under 250 words)

The new rows and ids, how they drop in each ruleset, any Arcane/Summoning number that ignored the bonus and was
fixed, test counts.
