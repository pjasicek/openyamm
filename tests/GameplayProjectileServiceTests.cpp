#include "doctest/doctest.h"

#include "game/SpriteObjectDefs.h"
#include "game/audio/SoundIds.h"
#include "game/gameplay/ArmageddonSpell.h"
#include "game/gameplay/GameplayProjectileService.h"
#include "game/maps/MapRuntimeRestrictions.h"
#include "game/maps/SaveSections.h"
#include "game/fx/FxSharedTypes.h"
#include "game/fx/ParticleRecipes.h"
#include "game/fx/ParticleSystem.h"
#include "game/fx/SpellGeometry.h"
#include "game/fx/WorldFxRenderResources.h"
#include "game/party/Party.h"
#include "game/party/SkillData.h"
#include "game/party/SpellIds.h"
#include "game/tables/ObjectTable.h"

#include <algorithm>
#include <cctype>
#include <filesystem>
#include <fstream>
#include <map>
#include <optional>
#include <set>
#include <sstream>
#include <string>
#include <utility>
#include <vector>

using OpenYAMM::Game::GameplayProjectileEndPresentationState;
using OpenYAMM::Game::GameplayProjectileService;
using OpenYAMM::Game::ObjectDescSparesParty;
using OpenYAMM::Game::ObjectTable;
using OpenYAMM::Game::SoundId;
using OpenYAMM::Game::SkillMastery;
using OpenYAMM::Game::SpellId;
using OpenYAMM::Game::FxRecipes::ProjectileRecipe;

namespace
{
GameplayProjectileService::ProjectileState makePartyProjectile(int damage = 10)
{
    GameplayProjectileService::ProjectileState projectile = {};
    projectile.projectileId = 42;
    projectile.sourceKind = GameplayProjectileService::ProjectileState::SourceKind::Party;
    projectile.sourceId = 1;
    projectile.damage = damage;
    return projectile;
}

GameplayProjectileService::ProjectileState makeActorProjectile(uint32_t sourceActorId = 10)
{
    GameplayProjectileService::ProjectileState projectile = {};
    projectile.projectileId = 84;
    projectile.sourceKind = GameplayProjectileService::ProjectileState::SourceKind::Actor;
    projectile.sourceId = sourceActorId;
    projectile.damage = 9;
    return projectile;
}

float storedReferenceRoundParticleSize(float particleSize = 1.0f)
{
    return particleSize * 24.0f / 5.04f;
}
}

TEST_CASE("restored spell geometry clips the fire rim to walls and follows the floor without resampling")
{
    using namespace OpenYAMM::Game;
    SpellGeometry spells;
    int samples = 0;
    spells.ringOfFire({0, 0, 0}, 180.0f, [&](float x, float y) -> std::optional<float>
    {
        ++samples;
        if (x > 64.0f)
        {
            return std::nullopt;
        }
        return y * 0.1f;
    });
    const int sampled = samples;
    REQUIRE(sampled > 0);
    std::vector<WorldFxParticleVertex> alpha;
    std::vector<WorldFxParticleVertex> light;
    spells.advance(0.22f);
    spells.append(alpha, light, {0, 0, 140});
    CHECK(alpha.empty());
    REQUIRE_FALSE(light.empty());
    CHECK(light.size() % 3 == 0);
    CHECK(std::ranges::all_of(light, [](const WorldFxParticleVertex &v) { return v.x <= 64.0f; }));
    CHECK(std::ranges::any_of(light, [](const WorldFxParticleVertex &v) { return v.x <= -179.9f; }));
    CHECK(std::ranges::any_of(light, [](const WorldFxParticleVertex &v) { return v.z < -13.9f; }));
    CHECK(samples == sampled);
    spells.advance(0.54f);
    CHECK(spells.empty());

    // The full Master radius has wider chords even on level ground.
    spells.ringOfFire({0, 0, 0}, 610.8f, [](float, float) { return 0.0f; });
    spells.advance(0.22f);
    light.clear();
    spells.append(alpha, light, {0, 0, 140});
    CHECK(std::ranges::any_of(light, [](const WorldFxParticleVertex &v) { return v.x > 610.0f; }));
}

TEST_CASE("restored spell geometry replaces both missile sprites even for borrowed object names")
{
    using namespace OpenYAMM::Game;
    for (const SpellId id : {SpellId::FireBlast, SpellId::SpiritArrow})
    {
        const ProjectileRecipe recipe = FxRecipes::classifyProjectileRecipe(int(id), "Fire Bolt", "spell102", 0);
        const bool fire = id == SpellId::FireBlast;
        CHECK(recipe == (fire ? ProjectileRecipe::FireBlast : ProjectileRecipe::SpiritArrow));
        CHECK_FALSE(FxRecipes::projectileFxRecipe(recipe).renderProjectileBillboard);
        CHECK(FxRecipes::projectileRecipeUsesDedicatedImpactFx(recipe));
        CHECK_FALSE(FxRecipes::projectileRecipeShowsImpactBillboard(recipe));
        SpellGeometry spells;
        GameplayProjectilePresentationState shot;
        shot.velocityX = 1600;
        shot.x = 800;
        shot.timeSinceCreatedTicks = 64;
        spells.flight(shot, recipe, 144);
        std::vector<WorldFxParticleVertex> alpha;
        std::vector<WorldFxParticleVertex> light;
        spells.append(alpha, light, {0, 0, 144});
        REQUIRE_FALSE(light.empty());
        CHECK(std::ranges::all_of(light, [](const WorldFxParticleVertex &v)
        {
            return std::isfinite(v.x) && std::isfinite(v.y) && std::isfinite(v.z);
        }));
        spells.advance(0.01f);
        CHECK(spells.empty());
        GameplayProjectileImpactPresentationState impact;
        impact.flightDirectionX = 1.0f;
        spells.impact(impact, recipe);
        CHECK(spells.empty() == !fire);
        impact.targetActorIndex = 0;
        spells.impact(impact, recipe);
        CHECK_FALSE(spells.empty());
        spells.advance(0.36f);
        CHECK(spells.empty());
    }
}

TEST_CASE("restored spell geometry snapshots moon shafts and reserves soul extraction for a fatal result")
{
    using namespace OpenYAMM::Game;
    SpellGeometry spells;
    std::vector<WorldFxParticleVertex> alpha;
    std::vector<WorldFxParticleVertex> light;
    const bx::Vec3 eye = {0, 0, 120};
    const bx::Vec3 chest = {350, 0, 120};
    spells.fingerOfDeath(eye, chest, FingerOfDeathOutcome::Invalid);
    CHECK(spells.empty());
    for (const FingerOfDeathOutcome outcome :
        {FingerOfDeathOutcome::Immune, FingerOfDeathOutcome::Wounds, FingerOfDeathOutcome::Fatal})
    {
        spells.fingerOfDeath(eye, chest, outcome);
        spells.advance(0.48f);
        light.clear();
        spells.append(alpha, light, eye);
        CHECK(light.empty() == (outcome != FingerOfDeathOutcome::Fatal));
        spells.advance(0.31f);
        CHECK(spells.empty());
    }
    light.clear();
    spells.moonRay({350, 0, 0}, 100.0f);
    spells.moonRay({500, 60, 10}, 130.0f);
    spells.advance(0.14f);
    spells.append(alpha, light, eye);
    CHECK(std::ranges::any_of(light, [](const WorldFxParticleVertex &v) { return v.z > 800; }));
    CHECK(std::ranges::any_of(light, [](const WorldFxParticleVertex &v) { return v.x > 500; }));
    spells.advance(0.7f);
    CHECK(spells.empty());
}

TEST_CASE("actor disintegration particles are bounded, expire and resume at the death clock")
{
    using namespace OpenYAMM::Game;
    ParticleSystem particles;
    FxRecipes::spawnActorDisintegrationParticles(particles, 42, 10, 20, 30, 179, 0, 1.25f);
    CHECK(particles.particleCount() == 80);
    const ParticleSystem::DebugStats stats = particles.debugStats();
    CHECK(stats.activeByMaterial[size_t(FxParticleMaterial::Mist)] == 64);
    CHECK(stats.activeByMaterial[size_t(FxParticleMaterial::Smoke)] == 16);
    particles.update(0.5f);
    ParticleSystem resumed;
    FxRecipes::spawnActorDisintegrationParticles(resumed, 42, 10, 20, 30, 179, 0.5f, 1.25f);
    REQUIRE(resumed.particleCount() == particles.particleCount());
    for (size_t i = 0; i < particles.particleCount(); ++i)
    {
        CHECK(resumed.particles()[i].z == doctest::Approx(particles.particles()[i].z));
    }
    particles.update(1.0f);
    CHECK(particles.particleCount() == 0);
    FxRecipes::spawnActorDisintegrationParticles(particles, 42, 10, 20, 30, 179, 1.25f, 1.25f);
    CHECK(particles.particleCount() == 0);
    for (uint32_t i = 0; i < 100; ++i)
    {
        FxRecipes::spawnActorDisintegrationParticles(particles, i, 10, 20, 30, 179, 0, 1.25f);
    }
    CHECK(particles.particleCount() == particles.maxParticleCount());
    particles.update(1.3f);
    CHECK(particles.particleCount() == 0);
}

TEST_CASE("projectile area impact hits party and filters actors without map runtime")
{
    GameplayProjectileService service;
    GameplayProjectileService::ProjectileAreaImpactInput input = {};
    input.impactX = 0.0f;
    input.impactY = 0.0f;
    input.impactZ = 64.0f;
    input.impactRadius = 128.0f;
    input.partyX = 40.0f;
    input.partyY = 0.0f;
    input.partyZ = 0.0f;
    input.partyCollisionRadius = 32.0f;
    input.partyCollisionHeight = 128.0f;
    input.canHitParty = true;

    GameplayProjectileService::ProjectileAreaImpactActorFacts hitActor = {};
    hitActor.actorIndex = 3;
    hitActor.actorId = 100;
    hitActor.x = 80.0f;
    hitActor.y = 0.0f;
    hitActor.z = 0.0f;
    hitActor.radius = 32;
    hitActor.height = 128;
    input.actors.push_back(hitActor);

    GameplayProjectileService::ProjectileAreaImpactActorFacts directActor = hitActor;
    directActor.actorIndex = 4;
    directActor.actorId = 101;
    directActor.directImpactActor = true;
    input.actors.push_back(directActor);

    GameplayProjectileService::ProjectileAreaImpactActorFacts friendlyActor = hitActor;
    friendlyActor.actorIndex = 5;
    friendlyActor.actorId = 102;
    friendlyActor.friendlyToProjectileSource = true;
    input.actors.push_back(friendlyActor);

    const GameplayProjectileService::ProjectileAreaImpact impact =
        service.buildProjectileAreaImpact(makePartyProjectile(12), input);

    CHECK(impact.hitParty);
    CHECK_EQ(impact.partyDamage, 12);
    REQUIRE_EQ(impact.actorHits.size(), 1u);
    CHECK_EQ(impact.actorHits.front().actorIndex, 3u);
    CHECK_EQ(impact.actorHits.front().damage, 12);
}

TEST_CASE("a SparesParty object's burst spares the party at point-blank and still hurts the monsters in it")
{
    // Hesper's Blaster Cannon orb (DECISIONS H-108): a Carnage-like burst that never harms a party; a plain party
    // burst (a Carnage arrow, Fireball) still does.
    GameplayProjectileService service;
    GameplayProjectileService::ProjectileAreaImpactInput input = {};
    input.impactX = 0.0f;
    input.impactY = 0.0f;
    input.impactZ = 64.0f;
    input.impactRadius = 512.0f;
    input.partyX = 0.0f;
    input.partyY = 0.0f;
    input.partyZ = 0.0f;
    input.partyCollisionRadius = 32.0f;
    input.partyCollisionHeight = 128.0f;
    input.canHitParty = true;
    GameplayProjectileService::ProjectileAreaImpactActorFacts actor = {};
    actor.actorIndex = 7;
    actor.actorId = 200;
    actor.x = 90.0f;
    actor.radius = 32;
    actor.height = 128;
    input.actors.push_back(actor);

    GameplayProjectileService::ProjectileState plain = makePartyProjectile(40);
    plain.explosionRadius = 512.0f;
    GameplayProjectileService::ProjectileState sparing = plain;
    sparing.objectFlags |= ObjectDescSparesParty;

    const GameplayProjectileService::ProjectileAreaImpact plainImpact =
        service.buildProjectileAreaImpact(plain, input);
    const GameplayProjectileService::ProjectileAreaImpact sparingImpact =
        service.buildProjectileAreaImpact(sparing, input);

    CHECK(plainImpact.hitParty);
    CHECK_FALSE(GameplayProjectileService::blastSparesParties(plain));
    CHECK(GameplayProjectileService::blastSparesParties(sparing));
    CHECK_FALSE(sparingImpact.hitParty);
    REQUIRE_EQ(sparingImpact.actorHits.size(), 1u);
    CHECK_EQ(sparingImpact.actorHits.front().actorIndex, 7u);
    CHECK_EQ(sparingImpact.actorHits.front().damage, 40);

    // A summon and a hostile caster use the same projectile. Only the hostile one can strike a party.
    input.nonPartyProjectileDamage = 30;
    for (SpellId spell : {SpellId::Fireball, SpellId::MeteorShower, SpellId::RockBlast})
    {
        GameplayProjectileService::ProjectileState shot = makeActorProjectile();
        shot.spellId = int(spell);
        CHECK(service.canProjectileCollideWithParty(shot));
        CHECK(service.buildProjectileAreaImpact(shot, input).hitParty);

        shot.fromSummonedMonster = true;
        CHECK_FALSE(service.canProjectileCollideWithParty(shot));
        CHECK(GameplayProjectileService::blastSparesParties(shot));
        const auto blast = service.buildProjectileAreaImpact(shot, input);
        CHECK_FALSE(blast.hitParty);
        REQUIRE_EQ(blast.actorHits.size(), 1u);
        CHECK_EQ(blast.actorHits.front().damage, 30);
    }

    // The flag's name in an object_list.txt row.
    ObjectTable objects;
    REQUIRE(objects.loadRows({{"HH cannon plasma orb", "null", "23010", "16", "16", "768", "4000", "0",
        "0x00000000", "0", "0", "0", "LifeTime,NoPickup,NoGravity,FlagOnIntercept,SparesParty"}}));
    REQUIRE(objects.findByObjectId(23010) != nullptr);
    CHECK_EQ(objects.findByObjectId(23010)->flags & ObjectDescSparesParty, ObjectDescSparesParty);
}

TEST_CASE("monster spell projectile damage uses spell dice instead of monster level fallback")
{
    GameplayProjectileService service;
    GameplayProjectileService::ProjectilePartyImpactDamageInput input = {};
    input.sourceKind = GameplayProjectileService::ProjectileState::SourceKind::Actor;
    input.hasMonsterFacts = true;
    input.monsterLevel = 25;
    input.monsterAbility = GameplayProjectileService::MonsterAttackAbility::Spell1;
    input.spellId = static_cast<int>(SpellId::LightningBolt);
    input.spell1Damage.diceSides = 8;
    input.spell1Damage.skillLevel = 7;
    input.spell1Damage.skillMastery = SkillMastery::Master;

    for (int rollIndex = 0; rollIndex < 32; ++rollIndex)
    {
        const int damage = service.resolveProjectilePartyImpactDamage(input);
        CHECK_GE(damage, 7);
        CHECK_LE(damage, 56);
    }
}

TEST_CASE("a no-magic map's restrictions: one ward for a party, magic on both sides at its share for a solo run")
{
    OpenYAMM::Game::MapRuntimeRestrictions open = {};
    CHECK(open.allowsSpellcasting(false));
    CHECK(open.allowsMonsterSpellcasting(false));
    CHECK(open.allowsMonsterSpellcasting(true));
    CHECK_EQ(open.spellDamagePercent(true), 100);

    // Darzog's Tower.
    OpenYAMM::Game::MapRuntimeRestrictions tower = {};
    tower.allowSpellcasting = false;
    tower.allowSoloSpellcasting = true;
    tower.allowMonsterSpellcasting = false;
    tower.soloSpellDamagePercent = 50;
    CHECK_FALSE(tower.allowsSpellcasting(false));
    CHECK(tower.allowsSpellcasting(true));
    CHECK_FALSE(tower.allowsMonsterSpellcasting(false));
    CHECK(tower.allowsMonsterSpellcasting(true));
    CHECK_EQ(tower.spellDamagePercent(false), 100);
    CHECK_EQ(tower.spellDamagePercent(true), 50);

    // Without the solo lift the monsters' ward holds for a solo run too.
    OpenYAMM::Game::MapRuntimeRestrictions monstersOnly = {};
    monstersOnly.allowMonsterSpellcasting = false;
    CHECK_FALSE(monstersOnly.allowsMonsterSpellcasting(true));

    CHECK_EQ(OpenYAMM::Game::MapRuntimeRestrictions::scaledSpellDamage(41, 100), 41);
    CHECK_EQ(OpenYAMM::Game::MapRuntimeRestrictions::scaledSpellDamage(41, 50), 20);
    CHECK_EQ(OpenYAMM::Game::MapRuntimeRestrictions::scaledSpellDamage(1, 50), 1);
    CHECK_EQ(OpenYAMM::Game::MapRuntimeRestrictions::scaledSpellDamage(0, 50), 0);
}

TEST_CASE("a map's spell damage share halves a monster's and an event's spells, not attacks, event missiles or the party's")
{
    GameplayProjectileService service;
    GameplayProjectileService::ProjectilePartyImpactDamageInput input = {};
    input.sourceKind = GameplayProjectileService::ProjectileState::SourceKind::Actor;
    input.hasMonsterFacts = true;
    input.monsterLevel = 25;
    input.monsterAbility = GameplayProjectileService::MonsterAttackAbility::Spell1;
    input.spellId = static_cast<int>(SpellId::LightningBolt);
    input.spell1Damage.diceSides = 8;
    input.spell1Damage.skillLevel = 7;
    input.spell1Damage.skillMastery = SkillMastery::Master;
    input.spellDamagePercent = 50;

    for (int rollIndex = 0; rollIndex < 32; ++rollIndex)
    {
        const int damage = service.resolveProjectilePartyImpactDamage(input);
        CHECK_GE(damage, 3);
        CHECK_LE(damage, 28);
    }

    // A spell missile that carries its damage.
    input.projectileDamage = 40;
    CHECK_EQ(service.resolveProjectilePartyImpactDamage(input), 20);

    input.monsterAbility = GameplayProjectileService::MonsterAttackAbility::Attack1;
    input.spellId = 0;
    CHECK_EQ(service.resolveProjectilePartyImpactDamage(input), 40);

    // The party's spells take the share as they are rolled (PartySpellSystem, partyWorldSpellDamage).
    input.sourceKind = GameplayProjectileService::ProjectileState::SourceKind::Party;
    input.monsterAbility = GameplayProjectileService::MonsterAttackAbility::Spell1;
    CHECK_EQ(service.resolveProjectilePartyImpactDamage(input), 40);

    // An event's missile (spell id 0) keeps its carried damage; an event's spell rolls its own at the share (D-193).
    input.sourceKind = GameplayProjectileService::ProjectileState::SourceKind::Actor;
    input.eventSource = true;
    input.spellId = 0;
    CHECK_EQ(service.resolveProjectilePartyImpactDamage(input), 40);
    input.sourceKind = GameplayProjectileService::ProjectileState::SourceKind::Event;
    input.spellId = static_cast<int>(SpellId::FireBolt);
    input.skillLevel = 10;
    CHECK_EQ(service.resolveProjectilePartyImpactDamage(input), 10);
    input.spellDamagePercent = 100;
    CHECK_EQ(service.resolveProjectilePartyImpactDamage(input), 20);
    input.spellDamagePercent = 50;

    // A world-rolled party spell (Fire Spike, Armageddon) without the rules' roll keeps the world's, at the share.
    CHECK_EQ(GameplayProjectileService::partyWorldSpellDamage(nullptr, nullptr, 0,
                 static_cast<int>(SpellId::Armageddon), 10, uint32_t(SkillMastery::Master), 60, 50),
        30);
    CHECK_EQ(GameplayProjectileService::partyWorldSpellDamage(nullptr, nullptr, 0,
                 static_cast<int>(SpellId::Armageddon), 10, uint32_t(SkillMastery::Master), 60, 100),
        60);
}

TEST_CASE("Armageddon's strike on its own party takes the map's spell damage share (D-193)")
{
    OpenYAMM::Game::ArmageddonState state;
    state.skillLevel = 10;

    for (const auto &[percent, loss] : {std::pair{50, 30}, std::pair{100, 60}})
    {
        OpenYAMM::Game::Party party;
        party.seed(OpenYAMM::Game::Party::createDefaultSeed());
        REQUIRE_FALSE(party.members().empty());
        party.member(0)->health = 500;
        party.member(0)->maxHealth = 500;
        OpenYAMM::Game::applyArmageddonToParty(state, party, percent);
        INFO("percent=" << percent);
        CHECK_EQ(500 - party.member(0)->health, loss);
    }
}

TEST_CASE("monster attack projectile damage rolls monster table dice")
{
    GameplayProjectileService service;
    GameplayProjectileService::ProjectilePartyImpactDamageInput input = {};
    input.sourceKind = GameplayProjectileService::ProjectileState::SourceKind::Actor;
    input.hasMonsterFacts = true;
    input.monsterLevel = 25;
    input.monsterAbility = GameplayProjectileService::MonsterAttackAbility::Attack1;
    input.attack1Damage.diceRolls = 2;
    input.attack1Damage.diceSides = 4;
    input.attack1Damage.bonus = 3;

    for (int rollIndex = 0; rollIndex < 32; ++rollIndex)
    {
        const int damage = service.resolveProjectilePartyImpactDamage(input);
        CHECK_GE(damage, 5);
        CHECK_LE(damage, 11);
    }
}

TEST_CASE("sparks projectile keeps lighting but skips emitted particles")
{
    const ProjectileRecipe recipe = OpenYAMM::Game::FxRecipes::classifyProjectileRecipe(
        static_cast<int>(SpellId::Sparks),
        "Sparks",
        "spell02",
        0);
    OpenYAMM::Game::ParticleSystem particleSystem;
    OpenYAMM::Game::FxRecipes::ProjectileSpawnContext context = {};
    context.spellId = static_cast<int>(SpellId::Sparks);
    context.objectName = "Sparks";
    context.spriteName = "spell02";

    CHECK(recipe == ProjectileRecipe::Sparks);
    OpenYAMM::Game::FxRecipes::spawnProjectileTrailParticles(particleSystem, context, recipe);
    CHECK_EQ(particleSystem.particleCount(), 0u);
    CHECK(OpenYAMM::Game::FxRecipes::projectileRecipeUsesDedicatedImpactFx(recipe));
    CHECK_GT(OpenYAMM::Game::FxRecipes::projectileRecipeGlowRadius(recipe), 0.0f);

    OpenYAMM::Game::FxRecipes::ImpactSpawnContext impactContext = {};
    impactContext.recipe = recipe;
    impactContext.objectName = "Sparks";
    impactContext.spriteName = "spell02";
    OpenYAMM::Game::FxRecipes::spawnImpactParticles(particleSystem, impactContext);
    REQUIRE_EQ(particleSystem.particleCount(), 8u);

    for (const OpenYAMM::Game::FxParticleState &particle : particleSystem.particles())
    {
        CHECK_EQ(particle.startColorAbgr, 0xff14c8c8u);
        CHECK_EQ(particle.size, doctest::Approx(24.0f));
        CHECK_EQ(particle.endSize, doctest::Approx(24.0f));
        CHECK(particle.tag == OpenYAMM::Game::FxParticleTag::Impact);
    }
}

TEST_CASE("energy blaster projectile has no trail particles but keeps dedicated impact fx")
{
    const ProjectileRecipe recipe = OpenYAMM::Game::FxRecipes::classifyProjectileRecipe(
        0,
        "Laser",
        "lzrbolt",
        0);
    OpenYAMM::Game::ParticleSystem particleSystem;
    OpenYAMM::Game::FxRecipes::ProjectileSpawnContext context = {};
    context.objectName = "Laser";
    context.spriteName = "lzrbolt";

    OpenYAMM::Game::FxRecipes::spawnProjectileTrailParticles(particleSystem, context, recipe);

    CHECK(recipe == ProjectileRecipe::Blaster);
    CHECK_EQ(particleSystem.particleCount(), 0u);
    CHECK_EQ(OpenYAMM::Game::FxRecipes::projectileRecipeGlowRadius(recipe), 0.0f);
    CHECK(OpenYAMM::Game::FxRecipes::projectileRecipeUsesDedicatedImpactFx(recipe));
}

TEST_CASE("monster elemental bolts use projectile colors and hanging trail recipes")
{
    struct Fixture
    {
        const char *pObjectName = "";
        const char *pSpriteName = "";
        ProjectileRecipe expectedRecipe = ProjectileRecipe::None;
        uint32_t expectedColorAbgr = 0xffffffffu;
    };

    const Fixture fixtures[] = {
        {"air", "spell101", ProjectileRecipe::MonsterAirBolt, 0xffffaa0au},
        {"earth", "spell102", ProjectileRecipe::MonsterEarthBolt, 0xff0e315cu},
        {"fire", "spell103", ProjectileRecipe::MonsterFireBolt, 0xff1e3cffu},
        {"water", "spell104", ProjectileRecipe::MonsterWaterBolt, 0xffd06200u},
        {"body", "", ProjectileRecipe::MonsterBodyBolt, 0xff50b40au},
        {"mind", "", ProjectileRecipe::MonsterMindBolt, 0xff05c8c8u},
        {"spirit", "", ProjectileRecipe::MonsterSpiritBolt, 0xffffaa0au},
        {"light", "spell106", ProjectileRecipe::MonsterLightBolt, 0xffffffffu},
        {"dark", "spell107", ProjectileRecipe::MonsterDarkBolt, 0xff7e7e7eu},
    };

    for (const Fixture &fixture : fixtures)
    {
        const ProjectileRecipe recipe = OpenYAMM::Game::FxRecipes::classifyProjectileRecipe(
            0,
            fixture.pObjectName,
            fixture.pSpriteName,
            0);
        const OpenYAMM::Game::FxRecipes::ProjectileFxRecipe &fxRecipe =
            OpenYAMM::Game::FxRecipes::projectileFxRecipe(recipe);

        CHECK(recipe == fixture.expectedRecipe);
        CHECK(OpenYAMM::Game::FxRecipes::projectileRecipeUsesHangingProjectileTrail(recipe));
        CHECK_EQ(OpenYAMM::Game::FxRecipes::projectileRecipeColorAbgr(recipe), fixture.expectedColorAbgr);
        CHECK(fxRecipe.trailPrimitive == OpenYAMM::Game::FxRecipes::ProjectileFxPrimitive::HangingTrail);
        CHECK(fxRecipe.impactPrimitive == OpenYAMM::Game::FxRecipes::ProjectileFxPrimitive::SingleCollisionBurst);
    }
}

TEST_CASE("Hanging trail emits first and segment particles from previous and current positions")
{
    OpenYAMM::Game::ParticleSystem particleSystem;
    OpenYAMM::Game::FxRecipes::ProjectileSegmentSpawnContext context = {};
    context.projectileId = 77;
    context.currentX = 100.0f;
    context.currentY = 200.0f;
    context.currentZ = 300.0f;

    OpenYAMM::Game::FxRecipes::spawnHangingProjectileTrailParticles(
        particleSystem,
        context,
        ProjectileRecipe::MonsterFireBolt);

    REQUIRE_EQ(particleSystem.particleCount(), 2u);

    for (const OpenYAMM::Game::FxParticleState &particle : particleSystem.particles())
    {
        CHECK_EQ(particle.startColorAbgr, 0xff1e3cffu);
        CHECK_EQ(particle.endColorAbgr, 0x001e3cffu);
        CHECK_EQ(particle.size, doctest::Approx(storedReferenceRoundParticleSize()));
        CHECK_EQ(particle.endSize, doctest::Approx(storedReferenceRoundParticleSize()));
        CHECK_GE(particle.lifetimeSeconds, 1.0f);
        CHECK_LE(particle.lifetimeSeconds, 2.0f);
        CHECK(particle.motion == OpenYAMM::Game::FxParticleMotion::Ascend);
        CHECK(particle.tag == OpenYAMM::Game::FxParticleTag::Trail);
    }

    context.hasPreviousPosition = true;
    context.previousX = 100.0f;
    context.previousY = 200.0f;
    context.previousZ = 300.0f;
    context.currentX = 132.0f;
    context.currentY = 220.0f;
    context.currentZ = 308.0f;

    OpenYAMM::Game::FxRecipes::spawnHangingProjectileTrailParticles(
        particleSystem,
        context,
        ProjectileRecipe::MonsterFireBolt);

    REQUIRE_EQ(particleSystem.particleCount(), 6u);
    const OpenYAMM::Game::FxParticleState &midpointParticle = particleSystem.particles()[2];
    const OpenYAMM::Game::FxParticleState &currentParticle = particleSystem.particles()[4];

    CHECK_EQ(midpointParticle.x, doctest::Approx(120.0f));
    CHECK_EQ(midpointParticle.y, doctest::Approx(210.0f));
    CHECK_EQ(midpointParticle.z, doctest::Approx(304.0f));
    CHECK_EQ(currentParticle.x, doctest::Approx(136.0f));
    CHECK_EQ(currentParticle.y, doctest::Approx(220.0f));
    CHECK_EQ(currentParticle.z, doctest::Approx(308.0f));

    for (size_t particleIndex = 2; particleIndex < particleSystem.particles().size(); ++particleIndex)
    {
        const OpenYAMM::Game::FxParticleState &particle = particleSystem.particles()[particleIndex];
        CHECK_EQ(particle.size, doctest::Approx(storedReferenceRoundParticleSize()));
        CHECK_EQ(particle.endSize, doctest::Approx(storedReferenceRoundParticleSize()));
        CHECK_GE(particle.lifetimeSeconds, 0.75f);
        CHECK_LE(particle.lifetimeSeconds, 1.25f);
    }
}

TEST_CASE("Stun particle sizes use reference particle size units")
{
    OpenYAMM::Game::ParticleSystem particleSystem;
    OpenYAMM::Game::FxRecipes::ProjectileSegmentSpawnContext context = {};
    context.projectileId = 88;
    context.currentX = 12.0f;
    context.currentY = 24.0f;
    context.currentZ = 36.0f;

    OpenYAMM::Game::FxRecipes::spawnStunTrailParticles(
        particleSystem,
        context,
        ProjectileRecipe::Stun);

    REQUIRE_EQ(particleSystem.particleCount(), 1u);
    CHECK_EQ(particleSystem.particles()[0].size, doctest::Approx(storedReferenceRoundParticleSize(1.0f)));

    context.hasPreviousPosition = true;
    context.previousX = context.currentX;
    context.previousY = context.currentY;
    context.previousZ = context.currentZ;
    context.currentX = 44.0f;

    OpenYAMM::Game::FxRecipes::spawnStunTrailParticles(
        particleSystem,
        context,
        ProjectileRecipe::Stun);

    REQUIRE_EQ(particleSystem.particleCount(), 3u);
    CHECK_EQ(particleSystem.particles()[1].size, doctest::Approx(storedReferenceRoundParticleSize(3.0f)));
    CHECK_EQ(particleSystem.particles()[2].size, doctest::Approx(storedReferenceRoundParticleSize(2.0f)));
}

TEST_CASE("Projectile metadata marks particle-only spell projectiles")
{
    const ProjectileRecipe particleOnlyRecipes[] = {
        ProjectileRecipe::FireBolt,
        ProjectileRecipe::Fireball,
        ProjectileRecipe::PoisonSpray,
        ProjectileRecipe::AcidBurst,
        ProjectileRecipe::LightBolt,
        ProjectileRecipe::LightningBolt,
        ProjectileRecipe::Sunray,
    };

    for (const ProjectileRecipe recipe : particleOnlyRecipes)
    {
        const OpenYAMM::Game::FxRecipes::ProjectileFxRecipe &fxRecipe =
            OpenYAMM::Game::FxRecipes::projectileFxRecipe(recipe);

        CHECK_FALSE(fxRecipe.renderProjectileBillboard);
    }
}

TEST_CASE("Segment projectile metadata covers lightning and sunray")
{
    struct Fixture
    {
        int spellId = 0;
        const char *pObjectName = "";
        const char *pSpriteName = "";
        ProjectileRecipe expectedRecipe = ProjectileRecipe::None;
        uint32_t expectedColorAbgr = 0xffffffffu;
        float expectedLightRadius = 0.0f;
    };

    const Fixture fixtures[] = {
        {
            static_cast<int>(SpellId::LightningBolt),
            "Lightning Bolt",
            "spell18",
            ProjectileRecipe::LightningBolt,
            0xff14c8c8u,
            256.0f
        },
        {
            static_cast<int>(SpellId::Sunray),
            "Sunray",
            "spell87",
            ProjectileRecipe::Sunray,
            0xffffffffu,
            128.0f
        },
    };

    for (const Fixture &fixture : fixtures)
    {
        const ProjectileRecipe recipe = OpenYAMM::Game::FxRecipes::classifyProjectileRecipe(
            fixture.spellId,
            fixture.pObjectName,
            fixture.pSpriteName,
            0);
        const OpenYAMM::Game::FxRecipes::ProjectileFxRecipe &fxRecipe =
            OpenYAMM::Game::FxRecipes::projectileFxRecipe(recipe);

        CHECK(recipe == fixture.expectedRecipe);
        CHECK(fxRecipe.trailPrimitive == OpenYAMM::Game::FxRecipes::ProjectileFxPrimitive::SegmentProjectile);
        CHECK_FALSE(fxRecipe.renderProjectileBillboard);
        CHECK_EQ(OpenYAMM::Game::FxRecipes::projectileRecipeColorAbgr(recipe), fixture.expectedColorAbgr);
        CHECK_EQ(OpenYAMM::Game::FxRecipes::projectileRecipeGlowRadius(recipe), doctest::Approx(
            fixture.expectedLightRadius));
    }
}

TEST_CASE("Normal-sprite projectile families do not get particle-only recipes")
{
    struct Fixture
    {
        int spellId = 0;
        const char *pObjectName = "";
        const char *pSpriteName = "";
        ProjectileRecipe expectedRecipe = ProjectileRecipe::None;
    };

    const Fixture fixtures[] = {
        {0, "FireArrow", "FrArw", ProjectileRecipe::FireArrow},
        {static_cast<int>(SpellId::DeadlySwarm), "Deadly Swarm", "spell37", ProjectileRecipe::DeadlySwarm},
        {0, "Deadly Swarm", "spell37", ProjectileRecipe::DeadlySwarm},
        {static_cast<int>(SpellId::PrismaticLight), "Prismatic Light", "spell84", ProjectileRecipe::PrismaticLight},
        {static_cast<int>(SpellId::ShrinkingRay), "Shrinking Ray", "spell92", ProjectileRecipe::ShrinkingRay},
        {static_cast<int>(SpellId::Lifedrain), "LifeDrain", "spell107", ProjectileRecipe::Lifedrain},
        // Chest traps share the monster missiles' sprites.
        {0, "FireTrap", "spell103", ProjectileRecipe::FireTrap},
        {0, "ElecTrap", "spell101", ProjectileRecipe::ElecTrap},
        {0, "ColdTrap", "spell104", ProjectileRecipe::ColdTrap},
        {0, "PoisonTrap", "spell105", ProjectileRecipe::PoisonTrap},
    };

    for (const Fixture &fixture : fixtures)
    {
        const ProjectileRecipe recipe = OpenYAMM::Game::FxRecipes::classifyProjectileRecipe(
            fixture.spellId,
            fixture.pObjectName,
            fixture.pSpriteName,
            0);
        const OpenYAMM::Game::FxRecipes::ProjectileFxRecipe &fxRecipe =
            OpenYAMM::Game::FxRecipes::projectileFxRecipe(recipe);

        // These recipes exist only so the enhanced style can bind them; classically they are plain.
        CHECK(recipe == fixture.expectedRecipe);
        CHECK(OpenYAMM::Game::FxRecipes::projectileRecipeIsBindingOnly(recipe));
        CHECK(fxRecipe.renderProjectileBillboard);
        CHECK_EQ(fxRecipe.trailPrimitive, OpenYAMM::Game::FxRecipes::ProjectileFxPrimitive::None);
        CHECK_EQ(OpenYAMM::Game::FxRecipes::projectileRecipeGlowRadius(recipe), doctest::Approx(0.0f));
        CHECK_FALSE(OpenYAMM::Game::FxRecipes::projectileRecipeUsesDedicatedImpactFx(recipe));
    }
}

TEST_CASE("FX-only projectile presentation still spawns dedicated impact state")
{
    GameplayProjectileService service;
    GameplayProjectileService::ProjectileState projectile = makePartyProjectile();
    projectile.visualMode = OpenYAMM::Game::GameplayProjectileVisualMode::FxOnly;
    projectile.spellId = static_cast<int>(SpellId::LightningBolt);
    projectile.objectName = "Lightning Bolt";
    projectile.objectSpriteName = "spell18";
    projectile.sectorId = 4;

    service.projectiles().push_back(projectile);

    std::vector<OpenYAMM::Game::GameplayProjectilePresentationState> projectiles;
    std::vector<OpenYAMM::Game::GameplayProjectileImpactPresentationState> impacts;
    service.collectProjectilePresentationState(projectiles, impacts);

    REQUIRE_EQ(projectiles.size(), 1u);
    CHECK(projectiles.front().visualMode == OpenYAMM::Game::GameplayProjectileVisualMode::FxOnly);
    CHECK_EQ(projectiles.front().objectName, "Lightning Bolt");

    GameplayProjectileService::ProjectileImpactVisualDefinition definition = {};
    definition.objectName = "Lightning Bolt Impact";
    definition.objectSpriteName = "spell18c";
    definition.lifetimeTicks = 16;
    definition.hasVisual = false;

    const GameplayProjectileService::ProjectileImpactSpawnResult impact =
        service.spawnProjectileImpactVisual(projectile, definition, 10.0f, 20.0f, 30.0f, false, 7);

    REQUIRE(impact.spawned);
    REQUIRE(impact.pImpact != nullptr);
    CHECK_EQ(impact.pImpact->sourceSpellId, static_cast<int>(SpellId::LightningBolt));
    CHECK_EQ(impact.pImpact->sourceObjectName, "Lightning Bolt");
    CHECK_EQ(impact.pImpact->sourceObjectSpriteName, "spell18");
    CHECK_EQ(impact.pImpact->sectorId, 4);
    CHECK_EQ(impact.pImpact->targetActorIndex, 7u);

    service.collectProjectilePresentationState(projectiles, impacts);
    REQUIRE_EQ(impacts.size(), 1u);
    CHECK_EQ(impacts.front().targetActorIndex, 7u);
}

TEST_CASE("Special impact primitives emit expected particle counts")
{
    struct Fixture
    {
        ProjectileRecipe recipe = ProjectileRecipe::None;
        const char *pObjectName = "";
        const char *pSpriteName = "";
        size_t expectedParticleCount = 0;
    };

    const Fixture fixtures[] = {
        {ProjectileRecipe::Fireball, "Fireball", "fire04", 11u},
        {ProjectileRecipe::FireSpike, "Fire Spike", "spell07", 8u},
        {ProjectileRecipe::MeteorShower, "Meteor Shower", "spell09", 24u},
        {ProjectileRecipe::Inferno, "Inferno", "spell10", 8u},
        {ProjectileRecipe::Incinerate, "Incinerate", "spell11", 20u},
        {ProjectileRecipe::Implosion, "Implosion", "spell57c", 1u},
        {ProjectileRecipe::Blades, "Blades", "spell39c", 10u},
        {ProjectileRecipe::Harm, "Harm", "spell70", 10u},
        {ProjectileRecipe::FlyingFist, "Flying Fist", "spell76", 10u},
        {ProjectileRecipe::Sharpmetal, "Shrap Metal", "spell93", 10u},
    };

    for (const Fixture &fixture : fixtures)
    {
        OpenYAMM::Game::ParticleSystem particleSystem;
        OpenYAMM::Game::FxRecipes::ImpactSpawnContext context = {};
        context.recipe = fixture.recipe;
        context.objectName = fixture.pObjectName;
        context.spriteName = fixture.pSpriteName;

        OpenYAMM::Game::FxRecipes::spawnImpactParticles(particleSystem, context);

        CHECK_EQ(particleSystem.particleCount(), fixture.expectedParticleCount);
    }
}

TEST_CASE("Harm recipe separates travel light color from impact blood color")
{
    const ProjectileRecipe recipe = OpenYAMM::Game::FxRecipes::classifyProjectileRecipe(
        static_cast<int>(SpellId::Harm),
        "Harm",
        "spell70",
        0);

    CHECK(recipe == ProjectileRecipe::Harm);
    CHECK_EQ(OpenYAMM::Game::FxRecipes::projectileRecipeColorAbgr(recipe), 0xff0f6464u);
    CHECK_EQ(OpenYAMM::Game::FxRecipes::projectileRecipeLightColorAbgr(recipe), 0xff0f6464u);
    CHECK_EQ(OpenYAMM::Game::FxRecipes::projectileRecipeImpactColorAbgr(recipe), 0xff0000f0u);
    CHECK_EQ(OpenYAMM::Game::FxRecipes::projectileRecipeGlowRadius(recipe), doctest::Approx(128.0f));
}

TEST_CASE("fireball and dragon breath impacts add full size red area pulse")
{
    const ProjectileRecipe recipes[] = {ProjectileRecipe::Fireball, ProjectileRecipe::DragonBreath};

    for (const ProjectileRecipe recipe : recipes)
    {
        OpenYAMM::Game::ParticleSystem particleSystem;
        OpenYAMM::Game::FxRecipes::ImpactSpawnContext context = {};
        context.recipe = recipe;
        context.objectName = recipe == ProjectileRecipe::Fireball ? "Fireball" : "Dragon Breath";
        context.spriteName = recipe == ProjectileRecipe::Fireball ? "fire04" : "spell97";

        OpenYAMM::Game::FxRecipes::spawnImpactParticles(particleSystem, context);

        const OpenYAMM::Game::FxParticleState *pPulse = nullptr;

        for (const OpenYAMM::Game::FxParticleState &particle : particleSystem.particles())
        {
            if (particle.motion == OpenYAMM::Game::FxParticleMotion::StaticFade
                && particle.blendMode == OpenYAMM::Game::FxParticleBlendMode::Additive
                && particle.alignment == OpenYAMM::Game::FxParticleAlignment::CameraFacing
                && particle.material == OpenYAMM::Game::FxParticleMaterial::SoftBlob
                && particle.tag == OpenYAMM::Game::FxParticleTag::Impact
                && particle.size >= 130.0f
                && particle.size < 140.0f
                && particle.endSize == particle.size)
            {
                pPulse = &particle;
                break;
            }
        }

        REQUIRE(pPulse != nullptr);
        CHECK_EQ(pPulse->startColorAbgr & 0xffu, 255u);
        CHECK_GT((pPulse->startColorAbgr >> 8) & 0xffu, 64u);
        CHECK_LT((pPulse->startColorAbgr >> 8) & 0xffu, 100u);
        CHECK_GT((pPulse->startColorAbgr >> 24) & 0xffu, 220u);
        CHECK_EQ(pPulse->endColorAbgr, pPulse->startColorAbgr);
        CHECK_GT(pPulse->fadeOutStartSeconds, 0.0f);
        CHECK_LT(pPulse->fadeOutStartSeconds, 0.01f);
        CHECK_LT(pPulse->lifetimeSeconds, 0.7f);
    }
}

TEST_CASE("fireball and spell dragon breath keep dedicated impact particles and show impact billboards")
{
    CHECK(OpenYAMM::Game::FxRecipes::projectileRecipeUsesDedicatedImpactFx(ProjectileRecipe::Fireball));
    CHECK(OpenYAMM::Game::FxRecipes::projectileRecipeShowsImpactBillboard(ProjectileRecipe::Fireball));
    CHECK(OpenYAMM::Game::FxRecipes::projectileRecipeUsesDedicatedImpactFx(ProjectileRecipe::DragonBreath));
    CHECK(OpenYAMM::Game::FxRecipes::projectileRecipeShowsImpactBillboard(ProjectileRecipe::DragonBreath));

    CHECK(OpenYAMM::Game::FxRecipes::projectileRecipeUsesDedicatedImpactFx(ProjectileRecipe::FireBolt));
    CHECK_FALSE(OpenYAMM::Game::FxRecipes::projectileRecipeShowsImpactBillboard(ProjectileRecipe::FireBolt));
    CHECK(OpenYAMM::Game::FxRecipes::projectileRecipeUsesDedicatedImpactFx(ProjectileRecipe::Sparks));
    CHECK_FALSE(OpenYAMM::Game::FxRecipes::projectileRecipeShowsImpactBillboard(ProjectileRecipe::Sparks));
}

TEST_CASE("projectile recipe debug names round trip and ignore separators")
{
    using OpenYAMM::Game::FxRecipes::projectileRecipeFromName;
    using OpenYAMM::Game::FxRecipes::projectileRecipeName;

    CHECK_EQ(projectileRecipeName(ProjectileRecipe::Implosion), "implosion");
    CHECK_EQ(projectileRecipeFromName("implosion"), ProjectileRecipe::Implosion);
    CHECK_EQ(projectileRecipeFromName("Dragon Breath"), ProjectileRecipe::DragonBreath);
    CHECK_EQ(projectileRecipeFromName("dragon-breath"), ProjectileRecipe::DragonBreath);
    CHECK_EQ(projectileRecipeFromName("ICE_BLAST_FALLOUT"), ProjectileRecipe::IceBlastFallout);
    CHECK_FALSE(projectileRecipeFromName("not-a-projectile"));
}

TEST_CASE("fireball and spell dragon breath travel particles are scaled without changing fire bolt")
{
    struct RecipeFixture
    {
        ProjectileRecipe recipe = ProjectileRecipe::None;
        int spellId = 0;
        const char *pObjectName = "";
        const char *pSpriteName = "";
        float expectedMinimumMaxSize = 0.0f;
        float expectedMaximumMaxSize = 0.0f;
    };

    const RecipeFixture fixtures[] = {
        {ProjectileRecipe::Fireball, static_cast<int>(SpellId::Fireball), "Fireball", "fire04", 20.0f, 50.0f},
        {
            ProjectileRecipe::DragonBreath,
            static_cast<int>(SpellId::DragonBreath),
            "Dragon Breath",
            "spell97",
            30.0f,
            60.0f
        },
        {ProjectileRecipe::FireBolt, static_cast<int>(SpellId::FireBolt), "Fire Bolt", "fire02", 0.0f, 25.0f},
    };

    for (const RecipeFixture &fixture : fixtures)
    {
        OpenYAMM::Game::ParticleSystem particleSystem;
        OpenYAMM::Game::FxRecipes::ProjectileSpawnContext context = {};
        context.projectileId = 42;
        context.spellId = fixture.spellId;
        context.objectName = fixture.pObjectName;
        context.spriteName = fixture.pSpriteName;
        context.velocityX = 256.0f;

        OpenYAMM::Game::FxRecipes::spawnProjectileTrailParticles(particleSystem, context, fixture.recipe);

        float maxParticleSize = 0.0f;

        for (const OpenYAMM::Game::FxParticleState &particle : particleSystem.particles())
        {
            maxParticleSize = std::max(maxParticleSize, particle.size);
        }

        CHECK_GT(maxParticleSize, fixture.expectedMinimumMaxSize);
        CHECK_LT(maxParticleSize, fixture.expectedMaximumMaxSize);
    }
}

TEST_CASE("projectile direct actor impact separates party and monster damage paths")
{
    GameplayProjectileService service;
    GameplayProjectileService::ProjectileDirectActorImpactInput input = {};
    input.actorIndex = 7;
    input.actorId = 200;
    input.damageMultiplier = 2;
    input.nonPartyProjectileDamage = 5;

    const GameplayProjectileService::ProjectileDirectActorImpact partyImpact =
        service.buildProjectileDirectActorImpact(makePartyProjectile(9), input);

    CHECK(partyImpact.applyPartyProjectileDamage);
    CHECK_FALSE(partyImpact.applyNonPartyProjectileDamage);
    CHECK(partyImpact.queuePartyProjectileActorEvent);
    CHECK_EQ(partyImpact.actorIndex, 7u);
    CHECK_EQ(partyImpact.actorId, 200u);
    CHECK_EQ(partyImpact.damage, 18);

    const GameplayProjectileService::ProjectileDirectActorImpact actorImpact =
        service.buildProjectileDirectActorImpact(makeActorProjectile(), input);

    CHECK_FALSE(actorImpact.applyPartyProjectileDamage);
    CHECK(actorImpact.applyNonPartyProjectileDamage);
    CHECK_FALSE(actorImpact.queuePartyProjectileActorEvent);
    CHECK_EQ(actorImpact.damage, 5);
}

TEST_CASE("projectile collision filters dead actor-source and friendly actors")
{
    GameplayProjectileService service;
    GameplayProjectileService::ProjectileCollisionActorFacts actorFacts = {};
    actorFacts.actorId = 20;

    CHECK(service.canProjectileCollideWithActor(makePartyProjectile(), actorFacts));

    actorFacts.actorId = 1;
    CHECK(service.canProjectileCollideWithActor(makePartyProjectile(), actorFacts));
    CHECK_FALSE(service.canProjectileCollideWithActor(makeActorProjectile(1), actorFacts));

    actorFacts.actorId = 20;
    actorFacts.dead = true;
    CHECK_FALSE(service.canProjectileCollideWithActor(makePartyProjectile(), actorFacts));

    actorFacts.dead = false;
    actorFacts.friendlyToProjectileSource = true;
    CHECK_FALSE(service.canProjectileCollideWithActor(makeActorProjectile(), actorFacts));
    // The party's missile passes a pet the rules keep out of its fire (CombatRules::harmsPets).
    CHECK_FALSE(service.canProjectileCollideWithActor(makePartyProjectile(), actorFacts));
}

TEST_CASE("party projectile direct actor hit radius has small-monster floor")
{
    const GameplayProjectileService::ProjectileState partyProjectile = makePartyProjectile();
    const GameplayProjectileService::ProjectileState actorProjectile = makeActorProjectile();

    CHECK_EQ(GameplayProjectileService::directActorProjectileHitRadius(partyProjectile, 20.0f), 32.0f);
    CHECK_EQ(GameplayProjectileService::directActorProjectileHitRadius(partyProjectile, 50.0f), 50.0f);
    CHECK_EQ(GameplayProjectileService::directActorProjectileHitRadius(actorProjectile, 4.0f), 8.0f);
    CHECK_EQ(GameplayProjectileService::directActorProjectileHitRadius(actorProjectile, 20.0f), 20.0f);
}

TEST_CASE("summoned actor projectiles do not collide with party allies")
{
    GameplayProjectileService service;
    GameplayProjectileService::ProjectileState projectile = makeActorProjectile();
    projectile.fromSummonedMonster = true;

    GameplayProjectileService::ProjectileActorRelationFacts facts = {};
    facts.targetHostileToParty = false;
    facts.targetPartyControlled = false;
    CHECK(service.isProjectileSourceFriendlyToActor(projectile, facts));

    facts.targetHostileToParty = true;
    CHECK_FALSE(service.isProjectileSourceFriendlyToActor(projectile, facts));

    facts.targetPartyControlled = true;
    CHECK(service.isProjectileSourceFriendlyToActor(projectile, facts));
}

TEST_CASE("hostile monster projectiles strike party summons of a friendly faction")
{
    GameplayProjectileService service;
    const GameplayProjectileService::ProjectileState projectile = makeActorProjectile();

    // The shooter's faction is friendly to the summon's monster (a Will o' Wisp among the Temple of Baa's monsters).
    GameplayProjectileService::ProjectileActorRelationFacts facts = {};
    facts.sourceMonsterKnown = true;
    facts.sourceMonsterFriendlyToTarget = true;
    facts.sourceHostileToParty = true;
    CHECK(service.isProjectileSourceFriendlyToActor(projectile, facts));

    facts.targetPartyControlled = true;
    CHECK_FALSE(service.isProjectileSourceFriendlyToActor(projectile, facts));

    // A monster at peace with the party keeps its faction's relation to the party's summons.
    facts.sourceHostileToParty = false;
    CHECK(service.isProjectileSourceFriendlyToActor(projectile, facts));
}

TEST_CASE("fire spike spawn limits are mastery based and actor trigger chooses nearest hostile")
{
    GameplayProjectileService service;
    GameplayProjectileService::FireSpikeTrapSpawnLimitInput spawnInput = {};
    spawnInput.sourcePartyMemberIndex = 2;
    spawnInput.skillMastery = uint32_t(SkillMastery::Expert);

    for (uint32_t index = 0; index < 5; ++index)
    {
        GameplayProjectileService::FireSpikeActiveTrapFacts trap = {};
        trap.sourcePartyMemberIndex = 2;
        spawnInput.traps.push_back(trap);
    }

    GameplayProjectileService::FireSpikeTrapSpawnResult spawnResult = service.buildFireSpikeTrapSpawn(spawnInput);
    CHECK_EQ(spawnResult.activeLimit, 5u);
    CHECK_EQ(spawnResult.activeCount, 5u);
    CHECK_FALSE(spawnResult.accepted);

    spawnInput.traps.pop_back();
    spawnResult = service.buildFireSpikeTrapSpawn(spawnInput);
    CHECK(spawnResult.accepted);
    CHECK(spawnResult.trapId != 0);

    GameplayProjectileService::FireSpikeTrapTriggerInput triggerInput = {};
    triggerInput.trapId = spawnResult.trapId;
    triggerInput.trapRadius = 32;
    triggerInput.skillLevel = 10;
    triggerInput.skillMastery = uint32_t(SkillMastery::Expert);
    triggerInput.x = 0.0f;
    triggerInput.y = 0.0f;
    triggerInput.z = 0.0f;

    GameplayProjectileService::FireSpikeTrapActorFacts farHostile = {};
    farHostile.actorIndex = 9;
    farHostile.actorId = 300;
    farHostile.x = 60.0f;
    farHostile.z = -32.0f;
    farHostile.radius = 32;
    farHostile.height = 128;
    farHostile.hostileToParty = true;
    triggerInput.actors.push_back(farHostile);

    GameplayProjectileService::FireSpikeTrapActorFacts nearHostile = farHostile;
    nearHostile.actorIndex = 4;
    nearHostile.actorId = 301;
    nearHostile.x = 20.0f;
    triggerInput.actors.push_back(nearHostile);

    GameplayProjectileService::FireSpikeTrapActorFacts friendly = farHostile;
    friendly.actorIndex = 2;
    friendly.actorId = 302;
    friendly.x = 5.0f;
    friendly.hostileToParty = false;
    triggerInput.actors.push_back(friendly);

    const GameplayProjectileService::FireSpikeTrapTriggerResult triggerResult =
        service.buildFireSpikeTrapTrigger(triggerInput);

    CHECK(triggerResult.triggered);
    CHECK(triggerResult.applyActorImpact);
    CHECK(triggerResult.spawnImpactVisual);
    CHECK(triggerResult.expireTrap);
    CHECK_EQ(triggerResult.actorIndex, 4u);
    CHECK_EQ(triggerResult.actorId, 301u);
    CHECK(triggerResult.damage > 0);

    // A hostile behind a closed door does not set the spike off (OY-490): the farther one does.
    triggerInput.actors[1].blockedFromTrap = true;
    CHECK(GameplayProjectileService::fireSpikeTrapReaches(triggerInput, triggerInput.actors[1]));
    const GameplayProjectileService::FireSpikeTrapTriggerResult blockedResult =
        service.buildFireSpikeTrapTrigger(triggerInput);
    CHECK(blockedResult.triggered);
    CHECK_EQ(blockedResult.actorIndex, 9u);

    triggerInput.actors[0].blockedFromTrap = true;
    CHECK_FALSE(service.buildFireSpikeTrapTrigger(triggerInput).triggered);
}

TEST_CASE("projectile frame without collision advances motion without expiring")
{
    GameplayProjectileService service;
    GameplayProjectileService::ProjectileState projectile = makePartyProjectile();
    projectile.x = 10.0f;
    projectile.y = 20.0f;
    projectile.z = 30.0f;
    projectile.velocityX = 100.0f;
    projectile.velocityY = 0.0f;
    projectile.velocityZ = 10.0f;
    projectile.lifetimeTicks = 1000;

    GameplayProjectileService::ProjectileFrameFacts facts = {};
    facts.deltaSeconds = 0.25f;
    facts.gravity = 8.0f;

    const GameplayProjectileService::ProjectileFrameResult result =
        service.updateProjectileFrame(projectile, facts);

    CHECK(result.applyMotionEnd);
    CHECK_FALSE(result.expireProjectile);
    CHECK_EQ(result.motion.startX, doctest::Approx(10.0f));
    CHECK_EQ(result.motion.endX, doctest::Approx(35.0f));
    CHECK_EQ(result.motion.endZ, doctest::Approx(32.0f));
}

TEST_CASE("projectile spawn forward offset stays on the ray and does not overshoot close targets")
{
    GameplayProjectileService service;
    GameplayProjectileService::ProjectileSpawnRequest request = {};
    request.sourceKind = GameplayProjectileService::ProjectileState::SourceKind::Party;
    request.definition.speed = 100.0f;
    request.definition.lifetimeTicks = 100;
    request.turnBasedPendingAction = true;
    request.sourceX = 0.0f;
    request.sourceY = 0.0f;
    request.sourceZ = 0.0f;
    request.targetX = 10.0f;
    request.targetY = 0.0f;
    request.targetZ = 10.0f;
    request.spawnForwardOffset = 100.0f;

    const GameplayProjectileService::ProjectileSpawnResult result = service.spawnProjectile(request);

    CHECK(result.kind == GameplayProjectileService::ProjectileSpawnResult::Kind::SpawnedProjectile);
    CHECK(result.projectile.turnBasedPendingAction);
    CHECK_EQ(result.projectile.x, doctest::Approx(10.0f));
    CHECK_EQ(result.projectile.y, doctest::Approx(0.0f));
    CHECK_EQ(result.projectile.z, doctest::Approx(10.0f));
    CHECK_EQ(result.projectile.velocityX, doctest::Approx(70.71068f));
    CHECK_EQ(result.projectile.velocityY, doctest::Approx(0.0f));
    CHECK_EQ(result.projectile.velocityZ, doctest::Approx(70.71068f));
}

TEST_CASE("direct party projectile impact does not also apply splash to the party")
{
    GameplayProjectileService service;
    GameplayProjectileService::ProjectileState projectile = makeActorProjectile();
    projectile.spellId = static_cast<int>(SpellId::Fireball);
    projectile.damage = 17;
    projectile.lifetimeTicks = 1000;

    GameplayProjectileService::ProjectileFrameFacts facts = {};
    facts.deltaSeconds = 1.0f / 128.0f;
    facts.hasCollision = true;
    facts.collision.kind = GameplayProjectileService::ProjectileFrameCollisionKind::Party;
    facts.collision.point = {0.0f, 0.0f, 64.0f};
    facts.canHitParty = true;
    facts.nonPartyProjectileDamage = 17;
    facts.partyPosition = {0.0f, 0.0f, 64.0f};
    facts.partyCollisionRadius = 64.0f;
    facts.partyCollisionHeight = 128.0f;

    const GameplayProjectileService::ProjectileFrameResult result =
        service.updateProjectileFrame(projectile, facts);

    REQUIRE(result.directPartyDamage.has_value());
    CHECK_EQ(*result.directPartyDamage, 17);
    REQUIRE(result.areaImpact.has_value());
    CHECK_FALSE(result.areaImpact->impact.hitParty);
    CHECK(result.expireProjectile);
}

TEST_CASE("projectile that hits something ends at the hit point for its flight effect")
{
    GameplayProjectileService service;
    GameplayProjectileService::ProjectileState projectile = makeActorProjectile();
    projectile.projectileId = 42;
    projectile.x = 0.0f;
    projectile.y = 0.0f;
    projectile.z = 64.0f;
    projectile.velocityX = 8000.0f;
    projectile.lifetimeTicks = 1000;

    GameplayProjectileService::ProjectileFrameFacts facts = {};
    facts.deltaSeconds = 1.0f / 60.0f;
    facts.hasCollision = true;
    facts.collision.kind = GameplayProjectileService::ProjectileFrameCollisionKind::Party;
    facts.collision.point = {120.0f, 0.0f, 64.0f};
    facts.canHitParty = true;

    const GameplayProjectileService::ProjectileFrameResult result =
        service.updateProjectileFrame(projectile, facts);

    REQUIRE(result.expireProjectile);
    REQUIRE(result.endPoint.has_value());
    service.expireProjectile(projectile, result.endPoint);
    CHECK(projectile.isExpired);

    const std::vector<GameplayProjectileEndPresentationState> ended = service.takeEndedProjectiles();
    REQUIRE_EQ(ended.size(), 1u);
    CHECK_EQ(ended[0].projectileId, 42u);
    CHECK_EQ(ended[0].x, doctest::Approx(120.0f));
    CHECK_EQ(ended[0].z, doctest::Approx(64.0f));
    CHECK(service.takeEndedProjectiles().empty());
}

TEST_CASE("Ice Blast's ball shatters off a wall into its own shards, which ricochet (pin 016, OY-302)")
{
    GameplayProjectileService service;
    GameplayProjectileService::ProjectileState ball = makePartyProjectile();
    ball.spellId = static_cast<int>(SpellId::IceBlast);
    ball.objectName = "Ice Blast";
    ball.x = 0.0f;
    ball.y = 0.0f;
    ball.z = 64.0f;
    ball.velocityX = 4000.0f;
    ball.lifetimeTicks = 1000;
    ball.falloutDamages = {11, 12, 13, 14, 15, 16, 17};
    ball.falloutCriticalMask = 1u << 3;

    // A wall ahead, its normal turned either way: the shards leave back off it.
    GameplayProjectileService::ProjectileFrameFacts facts = {};
    facts.deltaSeconds = 1.0f / 60.0f;
    facts.hasCollision = true;
    facts.collision.kind = GameplayProjectileService::ProjectileFrameCollisionKind::World;
    facts.collision.point = {60.0f, 0.0f, 64.0f};
    facts.collision.bounceSurface.canBounce = true;
    facts.collision.bounceSurface.normalX = 1.0f;
    facts.collision.bounceSurface.normalZ = 0.0f;

    const GameplayProjectileService::ProjectileFrameResult result = service.updateProjectileFrame(ball, facts);
    CHECK(result.expireProjectile);
    CHECK_FALSE(result.directActorImpact.has_value());
    CHECK_FALSE(result.areaImpact.has_value());
    REQUIRE(result.fallout.has_value());
    CHECK_EQ(result.fallout->normalX, doctest::Approx(-1.0f));
    REQUIRE(GameplayProjectileService::falloutObjects(ball).has_value());
    CHECK_EQ(GameplayProjectileService::falloutObjects(ball)->objectId, 3092);

    GameplayProjectileService::ProjectileDefinition shard = {};
    shard.speed = 4000.0f;
    shard.lifetimeTicks = 768;
    shard.radius = 16;
    const std::vector<GameplayProjectileService::ProjectileSpawnRequest> shards =
        service.buildFalloutSpawnRequests(ball, shard, *result.fallout);
    REQUIRE_EQ(shards.size(), 7u);

    for (size_t shardIndex = 0; shardIndex < shards.size(); ++shardIndex)
    {
        const GameplayProjectileService::ProjectileSpawnRequest &request = shards[shardIndex];
        CHECK_EQ(request.damage, 11 + int(shardIndex));
        CHECK_EQ(request.critical, shardIndex == 3);
        CHECK(request.sourceKind == GameplayProjectileService::ProjectileState::SourceKind::Party);
        CHECK_EQ(request.definition.spellId, static_cast<int>(SpellId::IceBlast));
        CHECK_LT(request.sourceX, 60.0f);
        CHECK_LT(request.targetX, request.sourceX);
        CHECK(request.falloutDamages.empty());
    }

    // Off a monster the shards leave all round (as the original's burst), at the original's speed.
    facts.collision.kind = GameplayProjectileService::ProjectileFrameCollisionKind::Actor;
    GameplayProjectileService::ProjectileState second = ball;
    const GameplayProjectileService::ProjectileFrameResult struck = service.updateProjectileFrame(second, facts);
    REQUIRE(struck.fallout.has_value());
    CHECK_EQ(struck.fallout->normalZ, doctest::Approx(1.0f));
    CHECK_FALSE(struck.directActorImpact.has_value());
    const std::vector<GameplayProjectileService::ProjectileSpawnRequest> burst =
        service.buildFalloutSpawnRequests(second, shard, *struck.fallout);
    REQUIRE_EQ(burst.size(), 7u);
    int eastward = 0;
    int westward = 0;

    for (const GameplayProjectileService::ProjectileSpawnRequest &request : burst)
    {
        CHECK_EQ(request.definition.speed, doctest::Approx(1000.0f));
        eastward += request.targetX > request.sourceX + 100.0f ? 1 : 0;
        westward += request.targetX < request.sourceX - 100.0f ? 1 : 0;
    }

    CHECK_GE(eastward, 2);
    CHECK_GE(westward, 2);

    // A shard ricochets off a wall at full speed, even flying level.
    GameplayProjectileService::ProjectileState flying = makePartyProjectile();
    flying.spellId = static_cast<int>(SpellId::IceBlast);
    flying.objectName = "shard";
    flying.velocityX = 4000.0f;
    flying.lifetimeTicks = 1000;
    facts.collision.kind = GameplayProjectileService::ProjectileFrameCollisionKind::World;
    const GameplayProjectileService::ProjectileFrameResult ricochet = service.updateProjectileFrame(flying, facts);
    REQUIRE(ricochet.bounce.has_value());
    CHECK_FALSE(ricochet.expireProjectile);
    CHECK_EQ(ricochet.bounce->bounceFactor, doctest::Approx(1.0f));
    CHECK_FALSE(ricochet.fallout.has_value());

    // A monster's Ice Blast (no shards) strikes as itself.
    GameplayProjectileService::ProjectileState monsterBall = ball;
    monsterBall.falloutDamages.clear();
    CHECK_FALSE(GameplayProjectileService::falloutObjects(monsterBall).has_value());
    CHECK_FALSE(service.updateProjectileFrame(monsterBall, facts).fallout.has_value());
}

TEST_CASE("projectile lifetime advances at 128hz instead of render-frame rate")
{
    GameplayProjectileService service;
    GameplayProjectileService::ProjectileState projectile = makePartyProjectile();
    projectile.velocityY = 4000.0f;
    projectile.lifetimeTicks = 8;

    GameplayProjectileService::ProjectileFrameFacts facts = {};
    facts.deltaSeconds = 1.0f / 5000.0f;

    for (int frameIndex = 0; frameIndex < 8; ++frameIndex)
    {
        const GameplayProjectileService::ProjectileFrameResult result =
            service.updateProjectileFrame(projectile, facts);

        CHECK_FALSE(result.expireProjectile);

        if (result.applyMotionEnd)
        {
            service.applyProjectileMotionEnd(projectile, result.motion);
        }
    }

    CHECK(projectile.timeSinceCreatedTicks < projectile.lifetimeTicks);

    bool expired = false;
    for (int frameIndex = 0; frameIndex < 400; ++frameIndex)
    {
        const GameplayProjectileService::ProjectileFrameResult result =
            service.updateProjectileFrame(projectile, facts);

        if (result.expireProjectile)
        {
            expired = true;
            break;
        }

        if (result.applyMotionEnd)
        {
            service.applyProjectileMotionEnd(projectile, result.motion);
        }
    }

    CHECK(expired);
}

TEST_CASE("Fire Blast merges a fan's launch and nearby impacts while preserving separate impacts")
{
    GameplayProjectileService service;
    GameplayProjectileService::ProjectileState projectile = makePartyProjectile();
    projectile.spellId = int(SpellId::FireBlast);
    projectile.effectSoundId = 42734;
    const auto release = service.buildProjectileReleaseAudioRequest(projectile, 0, 0, 0);
    const auto impact = service.buildProjectileImpactAudioRequest(projectile, 80, 0, 0);
    REQUIRE(release);
    REQUIRE(impact);
    CHECK_EQ(impact->soundId, 42735u);
    std::vector<GameplayProjectileService::ProjectileAudioRequest> queue{*release};
    CHECK(release->alreadyQueued(queue));
    CHECK_FALSE(impact->alreadyQueued(queue));
    queue.push_back(*impact);
    CHECK(service.buildProjectileImpactAudioRequest(projectile, 84, 5, 0)->alreadyQueued(queue));
    CHECK_FALSE(service.buildProjectileImpactAudioRequest(projectile, 350, 5, 0)->alreadyQueued(queue));
}

TEST_CASE("dragon breath projectile sound pair uses dragon release and impact ids")
{
    GameplayProjectileService service;
    GameplayProjectileService::ProjectileState projectile = makePartyProjectile();
    projectile.spellId = static_cast<int>(OpenYAMM::Game::spellIdValue(SpellId::FireBolt));
    projectile.effectSoundId = static_cast<int>(SoundId::DragonBreath);
    projectile.impactSoundIdOverride = static_cast<uint32_t>(SoundId::DragonBreathImpact);

    const std::optional<GameplayProjectileService::ProjectileAudioRequest> releaseAudio =
        service.buildProjectileReleaseAudioRequest(projectile, 10.0f, 20.0f, 30.0f);
    REQUIRE(releaseAudio);
    CHECK_EQ(releaseAudio->soundId, static_cast<uint32_t>(SoundId::DragonBreath));

    const std::optional<GameplayProjectileService::ProjectileAudioRequest> impactAudio =
        service.buildProjectileImpactAudioRequest(projectile, 40.0f, 50.0f, 60.0f);
    REQUIRE(impactAudio);
    CHECK_EQ(impactAudio->soundId, static_cast<uint32_t>(SoundId::DragonBreathImpact));
}

TEST_CASE("projectile impact lifetime advances at 128hz instead of render-frame rate")
{
    GameplayProjectileService service;
    GameplayProjectileService::ProjectileImpactVisualDefinition definition = {};
    definition.objectDescriptionId = 1;
    definition.objectSpriteId = 158;
    definition.objectSpriteFrameIndex = 158;
    definition.lifetimeTicks = 8;
    definition.hasVisual = true;
    definition.objectName = "Splash";
    definition.objectSpriteName = "splash";

    const GameplayProjectileService::ProjectileImpactSpawnResult spawnResult =
        service.spawnWaterSplashImpactVisual(definition, 0.0f, 0.0f, 0.0f);
    REQUIRE(spawnResult.spawned);

    const float highFrameRateDeltaSeconds = 1.0f / 5000.0f;

    for (int frameIndex = 0; frameIndex < 8; ++frameIndex)
    {
        service.updateProjectileImpactPresentation(highFrameRateDeltaSeconds);
    }

    CHECK_EQ(service.projectileImpactCount(), 1u);
    const GameplayProjectileService::ProjectileImpactState *pImpact = service.projectileImpactState(0);
    REQUIRE(pImpact != nullptr);
    CHECK(pImpact->timeSinceCreatedTicks < definition.lifetimeTicks);

    for (int frameIndex = 0; frameIndex < 400; ++frameIndex)
    {
        service.updateProjectileImpactPresentation(highFrameRateDeltaSeconds);
    }

    CHECK_EQ(service.projectileImpactCount(), 0u);
}

TEST_CASE("center anchored projectile impact visuals keep the collision point z")
{
    GameplayProjectileService service;
    GameplayProjectileService::ProjectileState projectile = makePartyProjectile();

    GameplayProjectileService::ProjectileImpactVisualDefinition bottomAnchoredDefinition = {};
    bottomAnchoredDefinition.objectDescriptionId = 1;
    bottomAnchoredDefinition.objectSpriteId = 158;
    bottomAnchoredDefinition.objectSpriteFrameIndex = 158;
    bottomAnchoredDefinition.objectHeight = 64;
    bottomAnchoredDefinition.lifetimeTicks = 8;
    bottomAnchoredDefinition.hasVisual = true;
    bottomAnchoredDefinition.centerAnchored = false;

    const GameplayProjectileService::ProjectileImpactSpawnResult bottomAnchoredResult =
        service.spawnProjectileImpactVisual(projectile, bottomAnchoredDefinition, 10.0f, 20.0f, 100.0f, true);
    REQUIRE(bottomAnchoredResult.spawned);
    REQUIRE(bottomAnchoredResult.pImpact != nullptr);
    CHECK_EQ(bottomAnchoredResult.pImpact->z, 68.0f);

    GameplayProjectileService::ProjectileImpactVisualDefinition centerAnchoredDefinition = bottomAnchoredDefinition;
    centerAnchoredDefinition.centerAnchored = true;

    const GameplayProjectileService::ProjectileImpactSpawnResult centerAnchoredResult =
        service.spawnProjectileImpactVisual(projectile, centerAnchoredDefinition, 10.0f, 20.0f, 100.0f, true);
    REQUIRE(centerAnchoredResult.spawned);
    REQUIRE(centerAnchoredResult.pImpact != nullptr);
    CHECK_EQ(centerAnchoredResult.pImpact->z, 100.0f);
}

TEST_CASE("Every spell's projectile object classifies to the same recipe as the spell itself")
{
    // Sprite tokens must not catch other spells' sprites: "spell10" (Inferno) once caught MM8's "spell100" breath
    // weapon, so Flame Blast flew as an invisible Inferno.
    const std::filesystem::path tables = std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/engine/data_tables";
    const auto readRows = [](const std::filesystem::path &path)
    {
        std::vector<std::vector<std::string>> rows;
        std::ifstream file(path);
        std::string line;
        while (std::getline(file, line))
        {
            std::vector<std::string> columns;
            std::stringstream row(line);
            std::string column;
            while (std::getline(row, column, '\t'))
            {
                columns.push_back(column);
            }
            rows.push_back(std::move(columns));
        }
        return rows;
    };
    std::map<int, std::pair<std::string, std::string>> objects;
    for (const std::vector<std::string> &row : readRows(tables / "object_list.txt"))
    {
        if (row.size() > 2 && !row[2].empty() && std::isdigit(static_cast<unsigned char>(row[2][0])) != 0)
        {
            objects[std::stoi(row[2])] = {row[0], row[1]};
        }
    }
    size_t checked = 0;
    for (const std::vector<std::string> &row : readRows(tables / "spells.txt"))
    {
        if (row.size() < 21 || row[0].empty() || std::isdigit(static_cast<unsigned char>(row[0][0])) == 0
            || row[20].empty() || std::isdigit(static_cast<unsigned char>(row[20][0])) == 0)
        {
            continue;
        }
        const int spellId = std::stoi(row[0]);
        const ProjectileRecipe bySpell = OpenYAMM::Game::FxRecipes::classifyProjectileRecipe(spellId, "", "", 0);
        const auto object = objects.find(std::stoi(row[20]));
        if (bySpell == ProjectileRecipe::None || object == objects.end())
        {
            continue;
        }
        INFO(spellId, " ", row[2], " object ", object->second.first, " sprite ", object->second.second);
        CHECK(OpenYAMM::Game::FxRecipes::classifyProjectileRecipe(
                  spellId, object->second.first, object->second.second, 0) == bySpell);
        ++checked;
    }
    CHECK(checked > 20);
    CHECK(OpenYAMM::Game::FxRecipes::classifyProjectileRecipe(123, "Breath Weapon 2", "spell100", 0)
        == ProjectileRecipe::DragonBreath);
}

TEST_CASE("a Carnage arrow explodes like a fireball where it strikes")
{
    GameplayProjectileService service;
    const auto strike = [&service](float explosionRadius)
    {
        GameplayProjectileService::ProjectileState projectile = makePartyProjectile(30);
        projectile.lifetimeTicks = 1000;
        projectile.explosionRadius = explosionRadius;
        GameplayProjectileService::ProjectileFrameFacts facts = {};
        facts.deltaSeconds = 1.0f / 128.0f;
        facts.hasCollision = true;
        facts.collision.kind = GameplayProjectileService::ProjectileFrameCollisionKind::Actor;
        facts.collision.actorIndex = 0;
        facts.collision.point = {0.0f, 0.0f, 64.0f};
        facts.partyPosition = {4000.0f, 0.0f, 0.0f};
        facts.partyCollisionRadius = 64.0f;
        facts.partyCollisionHeight = 128.0f;
        GameplayProjectileService::ProjectileAreaImpactActorFacts struck = {};
        struck.actorIndex = 0;
        struck.actorId = 100;
        struck.radius = 32;
        struck.height = 128;
        struck.directImpactActor = true;
        GameplayProjectileService::ProjectileAreaImpactActorFacts neighbour = struck;
        neighbour.actorIndex = 1;
        neighbour.actorId = 101;
        neighbour.x = 200.0f;
        neighbour.directImpactActor = false;
        facts.areaActors = {struck, neighbour};
        return service.updateProjectileFrame(projectile, facts);
    };

    const GameplayProjectileService::ProjectileFrameResult carnage =
        strike(GameplayProjectileService::spellImpactDamageRadius(uint32_t(SpellId::Fireball)));
    REQUIRE(carnage.areaImpact.has_value());
    REQUIRE_EQ(carnage.areaImpact->impact.actorHits.size(), 1u);
    CHECK_EQ(carnage.areaImpact->impact.actorHits[0].actorIndex, 1u);
    CHECK_EQ(carnage.areaImpact->impact.actorHits[0].damage, 30);

    // A plain arrow strikes only what it hits.
    CHECK_FALSE(strike(0.0f).areaImpact.has_value());
}

TEST_CASE("a Carnage blast rolls each monster's damage and adds what a direct hit on it would")
{
    GameplayProjectileService service;
    GameplayProjectileService::ProjectileState arrow = makePartyProjectile(30);
    GameplayProjectileService::ProjectileDirectActorImpactInput target = {};
    target.actorId = 7;

    // A blast without a damage range (a fireball) deals its one damage.
    CHECK_EQ(service.partyBlastDamageToActor(arrow, 30, target), 30);

    arrow.blastMinimumDamage = 10;
    arrow.blastMaximumDamage = 60;
    std::set<int> rolls;

    for (uint32_t actorId = 1; actorId <= 40; ++actorId)
    {
        target.actorId = actorId;
        const int damage = service.partyBlastDamageToActor(arrow, 30, target);
        CHECK(damage >= 10);
        CHECK(damage <= 60);
        rolls.insert(damage);
    }

    CHECK(rolls.size() > 5);

    // Its bonus against the monster's kind doubles the monster's own roll.
    target.actorId = 3;
    const int plain = service.partyBlastDamageToActor(arrow, 30, target);
    target.damageMultiplier = 2;
    CHECK_EQ(service.partyBlastDamageToActor(arrow, 30, target), plain * 2);
}

TEST_CASE("an event missile flies to its target in its flight time, passes the party and bursts there on actors")
{
    GameplayProjectileService service;
    GameplayProjectileService::ProjectileSpawnRequest request = {};
    request.sourceKind = GameplayProjectileService::ProjectileState::SourceKind::Event;
    request.definition.speed = 6000.0f;
    request.definition.lifetimeTicks = 64;
    request.damage = 1500;
    request.explosionRadius = 600.0f;
    request.eventMissile = true;
    request.flightSeconds = 0.15f;
    request.targetX = 9000.0f;
    request.targetZ = 100.0f;
    request.sourceZ = 100.0f;

    const GameplayProjectileService::ProjectileSpawnResult spawned = service.spawnProjectile(request);
    REQUIRE(spawned.kind == GameplayProjectileService::ProjectileSpawnResult::Kind::SpawnedProjectile);
    GameplayProjectileService::ProjectileState projectile = spawned.projectile;
    // Whole ticks (0.15 s is 19.2 of 128): the speed fitted so the last tick ends on the target.
    CHECK_EQ(projectile.lifetimeTicks, 20u);
    CHECK_EQ(projectile.velocityX * 20.0f / 128.0f, doctest::Approx(9000.0f));
    CHECK_FALSE(service.canProjectileCollideWithParty(projectile));

    GameplayProjectileService::ProjectileFrameFacts facts = {};
    facts.deltaSeconds = 1.0f / 64.0f;
    facts.canHitParty = true;
    facts.nonPartyProjectileDamage = 1500;
    facts.partyPosition = {9000.0f, 0.0f, 40.0f};
    facts.partyCollisionRadius = 64.0f;
    facts.partyCollisionHeight = 128.0f;
    GameplayProjectileService::ProjectileAreaImpactActorFacts near = {};
    near.actorIndex = 0;
    near.actorId = 7;
    near.x = 9400.0f;
    near.z = 0.0f;
    near.radius = 60;
    near.height = 200;
    GameplayProjectileService::ProjectileAreaImpactActorFacts far = near;
    far.actorIndex = 1;
    far.actorId = 8;
    far.x = 10000.0f;
    facts.areaActors = {near, far};

    std::optional<GameplayProjectileService::ProjectileFrameResult> burst;
    for (int frame = 0; frame < 20 && !burst; ++frame)
    {
        GameplayProjectileService::ProjectileFrameResult result = service.updateProjectileFrame(projectile, facts);
        if (result.expireProjectile)
        {
            burst = std::move(result);
        }
        else if (result.applyMotionEnd)
        {
            projectile.x = result.motion.endX;
            projectile.y = result.motion.endY;
            projectile.z = result.motion.endZ;
        }
    }

    REQUIRE(burst.has_value());
    REQUIRE(burst->areaImpact.has_value());
    CHECK_EQ(burst->areaImpact->point.x, doctest::Approx(9000.0f));
    CHECK_EQ(burst->areaImpact->radius, doctest::Approx(600.0f));
    CHECK_FALSE(burst->areaImpact->impact.hitParty);
    REQUIRE_EQ(burst->areaImpact->impact.actorHits.size(), 1u);
    CHECK_EQ(burst->areaImpact->impact.actorHits[0].actorIndex, 0u);
    REQUIRE(burst->fxRequest.has_value());
    CHECK_EQ(burst->fxRequest->point.x, doctest::Approx(9000.0f));
}

TEST_CASE("an event missile that strikes the party collides with it and deals the event's damage")
{
    GameplayProjectileService service;
    GameplayProjectileService::ProjectileSpawnRequest request = {};
    request.sourceKind = GameplayProjectileService::ProjectileState::SourceKind::Event;
    request.definition.speed = 3000.0f;
    request.definition.lifetimeTicks = 64;
    request.damage = 20;
    request.damageType = OpenYAMM::Game::CombatDamageType::Fire;
    request.eventMissile = true;
    request.eventMissileStrikesParty = true;
    request.targetX = 400.0f;
    request.targetZ = 100.0f;
    request.sourceZ = 100.0f;

    const GameplayProjectileService::ProjectileSpawnResult spawned = service.spawnProjectile(request);
    REQUIRE(spawned.kind == GameplayProjectileService::ProjectileSpawnResult::Kind::SpawnedProjectile);
    const GameplayProjectileService::ProjectileState &projectile = spawned.projectile;
    CHECK(service.canProjectileCollideWithParty(projectile));

    GameplayProjectileService::ProjectilePartyImpactDamageInput damageInput = {};
    damageInput.sourceKind = projectile.sourceKind;
    damageInput.projectileDamage = projectile.damage;
    damageInput.eventSource = true;
    const int damage = service.resolveProjectilePartyImpactDamage(damageInput);
    CHECK_EQ(damage, 20);

    GameplayProjectileService::ProjectileFrameFacts facts = {};
    facts.deltaSeconds = 1.0f / 64.0f;
    facts.canHitParty = true;
    facts.nonPartyProjectileDamage = damage;
    facts.partyPosition = {400.0f, 0.0f, 0.0f};
    facts.hasCollision = true;
    facts.collision.kind = GameplayProjectileService::ProjectileFrameCollisionKind::Party;
    facts.collision.point = {350.0f, 0.0f, 100.0f};
    GameplayProjectileService::ProjectileState flying = projectile;
    const GameplayProjectileService::ProjectileFrameResult result = service.updateProjectileFrame(flying, facts);
    REQUIRE(result.directPartyDamage.has_value());
    CHECK_EQ(*result.directPartyDamage, 20);
}

TEST_CASE("in turn-based mode a party shot the queue waits on vanishes beyond 5120 from the party")
{
    GameplayProjectileService service;
    GameplayProjectileService::ProjectileState projectile = makePartyProjectile(10);
    projectile.turnBasedPendingAction = true;
    projectile.lifetimeTicks = 768;
    projectile.x = 6000.0f;
    projectile.velocityX = 4000.0f;

    GameplayProjectileService::ProjectileFrameFacts facts = {};
    facts.deltaSeconds = 1.0f / 128.0f;
    facts.partyPosition = {0.0f, 0.0f, 0.0f};

    // Real time: it flies on until its lifetime ends.
    GameplayProjectileService::ProjectileState realTime = projectile;
    CHECK_FALSE(service.updateProjectileFrame(realTime, facts).expireProjectile);

    facts.turnBasedActive = true;
    GameplayProjectileService::ProjectileState farShot = projectile;
    const GameplayProjectileService::ProjectileFrameResult farResult = service.updateProjectileFrame(farShot, facts);
    CHECK(farResult.expireProjectile);
    CHECK_FALSE(farResult.areaImpact.has_value());
    CHECK_FALSE(farResult.fxRequest.has_value());

    GameplayProjectileService::ProjectileState nearShot = projectile;
    nearShot.x = 5000.0f;
    CHECK_FALSE(service.updateProjectileFrame(nearShot, facts).expireProjectile);

    // A monster's shot or one the queue does not wait on keeps the real-time rules.
    GameplayProjectileService::ProjectileState unwaited = projectile;
    unwaited.turnBasedPendingAction = false;
    CHECK_FALSE(service.updateProjectileFrame(unwaited, facts).expireProjectile);
}

TEST_CASE("the party's hit reach makes real-time party shots vanish beyond it")
{
    GameplayProjectileService service;
    GameplayProjectileService::ProjectileState projectile = makePartyProjectile(10);
    projectile.lifetimeTicks = 768;
    projectile.x = 6000.0f;
    projectile.velocityX = 4000.0f;

    GameplayProjectileService::ProjectileFrameFacts facts = {};
    facts.deltaSeconds = 1.0f / 128.0f;
    facts.partyPosition = {0.0f, 0.0f, 0.0f};

    // Without a reach (monster shots), the shot keeps flying.
    GameplayProjectileService::ProjectileState unlimitedShot = projectile;
    CHECK_FALSE(service.updateProjectileFrame(unlimitedShot, facts).expireProjectile);

    // The party's: 5120, the yellow alert and turn-based reach (GameplayActorService::partyHitReach).
    facts.partyShotReach = 5120.0f;
    GameplayProjectileService::ProjectileState farShot = projectile;
    CHECK(service.updateProjectileFrame(farShot, facts).expireProjectile);

    GameplayProjectileService::ProjectileState nearShot = projectile;
    nearShot.x = 5000.0f;
    CHECK_FALSE(service.updateProjectileFrame(nearShot, facts).expireProjectile);

    // A monster's missile is not the party's shot.
    GameplayProjectileService::ProjectileState monsterShot = projectile;
    monsterShot.sourceKind = GameplayProjectileService::ProjectileState::SourceKind::Actor;
    CHECK_FALSE(service.updateProjectileFrame(monsterShot, facts).expireProjectile);
}

TEST_CASE("projectile save retains the original weapon and spell for damage hooks")
{
    using namespace OpenYAMM::Game;
    GameplayProjectileService::ProjectileState projectile;
    projectile.sourcePartyMemberIndex = 2;
    projectile.sourceWeaponId = 14001;
    projectile.castSpellId = 6;
    GameplayProjectileService::ProjectileState saved;
    REQUIRE(SaveSections::decode(SaveSections::encode(projectile), saved));
    CHECK(saved.sourcePartyMemberIndex == 2);
    CHECK(saved.sourceWeaponId == 14001);
    CHECK(saved.castSpellId == 6);
}
