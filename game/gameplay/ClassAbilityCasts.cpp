#include "game/gameplay/ClassAbilityCasts.h"

#include "engine/Localization.h"
#include "game/gameplay/ClassAbilityLooks.h"
#include "game/gameplay/GameMechanics.h"
#include "game/gameplay/GameplayRuntimeInterfaces.h"
#include "game/party/Party.h"
#include "game/party/SpellIds.h"
#include "game/rules/ArcaneSpellRules.h"
#include "game/rules/ClassAbilities.h"
#include "game/rules/ClassResources.h"
#include "game/rules/CombatRules.h"
#include "game/rules/CrowdControlDiminishing.h"
#include "game/rules/GameRules.h"
#include "game/rules/SpellRules.h"

#include <algorithm>
#include <cmath>
#include <random>
#include <vector>

namespace OpenYAMM::Game
{
namespace
{
// The caster's melee blow against one monster, as the rules resolve a blow (Standard's dice and Might, MAW's roll,
// speed and crit) with the class's built-in bonuses: Thunderclap and Thunder Bolt strike with a share of it.
CharacterAttackResult blowAttack(const Party &party, const IGameplayWorldRuntime &world, const Character &caster,
    const GameplayRuntimeActorState &target, size_t actorIndex, std::mt19937 &rng)
{
    const CharacterAttackProfile profile =
        GameMechanics::buildCharacterAttackProfile(caster, party.itemTable(), world.spellTable());
    CharacterAttackResult attack = {};
    attack.mode = CharacterAttackMode::Melee;
    attack.canAttack = true;
    attack.hit = true;
    attack.minimumDamage = profile.meleeMinDamage;
    attack.maximumDamage = std::max(profile.meleeMinDamage, profile.meleeMaxDamage);
    attack.damage = std::uniform_int_distribution<int>(attack.minimumDamage, attack.maximumDamage)(rng);
    attack.recoverySeconds = profile.meleeRecoverySeconds;

    CharacterAttackOnMonster context = {};
    context.pCharacter = &caster;
    context.pItemTable = party.itemTable();
    context.pStandardItemEnchantTable = party.standardItemEnchantTable();
    context.pSpecialItemEnchantTable = party.specialItemEnchantTable();
    context.minimumDamage = attack.minimumDamage;
    context.maximumDamage = attack.maximumDamage;
    context.pTargetFacts = &target.rulesetFacts;
    context.targetCurrentHp = target.currentHp;
    context.targetKey = mapActorKey(world.mapName(), actorIndex);
    // A game minute is two real seconds.
    context.nowSeconds = double(world.gameMinutes()) * 2.0;
    context.partyCount = int(std::max<size_t>(1, party.members().size()));
    context.pRng = &rng;
    party.rules().combat.resolveCharacterAttack(attack, context);
    ClassResources::applyBuiltInBonuses(caster, attack);
    attack.damage = std::max(0, attack.damage);
    return attack;
}

// A hold a class ability lays on a monster (Thunderclap's and Thunder Bolt's stun), through the rules' crowd control
// (MAW: the group's diminishing returns; a boss or an Unstoppable monster half): its seconds, 0 for none.
float holdSeconds(const Party &party, const IGameplayWorldRuntime &world, const Character &caster, uint32_t spellId,
    const GameplayRuntimeActorState &actor, size_t actorIndex, float seconds, int group)
{
    CrowdControlCast hold = {};
    hold.spellId = spellId;
    hold.mastery = ClassAbilities::skillMastery(caster, spellId);
    hold.skillLevel = ClassAbilities::skillLevel(caster, spellId);
    hold.pCaster = &caster;
    hold.targetLevel = actor.rulesetFacts.level;
    hold.boss = actor.rulesetFacts.bossAffix != 0;
    hold.pTargetFacts = &actor.rulesetFacts;
    hold.targetKey = mapActorKey(world.mapName(), actorIndex);
    hold.partySize = party.members().size();
    hold.nowSeconds = double(world.gameMinutes()) * 2.0;
    return party.rules().spells.classAbilityHoldSeconds(hold, seconds, group);
}

// The hostile monsters standing in Thunderclap's cone from (x, y) along the view, its centre at chest height.
std::vector<size_t> thunderclapTargets(const IGameplayWorldRuntime &world, float x, float y, float z, float yaw,
    const ClassAbilityNumbers &numbers)
{
    std::vector<size_t> targets;
    const float centerZ = z + 64.0f;

    for (const size_t actorIndex : world.collectMapActorIndicesWithinRadius(x, y, centerZ, numbers.range, true, x, y,
             centerZ))
    {
        GameplayRuntimeActorState actor = {};

        if (world.actorRuntimeState(actorIndex, actor) && !actor.isDead && actor.hostileToParty
            && ArcaneSpell::insideCone(x, y, yaw, numbers.coneDegrees * 0.5f, numbers.range, actor.preciseX,
                actor.preciseY, float(actor.radius)))
        {
            targets.push_back(actorIndex);
        }
    }

    return targets;
}

// Thunderclap: every hostile monster in the cone along the caster's view takes the blow's share, is pushed back and
// stunned. Its push forces a hit reaction (ActorPushStagger::Force), as Force Wave's does: the big push and the stun are
// Thunderclap's, a blow's knockback keeps the ordinary hit-reaction rules (ClassWeapons.h).
void thunderclap(Party &party, IGameplayWorldRuntime &world, const ClassAbilityCast &cast,
    const ClassAbilityNumbers &numbers)
{
    const Character *pCaster = party.member(cast.casterMemberIndex);

    if (pCaster == nullptr)
    {
        return;
    }

    std::mt19937 rng(uint32_t(world.gameMinutes() * 1000.0f) ^ uint32_t(cast.casterMemberIndex * 2654435761u));

    for (const size_t actorIndex :
        thunderclapTargets(world, cast.casterX, cast.casterY, cast.casterZ, cast.viewYawRadians, numbers))
    {
        GameplayRuntimeActorState actor = {};

        if (!world.actorRuntimeState(actorIndex, actor))
        {
            continue;
        }

        const int blow = blowAttack(party, world, *pCaster, actor, actorIndex, rng).damage;
        const int damage = std::max(1, int(std::lround(float(blow) * numbers.blowPercent / 100.0f)));

        if (!world.applyPartySpellToActor(actorIndex, cast.spellId, cast.skillLevel, cast.skillMastery, damage,
                cast.casterX, cast.casterY, cast.casterZ, uint32_t(cast.casterMemberIndex), false))
        {
            continue;
        }

        const float deltaX = actor.preciseX - cast.casterX;
        const float deltaY = actor.preciseY - cast.casterY;
        const float length = std::sqrt(deltaX * deltaX + deltaY * deltaY);
        const float directionX = length > 0.01f ? deltaX / length : std::cos(cast.viewYawRadians);
        const float directionY = length > 0.01f ? deltaY / length : std::sin(cast.viewYawRadians);
        world.pushActor(actorIndex, directionX, directionY, numbers.push, ActorPushStagger::Force);

        // The stun through the rules' crowd control (MAW: group 3's diminishing returns; bosses half).
        const float seconds = holdSeconds(party, world, *pCaster, cast.spellId, actor, actorIndex, numbers.stunSeconds,
            CrowdControlDiminishingReturns::ParalyzeGroup);

        if (seconds > 0.0f)
        {
            world.stunActor(actorIndex, seconds);
        }
    }

    world.spawnSpellAreaVisual(cast.spellId, cast.casterX, cast.casterY, cast.casterZ, cast.viewYawRadians);
}

// Terrify: every hostile monster within the radius all around flees for the fear's seconds, no resistance roll (a war
// cry, not Mind magic; undead too), through the rules' crowd control (MAW: the fear and control group's diminishing
// returns; a boss or an Unstoppable monster half). Damage from the party frees it (the worlds' fear rules). The number
// of monsters frightened.
int terrify(Party &party, IGameplayWorldRuntime &world, const ClassAbilityCast &cast)
{
    const Character *pCaster = party.member(cast.casterMemberIndex);

    if (pCaster == nullptr)
    {
        return 0;
    }

    const float radius = ClassAbilities::terrifyRadius(*pCaster);
    const float fearSeconds = ClassAbilities::terrifySeconds(*pCaster);
    const float centerZ = cast.casterZ + 64.0f;
    int frightened = 0;

    for (const size_t actorIndex : world.collectMapActorIndicesWithinRadius(
             cast.casterX, cast.casterY, centerZ, radius, false, cast.casterX, cast.casterY, centerZ))
    {
        GameplayRuntimeActorState actor = {};

        if (!world.actorRuntimeState(actorIndex, actor) || actor.isDead || !actor.hostileToParty)
        {
            continue;
        }

        CrowdControlCast hold = {};
        hold.spellId = cast.spellId;
        hold.mastery = cast.skillMastery;
        hold.skillLevel = cast.skillLevel;
        hold.pCaster = pCaster;
        hold.targetLevel = actor.rulesetFacts.level;
        hold.boss = actor.rulesetFacts.bossAffix != 0;
        hold.pTargetFacts = &actor.rulesetFacts;
        hold.targetKey = mapActorKey(world.mapName(), actorIndex);
        hold.partySize = party.members().size();
        hold.nowSeconds = double(world.gameMinutes()) * 2.0;
        const float seconds = party.rules().spells.classAbilityHoldSeconds(
            hold, fearSeconds, CrowdControlDiminishingReturns::ControlGroup);

        if (seconds > 0.0f && world.debuffActor(actorIndex, GameplayActorHitDebuff::Fear, seconds, 1.0f))
        {
            ++frightened;
        }
    }

    // The ring reaches the roar's radius (its look is authored to reach 512).
    world.spawnSpellAreaVisual(cast.spellId, cast.casterX, cast.casterY, cast.casterZ, cast.viewYawRadians,
        radius / ClassAbilityLooks::TerrifyRingAuthoredRadius);
    return frightened;
}
}

bool thunderclapFindsMonster(const Character &caster, const IGameplayWorldRuntime &world, float casterX, float casterY,
    float casterZ, float viewYawRadians)
{
    const ClassAbilityNumbers *pNumbers = ClassAbilities::numbersFor(caster, spellIdValue(SpellId::RunesThunderclap));
    return pNumbers != nullptr
        && !thunderclapTargets(world, casterX, casterY, casterZ, viewYawRadians, *pNumbers).empty();
}

ClassAbilityCastResult castClassAbility(Party &party, IGameplayWorldRuntime &world, const ClassAbilityCast &cast,
    const std::string &spellName)
{
    ClassAbilityCastResult result;
    Character *pCaster = party.member(cast.casterMemberIndex);
    const ClassAbilityDefinition *pAbility = classAbility(cast.spellId);

    if (pCaster == nullptr || pAbility == nullptr)
    {
        return result;
    }

    // A debug cast pays nothing and acts as if it spent what a cast would now.
    const float spent = cast.spendBar
        ? ClassAbilities::spend(*pCaster, cast.spellId)
        : std::max(ClassAbilities::barSpent(*pCaster, cast.spellId), ClassAbilities::barNeeded(*pCaster, cast.spellId));
    const ClassAbilityNumbers &numbers = ClassAbilities::numbersAt(*pAbility, cast.skillMastery);

    switch (pAbility->effect)
    {
    case ClassAbilityEffect::SecondWind:
    {
        const int heal = ClassAbilities::secondWindHeal(
            *pCaster, cast.spellId, spent, party.reachableMaximumHealth(cast.casterMemberIndex));
        const int before = pCaster->health;
        party.healMember(cast.casterMemberIndex, heal);
        result.healed = std::max(0, pCaster->health - before);
        break;
    }
    case ClassAbilityEffect::Thunderclap:
        thunderclap(party, world, cast, numbers);
        break;
    case ClassAbilityEffect::Terrify:
        result.frightened = terrify(party, world, cast);
        break;
    case ClassAbilityEffect::ThunderBolt:
        // Its missile (PartySpellSystem) is the throw; the bar is paid here.
        break;
    case ClassAbilityEffect::Cleave:
    case ClassAbilityEffect::Frenzy:
    case ClassAbilityEffect::ThunderRune:
    case ClassAbilityEffect::Whirlwind:
        // Whirlwind's spins are struck by the game whose player spins, as its blows are (GameplayInteractionController:
        // strikeWhirlwindSpins); here it only starts.
        ClassAbilities::start(*pCaster, cast.spellId, spent);
        break;
    }

    result.succeeded = true;
    result.statusText = ClassAbilities::statusText(*pCaster, cast.spellId, spellName, spent,
        pAbility->effect == ClassAbilityEffect::Terrify ? result.frightened : result.healed);
    return result;
}

float classAbilityRecoverySeconds(const Party &party, const IGameplayWorldRuntime &world, const Character &caster,
    uint32_t spellId, float rowSeconds)
{
    const float divisor = ClassAbilities::meleeRecoveryDivisor(caster, spellId);

    if (divisor <= 0.0f)
    {
        return rowSeconds;
    }

    const CharacterAttackProfile profile =
        GameMechanics::buildCharacterAttackProfile(caster, party.itemTable(), world.spellTable());
    float seconds = profile.meleeRecoverySeconds;

    if (party.itemTable() != nullptr)
    {
        if (const std::optional<int> ticks = party.rules().combat.characterAttackRecoveryTicks(caster,
                CharacterAttackMode::Melee, *party.itemTable(), party.standardItemEnchantTable(),
                party.specialItemEnchantTable()))
        {
            // The original's ticks: 128 per 2.13 s of real time, as MawCombatRules turns them into seconds.
            constexpr float RealtimeSecondsPerTick = 2.133333333333333f / 128.0f;
            seconds = float(*ticks) * RealtimeSecondsPerTick;
        }
    }

    return seconds * ClassResources::recoveryScale(caster) / divisor;
}

std::optional<ThunderBoltThrow> thunderBoltThrow(
    const Party &party, const IGameplayWorldRuntime &world, size_t casterMemberIndex, size_t actorIndex)
{
    const Character *pCaster = party.member(casterMemberIndex);
    GameplayRuntimeActorState actor = {};

    if (pCaster == nullptr || !world.actorRuntimeState(actorIndex, actor))
    {
        return std::nullopt;
    }

    std::mt19937 rng(uint32_t(world.gameMinutes() * 1000.0f) ^ uint32_t(casterMemberIndex * 2654435761u)
        ^ uint32_t(actorIndex * 40503u));
    const CharacterAttackResult blow = blowAttack(party, world, *pCaster, actor, actorIndex, rng);
    ThunderBoltThrow result;
    result.damage = std::max(1, int(std::lround(float(blow.damage) * ClassAbilities::thunderBoltShare(*pCaster))));
    result.critical = blow.criticalDamage;
    const float divisor = ClassAbilities::meleeRecoveryDivisor(*pCaster, spellIdValue(SpellId::RunesThunderBolt));
    result.recoverySeconds = divisor > 0.0f ? blow.recoverySeconds / divisor : blow.recoverySeconds;
    return result;
}

void thunderBoltStruck(Party &party, IGameplayWorldRuntime &world, size_t casterMemberIndex, size_t actorIndex)
{
    const Character *pCaster = party.member(casterMemberIndex);
    GameplayRuntimeActorState actor = {};

    if (pCaster == nullptr || !world.actorRuntimeState(actorIndex, actor) || actor.isDead)
    {
        return;
    }

    const uint32_t spellId = spellIdValue(SpellId::RunesThunderBolt);
    const float seconds = holdSeconds(party, world, *pCaster, spellId, actor, actorIndex,
        ClassAbilities::thunderBoltStunSeconds(*pCaster), CrowdControlDiminishingReturns::ParalyzeGroup);

    if (seconds > 0.0f)
    {
        world.stunActor(actorIndex, seconds);
    }
}
}
