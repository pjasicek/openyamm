#include "doctest/doctest.h"
#include "game/gameplay/HouseServiceRuntime.h"
#include "game/items/ItemEnchantRuntime.h"
#include "game/items/PriceCalculator.h"
#include "game/party/Party.h"
#include "game/rules/CraftingRules.h"
#include "game/rules/GameRules.h"
#include "game/rules/ItemRules.h"
#include "game/rules/SkillRules.h"
#include "game/rules/maw/MawCharacterSheet.h"
#include "game/rules/maw/MawCombatFormulas.h"
#include "game/rules/maw/MawCraftingData.h"
#include "game/rules/maw/MawItemData.h"
#include "game/rules/maw/MawItemRules.h"
#include "game/rules/maw/MawRules.h"
#include "game/rules/maw/MawSkillFormulas.h"
#include "game/rules/maw/MawTexts.h"
#include "game/tables/HouseTable.h"
#include "game/tables/ItemTable.h"
#include "tests/RegressionGameData.h"

#include <algorithm>
#include <cmath>
#include <filesystem>
#include <fstream>
#include <iterator>
#include <map>
#include <memory>
#include <set>
#include <sstream>
#include <string>

using namespace OpenYAMM::Game;

// The economy, progression and item rows of the MAW 37601b87 sync (docs/maw/UPSTREAM_SYNC_37601b87.md: E1-E3,
// P1, P2, P4, C6, I3, I4, I6, I7).
namespace
{
std::string readSource(const std::string &relativePath)
{
    std::ifstream input(std::filesystem::path(OPENYAMM_SOURCE_DIR) / relativePath);
    std::ostringstream text;
    text << input.rdbuf();
    return text.str();
}

RulesetOptions austerity()
{
    RulesetOptions options;
    options.challengeMode = RulesetChallengeMode::Austerity;
    return options;
}

std::unique_ptr<MawRules> craftingRules()
{
    MawItemData items;
    MawCraftingData crafting;
    std::string error;
    REQUIRE_MESSAGE(items.loadFromYaml(readSource("assets_dev/engine/rulesets/maw/data/items.yml"), error), error);
    REQUIRE_MESSAGE(
        crafting.loadFromYaml(readSource("assets_dev/engine/rulesets/maw/data/crafting.yml"), error), error);
    return std::make_unique<MawRules>(RulesetOptions{}, MawMapLevels{}, items, MawPromotionData{}, crafting);
}

const ItemDefinition &baseItem(const MawRules &rules, const std::string &equipStat)
{
    for (const ItemDefinition &definition : OpenYAMM::Tests::regressionGameData().itemTable.entries())
    {
        const MawBaseItem *pBase = rules.itemData().baseItem(definition.itemId);

        if (pBase != nullptr && definition.equipStat == equipStat && !pBase->twoHanded)
        {
            return definition;
        }
    }

    FAIL("no base item " << equipStat);
    static const ItemDefinition None;
    return None;
}

InventoryItem plainItem(const ItemDefinition &definition, uint32_t craftSeed)
{
    InventoryItem item;
    item.objectDescriptionId = definition.itemId;
    item.width = definition.inventoryWidth;
    item.height = definition.inventoryHeight;
    item.rulesetFields.dropLevel = 1;
    item.rulesetFields.craftSeed = craftSeed;
    return item;
}

InventoryItem material(uint32_t itemId, uint16_t power = 0)
{
    InventoryItem result;
    result.objectDescriptionId = itemId;
    result.width = 1;
    result.height = 1;
    result.standardEnchantPower = power;
    return result;
}

CraftingContext craftingContext()
{
    const OpenYAMM::Tests::RegressionGameData &gameData = OpenYAMM::Tests::regressionGameData();
    CraftingContext result;
    result.pItemTable = &gameData.itemTable;
    result.pStandardEnchantTable = &gameData.standardItemEnchantTable;
    result.pSpecialEnchantTable = &gameData.specialItemEnchantTable;
    result.pPotionEffects = &gameData.mergedPotionSettingTable.effects();
    result.ownerLevel = 200;
    return result;
}

Character member(const std::string &name)
{
    Character character;
    character.name = name;
    character.className = "Knight";
    character.level = 20;
    character.maxHealth = 100;
    character.health = 100;
    return character;
}

Party partyOf(MawRules &rules, std::vector<Character> members)
{
    PartySeed seed;
    seed.members = std::move(members);
    Party party;
    party.seed(seed);
    party.setRules(&rules.gameRules());
    return party;
}

void setTotalLevel(MawRules &rules, double level)
{
    MawGameState state;
    state.continentLevels[0] = level;
    rules.setState(state);
}

uint32_t firstItemId(const ItemTable &table, const std::string &equipStat)
{
    for (const ItemDefinition &definition : table.entries())
    {
        if (definition.equipStat == equipStat && definition.value > 0)
        {
            return definition.itemId;
        }
    }

    return 0;
}
}

TEST_CASE("Austerity shops charge a flat identify and repair price by the party's level and best Merchant (E1)")
{
    MawRules rules(austerity(), MawMapLevels{});
    setTotalLevel(rules, 100);
    const ItemRules &items = rules.gameRules().items;
    const HouseEntry shop = {};

    // No Merchant: 100^1.75 = 3162.3.
    Character plain = member("Plain");
    Party party = partyOf(rules, {plain});
    REQUIRE(items.shopServicePrice(party, shop, true).has_value());
    CHECK_EQ(*items.shopServicePrice(party, shop, true), 3162);
    CHECK_EQ(*items.shopServicePrice(party, shop, false), 3162);

    // The best Merchant counts: Grandmaster 10, (1 - 0.5) x 0.99^10 = 0.4522, whoever else is in the party. Glamour
    // does not count.
    Character merchant = member("Merchant");
    merchant.skills["Merchant"] = {"Merchant", 10, SkillMastery::Grandmaster};
    Character novice = member("Novice");
    novice.skills["Merchant"] = {"Merchant", 3, SkillMastery::Normal};
    novice.glamourMastery = SkillMastery::Grandmaster;
    novice.glamourPower = 20;
    Party traders = partyOf(rules, {novice, merchant});
    CHECK_EQ(*items.shopServicePrice(traders, shop, true), 1430);
    CHECK_EQ(mawAusterityMerchantFactors(traders).service, doctest::Approx(0.5 * std::pow(0.99, 10)));

    // A Merchant learned with no level (or a level from items without the skill) gives nothing.
    Character itemsOnly = member("Items");
    itemsOnly.skills["Merchant"] = {"Merchant", 0, SkillMastery::Expert};
    CHECK_EQ(mawAusterityMerchantFactors(partyOf(rules, {itemsOnly})).service, doctest::Approx(1));

    // A new game's level 0 prices at level 1.
    setTotalLevel(rules, 0);
    CHECK_EQ(*items.shopServicePrice(party, shop, true), 1);

    // Other modes and Standard keep PriceCalculator's prices.
    MawRules normal(RulesetOptions{}, MawMapLevels{});
    CHECK_FALSE(normal.gameRules().items.shopServicePrice(party, shop, true).has_value());
    CHECK_FALSE(normal.gameRules().items.shopSellPrice(party, shop, 1000).has_value());
    CHECK_FALSE(standardItemRules().shopServicePrice(party, shop, false).has_value());
    CHECK_FALSE(standardItemRules().shopSellPrice(party, shop, 1000).has_value());
}

TEST_CASE("Austerity shops pay the price without Merchant times the best Merchant's factor, at most the value (E2)")
{
    MawRules rules(austerity(), MawMapLevels{});
    const ItemRules &items = rules.gameRules().items;
    HouseEntry shop = {};
    shop.priceMultiplier = 1.5f;

    // No Merchant: value / (1.5 + 2).
    Party plain = partyOf(rules, {member("Plain")});
    CHECK_EQ(*items.shopSellPrice(plain, shop, 1000), 285);

    // Expert 5: 1.5 x 1.01^5 = 1.5765, so 1000 / (3.5 / 1.5765) = 450.
    Character merchant = member("Merchant");
    merchant.skills["Merchant"] = {"Merchant", 5, SkillMastery::Expert};
    Party traders = partyOf(rules, {merchant});
    CHECK_EQ(*items.shopSellPrice(traders, shop, 1000), 450);
    CHECK_EQ(mawAusterityMerchantFactors(traders).sale, doctest::Approx(1.5 * std::pow(1.01, 5)));

    // Grandmaster 50 would pay more than the value: the value.
    merchant.skills["Merchant"] = {"Merchant", 50, SkillMastery::Grandmaster};
    CHECK_EQ(*items.shopSellPrice(partyOf(rules, {merchant}), shop, 1000), 1000);
}

TEST_CASE("Austerity prices reach the shop's identify, repair and sell screens; Standard's stay (E1-E3)")
{
    REQUIRE(OpenYAMM::Tests::regressionGameDataLoaded());
    const OpenYAMM::Tests::RegressionGameData &gameData = OpenYAMM::Tests::regressionGameData();
    const uint32_t ringId = firstItemId(gameData.itemTable, "Ring");
    const uint32_t armorId = firstItemId(gameData.itemTable, "Armor");
    REQUIRE(ringId != 0);
    REQUIRE(armorId != 0);
    HouseEntry shop = {};
    shop.type = "Armor Shop";
    shop.priceMultiplier = 1.5f;

    MawRules rules(austerity(), MawMapLevels{});
    setTotalLevel(rules, 100);
    Character merchant = member("Merchant");
    merchant.skills["Merchant"] = {"Merchant", 10, SkillMastery::Grandmaster};
    Party party = partyOf(rules, {merchant});
    party.setItemTable(&gameData.itemTable);
    party.setItemEnchantTables(&gameData.standardItemEnchantTable, &gameData.specialItemEnchantTable);
    party.addGold(100000);

    InventoryItem ring;
    ring.objectDescriptionId = ringId;
    ring.width = 1;
    ring.height = 1;
    ring.identified = false;
    REQUIRE(party.member(0)->addInventoryItemAt(ring, 0, 0));
    InventoryItem armor;
    armor.objectDescriptionId = armorId;
    armor.width = 2;
    armor.height = 3;
    armor.identified = true;
    armor.broken = true;
    REQUIRE(party.member(0)->addInventoryItemAt(armor, 2, 0));

    // The same price for a ring at a magic shop as for armour at an armour shop.
    HouseEntry magicShop = shop;
    magicShop.type = "Magic Shop";
    std::string status;
    int gold = party.gold();
    CHECK(HouseServiceRuntime::tryIdentifyInventoryItem(party, gameData.itemTable, gameData.standardItemEnchantTable,
        gameData.specialItemEnchantTable, magicShop, 0, 0, 0, status, nullptr, 0, nullptr));
    CHECK_EQ(gold - party.gold(), 1430);
    gold = party.gold();
    CHECK(HouseServiceRuntime::tryRepairInventoryItem(party, gameData.itemTable, gameData.standardItemEnchantTable,
        gameData.specialItemEnchantTable, shop, 0, 2, 0, status, nullptr, 0, nullptr));
    CHECK_EQ(gold - party.gold(), 1430);

    // The sale: the item's value / 3.5 x 2.5 x 1.01^10, at most the value; the haggling speaks as to no Merchant.
    const InventoryItem *pArmor = party.member(0)->inventoryItemAt(2, 0);
    REQUIRE(pArmor != nullptr);
    REQUIRE_FALSE(pArmor->broken);
    const ItemDefinition &armorDefinition = *gameData.itemTable.get(armorId);
    const int value = PriceCalculator::itemValue(
        *pArmor, armorDefinition, &gameData.standardItemEnchantTable, &gameData.specialItemEnchantTable);
    REQUIRE_GT(value, 0);
    const int expected = std::min(value, int(value / (3.5 / (2.5 * std::pow(1.01, 10)))));
    CHECK_EQ(HouseServiceRuntime::sellPrice(party, gameData.itemTable, gameData.standardItemEnchantTable,
                 gameData.specialItemEnchantTable, shop, *pArmor, 0),
        expected);
    const std::string hover = HouseServiceRuntime::buildSellHoverText(party, gameData.itemTable,
        gameData.standardItemEnchantTable, gameData.specialItemEnchantTable, shop, *pArmor, 0);
    CHECK_NE(hover.find(std::to_string(expected)), std::string::npos);

    // A world's resale cap still holds.
    HouseEntry capped = shop;
    capped.resaleCapPercent = 10;
    CHECK_EQ(HouseServiceRuntime::sellPrice(party, gameData.itemTable, gameData.standardItemEnchantTable,
                 gameData.specialItemEnchantTable, capped, *pArmor, 0),
        std::max(1, value / 10));

    // MAW's other modes: PriceCalculator's sale, by MAW's merchant value.
    MawRules normal(RulesetOptions{}, MawMapLevels{});
    party.setRules(&normal.gameRules());
    CHECK_EQ(HouseServiceRuntime::sellPrice(party, gameData.itemTable, gameData.standardItemEnchantTable,
                 gameData.specialItemEnchantTable, shop, *pArmor, 0),
        PriceCalculator::itemSellingPrice(party.member(0), *pArmor, armorDefinition, 1.5f,
            &gameData.standardItemEnchantTable, &gameData.specialItemEnchantTable, 0, 100));
}

TEST_CASE("Austerity auto-mastery: a raise past 3, 6 or 9 gives the next mastery, one step a raise (P1, P2)")
{
    MawRules rules(austerity(), MawMapLevels{});
    const SkillRules &skills = rules.gameRules().skills;
    Character knight = member("Knight");

    // Novice reaching 4 learns Expert; a raise to 3 does nothing.
    knight.skills["Sword"] = {"Sword", 3, SkillMastery::Normal};
    CHECK(skills.afterSkillRaised(knight, "Sword", nullptr).empty());
    CHECK(knight.findSkill("Sword")->mastery == SkillMastery::Normal);
    knight.skills["Sword"].level = 4;
    CHECK_NE(skills.afterSkillRaised(knight, "Sword", nullptr).find("learned"), std::string::npos);
    CHECK(knight.findSkill("Sword")->mastery == SkillMastery::Expert);

    // One step per raise: a Novice at 10 becomes Expert, the next raise Master, the one after Grandmaster.
    knight.skills["Axe"] = {"Axe", 10, SkillMastery::Normal};
    skills.afterSkillRaised(knight, "Axe", nullptr);
    CHECK(knight.findSkill("Axe")->mastery == SkillMastery::Expert);
    knight.skills["Axe"].level = 11;
    skills.afterSkillRaised(knight, "Axe", nullptr);
    CHECK(knight.findSkill("Axe")->mastery == SkillMastery::Master);
    knight.skills["Axe"].level = 12;
    skills.afterSkillRaised(knight, "Axe", nullptr);
    CHECK(knight.findSkill("Axe")->mastery == SkillMastery::Grandmaster);

    // Every skill, magic and the misc skills too.
    knight.skills["Perception"] = {"Perception", 7, SkillMastery::Expert};
    skills.afterSkillRaised(knight, "Perception", nullptr);
    CHECK(knight.findSkill("Perception")->mastery == SkillMastery::Master);

    // A respec's remembered mastery does not come back by itself: the remembered rank stays untouched.
    knight.skills["Mace"] = {"Mace", 2, SkillMastery::Normal};
    knight.rulesetState.rememberedMasteries["Mace"] = SkillMastery::Master;
    CHECK(skills.afterSkillRaised(knight, "Mace", nullptr).empty());
    CHECK(knight.findSkill("Mace")->mastery == SkillMastery::Normal);
    CHECK(knight.rulesetState.rememberedMasteries.contains("Mace"));

    // Other modes: no auto-mastery.
    MawRules normal(RulesetOptions{}, MawMapLevels{});
    Character other = member("Other");
    other.skills["Sword"] = {"Sword", 4, SkillMastery::Normal};
    normal.gameRules().skills.afterSkillRaised(other, "Sword", nullptr);
    CHECK(other.findSkill("Sword")->mastery == SkillMastery::Normal);
}

TEST_CASE("Austerity auto-mastery stops at the class's limit (P1)")
{
    REQUIRE(OpenYAMM::Tests::regressionGameDataLoaded());
    const ClassSkillTable &classSkills = OpenYAMM::Tests::regressionGameData().classSkillTable;
    MawRules rules(austerity(), MawMapLevels{});
    const SkillRules &skills = rules.gameRules().skills;
    Character knight = member("Knight");

    // A skill the Knight learns only to Novice or Expert.
    std::string limited;
    SkillMastery cap = SkillMastery::None;

    for (const char *pSkill : {"Dagger", "Bow", "Staff", "Spear", "Mace", "Axe", "LeatherArmor", "Learning", "Perception",
             "Merchant", "RepairItem", "IdentifyItem", "Bodybuilding", "Meditation", "Alchemy", "DisarmTraps"})
    {
        const SkillMastery skillCap = classSkills.getEffectiveCap(knight.className, knight.raceId, pSkill);

        if (skillCap == SkillMastery::Normal || skillCap == SkillMastery::Expert)
        {
            limited = pSkill;
            cap = skillCap;
            break;
        }
    }

    REQUIRE_FALSE(limited.empty());
    knight.skills[limited] = {limited, cap == SkillMastery::Normal ? 4u : 7u, cap};
    CHECK(skills.afterSkillRaised(knight, limited, &classSkills).empty());
    CHECK(knight.findSkill(limited)->mastery == cap);
}

TEST_CASE("Austerity has no regeneration boosts (P4)")
{
    CHECK_EQ(mawRegenerationMultiplier(false, false, false), doctest::Approx(8));
    CHECK_EQ(mawRegenerationMultiplier(true, false, false), doctest::Approx(4));
    CHECK_EQ(mawRegenerationMultiplier(false, true, false), doctest::Approx(2));
    CHECK_EQ(mawRegenerationMultiplier(true, true, false), doctest::Approx(1));
    CHECK_EQ(mawRegenerationMultiplier(false, false, true), doctest::Approx(1));
    CHECK_EQ(mawRegenerationMultiplier(true, true, true), doctest::Approx(1));
}

TEST_CASE("Austerity's bare hands deal 5 % more melee damage per trained Unarmed rank (C6)")
{
    MawRules rules(austerity(), MawMapLevels{});
    MawRules normal(RulesetOptions{}, MawMapLevels{});
    Character monk = member("Monk");
    monk.skills["Unarmed"] = {"Unarmed", 10, SkillMastery::Normal};
    CHECK_EQ(mawBareHandedMultiplier(rules, monk), doctest::Approx(1.5));
    CHECK_EQ(mawBareHandedMultiplier(normal, monk), doctest::Approx(1));

    // Unarmed 10 at Might 13 (no flat effect): the row 4 x 10 = 40, x 1.013 = 40.52, x 1.5 = 60.78, rounded 61.
    ItemTable items;
    CHECK_EQ(mawCombatRows(normal, monk, items, {13, 0, 0}).meleeMinimumDamage, 40);
    const CharacterCombatRows rows = mawCombatRows(rules, monk, items, {13, 0, 0});
    CHECK_EQ(rows.meleeMinimumDamage, 61);
    CHECK_EQ(rows.meleeMaximumDamage, 61);

    // Might multiplies the row first and the bonus the result; only the engine's own Might effect stays out of it
    // (Might 200: ((40 + effect) x 1.2 - effect) x 1.5 + effect).
    const int mightEffect = mawStatEffect(200);
    REQUIRE_GT(mightEffect, 0);
    CHECK_EQ(mawCombatRows(normal, monk, items, {200, 0, 0}).meleeMinimumDamage, int((40 + mightEffect) * 1.2));
    CHECK_EQ(mawCombatRows(rules, monk, items, {200, 0, 0}).meleeMinimumDamage,
        int(std::round(((40 + mightEffect) * 1.2 - mightEffect) * 1.5)) + mightEffect);

    // The trained level only: item bonuses do not count.
    monk.itemSkillBonuses["Unarmed"] = 10;
    CHECK_EQ(mawBareHandedMultiplier(rules, monk), doctest::Approx(1.5));

    // Anything in a hand, an untrained Unarmed or a dragon: none.
    Character armed = monk;
    armed.equipment.mainHand = 1;
    CHECK_EQ(mawBareHandedMultiplier(rules, armed), doctest::Approx(1));
    Character shielded = monk;
    shielded.equipment.offHand = 1;
    CHECK_EQ(mawBareHandedMultiplier(rules, shielded), doctest::Approx(1));
    Character broken = armed;
    broken.equipmentRuntime.mainHand.broken = true;
    CHECK_EQ(mawBareHandedMultiplier(rules, broken), doctest::Approx(1.5));
    Character untrained = member("Untrained");
    CHECK_EQ(mawBareHandedMultiplier(rules, untrained), doctest::Approx(1));
    Character dragon = monk;
    dragon.raceId = 5;
    CHECK_EQ(mawBareHandedMultiplier(rules, dragon), doctest::Approx(1));
}

TEST_CASE("Austerity's Unarmed popup states the bare-handed bonus and its multiplier now (C6)")
{
    MawTextData texts;
    std::string error;
    REQUIRE_MESSAGE(texts.loadFromYaml(readSource("assets_dev/engine/rulesets/maw/data/texts.yml"), error), error);
    MawRules rules(austerity(), MawMapLevels{}, {}, {}, {}, texts);
    MawRules normal(RulesetOptions{}, MawMapLevels{}, {}, {}, {}, texts);
    Character monk = member("Monk");
    monk.skills["Unarmed"] = {"Unarmed", 10, SkillMastery::Normal};
    Party party = partyOf(rules, {monk});
    const std::string description =
        rules.gameRules().skills.skillTooltip(party, *party.member(0), "Unarmed", {}).description;
    CHECK_NE(description.find("Bare-handed (nothing in either hand)"), std::string::npos);
    CHECK_NE(description.find("x1.50"), std::string::npos);

    Party normalParty = partyOf(normal, {monk});
    CHECK_EQ(normal.gameRules().skills.skillTooltip(normalParty, *normalParty.member(0), "Unarmed", {})
                 .description.find("Bare-handed"),
        std::string::npos);
}

TEST_CASE("MAW's Enchant Item picks every type alike: skills 8 of 18, on rings 8 of 24 (I3)")
{
    REQUIRE(OpenYAMM::Tests::regressionGameDataLoaded());
    const std::unique_ptr<MawRules> pRules = craftingRules();
    const CraftingRules &crafting = pRules->gameRules().crafting;

    for (const char *pSlot : {"Armor", "Ring"})
    {
        const bool ring = std::string(pSlot) == "Ring";
        const ItemDefinition &target = baseItem(*pRules, pSlot);
        std::map<int, int> counts;
        constexpr int Crafts = 2400;

        for (uint32_t seed = 1; seed <= Crafts; ++seed)
        {
            const CraftResult result = crafting.craft(plainItem(target, seed), material(238, 100), craftingContext());
            REQUIRE(result.possible);
            ++counts[result.target.standardEnchantId];
        }

        // Every type comes up, none else: 1-10 (rings 1-16) and the skills 17-24.
        const size_t types = ring ? 24 : 18;
        CHECK_EQ(counts.size(), types);
        CHECK_EQ(counts.begin()->first, 1);
        CHECK_EQ(counts.rbegin()->first, 24);
        int skills = 0;

        for (const auto &[type, count] : counts)
        {
            skills += type >= 17 ? count : 0;
            // About Crafts / types each.
            CHECK_GT(count, Crafts / int(types) / 2);
            CHECK_LT(count, Crafts / int(types) * 2);
        }

        const double share = double(skills) / Crafts;
        CHECK_EQ(share, doctest::Approx(8.0 / double(types)).epsilon(0.15));
    }
}

TEST_CASE("MAW's Eye of Void adds one of the slot's strongest specials, all alike (I4)")
{
    REQUIRE(OpenYAMM::Tests::regressionGameDataLoaded());
    const std::unique_ptr<MawRules> pRules = craftingRules();
    const CraftingRules &crafting = pRules->gameRules().crafting;
    const ItemDefinition &armor = baseItem(*pRules, "Armor");
    const std::vector<std::pair<uint16_t, int>> candidates = ItemEnchantRuntime::specialEnchantCandidates(
        armor, OpenYAMM::Tests::regressionGameData().specialItemEnchantTable, 6);
    REQUIRE_GT(candidates.size(), 1);
    std::set<int> weights;
    std::set<uint16_t> allowed;

    for (const auto &[id, weight] : candidates)
    {
        weights.insert(weight);
        allowed.insert(id);
    }

    std::map<uint16_t, int> counts;
    const int crafts = 300 * int(candidates.size());

    for (int seed = 1; seed <= crafts; ++seed)
    {
        const CraftResult result =
            crafting.craft(plainItem(armor, uint32_t(seed)), material(1061), craftingContext());
        REQUIRE(result.possible);
        REQUIRE(allowed.contains(result.target.specialEnchantId));
        ++counts[result.target.specialEnchantId];
    }

    // Each about 300 times, whatever its chance for the slot.
    CHECK_EQ(counts.size(), candidates.size());

    for (const auto &[id, count] : counts)
    {
        CHECK_GT(count, 200);
        CHECK_LT(count, 400);
    }

    // The table weighs them differently, so the old weighted pick would not pass the counts above.
    CHECK_GT(weights.size(), 1);
}

TEST_CASE("MAW's Pearl of Memory drops at 0.0003 and the Endless Potion lies in the alchemy pouch (I6, I7)")
{
    MawCraftingData crafting;
    std::string error;
    REQUIRE_MESSAGE(
        crafting.loadFromYaml(readSource("assets_dev/engine/rulesets/maw/data/crafting.yml"), error), error);
    REQUIRE(crafting.material(1066) != nullptr);
    CHECK_EQ(crafting.material(1066)->dropChance, doctest::Approx(0.0003));

    MawRules rules(RulesetOptions{}, MawMapLevels{});
    ItemDefinition endless;
    endless.itemId = 1069;
    endless.equipStat = "Misc";
    ItemDefinition orb = endless;
    orb.itemId = 1068;
    CHECK(rules.gameRules().items.pouch(endless) == ItemPouch::Alchemy);
    CHECK(rules.gameRules().items.pouch(orb) == ItemPouch::Crafting);

    // The gather key still takes it (zzMaw-Monsters.lua:4533).
    InventoryItem endlessItem;
    endlessItem.objectDescriptionId = 1069;
    CHECK(rules.gameRules().items.gathersItem(endlessItem));
}
