#include "game/rules/GameRules.h"

#include "game/party/Party.h"

namespace OpenYAMM::Game
{
namespace
{
const GameRules *g_pBoundGameRules = nullptr;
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
