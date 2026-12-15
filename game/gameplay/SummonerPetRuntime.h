#pragma once

#include "game/gameplay/GameplayRuntimeInterfaces.h"
#include "game/gameplay/PlayerId.h"
#include "game/party/SummonerPets.h"

#include <cstddef>
#include <cstdint>
#include <optional>
#include <span>
#include <string>
#include <unordered_map>

namespace OpenYAMM::Game
{
class MonsterTable;
class Party;

void recordPetDamage(std::vector<GameplayCombatFeedbackEvent> &events, bool fromPet, SummonedPetKind target,
    const GameplayActorShieldHit &hit, int previousHp, GameplayCombatFeedbackEvent event);

// The Summoner's pets on the party's side (devdocs/plans/SUMMONER_IMPLEMENTATION.md, phase 2): what a cast, a key or
// the frame does to the records (Party::summonedPets); the world's bodies follow them (SummonerPetRuntime).

// Sets the pet's numbers (maxHp, damage, armorClass, level) from its summoner now (pets.yml, computePetNumbers), the
// HP keeping its share of the old maximum. False without the layer's table, the member or the pet row.
bool computeSummonedPetNumbers(
    const Party &party,
    size_t memberIndex,
    const MonsterTable &monsterTable,
    bool pair,
    SummonedPet &pet);

// The numbers a pet's body takes from its record (PetBodyNumbers): its maximum HP, its blow (Empower Ally's share while
// it runs), its armour, its summoner's level (the level a monster's armour roll on it uses, in every ruleset), the
// resistance its summoner's Summoning mastery adds (pets.yml mastery_resistance, by the ruleset's row) and whether the
// ruleset fights it by its level and damage (MAW).
PetBodyNumbers petBodyNumbers(const Party &party, const SummonedPet &pet);

struct PetSummonResult
{
    bool summoned = false;
    // Why not (a status line), when it was refused.
    std::string refusal;
};

// Expert can keep one Beast and one Fiend. Grandmaster or Twin Bond also permits twins.
// Recasting never refreshes a living pet. Each called pet reserves its own share of mana.
PetSummonResult summonPet(
    Party &party,
    size_t memberIndex,
    PlayerId ownerPlayer,
    SummonedPetKind kind,
    SkillMastery mastery,
    const MonsterTable &monsterTable);

// What a Summoning spell's amount scales by for a member (SummoningSpell::anchoredAmount): the ruleset's pet anchor HP
// at its level, its Summoning skill, pets.yml's skill percent and the combined stat factor; and whether MAW's numbers
// apply. None without the layer's table or the skill.
struct SummonerScaling
{
    double anchorHp = 0.0;
    int skillLevel = 0;
    SkillMastery mastery = SkillMastery::None;
    double skillPercent = 0.0;
    double statFactor = 1.0;
    bool maw = false;
};

std::optional<SummonerScaling> summonerScaling(const Party &party, size_t memberIndex, const MonsterTable &monsterTable);

// Conjure Swarm's minions (SummonedPetKind::Swarm) or Greater Summoning's champion (Champion) for a member: of the kind
// it last called (a Beast before it called any), its numbers' share (SummoningSpellRules.h) for their seconds; the
// member's earlier ones of the same spell go. Their bodies come beside the member (SummonerPetRuntime). False without
// the monster (pets.yml) or the numbers.
bool conjureTimedPets(Party &party, size_t memberIndex, PlayerId ownerPlayer, SummonedPetKind kind,
    const MonsterTable &monsterTable);

// Automatic summons fill missing kinds only. Manual casts can also call twins at GM or with Twin Bond.
bool canSummonPet(const Party &party, size_t memberIndex, SkillMastery mastery, SummonedPetKind kind, bool automatic);
void assistPetTarget(Party &party, const IGameplayWorldRuntime &world, size_t actorIndex);
// The member's called pets (Summon Beast's and Summon Fiend's: the cap's and the pair's count); Conjure Swarm's minions
// and the champion are not counted.
size_t memberPetCount(const Party &party, size_t memberIndex);

// The party's pet commands (keys pet_attack, pet_defend, pet_stay, pet_follow, pet_recall, pet_aggressive), for all of
// its pets. Sent as their numbers in co-op (ReplicaWorldCalls::petOrder); never renumber.
enum class PetCommand : uint8_t
{
    Attack = 0,
    Defend = 1,
    Stay = 2,
    Follow = 3,
    Recall = 4,
    Aggressive = 5,
};

// What a pressed pet order does in the party's mode: Defend (its key, its button, a bar slot, the ring's entry) toggles
// the stance, Defend to Aggressive and Aggressive to Defend, and from Stay or Follow is Defend; every other order is
// itself. Resolved where the order is given, so the command a co-op guest sends is the one its own game applied.
PetCommand resolvePetCommand(PetCommand pressed, PetMode current);

// The monster pet_attack names: its actor, how far it is from the party (horizontally), whether any of the party's
// pets reaches it (petsReachActor), and whether it is hostile to the party (pets never start a fight with peasants,
// guards or anyone at peace with the party).
struct PetAttackTarget
{
    uint32_t actorId = 0;
    float distanceToParty = 0.0f;
    bool reachable = true;
    bool hostile = true;
};

// Whether any of the party's pets reaches the actor (petReaches: a flier, a Fiend, or a walking Beast whose blow
// reaches its height); true while no body of the party's pets is on the map to tell (a co-op guest's replica).
bool petsReachActor(const IGameplayWorldRuntime &world, const Party &party, uint32_t actorId);

// A pet command for the party, and the status line saying so: Defend, Aggressive, Stay and Follow set the mode (and end
// an Attack; Defend and Aggressive as given, the toggle being resolvePetCommand's); Attack sends every pet at the
// target (refused without one, at one not hostile to the party, past the map's leash: `indoor`, whatever the stance,
// or when no pet reaches it: a flier over walking Beasts); Recall places every pet beside its summoner on the next frame
// and starts the shared cooldown (refused while it runs). Every command is refused without a pet.
std::string applyPetCommand(Party &party, PetCommand command, std::optional<PetAttackTarget> target, bool indoor);

// Both the local order and the host validate the click. Return the actual floor point for the ground marker.
std::optional<GameplayWorldPoint> movePetsTo(IGameplayWorldRuntime &world, const GameplayWorldPoint &point);

// Pet protection applies to monster attacks before shields and wards. In solo MAW, Mark Prey and Iron Hide
// also change the damage, and a hit that lands fills the summoner's bond meter.
int summonerPetHitDamage(Party &party, uint32_t sourceActorId, uint32_t targetActorId, int damage,
    CombatDamageType type = CombatDamageType::Physical, bool projectile = false);
// The same for every party of a world, its own and its guests' (co-op): a guest's pets fight in the host's world, and
// each pet's hits count with its own summoner's talents and fill its own summoner's bond meter.
int summonerPetHitDamage(Party *pParty, std::span<const GameplayGuestBody> guests, uint32_t sourceActorId,
    uint32_t targetActorId, int damage, CombatDamageType type, bool projectile);

// A party whose pets the game runs, with where its summoners stand.
struct SummonerPetParty
{
    PlayerId player = LocalPlayer;
    Party *pParty = nullptr;
    GameplayPlayerBody body;
};

// The pets' bodies, each frame on the game that runs the map (never on a co-op guest's, whose host runs them): a body
// for every pet that has none (after a cast, a load or a map change), beside its summoner; their HP back to the
// records; a dead body ends its pet and starts the kind's cooldown on the summoner (pets.yml cooldown_seconds, the
// summon spell's cooldown); bodies no record claims vanish; the party's orders to the bodies (an Attack the bodies
// report ended ends); a Recall puts every pet beside its summoner; a pet beyond its leash, or with no way to its spot
// (another floor, a cliff, deep water), for stuck_seconds catches up beside its summoner (advancePetCatchUp: in the air
// for a flier, on the floor for a walker, which waits while the party is over water); numbers follow the summoner's
// level and stats. While a party flies or walks on water its walking pets keep their spots on the floor under it and
// its flying pets at its height (CLASSES.md "Flying and water").
class SummonerPetRuntime
{
public:
    void update(IGameplayWorldRuntime &world, std::span<const SummonerPetParty> parties, float deltaSeconds);

private:
    const IGameplayWorldRuntime *m_pWorld = nullptr;
    std::string m_mapName;
    std::unordered_map<uint32_t, PetCatchUpWatch> m_watches;
    float m_numbersCheckSeconds = 0.0f;
};
}
