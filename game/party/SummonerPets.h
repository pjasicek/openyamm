#pragma once

#include "game/party/SkillData.h"
#include "game/party/SummonedPetTypes.h"

#include <array>
#include <cstdint>
#include <optional>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>

namespace OpenYAMM::Game
{
class MonsterTable;
enum class CombatDamageType;

// A Summoner's pet (devdocs/plans/SUMMONER_IMPLEMENTATION.md, phase 2): the party keeps the record, the world the body
// (an allied monster spawned beside the summoner on a cast and for every living pet when a map loads:
// SummonerPetRuntime). Saved with the party, but for the ids of the world the party stands in (its body, its focus),
// which a load or a map change starts again from none.
struct SummonedPet
{
    // The party member who summoned it.
    uint32_t ownerMemberIndex = 0;
    // The player whose party the owner is in (co-op); 0 for the host's own party.
    uint8_t ownerPlayer = 0;
    SummonedPetKind kind = SummonedPetKind::None;
    // The pool's monster row it is (pets.yml), and its numbers from its summoner (computePetNumbers) at the
    // summoner's level they were computed for.
    int16_t monsterId = 0;
    int32_t currentHp = 0;
    int32_t maxHp = 0;
    int32_t damage = 0;
    int32_t armorClass = 0;
    int32_t level = 0;
    // MAW: the share of the owner's maximum spell points it reserves while it lives (0 under Standard).
    float reservedPercent = 0.0f;
    // Conjure Swarm's minions and Greater Summoning's champion (phase 3): the kind they fight as (Beast or Fiend: the
    // summoner's last pet kind) and the seconds they have left (0 for a pet that stays until it dies).
    SummonedPetKind role = SummonedPetKind::None;
    float remainingSeconds = 0.0f;
    // Ward Ally: the shield left on it and its seconds; Empower Ally: its seconds and the damage percent.
    int32_t wardHp = 0;
    float wardSeconds = 0.0f;
    float empowerSeconds = 0.0f;
    int32_t empowerPercent = 0;
    // Not saved: the actor of its current body (0 while it has none); the actor it fights now (chosen each frame by
    // SummonerPetRuntime, 0 for none); whether currentHp was set on the party's side (a rest's heal) and goes to the
    // body (otherwise the body's HP comes to the record); a Recall's jump to its summoner, due on the next frame; and
    // where it holds on Stay (taken where it stands when the order comes, and again on a new map).
    uint32_t bodyActorId = 0;
    uint32_t targetActorId = 0;
    bool hpToBody = false;
    bool recallRequested = false;
    bool hasStayPoint = false;
    float stayX = 0.0f;
    float stayY = 0.0f;
    float stayZ = 0.0f;
    // A one-shot trip. Keep the standing order and any Stay anchor intact.
    struct MoveOrder
    {
        float x, y, z;
        float interceptCheckSeconds = 0.0f;
        float bestGap = -1.0f;
        float stuckSeconds = 0.0f;

        bool operator==(const MoveOrder &) const = default;
    };
    std::optional<MoveOrder> move;
    uint32_t interceptedBy = 0;
    // Not saved: the ward was set on the party's side (a cast, its end) and goes to the body (otherwise the body's
    // ward comes to the record); damage Spirit Link moved to it, for its body to take (ward first, never below 1 HP).
    bool wardToBody = false;
    int32_t pendingDamage = 0;
    // Not saved: Last Stand chose it to die for its summoner (its body dies on the next frame); the seconds its Bulwark
    // taunt still runs (Iron Hide's cut while it lasts).
    bool killRequested = false;
    float bulwarkSeconds = 0.0f;
    // Derived on spawn. Accumulate regeneration on the game clock and apply it against the live body's HP.
    int protectionPercent = 0;
    double regenPerSecond = 0.0;
    double pendingRegen = 0.0;
    uint32_t assistActorId = 0;

    bool operator==(const SummonedPet &) const = default;
};

// The kind a pet fights as: a Beast or a Fiend its own, a Swarm minion's or a champion's its role.
SummonedPetKind petRole(const SummonedPet &pet);
// A pet that a summon spell called and that stays until it dies (a Beast or a Fiend; not a timed one).
bool isCalledPet(SummonedPetKind kind);
// Runs the pets' timers down by `seconds` (real seconds: Party::advanceTimedStates): wards and Empower end, and a
// timed pet (a Swarm minion, a champion) whose time is up goes (its body vanishes).
void advanceSummonedPetTimers(std::vector<SummonedPet> &pets, float seconds);

// The mode's name (English, for logs and scenarios: defend, stay, follow, aggressive).
const char *petModeName(PetMode mode);
// The summon spell's kind (Summon Beast 144, Summon Fiend 147), None for any other spell.
SummonedPetKind summonedPetKindForSpell(uint32_t spellId);
uint32_t summonSpellForPetKind(SummonedPetKind kind);
// One Beast at Novice, a Beast and a Fiend from Expert, any pair at Grandmaster.
size_t summonerPetCap(SkillMastery mastery);

// A ruleset's yardstick for a pet of a summoner of some level (pets.yml): the HP, damage of a blow and armour class a
// share of 1 gives.
struct SummonedPetAnchor
{
    double hp = 0.0;
    double damage = 0.0;
    double armorClass = 0.0;
};

struct SummonerPetKindRow
{
    SummonedPetKind kind = SummonedPetKind::None;
    uint32_t spellId = 0;
    double hpShare = 0.0;
    double damageShare = 0.0;
    double armorShare = 0.0;
    // Novice to Grandmaster; 0 where the kind has no tier (Summon Fiend below Expert).
    std::array<int16_t, 4> pool = {};
};

struct SummonerPetRulesetRow
{
    double reservePercent = 0.0;
    float cooldownSeconds = 0.0f;
    // In place of the table's skill_percent, when set.
    std::optional<double> skillPercent;
    // The ruleset's scale on the pets' HP, damage and armour.
    double hpScale = 1.0;
    double damageScale = 1.0;
    double armorScale = 1.0;
    // A scale by the summoner's level on the pets' numbers and on the anchor HP of Ward and Mend: {level, factor}
    // points by rising level, log-log between them, flat past the ends; none is 1.
    std::vector<std::pair<int, double>> levelScale;
    // Standard's anchor is never taken below this level (anchor_min_level; 1 when left out): the monster table's lowest
    // levels are rats and bugs, while a party of those levels already meets monsters several levels above its own.
    int anchorMinLevel = 1;
    // In place of the table's mastery_resistance, when set.
    std::optional<std::array<int, 4>> masteryResistance;
    // A party of several Summoners: each one after the first adds this share of a Summoner's pets
    // (extra_summoner_share; 1, no stacking rule, when left out).
    double extraSummonerShare = 1.0;
    // In place of a kind's damage_share under this ruleset (kind_damage_share: {beast, fiend}), when set.
    std::optional<double> beastDamageShare;
    std::optional<double> fiendDamageShare;
    // Minimum base damage for a called Beast, before stat scaling.
    double beastMinDamage = 0.0;

    double levelFactor(int level) const;
    // The damage share of a kind's pets under this ruleset: its own, else the kind row's.
    double damageShare(const SummonerPetKindRow &kindRow) const;
    // The share of its numbers each Summoner's pets keep in a party of `summoners` Summoners: (1 + (n - 1) x
    // extraSummonerShare) / n, the same for every one of them; 1 for one.
    double summonerShare(int summoners) const;
};

// engine/layers/summoner/pets.yml.
class SummonerPetTable
{
public:
    static std::optional<SummonerPetTable> parse(const std::string &yamlText, std::string &error);

    // Where the pets keep beside the party: a Fiend (and every pet on Follow) this far behind and to the side; a Beast
    // guardDistance plus guardSizeShare of its radius in front, guardAngleDegrees to the side away from the Fiend's spot;
    // an idle pet never stands within viewClearDegrees of the party's line of sight (its body's width added).
    float followDistance = 200.0f;
    float guardDistance = 200.0f;
    float guardSizeShare = 1.5f;
    float guardAngleDegrees = 40.0f;
    float viewClearDegrees = 12.0f;
    // Indoors and outdoors: how far from the party a hostile counts as a threat (engage), how close a Beast fights in
    // Defend (guard), and how far from the party a pet may go before it drops its target and comes back (leash; the
    // Attack command's too, whatever the stance).
    float engageRadiusIndoor = 1536.0f;
    float engageRadiusOutdoor = 1536.0f;
    float guardRadiusIndoor = 1536.0f;
    float guardRadiusOutdoor = 1536.0f;
    float leashIndoor = 2048.0f;
    float leashOutdoor = 2048.0f;
    // The Aggressive stance: how far from the party a monster fighting it is taken (the party's yellow alert), and the
    // leash.
    float aggressiveEngageRadiusIndoor = 5120.0f;
    float aggressiveEngageRadiusOutdoor = 5120.0f;
    float aggressiveLeashIndoor = 5632.0f;
    float aggressiveLeashOutdoor = 5632.0f;
    // Stay: how far from its stay point a Beast fights.
    float stayReach = 768.0f;
    // How far a Fiend shoots, and how far it steps from its spot while it fights.
    float fiendRange = 1536.0f;
    float fightSlack = 150.0f;
    // A monster this close (edge to edge) to a member or a pet that it attacks is in melee with it.
    float meleeReach = 320.0f;
    // A monster that attacked the party or a pet stays a threat this long.
    float threatMemorySeconds = 4.0f;
    // pet_recall's shared cooldown.
    float recallCooldownSeconds = 15.0f;
    float tauntReach = 512.0f;
    // A pet this far from the party comes at once; one beyond its leash, or with no way to its spot, this long
    // catches up (SummonerPetRules advancePetCatchUp).
    float teleportDistance = 3072.0f;
    float stuckSeconds = 4.0f;
    // How far above a walking melee pet's head a monster's feet may be for its blow (petReaches).
    float meleeReachHeight = 128.0f;
    // Novice to Grandmaster.
    std::array<double, 4> masteryStep = {0.6, 0.8, 1.0, 1.2};
    double skillPercent = 1.0;
    double statDivisor = 1000.0;
    double grandmasterPairShare = 0.75;
    // The resistance a pet gains on each of its monster row's resistances by its summoner's Summoning mastery, Novice
    // to Grandmaster (mastery_resistance; a ruleset row may give its own).
    std::array<int, 4> masteryResistance = {};
    std::vector<SummonerPetKindRow> kinds;
    // The pet HUD's face of each pool monster (hud_faces: monster id to an obsidian_pet_face_* image).
    std::unordered_map<int16_t, std::string> hudFaces;
    SummonerPetRulesetRow standard;
    SummonerPetRulesetRow maw;
    // Greater Summoning's champion by the kind it fights as (champion: {beast, fiend}); 0 for none.
    int16_t championBeast = 0;
    int16_t championFiend = 0;

    const SummonerPetKindRow *kindRow(SummonedPetKind kind) const;
    // The kind's lowest tier (Conjure Swarm's minions), 0 when there is none.
    int16_t lowestPoolMonster(SummonedPetKind kind) const;
    int16_t championMonster(SummonedPetKind role) const;
    // "standard" or "maw" (MonsterRules::petRulesetRow); Standard's for any other.
    const SummonerPetRulesetRow &rulesetRow(const std::string &rulesetRow) const;
    // The pool's monster for the summoner's mastery: its tier, or the highest one below it; 0 when there is none.
    int16_t poolMonster(SummonedPetKind kind, SkillMastery mastery) const;
    // The HUD face of a pet's monster; empty when hud_faces names none.
    std::string hudFace(int16_t monsterId) const;
    // The resistance a summoner of this Summoning mastery adds to its pets' (the ruleset row's mastery_resistance, else
    // the table's); 0 without the skill.
    int resistanceBonus(const std::string &rulesetRow, SkillMastery mastery) const;
    // Standard's anchor at the level: the median monster of the monster table near that level, never below the
    // Standard row's anchor_min_level (computed once per table and kept).
    SummonedPetAnchor standardAnchor(const MonsterTable &monsterTable, int level) const;

private:
    mutable const MonsterTable *m_pAnchorTable = nullptr;
    mutable std::vector<SummonedPetAnchor> m_standardAnchors;
};

// Standard's anchors by level from a monster table: for each level 1-255, the median HP, damage of the first attack per
// 100 recovery ticks and armour class of the monsters within a tenth of that level (at least one level either side);
// above the table's strongest monsters the top band grows in proportion to the level. Index 0 is level 1.
std::vector<SummonedPetAnchor> buildStandardPetAnchors(const MonsterTable &monsterTable);

struct PetScalingInput
{
    bool maw = false;
    int summonerLevel = 1;
    int skillLevel = 0;
    SkillMastery mastery = SkillMastery::Normal;
    int intellect = 0;
    int personality = 0;
    SummonedPetKind kind = SummonedPetKind::Beast;
    // Two called pets each use the pair share.
    bool pair = false;
    // The ruleset's anchor at the summoner's level.
    SummonedPetAnchor anchor;
    // Standard: the pet row's recovery ticks over 100 (its blow lands that much slower than the anchor's); 1 for MAW.
    double recoveryScale = 1.0;
    // The party's Summoners (members with Summoning), for the ruleset's extra_summoner_share.
    int summoners = 1;
    // Swarm minions and champions use their role's shares but do not get the called Beast's minimums.
    bool timed = false;
};

struct PetNumbers
{
    int maxHp = 1;
    // The damage of one blow (before the ruleset's monster-versus-monster rules).
    int damage = 1;
    int armorClass = 0;
    int protectionPercent = 0;
    double regenPerSecond = 0.0;
};

// The pet's numbers from its summoner (pure).
PetNumbers computePetNumbers(const SummonerPetTable &table, const PetScalingInput &input);
// A pet body's resistance to a hit of a damage type: its row's with its mastery bonus (petBodyResistance); Energy and
// Irresistible damage, which no row resists, take none.
int petBodyResistance(int rowResistance, const PetBodyNumbers &body, CombatDamageType type);
// Both stats contribute equally to every pet and to Ward and Mend.
double petStatFactor(const SummonerPetTable &table, bool maw, int intellect, int personality);
}
