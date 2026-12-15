# Summoner phase 4: the solo Command path and the Talents page (brief, 2026-12-10)

Repo /home/pjasicek/github/OpenYAMM. Read `AGENTS.md`, then [SUMMONER_IMPLEMENTATION.md](../SUMMONER_IMPLEMENTATION.md)
(decisions; the phase 1, 2, 3 and 5 progress entries: pets, the global orders, the spells, the pet HUD with its
bond-meter hook on the solo pet frame), [CLASSES.md](../../hotn/CLASSES.md) "Solo: the Command path" and "The Talents
page, for every path", [GAME_MODES.md](../../GAME_MODES.md) (talents are solo only; today MAW's solo run only),
[ARCHETYPES_BUILD.md](../../solo_action/ARCHETYPES_BUILD.md) and [solo HUD](../../solo_action/HUD.md). Never run git
commands. Other sessions edit this tree: never revert changes you did not make.

## Goal

A solo Summoner (MAW's solo run, as the other paths) can take the fourth path, Command, with its nine talents; the
Talents page works for four paths with tabs before the lock and one path after it; the bond meter on the solo pet
frame fills and Feeding Frenzy spends it.

## Code map (survey 2026-12-10; verify before editing)

- `assets_dev/engine/data_tables/talents.yml`: schema in its header (1-32); `paths: [arms, archery, arcana]` (57);
  the `rage:` block (63-71); **the action bar stores a talent by its position in the list: append new talents at the
  end of `talents:`, never insert** (comment 6-7).
- `game/rules/SoloTalents.{h,cpp}`: `enum class TalentTree` (h:22), skill lists (cpp:22-26), `parseTree` (57-76),
  the paths parse error (131-140), `soloTalentsActive` (391), `talentTreeMastery` (431-444), `talentPath` (447: the
  path is the first path tree with ranks; nothing stored), `hasRageBar` (459), `talentTreeName` (464-469),
  `talentLearnRefusal` (478-483, 490), `talentSkillShare` (613), `learnTalent` auto-places actives (528).
- Effects by talent id: `game/rules/maw/MawSoloTalents.cpp` (`passivePercent`), callers in `MawCombatRules.cpp`;
  actives in `useSoloTalent` (`game/gameplay/GameplayInteractionController.cpp:1495`).
- `game/ui/GameplaySoloTalentsPage.{h,cpp}`: `Trees` (72), columns (30-31, 116-145), card at x 594 on an 800 canvas
  (46), headers (315-330), the card text naming three paths (477), input (497+).
- Pet numbers and timers: `game/gameplay/SummonerPetRules.*`, `game/rules/SummoningSpellRules.*`, the pet record
  (`game/party/SummonedPetTypes.h`), the solo pet frame (`game/ui/GameplayPetHud.*` / `GameplaySoloHud`, phase 5).

## Work

0. **Pets must not block the view** (found in the phase 5 captures: an earth elemental Beast at its guard spot 150
   units in front of the party fills the screen). Move the Beast's spot ahead and to the side (start at about 300
   units out and 40° off the party's facing, the side away from the Fiend's spot; scale the distance with the pet's
   radius so big pets stand further), keep the Fiend's spot behind and to the other side, and let neither stand in the
   crosshair's line while idle (if a pet is within a narrow cone of the view, move it out). Change the rule in
   `SummonerPetRules` and CLASSES.md "How the pet behaves", update the scenarios that check the spots, and take a
   capture with the earth elemental and the Devil (solo and party) to show the view is clear.
1. **Path `command`**: `TalentTree::Command`, `paths: [arms, archery, arcana, command]`, its skill (Summoning) for
   `talentTreeMastery` and `talentSkillShare`, names and refusal texts (through `tr()`), offered only to a hero who has
   the Summoning skill (and only with the `summoner` layer). The nine talents of CLASSES.md, appended to `talents:` with
   icons (stand-ins from existing talent icons; phase 6 paints them), max ranks 3 except Bloodied Pact, Twin Bond (1).
2. **Effects** (MAW solo, where the other paths' effects live):
   - Pack Leader: pet HP and damage +5/10/15 % (in the pet scaling, so the body and the HUD agree);
   - Mark Prey: the hero's hit marks the monster for 5 s, the pets switch to it (an Attack order that ends with the
     mark) and deal +10/20/30 % to it;
   - Feeding Frenzy: an active with a **bond meter** (0-100: the pets' hits and the hits they take fill it, it drains
     out of combat like rage; numbers in `talents.yml` beside `rage:`): when full, the active gives the pets +50 %
     attack speed for 6/8/10 s. The meter draws on the solo pet frame's hook (phase 5) in the rage arc's look;
   - Bloodied Pact: Sacrifice Ally's cooldown resets when its blast kills;
   - Swift Return: summon cooldown −20/35/50 %;
   - Kinship: Spirit Link passes 10/15/20 % more;
   - Iron Hide: Bulwark +1/2/3 s, the taunting pet takes 10/20/30 % less;
   - Twin Bond: two pets from Master;
   - Last Stand: a killing blow on the hero kills a living pet instead, once every 5/4/3 minutes (saved cooldown).
3. **The Talents page for every path** (CLASSES.md): tabs across the top before the first rank (Arms, Archery, Arcana,
   Command when the hero can take it), one path's nine talents shown, free browsing; the first rank locks the path; after
   the lock only the chosen path (left, rows tall enough for their texts), the Any tree (right) and the keystones
   (below), no tabs; "Reset (free)" reopens browsing; the page opens on the path that suits the class (Command for a
   Summoner, Archery for an archer, Arcana for a caster, Arms otherwise). Gamepad and touch navigation as the page has
   today. Keep the page's look (Obsidian, the existing card).
4. **Solo bar**: Feeding Frenzy placed by `learnTalent` like other actives; the pet commands are already slots
   (phase 5).

## Tests

- Unit (`tests/SummonerCommandTests.cpp`): the path parse, offer and lock, each talent's number, the bond meter fill
  and drain, Last Stand's cooldown and save round trip, Twin Bond's cap.
- Scenarios `tests/scenarios/summoner/command_*.yml`: MAW solo Summoner takes Command, Pack Leader changes the pet's
  HP, Mark Prey retargets, Feeding Frenzy fills and fires, Last Stand saves the hero once; a non-Summoner is not
  offered Command; the page's tab and lock flow through the scripted UI tour (`debug.menu_input_tour_path`) with
  captures you read yourself.
- Regression: unit suite, `tests/scenarios/summoner/`, the solo talent scenarios (`rulesets/` maw_solo_*), `coop/`.
  Known failures before this work: arcane power draw (2), books (2), `standard_indoor`; rulesets
  `maw_solo_multishot_carnage_no_flinch`; `maw_endless_arena_level` flaky under load. The user's `settings.ini` has
  `unlimited_mana=true` under [debug] (not yours).
- Builds only via `tools/heavy.sh 24 flock -x level_generation/projects/mm9r_common/locks/cmake_build.lock cmake
  --build build --target openyamm openyamm_unit_tests -j16`.

## Report (under 400 words)

What works, captures (absolute paths), tests with counts, open points. Update `SUMMONER_IMPLEMENTATION.md` "Progress"
(phase 4), `ARCHETYPES_BUILD.md` (the fourth path) and CLASSES.md's Command table if a number changed.
