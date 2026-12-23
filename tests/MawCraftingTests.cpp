#include "doctest/doctest.h"
#include "engine/AssetFileSystem.h"
#include "engine/TextTable.h"
#include "game/gameplay/GameMechanics.h"
#include "game/items/AlchemyBenchRuntime.h"
#include "game/items/CraftingRuntime.h"
#include "game/items/InventoryBags.h"
#include "game/items/ItemGenerator.h"
#include "game/party/Party.h"
#include "game/rules/GameRules.h"
#include "game/rules/LootFilter.h"
#include "game/rules/maw/MawCharacterSheet.h"
#include "game/rules/maw/MawCraftingRules.h"
#include "game/rules/maw/MawItemRules.h"
#include "game/rules/maw/MawRules.h"
#include "game/tables/HouseTable.h"
#include "game/tables/ItemTable.h"
#include "game/tables/MergedBaseTables.h"
#include "tests/PartySpellTestHarness.h"
#include "tests/RegressionGameData.h"

#include <algorithm>
#include <array>
#include <cmath>
#include <filesystem>
#include <fstream>
#include <limits>
#include <memory>
#include <random>
#include <sstream>
#include <string>

using namespace OpenYAMM::Game;

// MAW's crafting (docs/maw/CRAFTING.md §3, rulesets/maw/data/crafting.yml) and the Workbench's batches.
namespace
{
std::string readSource(const std::string &relativePath)
{
    std::ifstream input(std::filesystem::path(OPENYAMM_SOURCE_DIR) / relativePath);
    std::ostringstream text;
    text << input.rdbuf();
    return text.str();
}

MawItemData installedItemData()
{
    MawItemData data;
    std::string error;
    REQUIRE_MESSAGE(data.loadFromYaml(readSource("assets_dev/engine/rulesets/maw/data/items.yml"), error), error);
    return data;
}

MawCraftingData installedCraftingData()
{
    MawCraftingData data;
    std::string error;
    REQUIRE_MESSAGE(data.loadFromYaml(readSource("assets_dev/engine/rulesets/maw/data/crafting.yml"), error), error);
    return data;
}

std::unique_ptr<MawRules> mawRules(RulesetOptions options = {})
{
    return std::make_unique<MawRules>(
        options, MawMapLevels{}, installedItemData(), MawPromotionData{}, installedCraftingData());
}

// The first MAW base item of a kind in the item table.
const ItemDefinition &baseItem(const MawRules &rules, const std::string &equipStat, bool twoHanded = false)
{
    for (const ItemDefinition &definition : OpenYAMM::Tests::regressionGameData().itemTable.entries())
    {
        const MawBaseItem *pBase = rules.itemData().baseItem(definition.itemId);

        if (pBase != nullptr && definition.equipStat == equipStat && pBase->twoHanded == twoHanded)
        {
            return definition;
        }
    }

    FAIL("no base item " << equipStat);
    static const ItemDefinition None;
    return None;
}

InventoryItem item(const ItemDefinition &definition, uint16_t enchant1, uint16_t power1, uint16_t enchant2 = 0,
    uint16_t power2 = 0)
{
    InventoryItem result;
    result.objectDescriptionId = definition.itemId;
    result.width = definition.inventoryWidth;
    result.height = definition.inventoryHeight;
    result.standardEnchantId = enchant1;
    result.standardEnchantPower = power1;
    result.rulesetFields.secondStandardEnchantId = enchant2;
    result.rulesetFields.secondStandardEnchantPower = power2;
    result.rulesetFields.lootRarity = uint8_t(enchant2 != 0 ? MawRarity::Rare : MawRarity::Uncommon);
    result.rulesetFields.dropLevel = 1;
    return result;
}

InventoryItem material(uint32_t itemId, uint16_t state = 0, uint16_t power = 0)
{
    const ItemDefinition *pDefinition = OpenYAMM::Tests::regressionGameData().itemTable.get(itemId);
    InventoryItem result;
    result.objectDescriptionId = itemId;
    result.width = pDefinition != nullptr ? pDefinition->inventoryWidth : 1;
    result.height = pDefinition != nullptr ? pDefinition->inventoryHeight : 1;
    result.rulesetFields.craftState = state;
    result.standardEnchantPower = power;
    return result;
}

CraftingContext context(int ownerLevel = 200)
{
    const OpenYAMM::Tests::RegressionGameData &gameData = OpenYAMM::Tests::regressionGameData();
    CraftingContext result;
    result.pItemTable = &gameData.itemTable;
    result.pStandardEnchantTable = &gameData.standardItemEnchantTable;
    result.pSpecialEnchantTable = &gameData.specialItemEnchantTable;
    result.pPotionEffects = &gameData.mergedPotionSettingTable.effects();
    result.ownerLevel = ownerLevel;
    return result;
}

// The engine's items with the rows of other worlds the tests below need, as their worlds' items.txt give them:
// Hesper's Kreegan arms, an artifact and the Sinew Girdle, MM9's Peasant Belt and Xeen's items.
const ItemTable &itemTableWithWorldItems()
{
    static const ItemTable table = []()
    {
        const auto rows = [](const std::string &text)
        {
            const std::optional<OpenYAMM::Engine::TextTable> parsed =
                OpenYAMM::Engine::TextTable::parseTabSeparated(text);
            REQUIRE(parsed.has_value());
            std::vector<std::vector<std::string>> result;

            for (size_t index = 0; index < parsed->getRowCount(); ++index)
            {
                result.push_back(parsed->getRow(index));
            }

            return result;
        };
        OpenYAMM::Engine::AssetFileSystem assetFileSystem;
        const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
        REQUIRE(assetFileSystem.initialize(
            sourceRoot, sourceRoot / "assets_dev", OpenYAMM::Engine::AssetScaleTier::X1));
        std::vector<std::vector<std::string>> itemRows =
            rows(*assetFileSystem.readTextFile("engine/data_tables/items.txt"));
        const std::vector<std::vector<std::string>> worldRows = rows(
            "10150\tmm9_item_10150\tPeasant Belt\t10\tBelt\tMisc\t0\t2\t3\t1\tBelt\t28\t0\t0\t0\t0\tA belt.\tmm9"
            "\tmm9:item/peasant_belt\t150\t\n"
            "11110\t7item065\tXith's Storm Rifle\t30000\tWeapon\tBlaster\t5d5\t12\tRelic\t20\tRelic Weapon\t172\t0\t0"
            "\t13\t70\tA rifle.\thesper\thesper:item/xith_rifle\t11110\tUnique|NoRandom|NoShop|World:hesper\n"
            "11201\thh_kl_blaster_shotgun\tBlaster Shotgun\t0\tWeapon\tBlaster\t3d4\t6\t10\t20\tAncient Weapon"
            "\t417\t0\t0\t30\t74\tA shotgun.\thesper\thesper:item/blaster_shotgun\t11201"
            "\tScatterBlaster|EnergyGun|Recovery35|World:hesper\n"
            "11202\thh_kl_blaster_cannon\tBlaster Cannon\t0\tWeapon\tBlaster\t6d8\t20\t10\t20\tAncient Weapon"
            "\t321\t0\t0\t28\t117\tA cannon.\thesper\thesper:item/blaster_cannon\t11202"
            "\tEnergyGun|Recovery50|BlastBlaster|World:hesper\n"
            "11203\thh_kl_ember_blade\tEmber Blade\t1800\tWeapon\tSword\t3d5\t18\t8\t15\tBroadsword\t3\t0\t0\t20\t145"
            "\tA sword.\thesper\thesper:item/ember_blade\t11203\tEnergyBlade|World:hesper\n"
            "11305\thh_kl_sinew_girdle\tSinew Girdle\t700\tBelt\tMisc\t0\t0\t3\t12\tBelt\t28\t0\t0\t0\t0\tA belt."
            "\thesper\thesper:item/sinew_girdle\t11305\tWorld:hesper\n");
        itemRows.insert(itemRows.end(), worldRows.begin(), worldRows.end());
        const auto xeen = rows(*assetFileSystem.readTextFile("worlds/xeen/data_tables/items.txt"));
        itemRows.insert(itemRows.end(), xeen.begin(), xeen.end());
        const std::vector<std::vector<std::string>> randomItemRows =
            rows(*assetFileSystem.readTextFile("engine/data_tables/random_items.txt"));
        ItemTable loaded = {};
        REQUIRE(loaded.load(assetFileSystem, itemRows, randomItemRows));
        std::string error;
        REQUIRE_MESSAGE(loaded.loadContentEffectRows(
            rows(*assetFileSystem.readTextFile("worlds/xeen/data_tables/item_effects.txt")), error), error);
        return loaded;
    }();
    return table;
}

// MAW's items with Xeen's bases, MM9's and Hesper's (rulesets/maw/worlds/hesper/item_bases.yml, written by Hesper's
// build_world.py) for the rows above.
MawItemData itemDataWithWorldBases()
{
    MawItemData data = installedItemData();
    std::string error;
    REQUIRE_MESSAGE(
        data.loadWorldBases(readSource("assets_dev/engine/rulesets/maw/worlds/mm9/item_bases.yml"), error), error);
    REQUIRE_MESSAGE(
        data.loadWorldBases(readSource("assets_dev/engine/rulesets/maw/worlds/xeen/item_bases.yml"), error), error);
    const std::string hesperBases =
        "bases:\n"
        "  11201: [6, 1, 0, 0, 0, 1.25]\n"
        "  11202: [6, 4, 0, 0, 0, 1.25]\n"
        "  11203: [6, 3, 0, 0, 0, 1.25]\n"
        "  11305: [6, 0, 0, 12, 12, 1.25]\n"
        "artifacts:\n"
        "  11110: {drop: 0, base: weapon, dice: 5, strength: 1.2, stats: {Accuracy: 3.6}}\n";
    REQUIRE_MESSAGE(data.loadWorldBases(hesperBases, error), error);
    return data;
}
}

TEST_CASE("a world's MAW base items load after MAW's own, with a strength")
{
    MawItemData data = installedItemData();
    std::string error;
    // MM9's, written by tools/maw/mm9_balance.py from rulesets/maw/worlds/mm9/balance.yml.
    REQUIRE_MESSAGE(
        data.loadWorldBases(readSource("assets_dev/engine/rulesets/maw/worlds/mm9/item_bases.yml"), error), error);
    REQUIRE(data.baseItem(10002) != nullptr);
    CHECK(data.baseItem(10002)->strength >= 1);

    REQUIRE_MESSAGE(
        data.loadWorldBases("bases:\n  19999: [6, 3, 1, 0, 0, 1.15]\n  19998: [1, 0, 0, 8, 30]\n", error), error);
    REQUIRE(data.baseItem(19999) != nullptr);
    CHECK(data.baseItem(19999)->strength == doctest::Approx(1.15));
    CHECK(data.baseItem(19998)->strength == doctest::Approx(1));

    // An id MAW or another world already gives, or a strength beyond 1.25, is refused.
    CHECK_FALSE(data.loadWorldBases("bases:\n  1: [1, 2, 0, 0, 0]\n", error));
    CHECK_FALSE(data.loadWorldBases("bases:\n  19997: [1, 2, 0, 0, 0, 1.5]\n", error));
}

TEST_CASE("a world's MAW artifacts load with its bases: never in MAW's drop list, with a strength")
{
    MawItemData data = installedItemData();
    std::string error;
    const std::string worldArtifact =
        "bases: {}\nartifacts:\n  19990: {drop: 0, base: flat, slot_mult: 1.875, stats: {Might: 3.6}}\n";
    REQUIRE_MESSAGE(data.loadWorldBases(worldArtifact, error), error);
    REQUIRE(data.artifact(19990) != nullptr);
    CHECK_EQ(data.artifact(19990)->dropWeight, 0);
    CHECK(data.artifact(19990)->strength == doctest::Approx(1));
    CHECK(data.artifact(19990)->slotMultiplier == doctest::Approx(1.875));

    // A world's artifact MAW's list would drop, an id MAW or a world already has, or a strength past 1.25: refused.
    CHECK_FALSE(data.loadWorldBases("artifacts:\n  19991: {drop: 1, base: flat}\n", error));
    CHECK_FALSE(data.loadWorldBases("artifacts:\n  500: {drop: 0, base: weapon}\n", error));
    CHECK_FALSE(data.loadWorldBases("artifacts:\n  19990: {drop: 0, base: flat}\n", error));
    CHECK_FALSE(data.loadWorldBases("artifacts:\n  19992: {drop: 0, base: flat, strength: 1.5}\n", error));

    // Its strength raises the top-rung weapon it is at the party's level: Xith's rifle, 1.2 x MAW's Blaster Rifle.
    MawRules rules(RulesetOptions{}, MawMapLevels{}, itemDataWithWorldBases());
    rules.state().continentLevels[0] = 110;
    const ItemTable &items = itemTableWithWorldItems();
    const std::optional<MawWeaponDamage> xith = rules.itemRules().weaponDamage(*items.get(11110), {}, 110);
    const std::optional<MawWeaponDamage> rifle = rules.itemRules().weaponDamage(*items.get(867), {}, 110);
    REQUIRE(xith);
    REQUIRE(rifle);
    CHECK_EQ(xith->diceCount, 5);
    CHECK(xith->bonus == doctest::Approx(rifle->bonus * 1.2));
    CHECK(xith->sides == doctest::Approx(rifle->sides * 1.2));
}

TEST_CASE("MM9's artifact, relic and set weapons have MAW damage and keep their own effects")
{
    // Discord, 2026-11-27: under MAW Black's Heart hit for 1 and Everstrike loosed no arrow. MAW takes a weapon's
    // damage from a base or an artifact row only, and MM9's artifact, relic and set weapons had neither
    // (tools/maw/mm9_balance.py now fails when an MM9 weapon has no row).
    MawRules rules(RulesetOptions{}, MawMapLevels{}, itemDataWithWorldBases());
    rules.state().continentLevels[0] = 110;
    const MawItemData &data = rules.itemData();
    constexpr uint32_t Foulfang = 508;
    constexpr uint32_t BlacksHeart = 10180;
    constexpr uint32_t Everstrike = 10184;
    constexpr uint32_t ExcalaBanna = 10176;
    constexpr uint32_t PrizeGladius = 10219;
    constexpr uint32_t WoodenSword = 10362;
    // A weapon's MAW damage is looked up by its id alone.
    const auto damageOf = [&rules](uint32_t itemId, int wearerLevel)
    {
        ItemDefinition definition = {};
        definition.itemId = itemId;
        return rules.itemRules().weaponDamage(definition, {}, wearerLevel);
    };

    for (const uint32_t itemId : {BlacksHeart, Everstrike, ExcalaBanna, PrizeGladius})
    {
        CAPTURE(itemId);
        REQUIRE(data.artifact(itemId) != nullptr);
        CHECK_EQ(data.artifact(itemId)->dropWeight, 0);
        CHECK(data.artifact(itemId)->ownEffects);
        CHECK(damageOf(itemId, 110).has_value());
    }

    // MAW's own artifacts follow their budget.
    REQUIRE(data.artifact(Foulfang) != nullptr);
    CHECK_FALSE(data.artifact(Foulfang)->ownEffects);

    // An artifact is MAW's top-rung one-handed weapon at the party's level and a tenth more, a relic 15 % more; a set
    // weapon stands lower on the ladder.
    const std::optional<MawWeaponDamage> foulfang = damageOf(Foulfang, 110);
    const std::optional<MawWeaponDamage> heart = damageOf(BlacksHeart, 110);
    const std::optional<MawWeaponDamage> banna = damageOf(ExcalaBanna, 110);
    const std::optional<MawWeaponDamage> gladius = damageOf(PrizeGladius, 110);
    REQUIRE(foulfang);
    REQUIRE(heart);
    REQUIRE(banna);
    REQUIRE(gladius);
    CHECK_EQ(heart->diceCount, 5);
    CHECK(heart->bonus == doctest::Approx(foulfang->bonus * 1.1));
    CHECK(banna->bonus == doctest::Approx(foulfang->bonus * 1.15));
    CHECK(gladius->bonus < heart->bonus);

    // The Bootcamp's Wooden Sword is a plain base item.
    REQUIRE(data.baseItem(WoodenSword) != nullptr);
    CHECK(damageOf(WoodenSword, 1).has_value());
}

TEST_CASE("Xeen artifacts take MAW budgets a step above MM6-MM8's and scale with the party")
{
    const ItemTable &items = itemTableWithWorldItems();
    MawRules rules(RulesetOptions{}, MawMapLevels{}, itemDataWithWorldBases());
    for (const ItemDefinition &item : items.entries())
    {
        // The four carried relics of the party (equip stat Misc) are not worn.
        if (item.packageId != "xeen" || (item.rarity != ItemRarity::Artifact && item.rarity != ItemRarity::Relic)
            || item.equipStat == "Misc")
        {
            continue;
        }

        CAPTURE(item.itemId);
        const MawArtifact *pArtifact = rules.itemData().artifact(item.itemId);
        REQUIRE(pArtifact != nullptr);
        CHECK_FALSE(pArtifact->ownEffects);
        CHECK_EQ(pArtifact->dropWeight, 0);
        double gains = 0;

        for (const auto &[name, share] : pArtifact->stats)
        {
            gains += std::max(share, 0.0);
        }

        for (const auto &[name, share] : pArtifact->skills)
        {
            gains += std::max(share, 0.0);
        }

        // Dominion pays for its cut of physical damage and Malice for its spell points; wide resistances are cheap, as
        // Odin's; a ring's are written double.
        constexpr uint32_t Dominion = 12555;
        constexpr uint32_t Malice = 12810;
        constexpr uint32_t LastFlower = 12510;
        constexpr uint32_t Equinox = 12801;
        constexpr uint32_t Overlord = 12807;
        CHECK_GE(gains, item.itemId == Dominion ? 1.25 : item.itemId == Malice ? 2.45 : 3.1);
        CHECK((item.itemId != Dominion || gains <= 1.35));
        const bool doubled = item.itemId == Equinox || item.itemId == Overlord || item.itemId == LastFlower;
        CHECK_LE(gains, doubled ? 6.7 : 3.35);

        if (!item.equipStat.starts_with("Weapon") && item.equipStat != "Missile")
        {
            // Without a row MAW counts no armour class for the piece at all.
            const int printed = std::atoi(item.mod1.c_str()) + std::atoi(item.mod2.c_str());
            CHECK_GE(rules.itemRules().armorClass(item, {}, 1).value_or(0), printed);
            continue;
        }

        const std::optional<MawWeaponDamage> damage = rules.itemRules().weaponDamage(item, {}, 1);
        REQUIRE(damage);
        CHECK_GT(damage->maximum, damage->minimum);
    }

    REQUIRE(items.get(12818) != nullptr);
    rules.state().continentLevels[0] = 38;
    Character knight;
    knight.className = "Knight";
    knight.equipment.mainHand = 12818;
    knight.skills["Spear"] = {"Spear", 5, SkillMastery::Expert};
    rules.itemRules().applyEquippedEnchantEffects(*items.get(12818), {}, nullptr, nullptr, knight, knight);
    // One unit at level 38 is 13.13 points, twice that on a two-handed weapon: 0.93 of it is Might, 1.48 Water.
    CHECK_EQ(knight.magicalBonuses.might, 24);
    CHECK_EQ(knight.magicalBonuses.resistances.water, 39);
    CHECK_EQ(knight.magicalBonuses.armorClass, 0);
    const CharacterCombatRows rows = mawCombatRows(rules, knight, items, {38, 13, 13});
    CHECK_GT(rows.meleeMinimumDamage, 7);
    CHECK_GT(rows.meleeMaximumDamage, rows.meleeMinimumDamage);

    // Last Flower of Summer resists as much as its three sister rings strengthen; Marrow drains its wearer.
    Character warden;
    rules.itemRules().applyEquippedEnchantEffects(*items.get(12510), {}, nullptr, nullptr, warden, warden);
    CHECK_GE(warden.magicalBonuses.resistances.fire, 30);
    warden.equipment.ring1 = 12813;
    rules.setItemTable(&items);
    CHECK_EQ(mawWornDrainingArtifacts(rules, warden), 1);
    CHECK_EQ(mawWornDrainingArtifacts(rules, knight), 0);

    // The five-minute tick takes 3 hit points, as Ethric's Staff's.
    warden.className = "Knight";
    warden.level = 30;
    warden.health = 50;
    warden.maxHealth = 1000;
    PartySeed seed;
    seed.members = {warden};
    Party party;
    party.seed(seed);
    party.setItemTable(&items);
    party.setRules(&rules.gameRules());
    OpenYAMM::Tests::PartySpellTestWorldRuntime world;
    world.bindParty(&party);
    const int before = party.member(0)->health;
    rules.gameRules().combat.updateCombat(party, world, 0.016f);
    CHECK_EQ(party.member(0)->health, before);
    world.advanceGameMinutes(5);
    rules.gameRules().combat.updateCombat(party, world, 0.016f);
    CHECK_EQ(party.member(0)->health, before - 3);

    // Worn armour counts, and only through its row: MAW takes no armour class from the item table.
    Character paladin;
    paladin.equipment.armor = 12529;
    CHECK_GE(mawArmorBreakdown(rules, paladin, items).pieces, 75 * 1.05 - 1);
    const MawRules withoutXeen(RulesetOptions{}, MawMapLevels{}, installedItemData());
    CHECK_EQ(mawArmorBreakdown(withoutXeen, paladin, items).pieces, 0);

    // Its Water damage is MAW's on-hit damage alone, not the row's printed 10-20 too, and grows with the party.
    std::mt19937 rng(44);
    ActorRulesetFacts target;
    target.level = 1;
    CharacterAttackOnMonster context;
    context.pCharacter = &knight;
    context.pItemTable = &items;
    context.pTargetFacts = &target;
    context.minimumDamage = rows.meleeMinimumDamage;
    context.maximumDamage = rows.meleeMaximumDamage;
    context.pRng = &rng;
    const auto waterRange = [&](double partyLevel)
    {
        rules.state().continentLevels[0] = partyLevel;
        std::pair<int, int> range(std::numeric_limits<int>::max(), 0);

        for (int i = 0; i < 128; ++i)
        {
            CharacterAttackResult attack;
            attack.mode = CharacterAttackMode::Melee;
            attack.canAttack = true;
            attack.attackBonus = rows.meleeAttack;
            rules.gameRules().combat.resolveCharacterAttack(attack, context);

            if (attack.hit)
            {
                const int water = attack.rulesLateDamage[size_t(CombatDamageType::Water)];
                range = {std::min(range.first, water), std::max(range.second, water)};
            }
        }

        return range;
    };
    const std::pair<int, int> early = waterRange(5);
    const std::pair<int, int> middle = waterRange(38);
    const std::pair<int, int> late = waterRange(100);
    MESSAGE("Tidebreaker's Water damage at 5, 38, 100: " << early.first << "-" << early.second << ", "
        << middle.first << "-" << middle.second << ", " << late.first << "-" << late.second);
    CHECK_LT(early.first, 10);
    CHECK_LT(early.second, middle.second);
    CHECK_LT(middle.second, late.first);
}

TEST_CASE("the Emerald of Power stays on the map's world and never steps down (DECISIONS H-100)")
{
    const ItemTable &items = itemTableWithWorldItems();
    MawRules rules(RulesetOptions{}, MawMapLevels{}, itemDataWithWorldBases(), MawPromotionData{},
        installedCraftingData());
    const CraftingRules &crafting = rules.gameRules().crafting;
    constexpr uint32_t Emerald = 1065;
    const auto upgrade = [&](uint32_t itemId, const std::string &worldId)
    {
        CraftingContext craftingContext = context();
        craftingContext.pItemTable = &items;
        craftingContext.worldId = worldId;
        InventoryItem target = item(*items.get(itemId), 0, 0);
        target.identified = true;
        const CraftResult result = crafting.craft(target, material(Emerald), craftingContext);
        return result.possible ? result.target.objectDescriptionId : 0u;
    };

    // The Blaster Shotgun's next step is the Blaster Cannon, on Hesper; elsewhere there is none.
    CHECK_EQ(upgrade(11201, "hesper"), 11202u);
    CHECK_EQ(upgrade(11201, "mm7"), 0u);
    // The Archangel Broadsword becomes the Ember Blade only where the Kreegan arms are found.
    CHECK_EQ(upgrade(15, "hesper"), 11203u);
    CHECK_NE(upgrade(15, "mm7"), 11203u);
    // Rung 6 at 1.25: no belt is a step up from the Sinew Girdle, MM9's rung-1 Peasant Belt least of all.
    CHECK_EQ(upgrade(11305, "hesper"), 0u);
    // MM6-MM8's top belt (rung 6) no longer turns into the Peasant Belt.
    CHECK_NE(upgrade(121, "mm7"), 10150u);
    CHECK_NE(upgrade(121, "hesper"), 10150u);
}

TEST_CASE("MAW's Blaster Shotgun volley stands to a Blaster Rifle shot as Standard's does (DECISIONS H-97, H-100)")
{
    const ItemTable &items = itemTableWithWorldItems();
    MawRules rules(RulesetOptions{}, MawMapLevels{}, itemDataWithWorldBases());
    rules.state().continentLevels[0] = 110;
    // One character in both rules: level 110, Grandmaster Blaster 20, Might and Accuracy 100; the shotgun at the
    // item power of a drop at the party's level (the rifle, an artifact, is at that level by itself).
    Character gunner;
    gunner.className = "Knight";
    gunner.level = 110;
    gunner.might = 100;
    gunner.accuracy = 100;
    gunner.skills["Blaster"] = {"Blaster", 20, SkillMastery::Grandmaster};
    gunner.equipmentRuntime.mainHand.rulesetFields.itemPower = 22;
    const CharacterAttackTuning tuning = {BlasterSkillScalingMode::ScalingDamage};
    const auto shot = [&](uint32_t itemId)
    {
        gunner.equipment.mainHand = itemId;
        const CharacterAttackProfile profile =
            GameMechanics::buildCharacterAttackProfile(gunner, &items, nullptr, tuning);
        CHECK(profile.hasBlaster);
        return profile.rangedProjectileCount * (profile.rangedMinDamage + profile.rangedMaxDamage) / 2.0;
    };
    const double standard = shot(11201) / shot(867);
    double maw = 0;
    {
        // Unbound again on the way out, so no later test plays MAW.
        struct BoundRules
        {
            explicit BoundRules(const GameRules &boundRules)
            {
                bindGameRules(&boundRules);
            }

            ~BoundRules()
            {
                bindGameRules(nullptr);
            }
        } bound(rules.gameRules());
        maw = shot(11201) / shot(867);
    }
    MESSAGE("point-blank volley / Blaster Rifle shot: Standard " << standard << ", MAW " << maw);
    CHECK(maw == doctest::Approx(standard).epsilon(0.02));

    // The plain Blaster Shotgun (2201) has no MAW base, so the share never touches it.
    CHECK_FALSE(rules.itemRules().weaponDamage(*items.get(2201), {}, 110).has_value());
}

TEST_CASE("MAW gem caps match CRAFTING.md §3.3 for every tier and slot")
{
    const std::unique_ptr<MawRules> pRules = mawRules();
    const MawCraftingRules &crafting = static_cast<const MawCraftingRules &>(pRules->gameRules().crafting);
    CHECK_EQ(crafting.primordialMaxStrength(), 250);
    CHECK_EQ(crafting.combinedGem(1060), 13020u);
    CHECK_EQ(crafting.gemTier(13039), 40);
    CHECK_EQ(crafting.combinedGem(13039), 0u);
    CHECK_EQ(pRules->craftingData().droppedGem(499, 20), 1056u);
    CHECK_EQ(pRules->craftingData().droppedGem(500, 1), 13020u);
    CHECK_EQ(pRules->craftingData().droppedGem(1000, 20), 13035u);

    const std::array<std::array<int, 20>, 5> stat = {{
        {6, 13, 19, 25, 31, 38, 44, 50, 56, 63, 69, 75, 81, 88, 94, 100, 106, 113, 119, 125},
        {8, 17, 24, 32, 39, 48, 55, 63, 70, 79, 87, 94, 102, 110, 118, 125, 133, 142, 149, 157},
        {9, 20, 29, 38, 47, 57, 66, 75, 84, 95, 104, 113, 122, 132, 141, 150, 159, 170, 179, 188},
        {12, 26, 38, 50, 62, 76, 88, 100, 112, 126, 138, 150, 162, 176, 188, 200, 212, 226, 238, 250},
        {5, 10, 15, 19, 24, 29, 33, 38, 42, 48, 52, 57, 61, 66, 71, 75, 80, 85, 90, 94},
    }};
    const std::array<std::array<int, 20>, 5> skill = {{
        {3, 4, 5, 5, 6, 7, 7, 8, 8, 8, 9, 9, 9, 10, 10, 10, 11, 12, 12, 13},
        {4, 5, 7, 7, 8, 9, 9, 10, 10, 10, 12, 12, 12, 13, 13, 13, 14, 15, 15, 17},
        {5, 6, 8, 8, 9, 11, 11, 12, 12, 12, 14, 14, 14, 15, 15, 15, 17, 18, 18, 20},
        {6, 8, 10, 10, 12, 14, 14, 16, 16, 16, 18, 18, 18, 20, 20, 20, 22, 24, 24, 26},
        {3, 3, 4, 4, 5, 6, 6, 6, 6, 6, 7, 7, 7, 8, 8, 8, 9, 9, 9, 10},
    }};
    const std::array<double, 5> slots = {1, 1.25, 1.5, 2, 0.75};

    for (size_t slot = 0; slot < slots.size(); ++slot)
    {
        for (int tier = 1; tier <= 20; ++tier)
        {
            CAPTURE(slot);
            CAPTURE(tier);
            CHECK_EQ(crafting.gemCap(tier, slots[slot], false), stat[slot][size_t(tier - 1)]);
            CHECK_EQ(crafting.gemCap(tier, slots[slot], true), skill[slot][size_t(tier - 1)]);
        }
    }

    // Nightmare 131, Doom 138 (exact arithmetic, not MAW's 139), Road to Insanity 150.
    RulesetOptions nightmare;
    nightmare.difficulty = RulesetDifficulty::Nightmare;
    RulesetOptions doom;
    doom.challengeMode = RulesetChallengeMode::Doom;
    RulesetOptions insanity;
    insanity.challengeMode = RulesetChallengeMode::RoadToInsanity;
    CHECK_EQ(static_cast<const MawCraftingRules &>(mawRules(nightmare)->gameRules().crafting).primordialMaxStrength(),
        263);
    const std::unique_ptr<MawRules> pDoom = mawRules(doom);
    const MawCraftingRules &doomCrafting = static_cast<const MawCraftingRules &>(pDoom->gameRules().crafting);
    CHECK_EQ(doomCrafting.primordialMaxStrength(), 275);
    CHECK_EQ(doomCrafting.gemCap(20, 2, false), 276);
    CHECK_EQ(static_cast<const MawCraftingRules &>(mawRules(insanity)->gameRules().crafting).primordialMaxStrength(),
        300);
}

TEST_CASE("a MAW gem raises the base enchantment furthest below its own cap")
{
    REQUIRE(OpenYAMM::Tests::regressionGameDataLoaded());
    const std::unique_ptr<MawRules> pRules = mawRules();
    const CraftingRules &crafting = pRules->gameRules().crafting;
    const ItemDefinition &sword = baseItem(*pRules, "Weapon");

    // Tier 8 on a one-handed weapon: caps 50 and skill 8. Might 40/50 is further below its cap than a skill 7/8.
    InventoryItem target = item(sword, 17, 7, 1, 40);
    CraftResult result = crafting.craft(target, material(1048), context());
    REQUIRE(result.possible);
    CHECK(result.materialConsumed);
    CHECK_EQ(result.target.rulesetFields.secondStandardEnchantPower, 43);
    CHECK_EQ(result.target.standardEnchantPower, 7);
    CHECK_EQ(result.target.rulesetFields.craftCount, 1);
    CHECK_NE(result.target.rulesetFields.craftSeed, 0u);

    // At both caps the gem is refused; a stat enchantment alone stops at the cap.
    target = item(sword, 1, 50, 2, 50);
    result = crafting.craft(target, material(1048), context());
    CHECK_FALSE(result.possible);
    target = item(sword, 1, 49);
    result = crafting.craft(target, material(1048), context());
    REQUIRE(result.possible);
    CHECK_EQ(result.target.standardEnchantPower, 50);

    // No enchantments, too low a level, unidentified.
    CHECK_FALSE(crafting.craft(item(sword, 0, 0), material(1048), context()).possible);
    InventoryItem unidentified = item(sword, 1, 10);
    unidentified.identified = false;
    CHECK_EQ(crafting.craft(unidentified, material(1048), context()).reason, "Identify the item first");
    InventoryItem demanding = item(sword, 1, 10);
    demanding.rulesetFields.dropLevel = 400;
    CHECK_FALSE(crafting.craft(demanding, material(1048), context(10)).possible);
}

TEST_CASE("MAW Enchant Item takes a whole fifth of the potion's power before the slot multiplier (audit ALC-14)")
{
    REQUIRE(OpenYAMM::Tests::regressionGameDataLoaded());
    const std::unique_ptr<MawRules> pRules = mawRules();
    const CraftingRules &crafting = pRules->gameRules().crafting;
    const ItemDefinition &armor = baseItem(*pRules, "Armor");
    const double multiplier = mawEnchantSlotMultiplier(armor, *pRules->itemData().baseItem(armor.itemId));
    // Power 33: floor(33 / 5) = 6 before the multiplier, not 6.6.
    const int expected = int(std::ceil(6 * multiplier - 1e-9));
    bool checked = false;

    for (uint32_t seed = 1; seed <= 40 && !checked; ++seed)
    {
        InventoryItem plain = item(armor, 0, 0);
        plain.rulesetFields.craftSeed = seed;
        const CraftResult result = crafting.craft(plain, material(238, 0, 33), context());
        REQUIRE(result.possible);

        if (result.target.standardEnchantId <= 16)
        {
            CHECK_EQ(int(result.target.standardEnchantPower), expected);
            checked = true;
        }
    }

    CHECK(checked);
}

TEST_CASE("MAW crafting is seeded: the preview is the result, and the next craft differs")
{
    REQUIRE(OpenYAMM::Tests::regressionGameDataLoaded());
    const std::unique_ptr<MawRules> pRules = mawRules();
    const CraftingRules &crafting = pRules->gameRules().crafting;
    const ItemDefinition &ring = baseItem(*pRules, "Ring");
    const InventoryItem target = item(ring, 3, 40);

    // Creator's Hourglass: a second enchantment of another kind, scaled down for a skill.
    const CraftResult first = crafting.craft(target, material(1062), context());
    const CraftResult again = crafting.craft(target, material(1062), context());
    REQUIRE(first.possible);
    CHECK(first.target == again.target);
    CHECK_NE(first.target.rulesetFields.secondStandardEnchantId, 3);
    CHECK_GE(first.target.rulesetFields.secondStandardEnchantId, 17);
    CHECK_EQ(first.target.rulesetFields.secondStandardEnchantPower, 6);
    CHECK(MawRarity(first.target.rulesetFields.lootRarity) == MawRarity::Rare);

}

TEST_CASE("MAW Pearl of Memory removes the enchantment the player picks")
{
    REQUIRE(OpenYAMM::Tests::regressionGameDataLoaded());
    const std::unique_ptr<MawRules> pRules = mawRules();
    const CraftingRules &crafting = pRules->gameRules().crafting;
    // A ring with Might +40, a second enchantment (Intellect +30) and a special.
    InventoryItem ring = item(baseItem(*pRules, "Ring"), 1, 40, 2, 30);
    ring.specialEnchantId = 1;
    const auto pick = [&](size_t choice)
    {
        CraftingContext picked = context();
        picked.choice = choice;
        return crafting.craft(ring, material(1066), picked);
    };

    // Three options, the first by default, each named in the preview and the confirmation; nothing is hidden.
    const CraftResult first = crafting.craft(ring, material(1066), context());
    REQUIRE(first.possible);
    REQUIRE_EQ(first.choices.size(), 3);
    CHECK_FALSE(first.choicePrompt.empty());
    CHECK_EQ(first.choice, 0);
    CHECK_FALSE(first.hiddenOutcome);
    CHECK_EQ(first.summary, "Removes " + first.choices[0]);
    CHECK_EQ(first.confirmation, "Remove " + first.choices[0] + "?");

    // Losing the first moves the second up.
    CHECK_EQ(first.target.standardEnchantId, 2);
    CHECK_EQ(int(first.target.standardEnchantPower), 30);
    CHECK_EQ(first.target.rulesetFields.secondStandardEnchantId, 0);
    CHECK_EQ(first.target.specialEnchantId, 1);

    const CraftResult second = pick(1);
    CHECK_EQ(second.choice, 1);
    CHECK_EQ(second.target.standardEnchantId, 1);
    CHECK_EQ(second.target.rulesetFields.secondStandardEnchantId, 0);
    CHECK_EQ(second.target.specialEnchantId, 1);

    const CraftResult special = pick(2);
    CHECK_EQ(special.target.standardEnchantId, 1);
    CHECK_EQ(special.target.rulesetFields.secondStandardEnchantId, 2);
    CHECK_EQ(special.target.specialEnchantId, 0);
    CHECK_EQ(special.summary, "Removes " + first.choices[2]);

    // A pick past the last is the last, and the same pick is the same result.
    CHECK(pick(7).target == special.target);
    CHECK(pick(1).target == second.target);

    // Two left, two options; with one there is nothing to pick, and with none the Pearl refuses.
    CHECK_EQ(crafting.craft(second.target, material(1066), context()).choices.size(), 2);
    const InventoryItem single = item(baseItem(*pRules, "Ring"), 1, 40);
    const CraftResult last = crafting.craft(single, material(1066), context());
    REQUIRE(last.possible);
    CHECK(last.choices.empty());
    CHECK_EQ(last.target.standardEnchantId, 0);
    CHECK_FALSE(crafting.craft(last.target, material(1066), context()).possible);
}

TEST_CASE("MAW crafting materials: cubes, mirror, orbs and the Endless Potion")
{
    REQUIRE(OpenYAMM::Tests::regressionGameDataLoaded());
    const std::unique_ptr<MawRules> pRules = mawRules();
    const CraftingRules &crafting = pRules->gameRules().crafting;
    const ItemDefinition &armour = baseItem(*pRules, "Armor");
    const ItemDefinition &ring = baseItem(*pRules, "Ring");

    // Pandora's Cube: +10 % quality on a Rare item, refused on rings, stops at 20 %.
    InventoryItem plate = item(armour, 1, 10, 2, 10);
    CraftResult cube = crafting.craft(plate, material(1063), context());
    REQUIRE(cube.possible);
    CHECK_EQ(cube.target.rulesetFields.qualityPercent, 10);
    cube = crafting.craft(cube.target, material(1063), context());
    CHECK_EQ(cube.target.rulesetFields.qualityPercent, 20);
    CHECK_FALSE(crafting.craft(cube.target, material(1063), context()).possible);
    CHECK_EQ(crafting.craft(item(ring, 1, 5), material(1063), context()).reason,
        "Only weapons and armour can be refined");

    // Crafting Cube: +2 power on body armour, capped at a fifth of the owner's level.
    InventoryItem powered = crafting.craft(plate, material(1070), context(21)).target;
    CHECK_EQ(powered.rulesetFields.itemPower, 2);
    powered.rulesetFields.itemPower = 4;
    CHECK_FALSE(crafting.craft(powered, material(1070), context(21)).possible);

    // Archibald's Mirror: becomes an identified copy with its own craft stream; the original is unchanged.
    const CraftResult mirror = crafting.craft(plate, material(1064), context());
    REQUIRE(mirror.possible);
    REQUIRE(mirror.materialAfter.has_value());
    CHECK_FALSE(mirror.materialConsumed);
    CHECK_EQ(mirror.materialAfter->objectDescriptionId, plate.objectDescriptionId);
    CHECK_EQ(mirror.materialAfter->rulesetFields.secondStandardEnchantPower, 10);
    CHECK(mirror.materialAfter->identified);

    // Orb of Creation: an empty orb draws the affix out (and becomes charged), a charged one gives it.
    InventoryItem legendary = plate;
    legendary.rulesetFields.legendaryAffixId = 19;
    legendary.rulesetFields.lootRarity = uint8_t(MawRarity::Legendary);
    const CraftResult draw = crafting.craft(legendary, material(1067), context());
    REQUIRE(draw.possible);
    CHECK_EQ(draw.target.rulesetFields.legendaryAffixId, 0);
    CHECK(MawRarity(draw.target.rulesetFields.lootRarity) == MawRarity::Rare);
    REQUIRE(draw.materialAfter.has_value());
    CHECK_EQ(draw.materialAfter->rulesetFields.craftState, 19);
    const CraftResult give = crafting.craft(plate, *draw.materialAfter, context());
    REQUIRE(give.possible);
    CHECK(give.materialConsumed);
    CHECK_EQ(give.target.rulesetFields.legendaryAffixId, 19);
    CHECK(MawRarity(give.target.rulesetFields.lootRarity) == MawRarity::Legendary);

    // Celestial Orb: a charged orb makes an item Celestial; an empty one takes it back.
    const CraftResult celestial = crafting.craft(plate, material(1068, 1), context());
    REQUIRE(celestial.possible);
    CHECK(MawRarity(celestial.target.rulesetFields.lootRarity) == MawRarity::Celestial);
    CHECK_FALSE(crafting.craft(celestial.target, material(1048), context()).possible);
    const CraftResult back = crafting.craft(celestial.target, material(1068), context());
    REQUIRE(back.possible);
    // Without the status the item is what it was: a Rare plate here, as MAW reads rarity back (audit ALC-8).
    CHECK(MawRarity(back.target.rulesetFields.lootRarity) == MawRarity::Rare);
    CHECK_EQ(back.materialAfter->rulesetFields.craftState, 1);

    // A Primordial item keeps its tier through an affix given and taken away.
    InventoryItem primordial = plate;
    primordial.rulesetFields.lootRarity = uint8_t(MawRarity::Primordial);
    primordial.rulesetFields.ancientTier = 2;
    const CraftResult affixed = crafting.craft(primordial, *draw.materialAfter, context());
    REQUIRE(affixed.possible);
    CHECK(MawRarity(affixed.target.rulesetFields.lootRarity) == MawRarity::Legendary);
    const CraftResult stripped = crafting.craft(affixed.target, material(1067), context());
    REQUIRE(stripped.possible);
    CHECK(MawRarity(stripped.target.rulesetFields.lootRarity) == MawRarity::Primordial);
}

TEST_CASE("the Workbench batches gems from the cheapest tier and combines three into one")
{
    REQUIRE(OpenYAMM::Tests::regressionGameDataLoaded());
    const OpenYAMM::Tests::RegressionGameData &gameData = OpenYAMM::Tests::regressionGameData();
    const std::unique_ptr<MawRules> pRules = mawRules();
    const CraftingRules &crafting = pRules->gameRules().crafting;
    const ItemDefinition &sword = baseItem(*pRules, "Weapon");

    Character member;
    member.name = "Smith";
    member.level = 100;
    PartySeed seed;
    seed.members = {member};
    Party party;
    party.setItemTable(&gameData.itemTable);
    party.seed(seed);
    party.setRules(&pRules->gameRules());
    REQUIRE(party.tryAutoPlaceItemInMemberInventory(0, item(sword, 1, 0)));

    for (int index = 0; index < 4; ++index)
    {
        REQUIRE(party.tryAutoPlaceItemInMemberInventory(0, material(1041)));
    }

    for (int index = 0; index < 10; ++index)
    {
        REQUIRE(party.tryAutoPlaceItemInMemberInventory(0, material(1048)));
    }

    CraftingTables tables;
    tables.pItemTable = &gameData.itemTable;
    tables.pStandardEnchantTable = &gameData.standardItemEnchantTable;
    tables.pSpecialEnchantTable = &gameData.specialItemEnchantTable;
    tables.pPotionEffects = &gameData.mergedPotionSettingTable.effects();
    const std::vector<CraftTargetEntry> targets = CraftingRuntime::collectTargets(party, tables);
    REQUIRE_EQ(targets.size(), 1u);
    const std::vector<CraftMaterialEntry> materials = CraftingRuntime::collectMaterials(party, crafting);
    REQUIRE_EQ(materials.size(), 2u);
    CHECK_EQ(materials[0].key.itemId, 1041u);
    CHECK_EQ(materials[0].refs.size(), 4u);

    // Cheapest first: two tier-1 gems take Might 0 -> 6 (cap 6), then tier 8 gems 6 -> 50 in 15 steps (10 left: 36).
    const CraftPlan plan =
        CraftingRuntime::plan(party, targets[0].ref, materials[1].key, 100, true, 0, crafting, tables);
    CHECK_EQ(plan.applications, 12u);
    CHECK_EQ(plan.item.standardEnchantPower, 36);
    REQUIRE_EQ(plan.gemsUsed.size(), 2u);
    CHECK_EQ(plan.gemsUsed[0].second, 2u);
    CHECK_EQ(plan.gemsUsed[1].second, 10u);

    CraftPlan applied;
    std::optional<InventoryItem> overflow;
    REQUIRE(CraftingRuntime::apply(party, targets[0].ref, materials[1].key, 100, true, 0, crafting, tables, applied,
        overflow));
    CHECK_EQ(CraftingRuntime::itemAt(party, targets[0].ref)->standardEnchantPower, 36);
    CHECK_EQ(CraftingRuntime::collectMaterials(party, crafting).size(), 1u);

    // Two tier-1 gems are left: no merge. Four more make two merges.
    CHECK(CraftingRuntime::planCombine(party, 1041, false, crafting).steps.empty());

    for (int index = 0; index < 4; ++index)
    {
        REQUIRE(party.tryAutoPlaceItemInMemberInventory(0, material(1041)));
    }

    const GemCombinePlan combine = CraftingRuntime::planCombine(party, 1041, true, crafting);
    REQUIRE_EQ(combine.steps.size(), 1u);
    CHECK_EQ(combine.steps[0].merges, 2u);
    REQUIRE(CraftingRuntime::combine(party, combine, crafting, gameData.itemTable));
    const std::vector<CraftMaterialEntry> after = CraftingRuntime::collectMaterials(party, crafting);
    REQUIRE_EQ(after.size(), 1u);
    CHECK_EQ(after[0].key.itemId, 1042u);
    CHECK_EQ(after[0].refs.size(), 2u);
}

TEST_CASE("the Workbench sees every bag: a target and gems in closed bags craft there (players, 2026-10-27)")
{
    REQUIRE(OpenYAMM::Tests::regressionGameDataLoaded());
    const OpenYAMM::Tests::RegressionGameData &gameData = OpenYAMM::Tests::regressionGameData();
    const std::unique_ptr<MawRules> pRules = mawRules();
    const CraftingRules &crafting = pRules->gameRules().crafting;
    const ItemDefinition &sword = baseItem(*pRules, "Weapon");

    Character member;
    member.name = "Smith";
    member.level = 100;
    PartySeed seed;
    seed.members = {member, member};
    Party party;
    party.setItemTable(&gameData.itemTable);
    party.seed(seed);
    party.setRules(&pRules->gameRules());
    Character &smith = *party.member(0);
    Character &helper = *party.member(1);
    REQUIRE(InventoryBags::openBag(smith, 3, 4));
    REQUIRE(smith.addInventoryItem(item(sword, 1, 0)));
    REQUIRE(smith.addInventoryItem(material(1041)));
    REQUIRE(InventoryBags::openBag(smith, 0, 4));
    REQUIRE(InventoryBags::openBag(helper, 2, 4));
    REQUIRE(helper.addInventoryItem(material(1041)));
    REQUIRE(helper.addInventoryItem(material(1041)));
    REQUIRE(InventoryBags::openBag(helper, 0, 4));
    REQUIRE(smith.inventory.empty());
    REQUIRE(helper.inventory.empty());

    CraftingTables tables;
    tables.pItemTable = &gameData.itemTable;
    tables.pStandardEnchantTable = &gameData.standardItemEnchantTable;
    tables.pSpecialEnchantTable = &gameData.specialItemEnchantTable;
    tables.pPotionEffects = &gameData.mergedPotionSettingTable.effects();
    const std::vector<CraftTargetEntry> targets = CraftingRuntime::collectTargets(party, tables);
    REQUIRE_EQ(targets.size(), 1u);
    CHECK_EQ(targets[0].ref.bag, 3);
    const std::vector<CraftMaterialEntry> materials = CraftingRuntime::collectMaterials(party, crafting);
    REQUIRE_EQ(materials.size(), 1u);
    CHECK_EQ(materials[0].refs.size(), 3u);

    // Tier-1 gems take Might 0 -> 6 (cap 6) in two steps; the third has nothing left to raise.
    CraftPlan applied;
    std::optional<InventoryItem> overflow;
    REQUIRE(CraftingRuntime::apply(party, targets[0].ref, materials[0].key, 100, false, 0, crafting, tables, applied,
        overflow));
    CHECK_EQ(applied.applications, 2u);
    CHECK_EQ(CraftingRuntime::itemAt(party, targets[0].ref)->standardEnchantPower, 6);
    CHECK_EQ(CraftingRuntime::collectMaterials(party, crafting)[0].refs.size(), 1u);
    CHECK_EQ(smith.rulesetState.currentBag, 0);
    CHECK_EQ(helper.rulesetState.currentBag, 0);
    CHECK(smith.inventory.empty());
    CHECK(helper.inventory.empty());
    CHECK_EQ(InventoryBags::itemsInBag(smith, 3).size() + InventoryBags::itemsInBag(helper, 2).size(), 2u);

    // Gem merges count and take the gems of every bag too.
    REQUIRE(InventoryBags::openBag(helper, 1, 4));
    REQUIRE(helper.addInventoryItem(material(1041)));
    REQUIRE(helper.addInventoryItem(material(1041)));
    REQUIRE(InventoryBags::openBag(helper, 0, 4));
    const GemCombinePlan combine = CraftingRuntime::planCombine(party, 1041, false, crafting);
    REQUIRE_EQ(combine.steps.size(), 1u);
    CHECK_EQ(combine.steps[0].merges, 1u);
    REQUIRE(CraftingRuntime::combine(party, combine, crafting, gameData.itemTable));
    const std::vector<CraftMaterialEntry> after = CraftingRuntime::collectMaterials(party, crafting);
    REQUIRE_EQ(after.size(), 1u);
    CHECK_EQ(after[0].key.itemId, 1042u);
}

TEST_CASE("the Workbench's Alchemy tab mixes the ingredients of closed bags (players, 2026-10-27)")
{
    REQUIRE(OpenYAMM::Tests::regressionGameDataLoaded());
    const OpenYAMM::Tests::RegressionGameData &gameData = OpenYAMM::Tests::regressionGameData();
    const std::unique_ptr<MawRules> pRules = mawRules();
    constexpr uint32_t BottleItemId = 220;
    constexpr uint32_t WidowsweepBerriesItemId = 200;

    Character member;
    member.name = "Alchemist";
    member.level = 10;
    member.skills["Alchemy"] = {"Alchemy", 4, SkillMastery::Expert};
    PartySeed seed;
    seed.members = {member};
    Party party;
    party.setItemTable(&gameData.itemTable);
    party.seed(seed);
    party.setRules(&pRules->gameRules());
    Character &alchemist = *party.member(0);
    REQUIRE(InventoryBags::openBag(alchemist, 3, 4));
    REQUIRE(alchemist.addInventoryItem(material(BottleItemId)));
    REQUIRE(InventoryBags::openBag(alchemist, 1, 4));
    REQUIRE(alchemist.addInventoryItem(material(WidowsweepBerriesItemId)));
    REQUIRE(InventoryBags::openBag(alchemist, 0, 4));
    REQUIRE(alchemist.inventory.empty());

    const AlchemyBenchTables tables{
        gameData.itemTable,
        gameData.potionMixingTable,
        gameData.potionNoteTable,
        gameData.mergedPotionSettingTable,
        gameData.mergedReagentSettingTable};
    const std::vector<AlchemyIngredient> ingredients = AlchemyBenchRuntime::collectIngredients(party, tables);
    REQUIRE_EQ(ingredients.size(), 2u);
    const AlchemyRecipe recipe{BottleItemId, WidowsweepBerriesItemId};
    CHECK_EQ(AlchemyBenchRuntime::brewableCount(recipe, ingredients), 1u);

    const AlchemyMixOutcome outcome = AlchemyBenchRuntime::mix(party, recipe, tables);
    REQUIRE(outcome.result.success);
    CHECK_EQ(alchemist.rulesetState.currentBag, 0);
    CHECK(alchemist.inventory.empty());
    CHECK(InventoryBags::itemsInBag(alchemist, 1).empty());
    REQUIRE_EQ(InventoryBags::itemsInBag(alchemist, 3).size(), 1u);
    CHECK_EQ(InventoryBags::itemsInBag(alchemist, 3)[0].objectDescriptionId, outcome.resultItem.objectDescriptionId);
    CHECK_NE(outcome.resultItem.objectDescriptionId, BottleItemId);
}

TEST_CASE("MAW magic shops stock crafting materials in place of gems; alchemists do not")
{
    REQUIRE(OpenYAMM::Tests::regressionGameDataLoaded());
    const OpenYAMM::Tests::RegressionGameData &gameData = OpenYAMM::Tests::regressionGameData();
    const std::unique_ptr<MawRules> pRules = mawRules();
    Party party;
    party.setItemTable(&gameData.itemTable);
    std::mt19937 rng(7);
    const auto stock = [&](const char *pHouseType)
    {
        HouseEntry house;
        house.type = pHouseType;
        std::vector<InventoryItem> items(6);

        for (InventoryItem &item : items)
        {
            item = ItemGenerator::makeInventoryItem(177, gameData.itemTable, ItemGenerationMode::Shop);
        }

        pRules->itemRules().adjustShopStock(items, house, party, gameData.itemTable, rng);
        return items;
    };

    // A poor party gets gems (tier 1-3 with nothing banked); every valuable gem slot is replaced.
    for (const InventoryItem &item : stock("Magic Shop"))
    {
        CHECK_GE(item.objectDescriptionId, 1041u);
        CHECK_LE(item.objectDescriptionId, 1043u);
    }

    // Weapon shops and alchemists keep their stock (alchemists sell no crafting items: user, 2026-11-13); gems sell
    // at MAW's prices.
    for (const char *pType : {"Weapon Shop", "Alchemist"})
    {
        for (const InventoryItem &item : stock(pType))
        {
            CHECK_EQ(item.objectDescriptionId, 177u);
        }
    }

    const ItemDefinition *pGem = gameData.itemTable.get(1043);
    REQUIRE(pGem != nullptr);
    CHECK_EQ(pRules->itemRules().shopBuyValue(InventoryItem{}, *pGem, nullptr, nullptr), 4000);
}

TEST_CASE("the Workbench outlook: item power, the gems' reach and what the Hourglass and the Eye would add (D.17)")
{
    const std::unique_ptr<MawRules> pRules = mawRules();
    const MawCraftingRules &crafting = static_cast<const MawCraftingRules &>(pRules->gameRules().crafting);
    const ItemDefinition &armor = baseItem(*pRules, "Armor");
    InventoryItem target = item(armor, 1, 10);
    target.rulesetFields.itemPower = 12;
    const CraftingContext craftingContext = context(200);

    const std::vector<std::string> lines = crafting.craftOutlook(target, craftingContext);
    REQUIRE_EQ(lines.size(), 4u);
    CHECK_EQ(lines[0], "Item Bonus Power: 12/40");
    CHECK_NE(lines[1].find(" +10, gems raise it to "), std::string::npos);
    CHECK_GT(std::stoi(lines[1].substr(lines[1].rfind(' ') + 1)), 100);

    // The same step the Hourglass (1062) and the Eye of Void (1061) would make on the Workbench.
    const CraftResult hourglass = crafting.craft(target, material(1062), craftingContext);
    const CraftResult eye = crafting.craft(target, material(1061), craftingContext);
    REQUIRE(hourglass.possible);
    REQUIRE(eye.possible);
    CHECK_NE(lines[2].find(hourglass.summary), std::string::npos);
    CHECK_NE(lines[3].find(eye.summary), std::string::npos);

    CHECK(standardCraftingRules().craftOutlook(target, craftingContext).empty());
}

TEST_CASE("the inspect popup's craftable stats: grey lines for the Hourglass, the Eye, Enchant Item and the bonus power")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = OpenYAMM::Tests::regressionGameData();
    const std::unique_ptr<MawRules> pRules = mawRules();
    pRules->setItemTable(&gameData.itemTable);
    const MawCraftingRules &crafting = pRules->craftingRules();
    const ItemRules &items = pRules->gameRules().items;
    const ItemDefinition &armor = baseItem(*pRules, "Armor");
    Character viewer;
    viewer.level = 200;
    constexpr uint32_t Grey = 0x8c8c8c;
    const auto lines = [&](const InventoryItem &inspected, bool craftPreview)
    {
        return items.inspectLines(inspected, armor, &gameData.standardItemEnchantTable,
            &gameData.specialItemEnchantTable, &viewer, craftPreview);
    };
    const auto greyLines = [](const std::vector<ItemInspectLine> &all)
    {
        std::vector<std::string> grey;

        for (const ItemInspectLine &line : all)
        {
            if (line.singleColor() == Grey)
            {
                grey.push_back(line.text);
            }
        }

        return grey;
    };
    const auto indexOf = [](const std::vector<ItemInspectLine> &all, const std::string &text)
    {
        return std::find_if(all.begin(), all.end(), [&text](const ItemInspectLine &line) { return line.text == text; })
            - all.begin();
    };
    CHECK(items.previewsCrafting());
    CHECK_FALSE(standardItemRules().previewsCrafting());

    // One enchantment: the Hourglass's second above it, the Eye of Void's special, the bonus power and its cap.
    InventoryItem target = item(armor, 1, 10);
    target.rulesetFields.itemPower = 12;
    const std::vector<ItemInspectLine> plain = lines(target, false);
    const std::vector<ItemInspectLine> shown = lines(target, true);
    CHECK(greyLines(plain).empty());
    const std::vector<std::string> grey = greyLines(shown);
    REQUIRE_EQ(grey.size(), 3u);
    REQUIRE_EQ(shown.size(), plain.size() + 3);

    // Each is the line the item would show after the step the Workbench makes (1062 the Hourglass, 1061 the Eye).
    const CraftResult hourglass = crafting.craft(target, material(1062), context(200));
    const CraftResult eye = crafting.craft(target, material(1061), context(200));
    REQUIRE(hourglass.possible);
    REQUIRE(eye.possible);
    const std::vector<ItemInspectLine> afterHourglass = lines(hourglass.target, false);
    const std::vector<ItemInspectLine> afterEye = lines(eye.target, false);
    CHECK_LT(size_t(indexOf(afterHourglass, grey[0])), afterHourglass.size());
    CHECK_LT(size_t(indexOf(afterEye, grey[1])), afterEye.size());
    CHECK_EQ(grey[2], "Item Bonus Power: 12/40");
    // The would-be enchantment stands above the item's own.
    CHECK_EQ(indexOf(shown, grey[0]) + 1, indexOf(shown, plain[size_t(indexOf(afterHourglass, grey[0]))].text));

    // Both enchantments and a special: only the bonus power is left to show.
    InventoryItem full = eye.target;
    full.rulesetFields.secondStandardEnchantId = 2;
    full.rulesetFields.secondStandardEnchantPower = 10;
    CHECK_EQ(greyLines(lines(full, true)), std::vector<std::string>{"Item Bonus Power: 12/40"});

    // No enchantment: the stat Enchant Item would add, without a strength (the potion's), and the Eye's special.
    InventoryItem blank = item(armor, 0, 0);
    const std::vector<std::string> blankGrey = greyLines(lines(blank, true));
    REQUIRE_EQ(blankGrey.size(), 3u);
    CHECK_EQ(blankGrey[0].substr(blankGrey[0].size() - 3), " +X");
    CHECK_EQ(blankGrey[2], "Item Bonus Power: 0/40");

    // A viewer too low for the Crafting Cube to raise the item sees the power without a cap.
    viewer.level = 20;
    CHECK_EQ(greyLines(lines(full, true)), std::vector<std::string>{"Item Bonus Power: 12"});

    // An unidentified item shows none of it.
    target.identified = false;
    CHECK(greyLines(lines(target, true)).empty());
}

TEST_CASE("MAW crafting items: the loot filter never turns them into gold and Sell trash never picks them")
{
    RulesetOptions options;
    options.preferences.lootFilter = rulesetLootFilterWithPreset(RulesetLootFilterPreset::VeryStrict);
    options.preferences.lootFilter.goldKinds = 0xff;
    const std::unique_ptr<MawRules> pRules = mawRules(options);
    const ItemRules &items = pRules->gameRules().items;

    ItemDefinition gemDefinition;
    gemDefinition.equipStat = "Gem";
    gemDefinition.value = 1000;
    InventoryItem item;

    // A crafting gem of tier 1 and the Crafting Cube carry the Gem stat; a plain gem is filtered as a gem.
    for (const uint32_t craftingItemId : {1041u, 1070u})
    {
        gemDefinition.itemId = craftingItemId;
        item.objectDescriptionId = craftingItemId;
        CHECK_FALSE(items.lootFilterFacts(item, gemDefinition).has_value());
    }

    gemDefinition.itemId = 999;
    item.objectDescriptionId = 999;
    const std::optional<LootFilterFacts> plainGem = items.lootFilterFacts(item, gemDefinition);
    REQUIRE(plainGem.has_value());
    CHECK(evaluateLootFilter(options.preferences.lootFilter, *plainGem, 1) == LootFilterVerdict::Gold);
    CHECK(isSellTrash(*plainGem, 1));
}
