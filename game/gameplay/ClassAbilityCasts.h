#pragma once

#include "game/party/SkillData.h"

#include <cstddef>
#include <cstdint>
#include <optional>
#include <string>

namespace OpenYAMM::Game
{
class IGameplayWorldRuntime;
class Party;
struct Character;

// A cast of a class ability (155-162: the Fury and Runes pages; game/rules/ClassAbilities.h), as
// PartySpellSystem::castSpell gives it once the cooldown, the rules and the class bar allowed it.
struct ClassAbilityCast
{
    uint32_t spellId = 0;
    size_t casterMemberIndex = 0;
    uint32_t skillLevel = 0;
    SkillMastery skillMastery = SkillMastery::None;
    // The cast pays the class bar (a member's own cast); a debug cast spends nothing.
    bool spendBar = true;
    // Where the caster stands (feet) and where it looks (Thunderclap's cone).
    float casterX = 0.0f;
    float casterY = 0.0f;
    float casterZ = 0.0f;
    float viewYawRadians = 0.0f;
};

struct ClassAbilityCastResult
{
    bool succeeded = false;
    std::string statusText;
    // Second Wind's heal on its caster.
    int healed = 0;
    // The monsters Terrify frightened.
    int frightened = 0;
};

// Pays the class bar and carries the ability out: Second Wind heals its caster, Thunderclap strikes, pushes and stuns
// the hostile monsters in its cone, Terrify frightens the ones around the caster, the others start on the caster
// (Cleave's blows, a rune, Frenzy, Whirlwind's spins). `spellName` is the caster's localized name of the spell, for
// the status line.
ClassAbilityCastResult castClassAbility(Party &party, IGameplayWorldRuntime &world, const ClassAbilityCast &cast,
    const std::string &spellName);

// Whether a hostile monster stands in Thunderclap's cone (the caster's mastery's angle and reach) from the caster's
// feet along the view: with none there its cast is refused before it costs anything (PartySpellSystem), it shows no
// gesture and its battle order waits.
bool thunderclapFindsMonster(const Character &caster, const IGameplayWorldRuntime &world, float casterX, float casterY,
    float casterZ, float viewYawRadians);

// The recovery of a class ability's cast: the caster's current melee recovery (the rules' own where they decide it,
// MAW's delay; the class bar's faster recovery) divided by the ability's meleeRecoveryDivisor (the Runes page: a
// third, phase 7's ruling), or `rowSeconds` (the spell row's) for an ability without one.
float classAbilityRecoverySeconds(const Party &party, const IGameplayWorldRuntime &world, const Character &caster,
    uint32_t spellId, float rowSeconds);

// Thunder Bolt (the Jarl's Expert ability; ADVANCED_CLASSES_IMPLEMENTATION.md, "The Jarl's Runes page"): a hammer the
// caster throws at one hostile monster. PartySpellSystem sends it as the spell's missile with the damage rolled here
// at the cast: the share of the caster's blow at that monster (the whole attack profile, one roll, the rules' crit and
// the class's built-in bonuses). Its recovery is the blow's divided by its meleeRecoveryDivisor (a third). Nothing for
// a member or monster not found.
struct ThunderBoltThrow
{
    int damage = 0;
    bool critical = false;
    float recoverySeconds = 0.0f;
};

std::optional<ThunderBoltThrow> thunderBoltThrow(
    const Party &party, const IGameplayWorldRuntime &world, size_t casterMemberIndex, size_t actorIndex);

// The hammer struck the monster (a hit the world landed, PartyProjectileActorImpact): its stun, through the rules'
// crowd control (Standard whole; MAW group 3's diminishing returns, a boss or an Unstoppable monster half).
void thunderBoltStruck(Party &party, IGameplayWorldRuntime &world, size_t casterMemberIndex, size_t actorIndex);
}
