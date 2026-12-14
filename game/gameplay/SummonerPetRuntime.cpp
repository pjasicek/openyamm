#include "game/gameplay/SummonerPetRuntime.h"

#include "engine/Localization.h"
#include "game/events/EvtEnums.h"
#include "game/gameplay/GameMechanics.h"
#include "game/party/Party.h"
#include "game/party/SpellCooldowns.h"
#include "game/rules/GameRules.h"
#include "game/rules/SummoningSpellRules.h"
#include "game/rules/maw/MawSoloTalents.h"
#include "game/tables/MonsterTable.h"

#include <algorithm>
#include <cmath>
#include <limits>
#include <vector>

namespace OpenYAMM::Game
{
namespace
{
constexpr float NumbersCheckSeconds = 1.0f;

bool mawPets(const Party &party)
{
    return party.rules().monsters.petRulesetRow() == "maw";
}

const SummonerPetRulesetRow *petRulesetRow(const Party &party)
{
    const SummonerPetTable *pTable = party.summonerPetTable();
    return pTable != nullptr ? &pTable->rulesetRow(party.rules().monsters.petRulesetRow()) : nullptr;
}

std::optional<int> summoningSkillLevel(const Character &member, SkillMastery &mastery)
{
    const CharacterSkill *pSkill = member.findSkill("Summoning");

    if (pSkill == nullptr || pSkill->mastery == SkillMastery::None)
    {
        return std::nullopt;
    }

    mastery = pSkill->mastery;
    return std::max(0, int(pSkill->level) + member.skillBonus("Summoning"));
}

// The party's Summoners: its members who know Summoning (pets.yml extra_summoner_share).
int partySummonerCount(const Party &party)
{
    int count = 0;

    for (const Character &member : party.members())
    {
        SkillMastery mastery = SkillMastery::None;

        if (summoningSkillLevel(member, mastery))
        {
            ++count;
        }
    }

    return std::max(1, count);
}

PetBodyEffects bodyEffects(const Party &party, SummonedPet &pet)
{
    PetBodyEffects effects;

    if (pet.wardToBody)
    {
        effects.wardHp = pet.wardHp;
    }

    // Empower Ally's Haste, and a solo Summoner's Feeding Frenzy (the same +50 % attack speed).
    const Character *pOwner = party.member(pet.ownerMemberIndex);
    const float frenzySeconds = pOwner != nullptr && MawSoloTalents::commandTalentsApply(party)
        ? pOwner->talentState.frenzySeconds : 0.0f;
    effects.hasteSeconds = std::max(pet.empowerSeconds, frenzySeconds);
    effects.kill = pet.killRequested;
    effects.pendingDamage = pet.pendingDamage;
    pet.wardToBody = false;
    pet.pendingDamage = 0;
    return effects;
}

bool ownerHasPair(const Party &party, uint32_t memberIndex)
{
    return memberPetCount(party, memberIndex) >= 2;
}

// A Command path talent's number, for a solo Summoner (MAW's solo run) only.
template <typename Result>
Result ownerTalent(const Party &party, uint32_t memberIndex, Result (*number)(const Character &), Result none)
{
    const Character *pOwner = party.member(memberIndex);
    return pOwner != nullptr && MawSoloTalents::commandTalentsApply(party) ? number(*pOwner) : none;
}

// Where a party stands for its pets: whether it is off the ground for a walking pet (it flies, or there is no floor a
// walker stands on under it: Water Walk, or flying over water), and the floor under it.
struct OwnerGround
{
    bool airborne = false;
    float floorZ = 0.0f;
};

OwnerGround ownerGround(const IGameplayWorldRuntime &world, const GameplayPlayerBody &owner)
{
    const std::optional<float> walkerFloor = world.walkerFloorHeight(owner.x, owner.y, owner.footZ);
    OwnerGround ground;
    ground.airborne = owner.flying || !walkerFloor;
    ground.floorZ = walkerFloor.value_or(world.eventFloorHeight(owner.x, owner.y, owner.footZ).value_or(owner.footZ));
    return ground;
}

PetActorOrders petOrders(
    const SummonerPetTable &table,
    const Party &party,
    const SummonedPet &pet,
    const GameplayPlayerBody &owner,
    const OwnerGround &ground,
    uint32_t slot,
    bool indoor)
{
    PetActorOrders orders;
    orders.ownerAirborne = ground.airborne;
    orders.ownerFloorZ = ground.floorZ;
    orders.meleeReachHeight = table.meleeReachHeight;
    orders.mode = party.petMode();
    orders.role = petRole(pet);
    orders.attackActorId = party.petAttackActorId();
    orders.ownerX = owner.x;
    orders.ownerY = owner.y;
    orders.ownerZ = owner.footZ;
    orders.ownerYawRadians = owner.yawRadians;
    orders.slot = slot;
    orders.stayX = pet.hasStayPoint ? pet.stayX : owner.x;
    orders.stayY = pet.hasStayPoint ? pet.stayY : owner.y;
    orders.stayZ = pet.hasStayPoint ? pet.stayZ : owner.footZ;
    orders.followDistance = table.followDistance;
    orders.guardDistance = table.guardDistance;
    orders.guardSizeShare = table.guardSizeShare;
    orders.guardAngleDegrees = table.guardAngleDegrees;
    orders.viewClearDegrees = table.viewClearDegrees;
    orders.engageRadius = indoor ? table.engageRadiusIndoor : table.engageRadiusOutdoor;
    orders.guardRadius = indoor ? table.guardRadiusIndoor : table.guardRadiusOutdoor;
    orders.leash = indoor ? table.leashIndoor : table.leashOutdoor;
    orders.aggressiveEngageRadius =
        indoor ? table.aggressiveEngageRadiusIndoor : table.aggressiveEngageRadiusOutdoor;
    orders.aggressiveLeash = indoor ? table.aggressiveLeashIndoor : table.aggressiveLeashOutdoor;
    orders.stayReach = table.stayReach;
    orders.fiendRange = table.fiendRange;
    orders.fightSlack = table.fightSlack;
    orders.meleeReach = table.meleeReach;
    orders.threatMemorySeconds = table.threatMemorySeconds;
    // Only a body pet taunts (a Fiend's or a Fiend minion's reach is none).
    orders.tauntReach = orders.role == SummonedPetKind::Fiend ? 0.0f : table.tauntReach;
    return orders;
}

void startPetCooldown(Party &party, const SummonedPet &pet)
{
    Character *pOwner = party.member(pet.ownerMemberIndex);
    const SummonerPetRulesetRow *pRow = petRulesetRow(party);

    // A Swarm minion or a champion has no summon of its own to wait for. Swift Return shortens it.
    if (pOwner != nullptr && pRow != nullptr && pRow->cooldownSeconds > 0.0f && isCalledPet(pet.kind))
    {
        const float scale = ownerTalent(party, pet.ownerMemberIndex, MawSoloTalents::swiftReturnScale, 1.0f);
        startSpellCooldown(*pOwner, summonSpellForPetKind(pet.kind), pRow->cooldownSeconds * scale);
    }
}

// Where a pet comes beside its summoner (a new body, a Recall, a catch-up): its follow point, in the air for a flier
// at the party's height (never below the floor), on the floor there for a walker when that is the party's floor (not a
// pit or a ledge beside it), else on the floor under the party; none for a walker while that is water (it waits on the
// shore).
std::optional<GameplayWorldPoint> petPlaceBeside(
    const IGameplayWorldRuntime &world,
    const PetActorOrders &orders,
    const GameplayPlayerBody &owner,
    bool flies)
{
    float x = 0.0f;
    float y = 0.0f;
    petFollowPoint(orders, x, y);

    if (flies)
    {
        // Over rising ground it keeps above the floor. A follow point with no floor, or one far above (under a ledge
        // over the party, inside the rock), is no place: it comes to the party's own spot.
        const std::optional<float> floor = world.eventFloorHeight(x, y, owner.footZ);

        if (!floor || *floor - owner.footZ >= PetOtherFloorHeight)
        {
            return GameplayWorldPoint{owner.x, owner.y, owner.footZ};
        }

        return GameplayWorldPoint{x, y, std::max(owner.footZ, *floor)};
    }

    if (const std::optional<float> floor = world.walkerFloorHeight(x, y, owner.footZ);
        floor && std::abs(*floor - orders.ownerFloorZ) < PetOtherFloorHeight)
    {
        return GameplayWorldPoint{x, y, *floor};
    }

    if (const std::optional<float> floor = world.walkerFloorHeight(owner.x, owner.y, owner.footZ))
    {
        return GameplayWorldPoint{owner.x, owner.y, *floor};
    }

    return std::nullopt;
}

// A co-op guest's game, whose host runs the bodies: each record finds its body (the pet HUD's hit marks and timer rings
// follow it), the one it had while that is still its, else one of its owner and kind no other record has; and the
// Attack command ends here once its target is gone or dead, as the host's bodies end it there.
void followHostBodies(IGameplayWorldRuntime &world, std::span<const SummonerPetParty> parties)
{
    std::vector<GameplayPetBodyState> bodies;
    world.collectPetBodies(bodies);

    for (const SummonerPetParty &entry : parties)
    {
        if (entry.pParty == nullptr)
        {
            continue;
        }

        std::vector<SummonedPet> &pets = entry.pParty->summonedPets();
        const auto ownBody = [&entry](const GameplayPetBodyState &body, const SummonedPet &pet)
        {
            return !body.dead && body.kind == pet.kind && body.ownerPlayer == entry.player
                && body.ownerMemberIndex == int32_t(pet.ownerMemberIndex);
        };
        std::vector<uint32_t> taken;

        for (SummonedPet &pet : pets)
        {
            const bool kept = std::any_of(bodies.begin(), bodies.end(), [&](const GameplayPetBodyState &body)
                { return body.actorId == pet.bodyActorId && ownBody(body, pet); });
            pet.bodyActorId = kept ? pet.bodyActorId : 0;
            taken.push_back(pet.bodyActorId);
        }

        for (SummonedPet &pet : pets)
        {
            for (const GameplayPetBodyState &body : bodies)
            {
                if (pet.bodyActorId == 0 && ownBody(body, pet)
                    && std::find(taken.begin(), taken.end(), body.actorId) == taken.end())
                {
                    pet.bodyActorId = body.actorId;
                    taken.push_back(body.actorId);
                }
            }
        }

        if (const uint32_t target = entry.pParty->petAttackActorId(); target != 0)
        {
            bool alive = false;

            for (size_t actorIndex = 0; actorIndex < world.mapActorCount() && !alive; ++actorIndex)
            {
                GameplayRuntimeActorState state = {};
                alive = world.actorRuntimeState(actorIndex, state) && state.actorId == target && !state.isDead
                    && !state.isInvisible;
            }

            if (!alive)
            {
                entry.pParty->setPetAttackActorId(0);
            }
        }
    }
}
}

PetBodyNumbers petBodyNumbers(const Party &party, const SummonedPet &pet)
{
    // Empower Ally's share of the blow while it runs.
    const int damage = pet.empowerSeconds > 0.0f
        ? SummoningSpell::empoweredDamage(pet.damage, pet.empowerPercent) : int(pet.damage);
    // Its summoner's Summoning mastery adds to every resistance of its row (pets.yml mastery_resistance).
    const SummonerPetTable *pTable = party.summonerPetTable();
    const Character *pOwner = party.member(pet.ownerMemberIndex);
    SkillMastery mastery = SkillMastery::None;

    if (pOwner != nullptr)
    {
        summoningSkillLevel(*pOwner, mastery);
    }

    return PetBodyNumbers{
        .maxHp = pet.maxHp,
        .damage = damage,
        .armorClass = pet.armorClass,
        .level = std::max(1, int(pet.level)),
        .resistanceBonus =
            pTable != nullptr ? pTable->resistanceBonus(party.rules().monsters.petRulesetRow(), mastery) : 0,
        .setsRulesetFacts = mawPets(party),
        .meleeAlwaysHits = petRole(pet) == SummonedPetKind::Beast};
}

bool computeSummonedPetNumbers(
    const Party &party,
    size_t memberIndex,
    const MonsterTable &monsterTable,
    bool pair,
    SummonedPet &pet)
{
    const SummonerPetTable *pTable = party.summonerPetTable();
    const Character *pMember = party.member(memberIndex);
    const MonsterTable::MonsterStatsEntry *pRow = monsterTable.findStatsById(pet.monsterId);
    SkillMastery mastery = SkillMastery::None;
    const std::optional<int> skill = pMember != nullptr ? summoningSkillLevel(*pMember, mastery) : std::nullopt;

    if (pTable == nullptr || pRow == nullptr || !skill)
    {
        return false;
    }

    const bool maw = mawPets(party);
    const int level = std::max(1, int(pMember->level));
    PetScalingInput input;
    input.maw = maw;
    input.summonerLevel = level;
    input.skillLevel = *skill;
    input.mastery = mastery;
    input.summoners = partySummonerCount(party);
    input.intellect = GameMechanics::resolveCharacterDisplayedActualPrimaryStat(*pMember,
        uint32_t(EvtVariable::ActualIntellect), party.itemTable(), party.standardItemEnchantTable(),
        party.specialItemEnchantTable());
    input.personality = GameMechanics::resolveCharacterDisplayedActualPrimaryStat(*pMember,
        uint32_t(EvtVariable::ActualPersonality), party.itemTable(), party.standardItemEnchantTable(),
        party.specialItemEnchantTable());
    // A Swarm minion fights as its role's Novice pet, a champion as its Grandmaster pet (a single pet's share), each
    // by its share (SummoningSpellRules.h).
    const SummoningSpell::Numbers &spellNumbers = SummoningSpell::numbers(maw);
    double share = 1.0;
    input.kind = petRole(pet);
    input.pair = pair;
    input.timed = !isCalledPet(pet.kind);

    if (pet.kind == SummonedPetKind::Swarm)
    {
        input.mastery = SkillMastery::Normal;
        input.pair = false;
        share = spellNumbers.swarmShare;
    }
    else if (pet.kind == SummonedPetKind::Champion)
    {
        input.mastery = SkillMastery::Grandmaster;
        input.pair = false;
        share = spellNumbers.championShare;
    }

    const std::optional<SummonedPetAnchor> rulesAnchor =
        party.rules().monsters.petAnchor(level, int(party.members().size()));
    input.anchor = rulesAnchor ? *rulesAnchor : pTable->standardAnchor(monsterTable, level);
    // Standard's anchor is a blow per 100 recovery ticks: the pet's row strikes every `recovery` ticks.
    input.recoveryScale = maw ? 1.0 : std::max(30, pRow->recovery) / 100.0;
    const PetNumbers numbers = computePetNumbers(*pTable, input);
    const int oldMaxHp = pet.maxHp;
    // A solo Summoner's Pack Leader: more HP and damage, in the record (so the body and the HUD agree).
    const double leader =
        ownerTalent(party, uint32_t(memberIndex), MawSoloTalents::packLeaderScale, 1.0);
    pet.maxHp = std::max(1, int(std::lround(numbers.maxHp * share * leader)));
    pet.damage = std::max(1, int(std::lround(numbers.damage * share * leader)));
    pet.armorClass = numbers.armorClass;
    pet.level = level;
    pet.currentHp = oldMaxHp > 0
        ? std::clamp(int(std::lround(double(pet.currentHp) * pet.maxHp / oldMaxHp)), 1, pet.maxHp)
        : pet.maxHp;
    return true;
}

PetSummonResult summonPet(
    Party &party,
    size_t memberIndex,
    PlayerId ownerPlayer,
    SummonedPetKind kind,
    SkillMastery mastery,
    const MonsterTable &monsterTable)
{
    PetSummonResult result;
    const SummonerPetTable *pTable = party.summonerPetTable();
    const Character *pMember = party.member(memberIndex);
    const int16_t monsterId = pTable != nullptr ? pTable->poolMonster(kind, mastery) : 0;

    if (pTable == nullptr || pMember == nullptr || monsterId == 0)
    {
        result.refusal = Engine::tr("The summoning fails");
        return result;
    }

    // The pets that stay: at the cap a pet of the same kind goes (the oldest), else the oldest.
    std::vector<SummonedPet> &pets = party.summonedPets();
    std::vector<size_t> own;

    for (size_t index = 0; index < pets.size(); ++index)
    {
        if (pets[index].ownerMemberIndex == memberIndex && isCalledPet(pets[index].kind))
        {
            own.push_back(index);
        }
    }

    std::optional<size_t> dismissed;
    const size_t cap = memberPetCap(party, memberIndex, mastery);

    if (own.size() >= cap)
    {
        const auto sameKind = std::find_if(own.begin(), own.end(),
            [&pets, kind](size_t index) { return pets[index].kind == kind; });
        dismissed = sameKind != own.end() ? *sameKind : own.front();
    }

    // Below Grandmaster every other pet of the member goes too (one pet at a time).
    std::vector<size_t> leaving;

    for (const size_t index : own)
    {
        if (cap == 1 || (dismissed && index == *dismissed))
        {
            leaving.push_back(index);
        }
    }

    const SummonerPetRulesetRow &rulesetRow = pTable->rulesetRow(party.rules().monsters.petRulesetRow());

    // MAW: the pet holds its share of the member's spell points while it lives, as an aura does.
    if (rulesetRow.reservePercent > 0.0)
    {
        const int maximum = Party::effectiveMaximumSpellPoints(*pMember);
        double freedPercent = 0.0;

        for (const size_t index : leaving)
        {
            freedPercent += pets[index].reservedPercent;
        }

        const int reserved = party.rules().spells.reservedSpellPoints(party, memberIndex);
        const int freed = int(std::floor(maximum * freedPercent / 100.0));
        const int needed = int(std::ceil(maximum * rulesetRow.reservePercent / 100.0));

        if (reserved - freed + needed > maximum)
        {
            result.refusal = Engine::tr("Not enough mana to hold the creature");
            return result;
        }
    }

    std::sort(leaving.rbegin(), leaving.rend());

    for (const size_t index : leaving)
    {
        pets.erase(pets.begin() + std::ptrdiff_t(index));
    }

    SummonedPet pet;
    pet.ownerMemberIndex = uint32_t(memberIndex);
    pet.ownerPlayer = ownerPlayer;
    pet.kind = kind;
    pet.monsterId = monsterId;
    pet.reservedPercent = float(rulesetRow.reservePercent);
    pets.push_back(pet);
    const bool pair = ownerHasPair(party, uint32_t(memberIndex));

    // Every pet of the member: the new one at full health, the other one's numbers for the pair.
    for (SummonedPet &ownPet : pets)
    {
        if (ownPet.ownerMemberIndex == memberIndex)
        {
            computeSummonedPetNumbers(party, memberIndex, monsterTable, pair, ownPet);
        }
    }

    pets.back().currentHp = pets.back().maxHp;
    pets.back().hpToBody = true;
    party.member(memberIndex)->lastSummonedPetKind = kind;
    result.summoned = true;
    return result;
}

std::optional<SummonerScaling> summonerScaling(const Party &party, size_t memberIndex, const MonsterTable &monsterTable)
{
    const SummonerPetTable *pTable = party.summonerPetTable();
    const Character *pMember = party.member(memberIndex);
    SkillMastery mastery = SkillMastery::None;
    const std::optional<int> skill = pMember != nullptr ? summoningSkillLevel(*pMember, mastery) : std::nullopt;

    if (pTable == nullptr || !skill)
    {
        return std::nullopt;
    }

    const int level = std::max(1, int(pMember->level));
    const std::optional<SummonedPetAnchor> rulesAnchor =
        party.rules().monsters.petAnchor(level, int(party.members().size()));
    SummonerScaling scaling;
    scaling.maw = mawPets(party);
    // The pets' own ruleset row: its level scale and skill percent (computePetNumbers).
    const SummonerPetRulesetRow &rules = pTable->rulesetRow(scaling.maw ? "maw" : "standard");
    scaling.anchorHp = (rulesAnchor ? rulesAnchor->hp : pTable->standardAnchor(monsterTable, level).hp)
        * rules.levelFactor(level);
    scaling.skillLevel = *skill;
    scaling.mastery = mastery;
    scaling.skillPercent = rules.skillPercent.value_or(pTable->skillPercent);
    scaling.personalityFactor = petStatFactor(*pTable, scaling.maw,
        GameMechanics::resolveCharacterDisplayedActualPrimaryStat(*pMember, uint32_t(EvtVariable::ActualPersonality),
            party.itemTable(), party.standardItemEnchantTable(), party.specialItemEnchantTable()));
    return scaling;
}

bool conjureTimedPets(Party &party, size_t memberIndex, PlayerId ownerPlayer, SummonedPetKind kind,
    const MonsterTable &monsterTable)
{
    const SummonerPetTable *pTable = party.summonerPetTable();
    Character *pMember = party.member(memberIndex);

    if (pTable == nullptr || pMember == nullptr
        || (kind != SummonedPetKind::Swarm && kind != SummonedPetKind::Champion))
    {
        return false;
    }

    const SummonedPetKind role = pMember->lastSummonedPetKind == SummonedPetKind::Fiend
        ? SummonedPetKind::Fiend : SummonedPetKind::Beast;
    const int16_t monsterId =
        kind == SummonedPetKind::Swarm ? pTable->lowestPoolMonster(role) : pTable->championMonster(role);
    const SummoningSpell::Numbers &numbers = SummoningSpell::numbers(mawPets(party));
    SummonedPet pet;
    pet.ownerMemberIndex = uint32_t(memberIndex);
    pet.ownerPlayer = ownerPlayer;
    pet.kind = kind;
    pet.role = role;
    pet.monsterId = monsterId;
    pet.remainingSeconds = kind == SummonedPetKind::Swarm ? numbers.swarmSeconds : numbers.championSeconds;

    if (monsterId == 0 || !computeSummonedPetNumbers(party, memberIndex, monsterTable, false, pet))
    {
        return false;
    }

    pet.currentHp = pet.maxHp;
    pet.hpToBody = true;
    std::vector<SummonedPet> &pets = party.summonedPets();
    std::erase_if(pets,
        [memberIndex, kind](const SummonedPet &other)
        {
            return other.ownerMemberIndex == memberIndex && other.kind == kind;
        });
    const uint32_t count = kind == SummonedPetKind::Swarm ? numbers.swarmCount : 1;

    for (uint32_t index = 0; index < count; ++index)
    {
        pets.push_back(pet);
    }

    return true;
}

size_t memberPetCap(const Party &party, size_t memberIndex, SkillMastery mastery)
{
    const size_t cap = summonerPetCap(mastery);
    const bool twinBond = mastery >= SkillMastery::Master
        && ownerTalent(party, uint32_t(memberIndex), MawSoloTalents::twinBond, false);
    return twinBond ? std::max<size_t>(cap, 2) : cap;
}

size_t memberPetCount(const Party &party, size_t memberIndex)
{
    const std::vector<SummonedPet> &pets = party.summonedPets();
    return size_t(std::count_if(pets.begin(), pets.end(), [memberIndex](const SummonedPet &pet)
        { return pet.ownerMemberIndex == memberIndex && isCalledPet(pet.kind); }));
}

int summonerPetHitDamage(Party &party, uint32_t sourceActorId, uint32_t targetActorId, int damage)
{
    if (damage <= 0 || party.summonedPets().empty() || !MawSoloTalents::commandTalentsApply(party))
    {
        return damage;
    }

    double scaled = damage;

    for (const SummonedPet &pet : party.summonedPets())
    {
        Character *pOwner = pet.bodyActorId != 0 ? party.member(pet.ownerMemberIndex) : nullptr;

        if (pOwner == nullptr)
        {
            continue;
        }

        if (pet.bodyActorId == sourceActorId)
        {
            scaled *= MawSoloTalents::petDamageDealtScale(*pOwner, targetActorId);
            MawSoloTalents::gainBondFromPetHit(*pOwner, false);
        }

        if (pet.bodyActorId == targetActorId)
        {
            scaled *= MawSoloTalents::petDamageTakenScale(*pOwner, pet.bulwarkSeconds > 0.0f);
            MawSoloTalents::gainBondFromPetHit(*pOwner, true);
        }
    }

    return std::max(0, int(std::lround(scaled)));
}

int summonerPetHitDamage(Party *pParty, std::span<const GameplayGuestBody> guests, uint32_t sourceActorId,
    uint32_t targetActorId, int damage)
{
    if (pParty != nullptr)
    {
        damage = summonerPetHitDamage(*pParty, sourceActorId, targetActorId, damage);
    }

    for (const GameplayGuestBody &guest : guests)
    {
        if (guest.pParty != nullptr && guest.pParty != pParty)
        {
            damage = summonerPetHitDamage(*guest.pParty, sourceActorId, targetActorId, damage);
        }
    }

    return damage;
}

bool petsReachActor(const IGameplayWorldRuntime &world, const Party &party, uint32_t actorId)
{
    const SummonerPetTable *pTable = party.summonerPetTable();
    std::optional<float> targetFootZ;

    for (size_t actorIndex = 0; actorIndex < world.mapActorCount() && pTable != nullptr; ++actorIndex)
    {
        GameplayRuntimeActorState state = {};

        if (world.actorRuntimeState(actorIndex, state) && state.actorId == actorId)
        {
            targetFootZ = state.preciseZ;
            break;
        }
    }

    if (!targetFootZ)
    {
        return true;
    }

    std::vector<GameplayPetBodyState> bodies;
    world.collectPetBodies(bodies);
    bool anyBody = false;

    for (const SummonedPet &pet : party.summonedPets())
    {
        const auto body = std::find_if(bodies.begin(), bodies.end(), [&pet](const GameplayPetBodyState &candidate)
            { return pet.bodyActorId != 0 && candidate.actorId == pet.bodyActorId && !candidate.dead; });

        if (body == bodies.end())
        {
            continue;
        }

        anyBody = true;
        const PetReach reach{.flies = body->flies, .ranged = petRole(pet) == SummonedPetKind::Fiend,
            .footZ = body->z, .height = body->height};

        if (petReaches(reach, *targetFootZ, pTable->meleeReachHeight))
        {
            return true;
        }
    }

    return !anyBody;
}

PetCommand resolvePetCommand(PetCommand pressed, PetMode current)
{
    if (pressed != PetCommand::Defend)
    {
        return pressed;
    }

    return current == PetMode::Defend ? PetCommand::Aggressive : PetCommand::Defend;
}

std::string applyPetCommand(Party &party, PetCommand command, std::optional<PetAttackTarget> target, bool indoor)
{
    std::vector<SummonedPet> &pets = party.summonedPets();
    const SummonerPetTable *pTable = party.summonerPetTable();

    if (pets.empty() || pTable == nullptr)
    {
        return Engine::tr("No pets");
    }

    switch (command)
    {
        case PetCommand::Attack:
            if (!target || target->actorId == 0)
            {
                return Engine::tr("No target for your pets");
            }

            if (!target->hostile)
            {
                return Engine::tr("Your pets fight only enemies");
            }

            if (target->distanceToParty > (indoor ? pTable->leashIndoor : pTable->leashOutdoor))
            {
                return Engine::tr("Too far for your pets");
            }

            if (!target->reachable)
            {
                return Engine::tr("Your Beast cannot reach it");
            }

            party.setPetAttackActorId(target->actorId);
            return Engine::tr("Pets: Attack");
        case PetCommand::Recall:
        {
            const float cooldown = party.petRecallCooldownSeconds();

            if (cooldown > 0.0f)
            {
                const std::string seconds = std::to_string(int(std::ceil(cooldown)));
                return Engine::tr("Recall ready in {seconds} s", {{"seconds", seconds}});
            }

            for (SummonedPet &pet : pets)
            {
                pet.recallRequested = true;
            }

            party.setPetAttackActorId(0);
            party.setPetRecallCooldownSeconds(pTable->recallCooldownSeconds);
            return Engine::tr("Pets: Recall");
        }
        case PetCommand::Stay:
            for (SummonedPet &pet : pets)
            {
                pet.hasStayPoint = false;
            }

            party.setPetMode(PetMode::Stay);
            party.setPetAttackActorId(0);
            return Engine::tr("Pets: Stay");
        case PetCommand::Follow:
            party.setPetMode(PetMode::Follow);
            party.setPetAttackActorId(0);
            return Engine::tr("Pets: Follow");
        case PetCommand::Aggressive:
            party.setPetMode(PetMode::Aggressive);
            party.setPetAttackActorId(0);
            return Engine::tr("Pets: Aggressive");
        case PetCommand::Defend:
        default:
            party.setPetMode(PetMode::Defend);
            party.setPetAttackActorId(0);
            return Engine::tr("Pets: Defend");
    }
}

void SummonerPetRuntime::update(
    IGameplayWorldRuntime &world,
    std::span<const SummonerPetParty> parties,
    float deltaSeconds)
{
    // pet_recall's cooldown runs on every game (a guest's shows its own refusals).
    for (const SummonerPetParty &entry : parties)
    {
        if (entry.pParty != nullptr)
        {
            entry.pParty->setPetRecallCooldownSeconds(
                std::max(0.0f, entry.pParty->petRecallCooldownSeconds() - deltaSeconds));
        }
    }

    if (world.replica())
    {
        followHostBodies(world, parties);
        return;
    }

    // Another map (or the map anew): every body is the old map's.
    const bool newWorld = m_pWorld != &world || m_mapName != world.mapName();

    if (newWorld)
    {
        m_pWorld = &world;
        m_mapName = world.mapName();
        m_watches.clear();
    }

    m_numbersCheckSeconds -= deltaSeconds;
    const bool checkNumbers = m_numbersCheckSeconds <= 0.0f;

    if (checkNumbers)
    {
        m_numbersCheckSeconds = NumbersCheckSeconds;
    }

    const MonsterTable *pMonsterTable = world.monsterTable();
    std::vector<GameplayPetBodyState> bodies;
    world.collectPetBodies(bodies);
    std::vector<uint32_t> claimed;

    for (const SummonerPetParty &entry : parties)
    {
        if (entry.pParty == nullptr)
        {
            continue;
        }

        Party &party = *entry.pParty;
        const SummonerPetTable *pTable = party.summonerPetTable();
        std::vector<SummonedPet> &pets = party.summonedPets();

        if (pets.empty())
        {
            party.setPetAttackActorId(0);
        }

        // The Attack command ends once a body says its target died, went or passed the leash.
        for (const GameplayPetBodyState &body : bodies)
        {
            if (body.attackEnded && body.attackActorId != 0 && body.attackActorId == party.petAttackActorId()
                && body.ownerPlayer == entry.player)
            {
                party.setPetAttackActorId(0);
            }
        }

        const bool indoor = world.isIndoorMap();
        const OwnerGround ground = ownerGround(world, entry.body);

        for (size_t petIndex = 0; petIndex < pets.size();)
        {
            SummonedPet &pet = pets[petIndex];

            if (newWorld)
            {
                pet.bodyActorId = 0;
                pet.targetActorId = 0;
                pet.hasStayPoint = false;
            }

            if (pTable == nullptr || party.member(pet.ownerMemberIndex) == nullptr)
            {
                pets.erase(pets.begin() + std::ptrdiff_t(petIndex));
                continue;
            }

            pet.ownerPlayer = entry.player;
            const auto body = std::find_if(bodies.begin(), bodies.end(),
                [&pet, &entry](const GameplayPetBodyState &candidate)
                {
                    return pet.bodyActorId != 0 && candidate.actorId == pet.bodyActorId && candidate.kind == pet.kind
                        && candidate.ownerPlayer == entry.player
                        && candidate.ownerMemberIndex == int32_t(pet.ownerMemberIndex);
                });

            // Its body died (or Last Stand gave it for its summoner, and it has no body to die): the pet ends, and its
            // kind waits for the cooldown (the corpse stays and fades).
            if ((body != bodies.end() && body->dead) || (body == bodies.end() && pet.killRequested))
            {
                if (body != bodies.end())
                {
                    claimed.push_back(body->actorId);
                }

                startPetCooldown(party, pet);
                pets.erase(pets.begin() + std::ptrdiff_t(petIndex));
                continue;
            }

            const bool pair = ownerHasPair(party, pet.ownerMemberIndex);

            if (pMonsterTable != nullptr && (body == bodies.end() || checkNumbers))
            {
                SummonedPet updated = pet;

                if (computeSummonedPetNumbers(party, pet.ownerMemberIndex, *pMonsterTable, pair, updated)
                    && (updated.maxHp != pet.maxHp || updated.damage != pet.damage
                        || updated.armorClass != pet.armorClass || updated.level != pet.level))
                {
                    updated.hpToBody = true;
                    pet = updated;
                }
            }

            // Its place among its summoner's pets: the side it keeps (two pets, two sides).
            uint32_t slot = 0;

            for (size_t other = 0; other < petIndex; ++other)
            {
                slot += pets[other].ownerMemberIndex == pet.ownerMemberIndex ? 1 : 0;
            }

            if (party.petMode() == PetMode::Stay && !pet.hasStayPoint && body != bodies.end())
            {
                pet.hasStayPoint = true;
                pet.stayX = body->x;
                pet.stayY = body->y;
                pet.stayZ = body->z;
            }

            const PetActorOrders orders = petOrders(*pTable, party, pet, entry.body, ground, slot, indoor);

            if (body == bodies.end())
            {
                // A walker called over water comes when there is ground beside the party.
                const MonsterTable::MonsterStatsEntry *pRow =
                    pMonsterTable != nullptr ? pMonsterTable->findStatsById(pet.monsterId) : nullptr;
                const std::optional<GameplayWorldPoint> place =
                    petPlaceBeside(world, orders, entry.body, pRow != nullptr && pRow->canFly);

                if (!place)
                {
                    ++petIndex;
                    continue;
                }

                GameplayPetBodyRequest request;
                request.kind = pet.kind;
                request.ownerPlayer = entry.player;
                request.ownerMemberIndex = pet.ownerMemberIndex;
                request.monsterId = pet.monsterId;
                request.numbers = petBodyNumbers(party, pet);
                request.currentHp = std::max(1, int(pet.currentHp));
                request.x = place->x;
                request.y = place->y;
                request.z = place->z;
                request.drawScale = pet.kind == SummonedPetKind::Champion
                    ? SummoningSpell::numbers(mawPets(party)).championScale : 0.0f;
                pet.wardToBody = true;
                const std::optional<uint32_t> actorId = world.spawnPetBody(request);
                pet.bodyActorId = actorId.value_or(0);
                pet.hpToBody = false;
                pet.recallRequested = false;

                if (actorId)
                {
                    claimed.push_back(*actorId);
                    world.updatePetBody(*actorId, orders, request.numbers, std::nullopt, bodyEffects(party, pet));
                }

                ++petIndex;
                continue;
            }

            claimed.push_back(body->actorId);
            const std::optional<int> hp = pet.hpToBody ? std::optional<int>(pet.currentHp) : std::nullopt;
            const bool wardFromBody = !pet.wardToBody;
            const bool damageToBody = pet.pendingDamage > 0;
            world.updatePetBody(body->actorId, orders, petBodyNumbers(party, pet), hp, bodyEffects(party, pet));

            // The body's HP and ward back to the record (a Spirit Link share sent now comes back next frame).
            if (!pet.hpToBody && !damageToBody)
            {
                pet.currentHp = std::min(body->currentHp, int(pet.maxHp));
            }

            if (wardFromBody && !damageToBody)
            {
                pet.wardHp = body->wardHp;
            }

            pet.hpToBody = false;
            pet.targetActorId = body->targetActorId;
            PetCatchUpWatch &watch = m_watches[body->actorId];

            // Recall: beside the summoner at once, without a target.
            if (pet.recallRequested)
            {
                pet.recallRequested = false;
                const std::optional<GameplayWorldPoint> place = petPlaceBeside(world, orders, entry.body, body->flies);

                if (place && world.movePetBody(body->actorId, place->x, place->y, place->z))
                {
                    pet.targetActorId = 0;
                    pet.hasStayPoint = false;
                    watch = PetCatchUpWatch{};
                }

                ++petIndex;
                continue;
            }

            // Catch-up: beyond its leash, or with no way to its spot, for stuck_seconds (never on Stay, nor while it
            // fights): beside the summoner with the summon's look. A walker waits while the party is over water.
            float spotX = 0.0f;
            float spotY = 0.0f;
            petHomePoint(orders, orders.role, {}, body->radius, spotX, spotY);
            PetCatchUpFacts facts;
            facts.distance = std::hypot(body->x - entry.body.x, body->y - entry.body.y);
            facts.height = std::abs(body->z - entry.body.footZ);
            facts.spotRange = std::hypot(spotX - entry.body.x, spotY - entry.body.y);
            facts.ownerAirborne = ground.airborne;
            facts.stay = party.petMode() == PetMode::Stay;
            facts.fighting = body->targetActorId != 0;
            facts.leash = orders.leash;
            facts.spotSlack = orders.followDistance;
            facts.teleportDistance = pTable->teleportDistance;
            facts.limitSeconds = pTable->stuckSeconds;
            facts.deltaSeconds = deltaSeconds;

            if (advancePetCatchUp(watch, facts))
            {
                const std::optional<GameplayWorldPoint> place = petPlaceBeside(world, orders, entry.body, body->flies);

                // movePetBody shows the pet's fade and summoning circle.
                if (place && world.movePetBody(body->actorId, place->x, place->y, place->z))
                {
                    pet.targetActorId = 0;
                    watch = PetCatchUpWatch{};
                }
            }

            ++petIndex;
        }
    }

    // Bodies no pet claims (a dismissed pet, one of a saved map state, one of a party gone) vanish; corpses stay.
    for (const GameplayPetBodyState &body : bodies)
    {
        if (!body.dead && std::find(claimed.begin(), claimed.end(), body.actorId) == claimed.end())
        {
            world.removePetBody(body.actorId);
            m_watches.erase(body.actorId);
        }
    }
}
}
