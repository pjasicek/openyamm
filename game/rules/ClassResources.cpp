#include "game/rules/ClassResources.h"

#include "engine/Localization.h"
#include "game/gameplay/GameMechanics.h"
#include "game/party/Party.h"
#include "game/party/SkillData.h"
#include "game/rules/ClassAbilities.h"
#include "game/rules/SoloTalents.h"
#include "game/tables/ItemTable.h"

#include <yaml-cpp/yaml.h>

#include <algorithm>
#include <cmath>
#include <exception>

namespace OpenYAMM::Game
{
namespace
{
const ClassResourceTable *g_pClassResourceTable = nullptr;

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
        error = std::string("class_resources.yml: '") + pKey + "' is not a number";
        return false;
    }
}

// "#rrggbb" or "rrggbb".
std::optional<uint32_t> readColor(const std::string &text)
{
    const std::string digits = !text.empty() && text.front() == '#' ? text.substr(1) : text;

    if (digits.size() != 6 || digits.find_first_not_of("0123456789abcdefABCDEF") != std::string::npos)
    {
        return std::nullopt;
    }

    return uint32_t(std::stoul(digits, nullptr, 16));
}

bool readResource(const YAML::Node &node, ClassResourceDefinition &resource, std::string &error)
{
    if (!node.IsMap() || !node["id"] || !node["name"])
    {
        error = "class_resources.yml: a resource needs an id and a name";
        return false;
    }

    resource.id = node["id"].as<std::string>();
    resource.name = node["name"].as<std::string>();
    resource.description = node["description"].as<std::string>("");

    if (const YAML::Node kinds = node["class_kinds"]; kinds && kinds.IsSequence())
    {
        for (const YAML::Node &kind : kinds)
        {
            resource.classKinds.push_back(kind.as<uint32_t>());
        }
    }

    const YAML::Node colors = node["colors"];

    if (!colors || !colors.IsSequence() || colors.size() != resource.colors.size())
    {
        error = "class_resources.yml: '" + resource.id + "' needs three colors, light to dark";
        return false;
    }

    for (size_t index = 0; index < resource.colors.size(); ++index)
    {
        const std::optional<uint32_t> color = readColor(colors[index].as<std::string>());

        if (!color)
        {
            error = "class_resources.yml: '" + resource.id + "' has a color that is not #rrggbb";
            return false;
        }

        resource.colors[index] = *color;
    }

    if (!readFloat(node, "maximum", resource.maximum, error)
        || !readFloat(node, "damage_cap_percent", resource.damageCapPercent, error))
    {
        return false;
    }

    if (const YAML::Node enrage = node["enrage"])
    {
        if (!readFloat(enrage, "max_percent", resource.enrageMaxPercent, error)
            || !readFloat(enrage, "half_at", resource.enrageHalfAt, error)
            || !readFloat(enrage, "seconds", resource.enrageSeconds, error))
        {
            return false;
        }

        resource.enrageStacks = enrage["stacks"].as<bool>(false);

        if (resource.enrageMaxPercent <= 0.0f || resource.enrageHalfAt <= 0.0f || resource.enrageSeconds <= 0.0f)
        {
            error = "class_resources.yml: '" + resource.id + "' enrage needs max_percent, half_at and seconds above 0";
            return false;
        }
    }

    if (const YAML::Node gain = node["gain"])
    {
        if (!readFloat(gain, "per_recovery_second", resource.perRecoverySecond, error)
            || !readFloat(gain, "off_hand_share", resource.offHandShare, error)
            || !readFloat(gain, "per_hit_taken", resource.perHitTaken, error)
            || !readFloat(gain, "per_health_percent_taken", resource.perHealthPercentTaken, error)
            || !readFloat(gain, "hit_taken_cap", resource.hitTakenCap, error)
            || !readFloat(gain, "per_kill", resource.perKill, error)
            || !readFloat(gain, "kill_multiplier", resource.killMultiplier, error)
            || !readFloat(gain, "limit_per_second", resource.limitPerSecond, error))
        {
            return false;
        }

        resource.perHand = gain["per_hand"].as<bool>(false);
        resource.blowNeedsDamage = gain["blow_needs_damage"].as<bool>(false);

        if (const YAML::Node weapons = gain["blow_weapons"]; weapons && weapons.IsSequence())
        {
            for (const YAML::Node &weapon : weapons)
            {
                resource.blowWeapons.push_back(canonicalSkillName(weapon.as<std::string>()));
            }
        }

        if (const YAML::Node lowHealth = gain["low_health"])
        {
            if (!readFloat(lowHealth, "below", resource.lowHealthShare, error)
                || !readFloat(lowHealth, "multiplier", resource.lowHealthMultiplier, error))
            {
                return false;
            }
        }
    }

    if (const YAML::Node drain = node["drain"])
    {
        if (!readFloat(drain, "per_second", resource.drainPerSecond, error)
            || !readFloat(drain, "after_seconds", resource.drainDelaySeconds, error))
        {
            return false;
        }
    }

    resource.armsRage = node["arms_rage"].as<bool>(false);

    if (resource.maximum <= 0.0f || resource.classKinds.empty())
    {
        error = "class_resources.yml: '" + resource.id + "' needs a maximum above 0 and a class kind";
        return false;
    }

    return true;
}

// The bar's points gained, with the low-health multiplier; any gain is a fight, so the drain waits again.
void gain(Character &character, const ClassResourceDefinition &resource, float points)
{
    // Any gain is a fight: the drain waits again, also when the second's limit leaves no room.
    character.classResourceIdleSeconds = 0.0f;

    // While Frenzy rages the bar is its timer (ClassAbilities.h): nothing fills it.
    if (points <= 0.0f || ClassAbilities::frenzyRunning(character))
    {
        return;
    }

    const int fullHealth = std::max(1, Party::effectiveMaximumHealth(character));

    if (resource.lowHealthShare > 0.0f && float(character.health) < resource.lowHealthShare * float(fullHealth))
    {
        points *= resource.lowHealthMultiplier;
    }

    if (resource.limitPerSecond > 0.0f)
    {
        points = std::min(points, std::max(0.0f, resource.limitPerSecond - character.classResourceSecondGained));
        character.classResourceSecondGained += points;
    }

    character.classResource = std::clamp(character.classResource + points, 0.0f, resource.maximum);
}

// The bar of a character whose class gains and drain apply now: none on the Arms path, whose rules fill it.
const ClassResourceDefinition *ownRules(const Character &character)
{
    const ClassResourceDefinition *pResource = classResourceOf(character);
    return pResource != nullptr && !(pResource->armsRage && hasRageBar(soloTalentTable(), character)) ? pResource
                                                                                                       : nullptr;
}

bool countsWeapon(const ClassResourceDefinition &resource, const ItemDefinition &item)
{
    if (resource.blowWeapons.empty())
    {
        return item.skillGroup != "Shield";
    }

    return std::find(resource.blowWeapons.begin(), resource.blowWeapons.end(), canonicalSkillName(item.skillGroup))
        != resource.blowWeapons.end();
}
}

std::optional<ClassResourceTable> ClassResourceTable::parse(const std::string &yamlText, std::string &error)
{
    ClassResourceTable table;

    try
    {
        const YAML::Node root = YAML::Load(yamlText);
        const YAML::Node resources = root ? root["resources"] : YAML::Node();

        if (!resources || !resources.IsSequence())
        {
            error = "class_resources.yml: no 'resources' list";
            return std::nullopt;
        }

        for (const YAML::Node &node : resources)
        {
            ClassResourceDefinition resource;

            if (!readResource(node, resource, error))
            {
                return std::nullopt;
            }

            table.m_resources.push_back(std::move(resource));
        }
    }
    catch (const std::exception &exception)
    {
        error = std::string("class_resources.yml: ") + exception.what();
        return std::nullopt;
    }

    return table;
}

void ClassResourceTable::append(const ClassResourceTable &other)
{
    for (const ClassResourceDefinition &resource : other.m_resources)
    {
        for (ClassResourceDefinition &existing : m_resources)
        {
            std::erase_if(existing.classKinds, [&resource](uint32_t kind)
                { return std::find(resource.classKinds.begin(), resource.classKinds.end(), kind)
                      != resource.classKinds.end(); });
        }

        m_resources.push_back(resource);
    }
}

const std::vector<ClassResourceDefinition> &ClassResourceTable::resources() const
{
    return m_resources;
}

const ClassResourceDefinition *ClassResourceTable::forClassKind(uint32_t classKind) const
{
    for (const ClassResourceDefinition &resource : m_resources)
    {
        if (std::find(resource.classKinds.begin(), resource.classKinds.end(), classKind) != resource.classKinds.end())
        {
            return &resource;
        }
    }

    return nullptr;
}

const ClassResourceDefinition *ClassResourceTable::find(const std::string &id) const
{
    for (const ClassResourceDefinition &resource : m_resources)
    {
        if (resource.id == id)
        {
            return &resource;
        }
    }

    return nullptr;
}

const ClassResourceTable &classResourceTable()
{
    static const ClassResourceTable Empty;
    return g_pClassResourceTable != nullptr ? *g_pClassResourceTable : Empty;
}

void bindClassResourceTable(const ClassResourceTable *pTable)
{
    g_pClassResourceTable = pTable;
}

const ClassResourceDefinition *classResourceOfClass(const std::string &className)
{
    if (g_pClassResourceTable == nullptr || className.empty())
    {
        return nullptr;
    }

    const ClassRecord *pClass = registeredClass(className);
    return pClass != nullptr ? g_pClassResourceTable->forClassKind(pClass->kind) : nullptr;
}

const ClassResourceDefinition *classResourceOf(const Character &character)
{
    return classResourceOfClass(character.className);
}

namespace ClassResources
{
float amount(const Character &character)
{
    return classResourceOf(character) != nullptr ? character.classResource : 0.0f;
}

float share(const Character &character)
{
    const ClassResourceDefinition *pResource = classResourceOf(character);
    return pResource != nullptr ? std::clamp(character.classResource / pResource->maximum, 0.0f, 1.0f) : 0.0f;
}

bool full(const Character &character)
{
    const ClassResourceDefinition *pResource = classResourceOf(character);
    return pResource != nullptr && character.classResource >= pResource->maximum;
}

void set(Character &character, float value)
{
    if (const ClassResourceDefinition *pResource = classResourceOf(character))
    {
        character.classResource = std::clamp(value, 0.0f, pResource->maximum);
    }
}

void blowLanded(Character &character, const ItemTable *pItemTable, float recoverySeconds, bool killed, bool extraBlow,
    bool dealtDamage)
{
    if (killed)
    {
        ClassAbilities::killed(character);
    }

    const ClassResourceDefinition *pResource = ownRules(character);

    if (pResource == nullptr)
    {
        return;
    }

    // Any blow that landed holds the drain off, one that fills nothing (a Jarl's axe) too: the fight goes on.
    character.classResourceIdleSeconds = 0.0f;

    if (!extraBlow && (dealtDamage || !pResource->blowNeedsDamage))
    {
        float hands = 1.0f;

        if (pItemTable != nullptr && (pResource->perHand || !pResource->blowWeapons.empty()))
        {
            const auto counts = [&](uint32_t itemId)
            {
                const ItemDefinition *pItem = itemId != 0 ? pItemTable->get(itemId) : nullptr;
                return pItem != nullptr && countsWeapon(*pResource, *pItem);
            };
            const bool mainHand = counts(character.equipment.mainHand);
            const bool offHand = counts(character.equipment.offHand);

            if (!pResource->perHand)
            {
                hands = mainHand || offHand ? 1.0f : 0.0f;
            }
            else
            {
                // The off hand gives offHandShare of the main hand's (WoW's rule); a lone off-hand weapon is the main.
                hands = mainHand && offHand ? 1.0f + pResource->offHandShare : mainHand || offHand ? 1.0f : 0.0f;
            }

            // Bare hands are one blow where any blow counts.
            hands = pResource->blowWeapons.empty() ? std::max(hands, 1.0f) : hands;
        }

        const float killScale = killed ? pResource->killMultiplier : 1.0f;
        gain(character, *pResource, pResource->perRecoverySecond * std::max(0.0f, recoverySeconds) * hands * killScale);
    }

    if (killed)
    {
        gain(character, *pResource, pResource->perKill);
    }
}

void killed(Character &character)
{
    ClassAbilities::killed(character);

    if (const ClassResourceDefinition *pResource = ownRules(character))
    {
        gain(character, *pResource, pResource->perKill);
    }
}

void hitTaken(Character &character, int damage)
{
    const ClassResourceDefinition *pResource = ownRules(character);

    if (pResource == nullptr)
    {
        return;
    }

    const float fullHealth = float(std::max(1, Party::effectiveMaximumHealth(character)));
    float points = pResource->perHitTaken
        + pResource->perHealthPercentTaken * 100.0f * float(std::max(0, damage)) / fullHealth;

    if (pResource->hitTakenCap > 0.0f)
    {
        points = std::min(points, pResource->hitTakenCap);
    }

    gain(character, *pResource, points);
}

bool filledByArmsPath(const Character &character)
{
    return classResourceOf(character) != nullptr && ownRules(character) == nullptr;
}

void advanceGainLimit(Character &character, float seconds)
{
    character.classResourceSecondLeft -= seconds;

    if (character.classResourceSecondLeft <= 0.0f)
    {
        character.classResourceSecondLeft = 1.0f;
        character.classResourceSecondGained = 0.0f;
    }
}

void update(Character &character, float seconds)
{
    const ClassResourceDefinition *pResource = ownRules(character);

    // Frenzy's timer drains the bar itself (ClassAbilities::advance).
    if (pResource == nullptr || seconds <= 0.0f || ClassAbilities::frenzyRunning(character))
    {
        return;
    }

    const float idleBefore = character.classResourceIdleSeconds;
    character.classResourceIdleSeconds += seconds;

    // Only the part of the step past the hold drains.
    const float drainSeconds =
        std::max(0.0f, character.classResourceIdleSeconds - std::max(pResource->drainDelaySeconds, idleBefore));

    if (drainSeconds > 0.0f && character.classResource > 0.0f)
    {
        character.classResource = std::max(0.0f, character.classResource - pResource->drainPerSecond * drainSeconds);
    }
}

float enragePercentFor(const ClassResourceDefinition &resource, float spent)
{
    if (resource.enrageMaxPercent <= 0.0f || spent <= 0.0f)
    {
        return 0.0f;
    }

    return resource.enrageMaxPercent * spent / (spent + resource.enrageHalfAt);
}

void enrage(Character &character, float spent)
{
    const ClassResourceDefinition *pResource = classResourceOf(character);

    if (pResource == nullptr || pResource->enrageMaxPercent <= 0.0f || spent <= 0.0f)
    {
        return;
    }

    ClassAbilityState &state = character.classAbilities;
    const float held = state.enrageSeconds > 0.0f ? state.enragePercent : 0.0f;
    const float added = enragePercentFor(*pResource, spent);
    state.enragePercent = pResource->enrageStacks ? std::min(pResource->enrageMaxPercent, held + added)
                                                  : std::max(held, added);
    state.enrageSeconds = pResource->enrageSeconds;
}

double blowDamageScale(const Character &character)
{
    const ClassResourceDefinition *pResource = classResourceOf(character);

    if (pResource == nullptr)
    {
        return 1.0;
    }

    // Enrage and Frenzy's own, together within the class's cap.
    const ClassAbilityState &state = character.classAbilities;
    const double enraged = state.enrageSeconds > 0.0f ? double(state.enragePercent) : 0.0;
    const double bonus = enraged + double(ClassAbilities::frenzyDamagePercent(character));
    const double cap = pResource->damageCapPercent > 0.0f ? double(pResource->damageCapPercent) : bonus;
    return 1.0 + std::min(bonus, cap) / 100.0;
}

float recoveryScale(const Character &character)
{
    // Frenzy's attack speed; holding the bar gives none (Enrage replaced it, 2026-12-12).
    return classResourceOf(character) != nullptr ? ClassAbilities::frenzyRecoveryScale(character) : 1.0f;
}

void applyBuiltInBonuses(const Character &character, CharacterAttackResult &attack)
{
    // attack.damage is the blow's roll: Standard's dice and Might, MAW's two-roll average times its speed, crit and
    // Weak factors, all multipliers, so scaling it here is scaling the roll before the crit. The enchantments, auras,
    // artifact and legendary damage sit apart (rulesElementalDamage, rulesLateDamage, the weapon's own elements added
    // where the blow lands) and keep their size (CLASSES.md: the class's bonuses never reach them).
    const double damageScale = attack.mode == CharacterAttackMode::Melee ? blowDamageScale(character) : 1.0;

    if (damageScale != 1.0 && attack.damage > 0)
    {
        const auto scaled = [damageScale](int value)
        {
            return std::max(1, int(std::lround(value * damageScale)));
        };
        attack.damage = scaled(attack.damage);
        attack.minimumDamage = scaled(attack.minimumDamage);
        attack.maximumDamage = scaled(attack.maximumDamage);
    }

    attack.recoverySeconds *= recoveryScale(character);
}

std::string tooltip(const Character &character)
{
    const ClassResourceDefinition *pResource = classResourceOf(character);

    if (pResource == nullptr)
    {
        return {};
    }

    std::string text = Engine::localize(pResource->description);
    const auto line = [&text](const std::string &next)
    {
        text += (text.empty() ? "" : "\n") + next;
    };
    line(Engine::tr("{amount} of {maximum}",
        {{"amount", int(character.classResource)}, {"maximum", int(std::lround(pResource->maximum))}}));

    if (pResource->enrageMaxPercent > 0.0f)
    {
        line(Engine::tr("Blow damage now +{percent}%",
            {{"percent", int(std::lround((blowDamageScale(character) - 1.0) * 100.0))}}));
    }

    return text;
}
}
}
