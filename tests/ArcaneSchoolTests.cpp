#include "doctest/doctest.h"

#include "engine/AssetFileSystem.h"
#include "engine/AssetScaleTier.h"
#include "game/content/RulesetDefinition.h"
#include "game/data/GameDataLoader.h"
#include "game/gameplay/GameMechanics.h"
#include "game/items/InventoryItemUseRuntime.h"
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
#include <tuple>
#include <vector>

// The Arcane school's foundation (docs/plans/arcane_implementation/PHASE1_FOUNDATION.md): skill, spell ids, tables,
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

    // Summoning (the Summoner layer) follows.
    CHECK_EQ(resolveMagicSkillName(LastArcaneSpellId + 1), std::optional<std::string>("Summoning"));
    const std::optional<std::pair<uint32_t, uint32_t>> range = spellIdRangeForMagicSkill("ArcaneMagic");
    REQUIRE(range.has_value());
    CHECK_EQ(range->first, FirstArcaneSpellId);
    CHECK_EQ(range->second, LastArcaneSpellId);
}

TEST_CASE("restored spells follow the original spells and keep their own books and scrolls")
{
    const OpenYAMM::Tests::RegressionGameData &data = gameData();
    constexpr std::array schools = {SpellbookSchool::Fire, SpellbookSchool::Spirit,
        SpellbookSchool::Light, SpellbookSchool::Dark};
    constexpr std::array<uint32_t, 7> ids = {163, 164, 165, 166, 167, 169, 170};
    constexpr std::array<uint32_t, 7> slots = {5, 7, 45, 46, 79, 96, 97};
    constexpr std::array mastery = {SkillMastery::Expert, SkillMastery::Expert, SkillMastery::Normal,
        SkillMastery::Normal, SkillMastery::Normal, SkillMastery::Normal, SkillMastery::Master};

    Character novice;
    novice.skills["DarkMagic"] = {"DarkMagic", 1, SkillMastery::Normal};
    novice.skills["SpiritMagic"] = {"SpiritMagic", 1, SkillMastery::Normal};
    CHECK(InventoryItemUseRuntime::checkSpellbookLearn(novice, 166) == SpellbookLearnCheck::CanLearn);
    CHECK(InventoryItemUseRuntime::checkSpellbookLearn(novice, 169) == SpellbookLearnCheck::CanLearn);
    CHECK(data.spellTable.findById(168) == nullptr);
    for (size_t i = 0; i < ids.size(); ++i)
    {
        const uint32_t id = ids[i];
        const uint32_t index = id - 163;
        CAPTURE(id);
        CHECK_EQ(spellTierSlot(id), slots[i]);
        CHECK(resolveMagicSkillName(id) == resolveMagicSkillName(slots[i]));
        const SpellbookSchoolUiDefinition *pPage = findSpellbookSchoolUiDefinitionForSpellId(id);
        REQUIRE(pPage != nullptr);
        REQUIRE_EQ(pPage->spellIds.size(), id == 167 ? 12u : 13u);
        CHECK(pPage->school == schools[index / 2]);
        CHECK_EQ(pPage->spellIds[11 + index % 2], id);
        CHECK_FALSE(spellbookSpellLayoutIdForSpell(id).empty());
        const SpellEntry *pSpell = data.spellTable.findById(id);
        REQUIRE(pSpell != nullptr);
        CHECK_EQ(pSpell->requiredMastery, mastery[i]);
        CHECK_EQ(data.itemTable.spellbookItemIdForSpell(id, "mm8"), std::optional<uint32_t>(2246 + index));
        CHECK_EQ(data.itemTable.spellbookItemIdForSpell(id, "mm7"), std::optional<uint32_t>(2254 + index));
        CHECK_EQ(data.itemTable.spellbookItemIdForSpell(id, "mm6"), std::optional<uint32_t>(2262 + index));
        const ItemDefinition *pOriginal = data.itemTable.get(2270 + index);
        REQUIRE(pOriginal != nullptr);
        for (const auto &[world, first, source] : {
                 std::tuple{"mm8", 2270u, 299u}, std::tuple{"mm7", 2278u, 1101u}, std::tuple{"mm6", 2286u, 1801u}})
        {
            CAPTURE(world);
            const ItemDefinition *pScroll = data.itemTable.get(first + index);
            const ItemDefinition *pTemplate = data.itemTable.get(source + slots[i]);
            REQUIRE(pScroll != nullptr);
            REQUIRE(pTemplate != nullptr);
            CHECK(pScroll->availableInWorld(world));
            CHECK_EQ(pScroll->equipStat, "Sscroll");
            CHECK_EQ(InventoryItemUseRuntime::scrollSpellId(*pScroll), std::optional<uint32_t>(id));
            CHECK_EQ(pScroll->iconName, pTemplate->iconName);
            CHECK_EQ(pScroll->spriteIndex, pTemplate->spriteIndex);
            CHECK_EQ(pScroll->value, pOriginal->value);
            CHECK(pScroll->randomTreasureWeights == pOriginal->randomTreasureWeights);
            CHECK_EQ(std::count_if(data.itemTable.entries().begin(), data.itemTable.entries().end(),
                [&](const ItemDefinition &item)
                {
                    return item.equipStat == "Sscroll" && item.mod1 == pScroll->mod1 && item.availableInWorld(world);
                }), 1);
        }
        CHECK(pOriginal->availableInWorld("mm9"));
        CHECK(pOriginal->availableInWorld("xeen"));
    }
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

TEST_CASE("MAW drops Arcane books like each world's Dark books and prices the merged books accordingly")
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
        // Party creation requests the first two books by spell and starting world.
        CHECK_EQ(items.spellbookItemIdForSpell(FirstArcaneSpellId + place, "xeen"),
            std::optional<uint32_t>(12433 + place));
        const std::array<std::pair<uint32_t, uint32_t>, 5> pairs = {std::pair(2202 + place, 488 + place),
            std::pair(2213 + place, 1290 + place), std::pair(2224 + place, Mm6Dark[place]),
            std::pair(10889 + place, 10989 + place), std::pair(12433 + place, 12989 + place)};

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

TEST_CASE("the arcane spellbook page heads the left tab column and names its eleven spells")
{
    const SpellbookSchoolUiDefinition *pArcane = findSpellbookSchoolUiDefinition(SpellbookSchool::Arcane);
    REQUIRE(pArcane != nullptr);
    CHECK_EQ(pArcane->firstSpellId, FirstArcaneSpellId);
    CHECK_EQ(pArcane->spellIds.size(), 11u);
    CHECK(pArcane->column == SpellbookTabColumn::Left);

    const SpellbookSchoolUiDefinition *pTimeStop = findSpellbookSchoolUiDefinitionForSpellId(LastArcaneSpellId);
    REQUIRE(pTimeStop != nullptr);
    CHECK(pTimeStop->school == SpellbookSchool::Arcane);

    CHECK_EQ(spellbookSpellLayoutId(SpellbookSchool::Arcane, 1), "SpellbookPageArcaneSpellMagicarrow");
    CHECK_EQ(spellbookSpellLayoutId(SpellbookSchool::Arcane, 11), "SpellbookPageArcaneSpellTimestop");
    CHECK(spellbookSpellLayoutId(SpellbookSchool::Arcane, 12).empty());
    CHECK_EQ(std::string(spellbookSchoolDisplayName(SpellbookSchool::Arcane)), "Arcane Magic");

    // Tab order: the right column top-down (Fire to Dark, the racial pages), then the left column (Arcane first).
    const std::array<SpellbookSchoolUiDefinition, SpellbookSchoolCount> &definitions = spellbookSchoolUiDefinitions();
    const std::array<SpellbookSchool, SpellbookSchoolCount> order = {
        SpellbookSchool::Fire, SpellbookSchool::Air, SpellbookSchool::Water, SpellbookSchool::Earth,
        SpellbookSchool::Spirit, SpellbookSchool::Mind, SpellbookSchool::Body, SpellbookSchool::Light,
        SpellbookSchool::Dark, SpellbookSchool::DarkElf, SpellbookSchool::Vampire, SpellbookSchool::Dragon,
        SpellbookSchool::Arcane, SpellbookSchool::Summoning, SpellbookSchool::Fury, SpellbookSchool::Runes,
        SpellbookSchool::Hellfire, SpellbookSchool::Void, SpellbookSchool::Brood, SpellbookSchool::Dominion};
    bool leftColumnReached = false;

    for (size_t place = 0; place < definitions.size(); ++place)
    {
        CHECK(definitions[place].school == order[place]);
        // Every left-column school comes after every right-column one.
        leftColumnReached = leftColumnReached || definitions[place].column == SpellbookTabColumn::Left;
        CHECK_EQ(definitions[place].column == SpellbookTabColumn::Left, leftColumnReached);
    }
}

TEST_CASE("spellbook tabs: the schools keep their places, the racial pages stack below, new schools go left")
{
    const auto tabsOf = [](std::vector<SpellbookSchool> schools)
    {
        return spellbookStandardTabs([schools](SpellbookSchool school)
            {
                return std::find(schools.begin(), schools.end(), school) != schools.end();
            });
    };
    const auto find = [](const std::vector<SpellbookSkinTab> &tabs, SpellbookSchool school) -> const SpellbookSkinTab *
    {
        for (const SpellbookSkinTab &tab : tabs)
        {
            if (tab.school == school)
            {
                return &tab;
            }
        }

        return nullptr;
    };
    const auto top = [&find](const std::vector<SpellbookSkinTab> &tabs, SpellbookSchool school)
    {
        const SpellbookSkinTab *pTab = find(tabs, school);
        return pTab != nullptr ? pTab->rect.y : -1.0f;
    };
    const auto isLeft = [&find](const std::vector<SpellbookSkinTab> &tabs, SpellbookSchool school)
    {
        const SpellbookSkinTab *pTab = find(tabs, school);
        return pTab != nullptr && pTab->rect.x == 0.0f && pTab->rect.width == 40.0f && pTab->rect.height == 35.0f;
    };

    // A Fire and Dark caster with the Vampire page: Fire and Dark at their places, Vampire in the first free place
    // after Dark's (the 10th), never on another tab.
    const std::vector<SpellbookSkinTab> vampire =
        tabsOf({SpellbookSchool::Fire, SpellbookSchool::Dark, SpellbookSchool::Vampire});
    REQUIRE_EQ(vampire.size(), 3u);
    CHECK_EQ(top(vampire, SpellbookSchool::Fire), doctest::Approx(2));
    CHECK_EQ(top(vampire, SpellbookSchool::Dark), doctest::Approx(2 + 8 * 39));
    CHECK_EQ(top(vampire, SpellbookSchool::Vampire), doctest::Approx(2 + 9 * 39));
    CHECK_EQ(vampire[0].rect.x, doctest::Approx(640 - 48));
    CHECK_EQ(vampire[0].rect.width, doctest::Approx(48));

    // Arcane goes to the left column's top; the racial pages stack on the right from the 10th place.
    const std::vector<SpellbookSkinTab> darkElf =
        tabsOf({SpellbookSchool::Arcane, SpellbookSchool::DarkElf, SpellbookSchool::Dragon});
    CHECK(isLeft(darkElf, SpellbookSchool::Arcane));
    CHECK_EQ(top(darkElf, SpellbookSchool::Arcane), doctest::Approx(2));
    CHECK_EQ(top(darkElf, SpellbookSchool::DarkElf), doctest::Approx(2 + 9 * 39));
    CHECK_EQ(top(darkElf, SpellbookSchool::Dragon), doctest::Approx(2 + 10 * 39));

    // A Summoner without Arcane: Summoning packs to the left column's top.
    const std::vector<SpellbookSkinTab> summoner =
        tabsOf({SpellbookSchool::Fire, SpellbookSchool::Air, SpellbookSchool::Summoning});
    REQUIRE_EQ(summoner.size(), 3u);
    CHECK(isLeft(summoner, SpellbookSchool::Summoning));
    CHECK_EQ(top(summoner, SpellbookSchool::Summoning), doctest::Approx(2));
    CHECK_EQ(top(summoner, SpellbookSchool::Air), doctest::Approx(2 + 39));

    // Both: Arcane above Summoning, one 35 tab apart, above the book's buttons (the Battle Orders button's top, 294).
    const std::vector<SpellbookSkinTab> both = tabsOf({SpellbookSchool::Arcane, SpellbookSchool::Summoning});
    REQUIRE_EQ(both.size(), 2u);
    CHECK_EQ(top(both, SpellbookSchool::Arcane), doctest::Approx(2));
    CHECK_EQ(top(both, SpellbookSchool::Summoning), doctest::Approx(2 + 35));
    CHECK(isLeft(both, SpellbookSchool::Summoning));

    // An ordinary caster: the left column stays empty.
    for (const SpellbookSkinTab &tab : tabsOf({SpellbookSchool::Spirit, SpellbookSchool::Mind, SpellbookSchool::Body}))
    {
        CHECK_EQ(tab.rect.x, doctest::Approx(640 - 48));
    }

    // Every page (a debug character): the right column's twelve fit at full pitch now that Arcane is on the left; the
    // left column holds Arcane and Summoning; no tab overlaps another.
    std::vector<SpellbookSchool> every;
    for (const SpellbookSchoolUiDefinition &definition : spellbookSchoolUiDefinitions())
    {
        every.push_back(definition.school);
    }
    const std::vector<SpellbookSkinTab> all = tabsOf(every);
    REQUIRE_EQ(all.size(), every.size());
    CHECK_EQ(top(all, SpellbookSchool::Dragon), doctest::Approx(2 + 11 * 39));
    CHECK(top(all, SpellbookSchool::Dragon) + 39.0f <= 480.0f);
    CHECK(isLeft(all, SpellbookSchool::Arcane));
    CHECK(isLeft(all, SpellbookSchool::Summoning));
    for (size_t index = 0; index < all.size(); ++index)
    {
        CHECK(all[index].school == every[index]);
        for (size_t other = index + 1; other < all.size(); ++other)
        {
            const SpellbookSkinRect &a = all[index].rect;
            const SpellbookSkinRect &b = all[other].rect;
            const bool overlap = a.x < b.x + b.width && b.x < a.x + a.width && a.y < b.y + b.height
                && b.y < a.y + a.height;
            CHECK_FALSE(overlap);
        }
        if (all[index].rect.x == 0.0f)
        {
            CHECK(all[index].rect.y + all[index].rect.height <= 294.0f);
        }
    }

    // No school at all: the Fire tab.
    const std::vector<SpellbookSkinTab> none = tabsOf({});
    REQUIRE_EQ(none.size(), 1u);
    CHECK(none[0].school == SpellbookSchool::Fire);
}
