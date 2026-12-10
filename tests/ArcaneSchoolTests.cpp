#include "doctest/doctest.h"

#include "engine/AssetFileSystem.h"
#include "engine/AssetScaleTier.h"
#include "game/content/RulesetDefinition.h"
#include "game/data/GameDataLoader.h"
#include "game/gameplay/GameMechanics.h"
#include "game/party/SkillData.h"
#include "game/party/SpellIds.h"
#include "game/party/SpellSchool.h"
#include "game/tables/ItemTable.h"
#include "game/ui/HouseShopLedger.h"
#include "game/ui/SpellbookUiLayout.h"
#include "tests/RegressionGameData.h"

#include <algorithm>
#include <array>
#include <filesystem>
#include <optional>
#include <string>
#include <vector>

// The Arcane school's foundation (devdocs/plans/arcane_implementation/PHASE1_FOUNDATION.md): skill, spell ids, tables,
// damage type, spellbook page, books and scrolls.
namespace
{
using namespace OpenYAMM::Game;

const OpenYAMM::Tests::RegressionGameData &gameData()
{
    REQUIRE_MESSAGE(
        OpenYAMM::Tests::regressionGameDataLoaded(),
        OpenYAMM::Tests::regressionGameDataFailure().c_str());
    return OpenYAMM::Tests::regressionGameData();
}

constexpr uint32_t FirstArcaneSpellId = 133;
constexpr uint32_t LastArcaneSpellId = 143;
}

TEST_CASE("arcane damage is resisted by the average of the nine magic resistances, an immunity counting 200")
{
    MonsterDamageResistances immune = {200, 200, 200, 200, 200, 200, 200, 200, 200, 0};
    CHECK_EQ(arcaneResistanceFromMagicResistances(immune), 200);

    // Physical does not count; anything above 200 counts as 200.
    immune.physical = 200;
    immune.fire = 255;
    CHECK_EQ(arcaneResistanceFromMagicResistances(immune), 200);

    const MonsterDamageResistances mixed = {200, 0, 10, 20, 30, 40, 50, 60, 0, 150};
    CHECK_EQ(arcaneResistanceFromMagicResistances(mixed), (200 + 0 + 10 + 20 + 30 + 40 + 50 + 60 + 0) / 9);
    CHECK_EQ(arcaneResistanceFromMagicResistances(MonsterDamageResistances{}), 0);

    CHECK(GameMechanics::parseCombatDamageType("Arcane") == CombatDamageType::Arcane);
}

TEST_CASE("arcane magic is skill 49 and owns spells 133-143")
{
    CHECK_EQ(ArcaneMagicSkillId, 49u);
    CHECK_EQ(spellIdValue(SpellId::ArcaneMagicArrow), FirstArcaneSpellId);
    CHECK_EQ(spellIdValue(SpellId::ArcaneTimeStop), LastArcaneSpellId);

    for (uint32_t spellId = FirstArcaneSpellId; spellId <= LastArcaneSpellId; ++spellId)
    {
        CHECK_EQ(resolveMagicSkillName(spellId), std::optional<std::string>("ArcaneMagic"));
    }

    CHECK_FALSE(resolveMagicSkillName(LastArcaneSpellId + 1).has_value());
    const std::optional<std::pair<uint32_t, uint32_t>> range = spellIdRangeForMagicSkill("ArcaneMagic");
    REQUIRE(range.has_value());
    CHECK_EQ(range->first, FirstArcaneSpellId);
    CHECK_EQ(range->second, LastArcaneSpellId);
}

TEST_CASE("the arcane spells, class caps, books and scrolls are in the Standard tables")
{
    const OpenYAMM::Tests::RegressionGameData &data = gameData();
    const std::array<const char *, 11> names = {"Magic Arrow", "Force Wave", "Silence", "Arcane Mark", "Spell Reaver",
        "Arcane Missiles", "Warding Rune", "Power Draw", "Arcane Cage", "Mana Storm", "Time Stop"};

    for (uint32_t place = 0; place < names.size(); ++place)
    {
        const uint32_t spellId = FirstArcaneSpellId + place;
        const SpellEntry *pSpell = data.spellTable.findById(int(spellId));
        REQUIRE(pSpell != nullptr);
        CHECK_EQ(pSpell->name, names[place]);

        // One book per world (MM8 2202, MM7 2213, MM6 2224) and one scroll (2235), in spell order.
        CHECK_EQ(data.itemTable.spellbookItemIdForSpell(spellId, "mm8"), std::optional<uint32_t>(2202 + place));
        CHECK_EQ(data.itemTable.spellbookItemIdForSpell(spellId, "mm7"), std::optional<uint32_t>(2213 + place));
        CHECK_EQ(data.itemTable.spellbookItemIdForSpell(spellId, "mm6"), std::optional<uint32_t>(2224 + place));
        const ItemDefinition *pScroll = data.itemTable.get(2235 + place);
        REQUIRE(pScroll != nullptr);
        CHECK_EQ(pScroll->mod1, "S" + std::to_string(spellId));

        const ItemDefinition *pBook = data.itemTable.get(2202 + place);
        REQUIRE(pBook != nullptr);
        CHECK(houseShopLedgerSpellSchoolOf(*pBook) == std::optional<HouseShopLedgerCategory>(
            HouseShopLedgerCategory::ArcaneBooks));
        CHECK_EQ(houseShopLedgerSpellNumber(*pBook), std::optional<int>(int(spellId)));
    }

    // Random treasure: the Arcane books and scrolls drop like their Dark counterparts (MM8 books from 488, MM7 from
    // 1290, MM6 from 2006, MM8-picture scrolls from 388).
    const ItemDefinition *pArrowBook = data.itemTable.get(2202);
    const ItemDefinition *pReanimateBook = data.itemTable.get(488);
    const ItemDefinition *pArrowScroll = data.itemTable.get(2235);
    const ItemDefinition *pReanimateScroll = data.itemTable.get(388);
    REQUIRE(pArrowBook != nullptr);
    REQUIRE(pReanimateBook != nullptr);
    REQUIRE(pArrowScroll != nullptr);
    REQUIRE(pReanimateScroll != nullptr);
    CHECK(pArrowBook->randomTreasureWeights == pReanimateBook->randomTreasureWeights);
    CHECK(pArrowScroll->randomTreasureWeights == pReanimateScroll->randomTreasureWeights);
    CHECK(pArrowBook->randomTreasureWeights[3] > 0);

    CHECK_EQ(data.spellTable.findById(int(FirstArcaneSpellId))->requiredMastery, SkillMastery::Normal);
    CHECK_EQ(data.spellTable.findById(int(LastArcaneSpellId))->requiredMastery, SkillMastery::Grandmaster);
    CHECK(GameMechanics::spellCombatDamageType(FirstArcaneSpellId, &data.spellTable) == CombatDamageType::Arcane);

    CHECK_EQ(data.classSkillTable.getClassCap("ArchMage", "ArcaneMagic"), SkillMastery::Grandmaster);
    // The MM8 line's only way to Grandmaster (Necromancer -> Lich).
    CHECK_EQ(data.classSkillTable.getClassCap("Lich", "ArcaneMagic"), SkillMastery::Grandmaster);
    CHECK_EQ(data.classSkillTable.getClassCap("Wizard", "ArcaneMagic"), SkillMastery::Master);
    CHECK_EQ(data.classSkillTable.getClassCap("Sorcerer", "ArcaneMagic"), SkillMastery::Expert);
    CHECK_EQ(data.classSkillTable.getClassCap("Cleric", "ArcaneMagic"), SkillMastery::Normal);
    CHECK_EQ(data.classSkillTable.getClassCap("Knight", "ArcaneMagic"), SkillMastery::None);
}

TEST_CASE("MAW prices and drops the arcane books as their Dark counterparts; MM9's arcane books drop too")
{
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    REQUIRE(assetFileSystem.initialize(
        sourceRoot, sourceRoot / "assets_dev", OpenYAMM::Engine::AssetScaleTier::X1, "mm9"));
    std::vector<RulesetDefinition> rulesets;
    std::string error;
    REQUIRE_MESSAGE(loadAvailableRulesets(assetFileSystem, rulesets, error), error);
    const auto maw = std::find_if(rulesets.begin(), rulesets.end(),
        [](const RulesetDefinition &ruleset) { return ruleset.id == "maw"; });
    REQUIRE(maw != rulesets.end());
    GameDataLoader dataLoader = {};
    dataLoader.setActiveRuleset(*maw);
    const bool loaded = dataLoader.loadCommonForGameplay(assetFileSystem);
    // setActiveRuleset sets the skill names process-wide: Standard's go back for the tests that run later.
    setSkillDisplayNameOverrides(standardRulesetDefinition().skillNames);
    REQUIRE(loaded);
    const ItemTable &items = dataLoader.getItemTable();

    // The Dark book of the same place in each world copy (MM6 lists two rows of two Dark books: the first counts).
    constexpr std::array<uint32_t, 11> Mm6Dark = {2006, 2007, 2008, 2010, 2012, 2013, 2014, 2015, 2016, 2017, 2018};
    for (uint32_t place = 0; place < 11; ++place)
    {
        const std::array<std::pair<uint32_t, uint32_t>, 4> pairs = {std::pair(2202 + place, 488 + place),
            std::pair(2213 + place, 1290 + place), std::pair(2224 + place, Mm6Dark[place]),
            std::pair(10889 + place, 10989 + place)};

        for (const auto &[arcaneId, darkId] : pairs)
        {
            const ItemDefinition *pArcane = items.get(arcaneId);
            const ItemDefinition *pDark = items.get(darkId);
            REQUIRE(pArcane != nullptr);
            REQUIRE(pDark != nullptr);
            CAPTURE(arcaneId);
            CHECK(pArcane->randomTreasureWeights == pDark->randomTreasureWeights);

            if (arcaneId < 10000)
            {
                CHECK_EQ(pArcane->value, pDark->value);
            }
        }
    }

    // MAW's curve: Time Stop is priced as Souldrinker, the MM8 copies at twice the others below it.
    CHECK_EQ(items.get(2212)->value, 100000);
    CHECK_EQ(items.get(2202)->value, 200);
    CHECK_EQ(items.get(2224)->value, 100);
    // The sealed Arcane book after MAW's nine.
    REQUIRE(items.get(980) != nullptr);
    CHECK_EQ(items.get(980)->name, "Arcane Magic Book");

    // MM7's and MM6's Divine Intervention books come from the Breeding Zone and the Dragonsand obelisk treasure only
    // (DEVIATIONS.md #218); MM8's drops as in MAW.
    const std::array<int, 6> noWeights = {};
    CHECK(items.get(1289)->randomTreasureWeights == noWeights);
    CHECK(items.get(2005)->randomTreasureWeights == noWeights);
    CHECK_GT(items.get(487)->randomTreasureWeights[5], 0);
}

TEST_CASE("the arcane spellbook page comes after Dark and names its eleven spells")
{
    const SpellbookSchoolUiDefinition *pArcane = findSpellbookSchoolUiDefinition(SpellbookSchool::Arcane);
    REQUIRE(pArcane != nullptr);
    CHECK_EQ(pArcane->firstSpellId, FirstArcaneSpellId);
    CHECK_EQ(pArcane->spellCount, 11u);

    const SpellbookSchoolUiDefinition *pTimeStop = findSpellbookSchoolUiDefinitionForSpellId(LastArcaneSpellId);
    REQUIRE(pTimeStop != nullptr);
    CHECK(pTimeStop->school == SpellbookSchool::Arcane);

    CHECK_EQ(spellbookSpellLayoutId(SpellbookSchool::Arcane, 1), "SpellbookPageArcaneSpellMagicarrow");
    CHECK_EQ(spellbookSpellLayoutId(SpellbookSchool::Arcane, 11), "SpellbookPageArcaneSpellTimestop");
    CHECK(spellbookSpellLayoutId(SpellbookSchool::Arcane, 12).empty());
    CHECK_EQ(std::string(spellbookSchoolDisplayName(SpellbookSchool::Arcane)), "Arcane Magic");

    const std::array<SpellbookSchoolUiDefinition, 13> &definitions = spellbookSchoolUiDefinitions();
    size_t darkPlace = definitions.size();
    size_t arcanePlace = definitions.size();

    for (size_t place = 0; place < definitions.size(); ++place)
    {
        darkPlace = definitions[place].school == SpellbookSchool::Dark ? place : darkPlace;
        arcanePlace = definitions[place].school == SpellbookSchool::Arcane ? place : arcanePlace;
    }

    CHECK_EQ(arcanePlace, darkPlace + 1);
}

TEST_CASE("spellbook tabs: the schools keep their places, the racial pages stack below, a full column closes up")
{
    const auto tabsOf = [](std::vector<SpellbookSchool> schools)
    {
        return spellbookStandardTabs([schools](SpellbookSchool school)
            {
                return std::find(schools.begin(), schools.end(), school) != schools.end();
            });
    };
    const auto top = [](const std::vector<SpellbookSkinTab> &tabs, SpellbookSchool school)
    {
        for (const SpellbookSkinTab &tab : tabs)
        {
            if (tab.school == school)
            {
                return tab.rect.y;
            }
        }

        return -1.0f;
    };

    // A Fire and Dark caster with the Vampire page: Fire and Dark at their places, Vampire in the first free place
    // after Arcane's (the 11th), never on another tab.
    const std::vector<SpellbookSkinTab> vampire =
        tabsOf({SpellbookSchool::Fire, SpellbookSchool::Dark, SpellbookSchool::Vampire});
    REQUIRE_EQ(vampire.size(), 3u);
    CHECK_EQ(top(vampire, SpellbookSchool::Fire), doctest::Approx(2));
    CHECK_EQ(top(vampire, SpellbookSchool::Dark), doctest::Approx(2 + 8 * 39));
    CHECK_EQ(top(vampire, SpellbookSchool::Vampire), doctest::Approx(2 + 10 * 39));
    CHECK_EQ(vampire[0].rect.x, doctest::Approx(640 - 48));

    // The Dark Elf page alone takes the same place; with Arcane, Arcane keeps its own (the 10th).
    const std::vector<SpellbookSkinTab> darkElf =
        tabsOf({SpellbookSchool::Arcane, SpellbookSchool::DarkElf, SpellbookSchool::Dragon});
    CHECK_EQ(top(darkElf, SpellbookSchool::Arcane), doctest::Approx(2 + 9 * 39));
    CHECK_EQ(top(darkElf, SpellbookSchool::DarkElf), doctest::Approx(2 + 10 * 39));
    CHECK_EQ(top(darkElf, SpellbookSchool::Dragon), doctest::Approx(2 + 11 * 39));

    // Every page (a debug character): thirteen tabs close up, in order, the last ending inside the book.
    std::vector<SpellbookSchool> every;
    for (const SpellbookSchoolUiDefinition &definition : spellbookSchoolUiDefinitions())
    {
        every.push_back(definition.school);
    }
    const std::vector<SpellbookSkinTab> all = tabsOf(every);
    REQUIRE_EQ(all.size(), every.size());
    for (size_t index = 1; index < all.size(); ++index)
    {
        CHECK(all[index].rect.y > all[index - 1].rect.y);
    }
    CHECK(all.back().rect.y + all.back().rect.height <= 480.0f);

    // No school at all: the Fire tab.
    const std::vector<SpellbookSkinTab> none = tabsOf({});
    REQUIRE_EQ(none.size(), 1u);
    CHECK(none[0].school == SpellbookSchool::Fire);
}
