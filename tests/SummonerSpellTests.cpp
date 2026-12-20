#include "doctest/doctest.h"

#include "game/coop/CoopCharacter.h"
#include "game/gameplay/GameplayActorService.h"
#include "game/gameplay/GameplayRuntimeInterfaces.h"
#include "game/gameplay/SummonerPetRules.h"
#include "game/gameplay/SummonerPetRuntime.h"
#include "game/gameplay/SummoningSpellCasts.h"
#include "game/maps/SaveGame.h"
#include "game/party/Party.h"
#include "game/party/SpellCooldowns.h"
#include "game/party/SpellIds.h"
#include "game/party/SummonerPets.h"
#include "game/rules/GameRules.h"
#include "game/rules/SummoningSpellRules.h"
#include "game/rules/maw/MawRules.h"
#include "tests/PartySpellTestHarness.h"
#include "tests/RegressionGameData.h"
#include "tests/SummonerTestTables.h"
#include "tests/TestTempPath.h"

#include <cmath>
#include <filesystem>
#include <fstream>
#include <optional>
#include <sstream>
#include <string>
#include <vector>

// The Summoning spells beyond the two summons (devdocs/plans/summoner_implementation/PHASE3_SPELLS.md): their numbers
// under Standard and MAW, the timed pets (Conjure Swarm, Greater Summoning), the records' wards, Empower and Spirit
// Link, the refusals, Bulwark, Swap and Sacrifice Ally on a world, the saved state and the co-op merge.
namespace
{
using namespace OpenYAMM::Game;
namespace Spell = OpenYAMM::Game::SummoningSpell;

const OpenYAMM::Tests::RegressionGameData &gameData()
{
    REQUIRE_MESSAGE(
        OpenYAMM::Tests::regressionGameDataLoaded(),
        OpenYAMM::Tests::regressionGameDataFailure().c_str());
    return OpenYAMM::Tests::regressionGameData();
}

const MonsterTable &spellMonsters()
{
    static const MonsterTable monsters = []()
    {
        MonsterTable table;
        REQUIRE(table.loadEntriesFromRows(OpenYAMM::Tests::summonerMonsterTableRows("monster_descriptors.txt")));
        REQUIRE(table.loadStatsFromRows(OpenYAMM::Tests::summonerMonsterTableRows("monster_data.txt")));
        return table;
    }();
    return monsters;
}

const SummonerPetTable &spellPetTable()
{
    static const std::optional<SummonerPetTable> table = []()
    {
        std::ifstream file(
            std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/engine/layers/summoner/pets.yml");
        std::stringstream text;
        text << file.rdbuf();
        std::string error;
        std::optional<SummonerPetTable> parsed = SummonerPetTable::parse(text.str(), error);
        REQUIRE_MESSAGE(parsed.has_value(), error);
        return parsed;
    }();
    return *table;
}

Party spellParty(SkillMastery mastery, const GameRules *pRules = nullptr)
{
    Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData());
    party.setRules(pRules);
    party.setSummonerPetTable(&spellPetTable());
    Character &member = *party.member(0);
    member.className = "Summoner";
    member.level = 30;
    member.intellect = 40;
    member.personality = 30;
    member.maxSpellPoints = 200;
    member.spellPoints = 200;
    member.maxHealth = 100;
    member.health = 100;
    member.skills["Summoning"] = CharacterSkill{.name = "Summoning", .level = 10, .mastery = mastery};
    return party;
}

size_t countKind(const Party &party, SummonedPetKind kind)
{
    return size_t(std::count_if(party.summonedPets().begin(), party.summonedPets().end(),
        [kind](const SummonedPet &pet) { return pet.kind == kind; }));
}

// A pet record of the party's first member with numbers for the mastery's pool monster, alone (no pair).
SummonedPet referencePet(SkillMastery mastery, SummonedPetKind kind, int16_t monsterId, const GameRules *pRules)
{
    const Party party = spellParty(mastery, pRules);
    SummonedPet pet;
    pet.kind = kind;
    pet.monsterId = monsterId;
    REQUIRE(computeSummonedPetNumbers(party, 0, spellMonsters(), false, pet));
    return pet;
}

// The spell harness's world with the calls Bulwark, Swap, Sacrifice and Mend make, kept for the checks.
class SummoningTestWorld : public OpenYAMM::Tests::PartySpellTestWorldRuntime
{
public:
    bool healMapActor(size_t actorIndex, int amount) override
    {
        heals.emplace_back(actorIndex, amount);
        return true;
    }

    bool applyActorArcaneEffect(size_t actorIndex, const GameplayActorArcaneEffect &effect) override
    {
        effects.emplace_back(actorIndex, effect);
        return true;
    }

    // Flat dry ground everywhere (Swap refuses a walking pet's swap over water).
    std::optional<float> walkerFloorHeight(float, float, float z) const override
    {
        return z;
    }

    bool removePetBody(uint32_t actorId, bool) override
    {
        removedBodies.push_back(actorId);
        return true;
    }

    bool swapActorPlaces(size_t actorIndex, std::optional<size_t> otherActorIndex) override
    {
        swaps.push_back(actorIndex);
        return !otherActorIndex && swapAllowed;
    }

    void showActorSpellBuff(size_t actorIndex, uint32_t spellId) override
    {
        buffLooks.emplace_back(actorIndex, spellId);
    }

    bool replica() const override
    {
        return replicaWorld;
    }

    std::vector<std::pair<size_t, int>> heals;
    std::vector<std::pair<size_t, GameplayActorArcaneEffect>> effects;
    std::vector<uint32_t> removedBodies;
    std::vector<size_t> swaps;
    std::vector<std::pair<size_t, uint32_t>> buffLooks;
    bool swapAllowed = true;
    bool replicaWorld = false;
};

// A body on the test world for the party's pet at petIndex.
size_t addPetBody(SummoningTestWorld &world, Party &party, size_t petIndex, uint32_t actorId, float x, float y)
{
    GameplayRuntimeActorState actor;
    actor.actorId = actorId;
    actor.petKind = party.summonedPets()[petIndex].kind;
    actor.summonerMemberIndex = int32_t(party.summonedPets()[petIndex].ownerMemberIndex);
    actor.preciseX = x;
    actor.preciseY = y;
    actor.currentHp = party.summonedPets()[petIndex].currentHp;
    actor.maxHp = party.summonedPets()[petIndex].maxHp;
    party.summonedPets()[petIndex].bodyActorId = actorId;
    return world.addActor(actor);
}

size_t addMonster(SummoningTestWorld &world, uint32_t actorId, float x, float y, bool boss = false)
{
    GameplayRuntimeActorState actor;
    actor.actorId = actorId;
    actor.monsterId = 85;
    actor.hostileToParty = true;
    actor.preciseX = x;
    actor.preciseY = y;
    actor.currentHp = 50;
    actor.maxHp = 50;
    actor.rulesetFacts.bossAffix = boss ? 1 : 0;
    return world.addActor(actor);
}

SummoningSpellCast castOf(SpellId spellId, SkillMastery mastery, uint32_t skillLevel = 10)
{
    return SummoningSpellCast{.spellId = spellIdValue(spellId), .casterMemberIndex = 0, .skillLevel = skillLevel,
        .skillMastery = mastery};
}
}

TEST_CASE("Summoning spell numbers: Standard's and MAW's blocks and the pure rules on them")
{
    const Spell::Numbers &standard = Spell::numbers(false);
    const Spell::Numbers &maw = Spell::numbers(true);
    CHECK_EQ(standard.wardShare, doctest::Approx(0.85));
    CHECK_EQ(standard.wardSeconds, doctest::Approx(30.0f));
    CHECK_EQ(standard.mendShare, doctest::Approx(1.6));
    CHECK_EQ(standard.spiritLinkSeconds, doctest::Approx(60.0f));
    CHECK_EQ(standard.bulwarkRadius, doctest::Approx(768.0f));
    CHECK_EQ(standard.sacrificeRadius, doctest::Approx(512.0f));
    CHECK_EQ(standard.swarmCount, 3u);
    CHECK_EQ(standard.swarmSeconds, doctest::Approx(20.0f));
    CHECK_EQ(standard.swarmShare, doctest::Approx(0.4));
    CHECK_EQ(standard.championSeconds, doctest::Approx(30.0f));
    CHECK_EQ(standard.championShare, doctest::Approx(2.0));
    CHECK_EQ(standard.championScale, doctest::Approx(1.5f));

    // Mastery index: None counts as Novice.
    CHECK_EQ(Spell::masteryIndex(SkillMastery::None), 0u);
    CHECK_EQ(Spell::masteryIndex(SkillMastery::Normal), 0u);
    CHECK_EQ(Spell::masteryIndex(SkillMastery::Expert), 1u);
    CHECK_EQ(Spell::masteryIndex(SkillMastery::Master), 2u);
    CHECK_EQ(Spell::masteryIndex(SkillMastery::Grandmaster), 3u);

    // An amount: share x anchor x (1 + skill x percent / 100) x Personality, at least 1.
    CHECK_EQ(Spell::anchoredAmount(0.4, 100.0, 10, 2.0, 1.5), 72);
    CHECK_EQ(Spell::anchoredAmount(0.4, 100.0, 0, 2.0, 1.0), 40);
    CHECK_EQ(Spell::anchoredAmount(0.4, 0.0, 10, 2.0, 1.0), 1);
    CHECK_EQ(Spell::anchoredAmount(0.6, 200.0, -5, 2.0, 1.0), 120);

    // Empower Ally: 30 s and a second a skill point; +20/20/30/40 %.
    CHECK_EQ(Spell::empowerSeconds(standard, 10), doctest::Approx(40.0f));
    CHECK_EQ(Spell::empowerSeconds(standard, -3), doctest::Approx(30.0f));
    CHECK_EQ(Spell::empowerDamagePercent(standard, SkillMastery::Expert), 20);
    CHECK_EQ(Spell::empowerDamagePercent(standard, SkillMastery::Master), 30);
    CHECK_EQ(Spell::empowerDamagePercent(standard, SkillMastery::Grandmaster), 40);
    CHECK_EQ(Spell::empoweredDamage(10, 40), 14);
    CHECK_EQ(Spell::empoweredDamage(1, 20), 1);
    CHECK_EQ(Spell::empoweredDamage(10, 0), 10);

    // Spirit Link: 30 % (Grandmaster 40 %) under Standard, 25 % (35 %) under MAW; never more than the pet can take.
    CHECK_EQ(Spell::spiritLinkPercent(standard, SkillMastery::Master), 30);
    CHECK_EQ(Spell::spiritLinkPercent(standard, SkillMastery::Grandmaster), 40);
    CHECK_EQ(Spell::spiritLinkPercent(maw, SkillMastery::Master), 25);
    CHECK_EQ(Spell::spiritLinkPercent(maw, SkillMastery::Grandmaster), 35);
    CHECK_EQ(Spell::spiritLinkShare(100, 30, 1000), 30);
    CHECK_EQ(Spell::spiritLinkShare(100, 30, 12), 12);
    CHECK_EQ(Spell::spiritLinkShare(100, 30, 0), 0);
    CHECK_EQ(Spell::spiritLinkShare(0, 30, 50), 0);
    CHECK_EQ(Spell::spiritLinkShare(100, 150, 500), 100);

    // Bulwark: 5 s at Master, 6 s at Grandmaster; a boss half as long.
    CHECK_EQ(Spell::bulwarkSeconds(standard, SkillMastery::Master, false), doctest::Approx(5.0f));
    CHECK_EQ(Spell::bulwarkSeconds(standard, SkillMastery::Grandmaster, false), doctest::Approx(6.0f));
    CHECK_EQ(Spell::bulwarkSeconds(standard, SkillMastery::Grandmaster, true), doctest::Approx(3.0f));

    // Sacrifice Ally: 60 % (Grandmaster 80 %) of the pet's HP and ward, at least 1.
    CHECK_EQ(Spell::sacrificeDamage(standard, SkillMastery::Master, 100), 60);
    CHECK_EQ(Spell::sacrificeDamage(standard, SkillMastery::Grandmaster, 120), 96);
    CHECK_EQ(Spell::sacrificeDamage(standard, SkillMastery::Master, 0), 1);

    // A ward takes what it can.
    int ward = 10;
    CHECK_EQ(Spell::absorbByWard(ward, 4), 0);
    CHECK_EQ(ward, 6);
    CHECK_EQ(Spell::absorbByWard(ward, 10), 4);
    CHECK_EQ(ward, 0);
    CHECK_EQ(Spell::absorbByWard(ward, 7), 7);
    ward = 5;
    CHECK_EQ(Spell::absorbByWard(ward, 0), 0);
    CHECK_EQ(ward, 5);

    CHECK_EQ(maw.wardShare, standard.wardShare);
    CHECK_EQ(maw.mendShare, standard.mendShare);
    CHECK_EQ(maw.swarmShare, doctest::Approx(standard.swarmShare));
    CHECK_EQ(maw.championShare, doctest::Approx(standard.championShare));
    CHECK_EQ(maw.sacrificeShare, standard.sacrificeShare);
}

TEST_CASE("pets.yml: the champions and the Swarm's minions; a pet's role and kind")
{
    const SummonerPetTable &table = spellPetTable();
    CHECK_EQ(table.championMonster(SummonedPetKind::Beast), 81);
    CHECK_EQ(table.championMonster(SummonedPetKind::Fiend), 957);
    CHECK_EQ(table.championMonster(SummonedPetKind::None), 0);
    CHECK_EQ(table.lowestPoolMonster(SummonedPetKind::Beast), 85);
    CHECK_EQ(table.lowestPoolMonster(SummonedPetKind::Fiend), 952);
    CHECK_EQ(table.lowestPoolMonster(SummonedPetKind::Swarm), 0);
    REQUIRE(spellMonsters().findStatsById(81) != nullptr);
    REQUIRE(spellMonsters().findStatsById(957) != nullptr);

    CHECK(isCalledPet(SummonedPetKind::Beast));
    CHECK(isCalledPet(SummonedPetKind::Fiend));
    CHECK_FALSE(isCalledPet(SummonedPetKind::Swarm));
    CHECK_FALSE(isCalledPet(SummonedPetKind::Champion));
    SummonedPet minion;
    minion.kind = SummonedPetKind::Swarm;
    minion.role = SummonedPetKind::Fiend;
    CHECK_EQ(petRole(minion), SummonedPetKind::Fiend);
    SummonedPet beast;
    beast.kind = SummonedPetKind::Beast;
    beast.role = SummonedPetKind::Fiend;
    CHECK_EQ(petRole(beast), SummonedPetKind::Beast);
}

TEST_CASE("Conjure Swarm and Greater Summoning: timed pets of the last kind called, outside the cap")
{
    const MonsterTable &monsters = spellMonsters();
    Party party = spellParty(SkillMastery::Grandmaster);

    // Before any summon: the Beast's.
    REQUIRE(conjureTimedPets(party, 0, LocalPlayer, SummonedPetKind::Swarm, monsters));
    CHECK_EQ(countKind(party, SummonedPetKind::Swarm), 3u);
    CHECK_EQ(party.summonedPets()[0].role, SummonedPetKind::Beast);
    CHECK_EQ(party.summonedPets()[0].monsterId, 85);
    CHECK_EQ(party.summonedPets()[0].remainingSeconds, doctest::Approx(20.0f));
    CHECK_EQ(party.summonedPets()[0].currentHp, party.summonedPets()[0].maxHp);
    CHECK_EQ(memberPetCount(party, 0), 0u);

    // A minion is a Novice pet of its role at 40 % of HP and damage.
    const SummonedPet novice = referencePet(SkillMastery::Normal, SummonedPetKind::Beast, 85, nullptr);
    CHECK_EQ(party.summonedPets()[0].maxHp, std::max(1, int(std::lround(novice.maxHp * 0.4))));
    CHECK_EQ(party.summonedPets()[0].damage, std::max(1, int(std::lround(novice.damage * 0.4))));

    // The two called pets still fit beside them at Grandmaster; the minions do not count.
    REQUIRE(summonPet(party, 0, LocalPlayer, SummonedPetKind::Beast, SkillMastery::Grandmaster, monsters).summoned);
    REQUIRE(summonPet(party, 0, LocalPlayer, SummonedPetKind::Fiend, SkillMastery::Grandmaster, monsters).summoned);
    CHECK_EQ(memberPetCount(party, 0), 2u);
    CHECK_EQ(countKind(party, SummonedPetKind::Swarm), 3u);
    CHECK_EQ(party.member(0)->lastSummonedPetKind, SummonedPetKind::Fiend);

    // A new Swarm replaces the old: now the Fiend's minions.
    REQUIRE(conjureTimedPets(party, 0, LocalPlayer, SummonedPetKind::Swarm, monsters));
    CHECK_EQ(countKind(party, SummonedPetKind::Swarm), 3u);

    for (const SummonedPet &pet : party.summonedPets())
    {
        if (pet.kind == SummonedPetKind::Swarm)
        {
            CHECK_EQ(pet.role, SummonedPetKind::Fiend);
            CHECK_EQ(pet.monsterId, 952);
        }
    }

    // The champion: the Fiend's Archdevil at twice a single Grandmaster pet's HP, for 30 s.
    REQUIRE(conjureTimedPets(party, 0, LocalPlayer, SummonedPetKind::Champion, monsters));
    REQUIRE_EQ(countKind(party, SummonedPetKind::Champion), 1u);
    const SummonedPet &champion = party.summonedPets().back();
    CHECK_EQ(champion.monsterId, 957);
    CHECK_EQ(champion.remainingSeconds, doctest::Approx(30.0f));
    const SummonedPet grandmaster = referencePet(SkillMastery::Grandmaster, SummonedPetKind::Fiend, 957, nullptr);
    CHECK_EQ(champion.maxHp, int(std::lround(grandmaster.maxHp * 2.0)));
    CHECK_EQ(champion.damage, int(std::lround(grandmaster.damage * 2.0)));
    CHECK_EQ(memberPetCount(party, 0), 2u);

    // A Beast summoner's champion is the Greater Earth Elemental.
    Party beastParty = spellParty(SkillMastery::Grandmaster);
    REQUIRE(summonPet(beastParty, 0, LocalPlayer, SummonedPetKind::Beast, SkillMastery::Grandmaster, monsters)
                .summoned);
    REQUIRE(conjureTimedPets(beastParty, 0, LocalPlayer, SummonedPetKind::Champion, monsters));
    CHECK_EQ(beastParty.summonedPets().back().monsterId, 81);
    CHECK_EQ(beastParty.summonedPets().back().role, SummonedPetKind::Beast);

    // Time runs out: the timed pets go, the called ones stay.
    advanceSummonedPetTimers(party.summonedPets(), 19.0f);
    CHECK_EQ(countKind(party, SummonedPetKind::Swarm), 3u);
    advanceSummonedPetTimers(party.summonedPets(), 1.5f);
    CHECK_EQ(countKind(party, SummonedPetKind::Swarm), 0u);
    CHECK_EQ(countKind(party, SummonedPetKind::Champion), 1u);
    party.advanceTimedStates(10.0f * GameSecondsPerCooldownSecond);
    CHECK_EQ(countKind(party, SummonedPetKind::Champion), 0u);
    CHECK_EQ(memberPetCount(party, 0), 2u);
}

TEST_CASE("MAW: the timed pets reserve no spell points")
{
    MawRules maw(RulesetOptions{}, MawMapLevels{});
    Party party = spellParty(SkillMastery::Grandmaster, &maw.gameRules());
    CHECK_EQ(summoningReservationText(party, spellIdValue(SpellId::SummonBeast)), "20%");
    CHECK_EQ(summoningReservationText(party, spellIdValue(SpellId::SummonFiend)), "20%");
    CHECK(summoningReservationText(party, spellIdValue(SpellId::SummonConjureSwarm)).empty());
    CHECK(summoningReservationText(party, spellIdValue(SpellId::SummonWardAlly)).empty());
    REQUIRE(summonPet(party, 0, LocalPlayer, SummonedPetKind::Beast, SkillMastery::Grandmaster, spellMonsters())
                .summoned);
    const int reserved = party.rules().spells.reservedSpellPoints(party, 0);
    REQUIRE(conjureTimedPets(party, 0, LocalPlayer, SummonedPetKind::Swarm, spellMonsters()));
    REQUIRE(conjureTimedPets(party, 0, LocalPlayer, SummonedPetKind::Champion, spellMonsters()));
    CHECK_EQ(party.rules().spells.reservedSpellPoints(party, 0), reserved);
    CHECK_EQ(party.summonedPets().back().reservedPercent, 0.0f);
    // MAW's pets fight at the summoner's level, the timed ones too.
    CHECK_EQ(party.summonedPets().back().level, 30);
}

TEST_CASE("Ward, Mend, Empower and Spirit Link on the caster's pets; their timers run out")
{
    for (const bool maw : {false, true})
    {
        CAPTURE(maw);
        MawRules mawRules(RulesetOptions{}, MawMapLevels{});
        Party party = spellParty(SkillMastery::Grandmaster, maw ? &mawRules.gameRules() : nullptr);
        SummoningTestWorld world;
        world.bindMonsterTable(&spellMonsters());
        REQUIRE(summonPet(party, 0, LocalPlayer, SummonedPetKind::Beast, SkillMastery::Grandmaster, spellMonsters())
                    .summoned);
        REQUIRE(summonPet(party, 0, LocalPlayer, SummonedPetKind::Fiend, SkillMastery::Grandmaster, spellMonsters())
                    .summoned);
        // Another member's pet is no one's business here.
        SummonedPet other = party.summonedPets()[0];
        other.ownerMemberIndex = 1;
        party.summonedPets().push_back(other);
        const size_t beastBody = addPetBody(world, party, 0, 501, 100.0f, 0.0f);

        // Ward: the amount from skill, the cast's mastery (the pets' step: Novice 0.6) and Personality on each of the
        // caster's pets, for 30 s.
        const std::optional<SummonerScaling> scaling = summonerScaling(party, 0, spellMonsters());
        REQUIRE(scaling.has_value());
        CHECK_EQ(scaling->maw, maw);
        const std::array<double, 4> &steps = party.summonerPetTable()->masteryStep;
        const int ward = Spell::anchoredAmount(Spell::numbers(maw).wardShare * steps[0], scaling->anchorHp, 10,
            scaling->skillPercent, scaling->statFactor);
        CHECK_GT(ward, 1);
        REQUIRE(castSummoningSpell(party, world, castOf(SpellId::SummonWardAlly, SkillMastery::Normal)).succeeded);
        CHECK_EQ(party.summonedPets()[0].wardHp, ward);
        CHECK_EQ(party.summonedPets()[1].wardHp, ward);
        CHECK_EQ(party.summonedPets()[2].wardHp, 0);
        CHECK_EQ(party.summonedPets()[0].wardSeconds, doctest::Approx(30.0f));
        CHECK(party.summonedPets()[0].wardToBody);
        REQUIRE_EQ(world.buffLooks.size(), 1u);
        CHECK_EQ(world.buffLooks[0], std::pair<size_t, uint32_t>(beastBody, 145u));

        // A Grandmaster's ward is the larger (step 1.2) and replaces it.
        const int grandWard = Spell::anchoredAmount(Spell::numbers(maw).wardShare * steps[3], scaling->anchorHp, 10,
            scaling->skillPercent, scaling->statFactor);
        CHECK_GT(grandWard, ward);
        REQUIRE(castSummoningSpell(party, world, castOf(SpellId::SummonWardAlly, SkillMastery::Grandmaster)).succeeded);
        CHECK_EQ(party.summonedPets()[0].wardHp, grandWard);

        // A weaker ward keeps the stronger one.
        party.summonedPets()[0].wardHp = ward * 3;
        REQUIRE(castSummoningSpell(party, world, castOf(SpellId::SummonWardAlly, SkillMastery::Normal)).succeeded);
        CHECK_EQ(party.summonedPets()[0].wardHp, ward * 3);

        // Mend: a body heals in the world, a pet without one on its record.
        party.summonedPets()[1].currentHp = 1;
        REQUIRE(castSummoningSpell(party, world, castOf(SpellId::SummonMendAlly, SkillMastery::Normal)).succeeded);
        const int mend = Spell::anchoredAmount(Spell::numbers(maw).mendShare * steps[0], scaling->anchorHp, 10,
            scaling->skillPercent, scaling->statFactor);
        REQUIRE_EQ(world.heals.size(), 1u);
        CHECK_EQ(world.heals[0], std::pair<size_t, int>(beastBody, mend));
        CHECK_EQ(party.summonedPets()[1].currentHp, std::min(party.summonedPets()[1].maxHp, 1 + mend));
        CHECK(party.summonedPets()[1].hpToBody);

        // Empower: the mastery's percent for 30 s and a second a skill point.
        REQUIRE(castSummoningSpell(party, world, castOf(SpellId::SummonEmpowerAlly, SkillMastery::Grandmaster))
                    .succeeded);
        CHECK_EQ(party.summonedPets()[0].empowerPercent, 40);
        CHECK_EQ(party.summonedPets()[0].empowerSeconds, doctest::Approx(40.0f));
        CHECK_EQ(party.summonedPets()[2].empowerSeconds, 0.0f);

        // Spirit Link: on the caster.
        REQUIRE(castSummoningSpell(party, world, castOf(SpellId::SummonSpiritLink, SkillMastery::Grandmaster))
                    .succeeded);
        CHECK_EQ(party.member(0)->spiritLinkSeconds, doctest::Approx(60.0f));
        CHECK_EQ(party.member(0)->spiritLinkPercent, maw ? 35 : 40);

        // The world's clock: 30 s end the ward, 40 s Empower, 60 s the link.
        party.advanceTimedStates(30.0f * GameSecondsPerCooldownSecond);
        CHECK_EQ(party.summonedPets()[0].wardHp, 0);
        CHECK(party.summonedPets()[0].wardToBody);
        CHECK_GT(party.summonedPets()[0].empowerSeconds, 0.0f);
        party.advanceTimedStates(10.0f * GameSecondsPerCooldownSecond);
        CHECK_EQ(party.summonedPets()[0].empowerSeconds, 0.0f);
        CHECK_EQ(party.summonedPets()[0].empowerPercent, 0);
        CHECK_GT(party.member(0)->spiritLinkSeconds, 0.0f);
        party.advanceTimedStates(20.0f * GameSecondsPerCooldownSecond);
        CHECK_EQ(party.member(0)->spiritLinkSeconds, 0.0f);
        CHECK_EQ(party.member(0)->spiritLinkPercent, 0);
    }
}

TEST_CASE("Spirit Link: the share goes to the healthiest pet, its ward first, and never kills it")
{
    Party party = spellParty(SkillMastery::Grandmaster);
    REQUIRE(summonPet(party, 0, LocalPlayer, SummonedPetKind::Beast, SkillMastery::Grandmaster, spellMonsters())
                .summoned);
    REQUIRE(summonPet(party, 0, LocalPlayer, SummonedPetKind::Fiend, SkillMastery::Grandmaster, spellMonsters())
                .summoned);
    Character &member = *party.member(0);
    member.spiritLinkSeconds = 60.0f;
    member.spiritLinkPercent = 40;
    SummonedPet &beast = party.summonedPets()[0];
    SummonedPet &fiend = party.summonedPets()[1];
    beast.currentHp = 50;
    beast.maxHp = 100;
    beast.wardHp = 10;
    fiend.currentHp = 20;

    // Without a body: on the record, the ward first. 40 % of 50 = 20: 10 to the ward, 10 to its HP.
    CHECK(party.applyDamageToMember(0, 50, ""));
    CHECK_EQ(member.health, 70);
    CHECK_EQ(beast.wardHp, 0);
    CHECK_EQ(beast.currentHp, 40);
    CHECK_EQ(fiend.currentHp, 20);
    CHECK(beast.hpToBody);

    // Never below 1 HP: the link moves only what the pets can take.
    beast.currentHp = 3;
    fiend.currentHp = 2;
    CHECK_EQ(party.takeSpiritLinkShare(0, 100), 2);
    CHECK_EQ(beast.currentHp, 1);
    CHECK_EQ(party.takeSpiritLinkShare(0, 100), 1);
    CHECK_EQ(fiend.currentHp, 1);
    CHECK_EQ(party.takeSpiritLinkShare(0, 100), 0);

    // With a body: for the body to take (SummonerPetRuntime sends it with its ward).
    beast.currentHp = 80;
    beast.bodyActorId = 7;
    CHECK_EQ(party.takeSpiritLinkShare(0, 50), 20);
    CHECK_EQ(beast.pendingDamage, 20);
    CHECK_EQ(beast.currentHp, 80);

    // Another member, or no link: nothing moves.
    CHECK_EQ(party.takeSpiritLinkShare(1, 50), 0);
    member.spiritLinkSeconds = 0.0f;
    CHECK_EQ(party.takeSpiritLinkShare(0, 50), 0);
}

TEST_CASE("Summoning refusals: no pet, no Beast, Greater Summoning once between rests; a guest's trial cast")
{
    Party party = spellParty(SkillMastery::Grandmaster);
    SummoningTestWorld world;
    world.bindMonsterTable(&spellMonsters());

    for (const SpellId spellId : {SpellId::SummonWardAlly, SpellId::SummonMendAlly, SpellId::SummonEmpowerAlly,
             SpellId::SummonSwap, SpellId::SummonSpiritLink, SpellId::SummonSacrificeAlly})
    {
        CAPTURE(int(spellId));
        CHECK_EQ(summoningCastRefusal(party, castOf(spellId, SkillMastery::Grandmaster)),
            std::optional<std::string>("You have no pet"));
    }

    CHECK_EQ(summoningCastRefusal(party, castOf(SpellId::SummonBulwark, SkillMastery::Grandmaster)),
        std::optional<std::string>("Bulwark needs a Beast"));
    CHECK_FALSE(summoningCastRefusal(party, castOf(SpellId::SummonConjureSwarm, SkillMastery::Master)));

    // A Fiend allows the pet spells, not Bulwark; a Fiend's minions neither.
    REQUIRE(summonPet(party, 0, LocalPlayer, SummonedPetKind::Fiend, SkillMastery::Grandmaster, spellMonsters())
                .summoned);
    CHECK_FALSE(summoningCastRefusal(party, castOf(SpellId::SummonWardAlly, SkillMastery::Grandmaster)));
    REQUIRE(conjureTimedPets(party, 0, LocalPlayer, SummonedPetKind::Swarm, spellMonsters()));
    CHECK(summoningCastRefusal(party, castOf(SpellId::SummonBulwark, SkillMastery::Grandmaster)));
    REQUIRE(summonPet(party, 0, LocalPlayer, SummonedPetKind::Beast, SkillMastery::Grandmaster, spellMonsters())
                .summoned);
    CHECK_FALSE(summoningCastRefusal(party, castOf(SpellId::SummonBulwark, SkillMastery::Grandmaster)));

    // Greater Summoning: once, until a rest.
    CHECK_FALSE(summoningCastRefusal(party, castOf(SpellId::SummonGreaterSummoning, SkillMastery::Grandmaster)));
    REQUIRE(castSummoningSpell(party, world, castOf(SpellId::SummonGreaterSummoning, SkillMastery::Grandmaster))
                .succeeded);
    CHECK(party.member(0)->greaterSummoningSpent);
    CHECK_EQ(summoningCastRefusal(party, castOf(SpellId::SummonGreaterSummoning, SkillMastery::Grandmaster)),
        std::optional<std::string>("Greater Summoning is spent until you rest"));
    party.healSummonedPets();
    CHECK_FALSE(party.member(0)->greaterSummoningSpent);

    // A co-op guest's trial cast on its replica: the records allow it, and no world call is made.
    world.replicaWorld = true;
    CHECK(castSummoningSpell(party, world, castOf(SpellId::SummonSwap, SkillMastery::Grandmaster)).succeeded);
    CHECK(castSummoningSpell(party, world, castOf(SpellId::SummonBulwark, SkillMastery::Grandmaster)).succeeded);
    CHECK(world.swaps.empty());
    CHECK(world.effects.empty());
}

TEST_CASE("Bulwark taunts the hostile monsters around the Beasts, bosses for half; Swap and Sacrifice Ally")
{
    Party party = spellParty(SkillMastery::Grandmaster);
    SummoningTestWorld world;
    world.bindMonsterTable(&spellMonsters());
    REQUIRE(summonPet(party, 0, LocalPlayer, SummonedPetKind::Beast, SkillMastery::Grandmaster, spellMonsters())
                .summoned);
    REQUIRE(summonPet(party, 0, LocalPlayer, SummonedPetKind::Fiend, SkillMastery::Grandmaster, spellMonsters())
                .summoned);
    const size_t beastBody = addPetBody(world, party, 0, 501, 1000.0f, 0.0f);
    const size_t fiendBody = addPetBody(world, party, 1, 502, -300.0f, 0.0f);
    const size_t near = addMonster(world, 601, 1500.0f, 0.0f);
    const size_t boss = addMonster(world, 602, 1000.0f, 600.0f, true);
    addMonster(world, 603, 2000.0f, 0.0f);
    const size_t byFiend = addMonster(world, 604, -300.0f, 200.0f);
    GameplayRuntimeActorState friendly;
    friendly.actorId = 605;
    friendly.preciseX = 1100.0f;
    world.addActor(friendly);

    REQUIRE(castSummoningSpell(party, world, castOf(SpellId::SummonBulwark, SkillMastery::Grandmaster)).succeeded);
    REQUIRE_EQ(world.effects.size(), 2u);

    for (const auto &[actorIndex, effect] : world.effects)
    {
        CHECK_EQ(effect.kind, GameplayActorArcaneEffectKind::Taunt);
        CHECK_EQ(effect.sourceActorId, 501u);
        CHECK((actorIndex == near || actorIndex == boss));
        CHECK_NE(actorIndex, byFiend);
        CHECK_EQ(effect.seconds, doctest::Approx(actorIndex == boss ? 3.0f : 6.0f));
    }

    // Swap: the pet aimed at, else the nearest.
    SummoningSpellCast swap = castOf(SpellId::SummonSwap, SkillMastery::Expert);
    REQUIRE(castSummoningSpell(party, world, swap).succeeded);
    CHECK_EQ(world.swaps.back(), fiendBody);
    swap.targetActorIndex = beastBody;
    party.summonedPets()[0].hasStayPoint = true;
    REQUIRE(castSummoningSpell(party, world, swap).succeeded);
    CHECK_EQ(world.swaps.back(), beastBody);
    // On Stay it holds its new place.
    CHECK_FALSE(party.summonedPets()[0].hasStayPoint);
    // Where the party would not fit, nothing happens and nothing is paid.
    world.swapAllowed = false;
    const SummoningCastResult blocked = castSummoningSpell(party, world, swap);
    CHECK_FALSE(blocked.succeeded);
    CHECK_EQ(blocked.failure, "There is no room to swap");

    // Sacrifice Ally: the Beast bursts for 80 % of its HP and ward on the hostile monsters within 512 of it.
    SummonedPet &beast = party.summonedPets()[0];
    beast.currentHp = 100;
    beast.wardHp = 20;
    startSpellCooldown(*party.member(0), spellIdValue(SpellId::SummonBeast), 30.0f);
    SummoningSpellCast sacrifice = castOf(SpellId::SummonSacrificeAlly, SkillMastery::Grandmaster);
    sacrifice.targetActorIndex = beastBody;
    REQUIRE(castSummoningSpell(party, world, sacrifice).succeeded);
    REQUIRE_EQ(world.appliedSpellRequests().size(), 1u);
    CHECK_EQ(world.appliedSpellRequests()[0].actorIndex, near);
    CHECK_EQ(world.appliedSpellRequests()[0].damage, 96);
    CHECK_EQ(world.appliedSpellRequests()[0].spellId, spellIdValue(SpellId::SummonSacrificeAlly));
    CHECK_EQ(world.removedBodies, std::vector<uint32_t>{501});
    REQUIRE_EQ(party.summonedPets().size(), 1u);
    CHECK_EQ(party.summonedPets()[0].kind, SummonedPetKind::Fiend);
    CHECK_EQ(spellCooldownRemaining(*party.member(0), spellIdValue(SpellId::SummonBeast)), 0.0f);
    // Now there is no Beast for Bulwark.
    CHECK(summoningCastRefusal(party, castOf(SpellId::SummonBulwark, SkillMastery::Grandmaster)));
}

TEST_CASE("an Arcane Taunt holds a monster on the Beast and runs out; the taunted monster prefers that Beast")
{
    GameplayActorSpellEffectState state;
    GameplayActorArcaneEffect taunt;
    taunt.kind = GameplayActorArcaneEffectKind::Taunt;
    taunt.seconds = 5.0f;
    taunt.sourceActorId = 0;
    CHECK_FALSE(GameplayActorService::applyArcaneEffect(state, taunt));
    taunt.sourceActorId = 42;
    CHECK(GameplayActorService::applyArcaneEffect(state, taunt));
    CHECK_EQ(state.arcane.tauntActorId, 42u);
    CHECK(GameplayActorService::hasRunningArcaneTimer(state.arcane));
    GameplayActorService service;
    service.updateSpellEffectTimers(state, 4.0f, true);
    CHECK_EQ(state.arcane.tauntActorId, 42u);
    service.updateSpellEffectTimers(state, 1.5f, true);
    CHECK_EQ(state.arcane.tauntActorId, 0u);
    CHECK_FALSE(GameplayActorService::hasRunningArcaneTimer(state.arcane));

    // The chooser under Bulwark prefers its Beast at any distance; a Fiend's reach is none.
    GameplayActorTargetPolicyState monster;
    monster.actorId = 7;
    monster.tauntedByActorId = 42;
    GameplayActorTargetPolicyState beast;
    beast.actorId = 42;
    beast.petKind = SummonedPetKind::Beast;
    beast.petTauntReach = 512.0f;
    CHECK(petTaunts(monster, beast, 5000.0f));
    GameplayActorTargetPolicyState otherBeast = beast;
    otherBeast.actorId = 43;
    CHECK_FALSE(petTaunts(monster, otherBeast, 5000.0f));
    CHECK(petTaunts(monster, otherBeast, 100.0f));
    GameplayActorTargetPolicyState swarmFiend = beast;
    swarmFiend.actorId = 44;
    swarmFiend.petKind = SummonedPetKind::Swarm;
    swarmFiend.petTauntReach = 0.0f;
    CHECK_FALSE(petTaunts(monster, swarmFiend, 10.0f));
    GameplayActorTargetPolicyState notPet;
    notPet.actorId = 42;
    CHECK_FALSE(petTaunts(monster, notPet, 10.0f));
}

TEST_CASE("a save keeps the Summoning spells' state: the pets' timers, the caster's link and the monster's taunt")
{
    GameSaveData save;
    save.mapFileName = "oute3.odm";
    save.saveName = "summoning spells";
    SummonedPet pet;
    pet.kind = SummonedPetKind::Champion;
    pet.role = SummonedPetKind::Fiend;
    pet.monsterId = 957;
    pet.currentHp = 300;
    pet.maxHp = 400;
    pet.remainingSeconds = 12.5f;
    pet.wardHp = 33;
    pet.wardSeconds = 21.0f;
    pet.empowerSeconds = 9.0f;
    pet.empowerPercent = 30;
    pet.wardToBody = true;
    pet.pendingDamage = 4;
    save.party.summonedPets.push_back(pet);
    Character member;
    member.name = "Zed";
    member.spiritLinkSeconds = 44.0f;
    member.spiritLinkPercent = 35;
    member.lastSummonedPetKind = SummonedPetKind::Fiend;
    member.greaterSummoningSpent = true;
    save.party.members.push_back(member);
    OutdoorWorldRuntime::MapActorState actor = {};
    actor.arcane.tauntRemainingSeconds = 3.0f;
    actor.arcane.tauntActorId = 77;
    save.outdoorWorld.mapActors.push_back(actor);

    const std::filesystem::path path = OpenYAMM::Tests::processTempPath("openyamm_summoning_spells.oysav");
    std::string error;
    REQUIRE_MESSAGE(saveGameDataToPath(path, save, error), error);
    const std::optional<GameSaveData> restored = loadGameDataFromPath(path, error);
    std::filesystem::remove(path);
    REQUIRE_MESSAGE(restored.has_value(), error);
    REQUIRE_EQ(restored->party.summonedPets.size(), 1u);
    SummonedPet expected = pet;
    expected.wardToBody = false;
    expected.pendingDamage = 0;
    CHECK(restored->party.summonedPets[0] == expected);
    REQUIRE_EQ(restored->party.members.size(), 1u);
    CHECK_EQ(restored->party.members[0].spiritLinkSeconds, doctest::Approx(44.0f));
    CHECK_EQ(restored->party.members[0].spiritLinkPercent, 35);
    CHECK_EQ(restored->party.members[0].lastSummonedPetKind, SummonedPetKind::Fiend);
    CHECK(restored->party.members[0].greaterSummoningSpent);
    REQUIRE_EQ(restored->outdoorWorld.mapActors.size(), 1u);
    CHECK_EQ(restored->outdoorWorld.mapActors[0].arcane.tauntRemainingSeconds, doctest::Approx(3.0f));
    CHECK_EQ(restored->outdoorWorld.mapActors[0].arcane.tauntActorId, 77u);
}

TEST_CASE("co-op: the host's Summoning state wins the merge; its running timers are no change of state")
{
    Party::Snapshot base;
    base.members.push_back(Character{});
    Party::Snapshot host = base;
    host.members[0].spiritLinkSeconds = 50.0f;
    host.members[0].spiritLinkPercent = 30;
    host.members[0].lastSummonedPetKind = SummonedPetKind::Beast;
    host.members[0].greaterSummoningSpent = true;
    SummonedPet pet;
    pet.kind = SummonedPetKind::Swarm;
    pet.remainingSeconds = 15.0f;
    pet.wardSeconds = 3.0f;
    host.summonedPets.push_back(pet);
    Party::Snapshot put = base;
    put.members[0].name = "Guest";
    const Party::Snapshot merged = mergeGuestCharacter(base, host, put);
    CHECK_EQ(merged.members[0].spiritLinkSeconds, doctest::Approx(50.0f));
    CHECK_EQ(merged.members[0].spiritLinkPercent, 30);
    CHECK_EQ(merged.members[0].lastSummonedPetKind, SummonedPetKind::Beast);
    CHECK(merged.members[0].greaterSummoningSpent);
    REQUIRE_EQ(merged.summonedPets.size(), 1u);
    CHECK_EQ(merged.summonedPets[0].remainingSeconds, doctest::Approx(15.0f));

    // Two states a moment apart compare alike once the running timers are set aside.
    Party::Snapshot later = host;
    later.members[0].spiritLinkSeconds = 49.0f;
    later.summonedPets[0].remainingSeconds = 14.0f;
    later.summonedPets[0].wardSeconds = 2.0f;
    const Party::Snapshot first = withoutCharacterVitals(host);
    const Party::Snapshot second = withoutCharacterVitals(later);
    CHECK_EQ(first.members[0].spiritLinkSeconds, second.members[0].spiritLinkSeconds);
    CHECK(first.summonedPets[0] == second.summonedPets[0]);
    // Nor is a timer that ran out: the pets' timers, HP and wards travel as vitals (CoopNetTests). A pet's numbers are.
    later.summonedPets[0].wardSeconds = 0.0f;
    later.summonedPets[0].currentHp = 7;
    CHECK(withoutCharacterVitals(later).summonedPets[0] == first.summonedPets[0]);
    later.summonedPets[0].maxHp = 90;
    CHECK_FALSE(withoutCharacterVitals(later).summonedPets[0] == first.summonedPets[0]);
}

// The spellbook's computed line of each Summoning spell (the user, 2026-12-12: "the calculated values also like we have
// for damage/healing in other spells"): the creature a summon calls with its numbers, the ward and heal amounts at the
// caster's mastery, the timed spells' shares and times; nothing for Swap or a summon the mastery cannot cast.
TEST_CASE("the spellbook's line of the Summoning spells: the caster's creature, ward, heal and times")
{
    const MonsterTable &monsters = spellMonsters();
    const auto preview = [&monsters](const Party &party, SpellId spellId)
    { return summoningSpellPreview(party, 0, spellIdValue(spellId), monsters); };

    const Party expert = spellParty(SkillMastery::Expert);
    CHECK(summoningReservationText(expert, spellIdValue(SpellId::SummonBeast)).empty());
    const SummonedPet bear = referencePet(SkillMastery::Expert, SummonedPetKind::Beast, 949, nullptr);
    const std::string beast = preview(expert, SpellId::SummonBeast);
    CAPTURE(beast);
    CHECK(beast.starts_with("Bear: " + std::to_string(bear.maxHp) + " HP, " + std::to_string(bear.damage)
        + " damage a blow, armour " + std::to_string(bear.armorClass) + "; resistances +10."));
    CHECK(beast.find("In a pair") != std::string::npos);
    CHECK(preview(expert, SpellId::SummonFiend).starts_with("Imp: "));
    CHECK(preview(spellParty(SkillMastery::Normal), SpellId::SummonFiend).empty());
    // A Novice's creature gains no resistance: the line says none.
    const std::string wolf = preview(spellParty(SkillMastery::Normal), SpellId::SummonBeast);
    CHECK(wolf.starts_with("Dire Wolf Yearling: "));
    CHECK(wolf.find("resistances") == std::string::npos);
    CHECK(preview(expert, SpellId::SummonSwap).empty());

    Party buffed = spellParty(SkillMastery::Expert);
    const std::string imp = preview(buffed, SpellId::SummonFiend);
    buffed.applyPartyBuff(PartyBuffId::Heroism, 60, 12, 51, 5, SkillMastery::Expert, 0);
    CHECK_EQ(preview(buffed, SpellId::SummonFiend), imp);
    buffed.applyPartyBuff(PartyBuffId::Stoneskin, 60, 17, 38, 5, SkillMastery::Expert, 0);
    CHECK_NE(preview(buffed, SpellId::SummonFiend), imp);
    CHECK(preview(buffed, SpellId::SummonBeast).find(std::to_string(bear.damage + 12)
        + " damage a blow, armour " + std::to_string(bear.armorClass + 17)) != std::string::npos);

    // A Grandmaster keeps two: their share too.
    const Party grand = spellParty(SkillMastery::Grandmaster);
    const std::string elemental = preview(grand, SpellId::SummonBeast);
    CAPTURE(elemental);
    CHECK(elemental.starts_with("Earth Elemental: "));
    CHECK(elemental.find("\nIn a pair, ") != std::string::npos);

    // Ward and Mend at the caster's mastery, as its cast gives them (the pets' steps: Expert 0.8, Grandmaster 1.2).
    const std::optional<SummonerScaling> scaling = summonerScaling(expert, 0, monsters);
    REQUIRE(scaling.has_value());
    const std::array<double, 4> &steps = expert.summonerPetTable()->masteryStep;
    const auto amount = [&scaling](double share)
    {
        return std::to_string(Spell::anchoredAmount(share, scaling->anchorHp, scaling->skillLevel,
            scaling->skillPercent, scaling->statFactor));
    };
    CHECK_EQ(preview(expert, SpellId::SummonWardAlly),
        "Ward: " + amount(Spell::numbers(false).wardShare * steps[1]) + " HP on each creature for 30 s.");
    CHECK_EQ(preview(expert, SpellId::SummonMendAlly),
        "Heals each creature " + amount(Spell::numbers(false).mendShare * steps[1]) + " HP.");
    CHECK_EQ(preview(grand, SpellId::SummonEmpowerAlly), "Blows 40 % stronger and attacks faster for 40 s.");
    CHECK_EQ(preview(grand, SpellId::SummonSpiritLink),
        "40 % of the damage the summoner takes goes to a creature, for 60 s.");
    CHECK_EQ(preview(grand, SpellId::SummonBulwark), "Monsters around attack the beasts for 6 s, a boss for 3 s.");
    CHECK_EQ(preview(grand, SpellId::SummonSacrificeAlly), "A blast of 80 % of the creature's health and ward.");
    CHECK(preview(grand, SpellId::SummonConjureSwarm).starts_with("3 x Dire Wolf Yearling for 20 s: "));
    CHECK(preview(grand, SpellId::SummonGreaterSummoning).starts_with("Greater Earth Elemental for 30 s: "));

    // Sacrifice with a creature: its blast now.
    Party withPet = spellParty(SkillMastery::Grandmaster);
    REQUIRE(summonPet(withPet, 0, LocalPlayer, SummonedPetKind::Beast, SkillMastery::Grandmaster, monsters).summoned);
    const SummonedPet &pet = withPet.summonedPets()[0];
    CHECK_EQ(preview(withPet, SpellId::SummonSacrificeAlly), "Earth Elemental's blast now: "
        + std::to_string(Spell::sacrificeDamage(Spell::numbers(false), SkillMastery::Grandmaster, pet.currentHp))
        + " damage (80 % of its health and ward).");
}
