#include "doctest/doctest.h"

#include "engine/AssetFileSystem.h"
#include "engine/AssetScaleTier.h"
#include "game/content/RulesetDefinition.h"
#include "game/content/RulesetOptions.h"
#include "game/data/GameDataLoader.h"
#include "game/gameplay/GameMechanics.h"
#include "game/gameplay/GameplayCombatController.h"
#include "game/gameplay/GameplayProjectileService.h"
#include "game/items/ItemRuntime.h"
#include "game/party/Party.h"
#include "game/party/SkillData.h"
#include "game/rules/ClassResources.h"
#include "game/rules/ClassWeapons.h"
#include "game/rules/CombatRules.h"
#include "game/rules/CraftingRules.h"
#include "game/rules/GameRules.h"
#include "game/rules/ItemRules.h"
#include "game/rules/SkillRules.h"
#include "game/rules/maw/MawCharacterSheet.h"
#include "game/rules/maw/MawCombatRules.h"
#include "game/rules/maw/MawCraftingData.h"
#include "game/rules/maw/MawItemData.h"
#include "game/rules/maw/MawItemFormulas.h"
#include "game/rules/maw/MawItemRules.h"
#include "game/rules/maw/MawRules.h"

#include <algorithm>
#include <array>
#include <cmath>
#include <filesystem>
#include <fstream>
#include <memory>
#include <set>
#include <sstream>
#include <string>
#include <tuple>
#include <vector>

// The Marksman's damage (devdocs/plans/ADVANCED_CLASSES_IMPLEMENTATION.md, phase 5; devdocs/hotn/CLASSES.md "The
// Marksman"): Precision and Elemental infusion in both rulesets, MAW's blaster on the Bow skill, the blaster ladders,
// no wands.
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

std::string readSource(const std::string &relativePath)
{
    std::ifstream input(std::filesystem::path(OPENYAMM_SOURCE_DIR) / relativePath);
    std::ostringstream text;
    text << input.rdbuf();
    return text.str();
}

Character member(const std::string &className)
{
    Character character;
    character.name = className;
    character.className = className;
    character.level = 40;
    character.maxHealth = 100;
    character.health = 100;
    character.might = 30;
    character.accuracy = 30;
    character.speed = 15;
    return character;
}

// Unbound again on the way out, so no later test plays MAW.
struct BoundRules
{
    explicit BoundRules(const GameRules &rules)
    {
        bindGameRules(&rules);
    }

    ~BoundRules()
    {
        bindGameRules(nullptr);
    }
};

constexpr uint32_t HuntingBow = 56;
constexpr uint32_t RecurveBow = 57;
constexpr uint32_t TopBow = 60;
constexpr uint32_t WandOfFire = 152;
// The MM7 Blaster and Blaster Rifle and the MM6 pair: under MAW artifacts that deal the party's level as the top rung.
constexpr uint32_t Blaster = 866;
constexpr uint32_t BlasterRifle = 867;
constexpr uint32_t Mm6Blaster = 1666;
constexpr uint32_t Mm6BlasterRifle = 1667;
// MAW's ladder rows: Blaster I-V, then Blaster Rifle I-V.
constexpr uint32_t BlasterI = 13000;
constexpr uint32_t BlasterV = 13004;
constexpr uint32_t BlasterRifleI = 13005;
constexpr uint32_t BlasterRifleII = 13006;
constexpr uint32_t BlasterRifleV = 13009;
constexpr uint32_t EmeraldOfPower = 1065;

CharacterAttackResult shot(CharacterAttackMode mode, int damage)
{
    CharacterAttackResult attack;
    attack.mode = mode;
    attack.canAttack = true;
    attack.resolvesOnImpact = true;
    attack.damage = damage;
    attack.minimumDamage = damage - 10;
    attack.maximumDamage = damage + 10;
    attack.damageType = mode == CharacterAttackMode::Blaster ? CombatDamageType::Irresistible
                                                             : CombatDamageType::Physical;
    return attack;
}

CharacterAttackOnMonster context(const Character &character, const ItemTable &items, std::mt19937 &rng, int minimum,
    int maximum)
{
    CharacterAttackOnMonster result;
    result.pCharacter = &character;
    result.pItemTable = &items;
    result.minimumDamage = minimum;
    result.maximumDamage = maximum;
    result.pRng = &rng;
    return result;
}

bool fourElements(CombatDamageType type)
{
    return type == CombatDamageType::Fire || type == CombatDamageType::Air || type == CombatDamageType::Water
        || type == CombatDamageType::Earth;
}
}

TEST_CASE("the Marksman's damage rules: the layer's numbers by class kind")
{
    const std::unique_ptr<LoadedTables> tables = loadTables(StandardRulesetId);

    for (const char *pClass : {"Marksman", "Sharpshooter", "Deadeye"})
    {
        CAPTURE(pClass);
        const Character marksman = member(pClass);
        const ClassShotPassives *pPassives = ClassWeapons::shotPassives(marksman);
        REQUIRE(pPassives != nullptr);
        CHECK_EQ(pPassives->precisionPercent, doctest::Approx(15.0f));
        CHECK_EQ(pPassives->infusionPercent, doctest::Approx(20.0f));
        CHECK_EQ(pPassives->infusionElements,
            std::vector<CombatDamageType>{
                CombatDamageType::Fire, CombatDamageType::Air, CombatDamageType::Water, CombatDamageType::Earth});
        const ClassMawBlaster *pBlaster = ClassWeapons::mawBlaster(marksman);
        REQUIRE(pBlaster != nullptr);
        CHECK_EQ(pBlaster->skill, "Bow");
        CHECK_EQ(pBlaster->masterDelayDivisor, doctest::Approx(1.7f));
        CHECK_FALSE(classWeaponRuleOf(marksman)->wands);
        // No class bar: the passives never pass through the Barbarian's and Jarl's capped bonuses.
        CHECK(classResourceOf(marksman) == nullptr);
    }

    for (const char *pClass : {"Archer", "Barbarian", "Jarl", "Knight"})
    {
        CAPTURE(pClass);
        CHECK(ClassWeapons::shotPassives(member(pClass)) == nullptr);
        CHECK(ClassWeapons::mawBlaster(member(pClass)) == nullptr);
    }

    std::string error;
    CHECK_FALSE(ClassWeaponTable::parse(
        "classes:\n  - {class_kinds: [1], shot_passives: {infusion_percent: 25, infusion_elements: [Mind]}}\n", error));
    CHECK_FALSE(ClassWeaponTable::parse(
        "classes:\n  - {class_kinds: [1], shot_passives: {infusion_percent: 25}}\n", error));
    CHECK_FALSE(ClassWeaponTable::parse(
        "classes:\n  - {class_kinds: [1], maw_blaster: {skill: Bow, master_delay_divisor: 0.5}}\n", error));
}

TEST_CASE("the Marksman's passives under Standard: Precision and a random element on arrows and blaster shots")
{
    const std::unique_ptr<LoadedTables> tables = loadTables(StandardRulesetId);
    const ItemTable &items = tables->loader.getItemTable();
    const CombatRules &combat = standardGameRules().combat;
    const Character marksman = member("Marksman");
    const Character archer = member("Archer");
    std::set<CombatDamageType> elements;

    for (CharacterAttackMode mode : {CharacterAttackMode::Bow, CharacterAttackMode::Blaster})
    {
        for (uint32_t seed = 0; seed < 40; ++seed)
        {
            std::mt19937 rng(seed);
            CharacterAttackResult attack = shot(mode, 100);
            combat.resolveCharacterAttack(attack, context(marksman, items, rng, 90, 110));
            CHECK_EQ(attack.damage, 115);
            CHECK_EQ(attack.minimumDamage, int(std::lround(90 * 1.15)));
            CHECK_EQ(attack.maximumDamage, int(std::lround(110 * 1.15)));
            CHECK_EQ(attack.infusionDamage, 23);
            CHECK(fourElements(attack.infusionType));
            elements.insert(attack.infusionType);
        }
    }

    CHECK_EQ(elements.size(), 4u);

    // An Archer's arrow, and a blow, keep the engine's damage.
    std::mt19937 rng(1);
    CharacterAttackResult arrow = shot(CharacterAttackMode::Bow, 100);
    combat.resolveCharacterAttack(arrow, context(archer, items, rng, 90, 110));
    CHECK_EQ(arrow.damage, 100);
    CHECK_EQ(arrow.infusionDamage, 0);
    CharacterAttackResult blow = shot(CharacterAttackMode::Melee, 100);
    combat.resolveCharacterAttack(blow, context(marksman, items, rng, 90, 110));
    CHECK_EQ(blow.damage, 100);
    CHECK_EQ(blow.infusionDamage, 0);
}

TEST_CASE("the Marksman's passives under MAW: on the shot's own roll, before the weapon's add-ons")
{
    const std::unique_ptr<LoadedTables> tables = loadTables("maw");
    const ItemTable &items = tables->loader.getItemTable();
    REQUIRE(tables->loader.mawItemData() != nullptr);
    MawRules rules(RulesetOptions{}, MawMapLevels{}, *tables->loader.mawItemData());
    rules.state().continentLevels[0] = 40;
    Character marksman = member("Marksman");
    marksman.skills["Bow"] = {"Bow", 10, SkillMastery::Expert};
    marksman.equipment.bow = HuntingBow;
    marksman.equipmentRuntime.bow.rulesetFields.itemPower = 8;

    // The same shot with the layer's rules and with a Marksman entry that has no passives.
    const auto resolve = [&](uint32_t seed)
    {
        std::mt19937 rng(seed);
        CharacterAttackResult attack = shot(CharacterAttackMode::Bow, 0);
        rules.gameRules().combat.resolveCharacterAttack(attack, context(marksman, items, rng, 40, 60));
        return attack;
    };
    const CharacterAttackResult passive = resolve(5);
    std::string error;
    const std::optional<ClassWeaponTable> plain = ClassWeaponTable::parse(
        "classes:\n  - {class_kinds: [24], shield: false, melee_weapons: false, one_ranged_weapon: true}\n", error);
    REQUIRE_MESSAGE(plain.has_value(), error);
    const ClassWeaponTable *pShipped = &classWeaponTable();
    bindClassWeaponTable(&*plain);
    const CharacterAttackResult without = resolve(5);
    bindClassWeaponTable(pShipped);

    REQUIRE_GT(without.damage, 0);
    CHECK_EQ(passive.damage, doctest::Approx(without.damage * 1.15).epsilon(0.02));
    CHECK_EQ(passive.maximumDamage, doctest::Approx(without.maximumDamage * 1.15).epsilon(0.02));
    CHECK_EQ(passive.infusionDamage, int(std::lround(passive.damage * 0.20)));
    CHECK(fourElements(passive.infusionType));
    CHECK_EQ(without.infusionDamage, 0);
    CHECK(passive.criticalDamage == without.criticalDamage);
}

TEST_CASE("an infusion joins a party missile at the monster, resisted by its element, in both rulesets")
{
    const std::unique_ptr<LoadedTables> tables = loadTables(StandardRulesetId);
    const ItemTable &items = tables->loader.getItemTable();
    MawRules maw(RulesetOptions{}, MawMapLevels{});
    Character marksman = member("Marksman");
    PartySeed seed;
    seed.members = {marksman};
    Party standardParty;
    standardParty.setItemTable(&items);
    standardParty.seed(seed);
    Party mawParty;
    mawParty.setItemTable(&items);
    mawParty.seed(seed);
    mawParty.setRules(&maw.gameRules());

    GameplayProjectileService::ProjectileState projectile;
    projectile.sourceKind = GameplayProjectileService::ProjectileState::SourceKind::Party;
    projectile.sourcePartyMemberIndex = 0;
    projectile.damage = 100;
    projectile.damageType = CombatDamageType::Irresistible;
    projectile.infusionDamage = 25;
    projectile.infusionType = CombatDamageType::Fire;

    for (Party *pParty : {&standardParty, &mawParty})
    {
        const bool standard = pParty == &standardParty;
        CAPTURE(standard);
        PartyMissileSource source;
        source.pAttacker = pParty->member(0);
        std::mt19937 rng(7);
        GameplayProjectileService::addPartyArrowElements(source, projectile, pParty, &items, rng);
        REQUIRE(source.weaponElements.has_value());
        CHECK_EQ(source.weaponElements->fire, 25);
        CHECK_EQ(source.weaponElements->total(), 25);
        CHECK_EQ(source.addedElementalDamage, standard ? 25 : 0);

        // The shot's own part unresisted, the fire part by the monster's fire resistance.
        source.resistances.physical = 100;
        const CombatRules &combat = pParty->rules().combat;
        const auto damageAgainst = [&](int fireResistance, CombatDamageType type, int resistance)
        {
            PartyMissileSource against = source;
            against.resistances.fire = fireResistance;
            std::mt19937 hitRng(11);
            return resolveDamageToMonster(combat, 100, type, resistance, 0, hitRng, ActorRulesetFacts{}, {}, against);
        };
        CHECK_EQ(damageAgainst(0, CombatDamageType::Irresistible, 0), 125);
        CHECK_LT(damageAgainst(200, CombatDamageType::Irresistible, 0), 125);
        CHECK_GE(damageAgainst(200, CombatDamageType::Irresistible, 0), 100);

        // MAW: a missile's own part keeps the resistance its shot chose (a fire arrow's), beside its elements.
        if (!standard)
        {
            CHECK_EQ(damageAgainst(0, CombatDamageType::Physical, 0), 125);
        }
    }
}

TEST_CASE("MAW's Marksman shoots blasters as bows: the bow's rows, its delay / 1.7 from Master, energy")
{
    const std::unique_ptr<LoadedTables> tables = loadTables("maw");
    const ItemTable &items = tables->loader.getItemTable();
    REQUIRE(tables->loader.mawItemData() != nullptr);
    MawRules rules(RulesetOptions{}, MawMapLevels{}, *tables->loader.mawItemData());
    rules.state().continentLevels[0] = 40;
    const BoundRules bound(rules.gameRules());
    const CharacterStatValues stats = {30, 30, 15};

    // Blaster Rifle II and the Recurve Bow are both rung 2.25 with five dice: one row at one item power.
    Character bowman = member("Marksman");
    bowman.skills["Bow"] = {"Bow", 10, SkillMastery::Expert};
    bowman.equipment.bow = RecurveBow;
    bowman.equipmentRuntime.bow.rulesetFields.itemPower = 8;
    Character gunner = member("Marksman");
    gunner.skills["Bow"] = {"Bow", 10, SkillMastery::Expert};
    gunner.equipment.mainHand = BlasterRifleII;
    gunner.equipmentRuntime.mainHand.rulesetFields.itemPower = 8;

    const CharacterCombatRows bowRows = mawCombatRows(rules, bowman, items, stats);
    const CharacterCombatRows gunRows = mawCombatRows(rules, gunner, items, stats);
    REQUIRE(gunRows.blasterDamage.has_value());
    CHECK_EQ(gunRows.blasterDamage->first, bowRows.rangedMinimumDamage);
    CHECK_EQ(gunRows.blasterDamage->second, bowRows.rangedMaximumDamage);
    CHECK_EQ(gunRows.blasterAttack, std::optional<int>(bowRows.rangedAttack));
    CHECK_EQ(rules.gameRules().items.weaponSkill(gunner, *items.get(BlasterRifleII)), "Bow");

    // A found Blaster Rifle (an artifact) shoots as the top bow at the party's level, on the Bow skill.
    Character finder = gunner;
    finder.equipment.mainHand = BlasterRifle;
    Character levelBowman = bowman;
    levelBowman.equipment.bow = TopBow;
    levelBowman.equipmentRuntime.bow.rulesetFields.itemPower = uint16_t(mawItemPowerForLevel(40));
    const CharacterCombatRows finderRows = mawCombatRows(rules, finder, items, stats);
    const CharacterCombatRows levelBowRows = mawCombatRows(rules, levelBowman, items, stats);
    REQUIRE(finderRows.blasterDamage.has_value());
    CHECK_EQ(finderRows.blasterDamage->first, levelBowRows.rangedMinimumDamage);
    CHECK_EQ(finderRows.blasterDamage->second, levelBowRows.rangedMaximumDamage);

    // The profile shoots those rows at the ranged attack, on the Bow skill.
    const CharacterAttackProfile profile = GameMechanics::buildCharacterAttackProfile(gunner, &items, nullptr);
    CHECK(profile.hasBlaster);
    CHECK_EQ(profile.rangedMinDamage, gunRows.blasterDamage->first);
    CHECK_EQ(profile.rangedMaxDamage, gunRows.blasterDamage->second);
    CHECK_EQ(profile.rangedSkillLevel, 10u);

    // The delay: the bow's at Expert, divided by 1.7 from Master; the damage multiplier stays the bow's.
    const auto delay = [&](const Character &character, CharacterAttackMode mode)
    {
        return mawCharacterAttackDelay(rules, character, items, mode, 15);
    };
    CHECK_EQ(delay(gunner, CharacterAttackMode::Blaster).delay, delay(bowman, CharacterAttackMode::Bow).delay);
    CHECK_EQ(delay(gunner, CharacterAttackMode::Blaster).damageMultiplier,
        doctest::Approx(delay(bowman, CharacterAttackMode::Bow).damageMultiplier));
    Character masterGunner = gunner;
    masterGunner.skills["Bow"].mastery = SkillMastery::Master;
    Character masterBowman = bowman;
    masterBowman.skills["Bow"].mastery = SkillMastery::Master;
    const MawAttackDelay masterBow = delay(masterBowman, CharacterAttackMode::Bow);
    CHECK_EQ(delay(masterGunner, CharacterAttackMode::Blaster).delay, int(std::lround(masterBow.delay / 1.7)));
    CHECK_EQ(delay(masterGunner, CharacterAttackMode::Blaster).damageMultiplier,
        doctest::Approx(masterBow.damageMultiplier));

    // A shot: energy, as every blaster's, at every mastery (user, 2026-12-11).
    const auto resolve = [&](const Character &character, uint32_t seed)
    {
        std::mt19937 rng(seed);
        CharacterAttackResult attack = shot(CharacterAttackMode::Blaster, 0);
        const std::pair<int, int> range = mawCombatRows(rules, character, items, stats).blasterDamage.value();
        rules.gameRules().combat.resolveCharacterAttack(attack, context(character, items, rng, range.first,
            range.second));
        return attack;
    };
    const CharacterAttackResult master = resolve(masterGunner, 3);
    CHECK(master.damageType == CombatDamageType::Irresistible);
    CHECK_FALSE(master.fireArrow);
    Character grandmaster = masterGunner;
    grandmaster.skills["Bow"].mastery = SkillMastery::Grandmaster;
    const CharacterAttackResult grandmasterShot = resolve(grandmaster, 3);
    CHECK(grandmasterShot.damageType == CombatDamageType::Irresistible);
    CHECK_FALSE(grandmasterShot.fireArrow);

    // The blaster's own enchantment rides on the shot.
    Character enchanted = masterGunner;
    enchanted.equipmentRuntime.mainHand.specialEnchantId = 12;
    CHECK_GT(resolve(enchanted, 3).damage, master.damage);

    // An Archer's blaster is MAW's as before: the melee rows, a fixed delay at 0.4 of the damage, energy.
    Character archer = gunner;
    archer.className = "Archer";
    archer.skills["Blaster"] = {"Blaster", 10, SkillMastery::Expert};
    const CharacterCombatRows archerRows = mawCombatRows(rules, archer, items, stats);
    REQUIRE(archerRows.blasterDamage.has_value());
    CHECK_EQ(archerRows.blasterDamage->first, archerRows.meleeMinimumDamage);
    CHECK_FALSE(archerRows.blasterAttack.has_value());
    CHECK_EQ(delay(archer, CharacterAttackMode::Blaster).damageMultiplier, doctest::Approx(0.4));
    CHECK_EQ(rules.gameRules().items.weaponSkill(archer, *items.get(BlasterRifleII)), "Blaster");
    std::mt19937 rng(3);
    CharacterAttackResult archerShot = shot(CharacterAttackMode::Blaster, 0);
    rules.gameRules().combat.resolveCharacterAttack(archerShot, context(archer, items, rng, 10, 20));
    CHECK(archerShot.damageType == CombatDamageType::Irresistible);
}

TEST_CASE("Standard's Marksman keeps the engine's blaster: the Blaster skill, the engine's rows and an energy shot")
{
    const std::unique_ptr<LoadedTables> tables = loadTables(StandardRulesetId);
    const ItemTable &items = tables->loader.getItemTable();
    Character marksman = member("Marksman");
    marksman.skills["Blaster"] = {"Blaster", 10, SkillMastery::Expert};
    marksman.skills["Bow"] = {"Bow", 10, SkillMastery::Grandmaster};
    marksman.equipment.mainHand = Blaster;
    Character archer = marksman;
    archer.className = "Archer";
    const CharacterAttackProfile marksmanProfile =
        GameMechanics::buildCharacterAttackProfile(marksman, &items, nullptr);
    const CharacterAttackProfile archerProfile = GameMechanics::buildCharacterAttackProfile(archer, &items, nullptr);
    CHECK_EQ(marksmanProfile.rangedMinDamage, archerProfile.rangedMinDamage);
    CHECK_EQ(marksmanProfile.rangedMaxDamage, archerProfile.rangedMaxDamage);
    CHECK_EQ(marksmanProfile.rangedAttackBonus, archerProfile.rangedAttackBonus);
    CHECK_EQ(standardGameRules().items.weaponSkill(marksman, *items.get(Blaster)), "Blaster");
    std::mt19937 rng(2);
    CharacterAttackResult attack = shot(CharacterAttackMode::Blaster, 100);
    standardGameRules().combat.resolveCharacterAttack(attack, context(marksman, items, rng, 90, 110));
    CHECK(attack.damageType == CombatDamageType::Irresistible);
    // The ladders are MAW's own rows.
    CHECK(items.get(BlasterI) == nullptr);
}

TEST_CASE("MAW's blaster ladders: found blasters deal as before; the Emerald makes one rung V and climbs I-IV")
{
    const std::unique_ptr<LoadedTables> tables = loadTables("maw");
    const ItemTable &items = tables->loader.getItemTable();
    const MawItemData *pData = tables->loader.mawItemData();
    REQUIRE(pData != nullptr);
    const std::array<const char *, 5> numerals = {"I", "II", "III", "IV", "V"};
    const std::array<double, 5> rungs = {1, 2.25, 3.5, 4.75, 6};

    // Rungs I-V: MAW's own rows at the bow ladder's rungs (the Hunting Bow's to the top bow's).
    for (size_t step = 0; step < 5; ++step)
    {
        for (const auto &[first, name, picture] : {std::tuple(BlasterI, "Blaster", "7item064"),
                 std::tuple(BlasterRifleI, "Blaster Rifle", "7item065")})
        {
            const uint32_t itemId = first + uint32_t(step);
            CAPTURE(itemId);
            const ItemDefinition *pItem = items.get(itemId);
            REQUIRE(pItem != nullptr);
            CHECK_EQ(pItem->name, std::string(name) + " " + numerals[step]);
            CHECK_EQ(pItem->iconName, picture);
            CHECK_EQ(canonicalSkillName(pItem->skillGroup), "Blaster");
            const MawBaseItem *pBase = pData->baseItem(itemId);
            REQUIRE(pBase != nullptr);
            CHECK_EQ(pBase->rung, doctest::Approx(rungs[step]));
            const MawBaseItem *pBow = pData->baseItem(HuntingBow + uint32_t(step));
            REQUIRE(pBow != nullptr);
            CHECK_EQ(pBow->rung, doctest::Approx(pBase->rung));
        }
    }

    MawCraftingData crafting;
    std::string error;
    REQUIRE_MESSAGE(
        crafting.loadFromYaml(readSource("assets_dev/engine/rulesets/maw/data/crafting.yml"), error), error);
    MawRules rules(RulesetOptions{}, MawMapLevels{}, *pData, MawPromotionData{}, crafting);
    const BoundRules bound(rules.gameRules());

    // The found blasters are the artifacts they were: the top rung at the party's level, for any class.
    for (const uint32_t found : {Blaster, BlasterRifle, Mm6Blaster, Mm6BlasterRifle})
    {
        CAPTURE(found);
        const MawArtifact *pArtifact = pData->artifact(found);
        REQUIRE(pArtifact != nullptr);
        CHECK_EQ(pArtifact->rung, doctest::Approx(6));
        CHECK(pData->baseItem(found) == nullptr);
    }

    // A Knight's found Blaster under MAW at party levels 50, 100 and 200: the weapon is a top-rung three-dice weapon
    // at the party's level, as before this work, and the Knight shoots it with the melee rows (x 0.4 at the shot). The
    // old and new rows a character sheet shows are in the plan's phase 5 entry, run with the builds before and after.
    Character knight = member("Knight");
    knight.skills["Blaster"] = {"Blaster", 10, SkillMastery::Expert};
    knight.equipment.mainHand = Blaster;
    const CharacterStatValues stats = {30, 30, 15};

    for (const int level : {50, 100, 200})
    {
        CAPTURE(level);
        rules.state().continentLevels[0] = level;
        const std::optional<MawWeaponDamage> weapon = rules.itemRules().weaponDamage(*items.get(Blaster), {}, level);
        const MawWeaponDamage topRung = mawWeaponDamage(rules.state().totalLevel(), false, 6, 3, 1);
        REQUIRE(weapon);
        CHECK_EQ(weapon->minimum, topRung.minimum);
        CHECK_EQ(weapon->maximum, topRung.maximum);
        const CharacterCombatRows rows = mawCombatRows(rules, knight, items, stats);
        REQUIRE(rows.blasterDamage.has_value());
        CHECK_EQ(rows.blasterDamage->first, rows.meleeMinimumDamage);
        CHECK_EQ(rows.blasterDamage->second, rows.meleeMaximumDamage);
    }

    // The Emerald of Power makes a found blaster the top of its ladder at the party's level's item power: the same
    // damage, now a base item to craft on.
    rules.state().continentLevels[0] = 60;
    const auto upgrade = [&](const InventoryItem &target, const char *pWorld)
    {
        CraftingContext craftingContext;
        craftingContext.pItemTable = &items;
        craftingContext.ownerLevel = 200;
        craftingContext.worldId = pWorld;
        InventoryItem emerald;
        emerald.objectDescriptionId = EmeraldOfPower;
        return rules.gameRules().crafting.craft(target, emerald, craftingContext);
    };

    for (const auto &[found, top, world] : {std::tuple(Blaster, BlasterV, "mm7"),
             std::tuple(Mm6Blaster, BlasterV, "mm6"), std::tuple(BlasterRifle, BlasterRifleV, "mm7"),
             std::tuple(Mm6BlasterRifle, BlasterRifleV, "mm6")})
    {
        CAPTURE(found);
        InventoryItem given;
        given.objectDescriptionId = found;
        given.identified = true;
        const CraftResult climbed = upgrade(given, world);
        REQUIRE(climbed.possible);
        CHECK_EQ(climbed.target.objectDescriptionId, top);
        CHECK_EQ(climbed.target.rulesetFields.itemPower, mawItemPowerForLevel(rules.state().totalLevel()));
        CHECK_EQ(int(climbed.target.rulesetFields.dropLevel), int(rules.state().totalLevel()));
        const std::optional<MawWeaponDamage> before =
            rules.itemRules().weaponDamage(*items.get(found), given.rulesetFields, 60);
        const std::optional<MawWeaponDamage> after =
            rules.itemRules().weaponDamage(*items.get(top), climbed.target.rulesetFields, 60);
        REQUIRE(before);
        REQUIRE(after);
        CHECK_EQ(after->minimum, before->minimum);
        CHECK_EQ(after->maximum, before->maximum);
        // From there MAW's own rule goes on: Blaster V to the stronger Blaster Rifle V (the weakest base of the skill
        // above it), and Blaster Rifle V, the strongest, nowhere.
        const CraftResult further = upgrade(climbed.target, world);
        CHECK_EQ(further.possible, top == BlasterV);
        if (top == BlasterV)
        {
            CHECK_EQ(further.target.objectDescriptionId, BlasterRifleV);
        }
    }

    // Rungs I-IV climb one rung (not reached in play yet: no drop), keeping their item power.
    const auto ladderItem = [](uint32_t itemId)
    {
        InventoryItem item;
        item.objectDescriptionId = itemId;
        item.identified = true;
        item.rulesetFields.dropLevel = 30;
        item.rulesetFields.itemPower = 6;
        return item;
    };
    CHECK_EQ(upgrade(ladderItem(BlasterI), "mm7").target.objectDescriptionId, BlasterI + 1);
    CHECK_EQ(upgrade(ladderItem(BlasterI + 3), "mm7").target.objectDescriptionId, BlasterV);
    CHECK_EQ(upgrade(ladderItem(BlasterRifleI), "mm7").target.objectDescriptionId, BlasterRifleI + 1);
    CHECK_EQ(upgrade(ladderItem(BlasterRifleI + 3), "mm7").target.objectDescriptionId, BlasterRifleV);
    CHECK_EQ(upgrade(ladderItem(BlasterI), "mm7").target.rulesetFields.itemPower, 6);

    // A step from an unknown item, to a lower rung or twice from one item is refused.
    MawItemData unknown;
    CHECK_FALSE(unknown.loadFromYaml("bases:\n  1: [1, 2, 0, 0, 0]\nemerald_steps:\n  - [99999, 1]\n", error));
    MawItemData lower;
    CHECK_FALSE(lower.loadFromYaml(
        "bases:\n  1: [1, 2, 0, 0, 0]\n  2: [2, 2, 0, 0, 0]\nemerald_steps:\n  - [2, 1]\n", error));
    MawItemData twice;
    CHECK_FALSE(twice.loadFromYaml(
        "bases:\n  1: [1, 2, 0, 0, 0]\n  2: [2, 2, 0, 0, 0]\n  3: [3, 2, 0, 0, 0]\nemerald_steps:\n  - [1, 2]\n"
        "  - [1, 3]\n", error));
}

TEST_CASE("MAW's blaster rungs I-IV drop from treasure level 3; V does not; no shop sells a rung")
{
    const std::unique_ptr<LoadedTables> tables = loadTables("maw");
    const ItemTable &items = tables->loader.getItemTable();
    // Treasure levels 1-6 (rulesets/maw/content/random_items_blasters.append.txt): about a fifth of the bows' weight.
    const std::array<std::array<int, 6>, 10> weights = {{
        {0, 0, 2, 1, 0, 0}, {0, 0, 1, 1, 1, 0}, {0, 0, 0, 1, 1, 1}, {0, 0, 0, 0, 1, 1}, {0, 0, 0, 0, 0, 0},
        {0, 0, 1, 0, 0, 0}, {0, 0, 0, 1, 0, 0}, {0, 0, 0, 0, 1, 0}, {0, 0, 0, 0, 0, 1}, {0, 0, 0, 0, 0, 0}}};

    for (uint32_t step = 0; step < 10; ++step)
    {
        const ItemDefinition *pItem = items.get(BlasterI + step);
        CAPTURE(BlasterI + step);
        REQUIRE(pItem != nullptr);
        REQUIRE(pItem->randomTreasureWeights.size() == 6);

        for (size_t level = 0; level < 6; ++level)
        {
            CHECK(pItem->randomTreasureWeights[level] == weights[step][level]);
        }

        CHECK(pItem->hasContentFlag("NoShop"));
        CHECK_FALSE(ItemRuntime::isRareItem(*pItem));
    }

    // A blaster family weighs less than the bows at each treasure level it drops in.
    for (size_t level = 2; level < 6; ++level)
    {
        int blasters = 0;
        int bows = 0;

        for (uint32_t step = 0; step < 10; ++step)
        {
            blasters += items.get(BlasterI + step)->randomTreasureWeights[level];
        }

        for (uint32_t bow = 56; bow <= 60; ++bow)
        {
            bows += items.get(bow)->randomTreasureWeights[level];
        }

        CAPTURE(level + 1);
        CHECK(blasters > 0);
        CHECK(blasters * 3 <= bows);
    }
}

TEST_CASE("the Marksman uses no wand; scrolls are not weapons")
{
    const std::unique_ptr<LoadedTables> tables = loadTables(StandardRulesetId);
    const ItemTable &items = tables->loader.getItemTable();
    const ItemDefinition *pWand = items.get(WandOfFire);
    REQUIRE(pWand != nullptr);
    REQUIRE_EQ(pWand->equipStat, "WeaponW");
    const Character marksman = member("Marksman");
    CHECK_EQ(GameMechanics::equipRefusalReason(marksman, *pWand, nullptr),
        std::optional<std::string>("The Marksman cannot use wands"));
    CHECK_FALSE(GameMechanics::canCharacterEquipItem(marksman, *pWand, nullptr));
    CHECK_FALSE(GameMechanics::equipRefusalReason(member("Archer"), *pWand, nullptr).has_value());
}

TEST_CASE("MAW's Marksman line reaches Mana Shield Master, and the shield spends its spell points")
{
    const std::unique_ptr<LoadedTables> tables = loadTables("maw");
    const ClassSkillTable &classes = tables->loader.getClassSkillTable();
    CHECK_EQ(classes.getClassCap("Sharpshooter", "ManaShield"), SkillMastery::Master);
    CHECK_EQ(classes.getClassCap("Deadeye", "ManaShield"), SkillMastery::Master);
    MawRules rules(RulesetOptions{}, MawMapLevels{});
    Character deadeye = member("Deadeye");
    deadeye.skills["ManaShield"] = {"ManaShield", 20, SkillMastery::Master};
    deadeye.spellPoints = 100;
    PartySeed seed;
    seed.members = {deadeye};
    Party party;
    party.seed(seed);
    party.setRules(&rules.gameRules());
    REQUIRE(party.member(0) != nullptr);
    party.member(0)->spellPoints = 100;
    REQUIRE(party.member(0)->hasSkill("ManaShield"));
    CHECK_LT(rules.gameRules().combat.absorbCharacterDamage(party, 0, 50), 50);
    CHECK_LT(party.member(0)->spellPoints, 100);
}

TEST_CASE("a hit line names the infusion's element")
{
    GameplayCombatController::CombatEvent event = {};
    event.type = GameplayCombatController::CombatEventType::PartyProjectileActorImpact;
    event.hit = true;
    event.damage = 30;
    event.infusionType = CombatDamageType::Water;
    CHECK_EQ(GameplayCombatController::formatPartyProjectileActorImpactStatusText("Ariel", "Dragon", event),
        "Ariel shoots Dragon for 30 points (infusion: water)");
    event.infusionType = CombatDamageType::Physical;
    CHECK_EQ(GameplayCombatController::formatPartyProjectileActorImpactStatusText("Ariel", "Dragon", event),
        "Ariel shoots Dragon for 30 points");
}
