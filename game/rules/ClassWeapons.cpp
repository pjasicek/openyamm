#include "game/rules/ClassWeapons.h"

#include "engine/Localization.h"
#include "game/gameplay/GameMechanics.h"
#include "game/party/Party.h"
#include "game/party/SkillData.h"
#include "game/rules/ItemRules.h"
#include "game/tables/ItemTable.h"

#include <yaml-cpp/yaml.h>

#include <algorithm>
#include <cmath>
#include <exception>
#include <random>

namespace OpenYAMM::Game
{
namespace
{
const ClassWeaponTable *g_pClassWeaponTable = nullptr;

bool readFloat(const YAML::Node &node, const char *pKey, float &value, std::string &error)
{
    const YAML::Node field = node[pKey];

    if (!field)
    {
        return true;
    }

    try
    {
        value = field.as<float>();
        return true;
    }
    catch (const std::exception &)
    {
        error = std::string("class_weapons.yml: '") + pKey + "' is not a number";
        return false;
    }
}

std::vector<std::string> readSkills(const YAML::Node &node)
{
    std::vector<std::string> skills;

    if (node && node.IsSequence())
    {
        for (const YAML::Node &skill : node)
        {
            skills.push_back(canonicalSkillName(skill.as<std::string>()));
        }
    }

    return skills;
}

// An infusion's element: one ElementalDamageBonuses carries (a weapon's elements at the monster).
bool infusionElement(CombatDamageType type)
{
    switch (type)
    {
        case CombatDamageType::Fire:
        case CombatDamageType::Air:
        case CombatDamageType::Water:
        case CombatDamageType::Earth:
        case CombatDamageType::Body:
        case CombatDamageType::Light:
        case CombatDamageType::Dark:
            return true;
        default:
            return false;
    }
}

bool readShotPassives(const YAML::Node &node, ClassShotPassives &passives, std::string &error)
{
    if (!readFloat(node, "precision_percent", passives.precisionPercent, error)
        || !readFloat(node, "infusion_percent", passives.infusionPercent, error))
    {
        return false;
    }

    if (const YAML::Node elements = node["infusion_elements"])
    {
        for (const YAML::Node &element : elements)
        {
            const CombatDamageType type = GameMechanics::parseCombatDamageType(element.as<std::string>());

            if (!infusionElement(type))
            {
                error = "class_weapons.yml: an infusion element must be Fire, Air, Water, Earth, Body, Light or Dark";
                return false;
            }

            passives.infusionElements.push_back(type);
        }
    }

    if (passives.precisionPercent < 0.0f || passives.infusionPercent < 0.0f
        || (passives.infusionPercent > 0.0f && passives.infusionElements.empty()))
    {
        error = "class_weapons.yml: shot_passives need percentages of at least 0 and an infusion's elements";
        return false;
    }

    return true;
}

bool readMawBlaster(const YAML::Node &node, ClassMawBlaster &blaster, std::string &error)
{
    blaster.skill = canonicalSkillName(node["skill"].as<std::string>(""));
    blaster.shootsAs = canonicalSkillName(node["shoots_as"].as<std::string>(""));

    if (!readFloat(node, "master_delay_divisor", blaster.masterDelayDivisor, error))
    {
        return false;
    }

    if (blaster.skill.empty() || blaster.masterDelayDivisor < 1.0f)
    {
        error = "class_weapons.yml: maw_blaster needs a skill and a master_delay_divisor of at least 1";
        return false;
    }

    return true;
}

bool readMawSkillSpeed(const YAML::Node &node, ClassMawSkillSpeed &speed, std::string &error)
{
    speed.skill = canonicalSkillName(node["skill"].as<std::string>(""));
    const YAML::Node row = node["per_point"];

    if (speed.skill.empty() || !row || !row.IsSequence() || row.size() != speed.perPoint.size())
    {
        error = "class_weapons.yml: maw_skill_speed needs a skill and five per_point numbers (None to Grandmaster)";
        return false;
    }

    for (size_t index = 0; index < speed.perPoint.size(); ++index)
    {
        speed.perPoint[index] = row[index].as<double>();
    }

    return true;
}

bool readRule(const YAML::Node &node, ClassWeaponRule &rule, std::string &error)
{
    if (!node.IsMap() || !node["class_kinds"] || !node["class_kinds"].IsSequence())
    {
        error = "class_weapons.yml: a class entry needs its class_kinds";
        return false;
    }

    for (const YAML::Node &kind : node["class_kinds"])
    {
        rule.classKinds.push_back(kind.as<uint32_t>());
    }

    rule.eitherHandTwoHanders = readSkills(node["either_hand_two_handers"]);
    rule.offHandWeapons = readSkills(node["off_hand_weapons"]);
    rule.shield = node["shield"].as<bool>(true);
    rule.meleeWeapons = node["melee_weapons"].as<bool>(true);
    rule.wands = node["wands"].as<bool>(true);
    rule.oneRangedWeapon = node["one_ranged_weapon"].as<bool>(false);
    rule.preferBow = node["prefer_bow"].as<bool>(false);
    rule.damageTakenPercent = node["damage_taken_percent"].as<float>(0.0f);

    if (rule.damageTakenPercent <= -100.0f)
    {
        error = "class_weapons.yml: damage_taken_percent must be above -100";
        return false;
    }

    if (const YAML::Node pair = node["two_hander_pair"])
    {
        if (!readFloat(pair, "share", rule.pairShare, error)
            || !readFloat(pair, "recovery_percent", rule.pairRecoveryPercent, error))
        {
            return false;
        }
    }

    if (const YAML::Node push = node["knockback"])
    {
        ClassKnockback knockback;
        knockback.weapons = readSkills(push["weapons"]);

        if (!readFloat(push, "push", knockback.push, error)
            || !readFloat(push, "keep_margin", knockback.keepMargin, error)
            || !readFloat(push, "boss_share", knockback.bossShare, error))
        {
            return false;
        }

        if (const YAML::Node interrupt = push["critical_interrupt"])
        {
            if (!readFloat(interrupt, "standard_cooldown_seconds", knockback.interruptStandardCooldownSeconds, error)
                || !readFloat(interrupt, "maw_seconds", knockback.interruptMawSeconds, error))
            {
                return false;
            }
        }

        if (knockback.weapons.empty() || knockback.push <= 0.0f)
        {
            error = "class_weapons.yml: a knockback needs its weapons and a push above 0";
            return false;
        }

        rule.knockback = std::move(knockback);
    }

    if (const YAML::Node passives = node["shot_passives"])
    {
        ClassShotPassives shotPassives;

        if (!readShotPassives(passives, shotPassives, error))
        {
            return false;
        }

        rule.shotPassives = std::move(shotPassives);
    }

    if (const YAML::Node blaster = node["maw_blaster"])
    {
        ClassMawBlaster mawBlaster;

        if (!readMawBlaster(blaster, mawBlaster, error))
        {
            return false;
        }

        rule.mawBlaster = std::move(mawBlaster);
    }

    if (const YAML::Node speedNode = node["maw_skill_speed"])
    {
        ClassMawSkillSpeed speed;

        if (!readMawSkillSpeed(speedNode, speed, error))
        {
            return false;
        }

        rule.mawSkillSpeed = std::move(speed);
    }

    if (const YAML::Node pairNode = node["standard_pair"])
    {
        ClassStandardPair pair;
        pair.weapons = readSkills(pairNode["weapons"]);

        if (!readFloat(pairNode, "share", pair.share, error))
        {
            return false;
        }

        if (pair.weapons.empty() || pair.share <= 0.0f || pair.share > 1.0f)
        {
            error = "class_weapons.yml: standard_pair needs its weapons and a share above 0 and at most 1";
            return false;
        }

        rule.standardPair = std::move(pair);
    }

    if (const YAML::Node blasterNode = node["standard_blaster"])
    {
        ClassStandardBlaster blaster;
        blaster.shootsAs = canonicalSkillName(blasterNode["shoots_as"].as<std::string>(""));

        if (blaster.shootsAs.empty())
        {
            error = "class_weapons.yml: standard_blaster needs the weapon skill it shoots as (shoots_as)";
            return false;
        }

        rule.standardBlaster = std::move(blaster);
    }

    if (const YAML::Node starters = node["starter_weapons"])
    {
        if (!starters.IsMap())
        {
            error = "class_weapons.yml: starter_weapons maps a skill to an item id";
            return false;
        }

        for (const auto &entry : starters)
        {
            const std::string skill = canonicalSkillName(entry.first.as<std::string>(""));
            const uint32_t itemId = entry.second.as<uint32_t>(0);

            if (skill.empty() || itemId == 0)
            {
                error = "class_weapons.yml: starter_weapons maps a skill to an item id";
                return false;
            }

            rule.starterWeapons.emplace_back(skill, itemId);
        }
    }

    if (rule.pairShare <= 0.0f || rule.pairShare > 1.0f)
    {
        error = "class_weapons.yml: two_hander_pair share must be above 0 and at most 1";
        return false;
    }

    return true;
}

bool contains(const std::vector<std::string> &skills, const ItemDefinition &item)
{
    return std::find(skills.begin(), skills.end(), canonicalSkillName(item.skillGroup)) != skills.end();
}

bool oneHanded(const ItemDefinition &item)
{
    return item.equipStat == "Weapon" || item.equipStat == "WeaponW";
}

bool blaster(const ItemDefinition &item)
{
    return canonicalSkillName(item.skillGroup) == "Blaster";
}

// A two-hander the class holds in one hand while the other holds a melee weapon too.
bool pairedTwoHander(const ClassWeaponRule &rule, const ItemDefinition &hand, const ItemDefinition *pOtherHand)
{
    return hand.equipStat == "Weapon2" && contains(rule.eitherHandTwoHanders, hand) && pOtherHand != nullptr
        && ClassWeapons::meleeWeapon(*pOtherHand);
}

std::string localizedClassName(const Character &character)
{
    return Engine::localize(displayClassName(character.className), "class");
}
}

std::optional<ClassWeaponTable> ClassWeaponTable::parse(const std::string &yamlText, std::string &error)
{
    ClassWeaponTable table;

    try
    {
        const YAML::Node root = YAML::Load(yamlText);
        const YAML::Node classes = root ? root["classes"] : YAML::Node();

        if (!classes || !classes.IsSequence())
        {
            error = "class_weapons.yml: no 'classes' list";
            return std::nullopt;
        }

        for (const YAML::Node &node : classes)
        {
            ClassWeaponRule rule;

            if (!readRule(node, rule, error))
            {
                return std::nullopt;
            }

            table.m_rules.push_back(std::move(rule));
        }
    }
    catch (const std::exception &exception)
    {
        error = std::string("class_weapons.yml: ") + exception.what();
        return std::nullopt;
    }

    return table;
}

void ClassWeaponTable::append(const ClassWeaponTable &other)
{
    for (const ClassWeaponRule &rule : other.m_rules)
    {
        for (ClassWeaponRule &existing : m_rules)
        {
            std::erase_if(existing.classKinds, [&rule](uint32_t kind)
                { return std::find(rule.classKinds.begin(), rule.classKinds.end(), kind) != rule.classKinds.end(); });
        }

        m_rules.push_back(rule);
    }
}

const std::vector<ClassWeaponRule> &ClassWeaponTable::rules() const
{
    return m_rules;
}

const ClassWeaponRule *ClassWeaponTable::forClassKind(uint32_t classKind) const
{
    for (const ClassWeaponRule &rule : m_rules)
    {
        if (std::find(rule.classKinds.begin(), rule.classKinds.end(), classKind) != rule.classKinds.end())
        {
            return &rule;
        }
    }

    return nullptr;
}

const ClassWeaponTable &classWeaponTable()
{
    static const ClassWeaponTable Empty;
    return g_pClassWeaponTable != nullptr ? *g_pClassWeaponTable : Empty;
}

void bindClassWeaponTable(const ClassWeaponTable *pTable)
{
    g_pClassWeaponTable = pTable;
}

const ClassWeaponRule *classWeaponRuleOf(const Character &character)
{
    if (g_pClassWeaponTable == nullptr || character.className.empty())
    {
        return nullptr;
    }

    const ClassRecord *pClass = registeredClass(character.className);
    return pClass != nullptr ? g_pClassWeaponTable->forClassKind(pClass->kind) : nullptr;
}

namespace ClassWeapons
{
bool meleeWeapon(const ItemDefinition &item)
{
    return (item.equipStat == "Weapon" || item.equipStat == "WeaponW" || item.equipStat == "Weapon2"
               || item.equipStat == "Weapon1or2")
        && !blaster(item);
}

void applyWield(const Character &character, const ItemDefinition &item, ItemWield &wield)
{
    const ClassWeaponRule *pRule = classWeaponRuleOf(character);

    if (pRule == nullptr)
    {
        return;
    }

    if (item.equipStat == "Weapon2" && contains(pRule->eitherHandTwoHanders, item))
    {
        wield.twoHanded = false;
        wield.offHand = true;
    }
    else if (oneHanded(item) && contains(pRule->offHandWeapons, item))
    {
        wield.offHand = true;
    }
}

std::optional<std::string> equipRefusal(const Character &character, const ItemDefinition &item)
{
    const ClassWeaponRule *pRule = classWeaponRuleOf(character);

    if (pRule == nullptr)
    {
        return std::nullopt;
    }

    if (!pRule->shield && item.equipStat == "Shield")
    {
        return Engine::tr("The {class} cannot use a shield", {{"class", localizedClassName(character)}});
    }

    if (!pRule->wands && item.equipStat == "WeaponW")
    {
        return Engine::tr("The {class} cannot use wands", {{"class", localizedClassName(character)}});
    }

    // A quest weapon for all classes (Xeen Slayer Sword) also bypasses the class's melee ban.
    if (!pRule->meleeWeapons && meleeWeapon(item) && !item.hasContentFlag("EquipWithoutSkill"))
    {
        return Engine::tr("The {class} fights with a bow or a blaster only", {{"class", localizedClassName(character)}});
    }

    return std::nullopt;
}

std::optional<EquipmentSlot> excludedSlot(
    const Character &character, const ItemDefinition &item, const ItemTable *pItemTable)
{
    const ClassWeaponRule *pRule = classWeaponRuleOf(character);

    if (pRule == nullptr || !pRule->oneRangedWeapon || pItemTable == nullptr)
    {
        return std::nullopt;
    }

    if (blaster(item) && character.equipment.bow != 0)
    {
        return EquipmentSlot::Bow;
    }

    if (item.equipStat == "Missile")
    {
        for (const EquipmentSlot slot : {EquipmentSlot::MainHand, EquipmentSlot::OffHand})
        {
            const uint32_t itemId =
                slot == EquipmentSlot::MainHand ? character.equipment.mainHand : character.equipment.offHand;
            const ItemDefinition *pHeld = itemId != 0 ? pItemTable->get(itemId) : nullptr;

            if (pHeld != nullptr && blaster(*pHeld))
            {
                return slot;
            }
        }
    }

    return std::nullopt;
}

float handShare(const Character &character, const ItemDefinition &hand, const ItemDefinition *pOtherHand)
{
    const ClassWeaponRule *pRule = classWeaponRuleOf(character);
    return pRule != nullptr && pairedTwoHander(*pRule, hand, pOtherHand) ? pRule->pairShare : 1.0f;
}

float standardHandShare(const Character &character, const ItemDefinition &hand, const ItemDefinition *pOtherHand)
{
    const ClassWeaponRule *pRule = classWeaponRuleOf(character);
    const bool pair = pRule != nullptr && pRule->standardPair && pOtherHand != nullptr && oneHanded(hand)
        && oneHanded(*pOtherHand) && contains(pRule->standardPair->weapons, hand)
        && contains(pRule->standardPair->weapons, *pOtherHand);
    return handShare(character, hand, pOtherHand) * (pair ? pRule->standardPair->share : 1.0f);
}

float pairRecoveryScale(const Character &character, const ItemDefinition *pMainHand, const ItemDefinition *pOffHand)
{
    const ClassWeaponRule *pRule = classWeaponRuleOf(character);

    if (pRule == nullptr || pMainHand == nullptr || pOffHand == nullptr || pRule->pairRecoveryPercent == 0.0f)
    {
        return 1.0f;
    }

    const bool pair = pairedTwoHander(*pRule, *pMainHand, pOffHand) || pairedTwoHander(*pRule, *pOffHand, pMainHand);
    return pair ? 1.0f + pRule->pairRecoveryPercent / 100.0f : 1.0f;
}

bool prefersBow(const Character &character, const ItemTable *pItemTable)
{
    const ClassWeaponRule *pRule = classWeaponRuleOf(character);
    if (pRule == nullptr || !pRule->preferBow)
    {
        return false;
    }

    const ItemDefinition *pMain = pItemTable != nullptr && !character.equipmentRuntime.mainHand.broken
        ? pItemTable->get(character.equipment.mainHand) : nullptr;
    return pMain == nullptr || !pMain->hasContentFlag("EquipWithoutSkill");
}

bool classBlasterInHand(const Character &character, const ItemTable *pItemTable)
{
    const ClassWeaponRule *pRule = classWeaponRuleOf(character);

    if (pRule == nullptr || !pRule->oneRangedWeapon || pItemTable == nullptr || character.equipment.mainHand == 0
        || character.equipmentRuntime.mainHand.broken)
    {
        return false;
    }

    const ItemDefinition *pMain = pItemTable->get(character.equipment.mainHand);
    return pMain != nullptr && blaster(*pMain);
}

bool shootsAsBow(const Character &character, CharacterAttackMode mode, const ItemTable *pItemTable)
{
    return mode == CharacterAttackMode::Bow
        || (mode == CharacterAttackMode::Blaster && classBlasterInHand(character, pItemTable));
}

std::string classBlasterTooltip(const Character &character)
{
    const ClassWeaponRule *pRule = classWeaponRuleOf(character);

    if (pRule == nullptr || !pRule->oneRangedWeapon)
    {
        return {};
    }

    return Engine::tr("A blaster counts as a bow for the {class}.", {{"class", localizedClassName(character)}});
}

float damageTakenScale(const Character &character)
{
    const ClassWeaponRule *pRule = classWeaponRuleOf(character);
    return pRule != nullptr ? 1.0f + pRule->damageTakenPercent / 100.0f : 1.0f;
}

const ClassKnockback *knockback(const Character &character, const ItemTable *pItemTable)
{
    const ClassWeaponRule *pRule = classWeaponRuleOf(character);

    if (pRule == nullptr || !pRule->knockback || pItemTable == nullptr)
    {
        return nullptr;
    }

    for (const uint32_t itemId : {character.equipment.mainHand, character.equipment.offHand})
    {
        const ItemDefinition *pItem = itemId != 0 ? pItemTable->get(itemId) : nullptr;

        if (pItem != nullptr && contains(pRule->knockback->weapons, *pItem))
        {
            return &*pRule->knockback;
        }
    }

    return nullptr;
}

const ClassShotPassives *shotPassives(const Character &character)
{
    const ClassWeaponRule *pRule = classWeaponRuleOf(character);
    return pRule != nullptr && pRule->shotPassives ? &*pRule->shotPassives : nullptr;
}

void applyShotPassives(const Character &character, CharacterAttackResult &attack, std::mt19937 &rng)
{
    const ClassShotPassives *pPassives = shotPassives(character);

    if (pPassives == nullptr || !attack.canAttack
        || (attack.mode != CharacterAttackMode::Bow && attack.mode != CharacterAttackMode::Blaster))
    {
        return;
    }

    const auto precise = [pPassives](int damage)
    {
        return int(std::lround(double(damage) * (1.0 + pPassives->precisionPercent / 100.0)));
    };
    attack.damage = precise(attack.damage);
    attack.minimumDamage = precise(attack.minimumDamage);
    attack.maximumDamage = precise(attack.maximumDamage);

    if (pPassives->infusionPercent > 0.0f && !pPassives->infusionElements.empty() && attack.damage > 0)
    {
        const size_t pick = std::uniform_int_distribution<size_t>(0, pPassives->infusionElements.size() - 1)(rng);
        attack.infusionType = pPassives->infusionElements[pick];
        attack.infusionDamage = int(std::lround(double(attack.damage) * pPassives->infusionPercent / 100.0));
    }
}

std::string shotPassivesTooltip(const Character &character)
{
    const ClassShotPassives *pPassives = shotPassives(character);

    if (pPassives == nullptr)
    {
        return {};
    }

    return Engine::tr("Precision: arrows and blaster shots deal {precision}% more damage. "
                      "Elemental infusion: each adds {infusion}% of its damage as fire, air, water or earth, "
                      "resisted by that element.",
        {{"precision", int(std::lround(pPassives->precisionPercent))},
            {"infusion", int(std::lround(pPassives->infusionPercent))}});
}

std::string infusionElementName(CombatDamageType type)
{
    switch (type)
    {
        case CombatDamageType::Fire:
            return Engine::trc("damage type", "fire");
        case CombatDamageType::Air:
            return Engine::trc("damage type", "air");
        case CombatDamageType::Water:
            return Engine::trc("damage type", "water");
        case CombatDamageType::Earth:
            return Engine::trc("damage type", "earth");
        case CombatDamageType::Body:
            return Engine::trc("damage type", "body");
        case CombatDamageType::Light:
            return Engine::trc("damage type", "light");
        case CombatDamageType::Dark:
            return Engine::trc("damage type", "dark");
        default:
            return {};
    }
}

const ClassMawBlaster *mawBlaster(const Character &character)
{
    const ClassWeaponRule *pRule = classWeaponRuleOf(character);
    return pRule != nullptr && pRule->mawBlaster ? &*pRule->mawBlaster : nullptr;
}

const ClassStandardBlaster *standardBlaster(const Character &character)
{
    const ClassWeaponRule *pRule = classWeaponRuleOf(character);
    return pRule != nullptr && pRule->standardBlaster ? &*pRule->standardBlaster : nullptr;
}

const ClassMawSkillSpeed *mawSkillSpeed(const Character &character, const std::string &skill)
{
    const ClassWeaponRule *pRule = classWeaponRuleOf(character);
    return pRule != nullptr && pRule->mawSkillSpeed && pRule->mawSkillSpeed->skill == skill ? &*pRule->mawSkillSpeed
                                                                                            : nullptr;
}

std::optional<uint32_t> starterWeapon(const Character &character, const std::string &skill)
{
    const ClassWeaponRule *pRule = classWeaponRuleOf(character);

    if (pRule == nullptr)
    {
        return std::nullopt;
    }

    const std::string canonicalSkill = canonicalSkillName(skill);

    for (const auto &[starterSkill, itemId] : pRule->starterWeapons)
    {
        if (starterSkill == canonicalSkill)
        {
            return itemId;
        }
    }

    return std::nullopt;
}

float pushDistance(const ClassKnockback &knockback, float keepDistance, float monsterCentreDistance, bool boss)
{
    const float push = boss ? knockback.push * knockback.bossShare : knockback.push;
    return std::clamp(keepDistance - knockback.keepMargin - monsterCentreDistance, 0.0f, std::max(0.0f, push));
}
}
}
