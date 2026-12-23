#pragma once

#include <array>
#include <cstddef>
#include <cstdint>
#include <random>
#include <span>
#include <string_view>

namespace OpenYAMM::Game
{
struct ActorRulesetFacts;
struct CharacterDamageHit;
struct GameplayRuntimeActorState;
struct MonsterDamageHit;
struct PartyHitOnMonster;
class IGameplayWorldRuntime;
class Party;
class RandomStream;
enum class CombatDamageType;

// Doomfall's boss affixes (docs/hotn/MUTATORS.md), which Standard's bosses roll; MAW's bosses roll MawBossAffix.
// Both are stored in ActorRulesetFacts::bossAffix and saved, so the two ranges never meet and no value changes.
enum class DoomfallAffix : uint8_t
{
    None = 0,
    Berserker = 64,
    Bleeder,
    Blinker,
    Brewmaster,
    Clayey,
    Demoralizer,
    Diamondskin,
    Elusive,
    Enfeebler,
    Grounder,
    Healer,
    Horror,
    Immolator,
    Ironram,
    Leecher,
    Lifedrinker,
    ManaLeecher,
    ManaVampire,
    Morpheus,
    Mudguard,
    Paralyser,
    Petrifier,
    Plagueborn,
    Puller,
    Punisher,
    Reflecting,
    Regenerating,
    Shadow,
    Skyshaker,
    Smasher,
    Souldrinker,
    Stinky,
    Stormshell,
    Summoner,
    Survivor,
    Swapper,
    Swift,
    Terror,
    Thorn,
    Venomous,
    VoidStalker,
    Voodoo,
    Watcher,
    // Elite bosses fight with two to four of the powers above.
    EliteDestroyer = 128,
    EliteMassacror,
    EliteGladiator,
    EliteLordOfTheMarshes,
    EliteBonecrusher,
    EliteBastion,
    ElitePhantom,
    EliteWarbringer,
    EliteRadioactive,
    EliteSpectralOverlord,
    EliteColossus,
    EliteMonstrous,
};

struct DoomfallAffixEntry
{
    DoomfallAffix affix = DoomfallAffix::None;
    // English identity (actor names); shown through localizedActorName.
    std::string_view name;
    // An elite's powers, None after the last; empty for a single power.
    std::array<DoomfallAffix, 4> powers = {};
    float healthMultiplier = 1.0f;

    bool elite() const { return powers[0] != DoomfallAffix::None; }
};

std::span<const DoomfallAffixEntry> doomfallAffixes();
// The entry of a stored boss affix, or null for none, a MAW affix or an unknown value.
const DoomfallAffixEntry *findDoomfallAffix(uint8_t bossAffix);
// Whether the boss has this power, its own or one of an elite's.
bool doomfallHasAffix(const ActorRulesetFacts &facts, DoomfallAffix affix);

// 15 % of the bosses are elites, each as likely; the others draw one power, a Stinky a tenth as often as the rest.
DoomfallAffix rollDoomfallAffix(RandomStream &random);

// What its powers do to the movement speed it resolves to, and to its speed now (a Berserker below 30 % health).
uint16_t doomfallBaseMoveSpeed(const ActorRulesetFacts &facts, uint16_t moveSpeed);
float doomfallMoveSpeedFactor(const ActorRulesetFacts &facts, int currentHp, int maxHp);
// A Berserker's damage: 1.4 times at half health, 2.5 times from a tenth down.
double doomfallBerserkerFactor(double healthShare);

// Damage stages of the Standard rules. The wards come before the resistances, where a weapon's physical part and its
// elements are still apart.
void applyDoomfallWards(MonsterDamageHit &hit);
void applyDoomfallBlow(CharacterDamageHit &hit);

// A Doomfall boss's attack hurt a member (CombatRules::applyMonsterHitEffects). The actor is the boss on the map.
// ownBodyStruck: the blow reached this game's own party on the map, which the powers that move a body then move.
void applyDoomfallHitEffects(Party &party, IGameplayWorldRuntime *pWorld, size_t memberIndex,
    const ActorRulesetFacts &facts, size_t actorIndex, const GameplayRuntimeActorState &actor, CombatDamageType type,
    bool specialAttacksLand, bool ownBodyStruck, std::mt19937 &rng);
// A party member's hit landed on a Doomfall boss: a Puller jumps the party at itself.
void applyDoomfallStruckEffects(Party &party, const PartyHitOnMonster &hit);
}
