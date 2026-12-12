#pragma once

#include <array>
#include <cstddef>
#include <cstdint>

namespace OpenYAMM::Game
{
enum class SkillMastery;

// The Summoning school's spells beyond the two summons (devdocs/plans/SUMMONER_IMPLEMENTATION.md phase 3,
// devdocs/plans/summoner_implementation/PHASE3_SPELLS.md): every number the layer's spell rows have no column for, in
// one block per ruleset, and the pure rules on them. Costs, recovery, cooldowns and sounds stay in the layer's
// spells.txt rows (MAW: its rulesets/maw/spells.txt patch); the pets' own numbers and their pool are pets.yml's.
// Starting points: phase 7 calibrates them in the solo and party simulations.
//
// Amounts that scale "from skill and Personality" are shares of the ruleset's pet anchor HP at the summoner's level
// (pets.yml: MAW's expected character, Standard's median monster), so they follow the ruleset as the pets do, times
// (1 + skill x skill_percent / 100), the cast's mastery step (pets.yml mastery_step: Novice 0.6 to Grandmaster 1.2, the
// shares below being Master's) and the Personality factor of pets.yml. Seconds are real seconds (world time over
// 30, as spell cooldowns count: Party::advanceTimedStates), so a turn-based turn runs them by its 1.66 s.
namespace SummoningSpell
{
struct Numbers
{
    // Ward Ally (145): a shield on each of the caster's pets that takes damage for it, for wardSeconds; a new cast
    // tops it up to the larger amount and restarts the time.
    double wardShare = 0.0;
    float wardSeconds = 0.0f;
    // Mend Ally (146): heals each of the caster's pets.
    double mendShare = 0.0;
    // Empower Ally (148): the pets' damage +percent (Novice to Grandmaster) and Haste on their bodies (attack recovery
    // x 1.5, as a monster's Haste), for base + per skill point seconds.
    float empowerBaseSeconds = 0.0f;
    float empowerSecondsPerSkill = 0.0f;
    std::array<int, 4> empowerDamagePercent = {};
    // Spirit Link (150): that percent of the damage the caster takes goes to its pet with the most health instead
    // (its ward first), never more than leaves the pet 1 HP; for spiritLinkSeconds.
    float spiritLinkSeconds = 0.0f;
    std::array<int, 4> spiritLinkPercent = {};
    // Bulwark (151): the hostile monsters within bulwarkRadius of the caster's Beast attack it for the mastery's
    // seconds; a boss for bossShare of them.
    float bulwarkRadius = 0.0f;
    std::array<float, 4> bulwarkSeconds = {};
    float bulwarkBossShare = 0.0f;
    // Sacrifice Ally (152): the pet bursts for the mastery's share of its HP (with its ward) as damage to every
    // hostile monster within sacrificeRadius of it.
    float sacrificeRadius = 0.0f;
    std::array<double, 4> sacrificeShare = {};
    // Conjure Swarm (153): swarmCount minions of the Novice tier of the caster's last pet kind for swarmSeconds, each
    // at swarmShare of a Novice pet's HP and damage.
    uint32_t swarmCount = 0;
    float swarmSeconds = 0.0f;
    double swarmShare = 0.0;
    // Greater Summoning (154): the champion of the caster's last pet kind for championSeconds, at championShare of a
    // Grandmaster pet's HP and damage, drawn championScale times its size; once between rests.
    float championSeconds = 0.0f;
    double championShare = 0.0;
    float championScale = 1.0f;
};

inline constexpr Numbers StandardNumbers = {
    .wardShare = 0.4,
    .wardSeconds = 30.0f,
    .mendShare = 0.6,
    .empowerBaseSeconds = 30.0f,
    .empowerSecondsPerSkill = 1.0f,
    .empowerDamagePercent = {20, 20, 30, 40},
    .spiritLinkSeconds = 60.0f,
    .spiritLinkPercent = {30, 30, 30, 40},
    .bulwarkRadius = 768.0f,
    .bulwarkSeconds = {5.0f, 5.0f, 5.0f, 6.0f},
    .bulwarkBossShare = 0.5f,
    .sacrificeRadius = 512.0f,
    .sacrificeShare = {0.6, 0.6, 0.6, 0.8},
    .swarmCount = 3,
    .swarmSeconds = 20.0f,
    .swarmShare = 0.4,
    .championSeconds = 30.0f,
    .championShare = 2.0,
    .championScale = 1.5f,
};

// MAW: as Standard (its anchor and stat factors already differ), but a smaller link: MAW's monsters hit in spikes
// that would empty a pet at once; and smaller Ward and Mend (phase 7 calibration): MAW's pets have a fraction of the
// anchor (pets.yml rulesets.maw), and Ward and Mend keep to about a seventh of a Master's Beast.
inline constexpr Numbers MawNumbers = {
    .wardShare = 0.13,
    .wardSeconds = 30.0f,
    .mendShare = 0.2,
    .empowerBaseSeconds = 30.0f,
    .empowerSecondsPerSkill = 1.0f,
    .empowerDamagePercent = {20, 20, 30, 40},
    .spiritLinkSeconds = 60.0f,
    .spiritLinkPercent = {25, 25, 25, 35},
    .bulwarkRadius = 768.0f,
    .bulwarkSeconds = {5.0f, 5.0f, 5.0f, 6.0f},
    .bulwarkBossShare = 0.5f,
    .sacrificeRadius = 512.0f,
    .sacrificeShare = {0.6, 0.6, 0.6, 0.8},
    .swarmCount = 3,
    .swarmSeconds = 20.0f,
    .swarmShare = 0.4,
    .championSeconds = 30.0f,
    .championShare = 2.0,
    .championScale = 1.5f,
};

const Numbers &numbers(bool maw);
// Novice to Grandmaster as 0-3 (None counts as Novice).
size_t masteryIndex(SkillMastery mastery);

// A share of the anchor HP, scaled by skill (skillPercent a point) and the Personality factor; at least 1.
int anchoredAmount(double share, double anchorHp, int skillLevel, double skillPercent, double personalityFactor);
float empowerSeconds(const Numbers &numbers, int skillLevel);
int empowerDamagePercent(const Numbers &numbers, SkillMastery mastery);
// A pet's blow with Empower Ally's percent on it.
int empoweredDamage(int damage, int percent);
int spiritLinkPercent(const Numbers &numbers, SkillMastery mastery);
// What of `damage` the link moves to a pet that can take `petCapacity` (its HP less 1, with its ward).
int spiritLinkShare(int damage, int percent, int petCapacity);
float bulwarkSeconds(const Numbers &numbers, SkillMastery mastery, bool boss);
// Sacrifice Ally's blast from a pet with `petHp` (its ward with it).
int sacrificeDamage(const Numbers &numbers, SkillMastery mastery, int petHp);
// A ward takes what it can of a hit: the rest is returned, and the ward is reduced.
int absorbByWard(int &wardHp, int damage);
}
}
