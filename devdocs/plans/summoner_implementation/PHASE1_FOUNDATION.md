# Summoner phase 1: the layer and the foundation (brief, 2026-12-10)

Repo /home/pjasicek/github/OpenYAMM. Read `AGENTS.md` (coding style, build and test rules, heavy jobs, stopping
processes), then [SUMMONER_IMPLEMENTATION.md](../SUMMONER_IMPLEMENTATION.md) (the decisions table is binding),
[CLASSES.md](../../hotn/CLASSES.md) "The Summoner", [GAME_MODES.md](../../GAME_MODES.md), and
[ARCANE_IMPLEMENTATION.md](../ARCANE_IMPLEMENTATION.md) phase 1: the Summoning school follows Arcane's touch points
(skill, ids, page, MAW lists), minus books and guilds. Never run git commands (no add, commit, stash, restore, reset).
Other sessions edit this tree too: never revert changes you did not make; if a file you need is mid-edit by someone
else (it does not build for reasons outside your work), stop and report.

## Goal

After this phase a new game can turn on the layer "Summoner class" in the Rules panel (Standard and MAW, party and
solo), create a Summoner, see the Summoning page with the spells of its mastery, train Summoning at a Fire guild,
be promoted along the Sorcerer line's quests, and save and load. Casting a Summoning spell is refused cleanly (phase 2
builds the pets). Without the layer, nothing changes: no class offered, no skill row in the tables, saves and co-op as
before.

## Work (code maps from the 2026-12-10 survey; verify each before editing)

1. **Layers in `RulesetOptions`** (`game/content/RulesetOptions.h:156-179`): a sorted `std::vector<std::string>
   layers` (ids). Save write/read (`game/maps/SaveGame.cpp:5750-5823`) behind a new `SaveVersionLayers = 215`
   (current 214; older saves read no layers). `rulesetOptionsValid` (`RulesetOptions.cpp:283`) accepts only layer
   ids that exist. `applyRulesetOptionIds` (`:261`) and `describeRulesetSelection` (`:297-322`): the id `summoner`.
   Co-op: the rules string (`game/coop/CoopCharacter.cpp:300-309`) carries the layers, and admission refuses a
   mismatch as it does solo/party (`:359`); raise `ProtocolVersion` (`game/coop/CoopProtocol.h:12`) if the encoding
   changes. Pause menu game section (`MainMenuScreen.cpp:54-125`) shows it read-only or not at all (a layer is fixed
   for a game, like the ruleset).
2. **Rules panel toggle** (`game/ui/screens/NewGameScreen.cpp` `drawRulesPanel` 2210-2520, `drawRulesSetting` 2179):
   a row "Summoner class" under a heading "Layers", offered for every ruleset. Text through `Engine::tr()`.
3. **The layer package and its patch pass.** `assets_dev/engine/layers/summoner/layer.yml`: id, name, description,
   and table patches in the exact format of `rulesets/<id>/ruleset.yml` (`game/content/RulesetDefinition.h:57-58`,
   applied in `game/data/GameDataLoader.cpp:5595`), plus `rulesets/<ruleset id>/` patch files applied only under that
   ruleset. The loader applies the active ruleset's patches, then each active layer's in id order. Find where the
   ruleset's data is (re)loaded for a new game or a load, and apply the layers there; a game without layers loads
   exactly as today. Keep it general (Doomfall and Rise of Baa will be layers), and small.
4. **The class line in the layer** (decisions table): `class_extra` rows 65-67 kind 21 (`Summoner`, `Conjurer`,
   `Archsummoner`); `class_multipliers` rows; `class_skills` columns (`appendColumns`) for the three classes and the
   `Summoning` row (`append`) with `-` for every other class; `class_starting_skills` (fixed: Summoning, Staff;
   choosable: Fire, Air, Water, Earth, Meditation, Learning, Identify Monster); `english/class.txt` rows with a short
   description each. MAW: the same through the layer's `rulesets/maw/` files where MAW's tables differ (MAW's
   `class_starting_skills` file, its `class_multipliers` form, `content/character_selection.yml` with
   `free_selection`). Character creation offers the Summoner on every continent and to every race that may be a
   Sorcerer (`character_selection.yml` `race_class_availability`, `new_game_continents[].available_class_ids`; Xeen's
   copies `rulesets/maw/worlds/xeen/new_game_continents.yml`, `assets_dev/worlds/xeen/data_tables/new_game_continents.yml`).
   The class icon `hud_x2/menus/classes/summoner.png`: copy the sorcerer's icon as a stand-in (phase 6 paints one).
5. **Code touch points for the new class** (survey list): `game/party/SkillData.cpp:51` `CanonicalClassNames` to 68
   and `DisplayClassNames`; `nextPromotionClassName` (`:522`) and `promotionClassNames` (`:644`);
   `PriceCalculator.cpp:73` tier (as the Sorcerer line); `Party.cpp:1267-1292` monster preferences (as the Sorcerer);
   `NewGameScreen.cpp:272-289` `startingCasterClassId` if it matters; MAW: `mawClassLine`
   (`MawClassRules.cpp:144`) maps the Summoner to the Sorcerer line wherever MAW branches on it (SP from Personality x2,
   final-class factors), `mawIsHybridClass`, `noMeditationAura`, `reservesNothing`; their tests.
6. **Skill 50 `Summoning`** (`SkillData.h`, `SkillData.cpp`: names array to 51, alias `summoning`, display "Summoning",
   magic sheet after Arcane; `SkillData.cpp:450`). Add it to the school lists Arcane joined (ARCANE_IMPLEMENTATION.md
   phase 1, verified 2026-12-10: `Party.cpp:506`, `SoloTalents.cpp:26`, `NewGameScreen.cpp:125`,
   `PartyCreationSheet.cpp:112`, `GameApplication.cpp:2993`, `NpcFollowerRuntime.cpp:287`, `ItemEnchantRuntime.cpp:277`,
   `GameplayQuickItems.cpp:969`, `OutdoorGameView.cpp:905`, `IndoorGameView.cpp:202`, `MasteryTeacherDialog.cpp:189/
   253/313`) only where a Summoner's school must appear; leave out item enchant and scroll lists (no Summoning items).
7. **Spells 144-154** (`SpellIds.h`, `SpellSchool.cpp` both directions), rows appended by the layer to `spells.txt`
   and `english/spells.txt` (and MAW's `spells_patch` form under `rulesets/maw/`), with the decisions table's names,
   placeholder costs and recovery (Standard: like Arcane's Novice to Grandmaster rows; MAW: like MAW's Arcane rows;
   phase 7 calibrates), Res none, no projectile objects. MAW "is a spell" checks: `MawCombatRules.cpp` 4146, 4343, 4999
   (helper 55-58) and `MawClassRules.cpp:1119` count 144-154 as spells. Cast routing (`PartySpellSystem.cpp`
   `resolveBackendSpellRule`): refuse 144-154 with a clear status ("The summoning fails", through `tr()`).
8. **Spellbook page** `SpellbookSchool::Summoning` appended after `Arcane` (`GameplayUiController.h:54-70`;
   `SpellbookUiLayout.cpp` arrays and switch, `.h:27`; `spellbook.yml` page, tab and eleven spell buttons). Art: copy
   the Arcane page, tab and spell icons under new names as stand-ins (`assets_dev/engine/icons_x2/`, 0644). The tab
   stacks after the fixed ten, as the racial pages do.
9. **Spells known by mastery.** A Summoner knows every Summoning spell whose level fits its mastery (N 1-3, E 4-6,
   M 7-10, G 11): wherever "known spells" are decided (the spellbook, the solo bar prefill `Party.cpp:10523`, quick
   cast), Summoning spells come from the mastery, not from books. No Summoning books or scrolls.
10. **Mastery training**: a Summoner can train Summoning at any guild or teacher that trains Fire Magic, at Fire's
    prices and skill-level rules (`MasteryTeacherDialog.cpp`, `HouseServiceRuntime.cpp`); nobody else can.
11. **Promotions.** Standard: the class-setting event path (`game/events/EventRuntime.cpp:597` family match, `:2508`
    read, `:3077` set) maps a kind-14 promotion onto a kind-21 member (step n of kind 14 set on a Summoner of step n-1:
    becomes kind 21 step n; the family match counts kind 21 as kind 14). Check every world's Sorcerer quests use that
    path: MM6 `Global_mm6_mmmerge.lua:247-250`, MM7 `Global_mm7_mmmerge.lua:791-835` (and the Lich event 846-847:
    a Summoner is not offered Lich), MM8 (Necromancer only: no Summoner promotion in MM8's own quests; state that in
    the plan), MM9 `mm9_common.lua:8-24`, Xeen `xeen_common.lua:99-125`. MAW: `rulesets/maw/data/promotions.yml`
    kind 21 with kind 14's bits (`MawClassRules::updatePromotions` 688-762), through the layer's MAW files if
    `promotions.yml` is a patchable table, else in code keyed by the layer.

## Tests and checks

- Unit tests (doctest) in a new `tests/SummonerLayerTests.cpp`: layer on/off table contents for Standard and MAW,
  class metadata (kind, steps, next promotion), skill 50 and spells 144-154 resolve, spells known by mastery, the
  promotion mapping, `RulesetOptions` layers round trip and validation, save round trip with and without layers, the
  co-op rules string.
- Scenarios in `tests/scenarios/summoner/` (examples in `tests/scenarios/arcane/`): new game with the layer in
  Standard and MAW, party and solo, a Summoner created, the Summoning page's known spells at Novice, a cast refused, a
  save and load; a game without the layer offers no Summoner.
- Build: `tools/heavy.sh 24 flock -x level_generation/projects/mm9r_common/locks/cmake_build.lock cmake --build build
  --target openyamm openyamm_unit_tests -j16`. Run focused unit tests while iterating, then the whole unit suite, the
  `tests/scenarios/arcane/`, `rulesets/` and `coop/` scenario sets (`tests/scenarios/README.md`), and report failures
  with their output; separate failures your change caused from ones it did not (check against the parent commit
  only by reading, never by git commands that change the tree).
- Localization: new C++ texts through `tr()`; table rows stay English.

## Report (under 400 words)

What works, file list, test results with counts, open points, and anything decided beyond the decisions table.
Update `SUMMONER_IMPLEMENTATION.md` "Progress" with a phase-1 entry in the style of ARCANE_IMPLEMENTATION.md.
