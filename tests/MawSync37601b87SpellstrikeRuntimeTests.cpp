// Austerity's Spellstrike in a live world (devdocs/maw/UPSTREAM_SYNC_37601b87.md: S2, S5): a party spell's hit in
// both world runtimes carries its caster's party and distance into the damage pipeline, and the weapon part it added
// reaches the combat event the status line reads. The rules-only cases are in MawSync37601b87SpellstrikeTests.cpp.
#include "doctest/doctest.h"
#include "engine/AssetFileSystem.h"
#include "game/data/GameDataLoader.h"
#include "game/gameplay/GameplayActorService.h"
#include "game/gameplay/GameplayCombatController.h"
#include "game/gameplay/GameplayProjectileService.h"
#include "game/outdoor/OutdoorGeometryUtils.h"
#include "game/outdoor/OutdoorWorldRuntime.h"
#include "game/party/Party.h"
#include "game/party/SpellIds.h"
#include "game/rules/GameRules.h"
#include "game/rules/maw/MawRules.h"
#include "game/scene/IndoorSceneRuntime.h"
#include "tests/PartySpellTestHarness.h"
#include "tests/RegressionGameData.h"

#include <algorithm>
#include <filesystem>
#include <memory>
#include <optional>
#include <vector>

using namespace OpenYAMM::Game;

namespace
{
constexpr size_t ClericIndex = 1;

std::unique_ptr<MawRules> mawRules(bool austerity)
{
    const OpenYAMM::Tests::RegressionGameData &data = OpenYAMM::Tests::regressionGameData();
    RulesetOptions options;
    options.challengeMode = austerity ? RulesetChallengeMode::Austerity : RulesetChallengeMode::None;
    std::unique_ptr<MawRules> pRules = std::make_unique<MawRules>(options, MawMapLevels{});
    pRules->setItemTable(&data.itemTable);
    pRules->setSpellTable(&data.spellTable);
    pRules->setClassMultiplierTable(&data.classMultiplierTable);
    pRules->setItemEnchantTables(&data.standardItemEnchantTable, &data.specialItemEnchantTable);
    return pRules;
}

// The regression party with its Cleric (member 1) holding a mace.
Party clericParty(const MawRules &rules)
{
    Party party = OpenYAMM::Tests::makeSpellRegressionParty(OpenYAMM::Tests::regressionGameData());
    party.setRules(&rules.gameRules());
    Character &cleric = *party.member(ClericIndex);
    REQUIRE_EQ(cleric.className, "Cleric");

    for (const ItemDefinition &definition : OpenYAMM::Tests::regressionGameData().itemTable.entries())
    {
        if (definition.skillGroup == "Mace")
        {
            cleric.equipment.mainHand = definition.itemId;
            break;
        }
    }

    REQUIRE_NE(cleric.equipment.mainHand, 0u);
    cleric.skills["Mace"] = {"Mace", 10, SkillMastery::Expert};
    cleric.level = 20;
    return party;
}

int16_t sturdyMonsterId(const MonsterTable &monsters)
{
    int16_t best = 0;

    for (const auto &[id, stats] : monsters.statsEntries())
    {
        if (stats.hitPoints >= 200 && stats.hitPoints < 30000 && (best == 0 || id < best))
        {
            best = int16_t(id);
        }
    }

    return best;
}

// The weapon part of the party's spell hits the controller recorded; nothing when none hit.
std::optional<double> recordedWeaponDamage(const GameplayCombatController &combat)
{
    for (const GameplayCombatController::CombatEvent &event : combat.pendingCombatEvents())
    {
        if (event.type == GameplayCombatController::CombatEventType::PartyProjectileActorImpact && event.hit)
        {
            return event.weaponDamage;
        }
    }

    return std::nullopt;
}
}

TEST_CASE("Spellstrike outdoors: a Cleric's Implosion carries its weapon part to the hit's event (S2, S5)")
{
    REQUIRE_MESSAGE(OpenYAMM::Tests::regressionGameDataLoaded(), OpenYAMM::Tests::regressionGameDataFailure().c_str());
    OpenYAMM::Engine::AssetFileSystem assets;
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    REQUIRE(assets.initialize(sourceRoot, sourceRoot / "assets_dev", OpenYAMM::Engine::AssetScaleTier::X1, "mm6"));
    GameDataLoader data;
    REQUIRE(data.loadForHeadlessGameplay(assets));
    REQUIRE(data.loadMapByFileNameForHeadlessGameplay(assets, "oute3.odm"));
    const MapAssetInfo &loaded = *data.getSelectedMap();
    REQUIRE(loaded.outdoorMapData);
    const int16_t monsterId = sturdyMonsterId(data.getMonsterTable());
    REQUIRE_NE(monsterId, 0);

    for (const bool austerity : {true, false})
    {
        CAPTURE(austerity);
        const std::unique_ptr<MawRules> pRules = mawRules(austerity);
        Party party = clericParty(*pRules);
        GameplayProjectileService projectiles;
        GameplayCombatController combat;
        OutdoorWorldRuntime world;
        world.initialize(loaded.map, data.getMonsterTable(), data.getMonsterProjectileTable(), data.getObjectTable(),
            data.getSpellTable(), data.getItemTable(), &party, nullptr, data.getStandardItemEnchantTable(),
            data.getSpecialItemEnchantTable(), &data.getChestTable(), loaded.outdoorMapData, std::nullopt,
            std::nullopt, std::nullopt, std::nullopt, std::nullopt, loaded.outdoorDecorationCollisionSet,
            std::nullopt, std::nullopt, std::nullopt, nullptr, &projectiles, &combat);
        const size_t actorIndex = world.mapActorCount();
        const float ground = sampleOutdoorTerrainHeight(*loaded.outdoorMapData, 0.0f, 0.0f);
        REQUIRE(world.summonHostileMonsterById(monsterId, 1, 0.0f, 0.0f, ground, 0));
        const OutdoorWorldRuntime::MapActorState &actor = *world.mapActorState(actorIndex);
        REQUIRE(world.applyPartySpellToActor(actorIndex, spellIdValue(SpellId::Implosion), 10, SkillMastery::Normal,
            60, actor.preciseX + 200.0f, actor.preciseY, actor.preciseZ + 96.0f, uint32_t(ClericIndex)));

        const std::optional<double> weapon = recordedWeaponDamage(combat);
        REQUIRE(weapon.has_value());

        if (austerity)
        {
            CHECK(*weapon > 0);
        }
        else
        {
            CHECK(*weapon == 0);
        }
    }
}

TEST_CASE("Spellstrike indoors: a Cleric's Implosion carries its weapon part to the hit's event (S2, S5)")
{
    REQUIRE_MESSAGE(OpenYAMM::Tests::regressionGameDataLoaded(), OpenYAMM::Tests::regressionGameDataFailure().c_str());
    OpenYAMM::Engine::AssetFileSystem assets;
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    REQUIRE(assets.initialize(sourceRoot, sourceRoot / "assets_dev", OpenYAMM::Engine::AssetScaleTier::X1, "mm6"));
    GameDataLoader data;
    REQUIRE(data.loadForHeadlessGameplay(assets));
    REQUIRE(data.loadMapByFileNameForHeadlessGameplay(assets, "hive.blv"));
    const MapAssetInfo &loaded = *data.getSelectedMap();
    REQUIRE(loaded.indoorMapData);
    MonsterTable monsters = data.getMonsterTable();
    const int16_t monsterId = sturdyMonsterId(monsters);
    REQUIRE_NE(monsterId, 0);
    const MonsterTable::MonsterStatsEntry *pStats = monsters.findStatsById(monsterId);
    REQUIRE(pStats != nullptr);

    for (const bool austerity : {true, false})
    {
        CAPTURE(austerity);
        const std::unique_ptr<MawRules> pRules = mawRules(austerity);
        Party party = clericParty(*pRules);
        IndoorMapData map = *loaded.indoorMapData;
        map.spawns.clear();
        std::optional<MapDeltaData> delta = loaded.indoorMapDeltaData;
        REQUIRE(delta);
        delta->actors.clear();
        // One monster at (712, 7147), the Hive's open floor.
        MapDeltaActor monster = {};
        monster.monsterId = monster.monsterInfoId = monsterId;
        monster.hp = int16_t(pStats->hitPoints);
        monster.x = 712;
        monster.y = 7147;
        monster.z = 0;
        monster.radius = 40;
        monster.height = 160;
        delta->actors.push_back(monster);
        GameplayActorService actorService;
        actorService.bindTables(&monsters, &data.getSpellTable());
        GameplayProjectileService projectiles;
        GameplayCombatController combat;
        IndoorSceneRuntime scene(loaded.map.fileName, loaded.map, map, monsters, data.getMonsterProjectileTable(),
            data.getObjectTable(), data.getSpellTable(), data.getItemTable(), data.getChestTable(), party, delta,
            loaded.eventRuntimeState, loaded.localEventProgram, std::nullopt, &actorService, &projectiles, &combat);
        scene.partyRuntime().teleportPartyPosition(912.0f, 7147.0f, 0.0f);
        REQUIRE_EQ(scene.worldRuntime().mapActorCount(), 1u);
        combat.clearPendingCombatEvents();
        REQUIRE(scene.worldRuntime().applyPartySpellToActor(0, spellIdValue(SpellId::Implosion), 10,
            SkillMastery::Normal, 60, 912.0f, 7147.0f, 96.0f, uint32_t(ClericIndex), false));

        const std::optional<double> weapon = recordedWeaponDamage(combat);
        REQUIRE(weapon.has_value());

        if (austerity)
        {
            CHECK(*weapon > 0);
        }
        else
        {
            CHECK(*weapon == 0);
        }
    }
}
