#include "doctest/doctest.h"

#include "game/gameplay/GameplayActorAiTypes.h"
#include "game/gameplay/SummonerPetRules.h"
#include "game/party/SummonerPets.h"
#include "game/tables/MonsterTable.h"
#include "tests/SummonerTestTables.h"

#include <cmath>
#include <filesystem>
#include <fstream>
#include <optional>
#include <sstream>
#include <string>
#include <vector>

// The Summoner's pets while the party flies or walks on water (devdocs/plans/summoner_implementation/PHASE_FLYING.md,
// CLASSES.md "Flying and water"): which pets fly, the walking melee pet's reach, the spots' heights, horizontal
// distances and the catch-up timer.
namespace
{
using namespace OpenYAMM::Game;

SummonerPetTable petTable()
{
    std::ifstream file(std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/engine/layers/summoner/pets.yml");
    std::stringstream text;
    text << file.rdbuf();
    std::string error;
    std::optional<SummonerPetTable> parsed = SummonerPetTable::parse(text.str(), error);
    REQUIRE_MESSAGE(parsed.has_value(), error);
    return *parsed;
}

PetThreat flierAt(uint32_t actorId, float x, float y, float z)
{
    PetThreat threat;
    threat.actorId = actorId;
    threat.x = x;
    threat.y = y;
    threat.z = z;
    threat.height = 100.0f;
    threat.aggressive = true;
    threat.visible = true;
    threat.fightsParty = true;
    threat.partyEdgeDistance = std::hypot(x, y);
    threat.petEdgeDistance = 1.0e9f;
    return threat;
}

ActorAiFacts petActor(const PetActorOrders &orders, bool flies, float x, float y, float z)
{
    ActorAiFacts actor;
    actor.actorIndex = 0;
    actor.actorId = 1;
    actor.stats.canFly = flies;
    actor.stats.height = 100;
    actor.stats.radius = 40;
    actor.movement.position = {x, y, z};
    actor.pet = orders;
    return actor;
}
}

TEST_CASE("flying pets: the pool rows that fly, as monster_data.txt says, and the walker's reach in pets.yml")
{
    MonsterTable monsters;
    REQUIRE(monsters.loadStatsFromRows(OpenYAMM::Tests::summonerMonsterTableRows("monster_data.txt")));
    const SummonerPetTable table = petTable();
    const auto flies = [&monsters](int16_t monsterId)
    {
        const MonsterTable::MonsterStatsEntry *pRow = monsters.findStatsById(monsterId);
        REQUIRE(pRow != nullptr);
        return pRow->canFly;
    };

    // The Beast: wolves and the earth elemental walk, the Griffin (Master) flies.
    CHECK_FALSE(flies(table.poolMonster(SummonedPetKind::Beast, SkillMastery::Normal)));
    CHECK_FALSE(flies(table.poolMonster(SummonedPetKind::Beast, SkillMastery::Expert)));
    CHECK(flies(table.poolMonster(SummonedPetKind::Beast, SkillMastery::Master)));
    CHECK_FALSE(flies(table.poolMonster(SummonedPetKind::Beast, SkillMastery::Grandmaster)));
    // The Fiend: the Imp (Expert) flies, the Pit Fiend and the Archdevil walk; both champions walk.
    CHECK(flies(table.poolMonster(SummonedPetKind::Fiend, SkillMastery::Expert)));
    CHECK_FALSE(flies(table.poolMonster(SummonedPetKind::Fiend, SkillMastery::Master)));
    CHECK_FALSE(flies(table.poolMonster(SummonedPetKind::Fiend, SkillMastery::Grandmaster)));
    CHECK_FALSE(flies(table.championMonster(SummonedPetKind::Beast)));
    CHECK_FALSE(flies(table.championMonster(SummonedPetKind::Fiend)));
    CHECK_EQ(table.meleeReachHeight, doctest::Approx(128.0f));
}

TEST_CASE("flying pets: a walking Beast ignores a flier out of its reach; fliers and Fiends take it")
{
    // A walker reaches feet up to its head plus the reach; a flier and a ranged pet anything.
    const PetReach walker{.flies = false, .ranged = false, .footZ = 0.0f, .height = 100.0f};
    CHECK(petReaches(walker, 228.0f, 128.0f));
    CHECK_FALSE(petReaches(walker, 229.0f, 128.0f));
    CHECK(petReaches(PetReach{.flies = true, .footZ = 0.0f, .height = 100.0f}, 2000.0f, 128.0f));
    CHECK(petReaches(PetReach{.flies = false, .ranged = true, .footZ = 0.0f, .height = 100.0f}, 2000.0f, 128.0f));

    PetActorOrders orders;
    orders.ownerZ = 800.0f;
    orders.ownerAirborne = true;
    const PetThreat high = flierAt(1, 200.0f, 0.0f, 700.0f);
    const PetThreat low = flierAt(2, 300.0f, 0.0f, 150.0f);
    bool ended = false;
    CHECK_EQ(choosePetTarget(orders, SummonedPetKind::Beast, 0.0f, 0.0f, 0, {high}, ended, walker), 0u);
    CHECK_EQ(choosePetTarget(orders, SummonedPetKind::Beast, 0.0f, 0.0f, 0, {high, low}, ended, walker), 2u);
    const PetReach flier{.flies = true, .footZ = 800.0f, .height = 100.0f};
    CHECK_EQ(choosePetTarget(orders, SummonedPetKind::Beast, 0.0f, 0.0f, 0, {high}, ended, flier), 1u);
    const PetReach fiend{.flies = false, .ranged = true, .footZ = 0.0f, .height = 100.0f};
    CHECK_EQ(choosePetTarget(orders, SummonedPetKind::Fiend, 0.0f, 0.0f, 0, {high}, ended, fiend), 1u);

    // The Attack command on the flier: the walking Beast holds its spot and the command goes on (the flier takes it).
    orders.attackActorId = 1;
    CHECK_EQ(choosePetTarget(orders, SummonedPetKind::Beast, 0.0f, 0.0f, 0, {high}, ended, walker), 0u);
    CHECK_FALSE(ended);
    CHECK_EQ(choosePetTarget(orders, SummonedPetKind::Beast, 0.0f, 0.0f, 0, {high}, ended, flier), 1u);
}

TEST_CASE("flying pets: distances are horizontal, so flying high keeps a monster below within the guard radius")
{
    PetActorOrders orders;
    orders.ownerZ = 3000.0f;
    orders.ownerAirborne = true;
    // A monster on the ground 3000 below, 500 out: inside the guard radius (1536) by the ground distance.
    const PetThreat below = flierAt(5, 500.0f, 0.0f, 0.0f);
    const PetReach walker{.flies = false, .footZ = 0.0f, .height = 100.0f};
    bool ended = false;
    CHECK_EQ(choosePetTarget(orders, SummonedPetKind::Beast, 300.0f, 0.0f, 0, {below}, ended, walker), 5u);
}

TEST_CASE("flying pets: the spots' heights, a walker on the floor under the party and a flier at its height")
{
    PetActorOrders orders;
    orders.ownerZ = 1500.0f;
    orders.ownerFloorZ = 200.0f;
    orders.ownerAirborne = true;
    CHECK_EQ(petHomeFootZ(orders, false), doctest::Approx(200.0f));
    CHECK_EQ(petHomeFootZ(orders, true), doctest::Approx(1500.0f));
    // On the ground both keep the party's feet; on Stay the stay point's.
    orders.ownerAirborne = false;
    orders.ownerZ = 200.0f;
    CHECK_EQ(petHomeFootZ(orders, false), doctest::Approx(200.0f));
    orders.mode = PetMode::Stay;
    orders.stayZ = 90.0f;
    CHECK_EQ(petHomeFootZ(orders, true), doctest::Approx(90.0f));

    // The pets' step: a flier near its spot on the ground but 1300 below the flying party climbs to it (its chest
    // aimed at the party's feet plus 0.7 of its height); a walker under the party stays put.
    orders = PetActorOrders{};
    orders.ownerZ = 1500.0f;
    orders.ownerFloorZ = 200.0f;
    orders.ownerAirborne = true;
    orders.role = SummonedPetKind::Fiend;
    float spotX = 0.0f;
    float spotY = 0.0f;
    petFollowPoint(orders, spotX, spotY);
    ActorAiFrameFacts facts;
    facts.deltaSeconds = 0.05f;
    facts.activeActors.push_back(petActor(orders, true, spotX, spotY, 200.0f));
    PetThreatMemory memory;
    applySummonerPets(facts, memory);
    const ActorAiFacts &flier = facts.activeActors.front();
    REQUIRE(flier.movement.scriptedMoveTarget.has_value());
    CHECK_EQ(flier.movement.scriptedMoveTarget->z, doctest::Approx(1500.0f + 70.0f));

    facts.activeActors.front() = petActor(orders, false, spotX, spotY, 200.0f);
    applySummonerPets(facts, memory);
    CHECK_FALSE(facts.activeActors.front().movement.scriptedMoveTarget.has_value());
    CHECK_FALSE(facts.activeActors.front().movement.movementAllowed);
}

TEST_CASE("pet catch-up: 4 s beyond the leash, or 4 s with no way to its spot; never on Stay or in a fight")
{
    PetCatchUpFacts facts;
    facts.spotRange = 350.0f;
    facts.deltaSeconds = 0.5f;

    // Beyond the leash for 4 s, even while it walks back.
    PetCatchUpWatch watch;
    facts.distance = 2500.0f;
    bool caught = false;

    for (int step = 0; step < 8; ++step)
    {
        facts.distance = 2500.0f - float(step) * 40.0f;
        caught = advancePetCatchUp(watch, facts);
        CHECK_EQ(caught, step == 7);
    }

    // Beyond the teleport distance at once.
    watch = PetCatchUpWatch{};
    facts.distance = 4000.0f;
    CHECK(advancePetCatchUp(watch, facts));

    // Stuck on a shore while the party flies on: away from its spot, neither nearer nor moving, for 4 s.
    watch = PetCatchUpWatch{};
    facts.ownerAirborne = true;
    facts.height = 1200.0f;

    for (int step = 0; step < 9; ++step)
    {
        facts.distance = 900.0f + float(step) * 50.0f;
        caught = advancePetCatchUp(watch, facts);
    }

    CHECK(caught);

    // Under the flying party it is where it should be, however high the party is.
    watch = PetCatchUpWatch{};
    facts.distance = 350.0f;
    facts.height = 3000.0f;

    for (int step = 0; step < 20; ++step)
    {
        CHECK_FALSE(advancePetCatchUp(watch, facts));
    }

    // On the ground the same height is another floor: caught up after 4 s without getting nearer.
    facts.ownerAirborne = false;
    facts.height = 500.0f;

    for (int step = 0; step < 9; ++step)
    {
        caught = advancePetCatchUp(watch, facts);
    }

    CHECK(caught);

    // A pet coming nearer is on its way; one pacing along a wall (moving, no nearer) is caught up after 4 s.
    watch = PetCatchUpWatch{};
    facts.height = 0.0f;

    for (int step = 0; step < 20; ++step)
    {
        facts.distance = 1900.0f - float(step) * 50.0f;
        CHECK_FALSE(advancePetCatchUp(watch, facts));
    }

    watch = PetCatchUpWatch{};

    for (int step = 0; step < 9; ++step)
    {
        facts.distance = 1200.0f + float(step % 2) * 20.0f;
        caught = advancePetCatchUp(watch, facts);
        CHECK_EQ(caught, step == 8);
    }

    // Never on Stay, nor while it fights.
    watch = PetCatchUpWatch{};
    facts.distance = 2500.0f;
    facts.stay = true;

    for (int step = 0; step < 20; ++step)
    {
        CHECK_FALSE(advancePetCatchUp(watch, facts));
    }

    facts.stay = false;
    facts.fighting = true;

    for (int step = 0; step < 20; ++step)
    {
        CHECK_FALSE(advancePetCatchUp(watch, facts));
    }
}
