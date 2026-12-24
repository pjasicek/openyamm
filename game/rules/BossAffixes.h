#pragma once

#include <array>
#include <cstddef>
#include <cstdint>
#include <random>
#include <string>
#include <vector>

namespace YAML
{
class Node;
}

namespace OpenYAMM::Game
{
struct ActorRulesetFacts;
struct MapMonsterPlacement;
struct MonsterDamageHit;
struct GameplayBolsterRuntimeContext;
struct GameplayMonsterBolsterResult;
struct GameplayRuntimeActorState;
struct GameplayWorldPoint;
class IGameplayWorldRuntime;
class RandomStream;

// MAW's boss affixes in its SkillList order (zzMaw-Monsters.lua); stored on the actor as ActorRulesetFacts::bossAffix.
enum class MawBossAffix : uint8_t
{
    None = 0,
    Summoner,
    Venomous,
    Plagueborn,
    Fixator,
    Exploding,
    Thorn,
    Reflecting,
    Adamantite,
    Swapper,
    Regenerating,
    Puller,
    Leecher,
    Swift,
    Shadow,
    // MAW's special bosses (bosses.yml `special`): a Broodlord and its Broodlings, which hatch from each other as they
    // die, have no affix of their own; an Omnipotent boss has all fourteen above.
    Broodlord,
    Broodling,
    Omnipotent,
    // The affixes added later (MAW 8fbb48d1), rolled like the first fourteen but not part of an Omnipotent boss
    // (OmnipotentExcluded): immune to crowd control; up to twice the damage as its health runs out; named Cryptic
    // but fighting with a hidden other affix (ActorRulesetFacts::crypticAffix); 40 % of the party's weapon hits
    // miss it and its own hits cannot be dodged, and it drops four Horseshoes.
    Unstoppable,
    Berserker,
    Cryptic,
    Skilled,
};

std::string mawBossAffixName(MawBossAffix affix);
// Reads a map's `excluded_affixes` (a MAW balance file): names of rolled affixes. Empty, or why it is refused.
std::string readExcludedBossAffixes(const YAML::Node &names, std::vector<MawBossAffix> &affixes);
// The English name of any stored boss affix, MAW's or Doomfall's (DoomfallAffixes.h); empty for none.
std::string bossAffixName(uint8_t bossAffix);
// The affix a boss fights with: a Cryptic boss's hidden one, otherwise its own (MAW's getBossSkill).
MawBossAffix mawBossEffectAffix(const ActorRulesetFacts &facts);
// Whether a monster's boss affix includes this one: the affix it fights with, and for an Omnipotent boss each of the
// first fourteen.
bool mawHasBossAffix(const ActorRulesetFacts &facts, MawBossAffix affix);
// Whether no crowd control holds the monster (an Unstoppable boss): spells, weapon stuns, Retaliation and the class
// abilities that stun, slow or hold.
bool mawIgnoresCrowdControl(const ActorRulesetFacts &facts);
// A Berserker boss's damage multiplier at its health: 2 - HP / max HP, from 1 at full health to 2 near death
// (getMonsterDamage, Estimates.lua:491-493).
double mawBerserkerDamageMultiplier(int currentHp, int maxHp);

// The affixes a boss rolls from (SkillList, zzMaw-Monsters.lua:3122): the fourteen an Omnipotent boss has, then the
// four it has not.
inline constexpr std::array<MawBossAffix, 18> RolledBossAffixes = {
    MawBossAffix::Summoner,
    MawBossAffix::Venomous,
    MawBossAffix::Plagueborn,
    MawBossAffix::Fixator,
    MawBossAffix::Exploding,
    MawBossAffix::Thorn,
    MawBossAffix::Reflecting,
    MawBossAffix::Adamantite,
    MawBossAffix::Swapper,
    MawBossAffix::Regenerating,
    MawBossAffix::Puller,
    MawBossAffix::Leecher,
    MawBossAffix::Swift,
    MawBossAffix::Shadow,
    MawBossAffix::Unstoppable,
    MawBossAffix::Berserker,
    MawBossAffix::Cryptic,
    MawBossAffix::Skilled,
};

// Whether an Omnipotent boss has this affix (and spawns a boss of it on death): the first fourteen.
constexpr bool omnipotentCovers(MawBossAffix affix)
{
    return affix != MawBossAffix::None && affix < MawBossAffix::Broodlord;
}

// Whether a boss may be Omnipotent where these affixes are excluded: it has the first fourteen.
bool omnipotentAllowed(const std::vector<MawBossAffix> &excluded);

// The affix and multipliers of a MAW boss; Standard forces a Doomfall affix and takes the multipliers. Beyond Madness
// rolls special bosses itself with bad-luck protection. The excluded affixes are never rolled, nor hidden in a Cryptic
// boss; a forced one stays.
void rollBossAffix(ActorRulesetFacts &facts, uint64_t seed, uint8_t forcedAffix, int baseLevel, bool austerity,
    double chances, RandomStream &affix, const std::vector<MawBossAffix> &excluded = {});
bool skilledTargetDodges(const ActorRulesetFacts &target, std::mt19937 &rng);
void applyAdamantite(MonsterDamageHit &hit);

// A boss calls an A (75 %) or B row of its family halfway to the party it fights.
void summonBossFamilyMember(IGameplayWorldRuntime &world, const GameplayRuntimeActorState &summonerState,
    const GameplayWorldPoint &partyFeet, std::mt19937 &rng);
void applyBossAbilities(GameplayMonsterBolsterResult &result, const ActorRulesetFacts &facts);
std::vector<size_t> doomfallBosses(const GameplayBolsterRuntimeContext &context,
    const std::vector<MapMonsterPlacement> &monsters, uint8_t setting, uint64_t seed, double density = 1);
}
