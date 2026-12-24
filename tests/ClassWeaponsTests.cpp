#include "doctest/doctest.h"

#include "engine/AssetFileSystem.h"
#include "engine/AssetScaleTier.h"
#include "game/content/RulesetDefinition.h"
#include "game/content/RulesetOptions.h"
#include "game/data/GameDataLoader.h"
#include "game/gameplay/ActorEffectTime.h"
#include "game/gameplay/GameMechanics.h"
#include "game/items/ItemRuntime.h"
#include "game/party/Party.h"
#include "game/party/SkillData.h"
#include "game/rules/ClassWeapons.h"
#include "game/rules/CrowdControlDiminishing.h"
#include "game/rules/GameRules.h"
#include "game/rules/ItemRules.h"
#include "game/rules/SkillRules.h"
#include "game/rules/SpellRules.h"
#include "game/rules/maw/MawCharacterSheet.h"
#include "game/rules/maw/MawCombatRules.h"
#include "game/rules/maw/MawItemData.h"
#include "game/rules/maw/MawRules.h"

#include <algorithm>
#include <cmath>
#include <filesystem>
#include <memory>
#include <optional>
#include <string>
#include <vector>

// The class weapon rules (docs/plans/ADVANCED_CLASSES_IMPLEMENTATION.md, phase 4): the advanced_classes layer's
// class_weapons.yml read by the shared item rules, the melee rows and recovery, the Knight-only items and the Jarl's
// knockback numbers.
namespace
{
using namespace OpenYAMM::Game;

struct LoadedTables
{
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    GameDataLoader loader;
};

std::unique_ptr<LoadedTables> loadTables(const std::string &rulesetId)
{
    std::unique_ptr<LoadedTables> tables = std::make_unique<LoadedTables>();
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    REQUIRE(tables->assetFileSystem.initialize(
        sourceRoot, sourceRoot / "assets_dev", OpenYAMM::Engine::AssetScaleTier::X1, "mm8"));
    std::vector<RulesetDefinition> rulesets;
    std::string error;
    REQUIRE_MESSAGE(loadAvailableRulesets(tables->assetFileSystem, rulesets, error), error);
    const auto ruleset = std::find_if(rulesets.begin(), rulesets.end(),
        [&rulesetId](const RulesetDefinition &definition) { return definition.id == rulesetId; });
    REQUIRE(ruleset != rulesets.end());
    tables->loader.setActiveRuleset(*ruleset);
    const bool loaded = tables->loader.loadCommonForGameplay(tables->assetFileSystem);
    setSkillDisplayNameOverrides(standardRulesetDefinition().skillNames);
    REQUIRE(loaded);
    return tables;
}

Character member(const std::string &className)
{
    Character character;
    character.name = className;
    character.className = className;
    character.level = 20;
    character.maxHealth = 100;
    character.health = 100;
    character.might = 30;
    character.speed = 15;
    return character;
}

void teach(Character &character, const std::string &skill, SkillMastery mastery = SkillMastery::Normal)
{
    character.skills[skill] = {skill, 4, mastery};
}

// Items of the merged table (items.txt).
constexpr uint32_t IronLongsword = 1;
constexpr uint32_t IronTwoHandedSword = 6;
constexpr uint32_t TwoHandedAxe = 36;
constexpr uint32_t HuntingBow = 56;
constexpr uint32_t SturdyMace = 66;
constexpr uint32_t Flail = 67;
constexpr uint32_t TrollishShield = 99;
constexpr uint32_t SupremePlate = 515;
constexpr uint32_t Blaster = 866;

const ItemDefinition &item(const LoadedTables &tables, uint32_t itemId)
{
    const ItemDefinition *pItem = tables.loader.getItemTable().get(itemId);
    REQUIRE(pItem != nullptr);
    return *pItem;
}

std::optional<EquipmentSlot> planSlot(
    const LoadedTables &tables, const Character &character, uint32_t itemId, EquipmentSlot slot)
{
    // The paperdoll drops a weapon on a hand with no slot of its own, the off hand by the doll's right half.
    const bool hand = slot == EquipmentSlot::MainHand || slot == EquipmentSlot::OffHand;
    const std::optional<CharacterEquipPlan> plan = GameMechanics::resolveCharacterEquipPlan(character,
        item(tables, itemId), &tables.loader.getItemTable(), nullptr,
        hand ? std::nullopt : std::optional<EquipmentSlot>(slot), slot == EquipmentSlot::OffHand);
    return plan ? std::optional<EquipmentSlot>(plan->targetSlot) : std::nullopt;
}
}

TEST_CASE("class weapons: the layer's three rules by class kind, at every step of each line")
{
    const std::unique_ptr<LoadedTables> tables = loadTables(StandardRulesetId);

    for (const char *pClass : {"Barbarian", "Warmonger", "Chieftain"})
    {
        CAPTURE(pClass);
        const ClassWeaponRule *pRule = classWeaponRuleOf(member(pClass));
        REQUIRE(pRule != nullptr);
        CHECK_EQ(pRule->eitherHandTwoHanders, std::vector<std::string>{"Sword", "Axe", "Mace"});
        CHECK_EQ(pRule->pairShare, doctest::Approx(0.74f));
        CHECK_EQ(pRule->pairRecoveryPercent, doctest::Approx(5.0f));
        // Never a shield, and a two-handed weapon to start with (the user, 2026-12-12).
        CHECK_FALSE(pRule->shield);
        CHECK_EQ(ClassWeapons::starterWeapon(member(pClass), "Sword"), std::optional<uint32_t>(IronTwoHandedSword));
        CHECK_EQ(ClassWeapons::starterWeapon(member(pClass), "Axe"), std::optional<uint32_t>(TwoHandedAxe));
        CHECK_FALSE(ClassWeapons::starterWeapon(member(pClass), "Mace").has_value());
        CHECK_FALSE(pRule->mawSkillSpeed.has_value());
        CHECK_FALSE(pRule->knockback.has_value());
    }

    // The starting kit (GameApplication's creation kit takes the class's starter_weapons first): the free skills bring
    // the Iron Two-Handed Sword and leather, and no shield.
    bool sword = false;
    bool leather = false;

    for (const CharacterSkill &skill : tables->loader.getClassSkillTable().getDefaultSkillsForClass("Barbarian"))
    {
        CHECK_NE(skill.name, "Shield");
        sword = sword || skill.name == "Sword";
        leather = leather || skill.name == "LeatherArmor";
    }

    CHECK(sword);
    CHECK(leather);
    CHECK_EQ(item(*tables, IronTwoHandedSword).equipStat, "Weapon2");
    CHECK_EQ(item(*tables, TwoHandedAxe).equipStat, "Weapon2");

    for (const char *pClass : {"Jarl", "Thane", "Warlord"})
    {
        CAPTURE(pClass);
        const ClassWeaponRule *pRule = classWeaponRuleOf(member(pClass));
        REQUIRE(pRule != nullptr);
        CHECK_EQ(pRule->offHandWeapons, std::vector<std::string>{"Mace"});
        CHECK_FALSE(pRule->shield);
        REQUIRE(pRule->knockback.has_value());
        CHECK_EQ(pRule->knockback->push, doctest::Approx(96.0f));
        CHECK_EQ(pRule->knockback->interruptStandardCooldownSeconds, doctest::Approx(6.0f));
        CHECK_EQ(pRule->knockback->interruptMawSeconds, doctest::Approx(1.0f));
    }

    for (const char *pClass : {"Marksman", "Sharpshooter", "Deadeye"})
    {
        CAPTURE(pClass);
        const ClassWeaponRule *pRule = classWeaponRuleOf(member(pClass));
        REQUIRE(pRule != nullptr);
        CHECK_FALSE(pRule->shield);
        CHECK_FALSE(pRule->meleeWeapons);
        CHECK(pRule->oneRangedWeapon);
        CHECK(pRule->preferBow);
        CHECK(ClassWeapons::prefersBow(member(pClass), &tables->loader.getItemTable()));
    }

    for (const char *pClass : {"Knight", "Archer", "Summoner", "Cleric"})
    {
        CAPTURE(pClass);
        CHECK(classWeaponRuleOf(member(pClass)) == nullptr);
        CHECK_FALSE(ClassWeapons::prefersBow(member(pClass), &tables->loader.getItemTable()));
    }

    std::string error;
    CHECK_FALSE(ClassWeaponTable::parse("classes:\n  - {class_kinds: [1], knockback: {push: 0}}\n", error));
    CHECK_FALSE(ClassWeaponTable::parse("classes:\n  - {class_kinds: [1], two_hander_pair: {share: 1.5}}\n", error));
    CHECK_FALSE(ClassWeaponTable::parse("nothing: 1\n", error));
}

TEST_CASE("class weapons: the Marksman line can strike with the Xeen Slayer Sword alongside a bow")
{
    constexpr uint32_t SlayerSword = 12500;
    for (const char *pRuleset : {StandardRulesetId, MawRulesetId})
    {
        CAPTURE(pRuleset);
        const std::unique_ptr<LoadedTables> tables = loadTables(pRuleset);
        const ItemTable *pItems = &tables->loader.getItemTable();
        for (const char *pClass : {"Marksman", "Sharpshooter", "Deadeye"})
        {
            CAPTURE(pClass);
            Character marksman = member(pClass);
            teach(marksman, "Bow");
            marksman.equipment.bow = HuntingBow;
            CHECK_FALSE(marksman.hasSkill("Sword"));
            CHECK_EQ(planSlot(*tables, marksman, SlayerSword, EquipmentSlot::MainHand), EquipmentSlot::MainHand);
            marksman.equipment.mainHand = SlayerSword;
            CHECK_FALSE(ClassWeapons::prefersBow(marksman, pItems));
            CHECK_FALSE(ClassWeapons::excludedSlot(marksman, item(*tables, HuntingBow), pItems).has_value());
            marksman.equipmentRuntime.mainHand.broken = true;
            CHECK(ClassWeapons::prefersBow(marksman, pItems));
            marksman.equipment.mainHand = 0;
            marksman.equipmentRuntime.mainHand.broken = false;
            CHECK(ClassWeapons::prefersBow(marksman, pItems));
        }
    }
}

TEST_CASE("class weapons: who holds what in which hand, and the refusals")
{
    const std::unique_ptr<LoadedTables> tables = loadTables(StandardRulesetId);
    const GameRules &rules = standardGameRules();

    SUBCASE("the Barbarian: a two-handed sword or axe in either hand")
    {
        Character barbarian = member("Barbarian");
        teach(barbarian, "Sword");
        teach(barbarian, "Axe");
        const ItemWield sword = rules.items.wield(barbarian, item(*tables, IronTwoHandedSword));
        CHECK_FALSE(sword.twoHanded);
        CHECK(sword.offHand);
        CHECK_EQ(planSlot(*tables, barbarian, IronTwoHandedSword, EquipmentSlot::MainHand), EquipmentSlot::MainHand);
        barbarian.equipment.mainHand = IronTwoHandedSword;
        CHECK_EQ(planSlot(*tables, barbarian, TwoHandedAxe, EquipmentSlot::OffHand), EquipmentSlot::OffHand);

        // A Knight holds the same sword in both hands: nothing goes beside it.
        Character knight = member("Knight");
        teach(knight, "Sword");
        teach(knight, "Axe");
        CHECK(rules.items.wield(knight, item(*tables, IronTwoHandedSword)).twoHanded);
        knight.equipment.mainHand = IronTwoHandedSword;
        CHECK_NE(planSlot(*tables, knight, TwoHandedAxe, EquipmentSlot::OffHand), EquipmentSlot::OffHand);
        CHECK_FALSE(ClassWeapons::starterWeapon(knight, "Sword").has_value());

        // Never a shield (the user, 2026-12-12), even with the skill.
        Character shieldBearer = member("Chieftain");
        teach(shieldBearer, "Shield");
        CHECK_FALSE(planSlot(*tables, shieldBearer, TrollishShield, EquipmentSlot::OffHand).has_value());
        CHECK_FALSE(GameMechanics::canCharacterEquipItem(shieldBearer, item(*tables, TrollishShield), nullptr));
        const std::optional<std::string> refusal =
            GameMechanics::equipRefusalReason(shieldBearer, item(*tables, TrollishShield), nullptr);
        REQUIRE(refusal.has_value());
        CHECK_EQ(*refusal, "The Chieftain cannot use a shield");
    }

    SUBCASE("the Jarl: a mace in the off hand at any mastery, no shield")
    {
        Character jarl = member("Jarl");
        teach(jarl, "Mace");
        teach(jarl, "Shield");
        CHECK(rules.items.wield(jarl, item(*tables, SturdyMace)).offHand);
        CHECK(rules.items.wield(jarl, item(*tables, IronTwoHandedSword)).twoHanded);
        jarl.equipment.mainHand = SturdyMace;
        CHECK_EQ(planSlot(*tables, jarl, Flail, EquipmentSlot::OffHand), EquipmentSlot::OffHand);
        CHECK_FALSE(planSlot(*tables, jarl, TrollishShield, EquipmentSlot::OffHand).has_value());
        CHECK_FALSE(GameMechanics::canCharacterEquipItem(jarl, item(*tables, TrollishShield), nullptr));
        const std::optional<std::string> refusal =
            GameMechanics::equipRefusalReason(jarl, item(*tables, TrollishShield), nullptr);
        REQUIRE(refusal.has_value());
        CHECK_EQ(*refusal, "The Jarl cannot use a shield");

        Character knight = member("Knight");
        teach(knight, "Mace");
        CHECK_FALSE(rules.items.wield(knight, item(*tables, SturdyMace)).offHand);
    }

    SUBCASE("the Marksman: no melee weapon nor shield; a blaster or a bow, one at a time")
    {
        Character marksman = member("Marksman");
        teach(marksman, "Sword");
        teach(marksman, "Bow");
        teach(marksman, "Blaster");
        teach(marksman, "Shield");
        CHECK_FALSE(planSlot(*tables, marksman, IronLongsword, EquipmentSlot::MainHand).has_value());
        CHECK_EQ(GameMechanics::equipRefusalReason(marksman, item(*tables, IronLongsword), nullptr),
            std::optional<std::string>("The Marksman fights with a bow or a blaster only"));
        CHECK_FALSE(planSlot(*tables, marksman, TrollishShield, EquipmentSlot::OffHand).has_value());
        CHECK_EQ(planSlot(*tables, marksman, Blaster, EquipmentSlot::MainHand), EquipmentSlot::MainHand);
        CHECK_EQ(planSlot(*tables, marksman, HuntingBow, EquipmentSlot::Bow), EquipmentSlot::Bow);

        const ItemTable *pItems = &tables->loader.getItemTable();
        CHECK_FALSE(ClassWeapons::excludedSlot(marksman, item(*tables, Blaster), pItems).has_value());
        marksman.equipment.bow = HuntingBow;
        CHECK_EQ(ClassWeapons::excludedSlot(marksman, item(*tables, Blaster), pItems), EquipmentSlot::Bow);
        marksman.equipment.bow = 0;
        marksman.equipment.mainHand = Blaster;
        CHECK_EQ(ClassWeapons::excludedSlot(marksman, item(*tables, HuntingBow), pItems), EquipmentSlot::MainHand);

        // An Archer keeps both.
        Character archer = member("Archer");
        archer.equipment.mainHand = Blaster;
        CHECK_FALSE(ClassWeapons::excludedSlot(archer, item(*tables, HuntingBow), pItems).has_value());
    }

    SUBCASE("the solo bow talents count the Marksman line's blaster as its bow, no other class's (OY-696)")
    {
        const ItemTable *pItems = &tables->loader.getItemTable();

        for (const char *pClass : {"Marksman", "Sharpshooter", "Deadeye"})
        {
            CAPTURE(pClass);
            Character shooter = member(pClass);
            CHECK_FALSE(ClassWeapons::classBlasterInHand(shooter, pItems));
            CHECK_FALSE(ClassWeapons::classBlasterTooltip(shooter).empty());
            shooter.equipment.mainHand = Blaster;
            CHECK(ClassWeapons::classBlasterInHand(shooter, pItems));
            CHECK(ClassWeapons::shootsAsBow(shooter, CharacterAttackMode::Blaster, pItems));
            CHECK(ClassWeapons::shootsAsBow(shooter, CharacterAttackMode::Bow, pItems));
            CHECK_FALSE(ClassWeapons::shootsAsBow(shooter, CharacterAttackMode::Melee, pItems));
            shooter.equipmentRuntime.mainHand.broken = true;
            CHECK_FALSE(ClassWeapons::classBlasterInHand(shooter, pItems));
        }

        // The Ranger's talents say bow and arrows: the blaster he may hold beside a bow stays a blaster.
        for (const char *pClass : {"Ranger", "Archer", "Knight"})
        {
            CAPTURE(pClass);
            Character other = member(pClass);
            other.equipment.mainHand = Blaster;
            CHECK_FALSE(ClassWeapons::classBlasterInHand(other, pItems));
            CHECK_FALSE(ClassWeapons::shootsAsBow(other, CharacterAttackMode::Blaster, pItems));
            CHECK(ClassWeapons::shootsAsBow(other, CharacterAttackMode::Bow, pItems));
            CHECK(ClassWeapons::classBlasterTooltip(other).empty());
        }
    }

    SUBCASE("Party::tryEquipItemOnMember: the refusal's status line, the other ranged weapon to the packs")
    {
        Character marksman = member("Marksman");
        teach(marksman, "Bow");
        teach(marksman, "Blaster");
        marksman.equipment.bow = HuntingBow;
        PartySeed seed;
        seed.members = {marksman};
        Party party;
        party.setItemTable(&tables->loader.getItemTable());
        party.seed(seed);
        std::optional<InventoryItem> held;
        InventoryItem sword;
        sword.objectDescriptionId = IronLongsword;
        sword.identified = true;
        CHECK_FALSE(party.tryEquipItemOnMember(0, EquipmentSlot::MainHand, sword, std::nullopt, true, held));
        CHECK_EQ(party.lastStatus(), "The Marksman fights with a bow or a blaster only");

        InventoryItem blaster;
        blaster.objectDescriptionId = Blaster;
        blaster.identified = true;
        REQUIRE(party.tryEquipItemOnMember(0, EquipmentSlot::MainHand, blaster, std::nullopt, true, held));
        const Character &worn = *party.member(0);
        CHECK_EQ(worn.equipment.mainHand, Blaster);
        CHECK_EQ(worn.equipment.bow, 0u);
        CHECK(std::any_of(worn.inventory.begin(), worn.inventory.end(),
            [](const InventoryItem &carried) { return carried.objectDescriptionId == HuntingBow; }));
    }
}

TEST_CASE("refusal reasons under MAW: the two-handed halberd and the Marksman's blaster (OY-943)")
{
    constexpr uint32_t Voulge = 46;
    const std::unique_ptr<LoadedTables> tables = loadTables("maw");
    REQUIRE_EQ(item(*tables, Voulge).equipStat, "Weapon2");
    MawRules rules(RulesetOptions{}, MawMapLevels{});
    bindGameRules(&rules.gameRules());
    const auto reason = [&tables](const Character &character, uint32_t itemId)
    {
        return GameMechanics::equipPlanRefusalReason(character, item(*tables, itemId),
            &tables->loader.getItemTable(), nullptr, std::nullopt, true).value_or("");
    };

    // Spear Master would only swap the halberd for the shield: no mastery holds both.
    Character knight = member("Knight");
    teach(knight, "Spear", SkillMastery::Expert);
    teach(knight, "Shield");
    knight.equipment.mainHand = Voulge;
    CHECK_EQ(reason(knight, TrollishShield), "Both hands are full");
    // A Lizardfolk Master holds the halberd in one hand.
    knight.raceId = 11;
    CHECK_EQ(reason(knight, TrollishShield), "Needs Spear at Master to hold something in the other hand");

    // MAW's Marksman trains blasters on Bow; the others on Blaster.
    CHECK_EQ(reason(member("Marksman"), Blaster), "Requires the Bow skill");
    CHECK_EQ(reason(member("Archer"), Blaster), "Requires the Blaster skill");
    bindGameRules(nullptr);
}

TEST_CASE("a Minotaur's MAW halberd leaves the off hand free, a spear below Master does not (OY-1216)")
{
    constexpr uint32_t StoneAxe = 31;
    constexpr uint32_t SteelSpear = 42;
    constexpr uint32_t Halberd = 47;
    const auto minotaur = [](SkillMastery axe, SkillMastery spear)
    {
        Character character = member("Minotaur");
        character.raceId = 3;
        teach(character, "Axe", axe);
        teach(character, "Shield");

        if (spear != SkillMastery::None)
        {
            teach(character, "Spear", spear);
        }

        return character;
    };

    SUBCASE("MAW")
    {
        const std::unique_ptr<LoadedTables> tables = loadTables(MawRulesetId);
        MawRules rules(RulesetOptions{}, MawMapLevels{});
        bindGameRules(&rules.gameRules());
        const auto offHand = [&tables](Character character, uint32_t mainHandId, uint32_t itemId)
        {
            character.equipment.mainHand = mainHandId;
            return planSlot(*tables, character, itemId, EquipmentSlot::OffHand);
        };

        // From Expert Axe an axe, from Master a second halberd, and a shield at any mastery, as beside a two-handed
        // axe.
        const Character expert = minotaur(SkillMastery::Expert, SkillMastery::None);
        CHECK_EQ(offHand(expert, Halberd, StoneAxe), std::optional<EquipmentSlot>(EquipmentSlot::OffHand));
        CHECK_EQ(offHand(expert, Halberd, TrollishShield), std::optional<EquipmentSlot>(EquipmentSlot::OffHand));
        CHECK_EQ(offHand(expert, TwoHandedAxe, StoneAxe), std::optional<EquipmentSlot>(EquipmentSlot::OffHand));
        CHECK_NE(offHand(expert, Halberd, Halberd), std::optional<EquipmentSlot>(EquipmentSlot::OffHand));
        const Character master = minotaur(SkillMastery::Master, SkillMastery::None);
        CHECK_EQ(offHand(master, Halberd, Halberd), std::optional<EquipmentSlot>(EquipmentSlot::OffHand));

        // A plain spear still takes both hands below Master Spear, whatever the axe.
        CHECK_FALSE(offHand(minotaur(SkillMastery::Master, SkillMastery::Expert), SteelSpear, StoneAxe).has_value());
        CHECK_FALSE(
            offHand(minotaur(SkillMastery::Master, SkillMastery::Expert), SteelSpear, TrollishShield).has_value());
        CHECK_EQ(offHand(minotaur(SkillMastery::Master, SkillMastery::Master), SteelSpear, StoneAxe),
            std::optional<EquipmentSlot>(EquipmentSlot::OffHand));

        // Others hold a halberd in both hands: no shield goes beside it.
        Character knight = member("Knight");
        teach(knight, "Spear", SkillMastery::Expert);
        teach(knight, "Shield");
        CHECK_FALSE(offHand(knight, Halberd, TrollishShield).has_value());
        bindGameRules(nullptr);
    }

    SUBCASE("Standard: the same halberd is a spear")
    {
        const std::unique_ptr<LoadedTables> tables = loadTables(StandardRulesetId);
        Character character = minotaur(SkillMastery::Master, SkillMastery::Expert);
        character.equipment.mainHand = Halberd;
        CHECK_FALSE(planSlot(*tables, character, TrollishShield, EquipmentSlot::OffHand).has_value());
    }
}

TEST_CASE("class weapons: a pair of two-handers deals 0.74 of each and recovers at the slower one's pace + 5 %")
{
    const std::unique_ptr<LoadedTables> tables = loadTables(StandardRulesetId);
    const ItemTable *pItems = &tables->loader.getItemTable();
    const ItemDefinition &sword = item(*tables, IronTwoHandedSword);
    const ItemDefinition &axe = item(*tables, TwoHandedAxe);
    const ItemDefinition &longsword = item(*tables, IronLongsword);

    Character barbarian = member("Barbarian");
    CHECK_EQ(ClassWeapons::handShare(barbarian, sword, &axe), doctest::Approx(0.74f));
    CHECK_EQ(ClassWeapons::handShare(barbarian, axe, &sword), doctest::Approx(0.74f));
    CHECK_EQ(ClassWeapons::handShare(barbarian, sword, nullptr), doctest::Approx(1.0f));
    CHECK_EQ(ClassWeapons::handShare(barbarian, longsword, &axe), doctest::Approx(1.0f));
    CHECK_EQ(ClassWeapons::handShare(barbarian, axe, &item(*tables, TrollishShield)), doctest::Approx(1.0f));
    CHECK_EQ(ClassWeapons::pairRecoveryScale(barbarian, &sword, &axe), doctest::Approx(1.05f));
    CHECK_EQ(ClassWeapons::pairRecoveryScale(barbarian, &longsword, &axe), doctest::Approx(1.05f));
    CHECK_EQ(ClassWeapons::pairRecoveryScale(barbarian, &sword, nullptr), doctest::Approx(1.0f));
    CHECK_EQ(ClassWeapons::handShare(member("Knight"), sword, &axe), doctest::Approx(1.0f));
    CHECK_EQ(ClassWeapons::pairRecoveryScale(member("Knight"), &sword, &axe), doctest::Approx(1.0f));

    // Standard's rows: each hand's dice at the share; the hand's other terms (Might, skills) once.
    const auto profile = [pItems](const Character &character)
    {
        return GameMechanics::buildCharacterAttackProfile(character, pItems, nullptr);
    };
    const CharacterAttackProfile bare = profile(barbarian);
    Character swordOnly = barbarian;
    swordOnly.equipment.mainHand = IronTwoHandedSword;
    Character axeOnly = barbarian;
    axeOnly.equipment.offHand = TwoHandedAxe;
    Character pair = barbarian;
    pair.equipment.mainHand = IronTwoHandedSword;
    pair.equipment.offHand = TwoHandedAxe;
    const int base = bare.meleeMinDamage - 1;
    REQUIRE_GT(base, 0);
    const int swordMin = profile(swordOnly).meleeMinDamage - base;
    const int swordMax = profile(swordOnly).meleeMaxDamage - base;
    const int axeMin = profile(axeOnly).meleeMinDamage - base;
    const int axeMax = profile(axeOnly).meleeMaxDamage - base;
    const auto share = [](int damage) { return int(std::lround(float(damage) * 0.74f)); };
    CHECK_EQ(profile(pair).meleeMinDamage, base + share(swordMin) + share(axeMin));
    CHECK_EQ(profile(pair).meleeMaxDamage, base + share(swordMax) + share(axeMax));

    const float slower =
        std::max(profile(swordOnly).meleeRecoverySeconds, profile(axeOnly).meleeRecoverySeconds);
    CHECK_EQ(profile(pair).meleeRecoverySeconds, doctest::Approx(slower * 1.05f).epsilon(0.02));

    // A Knight with the same two (as no rule lets it hold them) keeps the whole of each.
    Character knightPair = pair;
    knightPair.className = "Knight";
    CHECK_EQ(profile(knightPair).meleeMinDamage, base + swordMin + axeMin);
}

TEST_CASE("class weapons under MAW: the pair's rows at 0.74, Armsmaster halved per hand, the slower recovery + 5 %")
{
    const std::unique_ptr<LoadedTables> tables = loadTables("maw");
    const ItemTable &items = tables->loader.getItemTable();
    // The two weapons' MAW bases, as MawSpecExampleTests' gear (the dice, sides and bonus MAW's item tables give).
    MawItemData gear;
    std::string error;
    REQUIRE_MESSAGE(gear.loadFromYaml("bases:\n  6: [3.5, 3, 1, 0, 0]\n  36: [3.5, 3, 1, 0, 0]\n", error), error);
    MawRules rules(RulesetOptions{}, MawMapLevels{}, gear);
    MawGameState state;
    state.continentLevels[0] = 20;
    rules.setState(state);
    const CharacterStatValues stats = {15, 15, 15};

    Character barbarian = member("Barbarian");
    teach(barbarian, "Sword");
    teach(barbarian, "Axe");
    // MAW's weapons deal by their power.
    barbarian.equipmentRuntime.mainHand.rulesetFields.itemPower = 4;
    barbarian.equipmentRuntime.offHand.rulesetFields.itemPower = 4;
    Character swordOnly = barbarian;
    swordOnly.equipment.mainHand = IronTwoHandedSword;
    Character pair = swordOnly;
    pair.equipment.offHand = TwoHandedAxe;
    Character knightPair = pair;
    knightPair.className = "Knight";

    const CharacterCombatRows barbarianRows = mawCombatRows(rules, pair, items, stats);
    const CharacterCombatRows knightRows = mawCombatRows(rules, knightPair, items, stats);
    CHECK_LT(barbarianRows.meleeMaximumDamage, knightRows.meleeMaximumDamage);
    CHECK_LT(barbarianRows.meleeMinimumDamage, knightRows.meleeMinimumDamage);
    // The Knight's class terms differ from the Barbarian's; the dice are what the share cuts.
    CHECK_GT(barbarianRows.meleeMaximumDamage,
        mawCombatRows(rules, swordOnly, items, stats).meleeMaximumDamage * 74 / 100);

    // Recovery: the slower weapon's, 5 % more, not MAW's average of the two.
    const int swordDelay = mawCharacterAttackDelay(rules, swordOnly, items, CharacterAttackMode::Melee, 0).delay;
    Character axeOnly = barbarian;
    axeOnly.equipment.mainHand = TwoHandedAxe;
    const int axeDelay = mawCharacterAttackDelay(rules, axeOnly, items, CharacterAttackMode::Melee, 0).delay;
    const int pairDelay = mawCharacterAttackDelay(rules, pair, items, CharacterAttackMode::Melee, 0).delay;
    CHECK_GE(pairDelay, std::max(swordDelay, axeDelay));
    CHECK_GE(pairDelay, mawCharacterAttackDelay(rules, knightPair, items, CharacterAttackMode::Melee, 0).delay);
}

TEST_CASE("the Jarl's maces: Standard deals 0.65 of each in a pair; MAW speeds them by the Sword's row")
{
    std::string error;
    CHECK_FALSE(ClassWeaponTable::parse(
        "classes:\n  - {class_kinds: [1], maw_skill_speed: {skill: Mace, per_point: [0, 1]}}\n", error));
    CHECK_FALSE(ClassWeaponTable::parse(
        "classes:\n  - {class_kinds: [1], standard_pair: {weapons: [Mace], share: 0}}\n", error));

    SUBCASE("Standard: each mace of a pair at 0.65 of its rows, a lone mace whole, a Knight's pair whole")
    {
        const std::unique_ptr<LoadedTables> tables = loadTables(StandardRulesetId);
        const ItemTable *pItems = &tables->loader.getItemTable();
        const ItemDefinition &mace = item(*tables, SturdyMace);
        const ItemDefinition &flail = item(*tables, Flail);
        const Character jarl = member("Jarl");
        CHECK_EQ(ClassWeapons::standardHandShare(jarl, mace, &flail), doctest::Approx(0.65f));
        CHECK_EQ(ClassWeapons::standardHandShare(jarl, mace, nullptr), doctest::Approx(1.0f));
        CHECK_EQ(ClassWeapons::handShare(jarl, mace, &flail), doctest::Approx(1.0f));
        CHECK_EQ(ClassWeapons::standardHandShare(member("Knight"), mace, &flail), doctest::Approx(1.0f));
        CHECK(ClassWeapons::mawSkillSpeed(jarl, "Mace") != nullptr);
        CHECK(ClassWeapons::mawSkillSpeed(jarl, "Axe") == nullptr);
        CHECK(ClassWeapons::mawSkillSpeed(member("Knight"), "Mace") == nullptr);

        const auto profile = [pItems](const Character &character)
        {
            return GameMechanics::buildCharacterAttackProfile(character, pItems, nullptr);
        };
        Character bare = jarl;
        Character mainOnly = jarl;
        mainOnly.equipment.mainHand = SturdyMace;
        Character offOnly = jarl;
        offOnly.equipment.offHand = Flail;
        Character pair = mainOnly;
        pair.equipment.offHand = Flail;
        const int base = profile(bare).meleeMinDamage - 1;
        const int maceMax = profile(mainOnly).meleeMaxDamage - base;
        const int flailMax = profile(offOnly).meleeMaxDamage - base;
        const auto share = [](int damage) { return int(std::lround(float(damage) * 0.65f)); };
        CHECK_EQ(profile(pair).meleeMaxDamage, base + share(maceMax) + share(flailMax));
        // No recovery change.
        CHECK_EQ(profile(pair).meleeRecoverySeconds,
            doctest::Approx(std::max(profile(mainOnly).meleeRecoverySeconds, profile(offOnly).meleeRecoverySeconds))
                .epsilon(0.2));
    }

    SUBCASE("MAW: the Jarl's maces recover faster with Mace from Expert; a Knight's maces as MAW's row has them")
    {
        const std::unique_ptr<LoadedTables> tables = loadTables("maw");
        const ItemTable &items = tables->loader.getItemTable();
        MawRules rules(RulesetOptions{}, MawMapLevels{});
        Character jarl = member("Jarl");
        jarl.skills["Mace"] = {"Mace", 30, SkillMastery::Grandmaster};
        jarl.equipment.mainHand = SturdyMace;
        jarl.equipment.offHand = Flail;
        Character knight = jarl;
        knight.className = "Knight";
        const MawAttackDelay jarlDelay = mawCharacterAttackDelay(rules, jarl, items, CharacterAttackMode::Melee, 0);
        const MawAttackDelay knightDelay =
            mawCharacterAttackDelay(rules, knight, items, CharacterAttackMode::Melee, 0);
        // 30 points at 2 % each (the Sword's row at Grandmaster), paid once for both maces.
        CHECK_LT(jarlDelay.delay, knightDelay.delay);
        Character novice = jarl;
        novice.skills["Mace"].mastery = SkillMastery::Normal;
        Character noviceKnight = novice;
        noviceKnight.className = "Knight";
        CHECK_EQ(mawCharacterAttackDelay(rules, novice, items, CharacterAttackMode::Melee, 0).delay,
            mawCharacterAttackDelay(rules, noviceKnight, items, CharacterAttackMode::Melee, 0).delay);
    }
}

TEST_CASE("class weapons: a mace's stun or paralysis rolls once a swing, from the main hand only")
{
    const std::unique_ptr<LoadedTables> tables = loadTables(StandardRulesetId);
    const ItemTable *pItems = &tables->loader.getItemTable();
    Character jarl = member("Jarl");
    jarl.skills["Mace"] = {"Mace", 10, SkillMastery::Grandmaster};
    jarl.equipment.mainHand = SturdyMace;
    jarl.equipment.offHand = Flail;
    int stuns = 0;
    int paralyses = 0;

    for (uint32_t seed = 0; seed < 400; ++seed)
    {
        std::mt19937 rng(seed);
        const CharacterAttackResult attack =
            GameMechanics::resolveCharacterAttackAgainstArmorClass(jarl, pItems, nullptr, 0, 100.0f, rng);
        stuns += attack.stunTarget ? 1 : 0;
        paralyses += attack.paralyzeTarget ? 1 : 0;
    }

    // One roll a swing: about the chance of a single mace, not two.
    Character single = jarl;
    single.equipment.offHand = 0;
    int singleStuns = 0;
    int singleParalyses = 0;

    for (uint32_t seed = 0; seed < 400; ++seed)
    {
        std::mt19937 rng(seed + 100000);
        const CharacterAttackResult attack =
            GameMechanics::resolveCharacterAttackAgainstArmorClass(single, pItems, nullptr, 0, 100.0f, rng);
        singleStuns += attack.stunTarget ? 1 : 0;
        singleParalyses += attack.paralyzeTarget ? 1 : 0;
    }

    REQUIRE_GT(singleStuns + singleParalyses, 10);
    CHECK_LT(stuns + paralyses, (singleStuns + singleParalyses) * 3 / 2);

    // The off hand's mace alone never rolls it.
    Character offHandOnly = jarl;
    offHandOnly.equipment.mainHand = 0;
    int offHandRolls = 0;

    for (uint32_t seed = 0; seed < 400; ++seed)
    {
        std::mt19937 rng(seed);
        const CharacterAttackResult attack =
            GameMechanics::resolveCharacterAttackAgainstArmorClass(offHandOnly, pItems, nullptr, 0, 100.0f, rng);
        offHandRolls += attack.stunTarget || attack.paralyzeTarget ? 1 : 0;
    }

    CHECK_EQ(offHandRolls, 0);
}

TEST_CASE("a Grandmaster mace's paralysis is resisted as Earth, never renews itself and lasts a game minute a point")
{
    const CombatRules &combat = standardGameRules().combat;
    const ActorRulesetFacts facts = {};
    const auto holds = [&](int level, int earthResistance, bool paralyzed)
    {
        int held = 0;

        for (uint32_t seed = 0; seed < 2000; ++seed)
        {
            std::mt19937 rng(seed);
            CharacterAttackOnMonster context;
            context.pTargetFacts = &facts;
            context.targetLevel = level;
            context.targetEarthResistance = earthResistance;
            context.targetParalyzed = paralyzed;
            context.pRng = &rng;
            CharacterAttackResult attack;
            attack.mode = CharacterAttackMode::Melee;
            attack.hit = true;
            attack.paralyzeTarget = true;
            combat.resolveCharacterAttack(attack, context);
            held += attack.paralyzeTarget ? 1 : 0;
        }

        return held;
    };

    CHECK_EQ(holds(1, 0, false), 2000);
    CHECK_EQ(holds(1, 0, true), 0);
    // Queen Medusa (level 40, immune to Earth).
    CHECK_EQ(holds(40, 200, false), 0);
    // 30 chances in 30 + 20 + 40 / 4.
    CHECK_EQ(double(holds(40, 20, false)) / 2000.0, doctest::Approx(0.5).epsilon(0.1));
    CHECK_EQ(blowEffectSeconds(10), doctest::Approx(20.0f));
}

TEST_CASE("Knight-only items: the Barbarian and Jarl lines pass at every step, the Marksman does not")
{
    const std::unique_ptr<LoadedTables> tables = loadTables(StandardRulesetId);
    const ItemDefinition &plate = item(*tables, SupremePlate);
    REQUIRE_EQ(ItemRuntime::classRestriction(plate), std::optional<std::string>("Knight"));

    for (const char *pClass : {"Knight", "Champion", "Barbarian", "Warmonger", "Chieftain", "Jarl", "Thane", "Warlord"})
    {
        CAPTURE(pClass);
        CHECK(ItemRuntime::characterMeetsClassRestriction(member(pClass), plate));
    }

    for (const char *pClass : {"Marksman", "Deadeye", "Archer", "Summoner", "Paladin"})
    {
        CAPTURE(pClass);
        CHECK_FALSE(ItemRuntime::characterMeetsClassRestriction(member(pClass), plate));
    }

    CHECK(classFollowsLineOf("Jarl", "Knight"));
    CHECK_FALSE(classFollowsLineOf("Jarl", "Champion"));
    CHECK(classFollowsLineOf("Marksman", "Archer"));
    CHECK_EQ(classLinesFollowing("Knight"), std::vector<std::string>{"Barbarian", "Jarl"});
    CHECK_EQ(ItemRuntime::wearRequirementText(plate), std::optional<std::string>("Knight, Barbarian, Jarl only"));
    // The Summoner's line follows the Sorcerer's: the Necromancer's and the Lich's items stay theirs.
    CHECK_FALSE(classFollowsLineOf("Summoner", "Necromancer"));
}

TEST_CASE("the Jarl's knockback: the push kept inside the monster's reach, half for a boss")
{
    ClassKnockback knockback;
    knockback.weapons = {"Mace"};
    knockback.push = 96.0f;
    knockback.keepMargin = 24.0f;
    knockback.bossShare = 0.5f;

    // Reach 400 between centres: a monster at 200 goes the whole 96, at 330 only to 376, at or past 376 not at all.
    CHECK_EQ(ClassWeapons::pushDistance(knockback, 400.0f, 200.0f, false), doctest::Approx(96.0f));
    CHECK_EQ(ClassWeapons::pushDistance(knockback, 400.0f, 330.0f, false), doctest::Approx(46.0f));
    CHECK_EQ(ClassWeapons::pushDistance(knockback, 400.0f, 376.0f, false), doctest::Approx(0.0f));
    CHECK_EQ(ClassWeapons::pushDistance(knockback, 400.0f, 500.0f, false), doctest::Approx(0.0f));
    CHECK_EQ(ClassWeapons::pushDistance(knockback, 400.0f, 200.0f, true), doctest::Approx(48.0f));
    CHECK_EQ(ClassWeapons::pushDistance(knockback, 400.0f, 350.0f, true), doctest::Approx(26.0f));
}

TEST_CASE("the Jarl's critical interrupt: Standard a cooldown per monster, MAW group 3's diminishing returns")
{
    CrowdControlCast cast;
    cast.targetKey = 91;
    cast.nowSeconds = 100.0;
    CHECK_EQ(standardGameRules().spells.classAbilityInterruptCooldown(cast, 6.0f, 1.0f), std::optional<float>(6.0f));

    MawRules maw(RulesetOptions{}, MawMapLevels{});
    const SpellRules &spells = maw.gameRules().spells;

    // 1 s recorded each; refused once the last 20 s hold 3 s (15 %) of paralysis.
    for (const double now : {100.0, 101.0, 102.0})
    {
        cast.nowSeconds = now;
        CHECK_EQ(spells.classAbilityInterruptCooldown(cast, 6.0f, 1.0f), std::optional<float>(0.0f));
    }

    cast.nowSeconds = 103.0;
    CHECK_FALSE(spells.classAbilityInterruptCooldown(cast, 6.0f, 1.0f).has_value());
    // The window moves on.
    cast.nowSeconds = 121.5;
    CHECK(spells.classAbilityInterruptCooldown(cast, 6.0f, 1.0f).has_value());
    // A Thunderclap stun (group 3) counts against it too.
    cast.targetKey = 92;
    cast.nowSeconds = 200.0;
    CHECK_EQ(spells.classAbilityHoldSeconds(cast, 3.0f, CrowdControlDiminishingReturns::ParalyzeGroup),
        doctest::Approx(3.0f));
    cast.nowSeconds = 203.0;
    CHECK_FALSE(spells.classAbilityInterruptCooldown(cast, 6.0f, 1.0f).has_value());
}
