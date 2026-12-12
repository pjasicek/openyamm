#include "game/rules/ClassTraits.h"

#include "engine/Localization.h"
#include "game/gameplay/GameMechanics.h"
#include "game/party/SkillData.h"
#include "game/rules/ClassResources.h"
#include "game/rules/ClassWeapons.h"

#include <algorithm>
#include <cmath>
#include <cstdio>

namespace OpenYAMM::Game
{
namespace
{
const ClassTraitTable *g_pClassTraitTable = nullptr;

// A number as a trait shows it: at most two decimals, none that add nothing ("60", "0.4", "1.5").
std::string number(float value)
{
    char buffer[32] = {};
    std::snprintf(buffer, sizeof(buffer), "%.2f", double(std::round(value * 100.0f) / 100.0f));
    std::string text = buffer;

    while (!text.empty() && text.back() == '0')
    {
        text.pop_back();
    }

    if (!text.empty() && text.back() == '.')
    {
        text.pop_back();
    }

    return text == "-0" ? "0" : text;
}

std::string percent(float share)
{
    return number(share * 100.0f);
}

// "fire, air, water or earth".
std::string elementList(const std::vector<CombatDamageType> &elements)
{
    std::vector<std::string> names;

    for (const CombatDamageType element : elements)
    {
        if (std::string name = ClassWeapons::infusionElementName(element); !name.empty())
        {
            names.push_back(std::move(name));
        }
    }

    if (names.size() < 2)
    {
        return names.empty() ? std::string() : names.front();
    }

    std::string list;

    for (size_t index = 0; index + 1 < names.size(); ++index)
    {
        list += (index == 0 ? "" : ", ") + names[index];
    }

    return Engine::tr("{list} or {last}", {{"list", list}, {"last", names.back()}});
}
}

void ClassTraitTable::setTraits(uint32_t classKind, std::vector<ClassTraitLine> traits)
{
    m_traits[classKind] = std::move(traits);
}

const std::vector<ClassTraitLine> &ClassTraitTable::forClassKind(uint32_t classKind) const
{
    static const std::vector<ClassTraitLine> None;
    const auto found = m_traits.find(classKind);
    return found != m_traits.end() ? found->second : None;
}

const ClassTraitTable &classTraitTable()
{
    static const ClassTraitTable Empty;
    return g_pClassTraitTable != nullptr ? *g_pClassTraitTable : Empty;
}

void bindClassTraitTable(const ClassTraitTable *pTable)
{
    g_pClassTraitTable = pTable;
}

namespace ClassTraits
{
std::vector<Engine::TextArgument> arguments(uint32_t classKind)
{
    std::vector<Engine::TextArgument> values;

    if (const ClassResourceDefinition *pBar = classResourceTable().forClassKind(classKind))
    {
        values.insert(values.end(), {
            {"bar", Engine::localize(pBar->name)},
            {"bar_maximum", number(pBar->maximum)},
            {"bar_per_kill", number(pBar->perKill)},
            {"bar_kill_multiplier", number(pBar->killMultiplier)},
            {"bar_per_hit_taken", number(pBar->perHitTaken)},
            {"bar_low_health_percent", percent(pBar->lowHealthShare)},
            {"bar_low_health_multiplier", number(pBar->lowHealthMultiplier)},
            {"bar_limit_per_second", number(pBar->limitPerSecond)},
            {"bar_drain_after", number(pBar->drainDelaySeconds)},
            {"bar_damage_cap", number(pBar->damageCapPercent)},
            {"bar_enrage_max", number(pBar->enrageMaxPercent)},
            {"bar_enrage_seconds", number(pBar->enrageSeconds)},
            {"bar_enrage_full", number(std::round(ClassResources::enragePercentFor(*pBar, pBar->maximum)))},
        });
    }

    if (const ClassWeaponRule *pRule = classWeaponTable().forClassKind(classKind))
    {
        values.insert(values.end(), {
            {"pair_share", percent(pRule->pairShare)},
            {"pair_recovery", number(pRule->pairRecoveryPercent)},
            {"damage_taken_percent", number(pRule->damageTakenPercent)},
        });

        if (pRule->knockback)
        {
            values.insert(values.end(), {
                {"knockback_boss_share", percent(pRule->knockback->bossShare)},
                {"interrupt_seconds", number(pRule->knockback->interruptStandardCooldownSeconds)},
            });
        }

        if (pRule->shotPassives)
        {
            values.insert(values.end(), {
                {"precision", number(pRule->shotPassives->precisionPercent)},
                {"infusion", number(pRule->shotPassives->infusionPercent)},
                {"infusion_elements", elementList(pRule->shotPassives->infusionElements)},
            });
        }

        if (pRule->standardPair)
        {
            values.push_back({"standard_pair_share", percent(pRule->standardPair->share)});
        }

        if (pRule->mawBlaster)
        {
            values.insert(values.end(), {
                {"blaster_skill", Engine::localize(displaySkillName(pRule->mawBlaster->skill))},
                {"blaster_divisor", number(pRule->mawBlaster->masterDelayDivisor)},
            });
        }
    }

    return values;
}

std::vector<std::string> unknownPlaceholders(uint32_t classKind, const std::string &trait)
{
    const std::vector<Engine::TextArgument> known = arguments(classKind);
    std::vector<std::string> unknown;
    size_t open = trait.find('{');

    while (open != std::string::npos)
    {
        const size_t close = trait.find('}', open + 1);

        if (close == std::string::npos)
        {
            break;
        }

        const std::string name = trait.substr(open + 1, close - open - 1);
        const bool filled = std::any_of(known.begin(), known.end(),
            [&name](const Engine::TextArgument &argument) { return argument.name == name; });

        if (!filled)
        {
            unknown.push_back(name);
        }

        open = trait.find('{', close + 1);
    }

    return unknown;
}

std::vector<ClassTraitLine> lines(const std::string &className)
{
    const ClassRecord *pClass = className.empty() ? nullptr : registeredClass(className);

    if (pClass == nullptr)
    {
        return {};
    }

    const std::vector<ClassTraitLine> &traits = classTraitTable().forClassKind(pClass->kind);

    if (traits.empty())
    {
        return {};
    }

    const std::vector<Engine::TextArgument> values = arguments(pClass->kind);
    std::vector<ClassTraitLine> shown;

    for (const ClassTraitLine &trait : traits)
    {
        shown.push_back({trait.kind, Engine::formatText(Engine::localize(trait.text), values)});
    }

    return shown;
}
}
}
