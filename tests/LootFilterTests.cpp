#include "doctest/doctest.h"
#include "game/gameplay/CombatLog.h"
#include "game/gameplay/GameplayLootFilter.h"
#include "game/party/Party.h"
#include "game/rules/LootFilter.h"
#include "game/rules/maw/MawItemFormulas.h"
#include "game/rules/maw/MawRules.h"
#include "game/tables/ItemTable.h"

#include <string>

using namespace OpenYAMM::Game;

// MAW's loot filter presets (level_generation/ui/maw_loot_progress_20261025, view A).
namespace
{
LootFilterFacts gear(LootFilterGroup group, int rarity, int itemLevel = 0)
{
    LootFilterFacts facts;
    facts.group = group;
    facts.rarity = rarity;
    facts.itemLevel = itemLevel;
    return facts;
}

LootFilterFacts kind(RulesetLootKind lootKind)
{
    LootFilterFacts facts;
    facts.kind = lootKind;
    return facts;
}

ItemDefinition definition(uint32_t itemId, const std::string &equipStat, const std::string &name)
{
    ItemDefinition result;
    result.itemId = itemId;
    result.equipStat = equipStat;
    result.name = name;
    result.value = 1000;
    return result;
}
}

TEST_CASE("loot filter presets: the rarity grid, the level rule and the kinds without rarity")
{
    const RulesetLootFilter regular = rulesetLootFilterWithPreset(RulesetLootFilterPreset::Regular);

    // Regular: Common and Uncommon weapons and armour to gold, Rare once 20 levels behind the party.
    CHECK(evaluateLootFilter(regular, gear(LootFilterGroup::Weapons, 1), 50) == LootFilterVerdict::Gold);
    CHECK(evaluateLootFilter(regular, gear(LootFilterGroup::Armour, 2), 50) == LootFilterVerdict::Gold);
    CHECK(evaluateLootFilter(regular, gear(LootFilterGroup::Weapons, 3, 31), 50) == LootFilterVerdict::Keep);
    CHECK(evaluateLootFilter(regular, gear(LootFilterGroup::Weapons, 3, 30), 50) == LootFilterVerdict::Gold);
    // An item without a level never meets the level rule.
    CHECK(evaluateLootFilter(regular, gear(LootFilterGroup::Weapons, 3, 0), 50) == LootFilterVerdict::Keep);
    CHECK(evaluateLootFilter(regular, gear(LootFilterGroup::Weapons, 4, 1), 50) == LootFilterVerdict::Keep);
    // Jewellery a step gentler: Common, and Uncommon once 20 behind.
    CHECK(evaluateLootFilter(regular, gear(LootFilterGroup::Jewellery, 1), 50) == LootFilterVerdict::Gold);
    CHECK(evaluateLootFilter(regular, gear(LootFilterGroup::Jewellery, 2, 40), 50) == LootFilterVerdict::Keep);
    CHECK(evaluateLootFilter(regular, gear(LootFilterGroup::Jewellery, 2, 30), 50) == LootFilterVerdict::Gold);
    CHECK_EQ(lootFilterCellText(RulesetLootFilterPreset::Regular, LootFilterGroup::Weapons, 3),
        "gold if 20+ levels below");
    CHECK_EQ(lootFilterCellText(RulesetLootFilterPreset::Regular, LootFilterGroup::Weapons, 2), "gold");
    CHECK_EQ(lootFilterCellText(RulesetLootFilterPreset::Regular, LootFilterGroup::Weapons, 4), "keep");

    // Legendary, Celestial and artifacts are never filtered, whatever their rarity.
    LootFilterFacts legendary = gear(LootFilterGroup::Weapons, 1);
    legendary.alwaysKept = true;
    CHECK(evaluateLootFilter(rulesetLootFilterWithPreset(RulesetLootFilterPreset::VeryStrict), legendary, 99)
        == LootFilterVerdict::Keep);

    // The kinds without rarity: Strict turns scrolls into gold, Very strict wands too; the player may flip them.
    const RulesetLootFilter strict = rulesetLootFilterWithPreset(RulesetLootFilterPreset::Strict);
    CHECK(evaluateLootFilter(strict, kind(RulesetLootKind::Scrolls), 1) == LootFilterVerdict::Gold);
    CHECK(evaluateLootFilter(strict, kind(RulesetLootKind::Wands), 1) == LootFilterVerdict::Keep);
    CHECK(evaluateLootFilter(rulesetLootFilterWithPreset(RulesetLootFilterPreset::VeryStrict),
              kind(RulesetLootKind::Wands), 1)
        == LootFilterVerdict::Gold);
    RulesetLootFilter potions = regular;
    potions.goldKinds |= 1u << unsigned(RulesetLootKind::Potions);
    CHECK(evaluateLootFilter(potions, kind(RulesetLootKind::Potions), 1) == LootFilterVerdict::Gold);
    CHECK(evaluateLootFilter(regular, kind(RulesetLootKind::Potions), 1) == LootFilterVerdict::Keep);

    // Off keeps everything; "stay on the ground" leaves a filtered drop where it fell.
    const RulesetLootFilter off = rulesetLootFilterWithPreset(RulesetLootFilterPreset::Off);
    CHECK(evaluateLootFilter(off, gear(LootFilterGroup::Weapons, 1), 99) == LootFilterVerdict::Keep);
    const RulesetLootFilter ground = rulesetLootFilterWithPreset(RulesetLootFilterPreset::Regular, true);
    CHECK(evaluateLootFilter(ground, gear(LootFilterGroup::Weapons, 1), 50) == LootFilterVerdict::Ground);
}

TEST_CASE("loot filter: MAW's old rarity threshold becomes the nearest preset (save 126)")
{
    CHECK(rulesetLootFilterFromLegacyRarity(0).preset == RulesetLootFilterPreset::Off);
    CHECK(rulesetLootFilterFromLegacyRarity(1).preset == RulesetLootFilterPreset::Soft);
    CHECK(rulesetLootFilterFromLegacyRarity(2).preset == RulesetLootFilterPreset::Regular);
    CHECK(rulesetLootFilterFromLegacyRarity(3).preset == RulesetLootFilterPreset::Strict);
    CHECK(rulesetLootFilterFromLegacyRarity(6).preset == RulesetLootFilterPreset::VeryStrict);
    CHECK(rulesetLootFilterFromLegacyRarity(3).turnsKindIntoGold(RulesetLootKind::Scrolls));
}

TEST_CASE("loot filter on a MAW drop: gold with a combat log line, or left greyed; the recent drops try presets")
{
    RulesetOptions options;
    options.preferences.lootFilter = rulesetLootFilterWithPreset(RulesetLootFilterPreset::Regular);
    MawRules rules(options, MawMapLevels{});
    Character member;
    member.level = 50;
    PartySeed seed;
    seed.members = {member, member};
    Party party;
    party.seed(seed);
    party.setRules(&rules.gameRules());
    CombatLog log;
    log.setRecording(true);
    bindCombatLog(&log);

    const ItemDefinition longsword = definition(1, "Weapon", "Longsword");
    InventoryItem uncommon;
    uncommon.objectDescriptionId = 1;
    uncommon.rulesetFields.lootRarity = uint8_t(MawRarity::Uncommon);
    uncommon.rulesetFields.dropLevel = 48;
    const FilteredLoot filtered = filterDroppedLoot(uncommon, longsword, &party, nullptr, nullptr);
    CHECK(filtered.verdict == LootFilterVerdict::Gold);
    CHECK_GT(filtered.gold, 0u);
    REQUIRE_EQ(log.entries().size(), 1u);
    CHECK(log.entries()[0].kind == CombatLogKind::Loot);
    CHECK_EQ(log.entries()[0].rarity, "Uncommon");
    CHECK_EQ(log.entries()[0].target, "Longsword");
    CHECK_EQ(log.entries()[0].amount, int(filtered.gold));
    CHECK(log.entries()[0].stages.empty());

    // An Epic sword stays; a legendary Common one too.
    InventoryItem epic = uncommon;
    epic.rulesetFields.lootRarity = uint8_t(MawRarity::Epic);
    CHECK(filterDroppedLoot(epic, longsword, &party, nullptr, nullptr).verdict == LootFilterVerdict::Keep);
    InventoryItem legendary = uncommon;
    legendary.rulesetFields.lootRarity = uint8_t(MawRarity::Common);
    legendary.rulesetFields.legendaryAffixId = 12;
    CHECK(filterDroppedLoot(legendary, longsword, &party, nullptr, nullptr).verdict == LootFilterVerdict::Keep);
    CHECK_EQ(log.entries().size(), 1u);

    // Every drop the filter could take is in the recent drops; Very strict would also have taken the Epic sword.
    const RecentLootDrops *pRecent = rules.gameRules().items.recentLootDrops();
    REQUIRE(pRecent != nullptr);
    REQUIRE_EQ(pRecent->drops().size(), 3u);
    const LootFilterTrial veryStrict =
        tryLootFilter(rulesetLootFilterWithPreset(RulesetLootFilterPreset::VeryStrict), pRecent->drops());
    CHECK_EQ(veryStrict.drops, 3u);
    CHECK_EQ(veryStrict.filtered, 2u);
    CHECK_EQ(tryLootFilter(rulesetLootFilterWithPreset(RulesetLootFilterPreset::Off), pRecent->drops()).filtered, 0u);

    // "Stay on the ground": the drop stays an item, marked for its grey outline; no gold, no log line.
    options.preferences.lootFilter = rulesetLootFilterWithPreset(RulesetLootFilterPreset::Regular, true);
    rules.setOptions(options);
    InventoryItem left = uncommon;
    const FilteredLoot leftResult = filterDroppedLoot(left, longsword, &party, nullptr, nullptr);
    CHECK(leftResult.verdict == LootFilterVerdict::Ground);
    CHECK_EQ(leftResult.gold, 0u);
    CHECK_EQ(left.rulesetFields.lootFiltered, 1);
    CHECK_EQ(log.entries().size(), 1u);

    // A selected category still applies with the rarity preset off.
    options.preferences.lootFilter = rulesetLootFilterWithPreset(RulesetLootFilterPreset::Off, true);
    options.preferences.lootFilter.goldKinds = 1u << unsigned(RulesetLootKind::Potions);
    rules.setOptions(options);
    party.modLootFilter.preset = RulesetLootFilterPreset::Custom;
    party.modLootFilter.rules.push_back({1u << unsigned(LootItemType::Potions), 1, 0, LootFilterAction::Gold});
    ItemDefinition potion = definition(2, "Bottle", "Red");
    potion.value = 100;
    InventoryItem red;
    red.objectDescriptionId = 2;
    CHECK(filterDroppedLoot(red, potion, &party, nullptr, nullptr, true).verdict == LootFilterVerdict::Ground);

    // A spellbook is never filtered; Standard has no filter.
    InventoryItem book;
    book.objectDescriptionId = 400;
    CHECK(filterDroppedLoot(book, definition(400, "Book", "Fire Bolt"), &party, nullptr, nullptr).verdict
        == LootFilterVerdict::Keep);
    Party standard;
    standard.seed(seed);
    CHECK(filterDroppedLoot(uncommon, longsword, &standard, nullptr, nullptr).verdict == LootFilterVerdict::Keep);
    bindCombatLog(nullptr);
}

TEST_CASE("recent loot drops keep the last 50")
{
    RecentLootDrops recent;

    for (int index = 0; index < 60; ++index)
    {
        recent.add({gear(LootFilterGroup::Weapons, 1), index, index});
    }

    REQUIRE_EQ(recent.drops().size(), RecentLootDrops::MaxDrops);
    CHECK_EQ(recent.drops().front().partyLevel, 10);
    CHECK_EQ(recent.drops().back().partyLevel, 59);
}

TEST_CASE("Sell trash picks plain gear, gear far below the party and gems")
{
    using G = LootFilterGroup;
    CHECK(isSellTrash(gear(G::Weapons, 1), 30));
    CHECK(isSellTrash(gear(G::Armour, 2), 30));
    CHECK_FALSE(isSellTrash(gear(G::Weapons, 3, 25), 30));
    CHECK(isSellTrash(gear(G::Weapons, 3, 20), 30));
    CHECK_FALSE(isSellTrash(gear(G::Armour, 4, 15), 30));
    CHECK(isSellTrash(gear(G::Armour, 4, 10), 30));
    CHECK_FALSE(isSellTrash(gear(G::Armour, 5, 1), 60));
    // An item without a level never goes by the level rules.
    CHECK_FALSE(isSellTrash(gear(G::Weapons, 3, 0), 60));

    CHECK(isSellTrash(gear(G::Jewellery, 1), 30));
    CHECK_FALSE(isSellTrash(gear(G::Jewellery, 2, 25), 30));
    CHECK(isSellTrash(gear(G::Jewellery, 2, 20), 30));
    CHECK_FALSE(isSellTrash(gear(G::Jewellery, 3, 15), 30));
    CHECK(isSellTrash(gear(G::Jewellery, 3, 10), 30));
    CHECK_FALSE(isSellTrash(gear(G::Jewellery, 4, 1), 60));

    CHECK(isSellTrash(kind(RulesetLootKind::Gems), 1));
    CHECK_FALSE(isSellTrash(kind(RulesetLootKind::Wands), 60));
    CHECK_FALSE(isSellTrash(kind(RulesetLootKind::Reagents), 60));

    LootFilterFacts kept = gear(G::Weapons, 1);
    kept.alwaysKept = true;
    CHECK_FALSE(isSellTrash(kept, 60));

    // Gear that raises a skill stays whatever its rarity and level (OY-1192); the loot filter spares it only when told.
    for (LootFilterFacts skilled : {gear(G::Weapons, 1), gear(G::Armour, 2), gear(G::Armour, 4, 10),
             gear(G::Jewellery, 1), gear(G::Jewellery, 3, 10)})
    {
        REQUIRE(isSellTrash(skilled, 60));
        const LootFilterVerdict plain =
            evaluateLootFilter(rulesetLootFilterWithPreset(RulesetLootFilterPreset::Strict), skilled, 60);
        skilled.skillBonus = true;
        CHECK_FALSE(isSellTrash(skilled, 60));
        CHECK(evaluateLootFilter(rulesetLootFilterWithPreset(RulesetLootFilterPreset::Strict), skilled, 60) == plain);
    }
}

TEST_CASE("loot filter: keep gear that raises a skill, under a preset and Custom rules")
{
    RulesetOptions options;
    options.preferences.lootFilter = rulesetLootFilterWithPreset(RulesetLootFilterPreset::VeryStrict);
    MawRules rules(options, MawMapLevels{});
    Character member;
    member.level = 50;
    PartySeed seed;
    seed.members = {member};
    Party party;
    party.seed(seed);
    party.setRules(&rules.gameRules());
    ItemDefinition ring = definition(1, "Ring", "Ring");
    const auto drop = [&](uint16_t enchantId)
    {
        InventoryItem item;
        item.objectDescriptionId = 1;
        item.standardEnchantId = enchantId;
        item.standardEnchantPower = 5;
        item.rulesetFields.lootRarity = uint8_t(MawRarity::Common);
        return filterDroppedLoot(item, ring, &party, nullptr, nullptr).verdict;
    };
    // Standard enchantment 17 is "of Alchemy", 1 "of Might" (standard_item_enchants.txt).
    CHECK(drop(17) == LootFilterVerdict::Gold);
    options.preferences.lootFilter.keepSkillBonuses = true;
    rules.setOptions(options);
    CHECK(drop(17) == LootFilterVerdict::Keep);
    CHECK(drop(1) == LootFilterVerdict::Gold);
    // Custom rules made from the preset keep the switch, and the trial counts no rule for a spared drop.
    options.preferences.lootFilter = lootFilterAsCustom(options.preferences.lootFilter);
    options.preferences.lootFilter.otherwise = LootFilterAction::Gold;
    rules.setOptions(options);
    CHECK(drop(17) == LootFilterVerdict::Keep);
    CHECK(drop(1) == LootFilterVerdict::Gold);
    RecentLootDrops recent;
    LootFilterFacts skilled = gear(LootFilterGroup::Jewellery, 1);
    skilled.type = LootItemType::Ring;
    skilled.skillBonus = true;
    recent.add({skilled, 50, 100});
    const LootFilterTrial trial = tryLootFilter(options.preferences.lootFilter, recent.drops());
    CHECK_EQ(trial.filtered, 0u);
    CHECK_EQ(trial.byOtherwise, 0u);
}

TEST_CASE("loot filter item types: weapons and body armour by skill, the other slots and kinds by equip stat")
{
    CHECK(lootItemType("Weapon", "Dagger") == LootItemType::Dagger);
    CHECK(lootItemType("Weapon2", "Sword") == LootItemType::Sword);
    CHECK(lootItemType("Weapon1or2", "Spear") == LootItemType::Spear);
    CHECK(lootItemType("Missile", "Bow") == LootItemType::Bow);
    CHECK(lootItemType("Missile", "Throwing") == LootItemType::Throwing);
    CHECK(lootItemType("Armor", "Plate") == LootItemType::Plate);
    CHECK(lootItemType("Shield", "Shield") == LootItemType::Shield);
    CHECK(lootItemType("Belt", "Misc") == LootItemType::Belt);
    CHECK(lootItemType("Ring", "Misc") == LootItemType::Ring);
    CHECK(lootItemType("WeaponW", "Misc") == LootItemType::Wands);
    CHECK(lootItemType("Herb", "Misc") == LootItemType::Reagents);
    // Blasters and books name no type.
    CHECK_FALSE(lootItemType("Weapon", "Blaster"));
    CHECK_FALSE(lootItemType("Book", "Misc"));

    CHECK((lootItemTypesOfGroup(LootFilterGroup::Weapons) & (1u << unsigned(LootItemType::Throwing))) != 0);
    CHECK((lootItemTypesOfGroup(LootFilterGroup::Weapons) & (1u << unsigned(LootItemType::Leather))) == 0);
    CHECK((lootItemTypesOfGroup(LootFilterGroup::Armour) & (1u << unsigned(LootItemType::Boots))) != 0);
    CHECK_EQ(lootItemTypesOfGroup(LootFilterGroup::Jewellery),
        (1u << unsigned(LootItemType::Ring)) | (1u << unsigned(LootItemType::Amulet)));
}

namespace
{
LootFilterFacts typed(LootItemType type, int rarity, int itemLevel = 0)
{
    LootFilterFacts facts;
    facts.type = type;
    facts.rarity = rarity;
    facts.itemLevel = itemLevel;

    if (type >= LootItemType::Wands)
    {
        facts.kind = RulesetLootKind(unsigned(type) - unsigned(LootItemType::Wands));
    }
    else
    {
        facts.group = type <= LootItemType::Throwing ? LootFilterGroup::Weapons
            : type <= LootItemType::Boots            ? LootFilterGroup::Armour
                                                     : LootFilterGroup::Jewellery;
    }

    return facts;
}
}

TEST_CASE("loot filter Custom: a preset becomes rules that decide every drop as the preset did")
{
    for (const RulesetLootFilterPreset preset : {RulesetLootFilterPreset::Off, RulesetLootFilterPreset::Soft,
             RulesetLootFilterPreset::Regular, RulesetLootFilterPreset::Strict, RulesetLootFilterPreset::VeryStrict})
    {
        for (const bool ground : {false, true})
        {
            RulesetLootFilter filter = rulesetLootFilterWithPreset(preset, ground);
            filter.goldKinds |= 1u << unsigned(RulesetLootKind::Gems);
            const RulesetLootFilter custom = lootFilterAsCustom(filter);
            REQUIRE(custom.preset == RulesetLootFilterPreset::Custom);
            CHECK(custom.otherwise == LootFilterAction::Keep);
            CHECK_LE(custom.rules.size(), RulesetLootFilterMaxRules);

            for (size_t type = 0; type < LootItemTypeCount; ++type)
            {
                for (int rarity = 1; rarity <= LootFilterRarityCount; ++rarity)
                {
                    for (const int itemLevel : {0, 5, 25, 35, 60})
                    {
                        const LootFilterFacts facts = typed(LootItemType(type), rarity, itemLevel);
                        INFO("preset ", int(preset), " type ", type, " rarity ", rarity, " level ", itemLevel);
                        CHECK(evaluateLootFilter(custom, facts, 60) == evaluateLootFilter(filter, facts, 60));
                    }
                }
            }
        }
    }

    // A Custom filter stays as it is.
    RulesetLootFilter custom = lootFilterAsCustom(rulesetLootFilterWithPreset(RulesetLootFilterPreset::Regular));
    custom.rules.push_back({1u << unsigned(LootItemType::Belt), 6, 0, LootFilterAction::Ground});
    CHECK(lootFilterAsCustom(custom) == custom);
}

TEST_CASE("loot filter Custom: the first rule that fits decides, then everything else")
{
    const auto bit = [](LootItemType type) { return 1u << unsigned(type); };
    RulesetLootFilter filter;
    filter.preset = RulesetLootFilterPreset::Custom;
    // Keep Epic and better daggers; every other belt or dagger to gold; Rare swords once 20 levels behind left on the
    // ground; scrolls to gold whatever their rarity.
    filter.rules = {
        {bit(LootItemType::Dagger), 6, 0, LootFilterAction::Keep},
        {bit(LootItemType::Belt) | bit(LootItemType::Dagger), 6, 0, LootFilterAction::Gold},
        {bit(LootItemType::Sword), 3, 20, LootFilterAction::Ground},
        {bit(LootItemType::Scrolls), 1, 0, LootFilterAction::Gold},
    };
    filter.rules[0].rarityAtMost = 6;
    filter.rules[0].action = LootFilterAction::Keep;
    // The first rule takes every dagger: order decides.
    CHECK(evaluateLootFilter(filter, typed(LootItemType::Dagger, 1), 50) == LootFilterVerdict::Keep);
    CHECK(matchingLootFilterRule(filter, typed(LootItemType::Dagger, 1), 50) == size_t(0));
    std::swap(filter.rules[0], filter.rules[1]);
    CHECK(evaluateLootFilter(filter, typed(LootItemType::Dagger, 1), 50) == LootFilterVerdict::Gold);
    CHECK(evaluateLootFilter(filter, typed(LootItemType::Belt, 6), 50) == LootFilterVerdict::Gold);
    // The level condition: only 20 or more levels below the party, never for an item without a level.
    CHECK(evaluateLootFilter(filter, typed(LootItemType::Sword, 3, 30), 50) == LootFilterVerdict::Ground);
    CHECK(evaluateLootFilter(filter, typed(LootItemType::Sword, 3, 31), 50) == LootFilterVerdict::Keep);
    CHECK(evaluateLootFilter(filter, typed(LootItemType::Sword, 3, 0), 50) == LootFilterVerdict::Keep);
    CHECK(evaluateLootFilter(filter, typed(LootItemType::Sword, 4, 1), 50) == LootFilterVerdict::Keep);
    // The kinds without rarity ignore the rule's rarity.
    CHECK(evaluateLootFilter(filter, typed(LootItemType::Scrolls, 3), 50) == LootFilterVerdict::Gold);
    // What no rule takes, and a weapon of no named type, gets "everything else".
    CHECK_FALSE(matchingLootFilterRule(filter, typed(LootItemType::Boots, 1), 50));
    filter.otherwise = LootFilterAction::Ground;
    CHECK(evaluateLootFilter(filter, typed(LootItemType::Boots, 1), 50) == LootFilterVerdict::Ground);
    LootFilterFacts blaster = gear(LootFilterGroup::Weapons, 1);
    CHECK(evaluateLootFilter(filter, blaster, 50) == LootFilterVerdict::Ground);
    // Legendary, Celestial and artifacts are kept whatever the rules say.
    LootFilterFacts legendary = typed(LootItemType::Belt, 6);
    legendary.alwaysKept = true;
    CHECK(evaluateLootFilter(filter, legendary, 50) == LootFilterVerdict::Keep);
    CHECK_FALSE(matchingLootFilterRule(filter, legendary, 50));

    // The trial counts the drops each rule decided; drops left on the ground pay no gold.
    RecentLootDrops recent;
    recent.add({typed(LootItemType::Belt, 2), 50, 100});
    recent.add({typed(LootItemType::Belt, 3), 50, 100});
    recent.add({typed(LootItemType::Boots, 1), 50, 100});
    recent.add({legendary, 50, 100});
    const LootFilterTrial trial = tryLootFilter(filter, recent.drops());
    CHECK_EQ(trial.drops, 4u);
    CHECK_EQ(trial.filtered, 3u);
    CHECK_EQ(trial.gold, 200);
    CHECK_EQ(trial.byRule[0], 2u);
    CHECK_EQ(trial.byOtherwise, 1u);
}

TEST_CASE("loot filter mod presets touch only opted-in random common loot")
{
    Party party;
    ItemDefinition sword = definition(1, "Weapon", "Blade");
    sword.skillGroup = "Sword";
    sword.value = 100;
    InventoryItem item;
    item.objectDescriptionId = 1;
    const auto verdict = [&](bool generated)
    {
        return filterDroppedLoot(item, sword, &party, nullptr, nullptr, generated).verdict;
    };
    CHECK(verdict(true) == LootFilterVerdict::Keep);
    party.modLootFilter.preset = RulesetLootFilterPreset::Custom;
    party.modLootFilter.rules.push_back({1, 1, 0, LootFilterAction::Gold});
    CHECK(verdict(false) == LootFilterVerdict::Keep);
    CHECK(verdict(true) == LootFilterVerdict::Gold);
    sword.rarity = ItemRarity::Relic;
    CHECK(verdict(true) == LootFilterVerdict::Keep);
    sword.rarity = ItemRarity::Common;
    sword.value = 0;
    CHECK(verdict(true) == LootFilterVerdict::Keep);
}
