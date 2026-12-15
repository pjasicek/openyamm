#include "game/gameplay/SummoningSpellCasts.h"

#include "engine/Localization.h"
#include "game/gameplay/GameplayRuntimeInterfaces.h"
#include "game/gameplay/SummonerPetRuntime.h"
#include "game/party/Party.h"
#include "game/party/SpellCooldowns.h"
#include "game/party/SpellIds.h"
#include "game/party/SpellSchool.h"
#include "game/rules/GameRules.h"
#include "game/rules/SummoningSpellRules.h"
#include "game/rules/maw/MawSoloTalents.h"
#include "game/tables/MonsterTable.h"

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <limits>
#include <vector>

namespace OpenYAMM::Game
{
namespace
{
// A pet's body on the map: its record, actor and where it stands.
struct PetBody
{
    size_t petIndex = 0;
    size_t actorIndex = 0;
    uint32_t actorId = 0;
    float x = 0.0f;
    float y = 0.0f;
    float z = 0.0f;
    float height = 0.0f;
};

bool ownPet(const SummonedPet &pet, size_t memberIndex)
{
    return pet.ownerMemberIndex == memberIndex && pet.currentHp > 0 && !pet.killRequested;
}

bool hasOwnPet(const Party &party, size_t memberIndex, bool beastOnly)
{
    const std::vector<SummonedPet> &pets = party.summonedPets();
    return std::any_of(pets.begin(), pets.end(), [memberIndex, beastOnly](const SummonedPet &pet)
        { return ownPet(pet, memberIndex) && (!beastOnly || petRole(pet) == SummonedPetKind::Beast); });
}

// The living bodies of the caster's pets (a pet between maps or not yet placed has none).
std::vector<PetBody> ownPetBodies(const Party &party, const IGameplayWorldRuntime &world, size_t memberIndex)
{
    std::vector<PetBody> bodies;
    const std::vector<SummonedPet> &pets = party.summonedPets();

    for (size_t petIndex = 0; petIndex < pets.size(); ++petIndex)
    {
        const SummonedPet &pet = pets[petIndex];

        if (!ownPet(pet, memberIndex) || pet.bodyActorId == 0)
        {
            continue;
        }

        for (size_t actorIndex = 0; actorIndex < world.mapActorCount(); ++actorIndex)
        {
            GameplayRuntimeActorState actor = {};

            if (world.actorRuntimeState(actorIndex, actor) && actor.actorId == pet.bodyActorId)
            {
                if (!actor.isDead && !actor.isInvisible && actor.petKind != SummonedPetKind::None)
                {
                    bodies.push_back(PetBody{petIndex, actorIndex, actor.actorId, actor.preciseX, actor.preciseY,
                        actor.preciseZ, float(actor.height)});
                }

                break;
            }
        }
    }

    return bodies;
}

// The pet a Swap or a Sacrifice takes: the caster's pet it was aimed at, else its nearest.
std::optional<PetBody> chosenPetBody(const std::vector<PetBody> &bodies, const SummoningSpellCast &cast)
{
    if (bodies.empty())
    {
        return std::nullopt;
    }

    if (cast.targetActorIndex)
    {
        const auto aimed = std::find_if(bodies.begin(), bodies.end(),
            [&cast](const PetBody &body) { return body.actorIndex == *cast.targetActorIndex; });

        if (aimed != bodies.end())
        {
            return *aimed;
        }
    }

    return *std::min_element(bodies.begin(), bodies.end(), [&cast](const PetBody &left, const PetBody &right)
        {
            return std::hypot(left.x - cast.casterX, left.y - cast.casterY)
                < std::hypot(right.x - cast.casterX, right.y - cast.casterY);
        });
}

// Ward's and Mend's amount for a member at a skill and mastery: a share of the anchor HP, growing with the mastery by
// the pets' own steps (pets.yml mastery_step; Master: the share itself). 0 without the layer or the skill.
int anchoredSpellAmount(const Party &party, size_t memberIndex, int skillLevel, SkillMastery mastery,
    const MonsterTable &monsterTable, double share)
{
    const SummonerPetTable *pTable = party.summonerPetTable();
    const std::optional<SummonerScaling> scaling = summonerScaling(party, memberIndex, monsterTable);

    if (pTable == nullptr || !scaling)
    {
        return 0;
    }

    const double step = pTable->masteryStep[SummoningSpell::masteryIndex(mastery)];
    return SummoningSpell::anchoredAmount(share * step, scaling->anchorHp, skillLevel, scaling->skillPercent,
        scaling->statFactor);
}

int scaledAmount(const Party &party, IGameplayWorldRuntime &world, const SummoningSpellCast &cast, double share)
{
    const MonsterTable *pMonsterTable = world.monsterTable();
    return pMonsterTable != nullptr
        ? anchoredSpellAmount(party, cast.casterMemberIndex, int(cast.skillLevel), cast.skillMastery, *pMonsterTable,
              share)
        : 0;
}

// A creature the member would call now (Beast, Fiend, a Swarm minion or the champion), with its numbers; none without
// the monster or the numbers.
std::optional<SummonedPet> previewPet(const Party &party, size_t memberIndex, SummonedPetKind kind,
    SummonedPetKind role, int16_t monsterId, bool pair, const MonsterTable &monsterTable)
{
    if (monsterId == 0)
    {
        return std::nullopt;
    }

    SummonedPet pet;
    pet.ownerMemberIndex = uint32_t(memberIndex);
    pet.kind = kind;
    pet.role = role;
    pet.monsterId = monsterId;

    if (!computeSummonedPetNumbers(party, memberIndex, monsterTable, pair, pet))
    {
        return std::nullopt;
    }

    return pet;
}

std::string creatureName(const MonsterTable &monsterTable, int16_t monsterId)
{
    const MonsterTable::MonsterStatsEntry *pStats = monsterTable.findStatsById(monsterId);
    return pStats != nullptr ? Engine::localize(pStats->name) : std::string();
}

// Seconds as the spellbook shows them: whole, else to a tenth.
std::string secondsText(float seconds)
{
    const float tenths = std::round(seconds * 10.0f);
    char text[32] = {};
    std::snprintf(text, sizeof(text), std::fmod(tenths, 10.0f) == 0.0f ? "%.0f" : "%.1f", tenths / 10.0f);
    return text;
}

void showOnPets(IGameplayWorldRuntime &world, const std::vector<PetBody> &bodies, uint32_t spellId)
{
    for (const PetBody &body : bodies)
    {
        world.showActorSpellBuff(body.actorIndex, spellId);
    }
}

bool mawNumbers(const Party &party)
{
    return party.rules().monsters.petRulesetRow() == "maw";
}

// The caster, when a solo Summoner's Command path talents apply to it (MAW's solo run).
const Character *commandCaster(const Party &party, const SummoningSpellCast &cast)
{
    return MawSoloTalents::commandTalentsApply(party) ? party.member(cast.casterMemberIndex) : nullptr;
}

void tauntAround(Party &party, IGameplayWorldRuntime &world, const SummoningSpellCast &cast,
    const std::vector<PetBody> &beasts)
{
    const SummoningSpell::Numbers &numbers = SummoningSpell::numbers(mawNumbers(party));
    const MonsterTable *pMonsterTable = world.monsterTable();
    const SpellRules &spellRules = party.rules().spells;
    // A solo Summoner's Iron Hide makes the taunt last longer.
    const Character *pCommander = commandCaster(party, cast);
    const float ironHide = pCommander != nullptr ? MawSoloTalents::ironHideSeconds(*pCommander) : 0.0f;
    // Each hostile monster in reach of a Beast attacks its nearest one.
    std::vector<std::pair<size_t, uint32_t>> taunts;
    std::vector<float> nearest;

    for (const PetBody &beast : beasts)
    {
        const std::vector<size_t> around = world.collectMapActorIndicesWithinRadius(beast.x, beast.y,
            beast.z + beast.height * 0.5f, numbers.bulwarkRadius, false, beast.x, beast.y, beast.z);

        for (const size_t actorIndex : around)
        {
            GameplayRuntimeActorState actor = {};

            if (!world.actorRuntimeState(actorIndex, actor) || actor.isDead || !actor.hostileToParty
                || actor.petKind != SummonedPetKind::None || actor.summonerMemberIndex >= 0)
            {
                continue;
            }

            const float distance = std::hypot(actor.preciseX - beast.x, actor.preciseY - beast.y);
            const auto found = std::find_if(taunts.begin(), taunts.end(),
                [actorIndex](const std::pair<size_t, uint32_t> &taunt) { return taunt.first == actorIndex; });

            if (found == taunts.end())
            {
                taunts.emplace_back(actorIndex, beast.actorId);
                nearest.push_back(distance);
            }
            else if (distance < nearest[size_t(found - taunts.begin())])
            {
                found->second = beast.actorId;
                nearest[size_t(found - taunts.begin())] = distance;
            }
        }
    }

    for (const auto &[actorIndex, beastActorId] : taunts)
    {
        GameplayRuntimeActorState actor = {};
        world.actorRuntimeState(actorIndex, actor);
        const MonsterModifierSet *pModifiers =
            pMonsterTable != nullptr ? pMonsterTable->findModifiers(actor.monsterId) : nullptr;
        const bool boss = (pModifiers != nullptr && pModifiers->boss) || actor.rulesetFacts.bossAffix != 0
            || spellRules.ignoresCrowdControl(actor.rulesetFacts);
        GameplayActorArcaneEffect taunt = {};
        taunt.kind = GameplayActorArcaneEffectKind::Taunt;
        taunt.seconds = SummoningSpell::bulwarkSeconds(numbers, cast.skillMastery, boss) + ironHide;
        taunt.sourceActorId = beastActorId;
        world.applyActorArcaneEffect(actorIndex, taunt);
    }

    // The Beasts taunt as long as an ordinary monster's taunt lasts (Iron Hide's cut while it runs).
    std::vector<SummonedPet> &pets = party.summonedPets();

    for (const PetBody &beast : beasts)
    {
        pets[beast.petIndex].bulwarkSeconds = SummoningSpell::bulwarkSeconds(numbers, cast.skillMastery, false)
            + ironHide;
    }
}

SummoningCastResult sacrifice(Party &party, IGameplayWorldRuntime &world, const SummoningSpellCast &cast)
{
    const std::optional<PetBody> body = chosenPetBody(ownPetBodies(party, world, cast.casterMemberIndex), cast);

    if (!body)
    {
        return {.succeeded = false, .failure = Engine::tr("Your pet is not here")};
    }

    std::vector<SummonedPet> &pets = party.summonedPets();
    const SummonedPet pet = pets[body->petIndex];
    const SummoningSpell::Numbers &numbers = SummoningSpell::numbers(mawNumbers(party));
    const int damage = SummoningSpell::sacrificeDamage(numbers, cast.skillMastery, pet.currentHp + pet.wardHp);
    const std::vector<size_t> around = world.collectMapActorIndicesWithinRadius(body->x, body->y,
        body->z + body->height * 0.5f, numbers.sacrificeRadius, true, body->x, body->y, body->z + body->height * 0.5f);

    bool killed = false;

    for (const size_t actorIndex : around)
    {
        GameplayRuntimeActorState actor = {};

        if (actorIndex == body->actorIndex || !world.actorRuntimeState(actorIndex, actor) || actor.isDead
            || !actor.hostileToParty || actor.petKind != SummonedPetKind::None)
        {
            continue;
        }

        world.applyPartySpellToActor(actorIndex, cast.spellId, cast.skillLevel, cast.skillMastery, damage, body->x,
            body->y, body->z, uint32_t(cast.casterMemberIndex), false);
        killed = killed || (world.actorRuntimeState(actorIndex, actor) && (actor.isDead || actor.currentHp <= 0));
    }

    world.spawnSpellAreaVisual(cast.spellId, body->x, body->y, body->z, 0.0f);
    world.removePetBody(body->actorId, false);
    pets.erase(pets.begin() + std::ptrdiff_t(body->petIndex));

    // The pet's kind may be called again at once.
    if (Character *pCaster = party.member(cast.casterMemberIndex); pCaster != nullptr && isCalledPet(pet.kind))
    {
        clearSpellCooldown(*pCaster, summonSpellForPetKind(pet.kind));
    }

    // A solo Summoner's Bloodied Pact: a blast that kills leaves Sacrifice Ally ready again.
    const Character *pCommander = commandCaster(party, cast);
    const bool reset = killed && pCommander != nullptr && MawSoloTalents::bloodiedPact(*pCommander);
    return {.succeeded = true, .cooldownReset = reset};
}
}

std::optional<std::string> summoningCastRefusal(const Party &party, const SummoningSpellCast &cast)
{
    const Character *pCaster = party.member(cast.casterMemberIndex);

    if (pCaster == nullptr)
    {
        return Engine::tr("The summoning fails");
    }

    switch (spellIdFromValue(cast.spellId))
    {
        case SpellId::SummonWardAlly:
        case SpellId::SummonMendAlly:
        case SpellId::SummonEmpowerAlly:
        case SpellId::SummonSwap:
        case SpellId::SummonSpiritLink:
        case SpellId::SummonSacrificeAlly:
            if (!hasOwnPet(party, cast.casterMemberIndex, false))
            {
                return Engine::tr("You have no pet");
            }

            return std::nullopt;
        case SpellId::SummonBulwark:
            if (!hasOwnPet(party, cast.casterMemberIndex, true))
            {
                return Engine::tr("Bulwark needs a Beast");
            }

            return std::nullopt;
        case SpellId::SummonGreaterSummoning:
            if (pCaster->greaterSummoningSpent)
            {
                return Engine::tr("Greater Summoning is spent until you rest");
            }

            return std::nullopt;
        case SpellId::SummonConjureSwarm:
            return std::nullopt;
        default:
            return Engine::tr("The summoning fails");
    }
}

bool summoningOrderDue(const Party &party, size_t memberIndex, uint32_t spellId, float &lowestPetHealth)
{
    const Character *pCaster = party.member(memberIndex);
    if (!pCaster)
    {
        return false;
    }

    if (isSummonerPetSpell(spellId))
    {
        const CharacterSkill *pSkill = pCaster->findSkill("Summoning");
        return pSkill && canSummonPet(party, memberIndex, pSkill->mastery, summonedPetKindForSpell(spellId), true);
    }

    const SpellId spell = spellIdFromValue(spellId);
    if (spell == SpellId::SummonMendAlly || spell == SpellId::SummonWardAlly || spell == SpellId::SummonEmpowerAlly)
    {
        lowestPetHealth = 1.0f;
        bool due = false;
        for (const SummonedPet &pet : party.summonedPets())
        {
            if (!ownPet(pet, memberIndex) || pet.maxHp <= 0)
            {
                continue;
            }

            lowestPetHealth = std::min(lowestPetHealth, float(pet.currentHp) / float(pet.maxHp));
            due |= spell == SpellId::SummonMendAlly ? pet.currentHp < pet.maxHp
                : spell == SpellId::SummonWardAlly ? pet.wardHp <= 0 || pet.wardSeconds <= 0.0f
                                                   : pet.empowerSeconds <= 0.0f;
        }
        return due;
    }

    return (spell != SpellId::SummonSpiritLink || pCaster->spiritLinkSeconds <= 0.0f)
        && !summoningCastRefusal(party, {.spellId = spellId, .casterMemberIndex = memberIndex});
}

SummoningCastResult castSummoningSpell(Party &party, IGameplayWorldRuntime &world, const SummoningSpellCast &cast)
{
    if (const std::optional<std::string> refusal = summoningCastRefusal(party, cast))
    {
        return {.succeeded = false, .failure = *refusal};
    }

    // A co-op guest's trial cast (its replica of the host's map, whose pets' bodies only the host knows): the records
    // allow it, and the host carries it out (PlayerCommands::castSpellAsGuest).
    if (world.replica())
    {
        return {.succeeded = true};
    }

    const SummoningSpell::Numbers &numbers = SummoningSpell::numbers(mawNumbers(party));
    std::vector<SummonedPet> &pets = party.summonedPets();
    Character &caster = *party.member(cast.casterMemberIndex);
    const SpellId spellId = spellIdFromValue(cast.spellId);

    switch (spellId)
    {
        case SpellId::SummonWardAlly:
        {
            const int amount = scaledAmount(party, world, cast, numbers.wardShare);

            for (SummonedPet &pet : pets)
            {
                if (ownPet(pet, cast.casterMemberIndex))
                {
                    pet.wardHp = std::max(pet.wardHp, amount);
                    pet.wardSeconds = numbers.wardSeconds;
                    pet.wardToBody = true;
                }
            }

            showOnPets(world, ownPetBodies(party, world, cast.casterMemberIndex), cast.spellId);
            return {.succeeded = true};
        }
        case SpellId::SummonMendAlly:
        {
            const int amount = scaledAmount(party, world, cast, numbers.mendShare);
            const std::vector<PetBody> bodies = ownPetBodies(party, world, cast.casterMemberIndex);

            for (size_t petIndex = 0; petIndex < pets.size(); ++petIndex)
            {
                SummonedPet &pet = pets[petIndex];

                if (!ownPet(pet, cast.casterMemberIndex))
                {
                    continue;
                }

                const auto body = std::find_if(bodies.begin(), bodies.end(),
                    [petIndex](const PetBody &candidate) { return candidate.petIndex == petIndex; });

                // A body heals in the world (its HP comes back to the record); a pet without one on its record.
                if (body == bodies.end() || !world.healMapActor(body->actorIndex, amount))
                {
                    pet.currentHp = std::min(pet.maxHp, pet.currentHp + amount);
                    pet.hpToBody = true;
                }
            }

            showOnPets(world, bodies, cast.spellId);
            return {.succeeded = true};
        }
        case SpellId::SummonEmpowerAlly:
        {
            const float seconds = SummoningSpell::empowerSeconds(numbers, int(cast.skillLevel));
            const int percent = SummoningSpell::empowerDamagePercent(numbers, cast.skillMastery);

            for (SummonedPet &pet : pets)
            {
                if (ownPet(pet, cast.casterMemberIndex))
                {
                    pet.empowerSeconds = seconds;
                    pet.empowerPercent = percent;
                }
            }

            showOnPets(world, ownPetBodies(party, world, cast.casterMemberIndex), cast.spellId);
            return {.succeeded = true};
        }
        case SpellId::SummonSwap:
        {
            const std::optional<PetBody> body =
                chosenPetBody(ownPetBodies(party, world, cast.casterMemberIndex), cast);

            if (!body)
            {
                return {.succeeded = false, .failure = Engine::tr("Your pet is not here")};
            }

            // A walking pet takes a flying party's place on the floor under it: not on water (CLASSES.md "Flying and
            // water").
            const MonsterTable *pMonsterTable = world.monsterTable();
            const MonsterTable::MonsterStatsEntry *pRow = pMonsterTable != nullptr
                ? pMonsterTable->findStatsById(pets[body->petIndex].monsterId) : nullptr;

            if ((pRow == nullptr || !pRow->canFly)
                && !world.walkerFloorHeight(world.partyX(), world.partyY(), world.partyFootZ()))
            {
                return {.succeeded = false, .failure = Engine::tr("There is no room to swap")};
            }

            if (!world.swapActorPlaces(body->actorIndex, std::nullopt))
            {
                return {.succeeded = false, .failure = Engine::tr("There is no room to swap")};
            }

            // On Stay it holds its new place (SummonerPetRuntime takes it where it stands).
            pets[body->petIndex].hasStayPoint = false;
            pets[body->petIndex].move.reset();
            pets[body->petIndex].interceptedBy = 0;

            world.spawnSpellAreaVisual(cast.spellId, cast.casterX, cast.casterY, cast.casterZ, 0.0f);
            world.spawnSpellAreaVisual(cast.spellId, body->x, body->y, body->z, 0.0f);
            return {.succeeded = true};
        }
        case SpellId::SummonSpiritLink:
            caster.spiritLinkSeconds = numbers.spiritLinkSeconds;
            // A solo Summoner's Kinship adds to the share.
            caster.spiritLinkPercent = SummoningSpell::spiritLinkPercent(numbers, cast.skillMastery)
                + (commandCaster(party, cast) != nullptr ? int(std::lround(MawSoloTalents::kinshipPercent(caster))) : 0);
            showOnPets(world, ownPetBodies(party, world, cast.casterMemberIndex), cast.spellId);
            return {.succeeded = true};
        case SpellId::SummonBulwark:
        {
            std::vector<PetBody> beasts = ownPetBodies(party, world, cast.casterMemberIndex);
            std::erase_if(beasts,
                [&pets](const PetBody &body) { return petRole(pets[body.petIndex]) != SummonedPetKind::Beast; });

            if (beasts.empty())
            {
                return {.succeeded = false, .failure = Engine::tr("Your pet is not here")};
            }

            tauntAround(party, world, cast, beasts);

            for (const PetBody &beast : beasts)
            {
                world.spawnSpellAreaVisual(cast.spellId, beast.x, beast.y, beast.z, 0.0f);
            }

            return {.succeeded = true};
        }
        case SpellId::SummonSacrificeAlly:
            return sacrifice(party, world, cast);
        case SpellId::SummonConjureSwarm:
        case SpellId::SummonGreaterSummoning:
        {
            const MonsterTable *pMonsterTable = world.monsterTable();
            const SummonedPetKind kind =
                spellId == SpellId::SummonConjureSwarm ? SummonedPetKind::Swarm : SummonedPetKind::Champion;

            if (pMonsterTable == nullptr
                || !conjureTimedPets(party, cast.casterMemberIndex, LocalPlayer, kind, *pMonsterTable))
            {
                return {.succeeded = false, .failure = Engine::tr("The summoning fails")};
            }

            if (kind == SummonedPetKind::Champion)
            {
                party.member(cast.casterMemberIndex)->greaterSummoningSpent = true;
            }

            world.spawnSpellAreaVisual(cast.spellId, cast.casterX, cast.casterY, cast.casterZ, 0.0f);
            return {.succeeded = true};
        }
        default:
            return {.succeeded = false, .failure = Engine::tr("The summoning fails")};
    }
}

std::string summoningReservationText(const Party &party, uint32_t spellId)
{
    const SummonerPetTable *pTable = party.summonerPetTable();
    if (!pTable || !isSummonerPetSpell(spellId))
    {
        return {};
    }

    const double percent = pTable->rulesetRow(party.rules().monsters.petRulesetRow()).reservePercent;
    return percent > 0 ? Engine::tr("{percent}%", {{"percent", int64_t(std::lround(percent))}}) : std::string{};
}

std::string summoningSpellPreview(
    const Party &party,
    size_t memberIndex,
    uint32_t spellId,
    const MonsterTable &monsterTable)
{
    const SummonerPetTable *pTable = party.summonerPetTable();
    const Character *pMember = party.member(memberIndex);
    const std::optional<SummonerScaling> scaling = summonerScaling(party, memberIndex, monsterTable);

    if (pTable == nullptr || pMember == nullptr || !scaling)
    {
        return {};
    }

    const SkillMastery mastery = scaling->mastery;
    const int skill = scaling->skillLevel;
    const SummoningSpell::Numbers &numbers = SummoningSpell::numbers(scaling->maw);
    // A creature's HP, blow and armour.
    const auto stats = [&party](const SummonedPet &pet)
    {
        const PetBodyNumbers body = petBodyNumbers(party, pet);
        return Engine::tr("{hp} HP, {damage} damage a blow, armour {armour}",
            {{"hp", int64_t(body.maxHp)}, {"damage", int64_t(body.damage)}, {"armour", int64_t(body.armorClass)}});
    };

    switch (SpellId(spellId))
    {
        case SpellId::SummonBeast:
        case SpellId::SummonFiend:
        {
            const SummonedPetKind kind = summonedPetKindForSpell(spellId);
            const int16_t monsterId = pTable->poolMonster(kind, mastery);
            const std::optional<SummonedPet> pet =
                previewPet(party, memberIndex, kind, kind, monsterId, false, monsterTable);

            if (!pet)
            {
                return {};
            }

            // The resistance the mastery adds, when it adds any (Novice: none).
            const int resistance = pTable->resistanceBonus(party.rules().monsters.petRulesetRow(), mastery);
            std::string line = resistance > 0
                ? Engine::tr("{creature}: {stats}; resistances +{resistance}.",
                      {{"creature", creatureName(monsterTable, monsterId)}, {"stats", stats(*pet)},
                          {"resistance", int64_t(resistance)}})
                : Engine::tr("{creature}: {stats}.",
                      {{"creature", creatureName(monsterTable, monsterId)}, {"stats", stats(*pet)}});

            line += "\n" + Engine::tr("Monster damage reduced by {percent} %. Regenerates {hp} HP every 10 s.",
                {{"percent", int64_t(pet->protectionPercent)}, {"hp", int64_t(std::lround(10 * pet->regenPerSecond))}});

            if (summonerPetCap(mastery) >= 2)
            {
                if (const std::optional<SummonedPet> pairPet =
                        previewPet(party, memberIndex, kind, kind, monsterId, true, monsterTable))
                {
                    line += "\n" + Engine::tr("In a pair, {hp} HP and {damage} damage a blow.",
                        {{"hp", int64_t(pairPet->maxHp)}, {"damage", int64_t(petBodyNumbers(party, *pairPet).damage)}});
                }
            }

            return line;
        }
        case SpellId::SummonWardAlly:
            return Engine::tr("Ward: {amount} HP on each creature for {seconds} s.",
                {{"amount", int64_t(anchoredSpellAmount(party, memberIndex, skill, mastery, monsterTable,
                      numbers.wardShare))},
                    {"seconds", secondsText(numbers.wardSeconds)}});
        case SpellId::SummonMendAlly:
            return Engine::tr("Heals each creature {amount} HP.",
                {{"amount", int64_t(anchoredSpellAmount(party, memberIndex, skill, mastery, monsterTable,
                      numbers.mendShare))}});
        case SpellId::SummonEmpowerAlly:
            return Engine::tr("Blows {percent} % stronger and attacks faster for {seconds} s.",
                {{"percent", int64_t(SummoningSpell::empowerDamagePercent(numbers, mastery))},
                    {"seconds", secondsText(SummoningSpell::empowerSeconds(numbers, skill))}});
        case SpellId::SummonSpiritLink:
            return Engine::tr("{percent} % of the damage the summoner takes goes to a creature, for {seconds} s.",
                {{"percent", int64_t(SummoningSpell::spiritLinkPercent(numbers, mastery))},
                    {"seconds", secondsText(numbers.spiritLinkSeconds)}});
        case SpellId::SummonBulwark:
            return Engine::tr("Monsters around attack the beasts for {seconds} s, a boss for {boss} s.",
                {{"seconds", secondsText(SummoningSpell::bulwarkSeconds(numbers, mastery, false))},
                    {"boss", secondsText(SummoningSpell::bulwarkSeconds(numbers, mastery, true))}});
        case SpellId::SummonSacrificeAlly:
        {
            const int percent = int(std::lround(
                numbers.sacrificeShare[SummoningSpell::masteryIndex(mastery)] * 100.0));
            const std::vector<SummonedPet> &pets = party.summonedPets();
            const auto own = std::find_if(pets.begin(), pets.end(), [memberIndex](const SummonedPet &pet)
                { return ownPet(pet, memberIndex) && isCalledPet(pet.kind); });

            if (own == pets.end())
            {
                return Engine::tr("A blast of {percent} % of the creature's health and ward.",
                    {{"percent", int64_t(percent)}});
            }

            return Engine::tr("{creature}'s blast now: {damage} damage ({percent} % of its health and ward).",
                {{"creature", creatureName(monsterTable, own->monsterId)},
                    {"damage", int64_t(SummoningSpell::sacrificeDamage(numbers, mastery,
                        own->currentHp + own->wardHp))},
                    {"percent", int64_t(percent)}});
        }
        case SpellId::SummonConjureSwarm:
        case SpellId::SummonGreaterSummoning:
        {
            const bool swarm = SpellId(spellId) == SpellId::SummonConjureSwarm;
            const SummonedPetKind kind = swarm ? SummonedPetKind::Swarm : SummonedPetKind::Champion;
            const SummonedPetKind role = pMember->lastSummonedPetKind == SummonedPetKind::Fiend
                ? SummonedPetKind::Fiend : SummonedPetKind::Beast;
            const int16_t monsterId = swarm ? pTable->lowestPoolMonster(role) : pTable->championMonster(role);
            const std::optional<SummonedPet> pet =
                previewPet(party, memberIndex, kind, role, monsterId, false, monsterTable);

            if (!pet)
            {
                return {};
            }

            return swarm
                ? Engine::tr("{count} x {creature} for {seconds} s: {stats} each.",
                      {{"count", int64_t(numbers.swarmCount)}, {"creature", creatureName(monsterTable, monsterId)},
                          {"seconds", secondsText(numbers.swarmSeconds)}, {"stats", stats(*pet)}})
                : Engine::tr("{creature} for {seconds} s: {stats}.",
                      {{"creature", creatureName(monsterTable, monsterId)},
                          {"seconds", secondsText(numbers.championSeconds)}, {"stats", stats(*pet)}});
        }
        default:
            return {};
    }
}
}
