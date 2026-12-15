#include "game/rules/GameRules.h"

#include "game/party/Party.h"
#include "game/rules/MonsterInspect.h"

namespace OpenYAMM::Game
{
namespace
{
const GameRules *g_pBoundGameRules = nullptr;
}

IdentifyMonsterReveal actorInspectReveal(const Party *pParty, int level, SummonedPetKind petKind)
{
    if (petKind != SummonedPetKind::None)
    {
        return {.hasSkill = true, .hitPointsAndArmorClass = true, .attackAndDamage = true,
            .spellsAndEffects = true, .resistances = true};
    }

    return pParty ? pParty->rules().skills.identifyMonsterReveal(*pParty, level) : IdentifyMonsterReveal{};
}

GameRules makeStandardGameRules(const CombatRules &combat)
{
    static const MonsterRules Monsters;
    return {
        standardExperienceRules(),
        combat,
        Monsters,
        standardItemRules(),
        standardSkillRules(),
        standardSpellRules(),
        standardClassRules(),
        standardPotionRules(),
        standardCraftingRules()};
}

const GameRules &standardGameRules()
{
    static const CombatRules Combat;
    static const GameRules Rules = makeStandardGameRules(Combat);
    return Rules;
}

const GameRules &gameRulesFor(const Party *pParty)
{
    return pParty != nullptr ? pParty->rules() : standardGameRules();
}

const GameRules &boundGameRules()
{
    return g_pBoundGameRules != nullptr ? *g_pBoundGameRules : standardGameRules();
}

void bindGameRules(const GameRules *pRules)
{
    g_pBoundGameRules = pRules;
}
}
