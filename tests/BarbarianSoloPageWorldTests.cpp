#include <doctest/doctest.h>

#include "engine/AssetFileSystem.h"
#include "game/data/GameDataLoader.h"
#include "game/gameplay/ClassAbilityCasts.h"
#include "game/gameplay/GameplayProjectileService.h"
#include "game/outdoor/OutdoorGeometryUtils.h"
#include "game/outdoor/OutdoorWorldRuntime.h"
#include "game/party/Party.h"
#include "game/party/SpellIds.h"

#include <cmath>
#include <filesystem>
#include <optional>

// The Barbarian's Terrify (ADVANCED_CLASSES_IMPLEMENTATION.md "The Barbarian's solo page") on a real outdoor map: every
// hostile monster within its radius flees, none beyond, and damage from the party frees one.
using namespace OpenYAMM::Game;

namespace
{
struct TerrifyFixture
{
    OpenYAMM::Engine::AssetFileSystem assets;
    GameDataLoader data;
    MonsterTable monsters;
    GameplayProjectileService projectiles;
    std::optional<OutdoorWorldRuntime> world;
    const MapAssetInfo *pMap = nullptr;

    bool load()
    {
        const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
        if (!assets.initialize(sourceRoot, sourceRoot / "assets_dev", OpenYAMM::Engine::AssetScaleTier::X1, "mm6")
            || !data.loadForHeadlessGameplay(assets) || !data.loadMapByFileNameForHeadlessGameplay(assets, "oute3.odm"))
        {
            return false;
        }
        pMap = &*data.getSelectedMap();
        monsters = data.getMonsterTable();
        if (!pMap->outdoorMapData.has_value())
        {
            return false;
        }
        world.emplace();
        world->initialize(pMap->map, monsters, data.getMonsterProjectileTable(), data.getObjectTable(),
            data.getSpellTable(), data.getItemTable(), nullptr, nullptr, data.getStandardItemEnchantTable(),
            data.getSpecialItemEnchantTable(), &data.getChestTable(), pMap->outdoorMapData, std::nullopt,
            std::nullopt, std::nullopt, std::nullopt, std::nullopt, pMap->outdoorDecorationCollisionSet,
            std::nullopt, std::nullopt, std::nullopt, nullptr, &projectiles);
        return true;
    }

    float ground(float x, float y) const
    {
        return sampleOutdoorTerrainHeight(*pMap->outdoorMapData, x, y);
    }

    // A hostile monster of the lowest id that walks: its actor index.
    std::optional<size_t> summonAt(float x, float y)
    {
        int16_t monsterId = 0;
        for (const auto &[id, stats] : monsters.statsEntries())
        {
            if (!stats.canFly && (monsterId == 0 || id < monsterId))
            {
                monsterId = int16_t(id);
            }
        }
        const size_t actorIndex = world->mapActorCount();
        if (monsterId == 0 || !world->summonHostileMonsterById(monsterId, 1, x, y, ground(x, y), 0))
        {
            return std::nullopt;
        }
        return actorIndex;
    }
};
}

TEST_CASE("Terrify outdoors: the hostile monsters within 1024 flee for its seconds, none beyond; a party hit frees one")
{
    TerrifyFixture fixture;
    REQUIRE(fixture.load());
    OutdoorWorldRuntime &world = *fixture.world;
    const std::optional<size_t> near = fixture.summonAt(600.0f, 0.0f);
    // 950 away on ground about level with the party's (the roar's reach is measured in 3D).
    const float partyGround = fixture.ground(0.0f, 0.0f);
    float edgeX = 0.0f;
    float edgeY = -950.0f;
    for (int step = 0; step < 24; ++step)
    {
        const float angle = float(step) * 0.2618f + 1.5708f;
        const float x = 950.0f * std::cos(angle);
        const float y = 950.0f * std::sin(angle);
        if (std::fabs(fixture.ground(x, y) - partyGround) < 64.0f && std::hypot(x - 600.0f, y) > 300.0f)
        {
            edgeX = x;
            edgeY = y;
            break;
        }
    }
    const std::optional<size_t> edge = fixture.summonAt(edgeX, edgeY);
    const std::optional<size_t> far = fixture.summonAt(-1600.0f, 0.0f);
    REQUIRE(near);
    REQUIRE(edge);
    REQUIRE(far);

    Character barbarian;
    barbarian.name = "Barbarian";
    barbarian.className = "Barbarian";
    barbarian.level = 20;
    barbarian.maxHealth = 100;
    barbarian.health = 100;
    barbarian.skills["Fury"] = {"Fury", 20, SkillMastery::Normal};
    PartySeed seed;
    seed.members = {barbarian};
    Party party;
    party.seed(seed);

    const ClassAbilityCastResult result = castClassAbility(party, world,
        ClassAbilityCast{.spellId = spellIdValue(SpellId::FuryTerrify), .casterMemberIndex = 0, .skillLevel = 20,
            .skillMastery = SkillMastery::Normal, .spendBar = false, .casterX = 0.0f, .casterY = 0.0f,
            .casterZ = fixture.ground(0.0f, 0.0f)},
        "Terrify");
    REQUIRE(result.succeeded);
    CHECK_EQ(result.frightened, 2);

    // (4 + 0.05 x 20) s; Standard holds it whole.
    CHECK_EQ(world.mapActorState(*near)->fearRemainingSeconds, doctest::Approx(5.0f));
    CHECK_EQ(world.mapActorState(*edge)->fearRemainingSeconds, doctest::Approx(5.0f));
    CHECK_EQ(world.mapActorState(*far)->fearRemainingSeconds, doctest::Approx(0.0f));

    // A hit from the party frees the monster it strikes.
    const OutdoorWorldRuntime::MapActorState &actor = *world.mapActorState(*near);
    REQUIRE(world.applyPartyAttackToMapActor(*near, 1, 0.0f, 0.0f, actor.preciseZ + 96.0f));
    CHECK_EQ(world.mapActorState(*near)->fearRemainingSeconds, doctest::Approx(0.0f));
    CHECK_GT(world.mapActorState(*edge)->fearRemainingSeconds, 0.0f);
}
