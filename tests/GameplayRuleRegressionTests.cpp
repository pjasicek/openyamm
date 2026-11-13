#include "doctest/doctest.h"

#include "engine/AssetFileSystem.h"
#include "engine/AssetScaleTier.h"
#include "engine/AudioSystem.h"
#include "engine/TextTable.h"
#include "game/FaceEnums.h"
#include "game/events/EventRuntime.h"
#include "game/events/EventDialogContent.h"
#include "game/gameplay/GameplayActionController.h"
#include "game/gameplay/CombatLog.h"
#include "game/gameplay/GameplayCombatController.h"
#include "game/gameplay/CorpseLootRuntime.h"
#include "game/gameplay/GameMechanics.h"
#include "game/gameplay/GameplayWorldItemInteraction.h"
#include "game/gameplay/InteractiveDecorationRules.h"
#include "game/gameplay/PartyHostileAlert.h"
#include "game/gameplay/ReputationRuntime.h"
#include "game/gameplay/SavePreviewImage.h"
#include "game/indoor/IndoorMapData.h"
#include "game/indoor/IndoorMovementController.h"
#include "game/indoor/IndoorPartyRuntime.h"
#include "game/items/InventoryItemMixingRuntime.h"
#include "game/items/InventoryItemUseRuntime.h"
#include "game/items/ItemEnchantRuntime.h"
#include "game/items/ItemRuntime.h"
#include "game/items/PriceCalculator.h"
#include "game/maps/IndoorSceneYml.h"
#include "game/maps/SaveGame.h"
#include "game/maps/OutdoorSceneYml.h"
#include "game/outdoor/OutdoorMapData.h"
#include "game/maps/TerrainTileData.h"
#include "game/outdoor/OutdoorGeometryUtils.h"
#include "game/outdoor/OutdoorFogProfile.h"
#include "game/events/MechanismAudio.h"
#include "game/maps/MechanismAudioYml.h"
#include "game/outdoor/OutdoorMechanismRuntime.h"
#include "game/outdoor/OutdoorMovementController.h"
#include "game/outdoor/OutdoorPartyRuntime.h"
#include "game/party/Party.h"
#include "game/gameplay/GameplayProjectileService.h"
#include "game/rules/ClassRules.h"
#include "game/rules/CombatRules.h"
#include "game/rules/GameRules.h"
#include "game/rules/maw/MawRules.h"
#include "game/party/PartySpellSystem.h"
#include "game/party/SpellIds.h"
#include "game/tables/JournalQuestTable.h"
#include "game/tables/ItemTable.h"
#include "game/tables/MonsterTable.h"
#include "game/tables/SpriteTables.h"
#include "game/tables/LiquidTable.h"
#include "game/ui/GameplayOverlayTypes.h"

#include "tests/RegressionGameData.h"
#include "tests/RegressionMapLoader.h"
#include "tests/PartySpellTestHarness.h"
#include "tests/TestTempPath.h"

#include <algorithm>
#include <array>
#include <cmath>
#include <cstddef>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <optional>
#include <random>
#include <set>
#include <span>
#include <sstream>
#include <utility>
#include <vector>

TEST_CASE("spell target pointer confirmation suppresses attacks until pointer release")
{
    OpenYAMM::Game::GameplayScreenState::AttackActionState attackActionState = {};
    attackActionState.suppressAttackUntilRelease = true;

    CHECK(attackActionState.blocksAttackInput(true));
    CHECK(attackActionState.suppressAttackUntilRelease);

    CHECK(attackActionState.blocksAttackInput(false));
    CHECK_FALSE(attackActionState.suppressAttackUntilRelease);

    CHECK_FALSE(attackActionState.blocksAttackInput(true));
}

TEST_CASE("full-screen gameplay HUD states occlude world rendering")
{
    using OpenYAMM::Game::EventDialogContent;
    using OpenYAMM::Game::EventDialogPresentation;
    using OpenYAMM::Game::GameplayHudScreenState;

    const EventDialogContent inactiveDialog = {};
    CHECK_FALSE(OpenYAMM::Game::gameplayHudScreenFullyOccludesWorld(
        GameplayHudScreenState::Gameplay,
        inactiveDialog));

    CHECK_FALSE(OpenYAMM::Game::gameplayHudScreenFullyOccludesWorld(
        GameplayHudScreenState::Menu,
        inactiveDialog));

    constexpr std::array<GameplayHudScreenState, 13> occludingStates = {
        GameplayHudScreenState::Character,
        GameplayHudScreenState::TownPortal,
        GameplayHudScreenState::LloydsBeacon,
        GameplayHudScreenState::Chest,
        GameplayHudScreenState::Spellbook,
        GameplayHudScreenState::Rest,
        GameplayHudScreenState::Controls,
        GameplayHudScreenState::Keyboard,
        GameplayHudScreenState::VideoOptions,
        GameplayHudScreenState::SaveGame,
        GameplayHudScreenState::LoadGame,
        GameplayHudScreenState::Journal,
        GameplayHudScreenState::QuickReference,
    };

    for (GameplayHudScreenState state : occludingStates)
    {
        CHECK(OpenYAMM::Game::gameplayHudScreenFullyOccludesWorld(state, inactiveDialog));
    }

    EventDialogContent houseServiceDialog = {};
    houseServiceDialog.isActive = true;
    houseServiceDialog.isHouseDialog = true;
    CHECK(OpenYAMM::Game::gameplayHudScreenFullyOccludesWorld(
        GameplayHudScreenState::Dialogue,
        houseServiceDialog));

    EventDialogContent npcDialog = {};
    npcDialog.isActive = true;
    CHECK_FALSE(OpenYAMM::Game::gameplayHudScreenFullyOccludesWorld(
        GameplayHudScreenState::Dialogue,
        npcDialog));

    EventDialogContent transitionDialog = {};
    transitionDialog.isActive = true;
    transitionDialog.presentation = EventDialogPresentation::Transition;
    CHECK_FALSE(OpenYAMM::Game::gameplayHudScreenFullyOccludesWorld(
        GameplayHudScreenState::Dialogue,
        transitionDialog));
}

namespace
{
struct SyntheticOutdoorWaterBoundaryScenario
{
    OpenYAMM::Game::OutdoorMapData mapData = {};
    float landX = 0.0f;
    float landY = 0.0f;
    float waterX = 0.0f;
    float waterY = 0.0f;
};

class CorpseLootTestWorldRuntime : public OpenYAMM::Tests::PartySpellTestWorldRuntime
{
public:
    OpenYAMM::Game::GameplayCorpseViewState corpseView = {};
    std::vector<OpenYAMM::Game::GameplayHeldItemDropRequest> dropRequests;
    bool activeCorpse = true;
    bool allowDrop = true;

    std::optional<OpenYAMM::Game::GameplayHeldItemDropRequest> buildHeldItemDropRequest() const override
    {
        return OpenYAMM::Game::GameplayHeldItemDropRequest{
            .sourceX = 100.0f,
            .sourceY = 200.0f,
            .sourceZ = 300.0f,
            .yawRadians = 1.0f,
        };
    }

    bool dropHeldItemToWorld(const OpenYAMM::Game::GameplayHeldItemDropRequest &request) override
    {
        if (!allowDrop)
        {
            return false;
        }

        dropRequests.push_back(request);
        return true;
    }

    OpenYAMM::Game::GameplayCorpseViewState *activeCorpseView() override
    {
        return activeCorpse ? &corpseView : nullptr;
    }

    const OpenYAMM::Game::GameplayCorpseViewState *activeCorpseView() const override
    {
        return activeCorpse ? &corpseView : nullptr;
    }

    bool takeActiveCorpseItem(size_t itemIndex, OpenYAMM::Game::GameplayChestItemState &item) override
    {
        if (!activeCorpse || itemIndex >= corpseView.items.size())
        {
            return false;
        }

        item = corpseView.items[itemIndex];
        corpseView.items.erase(corpseView.items.begin() + static_cast<ptrdiff_t>(itemIndex));

        if (corpseView.items.empty())
        {
            activeCorpse = false;
        }

        return true;
    }

    void closeActiveCorpseView() override
    {
        activeCorpse = false;
    }
};

class MonsterSpecialAttackTestWorldRuntime : public OpenYAMM::Tests::PartySpellTestWorldRuntime
{
public:
    std::optional<OpenYAMM::Game::GameplayCombatActorInfo> actorInfo;

    std::optional<OpenYAMM::Game::GameplayCombatActorInfo> combatActorInfoById(uint32_t actorId) const override
    {
        if (actorInfo && actorInfo->actorId == actorId)
        {
            return actorInfo;
        }

        return std::nullopt;
    }
};

class PainReflectionTestWorldRuntime : public MonsterSpecialAttackTestWorldRuntime
{
public:
    struct ReflectedDamageRequest
    {
        uint32_t actorId = 0;
        int damage = 0;
        OpenYAMM::Game::CombatDamageType damageType = OpenYAMM::Game::CombatDamageType::Physical;
        uint32_t sourcePartyMemberIndex = 0;
    };

    bool applyReflectedDamageToActor(
        uint32_t actorId,
        int damage,
        OpenYAMM::Game::CombatDamageType damageType,
        uint32_t sourcePartyMemberIndex) override
    {
        reflectedDamageRequests.push_back(ReflectedDamageRequest{
            actorId,
            damage,
            damageType,
            sourcePartyMemberIndex});
        return true;
    }

    std::vector<ReflectedDamageRequest> reflectedDamageRequests;
};

OpenYAMM::Game::Party makeMonsterSpecialAttackTestParty()
{
    OpenYAMM::Game::Character member =
        OpenYAMM::Tests::makeSpellRegressionPartyMember("Ariel", "Knight", "PC01-01", 1);
    member.might = 1;
    member.intellect = 1;
    member.personality = 1;
    member.endurance = 1;
    member.speed = 1;
    member.accuracy = 1;
    member.luck = 1;
    member.maxHealth = 100;
    member.health = 100;

    OpenYAMM::Game::PartySeed seed = {};
    seed.members.push_back(member);

    OpenYAMM::Game::Party party = {};
    party.seed(seed);
    party.setActiveMemberIndex(0);
    return party;
}

const OpenYAMM::Tests::RegressionGameData &requireRegressionGameData()
{
    REQUIRE_MESSAGE(
        OpenYAMM::Tests::regressionGameDataLoaded(),
        OpenYAMM::Tests::regressionGameDataFailure().c_str());
    return OpenYAMM::Tests::regressionGameData();
}

std::string loadSourceFileText(const std::string &relativePath)
{
    const std::filesystem::path path = std::filesystem::path(OPENYAMM_SOURCE_DIR) / relativePath;
    std::ifstream file(path);
    REQUIRE(file.good());
    std::ostringstream text;
    text << file.rdbuf();
    return text.str();
}

std::vector<uint8_t> loadSourceFileBytes(const std::string &relativePath)
{
    const std::filesystem::path path = std::filesystem::path(OPENYAMM_SOURCE_DIR) / relativePath;
    std::ifstream file(path, std::ios::binary);
    REQUIRE(file.good());
    file.seekg(0, std::ios::end);
    const std::streamoff size = file.tellg();
    REQUIRE(size > 0);
    std::vector<uint8_t> bytes(static_cast<size_t>(size));
    file.seekg(0, std::ios::beg);
    file.read(reinterpret_cast<char *>(bytes.data()), size);
    REQUIRE(file.good());
    return bytes;
}

std::vector<std::vector<std::string>> loadSourceTabSeparatedRows(const std::string &relativePath)
{
    const std::optional<OpenYAMM::Engine::TextTable> table =
        OpenYAMM::Engine::TextTable::parseTabSeparated(loadSourceFileText(relativePath));
    REQUIRE(table.has_value());

    std::vector<std::vector<std::string>> rows;
    rows.reserve(table->getRowCount());

    for (size_t rowIndex = 0; rowIndex < table->getRowCount(); ++rowIndex)
    {
        rows.push_back(table->getRow(rowIndex));
    }

    return rows;
}

OpenYAMM::Game::Character makeRegressionPartyMember(
    const std::string &name,
    const std::string &className,
    const std::string &portraitTextureName,
    uint32_t characterDataId)
{
    OpenYAMM::Game::Character member = {};
    member.name = name;
    member.className = className;
    member.role = className;
    member.portraitTextureName = portraitTextureName;
    member.characterDataId = characterDataId;
    member.birthYear = 1160;
    member.experience = 0;
    member.level = 1;
    member.skillPoints = 5;
    member.might = 14;
    member.intellect = 14;
    member.personality = 14;
    member.endurance = 14;
    member.speed = 14;
    member.accuracy = 14;
    member.luck = 14;
    member.maxHealth = 40;
    member.health = 40;
    member.maxSpellPoints = 20;
    member.spellPoints = 20;
    return member;
}

OpenYAMM::Game::PartySeed createRegressionPartySeed()
{
    OpenYAMM::Game::PartySeed seed = {};
    seed.gold = 200;
    seed.food = 7;
    seed.members.push_back(makeRegressionPartyMember("Ariel", "Knight", "PC01-01", 1));
    seed.members.push_back(makeRegressionPartyMember("Brom", "Cleric", "PC03-01", 3));
    seed.members.push_back(makeRegressionPartyMember("Cedric", "Druid", "PC05-01", 5));
    seed.members.push_back(makeRegressionPartyMember("Daria", "Sorcerer", "PC07-01", 7));
    return seed;
}

OpenYAMM::Game::InventoryItem makeTestInventoryItem(uint32_t itemId, uint8_t width = 1, uint8_t height = 1)
{
    OpenYAMM::Game::InventoryItem item = {};
    item.objectDescriptionId = itemId;
    item.quantity = 1;
    item.width = width;
    item.height = height;
    return item;
}

OpenYAMM::Game::GameplayChestItemState makeTestCorpseItem(
    uint32_t itemId,
    uint8_t width = 1,
    uint8_t height = 1)
{
    OpenYAMM::Game::InventoryItem inventoryItem = makeTestInventoryItem(itemId, width, height);
    OpenYAMM::Game::GameplayChestItemState corpseItem = {};
    corpseItem.item = inventoryItem;
    corpseItem.itemId = itemId;
    corpseItem.quantity = 1;
    corpseItem.width = width;
    corpseItem.height = height;
    return corpseItem;
}

void fillMemberInventory(OpenYAMM::Game::Party &party, size_t memberIndex, uint32_t firstItemId)
{
    OpenYAMM::Game::Character *pMember = party.member(memberIndex);
    REQUIRE(pMember != nullptr);
    pMember->inventory.clear();

    uint32_t itemId = firstItemId;

    for (uint8_t y = 0; y < OpenYAMM::Game::Character::InventoryHeight; ++y)
    {
        for (uint8_t x = 0; x < OpenYAMM::Game::Character::InventoryWidth; ++x)
        {
            REQUIRE(pMember->addInventoryItemAt(makeTestInventoryItem(itemId++), x, y));
        }
    }
}

std::optional<OpenYAMM::Game::ScriptedEventProgram> loadSyntheticScriptedProgram(
    const std::string &body,
    const std::string &chunkName,
    OpenYAMM::Game::ScriptedEventScope scope,
    const std::vector<uint16_t> &onLoadEventIds = {})
{
    std::string error;
    std::string luaSourceText = body;
    luaSourceText += "\n";
    luaSourceText += "evt.meta = evt.meta or {}\n";
    luaSourceText += "evt.meta.map = evt.meta.map or {}\n";
    luaSourceText += "evt.meta.global = evt.meta.global or {}\n";
    luaSourceText += "evt.meta.CanShowTopic = evt.meta.CanShowTopic or {}\n";

    const char *pScopeName = scope == OpenYAMM::Game::ScriptedEventScope::Global ? "global" : "map";
    luaSourceText += "evt.meta.";
    luaSourceText += pScopeName;
    luaSourceText += ".onLoad = {";

    for (size_t index = 0; index < onLoadEventIds.size(); ++index)
    {
        if (index != 0)
        {
            luaSourceText += ", ";
        }

        luaSourceText += std::to_string(onLoadEventIds[index]);
    }

    luaSourceText += "}\n";
    luaSourceText += "evt.meta.";
    luaSourceText += pScopeName;
    luaSourceText += ".hint = {}\n";
    luaSourceText += "evt.meta.";
    luaSourceText += pScopeName;
    luaSourceText += ".summary = {}\n";
    luaSourceText += "evt.meta.";
    luaSourceText += pScopeName;
    luaSourceText += ".openedChestIds = {}\n";
    luaSourceText += "evt.meta.";
    luaSourceText += pScopeName;
    luaSourceText += ".textureNames = {}\n";
    luaSourceText += "evt.meta.";
    luaSourceText += pScopeName;
    luaSourceText += ".spriteNames = {}\n";
    luaSourceText += "evt.meta.";
    luaSourceText += pScopeName;
    luaSourceText += ".castSpellIds = {}\n";
    luaSourceText += "evt.meta.";
    luaSourceText += pScopeName;
    luaSourceText += ".timers = {}\n";

    const std::optional<OpenYAMM::Game::ScriptedEventProgram> program =
        OpenYAMM::Game::ScriptedEventProgram::loadFromLuaText(luaSourceText, chunkName, scope, error);
    INFO(error);
    return program;
}

std::optional<uint16_t> findSpecialEnchantId(
    const OpenYAMM::Game::SpecialItemEnchantTable &table,
    OpenYAMM::Game::SpecialItemEnchantKind kind)
{
    const std::vector<OpenYAMM::Game::SpecialItemEnchantEntry> &entries = table.entries();

    for (size_t index = 0; index < entries.size(); ++index)
    {
        if (entries[index].kind == kind)
        {
            return static_cast<uint16_t>(index + 1);
        }
    }

    return std::nullopt;
}

uint32_t findFirstItemIdBySkillGroup(const OpenYAMM::Game::ItemTable &itemTable, const std::string &skillGroup)
{
    for (const OpenYAMM::Game::ItemDefinition &entry : itemTable.entries())
    {
        if (entry.itemId != 0 && entry.skillGroup == skillGroup)
        {
            return entry.itemId;
        }
    }

    return 0;
}

bool isOutdoorLandMaskWaterForDiagnostics(
    const std::optional<std::vector<uint8_t>> &outdoorLandMask,
    float x,
    float y)
{
    if (!outdoorLandMask || outdoorLandMask->empty())
    {
        return false;
    }

    const float gridX = OpenYAMM::Game::outdoorWorldToGridXFloat(x);
    const float gridY = OpenYAMM::Game::outdoorWorldToGridYFloat(y);
    const int tileX = std::clamp(
        static_cast<int>(std::floor(gridX)),
        0,
        OpenYAMM::Game::OutdoorMapData::TerrainWidth - 2);
    const int tileY = std::clamp(
        static_cast<int>(std::floor(gridY)),
        0,
        OpenYAMM::Game::OutdoorMapData::TerrainHeight - 2);
    const int landMaskWidth = OpenYAMM::Game::OutdoorMapData::TerrainWidth - 1;
    const size_t tileIndex = static_cast<size_t>(tileY * landMaskWidth + tileX);

    if (tileIndex >= outdoorLandMask->size())
    {
        return false;
    }

    return (*outdoorLandMask)[tileIndex] == 0;
}

bool isOutdoorPositionWaterForDiagnostics(
    const OpenYAMM::Game::OutdoorMapData &outdoorMapData,
    const std::optional<std::vector<uint8_t>> &outdoorLandMask,
    float x,
    float y)
{
    return OpenYAMM::Game::isOutdoorTerrainWater(outdoorMapData, x, y)
        || isOutdoorLandMaskWaterForDiagnostics(outdoorLandMask, x, y);
}

SyntheticOutdoorWaterBoundaryScenario createSyntheticOutdoorWaterBoundaryScenario()
{
    SyntheticOutdoorWaterBoundaryScenario scenario = {};
    scenario.mapData.heightMap.resize(
        static_cast<size_t>(
            OpenYAMM::Game::OutdoorMapData::TerrainWidth * OpenYAMM::Game::OutdoorMapData::TerrainHeight),
        0);
    scenario.mapData.attributeMap.resize(
        static_cast<size_t>(
            OpenYAMM::Game::OutdoorMapData::TerrainWidth * OpenYAMM::Game::OutdoorMapData::TerrainHeight),
        0);

    const int landTileX = 63;
    const int landTileY = 63;
    const int waterTileX = 62;
    const int waterTileY = 63;
    const size_t waterTileIndex =
        static_cast<size_t>(waterTileY * OpenYAMM::Game::OutdoorMapData::TerrainWidth + waterTileX);

    if (waterTileIndex < scenario.mapData.attributeMap.size())
    {
        scenario.mapData.attributeMap[waterTileIndex] = 0x02;
    }

    const float halfTile = static_cast<float>(OpenYAMM::Game::OutdoorMapData::TerrainTileSize) * 0.5f;

    const auto tileCenter =
        [halfTile](int tileX, int tileY) -> std::pair<float, float>
    {
        const float worldX = OpenYAMM::Game::outdoorGridCornerWorldX(tileX) + halfTile;
        const float worldY = OpenYAMM::Game::outdoorGridCornerWorldY(tileY) - halfTile;
        return {worldX, worldY};
    };

    const auto [landX, landY] = tileCenter(landTileX, landTileY);
    const auto [waterX, waterY] = tileCenter(waterTileX, waterTileY);
    scenario.landX = landX;
    scenario.landY = landY;
    scenario.waterX = waterX;
    scenario.waterY = waterY;
    return scenario;
}

bool initializeTestAssetFileSystem(OpenYAMM::Engine::AssetFileSystem &assetFileSystem)
{
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    const std::filesystem::path assetsRoot = sourceRoot / "assets_dev";
    return assetFileSystem.initialize(sourceRoot, assetsRoot, OpenYAMM::Engine::AssetScaleTier::X1,
        OpenYAMM::Tests::developmentAssetScaleProfile(), "");
}
}

TEST_CASE("outdoor no-terrain maps keep authored heightfield collision when terrain has relief")
{
    OpenYAMM::Game::OutdoorMapData mapData = {};
    mapData.noTerrain = true;
    mapData.heightMap.assign(
        OpenYAMM::Game::OutdoorMapData::TerrainWidth * OpenYAMM::Game::OutdoorMapData::TerrainHeight,
        0);
    mapData.attributeMap.assign(
        OpenYAMM::Game::OutdoorMapData::TerrainWidth * OpenYAMM::Game::OutdoorMapData::TerrainHeight,
        0);
    mapData.bmodels.push_back({});

    CHECK(OpenYAMM::Game::outdoorMapUsesBModelGround(mapData));

    const size_t centerIndex =
        static_cast<size_t>(64 * OpenYAMM::Game::OutdoorMapData::TerrainWidth + 64);
    mapData.heightMap[centerIndex] = 32;

    CHECK_FALSE(OpenYAMM::Game::outdoorMapUsesBModelGround(mapData));

    const float x = OpenYAMM::Game::outdoorGridCornerWorldX(64);
    const float y = OpenYAMM::Game::outdoorGridCornerWorldY(64);
    const OpenYAMM::Game::OutdoorSupportFloorSample support =
        OpenYAMM::Game::sampleOutdoorSupportFloor(mapData, x, y, 4096.0f, 5.0f, 5.0f);

    CHECK(support.hasFloor);
    CHECK_FALSE(support.fromBModel);
    CHECK_GT(support.height, 0.0f);
}

TEST_CASE("party ground movement blocks water entry without water walk")
{
    const SyntheticOutdoorWaterBoundaryScenario boundary = createSyntheticOutdoorWaterBoundaryScenario();
    OpenYAMM::Game::OutdoorMovementController movementController(
        boundary.mapData,
        std::nullopt,
        std::nullopt,
        std::nullopt,
        std::nullopt);

    OpenYAMM::Game::OutdoorMoveState state = movementController.initializeState(boundary.landX, boundary.landY, 0.0f);
    const float moveVelocityX = (boundary.waterX - boundary.landX) * 2.0f;
    const float moveVelocityY = (boundary.waterY - boundary.landY) * 2.0f;
    const OpenYAMM::Game::OutdoorMoveState resolved = movementController.resolveMove(
        state,
        moveVelocityX,
        moveVelocityY,
        0.0f,
        false,
        false,
        false,
        false,
        false,
        512.0f,
        0.0f,
        4000.0f,
        0.5f);

    CHECK_FALSE(resolved.supportOnWater);
    CHECK_FALSE(isOutdoorPositionWaterForDiagnostics(boundary.mapData, std::nullopt, resolved.x, resolved.y));
}

TEST_CASE("outdoor water damage tick reports drowning status text")
{
    const SyntheticOutdoorWaterBoundaryScenario boundary = createSyntheticOutdoorWaterBoundaryScenario();
    OpenYAMM::Game::OutdoorMovementDriver movementDriver(
        boundary.mapData,
        std::nullopt,
        std::nullopt,
        std::nullopt,
        std::nullopt);
    OpenYAMM::Game::ItemTable itemTable = {};
    OpenYAMM::Game::OutdoorPartyRuntime partyRuntime(std::move(movementDriver), itemTable);
    partyRuntime.initialize(boundary.waterX, boundary.waterY, 0.0f, true);

    partyRuntime.update(OpenYAMM::Game::OutdoorMovementInput{}, 1.0f);

    CHECK_EQ(partyRuntime.party().waterDamageTicks(), 1u);
    CHECK_EQ(partyRuntime.party().lastStatus(), "water damage");
    CHECK_EQ(partyRuntime.movementStatusText(), "You are drowning!");
}

TEST_CASE("the drowning line shows only while the water hurts a member (OY-679)")
{
    const SyntheticOutdoorWaterBoundaryScenario boundary = createSyntheticOutdoorWaterBoundaryScenario();
    OpenYAMM::Game::OutdoorMovementDriver movementDriver(
        boundary.mapData, std::nullopt, std::nullopt, std::nullopt, std::nullopt);
    OpenYAMM::Game::ItemTable itemTable = {};
    OpenYAMM::Game::OutdoorPartyRuntime partyRuntime(std::move(movementDriver), itemTable);
    partyRuntime.initialize(boundary.waterX, boundary.waterY, 0.0f, true);
    OpenYAMM::Game::Party &party = partyRuntime.party();
    party.seed(createRegressionPartySeed());

    // Every member has Water Walking of their own (an item or potion): the water ticks, nobody loses a point.
    for (size_t index = 0; index < party.members().size(); ++index)
    {
        party.member(index)->waterWalking = true;
    }

    const int health = party.totalHealth();
    partyRuntime.update(OpenYAMM::Game::OutdoorMovementInput{}, 1.0f);
    CHECK_EQ(party.totalHealth(), health);
    CHECK(partyRuntime.movementStatusText().empty());

    // One member without it drowns, and the line says so.
    party.member(1)->waterWalking = false;
    partyRuntime.update(OpenYAMM::Game::OutdoorMovementInput{}, 1.0f);
    CHECK_LT(party.totalHealth(), health);
    CHECK_EQ(partyRuntime.movementStatusText(), "You are drowning!");
}

TEST_CASE("outdoor fluid BModel floors do not drown the party")
{
    // Fountains and the pools before dungeon entrances are Fluid BModel floors: the original drowns only on water
    // terrain, so standing in them must neither damage the party nor stop its jumps.
    SyntheticOutdoorWaterBoundaryScenario scenario = createSyntheticOutdoorWaterBoundaryScenario();
    constexpr int PoolZ = 32;
    OpenYAMM::Game::OutdoorBModel pool = {};
    pool.name = "fluid_pool_test";
    pool.vertices = {
        {static_cast<int>(scenario.landX) - 192, static_cast<int>(scenario.landY) - 192, PoolZ},
        {static_cast<int>(scenario.landX) + 192, static_cast<int>(scenario.landY) - 192, PoolZ},
        {static_cast<int>(scenario.landX) + 192, static_cast<int>(scenario.landY) + 192, PoolZ},
        {static_cast<int>(scenario.landX) - 192, static_cast<int>(scenario.landY) + 192, PoolZ}
    };
    OpenYAMM::Game::OutdoorBModelFace face = {};
    face.vertexIndices = {0, 1, 2, 3};
    face.polygonType = 0x3;
    face.attributes = OpenYAMM::Game::faceAttributeBit(OpenYAMM::Game::FaceAttribute::Fluid);
    pool.faces.push_back(face);
    scenario.mapData.bmodels.push_back(std::move(pool));

    OpenYAMM::Game::OutdoorMovementDriver movementDriver(
        scenario.mapData,
        std::nullopt,
        std::nullopt,
        std::nullopt,
        std::nullopt);
    OpenYAMM::Game::ItemTable itemTable = {};
    OpenYAMM::Game::OutdoorPartyRuntime partyRuntime(std::move(movementDriver), itemTable);
    partyRuntime.initialize(scenario.landX, scenario.landY, PoolZ + 1.0f, true);

    REQUIRE_EQ(partyRuntime.movementState().supportKind, OpenYAMM::Game::OutdoorSupportKind::BModelFace);
    REQUIRE(partyRuntime.movementState().supportIsFluid);
    CHECK_FALSE(partyRuntime.movementState().supportOnDeepWater());

    partyRuntime.update(OpenYAMM::Game::OutdoorMovementInput{}, 2.0f);

    CHECK_EQ(partyRuntime.party().waterDamageTicks(), 0u);
    CHECK(partyRuntime.movementStatusText().empty());
}

TEST_CASE("a walker's deck over water is the model floor under its centre near its feet")
{
    // P2 F24 (X1 p1): the water rule kept walkers off water tiles unless their body's support state was a model
    // face; a guard whose state on a humped bridge deck had turned airborne a hair under its surface was held on the
    // deck as over water for good. The rule now asks the map: a non-fluid model floor under the point, from 32 under
    // the feet to the given rise over them (a step's centre within a small reach, a standing body within its radius).
    SyntheticOutdoorWaterBoundaryScenario scenario = createSyntheticOutdoorWaterBoundaryScenario();
    constexpr int DeckZ = 48;
    const int deckEastX = static_cast<int>(scenario.waterX);
    const int deckY = static_cast<int>(scenario.waterY);
    OpenYAMM::Game::OutdoorBModel deck = {};
    deck.name = "deck_test";
    deck.vertices = {
        {deckEastX - 256, deckY - 128, DeckZ},
        {deckEastX, deckY - 128, DeckZ},
        {deckEastX, deckY + 128, DeckZ},
        {deckEastX - 256, deckY + 128, DeckZ}
    };
    OpenYAMM::Game::OutdoorBModelFace face = {};
    face.vertexIndices = {0, 1, 2, 3};
    face.polygonType = 0x3;
    deck.faces.push_back(face);
    scenario.mapData.bmodels.push_back(std::move(deck));
    OpenYAMM::Game::OutdoorMovementController movementController(
        scenario.mapData,
        std::nullopt,
        std::nullopt,
        std::nullopt,
        std::nullopt);
    const float deckX = scenario.waterX - 64.0f;
    const float pastEdgeX = scenario.waterX + 30.0f;
    const float y = scenario.waterY;

    // Feet a hair under the deck (the stuck guard) and on it.
    CHECK(movementController.hasNonFluidBModelFloorUnder(deckX, y, DeckZ - 2.0f, 8.0f, 32.0f));
    CHECK(movementController.hasNonFluidBModelFloorUnder(deckX, y, DeckZ + 1.0f, 8.0f, 32.0f));
    // A step whose centre leaves the deck over the water has no floor, though a body's disc there still overlaps it.
    CHECK_FALSE(movementController.hasNonFluidBModelFloorUnder(pastEdgeX, y, DeckZ + 1.0f, 8.0f, 32.0f));
    CHECK(movementController.hasNonFluidBModelFloorUnder(pastEdgeX, y, DeckZ + 1.0f, 40.0f, 32.0f));
    // A walker in the water under the deck, or one far over it, is not on it.
    CHECK_FALSE(movementController.hasNonFluidBModelFloorUnder(deckX, y, DeckZ - 48.0f, 8.0f, 32.0f));
    CHECK_FALSE(movementController.hasNonFluidBModelFloorUnder(deckX, y, DeckZ + 64.0f, 8.0f, 32.0f));
}

TEST_CASE("outdoor Levitate keeps the party off lava and water damage")
{
    // The original MM8 skips both damages while any member levitates; Levitate here also gives Water Walk, so
    // the buff alone is applied to show it protects by itself.
    SyntheticOutdoorWaterBoundaryScenario lava = createSyntheticOutdoorWaterBoundaryScenario();
    const size_t lavaTileIndex = static_cast<size_t>(63 * OpenYAMM::Game::OutdoorMapData::TerrainWidth + 62);
    lava.mapData.attributeMap[lavaTileIndex] = 0x01;

    for (const bool burning : {true, false})
    {
        const SyntheticOutdoorWaterBoundaryScenario scenario =
            burning ? lava : createSyntheticOutdoorWaterBoundaryScenario();
        OpenYAMM::Game::OutdoorMovementDriver movementDriver(
            scenario.mapData,
            std::nullopt,
            std::nullopt,
            std::nullopt,
            std::nullopt);
        OpenYAMM::Game::ItemTable itemTable = {};
        OpenYAMM::Game::OutdoorPartyRuntime partyRuntime(std::move(movementDriver), itemTable);
        partyRuntime.initialize(scenario.waterX, scenario.waterY, 0.0f, true);
        partyRuntime.party().applyPartyBuff(
            OpenYAMM::Game::PartyBuffId::Levitate, 36000.0f, 0, 112, 1, OpenYAMM::Game::SkillMastery::Expert, 0);
        partyRuntime.syncSpellMovementStatesFromPartyBuffs();

        partyRuntime.update(OpenYAMM::Game::OutdoorMovementInput{}, 2.0f);

        CHECK_EQ(partyRuntime.party().burningDamageTicks(), 0u);
        CHECK_EQ(partyRuntime.party().waterDamageTicks(), 0u);

        partyRuntime.party().clearPartyBuff(OpenYAMM::Game::PartyBuffId::Levitate);
        partyRuntime.syncSpellMovementStatesFromPartyBuffs();
        partyRuntime.update(OpenYAMM::Game::OutdoorMovementInput{}, 1.0f);

        CHECK_EQ(partyRuntime.party().burningDamageTicks(), burning ? 1u : 0u);
        CHECK_EQ(partyRuntime.party().waterDamageTicks(), burning ? 0u : 1u);
    }
}

TEST_CASE("outdoor Lava Walk keeps lava from burning or drowning the party")
{
    // A lava tile is water and burning ground (lavtyl's tile flags 0x0003). Lava Walk covers both; Water Walk only
    // the water, so the lava still burns.
    SyntheticOutdoorWaterBoundaryScenario lava = createSyntheticOutdoorWaterBoundaryScenario();
    const size_t lavaTileIndex = static_cast<size_t>(63 * OpenYAMM::Game::OutdoorMapData::TerrainWidth + 62);
    lava.mapData.attributeMap[lavaTileIndex] = 0x03;
    OpenYAMM::Game::OutdoorMovementDriver movementDriver(
        lava.mapData,
        std::nullopt,
        std::nullopt,
        std::nullopt,
        std::nullopt);
    OpenYAMM::Game::ItemTable itemTable = {};
    OpenYAMM::Game::OutdoorPartyRuntime partyRuntime(std::move(movementDriver), itemTable);
    partyRuntime.initialize(lava.waterX, lava.waterY, 0.0f, true);

    partyRuntime.update(OpenYAMM::Game::OutdoorMovementInput{}, 1.0f);

    CHECK_EQ(partyRuntime.party().burningDamageTicks(), 1u);
    CHECK_EQ(partyRuntime.movementStatusText(), "You are burning!");

    partyRuntime.party().applyPartyBuff(
        OpenYAMM::Game::PartyBuffId::LavaWalk, 36000.0f, 0, 0, 0, OpenYAMM::Game::SkillMastery::None, 0);
    partyRuntime.syncSpellMovementStatesFromPartyBuffs();
    const uint32_t waterTicks = partyRuntime.party().waterDamageTicks();
    partyRuntime.update(OpenYAMM::Game::OutdoorMovementInput{}, 2.0f);

    CHECK_EQ(partyRuntime.party().burningDamageTicks(), 1u);
    CHECK_EQ(partyRuntime.party().waterDamageTicks(), waterTicks);
    CHECK(partyRuntime.movementStatusText().empty());

    partyRuntime.party().clearPartyBuff(OpenYAMM::Game::PartyBuffId::LavaWalk);
    partyRuntime.party().applyPartyBuff(
        OpenYAMM::Game::PartyBuffId::WaterWalk, 36000.0f, 0, 27, 1, OpenYAMM::Game::SkillMastery::Expert, 0);
    partyRuntime.syncSpellMovementStatesFromPartyBuffs();
    partyRuntime.update(OpenYAMM::Game::OutdoorMovementInput{}, 1.0f);

    CHECK_EQ(partyRuntime.party().burningDamageTicks(), 2u);
    CHECK_EQ(partyRuntime.party().waterDamageTicks(), waterTicks);
    CHECK_EQ(partyRuntime.movementStatusText(), "You are burning!");
}

TEST_CASE("outdoor running recovery penalty applies only while the party runs")
{
    const SyntheticOutdoorWaterBoundaryScenario boundary = createSyntheticOutdoorWaterBoundaryScenario();
    OpenYAMM::Game::OutdoorMovementDriver movementDriver(
        boundary.mapData,
        std::nullopt,
        std::nullopt,
        std::nullopt,
        std::nullopt);
    movementDriver.setRunning(true);

    OpenYAMM::Game::OutdoorMovementInput input = {};
    CHECK_FALSE(movementDriver.isRunningMovement(input));

    input.forward = true;
    CHECK(movementDriver.isRunningMovement(input));

    input.runWalkModifier = true;
    CHECK_FALSE(movementDriver.isRunningMovement(input));

    input = {};
    input.left = true;
    CHECK(movementDriver.isRunningMovement(input));

    input = {};
    input.backward = true;
    CHECK_FALSE(movementDriver.isRunningMovement(input));

    movementDriver.setRunning(false);
    input = {};
    input.forward = true;
    CHECK_FALSE(movementDriver.isRunningMovement(input));
}

TEST_CASE("outdoor falls of the same height land and hurt whichever step ends them")
{
    // D7's falls (Xeen, 2026-11-21): a step that stopped within the snap height above the ground ended the fall
    // without its landing, so a fall from exactly 850 above did no damage while one from 858 did.
    const SyntheticOutdoorWaterBoundaryScenario boundary = createSyntheticOutdoorWaterBoundaryScenario();
    OpenYAMM::Game::OutdoorMovementController movementController(
        boundary.mapData,
        std::nullopt,
        std::nullopt,
        std::nullopt,
        std::nullopt);
    const OpenYAMM::Game::OutdoorMoveState ground =
        movementController.initializeState(boundary.landX, boundary.landY, 0.0f);

    for (int offset = 0; offset < 32; ++offset)
    {
        CAPTURE(offset);
        OpenYAMM::Game::OutdoorMovementDriver movementDriver(
            boundary.mapData,
            std::nullopt,
            std::nullopt,
            std::nullopt,
            std::nullopt);
        OpenYAMM::Game::ItemTable itemTable = {};
        OpenYAMM::Game::OutdoorPartyRuntime partyRuntime(std::move(movementDriver), itemTable);
        partyRuntime.initialize(boundary.landX, boundary.landY, 0.0f, true);

        OpenYAMM::Game::OutdoorPartyRuntime::Snapshot snapshot = partyRuntime.snapshot();
        snapshot.movementState = ground;
        snapshot.movementState.footZ = ground.footZ - 1.0f + 850.0f + static_cast<float>(offset) * 0.375f;
        snapshot.movementState.airborne = true;
        snapshot.movementState.verticalVelocity = 0.0f;
        snapshot.movementState.fallStartZ = snapshot.movementState.footZ;
        snapshot.partyMovementState = {};
        partyRuntime.restoreSnapshot(snapshot);

        const int initialHealth = partyRuntime.party().totalHealth();

        for (int i = 0; i < 40 && partyRuntime.movementState().airborne; ++i)
        {
            partyRuntime.update(OpenYAMM::Game::OutdoorMovementInput{}, 0.1f);
        }

        partyRuntime.update(OpenYAMM::Game::OutdoorMovementInput{}, 0.1f);
        CHECK_FALSE(partyRuntime.movementState().airborne);
        CHECK(partyRuntime.movementState().footZ == doctest::Approx(ground.footZ));
        CHECK_GT(partyRuntime.party().lastFallDamageDistance(), 840.0f);
        CHECK_LT(partyRuntime.party().totalHealth(), initialHealth);
    }
}

TEST_CASE("outdoor water landing still applies fall damage")
{
    const SyntheticOutdoorWaterBoundaryScenario boundary = createSyntheticOutdoorWaterBoundaryScenario();
    OpenYAMM::Game::OutdoorMovementController movementController(
        boundary.mapData,
        std::nullopt,
        std::nullopt,
        std::nullopt,
        std::nullopt);
    OpenYAMM::Game::OutdoorMovementDriver movementDriver(
        boundary.mapData,
        std::nullopt,
        std::nullopt,
        std::nullopt,
        std::nullopt);
    OpenYAMM::Game::ItemTable itemTable = {};
    OpenYAMM::Game::OutdoorPartyRuntime partyRuntime(std::move(movementDriver), itemTable);
    partyRuntime.initialize(boundary.waterX, boundary.waterY, 0.0f, true);

    OpenYAMM::Game::OutdoorPartyRuntime::Snapshot snapshot = partyRuntime.snapshot();
    snapshot.movementState = movementController.initializeState(boundary.waterX, boundary.waterY, 0.0f);
    snapshot.movementState.footZ += 768.0f;
    snapshot.movementState.airborne = true;
    snapshot.movementState.verticalVelocity = 0.0f;
    snapshot.movementState.fallStartZ = snapshot.movementState.footZ;
    snapshot.movementState.supportOnWater = false;
    snapshot.partyMovementState = {};
    partyRuntime.restoreSnapshot(snapshot);

    const int initialHealth = partyRuntime.party().totalHealth();

    for (int i = 0; i < 80 && partyRuntime.party().lastFallDamageDistance() <= 0.0f; ++i)
    {
        partyRuntime.update(OpenYAMM::Game::OutdoorMovementInput{}, 0.1f);
    }

    CHECK(partyRuntime.movementState().supportOnWater);
    CHECK_GT(partyRuntime.party().lastFallDamageDistance(), 512.0f);
    CHECK_LT(partyRuntime.party().totalHealth(), initialHealth);
}

TEST_CASE("classic outdoor flying ignores camera pitch for forward movement")
{
    const SyntheticOutdoorWaterBoundaryScenario boundary = createSyntheticOutdoorWaterBoundaryScenario();
    OpenYAMM::Game::OutdoorMovementDriver movementDriver(
        boundary.mapData,
        std::nullopt,
        std::nullopt,
        std::nullopt,
        std::nullopt);
    movementDriver.initialize(boundary.landX, boundary.landY, 0.0f);
    movementDriver.setFlyingAvailable(true);
    movementDriver.setFlying(true);
    const float startFootZ = movementDriver.state().footZ;

    OpenYAMM::Game::OutdoorMovementInput movementInput = {};
    movementInput.forward = true;
    movementInput.pitchRadians = 0.75f;
    movementInput.usePitchForFlyingMovement = false;
    movementDriver.update(movementInput, 0.1f);

    CHECK_EQ(movementDriver.state().footZ, doctest::Approx(startFootZ).epsilon(0.001f));
}

TEST_CASE("outdoor mouse wheel flight steps survive fast frames and obey the flight ceiling")
{
    using namespace OpenYAMM::Game;
    const SyntheticOutdoorWaterBoundaryScenario boundary = createSyntheticOutdoorWaterBoundaryScenario();
    for (const float frameSeconds : {0.001f, 1.0f / 30.0f})
    {
        OutdoorMovementDriver driver(boundary.mapData, std::nullopt, std::nullopt, std::nullopt, std::nullopt);
        driver.initialize(boundary.landX, boundary.landY, 0.0f);
        OutdoorMoveState state = driver.state();
        state.footZ = 1024.0f;
        state.airborne = true;
        driver.restoreState(state, OutdoorPartyMovementState{});
        driver.setFlyingAvailable(true);
        float expectedHeight = state.footZ;

        for (const float heightDelta : {64.0f, 32.0f, 128.0f, -224.0f})
        {
            OutdoorMovementInput input = {};
            input.flyHeightDelta = heightDelta;
            driver.update(input, frameSeconds);
            CHECK(driver.partyMovementState().flying);
            CHECK(driver.partyMovementState().activelyFlying);
            driver.update(OutdoorMovementInput{}, 1.0f / 30.0f);
            expectedHeight += heightDelta;
            CHECK(driver.state().footZ == doctest::Approx(expectedHeight));
            driver.update(OutdoorMovementInput{}, 1.0f / 30.0f);
            CHECK(driver.state().footZ == doctest::Approx(expectedHeight));
            CHECK_FALSE(driver.partyMovementState().activelyFlying);
        }

        state = driver.state();
        state.footZ = driver.tuning().maxFlightHeight - 32.0f;
        driver.restoreState(state, driver.partyMovementState());
        OutdoorMovementInput up = {};
        up.flyHeightDelta = 64.0f;
        driver.update(up, frameSeconds);
        driver.update(OutdoorMovementInput{}, 1.0f / 30.0f);
        CHECK(driver.state().footZ > state.footZ);
        CHECK(driver.state().footZ <= driver.tuning().maxFlightHeight);
        driver.setFlyingAvailable(false);
        driver.update(up, frameSeconds);
        CHECK_FALSE(driver.partyMovementState().flying);
        CHECK(driver.state().footZ <= driver.tuning().maxFlightHeight);
    }
}

TEST_CASE("outdoor mouse wheel flight right after a landing keeps flying and stays under the ceiling")
{
    using namespace OpenYAMM::Game;
    const SyntheticOutdoorWaterBoundaryScenario boundary = createSyntheticOutdoorWaterBoundaryScenario();
    OutdoorMovementDriver driver(boundary.mapData, std::nullopt, std::nullopt, std::nullopt, std::nullopt);
    driver.initialize(boundary.landX, boundary.landY, 0.0f);
    const float groundFootZ = driver.state().footZ;

    OutdoorMoveState state = driver.state();
    state.footZ = groundFootZ + 96.0f;
    state.airborne = true;
    state.fallStartZ = state.footZ;
    driver.restoreState(state, OutdoorPartyMovementState{});
    driver.setFlyingAvailable(true);

    for (int frame = 0; frame < 30 && !driver.lastEvents().landed; ++frame)
    {
        driver.update(OutdoorMovementInput{}, 1.0f / 30.0f);
    }

    REQUIRE(driver.lastEvents().landed);

    OutdoorMovementInput up = {};
    up.flyHeightDelta = 64.0f;
    driver.update(up, 1.0f / 30.0f);
    CHECK(driver.partyMovementState().flying);
    CHECK_EQ(driver.state().verticalVelocity, 0.0f);

    float highestFootZ = driver.state().footZ;

    for (int frame = 0; frame < 120; ++frame)
    {
        driver.update(OutdoorMovementInput{}, 1.0f / 30.0f);
        highestFootZ = std::max(highestFootZ, driver.state().footZ);
    }

    CHECK(driver.partyMovementState().flying);
    CHECK(highestFootZ <= groundFootZ + 64.0f + 1.0f);
    CHECK(highestFootZ <= driver.tuning().maxFlightHeight);
    CHECK_EQ(driver.pendingEffects().maxFallDamageDistance, 0.0f);
}

TEST_CASE("outdoor special jump while flying ends instead of carrying the party on (MAW Puller)")
{
    using namespace OpenYAMM::Game;
    const SyntheticOutdoorWaterBoundaryScenario boundary = createSyntheticOutdoorWaterBoundaryScenario();
    OutdoorMovementDriver driver(boundary.mapData, std::nullopt, std::nullopt, std::nullopt, std::nullopt);
    driver.initialize(boundary.landX, boundary.landY, 0.0f);
    OutdoorMoveState state = driver.state();
    state.footZ += 512.0f;
    state.airborne = true;
    state.fallStartZ = state.footZ;
    OutdoorPartyMovementState flying = {};
    flying.flying = true;
    driver.restoreState(state, flying);
    driver.setFlyingAvailable(true);
    REQUIRE(driver.partyMovementState().flying);

    // A Puller's hit launches the party at the boss (evt.Jump: speed 1000, ZAngle 128).
    // The push lasts as long as the same jump keeps a walking party in the air (2 x 383 / 1280, 0.6 s), about 550
    // units; then a flying party without input hovers where it is.
    const float startX = driver.state().x;
    driver.requestSpecialJump(924.0f, 0.0f, 383.0f);

    for (int frame = 0; frame < 30; ++frame)
    {
        driver.update(OutdoorMovementInput{}, 1.0f / 30.0f);
    }

    const float pulledX = driver.state().x;
    CHECK_GT(pulledX - startX, 400.0f);
    CHECK_LT(pulledX - startX, 700.0f);

    for (int frame = 0; frame < 60; ++frame)
    {
        driver.update(OutdoorMovementInput{}, 1.0f / 30.0f);
    }

    CHECK(driver.partyMovementState().flying);
    CHECK_LT(std::abs(driver.state().x - pulledX), 1.0f);
}

TEST_CASE("outdoor land request descends at fly speed and touches down without fall damage")
{
    using namespace OpenYAMM::Game;
    const SyntheticOutdoorWaterBoundaryScenario boundary = createSyntheticOutdoorWaterBoundaryScenario();

    for (const bool buffEndsDuringDescent : {false, true})
    {
        OutdoorMovementDriver driver(boundary.mapData, std::nullopt, std::nullopt, std::nullopt, std::nullopt);
        driver.initialize(boundary.landX, boundary.landY, 0.0f);
        const float groundFootZ = driver.state().footZ;
        OutdoorMoveState state = driver.state();
        state.footZ = groundFootZ + 2048.0f;
        state.airborne = true;
        state.fallStartZ = state.footZ;
        driver.restoreState(state, OutdoorPartyMovementState{});
        driver.setFlyingAvailable(true);
        driver.setFlying(true);
        REQUIRE(driver.partyMovementState().flying);

        driver.requestLanding();
        driver.update(OutdoorMovementInput{}, 0.1f);
        CHECK(driver.partyMovementState().flying);
        CHECK(driver.state().footZ < state.footZ - 100.0f);

        if (buffEndsDuringDescent)
        {
            driver.setFlyingAvailable(false);
        }

        bool landed = false;

        for (int frame = 0; frame < 120 && !landed; ++frame)
        {
            driver.update(OutdoorMovementInput{}, 1.0f / 30.0f);
            landed = driver.lastEvents().landed;
        }

        CHECK(landed);
        CHECK_FALSE(driver.partyMovementState().flying);
        CHECK(driver.state().footZ == doctest::Approx(groundFootZ).epsilon(0.01));
        CHECK_EQ(driver.pendingEffects().maxFallDamageDistance, 0.0f);
    }
}

TEST_CASE("modern outdoor flying keeps camera pitch for forward movement")
{
    const SyntheticOutdoorWaterBoundaryScenario boundary = createSyntheticOutdoorWaterBoundaryScenario();
    OpenYAMM::Game::OutdoorMovementDriver movementDriver(
        boundary.mapData,
        std::nullopt,
        std::nullopt,
        std::nullopt,
        std::nullopt);
    movementDriver.initialize(boundary.landX, boundary.landY, 0.0f);
    movementDriver.setFlyingAvailable(true);
    movementDriver.setFlying(true);
    const float startFootZ = movementDriver.state().footZ;

    OpenYAMM::Game::OutdoorMovementInput movementInput = {};
    movementInput.forward = true;
    movementInput.pitchRadians = 0.75f;
    movementInput.usePitchForFlyingMovement = true;
    movementDriver.update(movementInput, 0.1f);

    CHECK_GT(movementDriver.state().footZ, startFootZ);
}

TEST_CASE("outdoor moving BModel carries grounded supported party state")
{
    const SyntheticOutdoorWaterBoundaryScenario boundary = createSyntheticOutdoorWaterBoundaryScenario();
    OpenYAMM::Game::OutdoorMovementDriver movementDriver(
        boundary.mapData,
        std::nullopt,
        std::nullopt,
        std::nullopt,
        std::nullopt);
    OpenYAMM::Game::OutdoorMoveState state = {};
    state.x = 100.0f;
    state.y = 200.0f;
    state.footZ = 300.0f;
    state.fallStartZ = 300.0f;
    state.supportKind = OpenYAMM::Game::OutdoorSupportKind::BModelFace;
    state.supportBModelIndex = 7;
    state.supportFaceIndex = 2;
    movementDriver.restoreState(state, {});

    CHECK(movementDriver.translateWithSupportedBModel(7, 16.0f, -8.0f, 32.0f));
    CHECK_EQ(movementDriver.state().x, doctest::Approx(116.0f));
    CHECK_EQ(movementDriver.state().y, doctest::Approx(192.0f));
    CHECK_EQ(movementDriver.state().footZ, doctest::Approx(332.0f));
    CHECK_EQ(movementDriver.state().fallStartZ, doctest::Approx(332.0f));
    CHECK_FALSE(movementDriver.translateWithSupportedBModel(8, 1.0f, 1.0f, 1.0f));

    state = movementDriver.state();
    state.airborne = true;
    movementDriver.restoreState(state, {});
    CHECK_FALSE(movementDriver.translateWithSupportedBModel(7, 1.0f, 1.0f, 1.0f));
}

TEST_CASE("outdoor mechanism pivot transform is shared by runtime points and BModel geometry")
{
    OpenYAMM::Game::EventRuntimeState runtimeState = {};
    OpenYAMM::Game::EventRuntimeState::OutdoorModelMechanismDefinition definition = {};
    definition.mechanismId = 900007;
    definition.interactionEventId = 30565;
    definition.bmodelIndex = 3;
    definition.pivotX = 100;
    definition.pivotY = 200;
    definition.rotationDegreesZ = 90.0f;
    definition.moveTimeMs = 1000;
    definition.closed = true;
    runtimeState.outdoorModelMechanisms[definition.mechanismId] = definition;
    OpenYAMM::Game::RuntimeMechanismState mechanismState = {};
    mechanismState.state = static_cast<uint16_t>(OpenYAMM::Game::EvtMechanismState::Open);
    runtimeState.mechanisms[definition.mechanismId] = mechanismState;

    const std::optional<uint16_t> interactionEventId =
        OpenYAMM::Game::outdoorBModelRuntimeInteractionEventId(&runtimeState, 3);
    REQUIRE(interactionEventId.has_value());
    CHECK_EQ(*interactionEventId, 30565u);
    CHECK_FALSE(OpenYAMM::Game::outdoorBModelRuntimeInteractionEventId(&runtimeState, 4).has_value());

    const int8_t rightLeafDirection = OpenYAMM::Game::outdoorMechanismOpenAwayRotationDirection(
        definition,
        {110.0f, 200.0f, 50.0f},
        {80.0f, 210.0f, 50.0f});
    const int8_t leftLeafDirection = OpenYAMM::Game::outdoorMechanismOpenAwayRotationDirection(
        definition,
        {90.0f, 200.0f, 50.0f},
        {80.0f, 210.0f, 50.0f});
    CHECK_EQ(rightLeafDirection, -1);
    CHECK_EQ(leftLeafDirection, 1);
    CHECK_EQ(
        OpenYAMM::Game::outdoorMechanismOpenAwayRotationDirection(
            definition,
            {110.0f, 200.0f, 50.0f},
            {80.0f, 190.0f, 50.0f}),
        1);
    CHECK_EQ(
        OpenYAMM::Game::outdoorMechanismOpenAwayRotationDirection(
            definition,
            {90.0f, 200.0f, 50.0f},
            {80.0f, 190.0f, 50.0f}),
        -1);

    const std::optional<OpenYAMM::Game::OutdoorBModelRuntimeTransformState> runtimeTransform =
        OpenYAMM::Game::outdoorBModelRuntimeTransform(&runtimeState, 3);
    REQUIRE(runtimeTransform.has_value());
    const bx::Vec3 transformedPoint = OpenYAMM::Game::applyOutdoorBModelRuntimeTransform(
        runtimeTransform,
        {110.0f, 200.0f, 50.0f});
    CHECK_EQ(transformedPoint.x, doctest::Approx(100.0f).epsilon(0.0001f));
    CHECK_EQ(transformedPoint.y, doctest::Approx(210.0f).epsilon(0.0001f));
    CHECK_EQ(transformedPoint.z, doctest::Approx(50.0f).epsilon(0.0001f));

    OpenYAMM::Game::OutdoorBModel bmodel = {};
    bmodel.vertices = {{110, 200, 50}, {110, 210, 50}, {110, 200, 60}};
    OpenYAMM::Game::OutdoorBModelFace face = {};
    face.vertexIndices = {0, 1, 2};
    face.polygonType = 5;
    bmodel.faces.push_back(face);
    const OpenYAMM::Game::OutdoorBModel transformedBModel =
        OpenYAMM::Game::transformOutdoorBModelForRuntime(bmodel, &runtimeState, 3);
    REQUIRE_EQ(transformedBModel.vertices.size(), 3u);
    CHECK_EQ(transformedBModel.vertices.front().x, 100);
    CHECK_EQ(transformedBModel.vertices.front().y, 210);
    CHECK_EQ(transformedBModel.vertices.front().z, 50);

    OpenYAMM::Game::OutdoorFaceGeometryData collisionGeometry = {};
    REQUIRE(OpenYAMM::Game::buildOutdoorFaceGeometry(
        transformedBModel,
        3,
        transformedBModel.faces.front(),
        0,
        collisionGeometry,
        true));
    REQUIRE_EQ(collisionGeometry.vertices.size(), 3u);

    for (size_t vertexIndex = 0; vertexIndex < bmodel.vertices.size(); ++vertexIndex)
    {
        const bx::Vec3 renderedPoint = OpenYAMM::Game::applyOutdoorBModelRuntimeTransform(
            runtimeTransform,
            OpenYAMM::Game::outdoorBModelVertexToWorld(bmodel.vertices[vertexIndex]));
        CHECK_EQ(collisionGeometry.vertices[vertexIndex].x, doctest::Approx(renderedPoint.x).epsilon(0.001f));
        CHECK_EQ(collisionGeometry.vertices[vertexIndex].y, doctest::Approx(renderedPoint.y).epsilon(0.001f));
        CHECK_EQ(collisionGeometry.vertices[vertexIndex].z, doctest::Approx(renderedPoint.z).epsilon(0.001f));
    }
}

TEST_CASE("MM9 door sounds: a scene sounds block round-trips and a closing door creaks then shuts")
{
    using OpenYAMM::Game::EventRuntimeState;
    using OpenYAMM::Game::EvtMechanismState;
    using OpenYAMM::Game::MechanismAudioProfile;
    using OpenYAMM::Game::RuntimeMechanismState;

    MechanismAudioProfile profile = {};
    std::string error;
    REQUIRE(OpenYAMM::Game::parseMechanismAudioProfile(
        YAML::Load("{position: {x: 1, y: 2, z: 3}, open_start: Door/door01open.wav, "
                   "close_start: Door/door01creak.wav, close_stop: Door/door01close.wav}"),
        profile,
        error));
    CHECK_EQ(profile.openStartSound, "Door/door01open.wav");
    CHECK_EQ(profile.closeStartSound, "Door/door01creak.wav");
    CHECK_EQ(profile.closeStopSound, "Door/door01close.wav");
    CHECK(profile.positional);
    CHECK_EQ(profile.z, 3);
    CHECK_FALSE(OpenYAMM::Game::parseMechanismAudioProfile(YAML::Load("{open_start: [a]}"), profile, error));

    YAML::Emitter emitter;
    emitter << YAML::BeginMap << YAML::Key << "sounds" << YAML::Value;
    OpenYAMM::Game::emitMechanismAudioProfile(emitter, profile);
    emitter << YAML::EndMap;
    MechanismAudioProfile reread = {};
    REQUIRE(OpenYAMM::Game::parseMechanismAudioProfile(YAML::Load(emitter.c_str())["sounds"], reread, error));
    CHECK_EQ(reread.closeStartSound, profile.closeStartSound);
    CHECK_EQ(reread.closeStopSound, profile.closeStopSound);
    CHECK_EQ(reread.x, 1);

    OpenYAMM::Game::IndoorMapData map;
    map.doorSounds = {{5, profile}};
    CHECK(OpenYAMM::Game::findIndoorDoorSounds(map, 5) != nullptr);
    CHECK(OpenYAMM::Game::findIndoorDoorSounds(map, 6) == nullptr);

    EventRuntimeState runtimeState = {};
    RuntimeMechanismState mechanism = {};
    mechanism.state = static_cast<uint16_t>(EvtMechanismState::Closing);
    mechanism.isMoving = true;
    OpenYAMM::Game::queueMechanismMovementAudio(
        runtimeState, 77, profile, static_cast<uint16_t>(EvtMechanismState::Open), false, mechanism);
    REQUIRE_EQ(runtimeState.pendingSounds.size(), 2u);
    CHECK_EQ(runtimeState.pendingSounds[1].soundName, "Door/door01creak.wav");
    CHECK(runtimeState.pendingSounds[1].soundScope == OpenYAMM::Game::SoundScope::World);

    // still closing: nothing new
    runtimeState.pendingSounds.clear();
    OpenYAMM::Game::queueMechanismMovementAudio(
        runtimeState, 77, profile, static_cast<uint16_t>(EvtMechanismState::Closing), true, mechanism);
    CHECK(runtimeState.pendingSounds.empty());

    mechanism.state = static_cast<uint16_t>(EvtMechanismState::Closed);
    mechanism.isMoving = false;
    OpenYAMM::Game::queueMechanismCompletionAudio(runtimeState, 77, profile, mechanism);
    REQUIRE_EQ(runtimeState.pendingSounds.size(), 2u);
    CHECK_EQ(runtimeState.pendingSounds[1].soundName, "Door/door01close.wav");
}

TEST_CASE("MM9 outdoor mechanism audio follows movement phases")
{
    using OpenYAMM::Game::EventRuntimeState;
    using OpenYAMM::Game::EvtMechanismState;
    using OpenYAMM::Game::RuntimeMechanismState;

    EventRuntimeState runtimeState = {};
    EventRuntimeState::OutdoorModelMechanismDefinition definition = {};
    definition.audio.openStartSound = "door/open.wav";
    definition.audio.openBusySound = "door/moving.wav";
    definition.audio.openStopSound = "door/stop.wav";
    definition.audio.x = 10;
    definition.audio.y = 20;
    definition.audio.z = 30;
    definition.audio.positional = true;
    RuntimeMechanismState mechanism = {};
    mechanism.state = static_cast<uint16_t>(EvtMechanismState::Opening);
    mechanism.isMoving = true;

    OpenYAMM::Game::queueMechanismMovementAudio(
        runtimeState,
        OpenYAMM::Game::outdoorMechanismAudioKey(900123),
        definition.audio,
        static_cast<uint16_t>(EvtMechanismState::Closed),
        false,
        mechanism);

    REQUIRE_EQ(runtimeState.pendingSounds.size(), 3u);
    CHECK(runtimeState.pendingSounds[0].kind == EventRuntimeState::PendingSound::Kind::StopKeyed);
    CHECK(runtimeState.pendingSounds[1].kind == EventRuntimeState::PendingSound::Kind::PlayOneShot);
    CHECK_EQ(runtimeState.pendingSounds[1].soundName, "door/open.wav");
    CHECK(runtimeState.pendingSounds[1].positional);
    CHECK_EQ(runtimeState.pendingSounds[2].kind, EventRuntimeState::PendingSound::Kind::PlayLoopingKeyed);
    CHECK_EQ(runtimeState.pendingSounds[2].soundName, "door/moving.wav");
    CHECK_EQ(runtimeState.pendingSounds[0].key, runtimeState.pendingSounds[2].key);

    runtimeState.pendingSounds.clear();
    mechanism.state = static_cast<uint16_t>(EvtMechanismState::Open);
    mechanism.isMoving = false;
    OpenYAMM::Game::queueMechanismCompletionAudio(
        runtimeState,
        OpenYAMM::Game::outdoorMechanismAudioKey(900123),
        definition.audio,
        mechanism);

    REQUIRE_EQ(runtimeState.pendingSounds.size(), 2u);
    CHECK(runtimeState.pendingSounds[0].kind == EventRuntimeState::PendingSound::Kind::StopKeyed);
    CHECK_EQ(runtimeState.pendingSounds[1].soundName, "door/stop.wav");
}

TEST_CASE("outdoor fly command is refused above maximum flight height")
{
    const SyntheticOutdoorWaterBoundaryScenario boundary = createSyntheticOutdoorWaterBoundaryScenario();
    OpenYAMM::Game::OutdoorMovementDriver movementDriver(
        boundary.mapData,
        std::nullopt,
        std::nullopt,
        std::nullopt,
        std::nullopt);
    movementDriver.initialize(boundary.landX, boundary.landY, 0.0f);
    movementDriver.setFlyingAvailable(true);

    OpenYAMM::Game::OutdoorMoveState state = movementDriver.state();
    state.footZ = movementDriver.tuning().maxFlightHeight + 512.0f;
    state.airborne = true;
    state.verticalVelocity = 0.0f;
    state.fallStartZ = state.footZ;
    state.fallDistance = 0.0f;
    movementDriver.restoreState(state, OpenYAMM::Game::OutdoorPartyMovementState{});
    movementDriver.setFlyingAvailable(true);

    OpenYAMM::Game::OutdoorMovementInput movementInput = {};
    movementInput.flyUp = true;
    movementDriver.update(movementInput, 0.1f);

    CHECK_FALSE(movementDriver.partyMovementState().flying);
    CHECK_GT(movementDriver.state().footZ, movementDriver.tuning().maxFlightHeight);
}

TEST_CASE("outdoor flight ceiling limits ascent without pushing party below terrain")
{
    OpenYAMM::Game::OutdoorMapData mapData = {};
    mapData.heightMap.assign(
        OpenYAMM::Game::OutdoorMapData::TerrainWidth * OpenYAMM::Game::OutdoorMapData::TerrainHeight,
        160);
    mapData.attributeMap.assign(
        OpenYAMM::Game::OutdoorMapData::TerrainWidth * OpenYAMM::Game::OutdoorMapData::TerrainHeight,
        0);
    OpenYAMM::Game::OutdoorMovementController movementController(
        mapData,
        std::nullopt,
        std::nullopt,
        std::nullopt,
        std::nullopt);

    const float x = OpenYAMM::Game::outdoorGridCornerWorldX(64);
    const float y = OpenYAMM::Game::outdoorGridCornerWorldY(64);
    const float terrainFootZ = OpenYAMM::Game::sampleOutdoorRenderedTerrainHeight(mapData, x, y) + 1.0f;
    REQUIRE_GT(terrainFootZ, 4000.0f);

    OpenYAMM::Game::OutdoorMoveState state = {};
    state.x = x;
    state.y = y;
    state.footZ = 4000.0f;
    state.airborne = true;
    state.fallStartZ = state.footZ;

    const OpenYAMM::Game::OutdoorMoveState resolved = movementController.resolveMove(
        state,
        0.0f,
        0.0f,
        512.0f,
        false,
        false,
        false,
        true,
        false,
        512.0f,
        256.0f,
        4000.0f,
        0.1f);

    CHECK_EQ(resolved.footZ, doctest::Approx(terrainFootZ));
    CHECK_EQ(resolved.verticalVelocity, doctest::Approx(0.0f));
}

TEST_CASE("outdoor flight ceiling stops player-controlled ascent")
{
    const SyntheticOutdoorWaterBoundaryScenario boundary = createSyntheticOutdoorWaterBoundaryScenario();
    OpenYAMM::Game::OutdoorMovementController movementController(
        boundary.mapData,
        std::nullopt,
        std::nullopt,
        std::nullopt,
        std::nullopt);

    OpenYAMM::Game::OutdoorMoveState state = movementController.initializeState(
        boundary.landX,
        boundary.landY,
        3990.0f);
    state.footZ = 3990.0f;
    state.airborne = true;
    state.fallStartZ = state.footZ;

    const OpenYAMM::Game::OutdoorMoveState resolved = movementController.resolveMove(
        state,
        0.0f,
        0.0f,
        512.0f,
        false,
        true,
        false,
        true,
        false,
        512.0f,
        256.0f,
        4000.0f,
        0.1f);

    CHECK_EQ(resolved.footZ, doctest::Approx(4000.0f));
    CHECK_EQ(resolved.verticalVelocity, doctest::Approx(100.0f));
}

TEST_CASE("outdoor terrain descriptors expose liquid flags for non-default tilesets")
{
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    REQUIRE(initializeTestAssetFileSystem(assetFileSystem));

    OpenYAMM::Game::OutdoorMapData ironsand = {};
    ironsand.fileName = "out04.odm";
    ironsand.masterTile = 1;
    ironsand.tileSetLookupIndices = {594, 558, 450, 522};

    const std::optional<std::vector<OpenYAMM::Game::TerrainTileDescriptor>> ironsandDescriptors =
        OpenYAMM::Game::loadTerrainTileDescriptors(assetFileSystem, ironsand);
    REQUIRE(ironsandDescriptors.has_value());
    CHECK((*ironsandDescriptors)[1].textureName == "plntyl");
    CHECK((*ironsandDescriptors)[126].textureName == "lavtyl");
    CHECK(((*ironsandDescriptors)[126].flags & OpenYAMM::Game::TerrainTileFlagWater) != 0);
    CHECK(((*ironsandDescriptors)[126].flags & OpenYAMM::Game::TerrainTileFlagBurn) != 0);

    const std::filesystem::path ironsandScenePath =
        std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/worlds/mm8/maps/out04.scene.yml";
    std::ifstream ironsandSceneFile(ironsandScenePath);
    REQUIRE(ironsandSceneFile.good());
    std::ostringstream ironsandSceneText;
    ironsandSceneText << ironsandSceneFile.rdbuf();

    OpenYAMM::Game::OutdoorSceneYmlLoader sceneLoader = {};
    std::string sceneError;
    const std::optional<OpenYAMM::Game::OutdoorSceneData> ironsandScene =
        sceneLoader.loadFromText(ironsandSceneText.str(), sceneError);
    REQUIRE_MESSAGE(ironsandScene.has_value(), sceneError.c_str());
    OpenYAMM::Game::OutdoorSceneData mergedIronsandScene = *ironsandScene;

    const std::filesystem::path ironsandOverlayPath =
        std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/worlds/mm8/maps/out04_1.scene.yml";
    std::ifstream ironsandOverlayFile(ironsandOverlayPath);
    REQUIRE(ironsandOverlayFile.good());
    std::ostringstream ironsandOverlayText;
    ironsandOverlayText << ironsandOverlayFile.rdbuf();
    REQUIRE_MESSAGE(
        sceneLoader.applyOverlayFromText(mergedIronsandScene, ironsandOverlayText.str(), sceneError),
        sceneError.c_str());
    CHECK(mergedIronsandScene.environment.flags.foggy);
    CHECK(mergedIronsandScene.environment.flags.alwaysFoggy);
    CHECK_EQ(mergedIronsandScene.environment.dayBitsRaw, 0x01);
    CHECK_EQ(mergedIronsandScene.environment.mapExtraBitsRaw, 0x40u);
    CHECK_EQ(mergedIronsandScene.environment.fogWeakDistance, 0);
    CHECK_EQ(mergedIronsandScene.environment.fogStrongDistance, 4096);
    REQUIRE_EQ(mergedIronsandScene.terrainFootstepSoundOverrides.size(), 72u);
    CHECK_EQ(mergedIronsandScene.terrainFootstepSoundOverrides.front().tileId, 90);
    CHECK_EQ(mergedIronsandScene.terrainFootstepSoundOverrides.front().walkSoundId, 91u);
    CHECK_EQ(mergedIronsandScene.terrainFootstepSoundOverrides.front().runSoundId, 52u);
    const auto ironsandLavaOverride = std::find_if(
        mergedIronsandScene.terrainFootstepSoundOverrides.begin(),
        mergedIronsandScene.terrainFootstepSoundOverrides.end(),
        [](const OpenYAMM::Game::OutdoorSceneTerrainFootstepSoundOverride &overrideEntry)
        {
            return overrideEntry.tileId == 126;
        });
    REQUIRE(ironsandLavaOverride != mergedIronsandScene.terrainFootstepSoundOverrides.end());
    CHECK_EQ(ironsandLavaOverride->walkSoundId, 101u);
    CHECK_EQ(ironsandLavaOverride->runSoundId, 62u);
    const auto ironsandDefaultOverride = std::find_if(
        mergedIronsandScene.terrainFootstepSoundOverrides.begin(),
        mergedIronsandScene.terrainFootstepSoundOverrides.end(),
        [](const OpenYAMM::Game::OutdoorSceneTerrainFootstepSoundOverride &overrideEntry)
        {
            return overrideEntry.tileId == 162;
        });
    REQUIRE(ironsandDefaultOverride != mergedIronsandScene.terrainFootstepSoundOverrides.end());
    CHECK_EQ(ironsandDefaultOverride->walkSoundId, 90u);
    CHECK_EQ(ironsandDefaultOverride->runSoundId, 51u);

    OpenYAMM::Game::OutdoorMapData shadowspire = {};
    shadowspire.fileName = "out06.odm";
    shadowspire.masterTile = 2;
    shadowspire.tileSetLookupIndices = {702, 738, 666, 774};

    const std::optional<std::vector<OpenYAMM::Game::TerrainTileDescriptor>> shadowspireDescriptors =
        OpenYAMM::Game::loadTerrainTileDescriptors(assetFileSystem, shadowspire);
    REQUIRE(shadowspireDescriptors.has_value());
    CHECK((*shadowspireDescriptors)[1].textureName == "gdtyl");
    CHECK((*shadowspireDescriptors)[162].textureName == "tartyl");
    CHECK(((*shadowspireDescriptors)[162].flags & OpenYAMM::Game::TerrainTileFlagWater) != 0);
    CHECK(((*shadowspireDescriptors)[162].flags & OpenYAMM::Game::TerrainTileFlagBurn) == 0);
    CHECK((*shadowspireDescriptors)[174].textureName == "trne");
    CHECK(((*shadowspireDescriptors)[174].flags & OpenYAMM::Game::TerrainTileFlagTransition) != 0);

    const std::filesystem::path shadowspireScenePath =
        std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/worlds/mm8/maps/out06.scene.yml";
    std::ifstream shadowspireSceneFile(shadowspireScenePath);
    REQUIRE(shadowspireSceneFile.good());
    std::ostringstream shadowspireSceneText;
    shadowspireSceneText << shadowspireSceneFile.rdbuf();

    const std::optional<OpenYAMM::Game::OutdoorSceneData> shadowspireScene =
        sceneLoader.loadFromText(shadowspireSceneText.str(), sceneError);
    REQUIRE_MESSAGE(shadowspireScene.has_value(), sceneError.c_str());
    OpenYAMM::Game::OutdoorSceneData mergedShadowspireScene = *shadowspireScene;

    const std::filesystem::path shadowspireOverlayPath =
        std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/worlds/mm8/maps/out06_1.scene.yml";
    std::ifstream shadowspireOverlayFile(shadowspireOverlayPath);
    REQUIRE(shadowspireOverlayFile.good());
    std::ostringstream shadowspireOverlayText;
    shadowspireOverlayText << shadowspireOverlayFile.rdbuf();
    REQUIRE_MESSAGE(
        sceneLoader.applyOverlayFromText(mergedShadowspireScene, shadowspireOverlayText.str(), sceneError),
        sceneError.c_str());
    CHECK_EQ(mergedShadowspireScene.environment.masterTile, 2);

    OpenYAMM::Game::OutdoorMapData mergedShadowspire = {};
    mergedShadowspire.fileName = "out06.odm";
    mergedShadowspire.masterTile = mergedShadowspireScene.environment.masterTile;
    mergedShadowspire.tileSetLookupIndices = mergedShadowspireScene.environment.tileSetLookupIndices;

    const std::optional<std::vector<OpenYAMM::Game::TerrainTileDescriptor>> mergedShadowspireDescriptors =
        OpenYAMM::Game::loadTerrainTileDescriptors(assetFileSystem, mergedShadowspire);
    REQUIRE(mergedShadowspireDescriptors.has_value());
    CHECK((*mergedShadowspireDescriptors)[1].textureName == "gdtyl");

    REQUIRE_EQ(mergedShadowspireScene.terrainFootstepSoundOverrides.size(), 12u);
    for (size_t overrideIndex = 0; overrideIndex < mergedShadowspireScene.terrainFootstepSoundOverrides.size();
        ++overrideIndex)
    {
        const OpenYAMM::Game::OutdoorSceneTerrainFootstepSoundOverride &overrideEntry =
            mergedShadowspireScene.terrainFootstepSoundOverrides[overrideIndex];
        CHECK_EQ(overrideEntry.tileId, overrideIndex + 1);
        CHECK_EQ(overrideEntry.walkSoundId, 95u);
        CHECK_EQ(overrideEntry.runSoundId, 56u);
    }
}

TEST_CASE("outdoor scene overlays apply partial environment flags")
{
    OpenYAMM::Game::OutdoorSceneYmlLoader sceneLoader = {};
    std::string sceneError;

    const std::filesystem::path scenePath =
        std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/worlds/mm8/maps/out06.scene.yml";
    std::ifstream sceneFile(scenePath);
    REQUIRE(sceneFile.good());
    std::ostringstream sceneText;
    sceneText << sceneFile.rdbuf();

    const std::optional<OpenYAMM::Game::OutdoorSceneData> scene =
        sceneLoader.loadFromText(sceneText.str(), sceneError);
    REQUIRE_MESSAGE(scene.has_value(), sceneError.c_str());

    OpenYAMM::Game::OutdoorSceneData mergedScene = *scene;
    const std::string overlayText =
        "format_version: 1\n"
        "kind: outdoor_scene_overlay\n"
        "environment:\n"
        "  flags:\n"
        "    foggy: true\n"
        "    underwater: true\n"
        "    always_foggy: true\n"
        "    red_fog: true\n"
        "  fog:\n"
        "    weak_distance: 128\n"
        "    strong_distance: 2048\n";

    REQUIRE_MESSAGE(sceneLoader.applyOverlayFromText(mergedScene, overlayText, sceneError), sceneError.c_str());
    CHECK(mergedScene.environment.flags.foggy);
    CHECK(mergedScene.environment.flags.underwater);
    CHECK(mergedScene.environment.flags.alwaysFoggy);
    CHECK(mergedScene.environment.flags.redFog);
    CHECK_EQ(mergedScene.environment.dayBitsRaw, 0x01);
    CHECK_EQ(mergedScene.environment.mapExtraBitsRaw, 0xc4u);
    CHECK_EQ(mergedScene.environment.fogWeakDistance, 128);
    CHECK_EQ(mergedScene.environment.fogStrongDistance, 2048);
}

TEST_CASE("outdoor scene profiles default to classic and require explicit BModel world opt in")
{
    OpenYAMM::Game::OutdoorSceneYmlLoader sceneLoader = {};
    std::string sceneError;
    const std::optional<OpenYAMM::Game::OutdoorSceneData> scene = sceneLoader.loadFromText(
        loadSourceFileText("assets_dev/worlds/mm8/maps/out01.scene.yml"),
        sceneError);
    REQUIRE_MESSAGE(scene.has_value(), sceneError.c_str());
    CHECK(scene->sceneProfile == OpenYAMM::Game::OutdoorSceneProfile::ClassicOdm);
    CHECK(scene->environment.locationType == OpenYAMM::Game::OutdoorLocationType::Exterior);
    CHECK(scene->runtimeRestrictions.allowRest);
    CHECK_FALSE(OpenYAMM::Game::outdoorLocationUsesIndoorGameplay(scene->environment.locationType));

    OpenYAMM::Game::OutdoorSceneData mergedScene = *scene;
    const std::string overlayText =
        "format_version: 1\n"
        "kind: outdoor_scene_overlay\n"
        "scene_profile: bmodel_world\n"
        "lighting:\n"
        "  lightmap_brightness_scale: 1.25\n"
        "rendering:\n"
        "  view_distance_scale: 0.5\n"
        "runtime_restrictions:\n"
        "  allow_rest: false\n"
        "environment:\n"
        "  location_type: enclosed\n";
    REQUIRE_MESSAGE(sceneLoader.applyOverlayFromText(mergedScene, overlayText, sceneError), sceneError.c_str());
    CHECK(mergedScene.sceneProfile == OpenYAMM::Game::OutdoorSceneProfile::BModelWorld);
    CHECK(mergedScene.environment.locationType == OpenYAMM::Game::OutdoorLocationType::Enclosed);
    CHECK_EQ(mergedScene.lighting.lightmapBrightnessScale, doctest::Approx(1.25f));
    REQUIRE(mergedScene.rendering.viewDistanceScale.has_value());
    CHECK_EQ(*mergedScene.rendering.viewDistanceScale, doctest::Approx(0.5f));
    CHECK_FALSE(mergedScene.runtimeRestrictions.allowRest);
    CHECK(OpenYAMM::Game::outdoorLocationUsesIndoorGameplay(mergedScene.environment.locationType));

    OpenYAMM::Game::OutdoorSceneData propagationScene = {};
    propagationScene.sceneProfile = OpenYAMM::Game::OutdoorSceneProfile::BModelWorld;
    propagationScene.environment.locationType = OpenYAMM::Game::OutdoorLocationType::Enclosed;
    propagationScene.lighting.lightmapBrightnessScale = 1.25f;
    OpenYAMM::Game::OutdoorMapData mapData = {};
    OpenYAMM::Game::MapDeltaData mapDeltaData = {};
    REQUIRE_MESSAGE(
        OpenYAMM::Game::buildOutdoorMapStateFromScene(propagationScene, mapData, mapDeltaData, sceneError),
        sceneError.c_str());
    CHECK(mapData.sceneProfile == OpenYAMM::Game::OutdoorSceneProfile::BModelWorld);
    CHECK(mapData.locationType == OpenYAMM::Game::OutdoorLocationType::Enclosed);
    CHECK_EQ(mapData.lightmapBrightnessScale, doctest::Approx(1.25f));
    CHECK_EQ(mapData.viewDistanceScale, doctest::Approx(0.4f));

    propagationScene.rendering.viewDistanceScale = 0.5f;
    REQUIRE_MESSAGE(
        OpenYAMM::Game::buildOutdoorMapStateFromScene(propagationScene, mapData, mapDeltaData, sceneError),
        sceneError.c_str());
    CHECK_EQ(mapData.viewDistanceScale, doctest::Approx(0.5f));
}

TEST_CASE("outdoor scene profiles reject unknown values")
{
    OpenYAMM::Game::OutdoorSceneYmlLoader sceneLoader = {};
    std::string sceneError;
    const std::optional<OpenYAMM::Game::OutdoorSceneData> scene = sceneLoader.loadFromText(
        loadSourceFileText("assets_dev/worlds/mm8/maps/out01.scene.yml"),
        sceneError);
    REQUIRE_MESSAGE(scene.has_value(), sceneError.c_str());

    OpenYAMM::Game::OutdoorSceneData mergedScene = *scene;
    CHECK_FALSE(sceneLoader.applyOverlayFromText(
        mergedScene,
        "format_version: 1\nkind: outdoor_scene_overlay\nscene_profile: inferred_mm9\n",
        sceneError));
    CHECK(sceneError.find("scene_profile") != std::string::npos);

    sceneError.clear();
    CHECK_FALSE(sceneLoader.applyOverlayFromText(
        mergedScene,
        "format_version: 1\nkind: outdoor_scene_overlay\nenvironment:\n  location_type: cavernish\n",
        sceneError));
    CHECK(sceneError.find("location_type") != std::string::npos);
}

TEST_CASE("outdoor scenes preserve authored day and night fog profiles")
{
    OpenYAMM::Game::OutdoorSceneYmlLoader sceneLoader = {};
    std::string sceneError;
    const std::optional<OpenYAMM::Game::OutdoorSceneData> baseScene = sceneLoader.loadFromText(
        loadSourceFileText("assets_dev/worlds/mm8/maps/out01.scene.yml"),
        sceneError);
    REQUIRE_MESSAGE(baseScene.has_value(), sceneError.c_str());

    OpenYAMM::Game::OutdoorSceneData scene = *baseScene;
    const std::string overlayText =
        "format_version: 1\n"
        "kind: outdoor_scene_overlay\n"
        "environment:\n"
        "  weather:\n"
        "    fog_mode: authored_day_night\n"
        "    authored_fog:\n"
        "      day:\n"
        "        enabled: true\n"
        "        near_distance: 64\n"
        "        far_distance: 11520\n"
        "        color_rgb: [127, 127, 127]\n"
        "      night:\n"
        "        enabled: true\n"
        "        near_distance: 64\n"
        "        far_distance: 11520\n"
        "        color_rgb: [0, 0, 0]\n";
    REQUIRE_MESSAGE(sceneLoader.applyOverlayFromText(scene, overlayText, sceneError), sceneError.c_str());
    CHECK(scene.environment.weather.fogMode == OpenYAMM::Game::OutdoorFogMode::AuthoredDayNight);
    CHECK(scene.environment.weather.authoredDayFog.configured);
    CHECK(scene.environment.weather.authoredDayFog.enabled);
    CHECK_EQ(scene.environment.weather.authoredDayFog.distances.weakDistance, 64);
    CHECK_EQ(scene.environment.weather.authoredDayFog.distances.strongDistance, 11520);
    CHECK_EQ(scene.environment.weather.authoredDayFog.colorRgb[0], 127);
    CHECK(scene.environment.weather.authoredNightFog.configured);
    CHECK_EQ(scene.environment.weather.authoredNightFog.colorRgb[0], 0);

    const OpenYAMM::Game::OutdoorFogProfile fogProfile =
        OpenYAMM::Game::buildOutdoorDirectFogProfile(64, 11520);
    CHECK_EQ(fogProfile.nearOpacity, doctest::Approx(0.0f));
    CHECK_EQ(fogProfile.strongOpacity, doctest::Approx(1.0f));
    CHECK_EQ(fogProfile.weakDistance, doctest::Approx(64.0f));
    CHECK_EQ(fogProfile.strongDistance, doctest::Approx(11520.0f));
}

TEST_CASE("outdoor scene surface animations preserve MM9 sprite frame rate")
{
    OpenYAMM::Game::OutdoorSceneYmlLoader sceneLoader = {};
    std::string sceneError;
    const std::optional<OpenYAMM::Game::OutdoorSceneData> scene = sceneLoader.loadFromText(
        loadSourceFileText("assets_dev/worlds/mm8/maps/out01.scene.yml"),
        sceneError);
    REQUIRE_MESSAGE(scene.has_value(), sceneError.c_str());

    std::ostringstream overlayText;
    overlayText <<
        "format_version: 1\n"
        "kind: outdoor_scene_overlay\n"
        "surface_animations:\n"
        "  - texture: Ocean4\n"
        "    frames_per_second: 15\n"
        "    frames:\n";

    for (int frameIndex = 0; frameIndex < 19; ++frameIndex)
    {
        overlayText << "      - OCEAN" << frameIndex << '\n';
    }

    OpenYAMM::Game::OutdoorSceneData mergedScene = *scene;
    REQUIRE_MESSAGE(
        sceneLoader.applyOverlayFromText(mergedScene, overlayText.str(), sceneError),
        sceneError.c_str());
    REQUIRE_EQ(mergedScene.surfaceAnimations.size(), 1);

    const OpenYAMM::Game::OutdoorSceneSurfaceAnimation &surfaceAnimation =
        mergedScene.surfaceAnimations.front();
    CHECK_EQ(surfaceAnimation.textureName, "ocean4");
    REQUIRE_EQ(surfaceAnimation.animation.frames.size(), 19);
    CHECK_EQ(surfaceAnimation.animation.animationLengthTicks, 162);
    CHECK_EQ(surfaceAnimation.animation.frames.front().frameLengthTicks, 9);
    CHECK_EQ(surfaceAnimation.animation.frames[9].frameLengthTicks, 9);
    CHECK_EQ(surfaceAnimation.animation.frames[10].frameLengthTicks, 8);
    CHECK_EQ(surfaceAnimation.animation.frameIndexAtTicks(8), 0);
    CHECK_EQ(surfaceAnimation.animation.frameIndexAtTicks(9), 1);
    CHECK_EQ(surfaceAnimation.animation.frameIndexAtTicks(161), 18);
    CHECK_EQ(surfaceAnimation.animation.frameIndexAtTicks(162), 0);
}

TEST_CASE("outdoor scene perception faces preserve MM9 authored detection difficulty")
{
    OpenYAMM::Game::OutdoorSceneYmlLoader sceneLoader = {};
    std::string sceneError;
    const std::optional<OpenYAMM::Game::OutdoorSceneData> baseScene = sceneLoader.loadFromText(
        loadSourceFileText("assets_dev/worlds/mm8/maps/out01.scene.yml"),
        sceneError);
    REQUIRE_MESSAGE(baseScene.has_value(), sceneError.c_str());

    OpenYAMM::Game::OutdoorSceneData parsedScene = *baseScene;
    REQUIRE_MESSAGE(
        sceneLoader.applyOverlayFromText(
            parsedScene,
            "format_version: 1\n"
            "kind: outdoor_scene_overlay\n"
            "bmodel_faces:\n"
            "  perception_faces:\n"
            "    - bmodel_index: 0\n"
            "      face_index: 0\n"
            "      difficulty: 12\n",
            sceneError),
        sceneError.c_str());
    REQUIRE_EQ(parsedScene.perceptionFaces.size(), 1u);
    CHECK_EQ(parsedScene.perceptionFaces.front().difficulty, 12);

    OpenYAMM::Game::OutdoorSceneData scene = {};
    scene.sceneProfile = OpenYAMM::Game::OutdoorSceneProfile::BModelWorld;
    scene.perceptionFaces.push_back({0, 0, 12});

    OpenYAMM::Game::OutdoorMapData mapData = {};
    mapData.bmodels.resize(1);
    mapData.bmodels.front().faces.resize(1);
    mapData.bmodels.front().faces.front().attributes =
        OpenYAMM::Game::faceAttributeBit(OpenYAMM::Game::FaceAttribute::IsSecret);
    OpenYAMM::Game::MapDeltaData mapDeltaData = {};
    REQUIRE_MESSAGE(
        OpenYAMM::Game::buildOutdoorMapStateFromScene(scene, mapData, mapDeltaData, sceneError),
        sceneError.c_str());
    CHECK_EQ(mapData.bmodels.front().faces.front().perceptionDifficulty, 12);
}

TEST_CASE("BModel-world scenes load typed linear mechanisms into outdoor map state")
{
    std::string sceneText = loadSourceFileText("assets_dev/worlds/mm8/maps/out01.scene.yml");
    const size_t kindEnd = sceneText.find('\n', sceneText.find("kind:"));
    REQUIRE(kindEnd != std::string::npos);
    sceneText.insert(kindEnd + 1, "scene_profile: bmodel_world\n");

    const size_t entitiesOffset = sceneText.find("entities:\n");
    REQUIRE(entitiesOffset != std::string::npos);
    sceneText.insert(
        entitiesOffset,
        "mechanisms:\n"
        "  - mechanism_id: 900123\n"
        "    event_id: 30123\n"
        "    source_object_index: 123\n"
        "    source_class: Door\n"
        "    source_name: TestDoor\n"
        "    kind: linear_door\n"
        "    binding:\n"
        "      target_kind: odm_bmodel\n"
        "      bmodel_index: 0\n"
        "      bmodel_name: TestDoor\n"
        "      confidence: exact_source_model_name\n"
        "    motion:\n"
        "      linear:\n"
        "        delta_openyamm: {x: 64, y: -32, z: 128}\n"
        "      move_time_ms: 750\n"
        "    activation:\n"
        "      start_open: true\n"
        "      push_open: true\n"
        "      touch_to_open: false\n"
        "      locked: false\n"
        "      open_away: true\n"
        "    sounds:\n"
        "      position: {x: 100, y: 200, z: 300}\n"
        "      open_start: door/open.wav\n"
        "      open_busy: door/moving.wav\n"
        "      open_stop: door/stop.wav\n"
        "      close_start: door/close.wav\n"
        "mm9_npc_greetings:\n"
        "  - source_object_index: 207\n"
        "    sound: voices/npc/npc_249.wav\n");

    OpenYAMM::Game::OutdoorSceneYmlLoader sceneLoader = {};
    std::string sceneError;
    const std::optional<OpenYAMM::Game::OutdoorSceneData> scene =
        sceneLoader.loadFromText(sceneText, sceneError);
    REQUIRE_MESSAGE(scene.has_value(), sceneError.c_str());
    REQUIRE_EQ(scene->mechanisms.size(), 1u);
    const OpenYAMM::Game::OutdoorBModelMechanism &mechanism = scene->mechanisms.front();
    CHECK(mechanism.kind == OpenYAMM::Game::OutdoorBModelMechanismKind::LinearDoor);
    CHECK(mechanism.motionKind == OpenYAMM::Game::OutdoorBModelMechanismMotionKind::Linear);
    CHECK_EQ(mechanism.mechanismId, 900123u);
    CHECK_EQ(mechanism.interactionEventId, 30123u);
    CHECK_EQ(mechanism.bmodelIndex, 0u);
    CHECK_EQ(mechanism.deltaX, 64);
    CHECK_EQ(mechanism.deltaY, -32);
    CHECK_EQ(mechanism.deltaZ, 128);
    CHECK_EQ(mechanism.moveTimeMs, 750u);
    CHECK(mechanism.startOpen);
    CHECK(mechanism.pushOpen);
    CHECK(mechanism.openAway);
    CHECK_EQ(mechanism.audio.openStartSound, "door/open.wav");
    CHECK_EQ(mechanism.audio.openBusySound, "door/moving.wav");
    CHECK_EQ(mechanism.audio.openStopSound, "door/stop.wav");
    CHECK_EQ(mechanism.audio.closeStartSound, "door/close.wav");
    CHECK(mechanism.audio.positional);
    CHECK_EQ(mechanism.audio.x, 100);
    CHECK_EQ(mechanism.audio.y, 200);
    CHECK_EQ(mechanism.audio.z, 300);
    REQUIRE_EQ(scene->mm9NpcGreetings.size(), 1u);
    CHECK_EQ(scene->mm9NpcGreetings.front().sourceObjectIndex, 207u);
    CHECK_EQ(scene->mm9NpcGreetings.front().soundName, "voices/npc/npc_249.wav");

    OpenYAMM::Game::OutdoorMapData mapData = {};
    size_t requiredBModelCount = 1;

    for (const OpenYAMM::Game::OutdoorSceneInteractiveFace &face : scene->interactiveFaces)
    {
        requiredBModelCount = std::max(requiredBModelCount, face.bmodelIndex + 1);
    }

    for (const OpenYAMM::Game::OutdoorSceneFaceAttributeOverride &face :
         scene->initialState.faceAttributeOverrides)
    {
        requiredBModelCount = std::max(requiredBModelCount, face.bmodelIndex + 1);
    }

    mapData.bmodels.resize(requiredBModelCount);

    for (const OpenYAMM::Game::OutdoorSceneInteractiveFace &face : scene->interactiveFaces)
    {
        mapData.bmodels[face.bmodelIndex].faces.resize(
            std::max(mapData.bmodels[face.bmodelIndex].faces.size(), face.faceIndex + 1));
    }

    for (const OpenYAMM::Game::OutdoorSceneFaceAttributeOverride &face :
         scene->initialState.faceAttributeOverrides)
    {
        mapData.bmodels[face.bmodelIndex].faces.resize(
            std::max(mapData.bmodels[face.bmodelIndex].faces.size(), face.faceIndex + 1));
    }
    OpenYAMM::Game::MapDeltaData mapDeltaData = {};
    REQUIRE_MESSAGE(
        OpenYAMM::Game::buildOutdoorMapStateFromScene(*scene, mapData, mapDeltaData, sceneError),
        sceneError.c_str());
    REQUIRE_EQ(mapData.mechanisms.size(), 1u);
    CHECK_EQ(mapData.mechanisms.front().mechanismId, 900123u);
    CHECK_EQ(mapData.mechanisms.front().interactionEventId, 30123u);
    REQUIRE_EQ(mapData.mm9NpcGreetings.size(), 1u);
    CHECK_EQ(mapData.mm9NpcGreetings.front().sourceObjectIndex, 207u);
}

TEST_CASE("outdoor authored overlays append actors and encounter spawns without changing base ownership")
{
    OpenYAMM::Game::OutdoorSceneYmlLoader sceneLoader = {};
    std::string sceneError;
    const std::optional<OpenYAMM::Game::OutdoorSceneData> scene = sceneLoader.loadFromText(
        loadSourceFileText("assets_dev/worlds/mm8/maps/out01.scene.yml"),
        sceneError);
    REQUIRE_MESSAGE(scene.has_value(), sceneError.c_str());

    OpenYAMM::Game::OutdoorSceneData mergedScene = *scene;
    const size_t baseSpawnCount = mergedScene.spawns.size();
    const size_t baseActorCount = mergedScene.initialState.actors.size();
    const size_t baseChestCount = mergedScene.initialState.chests.size();
    const std::string overlayText =
        "format_version: 1\n"
        "kind: outdoor_scene_overlay\n"
        "authored_content:\n"
        "  spawns:\n"
        "    - spawn_index: 9000\n"
        "      position: {x: 100, y: 200, z: 300}\n"
        "      radius: 64\n"
        "      type_id: 3\n"
        "      index: 1\n"
        "      attributes: 0\n"
        "      group: 77\n"
        "  actors:\n"
        "    - name: Authored Test Actor\n"
        "      npc_id: 0\n"
        "      attributes: 0\n"
        "      hp: 42\n"
        "      hostility_type: 0\n"
        "      monster_info_id: 1\n"
        "      monster_id: 5\n"
        "      radius: 60\n"
        "      height: 160\n"
        "      move_speed: 200\n"
        "      position: {x: 400, y: 500, z: 600}\n"
        "      sprite_ids: [1000, 1001, 1002, 1003]\n"
        "      sector_id: 0\n"
        "      current_action_animation: 0\n"
        "      carried_item_id: 0\n"
        "      group: 77\n"
        "      ally: 0\n"
        "      unique_name_index: 0\n"
        "  chests:\n"
        "    - chest_type_id: 0\n"
        "      flags: 0\n";

    REQUIRE_MESSAGE(sceneLoader.applyOverlayFromText(mergedScene, overlayText, sceneError), sceneError.c_str());
    CHECK_EQ(mergedScene.baseContentCounts.spawns, baseSpawnCount);
    CHECK_EQ(mergedScene.baseContentCounts.actors, baseActorCount);
    REQUIRE_EQ(mergedScene.spawns.size(), baseSpawnCount + 1);
    REQUIRE_EQ(mergedScene.initialState.actors.size(), baseActorCount + 1);
    REQUIRE_EQ(mergedScene.initialState.chests.size(), baseChestCount + 1);
    CHECK_EQ(mergedScene.spawns.back().spawn.group, 77);
    CHECK_EQ(mergedScene.initialState.actors.back().name, "Authored Test Actor");
    CHECK_EQ(mergedScene.initialState.actors.back().diagnosticSourceActorIndex, baseActorCount);
    CHECK_EQ(mergedScene.initialState.chests.back().rawItems.size(), 140u * 36u);
    CHECK_EQ(mergedScene.initialState.chests.back().inventoryMatrix.size(), 140u);
}

TEST_CASE("outdoor scene overlays can override actor NPC ids")
{
    const auto loadText =
        [](const std::filesystem::path &path)
        {
            std::ifstream file(path);
            REQUIRE(file.good());
            std::ostringstream text;
            text << file.rdbuf();
            return text.str();
        };

    OpenYAMM::Game::OutdoorSceneYmlLoader sceneLoader = {};
    std::string sceneError;
    const std::filesystem::path scenePath =
        std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/worlds/mm8/maps/out01.scene.yml";

    const std::optional<OpenYAMM::Game::OutdoorSceneData> scene =
        sceneLoader.loadFromText(loadText(scenePath), sceneError);
    REQUIRE_MESSAGE(scene.has_value(), sceneError.c_str());
    REQUIRE_FALSE(scene->initialState.actors.empty());
    CHECK_EQ(scene->initialState.actors.front().npcId, 27);

    OpenYAMM::Game::OutdoorSceneData mergedScene = *scene;
    const std::string overlayText =
        "format_version: 1\n"
        "kind: outdoor_scene_overlay\n"
        "initial_state:\n"
        "  actor_npc_id_overrides:\n"
        "    - actor_index: 0\n"
        "      npc_id: 31\n";

    REQUIRE_MESSAGE(
        sceneLoader.applyOverlayFromText(mergedScene, overlayText, sceneError),
        sceneError.c_str());
    REQUIRE_FALSE(mergedScene.initialState.actors.empty());
    CHECK_EQ(mergedScene.initialState.actors.front().npcId, 31);
}

TEST_CASE("map decoration names take precedence over legacy decoration ids")
{
    OpenYAMM::Game::DecorationTable decorationTable;
    REQUIRE(decorationTable.loadRows(loadSourceTabSeparatedRows("assets_dev/engine/data_tables/decoration_data.txt")));

    const OpenYAMM::Game::DecorationLookupResult smoke =
        decorationTable.resolveMapDecoration(13, "smoke");
    REQUIRE(smoke.pEntry != nullptr);
    CHECK_EQ(smoke.decorationId, 22);
    CHECK_EQ(smoke.pEntry->internalName, "smoke");
    CHECK(smoke.pEntry->hint.empty());
    CHECK((smoke.pEntry->flags & static_cast<uint16_t>(OpenYAMM::Game::DecorationDescFlag::EmitSmoke)) != 0);

    const OpenYAMM::Game::DecorationLookupResult partyStart =
        decorationTable.resolveMapDecoration(13, "Party Start");
    REQUIRE(partyStart.pEntry != nullptr);
    CHECK_EQ(partyStart.decorationId, 14);
    CHECK_EQ(partyStart.pEntry->internalName, "party start");
    CHECK((partyStart.pEntry->flags & static_cast<uint16_t>(OpenYAMM::Game::DecorationDescFlag::DontDraw)) != 0);

    const OpenYAMM::Game::DecorationLookupResult nullDecoration =
        decorationTable.resolveMapDecoration(13, "null");
    REQUIRE(nullDecoration.pEntry != nullptr);
    CHECK_EQ(nullDecoration.decorationId, 0);
    CHECK_EQ(nullDecoration.pEntry->internalName, "null");
    CHECK(nullDecoration.pEntry->hint.empty());
    CHECK_EQ(nullDecoration.pEntry->spriteId, 0);

    const OpenYAMM::Game::DecorationLookupResult emptyNameDecoration =
        decorationTable.resolveMapDecoration(13, "");
    REQUIRE(emptyNameDecoration.pEntry != nullptr);
    CHECK_EQ(emptyNameDecoration.decorationId, 0);
    CHECK_EQ(emptyNameDecoration.pEntry->internalName, "null");
    CHECK(emptyNameDecoration.pEntry->hint.empty());
    CHECK_EQ(emptyNameDecoration.pEntry->spriteId, 0);

    const OpenYAMM::Game::DecorationLookupResult fallback =
        decorationTable.resolveMapDecoration(13, "missing-decoration-name");
    REQUIRE(fallback.pEntry != nullptr);
    CHECK_EQ(fallback.decorationId, 13);
    CHECK_EQ(fallback.pEntry->internalName, "pending");

    const OpenYAMM::Game::DecorationLookupResult mm6Barrel =
        decorationTable.resolveMapDecoration(13, "Barrel");
    REQUIRE(mm6Barrel.pEntry != nullptr);
    CHECK_EQ(mm6Barrel.decorationId, 155);
    CHECK_EQ(mm6Barrel.pEntry->internalName, "bigbarel");

    const OpenYAMM::Game::DecorationLookupResult mm6Keg =
        decorationTable.resolveMapDecoration(13, "Keg");
    REQUIRE(mm6Keg.pEntry != nullptr);
    CHECK_EQ(mm6Keg.decorationId, 156);
    CHECK_EQ(mm6Keg.pEntry->internalName, "smlbarel");

    const OpenYAMM::Game::DecorationLookupResult mm6FlourSack =
        decorationTable.resolveMapDecoration(13, "FlourSack");
    REQUIRE(mm6FlourSack.pEntry != nullptr);
    CHECK_EQ(mm6FlourSack.decorationId, 150);
    CHECK_EQ(mm6FlourSack.pEntry->internalName, "floursac");

    const OpenYAMM::Game::DecorationLookupResult mm7Barrel =
        decorationTable.resolveMapDecoration(267, "Barrel");
    REQUIRE(mm7Barrel.pEntry != nullptr);
    CHECK_EQ(mm7Barrel.decorationId, 267);
    CHECK_EQ(mm7Barrel.pEntry->internalName, "7dec24");

    const OpenYAMM::Game::DecorationLookupResult mm7BeaconFire =
        decorationTable.resolveMapDecoration(305, "dec61");
    REQUIRE(mm7BeaconFire.pEntry != nullptr);
    CHECK_EQ(mm7BeaconFire.decorationId, 306);
    CHECK_EQ(mm7BeaconFire.pEntry->internalName, "dec61");
    CHECK_EQ(mm7BeaconFire.pEntry->hint, "beacon fire");

    OpenYAMM::Game::OutdoorSceneYmlLoader sceneLoader = {};
    std::string sceneError;
    const std::optional<OpenYAMM::Game::OutdoorSceneData> out01Scene =
        sceneLoader.loadFromText(loadSourceFileText("assets_dev/worlds/mm8/maps/out01.scene.yml"), sceneError);
    REQUIRE_MESSAGE(out01Scene.has_value(), sceneError.c_str());

    const OpenYAMM::Game::OutdoorSceneEntity *pSmokeEntity = nullptr;
    const OpenYAMM::Game::OutdoorSceneEntity *pPartyStartEntity = nullptr;

    for (const OpenYAMM::Game::OutdoorSceneEntity &entity : out01Scene->entities)
    {
        if (entity.entity.name == "smoke" && pSmokeEntity == nullptr)
        {
            pSmokeEntity = &entity;
        }
        else if (entity.entity.name == "Party Start" && pPartyStartEntity == nullptr)
        {
            pPartyStartEntity = &entity;
        }
    }

    REQUIRE(pSmokeEntity != nullptr);
    const OpenYAMM::Game::DecorationLookupResult out01Smoke =
        decorationTable.resolveMapDecoration(pSmokeEntity->entity.decorationListId, pSmokeEntity->entity.name);
    REQUIRE(out01Smoke.pEntry != nullptr);
    CHECK_EQ(out01Smoke.decorationId, 22);

    REQUIRE(pPartyStartEntity != nullptr);
    const OpenYAMM::Game::DecorationLookupResult out01PartyStart =
        decorationTable.resolveMapDecoration(
            pPartyStartEntity->entity.decorationListId,
            pPartyStartEntity->entity.name);
    REQUIRE(out01PartyStart.pEntry != nullptr);
    CHECK_EQ(out01PartyStart.decorationId, 14);

    const std::optional<OpenYAMM::Game::OutdoorSceneData> outa1Scene =
        sceneLoader.loadFromText(loadSourceFileText("assets_dev/worlds/mm6/maps/outa1.scene.yml"), sceneError);
    REQUIRE_MESSAGE(outa1Scene.has_value(), sceneError.c_str());

    const OpenYAMM::Game::OutdoorSceneEntity *pEmptyNameEntity = nullptr;

    for (const OpenYAMM::Game::OutdoorSceneEntity &entity : outa1Scene->entities)
    {
        if (entity.entityIndex == 608)
        {
            pEmptyNameEntity = &entity;
            break;
        }
    }

    REQUIRE(pEmptyNameEntity != nullptr);
    CHECK(pEmptyNameEntity->entity.name.empty());
    CHECK_EQ(pEmptyNameEntity->entity.decorationListId, 13);

    const OpenYAMM::Game::DecorationLookupResult outa1EmptyName =
        decorationTable.resolveMapDecoration(
            pEmptyNameEntity->entity.decorationListId,
            pEmptyNameEntity->entity.name);
    REQUIRE(outa1EmptyName.pEntry != nullptr);
    CHECK_EQ(outa1EmptyName.decorationId, 0);
    CHECK_EQ(outa1EmptyName.pEntry->spriteId, 0);
}

TEST_CASE("mm6 Dragoons Caverns legacy prop names resolve through merged decoration aliases")
{
    const std::vector<uint8_t> mapBytes =
        loadSourceFileBytes("assets_dev/worlds/mm6/maps/6d06.blv");
    const OpenYAMM::Game::IndoorMapDataLoader mapLoader = {};
    const std::optional<OpenYAMM::Game::IndoorMapData> mapData = mapLoader.loadFromBytes(mapBytes);
    REQUIRE(mapData.has_value());
    REQUIRE_GT(mapData->entities.size(), 98u);

    OpenYAMM::Game::DecorationTable decorationTable;
    REQUIRE(decorationTable.loadRows(loadSourceTabSeparatedRows("assets_dev/engine/data_tables/decoration_data.txt")));

    struct ExpectedProp
    {
        size_t entityIndex = 0;
        const char *pLegacyName = nullptr;
        uint16_t decorationId = 0;
        const char *pInternalName = nullptr;
        uint16_t spriteId = 0;
    };

    const std::array<ExpectedProp, 8> expectedProps = {{
        {91, "FlourSack", 150, "floursac", 17882},
        {92, "FlourSack", 150, "floursac", 17882},
        {93, "FlourSack", 150, "floursac", 17882},
        {94, "FlourSack", 150, "floursac", 17882},
        {95, "FlourSack", 150, "floursac", 17882},
        {96, "Barrel", 155, "bigbarel", 17878},
        {97, "Barrel", 155, "bigbarel", 17878},
        {98, "Keg", 156, "smlbarel", 17789},
    }};

    for (const ExpectedProp &expected : expectedProps)
    {
        const OpenYAMM::Game::IndoorEntity &entity = mapData->entities[expected.entityIndex];
        CHECK_EQ(entity.decorationListId, 13);
        CHECK_EQ(entity.name, expected.pLegacyName);

        const OpenYAMM::Game::DecorationLookupResult resolved =
            decorationTable.resolveMapDecoration(entity.decorationListId, entity.name);
        REQUIRE(resolved.pEntry != nullptr);
        CHECK_EQ(resolved.decorationId, expected.decorationId);
        CHECK_EQ(resolved.pEntry->internalName, expected.pInternalName);
        CHECK_EQ(resolved.pEntry->spriteId, expected.spriteId);
    }
}

TEST_CASE("mm6 Dragoons Caverns flour sack states use MMMerge food search and clear")
{
    const std::vector<uint8_t> mapBytes =
        loadSourceFileBytes("assets_dev/worlds/mm6/maps/6d06.blv");
    const OpenYAMM::Game::IndoorMapDataLoader mapLoader = {};
    const std::optional<OpenYAMM::Game::IndoorMapData> mapData = mapLoader.loadFromBytes(mapBytes);
    REQUIRE(mapData.has_value());
    REQUIRE_GT(mapData->entities.size(), 93u);

    const OpenYAMM::Game::IndoorEntity &entity = mapData->entities[93];
    CHECK_EQ(entity.name, "FlourSack");
    CHECK_EQ(entity.decorationListId, 13u);
    CHECK_EQ(entity.scriptEventId(), 0u);

    OpenYAMM::Game::DecorationTable decorationTable;
    REQUIRE(decorationTable.loadRows(loadSourceTabSeparatedRows("assets_dev/engine/data_tables/decoration_data.txt")));

    const OpenYAMM::Game::DecorationLookupResult decoration =
        decorationTable.resolveMapDecoration(entity.decorationListId, entity.name);
    REQUIRE(decoration.pEntry != nullptr);
    CHECK_EQ(decoration.decorationId, 150u);
    CHECK_EQ(decoration.pEntry->internalName, "floursac");
    CHECK_EQ(decoration.pEntry->hint, "sack");

    const std::optional<OpenYAMM::Game::InteractiveDecorationBindingSpec> bindingSpec =
        OpenYAMM::Game::resolveInteractiveDecorationBindingSpec(*decoration.pEntry, entity.name);
    REQUIRE(bindingSpec.has_value());
    CHECK_EQ(bindingSpec->family, OpenYAMM::Game::InteractiveDecorationFamily::FlourSack);
    CHECK_EQ(bindingSpec->baseEventId, 1741u);
    CHECK_EQ(bindingSpec->eventCount, 2u);
    CHECK(bindingSpec->hideWhenCleared);
    CHECK_FALSE(OpenYAMM::Game::interactiveDecorationIsCleared(
        0,
        bindingSpec->eventCount,
        bindingSpec->hideWhenCleared));
    CHECK(OpenYAMM::Game::interactiveDecorationIsCleared(
        bindingSpec->eventCount,
        bindingSpec->eventCount,
        bindingSpec->hideWhenCleared));

    const uint8_t initialState =
        OpenYAMM::Game::initialInteractiveDecorationState(bindingSpec->family, 93u);
    REQUIRE_EQ(initialState, 1u);

    const std::string globalSource =
        loadSourceFileText("assets_dev/engine/scripts/common/event_support.lua") + "\n\n"
        + loadSourceFileText("assets_dev/worlds/mm6/events/common/mm6_common.lua") + "\n\n"
        + loadSourceFileText("assets_dev/engine/events/Global.lua") + "\n\n"
        + loadSourceFileText("assets_dev/worlds/mm6/events/Global_mm6_mmmerge.lua");
    std::string globalError;
    const std::optional<OpenYAMM::Game::ScriptedEventProgram> globalProgram =
        OpenYAMM::Game::ScriptedEventProgram::loadFromLuaText(
            globalSource,
            "@events/Global.lua + events/Global_mm6_mmmerge.lua",
            OpenYAMM::Game::ScriptedEventScope::Global,
            globalError);
    REQUIRE_MESSAGE(globalProgram.has_value(), globalError.c_str());
    CHECK_EQ(globalProgram->getHint(1741).value_or(""), "Flour Sack");
    CHECK_EQ(globalProgram->getHint(1742).value_or(""), "Flour Sack");

    for (uint8_t storedState : {uint8_t{0}, initialState})
    {
        OpenYAMM::Game::Party party = {};
        party.seed(createRegressionPartySeed());
        party.clearPendingAudioRequests();
        const int initialFood = party.food();

        OpenYAMM::Game::EventRuntimeState runtimeState = {};
        runtimeState.decorVars[0] = storedState;
        OpenYAMM::Game::EventRuntimeState::ActiveDecorationContext context = {};
        context.decorVarIndex = 0;
        context.baseEventId = bindingSpec->baseEventId;
        context.currentEventId = static_cast<uint16_t>(bindingSpec->baseEventId + storedState);
        context.eventCount = bindingSpec->eventCount;
        context.hideWhenCleared = bindingSpec->hideWhenCleared;
        runtimeState.activeDecorationContext = context;

        OpenYAMM::Game::EventRuntime eventRuntime = {};
        REQUIRE(eventRuntime.executeEventById(
            std::nullopt,
            globalProgram,
            context.currentEventId,
            runtimeState,
            &party));
        const int foundFood = party.food() - initialFood;
        CHECK_GE(foundFood, 0);
        CHECK_LE(foundFood, 2);
        REQUIRE_EQ(runtimeState.statusMessages.size(), 1u);
        CHECK_EQ(
            runtimeState.statusMessages.front(),
            foundFood > 0 ? "You find " + std::to_string(foundFood) + " food" : "Empty sack");
        CHECK_EQ(runtimeState.decorVars[0], bindingSpec->eventCount);
        CHECK(OpenYAMM::Game::interactiveDecorationIsCleared(
            runtimeState.decorVars[0],
            bindingSpec->eventCount,
            bindingSpec->hideWhenCleared));
        CHECK(std::none_of(
            party.pendingAudioRequests().begin(),
            party.pendingAudioRequests().end(),
            [](const OpenYAMM::Game::Party::PendingAudioRequest &request)
            {
                return request.kind == OpenYAMM::Game::Party::PendingAudioRequest::Kind::Sound
                    && request.soundId == OpenYAMM::Game::SoundId::Eat;
            }));
    }
}

TEST_CASE("stat barrel and cauldron hover effects follow the autonotes their events set")
{
    const std::string globalLua = loadSourceFileText("assets_dev/engine/events/Global.lua");
    const std::string globalSource =
        loadSourceFileText("assets_dev/engine/scripts/common/event_support.lua") + "\n\n" + globalLua + "\n\n"
        + loadSourceFileText("assets_dev/engine/events/Global_learned_effects.lua");
    std::string error;
    const std::optional<OpenYAMM::Game::ScriptedEventProgram> globalProgram =
        OpenYAMM::Game::ScriptedEventProgram::loadFromLuaText(
            globalSource,
            "@events/Global.lua + events/Global_learned_effects.lua",
            OpenYAMM::Game::ScriptedEventScope::Global,
            error);
    REQUIRE_MESSAGE(globalProgram.has_value(), error.c_str());

    const std::optional<OpenYAMM::Game::ScriptedEventProgram::LearnedEffect> orange = globalProgram->learnedEffect(272);
    REQUIRE(orange.has_value());
    CHECK_EQ(orange->autonoteId, 18u);
    CHECK_EQ(orange->effect, "+2 Intellect");
    CHECK_FALSE(globalProgram->learnedEffect(268).has_value());
    CHECK_FALSE(globalProgram->learnedEffect(276).has_value());

    // Each effect must be gated by the autonote its own event sets, or the hover would reveal an untried barrel.
    for (uint16_t eventId = 269; eventId <= 280; ++eventId)
    {
        const std::optional<OpenYAMM::Game::ScriptedEventProgram::LearnedEffect> effect =
            globalProgram->learnedEffect(eventId);

        if (eventId == 276)
        {
            continue;
        }

        REQUIRE_MESSAGE(effect.has_value(), eventId);
        const std::string header = "RegisterGlobalEvent(" + std::to_string(eventId) + ",";
        const size_t begin = globalLua.find(header);
        REQUIRE_NE(begin, std::string::npos);
        const size_t end = globalLua.find("RegisterGlobalEvent(", begin + header.size());
        const std::string body = globalLua.substr(begin, end - begin);
        CHECK_MESSAGE(body.find("SetAutonote(" + std::to_string(effect->autonoteId) + ")") != std::string::npos,
            eventId);
    }
}

TEST_CASE("fountain and well hover effects come from the map's exported learned effects")
{
    const std::string mapLua = loadSourceFileText("assets_dev/worlds/mm7/events/maps/7out03.lua");
    const std::string source =
        loadSourceFileText("assets_dev/engine/scripts/common/event_support.lua") + "\n\n" + mapLua;
    std::string error;
    const std::optional<OpenYAMM::Game::ScriptedEventProgram> mapProgram =
        OpenYAMM::Game::ScriptedEventProgram::loadFromLuaText(
            source,
            "@events/maps/7out03.lua",
            OpenYAMM::Game::ScriptedEventScope::Map,
            error);
    REQUIRE_MESSAGE(mapProgram.has_value(), error.c_str());

    // Steadwick's central fountain: +50 Might, recorded by autonote 267.
    const std::optional<OpenYAMM::Game::ScriptedEventProgram::LearnedEffect> fountain = mapProgram->learnedEffect(208);
    REQUIRE(fountain.has_value());
    CHECK_EQ(fountain->autonoteId, 267u);
    CHECK_EQ(fountain->effect, "+50 Might (Temporary)");

    // The well that gives gold to the poor reports no numeric effect, so its hover never changes.
    CHECK_FALSE(mapProgram->learnedEffect(202).has_value());
}

TEST_CASE("food inventory items explicitly retain the eating sound")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Party party = {};
    party.seed(createRegressionPartySeed());
    party.clearPendingAudioRequests();

    OpenYAMM::Game::InventoryItem apple = {};
    apple.objectDescriptionId = 1432;
    const int initialFood = party.food();

    const OpenYAMM::Game::InventoryItemUseResult result =
        OpenYAMM::Game::InventoryItemUseRuntime::useItemOnMember(
            party,
            0,
            apple,
            gameData.itemTable,
            nullptr);

    REQUIRE(result.handled);
    CHECK(result.consumed);
    CHECK_EQ(result.action, OpenYAMM::Game::InventoryItemUseAction::EatFoodItem);
    REQUIRE(result.soundId.has_value());
    CHECK_EQ(*result.soundId, OpenYAMM::Game::SoundId::Eat);
    CHECK_EQ(party.food(), initialFood + 1);
    CHECK(party.pendingAudioRequests().empty());
}

TEST_CASE("only food items are eaten, not items whose names contain a food word")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();

    // Green Apple, Red Apple, Apple and Tobersk Fruit.
    for (uint32_t foodItemId : {655u, 1432u, 2104u, 643u})
    {
        OpenYAMM::Game::InventoryItem food = {};
        food.objectDescriptionId = foodItemId;
        CHECK_MESSAGE(
            OpenYAMM::Game::InventoryItemUseRuntime::classifyItemUse(food, gameData.itemTable)
                == OpenYAMM::Game::InventoryItemUseAction::EatFoodItem,
            foodItemId);
    }

    // Labyrinth Grapple is a polearm; its name contains "apple".
    OpenYAMM::Game::InventoryItem grapple = {};
    grapple.objectDescriptionId = 50;
    CHECK_NE(
        OpenYAMM::Game::InventoryItemUseRuntime::classifyItemUse(grapple, gameData.itemTable),
        OpenYAMM::Game::InventoryItemUseAction::EatFoodItem);
}

TEST_CASE("mm7 shoals scene overlay combines always dark fog with underwater tint")
{
    OpenYAMM::Game::OutdoorSceneYmlLoader sceneLoader = {};
    std::string sceneError;

    const std::filesystem::path scenePath =
        std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/worlds/mm7/maps/7out15.scene.yml";
    std::ifstream sceneFile(scenePath);
    REQUIRE(sceneFile.good());
    std::ostringstream sceneText;
    sceneText << sceneFile.rdbuf();

    const std::optional<OpenYAMM::Game::OutdoorSceneData> scene =
        sceneLoader.loadFromText(sceneText.str(), sceneError);
    REQUIRE_MESSAGE(scene.has_value(), sceneError.c_str());

    OpenYAMM::Game::OutdoorSceneData mergedScene = *scene;

    const std::filesystem::path overlayPath =
        std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/worlds/mm7/maps/7out15_1.scene.yml";
    std::ifstream overlayFile(overlayPath);
    REQUIRE(overlayFile.good());
    std::ostringstream overlayText;
    overlayText << overlayFile.rdbuf();

    REQUIRE_MESSAGE(
        sceneLoader.applyOverlayFromText(mergedScene, overlayText.str(), sceneError),
        sceneError.c_str());
    CHECK(mergedScene.environment.flags.underwater);
    CHECK(mergedScene.environment.flags.alwaysDark);
    CHECK(mergedScene.environment.flags.alwaysFoggy);
    CHECK_EQ(mergedScene.environment.dayBitsRaw, 0x00);
    CHECK_EQ(mergedScene.environment.mapExtraBitsRaw, 0x54u);
}

TEST_CASE("mm6 outdoor scene overlays restore mmmerge footstep sound overrides")
{
    OpenYAMM::Game::OutdoorSceneYmlLoader sceneLoader = {};
    std::string sceneError;

    const auto loadSceneText = [](const std::filesystem::path &path)
    {
        std::ifstream file(path);
        REQUIRE(file.good());
        std::ostringstream text;
        text << file.rdbuf();
        return text.str();
    };

    const auto loadMergedScene =
        [&](const char *pMapName, const char *pOverlayName)
        {
            const std::filesystem::path scenePath =
                std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/worlds/mm6/maps" / pMapName;
            const std::filesystem::path overlayPath =
                std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/worlds/mm6/maps" / pOverlayName;

            const std::optional<OpenYAMM::Game::OutdoorSceneData> scene =
                sceneLoader.loadFromText(loadSceneText(scenePath), sceneError);
            REQUIRE_MESSAGE(scene.has_value(), sceneError.c_str());

            OpenYAMM::Game::OutdoorSceneData mergedScene = *scene;
            REQUIRE_MESSAGE(
                sceneLoader.applyOverlayFromText(mergedScene, loadSceneText(overlayPath), sceneError),
                sceneError);
            return mergedScene;
        };

    const auto findOverride =
        [](const OpenYAMM::Game::OutdoorSceneData &scene, uint16_t tileId)
        {
            return std::find_if(
                scene.terrainFootstepSoundOverrides.begin(),
                scene.terrainFootstepSoundOverrides.end(),
                [tileId](const OpenYAMM::Game::OutdoorSceneTerrainFootstepSoundOverride &overrideEntry)
                {
                    return overrideEntry.tileId == tileId;
                });
        };

    const OpenYAMM::Game::OutdoorSceneData outa2Scene = loadMergedScene("outa2.scene.yml", "outa2_1.scene.yml");
    const auto outa2DefaultOverride = findOverride(outa2Scene, 0);
    REQUIRE(outa2DefaultOverride != outa2Scene.terrainFootstepSoundOverrides.end());
    CHECK_EQ(outa2DefaultOverride->walkSoundId, 91u);
    CHECK_EQ(outa2DefaultOverride->runSoundId, 52u);

    const OpenYAMM::Game::OutdoorSceneData outa3Scene = loadMergedScene("outa3.scene.yml", "outa3_1.scene.yml");
    const auto outa3DefaultOverride = findOverride(outa3Scene, 0);
    REQUIRE(outa3DefaultOverride != outa3Scene.terrainFootstepSoundOverrides.end());
    CHECK_EQ(outa3DefaultOverride->walkSoundId, 91u);
    CHECK_EQ(outa3DefaultOverride->runSoundId, 52u);
    const auto outa3TileSetOverride = findOverride(outa3Scene, 6);
    REQUIRE(outa3TileSetOverride != outa3Scene.terrainFootstepSoundOverrides.end());
    CHECK_EQ(outa3TileSetOverride->walkSoundId, 90u);
    CHECK_EQ(outa3TileSetOverride->runSoundId, 51u);

    const OpenYAMM::Game::OutdoorSceneData outb3Scene = loadMergedScene("outb3.scene.yml", "outb3_1.scene.yml");
    const auto outb3TileSetOverride = findOverride(outb3Scene, 6);
    REQUIRE(outb3TileSetOverride != outb3Scene.terrainFootstepSoundOverrides.end());
    CHECK_EQ(outb3TileSetOverride->walkSoundId, 91u);
    CHECK_EQ(outb3TileSetOverride->runSoundId, 52u);

    const OpenYAMM::Game::OutdoorSceneData oute3Scene =
        loadMergedScene("oute3.scene.yml", "oute3.scene.1.yml");
    REQUIRE_GT(oute3Scene.initialState.actors.size(), 37u);
    CHECK_EQ(oute3Scene.initialState.actors[37].x, -8815);
    CHECK_EQ(oute3Scene.initialState.actors[37].y, -9070);
    CHECK_EQ(oute3Scene.initialState.actors[37].z, 458);
}

TEST_CASE("mm7 arena map fixups expose runtime restrictions and arena master topic")
{
    const std::filesystem::path arenaScenePath =
        std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/worlds/mm7/maps/7d05.scene.yml";
    std::ifstream arenaSceneFile(arenaScenePath);
    REQUIRE(arenaSceneFile.good());
    std::ostringstream arenaSceneText;
    arenaSceneText << arenaSceneFile.rdbuf();

    OpenYAMM::Game::IndoorSceneYmlLoader sceneLoader = {};
    std::string sceneError;
    const std::optional<OpenYAMM::Game::IndoorSceneData> arenaScene =
        sceneLoader.loadFromText(arenaSceneText.str(), sceneError);
    REQUIRE_MESSAGE(arenaScene.has_value(), sceneError.c_str());
    OpenYAMM::Game::IndoorSceneData mergedArenaScene = *arenaScene;

    const std::filesystem::path arenaOverlayPath =
        std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/worlds/mm7/maps/7d05_1.scene.yml";
    std::ifstream arenaOverlayFile(arenaOverlayPath);
    REQUIRE(arenaOverlayFile.good());
    std::ostringstream arenaOverlayText;
    arenaOverlayText << arenaOverlayFile.rdbuf();
    REQUIRE_MESSAGE(
        sceneLoader.applyOverlayFromText(mergedArenaScene, arenaOverlayText.str(), sceneError),
        sceneError.c_str());
    CHECK_FALSE(mergedArenaScene.runtimeRestrictions.allowSaveGame);
    CHECK_FALSE(mergedArenaScene.runtimeRestrictions.allowLloydsBeacon);
    CHECK(mergedArenaScene.runtimeRestrictions.isArena);

    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    const OpenYAMM::Game::NpcEntry *pArenaMaster = gameData.npcDialogTable.getNpc(639);
    REQUIRE(pArenaMaster != nullptr);
    REQUIRE_FALSE(pArenaMaster->topicIds.empty());
    CHECK_EQ(pArenaMaster->topicIds[0], 704u);
    CHECK(std::find(pArenaMaster->topicIds.begin(), pArenaMaster->topicIds.end(), 1149u)
          == pArenaMaster->topicIds.end());
}

TEST_CASE("mm8 arena map fixups expose runtime restrictions")
{
    const std::filesystem::path arenaScenePath =
        std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/worlds/mm8/maps/d42.scene.yml";
    std::ifstream arenaSceneFile(arenaScenePath);
    REQUIRE(arenaSceneFile.good());
    std::ostringstream arenaSceneText;
    arenaSceneText << arenaSceneFile.rdbuf();

    OpenYAMM::Game::IndoorSceneYmlLoader sceneLoader = {};
    std::string sceneError;
    const std::optional<OpenYAMM::Game::IndoorSceneData> arenaScene =
        sceneLoader.loadFromText(arenaSceneText.str(), sceneError);
    REQUIRE_MESSAGE(arenaScene.has_value(), sceneError.c_str());
    OpenYAMM::Game::IndoorSceneData mergedArenaScene = *arenaScene;

    const std::filesystem::path arenaOverlayPath =
        std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/worlds/mm8/maps/d42_1.scene.yml";
    std::ifstream arenaOverlayFile(arenaOverlayPath);
    REQUIRE(arenaOverlayFile.good());
    std::ostringstream arenaOverlayText;
    arenaOverlayText << arenaOverlayFile.rdbuf();
    REQUIRE_MESSAGE(
        sceneLoader.applyOverlayFromText(mergedArenaScene, arenaOverlayText.str(), sceneError),
        sceneError.c_str());
    CHECK_FALSE(mergedArenaScene.runtimeRestrictions.allowSaveGame);
    CHECK_FALSE(mergedArenaScene.runtimeRestrictions.allowLloydsBeacon);
    CHECK(mergedArenaScene.runtimeRestrictions.isArena);
}

TEST_CASE("mm6 Hive forbids Lloyds Beacon but allows saving")
{
    const std::filesystem::path hiveScenePath =
        std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/worlds/mm6/maps/hive.scene.yml";
    std::ifstream hiveSceneFile(hiveScenePath);
    REQUIRE(hiveSceneFile.good());
    std::ostringstream hiveSceneText;
    hiveSceneText << hiveSceneFile.rdbuf();

    OpenYAMM::Game::IndoorSceneYmlLoader sceneLoader = {};
    std::string sceneError;
    const std::optional<OpenYAMM::Game::IndoorSceneData> hiveScene =
        sceneLoader.loadFromText(hiveSceneText.str(), sceneError);
    REQUIRE_MESSAGE(hiveScene.has_value(), sceneError.c_str());
    OpenYAMM::Game::IndoorSceneData mergedHiveScene = *hiveScene;

    const std::filesystem::path hiveOverlayPath =
        std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/worlds/mm6/maps/hive_1.scene.yml";
    std::ifstream hiveOverlayFile(hiveOverlayPath);
    REQUIRE(hiveOverlayFile.good());
    std::ostringstream hiveOverlayText;
    hiveOverlayText << hiveOverlayFile.rdbuf();
    REQUIRE_MESSAGE(
        sceneLoader.applyOverlayFromText(mergedHiveScene, hiveOverlayText.str(), sceneError),
        sceneError.c_str());

    CHECK(mergedHiveScene.runtimeRestrictions.allowSaveGame);
    CHECK_FALSE(mergedHiveScene.runtimeRestrictions.allowLloydsBeacon);
    CHECK_FALSE(mergedHiveScene.runtimeRestrictions.isArena);
}

TEST_CASE("mm6 Temple of the Fist switch face uses scene-specific switch texture")
{
    const std::vector<uint8_t> mapBytes = loadSourceFileBytes("assets_dev/worlds/mm6/maps/6t2.blv");
    const OpenYAMM::Game::IndoorMapDataLoader mapLoader = {};
    std::optional<OpenYAMM::Game::IndoorMapData> mapData = mapLoader.loadFromBytes(mapBytes);
    REQUIRE(mapData.has_value());
    REQUIRE(mapData->faces.size() > 216);
    CHECK_FALSE(OpenYAMM::Game::hasFaceAttribute(
        mapData->faces[216].attributes,
        OpenYAMM::Game::FaceAttribute::TextureMoveByDoor));
    CHECK_EQ(mapData->faces[216].textureDeltaU, -560);
    CHECK_EQ(mapData->faces[216].textureDeltaV, 160);

    OpenYAMM::Game::IndoorSceneYmlLoader sceneLoader = {};
    std::string sceneError;
    const std::optional<OpenYAMM::Game::IndoorSceneData> scene =
        sceneLoader.loadFromText(loadSourceFileText("assets_dev/worlds/mm6/maps/6t2.scene.yml"), sceneError);
    REQUIRE_MESSAGE(scene.has_value(), sceneError.c_str());
    OpenYAMM::Game::IndoorSceneData mergedScene = *scene;
    // The base scene marks a secret face (tools/secret_faces) but leaves the switch face to the overlay.
    for (const OpenYAMM::Game::IndoorSceneFaceAttributeOverride &override :
        mergedScene.initialState.faceAttributeOverrides)
    {
        REQUIRE_NE(override.faceIndex, 216);
    }

    REQUIRE_MESSAGE(
        sceneLoader.applyOverlayFromText(
            mergedScene,
            loadSourceFileText("assets_dev/worlds/mm6/maps/6t2_1.scene.yml"),
            sceneError),
        sceneError.c_str());

    OpenYAMM::Game::MapDeltaData mapDeltaData = {};
    REQUIRE_MESSAGE(
        OpenYAMM::Game::buildIndoorMapStateFromScene(mergedScene, *mapData, mapDeltaData, sceneError),
        sceneError.c_str());

    const OpenYAMM::Game::IndoorFace &switchFace = mapData->faces[216];
    REQUIRE_EQ(switchFace.textureUs.size(), 4);
    REQUIRE_EQ(switchFace.textureVs.size(), 4);
    CHECK(OpenYAMM::Game::hasFaceAttribute(
        switchFace.attributes,
        OpenYAMM::Game::FaceAttribute::TextureMoveByDoor));
    CHECK_EQ(switchFace.textureName, "t1swbd");
    CHECK_EQ(switchFace.textureDeltaU, -560);
    CHECK_EQ(switchFace.textureDeltaV, 160);
    CHECK_EQ(switchFace.textureUs[0] + switchFace.textureDeltaU, 32);
    CHECK_EQ(switchFace.textureUs[1] + switchFace.textureDeltaU, 0);
    CHECK_EQ(switchFace.textureUs[2] + switchFace.textureDeltaU, 0);
    CHECK_EQ(switchFace.textureUs[3] + switchFace.textureDeltaU, 32);
    CHECK_EQ(switchFace.textureVs[0] + switchFace.textureDeltaV, 0);
    CHECK_EQ(switchFace.textureVs[1] + switchFace.textureDeltaV, 0);
    CHECK_EQ(switchFace.textureVs[2] + switchFace.textureDeltaV, 32);
    CHECK_EQ(switchFace.textureVs[3] + switchFace.textureDeltaV, 32);
}

TEST_CASE("mm7 Temple of the Moon scene keeps MMerge initial door states")
{
    const std::filesystem::path scenePath =
        std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/worlds/mm7/maps/7d06.scene.yml";
    std::ifstream sceneFile(scenePath);
    REQUIRE(sceneFile.good());
    std::ostringstream sceneText;
    sceneText << sceneFile.rdbuf();

    OpenYAMM::Game::IndoorSceneYmlLoader sceneLoader = {};
    std::string sceneError;
    const std::optional<OpenYAMM::Game::IndoorSceneData> scene =
        sceneLoader.loadFromText(sceneText.str(), sceneError);
    REQUIRE_MESSAGE(scene.has_value(), sceneError.c_str());

    const auto checkDoorState =
        [&](uint32_t doorId, uint16_t expectedState)
        {
            const auto doorIt = std::find_if(
                scene->initialState.doors.begin(),
                scene->initialState.doors.end(),
                [doorId](const OpenYAMM::Game::IndoorSceneDoor &door)
                {
                    return door.door.doorId == doorId;
                });
            REQUIRE(doorIt != scene->initialState.doors.end());
            CHECK_EQ(doorIt->door.state, expectedState);
        };

    for (uint32_t doorId : {5u, 6u, 7u, 8u})
    {
        checkDoorState(doorId, 2u);
    }

    for (uint32_t doorId : {9u, 10u})
    {
        checkDoorState(doorId, 0u);
    }
}

TEST_CASE("a world's own liquids file applies to that world alone, before the engine's entries")
{
    const std::string engineYaml = R"(liquids:
  - {id: lava, kind: lava, color: [255, 80, 0], applies_to: [face], match: {texture_names: [lavatyl]}}
  - {id: water, kind: water, color: [20, 60, 150], applies_to: [terrain], match: {texture_names: [wtrtyl]}}
)";
    OpenYAMM::Game::LiquidTable table;
    std::string error;
    REQUIRE_MESSAGE(table.loadFromYaml(engineYaml, error), error);
    // Entries without `worlds` take the file's world; one may also name it.
    REQUIRE_MESSAGE(table.appendWorldLiquids(R"(liquids:
  - {id: dark_lava, kind: lava, color: [196, 48, 9], applies_to: [face], match: {texture_names: [lavatyl]}}
  - {id: ichor, kind: lava, color: [90, 200, 40], applies_to: [face], worlds: [TestPlanet],
     match: {texture_names: [tp_ichor]}}
)", "TestPlanet", error), error);

    const OpenYAMM::Game::LiquidTable planet = table.forWorld("testplanet");
    REQUIRE(planet.findMatch("lavatyl", 0, false) != nullptr);
    CHECK(planet.findMatch("lavatyl", 0, false)->id == "dark_lava");
    REQUIRE(planet.findMatch("tp_ichor", 0, false) != nullptr);
    CHECK(planet.findMatch("tp_ichor", 0, false)->id == "ichor");
    CHECK(planet.findMatch("wtrtyl", 0, true)->id == "water");

    // Every other world sees the engine file alone.
    for (const char *pWorld : {"mm6", "mm7", "xeen", ""})
    {
        const OpenYAMM::Game::LiquidTable other = table.forWorld(pWorld);
        REQUIRE(other.findMatch("lavatyl", 0, false) != nullptr);
        CHECK(other.findMatch("lavatyl", 0, false)->id == "lava");
        CHECK(other.findMatch("tp_ichor", 0, false) == nullptr);
    }

    // A world file may not give another world (or every world) a liquid.
    OpenYAMM::Game::LiquidTable refused;
    REQUIRE(refused.loadFromYaml(engineYaml, error));
    CHECK_FALSE(refused.appendWorldLiquids(
        "liquids:\n  - {id: x, kind: tar, color: [1, 2, 3], applies_to: [face], worlds: [mm7], "
        "match: {texture_names: [x]}}\n", "testplanet", error));
    CHECK(error.find("may apply only to world testplanet") != std::string::npos);
    CHECK_FALSE(refused.appendWorldLiquids("liquids: 3\n", "testplanet", error));
}

TEST_CASE("liquids scoped to a world override the shared ones there alone and shallow ones are waded")
{
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    REQUIRE(initializeTestAssetFileSystem(assetFileSystem));
    const std::optional<std::string> liquidYaml = assetFileSystem.readTextFile("engine/liquids/liquids.yml");
    REQUIRE(liquidYaml.has_value());

    OpenYAMM::Game::LiquidTable shipped;
    std::string error;
    REQUIRE_MESSAGE(shipped.loadFromYaml(*liquidYaml, error), error);
    // Only MM9's rebuilt maps wade their liquids (entries scoped to worlds: [mm9]); the shared ones stay deep.
    CHECK(shipped.hasShallowLiquids());

    // A world's own entry, appended after the shared ones, still wins in that world.
    const std::string scopedYaml = *liquidYaml + R"(
  - id: test_brine
    kind: water
    color: [150, 60, 20]
    worlds: [testworld]
    depth: shallow
    applies_to: [terrain, face]
    match:
      texture_names: [wtrtyl]
      texture_prefixes: [wtrdr]
    terrain_transition_overlay: true
)";
    OpenYAMM::Game::LiquidTable scoped;
    REQUIRE_MESSAGE(scoped.loadFromYaml(scopedYaml, error), error);

    for (const char *pWorld : {"mm6", "mm7", "mm8", "mm9", ""})
    {
        const OpenYAMM::Game::LiquidTable table = scoped.forWorld(pWorld);
        CHECK(table.hasShallowLiquids() == (std::string(pWorld) == "mm9"));

        for (const char *pTexture : {"wtrtyl", "wtrdrne", "hdwtr000", "6wtrtyl", "7wtrtyl", "lavtyl", "tartyl"})
        {
            const OpenYAMM::Game::LiquidDefinition *pBefore = shipped.findMatch(pTexture, 0, true);
            const OpenYAMM::Game::LiquidDefinition *pAfter = table.findMatch(pTexture, 0, true);
            REQUIRE((pBefore == nullptr) == (pAfter == nullptr));

            if (pBefore != nullptr)
            {
                CHECK(pBefore->id == pAfter->id);
                CHECK(pBefore->colorAbgr == pAfter->colorAbgr);
                CHECK_FALSE(pAfter->shallow);
            }
        }
    }

    const OpenYAMM::Game::LiquidTable testWorld = scoped.forWorld("TestWorld");
    CHECK(testWorld.hasShallowLiquids());
    const OpenYAMM::Game::LiquidDefinition *pBrine = testWorld.findMatch("wtrtyl", 0, true);
    REQUIRE(pBrine != nullptr);
    CHECK(pBrine->id == "test_brine");
    CHECK(pBrine->shallow);
    CHECK(testWorld.findMatch("wtrdrNE", 0, true) == pBrine);
    // Other liquids are still the shared ones.
    REQUIRE(testWorld.findMatch("lavtyl", 0, true) != nullptr);
    CHECK(testWorld.findMatch("lavtyl", 0, true)->id == "lava");

    OpenYAMM::Game::LiquidTable bad;
    CHECK_FALSE(bad.loadFromYaml("liquids:\n  - {id: x, kind: water, color: [1, 2, 3], applies_to: [terrain], "
        "depth: puddle, match: {texture_names: [x]}}\n", error));
    // A shallow liquid may slow the party wading through it; a deep one may not.
    OpenYAMM::Game::LiquidTable wading;
    REQUIRE_MESSAGE(wading.loadFromYaml("liquids:\n  - {id: x, kind: water, color: [1, 2, 3], applies_to: [face], "
        "depth: shallow, wade_speed: 0.6, match: {texture_names: [x]}}\n", error), error);
    CHECK(wading.findMatch("x", 0, false)->wadeSpeed == doctest::Approx(0.6f));
    CHECK(pBrine->wadeSpeed == 1.0f);
    CHECK_FALSE(bad.loadFromYaml("liquids:\n  - {id: x, kind: water, color: [1, 2, 3], applies_to: [face], "
        "wade_speed: 0.6, match: {texture_names: [x]}}\n", error));
}

TEST_CASE("lava pattern scale, crust and tint are opt-in per liquid and leave the shipped liquids unchanged")
{
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    REQUIRE(initializeTestAssetFileSystem(assetFileSystem));
    const std::optional<std::string> liquidYaml = assetFileSystem.readTextFile("engine/liquids/liquids.yml");
    REQUIRE(liquidYaml.has_value());
    OpenYAMM::Game::LiquidTable shipped;
    std::string error;
    REQUIRE_MESSAGE(shipped.loadFromYaml(*liquidYaml, error), error);
    // No shipped liquid sets them: every world's lava keeps the shader's own pattern (0 is "unset").
    for (const char *pTexture : {"lavtyl", "lavatyl", "6wtrtyl", "tartyl"})
    {
        const OpenYAMM::Game::LiquidDefinition *pLiquid = shipped.findMatch(pTexture, 0, false);
        REQUIRE(pLiquid != nullptr);
        CHECK(pLiquid->lavaPatternScale == 0.0f);
        CHECK(pLiquid->lavaCrust == 0.0f);
        CHECK_FALSE(pLiquid->lavaTinted);
    }

    OpenYAMM::Game::LiquidTable pools;
    REQUIRE_MESSAGE(pools.loadFromYaml("liquids:\n  - {id: pool, kind: lava, color: [196, 48, 9], applies_to: [face], "
        "scale: 0.45, crust: 0.4, worlds: [w], match: {texture_names: [pool]}}\n", error), error);
    const OpenYAMM::Game::LiquidDefinition *pPool = pools.forWorld("w").findMatch("pool", 0, false);
    REQUIRE(pPool != nullptr);
    CHECK(pPool->lavaPatternScale == doctest::Approx(0.45f));
    CHECK(pPool->lavaCrust == doctest::Approx(0.4f));
    CHECK_FALSE(pPool->lavaTinted);

    // `tint` draws a lava's troughs and veins in its own colour (Hesper's green bile); unset keeps the stock palette.
    OpenYAMM::Game::LiquidTable bile;
    REQUIRE_MESSAGE(bile.loadFromYaml("liquids:\n  - {id: bile, kind: lava, color: [125, 145, 24], "
        "applies_to: [face], tint: true, worlds: [w], match: {texture_names: [bile]}}\n", error), error);
    REQUIRE(bile.forWorld("w").findMatch("bile", 0, false) != nullptr);
    CHECK(bile.forWorld("w").findMatch("bile", 0, false)->lavaTinted);
    // Its faces' shader value (4) still reads back as lava, not as the mirror (3).
    CHECK(OpenYAMM::Game::liquidFromShaderValue(4.0f) == OpenYAMM::Game::LiquidKind::Lava);
    CHECK(OpenYAMM::Game::liquidFromShaderValue(3.0f) == OpenYAMM::Game::LiquidKind::Mirror);
    CHECK(OpenYAMM::Game::liquidFromShaderValue(OpenYAMM::Game::liquidShaderValue(OpenYAMM::Game::LiquidKind::Lava))
        == OpenYAMM::Game::LiquidKind::Lava);

    // Only lava faces take them, within range.
    OpenYAMM::Game::LiquidTable bad;
    for (const char *pEntry : {"{id: x, kind: water, color: [1, 2, 3], applies_to: [face], scale: 0.5, ",
             "{id: x, kind: lava, color: [1, 2, 3], applies_to: [terrain], crust: 0.5, ",
             "{id: x, kind: lava, color: [1, 2, 3], applies_to: [face], scale: 0, ",
             "{id: x, kind: lava, color: [1, 2, 3], applies_to: [face], crust: 1.5, ",
             "{id: x, kind: lava, color: [1, 2, 3], applies_to: [face], scale: big, ",
             "{id: x, kind: water, color: [1, 2, 3], applies_to: [face], tint: true, ",
             "{id: x, kind: lava, color: [1, 2, 3], applies_to: [terrain], tint: true, ",
             "{id: x, kind: lava, color: [1, 2, 3], applies_to: [face], tint: maybe, "})
    {
        CHECK_FALSE(bad.loadFromYaml(std::string("liquids:\n  - ") + pEntry + "match: {texture_names: [x]}}\n",
            error));
    }
}

TEST_CASE("Xeen's mirror liquid is a reflecting face of that world alone")
{
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    REQUIRE(initializeTestAssetFileSystem(assetFileSystem));
    const std::optional<std::string> liquidYaml = assetFileSystem.readTextFile("engine/liquids/liquids.yml");
    REQUIRE(liquidYaml.has_value());
    OpenYAMM::Game::LiquidTable shipped;
    std::string error;
    REQUIRE_MESSAGE(shipped.loadFromYaml(*liquidYaml, error), error);

    const OpenYAMM::Game::LiquidDefinition *pMirror = shipped.forWorld("xeen").findMatch("xmirror", 0, false);
    REQUIRE(pMirror != nullptr);
    CHECK(pMirror->kind == OpenYAMM::Game::LiquidKind::Mirror);
    CHECK(pMirror->reflects);
    CHECK_FALSE(pMirror->shallow);
    // The textured silvered glass of the dead mirrors stays a picture; other worlds have no mirror surfaces.
    CHECK(shipped.forWorld("xeen").findMatch("xkmirror", 0, false) == nullptr);
    for (const char *pWorld : {"mm6", "mm7", "mm8", "mm9"})
    {
        CHECK(shipped.forWorld(pWorld).findMatch("xmirror", 0, false) == nullptr);
    }

    // A mirror is an opaque, reflecting liquid of faces only.
    OpenYAMM::Game::LiquidTable bad;
    for (const char *pExtra : {"applies_to: [terrain]", "applies_to: [face], opacity: 0.5",
             "applies_to: [face], depth: shallow", "applies_to: [face], reflections: false"})
    {
        CHECK_FALSE(bad.loadFromYaml(std::string("liquids:\n  - {id: m, kind: mirror, color: [1, 2, 3], ") + pExtra
            + ", match: {texture_names: [m]}}\n", error));
    }
}

TEST_CASE("liquid opacity defaults to opaque and makes see-through faces")
{
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    REQUIRE(initializeTestAssetFileSystem(assetFileSystem));
    const std::optional<std::string> liquidYaml = assetFileSystem.readTextFile("engine/liquids/liquids.yml");
    REQUIRE(liquidYaml.has_value());

    // Without the key every liquid is opaque, and its faces keep their tint with a full alpha.
    OpenYAMM::Game::LiquidTable shipped;
    std::string error;
    REQUIRE_MESSAGE(shipped.loadFromYaml(*liquidYaml, error), error);
    for (const char *pTexture : {"6wtrtyl", "7wtrtyl", "wtrtyl", "7slimywtr", "swprrf2", "lavtyl", "tartyl"})
    {
        const OpenYAMM::Game::LiquidDefinition *pLiquid = shipped.findMatch(pTexture, 0, false);
        REQUIRE(pLiquid != nullptr);
        CHECK(pLiquid->opacity == 1.0f);
        CHECK(OpenYAMM::Game::liquidFaceColorAbgr(*pLiquid) == pLiquid->colorAbgr);
        CHECK((pLiquid->colorAbgr >> 24) == 0xffu);
    }

    OpenYAMM::Game::LiquidTable pools;
    REQUIRE_MESSAGE(pools.loadFromYaml("liquids:\n  - {id: pool, kind: water, color: [10, 20, 30], "
        "applies_to: [face], opacity: 0.4, match: {texture_names: [pool]}}\n"
        "  - {id: full, kind: tar, color: [0, 0, 0], applies_to: [face], opacity: 1, match: {texture_names: [full]}}\n",
        error), error);
    const OpenYAMM::Game::LiquidDefinition *pPool = pools.findMatch("pool", 0, false);
    REQUIRE(pPool != nullptr);
    CHECK(pPool->opacity == doctest::Approx(0.4f));
    CHECK(pPool->colorAbgr == 0xff1e140au);
    CHECK(OpenYAMM::Game::liquidFaceColorAbgr(*pPool) == 0x661e140au);
    const OpenYAMM::Game::LiquidDefinition *pFull = pools.findMatch("full", 0, false);
    REQUIRE(pFull != nullptr);
    CHECK(OpenYAMM::Game::liquidFaceColorAbgr(*pFull) == 0xff000000u);

    // Opacity lies in (0, 1], is a number, and only water and tar faces may be see-through.
    OpenYAMM::Game::LiquidTable bad;
    for (const char *pEntry : {"{id: x, kind: water, color: [1, 2, 3], applies_to: [face], opacity: 0, "
            "match: {texture_names: [x]}}",
            "{id: x, kind: water, color: [1, 2, 3], applies_to: [face], opacity: 1.5, match: {texture_names: [x]}}",
            "{id: x, kind: water, color: [1, 2, 3], applies_to: [face], opacity: clear, match: {texture_names: [x]}}",
            "{id: x, kind: lava, color: [1, 2, 3], applies_to: [face], opacity: 0.5, match: {texture_names: [x]}}",
            "{id: x, kind: water, color: [1, 2, 3], applies_to: [terrain, face], opacity: 0.5, "
            "match: {texture_names: [x]}}"})
    {
        CHECK_FALSE(bad.loadFromYaml(std::string("liquids:\n  - ") + pEntry + "\n", error));
    }
}

TEST_CASE("outdoor terrain descriptors use mm6 and mm7 merged tile tables")
{
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    REQUIRE(initializeTestAssetFileSystem(assetFileSystem));

    const std::optional<std::string> liquidYaml = assetFileSystem.readTextFile("engine/liquids/liquids.yml");
    REQUIRE(liquidYaml.has_value());

    OpenYAMM::Game::LiquidTable liquidTable;
    std::string liquidError;
    REQUIRE_MESSAGE(liquidTable.loadFromYaml(*liquidYaml, liquidError), liquidError);
    // Each world's water keeps its own tint; terrain shore tiles and legacy frame faces resolve to the same water.
    std::array<uint32_t, 3> waterColors = {};
    size_t waterIndex = 0;
    for (const char *pTile : {"6wtrtyl", "7wtrtyl", "wtrtyl"})
    {
        const OpenYAMM::Game::LiquidDefinition *pWater = liquidTable.findMatch(pTile, 0, true);
        REQUIRE(pWater != nullptr);
        CHECK(pWater->kind == OpenYAMM::Game::LiquidKind::Water);
        CHECK(pWater->terrainTransitionOverlay);
        waterColors[waterIndex++] = pWater->colorAbgr;
    }
    CHECK(waterColors[0] != waterColors[1]);
    CHECK(waterColors[1] != waterColors[2]);
    CHECK(liquidTable.findMatch("6wtrdrNE", 0, true) == liquidTable.findMatch("6wtrtyl", 0, true));
    CHECK(liquidTable.findMatch("7hwtrdrne", 0, true) == liquidTable.findMatch("7wtrtyl", 0, true));
    CHECK(liquidTable.findMatch("6hdwtr000", 0, false) == liquidTable.findMatch("6wtrtyl", 0, false));
    CHECK(liquidTable.findMatch("7hdwtr013", 0, false) == liquidTable.findMatch("7wtrtyl", 0, false));
    CHECK(liquidTable.findMatch("hdwtr000", 0, false) == liquidTable.findMatch("wtrtyl", 0, false));

    for (const char *pTexture : {"lavtyl", "lavatyl"})
    {
        const OpenYAMM::Game::LiquidDefinition *pLava = liquidTable.findMatch(pTexture, 0, false);
        REQUIRE(pLava != nullptr);
        CHECK(pLava->kind == OpenYAMM::Game::LiquidKind::Lava);
    }
    for (const char *pTexture : {"tartyl", "oiltyl"})
    {
        const OpenYAMM::Game::LiquidDefinition *pTar = liquidTable.findMatch(pTexture, 0, true);
        REQUIRE(pTar != nullptr);
        CHECK(pTar->kind == OpenYAMM::Game::LiquidKind::Tar);
    }
    CHECK(liquidTable.findMatch("6grastyl", 0, true) == nullptr);

    OpenYAMM::Game::OutdoorMapData newSorpigal = {};
    newSorpigal.fileName = "oute3.odm";
    newSorpigal.masterTile = 2;
    newSorpigal.tileSetLookupIndices = {90, 126, 198, 774};

    const std::optional<std::vector<OpenYAMM::Game::TerrainTileDescriptor>> newSorpigalDescriptors =
        OpenYAMM::Game::loadTerrainTileDescriptors(assetFileSystem, newSorpigal);
    REQUIRE(newSorpigalDescriptors.has_value());
    CHECK((*newSorpigalDescriptors)[1].textureName == "6dirttyl");
    CHECK((*newSorpigalDescriptors)[90].textureName == "6grastyl");
    CHECK((*newSorpigalDescriptors)[126].textureName == "6wtrtyl");
    CHECK(((*newSorpigalDescriptors)[126].flags & OpenYAMM::Game::TerrainTileFlagWater) != 0);

    OpenYAMM::Game::OutdoorMapData emeraldIsland = {};
    emeraldIsland.fileName = "7out01.odm";
    emeraldIsland.masterTile = 1;
    emeraldIsland.tileSetLookupIndices = {90, 126, 270, 414};

    const std::optional<std::vector<OpenYAMM::Game::TerrainTileDescriptor>> emeraldIslandDescriptors =
        OpenYAMM::Game::loadTerrainTileDescriptors(assetFileSystem, emeraldIsland);
    REQUIRE(emeraldIslandDescriptors.has_value());
    CHECK((*emeraldIslandDescriptors)[1].textureName == "7dirttyl");
    CHECK((*emeraldIslandDescriptors)[90].textureName == "7grastyl");
    CHECK((*emeraldIslandDescriptors)[126].textureName == "7wtrtyl");
    CHECK(((*emeraldIslandDescriptors)[126].flags & OpenYAMM::Game::TerrainTileFlagWater) != 0);

    OpenYAMM::Game::OutdoorMapData nighon = {};
    nighon.worldId = "mm7";
    nighon.fileName = "out10.odm";
    nighon.masterTile = 1;
    nighon.tileSetLookupIndices = {342, 126, 234, 414};

    const std::optional<std::vector<OpenYAMM::Game::TerrainTileDescriptor>> nighonDescriptors =
        OpenYAMM::Game::loadTerrainTileDescriptors(assetFileSystem, nighon);
    REQUIRE(nighonDescriptors.has_value());
    CHECK((*nighonDescriptors)[1].textureName == "7dirttyl");
    CHECK((*nighonDescriptors)[90].textureName == "7snow");
    CHECK((*nighonDescriptors)[126].textureName == "7wtrtyl");
}

TEST_CASE("a camp takes the food of the ground under it (OY-619)")
{
    // The original's costs by tileset (MM8 0x488ccc).
    const std::array<int, 9> expectedFood = {1, 3, 5, 4, 2, 2, 4, 3, 2};

    for (uint16_t tileset = 0; tileset < expectedFood.size(); ++tileset)
    {
        CAPTURE(tileset);
        CHECK_EQ(OpenYAMM::Game::terrainTilesetCampFood(tileset), expectedFood[tileset]);
    }

    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    REQUIRE(initializeTestAssetFileSystem(assetFileSystem));
    OpenYAMM::Game::OutdoorMapData mapData = {};
    mapData.fileName = "out04.odm";
    mapData.masterTile = 1;
    mapData.tileSetLookupIndices = {594, 558, 450, 522};
    mapData.tileMap.assign(mapData.terrainSampleCount(), 90);
    CHECK_FALSE(OpenYAMM::Game::sampleOutdoorTerrainTileset(mapData, 256.0f, -256.0f).has_value());
    REQUIRE(OpenYAMM::Game::applyTerrainTileDescriptorAttributes(assetFileSystem, mapData));
    const std::optional<std::vector<OpenYAMM::Game::TerrainTileDescriptor>> descriptors =
        OpenYAMM::Game::loadTerrainTileDescriptors(assetFileSystem, mapData);
    REQUIRE(descriptors.has_value());
    const std::optional<uint8_t> tileset = OpenYAMM::Game::sampleOutdoorTerrainTileset(mapData, 256.0f, -256.0f);
    REQUIRE(tileset.has_value());
    CHECK_EQ(uint16_t(*tileset), (*descriptors)[90].tileset);
}

TEST_CASE("outdoor terrain descriptor flags are applied to movement attributes")
{
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    REQUIRE(initializeTestAssetFileSystem(assetFileSystem));

    OpenYAMM::Game::OutdoorMapData mapData = {};
    mapData.fileName = "out04.odm";
    mapData.masterTile = 1;
    mapData.tileSetLookupIndices = {594, 558, 450, 522};
    mapData.tileMap.assign(
        static_cast<size_t>(OpenYAMM::Game::OutdoorMapData::TerrainWidth)
            * static_cast<size_t>(OpenYAMM::Game::OutdoorMapData::TerrainHeight),
        90);
    mapData.attributeMap.assign(mapData.tileMap.size(), 0);

    const size_t lavaCellIndex =
        static_cast<size_t>(63 * OpenYAMM::Game::OutdoorMapData::TerrainWidth + 63);
    mapData.tileMap[lavaCellIndex] = 126;

    REQUIRE(OpenYAMM::Game::applyTerrainTileDescriptorAttributes(assetFileSystem, mapData));
    CHECK((mapData.attributeMap[lavaCellIndex] & 0x02) != 0);
    CHECK((mapData.attributeMap[lavaCellIndex] & 0x01) != 0);
}

TEST_CASE("world item pickup decision prefers inventory before held item")
{
    const OpenYAMM::Game::GameplayWorldItemPickupDecision decision =
        OpenYAMM::Game::GameplayWorldItemInteraction::decidePickupDestination(
            OpenYAMM::Game::GameplayWorldItemPickupDecisionInput{
                .isGold = false,
                .goldAmount = 0,
                .canStoreInInventory = true,
                .heldItemActive = false,
            });

    CHECK(decision.destination == OpenYAMM::Game::GameplayWorldItemPickupDestination::Inventory);
    CHECK(decision.goldAmount == 0);
}

TEST_CASE("world item pickup decision falls back to held item only when hand is empty")
{
    const OpenYAMM::Game::GameplayWorldItemPickupDecision emptyHandDecision =
        OpenYAMM::Game::GameplayWorldItemInteraction::decidePickupDestination(
            OpenYAMM::Game::GameplayWorldItemPickupDecisionInput{
                .isGold = false,
                .goldAmount = 0,
                .canStoreInInventory = false,
                .heldItemActive = false,
            });
    const OpenYAMM::Game::GameplayWorldItemPickupDecision occupiedHandDecision =
        OpenYAMM::Game::GameplayWorldItemInteraction::decidePickupDestination(
            OpenYAMM::Game::GameplayWorldItemPickupDecisionInput{
                .isGold = false,
                .goldAmount = 0,
                .canStoreInInventory = false,
                .heldItemActive = true,
            });

    CHECK(emptyHandDecision.destination == OpenYAMM::Game::GameplayWorldItemPickupDestination::HeldItem);
    CHECK(occupiedHandDecision.destination == OpenYAMM::Game::GameplayWorldItemPickupDestination::None);
}

TEST_CASE("world item pickup decision always accepts gold")
{
    const OpenYAMM::Game::GameplayWorldItemPickupDecision decision =
        OpenYAMM::Game::GameplayWorldItemInteraction::decidePickupDestination(
            OpenYAMM::Game::GameplayWorldItemPickupDecisionInput{
                .isGold = true,
                .goldAmount = 0,
                .canStoreInInventory = false,
                .heldItemActive = true,
            });

    CHECK(decision.destination == OpenYAMM::Game::GameplayWorldItemPickupDestination::Gold);
    CHECK(decision.goldAmount == 1);
}

TEST_CASE("corpse auto loot skips filtered items and leaves them for manual pickup")
{
    using namespace OpenYAMM::Game;
    Party party;
    party.seed(createRegressionPartySeed());
    CorpseLootTestWorldRuntime world;
    world.corpseView.items.push_back(makeTestCorpseItem(2000, 1, 1));
    world.corpseView.items.back().item.rulesetFields.lootFiltered = 1;
    world.corpseView.items.push_back(makeTestCorpseItem(2001, 1, 1));
    CHECK(autoLootActiveCorpseView(world, party, nullptr, nullptr).lootedAny);
    REQUIRE(world.corpseView.items.size() == 1);
    CHECK(world.corpseView.items.front().item.objectDescriptionId == 2000);
    world.activeCorpse = true;
    CHECK_FALSE(autoLootActiveCorpseView(world, party, nullptr, nullptr).lootedAny);
    CHECK(world.activeCorpse);
}

TEST_CASE("corpse auto loot tries members from active member before using cursor")
{
    OpenYAMM::Game::Party party = {};
    party.seed(createRegressionPartySeed());
    REQUIRE(party.setActiveMemberIndex(1));
    fillMemberInventory(party, 1, 1000);

    CorpseLootTestWorldRuntime worldRuntime = {};
    worldRuntime.corpseView.items.push_back(makeTestCorpseItem(2000, 2, 2));
    OpenYAMM::Game::GameplayUiController::HeldInventoryItemState heldItem = {};

    const OpenYAMM::Game::GameplayCorpseAutoLootResult result =
        OpenYAMM::Game::autoLootActiveCorpseView(worldRuntime, party, nullptr, &heldItem);

    REQUIRE(result.lootedAny);
    CHECK_FALSE(heldItem.active);
    CHECK(worldRuntime.dropRequests.empty());

    const OpenYAMM::Game::Character *pActiveMember = party.member(1);
    const OpenYAMM::Game::Character *pNextMember = party.member(2);

    REQUIRE(pActiveMember != nullptr);
    REQUIRE(pNextMember != nullptr);
    CHECK(std::none_of(
        pActiveMember->inventory.begin(),
        pActiveMember->inventory.end(),
        [](const OpenYAMM::Game::InventoryItem &item)
        {
            return item.objectDescriptionId == 2000;
        }));
    CHECK(std::any_of(
        pNextMember->inventory.begin(),
        pNextMember->inventory.end(),
        [](const OpenYAMM::Game::InventoryItem &item)
        {
            return item.objectDescriptionId == 2000;
        }));
}

TEST_CASE("corpse auto loot drops occupied cursor item before holding unplaced corpse item")
{
    OpenYAMM::Game::Party party = {};
    party.seed(createRegressionPartySeed());

    for (size_t memberIndex = 0; memberIndex < party.members().size(); ++memberIndex)
    {
        fillMemberInventory(party, memberIndex, 3000 + static_cast<uint32_t>(memberIndex) * 200);
    }

    CorpseLootTestWorldRuntime worldRuntime = {};
    worldRuntime.corpseView.items.push_back(makeTestCorpseItem(5000, 2, 2));

    OpenYAMM::Game::GameplayUiController::HeldInventoryItemState heldItem = {};
    heldItem.active = true;
    heldItem.item = makeTestInventoryItem(4000, 1, 1);

    const OpenYAMM::Game::GameplayCorpseAutoLootResult result =
        OpenYAMM::Game::autoLootActiveCorpseView(worldRuntime, party, nullptr, &heldItem);

    REQUIRE(result.lootedAny);
    REQUIRE(heldItem.active);
    CHECK_EQ(heldItem.item.objectDescriptionId, 5000u);
    REQUIRE_EQ(worldRuntime.dropRequests.size(), 1u);
    CHECK_EQ(worldRuntime.dropRequests.front().item.objectDescriptionId, 4000u);
}

TEST_CASE("corpse auto loot silently closes empty corpse view")
{
    OpenYAMM::Game::Party party = {};
    party.seed(createRegressionPartySeed());

    CorpseLootTestWorldRuntime worldRuntime = {};
    REQUIRE(worldRuntime.activeCorpseView() != nullptr);

    const OpenYAMM::Game::GameplayCorpseAutoLootResult result =
        OpenYAMM::Game::autoLootActiveCorpseView(worldRuntime, party, nullptr, nullptr);

    CHECK_FALSE(result.lootedAny);
    CHECK_FALSE(result.blockedByInventory);
    CHECK(result.empty);
    CHECK(result.statusText.empty());
    CHECK(worldRuntime.activeCorpseView() == nullptr);
}

TEST_CASE("charged wand attack profile prefers wand over equipped bow")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Character member = makeRegressionPartyMember("Ariel", "Knight", "PC01-01", 1);
    member.equipment.mainHand = 152;
    member.equipmentRuntime.mainHand.currentCharges = 3;
    member.equipmentRuntime.mainHand.maxCharges = 3;
    member.equipment.bow = findFirstItemIdBySkillGroup(gameData.itemTable, "Bow");
    member.equipmentRuntime.bow = {};

    const OpenYAMM::Game::CharacterAttackProfile profile =
        OpenYAMM::Game::GameMechanics::buildCharacterAttackProfile(
            member,
            &gameData.itemTable,
            &gameData.spellTable);
    std::mt19937 rng(7);
    const OpenYAMM::Game::CharacterAttackResult attack =
        OpenYAMM::Game::GameMechanics::resolveCharacterAttackAgainstArmorClass(
            member,
            &gameData.itemTable,
            &gameData.spellTable,
            10,
            1024.0f,
            rng);

    CHECK(profile.hasWand);
    CHECK(profile.hasBow);
    CHECK_EQ(profile.wandSpellId, OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::FireBolt));
    CHECK_EQ(profile.rangedSkillLevel, 8u);
    CHECK_EQ(profile.rangedSkillMastery, static_cast<uint32_t>(OpenYAMM::Game::SkillMastery::Normal));
    CHECK(attack.mode == OpenYAMM::Game::CharacterAttackMode::Wand);
}

TEST_CASE("empty wand falls back to bow attack profile")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Character member = makeRegressionPartyMember("Ariel", "Knight", "PC01-01", 1);
    member.equipment.mainHand = 152;
    member.equipmentRuntime.mainHand.currentCharges = 0;
    member.equipmentRuntime.mainHand.maxCharges = 3;
    member.equipment.bow = findFirstItemIdBySkillGroup(gameData.itemTable, "Bow");
    member.equipmentRuntime.bow = {};

    const OpenYAMM::Game::CharacterAttackProfile profile =
        OpenYAMM::Game::GameMechanics::buildCharacterAttackProfile(
            member,
            &gameData.itemTable,
            &gameData.spellTable);
    std::mt19937 rng(7);
    const OpenYAMM::Game::CharacterAttackResult attack =
        OpenYAMM::Game::GameMechanics::resolveCharacterAttackAgainstArmorClass(
            member,
            &gameData.itemTable,
            &gameData.spellTable,
            10,
            1024.0f,
            rng);

    CHECK_FALSE(profile.hasWand);
    CHECK(profile.hasBow);
    CHECK(attack.mode == OpenYAMM::Game::CharacterAttackMode::Bow);
}

TEST_CASE("party attack target filtering treats dying actors as unavailable")
{
    OpenYAMM::Game::GameplayPartyAttackActorFacts dyingActor = {
        .actorIndex = 0,
        .monsterId = 1,
        .displayName = "Dying Target",
        .position = {.x = 0.0f, .y = 0.0f, .z = 0.0f},
        .radius = 32,
        .height = 96,
        .currentHp = 0,
        .maxHp = 20,
        .effectiveArmorClass = 10,
        .isDead = false,
        .isInvisible = false,
        .hostileToParty = true,
        .visibleForFallback = true,
    };
    OpenYAMM::Game::GameplayPartyAttackActorFacts aliveActor = {
        .actorIndex = 1,
        .monsterId = 1,
        .displayName = "Alive Target",
        .position = {.x = 0.0f, .y = 0.0f, .z = 0.0f},
        .radius = 32,
        .height = 96,
        .currentHp = 20,
        .maxHp = 20,
        .effectiveArmorClass = 10,
        .isDead = false,
        .isInvisible = false,
        .hostileToParty = true,
        .visibleForFallback = true,
    };

    CHECK_FALSE(OpenYAMM::Game::GameplayActionController::isPartyAttackActorTargetable(dyingActor));
    CHECK_FALSE(OpenYAMM::Game::GameplayActionController::isPartyAttackFallbackCandidate(dyingActor));
    CHECK(OpenYAMM::Game::GameplayActionController::isPartyAttackActorTargetable(aliveActor));
    CHECK(OpenYAMM::Game::GameplayActionController::isPartyAttackFallbackCandidate(aliveActor));

    aliveActor.lineOfSightToParty = false;
    CHECK_FALSE(OpenYAMM::Game::GameplayActionController::isPartyAttackFallbackCandidate(aliveActor));
}

TEST_CASE("party melee status text reports applied damage")
{
    OpenYAMM::Game::CharacterAttackResult attack = {};
    attack.mode = OpenYAMM::Game::CharacterAttackMode::Melee;
    attack.canAttack = true;
    attack.hit = true;
    attack.damage = 48;

    CHECK_EQ(
        OpenYAMM::Game::GameplayCombatController::formatPartyAttackStatusText(
            "Ariel",
            "Goblin",
            attack,
            false,
            12),
        "Ariel hits Goblin for 12 damage");

    CHECK_EQ(
        OpenYAMM::Game::GameplayCombatController::formatPartyAttackStatusText(
            "Ariel",
            "Goblin",
            attack,
            true,
            48),
        "Ariel inflicts 48 points killing Goblin");
}

TEST_CASE("party hit fully resisted by a monster reports no damage status")
{
    using OpenYAMM::Game::GameplayCombatController;

    CHECK(GameplayCombatController::partyHitLands(1, false));
    CHECK_FALSE(GameplayCombatController::partyHitLands(0, false));
    CHECK(GameplayCombatController::partyHitLands(0, true));

    OpenYAMM::Game::CharacterAttackResult attack = {};
    attack.mode = OpenYAMM::Game::CharacterAttackMode::Melee;
    attack.canAttack = true;
    attack.hit = true;
    attack.damage = 48;

    CHECK(GameplayCombatController::formatPartyAttackStatusText("Ariel", "Dragon", attack, false, 0).empty());

    attack.damage = 0;
    CHECK(GameplayCombatController::formatPartyAttackStatusText("Ariel", "Dragon", attack, false).empty());

    // A stunning blow still lands without damage, as in the original game.
    attack.stunTarget = true;
    CHECK_EQ(
        GameplayCombatController::formatPartyAttackStatusText("Ariel", "Dragon", attack, false, 0),
        "Ariel stuns Dragon");

    GameplayCombatController::CombatEvent event = {};
    event.type = GameplayCombatController::CombatEventType::PartyProjectileActorImpact;
    event.hit = true;
    event.damage = 0;
    CHECK(GameplayCombatController::formatPartyProjectileActorImpactStatusText("Ariel", "Dragon", event).empty());

    event.damage = 7;
    CHECK_EQ(
        GameplayCombatController::formatPartyProjectileActorImpactStatusText("Ariel", "Dragon", event),
        "Ariel shoots Dragon for 7 points");

    event.killed = true;
    CHECK_EQ(
        GameplayCombatController::formatPartyProjectileActorImpactStatusText("Ariel", "Dragon", event),
        "Ariel inflicts 7 points killing Dragon");

    event.hit = false;
    event.killed = false;
    CHECK(GameplayCombatController::formatPartyProjectileActorImpactStatusText("Ariel", "Dragon", event).empty());
}

TEST_CASE("zero monster resistance does not reduce incoming melee damage")
{
    REQUIRE(OpenYAMM::Tests::regressionGameDataLoaded());
    const OpenYAMM::Tests::RegressionGameData &gameData = OpenYAMM::Tests::regressionGameData();

    OpenYAMM::Game::Character knight = {};
    knight.name = "Knight";
    knight.className = "Knight";
    knight.level = 1;
    knight.might = 25;
    knight.accuracy = 13;
    knight.speed = 13;
    knight.equipment.mainHand = 1;
    knight.skills["Sword"] = OpenYAMM::Game::CharacterSkill{"Sword", 1, OpenYAMM::Game::SkillMastery::Normal};
    knight.skills["Armsmaster"] =
        OpenYAMM::Game::CharacterSkill{"Armsmaster", 1, OpenYAMM::Game::SkillMastery::Normal};

    const OpenYAMM::Game::CharacterAttackProfile profile =
        OpenYAMM::Game::GameMechanics::buildCharacterAttackProfile(
            knight,
            &gameData.itemTable,
            &gameData.spellTable);

    CHECK(profile.meleeMinDamage == 7);
    CHECK(profile.meleeMaxDamage == 11);

    auto observedHitDamages = [&]()
    {
        std::set<int> damages;

        for (uint32_t seed = 1; seed <= 200000 && damages.size() < 12; ++seed)
        {
            std::mt19937 rng(seed);
            const OpenYAMM::Game::CharacterAttackResult attack =
                OpenYAMM::Game::GameMechanics::resolveCharacterAttackAgainstArmorClass(
                    knight,
                    &gameData.itemTable,
                    &gameData.spellTable,
                    6,
                    128.0f,
                    rng);

            if (!attack.hit)
            {
                continue;
            }

            damages.insert(OpenYAMM::Game::GameMechanics::resolveMonsterIncomingDamage(
                attack.damage,
                attack.damageType,
                0,
                0,
                rng));
        }

        return damages;
    };

    CHECK(observedHitDamages() == std::set<int>{7, 8, 9, 10, 11});
}

TEST_CASE("elemental weapon damage bypasses physical monster immunity")
{
    OpenYAMM::Game::MonsterTable monsterTable = {};
    REQUIRE(monsterTable.loadStatsFromRows(
        loadSourceTabSeparatedRows("assets_dev/engine/data_tables/monster_data.txt")));

    for (int16_t monsterId : {int16_t(151), int16_t(152), int16_t(153)})
    {
        const OpenYAMM::Game::MonsterTable::MonsterStatsEntry *pNightmare =
            monsterTable.findStatsById(monsterId);
        REQUIRE(pNightmare != nullptr);
        CAPTURE(pNightmare->name);
        CHECK_EQ(pNightmare->physicalResistance, 200);
        CHECK_EQ(pNightmare->fireResistance, 0);
        CHECK_EQ(pNightmare->lightResistance, 0);
        CHECK_EQ(pNightmare->darkResistance, 0);

        OpenYAMM::Game::MonsterDamageResistances nightmareResistances = {};
        nightmareResistances.fire = pNightmare->fireResistance;
        nightmareResistances.light = pNightmare->lightResistance;
        nightmareResistances.dark = pNightmare->darkResistance;
        nightmareResistances.physical = pNightmare->physicalResistance;
        OpenYAMM::Game::ElementalDamageBonuses weaponDamage = {};
        weaponDamage.fire = 12;
        std::mt19937 rng(static_cast<uint32_t>(monsterId));

        CHECK_EQ(
            OpenYAMM::Game::GameMechanics::resolveMonsterIncomingWeaponDamage(
                42,
                OpenYAMM::Game::CombatDamageType::Physical,
                weaponDamage,
                nightmareResistances,
                0,
                rng),
            12);
    }
}

TEST_CASE("incoming monster hits do not add character recovery")
{
    constexpr uint32_t ActorId = 64;

    OpenYAMM::Game::Party party = makeMonsterSpecialAttackTestParty();
    OpenYAMM::Game::Character *pMember = party.member(0);
    REQUIRE(pMember != nullptr);
    pMember->recoverySecondsRemaining = 0.0f;

    MonsterSpecialAttackTestWorldRuntime world = {};
    world.actorInfo = OpenYAMM::Game::GameplayCombatActorInfo{
        .actorId = ActorId,
        .monsterLevel = 1,
        .attackBonus = 1000,
        .displayName = "Recovery Test Striker",
    };

    OpenYAMM::Game::GameplayCombatController controller = {};
    controller.recordMonsterMeleeImpact(
        ActorId,
        4,
        1000,
        OpenYAMM::Game::CombatDamageType::Irresistible,
        OpenYAMM::Game::GameplayActorAttackAbility::Attack1);

    OpenYAMM::Game::GameplayCombatController::PendingCombatEventContext context{party, &world, nullptr};
    controller.handleAndClearPendingCombatEvents(context);

    CHECK_LT(pMember->health, pMember->maxHealth);
    CHECK_EQ(pMember->recoverySecondsRemaining, doctest::Approx(0.0f));
}

TEST_CASE("another player's tank takes a hit whole, nobody takes it twice, and without one the hits stay as they are")
{
    using namespace OpenYAMM::Game;
    constexpr uint32_t ActorId = 64;
    constexpr PlayerId Guest = 1;
    constexpr int Hits = 200;
    const MawRules rules(RulesetOptions{}, MawMapLevels{});
    MonsterSpecialAttackTestWorldRuntime world = {};
    world.actorInfo = GameplayCombatActorInfo{
        .actorId = ActorId, .monsterLevel = 1, .attackBonus = 1000, .displayName = "Cover Test Striker"};
    std::vector<std::string> told;

    // The guest is hit; the host has the tank. Returns what each lost, hit by hit.
    const auto fight = [&](bool withCover, std::vector<PlayerId> coverers, bool guestCovers)
    {
        Party host = makeMonsterSpecialAttackTestParty();
        Party guest = makeMonsterSpecialAttackTestParty();
        const CharacterSkill cover{"Cover", 30, SkillMastery::Master};
        host.member(0)->skills["Cover"] = cover;
        host.member(0)->name = "Tank";
        guest.member(0)->name = "Friend";

        if (guestCovers)
        {
            guest.member(0)->skills["Cover"] = cover;
        }

        std::vector<std::pair<int, int>> lost;

        for (int hit = 0; hit < Hits; ++hit)
        {
            for (Party *pParty : {&host, &guest})
            {
                pParty->setRules(&rules.gameRules());
                pParty->member(0)->health = pParty->member(0)->maxHealth = 10000;
                pParty->member(0)->conditions.reset();
            }

            GameplayCombatController controller;
            controller.setRecordingPlayer(Guest);
            controller.recordMonsterMeleeImpact(
                ActorId, 100 + hit, 1000, CombatDamageType::Irresistible, GameplayActorAttackAbility::Attack1);
            GameplayCombatController::CoverBetweenPlayers cover;

            if (withCover)
            {
                cover.coverersFor = [&](PlayerId struck)
                {
                    CHECK_EQ(struck, Guest);
                    return coverers;
                };
                cover.tell = [&](PlayerId player, const std::string &text)
                {
                    CHECK_EQ(player, Guest);
                    told.push_back(text);
                };
            }

            controller.handleAndClearPendingCombatEvents(
                [&](PlayerId player) { return player == Guest ? &guest : &host; }, &world, nullptr, cover);
            lost.emplace_back(10000 - host.member(0)->health, 10000 - guest.member(0)->health);
        }

        return lost;
    };
    const auto covers = [](const std::vector<std::pair<int, int>> &lost)
    {
        return std::count_if(lost.begin(), lost.end(), [](const auto &hit) { return hit.first > 0; });
    };

    const std::vector<std::pair<int, int>> alone = fight(false, {}, false);
    CHECK_EQ(covers(alone), 0);
    CHECK_EQ(fight(true, {}, false), alone);
    CHECK(told.empty());

    const std::vector<std::pair<int, int>> covered = fight(true, {LocalPlayer}, false);
    CHECK_GT(covers(covered), 50);
    CHECK_LT(covers(covered), 110);
    REQUIRE_EQ(told.size(), size_t(covers(covered)));
    CHECK_EQ(told.front(), "Tank covers Friend");

    for (size_t hit = 0; hit < covered.size(); ++hit)
    {
        // One of the two takes it, and the coverer all of it: the two characters are alike.
        CHECK_EQ(std::min(covered[hit].first, covered[hit].second), 0);
        CHECK_EQ(covered[hit].first + covered[hit].second, alone[hit].second);
    }

    // A guest that covers itself does so exactly as often as without the tank, which is asked only about the rest.
    told.clear();
    const std::vector<std::pair<int, int>> own = fight(false, {}, true);
    const std::vector<std::pair<int, int>> both = fight(true, {LocalPlayer}, true);
    int halved = 0;

    for (size_t hit = 0; hit < own.size(); ++hit)
    {
        if (own[hit].second < alone[hit].second)
        {
            CHECK_EQ(both[hit], own[hit]);
            ++halved;
        }
    }

    CHECK_GT(halved, 50);
    CHECK_GT(covers(both), 20);
}

TEST_CASE("nothing hurts a party whose player watches a cinematic and its buffs keep their time (OY-866)")
{
    constexpr uint32_t ActorId = 65;

    OpenYAMM::Game::Party party = makeMonsterSpecialAttackTestParty();
    MonsterSpecialAttackTestWorldRuntime world = {};
    world.actorInfo = OpenYAMM::Game::GameplayCombatActorInfo{
        .actorId = ActorId,
        .monsterLevel = 1,
        .attackBonus = 1000,
        .displayName = "Cinematic Test Striker",
    };
    party.applyPartyBuff(OpenYAMM::Game::PartyBuffId::FireResistance, 600.0f, 10,
        OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::FireResistance), 5,
        OpenYAMM::Game::SkillMastery::Expert, 0);

    // A blow, a missile, a tick of water and of a burning floor, a fall, and a minute of the clock.
    const auto harm = [&party, &world]()
    {
        OpenYAMM::Game::GameplayCombatController controller = {};
        controller.recordMonsterMeleeImpact(ActorId, 4, 1000, OpenYAMM::Game::CombatDamageType::Irresistible,
            OpenYAMM::Game::GameplayActorAttackAbility::Attack1);
        controller.recordPartyProjectileImpact(ActorId, 4, 1000, 0, false,
            OpenYAMM::Game::CombatDamageType::Irresistible, OpenYAMM::Game::GameplayActorAttackAbility::Attack1);
        OpenYAMM::Game::GameplayCombatController::PendingCombatEventContext context{party, &world, nullptr};
        controller.handleAndClearPendingCombatEvents(context);

        OpenYAMM::Game::OutdoorMovementEffects effects = {};
        effects.waterDamageTicks = 1;
        effects.burningDamageTicks = 1;
        effects.maxFallDamageDistance = 1024.0f;
        effects.playLandingSound = true;
        party.advanceTimedStates(60.0f);
        return party.applyMovementEffects(effects);
    };
    const auto buffSeconds = [&party]()
    {
        const OpenYAMM::Game::PartyBuffState *pBuff =
            party.partyBuff(OpenYAMM::Game::PartyBuffId::FireResistance);
        return pBuff != nullptr ? pBuff->remainingSeconds : 0.0f;
    };

    party.setWatchingCinematic(true);
    const uint32_t landingsBefore = party.landingSoundCount();
    const OpenYAMM::Game::Party::MovementEffectsResult watched = harm();
    CHECK_FALSE(watched.drowning);
    CHECK_FALSE(watched.burning);
    CHECK_EQ(party.landingSoundCount(), landingsBefore + 1);
    CHECK_EQ(party.member(0)->health, party.member(0)->maxHealth);
    CHECK_EQ(buffSeconds(), doctest::Approx(600.0f));
    CHECK_FALSE(party.inTheFight());

    // A loaded game never starts out marked.
    OpenYAMM::Game::Party loaded = party;
    loaded.restoreSnapshot(party.snapshot());
    CHECK_FALSE(loaded.watchingCinematic());

    // The scene is over: everything counts again.
    party.setWatchingCinematic(false);
    CHECK(party.inTheFight());
    const OpenYAMM::Game::Party::MovementEffectsResult after = harm();
    CHECK(after.drowning);
    CHECK(after.burning);
    CHECK_LT(party.member(0)->health, party.member(0)->maxHealth);
    CHECK_EQ(buffSeconds(), doctest::Approx(540.0f));
}

TEST_CASE("a cinematic holds the fight only while every party that can be fought watches it (OY-866)")
{
    using OpenYAMM::Game::cinematicHoldsFight;

    OpenYAMM::Game::Party host = makeMonsterSpecialAttackTestParty();
    OpenYAMM::Game::Party guest = makeMonsterSpecialAttackTestParty();
    const std::vector<OpenYAMM::Game::GameplayGuestBody> guests = {
        OpenYAMM::Game::GameplayGuestBody{1, &guest, {}}};

    CHECK_FALSE(cinematicHoldsFight(nullptr, {}));
    CHECK_FALSE(cinematicHoldsFight(&host, {}));
    host.setWatchingCinematic(true);
    CHECK(cinematicHoldsFight(&host, {}));

    // Another player's party that does not watch keeps the fight going, whichever of the two watches.
    CHECK_FALSE(cinematicHoldsFight(&host, guests));
    guest.setWatchingCinematic(true);
    CHECK(cinematicHoldsFight(&host, guests));
    host.setWatchingCinematic(false);
    CHECK_FALSE(cinematicHoldsFight(&host, guests));
}

TEST_CASE("monster hour of power resistance bonus only affects OE elemental damage types")
{
    constexpr int Damage = 64;
    bool sawFireReduced = false;
    bool sawPhysicalReduced = false;

    for (uint32_t seed = 1; seed <= 1000; ++seed)
    {
        std::mt19937 fireRng(seed);
        const int fireDamage = OpenYAMM::Game::GameMechanics::resolveMonsterIncomingDamage(
            Damage,
            OpenYAMM::Game::CombatDamageType::Fire,
            0,
            100,
            fireRng);
        sawFireReduced = sawFireReduced || fireDamage < Damage;

        std::mt19937 physicalRng(seed);
        const int physicalDamage = OpenYAMM::Game::GameMechanics::resolveMonsterIncomingDamage(
            Damage,
            OpenYAMM::Game::CombatDamageType::Physical,
            0,
            100,
            physicalRng);
        sawPhysicalReduced = sawPhysicalReduced || physicalDamage < Damage;
    }

    CHECK(sawFireReduced);
    CHECK_FALSE(sawPhysicalReduced);
}

TEST_CASE("Mistform blocks physical monster damage but not magical damage")
{
    constexpr uint32_t ActorId = 76;
    constexpr int Damage = 12;

    OpenYAMM::Game::Party party = makeMonsterSpecialAttackTestParty();
    party.applyCharacterBuff(
        0,
        OpenYAMM::Game::CharacterBuffId::Mistform,
        60.0f,
        1,
        OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::Mistform),
        1,
        OpenYAMM::Game::SkillMastery::Grandmaster,
        0);

    MonsterSpecialAttackTestWorldRuntime world = {};
    world.actorInfo = OpenYAMM::Game::GameplayCombatActorInfo{
        .actorId = ActorId,
        .monsterLevel = 1,
        .attackBonus = 1000,
        .displayName = "Mistform Test Striker",
    };

    OpenYAMM::Game::GameplayCombatController controller = {};
    controller.recordMonsterMeleeImpact(
        ActorId,
        Damage,
        1000,
        OpenYAMM::Game::CombatDamageType::Physical,
        OpenYAMM::Game::GameplayActorAttackAbility::Attack1);

    OpenYAMM::Game::GameplayCombatController::PendingCombatEventContext context{party, &world, nullptr};
    controller.handleAndClearPendingCombatEvents(context);

    OpenYAMM::Game::Character *pMember = party.member(0);
    REQUIRE(pMember != nullptr);
    CHECK_EQ(pMember->health, 100);

    controller.recordMonsterMeleeImpact(
        ActorId,
        Damage,
        1000,
        OpenYAMM::Game::CombatDamageType::Irresistible,
        OpenYAMM::Game::GameplayActorAttackAbility::Spell1);
    controller.handleAndClearPendingCombatEvents(context);

    CHECK_EQ(pMember->health, 100 - Damage);
}

TEST_CASE("monster Attack1 projectile applies special attack condition")
{
    constexpr uint32_t ActorId = 77;

    OpenYAMM::Game::Party party = makeMonsterSpecialAttackTestParty();
    MonsterSpecialAttackTestWorldRuntime world = {};
    world.actorInfo = OpenYAMM::Game::GameplayCombatActorInfo{
        .actorId = ActorId,
        .monsterLevel = 100,
        .attackBonus = 1000,
        .specialAttackKind = OpenYAMM::Game::MonsterSpecialAttackKind::Paralyze,
        .specialAttackLevel = 1,
        .displayName = "Paralyzing Archer",
    };

    OpenYAMM::Game::GameplayCombatController controller = {};
    controller.recordPartyProjectileImpact(
        ActorId,
        1,
        1000,
        0,
        false,
        OpenYAMM::Game::CombatDamageType::Physical,
        OpenYAMM::Game::GameplayActorAttackAbility::Attack1);

    OpenYAMM::Game::GameplayCombatController::PendingCombatEventContext context{party, &world, nullptr};
    controller.handleAndClearPendingCombatEvents(context);

    const OpenYAMM::Game::Character *pMember = party.member(0);
    REQUIRE(pMember != nullptr);
    CHECK(pMember->conditions.test(static_cast<size_t>(OpenYAMM::Game::CharacterCondition::Paralyzed)));
}

TEST_CASE("monster non-Attack1 projectile does not apply special attack condition")
{
    constexpr uint32_t ActorId = 78;

    OpenYAMM::Game::Party party = makeMonsterSpecialAttackTestParty();
    MonsterSpecialAttackTestWorldRuntime world = {};
    world.actorInfo = OpenYAMM::Game::GameplayCombatActorInfo{
        .actorId = ActorId,
        .monsterLevel = 100,
        .attackBonus = 1000,
        .specialAttackKind = OpenYAMM::Game::MonsterSpecialAttackKind::Paralyze,
        .specialAttackLevel = 1,
        .displayName = "Paralyzing Caster",
    };

    OpenYAMM::Game::GameplayCombatController controller = {};
    controller.recordPartyProjectileImpact(
        ActorId,
        1,
        1000,
        0,
        false,
        OpenYAMM::Game::CombatDamageType::Physical,
        OpenYAMM::Game::GameplayActorAttackAbility::Attack2);

    OpenYAMM::Game::GameplayCombatController::PendingCombatEventContext context{party, &world, nullptr};
    controller.handleAndClearPendingCombatEvents(context);

    const OpenYAMM::Game::Character *pMember = party.member(0);
    REQUIRE(pMember != nullptr);
    CHECK_FALSE(pMember->conditions.test(static_cast<size_t>(OpenYAMM::Game::CharacterCondition::Paralyzed)));
}

TEST_CASE("monster spell_conditions leave each spell slot's condition on a spell hit")
{
    constexpr uint32_t ActorId = 81;
    using OpenYAMM::Game::CharacterCondition;
    using OpenYAMM::Game::GameplayActorAttackAbility;

    const auto hit = [](GameplayActorAttackAbility ability, OpenYAMM::Game::SpellId spellId, int damage)
    {
        OpenYAMM::Game::Party party = makeMonsterSpecialAttackTestParty();
        MonsterSpecialAttackTestWorldRuntime world = {};
        world.actorInfo = OpenYAMM::Game::GameplayCombatActorInfo{
            .actorId = ActorId,
            .monsterLevel = 30,
            .attackBonus = 1000,
            .displayName = "Lich King",
        };
        world.actorInfo->spell1Condition = OpenYAMM::Game::MonsterSpecialAttackKind::Weak;
        world.actorInfo->spell2Condition = OpenYAMM::Game::MonsterSpecialAttackKind::Curse;

        OpenYAMM::Game::GameplayCombatController controller = {};
        controller.recordPartyProjectileImpact(
            ActorId,
            damage,
            0,
            static_cast<int>(OpenYAMM::Game::spellIdValue(spellId)),
            false,
            OpenYAMM::Game::CombatDamageType::Dark,
            ability);
        OpenYAMM::Game::GameplayCombatController::PendingCombatEventContext context{party, &world, nullptr};
        controller.handleAndClearPendingCombatEvents(context);
        return party.member(0)->conditions;
    };

    const auto spell1 = hit(GameplayActorAttackAbility::Spell1, OpenYAMM::Game::SpellId::DarkGrasp, 10);
    CHECK(spell1.test(static_cast<size_t>(CharacterCondition::Weak)));
    CHECK_FALSE(spell1.test(static_cast<size_t>(CharacterCondition::Cursed)));

    const auto spell2 = hit(GameplayActorAttackAbility::Spell2, OpenYAMM::Game::SpellId::DarkGrasp, 8);
    CHECK(spell2.test(static_cast<size_t>(CharacterCondition::Cursed)));
    CHECK_FALSE(spell2.test(static_cast<size_t>(CharacterCondition::Weak)));

    // A melee blow or a missile is not a spell: no spell condition.
    const auto missile = hit(GameplayActorAttackAbility::Attack1, OpenYAMM::Game::SpellId::None, 5);
    CHECK_FALSE(missile.test(static_cast<size_t>(CharacterCondition::Weak)));
    CHECK_FALSE(missile.test(static_cast<size_t>(CharacterCondition::Cursed)));
}

TEST_CASE("monster spell_conditions minutes make the condition wear off on the clock")
{
    constexpr uint32_t ActorId = 85;
    using OpenYAMM::Game::CharacterCondition;
    using OpenYAMM::Game::GameplayActorAttackAbility;
    constexpr size_t Paralyzed = static_cast<size_t>(CharacterCondition::Paralyzed);

    OpenYAMM::Game::Party party = makeMonsterSpecialAttackTestParty();
    MonsterSpecialAttackTestWorldRuntime world = {};
    world.bindParty(&party);
    world.advanceGameMinutes(600.0f);
    world.actorInfo = OpenYAMM::Game::GameplayCombatActorInfo{
        .actorId = ActorId,
        .monsterLevel = 30,
        .attackBonus = 1000,
        .displayName = "Oculus",
    };
    // MM9's Paralyze at E10: 1 minute per point in e1, 10 game minutes.
    world.actorInfo->spell1Condition = OpenYAMM::Game::MonsterSpecialAttackKind::Paralyze;
    world.actorInfo->spell1ConditionMinutes = 10.0f;
    OpenYAMM::Game::GameplayCombatController controller = {};
    controller.recordPartyProjectileImpact(ActorId, 0, 0,
        static_cast<int>(OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::Paralyze)), false,
        OpenYAMM::Game::CombatDamageType::Mind, GameplayActorAttackAbility::Spell1);
    OpenYAMM::Game::GameplayCombatController::PendingCombatEventContext context{party, &world, nullptr};
    controller.handleAndClearPendingCombatEvents(context);
    REQUIRE(party.member(0)->conditions.test(Paralyzed));
    CHECK(party.member(0)->conditionExpireGameMinutes[Paralyzed] == doctest::Approx(610.0f));

    world.advanceGameMinutes(9.9f);
    CHECK(party.member(0)->conditions.test(Paralyzed));
    world.advanceGameMinutes(0.2f);
    CHECK_FALSE(party.member(0)->conditions.test(Paralyzed));
    CHECK(party.member(0)->conditionExpireGameMinutes[Paralyzed] == 0.0f);
}

TEST_CASE("timed conditions: a recast keeps the later end, and until-cured beats any time")
{
    using OpenYAMM::Game::CharacterCondition;
    constexpr size_t Fear = static_cast<size_t>(CharacterCondition::Fear);
    OpenYAMM::Game::Party party = makeMonsterSpecialAttackTestParty();
    party.setGameMinutes(100.0f);
    REQUIRE(party.applyMemberCondition(0, CharacterCondition::Fear, 100.0f, 130.0f));
    CHECK(party.applyMemberCondition(0, CharacterCondition::Fear, 101.0f, 120.0f));
    CHECK(party.member(0)->conditionExpireGameMinutes[Fear] == doctest::Approx(130.0f));
    CHECK(party.applyMemberCondition(0, CharacterCondition::Fear, 102.0f, 140.0f));
    CHECK(party.member(0)->conditionExpireGameMinutes[Fear] == doctest::Approx(140.0f));
    // An MM6-MM8 fear (no time) lasts until cured.
    CHECK(party.applyMemberCondition(0, CharacterCondition::Fear, 103.0f));
    CHECK(party.member(0)->conditionExpireGameMinutes[Fear] == 0.0f);
    CHECK(party.applyMemberCondition(0, CharacterCondition::Fear, 104.0f, 150.0f));
    party.setGameMinutes(1000.0f);
    CHECK(party.member(0)->conditions.test(Fear));

    // A cure drops the time with the condition; the next timed one starts afresh.
    CHECK(party.clearMemberCondition(0, CharacterCondition::Fear));
    CHECK(party.member(0)->conditionExpireGameMinutes[Fear] == 0.0f);
    CHECK(party.applyMemberCondition(0, CharacterCondition::Fear, 1000.0f, 1005.0f));
    party.setGameMinutes(1005.0f);
    CHECK_FALSE(party.member(0)->conditions.test(Fear));
}

TEST_CASE("monster spell_conditions apply on a spell hit that deals no damage")
{
    constexpr uint32_t ActorId = 82;

    for (const auto &[kind, condition] : {
             std::pair {OpenYAMM::Game::MonsterSpecialAttackKind::Fear, OpenYAMM::Game::CharacterCondition::Fear},
             std::pair {OpenYAMM::Game::MonsterSpecialAttackKind::Paralyze,
                 OpenYAMM::Game::CharacterCondition::Paralyzed}})
    {
        OpenYAMM::Game::Party party = makeMonsterSpecialAttackTestParty();
        party.setDebugDamageImmune(true);
        MonsterSpecialAttackTestWorldRuntime world = {};
        world.actorInfo = OpenYAMM::Game::GameplayCombatActorInfo{
            .actorId = ActorId,
            .monsterLevel = 35,
            .attackBonus = 1000,
            .displayName = "Fright",
        };
        world.actorInfo->spell1Condition = kind;

        OpenYAMM::Game::GameplayCombatController controller = {};
        controller.recordPartyProjectileImpact(
            ActorId,
            0,
            0,
            static_cast<int>(OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::Fear)),
            false,
            OpenYAMM::Game::CombatDamageType::Mind,
            OpenYAMM::Game::GameplayActorAttackAbility::Spell1);
        OpenYAMM::Game::GameplayCombatController::PendingCombatEventContext context{party, &world, nullptr};
        controller.handleAndClearPendingCombatEvents(context);

        const OpenYAMM::Game::Character *pMember = party.member(0);
        REQUIRE(pMember != nullptr);
        CHECK(pMember->conditions.test(static_cast<size_t>(condition)));
        CHECK_EQ(pMember->health, 100);
    }
}

TEST_CASE("monster spell hit without spell_conditions leaves no condition")
{
    constexpr uint32_t ActorId = 83;

    OpenYAMM::Game::Party party = makeMonsterSpecialAttackTestParty();
    MonsterSpecialAttackTestWorldRuntime world = {};
    world.actorInfo = OpenYAMM::Game::GameplayCombatActorInfo{
        .actorId = ActorId,
        .monsterLevel = 100,
        .attackBonus = 1000,
        .specialAttackKind = OpenYAMM::Game::MonsterSpecialAttackKind::Paralyze,
        .specialAttackLevel = 1,
        .displayName = "Paralyzing Caster",
    };

    OpenYAMM::Game::GameplayCombatController controller = {};
    controller.recordPartyProjectileImpact(
        ActorId,
        5,
        0,
        static_cast<int>(OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::DarkGrasp)),
        false,
        OpenYAMM::Game::CombatDamageType::Dark,
        OpenYAMM::Game::GameplayActorAttackAbility::Spell1);
    OpenYAMM::Game::GameplayCombatController::PendingCombatEventContext context{party, &world, nullptr};
    controller.handleAndClearPendingCombatEvents(context);

    const OpenYAMM::Game::Character *pMember = party.member(0);
    REQUIRE(pMember != nullptr);
    CHECK_LT(pMember->health, 100);
    CHECK_FALSE(pMember->conditions.test(static_cast<size_t>(OpenYAMM::Game::CharacterCondition::Paralyzed)));
}

TEST_CASE("monster spell_conditions chance 0 never leaves the condition")
{
    constexpr uint32_t ActorId = 84;

    OpenYAMM::Game::Party party = makeMonsterSpecialAttackTestParty();
    MonsterSpecialAttackTestWorldRuntime world = {};
    world.actorInfo = OpenYAMM::Game::GameplayCombatActorInfo{
        .actorId = ActorId,
        .monsterLevel = 35,
        .attackBonus = 1000,
        .displayName = "Fright",
    };
    world.actorInfo->spell1Condition = OpenYAMM::Game::MonsterSpecialAttackKind::Fear;
    world.actorInfo->spellConditionChance = 0.0f;

    OpenYAMM::Game::GameplayCombatController controller = {};
    controller.recordPartyProjectileImpact(
        ActorId,
        0,
        0,
        static_cast<int>(OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::Fear)),
        false,
        OpenYAMM::Game::CombatDamageType::Mind,
        OpenYAMM::Game::GameplayActorAttackAbility::Spell1);
    OpenYAMM::Game::GameplayCombatController::PendingCombatEventContext context{party, &world, nullptr};
    controller.handleAndClearPendingCombatEvents(context);

    CHECK_FALSE(party.member(0)->conditions.test(static_cast<size_t>(OpenYAMM::Game::CharacterCondition::Fear)));
}

TEST_CASE("Pain Reflection reflects monster melee damage from party member")
{
    constexpr uint32_t ActorId = 178;
    constexpr int Damage = 12;

    OpenYAMM::Game::Party party = makeMonsterSpecialAttackTestParty();
    party.applyCharacterBuff(
        0,
        OpenYAMM::Game::CharacterBuffId::PainReflection,
        60.0f,
        Damage,
        OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::PainReflection),
        Damage,
        OpenYAMM::Game::SkillMastery::Expert,
        0);

    PainReflectionTestWorldRuntime world = {};
    world.actorInfo = OpenYAMM::Game::GameplayCombatActorInfo{
        .actorId = ActorId,
        .monsterLevel = 1,
        .attackBonus = 1000,
        .displayName = "Reflect Test Striker",
    };

    OpenYAMM::Game::GameplayCombatController controller = {};
    controller.recordMonsterMeleeImpact(
        ActorId,
        Damage,
        1000,
        OpenYAMM::Game::CombatDamageType::Irresistible,
        OpenYAMM::Game::GameplayActorAttackAbility::Attack1);

    OpenYAMM::Game::GameplayCombatController::PendingCombatEventContext context{party, &world, nullptr};
    controller.handleAndClearPendingCombatEvents(context);

    REQUIRE_EQ(world.reflectedDamageRequests.size(), 1u);
    CHECK_EQ(world.reflectedDamageRequests.front().actorId, ActorId);
    CHECK_EQ(world.reflectedDamageRequests.front().damage, Damage);
    CHECK(world.reflectedDamageRequests.front().damageType == OpenYAMM::Game::CombatDamageType::Irresistible);
    CHECK_EQ(world.reflectedDamageRequests.front().sourcePartyMemberIndex, 0u);
}

TEST_CASE("Pain Reflection reflects monster projectile damage from party member")
{
    constexpr uint32_t ActorId = 179;
    constexpr int Damage = 9;

    OpenYAMM::Game::Party party = makeMonsterSpecialAttackTestParty();
    party.applyCharacterBuff(
        0,
        OpenYAMM::Game::CharacterBuffId::PainReflection,
        60.0f,
        Damage,
        OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::PainReflection),
        Damage,
        OpenYAMM::Game::SkillMastery::Expert,
        0);

    PainReflectionTestWorldRuntime world = {};
    world.actorInfo = OpenYAMM::Game::GameplayCombatActorInfo{
        .actorId = ActorId,
        .monsterLevel = 1,
        .attackBonus = 1000,
        .displayName = "Reflect Test Caster",
    };

    OpenYAMM::Game::GameplayCombatController controller = {};
    controller.recordPartyProjectileImpact(
        ActorId,
        Damage,
        1000,
        OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::FireBolt),
        false,
        OpenYAMM::Game::CombatDamageType::Irresistible,
        OpenYAMM::Game::GameplayActorAttackAbility::Spell1);

    OpenYAMM::Game::GameplayCombatController::PendingCombatEventContext context{party, &world, nullptr};
    controller.handleAndClearPendingCombatEvents(context);

    REQUIRE_EQ(world.reflectedDamageRequests.size(), 1u);
    CHECK_EQ(world.reflectedDamageRequests.front().actorId, ActorId);
    CHECK_EQ(world.reflectedDamageRequests.front().damage, Damage);
    CHECK(world.reflectedDamageRequests.front().damageType == OpenYAMM::Game::CombatDamageType::Irresistible);
    CHECK_EQ(world.reflectedDamageRequests.front().sourcePartyMemberIndex, 0u);
}

TEST_CASE("a party's own blast takes no map actor as its source")
{
    // D-222 (Xeen XD-23 p3): a party missile's source id is its caster's slot + 1, never a map actor's index. Map actor
    // 1 here is a monster whose hit always paralyses; the caster is under Pain Reflection.
    constexpr uint32_t ActorId = 1;
    constexpr int Damage = 40;
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();

    struct BlastTestWorldRuntime : PainReflectionTestWorldRuntime
    {
        const OpenYAMM::Game::SpellTable *pSpells = nullptr;

        const OpenYAMM::Game::SpellTable *spellTable() const override
        {
            return pSpells;
        }
    };

    const OpenYAMM::Game::SpellEntry *pFireball =
        gameData.spellTable.findById(OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::Fireball));
    REQUIRE(pFireball != nullptr);

    // The indoor world records a party spell's blast as Attack 1, the outdoor one as Spell 1.
    for (const OpenYAMM::Game::GameplayActorAttackAbility ability :
        {OpenYAMM::Game::GameplayActorAttackAbility::Attack1, OpenYAMM::Game::GameplayActorAttackAbility::Spell1})
    {
        CAPTURE(int(ability));
        OpenYAMM::Game::Party party = makeMonsterSpecialAttackTestParty();
        party.applyCharacterBuff(
            0,
            OpenYAMM::Game::CharacterBuffId::PainReflection,
            60.0f,
            Damage,
            OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::PainReflection),
            Damage,
            OpenYAMM::Game::SkillMastery::Expert,
            0);

        BlastTestWorldRuntime world = {};
        world.pSpells = &gameData.spellTable;
        world.actorInfo = OpenYAMM::Game::GameplayCombatActorInfo{
            .actorId = ActorId,
            .monsterLevel = 100,
            .attackBonus = 1000,
            .specialAttackKind = OpenYAMM::Game::MonsterSpecialAttackKind::Paralyze,
            .specialAttackLevel = 1,
            .displayName = "Borrowed Monster",
        };
        world.actorInfo->spell1Condition = OpenYAMM::Game::MonsterSpecialAttackKind::Paralyze;
        world.actorInfo->spellConditionChance = 1.0f;

        OpenYAMM::Game::GameplayProjectileService::ProjectileState fireball = {};
        fireball.sourceKind = OpenYAMM::Game::GameplayProjectileService::ProjectileState::SourceKind::Party;
        fireball.sourceId = 1;
        fireball.sourcePartyMemberIndex = 0;
        fireball.spellId = pFireball->id;
        fireball.damage = Damage;
        fireball.damageType = OpenYAMM::Game::CombatDamageType::Fire;

        OpenYAMM::Game::CombatLog log;
        log.setRecording(true);
        OpenYAMM::Game::bindCombatLog(&log);
        OpenYAMM::Game::GameplayCombatController controller = {};
        controller.recordPartyProjectileImpact(fireball, Damage, true, ability, 100.0f);
        OpenYAMM::Game::GameplayCombatController::PendingCombatEventContext context{party, &world, nullptr};
        controller.handleAndClearPendingCombatEvents(context);
        OpenYAMM::Game::bindCombatLog(nullptr);

        // Its rolled damage through Standard resistance (the member has none), at any distance inside the blast.
        const OpenYAMM::Game::Character *pMember = party.member(0);
        REQUIRE(pMember != nullptr);
        CHECK_EQ(pMember->health, 100 - Damage);
        // Nothing of the monster: no condition, no reflection onto it, and the log names the spell.
        CHECK_FALSE(pMember->conditions.test(static_cast<size_t>(OpenYAMM::Game::CharacterCondition::Paralyzed)));
        CHECK(world.reflectedDamageRequests.empty());
        REQUIRE_EQ(log.entries().size(), 1u);
        CHECK(log.entries()[0].kind == OpenYAMM::Game::CombatLogKind::Taken);
        CHECK_EQ(log.entries()[0].attacker, pFireball->name);
        CHECK_EQ(log.entries()[0].target, "Ariel");
        CHECK_EQ(log.entries()[0].amount, Damage);
    }

    // A monster's missile with the same id still has its monster behind it.
    OpenYAMM::Game::Party party = makeMonsterSpecialAttackTestParty();
    PainReflectionTestWorldRuntime world = {};
    world.actorInfo = OpenYAMM::Game::GameplayCombatActorInfo{
        .actorId = ActorId,
        .monsterLevel = 100,
        .attackBonus = 1000,
        .specialAttackKind = OpenYAMM::Game::MonsterSpecialAttackKind::Paralyze,
        .specialAttackLevel = 1,
        .displayName = "Paralyzing Archer",
    };
    OpenYAMM::Game::GameplayProjectileService::ProjectileState arrow = {};
    arrow.sourceKind = OpenYAMM::Game::GameplayProjectileService::ProjectileState::SourceKind::Actor;
    arrow.sourceId = ActorId;
    arrow.attackBonus = 1000;
    arrow.damage = 1;
    OpenYAMM::Game::GameplayCombatController controller = {};
    controller.recordPartyProjectileImpact(arrow, 1, false, OpenYAMM::Game::GameplayActorAttackAbility::Attack1);
    OpenYAMM::Game::GameplayCombatController::PendingCombatEventContext context{party, &world, nullptr};
    controller.handleAndClearPendingCombatEvents(context);
    REQUIRE(party.member(0) != nullptr);
    CHECK(party.member(0)->conditions.test(static_cast<size_t>(OpenYAMM::Game::CharacterCondition::Paralyzed)));
}

TEST_CASE("Protection from Magic blocks regular monster condition special attacks")
{
    constexpr uint32_t ActorId = 79;

    OpenYAMM::Game::Party party = makeMonsterSpecialAttackTestParty();
    party.applyPartyBuff(
        OpenYAMM::Game::PartyBuffId::ProtectionFromMagic,
        60.0f,
        1,
        OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::ProtectionFromMagic),
        1,
        OpenYAMM::Game::SkillMastery::Master,
        0);

    MonsterSpecialAttackTestWorldRuntime world = {};
    world.actorInfo = OpenYAMM::Game::GameplayCombatActorInfo{
        .actorId = ActorId,
        .monsterLevel = 100,
        .attackBonus = 1000,
        .specialAttackKind = OpenYAMM::Game::MonsterSpecialAttackKind::Paralyze,
        .specialAttackLevel = 1,
        .displayName = "Paralyzing Archer",
    };

    OpenYAMM::Game::GameplayCombatController controller = {};
    controller.recordMonsterMeleeImpact(
        ActorId,
        0,
        1000,
        OpenYAMM::Game::CombatDamageType::Physical,
        OpenYAMM::Game::GameplayActorAttackAbility::Attack1);

    OpenYAMM::Game::GameplayCombatController::PendingCombatEventContext context{party, &world, nullptr};
    controller.handleAndClearPendingCombatEvents(context);

    const OpenYAMM::Game::Character *pMember = party.member(0);
    REQUIRE(pMember != nullptr);
    CHECK_FALSE(pMember->conditions.test(static_cast<size_t>(OpenYAMM::Game::CharacterCondition::Paralyzed)));
    CHECK(party.partyBuff(OpenYAMM::Game::PartyBuffId::ProtectionFromMagic) == nullptr);
}

TEST_CASE("grandmaster Protection from Magic blocks monster death and eradication special attacks")
{
    constexpr uint32_t ActorId = 80;

    const std::vector<std::pair<OpenYAMM::Game::MonsterSpecialAttackKind, OpenYAMM::Game::CharacterCondition>>
        protectedConditions = {
            {OpenYAMM::Game::MonsterSpecialAttackKind::Dead, OpenYAMM::Game::CharacterCondition::Dead},
            {OpenYAMM::Game::MonsterSpecialAttackKind::Eradicate, OpenYAMM::Game::CharacterCondition::Eradicated},
        };

    for (const std::pair<OpenYAMM::Game::MonsterSpecialAttackKind, OpenYAMM::Game::CharacterCondition> &testCase
        : protectedConditions)
    {
        OpenYAMM::Game::Party party = makeMonsterSpecialAttackTestParty();
        party.applyPartyBuff(
            OpenYAMM::Game::PartyBuffId::ProtectionFromMagic,
            60.0f,
            1,
            OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::ProtectionFromMagic),
            1,
            OpenYAMM::Game::SkillMastery::Grandmaster,
            0);

        MonsterSpecialAttackTestWorldRuntime world = {};
        world.actorInfo = OpenYAMM::Game::GameplayCombatActorInfo{
            .actorId = ActorId,
            .monsterLevel = 100,
            .attackBonus = 1000,
            .specialAttackKind = testCase.first,
            .specialAttackLevel = 1,
            .displayName = "Terminator Unit",
        };

        OpenYAMM::Game::GameplayCombatController controller = {};
        controller.recordMonsterMeleeImpact(
            ActorId,
            0,
            1000,
            OpenYAMM::Game::CombatDamageType::Physical,
            OpenYAMM::Game::GameplayActorAttackAbility::Attack1);

        OpenYAMM::Game::GameplayCombatController::PendingCombatEventContext context{party, &world, nullptr};
        controller.handleAndClearPendingCombatEvents(context);

        const OpenYAMM::Game::Character *pMember = party.member(0);
        REQUIRE(pMember != nullptr);
        CHECK_FALSE(pMember->conditions.test(static_cast<size_t>(testCase.second)));
        CHECK(party.partyBuff(OpenYAMM::Game::PartyBuffId::ProtectionFromMagic) == nullptr);
    }
}

TEST_CASE("master Protection from Magic does not block monster death and eradication special attacks")
{
    constexpr uint32_t ActorId = 81;

    const std::vector<std::pair<OpenYAMM::Game::MonsterSpecialAttackKind, OpenYAMM::Game::CharacterCondition>>
        unprotectedConditions = {
            {OpenYAMM::Game::MonsterSpecialAttackKind::Dead, OpenYAMM::Game::CharacterCondition::Dead},
            {OpenYAMM::Game::MonsterSpecialAttackKind::Eradicate, OpenYAMM::Game::CharacterCondition::Eradicated},
        };

    for (const std::pair<OpenYAMM::Game::MonsterSpecialAttackKind, OpenYAMM::Game::CharacterCondition> &testCase
        : unprotectedConditions)
    {
        OpenYAMM::Game::Party party = makeMonsterSpecialAttackTestParty();
        party.applyPartyBuff(
            OpenYAMM::Game::PartyBuffId::ProtectionFromMagic,
            60.0f,
            1,
            OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::ProtectionFromMagic),
            1,
            OpenYAMM::Game::SkillMastery::Master,
            0);

        MonsterSpecialAttackTestWorldRuntime world = {};
        world.actorInfo = OpenYAMM::Game::GameplayCombatActorInfo{
            .actorId = ActorId,
            .monsterLevel = 100,
            .attackBonus = 1000,
            .specialAttackKind = testCase.first,
            .specialAttackLevel = 1,
            .displayName = "Terminator Unit",
        };

        OpenYAMM::Game::GameplayCombatController controller = {};
        controller.recordMonsterMeleeImpact(
            ActorId,
            0,
            1000,
            OpenYAMM::Game::CombatDamageType::Physical,
            OpenYAMM::Game::GameplayActorAttackAbility::Attack1);

        OpenYAMM::Game::GameplayCombatController::PendingCombatEventContext context{party, &world, nullptr};
        controller.handleAndClearPendingCombatEvents(context);

        const OpenYAMM::Game::Character *pMember = party.member(0);
        REQUIRE(pMember != nullptr);
        CHECK(pMember->conditions.test(static_cast<size_t>(testCase.second)));
        CHECK(party.partyBuff(OpenYAMM::Game::PartyBuffId::ProtectionFromMagic) != nullptr);
    }
}

TEST_CASE("monster incapacitating special attacks reduce victim health to zero")
{
    constexpr uint32_t ActorId = 82;

    const std::vector<std::pair<OpenYAMM::Game::MonsterSpecialAttackKind, OpenYAMM::Game::CharacterCondition>>
        incapacitatingConditions = {
            {OpenYAMM::Game::MonsterSpecialAttackKind::Unconscious, OpenYAMM::Game::CharacterCondition::Unconscious},
            {OpenYAMM::Game::MonsterSpecialAttackKind::Dead, OpenYAMM::Game::CharacterCondition::Dead},
            {OpenYAMM::Game::MonsterSpecialAttackKind::Eradicate, OpenYAMM::Game::CharacterCondition::Eradicated},
        };

    for (const std::pair<OpenYAMM::Game::MonsterSpecialAttackKind, OpenYAMM::Game::CharacterCondition> &testCase
        : incapacitatingConditions)
    {
        OpenYAMM::Game::Party party = makeMonsterSpecialAttackTestParty();

        MonsterSpecialAttackTestWorldRuntime world = {};
        world.actorInfo = OpenYAMM::Game::GameplayCombatActorInfo{
            .actorId = ActorId,
            .monsterLevel = 100,
            .attackBonus = 1000,
            .specialAttackKind = testCase.first,
            .specialAttackLevel = 1,
            .displayName = "Incapacitating Monster",
        };

        OpenYAMM::Game::GameplayCombatController controller = {};
        controller.recordMonsterMeleeImpact(
            ActorId,
            0,
            1000,
            OpenYAMM::Game::CombatDamageType::Physical,
            OpenYAMM::Game::GameplayActorAttackAbility::Attack1);

        OpenYAMM::Game::GameplayCombatController::PendingCombatEventContext context{party, &world, nullptr};
        controller.handleAndClearPendingCombatEvents(context);

        const OpenYAMM::Game::Character *pMember = party.member(0);
        REQUIRE(pMember != nullptr);
        CHECK(pMember->conditions.test(static_cast<size_t>(testCase.second)));
        CHECK(pMember->health == 0);
    }
}

TEST_CASE("monster break item uses regular inventory plus equipment candidates")
{
    constexpr uint32_t ActorId = 83;
    constexpr uint32_t RegularWeaponId = 31;
    constexpr uint32_t PotionId = 222;

    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();

    OpenYAMM::Game::Party party = makeMonsterSpecialAttackTestParty();
    party.setItemTable(&gameData.itemTable);
    party.setItemEnchantTables(
        &gameData.standardItemEnchantTable,
        &gameData.specialItemEnchantTable);

    OpenYAMM::Game::Character *pMember = party.member(0);
    REQUIRE(pMember != nullptr);
    pMember->inventory.clear();
    REQUIRE(pMember->addInventoryItemAt(makeTestInventoryItem(PotionId), 0, 0));
    pMember->equipment.mainHand = RegularWeaponId;

    MonsterSpecialAttackTestWorldRuntime world = {};
    world.actorInfo = OpenYAMM::Game::GameplayCombatActorInfo{
        .actorId = ActorId,
        .monsterLevel = 100,
        .attackBonus = 1000,
        .specialAttackKind = OpenYAMM::Game::MonsterSpecialAttackKind::BreakAny,
        .specialAttackLevel = 1,
        .displayName = "Item Breaker",
    };

    OpenYAMM::Game::GameplayCombatController controller = {};
    controller.recordMonsterMeleeImpact(
        ActorId,
        0,
        1000,
        OpenYAMM::Game::CombatDamageType::Physical,
        OpenYAMM::Game::GameplayActorAttackAbility::Attack2);

    OpenYAMM::Game::GameplayCombatController::PendingCombatEventContext context{party, &world, nullptr};
    controller.handleAndClearPendingCombatEvents(context);

    const OpenYAMM::Game::InventoryItem *pPotionItem = pMember->inventoryItemAt(0, 0);
    REQUIRE(pPotionItem != nullptr);
    CHECK_FALSE(pPotionItem->broken);
    CHECK(pMember->equipmentRuntime.mainHand.broken);
}

TEST_CASE("monster break item leaves hardened equipment intact")
{
    constexpr uint32_t ActorId = 83;
    constexpr uint32_t RegularWeaponId = 31;

    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();

    OpenYAMM::Game::Party party = makeMonsterSpecialAttackTestParty();
    party.setItemTable(&gameData.itemTable);
    party.setItemEnchantTables(
        &gameData.standardItemEnchantTable,
        &gameData.specialItemEnchantTable);

    OpenYAMM::Game::Character *pMember = party.member(0);
    REQUIRE(pMember != nullptr);
    pMember->inventory.clear();
    pMember->equipment.mainHand = RegularWeaponId;
    pMember->equipmentRuntime.mainHand.hardened = true;

    MonsterSpecialAttackTestWorldRuntime world = {};
    world.actorInfo = OpenYAMM::Game::GameplayCombatActorInfo{
        .actorId = ActorId,
        .monsterLevel = 100,
        .attackBonus = 1000,
        .specialAttackKind = OpenYAMM::Game::MonsterSpecialAttackKind::BreakAny,
        .specialAttackLevel = 1,
        .displayName = "Item Breaker",
    };

    OpenYAMM::Game::GameplayCombatController controller = {};
    controller.recordMonsterMeleeImpact(
        ActorId,
        0,
        1000,
        OpenYAMM::Game::CombatDamageType::Physical,
        OpenYAMM::Game::GameplayActorAttackAbility::Attack2);

    OpenYAMM::Game::GameplayCombatController::PendingCombatEventContext context{party, &world, nullptr};
    controller.handleAndClearPendingCombatEvents(context);

    CHECK_FALSE(pMember->equipmentRuntime.mainHand.broken);
}

TEST_CASE("a solo run's weapon that auto-repair would mend is not broken by a monster")
{
    // MAW's auto-repair mends a broken item on its regeneration tick when the party's best Repair skill x mastery
    // reaches its repair difficulty. In a solo run such a held weapon does not break at all: breaking it would only
    // swap the arms to the other weapon until the tick (user, 2026-11-16). Outside a solo run, or without the skill,
    // it breaks as before.
    constexpr uint32_t ActorId = 83;
    constexpr uint32_t RegularWeaponId = 31;
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    const OpenYAMM::Game::ItemDefinition *pWeapon = gameData.itemTable.get(RegularWeaponId);
    REQUIRE(pWeapon != nullptr);
    REQUIRE(pWeapon->identifyRepairDifficulty <= 40);
    OpenYAMM::Game::RulesetOptions soloOptions;
    soloOptions.soloRun = true;
    OpenYAMM::Game::MawRules maw(soloOptions, OpenYAMM::Game::MawMapLevels{});

    const auto weaponBreaks = [&](bool solo, int repairLevel)
    {
        OpenYAMM::Game::Party party = makeMonsterSpecialAttackTestParty();
        party.setItemTable(&gameData.itemTable);
        party.setItemEnchantTables(&gameData.standardItemEnchantTable, &gameData.specialItemEnchantTable);
        party.setRules(&maw.gameRules());
        party.setSoloRun(solo);
        OpenYAMM::Game::Character *pMember = party.member(0);
        REQUIRE(pMember != nullptr);
        pMember->inventory.clear();
        pMember->equipment.mainHand = RegularWeaponId;
        if (repairLevel > 0)
        {
            pMember->skills["RepairItem"] = {"RepairItem", uint32_t(repairLevel), OpenYAMM::Game::SkillMastery::Grandmaster};
        }

        MonsterSpecialAttackTestWorldRuntime world = {};
        world.actorInfo = OpenYAMM::Game::GameplayCombatActorInfo{
            .actorId = ActorId,
            .monsterLevel = 100,
            .attackBonus = 1000,
            .specialAttackKind = OpenYAMM::Game::MonsterSpecialAttackKind::BreakWeapon,
            .specialAttackLevel = 1,
            .displayName = "Weapon Breaker",
        };
        OpenYAMM::Game::GameplayCombatController controller = {};
        controller.recordMonsterMeleeImpact(ActorId, 0, 1000, OpenYAMM::Game::CombatDamageType::Physical,
            OpenYAMM::Game::GameplayActorAttackAbility::Attack2);
        OpenYAMM::Game::GameplayCombatController::PendingCombatEventContext context{party, &world, nullptr};
        controller.handleAndClearPendingCombatEvents(context);
        return pMember->equipmentRuntime.mainHand.broken;
    };

    CHECK_FALSE(weaponBreaks(true, 10));
    CHECK(weaponBreaks(false, 10));
    CHECK(weaponBreaks(true, 0));
}

TEST_CASE("artifacts count as hardened")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    const OpenYAMM::Game::ItemDefinition *pArtifact = gameData.itemTable.get(500);
    const OpenYAMM::Game::ItemDefinition *pRegularWeapon = gameData.itemTable.get(1);
    REQUIRE(pArtifact != nullptr);
    REQUIRE(pRegularWeapon != nullptr);
    REQUIRE(OpenYAMM::Game::ItemRuntime::isArtifact(*pArtifact));

    CHECK(OpenYAMM::Game::ItemRuntime::isHardened(false, *pArtifact));
    CHECK_FALSE(OpenYAMM::Game::ItemRuntime::isHardened(false, *pRegularWeapon));
    CHECK(OpenYAMM::Game::ItemRuntime::isHardened(true, *pRegularWeapon));
}

TEST_CASE("break item candidates are regular equipment of every world's rows")
{
    // MM8 breaks its items 1-151 (weapons, armour, jewellery); the merged base's MM7 (803+) and MM6 (1603+) rows, which
    // most loot in MM6, MM7 and Xeen comes from, are regular equipment too. Wands, potions and artifacts are not.
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    const auto regular = [&](uint32_t itemId)
    {
        const OpenYAMM::Game::ItemDefinition *pItem = gameData.itemTable.get(itemId);
        REQUIRE(pItem != nullptr);
        return OpenYAMM::Game::ItemRuntime::isRegularEquipment(*pItem);
    };

    CHECK(regular(1));
    CHECK(regular(137));
    CHECK(regular(151));
    CHECK(regular(803));
    CHECK(regular(1603));
    CHECK_FALSE(regular(152));
    CHECK_FALSE(regular(222));
    CHECK_FALSE(regular(500));
}

TEST_CASE("monster break item breaks an MM6 row of the merged base")
{
    constexpr uint32_t ActorId = 83;
    constexpr uint32_t Mm6LongswordId = 1603;

    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();

    OpenYAMM::Game::Party party = makeMonsterSpecialAttackTestParty();
    party.setItemTable(&gameData.itemTable);
    party.setItemEnchantTables(&gameData.standardItemEnchantTable, &gameData.specialItemEnchantTable);

    OpenYAMM::Game::Character *pMember = party.member(0);
    REQUIRE(pMember != nullptr);
    pMember->inventory.clear();
    pMember->equipment.mainHand = Mm6LongswordId;

    MonsterSpecialAttackTestWorldRuntime world = {};
    world.actorInfo = OpenYAMM::Game::GameplayCombatActorInfo{
        .actorId = ActorId,
        .monsterLevel = 100,
        .attackBonus = 1000,
        .specialAttackKind = OpenYAMM::Game::MonsterSpecialAttackKind::BreakAny,
        .specialAttackLevel = 1,
        .displayName = "Item Breaker",
    };

    OpenYAMM::Game::GameplayCombatController controller = {};
    controller.recordMonsterMeleeImpact(ActorId, 0, 1000, OpenYAMM::Game::CombatDamageType::Physical,
        OpenYAMM::Game::GameplayActorAttackAbility::Attack2);
    OpenYAMM::Game::GameplayCombatController::PendingCombatEventContext context{party, &world, nullptr};
    controller.handleAndClearPendingCombatEvents(context);

    CHECK(pMember->equipmentRuntime.mainHand.broken);
}

TEST_CASE("dispel magic clears party and character buffs through shared party helper")
{
    OpenYAMM::Game::Party party = {};
    party.seed(createRegressionPartySeed());
    party.applyPartyBuff(
        OpenYAMM::Game::PartyBuffId::Haste,
        60.0f,
        0,
        OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::Haste),
        1,
        OpenYAMM::Game::SkillMastery::Expert,
        0);
    party.applyCharacterBuff(
        0,
        OpenYAMM::Game::CharacterBuffId::Bless,
        60.0f,
        5,
        OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::Bless),
        1,
        OpenYAMM::Game::SkillMastery::Expert,
        0);

    REQUIRE(party.hasDispellableBuffs());
    CHECK(party.clearDispellableBuffs());
    CHECK_FALSE(party.hasPartyBuff(OpenYAMM::Game::PartyBuffId::Haste));
    CHECK_FALSE(party.hasCharacterBuff(0, OpenYAMM::Game::CharacterBuffId::Bless));
    CHECK_FALSE(party.hasDispellableBuffs());
}

TEST_CASE("main-hand blaster shoots before bow and allows original zero minimum recovery")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Character member = makeRegressionPartyMember("Ariel", "Knight", "PC01-01", 1);
    member.equipment.mainHand = findFirstItemIdBySkillGroup(gameData.itemTable, "Blaster");
    member.equipment.bow = findFirstItemIdBySkillGroup(gameData.itemTable, "Bow");
    member.skills["Blaster"] = {"Blaster", 10, OpenYAMM::Game::SkillMastery::Grandmaster};
    member.attackRecoveryReductionTicks = 1000;
    REQUIRE(member.equipment.mainHand != 0);
    REQUIRE(member.equipment.bow != 0);

    const OpenYAMM::Game::CharacterAttackProfile profile =
        OpenYAMM::Game::GameMechanics::buildCharacterAttackProfile(
            member,
            &gameData.itemTable,
            &gameData.spellTable);
    std::mt19937 rng(7);
    const OpenYAMM::Game::CharacterAttackResult attack =
        OpenYAMM::Game::GameMechanics::resolveCharacterAttackAgainstArmorClass(
            member,
            &gameData.itemTable,
            &gameData.spellTable,
            10,
            1024.0f,
            rng);

    CHECK(profile.hasBlaster);
    CHECK(profile.hasBow);
    REQUIRE(profile.rangedAttackBonus.has_value());
    CHECK_EQ(profile.rangedSkillLevel, 10u);
    CHECK_EQ(profile.rangedSkillMastery, static_cast<uint32_t>(OpenYAMM::Game::SkillMastery::Grandmaster));
    CHECK(profile.rangedRecoverySeconds == doctest::Approx(0.0f));
    CHECK(attack.mode == OpenYAMM::Game::CharacterAttackMode::Blaster);
    CHECK(attack.damageType == OpenYAMM::Game::CombatDamageType::Irresistible);
    CHECK(attack.resolvesOnImpact);
    CHECK(attack.recoverySeconds == doctest::Approx(0.0f));
    CHECK(attack.attackSoundHook == "blaster_shot");
}

TEST_CASE("projectile targeting stays inside short actor collision heights")
{
    using namespace OpenYAMM::Game;
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    for (const bool indoor : {false, true})
    {
        for (const uint16_t height : std::array<uint16_t, 4>{20, 30, 50, 160})
        {
            CAPTURE(indoor);
            CAPTURE(height);
            Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
            Character *pCaster = party.member(0);
            REQUIRE(pCaster != nullptr);
            pCaster->skills["FireMagic"] = {"FireMagic", 5, SkillMastery::Expert};

            OpenYAMM::Tests::PartySpellTestWorldRuntime world;
            world.bindParty(&party);
            world.setIndoorMap(indoor);
            GameplayRuntimeActorState actor = {};
            actor.preciseX = 1024.0f;
            actor.preciseZ = 1223.79f;
            actor.height = height;
            actor.hostileToParty = true;
            const size_t actorIndex = world.addActor(actor);
            const float targetZ = actor.preciseZ + GameMechanics::actorTargetHeight(height);
            CHECK_GT(targetZ, actor.preciseZ);
            CHECK_LT(targetZ, actor.preciseZ + height);

            PartySpellCastRequest request = {};
            request.spellId = spellIdValue(SpellId::FireBolt);
            request.targetActorIndex = actorIndex;
            request.spendMana = false;
            request.applyRecovery = false;
            REQUIRE(PartySpellSystem::castSpell(party, world, gameData.spellTable, request).succeeded());
            REQUIRE_EQ(world.projectileRequests().size(), 1u);
            CHECK_EQ(world.projectileRequests().front().targetZ, targetZ);
            if (height == 160)
            {
                CHECK(targetZ == doctest::Approx(actor.preciseZ + 96.0f));
            }
        }
    }
}

TEST_CASE("the party aims at a 3D model shorter than its collision height")
{
    using OpenYAMM::Game::GameMechanics;
    // MM8's Bone Dragon: 450 tall, its model 166 (aimed at 270 before, above the whole model).
    CHECK(GameMechanics::actorTargetHeight(450, 0.0f, 166.0f) == doctest::Approx(99.6f));
    // A taller model keeps 60% of the collision height, which a shot must stay inside.
    CHECK(GameMechanics::actorTargetHeight(199, 0.0f, 1155.0f) == doctest::Approx(119.4f));
    // A model held up by its binding's z_offset (a wisp: 64 +- 31): 60% up the model itself.
    CHECK(GameMechanics::actorTargetHeight(160, 33.0f, 95.0f) == doctest::Approx(70.2f));
    // Below the feet counts from the feet; an unknown model keeps the collision height's rule.
    CHECK(GameMechanics::actorTargetHeight(300, -50.0f, 100.0f) == doctest::Approx(60.0f));
    CHECK(GameMechanics::actorTargetHeight(300, 0.0f, 0.0f) == doctest::Approx(180.0f));
}

TEST_CASE("a monster launches from its 3D model's body, not from the air above a shorter model (F4-R1)")
{
    using OpenYAMM::Game::GameMechanics;
    // MM6's Air Elemental C: 240 tall on a 148 model, launched at 168 outdoors before (0.7 x 240); 0.7 x 148 now.
    CHECK(GameMechanics::actorLaunchHeight(240, 0.7f, 148.0f) == doctest::Approx(103.6f));
    // Its A and B (168 tall): 118 before, the same 104 now.
    CHECK(GameMechanics::actorLaunchHeight(168, 0.7f, 148.0f) == doctest::Approx(103.6f));
    // MM7's Elemental Water A: 180 tall on a 177 model, 126 before.
    CHECK(GameMechanics::actorLaunchHeight(180, 0.7f, 177.0f) == doctest::Approx(123.9f));
    // Indoors, a spell at half the body: 0.5 x 148.
    CHECK(GameMechanics::actorLaunchHeight(240, 0.5f, 148.0f) == doctest::Approx(74.0f));
    // A taller model, a sprite (no model) or models off keep the collision height's rule.
    CHECK(GameMechanics::actorLaunchHeight(474, 0.7f, 524.0f) == doctest::Approx(331.8f));
    CHECK(GameMechanics::actorLaunchHeight(240, 0.7f, 0.0f) == doctest::Approx(168.0f));
}

TEST_CASE("a party shot blocked low on its target aims higher where the line is clear")
{
    using OpenYAMM::Game::GameMechanics;
    std::vector<float> tested;
    // A clear line to the target height: one test, that height (a 200-tall monster aimed at 120).
    const auto clearAbove = [&tested](float clearFrom)
    {
        return [&tested, clearFrom](float height)
        {
            tested.push_back(height);
            return height >= clearFrom;
        };
    };
    CHECK(GameMechanics::clearPartyShotAimHeight(120.0f, 200, clearAbove(0.0f)) == doctest::Approx(120.0f));
    CHECK_EQ(tested.size(), 1u);

    // A ridge in front of its legs: the lowest of the raised points (140, 160, 180) with a clear line.
    tested.clear();
    CHECK(GameMechanics::clearPartyShotAimHeight(120.0f, 200, clearAbove(150.0f)) == doctest::Approx(160.0f));
    CHECK_EQ(tested.size(), 3u);
    tested.clear();
    CHECK(GameMechanics::clearPartyShotAimHeight(120.0f, 200, clearAbove(171.0f)) == doctest::Approx(180.0f));
    CHECK_EQ(tested.size(), 4u);

    // Hidden to near its top: no line of sight, after at most four tests, never above 90% of its height.
    tested.clear();
    CHECK_FALSE(GameMechanics::clearPartyShotAimHeight(120.0f, 200, clearAbove(181.0f)).has_value());
    CHECK_EQ(tested.size(), 4u);
    CHECK(*std::max_element(tested.begin(), tested.end()) <= 180.0f);

    // A target height already at its top (a short model on a tall volume) is not raised.
    tested.clear();
    CHECK_FALSE(GameMechanics::clearPartyShotAimHeight(100.0f, 110, clearAbove(200.0f)).has_value());
    CHECK_EQ(tested.size(), 1u);
}

TEST_CASE("blaster attack tuning can add scaling skill damage and minimum recovery")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Character member = makeRegressionPartyMember("Ariel", "Knight", "PC01-01", 1);
    member.equipment.mainHand = findFirstItemIdBySkillGroup(gameData.itemTable, "Blaster");
    member.skills["Blaster"] = {"Blaster", 10, OpenYAMM::Game::SkillMastery::Master};
    member.attackRecoveryReductionTicks = 1000;
    REQUIRE(member.equipment.mainHand != 0);

    const OpenYAMM::Game::CharacterAttackProfile defaultProfile =
        OpenYAMM::Game::GameMechanics::buildCharacterAttackProfile(
            member,
            &gameData.itemTable,
            &gameData.spellTable);

    OpenYAMM::Game::CharacterAttackTuning attackTuning = {};
    attackTuning.blasterSkillScaling = OpenYAMM::Game::BlasterSkillScalingMode::ScalingDamage;
    attackTuning.blasterMinimumRecoveryTicks = 10;

    member.skills["Blaster"] = {"Blaster", 10, OpenYAMM::Game::SkillMastery::Expert};
    const OpenYAMM::Game::CharacterAttackProfile expertProfile =
        OpenYAMM::Game::GameMechanics::buildCharacterAttackProfile(
            member,
            &gameData.itemTable,
            &gameData.spellTable,
            attackTuning);

    CHECK_EQ(expertProfile.rangedMinDamage, defaultProfile.rangedMinDamage);
    CHECK_EQ(expertProfile.rangedMaxDamage, defaultProfile.rangedMaxDamage);

    member.skills["Blaster"] = {"Blaster", 10, OpenYAMM::Game::SkillMastery::Master};
    const OpenYAMM::Game::CharacterAttackProfile scalingProfile =
        OpenYAMM::Game::GameMechanics::buildCharacterAttackProfile(
            member,
            &gameData.itemTable,
            &gameData.spellTable,
            attackTuning);

    CHECK_EQ(scalingProfile.rangedMinDamage, defaultProfile.rangedMinDamage);
    CHECK_EQ(scalingProfile.rangedMaxDamage, defaultProfile.rangedMaxDamage);
    CHECK(scalingProfile.rangedRecoverySeconds == doctest::Approx(0.166667f));

    member.skills["Blaster"] = {"Blaster", 10, OpenYAMM::Game::SkillMastery::Grandmaster};
    const OpenYAMM::Game::CharacterAttackProfile grandmasterProfile =
        OpenYAMM::Game::GameMechanics::buildCharacterAttackProfile(
            member,
            &gameData.itemTable,
            &gameData.spellTable,
            attackTuning);

    CHECK_EQ(grandmasterProfile.rangedMinDamage, defaultProfile.rangedMinDamage + 10);
    CHECK_EQ(grandmasterProfile.rangedMaxDamage, defaultProfile.rangedMaxDamage + 10);
}

namespace
{
uint32_t findCommonItemIdBySkillGroup(const OpenYAMM::Game::ItemTable &itemTable, const std::string &skillGroup)
{
    for (const OpenYAMM::Game::ItemDefinition &entry : itemTable.entries())
    {
        if (entry.itemId != 0 && entry.skillGroup == skillGroup && entry.rarity == OpenYAMM::Game::ItemRarity::Common)
        {
            return entry.itemId;
        }
    }

    return 0;
}

OpenYAMM::Game::Party makeEnchantedWeaponParty(const OpenYAMM::Tests::RegressionGameData &gameData)
{
    OpenYAMM::Game::Party party = {};
    party.setItemTable(&gameData.itemTable);
    party.setItemEnchantTables(&gameData.standardItemEnchantTable, &gameData.specialItemEnchantTable);
    OpenYAMM::Game::PartySeed seed = {};
    OpenYAMM::Game::Character archer = makeRegressionPartyMember("Ariel", "Archer", "PC01-01", 1);
    archer.skills["Bow"] = {"Bow", 10, OpenYAMM::Game::SkillMastery::Master};
    archer.skills["Sword"] = {"Sword", 1, OpenYAMM::Game::SkillMastery::Normal};
    archer.equipment.mainHand = findCommonItemIdBySkillGroup(gameData.itemTable, "Sword");
    archer.equipment.bow = findCommonItemIdBySkillGroup(gameData.itemTable, "Bow");
    seed.members = {archer};
    party.seed(seed);
    return party;
}
}

TEST_CASE("a melee weapon's elemental enchantment does not reach arrows")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    const std::optional<uint16_t> infernosId =
        findSpecialEnchantId(gameData.specialItemEnchantTable, OpenYAMM::Game::SpecialItemEnchantKind::Infernos);
    REQUIRE(infernosId.has_value());
    OpenYAMM::Game::Party party = makeEnchantedWeaponParty(gameData);
    OpenYAMM::Game::Character &archer = *party.member(0);
    REQUIRE(archer.equipment.mainHand != 0);
    REQUIRE(archer.equipment.bow != 0);
    party.refreshDerivedState();

    const OpenYAMM::Game::CharacterAttackProfile plainProfile =
        OpenYAMM::Game::GameMechanics::buildCharacterAttackProfile(archer, &gameData.itemTable, &gameData.spellTable);
    const OpenYAMM::Game::CharacterSheetSummary plainSheet = OpenYAMM::Game::GameMechanics::buildCharacterSheetSummary(
        archer, &gameData.itemTable, &gameData.standardItemEnchantTable, &gameData.specialItemEnchantTable);

    // Fire Aura or an Infernos sword: the blow gains 3-18 fire, the arrow nothing.
    archer.equipmentRuntime.mainHand.specialEnchantId = *infernosId;
    party.refreshDerivedState();
    const OpenYAMM::Game::CharacterAttackProfile swordProfile =
        OpenYAMM::Game::GameMechanics::buildCharacterAttackProfile(archer, &gameData.itemTable, &gameData.spellTable);
    const OpenYAMM::Game::CharacterSheetSummary swordSheet = OpenYAMM::Game::GameMechanics::buildCharacterSheetSummary(
        archer, &gameData.itemTable, &gameData.standardItemEnchantTable, &gameData.specialItemEnchantTable);

    CHECK_EQ(swordProfile.rangedMinDamage, plainProfile.rangedMinDamage);
    CHECK_EQ(swordProfile.rangedMaxDamage, plainProfile.rangedMaxDamage);
    CHECK_EQ(swordSheet.combat.rangedDamageText, plainSheet.combat.rangedDamageText);
    CHECK_NE(swordSheet.combat.meleeDamageText, plainSheet.combat.meleeDamageText);
    CHECK_EQ(
        OpenYAMM::Game::ItemEnchantRuntime::characterAttackElementalDamageRange(
            archer,
            OpenYAMM::Game::CharacterAttackMode::Bow,
            &gameData.itemTable,
            &gameData.specialItemEnchantTable).maximum.total(),
        0);

    const OpenYAMM::Game::ElementalDamageRange meleeRange =
        OpenYAMM::Game::ItemEnchantRuntime::characterAttackElementalDamageRange(
            archer,
            OpenYAMM::Game::CharacterAttackMode::Melee,
            &gameData.itemTable,
            &gameData.specialItemEnchantTable);
    CHECK_EQ(meleeRange.minimum.fire, 3);
    CHECK_EQ(meleeRange.maximum.fire, 18);
}

TEST_CASE("Heroism adds to melee damage only")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Party party = makeEnchantedWeaponParty(gameData);
    party.refreshDerivedState();
    const OpenYAMM::Game::Character before = *party.member(0);

    party.applyPartyBuff(
        OpenYAMM::Game::PartyBuffId::Heroism, 3600.0f, 15, 51, 10, OpenYAMM::Game::SkillMastery::Master, 0);
    party.refreshDerivedState();
    const OpenYAMM::Game::Character &after = *party.member(0);

    CHECK_EQ(after.magicalBonuses.meleeDamage, before.magicalBonuses.meleeDamage + 15);
    CHECK_EQ(after.magicalBonuses.rangedDamage, before.magicalBonuses.rangedDamage);
    const OpenYAMM::Game::CharacterAttackProfile beforeProfile =
        OpenYAMM::Game::GameMechanics::buildCharacterAttackProfile(before, &gameData.itemTable, &gameData.spellTable);
    const OpenYAMM::Game::CharacterAttackProfile afterProfile =
        OpenYAMM::Game::GameMechanics::buildCharacterAttackProfile(after, &gameData.itemTable, &gameData.spellTable);
    CHECK_EQ(afterProfile.rangedMinDamage, beforeProfile.rangedMinDamage);
    CHECK_EQ(afterProfile.rangedMaxDamage, beforeProfile.rangedMaxDamage);
}

TEST_CASE("an arrow's bow enchantment rolls its range and is resisted by its element")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    const std::optional<uint16_t> infernosId =
        findSpecialEnchantId(gameData.specialItemEnchantTable, OpenYAMM::Game::SpecialItemEnchantKind::Infernos);
    REQUIRE(infernosId.has_value());
    OpenYAMM::Game::Party party = makeEnchantedWeaponParty(gameData);
    party.member(0)->equipmentRuntime.bow.specialEnchantId = *infernosId;
    party.refreshDerivedState();

    OpenYAMM::Game::GameplayProjectileService::ProjectileState arrow = {};
    arrow.sourceKind = OpenYAMM::Game::GameplayProjectileService::ProjectileState::SourceKind::Party;
    arrow.sourcePartyMemberIndex = 0;
    arrow.damageType = OpenYAMM::Game::CombatDamageType::Physical;

    const auto strike = [&](const OpenYAMM::Game::MonsterDamageResistances &resistances, uint32_t seed, int &fire)
    {
        std::mt19937 rng(seed);
        OpenYAMM::Game::PartyMissileSource source = {};
        source.pAttacker = party.member(0);
        source.pItemTable = &gameData.itemTable;
        source.resistances = resistances;
        OpenYAMM::Game::GameplayProjectileService::addPartyArrowElements(
            source, arrow, &party, &gameData.itemTable, rng);
        REQUIRE(source.weaponElements.has_value());
        fire = source.weaponElements->fire;
        return OpenYAMM::Game::resolveDamageToMonster(
            party.rules().combat,
            10,
            OpenYAMM::Game::CombatDamageType::Physical,
            resistances.physical,
            0,
            rng,
            {},
            {},
            source);
    };

    OpenYAMM::Game::MonsterDamageResistances fireImmune = {};
    fireImmune.fire = 200;
    OpenYAMM::Game::MonsterDamageResistances physicalImmune = {};
    physicalImmune.physical = 200;
    int lowest = 100;
    int highest = 0;

    for (uint32_t seed = 1; seed <= 200; ++seed)
    {
        int fire = 0;
        CHECK_EQ(strike(fireImmune, seed, fire), 10);
        CHECK(fire >= 3);
        CHECK(fire <= 18);
        CHECK_EQ(strike(physicalImmune, seed, fire), fire);
        lowest = std::min(lowest, fire);
        highest = std::max(highest, fire);
    }

    CHECK(lowest < 8);
    CHECK(highest > 13);
}

TEST_CASE("spell damage buffs do not increase blaster attack damage")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Character member = makeRegressionPartyMember("Ariel", "Knight", "PC01-01", 1);
    member.equipment.mainHand = findFirstItemIdBySkillGroup(gameData.itemTable, "Blaster");
    member.skills["Blaster"] = {"Blaster", 10, OpenYAMM::Game::SkillMastery::Grandmaster};
    REQUIRE(member.equipment.mainHand != 0);

    const OpenYAMM::Game::CharacterAttackProfile baseProfile =
        OpenYAMM::Game::GameMechanics::buildCharacterAttackProfile(
            member,
            &gameData.itemTable,
            &gameData.spellTable);
    const OpenYAMM::Game::CharacterSheetSummary baseSummary =
        OpenYAMM::Game::GameMechanics::buildCharacterSheetSummary(member, &gameData.itemTable);

    OpenYAMM::Game::Character buffedMember = member;
    buffedMember.magicalBonuses.might += 100;
    buffedMember.magicalBonuses.meleeDamage += 50;
    buffedMember.magicalBonuses.rangedDamage += 50;
    buffedMember.rangedWeaponDamageBonus += 18;

    const OpenYAMM::Game::CharacterAttackProfile buffedProfile =
        OpenYAMM::Game::GameMechanics::buildCharacterAttackProfile(
            buffedMember,
            &gameData.itemTable,
            &gameData.spellTable);
    const OpenYAMM::Game::CharacterSheetSummary buffedSummary =
        OpenYAMM::Game::GameMechanics::buildCharacterSheetSummary(buffedMember, &gameData.itemTable);

    CHECK_EQ(buffedProfile.rangedMinDamage, baseProfile.rangedMinDamage);
    CHECK_EQ(buffedProfile.rangedMaxDamage, baseProfile.rangedMaxDamage);
    CHECK_EQ(buffedSummary.combat.meleeDamageText, baseSummary.combat.meleeDamageText);
}

TEST_CASE("blaster damage bypasses monster resistance")
{
    const int damage = 137;
    std::mt19937 rng(11);

    CHECK_EQ(
        OpenYAMM::Game::GameMechanics::resolveMonsterIncomingDamage(
            damage,
            OpenYAMM::Game::CombatDamageType::Irresistible,
            0,
            200,
            rng),
        damage);
}

TEST_CASE("monster energy attack type parses as energy damage")
{
    CHECK(
        OpenYAMM::Game::GameMechanics::parseCombatDamageType("Ener")
        == OpenYAMM::Game::CombatDamageType::Energy);
    CHECK(
        OpenYAMM::Game::GameMechanics::parseCombatDamageType("Energy")
        == OpenYAMM::Game::CombatDamageType::Energy);
}

TEST_CASE("energy damage does not use earth resistance or immunity")
{
    OpenYAMM::Game::Character character = {};
    character.permanentImmunities.earth = true;

    std::mt19937 rng(13);

    CHECK_EQ(
        OpenYAMM::Game::GameMechanics::resolveCharacterIncomingDamage(
            character,
            nullptr,
            nullptr,
            nullptr,
            137,
            OpenYAMM::Game::CombatDamageType::Earth,
            rng),
        0);

    rng.seed(13);
    CHECK_EQ(
        OpenYAMM::Game::GameMechanics::resolveCharacterIncomingDamage(
            character,
            nullptr,
            nullptr,
            nullptr,
            137,
            OpenYAMM::Game::CombatDamageType::Energy,
            rng),
        137);
}

TEST_CASE("monster physical attack damage roll follows OE dice and bonus formula")
{
    std::mt19937 expectedRng(17);
    int expectedDamage = 2;
    std::uniform_int_distribution<int> distribution(1, 6);

    for (int rollIndex = 0; rollIndex < 3; ++rollIndex)
    {
        expectedDamage += distribution(expectedRng);
    }

    std::mt19937 rng(17);
    CHECK_EQ(OpenYAMM::Game::GameMechanics::rollMonsterAttackDamage(3, 6, 2, rng), expectedDamage);

    rng.seed(23);
    CHECK_EQ(OpenYAMM::Game::GameMechanics::rollMonsterAttackDamage(0, 0, 0, rng), 0);

    rng.seed(29);
    CHECK_EQ(OpenYAMM::Game::GameMechanics::rollMonsterAttackDamage(0, 6, -3, rng), -3);
}

TEST_CASE("monster hit chance follows OE armor class formula")
{
    constexpr int ArmorClass = 40;
    constexpr int MonsterLevel = 7;
    constexpr int AttackBonus = 13;
    constexpr int RollUpperBound = ArmorClass + 2 * MonsterLevel + 10;

    for (uint32_t seed = 1; seed <= 32; ++seed)
    {
        std::mt19937 expectedRng(seed);
        const int hitRoll = std::uniform_int_distribution<int>(1, RollUpperBound)(expectedRng);
        const bool expectedHit = hitRoll + AttackBonus > ArmorClass + 5;

        std::mt19937 rng(seed);
        CHECK_EQ(
            OpenYAMM::Game::GameMechanics::monsterAttackHitsArmorClass(
                ArmorClass,
                MonsterLevel,
                AttackBonus,
                rng),
            expectedHit);
    }
}

TEST_CASE("luck factors into incoming physical damage reduction but not monster hit chance")
{
    OpenYAMM::Game::Character character = {};
    character.luck = 100;

    bool sawPhysicalDamageReducedByLuck = false;

    for (uint32_t seed = 1; seed <= 128; ++seed)
    {
        std::mt19937 expectedRng(seed);
        int expectedDamage = 128;

        for (int rollIndex = 0; rollIndex < 4; ++rollIndex)
        {
            if (std::uniform_int_distribution<int>(0, 40)(expectedRng) < 30)
            {
                break;
            }

            expectedDamage /= 2;
        }

        std::mt19937 rng(seed);
        CHECK_EQ(
            OpenYAMM::Game::GameMechanics::resolveCharacterIncomingDamage(
                character,
                nullptr,
                nullptr,
                nullptr,
                128,
                OpenYAMM::Game::CombatDamageType::Physical,
                rng),
            expectedDamage);

        if (expectedDamage < 128)
        {
            sawPhysicalDamageReducedByLuck = true;
        }
    }

    CHECK(sawPhysicalDamageReducedByLuck);

    constexpr int ArmorClass = 40;
    constexpr int MonsterLevel = 7;
    constexpr int AttackBonus = 13;
    constexpr int RollUpperBound = ArmorClass + 2 * MonsterLevel + 10;

    std::mt19937 expectedRng(61);
    const int hitRoll = std::uniform_int_distribution<int>(1, RollUpperBound)(expectedRng);
    const bool expectedHit = hitRoll + AttackBonus > ArmorClass + 5;

    std::mt19937 rng(61);
    CHECK_EQ(
        OpenYAMM::Game::GameMechanics::monsterAttackHitsArmorClass(
            ArmorClass,
            MonsterLevel,
            AttackBonus,
            rng),
        expectedHit);
}

TEST_CASE("shielded physical projectile damage uses OE truncating halving")
{
    CHECK_EQ(OpenYAMM::Game::GameMechanics::resolveShieldedPhysicalProjectileDamage(0), 0);
    CHECK_EQ(OpenYAMM::Game::GameMechanics::resolveShieldedPhysicalProjectileDamage(1), 0);
    CHECK_EQ(OpenYAMM::Game::GameMechanics::resolveShieldedPhysicalProjectileDamage(3), 1);
    CHECK_EQ(OpenYAMM::Game::GameMechanics::resolveShieldedPhysicalProjectileDamage(10), 5);
}

TEST_CASE("dragon character normal attack uses dragon ability firebolt profile")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Character member = makeRegressionPartyMember("Duroth", "Dragon", "PC13-01", 13);
    member.skills["DragonAbility"] = {"DragonAbility", 9, OpenYAMM::Game::SkillMastery::Master};
    member.equipment.mainHand = 152;
    member.equipmentRuntime.mainHand.currentCharges = 3;
    member.equipmentRuntime.mainHand.maxCharges = 3;
    member.equipment.bow = findFirstItemIdBySkillGroup(gameData.itemTable, "Bow");

    const OpenYAMM::Game::CharacterAttackProfile profile =
        OpenYAMM::Game::GameMechanics::buildCharacterAttackProfile(
            member,
            &gameData.itemTable,
            &gameData.spellTable);
    std::mt19937 rng(7);
    const OpenYAMM::Game::CharacterAttackResult attack =
        OpenYAMM::Game::GameMechanics::resolveCharacterAttackAgainstArmorClass(
            member,
            &gameData.itemTable,
            &gameData.spellTable,
            100,
            1024.0f,
            rng);

    CHECK(profile.hasDragonBreath);
    CHECK_EQ(profile.rangedAttackBonus, 9);
    CHECK_EQ(profile.rangedMinDamage, 9);
    CHECK_EQ(profile.rangedMaxDamage, 90);
    CHECK_EQ(
        profile.rangedSpellId,
        OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::FireBolt));
    CHECK(attack.mode == OpenYAMM::Game::CharacterAttackMode::DragonBreath);
    CHECK(attack.resolvesOnImpact);
    CHECK(attack.hit);
    CHECK(attack.damageType == OpenYAMM::Game::CombatDamageType::Irresistible);
    CHECK_EQ(
        attack.spellId,
        OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::FireBolt));
    CHECK(attack.attackBonus == 9);
    CHECK(attack.damage >= 9);
    CHECK(attack.damage <= 90);
}

TEST_CASE("starting dragon ability deals one to ten damage")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Character member = makeRegressionPartyMember("Duroth", "Dragon", "PC13-01", 13);
    member.skills["DragonAbility"] = {"DragonAbility", 1, OpenYAMM::Game::SkillMastery::Normal};

    const OpenYAMM::Game::CharacterAttackProfile profile =
        OpenYAMM::Game::GameMechanics::buildCharacterAttackProfile(
            member,
            &gameData.itemTable,
            &gameData.spellTable);

    CHECK(profile.hasDragonBreath);
    CHECK_EQ(profile.rangedAttackBonus, 1);
    CHECK_EQ(profile.rangedMinDamage, 1);
    CHECK_EQ(profile.rangedMaxDamage, 10);
}

TEST_CASE("dragon breath ranged recovery uses dragon breath spell data")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Character member = makeRegressionPartyMember("Duroth", "Dragon", "PC13-01", 13);
    member.skills["DragonAbility"] = {"DragonAbility", 9, OpenYAMM::Game::SkillMastery::Master};

    const OpenYAMM::Game::CharacterAttackProfile profile =
        OpenYAMM::Game::GameMechanics::buildCharacterAttackProfile(
            member,
            &gameData.itemTable,
            &gameData.spellTable);

    CHECK(profile.hasDragonBreath);
    CHECK(profile.rangedRecoverySeconds == doctest::Approx(2.0f));
}

TEST_CASE("equipped wand charge consumption decrements to empty and then stops")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::PartySeed seed = {};
    seed.members.push_back(makeRegressionPartyMember("Ariel", "Knight", "PC01-01", 1));

    OpenYAMM::Game::Party party = {};
    party.setItemTable(&gameData.itemTable);
    party.seed(seed);

    OpenYAMM::Game::Character *pMember = party.member(0);
    REQUIRE(pMember != nullptr);
    pMember->equipment.mainHand = 152;
    pMember->equipmentRuntime.mainHand.currentCharges = 2;
    pMember->equipmentRuntime.mainHand.maxCharges = 2;

    CHECK(party.consumeEquippedWandCharge(0));
    CHECK_EQ(pMember->equipmentRuntime.mainHand.currentCharges, 1u);
    CHECK(party.consumeEquippedWandCharge(0));
    CHECK_EQ(pMember->equipmentRuntime.mainHand.currentCharges, 0u);
    CHECK_FALSE(party.consumeEquippedWandCharge(0));
}

TEST_CASE("inventory mixing creates reagent potion in target bottle")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::PartySeed seed = {};
    seed.members.push_back(makeRegressionPartyMember("Ariel", "Knight", "PC01-01", 1));

    OpenYAMM::Game::Party party = {};
    party.setItemTable(&gameData.itemTable);
    party.seed(seed);

    OpenYAMM::Game::Character *pMember = party.member(0);
    REQUIRE(pMember != nullptr);
    pMember->skills["Alchemy"] = {"Alchemy", 2, OpenYAMM::Game::SkillMastery::Normal};

    OpenYAMM::Game::InventoryItem bottle = {};
    bottle.objectDescriptionId = 220;
    REQUIRE(pMember->addInventoryItemAt(bottle, 0, 0));

    OpenYAMM::Game::InventoryItem heldReagent = {};
    heldReagent.objectDescriptionId = 200;

    const OpenYAMM::Game::InventoryItemMixResult result =
        OpenYAMM::Game::InventoryItemMixingRuntime::tryApplyHeldItemToInventoryItem(
            party,
            0,
            heldReagent,
            0,
            0,
            gameData.itemTable,
            gameData.potionMixingTable,
            gameData.mergedPotionSettingTable,
            gameData.mergedReagentSettingTable);

    REQUIRE(result.handled);
    CHECK(result.success);
    CHECK(result.heldItemConsumed);

    const OpenYAMM::Game::InventoryItem *pMixedPotion = pMember->inventoryItemAt(0, 0);
    REQUIRE(pMixedPotion != nullptr);
    CHECK_EQ(pMixedPotion->objectDescriptionId, 222u);
    CHECK_EQ(pMixedPotion->standardEnchantPower, 3u);

    // It takes the potion's size in the grid, not the bottle's (OY-240).
    const OpenYAMM::Game::ItemDefinition *pPotion = gameData.itemTable.get(222);
    REQUIRE(pPotion != nullptr);
    CHECK_EQ(pMixedPotion->width, std::max<uint8_t>(1, pPotion->inventoryWidth));
    CHECK_EQ(pMixedPotion->height, std::max<uint8_t>(1, pPotion->inventoryHeight));
}

TEST_CASE("inventory mixing creates reagent potion when held bottle is used on reagent")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::PartySeed seed = {};
    seed.members.push_back(makeRegressionPartyMember("Ariel", "Knight", "PC01-01", 1));

    OpenYAMM::Game::Party party = {};
    party.setItemTable(&gameData.itemTable);
    party.seed(seed);

    OpenYAMM::Game::Character *pMember = party.member(0);
    REQUIRE(pMember != nullptr);
    pMember->skills["Alchemy"] = {"Alchemy", 2, OpenYAMM::Game::SkillMastery::Normal};

    OpenYAMM::Game::InventoryItem reagent = {};
    reagent.objectDescriptionId = 200;
    REQUIRE(pMember->addInventoryItemAt(reagent, 0, 0));

    OpenYAMM::Game::InventoryItem heldBottle = {};
    heldBottle.objectDescriptionId = 220;

    const OpenYAMM::Game::InventoryItemMixResult result =
        OpenYAMM::Game::InventoryItemMixingRuntime::tryApplyHeldItemToInventoryItem(
            party,
            0,
            heldBottle,
            0,
            0,
            gameData.itemTable,
            gameData.potionMixingTable,
            gameData.mergedPotionSettingTable,
            gameData.mergedReagentSettingTable,
            &gameData.potionNoteTable);

    REQUIRE(result.handled);
    CHECK(result.success);
    CHECK(result.heldItemConsumed);
    CHECK(result.targetItemRemoved);

    // The potion goes to the hand at a potion's size: the reagent's one-cell slot cannot hold it.
    CHECK(pMember->inventoryItemAt(0, 0) == nullptr);
    REQUIRE(result.heldItemReplacement.has_value());
    const OpenYAMM::Game::InventoryItem &mixedPotion = *result.heldItemReplacement;
    CHECK_EQ(mixedPotion.objectDescriptionId, 222u);
    CHECK_EQ(mixedPotion.standardEnchantPower, 3u);
    CHECK_EQ(mixedPotion.width, 1u);
    CHECK_EQ(mixedPotion.height, 2u);
}

TEST_CASE("inventory mixing accepts merged reagent item ids")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::PartySeed seed = {};
    seed.members.push_back(makeRegressionPartyMember("Ariel", "Knight", "PC01-01", 1));

    OpenYAMM::Game::Party party = {};
    party.setItemTable(&gameData.itemTable);
    party.seed(seed);

    OpenYAMM::Game::Character *pMember = party.member(0);
    REQUIRE(pMember != nullptr);
    pMember->skills["Alchemy"] = {"Alchemy", 2, OpenYAMM::Game::SkillMastery::Normal};

    OpenYAMM::Game::InventoryItem bottle = {};
    bottle.objectDescriptionId = 220;
    REQUIRE(pMember->addInventoryItemAt(bottle, 0, 0));

    OpenYAMM::Game::InventoryItem heldReagent = {};
    heldReagent.objectDescriptionId = 1002;

    const OpenYAMM::Game::InventoryItemMixResult result =
        OpenYAMM::Game::InventoryItemMixingRuntime::tryApplyHeldItemToInventoryItem(
            party,
            0,
            heldReagent,
            0,
            0,
            gameData.itemTable,
            gameData.potionMixingTable,
            gameData.mergedPotionSettingTable,
            gameData.mergedReagentSettingTable);

    REQUIRE(result.handled);
    CHECK(result.success);
    CHECK(result.heldItemConsumed);

    const OpenYAMM::Game::InventoryItem *pMixedPotion = pMember->inventoryItemAt(0, 0);
    REQUIRE(pMixedPotion != nullptr);
    CHECK_EQ(pMixedPotion->objectDescriptionId, 222u);
    CHECK_EQ(pMixedPotion->standardEnchantPower, 3u);
}

TEST_CASE("inventory mixing combines valid potions and returns an empty bottle")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::PartySeed seed = {};
    seed.members.push_back(makeRegressionPartyMember("Ariel", "Knight", "PC01-01", 1));

    OpenYAMM::Game::Party party = {};
    party.setItemTable(&gameData.itemTable);
    party.seed(seed);

    OpenYAMM::Game::Character *pMember = party.member(0);
    REQUIRE(pMember != nullptr);
    pMember->skills["Alchemy"] = {"Alchemy", 2, OpenYAMM::Game::SkillMastery::Expert};

    OpenYAMM::Game::InventoryItem targetPotion = {};
    targetPotion.objectDescriptionId = 223;
    targetPotion.standardEnchantPower = 20;
    REQUIRE(pMember->addInventoryItemAt(targetPotion, 0, 0));

    OpenYAMM::Game::InventoryItem heldPotion = {};
    heldPotion.objectDescriptionId = 222;
    heldPotion.standardEnchantPower = 10;

    const OpenYAMM::Game::InventoryItemMixResult result =
        OpenYAMM::Game::InventoryItemMixingRuntime::tryApplyHeldItemToInventoryItem(
            party,
            0,
            heldPotion,
            0,
            0,
            gameData.itemTable,
            gameData.potionMixingTable,
            gameData.mergedPotionSettingTable,
            gameData.mergedReagentSettingTable,
            &gameData.potionNoteTable);

    REQUIRE(result.handled);
    CHECK(result.success);
    CHECK(result.heldItemConsumed);
    CHECK_FALSE(result.heldItemReplacement.has_value());
    CHECK_EQ(result.unlockedAutonoteId, 33u);

    const OpenYAMM::Game::InventoryItem *pMixedPotion = pMember->inventoryItemAt(0, 0);
    REQUIRE(pMixedPotion != nullptr);
    CHECK_EQ(pMixedPotion->objectDescriptionId, 226u);
    CHECK_EQ(pMixedPotion->standardEnchantPower, 15u);
    const bool hasReturnedBottle =
        pMember->inventoryItemAt(1, 0) != nullptr
        || pMember->inventoryItemAt(0, 1) != nullptr;
    CHECK(hasReturnedBottle);
}

TEST_CASE("inventory mixing invalid potion combination consumes both items")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::PartySeed seed = {};
    seed.members.push_back(makeRegressionPartyMember("Ariel", "Knight", "PC01-01", 1));

    OpenYAMM::Game::Party party = {};
    party.setItemTable(&gameData.itemTable);
    party.seed(seed);

    OpenYAMM::Game::Character *pMember = party.member(0);
    REQUIRE(pMember != nullptr);

    OpenYAMM::Game::InventoryItem targetPotion = {};
    targetPotion.objectDescriptionId = 226;
    REQUIRE(pMember->addInventoryItemAt(targetPotion, 0, 0));

    OpenYAMM::Game::InventoryItem heldPotion = {};
    heldPotion.objectDescriptionId = 240;

    const OpenYAMM::Game::InventoryItemMixResult result =
        OpenYAMM::Game::InventoryItemMixingRuntime::tryApplyHeldItemToInventoryItem(
            party,
            0,
            heldPotion,
            0,
            0,
            gameData.itemTable,
            gameData.potionMixingTable,
            gameData.mergedPotionSettingTable,
            gameData.mergedReagentSettingTable);

    REQUIRE(result.handled);
    CHECK_FALSE(result.success);
    CHECK(result.heldItemConsumed);
    CHECK(result.targetItemRemoved);
    CHECK_EQ(result.failureDamageLevel, 3u);
    CHECK(pMember->inventoryItemAt(0, 0) == nullptr);
}

namespace
{
OpenYAMM::Game::InventoryItemMixResult applyHeldPotion(
    const OpenYAMM::Tests::RegressionGameData &gameData,
    OpenYAMM::Game::Party &party,
    OpenYAMM::Game::InventoryItem &heldPotion)
{
    return OpenYAMM::Game::InventoryItemMixingRuntime::tryApplyHeldItemToInventoryItem(
        party,
        0,
        heldPotion,
        0,
        0,
        gameData.itemTable,
        gameData.potionMixingTable,
        gameData.mergedPotionSettingTable,
        gameData.mergedReagentSettingTable);
}
}

TEST_CASE("harden item potion hardens a weapon once")
{
    constexpr uint32_t HardenItemPotionId = 236;
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::PartySeed seed = {};
    seed.members.push_back(makeRegressionPartyMember("Ariel", "Knight", "PC01-01", 1));

    OpenYAMM::Game::Party party = {};
    party.setItemTable(&gameData.itemTable);
    party.seed(seed);

    OpenYAMM::Game::Character *pMember = party.member(0);
    REQUIRE(pMember != nullptr);
    pMember->inventory.clear();
    REQUIRE(pMember->addInventoryItemAt(makeTestInventoryItem(1), 0, 0));

    OpenYAMM::Game::InventoryItem heldPotion = makeTestInventoryItem(HardenItemPotionId);
    const OpenYAMM::Game::InventoryItemMixResult result = applyHeldPotion(gameData, party, heldPotion);

    REQUIRE(result.handled);
    CHECK(result.success);
    CHECK(result.heldItemConsumed);
    CHECK_EQ(result.action, OpenYAMM::Game::InventoryItemMixAction::HardenPotion);

    const OpenYAMM::Game::InventoryItem *pWeapon = pMember->inventoryItemAt(0, 0);
    REQUIRE(pWeapon != nullptr);
    CHECK(pWeapon->hardened);

    const OpenYAMM::Game::InventoryItemMixResult repeatResult = applyHeldPotion(gameData, party, heldPotion);
    REQUIRE(repeatResult.handled);
    CHECK_FALSE(repeatResult.success);
    CHECK_FALSE(repeatResult.heldItemConsumed);
}

TEST_CASE("harden item potion takes artifacts and refuses broken items and reagents")
{
    constexpr uint32_t HardenItemPotionId = 236;
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::PartySeed seed = {};
    seed.members.push_back(makeRegressionPartyMember("Ariel", "Knight", "PC01-01", 1));

    OpenYAMM::Game::Party party = {};
    party.setItemTable(&gameData.itemTable);
    party.seed(seed);

    OpenYAMM::Game::Character *pMember = party.member(0);
    REQUIRE(pMember != nullptr);

    {
        pMember->inventory.clear();
        REQUIRE(pMember->addInventoryItemAt(makeTestInventoryItem(500), 0, 0));
        OpenYAMM::Game::InventoryItem heldPotion = makeTestInventoryItem(HardenItemPotionId);
        const OpenYAMM::Game::InventoryItemMixResult result = applyHeldPotion(gameData, party, heldPotion);
        CHECK(result.handled);
        CHECK(result.success);
        CHECK(result.heldItemConsumed);
        CHECK(pMember->inventoryItemAt(0, 0)->hardened);
    }

    {
        pMember->inventory.clear();
        OpenYAMM::Game::InventoryItem brokenWeapon = makeTestInventoryItem(1);
        brokenWeapon.broken = true;
        REQUIRE(pMember->addInventoryItemAt(brokenWeapon, 0, 0));
        OpenYAMM::Game::InventoryItem heldPotion = makeTestInventoryItem(HardenItemPotionId);
        const OpenYAMM::Game::InventoryItemMixResult result = applyHeldPotion(gameData, party, heldPotion);
        CHECK(result.handled);
        CHECK_FALSE(result.success);
        CHECK_FALSE(pMember->inventoryItemAt(0, 0)->hardened);
    }

    {
        pMember->inventory.clear();
        REQUIRE(pMember->addInventoryItemAt(makeTestInventoryItem(200), 0, 0));
        OpenYAMM::Game::InventoryItem heldPotion = makeTestInventoryItem(HardenItemPotionId);
        const OpenYAMM::Game::InventoryItemMixResult result = applyHeldPotion(gameData, party, heldPotion);
        CHECK_FALSE(result.handled);
        CHECK_FALSE(pMember->inventoryItemAt(0, 0)->hardened);
    }
}

TEST_CASE("potions for equipment work on worn items")
{
    using namespace OpenYAMM::Game;
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    PartySeed seed = {};
    seed.members.push_back(makeRegressionPartyMember("Ariel", "Knight", "PC01-01", 1));
    Party party = {};
    party.setItemTable(&gameData.itemTable);
    party.setItemEnchantTables(&gameData.standardItemEnchantTable, &gameData.specialItemEnchantTable);
    party.seed(seed);
    Character *pMember = party.member(0);
    REQUIRE(pMember != nullptr);

    const auto wear = [&](uint32_t itemId)
    {
        pMember->equipment.mainHand = itemId;
        pMember->equipmentRuntime.mainHand = {};
    };
    const auto pour = [&](uint32_t potionId, uint16_t power = 4)
    {
        InventoryItem potion = makeTestInventoryItem(potionId);
        potion.standardEnchantPower = power;
        return InventoryItemMixingRuntime::tryApplyHeldItemToEquippedItem(
            party, 0, potion, EquipmentSlot::MainHand, gameData.itemTable, gameData.mergedPotionSettingTable);
    };
    const EquippedItemRuntimeState &worn = pMember->equipmentRuntime.mainHand;

    // Harden Item (236): a plain weapon once, an artifact, never a broken item; a refusal keeps the potion.
    for (const uint32_t itemId : {1u, 500u})
    {
        CAPTURE(itemId);
        wear(itemId);
        InventoryItemMixResult result = pour(236);
        CHECK(result.success);
        CHECK(result.heldItemConsumed);
        CHECK(worn.hardened);
        CHECK(party.equippedItem(0, EquipmentSlot::MainHand)->hardened);
        result = pour(236);
        CHECK(result.handled);
        CHECK_FALSE(result.heldItemConsumed);
    }

    wear(1);
    pMember->equipmentRuntime.mainHand.broken = true;
    CHECK_FALSE(pour(236).heldItemConsumed);
    CHECK_FALSE(worn.hardened);

    // A weapon potion on a plain weapon, not on an artifact.
    wear(1);
    CHECK(pour(246).success);
    CHECK_EQ(worn.specialEnchantId, gameData.specialItemEnchantTable.findId(SpecialItemEnchantKind::Flame));
    CHECK(worn.temporaryBonusRemainingSeconds == doctest::Approx(4.0f * 30.0f * 60.0f));
    wear(500);
    CHECK_FALSE(pour(246).success);

    // Recharge Item (233) on a wand (152).
    wear(152);
    pMember->equipmentRuntime.mainHand.maxCharges = 20;
    CHECK(pour(233, 30).success);
    const uint16_t recharged = InventoryItemMixingRuntime::calculatePotionRechargeCharges(20, 0, 30);
    CHECK_GT(recharged, 0);
    CHECK_EQ(worn.currentCharges, recharged);
    CHECK_EQ(worn.maxCharges, recharged);

    // A drinkable potion and an empty slot are left to the other uses of the click.
    CHECK_FALSE(pour(222).handled);
    wear(0);
    CHECK_FALSE(pour(236).handled);
}

TEST_CASE("weapon potions add a timed special enchantment to plain weapons only")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::PartySeed seed = {};
    seed.members.push_back(makeRegressionPartyMember("Ariel", "Knight", "PC01-01", 1));

    OpenYAMM::Game::Party party = {};
    party.setItemTable(&gameData.itemTable);
    party.setItemEnchantTables(&gameData.standardItemEnchantTable, &gameData.specialItemEnchantTable);
    party.seed(seed);

    OpenYAMM::Game::Character *pMember = party.member(0);
    REQUIRE(pMember != nullptr);

    const std::array<std::pair<uint32_t, OpenYAMM::Game::SpecialItemEnchantKind>, 6> potions = {{
        {246, OpenYAMM::Game::SpecialItemEnchantKind::Flame},
        {247, OpenYAMM::Game::SpecialItemEnchantKind::Frost},
        {248, OpenYAMM::Game::SpecialItemEnchantKind::Poison},
        {249, OpenYAMM::Game::SpecialItemEnchantKind::Sparks},
        {250, OpenYAMM::Game::SpecialItemEnchantKind::Swift},
        {263, OpenYAMM::Game::SpecialItemEnchantKind::DragonSlaying},
    }};

    for (const auto &[potionId, enchantKind] : potions)
    {
        CAPTURE(potionId);
        pMember->inventory.clear();
        REQUIRE(pMember->addInventoryItemAt(makeTestInventoryItem(1), 0, 0));

        OpenYAMM::Game::InventoryItem heldPotion = makeTestInventoryItem(potionId);
        heldPotion.standardEnchantPower = 4;
        const OpenYAMM::Game::InventoryItemMixResult result = applyHeldPotion(gameData, party, heldPotion);

        REQUIRE(result.handled);
        CHECK(result.success);
        CHECK(result.heldItemConsumed);
        CHECK_EQ(result.action, OpenYAMM::Game::InventoryItemMixAction::WeaponEnchantPotion);

        const OpenYAMM::Game::InventoryItem *pWeapon = pMember->inventoryItemAt(0, 0);
        REQUIRE(pWeapon != nullptr);
        CHECK_EQ(pWeapon->specialEnchantId, gameData.specialItemEnchantTable.findId(enchantKind));
        CHECK_NE(pWeapon->specialEnchantId, 0);
        CHECK_EQ(pWeapon->temporaryBonusRemainingSeconds, doctest::Approx(4.0f * 30.0f * 60.0f));

        // A second potion on the now enchanted weapon is refused and kept.
        OpenYAMM::Game::InventoryItem secondPotion = makeTestInventoryItem(potionId);
        const OpenYAMM::Game::InventoryItemMixResult repeatResult = applyHeldPotion(gameData, party, secondPotion);
        REQUIRE(repeatResult.handled);
        CHECK_FALSE(repeatResult.success);
        CHECK_FALSE(repeatResult.heldItemConsumed);
    }

    for (const uint32_t refusedTargetId : {109u, 500u})
    {
        CAPTURE(refusedTargetId);
        pMember->inventory.clear();
        REQUIRE(pMember->addInventoryItemAt(makeTestInventoryItem(refusedTargetId), 0, 0));

        OpenYAMM::Game::InventoryItem heldPotion = makeTestInventoryItem(246);
        heldPotion.standardEnchantPower = 4;
        const OpenYAMM::Game::InventoryItemMixResult result = applyHeldPotion(gameData, party, heldPotion);

        REQUIRE(result.handled);
        CHECK_FALSE(result.success);
        CHECK_FALSE(result.heldItemConsumed);
        CHECK_EQ(pMember->inventoryItemAt(0, 0)->temporaryBonusRemainingSeconds, 0.0f);
    }
}

TEST_CASE("hardened item flag survives save round trip")
{
    OpenYAMM::Game::Party party = {};
    party.seed(createRegressionPartySeed());

    OpenYAMM::Game::Character *pMember = party.member(0);
    REQUIRE(pMember != nullptr);
    pMember->inventory.clear();
    OpenYAMM::Game::InventoryItem hardenedItem = makeTestInventoryItem(1);
    hardenedItem.hardened = true;
    REQUIRE(pMember->addInventoryItemAt(hardenedItem, 0, 0));
    pMember->equipment.mainHand = 31;
    pMember->equipmentRuntime.mainHand.hardened = true;

    OpenYAMM::Game::GameSaveData saveData = {};
    saveData.mapFileName = "hardened_items.odm";
    saveData.party = party.snapshot();

    const std::filesystem::path savePath =
        OpenYAMM::Tests::processTempPath("openyamm_hardened_items_roundtrip.oysav");
    std::string error;
    REQUIRE(OpenYAMM::Game::saveGameDataToPath(savePath, saveData, error));

    const std::optional<OpenYAMM::Game::GameSaveData> loaded =
        OpenYAMM::Game::loadGameDataFromPath(savePath, error);
    std::filesystem::remove(savePath);

    REQUIRE(loaded.has_value());
    REQUIRE_FALSE(loaded->party.members.empty());
    REQUIRE_FALSE(loaded->party.members[0].inventory.empty());
    CHECK(loaded->party.members[0].inventory[0].hardened);
    CHECK(loaded->party.members[0].equipmentRuntime.mainHand.hardened);
}

TEST_CASE("potion mixing table uses merged potion matrix columns")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();

    CHECK_EQ(gameData.potionMixingTable.combinationCount(), 4900u);

    const std::optional<OpenYAMM::Game::PotionMixingTable::PotionCombination> stoneToFleshWithMagic =
        gameData.potionMixingTable.potionCombination(262, 223);
    REQUIRE(stoneToFleshWithMagic.has_value());
    CHECK_EQ(stoneToFleshWithMagic->resultItemId, 806u);

    const std::optional<OpenYAMM::Game::PotionMixingTable::PotionCombination> strangeSelf =
        gameData.potionMixingTable.potionCombination(806, 806);
    REQUIRE(strangeSelf.has_value());
    CHECK(strangeSelf->noMix);
}

TEST_CASE("potion note table maps successful mixes to autonotes")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();

    CHECK_GT(gameData.potionNoteTable.entryCount(), 100u);

    const std::optional<uint32_t> redBlueNote = gameData.potionNoteTable.autonoteIdForMix(223u, 222u);
    REQUIRE(redBlueNote.has_value());
    CHECK_EQ(*redBlueNote, 33u);

    CHECK_FALSE(gameData.potionNoteTable.autonoteIdForMix(222u, 222u).has_value());
}

TEST_CASE("potion explosion level two damages the member and breaks one regular item")
{
    OpenYAMM::Game::PartySeed seed = {};
    seed.members.push_back(makeRegressionPartyMember("Ariel", "Knight", "PC01-01", 1));

    OpenYAMM::Game::Party party = {};
    party.seed(seed);

    OpenYAMM::Game::Character *pMember = party.member(0);
    REQUIRE(pMember != nullptr);
    pMember->health = 500;
    pMember->maxHealth = 500;

    OpenYAMM::Game::InventoryItem regularItem = {};
    regularItem.objectDescriptionId = 109;
    REQUIRE(pMember->addInventoryItemAt(regularItem, 0, 0));

    OpenYAMM::Game::InventoryItem potionItem = {};
    potionItem.objectDescriptionId = 222;
    REQUIRE(pMember->addInventoryItemAt(potionItem, 1, 0));

    REQUIRE(party.applyPotionExplosionToMember(0, 2));

    CHECK(pMember->health >= 400);
    CHECK(pMember->health <= 470);

    const OpenYAMM::Game::InventoryItem *pRegularItem = pMember->inventoryItemAt(0, 0);
    REQUIRE(pRegularItem != nullptr);
    CHECK(pRegularItem->broken);

    const OpenYAMM::Game::InventoryItem *pPotionItem = pMember->inventoryItemAt(1, 0);
    REQUIRE(pPotionItem != nullptr);
    CHECK_FALSE(pPotionItem->broken);
}

TEST_CASE("potion explosion does not break hardened items")
{
    OpenYAMM::Game::PartySeed seed = {};
    seed.members.push_back(makeRegressionPartyMember("Ariel", "Knight", "PC01-01", 1));

    OpenYAMM::Game::Party party = {};
    party.seed(seed);

    OpenYAMM::Game::Character *pMember = party.member(0);
    REQUIRE(pMember != nullptr);
    pMember->health = 500;
    pMember->maxHealth = 500;

    OpenYAMM::Game::InventoryItem hardenedItem = {};
    hardenedItem.objectDescriptionId = 109;
    hardenedItem.hardened = true;
    REQUIRE(pMember->addInventoryItemAt(hardenedItem, 0, 0));

    REQUIRE(party.applyPotionExplosionToMember(0, 3));

    const OpenYAMM::Game::InventoryItem *pHardenedItem = pMember->inventoryItemAt(0, 0);
    REQUIRE(pHardenedItem != nullptr);
    CHECK_FALSE(pHardenedItem->broken);
}

TEST_CASE("potion explosion level four eradicates the member and breaks all regular inventory items")
{
    OpenYAMM::Game::PartySeed seed = {};
    seed.members.push_back(makeRegressionPartyMember("Ariel", "Knight", "PC01-01", 1));

    OpenYAMM::Game::Party party = {};
    party.seed(seed);

    OpenYAMM::Game::Character *pMember = party.member(0);
    REQUIRE(pMember != nullptr);

    OpenYAMM::Game::InventoryItem firstRegularItem = {};
    firstRegularItem.objectDescriptionId = 109;
    REQUIRE(pMember->addInventoryItemAt(firstRegularItem, 0, 0));

    OpenYAMM::Game::InventoryItem secondRegularItem = {};
    secondRegularItem.objectDescriptionId = 111;
    REQUIRE(pMember->addInventoryItemAt(secondRegularItem, 1, 0));

    OpenYAMM::Game::InventoryItem potionItem = {};
    potionItem.objectDescriptionId = 222;
    REQUIRE(pMember->addInventoryItemAt(potionItem, 2, 0));

    REQUIRE(party.applyPotionExplosionToMember(0, 4));

    CHECK(pMember->conditions.test(static_cast<size_t>(OpenYAMM::Game::CharacterCondition::Eradicated)));

    const OpenYAMM::Game::InventoryItem *pFirstRegularItem = pMember->inventoryItemAt(0, 0);
    REQUIRE(pFirstRegularItem != nullptr);
    CHECK(pFirstRegularItem->broken);

    const OpenYAMM::Game::InventoryItem *pSecondRegularItem = pMember->inventoryItemAt(1, 0);
    REQUIRE(pSecondRegularItem != nullptr);
    CHECK(pSecondRegularItem->broken);

    const OpenYAMM::Game::InventoryItem *pPotionItem = pMember->inventoryItemAt(2, 0);
    REQUIRE(pPotionItem != nullptr);
    CHECK_FALSE(pPotionItem->broken);
}

TEST_CASE("party airborne movement allows water entry without water walk")
{
    const SyntheticOutdoorWaterBoundaryScenario boundary = createSyntheticOutdoorWaterBoundaryScenario();
    OpenYAMM::Game::OutdoorMovementController movementController(
        boundary.mapData,
        std::nullopt,
        std::nullopt,
        std::nullopt,
        std::nullopt);

    OpenYAMM::Game::OutdoorMoveState state = movementController.initializeState(boundary.landX, boundary.landY, 0.0f);
    state.footZ += 64.0f;
    state.airborne = true;
    state.verticalVelocity = 0.0f;
    state.fallStartZ = state.footZ;

    const float moveVelocityX = (boundary.waterX - boundary.landX) * 2.0f;
    const float moveVelocityY = (boundary.waterY - boundary.landY) * 2.0f;
    const OpenYAMM::Game::OutdoorMoveState resolved = movementController.resolveMove(
        state,
        moveVelocityX,
        moveVelocityY,
        0.0f,
        false,
        false,
        false,
        false,
        false,
        512.0f,
        0.0f,
        4000.0f,
        0.5f);

    CHECK(isOutdoorPositionWaterForDiagnostics(boundary.mapData, std::nullopt, resolved.x, resolved.y));
}

TEST_CASE("outdoor actor movement can separate from coincident actors")
{
    const SyntheticOutdoorWaterBoundaryScenario boundary = createSyntheticOutdoorWaterBoundaryScenario();
    OpenYAMM::Game::OutdoorMovementController movementController(
        boundary.mapData,
        std::nullopt,
        std::nullopt,
        std::nullopt,
        std::nullopt);

    OpenYAMM::Game::OutdoorMoveState state = movementController.initializeState(boundary.landX, boundary.landY, 0.0f);
    OpenYAMM::Game::OutdoorActorCollision overlappedActor = {};
    overlappedActor.source = OpenYAMM::Game::OutdoorActorCollisionSource::MapDelta;
    overlappedActor.sourceIndex = 42;
    overlappedActor.radius = 64;
    overlappedActor.height = 160;
    overlappedActor.worldX = static_cast<int>(std::lround(state.x));
    overlappedActor.worldY = static_cast<int>(std::lround(state.y));
    overlappedActor.worldZ = static_cast<int>(std::lround(state.footZ));
    movementController.setActorColliders({overlappedActor});

    std::vector<size_t> contactedActorIndices;
    const OpenYAMM::Game::OutdoorMoveState resolved =
        movementController.resolveOutdoorActorMove(
            state,
            OpenYAMM::Game::OutdoorBodyDimensions{64.0f, 160.0f},
            256.0f,
            0.0f,
            0.0f,
            false,
            0.5f,
            &contactedActorIndices,
            OpenYAMM::Game::OutdoorIgnoredActorCollider{
                OpenYAMM::Game::OutdoorActorCollisionSource::MapDelta,
                7});

    CHECK(contactedActorIndices.empty());
    CHECK(resolved.x > state.x + 32.0f);
}

TEST_CASE("outdoor party can move out of pre-existing decoration overlap")
{
    const SyntheticOutdoorWaterBoundaryScenario boundary = createSyntheticOutdoorWaterBoundaryScenario();
    OpenYAMM::Game::OutdoorDecorationCollision decoration = {};
    decoration.radius = 64;
    decoration.height = 192;
    decoration.worldX = static_cast<int>(std::lround(boundary.landX));
    decoration.worldY = static_cast<int>(std::lround(boundary.landY));
    decoration.worldZ = 0;
    decoration.name = "test tree";

    OpenYAMM::Game::OutdoorDecorationCollisionSet decorationSet = {};
    decorationSet.colliders.push_back(decoration);
    OpenYAMM::Game::OutdoorMovementController movementController(
        boundary.mapData,
        std::nullopt,
        decorationSet,
        std::nullopt,
        std::nullopt);

    OpenYAMM::Game::OutdoorMoveState state =
        movementController.initializeState(boundary.landX + 90.0f, boundary.landY, 0.0f);

    const OpenYAMM::Game::OutdoorMoveState resolved = movementController.resolveMove(
        state,
        256.0f,
        0.0f,
        0.0f,
        false,
        false,
        false,
        false,
        false,
        512.0f,
        0.0f,
        4000.0f,
        0.5f);

    CHECK_GT(resolved.x, state.x + 100.0f);
}

TEST_CASE("outdoor party is still blocked from entering decoration collision")
{
    const SyntheticOutdoorWaterBoundaryScenario boundary = createSyntheticOutdoorWaterBoundaryScenario();
    OpenYAMM::Game::OutdoorDecorationCollision decoration = {};
    decoration.radius = 64;
    decoration.height = 192;
    decoration.worldX = static_cast<int>(std::lround(boundary.landX));
    decoration.worldY = static_cast<int>(std::lround(boundary.landY));
    decoration.worldZ = 0;
    decoration.name = "test tree";

    OpenYAMM::Game::OutdoorDecorationCollisionSet decorationSet = {};
    decorationSet.colliders.push_back(decoration);
    OpenYAMM::Game::OutdoorMovementController movementController(
        boundary.mapData,
        std::nullopt,
        decorationSet,
        std::nullopt,
        std::nullopt);

    OpenYAMM::Game::OutdoorMoveState state =
        movementController.initializeState(boundary.landX - 160.0f, boundary.landY, 0.0f);

    const OpenYAMM::Game::OutdoorMoveState resolved = movementController.resolveMove(
        state,
        512.0f,
        0.0f,
        0.0f,
        false,
        false,
        false,
        false,
        false,
        512.0f,
        0.0f,
        4000.0f,
        0.5f);

    CHECK_LT(resolved.x, boundary.landX - 95.0f);
}

TEST_CASE("outdoor terrain preserves native Emerald Island decoration support heights")
{
    using namespace OpenYAMM::Game;
    OutdoorMapData mapData = {};
    mapData.heightMap.assign(OutdoorMapData::TerrainWidth * OutdoorMapData::TerrainHeight, 0);
    const size_t rockCell = 49 * OutdoorMapData::TerrainWidth + 96;
    mapData.heightMap[rockCell] = 3;
    const size_t pedestalCell = 46 * OutdoorMapData::TerrainWidth + 68;
    mapData.heightMap[pedestalCell] = 30;
    mapData.heightMap[pedestalCell + 1] = 30;
    mapData.heightMap[pedestalCell + OutdoorMapData::TerrainWidth] = 25;
    mapData.heightMap[pedestalCell + OutdoorMapData::TerrainWidth + 1] = 31;

    // Original map anchors: rock z=30, pedestal z=969 (integer placement).
    CHECK(sampleOutdoorRenderedTerrainHeight(mapData, 16736.0f, 7376.0f) == doctest::Approx(30.0f));
    CHECK(sampleOutdoorRenderedTerrainHeight(mapData, 2395.0f, 9065.0f) == doctest::Approx(969.4375f));
    CHECK(sampleOutdoorTerrainHeight(mapData, 16736.0f, 7376.0f) == doctest::Approx(30.0f));
    CHECK(sampleOutdoorPlacementFloorHeight(mapData, 2395.0f, 9065.0f, 969.0f)
        == doctest::Approx(969.4375f));
    // Both sides and the shared diagonal of the non-planar rock tile.
    CHECK(sampleOutdoorRenderedTerrainHeight(mapData, 16640.0f, 7552.0f) == doctest::Approx(48.0f));
    CHECK(sampleOutdoorRenderedTerrainHeight(mapData, 16512.0f, 7424.0f) == doctest::Approx(48.0f));
    CHECK(sampleOutdoorRenderedTerrainHeight(mapData, 16640.0f, 7424.0f) == doctest::Approx(48.0f));
    const bx::Vec3 rockNormal = sampleOutdoorRenderedTerrainNormal(mapData, 16736.0f, 7376.0f);
    const bx::Vec3 otherNormal = sampleOutdoorRenderedTerrainNormal(mapData, 16512.0f, 7424.0f);
    CHECK(rockNormal.x / rockNormal.z == doctest::Approx(96.0f / 512.0f));
    CHECK(rockNormal.y == doctest::Approx(0.0f));
    CHECK(otherNormal.x == doctest::Approx(0.0f));
    CHECK(otherNormal.y / otherNormal.z == doctest::Approx(-96.0f / 512.0f));
}

TEST_CASE("outdoor gentle terrain beside a cliff allows walking on both rendered triangles")
{
    using namespace OpenYAMM::Game;

    for (const bool cliffAtBottomLeft : {true, false})
    {
        CAPTURE(cliffAtBottomLeft);
        OutdoorMapData mapData = {};
        mapData.heightMap.assign(OutdoorMapData::TerrainWidth * OutdoorMapData::TerrainHeight, 32);
        mapData.attributeMap.assign(OutdoorMapData::TerrainWidth * OutdoorMapData::TerrainHeight, 0);
        const int tileX = 64;
        const int tileY = 64;
        const size_t topLeft = tileY * OutdoorMapData::TerrainWidth + tileX;
        mapData.heightMap[topLeft] = 32;
        mapData.heightMap[topLeft + 1] = cliffAtBottomLeft ? 33 : 0;
        mapData.heightMap[topLeft + OutdoorMapData::TerrainWidth] = cliffAtBottomLeft ? 0 : 33;
        mapData.heightMap[topLeft + OutdoorMapData::TerrainWidth + 1] = 32;

        OutdoorMovementController movementController(
            mapData, std::nullopt, std::nullopt, std::nullopt, std::nullopt);
        const float x = outdoorGridCornerWorldX(tileX) + (cliffAtBottomLeft ? 384.0f : 128.0f);
        const float y = outdoorGridCornerWorldY(tileY) - (cliffAtBottomLeft ? 128.0f : 384.0f);
        const OutdoorMoveState state = movementController.initializeState(
            x, y, sampleOutdoorRenderedTerrainHeight(mapData, x, y) + 1.0f);
        OutdoorMoveDebugInfo debugInfo = {};
        const OutdoorMoveState resolved = movementController.resolveMove(
            state,
            64.0f,
            -64.0f,
            0.0f,
            false,
            false,
            false,
            false,
            false,
            512.0f,
            0.0f,
            4000.0f,
            0.125f,
            nullptr,
            1.0f,
            &debugInfo);

        CHECK_EQ(resolved.x, doctest::Approx(x + 8.0f));
        CHECK_EQ(resolved.y, doctest::Approx(y - 8.0f));
        CHECK_EQ(resolved.footZ, doctest::Approx(state.footZ));
        CHECK_FALSE(resolved.airborne);
        CHECK_FALSE(debugInfo.slopeSlideActive);
    }
}

TEST_CASE("outdoor steep terrain slides stationary party downhill")
{
    OpenYAMM::Game::OutdoorMapData mapData = {};
    mapData.heightMap.assign(
        OpenYAMM::Game::OutdoorMapData::TerrainWidth * OpenYAMM::Game::OutdoorMapData::TerrainHeight,
        0);
    mapData.attributeMap.assign(
        OpenYAMM::Game::OutdoorMapData::TerrainWidth * OpenYAMM::Game::OutdoorMapData::TerrainHeight,
        0);

    const int tileX = 64;
    const int tileY = 64;
    const size_t highCornerIndex = static_cast<size_t>(tileY * OpenYAMM::Game::OutdoorMapData::TerrainWidth + tileX);
    mapData.heightMap[highCornerIndex] = 64;
    mapData.heightMap[highCornerIndex + 1] = 32;
    mapData.heightMap[highCornerIndex + OpenYAMM::Game::OutdoorMapData::TerrainWidth] = 32;

    const float x = OpenYAMM::Game::outdoorGridCornerWorldX(tileX) + 128.0f;
    const float y = OpenYAMM::Game::outdoorGridCornerWorldY(tileY) - 128.0f;
    OpenYAMM::Game::OutdoorMovementController movementController(
        mapData,
        std::nullopt,
        std::nullopt,
        std::nullopt,
        std::nullopt);

    OpenYAMM::Game::OutdoorMoveState state = {};
    state.x = x;
    state.y = y;
    state.footZ = OpenYAMM::Game::sampleOutdoorRenderedTerrainHeight(mapData, x, y) + 1.0f;
    state.verticalVelocity = 0.0f;
    state.supportKind = OpenYAMM::Game::OutdoorSupportKind::Terrain;
    state.airborne = false;
    state.fallStartZ = state.footZ;

    const OpenYAMM::Game::OutdoorMoveState resolved = movementController.resolveMove(
        state,
        0.0f,
        0.0f,
        0.0f,
        false,
        false,
        false,
        false,
        false,
        512.0f,
        0.0f,
        4000.0f,
        1.0f / 128.0f);

    CHECK_GT(resolved.x, state.x);
    CHECK_LT(resolved.y, state.y);
    CHECK_EQ(resolved.supportKind, OpenYAMM::Game::OutdoorSupportKind::Terrain);
    CHECK_FALSE(resolved.airborne);
}

TEST_CASE("outdoor steep terrain keeps uphill input against the slide")
{
    OpenYAMM::Game::OutdoorMapData mapData = {};
    mapData.heightMap.assign(
        OpenYAMM::Game::OutdoorMapData::TerrainWidth * OpenYAMM::Game::OutdoorMapData::TerrainHeight,
        0);
    mapData.attributeMap.assign(
        OpenYAMM::Game::OutdoorMapData::TerrainWidth * OpenYAMM::Game::OutdoorMapData::TerrainHeight,
        0);

    const int tileX = 64;
    const int tileY = 64;
    const size_t highCornerIndex = static_cast<size_t>(tileY * OpenYAMM::Game::OutdoorMapData::TerrainWidth + tileX);
    mapData.heightMap[highCornerIndex] = 64;
    mapData.heightMap[highCornerIndex + 1] = 32;
    mapData.heightMap[highCornerIndex + OpenYAMM::Game::OutdoorMapData::TerrainWidth] = 32;

    const float x = OpenYAMM::Game::outdoorGridCornerWorldX(tileX) + 128.0f;
    const float y = OpenYAMM::Game::outdoorGridCornerWorldY(tileY) - 128.0f;
    OpenYAMM::Game::OutdoorMovementController movementController(
        mapData,
        std::nullopt,
        std::nullopt,
        std::nullopt,
        std::nullopt);

    OpenYAMM::Game::OutdoorMoveState state = {};
    state.x = x;
    state.y = y;
    state.footZ = OpenYAMM::Game::sampleOutdoorRenderedTerrainHeight(mapData, x, y) + 1.0f;
    state.verticalVelocity = 0.0f;
    state.supportKind = OpenYAMM::Game::OutdoorSupportKind::Terrain;
    state.airborne = false;
    state.fallStartZ = state.footZ;

    const OpenYAMM::Game::OutdoorMoveState resolved = movementController.resolveMove(
        state,
        -512.0f,
        512.0f,
        0.0f,
        false,
        false,
        false,
        false,
        false,
        512.0f,
        0.0f,
        4000.0f,
        0.1f);

    // MM8 0x474cea keeps the input on a steep terrain triangle, so walking uphill gains ground against the slide
    // (docs/reverse_engineering/PARTY_SLOPE_CLIMBING.md, gap 2).
    CHECK_GT(resolved.footZ, state.footZ);
    CHECK_FALSE(resolved.airborne);
}

TEST_CASE("outdoor steep bmodel support slides stationary party downhill")
{
    OpenYAMM::Game::OutdoorMapData mapData = {};
    mapData.heightMap.assign(
        OpenYAMM::Game::OutdoorMapData::TerrainWidth * OpenYAMM::Game::OutdoorMapData::TerrainHeight,
        0);
    mapData.attributeMap.assign(
        OpenYAMM::Game::OutdoorMapData::TerrainWidth * OpenYAMM::Game::OutdoorMapData::TerrainHeight,
        0);

    OpenYAMM::Game::OutdoorBModel bmodel = {};
    bmodel.vertices = {
        {0, 0, 0},
        {512, 0, 512},
        {512, 512, 512},
        {0, 512, 0},
    };
    bmodel.minX = 0;
    bmodel.maxX = 512;
    bmodel.minY = 0;
    bmodel.maxY = 512;
    bmodel.minZ = 0;
    bmodel.maxZ = 512;

    OpenYAMM::Game::OutdoorBModelFace steepFace = {};
    steepFace.vertexIndices = {0, 1, 2, 3};
    steepFace.polygonType = 4;
    bmodel.faces = {steepFace};
    mapData.bmodels = {bmodel};

    OpenYAMM::Game::OutdoorMovementController movementController(
        mapData,
        std::nullopt,
        std::nullopt,
        std::nullopt,
        std::nullopt);

    OpenYAMM::Game::OutdoorMoveState state = {};
    state.x = 128.0f;
    state.y = 128.0f;
    state.footZ = 147.0f;
    state.verticalVelocity = 0.0f;
    state.supportKind = OpenYAMM::Game::OutdoorSupportKind::BModelFace;
    state.supportBModelIndex = 0;
    state.supportFaceIndex = 0;
    state.airborne = true;
    state.fallStartZ = state.footZ;

    const OpenYAMM::Game::OutdoorMoveState resolved = movementController.resolveMove(
        state,
        0.0f,
        0.0f,
        0.0f,
        false,
        false,
        false,
        false,
        false,
        512.0f,
        0.0f,
        4000.0f,
        1.0f / 128.0f);

    CHECK_LT(resolved.x, state.x);
    CHECK_EQ(resolved.supportKind, OpenYAMM::Game::OutdoorSupportKind::BModelFace);
}

TEST_CASE("outdoor steep bmodel slope slide does not amplify upward velocity")
{
    OpenYAMM::Game::OutdoorMapData mapData = {};
    mapData.heightMap.assign(
        OpenYAMM::Game::OutdoorMapData::TerrainWidth * OpenYAMM::Game::OutdoorMapData::TerrainHeight,
        0);
    mapData.attributeMap.assign(
        OpenYAMM::Game::OutdoorMapData::TerrainWidth * OpenYAMM::Game::OutdoorMapData::TerrainHeight,
        0);

    OpenYAMM::Game::OutdoorBModel bmodel = {};
    bmodel.vertices = {
        {0, 0, 0},
        {512, 0, 512},
        {512, 512, 512},
        {0, 512, 0},
    };
    bmodel.minX = 0;
    bmodel.maxX = 512;
    bmodel.minY = 0;
    bmodel.maxY = 512;
    bmodel.minZ = 0;
    bmodel.maxZ = 512;

    OpenYAMM::Game::OutdoorBModelFace steepFace = {};
    steepFace.vertexIndices = {0, 1, 2, 3};
    steepFace.polygonType = 4;
    bmodel.faces = {steepFace};
    mapData.bmodels = {bmodel};

    OpenYAMM::Game::OutdoorMovementController movementController(
        mapData,
        std::nullopt,
        std::nullopt,
        std::nullopt,
        std::nullopt);

    OpenYAMM::Game::OutdoorMoveState state = {};
    state.x = 128.0f;
    state.y = 128.0f;
    state.footZ = 147.0f;
    state.verticalVelocity = 300.0f;
    state.supportKind = OpenYAMM::Game::OutdoorSupportKind::BModelFace;
    state.supportBModelIndex = 0;
    state.supportFaceIndex = 0;
    state.airborne = true;
    state.fallStartZ = state.footZ;

    OpenYAMM::Game::OutdoorMoveDebugInfo debugInfo = {};
    movementController.resolveMove(
        state,
        -512.0f,
        0.0f,
        0.0f,
        false,
        false,
        false,
        false,
        false,
        512.0f,
        0.0f,
        4000.0f,
        1.0f / 128.0f,
        nullptr,
        1.0f,
        &debugInfo);

    CHECK(debugInfo.slopeSlideActive);
    CHECK_LE(debugInfo.inputVelocityZBeforeCollision, state.verticalVelocity);
}

TEST_CASE("outdoor stationary party keeps bmodel edge support instead of jiggling to nearby terrain")
{
    OpenYAMM::Game::OutdoorMapData mapData = {};
    mapData.heightMap.assign(
        OpenYAMM::Game::OutdoorMapData::TerrainWidth * OpenYAMM::Game::OutdoorMapData::TerrainHeight,
        4);
    mapData.attributeMap.assign(
        OpenYAMM::Game::OutdoorMapData::TerrainWidth * OpenYAMM::Game::OutdoorMapData::TerrainHeight,
        0);

    OpenYAMM::Game::OutdoorBModel bmodel = {};
    bmodel.vertices = {
        {-128, -128, 112},
        {128, -128, 112},
        {128, 128, 112},
        {-128, 128, 112},
    };
    bmodel.minX = -128;
    bmodel.maxX = 128;
    bmodel.minY = -128;
    bmodel.maxY = 128;
    bmodel.minZ = 112;
    bmodel.maxZ = 112;

    OpenYAMM::Game::OutdoorBModelFace floor = {};
    floor.vertexIndices = {0, 1, 2, 3};
    floor.polygonType = 3;
    bmodel.faces = {floor};
    mapData.bmodels = {bmodel};

    OpenYAMM::Game::OutdoorMovementController movementController(
        mapData,
        std::nullopt,
        std::nullopt,
        std::nullopt,
        std::nullopt);

    OpenYAMM::Game::OutdoorMoveState state = {};
    state.x = 140.0f;
    state.y = 0.0f;
    state.footZ = 113.0f;
    state.verticalVelocity = 0.0f;
    state.supportKind = OpenYAMM::Game::OutdoorSupportKind::BModelFace;
    state.supportBModelIndex = 0;
    state.supportFaceIndex = 0;
    state.airborne = false;
    state.fallStartZ = state.footZ;

    const OpenYAMM::Game::OutdoorMoveState stationaryResolved = movementController.resolveMove(
        state,
        0.0f,
        0.0f,
        0.0f,
        false,
        false,
        false,
        false,
        false,
        512.0f,
        0.0f,
        4000.0f,
        1.0f / 128.0f);

    CHECK_EQ(stationaryResolved.supportKind, OpenYAMM::Game::OutdoorSupportKind::BModelFace);
    CHECK_EQ(stationaryResolved.footZ, doctest::Approx(113.0f));
    CHECK_FALSE(stationaryResolved.airborne);

    const OpenYAMM::Game::OutdoorMoveState movingResolved = movementController.resolveMove(
        state,
        64.0f,
        0.0f,
        0.0f,
        false,
        false,
        false,
        false,
        false,
        512.0f,
        0.0f,
        4000.0f,
        1.0f / 128.0f);

    CHECK_EQ(movingResolved.supportKind, OpenYAMM::Game::OutdoorSupportKind::Terrain);
    CHECK_EQ(movingResolved.footZ, doctest::Approx(129.0f));
}

TEST_CASE("outdoor stationary party uses bmodel stair tread under capsule footprint")
{
    OpenYAMM::Game::OutdoorMapData mapData = {};
    mapData.heightMap.assign(
        OpenYAMM::Game::OutdoorMapData::TerrainWidth * OpenYAMM::Game::OutdoorMapData::TerrainHeight,
        0);
    mapData.attributeMap.assign(
        OpenYAMM::Game::OutdoorMapData::TerrainWidth * OpenYAMM::Game::OutdoorMapData::TerrainHeight,
        0);

    OpenYAMM::Game::OutdoorBModel bmodel = {};
    bmodel.vertices = {
        {-64, -64, 1424},
        {64, -64, 1424},
        {64, 64, 1424},
        {-64, 64, 1424},
        {65, -64, 1440},
        {193, -64, 1440},
        {193, 64, 1440},
        {65, 64, 1440},
    };
    bmodel.minX = -64;
    bmodel.maxX = 193;
    bmodel.minY = -64;
    bmodel.maxY = 64;
    bmodel.minZ = 1424;
    bmodel.maxZ = 1440;

    OpenYAMM::Game::OutdoorBModelFace lowerTread = {};
    lowerTread.vertexIndices = {0, 1, 2, 3};
    lowerTread.polygonType = 3;

    OpenYAMM::Game::OutdoorBModelFace upperTread = {};
    upperTread.vertexIndices = {4, 5, 6, 7};
    upperTread.polygonType = 3;

    bmodel.faces = {lowerTread, upperTread};
    mapData.bmodels = {bmodel};

    OpenYAMM::Game::OutdoorMovementController movementController(
        mapData,
        std::nullopt,
        std::nullopt,
        std::nullopt,
        std::nullopt);

    OpenYAMM::Game::OutdoorMoveState state = {};
    state.x = 50.0f;
    state.y = 0.0f;
    state.footZ = 1440.0f;
    state.verticalVelocity = 0.0f;
    state.supportKind = OpenYAMM::Game::OutdoorSupportKind::BModelFace;
    state.supportBModelIndex = 0;
    state.supportFaceIndex = 0;
    state.airborne = false;
    state.fallStartZ = state.footZ;

    const OpenYAMM::Game::OutdoorMoveState resolved = movementController.resolveMove(
        state,
        0.0f,
        0.0f,
        0.0f,
        false,
        false,
        false,
        false,
        false,
        512.0f,
        0.0f,
        4000.0f,
        1.0f / 128.0f);

    CHECK_EQ(resolved.supportKind, OpenYAMM::Game::OutdoorSupportKind::BModelFace);
    CHECK_EQ(resolved.supportFaceIndex, 1u);
    CHECK_EQ(resolved.footZ, doctest::Approx(1441.0f));
    CHECK_EQ(resolved.verticalVelocity, doctest::Approx(0.0f));
    CHECK_FALSE(resolved.airborne);
}

TEST_CASE("indoor actor movement can separate from pre-existing actor overlap")
{
    OpenYAMM::Game::IndoorMapData mapData = {};
    mapData.vertices = {
        {-512, -512, 0},
        {512, -512, 0},
        {512, 512, 0},
        {-512, 512, 0},
    };

    OpenYAMM::Game::IndoorFace floor = {};
    floor.vertexIndices = {0, 1, 2, 3};
    floor.facetType = 3;
    floor.roomNumber = 1;
    mapData.faces = {floor};

    OpenYAMM::Game::IndoorSector dummySector = {};
    OpenYAMM::Game::IndoorSector sector = {};
    sector.floorCount = 1;
    sector.faceCount = 1;
    sector.nonBspFaceCount = 1;
    sector.minX = -512;
    sector.maxX = 512;
    sector.minY = -512;
    sector.maxY = 512;
    sector.minZ = 0;
    sector.maxZ = 256;
    sector.floorFaceIds = {0};
    sector.faceIds = {0};
    sector.nonBspFaceIds = {0};
    mapData.sectors = {dummySector, sector};

    std::optional<OpenYAMM::Game::MapDeltaData> mapDeltaData = OpenYAMM::Game::MapDeltaData{};
    std::optional<OpenYAMM::Game::EventRuntimeState> eventRuntimeState = OpenYAMM::Game::EventRuntimeState{};
    OpenYAMM::Game::IndoorMovementController movementController(mapData, &mapDeltaData, &eventRuntimeState);
    const OpenYAMM::Game::IndoorBodyDimensions body{64.0f, 160.0f};
    const OpenYAMM::Game::IndoorMoveState state =
        movementController.initializeStateFromEyePosition(0.0f, 0.0f, 160.0f, body);
    REQUIRE(state.grounded);

    OpenYAMM::Game::IndoorActorCollision overlappedActor = {};
    overlappedActor.actorIndex = 42;
    overlappedActor.sectorId = state.sectorId;
    overlappedActor.x = 16.0f;
    overlappedActor.y = 0.0f;
    overlappedActor.z = state.footZ;
    overlappedActor.radius = 64.0f;
    overlappedActor.height = 160.0f;
    movementController.setActorColliders({overlappedActor});

    std::vector<size_t> contactedActorIndices;
    const OpenYAMM::Game::IndoorMoveState resolved =
        movementController.resolveMove(
            state,
            body,
            -64.0f,
            0.0f,
            false,
            0.5f,
            &contactedActorIndices,
            7);

    CHECK(contactedActorIndices.empty());
    CHECK(resolved.x < state.x - 24.0f);
}

TEST_CASE("indoor actor blocked wall recovery moves tangent while pressed into wall")
{
    OpenYAMM::Game::IndoorMapData mapData = {};
    mapData.vertices = {
        {0, -512, 0},
        {512, -512, 0},
        {512, 512, 0},
        {0, 512, 0},
        {0, -512, 256},
        {0, 512, 256},
    };

    OpenYAMM::Game::IndoorFace floor = {};
    floor.vertexIndices = {0, 1, 2, 3};
    floor.facetType = 3;
    floor.roomNumber = 1;

    OpenYAMM::Game::IndoorFace westWall = {};
    westWall.vertexIndices = {0, 4, 5, 3};
    westWall.facetType = 1;
    westWall.roomNumber = 1;
    mapData.faces = {floor, westWall};

    OpenYAMM::Game::IndoorSector dummySector = {};
    OpenYAMM::Game::IndoorSector sector = {};
    sector.floorCount = 1;
    sector.wallCount = 1;
    sector.faceCount = 2;
    sector.nonBspFaceCount = 2;
    sector.minX = 0;
    sector.maxX = 512;
    sector.minY = -512;
    sector.maxY = 512;
    sector.minZ = 0;
    sector.maxZ = 256;
    sector.floorFaceIds = {0};
    sector.wallFaceIds = {1};
    sector.faceIds = {0, 1};
    sector.nonBspFaceIds = {0, 1};
    mapData.sectors = {dummySector, sector};

    std::optional<OpenYAMM::Game::MapDeltaData> mapDeltaData = OpenYAMM::Game::MapDeltaData{};
    std::optional<OpenYAMM::Game::EventRuntimeState> eventRuntimeState = OpenYAMM::Game::EventRuntimeState{};
    OpenYAMM::Game::IndoorMovementController movementController(mapData, &mapDeltaData, &eventRuntimeState);
    const OpenYAMM::Game::IndoorBodyDimensions body{64.0f, 160.0f};
    OpenYAMM::Game::IndoorMoveState state =
        movementController.initializeStateFromEyePosition(96.0f, 0.0f, 160.0f, body);
    REQUIRE(state.grounded);
    state.x = body.radius - 2.0f;

    OpenYAMM::Game::IndoorMoveDebugInfo debugInfo = {};
    const OpenYAMM::Game::IndoorMoveState resolved =
        movementController.resolveMove(
            state,
            body,
            -300.0f,
            300.0f,
            false,
            0.1f,
            nullptr,
            std::nullopt,
            true,
            &debugInfo,
            false,
            false,
            420.0f,
            1.0f,
            false,
            false,
            false,
            true);

    CHECK_EQ(debugInfo.primaryBlockKind, OpenYAMM::Game::IndoorMoveBlockKind::Wall);
    CHECK(debugInfo.collisionResponseSucceeded);
    CHECK(resolved.y > state.y + 3.5f);
    CHECK(std::fabs(debugInfo.responseStep.y) > std::fabs(debugInfo.responseStep.x));
}

TEST_CASE("indoor actor wall contact keeps moving when path step pulls away from wall")
{
    OpenYAMM::Game::IndoorMapData mapData = {};
    mapData.vertices = {
        {0, -512, 0},
        {512, -512, 0},
        {512, 512, 0},
        {0, 512, 0},
        {0, -512, 256},
        {0, 512, 256},
    };

    OpenYAMM::Game::IndoorFace floor = {};
    floor.vertexIndices = {0, 1, 2, 3};
    floor.facetType = 3;
    floor.roomNumber = 1;

    OpenYAMM::Game::IndoorFace westWall = {};
    westWall.vertexIndices = {0, 4, 5, 3};
    westWall.facetType = 1;
    westWall.roomNumber = 1;
    mapData.faces = {floor, westWall};

    OpenYAMM::Game::IndoorSector dummySector = {};
    OpenYAMM::Game::IndoorSector sector = {};
    sector.floorCount = 1;
    sector.wallCount = 1;
    sector.faceCount = 2;
    sector.nonBspFaceCount = 2;
    sector.minX = 0;
    sector.maxX = 512;
    sector.minY = -512;
    sector.maxY = 512;
    sector.minZ = 0;
    sector.maxZ = 256;
    sector.floorFaceIds = {0};
    sector.wallFaceIds = {1};
    sector.faceIds = {0, 1};
    sector.nonBspFaceIds = {0, 1};
    mapData.sectors = {dummySector, sector};

    std::optional<OpenYAMM::Game::MapDeltaData> mapDeltaData = OpenYAMM::Game::MapDeltaData{};
    std::optional<OpenYAMM::Game::EventRuntimeState> eventRuntimeState = OpenYAMM::Game::EventRuntimeState{};
    OpenYAMM::Game::IndoorMovementController movementController(mapData, &mapDeltaData, &eventRuntimeState);
    const OpenYAMM::Game::IndoorBodyDimensions body{64.0f, 160.0f};
    OpenYAMM::Game::IndoorMoveState state =
        movementController.initializeStateFromEyePosition(96.0f, 0.0f, 160.0f, body);
    REQUIRE(state.grounded);
    state.x = body.radius;

    OpenYAMM::Game::IndoorMoveDebugInfo debugInfo = {};
    const OpenYAMM::Game::IndoorMoveState resolved =
        movementController.resolveMove(
            state,
            body,
            80.0f,
            300.0f,
            false,
            0.1f,
            nullptr,
            std::nullopt,
            true,
            &debugInfo,
            false,
            false,
            420.0f,
            1.0f,
            false,
            false,
            false,
            true);

    CHECK(resolved.x > state.x + 3.5f);
    CHECK(resolved.y > state.y + 16.0f);
    CHECK_NE(debugInfo.primaryBlockKind, OpenYAMM::Game::IndoorMoveBlockKind::Wall);
}

TEST_CASE("indoor actor head-on blocked wall recovery chooses tangent")
{
    OpenYAMM::Game::IndoorMapData mapData = {};
    mapData.vertices = {
        {0, -512, 0},
        {512, -512, 0},
        {512, 512, 0},
        {0, 512, 0},
        {0, -512, 256},
        {0, 512, 256},
    };

    OpenYAMM::Game::IndoorFace floor = {};
    floor.vertexIndices = {0, 1, 2, 3};
    floor.facetType = 3;
    floor.roomNumber = 1;

    OpenYAMM::Game::IndoorFace westWall = {};
    westWall.vertexIndices = {0, 4, 5, 3};
    westWall.facetType = 1;
    westWall.roomNumber = 1;
    mapData.faces = {floor, westWall};

    OpenYAMM::Game::IndoorSector dummySector = {};
    OpenYAMM::Game::IndoorSector sector = {};
    sector.floorCount = 1;
    sector.wallCount = 1;
    sector.faceCount = 2;
    sector.nonBspFaceCount = 2;
    sector.minX = 0;
    sector.maxX = 512;
    sector.minY = -512;
    sector.maxY = 512;
    sector.minZ = 0;
    sector.maxZ = 256;
    sector.floorFaceIds = {0};
    sector.wallFaceIds = {1};
    sector.faceIds = {0, 1};
    sector.nonBspFaceIds = {0, 1};
    mapData.sectors = {dummySector, sector};

    std::optional<OpenYAMM::Game::MapDeltaData> mapDeltaData = OpenYAMM::Game::MapDeltaData{};
    std::optional<OpenYAMM::Game::EventRuntimeState> eventRuntimeState = OpenYAMM::Game::EventRuntimeState{};
    OpenYAMM::Game::IndoorMovementController movementController(mapData, &mapDeltaData, &eventRuntimeState);
    const OpenYAMM::Game::IndoorBodyDimensions body{64.0f, 160.0f};
    OpenYAMM::Game::IndoorMoveState state =
        movementController.initializeStateFromEyePosition(96.0f, 0.0f, 160.0f, body);
    REQUIRE(state.grounded);
    state.x = body.radius - 2.0f;

    OpenYAMM::Game::IndoorMoveDebugInfo debugInfo = {};
    const OpenYAMM::Game::IndoorMoveState resolved =
        movementController.resolveMove(
            state,
            body,
            -300.0f,
            0.0f,
            false,
            0.1f,
            nullptr,
            std::nullopt,
            true,
            &debugInfo,
            false,
            false,
            420.0f,
            1.0f,
            false,
            false,
            false,
            true);

    const float deltaX = resolved.x - state.x;
    const float deltaY = resolved.y - state.y;

    CHECK_EQ(debugInfo.primaryBlockKind, OpenYAMM::Game::IndoorMoveBlockKind::Wall);
    CHECK(debugInfo.collisionResponseSucceeded);
    CHECK(std::sqrt(deltaX * deltaX + deltaY * deltaY) > 3.5f);
    CHECK(std::fabs(deltaY) > std::fabs(deltaX));
}

TEST_CASE("indoor actor path recovery treats steep wall-like floor facet as tangent blocker")
{
    OpenYAMM::Game::IndoorMapData mapData = {};
    mapData.vertices = {
        {-512, -512, 0},
        {512, -512, 0},
        {512, 0, 0},
        {-512, 0, 0},
        {-512, 0, 0},
        {512, 0, 0},
        {512, 128, 256},
        {-512, 128, 256},
    };

    OpenYAMM::Game::IndoorFace floor = {};
    floor.vertexIndices = {0, 1, 2, 3};
    floor.facetType = 3;
    floor.roomNumber = 1;

    OpenYAMM::Game::IndoorFace steepWallLikeFloor = {};
    steepWallLikeFloor.vertexIndices = {4, 5, 6, 7};
    steepWallLikeFloor.facetType = 4;
    steepWallLikeFloor.roomNumber = 1;

    mapData.faces = {floor, steepWallLikeFloor};

    OpenYAMM::Game::IndoorSector dummySector = {};
    OpenYAMM::Game::IndoorSector sector = {};
    sector.floorCount = 1;
    sector.wallCount = 1;
    sector.faceCount = 2;
    sector.nonBspFaceCount = 2;
    sector.minX = -512;
    sector.maxX = 512;
    sector.minY = -512;
    sector.maxY = 128;
    sector.minZ = 0;
    sector.maxZ = 256;
    sector.floorFaceIds = {0};
    sector.wallFaceIds = {1};
    sector.faceIds = {0, 1};
    sector.nonBspFaceIds = {0, 1};
    mapData.sectors = {dummySector, sector};

    std::optional<OpenYAMM::Game::MapDeltaData> mapDeltaData = OpenYAMM::Game::MapDeltaData{};
    std::optional<OpenYAMM::Game::EventRuntimeState> eventRuntimeState = OpenYAMM::Game::EventRuntimeState{};
    OpenYAMM::Game::IndoorMovementController movementController(mapData, &mapDeltaData, &eventRuntimeState);
    const OpenYAMM::Game::IndoorBodyDimensions body{64.0f, 160.0f};
    OpenYAMM::Game::IndoorMoveState state =
        movementController.initializeStateFromEyePosition(0.0f, -50.0f, 160.0f, body);
    REQUIRE(state.grounded);
    state.y = -20.0f;

    OpenYAMM::Game::IndoorMoveDebugInfo debugInfo = {};
    const OpenYAMM::Game::IndoorMoveState resolved =
        movementController.resolveMove(
            state,
            body,
            0.0f,
            300.0f,
            false,
            0.1f,
            nullptr,
            std::nullopt,
            true,
            &debugInfo,
            false,
            false,
            420.0f,
            1.0f,
            false,
            false,
            false,
            true);

    const float deltaX = resolved.x - state.x;
    const float deltaY = resolved.y - state.y;

    CHECK_EQ(debugInfo.primaryBlockKind, OpenYAMM::Game::IndoorMoveBlockKind::Wall);
    CHECK_EQ(debugInfo.hitFaceIndex, 1u);
    CHECK(debugInfo.collisionResponseSucceeded);
    CHECK(std::sqrt(deltaX * deltaX + deltaY * deltaY) > 3.5f);
    CHECK(std::fabs(deltaX) > std::fabs(deltaY));
}

TEST_CASE("indoor steep in-between floor keeps support but rejects uphill walking")
{
    OpenYAMM::Game::IndoorMapData mapData = {};
    mapData.vertices = {
        {-512, -512, 0},
        {512, -512, 2048},
        {512, 512, 2048},
        {-512, 512, 0},
    };

    OpenYAMM::Game::IndoorFace steepFloor = {};
    steepFloor.vertexIndices = {0, 1, 2, 3};
    steepFloor.facetType = 4;
    steepFloor.roomNumber = 1;
    mapData.faces = {steepFloor};

    OpenYAMM::Game::IndoorSector dummySector = {};
    OpenYAMM::Game::IndoorSector sector = {};
    sector.floorCount = 1;
    sector.faceCount = 1;
    sector.nonBspFaceCount = 1;
    sector.minX = -512;
    sector.maxX = 512;
    sector.minY = -512;
    sector.maxY = 512;
    sector.minZ = 0;
    sector.maxZ = 2200;
    sector.floorFaceIds = {0};
    sector.faceIds = {0};
    sector.nonBspFaceIds = {0};
    mapData.sectors = {dummySector, sector};

    std::optional<OpenYAMM::Game::MapDeltaData> mapDeltaData = OpenYAMM::Game::MapDeltaData{};
    std::optional<OpenYAMM::Game::EventRuntimeState> eventRuntimeState = OpenYAMM::Game::EventRuntimeState{};
    OpenYAMM::Game::IndoorMovementController movementController(mapData, &mapDeltaData, &eventRuntimeState);
    const OpenYAMM::Game::IndoorBodyDimensions body{37.0f, 160.0f};
    OpenYAMM::Game::IndoorMoveState state = {};
    state.x = 0.0f;
    state.y = 0.0f;
    state.footZ = 1024.0f;
    state.eyeHeight = body.height;
    state.sectorId = 1;
    state.eyeSectorId = 1;
    state.supportFaceIndex = 0;
    state.grounded = true;

    const OpenYAMM::Game::IndoorMoveState uphill =
        movementController.resolveMove(state, body, 128.0f, 0.0f, false, 0.25f);

    CHECK(uphill.x <= state.x + 1.0f);
    CHECK(uphill.footZ <= state.footZ + 1.0f);

    const OpenYAMM::Game::IndoorMoveState stationary =
        movementController.resolveMove(state, body, 0.0f, 0.0f, false, 0.25f);

    CHECK(stationary.grounded);
    CHECK_EQ(stationary.supportFaceIndex, 0u);
    CHECK_EQ(stationary.footZ, doctest::Approx(state.footZ));
}

TEST_CASE("indoor steep floor probe against adjacent cave wall recovers as wall contact")
{
    OpenYAMM::Game::IndoorMapData mapData = {};
    mapData.vertices = {
        {-512, -512, 0},
        {512, -512, 0},
        {512, 0, 0},
        {-512, 0, 0},
        {-512, 0, 0},
        {512, 0, 0},
        {512, 128, 256},
        {-512, 128, 256},
    };

    OpenYAMM::Game::IndoorFace floor = {};
    floor.vertexIndices = {0, 1, 2, 3};
    floor.facetType = 3;
    floor.roomNumber = 1;

    OpenYAMM::Game::IndoorFace steepCaveWall = {};
    steepCaveWall.vertexIndices = {4, 5, 6, 7};
    steepCaveWall.facetType = 4;
    steepCaveWall.roomNumber = 1;

    mapData.faces = {floor, steepCaveWall};

    OpenYAMM::Game::IndoorSector dummySector = {};
    OpenYAMM::Game::IndoorSector sector = {};
    sector.floorCount = 2;
    sector.faceCount = 2;
    sector.nonBspFaceCount = 2;
    sector.minX = -512;
    sector.maxX = 512;
    sector.minY = -512;
    sector.maxY = 128;
    sector.minZ = 0;
    sector.maxZ = 256;
    sector.floorFaceIds = {0, 1};
    sector.faceIds = {0, 1};
    sector.nonBspFaceIds = {0, 1};
    mapData.sectors = {dummySector, sector};

    std::optional<OpenYAMM::Game::MapDeltaData> mapDeltaData = OpenYAMM::Game::MapDeltaData{};
    std::optional<OpenYAMM::Game::EventRuntimeState> eventRuntimeState = OpenYAMM::Game::EventRuntimeState{};
    OpenYAMM::Game::IndoorMovementController movementController(mapData, &mapDeltaData, &eventRuntimeState);
    const OpenYAMM::Game::IndoorBodyDimensions body{37.0f, 160.0f};
    OpenYAMM::Game::IndoorMoveState state =
        movementController.initializeStateFromEyePosition(0.0f, -20.0f, 160.0f, body);
    REQUIRE(state.grounded);
    REQUIRE_EQ(state.supportFaceIndex, 0u);

    OpenYAMM::Game::IndoorMoveDebugInfo debugInfo = {};
    const OpenYAMM::Game::IndoorMoveState resolved =
        movementController.resolveMove(
            state,
            body,
            0.0f,
            300.0f,
            false,
            0.1f,
            nullptr,
            std::nullopt,
            true,
            &debugInfo,
            false,
            false,
            420.0f,
            1.0f,
            false,
            false,
            false,
            true);

    const float deltaX = resolved.x - state.x;
    const float deltaY = resolved.y - state.y;

    CHECK_EQ(debugInfo.primaryBlockKind, OpenYAMM::Game::IndoorMoveBlockKind::Wall);
    CHECK_EQ(debugInfo.hitFaceIndex, 1u);
    CHECK(debugInfo.collisionResponseSucceeded);
    CHECK(std::sqrt(deltaX * deltaX + deltaY * deltaY) > 3.5f);
    CHECK(resolved.y <= 0.0f);
    CHECK_EQ(resolved.supportFaceIndex, 0u);
}

TEST_CASE("indoor movement does not hang airborne under steep cave wall corner")
{
    // d23 Druid Circle: walking into the corner where three steep cave-wall facets meet the floor lifted the party
    // onto a slope it could not climb, and every later step, falling included, was rejected.
    const std::filesystem::path mapPath =
        std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev" / "worlds" / "mm8" / "maps" / "d23.blv";
    std::ifstream input(mapPath, std::ios::binary);
    const std::vector<uint8_t> mapBytes((std::istreambuf_iterator<char>(input)), std::istreambuf_iterator<char>());
    std::optional<OpenYAMM::Game::IndoorMapData> mapData = OpenYAMM::Game::IndoorMapDataLoader().loadFromBytes(mapBytes);
    REQUIRE(mapData.has_value());

    std::optional<OpenYAMM::Game::MapDeltaData> mapDeltaData = OpenYAMM::Game::MapDeltaData{};
    std::optional<OpenYAMM::Game::EventRuntimeState> eventRuntimeState = OpenYAMM::Game::EventRuntimeState{};
    OpenYAMM::Game::IndoorMovementController movementController(*mapData, &mapDeltaData, &eventRuntimeState);
    const OpenYAMM::Game::IndoorBodyDimensions body = {};
    OpenYAMM::Game::IndoorMoveState state =
        movementController.initializeStateFromEyePosition(4240.21f, 4624.08f, body.height, body);
    REQUIRE(state.grounded);

    int frozenAirborneSteps = 0;
    int longestFrozenAirborneSteps = 0;

    for (int step = 0; step < 128; ++step)
    {
        const OpenYAMM::Game::IndoorMoveState previous = state;
        state = movementController.resolveMove(
            state,
            body,
            226.6f,
            -733.8f,
            false,
            1.0f / 128.0f,
            nullptr,
            std::nullopt,
            true,
            nullptr,
            false,
            false,
            480.0f,
            0.0f,
            false,
            false,
            false,
            false,
            false,
            1280.0f);
        const bool frozen = state.x == previous.x && state.y == previous.y && state.footZ == previous.footZ;
        frozenAirborneSteps = !state.grounded && frozen ? frozenAirborneSteps + 1 : 0;
        longestFrozenAirborneSteps = std::max(longestFrozenAirborneSteps, frozenAirborneSteps);
    }

    CHECK(longestFrozenAirborneSteps < 32);
}

TEST_CASE("indoor movement does not pass through near-vertical in-between wall from overlap")
{
    // d07 Smuggler's Cove face 1573: a cave wall whose top vertex is one unit back gets a tiny upward normal.
    OpenYAMM::Game::IndoorMapData mapData = {};
    mapData.vertices = {
        {-512, -512, 0},
        {512, -512, 0},
        {512, 0, 0},
        {-512, 0, 0},
        {-512, 0, 0},
        {512, 0, 0},
        {512, 1, 256},
        {-512, 1, 256},
    };

    OpenYAMM::Game::IndoorFace floor = {};
    floor.vertexIndices = {0, 1, 2, 3};
    floor.facetType = 3;
    floor.roomNumber = 1;

    OpenYAMM::Game::IndoorFace nearVerticalWall = {};
    nearVerticalWall.vertexIndices = {4, 5, 6, 7};
    nearVerticalWall.facetType = 4;
    nearVerticalWall.roomNumber = 1;

    mapData.faces = {floor, nearVerticalWall};

    OpenYAMM::Game::IndoorSector dummySector = {};
    OpenYAMM::Game::IndoorSector sector = {};
    sector.floorCount = 1;
    sector.wallCount = 1;
    sector.faceCount = 2;
    sector.nonBspFaceCount = 2;
    sector.minX = -512;
    sector.maxX = 512;
    sector.minY = -512;
    sector.maxY = 1;
    sector.minZ = 0;
    sector.maxZ = 256;
    sector.floorFaceIds = {0};
    sector.wallFaceIds = {1};
    sector.faceIds = {0, 1};
    sector.nonBspFaceIds = {0, 1};
    mapData.sectors = {dummySector, sector};

    std::optional<OpenYAMM::Game::MapDeltaData> mapDeltaData = OpenYAMM::Game::MapDeltaData{};
    std::optional<OpenYAMM::Game::EventRuntimeState> eventRuntimeState = OpenYAMM::Game::EventRuntimeState{};
    OpenYAMM::Game::IndoorMovementController movementController(mapData, &mapDeltaData, &eventRuntimeState);
    const OpenYAMM::Game::IndoorBodyDimensions body{37.0f, 160.0f};
    OpenYAMM::Game::IndoorMoveState state =
        movementController.initializeStateFromEyePosition(0.0f, -20.0f, 160.0f, body);
    REQUIRE(state.grounded);
    REQUIRE_EQ(state.supportFaceIndex, 0u);

    float maximumY = state.y;

    for (int step = 0; step < 128; ++step)
    {
        state = movementController.resolveMove(
            state,
            body,
            -580.0f,
            580.0f,
            false,
            1.0f / 128.0f,
            nullptr,
            std::nullopt,
            true);
        maximumY = std::max(maximumY, state.y);
    }

    CHECK(maximumY < 0.0f);
    CHECK(state.grounded);
    CHECK_EQ(state.supportFaceIndex, 0u);
}

TEST_CASE("indoor party wades through a shallow liquid floor at its wade speed")
{
    const auto distanceWalked = [](std::vector<float> wadeSpeeds)
    {
        OpenYAMM::Game::IndoorMapData mapData = {};
        mapData.vertices = {{-2048, -512, 0}, {2048, -512, 0}, {2048, 512, 0}, {-2048, 512, 0}};
        OpenYAMM::Game::IndoorFace floor = {};
        floor.vertexIndices = {0, 1, 2, 3};
        floor.facetType = 3;
        floor.roomNumber = 1;
        floor.textureName = "htwater";
        mapData.faces = {floor};
        OpenYAMM::Game::IndoorSector dummySector = {};
        OpenYAMM::Game::IndoorSector sector = {};
        sector.floorCount = 1;
        sector.faceCount = 1;
        sector.nonBspFaceCount = 1;
        sector.minX = -2048;
        sector.maxX = 2048;
        sector.minY = -512;
        sector.maxY = 512;
        sector.minZ = 0;
        sector.maxZ = 256;
        sector.floorFaceIds = {0};
        sector.faceIds = {0};
        sector.nonBspFaceIds = {0};
        mapData.sectors = {dummySector, sector};

        std::optional<OpenYAMM::Game::MapDeltaData> mapDeltaData = OpenYAMM::Game::MapDeltaData{};
        std::optional<OpenYAMM::Game::EventRuntimeState> eventRuntimeState = OpenYAMM::Game::EventRuntimeState{};
        OpenYAMM::Game::IndoorMovementController movementController(mapData, &mapDeltaData, &eventRuntimeState);
        OpenYAMM::Game::ItemTable itemTable = {};
        OpenYAMM::Game::IndoorPartyRuntime partyRuntime(std::move(movementController), itemTable);
        partyRuntime.initializeEyePosition(-1500.0f, 0.0f, 160.0f, true);
        partyRuntime.setFaceWadeSpeeds(std::move(wadeSpeeds));
        REQUIRE(partyRuntime.movementState().grounded);
        const float startX = partyRuntime.partyX();

        for (int frame = 0; frame < 30; ++frame)
        {
            partyRuntime.update(400.0f, 0.0f, false, false, 1.0f / 30.0f);
        }

        return partyRuntime.partyX() - startX;
    };

    const float dry = distanceWalked({});
    const float wading = distanceWalked({0.6f});
    REQUIRE(dry > 100.0f);
    CHECK(wading == doctest::Approx(dry * 0.6f).epsilon(0.05));
}

TEST_CASE("indoor lava support applies recurring burning damage")
{
    OpenYAMM::Game::IndoorMapData mapData = {};
    mapData.vertices = {
        {-512, -512, 0},
        {512, -512, 0},
        {512, 512, 0},
        {-512, 512, 0},
    };

    OpenYAMM::Game::IndoorFace lavaFloor = {};
    lavaFloor.vertexIndices = {0, 1, 2, 3};
    lavaFloor.facetType = 3;
    lavaFloor.roomNumber = 1;
    lavaFloor.textureName = "Lava";
    mapData.faces = {lavaFloor};

    OpenYAMM::Game::IndoorSector dummySector = {};
    OpenYAMM::Game::IndoorSector sector = {};
    sector.floorCount = 1;
    sector.faceCount = 1;
    sector.nonBspFaceCount = 1;
    sector.minX = -512;
    sector.maxX = 512;
    sector.minY = -512;
    sector.maxY = 512;
    sector.minZ = 0;
    sector.maxZ = 256;
    sector.floorFaceIds = {0};
    sector.faceIds = {0};
    sector.nonBspFaceIds = {0};
    mapData.sectors = {dummySector, sector};

    std::optional<OpenYAMM::Game::MapDeltaData> mapDeltaData = OpenYAMM::Game::MapDeltaData{};
    std::optional<OpenYAMM::Game::EventRuntimeState> eventRuntimeState = OpenYAMM::Game::EventRuntimeState{};
    OpenYAMM::Game::IndoorMovementController movementController(mapData, &mapDeltaData, &eventRuntimeState);
    OpenYAMM::Game::ItemTable itemTable = {};
    OpenYAMM::Game::IndoorPartyRuntime partyRuntime(std::move(movementController), itemTable);
    partyRuntime.initializeEyePosition(0.0f, 0.0f, 160.0f, true);

    REQUIRE(partyRuntime.movementState().grounded);
    REQUIRE_EQ(partyRuntime.movementState().supportFaceIndex, 0u);
    const int initialHealth = partyRuntime.party().totalHealth();

    partyRuntime.update(0.0f, 0.0f, false, false, 1.0f);

    CHECK_EQ(partyRuntime.party().burningDamageTicks(), 1u);
    CHECK_LT(partyRuntime.party().totalHealth(), initialHealth);
    CHECK_EQ(partyRuntime.party().lastStatus(), "burning damage");
    CHECK_EQ(partyRuntime.movementStatusText(), "You are burning!");

    // Levitate keeps the party off the lava, as in MM8.
    partyRuntime.party().applyPartyBuff(
        OpenYAMM::Game::PartyBuffId::Levitate, 36000.0f, 0, 112, 1, OpenYAMM::Game::SkillMastery::Expert, 0);
    const int levitatingHealth = partyRuntime.party().totalHealth();
    partyRuntime.update(0.0f, 0.0f, false, false, 2.0f);

    CHECK_EQ(partyRuntime.party().burningDamageTicks(), 1u);
    CHECK_GE(partyRuntime.party().totalHealth(), levitatingHealth);
}

TEST_CASE("a mover's carry takes the party's eye into the room it rides into")
{
    // A lift cage ridden up through a floor hole in turn-based mode (Xeen FD-01, a player's pin of 2026-11-30): the
    // party stands still, so no movement step looks its sectors up, and the view was drawn from the shaft's foot.
    OpenYAMM::Game::IndoorMapData mapData = {};
    mapData.vertices = {
        {-512, -512, 0}, {512, -512, 0}, {512, 512, 0}, {-512, 512, 0},
        {-512, -512, 512}, {512, -512, 512}, {512, 512, 512}, {-512, 512, 512},
    };

    OpenYAMM::Game::IndoorFace shaftFloor = {};
    shaftFloor.vertexIndices = {0, 1, 2, 3};
    shaftFloor.facetType = 3;
    shaftFloor.roomNumber = 1;
    OpenYAMM::Game::IndoorFace headFloor = {};
    headFloor.vertexIndices = {4, 5, 6, 7};
    headFloor.facetType = 3;
    headFloor.roomNumber = 2;
    mapData.faces = {shaftFloor, headFloor};

    const auto room = [](int16_t minZ, int16_t maxZ, uint16_t floorFace)
    {
        OpenYAMM::Game::IndoorSector sector = {};
        sector.floorCount = 1;
        sector.faceCount = 1;
        sector.nonBspFaceCount = 1;
        sector.minX = -512;
        sector.maxX = 512;
        sector.minY = -512;
        sector.maxY = 512;
        sector.minZ = minZ;
        sector.maxZ = maxZ;
        sector.floorFaceIds = {floorFace};
        sector.faceIds = {floorFace};
        sector.nonBspFaceIds = {floorFace};
        return sector;
    };
    mapData.sectors = {OpenYAMM::Game::IndoorSector{}, room(0, 512, 0), room(512, 1024, 1)};

    std::optional<OpenYAMM::Game::MapDeltaData> mapDeltaData = OpenYAMM::Game::MapDeltaData{};
    std::optional<OpenYAMM::Game::EventRuntimeState> eventRuntimeState = OpenYAMM::Game::EventRuntimeState{};
    OpenYAMM::Game::IndoorMovementController movementController(mapData, &mapDeltaData, &eventRuntimeState);
    OpenYAMM::Game::ItemTable itemTable = {};
    OpenYAMM::Game::IndoorPartyRuntime partyRuntime(std::move(movementController), itemTable);
    partyRuntime.initializeEyePosition(0.0f, 0.0f, 160.0f, true);
    REQUIRE(partyRuntime.movementState().grounded);
    REQUIRE_EQ(partyRuntime.movementState().eyeSectorId, 1);

    // The whole ride at once, and nothing else: no update of the party follows a carry in turn-based mode.
    partyRuntime.translatePartyPosition(0.0f, 0.0f, 512.0f);
    REQUIRE_EQ(partyRuntime.eyeSectorHere(), std::optional<int16_t>(2));
    CHECK_EQ(partyRuntime.movementState().eyeSectorId, 2);
    CHECK(partyRuntime.movementState().grounded);

    // Between two rooms' bounds the eye is in no sector: the last one stays.
    partyRuntime.translatePartyPosition(0.0f, 0.0f, 2000.0f);
    REQUIRE_FALSE(partyRuntime.eyeSectorHere().has_value());
    CHECK_EQ(partyRuntime.movementState().eyeSectorId, 2);
    partyRuntime.translatePartyPosition(0.0f, 0.0f, -2512.0f);
    CHECK_EQ(partyRuntime.movementState().eyeSectorId, 1);
}

TEST_CASE("indoor party runtime applies fall damage after airborne landing")
{
    OpenYAMM::Game::IndoorMapData mapData = {};
    mapData.vertices = {
        {-512, -512, 0},
        {512, -512, 0},
        {512, 512, 0},
        {-512, 512, 0},
    };

    OpenYAMM::Game::IndoorFace floor = {};
    floor.vertexIndices = {0, 1, 2, 3};
    floor.facetType = 3;
    floor.roomNumber = 1;
    mapData.faces = {floor};

    OpenYAMM::Game::IndoorSector dummySector = {};
    OpenYAMM::Game::IndoorSector sector = {};
    sector.floorCount = 1;
    sector.faceCount = 1;
    sector.nonBspFaceCount = 1;
    sector.minX = -512;
    sector.maxX = 512;
    sector.minY = -512;
    sector.maxY = 512;
    sector.minZ = -512;
    sector.maxZ = 2048;
    sector.floorFaceIds = {0};
    sector.faceIds = {0};
    sector.nonBspFaceIds = {0};
    mapData.sectors = {dummySector, sector};

    std::optional<OpenYAMM::Game::MapDeltaData> mapDeltaData = OpenYAMM::Game::MapDeltaData{};
    std::optional<OpenYAMM::Game::EventRuntimeState> eventRuntimeState = OpenYAMM::Game::EventRuntimeState{};
    OpenYAMM::Game::IndoorMovementController movementController(mapData, &mapDeltaData, &eventRuntimeState);
    OpenYAMM::Game::ItemTable itemTable = {};
    OpenYAMM::Game::IndoorPartyRuntime partyRuntime(std::move(movementController), itemTable);
    partyRuntime.initializeEyePosition(0.0f, 0.0f, 928.0f, true);

    REQUIRE_FALSE(partyRuntime.movementState().grounded);
    const int initialHealth = partyRuntime.party().totalHealth();

    for (int i = 0; i < 80 && partyRuntime.party().lastFallDamageDistance() <= 0.0f; ++i)
    {
        partyRuntime.update(0.0f, 0.0f, false, false, 0.1f);
    }

    CHECK(partyRuntime.movementState().grounded);
    CHECK_GT(partyRuntime.party().lastFallDamageDistance(), 512.0f);
    CHECK_LT(partyRuntime.party().totalHealth(), initialHealth);
    CHECK_EQ(partyRuntime.party().lastStatus(), "fall damage");
}

TEST_CASE("indoor movement rejects standing clearance below body height")
{
    OpenYAMM::Game::IndoorMapData mapData = {};
    mapData.vertices = {
        {-256, -256, 0},
        {256, -256, 0},
        {256, 256, 0},
        {-256, 256, 0},
        {-256, -256, 100},
        {-256, 256, 100},
        {256, 256, 100},
        {256, -256, 100},
    };

    OpenYAMM::Game::IndoorFace floor = {};
    floor.vertexIndices = {0, 1, 2, 3};
    floor.facetType = 3;
    floor.roomNumber = 1;

    OpenYAMM::Game::IndoorFace ceiling = {};
    ceiling.vertexIndices = {4, 5, 6, 7};
    ceiling.facetType = 5;
    ceiling.roomNumber = 1;

    mapData.faces = {floor, ceiling};

    OpenYAMM::Game::IndoorSector dummySector = {};
    OpenYAMM::Game::IndoorSector sector = {};
    sector.floorCount = 1;
    sector.ceilingCount = 1;
    sector.faceCount = 2;
    sector.nonBspFaceCount = 2;
    sector.minX = -256;
    sector.maxX = 256;
    sector.minY = -256;
    sector.maxY = 256;
    sector.minZ = 0;
    sector.maxZ = 300;
    sector.floorFaceIds = {0};
    sector.ceilingFaceIds = {1};
    sector.faceIds = {0, 1};
    sector.nonBspFaceIds = {0, 1};
    mapData.sectors = {dummySector, sector};

    std::optional<OpenYAMM::Game::MapDeltaData> mapDeltaData = OpenYAMM::Game::MapDeltaData{};
    std::optional<OpenYAMM::Game::EventRuntimeState> eventRuntimeState = OpenYAMM::Game::EventRuntimeState{};
    OpenYAMM::Game::IndoorMovementController movementController(mapData, &mapDeltaData, &eventRuntimeState);
    const OpenYAMM::Game::IndoorBodyDimensions body{37.0f, 160.0f};
    OpenYAMM::Game::IndoorMoveState state = {};
    state.x = 300.0f;
    state.y = 0.0f;
    state.footZ = 0.0f;
    state.eyeHeight = body.height;
    state.sectorId = 1;
    state.eyeSectorId = 1;
    state.supportFaceIndex = 0;
    state.grounded = true;

    const OpenYAMM::Game::IndoorMoveState resolved =
        movementController.resolveMove(state, body, -256.0f, 0.0f, false, 0.5f);

    CHECK(resolved.x > 250.0f);
    CHECK_EQ(resolved.footZ, doctest::Approx(state.footZ));
}

TEST_CASE("indoor movement rejects low ceiling even when body top starts above it")
{
    OpenYAMM::Game::IndoorMapData mapData = {};
    mapData.vertices = {
        {-256, -256, 0},
        {256, -256, 0},
        {256, 256, 0},
        {-256, 256, 0},
        {-256, -256, 100},
        {-256, 256, 100},
        {256, 256, 100},
        {256, -256, 100},
    };

    OpenYAMM::Game::IndoorFace floor = {};
    floor.vertexIndices = {0, 1, 2, 3};
    floor.facetType = 3;
    floor.roomNumber = 1;

    OpenYAMM::Game::IndoorFace ceiling = {};
    ceiling.vertexIndices = {4, 5, 6, 7};
    ceiling.facetType = 5;
    ceiling.roomNumber = 1;

    mapData.faces = {floor, ceiling};

    OpenYAMM::Game::IndoorSector dummySector = {};
    OpenYAMM::Game::IndoorSector sector = {};
    sector.floorCount = 1;
    sector.ceilingCount = 1;
    sector.faceCount = 2;
    sector.nonBspFaceCount = 2;
    sector.minX = -256;
    sector.maxX = 256;
    sector.minY = -256;
    sector.maxY = 256;
    sector.minZ = 0;
    sector.maxZ = 300;
    sector.floorFaceIds = {0};
    sector.ceilingFaceIds = {1};
    sector.faceIds = {0, 1};
    sector.nonBspFaceIds = {0, 1};
    mapData.sectors = {dummySector, sector};

    std::optional<OpenYAMM::Game::MapDeltaData> mapDeltaData = OpenYAMM::Game::MapDeltaData{};
    std::optional<OpenYAMM::Game::EventRuntimeState> eventRuntimeState = OpenYAMM::Game::EventRuntimeState{};
    OpenYAMM::Game::IndoorMovementController movementController(mapData, &mapDeltaData, &eventRuntimeState);
    const OpenYAMM::Game::IndoorBodyDimensions body{37.0f, 160.0f};
    OpenYAMM::Game::IndoorMoveState state = {};
    state.x = 0.0f;
    state.y = 0.0f;
    state.footZ = 0.0f;
    state.eyeHeight = body.height;
    state.sectorId = 1;
    state.eyeSectorId = 1;
    state.supportFaceIndex = 0;
    state.grounded = true;

    const OpenYAMM::Game::IndoorMoveState resolved =
        movementController.resolveMove(state, body, 0.0f, 0.0f, false, 0.25f);

    CHECK_EQ(resolved.footZ, doctest::Approx(state.footZ));
    CHECK(resolved.grounded);
}

TEST_CASE("indoor flying movement can rise below nearby floor surfaces")
{
    OpenYAMM::Game::IndoorMapData mapData = {};
    mapData.vertices = {
        {-256, -256, 50},
        {256, -256, 50},
        {256, 256, 50},
        {-256, 256, 50},
        {-256, -256, 200},
        {-256, 256, 200},
        {256, 256, 200},
        {256, -256, 200},
    };

    OpenYAMM::Game::IndoorFace floor = {};
    floor.vertexIndices = {0, 1, 2, 3};
    floor.facetType = 3;
    floor.roomNumber = 1;

    OpenYAMM::Game::IndoorFace ceiling = {};
    ceiling.vertexIndices = {4, 5, 6, 7};
    ceiling.facetType = 5;
    ceiling.roomNumber = 1;

    mapData.faces = {floor, ceiling};

    OpenYAMM::Game::IndoorSector dummySector = {};
    OpenYAMM::Game::IndoorSector sector = {};
    sector.floorCount = 1;
    sector.ceilingCount = 1;
    sector.faceCount = 2;
    sector.nonBspFaceCount = 2;
    sector.minX = -256;
    sector.maxX = 256;
    sector.minY = -256;
    sector.maxY = 256;
    sector.minZ = -64;
    sector.maxZ = 256;
    sector.floorFaceIds = {0};
    sector.ceilingFaceIds = {1};
    sector.faceIds = {0, 1};
    sector.nonBspFaceIds = {0, 1};
    mapData.sectors = {dummySector, sector};

    std::optional<OpenYAMM::Game::MapDeltaData> mapDeltaData = OpenYAMM::Game::MapDeltaData{};
    std::optional<OpenYAMM::Game::EventRuntimeState> eventRuntimeState = OpenYAMM::Game::EventRuntimeState{};
    OpenYAMM::Game::IndoorMovementController movementController(mapData, &mapDeltaData, &eventRuntimeState);
    const OpenYAMM::Game::IndoorBodyDimensions body{4.0f, 20.0f};
    OpenYAMM::Game::IndoorMoveState state = {};
    state.x = 0.0f;
    state.y = 0.0f;
    state.footZ = 0.0f;
    state.eyeHeight = body.height;
    state.verticalVelocity = 16.0f;
    state.sectorId = 1;
    state.eyeSectorId = 1;
    state.supportFaceIndex = static_cast<size_t>(-1);
    state.grounded = false;

    const OpenYAMM::Game::IndoorMoveState resolved =
        movementController.resolveMove(
            state,
            body,
            0.0f,
            0.0f,
            false,
            0.25f,
            nullptr,
            std::nullopt,
            false,
            nullptr,
            true);

    CHECK(resolved.footZ > state.footZ);
    CHECK_FALSE(resolved.grounded);
}

TEST_CASE("indoor flying movement is not clamped by portal ceiling samples")
{
    OpenYAMM::Game::IndoorMapData mapData = {};
    mapData.vertices = {
        {-256, -256, 0},
        {256, -256, 0},
        {256, 256, 0},
        {-256, 256, 0},
        {-256, -256, 101},
        {-256, 256, 101},
        {256, 256, 101},
        {256, -256, 101},
    };

    OpenYAMM::Game::IndoorFace floor = {};
    floor.vertexIndices = {0, 1, 2, 3};
    floor.facetType = 3;
    floor.roomNumber = 1;

    OpenYAMM::Game::IndoorFace portalCeiling = {};
    portalCeiling.vertexIndices = {4, 5, 6, 7};
    portalCeiling.facetType = 5;
    portalCeiling.roomNumber = 1;
    portalCeiling.roomBehindNumber = 2;
    portalCeiling.isPortal = true;
    portalCeiling.attributes = OpenYAMM::Game::faceAttributeBit(OpenYAMM::Game::FaceAttribute::IsPortal);

    mapData.faces = {floor, portalCeiling};

    OpenYAMM::Game::IndoorSector dummySector = {};
    OpenYAMM::Game::IndoorSector sector = {};
    sector.floorCount = 1;
    sector.ceilingCount = 1;
    sector.faceCount = 2;
    sector.nonBspFaceCount = 2;
    sector.minX = -256;
    sector.maxX = 256;
    sector.minY = -256;
    sector.maxY = 256;
    sector.minZ = 0;
    sector.maxZ = 256;
    sector.floorFaceIds = {0};
    sector.ceilingFaceIds = {1};
    sector.faceIds = {0, 1};
    sector.nonBspFaceIds = {0, 1};
    sector.portalFaceIds = {1};
    mapData.sectors = {dummySector, sector};

    std::optional<OpenYAMM::Game::MapDeltaData> mapDeltaData = OpenYAMM::Game::MapDeltaData{};
    std::optional<OpenYAMM::Game::EventRuntimeState> eventRuntimeState = OpenYAMM::Game::EventRuntimeState{};
    OpenYAMM::Game::IndoorMovementController movementController(mapData, &mapDeltaData, &eventRuntimeState);
    const OpenYAMM::Game::IndoorBodyDimensions body{4.0f, 100.0f};
    OpenYAMM::Game::IndoorMoveState state = {};
    state.x = 0.0f;
    state.y = 0.0f;
    state.footZ = 0.0f;
    state.eyeHeight = body.height;
    state.verticalVelocity = 128.0f;
    state.sectorId = 1;
    state.eyeSectorId = 1;
    state.supportFaceIndex = static_cast<size_t>(-1);
    state.grounded = false;

    const OpenYAMM::Game::IndoorMoveState resolved =
        movementController.resolveMove(
            state,
            body,
            0.0f,
            0.0f,
            false,
            1.0f / 128.0f,
            nullptr,
            std::nullopt,
            false,
            nullptr,
            true);

    CHECK(resolved.footZ > state.footZ + 0.9f);
    CHECK_FALSE(resolved.grounded);
}

TEST_CASE("event revealed outdoor bmodel collision updates party and actor movement caches")
{
    OpenYAMM::Game::OutdoorMapData mapData = {};
    mapData.heightMap.assign(
        OpenYAMM::Game::OutdoorMapData::TerrainWidth * OpenYAMM::Game::OutdoorMapData::TerrainHeight,
        0);
    mapData.attributeMap.assign(
        OpenYAMM::Game::OutdoorMapData::TerrainWidth * OpenYAMM::Game::OutdoorMapData::TerrainHeight,
        0);

    OpenYAMM::Game::OutdoorBModel bmodel = {};
    bmodel.vertices.push_back({128, -128, 0});
    bmodel.vertices.push_back({128, 128, 0});
    bmodel.vertices.push_back({128, 128, 256});
    bmodel.vertices.push_back({128, -128, 256});

    OpenYAMM::Game::OutdoorBModelFace face = {};
    face.attributes =
        OpenYAMM::Game::faceAttributeBit(OpenYAMM::Game::FaceAttribute::Invisible)
        | OpenYAMM::Game::faceAttributeBit(OpenYAMM::Game::FaceAttribute::Untouchable);
    face.vertexIndices = {0, 1, 2, 3};
    face.planeNormalX = -65536;
    face.planeNormalY = 0;
    face.planeNormalZ = 0;
    face.polygonType = 1;
    bmodel.faces.push_back(face);
    mapData.bmodels.push_back(bmodel);

    OpenYAMM::Game::OutdoorMovementController movementController(
        mapData,
        std::nullopt,
        std::nullopt,
        std::nullopt,
        std::nullopt);
    const uint32_t revealedAttributes =
        OpenYAMM::Game::faceAttributeBit(OpenYAMM::Game::FaceAttribute::Invisible);
    movementController.setFaceAttributes(0, 0, revealedAttributes);

    const OpenYAMM::Game::OutdoorMoveState partyStart = movementController.initializeState(0.0f, 0.0f, 0.0f);
    const OpenYAMM::Game::OutdoorMoveState partyResolved = movementController.resolveMove(
        partyStart,
        512.0f,
        0.0f,
        0.0f,
        false,
        false,
        false,
        false,
        false,
        512.0f,
        0.0f,
        4000.0f,
        0.5f);

    CHECK(partyResolved.x < 128.0f);

    OpenYAMM::Game::OutdoorMoveState actorStart = movementController.initializeStateForBody(0.0f, 32.0f, 0.0f, 40.0f);
    std::vector<size_t> contactedActorIndices;
    bx::Vec3 actorResolvedVelocity = {0.0f, 0.0f, 0.0f};
    bool actorResolvedVelocityUpdatesYaw = false;
    const OpenYAMM::Game::OutdoorMoveState actorResolved = movementController.resolveOutdoorActorMove(
        actorStart,
        OpenYAMM::Game::OutdoorBodyDimensions{40.0f, 128.0f},
        512.0f,
        128.0f,
        0.0f,
        false,
        0.5f,
        &contactedActorIndices,
        std::nullopt,
        &actorResolvedVelocity,
        &actorResolvedVelocityUpdatesYaw);

    CHECK(actorResolved.x < 128.0f);
    CHECK(actorResolved.y > actorStart.y);
    CHECK(actorResolvedVelocity.x == doctest::Approx(0.0f).epsilon(0.01));
    CHECK(actorResolvedVelocity.y > 0.0f);
    CHECK(actorResolvedVelocityUpdatesYaw);
}

TEST_CASE("recovery enchant increases recovery progress")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    const std::optional<uint16_t> recoveryEnchantId = findSpecialEnchantId(
        gameData.specialItemEnchantTable,
        OpenYAMM::Game::SpecialItemEnchantKind::Recovery);
    REQUIRE(recoveryEnchantId.has_value());

    OpenYAMM::Game::Party party = {};
    party.setItemTable(&gameData.itemTable);
    party.setItemEnchantTables(&gameData.standardItemEnchantTable, &gameData.specialItemEnchantTable);
    party.seed(createRegressionPartySeed());

    OpenYAMM::Game::Character *pMember = party.member(0);
    const OpenYAMM::Game::ItemDefinition *pRingDefinition = gameData.itemTable.get(137);
    REQUIRE(pMember != nullptr);
    REQUIRE(pRingDefinition != nullptr);

    OpenYAMM::Game::InventoryItem enchantedRing = {
        .objectDescriptionId = pRingDefinition->itemId,
        .width = pRingDefinition->inventoryWidth,
        .height = pRingDefinition->inventoryHeight,
        .specialEnchantId = *recoveryEnchantId,
    };
    std::optional<OpenYAMM::Game::InventoryItem> heldReplacement;

    REQUIRE(party.tryEquipItemOnMember(
        0,
        OpenYAMM::Game::EquipmentSlot::Ring1,
        enchantedRing,
        std::nullopt,
        false,
        heldReplacement));

    CHECK(std::abs(pMember->recoveryProgressMultiplier - 1.5f) < 0.001f);

    pMember->recoverySecondsRemaining = 2.0f;
    party.updateRecovery(1.0f);

    CHECK(std::abs(pMember->recoverySecondsRemaining - 0.5f) < 0.001f);
}

TEST_CASE("running halves party recovery progress")
{
    OpenYAMM::Game::Party party = {};
    party.seed(createRegressionPartySeed());

    OpenYAMM::Game::Character *pMember = party.member(0);
    REQUIRE(pMember != nullptr);

    pMember->recoverySecondsRemaining = 2.0f;
    party.updateRecovery(1.0f, 0.5f);

    CHECK(pMember->recoverySecondsRemaining == doctest::Approx(1.5f));
}

TEST_CASE("passive regeneration skill restores hit points over time")
{
    OpenYAMM::Game::Party party = {};
    party.seed(createRegressionPartySeed());

    OpenYAMM::Game::Character *pMember = party.member(0);
    REQUIRE(pMember != nullptr);

    pMember->maxHealth = 200;
    pMember->health = 1;
    pMember->skills["Regeneration"] = {"Regeneration", 200, OpenYAMM::Game::SkillMastery::Grandmaster};
    party.refreshDerivedState();

    CHECK(pMember->healthRegenPerSecond == doctest::Approx(80.0f));

    party.updateRecovery(1.0f);

    CHECK_EQ(pMember->health, 81);
}

TEST_CASE("leather expertise removes leather recovery penalty")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Character normal = makeRegressionPartyMember("Ariel", "Knight", "PC01-01", 1);
    OpenYAMM::Game::Character expert = normal;
    const uint32_t leatherArmorId = findFirstItemIdBySkillGroup(gameData.itemTable, "Leather");
    REQUIRE(leatherArmorId != 0);

    normal.equipment.armor = leatherArmorId;
    normal.skills["LeatherArmor"] = {"LeatherArmor", 1, OpenYAMM::Game::SkillMastery::Normal};
    expert.equipment.armor = leatherArmorId;
    expert.skills["LeatherArmor"] = {"LeatherArmor", 1, OpenYAMM::Game::SkillMastery::Expert};

    const OpenYAMM::Game::CharacterAttackProfile normalProfile =
        OpenYAMM::Game::GameMechanics::buildCharacterAttackProfile(
            normal,
            &gameData.itemTable,
            &gameData.spellTable);
    const OpenYAMM::Game::CharacterAttackProfile expertProfile =
        OpenYAMM::Game::GameMechanics::buildCharacterAttackProfile(
            expert,
            &gameData.itemTable,
            &gameData.spellTable);

    CHECK(normalProfile.meleeRecoverySeconds > expertProfile.meleeRecoverySeconds);
}

TEST_CASE("haste reduces player attack recovery")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Party party = {};
    party.setItemTable(&gameData.itemTable);
    party.seed(createRegressionPartySeed());

    OpenYAMM::Game::Character *pMember = party.member(0);
    REQUIRE(pMember != nullptr);
    pMember->equipment.mainHand = findFirstItemIdBySkillGroup(gameData.itemTable, "Sword");
    REQUIRE(pMember->equipment.mainHand != 0);
    pMember->skills["Sword"] = {"Sword", 1, OpenYAMM::Game::SkillMastery::Normal};

    const OpenYAMM::Game::CharacterAttackProfile baseProfile =
        OpenYAMM::Game::GameMechanics::buildCharacterAttackProfile(
            *pMember,
            &gameData.itemTable,
            &gameData.spellTable);

    party.applyPartyBuff(
        OpenYAMM::Game::PartyBuffId::Haste,
        60.0f,
        0,
        OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::Haste),
        1,
        OpenYAMM::Game::SkillMastery::Expert,
        0);

    const OpenYAMM::Game::CharacterAttackProfile hastedProfile =
        OpenYAMM::Game::GameMechanics::buildCharacterAttackProfile(
            *pMember,
            &gameData.itemTable,
            &gameData.spellTable);

    CHECK(hastedProfile.meleeRecoverySeconds < baseProfile.meleeRecoverySeconds);
}

TEST_CASE("haste reduces blaster attack recovery")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Party party = {};
    party.setItemTable(&gameData.itemTable);
    party.seed(createRegressionPartySeed());

    OpenYAMM::Game::Character *pMember = party.member(0);
    REQUIRE(pMember != nullptr);
    pMember->equipment.mainHand = findFirstItemIdBySkillGroup(gameData.itemTable, "Blaster");
    REQUIRE(pMember->equipment.mainHand != 0);
    pMember->skills["Blaster"] = {"Blaster", 1, OpenYAMM::Game::SkillMastery::Normal};

    const OpenYAMM::Game::CharacterAttackProfile baseProfile =
        OpenYAMM::Game::GameMechanics::buildCharacterAttackProfile(
            *pMember,
            &gameData.itemTable,
            &gameData.spellTable);

    party.applyPartyBuff(
        OpenYAMM::Game::PartyBuffId::Haste,
        60.0f,
        0,
        OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::Haste),
        1,
        OpenYAMM::Game::SkillMastery::Expert,
        0);

    const OpenYAMM::Game::CharacterAttackProfile hastedProfile =
        OpenYAMM::Game::GameMechanics::buildCharacterAttackProfile(
            *pMember,
            &gameData.itemTable,
            &gameData.spellTable);

    CHECK(baseProfile.rangedRecoverySeconds > hastedProfile.rangedRecoverySeconds);
    CHECK(hastedProfile.rangedRecoverySeconds == doctest::Approx(0.0833333f));
}

TEST_CASE("event experience variable awards direct member experience without learning bonus")
{
    OpenYAMM::Game::Party party = {};
    party.seed(createRegressionPartySeed());

    OpenYAMM::Game::Character *pFirst = party.member(0);
    OpenYAMM::Game::Character *pSecond = party.member(1);
    REQUIRE(pFirst != nullptr);
    REQUIRE(pSecond != nullptr);

    pFirst->skills["Learning"] = {"Learning", 10, OpenYAMM::Game::SkillMastery::Grandmaster};
    pSecond->conditions.set(static_cast<size_t>(OpenYAMM::Game::CharacterCondition::Dead));

    const std::optional<OpenYAMM::Game::ScriptedEventProgram> scriptedProgram = loadSyntheticScriptedProgram(
        "evt.map[1] = function()\n"
        "    evt._BeginEvent(1)\n"
        "    evt.ForPlayer(evt.Players.All)\n"
        "    evt.Add(13, 50)\n"
        "    return\n"
        "end\n",
        "@SyntheticExperience.lua",
        OpenYAMM::Game::ScriptedEventScope::Map);
    REQUIRE(scriptedProgram.has_value());

    OpenYAMM::Game::EventRuntime eventRuntime = {};
    OpenYAMM::Game::EventRuntimeState runtimeState = {};

    REQUIRE(eventRuntime.executeEventById(scriptedProgram, std::nullopt, 1, runtimeState, &party, nullptr));
    CHECK_EQ(pFirst->experience, 50u);
    CHECK_EQ(pSecond->experience, 50u);
}

TEST_CASE("event scripts reach the sixth member by index, and everyone by Players.All")
{
    using namespace OpenYAMM::Game;
    PartySeed seed = createRegressionPartySeed();
    while (seed.members.size() < Party::MaxMembers)
    {
        seed.members.push_back(seed.members.front());
    }
    Party party = {};
    party.seed(seed);
    REQUIRE_EQ(party.members().size(), 6);
    CHECK(party.isFull());

    const std::optional<ScriptedEventProgram> program = loadSyntheticScriptedProgram(
        "evt.map[1] = function()\n"
        "    evt._BeginEvent(1)\n"
        "    evt.ForPlayer(evt.GetPartyMemberCount() - 1)\n"
        "    evt.Add(13, 50)\n"
        "    evt.ForPlayer(evt.Players.Player5)\n"
        "    evt.Add(13, 50)\n"
        "    return\n"
        "end\n"
        "evt.map[2] = function()\n"
        "    evt._BeginEvent(2)\n"
        "    evt.ForPlayer(evt.Players.All)\n"
        "    evt.Add(13, 1)\n"
        "    return\n"
        "end\n",
        "@SyntheticSixthMember.lua", ScriptedEventScope::Map);
    REQUIRE(program.has_value());
    EventRuntime eventRuntime = {};
    EventRuntimeState runtimeState = {};

    for (uint32_t eventId : {1u, 2u})
    {
        REQUIRE(eventRuntime.executeEventById(program, std::nullopt, eventId, runtimeState, &party, nullptr));

        for (size_t member = 0; member < 6; ++member)
        {
            CAPTURE(eventId);
            CAPTURE(member);
            CHECK_EQ(party.member(member)->experience, (member == 5 ? 100u : 0u) + (eventId - 1));
        }
    }
}

TEST_CASE("lua evt.GiveItem grants an item identified when asked (audit FCOR-2-82)")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    const std::optional<OpenYAMM::Game::ScriptedEventProgram> scriptedProgram = loadSyntheticScriptedProgram(
        "evt.map[1] = function()\n"
        "    for _ = 1, 20 do\n"
        "        evt.GiveItem(5, 12)\n"
        "        evt.GiveItem(5, 12, {identified = true})\n"
        "    end\n"
        "end\n",
        "@SyntheticGiveItem.lua",
        OpenYAMM::Game::ScriptedEventScope::Map);
    REQUIRE(scriptedProgram.has_value());

    OpenYAMM::Game::Party party = {};
    party.setItemTable(&gameData.itemTable);
    party.setItemEnchantTables(&gameData.standardItemEnchantTable, &gameData.specialItemEnchantTable);
    party.seed(createRegressionPartySeed());
    OpenYAMM::Game::EventRuntime eventRuntime = {};
    OpenYAMM::Game::EventRuntimeState runtimeState = {};
    REQUIRE(eventRuntime.executeEventById(scriptedProgram, std::nullopt, 1, runtimeState, &party, nullptr));
    REQUIRE_EQ(runtimeState.grantedItems.size(), 40u);
    bool plainUnidentified = false;

    for (size_t index = 0; index < runtimeState.grantedItems.size(); ++index)
    {
        const OpenYAMM::Game::InventoryItem &item = runtimeState.grantedItems[index];
        const OpenYAMM::Game::ItemDefinition *pDefinition = gameData.itemTable.get(item.objectDescriptionId);
        REQUIRE(pDefinition != nullptr);
        CHECK_EQ(pDefinition->equipStat, "Amulet");

        if (index % 2 == 1)
        {
            CHECK(item.identified);
        }
        else
        {
            plainUnidentified = plainUnidentified || !item.identified;
        }
    }

    // Without the option an amulet keeps the generator's state: unidentified.
    CHECK(plainUnidentified);
}

TEST_CASE("lua evt.GiveItem with {enchant = true} rolls a fixed item's loot enchantment (Xeen's gemsmiths, D-255)")
{
    constexpr uint32_t LeatherJerkin = 84;
    constexpr size_t Gifts = 80;
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    const std::optional<OpenYAMM::Game::ScriptedEventProgram> scriptedProgram = loadSyntheticScriptedProgram(
        "evt.map[1] = function()\n"
        "    for _ = 1, 80 do\n"
        "        evt.GiveItem(5, 0, 84, {enchant = true, identified = true})\n"
        "    end\n"
        "    for _ = 1, 80 do\n"
        "        evt.GiveItem(5, 0, 84)\n"
        "        evt.GiveItem(5, 0, 84, {identified = true})\n"
        "    end\n"
        "end\n",
        "@SyntheticGiveItemEnchant.lua",
        OpenYAMM::Game::ScriptedEventScope::Map);
    REQUIRE(scriptedProgram.has_value());

    std::ifstream mawItems(
        std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/engine/rulesets/maw/data/items.yml");
    const std::string mawItemsText((std::istreambuf_iterator<char>(mawItems)), std::istreambuf_iterator<char>());
    OpenYAMM::Game::MawItemData mawItemData;
    std::string error;
    REQUIRE_MESSAGE(mawItemData.loadFromYaml(mawItemsText, error), error);
    OpenYAMM::Game::MawRules maw(OpenYAMM::Game::RulesetOptions{}, OpenYAMM::Game::MawMapLevels{}, mawItemData);

    for (const OpenYAMM::Game::GameRules *pRules : {&OpenYAMM::Game::standardGameRules(), &maw.gameRules()})
    {
        CAPTURE(pRules == &maw.gameRules());
        OpenYAMM::Game::Party party = {};
        party.setRules(pRules);
        party.setItemTable(&gameData.itemTable);
        party.setItemEnchantTables(&gameData.standardItemEnchantTable, &gameData.specialItemEnchantTable);
        party.seed(createRegressionPartySeed());
        OpenYAMM::Game::EventRuntime eventRuntime = {};
        OpenYAMM::Game::EventRuntimeState runtimeState = {};
        REQUIRE(eventRuntime.executeEventById(scriptedProgram, std::nullopt, 1, runtimeState, &party, nullptr));
        REQUIRE_EQ(runtimeState.grantedItems.size(), 3 * Gifts);
        size_t enchanted = 0;

        for (size_t index = 0; index < runtimeState.grantedItems.size(); ++index)
        {
            const OpenYAMM::Game::InventoryItem &item = runtimeState.grantedItems[index];
            const bool hasEnchantment = item.standardEnchantId != 0 || item.specialEnchantId != 0
                || item.rulesetFields.secondStandardEnchantId != 0;
            // The fixed item stays itself (no ruleset swaps it for an artifact).
            CHECK_EQ(item.objectDescriptionId, LeatherJerkin);
            CHECK_EQ(item.artifactId, 0);

            if (index < Gifts)
            {
                CHECK(item.identified);
                enchanted += hasEnchantment ? 1 : 0;
            }
            else
            {
                // Without the option the level stays ignored, as MM6-MM8 scripts expect.
                CHECK_FALSE(hasEnchantment);
                CHECK_EQ(item.rulesetFields.lootRarity, 0);

                if ((index - Gifts) % 2 == 1)
                {
                    CHECK(item.identified);
                }
            }
        }

        // Level 5 enchants some and leaves some plain.
        CHECK_GT(enchanted, 0u);
        CHECK_LT(enchanted, Gifts);
    }
}

TEST_CASE("lua event runtime supports evt jump alias")
{
    const std::optional<OpenYAMM::Game::ScriptedEventProgram> scriptedProgram = loadSyntheticScriptedProgram(
        "evt.map[1] = function()\n"
        "    evt._BeginEvent(1)\n"
        "    evt.Jump(90, 0, 10)\n"
        "    evt.StatusText(\"jump ok\")\n"
        "    return\n"
        "end\n",
        "@SyntheticJump.lua",
        OpenYAMM::Game::ScriptedEventScope::Map);
    REQUIRE(scriptedProgram.has_value());

    OpenYAMM::Game::EventRuntime eventRuntime = {};
    OpenYAMM::Game::EventRuntimeState runtimeState = {};

    REQUIRE(eventRuntime.executeEventById(scriptedProgram, std::nullopt, 1, runtimeState, nullptr, nullptr));
    REQUIRE_FALSE(runtimeState.statusMessages.empty());
    CHECK_EQ(runtimeState.statusMessages.back(), "jump ok");
}

TEST_CASE("lua event runtime queues transient world effects and rigid models")
{
    const std::optional<OpenYAMM::Game::ScriptedEventProgram> scriptedProgram = loadSyntheticScriptedProgram(
        "evt.map[1] = function()\n"
        "    evt.SpawnWorldEffect('mm9:column_of_fire', 10, 20, 30, 2.5, 0.75)\n"
        "    evt.SpawnWorldModel('models/example.glb', 40, 50, 60, 3.5, 1.25, 'turn')\n"
        "end\n",
        "@SyntheticWorldFx.lua",
        OpenYAMM::Game::ScriptedEventScope::Map);
    REQUIRE(scriptedProgram.has_value());

    OpenYAMM::Game::EventRuntime eventRuntime = {};
    OpenYAMM::Game::EventRuntimeState runtimeState = {};
    REQUIRE(eventRuntime.executeEventById(scriptedProgram, std::nullopt, 1, runtimeState, nullptr, nullptr));

    REQUIRE_EQ(runtimeState.worldEffectRequests.size(), 1u);
    CHECK_EQ(runtimeState.worldEffectRequests.front().id, "mm9:column_of_fire");
    const std::array<float, 3> expectedEffectPosition = {10.0f, 20.0f, 30.0f};
    CHECK_EQ(runtimeState.worldEffectRequests.front().position, expectedEffectPosition);
    CHECK_EQ(runtimeState.worldEffectRequests.front().scale, doctest::Approx(2.5f));
    CHECK_EQ(runtimeState.worldEffectRequests.front().yawRadians, doctest::Approx(0.75f));

    REQUIRE_EQ(runtimeState.worldModelRequests.size(), 1u);
    CHECK_EQ(runtimeState.worldModelRequests.front().assetPath, "models/example.glb");
    CHECK_EQ(runtimeState.worldModelRequests.front().clipName, "turn");
    const std::array<float, 3> expectedModelPosition = {40.0f, 50.0f, 60.0f};
    CHECK_EQ(runtimeState.worldModelRequests.front().position, expectedModelPosition);
    CHECK_EQ(runtimeState.worldModelRequests.front().scale, doctest::Approx(3.5f));
    CHECK_EQ(runtimeState.worldModelRequests.front().yawRadians, doctest::Approx(1.25f));
}

TEST_CASE("lua random jump advances between repeated event activations")
{
    // A player's report (2026-11-24): the rings in Xeen's campfires and every other event loot came in one fixed order.
    // The event rolls were an LCG seeded from the first event and the hour, the same in every game, and its low bits
    // alternate (a 50/50 jump strictly took turns). Now a fixed seed repeats its sequence (tests), and an unseeded
    // runtime state seeds itself from the system's random source.
    const std::optional<OpenYAMM::Game::ScriptedEventProgram> scriptedProgram = loadSyntheticScriptedProgram(
        "evt.map[1] = function()\n"
        "    evt._BeginEvent(1)\n"
        "    local rolls = {}\n"
        "    for i = 1, 24 do\n"
        "        rolls[#rolls + 1] = tostring(evt._RandomJump(451, 1, {2, 5, 8, 11, 14, 20}))\n"
        "    end\n"
        "    local coins = {}\n"
        "    for i = 1, 24 do\n"
        "        coins[#coins + 1] = tostring(evt._RandomJump(452, 1, {1, 2}))\n"
        "    end\n"
        "    evt.StatusText(table.concat(rolls, ',') .. ';' .. table.concat(coins, ''))\n"
        "    return\n"
        "end\n",
        "@SyntheticRandomJump.lua",
        OpenYAMM::Game::ScriptedEventScope::Map);
    REQUIRE(scriptedProgram.has_value());

    const auto rollOnce = [&](uint64_t seed)
    {
        OpenYAMM::Game::EventRuntime eventRuntime = {};
        OpenYAMM::Game::EventRuntimeState runtimeState = {};
        runtimeState.eventRandomState = seed;
        REQUIRE(eventRuntime.executeEventById(scriptedProgram, std::nullopt, 1, runtimeState, nullptr, nullptr));
        REQUIRE_FALSE(runtimeState.statusMessages.empty());
        CHECK_NE(runtimeState.eventRandomState, 0u);
        return runtimeState.statusMessages.back();
    };

    const std::string seeded = rollOnce(1);
    CHECK_EQ(rollOnce(1), seeded);
    CHECK_NE(rollOnce(2), seeded);

    // Every target comes up, and the two-way jump does not simply take turns.
    for (const std::string target : {"2", "5", "8", "11", "14", "20"})
    {
        CHECK_NE(("," + seeded + ",").find("," + target + ","), std::string::npos);
    }

    const std::string coins = seeded.substr(seeded.find(';') + 1);
    CHECK_NE(coins, "121212121212121212121212");
    CHECK_NE(coins, "212121212121212121212121");

    // Two unseeded runs (two games, or a reload) roll differently: 6^24 * 2^24 outcomes.
    CHECK_NE(rollOnce(0), rollOnce(0));
}

TEST_CASE("history event additions with a zero argument record once per merged continent")
{
    const uint32_t historySevenVariable =
        static_cast<uint32_t>(OpenYAMM::Game::EvtVariable::HistoryBegin) + 6u;
    const std::optional<OpenYAMM::Game::ScriptedEventProgram> scriptedProgram = loadSyntheticScriptedProgram(
        "evt.map[1] = function()\n"
        "    evt._BeginEvent(1)\n"
        "    evt.Add(" + std::to_string(historySevenVariable) + ", 0)\n"
        "    return\n"
        "end\n",
        "@SyntheticScopedHistory.lua",
        OpenYAMM::Game::ScriptedEventScope::Map);
    REQUIRE(scriptedProgram.has_value());

    OpenYAMM::Game::EventRuntime eventRuntime = {};
    OpenYAMM::Game::EventRuntimeState runtimeState = {};
    runtimeState.variables[static_cast<uint32_t>(OpenYAMM::Game::EvtVariable::Hour)] = 6;

    OpenYAMM::Game::setActiveHistoryContinent(runtimeState, 2u);
    CHECK(runtimeState.historyEventTimesByContinent[2u].contains(1u));
    CHECK(runtimeState.historyEventTimesByContinent[2u].contains(2u));

    REQUIRE(eventRuntime.executeEventById(scriptedProgram, std::nullopt, 1, runtimeState, nullptr, nullptr));
    CHECK(runtimeState.historyEventTimesByContinent[2u].contains(7u));
    CHECK_FALSE(runtimeState.historyEventTimesByContinent[1u].contains(7u));
    CHECK_EQ(runtimeState.historyEventTimesByContinent[2u][7u], 360);
    runtimeState.variables[static_cast<uint32_t>(OpenYAMM::Game::EvtVariable::Hour)] = 7;
    REQUIRE(eventRuntime.executeEventById(scriptedProgram, std::nullopt, 1, runtimeState, nullptr, nullptr));
    CHECK_EQ(runtimeState.historyEventTimesByContinent[2u][7u], 360);

    OpenYAMM::Game::setActiveHistoryContinent(runtimeState, 1u);
    REQUIRE(eventRuntime.executeEventById(scriptedProgram, std::nullopt, 1, runtimeState, nullptr, nullptr));
    CHECK(runtimeState.historyEventTimesByContinent[1u].contains(1u));
    CHECK(runtimeState.historyEventTimesByContinent[1u].contains(7u));
    CHECK(runtimeState.historyEventTimesByContinent[2u].contains(7u));
    CHECK_EQ(runtimeState.historyEventTimesByContinent[1u][7u], 420);
    CHECK_EQ(runtimeState.historyEventTimesByContinent[2u][7u], 360);
}

TEST_CASE("lua SetSprite stores visibility and decoration id")
{
    const std::optional<OpenYAMM::Game::ScriptedEventProgram> scriptedProgram = loadSyntheticScriptedProgram(
        "evt.map[1] = function()\n"
        "    evt.SetSprite(300, 1, \"6tree06\")\n"
        "    evt.SetSprite(-339, 0, \"swrdstx\")\n"
        "    return\n"
        "end\n",
        "@SyntheticSetSprite.lua",
        OpenYAMM::Game::ScriptedEventScope::Map);
    REQUIRE(scriptedProgram.has_value());

    OpenYAMM::Game::EventRuntime eventRuntime = {};
    OpenYAMM::Game::EventRuntimeState runtimeState = {};

    REQUIRE(eventRuntime.executeEventById(scriptedProgram, std::nullopt, 1, runtimeState, nullptr, nullptr));

    const auto visibleIterator = runtimeState.spriteOverrides.find(300);
    REQUIRE(visibleIterator != runtimeState.spriteOverrides.end());
    CHECK_FALSE(visibleIterator->second.hidden);
    REQUIRE(visibleIterator->second.textureName.has_value());
    CHECK_EQ(*visibleIterator->second.textureName, "6tree06");

    const auto hiddenIterator = runtimeState.spriteOverrides.find(339);
    REQUIRE(hiddenIterator != runtimeState.spriteOverrides.end());
    CHECK(hiddenIterator->second.hidden);
    REQUIRE(hiddenIterator->second.textureName.has_value());
    CHECK_EQ(*hiddenIterator->second.textureName, "swrdstx");
}

TEST_CASE("level decoration script event id comes from legacy uEventID field")
{
    OpenYAMM::Game::IndoorEntity indoorEntity = {};
    indoorEntity.eventIdPrimary = 1;
    indoorEntity.eventIdSecondary = 376;
    CHECK_EQ(indoorEntity.scriptEventId(), 376u);
    CHECK_EQ(indoorEntity.spriteOverrideKey(7), 1u);

    indoorEntity.eventIdPrimary = 0;
    CHECK_EQ(indoorEntity.spriteOverrideKey(7), 7u);

    OpenYAMM::Game::OutdoorEntity outdoorEntity = {};
    outdoorEntity.eventIdPrimary = 1;
    outdoorEntity.eventIdSecondary = 376;
    CHECK_EQ(outdoorEntity.scriptEventId(), 376u);
    CHECK_EQ(outdoorEntity.spriteOverrideKey(7), 1u);

    outdoorEntity.eventIdPrimary = 0;
    CHECK_EQ(outdoorEntity.spriteOverrideKey(7), 7u);
}

TEST_CASE("MM6 small barrels are stat barrels and old saves refill their cask states")
{
    using namespace OpenYAMM::Game;
    DecorationTable decorationTable;
    REQUIRE(decorationTable.loadRows(loadSourceTabSeparatedRows("assets_dev/engine/data_tables/decoration_data.txt")));

    // The small barrel's hint reads "Keg", but MMerge lists it with the stat barrels (Icewind Keep, Discord).
    DecorationEntry smallBarrel = {};
    smallBarrel.internalName = "smlbarel";
    smallBarrel.hint = "Keg";
    const std::optional<InteractiveDecorationBindingSpec> spec =
        resolveInteractiveDecorationBindingSpec(smallBarrel, "smlbarel");
    REQUIRE(spec.has_value());
    CHECK_EQ(spec->family, InteractiveDecorationFamily::Barrel);
    CHECK_EQ(spec->baseEventId, 268u);

    std::vector<IndoorEntity> entities(3);
    entities[0].name = "smlbarel";
    entities[1].name = "smlbarel";
    entities[1].x = 300;
    entities[2].name = "bigbarel";
    entities[2].x = 600;

    // A cask stored 1 until opened and 0 after; a big barrel's colour stays as it was.
    EventRuntimeState state = {};
    state.decorVars[0] = 1;
    state.decorVars[1] = 0;
    state.decorVars[2] = 4;
    state.legacySmallBarrelDecorVars = true;
    refillLegacySmallBarrels(state, std::span<const IndoorEntity>(entities), decorationTable);
    CHECK_FALSE(state.legacySmallBarrelDecorVars);
    CHECK_GE(state.decorVars[0], 1);
    CHECK_LE(state.decorVars[0], 7);
    CHECK_EQ(state.decorVars[1], 0);
    CHECK_EQ(state.decorVars[2], 4);

    // Only marked states change.
    const std::array<uint8_t, 125> refilled = state.decorVars;
    state.decorVars[0] = 1;
    refillLegacySmallBarrels(state, std::span<const IndoorEntity>(entities), decorationTable);
    CHECK_EQ(state.decorVars[0], 1);
    CHECK_NE(refilled, std::array<uint8_t, 125>{});

    GameSaveData data = {};
    data.indoorSceneStates["6d15.blv"].eventRuntimeState = EventRuntimeState{};
    markLegacySmallBarrelDecorVars(data, 144);
    CHECK_FALSE(data.indoorSceneStates["6d15.blv"].eventRuntimeState->legacySmallBarrelDecorVars);
    markLegacySmallBarrelDecorVars(data, 143);
    CHECK(data.indoorSceneStates["6d15.blv"].eventRuntimeState->legacySmallBarrelDecorVars);
}

TEST_CASE("undead and vampires are immune by race or class, and old saves lose the mistaken Light and Dark")
{
    using namespace OpenYAMM::Game;
    const ClassRules rules;
    const auto immunities = [&rules](uint32_t raceId, const std::string &className)
    {
        Character member = {};
        member.raceId = raceId;
        member.className = className;
        rules.applyClassBonuses(member);
        return member.magicalImmunities;
    };

    CHECK(immunities(6, "Necromancer").mind);
    CHECK(immunities(6, "Necromancer").body);
    CHECK(immunities(0, "Lich").mind);
    CHECK(immunities(0, "Lich").body);
    CHECK(immunities(1, "Knight").mind);
    CHECK_FALSE(immunities(1, "Knight").body);
    CHECK(immunities(0, "Nosferatu").mind);
    CHECK_FALSE(immunities(0, "Knight").mind);
    CHECK_FALSE(immunities(0, "Knight").body);
    CHECK_FALSE(immunities(6, "Lich").light);
    CHECK_FALSE(immunities(6, "Lich").dark);

    Character lich = {};
    lich.permanentImmunities.light = true;
    lich.permanentImmunities.dark = true;
    lich.baseResistances.light = 65000;
    lich.baseResistances.dark = 65000;
    lich.baseResistances.fire = 20;
    GameSaveData data = {};
    data.party.members = {lich};
    data.party.adventurersInnMembers.push_back({lich, 0});

    migrateLegacyLichImmunities(data, 144);
    CHECK(data.party.members[0].permanentImmunities.light);

    migrateLegacyLichImmunities(data, 143);
    for (const Character *pCharacter : {&data.party.members[0], &data.party.adventurersInnMembers[0].character})
    {
        CHECK_FALSE(pCharacter->permanentImmunities.light);
        CHECK_FALSE(pCharacter->permanentImmunities.dark);
        CHECK_EQ(pCharacter->baseResistances.light, 0);
        CHECK_EQ(pCharacter->baseResistances.dark, 0);
        CHECK_EQ(pCharacter->baseResistances.fire, 20);
    }
}

TEST_CASE("regeneration never lifts the dead, and HP alone never clears Dead")
{
    using namespace OpenYAMM::Game;
    PartySeed seed = {};
    seed.members.resize(2);
    Party party = {};
    party.seed(seed);

    Character *pDead = party.member(0);
    Character *pUnconscious = party.member(1);
    REQUIRE(pDead != nullptr);
    REQUIRE(pUnconscious != nullptr);
    pDead->maxHealth = 50;
    pDead->health = -30;
    pDead->conditions.set(static_cast<size_t>(CharacterCondition::Dead));
    pDead->healthRegenPerSecond = 20.0f;
    pUnconscious->maxHealth = 50;
    pUnconscious->health = -2;
    pUnconscious->endurance = 10;
    pUnconscious->conditions.set(static_cast<size_t>(CharacterCondition::Unconscious));
    pUnconscious->healthRegenPerSecond = 20.0f;

    party.updateRecovery(3.0f);
    CHECK_EQ(pDead->health, -30);
    CHECK(pDead->conditions.test(static_cast<size_t>(CharacterCondition::Dead)));
    CHECK_GT(pUnconscious->health, 0);

    // A dead member's HP above zero (old saves, scripts) stays dead through a heal or a hit.
    pDead->health = 10;
    CHECK_FALSE(party.healMember(0, 5));
    party.adjustMemberHealth(0, -1);
    CHECK(pDead->conditions.test(static_cast<size_t>(CharacterCondition::Dead)));
    CHECK_FALSE(pDead->conditions.test(static_cast<size_t>(CharacterCondition::Unconscious)));

    REQUIRE(party.reviveMember(0, 1, false));
    CHECK_FALSE(pDead->conditions.test(static_cast<size_t>(CharacterCondition::Dead)));
}

TEST_CASE("a party shot holds the turn-based queue for at most two seconds")
{
    using namespace OpenYAMM::Game;
    GameplayProjectileService::ProjectileState projectile = {};
    projectile.turnBasedPendingAction = true;
    CHECK(GameplayProjectileService::holdsTurnBasedQueue(projectile));
    projectile.timeSinceCreatedTicks = 255;
    CHECK(GameplayProjectileService::holdsTurnBasedQueue(projectile));
    projectile.timeSinceCreatedTicks = 256;
    CHECK_FALSE(GameplayProjectileService::holdsTurnBasedQueue(projectile));
    projectile.timeSinceCreatedTicks = 0;
    projectile.isExpired = true;
    CHECK_FALSE(GameplayProjectileService::holdsTurnBasedQueue(projectile));
    projectile.isExpired = false;
    projectile.turnBasedPendingAction = false;
    CHECK_FALSE(GameplayProjectileService::holdsTurnBasedQueue(projectile));
}

TEST_CASE("fresh map barrel contents use random rolls for indoor and outdoor entities")
{
    using namespace OpenYAMM::Game;
    DecorationTable decorationTable;
    REQUIRE(decorationTable.loadRows(loadSourceTabSeparatedRows("assets_dev/engine/data_tables/decoration_data.txt")));

    std::vector<OutdoorEntity> outdoorEntities(130);
    std::vector<IndoorEntity> indoorEntities(130);
    for (size_t index = 0; index < outdoorEntities.size(); ++index)
    {
        outdoorEntities[index].name = "bigbarel";
        outdoorEntities[index].x = static_cast<int>(index * 100);
        indoorEntities[index].name = "bigbarel";
        indoorEntities[index].x = outdoorEntities[index].x;
    }
    outdoorEntities[0].eventIdSecondary = 500;
    indoorEntities[0].eventIdSecondary = 500;
    // The primary field is an override key, not the sprite's scripted event.
    outdoorEntities[1].eventIdPrimary = 42;
    indoorEntities[1].eventIdPrimary = 42;

    std::array<uint8_t, 125> firstVisit = {};
    std::array<uint8_t, 125> differentGame = {};
    std::array<uint8_t, 125> indoorVisit = {};
    initializeMapInteractiveDecorations(outdoorEntities, decorationTable, firstVisit, 123);
    initializeMapInteractiveDecorations(outdoorEntities, decorationTable, differentGame, 456);
    initializeMapInteractiveDecorations(indoorEntities, decorationTable, indoorVisit, 123);
    CHECK_EQ(firstVisit, indoorVisit);
    CHECK_NE(firstVisit, differentGame);
    std::set<uint8_t> contents(firstVisit.begin(), firstVisit.end());
    const std::set<uint8_t> possibleContents = {1, 2, 3, 4, 5, 6, 7};
    CHECK_EQ(contents, possibleContents);

    firstVisit[0] = 0;
    const std::array<uint8_t, 125> authoredState = firstVisit;
    initializeMapInteractiveDecorations(outdoorEntities, decorationTable, firstVisit, 789);
    CHECK_EQ(firstVisit, authoredState);
}

TEST_CASE("fresh map cauldron, bag and bucket contents follow the map's roll, not their spot")
{
    // A player's report (2026-11-24): the same spot held the same loot in every game. Cauldrons, bags and buckets took
    // their contents from their position; now from the map's fresh roll, as barrels already did.
    using namespace OpenYAMM::Game;
    DecorationTable decorationTable;
    REQUIRE(decorationTable.loadRows(loadSourceTabSeparatedRows("assets_dev/engine/data_tables/decoration_data.txt")));

    std::vector<OutdoorEntity> entities(120);
    const std::array<const char *, 3> names = {"cauld00", "bag01", "Bucket"};
    for (size_t index = 0; index < entities.size(); ++index)
    {
        entities[index].name = names[index % names.size()];
        entities[index].x = static_cast<int>(index * 100);
    }

    std::array<uint8_t, 125> firstGame = {};
    std::array<uint8_t, 125> sameSeed = {};
    std::array<uint8_t, 125> secondGame = {};
    initializeMapInteractiveDecorations(entities, decorationTable, firstGame, 123);
    initializeMapInteractiveDecorations(entities, decorationTable, sameSeed, 123);
    initializeMapInteractiveDecorations(entities, decorationTable, secondGame, 456);
    CHECK_EQ(firstGame, sameSeed);
    CHECK_NE(firstGame, secondGame);

    for (size_t index = 0; index < entities.size(); ++index)
    {
        const uint8_t maximum = index % names.size() == 2 ? 3 : 4;
        CHECK_GE(firstGame[index], 1);
        CHECK_LE(firstGame[index], maximum);
    }
}

TEST_CASE("interactive decoration rules cover MM6 and MM7 indoor loot decorations")
{
    auto makeDecoration = [](const std::string &internalName, const std::string &hint)
    {
        OpenYAMM::Game::DecorationEntry decoration = {};
        decoration.internalName = internalName;
        decoration.hint = hint;
        return decoration;
    };

    const std::optional<OpenYAMM::Game::InteractiveDecorationBindingSpec> mm6BarrelSpec =
        OpenYAMM::Game::resolveInteractiveDecorationBindingSpec(makeDecoration("bigbarel", "barrel"), "bigbarel");
    REQUIRE(mm6BarrelSpec.has_value());
    CHECK_EQ(mm6BarrelSpec->family, OpenYAMM::Game::InteractiveDecorationFamily::Barrel);
    CHECK_EQ(mm6BarrelSpec->baseEventId, 268u);
    CHECK_EQ(mm6BarrelSpec->eventCount, 8u);

    const std::optional<OpenYAMM::Game::InteractiveDecorationBindingSpec> mm7BarrelSpec =
        OpenYAMM::Game::resolveInteractiveDecorationBindingSpec(makeDecoration("7dec32", "barrel"), "7dec32");
    REQUIRE(mm7BarrelSpec.has_value());
    CHECK_EQ(mm7BarrelSpec->family, OpenYAMM::Game::InteractiveDecorationFamily::Barrel);
    CHECK_EQ(mm7BarrelSpec->baseEventId, 268u);
    CHECK_EQ(mm7BarrelSpec->eventCount, 8u);

    // The bare decNN names of the merged table are MM8 decorations: its metal bowls, elf statue and bones are not
    // barrels, trash heaps or casks (MM7's are 7dec32, 7dec01 and 7dec21, matched by their hints).
    CHECK_FALSE(OpenYAMM::Game::resolveInteractiveDecorationBindingSpec(makeDecoration("dec32", "metal bowls"), "dec32")
        .has_value());
    CHECK_FALSE(OpenYAMM::Game::resolveInteractiveDecorationBindingSpec(makeDecoration("dec01", "Elf Statue"), "dec01")
        .has_value());
    CHECK_FALSE(OpenYAMM::Game::resolveInteractiveDecorationBindingSpec(makeDecoration("dec21", "bones"), "dec21")
        .has_value());
    const std::optional<OpenYAMM::Game::InteractiveDecorationBindingSpec> mm7TrashSpec =
        OpenYAMM::Game::resolveInteractiveDecorationBindingSpec(makeDecoration("7dec01", "trash heap"), "7dec01");
    REQUIRE(mm7TrashSpec.has_value());
    CHECK_EQ(mm7TrashSpec->family, OpenYAMM::Game::InteractiveDecorationFamily::TrashHeap);
    // A fresh heap rolls armour (281), a weapon (282) or a misc item (283), never the searched heap (284).
    for (uint32_t seed = 0; seed < 6; ++seed)
    {
        CHECK_EQ(
            OpenYAMM::Game::interactiveDecorationEventId(
                OpenYAMM::Game::initialInteractiveDecorationState(mm7TrashSpec->family, seed),
                mm7TrashSpec->baseEventId, mm7TrashSpec->eventCount,
                mm7TrashSpec->hideWhenCleared, mm7TrashSpec->fixedEvent).value_or(0),
            281u + seed % 3u);
    }
    const std::optional<OpenYAMM::Game::InteractiveDecorationBindingSpec> mm7CaskSpec =
        OpenYAMM::Game::resolveInteractiveDecorationBindingSpec(makeDecoration("7dec21", "cask"), "7dec21");
    REQUIRE(mm7CaskSpec.has_value());
    CHECK_EQ(mm7CaskSpec->family, OpenYAMM::Game::InteractiveDecorationFamily::Cask);

    const std::optional<OpenYAMM::Game::InteractiveDecorationBindingSpec> mm7PedestalSpec =
        OpenYAMM::Game::resolveInteractiveDecorationBindingSpec(makeDecoration("dec75", "pedestal"), "dec75");
    REQUIRE(mm7PedestalSpec.has_value());
    CHECK_EQ(mm7PedestalSpec->baseEventId, 531u);
    CHECK_EQ(mm7PedestalSpec->initialState, 11u);

    const std::optional<OpenYAMM::Game::InteractiveDecorationBindingSpec> flourSackSpec =
        OpenYAMM::Game::resolveInteractiveDecorationBindingSpec(makeDecoration("floursac", "sack"), "floursac");
    REQUIRE(flourSackSpec.has_value());
    CHECK_EQ(flourSackSpec->family, OpenYAMM::Game::InteractiveDecorationFamily::FlourSack);
    CHECK_EQ(flourSackSpec->baseEventId, 1741u);
    CHECK_EQ(flourSackSpec->eventCount, 2u);
    CHECK(flourSackSpec->hideWhenCleared);
    CHECK_EQ(OpenYAMM::Game::initialInteractiveDecorationState(flourSackSpec->family, 13u), 1u);

    const std::optional<OpenYAMM::Game::InteractiveDecorationBindingSpec> largeBagSpec =
        OpenYAMM::Game::resolveInteractiveDecorationBindingSpec(makeDecoration("bag01", "bag"), "bag01");
    REQUIRE(largeBagSpec.has_value());
    CHECK_EQ(largeBagSpec->family, OpenYAMM::Game::InteractiveDecorationFamily::LargeBag);
    CHECK_EQ(largeBagSpec->baseEventId, 1743u);
    CHECK_EQ(largeBagSpec->eventCount, 5u);
    CHECK(largeBagSpec->hideWhenCleared);
    CHECK_EQ(OpenYAMM::Game::initialInteractiveDecorationState(largeBagSpec->family, 0u), 1u);
    CHECK_EQ(OpenYAMM::Game::initialInteractiveDecorationState(largeBagSpec->family, 3u), 4u);

    const std::optional<OpenYAMM::Game::InteractiveDecorationBindingSpec> smallBagSpec =
        OpenYAMM::Game::resolveInteractiveDecorationBindingSpec(makeDecoration("bag_A", "bag"), "bag_A");
    REQUIRE(smallBagSpec.has_value());
    CHECK_EQ(smallBagSpec->family, OpenYAMM::Game::InteractiveDecorationFamily::GoldBag);
    CHECK_EQ(smallBagSpec->baseEventId, 1747u);
    CHECK_EQ(smallBagSpec->eventCount, 5u);
    CHECK(smallBagSpec->hideWhenCleared);
    CHECK(smallBagSpec->fixedEvent);
    for (uint8_t state = 0; state <= smallBagSpec->eventCount; ++state)
    {
        const std::optional<uint16_t> eventId = OpenYAMM::Game::interactiveDecorationEventId(
            state, smallBagSpec->baseEventId, smallBagSpec->eventCount,
            smallBagSpec->hideWhenCleared, smallBagSpec->fixedEvent);
        if (state == smallBagSpec->eventCount)
        {
            CHECK_FALSE(eventId.has_value());
        }
        else
        {
            REQUIRE(eventId.has_value());
            CHECK_EQ(*eventId, 1747u);
        }
    }

    const std::optional<OpenYAMM::Game::InteractiveDecorationBindingSpec> bucketSpec =
        OpenYAMM::Game::resolveInteractiveDecorationBindingSpec(makeDecoration("Bucket", "bucket"), "Bucket");
    REQUIRE(bucketSpec.has_value());
    CHECK_EQ(bucketSpec->family, OpenYAMM::Game::InteractiveDecorationFamily::Bucket);
    CHECK_EQ(bucketSpec->baseEventId, 1755u);
    CHECK_EQ(bucketSpec->eventCount, 4u);
    CHECK_EQ(OpenYAMM::Game::initialInteractiveDecorationState(bucketSpec->family, 0u), 1u);
    CHECK_EQ(OpenYAMM::Game::initialInteractiveDecorationState(bucketSpec->family, 2u), 3u);

    const std::optional<OpenYAMM::Game::InteractiveDecorationBindingSpec> mm6TrashHeapSpec =
        OpenYAMM::Game::resolveInteractiveDecorationBindingSpec(makeDecoration("trasheap", "trash heap"), "trasheap");
    REQUIRE(mm6TrashHeapSpec.has_value());
    CHECK_EQ(mm6TrashHeapSpec->family, OpenYAMM::Game::InteractiveDecorationFamily::MightAndMagicSixTrashHeap);
    CHECK_EQ(mm6TrashHeapSpec->baseEventId, 1748u);
    CHECK_EQ(mm6TrashHeapSpec->eventCount, 2u);
    CHECK_EQ(OpenYAMM::Game::initialInteractiveDecorationState(mm6TrashHeapSpec->family, 27u), 1u);

    const std::optional<OpenYAMM::Game::InteractiveDecorationBindingSpec> mm7BeaconFireSpec =
        OpenYAMM::Game::resolveInteractiveDecorationBindingSpec(makeDecoration("dec61", "beacon fire"), "dec61");
    REQUIRE(mm7BeaconFireSpec.has_value());
    CHECK_EQ(mm7BeaconFireSpec->baseEventId, 550u);
    CHECK_EQ(mm7BeaconFireSpec->eventCount, 7u);
    CHECK(mm7BeaconFireSpec->useSeededInitialState);

    const std::optional<OpenYAMM::Game::InteractiveDecorationBindingSpec> mm8BeaconFireSpec =
        OpenYAMM::Game::resolveInteractiveDecorationBindingSpec(makeDecoration("dec40", "beacon fire"), "dec40");
    REQUIRE(mm8BeaconFireSpec.has_value());
    CHECK_EQ(mm8BeaconFireSpec->baseEventId, 543u);
    CHECK_EQ(mm8BeaconFireSpec->eventCount, 7u);
    CHECK(mm8BeaconFireSpec->useSeededInitialState);

    // MMerge's campfires by name (GlobalEventsNewHandler.lua): the MM6 fires give food; MM8's dec04 does not.
    const std::vector<std::pair<std::string, std::string>> campFires = {
        {"ckfyr00", "fire"}, {"cmpfyr00", "fire"}, {"fire01", "large fire"}, {"7dec02", "campfire"},
        {"dec24", "campfire"}, {"dec25", "campfire"}};
    for (const auto &[internalName, hint] : campFires)
    {
        CAPTURE(internalName);
        const std::optional<OpenYAMM::Game::InteractiveDecorationBindingSpec> campFireSpec =
            OpenYAMM::Game::resolveInteractiveDecorationBindingSpec(makeDecoration(internalName, hint), internalName);
        REQUIRE(campFireSpec.has_value());
        CHECK_EQ(campFireSpec->family, OpenYAMM::Game::InteractiveDecorationFamily::CampFire);
        CHECK_EQ(campFireSpec->baseEventId, 285u);
        CHECK_EQ(campFireSpec->eventCount, 2u);
        CHECK(campFireSpec->hideWhenCleared);
    }
    CHECK_FALSE(OpenYAMM::Game::resolveInteractiveDecorationBindingSpec(makeDecoration("dec04", "campfire"), "dec04")
        .has_value());

    CHECK_FALSE(OpenYAMM::Game::resolveInteractiveDecorationBindingSpec(makeDecoration("", "bag"), "").has_value());
}

TEST_CASE("legacy save decoration states follow MMerge's campfire list")
{
    using namespace OpenYAMM::Game;
    DecorationTable decorationTable;
    REQUIRE(decorationTable.loadRows(loadSourceTabSeparatedRows("assets_dev/engine/data_tables/decoration_data.txt")));

    // An old save numbered the barrels 0 and 2 and MM8's dec04 1; the MM6 cookpot fire before them was not counted.
    // Now the fire is 0 and the barrels 1 and 2; the fire with its own event (an ambush) is never interactive.
    std::vector<OutdoorEntity> entities(5);
    entities[0].name = "ckfyr00";
    entities[1].name = "bigbarel";
    entities[2].name = "dec04";
    entities[3].name = "bigbarel";
    entities[4].name = "ckfyr00";
    entities[4].eventIdSecondary = 222;

    const std::vector<int16_t> remap = legacyCampFireDecorVarRemap(entities, decorationTable);
    CHECK_EQ(remap, std::vector<int16_t>{1, -1, 2});

    EventRuntimeState state = {};
    state.decorVars[0] = 5;
    state.decorVars[1] = 1;
    state.decorVars[2] = 3;
    state.decorVars[40] = 9;
    state.legacyCampFireDecorVars = true;

    // Only marked states are renumbered (markLegacyCampFireDecorVars marks every map state of a save before 129).
    GameSaveData saveData = {};
    saveData.outdoorWorldStates["oute3.odm"].eventRuntimeState = EventRuntimeState{};
    markLegacyCampFireDecorVars(saveData, 129);
    CHECK_FALSE(saveData.outdoorWorldStates["oute3.odm"].eventRuntimeState->legacyCampFireDecorVars);
    markLegacyCampFireDecorVars(saveData, 128);
    CHECK(saveData.outdoorWorldStates["oute3.odm"].eventRuntimeState->legacyCampFireDecorVars);

    const Party party;
    renumberLegacyCampFireDecorVars(state, "oute3.odm", entities, decorationTable, party);
    CHECK_FALSE(state.legacyCampFireDecorVars);
    CHECK_EQ(state.decorVars[0], 0u);
    CHECK_EQ(state.decorVars[1], 5u);
    CHECK_EQ(state.decorVars[2], 3u);
    CHECK_EQ(state.decorVars[40], 9u);

    // Renumbering happens once.
    renumberLegacyCampFireDecorVars(state, "oute3.odm", entities, decorationTable, party);
    CHECK_EQ(state.decorVars[1], 5u);
    CHECK_EQ(state.decorVars[2], 3u);

    std::vector<OutdoorEntity> unchanged(2);
    unchanged[0].name = "bigbarel";
    unchanged[1].name = "dec24";
    CHECK(legacyCampFireDecorVarRemap(unchanged, decorationTable).empty());
}

TEST_CASE("MM6 one-shot bags clear after empty item and gold searches")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::DecorationTable decorationTable;
    REQUIRE(decorationTable.loadRows(loadSourceTabSeparatedRows("assets_dev/engine/data_tables/decoration_data.txt")));

    const std::string globalSource =
        loadSourceFileText("assets_dev/engine/scripts/common/event_support.lua") + "\n\n"
        + loadSourceFileText("assets_dev/engine/events/Global.lua") + "\n\n"
        + loadSourceFileText("assets_dev/engine/events/Global_mm6_gold_bags.lua");
    std::string globalError;
    const std::optional<OpenYAMM::Game::ScriptedEventProgram> globalProgram =
        OpenYAMM::Game::ScriptedEventProgram::loadFromLuaText(
            globalSource,
            "@events/Global.lua",
            OpenYAMM::Game::ScriptedEventScope::Global,
            globalError);
    REQUIRE_MESSAGE(globalProgram.has_value(), globalError.c_str());

    for (const std::string &internalName : {std::string{"bag01"}, std::string{"bag_A"}})
    {
        CAPTURE(internalName);
        const OpenYAMM::Game::DecorationEntry *pDecoration = decorationTable.findByInternalName(internalName);
        REQUIRE(pDecoration != nullptr);
        const std::optional<OpenYAMM::Game::InteractiveDecorationBindingSpec> bindingSpec =
            OpenYAMM::Game::resolveInteractiveDecorationBindingSpec(*pDecoration, internalName);
        REQUIRE(bindingSpec.has_value());

        for (uint8_t state = 0; state < bindingSpec->eventCount; ++state)
        {
            CAPTURE(state);
            OpenYAMM::Game::Party party = {};
            party.setItemTable(&gameData.itemTable);
            party.setItemEnchantTables(&gameData.standardItemEnchantTable, &gameData.specialItemEnchantTable);
            party.seed(createRegressionPartySeed());
            const int initialGold = party.gold();
            OpenYAMM::Game::EventRuntimeState runtimeState = {};
            runtimeState.decorVars[0] = state;
            CHECK_FALSE(OpenYAMM::Game::interactiveDecorationIsCleared(
                state, bindingSpec->eventCount, bindingSpec->hideWhenCleared));

            OpenYAMM::Game::EventRuntimeState::ActiveDecorationContext context = {};
            context.decorVarIndex = 0;
            context.baseEventId = bindingSpec->baseEventId;
            const std::optional<uint16_t> eventId = OpenYAMM::Game::interactiveDecorationEventId(
                state, bindingSpec->baseEventId, bindingSpec->eventCount,
                bindingSpec->hideWhenCleared, bindingSpec->fixedEvent);
            REQUIRE(eventId.has_value());
            context.currentEventId = *eventId;
            context.eventCount = bindingSpec->eventCount;
            context.hideWhenCleared = bindingSpec->hideWhenCleared;
            runtimeState.activeDecorationContext = context;

            OpenYAMM::Game::EventRuntime eventRuntime = {};
            REQUIRE(eventRuntime.executeEventById(
                std::nullopt, globalProgram, context.currentEventId, runtimeState, &party));
            CHECK_EQ(runtimeState.decorVars[0], bindingSpec->eventCount);
            CHECK(OpenYAMM::Game::interactiveDecorationIsCleared(
                runtimeState.decorVars[0], bindingSpec->eventCount, bindingSpec->hideWhenCleared));
            if (bindingSpec->fixedEvent || state == 4)
            {
                CHECK_GE(party.gold() - initialGold, 51);
                CHECK_LE(party.gold() - initialGold, 250);
                CHECK(runtimeState.grantedItems.empty());
            }
            else if (state == 0)
            {
                REQUIRE_EQ(runtimeState.statusMessages.size(), 1u);
                CHECK_EQ(runtimeState.statusMessages.front(), "Empty bag");
            }
            else
            {
                CHECK_EQ(runtimeState.grantedItems.size(), 1u);
            }
        }
    }
}

TEST_CASE("indoor decoration activation can use global events without local id collisions")
{
    const std::optional<OpenYAMM::Game::ScriptedEventProgram> localProgram = loadSyntheticScriptedProgram(
        "evt.map[269] = function()\n"
        "    evt._BeginEvent(269)\n"
        "    evt.StatusText(\"local collision\")\n"
        "    return\n"
        "end\n",
        "@SyntheticIndoorDecorationLocalCollision.lua",
        OpenYAMM::Game::ScriptedEventScope::Map);
    const std::optional<OpenYAMM::Game::ScriptedEventProgram> globalProgram = loadSyntheticScriptedProgram(
        "evt.global[268] = function()\n"
        "    evt._BeginEvent(268)\n"
        "    evt.StatusText(\"empty barrel\")\n"
        "    return\n"
        "end\n"
        "evt.global[269] = function()\n"
        "    evt._BeginEvent(269)\n"
        "    evt.StatusText(\"global barrel\")\n"
        "    evt.ChangeEvent(268)\n"
        "    return\n"
        "end\n",
        "@SyntheticIndoorDecorationGlobal.lua",
        OpenYAMM::Game::ScriptedEventScope::Global);
    REQUIRE(localProgram.has_value());
    REQUIRE(globalProgram.has_value());

    OpenYAMM::Game::EventRuntime eventRuntime = {};
    OpenYAMM::Game::EventRuntimeState localState = {};

    REQUIRE(eventRuntime.executeEventById(localProgram, globalProgram, 269, localState, nullptr, nullptr));
    REQUIRE_FALSE(localState.statusMessages.empty());
    CHECK_EQ(localState.statusMessages.back(), "local collision");

    OpenYAMM::Game::EventRuntimeState decorationState = {};
    decorationState.decorVars[0] = 1;
    OpenYAMM::Game::EventRuntimeState::ActiveDecorationContext context = {};
    context.decorVarIndex = 0;
    context.baseEventId = 268;
    context.currentEventId = 269;
    context.eventCount = 8;
    decorationState.activeDecorationContext = context;

    REQUIRE(eventRuntime.executeEventById(std::nullopt, globalProgram, 269, decorationState, nullptr, nullptr));
    REQUIRE_FALSE(decorationState.statusMessages.empty());
    CHECK_EQ(decorationState.statusMessages.back(), "global barrel");
    CHECK_EQ(decorationState.decorVars[0], 0u);
}

TEST_CASE("lua event runtime stores question answer metadata and resumes continuation step")
{
    const std::optional<OpenYAMM::Game::ScriptedEventProgram> scriptedProgram = loadSyntheticScriptedProgram(
        "evt.map[166] = function(continueStep)\n"
        "    evt._BeginEvent(166)\n"
        "    if continueStep == 4 then\n"
        "        evt.SimpleMessage(\"ok\")\n"
        "        return\n"
        "    end\n"
        "    if continueStep == 2 then\n"
        "        evt.SimpleMessage(\"bad\")\n"
        "        return\n"
        "    end\n"
        "    evt.AskQuestion(166, 2, 603, 4, 104, 105, \"question\", {\"egg\", \"an egg\"})\n"
        "    return nil\n"
        "end\n",
        "@SyntheticAskQuestion.lua",
        OpenYAMM::Game::ScriptedEventScope::Map);
    REQUIRE(scriptedProgram.has_value());

    OpenYAMM::Game::EventRuntime eventRuntime = {};
    OpenYAMM::Game::EventRuntimeState runtimeState = {};

    REQUIRE(eventRuntime.executeEventById(scriptedProgram, std::nullopt, 166, runtimeState, nullptr, nullptr));
    REQUIRE(runtimeState.pendingDialogueContext.has_value());
    CHECK_EQ(runtimeState.pendingDialogueContext->kind, OpenYAMM::Game::DialogueContextKind::MapEvent);
    REQUIRE(runtimeState.pendingInputPrompt.has_value());
    CHECK_EQ(runtimeState.pendingInputPrompt->eventId, 166);
    CHECK_EQ(runtimeState.pendingInputPrompt->continueStep, 2);
    CHECK_EQ(runtimeState.pendingInputPrompt->correctStep, 4);
    CHECK_EQ(runtimeState.pendingInputPrompt->textId, 603u);
    REQUIRE_EQ(runtimeState.pendingInputPrompt->answerTextIds.size(), 2u);
    CHECK_EQ(runtimeState.pendingInputPrompt->answerTextIds[0], 104u);
    CHECK_EQ(runtimeState.pendingInputPrompt->answerTextIds[1], 105u);
    REQUIRE_EQ(runtimeState.pendingInputPrompt->answers.size(), 2u);
    CHECK_EQ(runtimeState.pendingInputPrompt->answers[0], "egg");
    CHECK_EQ(runtimeState.pendingInputPrompt->answers[1], "an egg");
    REQUIRE_FALSE(runtimeState.messages.empty());
    CHECK_EQ(runtimeState.messages.back(), "question");

    const OpenYAMM::Game::EventDialogContent dialog = OpenYAMM::Game::buildEventDialogContent(
        runtimeState,
        0,
        true,
        nullptr,
        nullptr,
        nullptr,
        nullptr,
        nullptr,
        nullptr,
        nullptr,
        nullptr,
        nullptr,
        0.0f);
    CHECK(dialog.isActive);
    REQUIRE_FALSE(dialog.lines.empty());
    CHECK_EQ(dialog.lines.back(), "question");

    OpenYAMM::Game::EventRuntimeState emptyMapEventState = {};
    OpenYAMM::Game::EventRuntimeState::PendingDialogueContext emptyMapEventContext = {};
    emptyMapEventContext.kind = OpenYAMM::Game::DialogueContextKind::MapEvent;
    emptyMapEventState.pendingDialogueContext = emptyMapEventContext;
    const OpenYAMM::Game::EventDialogContent emptyDialog = OpenYAMM::Game::buildEventDialogContent(
        emptyMapEventState,
        0,
        true,
        nullptr,
        nullptr,
        nullptr,
        nullptr,
        nullptr,
        nullptr,
        nullptr,
        nullptr,
        nullptr,
        0.0f);
    CHECK_FALSE(emptyDialog.isActive);

    runtimeState.pendingInputPrompt.reset();

    REQUIRE(eventRuntime.executeEventById(scriptedProgram, std::nullopt, 166, runtimeState, nullptr, nullptr, 4));
    REQUIRE_FALSE(runtimeState.messages.empty());
    CHECK_EQ(runtimeState.messages.back(), "ok");
}

TEST_CASE("lua SetMessage is pending text until a display opcode consumes it")
{
    const std::optional<OpenYAMM::Game::ScriptedEventProgram> setOnlyProgram = loadSyntheticScriptedProgram(
        "evt.map[10] = function()\n"
        "    evt._BeginEvent(10)\n"
        "    evt.SetMessage(\"Exit\")\n"
        "end\n",
        "@SyntheticSetMessageOnly.lua",
        OpenYAMM::Game::ScriptedEventScope::Map);
    REQUIRE(setOnlyProgram.has_value());

    OpenYAMM::Game::EventRuntime eventRuntime = {};
    OpenYAMM::Game::EventRuntimeState runtimeState = {};

    REQUIRE(eventRuntime.executeEventById(setOnlyProgram, std::nullopt, 10, runtimeState, nullptr, nullptr));
    CHECK_FALSE(runtimeState.pendingDialogueContext.has_value());
    CHECK(runtimeState.messages.empty());

    const std::optional<OpenYAMM::Game::ScriptedEventProgram> pressAnyKeyProgram = loadSyntheticScriptedProgram(
        "evt.map[11] = function()\n"
        "    evt._BeginEvent(11)\n"
        "    evt.SetMessage(\"Read this\")\n"
        "    evt._PressAnyKey(11, 3)\n"
        "end\n",
        "@SyntheticSetMessagePressAnyKey.lua",
        OpenYAMM::Game::ScriptedEventScope::Map);
    REQUIRE(pressAnyKeyProgram.has_value());

    runtimeState = {};
    REQUIRE(eventRuntime.executeEventById(pressAnyKeyProgram, std::nullopt, 11, runtimeState, nullptr, nullptr));
    REQUIRE(runtimeState.pendingDialogueContext.has_value());
    CHECK_EQ(runtimeState.pendingDialogueContext->kind, OpenYAMM::Game::DialogueContextKind::MapEvent);
    REQUIRE(runtimeState.pendingInputPrompt.has_value());
    REQUIRE_FALSE(runtimeState.messages.empty());
    CHECK_EQ(runtimeState.messages.back(), "Read this");

    const OpenYAMM::Game::EventDialogContent dialog = OpenYAMM::Game::buildEventDialogContent(
        runtimeState,
        0,
        true,
        nullptr,
        nullptr,
        nullptr,
        nullptr,
        nullptr,
        nullptr,
        nullptr,
        nullptr,
        nullptr,
        0.0f);
    CHECK(dialog.isActive);
    CHECK(dialog.title.empty());
    REQUIRE_FALSE(dialog.lines.empty());
    CHECK_EQ(dialog.lines.back(), "Read this");
}

TEST_CASE("lua AskQuestion uses existing map message as dialog body")
{
    const std::optional<OpenYAMM::Game::ScriptedEventProgram> scriptedProgram = loadSyntheticScriptedProgram(
        "evt.map[69] = function()\n"
        "    evt._BeginEvent(69)\n"
        "    evt.SimpleMessage(\"Restricted area - Keep out.\")\n"
        "    evt.AskQuestion(69, 17, 14, 20, 15, 16, \"What's the password?\", {\"JBARD\", \"jbard\"})\n"
        "    return nil\n"
        "end\n",
        "@SyntheticQuestionWithMessage.lua",
        OpenYAMM::Game::ScriptedEventScope::Map);
    REQUIRE(scriptedProgram.has_value());

    OpenYAMM::Game::EventRuntime eventRuntime = {};
    OpenYAMM::Game::EventRuntimeState runtimeState = {};

    REQUIRE(eventRuntime.executeEventById(scriptedProgram, std::nullopt, 69, runtimeState, nullptr, nullptr));
    REQUIRE(runtimeState.pendingInputPrompt.has_value());
    REQUIRE(runtimeState.pendingInputPrompt->text.has_value());
    CHECK_EQ(*runtimeState.pendingInputPrompt->text, "What's the password?");
    REQUIRE_EQ(runtimeState.messages.size(), 1u);
    CHECK_EQ(runtimeState.messages.back(), "Restricted area - Keep out.");

    const OpenYAMM::Game::EventDialogContent dialog = OpenYAMM::Game::buildEventDialogContent(
        runtimeState,
        0,
        true,
        nullptr,
        nullptr,
        nullptr,
        nullptr,
        nullptr,
        nullptr,
        nullptr,
        nullptr,
        nullptr,
        0.0f);
    CHECK(dialog.isActive);
    CHECK(dialog.title.empty());
    REQUIRE_EQ(dialog.lines.size(), 1u);
    CHECK_EQ(dialog.lines[0], "Restricted area - Keep out.");
}

TEST_CASE("lua AskQuestion uses question text when prior dialogue messages are stale")
{
    const std::optional<OpenYAMM::Game::ScriptedEventProgram> scriptedProgram = loadSyntheticScriptedProgram(
        "evt.global[165] = function(continueStep)\n"
        "    evt._BeginEvent(165)\n"
        "    if continueStep ~= nil then return end\n"
        "    evt.AskQuestion(165, 2, 599, 4, 102, 103, \"What is there when\\nYou enter a room?\", {\"in\", \"inside\"})\n"
        "    return nil\n"
        "end\n",
        "@SyntheticQuestionWithStaleDialogue.lua",
        OpenYAMM::Game::ScriptedEventScope::Global);
    REQUIRE(scriptedProgram.has_value());

    OpenYAMM::Game::EventRuntime eventRuntime = {};
    OpenYAMM::Game::EventRuntimeState runtimeState = {};
    OpenYAMM::Game::EventRuntimeState::PendingDialogueContext context = {};
    context.kind = OpenYAMM::Game::DialogueContextKind::NpcTalk;
    context.sourceId = 22;
    runtimeState.pendingDialogueContext = context;
    runtimeState.messages.push_back("Ah, the gratings are returned to their original place.");
    const size_t previousMessageCount = runtimeState.messages.size();

    REQUIRE(eventRuntime.executeNpcTopicEventById(
        std::nullopt,
        scriptedProgram,
        165,
        runtimeState,
        nullptr,
        nullptr));
    REQUIRE(runtimeState.pendingInputPrompt.has_value());
    REQUIRE_EQ(runtimeState.messages.size(), previousMessageCount + 1u);
    CHECK_EQ(runtimeState.messages.back(), "What is there when\nYou enter a room?");

    if (!runtimeState.pendingDialogueContext)
    {
        runtimeState.pendingDialogueContext = context;
    }

    const OpenYAMM::Game::EventDialogContent dialog = OpenYAMM::Game::buildEventDialogContent(
        runtimeState,
        previousMessageCount,
        true,
        &scriptedProgram,
        nullptr,
        nullptr,
        nullptr,
        nullptr,
        nullptr,
        nullptr,
        nullptr,
        nullptr,
        0.0f);
    CHECK(dialog.isActive);
    REQUIRE_FALSE(dialog.lines.empty());
    CHECK_EQ(dialog.lines[0], "What is there when");
}

TEST_CASE("lua on-load runtime preserves preseeded named globals")
{
    const std::optional<OpenYAMM::Game::ScriptedEventProgram> scriptedProgram = loadSyntheticScriptedProgram(
        "evt.map[77] = function()\n"
        "    evt._BeginEvent(77)\n"
        "    evt.SetGlobalVar(\"Story.SeenOnLoad\", evt.GetGlobalVar(\"Story.Preseed\", 0))\n"
        "end\n",
        "@SyntheticNamedGlobalOnLoad.lua",
        OpenYAMM::Game::ScriptedEventScope::Map,
        {77});
    REQUIRE(scriptedProgram.has_value());

    OpenYAMM::Game::EventRuntime eventRuntime = {};
    OpenYAMM::Game::EventRuntimeState runtimeState = {};
    runtimeState.namedGlobalVars["Story.Preseed"] = 42;

    REQUIRE(eventRuntime.buildOnLoadState(scriptedProgram, std::nullopt, std::nullopt, runtimeState));
    CHECK_EQ(runtimeState.namedGlobalVars["Story.Preseed"], 42);
    CHECK_EQ(runtimeState.namedGlobalVars["Story.SeenOnLoad"], 42);
}

TEST_CASE("lua map event continuations prefer local handlers over colliding global handlers")
{
    const std::optional<OpenYAMM::Game::ScriptedEventProgram> localProgram = loadSyntheticScriptedProgram(
        "evt.map[69] = function(continueStep)\n"
        "    evt._BeginEvent(69)\n"
        "    if continueStep == 4 then\n"
        "        evt.SimpleMessage(\"local\")\n"
        "        return\n"
        "    end\n"
        "    evt.AskQuestion(69, 4, 0, 0, 0, 0, \"password\", {\"JBARD\"})\n"
        "    return nil\n"
        "end\n",
        "@SyntheticLocalMapEvent.lua",
        OpenYAMM::Game::ScriptedEventScope::Map);
    const std::optional<OpenYAMM::Game::ScriptedEventProgram> globalProgram = loadSyntheticScriptedProgram(
        "evt.global[69] = function()\n"
        "    evt._BeginEvent(69)\n"
        "    evt.SimpleMessage(\"global\")\n"
        "    return\n"
        "end\n",
        "@SyntheticGlobalEvent.lua",
        OpenYAMM::Game::ScriptedEventScope::Global);
    REQUIRE(localProgram.has_value());
    REQUIRE(globalProgram.has_value());

    OpenYAMM::Game::EventRuntime eventRuntime = {};
    OpenYAMM::Game::EventRuntimeState runtimeState = {};

    REQUIRE(eventRuntime.executeEventById(localProgram, globalProgram, 69, runtimeState, nullptr, nullptr));
    REQUIRE(runtimeState.pendingInputPrompt.has_value());
    CHECK_EQ(runtimeState.messages.back(), "password");

    runtimeState.pendingInputPrompt.reset();
    REQUIRE(eventRuntime.executeEventById(localProgram, globalProgram, 69, runtimeState, nullptr, nullptr, 4));
    CHECK_EQ(runtimeState.messages.back(), "local");

    OpenYAMM::Game::EventRuntimeState npcTopicRuntimeState = {};
    REQUIRE(eventRuntime.executeNpcTopicEventById(
        localProgram,
        globalProgram,
        69,
        npcTopicRuntimeState,
        nullptr,
        nullptr));
    CHECK_EQ(npcTopicRuntimeState.messages.back(), "global");

    OpenYAMM::Game::EventRuntimeState mapDialogTopicRuntimeState = {};
    OpenYAMM::Game::EventRuntimeState::PendingDialogueContext mapDialogContext = {};
    mapDialogContext.kind = OpenYAMM::Game::DialogueContextKind::MapEvent;
    mapDialogTopicRuntimeState.pendingDialogueContext = mapDialogContext;

    REQUIRE(eventRuntime.executeNpcTopicEventById(
        localProgram,
        globalProgram,
        69,
        mapDialogTopicRuntimeState,
        nullptr,
        nullptr));
    REQUIRE(mapDialogTopicRuntimeState.pendingInputPrompt.has_value());
    CHECK_EQ(mapDialogTopicRuntimeState.messages.back(), "password");
}

TEST_CASE("lua event runtime Set applies condition variables")
{
    const std::optional<OpenYAMM::Game::ScriptedEventProgram> scriptedProgram = loadSyntheticScriptedProgram(
        "evt.map[1] = function()\n"
        "    evt._BeginEvent(1)\n"
        "    evt.Set(0x72, 0)\n"
        "    return\n"
        "end\n",
        "@SyntheticSetCondition.lua",
        OpenYAMM::Game::ScriptedEventScope::Map);
    REQUIRE(scriptedProgram.has_value());

    OpenYAMM::Game::Party party = {};
    party.seed(createRegressionPartySeed());
    party.setActiveMemberIndex(1);

    OpenYAMM::Game::EventRuntime eventRuntime = {};
    OpenYAMM::Game::EventRuntimeState runtimeState = {};

    REQUIRE(eventRuntime.executeEventById(scriptedProgram, std::nullopt, 1, runtimeState, &party, nullptr));
    const OpenYAMM::Game::Character *pActiveMember = party.member(1);
    REQUIRE(pActiveMember != nullptr);
    CHECK(pActiveMember->conditions.test(static_cast<size_t>(OpenYAMM::Game::CharacterCondition::DiseaseMedium)));
    REQUIRE_EQ(runtimeState.portraitFxRequests.size(), 1u);
    CHECK_EQ(runtimeState.portraitFxRequests.front().kind, OpenYAMM::Game::PortraitFxEventKind::Disease);
    REQUIRE_EQ(runtimeState.portraitFxRequests.front().memberIndices.size(), 1u);
    CHECK_EQ(runtimeState.portraitFxRequests.front().memberIndices.front(), 1u);
}

TEST_CASE("event runtime queues qbit portrait fx only for visible quest entries")
{
    OpenYAMM::Game::JournalQuestTable questTable = {};
    REQUIRE(questTable.loadFromRows({
        {"5", "Kill the leader of the Regnan Pirate outpost at Dagger Wound.", "", ""},
        {"777", "", "Internal bookkeeping qbit", ""}
    }));

    OpenYAMM::Game::Party party = {};
    party.setJournalQuestTable(&questTable);
    party.seed(createRegressionPartySeed());

    OpenYAMM::Game::EventRuntimeState runtimeState = {};
    const OpenYAMM::Game::EventRuntime::VariableRef visibleQbit =
        OpenYAMM::Game::EventRuntime::decodeVariable(
            (5u << 16) | static_cast<uint32_t>(OpenYAMM::Game::EvtVariable::QBits));
    const OpenYAMM::Game::EventRuntime::VariableRef internalQbit =
        OpenYAMM::Game::EventRuntime::decodeVariable(
            (777u << 16) | static_cast<uint32_t>(OpenYAMM::Game::EvtVariable::QBits));

    OpenYAMM::Game::EventRuntime::setVariableValue(runtimeState, visibleQbit, 1, &party, {0});
    REQUIRE_EQ(runtimeState.portraitFxRequests.size(), 1u);
    CHECK_EQ(runtimeState.portraitFxRequests.front().kind, OpenYAMM::Game::PortraitFxEventKind::QuestComplete);
    REQUIRE_EQ(runtimeState.pendingSounds.size(), 1u);
    CHECK_EQ(runtimeState.pendingSounds.front().soundId, static_cast<uint32_t>(OpenYAMM::Game::SoundId::Quest));

    runtimeState.portraitFxRequests.clear();
    runtimeState.pendingSounds.clear();

    OpenYAMM::Game::EventRuntime::setVariableValue(runtimeState, visibleQbit, 1, &party, {0});
    CHECK(runtimeState.portraitFxRequests.empty());
    CHECK(runtimeState.pendingSounds.empty());

    OpenYAMM::Game::EventRuntime::addVariableValue(runtimeState, internalQbit, 777, &party, {0});
    CHECK(party.campaign().hasQuestBit(777));
    CHECK(runtimeState.portraitFxRequests.empty());
    CHECK(runtimeState.pendingSounds.empty());

    OpenYAMM::Game::EventRuntime::subtractVariableValue(runtimeState, visibleQbit, 5, &party, {0});
    CHECK_FALSE(party.campaign().hasQuestBit(5));
    CHECK(runtimeState.portraitFxRequests.empty());
    CHECK(runtimeState.pendingSounds.empty());
}

TEST_CASE("event runtime QBit selectors keep ids above 65535")
{
    using namespace OpenYAMM::Game;
    for (const uint64_t qbit : {uint64_t{611}, uint64_t{65535}, uint64_t{100002}})
    {
        CAPTURE(qbit);
        const EventRuntime::VariableRef variable =
            EventRuntime::decodeVariable(qbit * 65536 + static_cast<uint64_t>(EvtVariable::QBits));
        CHECK(variable.kind == EventRuntime::VariableKind::QBits);
        CHECK_EQ(variable.rawId, qbit);
    }
}

TEST_CASE("event runtime MonthIs uses zero-based legacy months at both month boundaries")
{
    using namespace OpenYAMM::Game;
    EventRuntimeState state = {};
    const EventRuntime::VariableRef month = EventRuntime::decodeVariable(static_cast<uint32_t>(EvtVariable::MonthIs));
    for (int monthIndex = 0; monthIndex < 12; ++monthIndex)
    {
        CAPTURE(monthIndex);
        for (int dayInMonth : {1, 28})
        {
            state.variables[static_cast<uint32_t>(EvtVariable::DayOfYear)] = monthIndex * 28 + dayInMonth;
            CHECK_EQ(EventRuntime::getVariableValue(state, month, nullptr, std::nullopt), monthIndex);
        }
    }
}

TEST_CASE("event runtime distinguishes permanent and temporary stat reward feedback")
{
    using namespace OpenYAMM::Game;
    PortraitFxEventTable fxTable = {};
    REQUIRE(fxTable.loadFromRows(loadSourceTabSeparatedRows("assets_dev/engine/data_tables/portrait_fx_events.txt")));
    const PortraitFxEventEntry *pBaseFx = fxTable.findByKind(PortraitFxEventKind::StatBaseIncrease);
    REQUIRE(pBaseFx != nullptr);
    CHECK_EQ(pBaseFx->animationName, "spboost2");
    CHECK_EQ(pBaseFx->faceAnimationId, FaceAnimationId::StatBaseIncreased);

    for (EvtVariable variableId : {EvtVariable::BaseMight, EvtVariable::FireResistance,
        EvtVariable::MightBonus, EvtVariable::FireResistanceBonus, EvtVariable::ActualMight})
    {
        CAPTURE(static_cast<uint32_t>(variableId));
        Party party = {};
        party.seed(createRegressionPartySeed());
        EventRuntimeState state = {};
        const EventRuntime::VariableRef variable = EventRuntime::decodeVariable(static_cast<uint32_t>(variableId));
        const PortraitFxEventKind expectedKind =
            variableId == EvtVariable::BaseMight || variableId == EvtVariable::FireResistance
                ? PortraitFxEventKind::StatBaseIncrease
                : PortraitFxEventKind::StatIncrease;
        const int32_t initialValue = EventRuntime::getVariableValue(state, variable, &party, 0);

        EventRuntime::setVariableValue(state, variable, initialValue + 1, &party, {0, 1});
        REQUIRE_EQ(state.portraitFxRequests.size(), 1u);
        CHECK_EQ(state.portraitFxRequests.front().kind, expectedKind);
        CHECK_EQ(state.portraitFxRequests.front().memberIndices, std::vector<size_t>({0, 1}));
        state.portraitFxRequests.clear();
        EventRuntime::addVariableValue(state, variable, 1, &party, {0, 1});
        REQUIRE_EQ(state.portraitFxRequests.size(), 1u);
        CHECK_EQ(state.portraitFxRequests.front().kind, expectedKind);
        CHECK_EQ(state.portraitFxRequests.front().memberIndices, std::vector<size_t>({0, 1}));
    }
}

TEST_CASE("event runtime base stat changes refresh max health and spell points")
{
    using namespace OpenYAMM::Game;
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    Party party = {};
    party.setClassMultiplierTable(&gameData.classMultiplierTable);
    party.seed(createRegressionPartySeed());
    EventRuntimeState state = {};
    const EventRuntime::VariableRef endurance =
        EventRuntime::decodeVariable(static_cast<uint32_t>(EvtVariable::BaseEndurance));
    const EventRuntime::VariableRef intellect =
        EventRuntime::decodeVariable(static_cast<uint32_t>(EvtVariable::BaseIntellect));
    const auto maxHealth =
        [&party, &gameData]()
        {
            return GameMechanics::calculateEffectiveCharacterMaxHealth(
                *party.member(0), &gameData.classMultiplierTable);
        };
    const auto maxSpellPoints =
        [&party, &gameData]()
        {
            return GameMechanics::calculateEffectiveCharacterMaxSpellPoints(
                *party.member(3), &gameData.classMultiplierTable);
        };

    // 12 to 13 crosses a stat bonus threshold, as a barrel's +2 can.
    EventRuntime::setVariableValue(state, endurance, 12, &party, {0});
    party.member(0)->health = maxHealth();
    const int healthAt12 = maxHealth();
    EventRuntime::addVariableValue(state, endurance, 1, &party, {0});
    CHECK_GT(maxHealth(), healthAt12);
    CHECK_EQ(party.member(0)->health, maxHealth());
    EventRuntime::subtractVariableValue(state, endurance, 1, &party, {0});
    CHECK_EQ(maxHealth(), healthAt12);

    EventRuntime::setVariableValue(state, intellect, 12, &party, {3});
    const int spellPointsAt12 = maxSpellPoints();
    EventRuntime::setVariableValue(state, intellect, 13, &party, {3});
    CHECK_GT(maxSpellPoints(), spellPointsAt12);
}

TEST_CASE("event runtime queues one quest sound for stat and autonote portrait fx")
{
    OpenYAMM::Game::Party party = {};
    party.seed(createRegressionPartySeed());

    OpenYAMM::Game::EventRuntimeState runtimeState = {};
    const OpenYAMM::Game::EventRuntime::VariableRef baseMight =
        OpenYAMM::Game::EventRuntime::decodeVariable(
            static_cast<uint32_t>(OpenYAMM::Game::EvtVariable::BaseMight));
    const OpenYAMM::Game::EventRuntime::VariableRef autoNote =
        OpenYAMM::Game::EventRuntime::decodeVariable(
            (17u << 16) | static_cast<uint32_t>(OpenYAMM::Game::EvtVariable::AutoNotes));

    OpenYAMM::Game::EventRuntime::addVariableValue(runtimeState, baseMight, 2, &party, {0});
    OpenYAMM::Game::EventRuntime::setVariableValue(runtimeState, autoNote, 17, &party, {0});

    REQUIRE_EQ(runtimeState.portraitFxRequests.size(), 2u);
    CHECK_EQ(runtimeState.portraitFxRequests[0].kind, OpenYAMM::Game::PortraitFxEventKind::StatBaseIncrease);
    CHECK_EQ(runtimeState.portraitFxRequests[1].kind, OpenYAMM::Game::PortraitFxEventKind::AutoNote);
    REQUIRE_EQ(runtimeState.pendingSounds.size(), 1u);
    CHECK_EQ(runtimeState.pendingSounds.front().soundId, static_cast<uint32_t>(OpenYAMM::Game::SoundId::Quest));
}

TEST_CASE("event runtime queues quest fx when a conditional overlay quest becomes visible")
{
    OpenYAMM::Game::JournalQuestTable questTable = {};
    REQUIRE(questTable.loadFromRows({
        {"90001", "Complete training.", "", "MM9", "", "90473"},
        {"90002", "Search the island.", "", "MM9", "90473", "90480"},
    }));

    OpenYAMM::Game::Party party = {};
    party.setJournalQuestTable(&questTable);
    party.seed(createRegressionPartySeed());

    const std::optional<OpenYAMM::Game::ScriptedEventProgram> scriptedProgram = loadSyntheticScriptedProgram(
        "evt.map[1] = function()\n"
        "    evt.SetQuestBit(90473)\n"
        "    evt.PlaySoundOnce(20001, 0, 0)\n"
        "end\n",
        "@SyntheticConditionalQuest.lua",
        OpenYAMM::Game::ScriptedEventScope::Map);
    REQUIRE(scriptedProgram.has_value());

    OpenYAMM::Game::EventRuntime eventRuntime = {};
    OpenYAMM::Game::EventRuntimeState runtimeState = {};
    REQUIRE(eventRuntime.executeEventById(*scriptedProgram, std::nullopt, 1, runtimeState, &party, nullptr));
    REQUIRE_EQ(runtimeState.portraitFxRequests.size(), 1u);
    CHECK_EQ(runtimeState.portraitFxRequests.front().kind, OpenYAMM::Game::PortraitFxEventKind::QuestComplete);
    REQUIRE_EQ(runtimeState.pendingSounds.size(), 1u);
    CHECK_EQ(runtimeState.pendingSounds.front().soundId, static_cast<uint32_t>(OpenYAMM::Game::SoundId::Quest));
}

TEST_CASE("lua event runtime Subtract clears condition variables")
{
    const std::optional<OpenYAMM::Game::ScriptedEventProgram> scriptedProgram = loadSyntheticScriptedProgram(
        "evt.map[1] = function()\n"
        "    evt._BeginEvent(1)\n"
        "    evt.Subtract(0x72, 0)\n"
        "    return\n"
        "end\n",
        "@SyntheticSubtractCondition.lua",
        OpenYAMM::Game::ScriptedEventScope::Map);
    REQUIRE(scriptedProgram.has_value());

    OpenYAMM::Game::Party party = {};
    party.seed(createRegressionPartySeed());
    party.setActiveMemberIndex(1);
    OpenYAMM::Game::Character *pActiveMember = party.member(1);
    REQUIRE(pActiveMember != nullptr);
    pActiveMember->conditions.set(static_cast<size_t>(OpenYAMM::Game::CharacterCondition::DiseaseMedium));

    OpenYAMM::Game::EventRuntime eventRuntime = {};
    OpenYAMM::Game::EventRuntimeState runtimeState = {};

    REQUIRE(eventRuntime.executeEventById(scriptedProgram, std::nullopt, 1, runtimeState, &party, nullptr));
    CHECK_FALSE(pActiveMember->conditions.test(static_cast<size_t>(OpenYAMM::Game::CharacterCondition::DiseaseMedium)));
}

TEST_CASE("lua event runtime door locked reaction targets active member")
{
    const std::optional<OpenYAMM::Game::ScriptedEventProgram> scriptedProgram = loadSyntheticScriptedProgram(
        "evt.map[1] = function()\n"
        "    evt._BeginEvent(1)\n"
        "    evt.ForPlayer(evt.Players.All)\n"
        "    evt.FaceAnimation(18)\n"
        "    return\n"
        "end\n",
        "@SyntheticDoorLockedReaction.lua",
        OpenYAMM::Game::ScriptedEventScope::Map);
    REQUIRE(scriptedProgram.has_value());

    OpenYAMM::Game::Party party = {};
    party.seed(createRegressionPartySeed());
    party.setActiveMemberIndex(2);

    OpenYAMM::Game::EventRuntime eventRuntime = {};
    OpenYAMM::Game::EventRuntimeState runtimeState = {};

    REQUIRE(eventRuntime.executeEventById(scriptedProgram, std::nullopt, 1, runtimeState, &party, nullptr));
    const std::vector<OpenYAMM::Game::Party::PendingAudioRequest> &requests = party.pendingAudioRequests();
    REQUIRE_EQ(requests.size(), 1u);
    CHECK_EQ(requests.front().kind, OpenYAMM::Game::Party::PendingAudioRequest::Kind::Speech);
    CHECK_EQ(requests.front().memberIndex, 2u);
    CHECK_EQ(requests.front().speechId, OpenYAMM::Game::SpeechId::DoorLocked);
}

TEST_CASE("lua event runtime maps non-door face animations to speech reactions")
{
    const std::optional<OpenYAMM::Game::ScriptedEventProgram> scriptedProgram = loadSyntheticScriptedProgram(
        "evt.map[1] = function()\n"
        "    evt._BeginEvent(1)\n"
        "    evt.ForPlayer(1)\n"
        "    evt.FaceAnimation(47)\n"
        "    evt.FaceAnimation(74)\n"
        "    return\n"
        "end\n",
        "@SyntheticFaceAnimationReactions.lua",
        OpenYAMM::Game::ScriptedEventScope::Map);
    REQUIRE(scriptedProgram.has_value());

    OpenYAMM::Game::Party party = {};
    party.seed(createRegressionPartySeed());

    OpenYAMM::Game::EventRuntime eventRuntime = {};
    OpenYAMM::Game::EventRuntimeState runtimeState = {};

    REQUIRE(eventRuntime.executeEventById(scriptedProgram, std::nullopt, 1, runtimeState, &party, nullptr));
    const std::vector<OpenYAMM::Game::Party::PendingAudioRequest> &requests = party.pendingAudioRequests();
    REQUIRE_EQ(requests.size(), 2u);
    CHECK_EQ(requests[0].memberIndex, 1u);
    CHECK_EQ(requests[0].speechId, OpenYAMM::Game::SpeechId::LeaveDungeon);
    CHECK_EQ(requests[1].memberIndex, 1u);
    CHECK_EQ(requests[1].speechId, OpenYAMM::Game::SpeechId::ShopRepair);
}

TEST_CASE("lua event CheckSkill supports effective checks and explicit mastery checks")
{
    const std::optional<OpenYAMM::Game::ScriptedEventProgram> scriptedProgram = loadSyntheticScriptedProgram(
        "evt.map[1] = function()\n"
        "    evt._BeginEvent(1)\n"
        "    evt.ForPlayer(evt.Players.All)\n"
        "    if evt.CheckSkill(31, 0, 8) then\n"
        "        evt.StatusText(\"skill pass\")\n"
        "    else\n"
        "        evt.StatusText(\"skill fail\")\n"
        "    end\n"
        "    return\n"
        "end\n"
        "evt.map[2] = function()\n"
        "    evt._BeginEvent(2)\n"
        "    evt.ForPlayer(evt.Players.All)\n"
        "    if evt.CheckSkill(94, 3, 40) then\n"
        "        evt.StatusText(\"gm pass\")\n"
        "    else\n"
        "        evt.StatusText(\"gm fail\")\n"
        "    end\n"
        "    return\n"
        "end\n",
        "@SyntheticCheckSkill.lua",
        OpenYAMM::Game::ScriptedEventScope::Map);
    REQUIRE(scriptedProgram.has_value());

    OpenYAMM::Game::Party party = {};
    party.seed(createRegressionPartySeed());
    OpenYAMM::Game::Character *pMember = party.member(0);
    REQUIRE(pMember != nullptr);
    pMember->skills["Perception"] = {"Perception", 4, OpenYAMM::Game::SkillMastery::Expert};
    pMember->skills["DisarmTraps"] = {"DisarmTraps", 40, OpenYAMM::Game::SkillMastery::Grandmaster};

    OpenYAMM::Game::EventRuntime eventRuntime = {};
    OpenYAMM::Game::EventRuntimeState runtimeState = {};

    REQUIRE(eventRuntime.executeEventById(scriptedProgram, std::nullopt, 1, runtimeState, &party, nullptr));
    REQUIRE_FALSE(runtimeState.statusMessages.empty());
    CHECK_EQ(runtimeState.statusMessages.back(), "skill pass");

    pMember->skills["Perception"] = {"Perception", 7, OpenYAMM::Game::SkillMastery::Normal};
    REQUIRE(eventRuntime.executeEventById(scriptedProgram, std::nullopt, 1, runtimeState, &party, nullptr));
    REQUIRE_FALSE(runtimeState.statusMessages.empty());
    CHECK_EQ(runtimeState.statusMessages.back(), "skill fail");

    pMember->skills["Perception"] = {"Perception", 40, OpenYAMM::Game::SkillMastery::Master};
    REQUIRE(eventRuntime.executeEventById(scriptedProgram, std::nullopt, 2, runtimeState, &party, nullptr));
    REQUIRE_FALSE(runtimeState.statusMessages.empty());
    CHECK_EQ(runtimeState.statusMessages.back(), "gm fail");

    pMember->skills["Perception"] = {"Perception", 1, OpenYAMM::Game::SkillMastery::Grandmaster};
    REQUIRE(eventRuntime.executeEventById(scriptedProgram, std::nullopt, 2, runtimeState, &party, nullptr));
    REQUIRE_FALSE(runtimeState.statusMessages.empty());
    CHECK_EQ(runtimeState.statusMessages.back(), "gm pass");

    const std::optional<OpenYAMM::Game::ScriptedEventProgram> disarmProgram = loadSyntheticScriptedProgram(
        "evt.map[1] = function()\n"
        "    evt._BeginEvent(1)\n"
        "    evt.ForPlayer(evt.Players.All)\n"
        "    if evt.CheckSkill(33, 3, 40) then\n"
        "        evt.StatusText(\"disarm pass\")\n"
        "    else\n"
        "        evt.StatusText(\"disarm fail\")\n"
        "    end\n"
        "    return\n"
        "end\n",
        "@SyntheticCheckDisarmSkill.lua",
        OpenYAMM::Game::ScriptedEventScope::Map);
    REQUIRE(disarmProgram.has_value());

    pMember->skills["DisarmTraps"] = {"DisarmTraps", 1, OpenYAMM::Game::SkillMastery::Grandmaster};
    REQUIRE(eventRuntime.executeEventById(disarmProgram, std::nullopt, 1, runtimeState, &party, nullptr));
    REQUIRE_FALSE(runtimeState.statusMessages.empty());
    CHECK_EQ(runtimeState.statusMessages.back(), "disarm pass");

    pMember->skills.erase("DisarmTraps");
    OpenYAMM::Game::Character *pOtherMember = party.member(1);
    REQUIRE(pOtherMember != nullptr);
    pOtherMember->skills["DisarmTraps"] = {"DisarmTraps", 1, OpenYAMM::Game::SkillMastery::Grandmaster};
    REQUIRE(eventRuntime.executeEventById(disarmProgram, std::nullopt, 1, runtimeState, &party, nullptr));
    REQUIRE_FALSE(runtimeState.statusMessages.empty());
    CHECK_EQ(runtimeState.statusMessages.back(), "disarm pass");
}

TEST_CASE("lua event DamagePlayer uses its explicit player argument")
{
    const std::optional<OpenYAMM::Game::ScriptedEventProgram> scriptedProgram = loadSyntheticScriptedProgram(
        "evt.map[1] = function()\n"
        "    evt._BeginEvent(1)\n"
        "    evt.ForPlayer(evt.Players.All)\n"
        "    evt.DamagePlayer(0, 0, 10)\n"
        "    return\n"
        "end\n",
        "@SyntheticDamagePlayerTarget.lua",
        OpenYAMM::Game::ScriptedEventScope::Map);
    REQUIRE(scriptedProgram.has_value());

    OpenYAMM::Game::Party party = {};
    party.seed(createRegressionPartySeed());

    for (size_t memberIndex = 0; memberIndex < party.members().size(); ++memberIndex)
    {
        OpenYAMM::Game::Character *pMember = party.member(memberIndex);
        REQUIRE(pMember != nullptr);
        pMember->health = 100;
        pMember->maxHealth = 100;
    }

    OpenYAMM::Game::EventRuntime eventRuntime = {};
    OpenYAMM::Game::EventRuntimeState runtimeState = {};

    REQUIRE(eventRuntime.executeEventById(scriptedProgram, std::nullopt, 1, runtimeState, &party, nullptr));
    REQUIRE_GE(party.members().size(), 2u);
    CHECK_EQ(party.members()[0].health, 90);
    CHECK_EQ(party.members()[1].health, 100);
}

TEST_CASE("lua event DamagePlayer all can move unconscious member to dead")
{
    const std::optional<OpenYAMM::Game::ScriptedEventProgram> scriptedProgram = loadSyntheticScriptedProgram(
        "evt.map[1] = function()\n"
        "    evt._BeginEvent(1)\n"
        "    evt.DamagePlayer(evt.Players.All, 0, 5)\n"
        "    return\n"
        "end\n",
        "@SyntheticDamagePlayerAllUnconscious.lua",
        OpenYAMM::Game::ScriptedEventScope::Map);
    REQUIRE(scriptedProgram.has_value());

    OpenYAMM::Game::Party party = {};
    party.seed(createRegressionPartySeed());

    OpenYAMM::Game::Character *pMember = party.member(0);
    REQUIRE(pMember != nullptr);
    pMember->health = -1;
    pMember->endurance = 3;
    pMember->conditions.set(static_cast<size_t>(OpenYAMM::Game::CharacterCondition::Unconscious));

    OpenYAMM::Game::EventRuntime eventRuntime = {};
    OpenYAMM::Game::EventRuntimeState runtimeState = {};

    REQUIRE(eventRuntime.executeEventById(scriptedProgram, std::nullopt, 1, runtimeState, &party, nullptr));
    CHECK_EQ(pMember->health, -6);
    CHECK(pMember->conditions.test(static_cast<size_t>(OpenYAMM::Game::CharacterCondition::Dead)));
    CHECK_FALSE(pMember->conditions.test(static_cast<size_t>(OpenYAMM::Game::CharacterCondition::Unconscious)));
}

TEST_CASE("lua event player bits are character specific and unbounded")
{
    const std::optional<OpenYAMM::Game::ScriptedEventProgram> scriptedProgram = loadSyntheticScriptedProgram(
        "evt.map[1] = function()\n"
        "    evt._BeginEvent(1)\n"
        "    evt.ForPlayer(0)\n"
        "    evt.Add(4522215, 69)\n"
        "    evt.ForPlayer(1)\n"
        "    if evt.Cmp(4522215, 69) then\n"
        "        evt.StatusText(\"member1 set\")\n"
        "    else\n"
        "        evt.StatusText(\"member1 clear\")\n"
        "    end\n"
        "    evt.ForPlayer(0)\n"
        "    if evt.Cmp(4522215, 69) then\n"
        "        evt.StatusText(\"member0 set\")\n"
        "    else\n"
        "        evt.StatusText(\"member0 clear\")\n"
        "    end\n"
        "    return\n"
        "end\n",
        "@SyntheticPlayerBits.lua",
        OpenYAMM::Game::ScriptedEventScope::Map);
    REQUIRE(scriptedProgram.has_value());

    OpenYAMM::Game::Party party = {};
    party.seed(createRegressionPartySeed());

    OpenYAMM::Game::EventRuntime eventRuntime = {};
    OpenYAMM::Game::EventRuntimeState runtimeState = {};

    REQUIRE(eventRuntime.executeEventById(scriptedProgram, std::nullopt, 1, runtimeState, &party, nullptr));
    REQUIRE_GE(runtimeState.statusMessages.size(), 2u);
    CHECK_EQ(runtimeState.statusMessages[runtimeState.statusMessages.size() - 2], "member1 clear");
    CHECK_EQ(runtimeState.statusMessages.back(), "member0 set");

    const OpenYAMM::Game::Character *pMember0 = party.member(0);
    const OpenYAMM::Game::Character *pMember1 = party.member(1);
    REQUIRE(pMember0 != nullptr);
    REQUIRE(pMember1 != nullptr);
    CHECK(pMember0->playerBits.contains(69));
    CHECK_FALSE(pMember1->playerBits.contains(69));
}

TEST_CASE("lua class promotion API uses merged class metadata")
{
    REQUIRE(OpenYAMM::Tests::regressionGameDataLoaded());
    const OpenYAMM::Tests::RegressionGameData &gameData = OpenYAMM::Tests::regressionGameData();

    const std::optional<OpenYAMM::Game::ScriptedEventProgram> scriptedProgram = loadSyntheticScriptedProgram(
        "evt.map[1] = function()\n"
        "    evt._BeginEvent(1)\n"
        "    if evt.GetClassId(\"Knight\") == 16 then\n"
        "        evt.StatusText(\"knight id ok\")\n"
        "    end\n"
        "    if evt.GetPlayerClass(0) == 16 then\n"
        "        evt.StatusText(\"member class ok\")\n"
        "    end\n"
        "    if evt.CanClassLearnSkill(19, \"Sword\", 4) then\n"
        "        evt.StatusText(\"champion sword ok\")\n"
        "    end\n"
        "    if evt.SetPlayerClass(0, 19) then\n"
        "        evt.StatusText(evt.GetPlayerClassName(0))\n"
        "    end\n"
        "    return\n"
        "end\n",
        "@SyntheticClassPromotionApi.lua",
        OpenYAMM::Game::ScriptedEventScope::Map);
    REQUIRE(scriptedProgram.has_value());

    OpenYAMM::Game::Party party = {};
    party.seed(createRegressionPartySeed());
    party.setClassSkillTable(&gameData.classSkillTable);

    OpenYAMM::Game::EventRuntime eventRuntime = {};
    OpenYAMM::Game::EventRuntimeState runtimeState = {};

    REQUIRE(eventRuntime.executeEventById(scriptedProgram, std::nullopt, 1, runtimeState, &party, nullptr));
    REQUIRE_GE(runtimeState.statusMessages.size(), 4u);
    CHECK_EQ(runtimeState.statusMessages[runtimeState.statusMessages.size() - 4], "knight id ok");
    CHECK_EQ(runtimeState.statusMessages[runtimeState.statusMessages.size() - 3], "member class ok");
    CHECK_EQ(runtimeState.statusMessages[runtimeState.statusMessages.size() - 2], "champion sword ok");
    CHECK_EQ(runtimeState.statusMessages.back(), "Champion");

    const OpenYAMM::Game::Character *pMember = party.member(0);
    REQUIRE(pMember != nullptr);
    CHECK_EQ(pMember->className, "Champion");
}

TEST_CASE("lua event inventory possession checks include equipped items")
{
    constexpr uint32_t CloakOfBaaItemId = 2105;
    constexpr uint32_t InventoryVariableTag = 0x0011;
    const uint32_t cloakInventoryVariable = (CloakOfBaaItemId << 16) | InventoryVariableTag;

    const std::optional<OpenYAMM::Game::ScriptedEventProgram> scriptedProgram = loadSyntheticScriptedProgram(
        std::string("evt.map[1] = function()\n")
        + "    evt._BeginEvent(1)\n"
        + "    evt.ForPlayer(evt.Players.All)\n"
        "    if evt.Cmp(" + std::to_string(cloakInventoryVariable) + ", 1) then\n"
        "        evt.StatusText(\"has cloak\")\n"
        "    else\n"
        "        evt.StatusText(\"missing cloak\")\n"
        "    end\n"
        "    return\n"
        "end\n",
        "@SyntheticInventoryEquipped.lua",
        OpenYAMM::Game::ScriptedEventScope::Map);
    REQUIRE(scriptedProgram.has_value());

    OpenYAMM::Game::Party party = {};
    party.seed(createRegressionPartySeed());
    OpenYAMM::Game::Character *pMember = party.member(0);
    REQUIRE(pMember != nullptr);
    pMember->inventory.clear();
    pMember->equipment.cloak = CloakOfBaaItemId;

    OpenYAMM::Game::EventRuntime eventRuntime = {};
    OpenYAMM::Game::EventRuntimeState runtimeState = {};

    REQUIRE(eventRuntime.executeEventById(scriptedProgram, std::nullopt, 1, runtimeState, &party, nullptr));
    REQUIRE_FALSE(runtimeState.statusMessages.empty());
    CHECK_EQ(runtimeState.statusMessages.back(), "has cloak");
}

TEST_CASE("lua event runtime SpeakNPC opens pending npc talk dialogue")
{
    const std::optional<OpenYAMM::Game::ScriptedEventProgram> scriptedProgram = loadSyntheticScriptedProgram(
        "evt.map[451] = function()\n"
        "    evt._BeginEvent(451)\n"
        "    evt.SpeakNPC(39)\n"
        "    return\n"
        "end\n",
        "@SyntheticSpeakNpc.lua",
        OpenYAMM::Game::ScriptedEventScope::Map);
    REQUIRE(scriptedProgram.has_value());

    OpenYAMM::Game::EventRuntime eventRuntime = {};
    OpenYAMM::Game::EventRuntimeState runtimeState = {};

    REQUIRE(eventRuntime.executeEventById(scriptedProgram, std::nullopt, 451, runtimeState, nullptr, nullptr));
    REQUIRE(runtimeState.pendingDialogueContext.has_value());
    CHECK_EQ(runtimeState.pendingDialogueContext->kind, OpenYAMM::Game::DialogueContextKind::NpcTalk);
    CHECK_EQ(runtimeState.pendingDialogueContext->sourceId, 39u);
    CHECK_EQ(runtimeState.pendingDialogueContext->hostHouseId, 0u);
}

TEST_CASE("lua event runtime onload executes SpeakNPC handlers")
{
    const std::optional<OpenYAMM::Game::ScriptedEventProgram> scriptedProgram = loadSyntheticScriptedProgram(
        "evt.map[451] = function()\n"
        "    evt._BeginEvent(451)\n"
        "    evt.SpeakNPC(39)\n"
        "    return\n"
        "end\n"
        "evt.map[452] = function()\n"
        "    evt._BeginEvent(452)\n"
        "    evt.StatusText(\"setup still ran\")\n"
        "    return\n"
        "end\n",
        "@SyntheticOnLoadSpeakNpc.lua",
        OpenYAMM::Game::ScriptedEventScope::Map,
        {451, 452});
    REQUIRE(scriptedProgram.has_value());

    OpenYAMM::Game::EventRuntime eventRuntime = {};
    OpenYAMM::Game::EventRuntimeState runtimeState = {};

    REQUIRE(eventRuntime.buildOnLoadState(scriptedProgram, std::nullopt, std::nullopt, runtimeState));
    CHECK_EQ(runtimeState.localOnLoadEventsExecuted, 2u);
    CHECK_EQ(runtimeState.globalOnLoadEventsExecuted, 0u);
    REQUIRE(runtimeState.pendingDialogueContext.has_value());
    CHECK_EQ(runtimeState.pendingDialogueContext->kind, OpenYAMM::Game::DialogueContextKind::NpcTalk);
    CHECK_EQ(runtimeState.pendingDialogueContext->sourceId, 39u);
}

TEST_CASE("lua event debug print includes source and line")
{
    const std::optional<OpenYAMM::Game::ScriptedEventProgram> scriptedProgram = loadSyntheticScriptedProgram(
        "evt.map[700] = function()\n"
        "    evt._BeginEvent(700)\n"
        "    evt.Debug(\"alpha\", 42, true)\n"
        "end\n",
        "@SyntheticDebugPrint.lua",
        OpenYAMM::Game::ScriptedEventScope::Map);
    REQUIRE(scriptedProgram.has_value());

    OpenYAMM::Game::EventRuntime eventRuntime = {};
    OpenYAMM::Game::EventRuntimeState runtimeState = {};
    std::ostringstream capturedOutput;
    std::streambuf *pPreviousBuffer = std::cout.rdbuf(capturedOutput.rdbuf());

    const bool executed =
        eventRuntime.executeEventById(scriptedProgram, std::nullopt, 700, runtimeState, nullptr, nullptr);
    std::cout.rdbuf(pPreviousBuffer);

    REQUIRE(executed);
    CHECK_EQ(capturedOutput.str(), "[SyntheticDebugPrint.lua:3]: alpha\t42\ttrue\n");
}

TEST_CASE("lua event runtime onload sees party quest bits")
{
    const std::optional<OpenYAMM::Game::ScriptedEventProgram> scriptedProgram = loadSyntheticScriptedProgram(
        "evt.map[2] = function()\n"
        "    evt._BeginEvent(2)\n"
        "    if evt.Cmp(2359312, 36) then\n"
        "        evt.SetFacetBit(25, 0x00002000, 0)\n"
        "    else\n"
        "        evt.SetFacetBit(25, 0x00002000, 1)\n"
        "    end\n"
        "    return\n"
        "end\n",
        "@SyntheticOnLoadPartyQuestBit.lua",
        OpenYAMM::Game::ScriptedEventScope::Map,
        {2});
    REQUIRE(scriptedProgram.has_value());

    OpenYAMM::Game::Party party = {};
    party.seed(createRegressionPartySeed());
    party.campaign().setQuestBit(36, true);

    OpenYAMM::Game::EventRuntime eventRuntime = {};
    OpenYAMM::Game::EventRuntimeState runtimeState = {};
    const uint32_t invisibleBit = OpenYAMM::Game::faceAttributeBit(OpenYAMM::Game::FaceAttribute::Invisible);

    REQUIRE(eventRuntime.executeOnLoadEvents(scriptedProgram, std::nullopt, runtimeState, &party, nullptr));
    CHECK_EQ(runtimeState.localOnLoadEventsExecuted, 1u);
    REQUIRE(runtimeState.facetClearMasks.contains(25));
    CHECK((runtimeState.facetClearMasks.at(25) & invisibleBit) != 0);

    const auto setIt = runtimeState.facetSetMasks.find(25);
    const bool invisibleBitWasSet =
        setIt != runtimeState.facetSetMasks.end() && (setIt->second & invisibleBit) != 0;
    CHECK_FALSE(invisibleBitWasSet);
}

TEST_CASE("lua event runtime onload sets party quest bits")
{
    constexpr uint32_t QBitId = 721;
    constexpr uint32_t QBitSelector = (QBitId << 16) | static_cast<uint32_t>(OpenYAMM::Game::EvtVariable::QBits);

    const std::optional<OpenYAMM::Game::ScriptedEventProgram> scriptedProgram = loadSyntheticScriptedProgram(
        "evt.map[1] = function()\n"
        "    evt._BeginEvent(1)\n"
        "    if not evt.Cmp(" + std::to_string(QBitSelector) + ", " + std::to_string(QBitId) + ") then\n"
        "        evt.Add(" + std::to_string(QBitSelector) + ", " + std::to_string(QBitId) + ")\n"
        "    end\n"
        "    return\n"
        "end\n",
        "@SyntheticOnLoadSetPartyQuestBit.lua",
        OpenYAMM::Game::ScriptedEventScope::Map,
        {1});
    REQUIRE(scriptedProgram.has_value());

    OpenYAMM::Game::Party party = {};
    party.seed(createRegressionPartySeed());
    party.campaign().setQuestBit(QBitId, false);

    OpenYAMM::Game::EventRuntime eventRuntime = {};
    OpenYAMM::Game::EventRuntimeState runtimeState = {};

    REQUIRE(eventRuntime.executeOnLoadEvents(scriptedProgram, std::nullopt, runtimeState, &party, nullptr));
    CHECK_EQ(runtimeState.localOnLoadEventsExecuted, 1u);
    CHECK(party.campaign().hasQuestBit(QBitId));
}

TEST_CASE("dagger wound onload seeds starting roster quest bits")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    REQUIRE(gameData.out01LocalEventProgram.has_value());

    OpenYAMM::Game::Party party = {};
    party.seed(createRegressionPartySeed());

    OpenYAMM::Game::EventRuntime eventRuntime = {};
    OpenYAMM::Game::EventRuntimeState runtimeState = {};

    REQUIRE(eventRuntime.executeOnLoadEvents(
        gameData.out01LocalEventProgram,
        gameData.globalEventProgram,
        runtimeState,
        &party,
        nullptr));
    CHECK_EQ(runtimeState.localOnLoadEventsExecuted, 4u);
    CHECK(party.campaign().hasQuestBit(226));
    CHECK(party.campaign().hasQuestBit(306));
    CHECK(party.campaign().hasQuestBit(401));
    CHECK(party.campaign().hasQuestBit(407));
}

TEST_CASE("lua event runtime resolves MM8 invisible event variable alias")
{
    const std::optional<OpenYAMM::Game::ScriptedEventProgram> scriptedProgram = loadSyntheticScriptedProgram(
        "evt.map[1] = function()\n"
        "    evt._BeginEvent(1)\n"
        "    if evt.Cmp(316, 0) then\n"
        "        evt.StatusText(\"blocked\")\n"
        "        return\n"
        "    end\n"
        "    evt.StatusText(\"warning\")\n"
        "    return\n"
        "end\n",
        "@SyntheticMm8InvisibleAlias.lua",
        OpenYAMM::Game::ScriptedEventScope::Map);
    REQUIRE(scriptedProgram.has_value());

    OpenYAMM::Game::EventRuntime eventRuntime = {};
    OpenYAMM::Game::EventRuntimeState runtimeState = {};
    OpenYAMM::Game::Party party = {};
    party.seed(createRegressionPartySeed());

    REQUIRE(eventRuntime.executeEventById(scriptedProgram, std::nullopt, 1, runtimeState, &party, nullptr));
    REQUIRE_FALSE(runtimeState.statusMessages.empty());
    CHECK_EQ(runtimeState.statusMessages.back(), "warning");

    runtimeState.statusMessages.clear();
    party.applyPartyBuff(
        OpenYAMM::Game::PartyBuffId::Invisibility,
        60.0f,
        0,
        0,
        0,
        OpenYAMM::Game::SkillMastery::Normal,
        0);

    REQUIRE(eventRuntime.executeEventById(scriptedProgram, std::nullopt, 1, runtimeState, &party, nullptr));
    REQUIRE_FALSE(runtimeState.statusMessages.empty());
    CHECK_EQ(runtimeState.statusMessages.back(), "blocked");
}

TEST_CASE("lua event runtime separates persistent actor masks from current hostility requests")
{
    const std::optional<OpenYAMM::Game::ScriptedEventProgram> scriptedProgram = loadSyntheticScriptedProgram(
        "evt.map[1] = function()\n"
        "    evt._BeginEvent(1)\n"
        "    evt.SetMonGroupBit(44, 0x01000000, 1)\n"
        "    return\n"
        "end\n"
        "evt.map[2] = function()\n"
        "    evt._BeginEvent(2)\n"
        "    evt.StatusText(\"plate reset\")\n"
        "    return\n"
        "end\n",
        "@SyntheticHostilityRequests.lua",
        OpenYAMM::Game::ScriptedEventScope::Map);
    REQUIRE(scriptedProgram.has_value());

    OpenYAMM::Game::EventRuntime eventRuntime = {};
    OpenYAMM::Game::EventRuntimeState runtimeState = {};
    const uint32_t hostileBit = static_cast<uint32_t>(OpenYAMM::Game::EvtActorAttribute::Hostile);

    REQUIRE(eventRuntime.executeEventById(scriptedProgram, std::nullopt, 1, runtimeState, nullptr, nullptr));
    REQUIRE(runtimeState.actorGroupSetMasks.contains(44));
    CHECK((runtimeState.actorGroupSetMasks.at(44) & hostileBit) != 0);
    REQUIRE(runtimeState.actorGroupHostilityRequests.contains(44));
    CHECK(runtimeState.actorGroupHostilityRequests.at(44));

    REQUIRE(eventRuntime.executeEventById(scriptedProgram, std::nullopt, 2, runtimeState, nullptr, nullptr));
    REQUIRE(runtimeState.actorGroupSetMasks.contains(44));
    CHECK((runtimeState.actorGroupSetMasks.at(44) & hostileBit) != 0);
    CHECK(runtimeState.actorGroupHostilityRequests.empty());
}

TEST_CASE("lua event runtime treats numeric zero as false for actor group bits")
{
    const std::optional<OpenYAMM::Game::ScriptedEventProgram> scriptedProgram = loadSyntheticScriptedProgram(
        "evt.map[1] = function()\n"
        "    evt._BeginEvent(1)\n"
        "    evt.SetMonGroupBit(44, 0x01000000, 0)\n"
        "    return\n"
        "end\n",
        "@SyntheticNumericZeroActorGroupBit.lua",
        OpenYAMM::Game::ScriptedEventScope::Map);
    REQUIRE(scriptedProgram.has_value());

    OpenYAMM::Game::EventRuntime eventRuntime = {};
    OpenYAMM::Game::EventRuntimeState runtimeState = {};
    const uint32_t hostileBit = static_cast<uint32_t>(OpenYAMM::Game::EvtActorAttribute::Hostile);

    REQUIRE(eventRuntime.executeEventById(scriptedProgram, std::nullopt, 1, runtimeState, nullptr, nullptr));
    REQUIRE(runtimeState.actorGroupClearMasks.contains(44));
    CHECK((runtimeState.actorGroupClearMasks.at(44) & hostileBit) != 0);
    CHECK_FALSE(runtimeState.actorGroupSetMasks.contains(44));
    REQUIRE(runtimeState.actorGroupHostilityRequests.contains(44));
    CHECK_FALSE(runtimeState.actorGroupHostilityRequests.at(44));
}

TEST_CASE("lua event runtime treats numeric zero as false for facet bits")
{
    const std::optional<OpenYAMM::Game::ScriptedEventProgram> scriptedProgram = loadSyntheticScriptedProgram(
        "evt.map[1] = function()\n"
        "    evt._BeginEvent(1)\n"
        "    evt.SetFacetBit(25, 0x00002000, 0)\n"
        "    return\n"
        "end\n",
        "@SyntheticNumericZeroFacetBit.lua",
        OpenYAMM::Game::ScriptedEventScope::Map);
    REQUIRE(scriptedProgram.has_value());

    OpenYAMM::Game::EventRuntime eventRuntime = {};
    OpenYAMM::Game::EventRuntimeState runtimeState = {};
    const uint32_t invisibleBit = OpenYAMM::Game::faceAttributeBit(OpenYAMM::Game::FaceAttribute::Invisible);

    REQUIRE(eventRuntime.executeEventById(scriptedProgram, std::nullopt, 1, runtimeState, nullptr, nullptr));
    REQUIRE(runtimeState.facetClearMasks.contains(25));
    CHECK((runtimeState.facetClearMasks.at(25) & invisibleBit) != 0);

    const auto setIt = runtimeState.facetSetMasks.find(25);
    const bool invisibleBitWasSet =
        setIt != runtimeState.facetSetMasks.end() && (setIt->second & invisibleBit) != 0;
    CHECK_FALSE(invisibleBitWasSet);
}

TEST_CASE("save preview bmp decoder accepts current 32 bit preview payloads")
{
    const std::vector<uint8_t> sourcePixels = {
        10, 20, 30, 255,
        40, 50, 60, 128
    };
    const std::vector<uint8_t> bmp = OpenYAMM::Game::SavePreviewImage::encodeBgraToBmp(2, 1, sourcePixels);
    REQUIRE_FALSE(bmp.empty());

    int width = 0;
    int height = 0;
    std::vector<uint8_t> decodedPixels;
    CHECK(OpenYAMM::Game::SavePreviewImage::decodeBmpBytesToBgra(bmp, width, height, decodedPixels));
    CHECK_EQ(width, 2);
    CHECK_EQ(height, 1);
    CHECK_EQ(decodedPixels, sourcePixels);
}

TEST_CASE("save preview bmp decoder refuses a shared save's preview with an impossible size")
{
    const std::vector<uint8_t> sourcePixels = {10, 20, 30, 255, 40, 50, 60, 128};
    const std::vector<uint8_t> valid = OpenYAMM::Game::SavePreviewImage::encodeBgraToBmp(2, 1, sourcePixels);
    REQUIRE_FALSE(valid.empty());

    const auto withSize = [&valid](uint32_t width, uint32_t height)
    {
        std::vector<uint8_t> bytes = valid;
        for (size_t i = 0; i < 4; ++i)
        {
            bytes[18 + i] = uint8_t(width >> (8 * i));
            bytes[22 + i] = uint8_t(height >> (8 * i));
        }
        return bytes;
    };

    int width = 0;
    int height = 0;
    std::vector<uint8_t> pixels;
    // The smallest int32 height (std::abs of it is undefined), a width and height whose row arithmetic would wrap,
    // and a width far over the decoders' limit.
    CHECK_FALSE(OpenYAMM::Game::SavePreviewImage::decodeBmpBytesToBgra(
        withSize(2, 0x80000000u), width, height, pixels));
    CHECK_FALSE(OpenYAMM::Game::SavePreviewImage::decodeBmpBytesToBgra(
        withSize(0x7fffffffu, 0x7fffffffu), width, height, pixels));
    CHECK_FALSE(OpenYAMM::Game::SavePreviewImage::decodeBmpBytesToBgra(withSize(1u << 20, 1), width, height, pixels));
    CHECK(pixels.empty());
}

TEST_CASE("lua MoveToMap with transition ids opens shared transition dialog instead of immediate move")
{
    const std::optional<OpenYAMM::Game::ScriptedEventProgram> scriptedProgram = loadSyntheticScriptedProgram(
        "evt.map[1] = function()\n"
        "    evt._BeginEvent(1)\n"
        "    evt.MoveToMap(-500, -1567, -63, 512, 0, 0, 363, 9, \"\1D18.blv\")\n"
        "    return\n"
        "end\n",
        "@SyntheticDungeonTransition.lua",
        OpenYAMM::Game::ScriptedEventScope::Map);
    REQUIRE(scriptedProgram.has_value());

    OpenYAMM::Game::EventRuntime eventRuntime = {};
    OpenYAMM::Game::EventRuntimeState runtimeState = {};

    REQUIRE(eventRuntime.executeEventById(scriptedProgram, std::nullopt, 1, runtimeState, nullptr, nullptr));
    CHECK_FALSE(runtimeState.pendingMapMove.has_value());
    REQUIRE(runtimeState.pendingDialogueContext.has_value());
    CHECK_EQ(runtimeState.pendingDialogueContext->kind, OpenYAMM::Game::DialogueContextKind::MapTransition);
    REQUIRE(runtimeState.pendingDialogueContext->transitionMapMove.has_value());
    CHECK_EQ(runtimeState.pendingDialogueContext->transitionMapMove->mapName, std::optional<std::string>("D18.blv"));
    CHECK_EQ(runtimeState.pendingDialogueContext->transitionMapMove->x, -500);
    CHECK_EQ(runtimeState.pendingDialogueContext->transitionTextId, 363u);
    CHECK_EQ(runtimeState.pendingDialogueContext->transitionImageId, 9u);
}

TEST_CASE("lua MoveToMap without transition ids queues direct map move")
{
    const std::optional<OpenYAMM::Game::ScriptedEventProgram> scriptedProgram = loadSyntheticScriptedProgram(
        "evt.map[1] = function()\n"
        "    evt._BeginEvent(1)\n"
        "    evt.MoveToMap(12808, 6832, 64, 512, 0, 0, 0, 0, \"outb3.odm\")\n"
        "    return\n"
        "end\n",
        "@SyntheticDirectMapMove.lua",
        OpenYAMM::Game::ScriptedEventScope::Map);
    REQUIRE(scriptedProgram.has_value());

    OpenYAMM::Game::EventRuntime eventRuntime = {};
    OpenYAMM::Game::EventRuntimeState runtimeState = {};

    REQUIRE(eventRuntime.executeEventById(scriptedProgram, std::nullopt, 1, runtimeState, nullptr, nullptr));
    CHECK_FALSE(runtimeState.pendingDialogueContext.has_value());
    REQUIRE(runtimeState.pendingMapMove.has_value());
    CHECK_EQ(runtimeState.pendingMapMove->mapName, std::optional<std::string>("outb3.odm"));
    CHECK_EQ(runtimeState.pendingMapMove->x, 12808);
    CHECK_EQ(runtimeState.pendingMapMove->y, 6832);
    CHECK_EQ(runtimeState.pendingMapMove->z, 64);
}

TEST_CASE("lua MoveToMap current-map sentinel queues same-map teleport")
{
    const std::optional<OpenYAMM::Game::ScriptedEventProgram> scriptedProgram = loadSyntheticScriptedProgram(
        "evt.map[1] = function()\n"
        "    evt._BeginEvent(1)\n"
        "    evt.MoveToMap(-3136, 2240, 224, 1024, 0, 0, 0, 0, \"0.\")\n"
        "    return\n"
        "end\n",
        "@SyntheticSameMapMove.lua",
        OpenYAMM::Game::ScriptedEventScope::Map);
    REQUIRE(scriptedProgram.has_value());

    OpenYAMM::Game::EventRuntime eventRuntime = {};
    OpenYAMM::Game::EventRuntimeState runtimeState = {};

    REQUIRE(eventRuntime.executeEventById(scriptedProgram, std::nullopt, 1, runtimeState, nullptr, nullptr));
    CHECK_FALSE(runtimeState.pendingDialogueContext.has_value());
    REQUIRE(runtimeState.pendingMapMove.has_value());
    CHECK_FALSE(runtimeState.pendingMapMove->mapName.has_value());
    CHECK_EQ(runtimeState.pendingMapMove->x, -3136);
    CHECK_EQ(runtimeState.pendingMapMove->y, 2240);
    CHECK_EQ(runtimeState.pendingMapMove->z, 224);
}

TEST_CASE("dungeon transition dialog uses trans table title text icon and transition video metadata")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::EventRuntimeState runtimeState = {};
    OpenYAMM::Game::EventRuntimeState::PendingMapMove mapMove = {};
    mapMove.mapName = std::string("D18.blv");
    mapMove.x = -500;
    mapMove.y = -1567;
    mapMove.z = -63;

    OpenYAMM::Game::EventRuntimeState::PendingDialogueContext context = {};
    context.kind = OpenYAMM::Game::DialogueContextKind::MapTransition;
    context.transitionMapMove = mapMove;
    context.transitionTextId = 363;
    context.transitionImageId = 9;
    runtimeState.pendingDialogueContext = context;

    const OpenYAMM::Game::EventDialogContent dialog = OpenYAMM::Game::buildEventDialogContent(
        runtimeState,
        0,
        true,
        nullptr,
        nullptr,
        nullptr,
        nullptr,
        &gameData.transitionTable,
        nullptr,
        nullptr,
        nullptr,
        nullptr,
        0.0f);

    REQUIRE(dialog.isActive);
    CHECK_EQ(dialog.presentation, OpenYAMM::Game::EventDialogPresentation::Transition);
    CHECK_EQ(dialog.title, "Naga Vault");
    REQUIRE_FALSE(dialog.lines.empty());
    CHECK(dialog.lines.front().find("stonework") != std::string::npos);
    CHECK_EQ(dialog.participantTextureName, "IDOOR");
    CHECK_EQ(dialog.videoName, "naga_vlt");
    CHECK_EQ(dialog.videoDirectory, "Videos/Transitions");
    REQUIRE_EQ(dialog.actions.size(), 2u);
    CHECK_EQ(dialog.actions[0].kind, OpenYAMM::Game::EventDialogActionKind::MapTransitionConfirm);
    CHECK_EQ(dialog.actions[1].kind, OpenYAMM::Game::EventDialogActionKind::MapTransitionCancel);
}

TEST_CASE("transition dialog shows MMerge's destination text and keeps the house's title")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::EventRuntimeState runtimeState = {};
    OpenYAMM::Game::EventRuntimeState::PendingMapMove mapMove = {};
    mapMove.mapName = std::string("oracle.blv");

    // Free Haven's oracle door names house 451 (The Oracle), whose trans.txt line belongs to the Control Center.
    OpenYAMM::Game::EventRuntimeState::PendingDialogueContext context = {};
    context.kind = OpenYAMM::Game::DialogueContextKind::MapTransition;
    context.transitionMapMove = mapMove;
    context.transitionTextId = 451;
    context.transitionImageId = 9;
    runtimeState.pendingDialogueContext = context;

    const OpenYAMM::Game::EventDialogContent dialog = OpenYAMM::Game::buildEventDialogContent(
        runtimeState,
        0,
        true,
        nullptr,
        nullptr,
        nullptr,
        nullptr,
        &gameData.transitionTable,
        nullptr,
        nullptr,
        nullptr,
        nullptr,
        0.0f);

    REQUIRE(dialog.isActive);
    REQUIRE_FALSE(dialog.lines.empty());
    CHECK(dialog.lines.front().find("The Oracle has provided") != std::string::npos);
    CHECK(dialog.lines.front().find("Control Center") == std::string::npos);
}

TEST_CASE("merged dungeon transition dialog uses world house movie metadata before shared title fallback")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();

    OpenYAMM::Game::EventRuntimeState mm6RuntimeState = {};
    OpenYAMM::Game::EventRuntimeState::PendingMapMove mm6MapMove = {};
    mm6MapMove.mapName = std::string("6d02.blv");

    OpenYAMM::Game::EventRuntimeState::PendingDialogueContext mm6Context = {};
    mm6Context.kind = OpenYAMM::Game::DialogueContextKind::MapTransition;
    mm6Context.transitionMapMove = mm6MapMove;
    mm6Context.transitionTextId = 166;
    mm6Context.transitionImageId = 1;
    mm6RuntimeState.pendingDialogueContext = mm6Context;

    OpenYAMM::Game::MapStatsEntry newSorpigal = {};
    newSorpigal.id = 151;
    newSorpigal.name = "New Sorpigal";
    newSorpigal.fileName = "oute3.odm";
    OpenYAMM::Game::MapStatsEntry mm6AbandonedTemple = {};
    mm6AbandonedTemple.id = 153;
    mm6AbandonedTemple.name = "Abandoned Temple";
    mm6AbandonedTemple.fileName = "6d02.blv";
    const std::vector<OpenYAMM::Game::MapStatsEntry> mm6MapEntries = {newSorpigal, mm6AbandonedTemple};

    const OpenYAMM::Game::EventDialogContent mm6Dialog = OpenYAMM::Game::buildEventDialogContent(
        mm6RuntimeState,
        0,
        true,
        nullptr,
        &gameData.houseTable,
        nullptr,
        nullptr,
        &gameData.transitionTable,
        &newSorpigal,
        &mm6MapEntries,
        nullptr,
        nullptr,
        0.0f);

    REQUIRE(mm6Dialog.isActive);
    CHECK_EQ(mm6Dialog.title, "Abandoned Temple");
    CHECK_EQ(mm6Dialog.videoName, "d02");
    CHECK_EQ(mm6Dialog.videoDirectory, "Videos/Transitions");

    OpenYAMM::Game::EventRuntimeState mm6ExitRuntimeState = {};
    OpenYAMM::Game::EventRuntimeState::PendingMapMove mm6ExitMapMove = {};
    mm6ExitMapMove.mapName = std::string("oute3.odm");

    OpenYAMM::Game::EventRuntimeState::PendingDialogueContext mm6ExitContext = {};
    mm6ExitContext.kind = OpenYAMM::Game::DialogueContextKind::MapTransition;
    mm6ExitContext.transitionMapMove = mm6ExitMapMove;
    mm6ExitContext.transitionImageId = 1;
    mm6ExitRuntimeState.pendingDialogueContext = mm6ExitContext;

    const OpenYAMM::Game::EventDialogContent mm6ExitDialog = OpenYAMM::Game::buildEventDialogContent(
        mm6ExitRuntimeState,
        0,
        true,
        nullptr,
        &gameData.houseTable,
        nullptr,
        nullptr,
        &gameData.transitionTable,
        &mm6AbandonedTemple,
        &mm6MapEntries,
        nullptr,
        nullptr,
        0.0f);

    REQUIRE(mm6ExitDialog.isActive);
    CHECK_EQ(mm6ExitDialog.title, "Abandoned Temple");
    CHECK(mm6ExitDialog.videoName.empty());
    CHECK(mm6ExitDialog.videoDirectory.empty());

    OpenYAMM::Game::EventRuntimeState mm7RuntimeState = {};
    OpenYAMM::Game::EventRuntimeState::PendingMapMove mm7MapMove = {};
    mm7MapMove.mapName = std::string("7d06.blv");

    OpenYAMM::Game::EventRuntimeState::PendingDialogueContext mm7Context = {};
    mm7Context.kind = OpenYAMM::Game::DialogueContextKind::MapTransition;
    mm7Context.transitionMapMove = mm7MapMove;
    mm7Context.transitionTextId = 131;
    mm7Context.transitionImageId = 1;
    mm7RuntimeState.pendingDialogueContext = mm7Context;

    OpenYAMM::Game::MapStatsEntry emeraldIsland = {};
    emeraldIsland.id = 62;
    emeraldIsland.name = "Emerald Island";
    emeraldIsland.fileName = "7out01.odm";
    OpenYAMM::Game::MapStatsEntry mm7TempleOfTheMoon = {};
    mm7TempleOfTheMoon.id = 80;
    mm7TempleOfTheMoon.name = "The Temple of the Moon";
    mm7TempleOfTheMoon.fileName = "7d06.blv";
    const std::vector<OpenYAMM::Game::MapStatsEntry> mm7MapEntries = {emeraldIsland, mm7TempleOfTheMoon};

    const OpenYAMM::Game::EventDialogContent mm7Dialog = OpenYAMM::Game::buildEventDialogContent(
        mm7RuntimeState,
        0,
        true,
        nullptr,
        &gameData.houseTable,
        nullptr,
        nullptr,
        &gameData.transitionTable,
        &emeraldIsland,
        &mm7MapEntries,
        nullptr,
        nullptr,
        0.0f);

    REQUIRE(mm7Dialog.isActive);
    CHECK_EQ(mm7Dialog.title, "The Temple of the Moon");
    CHECK_EQ(mm7Dialog.videoName, "out01 temple of the moon");
    CHECK_EQ(mm7Dialog.videoDirectory, "Videos/Transitions");

    OpenYAMM::Game::EventRuntimeState mm7ExitRuntimeState = {};
    OpenYAMM::Game::EventRuntimeState::PendingMapMove mm7ExitMapMove = {};
    mm7ExitMapMove.mapName = std::string("7out01.odm");

    OpenYAMM::Game::EventRuntimeState::PendingDialogueContext mm7ExitContext = {};
    mm7ExitContext.kind = OpenYAMM::Game::DialogueContextKind::MapTransition;
    mm7ExitContext.transitionMapMove = mm7ExitMapMove;
    mm7ExitContext.transitionImageId = 1;
    mm7ExitRuntimeState.pendingDialogueContext = mm7ExitContext;

    const OpenYAMM::Game::EventDialogContent mm7ExitDialog = OpenYAMM::Game::buildEventDialogContent(
        mm7ExitRuntimeState,
        0,
        true,
        nullptr,
        &gameData.houseTable,
        nullptr,
        nullptr,
        &gameData.transitionTable,
        &mm7TempleOfTheMoon,
        &mm7MapEntries,
        nullptr,
        nullptr,
        0.0f);

    REQUIRE(mm7ExitDialog.isActive);
    CHECK_EQ(mm7ExitDialog.title, "The Temple of the Moon");
    CHECK(mm7ExitDialog.videoName.empty());
    CHECK(mm7ExitDialog.videoDirectory.empty());
}

TEST_CASE("outdoor boundary transition dialog uses default outdoor map icon")
{
    OpenYAMM::Game::EventRuntimeState runtimeState = {};
    OpenYAMM::Game::MapStatsEntry originMap = {};
    originMap.name = "Ravenshore";
    originMap.fileName = "Out02.odm";
    OpenYAMM::Game::MapEdgeTransition eastTransition = {};
    eastTransition.destinationMapFileName = "Out06.odm";
    eastTransition.travelDays = 1;
    originMap.eastTransition = eastTransition;

    OpenYAMM::Game::MapStatsEntry destinationMap = {};
    destinationMap.name = "Garrote Gorge";
    destinationMap.fileName = "Out06.odm";
    const std::vector<OpenYAMM::Game::MapStatsEntry> mapEntries = {originMap, destinationMap};

    OpenYAMM::Game::EventRuntimeState::PendingDialogueContext context = {};
    context.kind = OpenYAMM::Game::DialogueContextKind::MapTransition;
    context.sourceId = static_cast<uint32_t>(OpenYAMM::Game::MapBoundaryEdge::East);
    runtimeState.pendingDialogueContext = context;

    const OpenYAMM::Game::EventDialogContent dialog = OpenYAMM::Game::buildEventDialogContent(
        runtimeState,
        0,
        true,
        nullptr,
        nullptr,
        nullptr,
        nullptr,
        nullptr,
        &originMap,
        &mapEntries,
        nullptr,
        nullptr,
        0.0f);

    REQUIRE(dialog.isActive);
    CHECK_EQ(dialog.presentation, OpenYAMM::Game::EventDialogPresentation::Transition);
    CHECK_EQ(dialog.participantVisual, OpenYAMM::Game::EventDialogParticipantVisual::MapIcon);
    CHECK_EQ(dialog.title, "Garrote Gorge");
    CHECK_EQ(dialog.participantTextureName, "Outside");
}

TEST_CASE("dungeon to outdoor transition dialog keeps dungeon transition icon")
{
    OpenYAMM::Game::EventRuntimeState runtimeState = {};
    OpenYAMM::Game::EventRuntimeState::PendingMapMove mapMove = {};
    mapMove.mapName = std::string("Out02.odm");

    OpenYAMM::Game::EventRuntimeState::PendingDialogueContext context = {};
    context.kind = OpenYAMM::Game::DialogueContextKind::MapTransition;
    context.transitionMapMove = mapMove;
    runtimeState.pendingDialogueContext = context;

    OpenYAMM::Game::MapStatsEntry currentMap = {};
    currentMap.name = "Abandoned Temple";
    currentMap.fileName = "D18.blv";
    OpenYAMM::Game::MapStatsEntry destinationMap = {};
    destinationMap.name = "Ravenshore";
    destinationMap.fileName = "Out02.odm";
    const std::vector<OpenYAMM::Game::MapStatsEntry> mapEntries = {currentMap, destinationMap};

    const OpenYAMM::Game::EventDialogContent dialog = OpenYAMM::Game::buildEventDialogContent(
        runtimeState,
        0,
        true,
        nullptr,
        nullptr,
        nullptr,
        nullptr,
        nullptr,
        &currentMap,
        &mapEntries,
        nullptr,
        nullptr,
        0.0f);

    REQUIRE(dialog.isActive);
    CHECK_EQ(dialog.presentation, OpenYAMM::Game::EventDialogPresentation::Transition);
    CHECK_EQ(dialog.title, "Abandoned Temple");
    CHECK_EQ(dialog.participantTextureName, "Ticon01");
}

TEST_CASE("lua event runtime treats explicit hint-only events as handled no-ops")
{
    std::string error;
    const std::optional<OpenYAMM::Game::ScriptedEventProgram> scriptedProgram =
        OpenYAMM::Game::ScriptedEventProgram::loadFromLuaText(
        "evt.meta.map.hint = {[42] = \"Bookshelf\"}\n"
        "evt.meta.map.summary = {[42] = \"Bookshelf\"}\n",
        "@SyntheticHintOnlyEvent.lua",
        OpenYAMM::Game::ScriptedEventScope::Map,
        error);
    REQUIRE(scriptedProgram.has_value());
    CHECK(scriptedProgram->isHintOnlyEvent(42));

    OpenYAMM::Game::EventRuntime eventRuntime = {};
    OpenYAMM::Game::EventRuntimeState runtimeState = {};

    CHECK(eventRuntime.executeEventById(scriptedProgram, std::nullopt, 42, runtimeState, nullptr, nullptr));
}

TEST_CASE("lua map hint-only events shadow colliding global handlers")
{
    std::string error;
    const std::optional<OpenYAMM::Game::ScriptedEventProgram> localProgram =
        OpenYAMM::Game::ScriptedEventProgram::loadFromLuaText(
        "evt.meta.map.hint = {[176] = \"Needful Things\"}\n"
        "evt.meta.map.summary = {[176] = \"Needful Things\"}\n",
        "@SyntheticLocalHintOnlyEvent.lua",
        OpenYAMM::Game::ScriptedEventScope::Map,
        error);
    REQUIRE_MESSAGE(localProgram.has_value(), error.c_str());
    REQUIRE(localProgram->isHintOnlyEvent(176));

    const std::optional<OpenYAMM::Game::ScriptedEventProgram> globalProgram = loadSyntheticScriptedProgram(
        "evt.global[176] = function()\n"
        "    evt._BeginEvent(176)\n"
        "    evt.SimpleMessage(\"global\")\n"
        "    return\n"
        "end\n",
        "@SyntheticGlobalCollisionEvent.lua",
        OpenYAMM::Game::ScriptedEventScope::Global);
    REQUIRE(globalProgram.has_value());

    OpenYAMM::Game::EventRuntime eventRuntime = {};
    OpenYAMM::Game::EventRuntimeState runtimeState = {};

    CHECK(eventRuntime.executeEventById(localProgram, globalProgram, 176, runtimeState, nullptr, nullptr));
    CHECK(runtimeState.messages.empty());

    OpenYAMM::Game::EventRuntimeState localOnlyState = {};
    CHECK_FALSE(eventRuntime.executeEventById(
        std::nullopt,
        globalProgram,
        176,
        localOnlyState,
        nullptr,
        nullptr,
        std::nullopt,
        false));
    CHECK(localOnlyState.messages.empty());

    OpenYAMM::Game::EventRuntimeState explicitFallbackState = {};
    CHECK(eventRuntime.executeEventById(
        std::nullopt,
        globalProgram,
        176,
        explicitFallbackState,
        nullptr,
        nullptr,
        std::nullopt,
        true));
    REQUIRE_EQ(explicitFallbackState.messages.size(), 1u);
    CHECK_EQ(explicitFallbackState.messages.front(), "global");
}

TEST_CASE("event runtime caches facet invisible override state")
{
    OpenYAMM::Game::EventRuntimeState runtimeState = {};
    const uint32_t invisibleBit = OpenYAMM::Game::faceAttributeBit(OpenYAMM::Game::FaceAttribute::Invisible);

    runtimeState.facetSetMasks[12] = invisibleBit;
    CHECK(runtimeState.hasFacetInvisibleOverride(12));
    CHECK_FALSE(runtimeState.hasFacetInvisibleOverride(13));

    runtimeState.facetClearMasks[12] = invisibleBit;
    ++runtimeState.outdoorSurfaceRevision;
    CHECK_FALSE(runtimeState.hasFacetInvisibleOverride(12));

    runtimeState.facetClearMasks.erase(12);
    ++runtimeState.outdoorSurfaceRevision;
    CHECK(runtimeState.hasFacetInvisibleOverride(12));
}

TEST_CASE("outdoor bmodel collision geometry keeps invisible faces and uses authored planes")
{
    OpenYAMM::Game::OutdoorBModel bmodel = {};
    bmodel.vertices.push_back({0, 0, 0});
    bmodel.vertices.push_back({128, 0, 0});
    bmodel.vertices.push_back({128, 128, 0});
    bmodel.vertices.push_back({0, 128, 0});

    OpenYAMM::Game::OutdoorBModelFace face = {};
    face.attributes = OpenYAMM::Game::faceAttributeBit(OpenYAMM::Game::FaceAttribute::Invisible);
    face.vertexIndices = {0, 1, 2, 3};
    face.planeNormalX = 65536;
    face.planeNormalY = 0;
    face.planeNormalZ = 0;

    OpenYAMM::Game::OutdoorFaceGeometryData geometry = {};
    REQUIRE(OpenYAMM::Game::buildOutdoorFaceGeometry(bmodel, 0, face, 0, geometry));
    CHECK(geometry.normal.x > 0.99f);
    CHECK(std::abs(geometry.normal.z) < 0.01f);

    face.attributes = OpenYAMM::Game::faceAttributeBit(OpenYAMM::Game::FaceAttribute::Untouchable);
    CHECK_FALSE(OpenYAMM::Game::buildOutdoorFaceGeometry(bmodel, 0, face, 0, geometry));
    CHECK(OpenYAMM::Game::buildOutdoorFaceGeometry(bmodel, 0, face, 0, geometry, true));
}

TEST_CASE("moving outdoor faces preserve spatial grids until they cross a cell boundary")
{
    OpenYAMM::Game::OutdoorFaceGeometryData before = {};
    before.minX = 10.0f;
    before.maxX = 50.0f;
    before.minY = 20.0f;
    before.maxY = 60.0f;

    OpenYAMM::Game::OutdoorFaceGeometryData withinCell = before;
    withinCell.minX += 20.0f;
    withinCell.maxX += 20.0f;
    CHECK(OpenYAMM::Game::outdoorFaceOccupiesSameGridCells(
        before, withinCell, 0.0f, 0.0f, 2, 2, 100.0f));

    OpenYAMM::Game::OutdoorFaceGeometryData acrossBoundary = before;
    acrossBoundary.minX += 60.0f;
    acrossBoundary.maxX += 60.0f;
    CHECK_FALSE(OpenYAMM::Game::outdoorFaceOccupiesSameGridCells(
        before, acrossBoundary, 0.0f, 0.0f, 2, 2, 100.0f));

    OpenYAMM::Game::OutdoorFaceGeometryData outsideGrid = before;
    outsideGrid.minY = 210.0f;
    outsideGrid.maxY = 250.0f;
    CHECK_FALSE(OpenYAMM::Game::outdoorFaceOccupiesSameGridCells(
        before, outsideGrid, 0.0f, 0.0f, 2, 2, 100.0f));
}

TEST_CASE("indoor support sampling includes mechanism floor faces omitted from sector floor lists")
{
    OpenYAMM::Game::IndoorMapData mapData = {};
    mapData.vertices = {
        {0, 0, 0},
        {512, 0, 0},
        {512, 1024, 0},
        {0, 1024, 0},
        {512, 0, 0},
        {1024, 0, 0},
        {1024, 1024, 0},
        {512, 1024, 0},
    };

    OpenYAMM::Game::IndoorFace staticFloor = {};
    staticFloor.vertexIndices = {0, 1, 2, 3};
    staticFloor.facetType = 3;
    staticFloor.roomNumber = 1;

    OpenYAMM::Game::IndoorFace platformFloor = {};
    platformFloor.vertexIndices = {4, 5, 6, 7};
    platformFloor.facetType = 3;
    platformFloor.roomNumber = 1;

    mapData.faces = {staticFloor, platformFloor};

    OpenYAMM::Game::IndoorSector dummySector = {};
    OpenYAMM::Game::IndoorSector sector = {};
    sector.floorCount = 1;
    sector.faceCount = 2;
    sector.nonBspFaceCount = 2;
    sector.minX = 0;
    sector.maxX = 1024;
    sector.minY = 0;
    sector.maxY = 1024;
    sector.minZ = 0;
    sector.maxZ = 256;
    sector.floorFaceIds = {0};
    sector.faceIds = {0, 1};
    sector.nonBspFaceIds = sector.faceIds;
    mapData.sectors = {dummySector, sector};

    OpenYAMM::Game::MapDeltaDoor platform = {};
    platform.doorId = 71;
    platform.directionZ = 65536;
    platform.moveLength = 640;
    platform.openSpeed = 150;
    platform.closeSpeed = 150;
    platform.state = static_cast<uint16_t>(OpenYAMM::Game::EvtMechanismState::Open);
    platform.vertexIds = {4, 5, 6, 7};
    platform.faceIds = {1};
    platform.xOffsets = {512, 1024, 1024, 512};
    platform.yOffsets = {0, 0, 1024, 1024};
    platform.zOffsets = {0, 0, 0, 0};

    std::optional<OpenYAMM::Game::MapDeltaData> mapDeltaData = OpenYAMM::Game::MapDeltaData{};
    mapDeltaData->doors.push_back(platform);
    std::optional<OpenYAMM::Game::EventRuntimeState> eventRuntimeState = OpenYAMM::Game::EventRuntimeState{};
    OpenYAMM::Game::IndoorMovementController controller(mapData, &mapDeltaData, &eventRuntimeState);
    const OpenYAMM::Game::IndoorBodyDimensions body = {};
    const OpenYAMM::Game::IndoorMoveState state =
        controller.initializeStateFromEyePosition(768.0f, 512.0f, 160.0f, body);

    CHECK(state.grounded);
    CHECK_EQ(state.supportFaceIndex, 1u);
    CHECK_EQ(state.footZ, doctest::Approx(0.0f));
}

TEST_CASE("indoor support sampling ignores tiny mechanism caps over sector floors")
{
    OpenYAMM::Game::IndoorMapData mapData = {};
    mapData.vertices = {
        {0, 0, 0},
        {1024, 0, 0},
        {1024, 1024, 0},
        {0, 1024, 0},
        {492, 492, 24},
        {532, 492, 24},
        {532, 532, 24},
        {492, 532, 24},
    };

    OpenYAMM::Game::IndoorFace staticFloor = {};
    staticFloor.vertexIndices = {0, 1, 2, 3};
    staticFloor.facetType = 3;
    staticFloor.roomNumber = 1;

    OpenYAMM::Game::IndoorFace mechanismCap = {};
    mechanismCap.vertexIndices = {4, 5, 6, 7};
    mechanismCap.facetType = 3;
    mechanismCap.roomNumber = 1;

    mapData.faces = {staticFloor, mechanismCap};

    OpenYAMM::Game::IndoorSector dummySector = {};
    OpenYAMM::Game::IndoorSector sector = {};
    sector.floorCount = 1;
    sector.faceCount = 2;
    sector.nonBspFaceCount = 2;
    sector.minX = 0;
    sector.maxX = 1024;
    sector.minY = 0;
    sector.maxY = 1024;
    sector.minZ = 0;
    sector.maxZ = 256;
    sector.floorFaceIds = {0};
    sector.faceIds = {0, 1};
    sector.nonBspFaceIds = sector.faceIds;
    mapData.sectors = {dummySector, sector};

    OpenYAMM::Game::MapDeltaDoor cageDoor = {};
    cageDoor.doorId = 73;
    cageDoor.directionZ = 65536;
    cageDoor.moveLength = 256;
    cageDoor.openSpeed = 150;
    cageDoor.closeSpeed = 150;
    cageDoor.state = static_cast<uint16_t>(OpenYAMM::Game::EvtMechanismState::Open);
    cageDoor.vertexIds = {4, 5, 6, 7};
    cageDoor.faceIds = {1};
    cageDoor.xOffsets = {492, 532, 532, 492};
    cageDoor.yOffsets = {492, 492, 532, 532};
    cageDoor.zOffsets = {24, 24, 24, 24};

    std::optional<OpenYAMM::Game::MapDeltaData> mapDeltaData = OpenYAMM::Game::MapDeltaData{};
    mapDeltaData->doors.push_back(cageDoor);
    std::optional<OpenYAMM::Game::EventRuntimeState> eventRuntimeState = OpenYAMM::Game::EventRuntimeState{};
    OpenYAMM::Game::IndoorMovementController controller(mapData, &mapDeltaData, &eventRuntimeState);
    const OpenYAMM::Game::IndoorBodyDimensions body = {};
    const OpenYAMM::Game::IndoorMoveState state =
        controller.initializeStateFromEyePosition(512.0f, 512.0f, 184.0f, body);

    CHECK(state.grounded);
    CHECK_EQ(state.supportFaceIndex, 0u);
    CHECK_EQ(state.footZ, doctest::Approx(0.0f));

    OpenYAMM::Game::IndoorMoveState staleState = {};
    staleState.x = 512.0f;
    staleState.y = 512.0f;
    staleState.footZ = 24.0f;
    staleState.eyeHeight = body.height;
    staleState.sectorId = 1;
    staleState.eyeSectorId = 1;
    staleState.supportFaceIndex = 1;
    staleState.grounded = true;

    const OpenYAMM::Game::IndoorMoveState resolvedState =
        controller.resolveGroundedSupportState(staleState, body);

    CHECK(resolvedState.grounded);
    CHECK_EQ(resolvedState.supportFaceIndex, 0u);
    CHECK_EQ(resolvedState.footZ, doctest::Approx(0.0f));
}

TEST_CASE("indoor party key jump uses OpenEnroth impulse and gravity")
{
    OpenYAMM::Game::IndoorMapData mapData = {};
    mapData.vertices = {
        {-512, -512, 0},
        {512, -512, 0},
        {512, 512, 0},
        {-512, 512, 0},
    };

    OpenYAMM::Game::IndoorFace floor = {};
    floor.vertexIndices = {0, 1, 2, 3};
    floor.facetType = 3;
    floor.roomNumber = 1;
    mapData.faces = {floor};

    OpenYAMM::Game::IndoorSector dummySector = {};
    OpenYAMM::Game::IndoorSector sector = {};
    sector.floorCount = 1;
    sector.faceCount = 1;
    sector.nonBspFaceCount = 1;
    sector.minX = -512;
    sector.maxX = 512;
    sector.minY = -512;
    sector.maxY = 512;
    sector.minZ = 0;
    sector.maxZ = 512;
    sector.floorFaceIds = {0};
    sector.faceIds = {0};
    sector.nonBspFaceIds = {0};
    mapData.sectors = {dummySector, sector};

    std::optional<OpenYAMM::Game::MapDeltaData> mapDeltaData = OpenYAMM::Game::MapDeltaData{};
    std::optional<OpenYAMM::Game::EventRuntimeState> eventRuntimeState = OpenYAMM::Game::EventRuntimeState{};
    OpenYAMM::Game::IndoorMovementController controller(mapData, &mapDeltaData, &eventRuntimeState);
    OpenYAMM::Game::ItemTable itemTable = {};
    OpenYAMM::Game::IndoorPartyRuntime partyRuntime(std::move(controller), itemTable);
    const OpenYAMM::Game::IndoorBodyDimensions body = {};
    partyRuntime.initializeEyePosition(0.0f, 0.0f, body.height);

    const OpenYAMM::Game::IndoorMoveState grounded = partyRuntime.movementState();
    REQUIRE(grounded.grounded);
    REQUIRE_EQ(grounded.footZ, doctest::Approx(0.0f));

    partyRuntime.update(0.0f, 0.0f, true, false, 1.0f / 128.0f);
    const OpenYAMM::Game::IndoorMoveState jumped = partyRuntime.movementState();

    CHECK_FALSE(jumped.grounded);
    CHECK_EQ(jumped.verticalVelocity, doctest::Approx(470.0f));
    CHECK_EQ(jumped.footZ, doctest::Approx(470.0f / 128.0f));
}

TEST_CASE("indoor support sampling does not treat side-opening doors as carry platforms")
{
    OpenYAMM::Game::IndoorMapData mapData = {};
    mapData.vertices = {
        {0, 0, 0},
        {512, 0, 0},
        {512, 1024, 0},
        {0, 1024, 0},
        {512, 0, 0},
        {1024, 0, 0},
        {1024, 1024, 0},
        {512, 1024, 0},
    };

    OpenYAMM::Game::IndoorFace staticFloor = {};
    staticFloor.vertexIndices = {0, 1, 2, 3};
    staticFloor.facetType = 3;
    staticFloor.roomNumber = 1;

    OpenYAMM::Game::IndoorFace sideDoorFloor = {};
    sideDoorFloor.vertexIndices = {4, 5, 6, 7};
    sideDoorFloor.facetType = 3;
    sideDoorFloor.roomNumber = 1;

    mapData.faces = {staticFloor, sideDoorFloor};

    OpenYAMM::Game::IndoorSector dummySector = {};
    OpenYAMM::Game::IndoorSector sector = {};
    sector.floorCount = 1;
    sector.faceCount = 2;
    sector.nonBspFaceCount = 2;
    sector.minX = 0;
    sector.maxX = 1024;
    sector.minY = 0;
    sector.maxY = 1024;
    sector.minZ = 0;
    sector.maxZ = 256;
    sector.floorFaceIds = {0};
    sector.faceIds = {0, 1};
    sector.nonBspFaceIds = sector.faceIds;
    mapData.sectors = {dummySector, sector};

    OpenYAMM::Game::MapDeltaDoor sideDoor = {};
    sideDoor.doorId = 72;
    sideDoor.directionX = 65536;
    sideDoor.moveLength = 640;
    sideDoor.openSpeed = 150;
    sideDoor.closeSpeed = 150;
    sideDoor.state = static_cast<uint16_t>(OpenYAMM::Game::EvtMechanismState::Open);
    sideDoor.vertexIds = {4, 5, 6, 7};
    sideDoor.faceIds = {1};
    sideDoor.xOffsets = {512, 1024, 1024, 512};
    sideDoor.yOffsets = {0, 0, 1024, 1024};
    sideDoor.zOffsets = {0, 0, 0, 0};

    std::optional<OpenYAMM::Game::MapDeltaData> mapDeltaData = OpenYAMM::Game::MapDeltaData{};
    mapDeltaData->doors.push_back(sideDoor);
    std::optional<OpenYAMM::Game::EventRuntimeState> eventRuntimeState = OpenYAMM::Game::EventRuntimeState{};
    OpenYAMM::Game::IndoorMovementController controller(mapData, &mapDeltaData, &eventRuntimeState);
    const OpenYAMM::Game::IndoorBodyDimensions body = {};
    const OpenYAMM::Game::IndoorMoveState state =
        controller.initializeStateFromEyePosition(768.0f, 512.0f, 160.0f, body);

    CHECK_NE(state.supportFaceIndex, 1u);
}

TEST_CASE("indoor movement steps over floor lip equal to ground snap slack")
{
    OpenYAMM::Game::IndoorMapData mapData = {};
    mapData.vertices = {
        {-256, 0, 0},
        {256, 0, 0},
        {256, 160, 0},
        {-256, 160, 0},
        {-256, 160, 8},
        {256, 160, 8},
        {256, 192, 8},
        {-256, 192, 8},
        {-256, 192, 0},
        {256, 192, 0},
        {256, 384, 0},
        {-256, 384, 0},
    };

    OpenYAMM::Game::IndoorFace sourceFloor = {};
    sourceFloor.vertexIndices = {0, 1, 2, 3};
    sourceFloor.facetType = 3;
    sourceFloor.roomNumber = 1;

    OpenYAMM::Game::IndoorFace lipFloor = {};
    lipFloor.vertexIndices = {4, 5, 6, 7};
    lipFloor.facetType = 3;
    lipFloor.roomNumber = 1;

    OpenYAMM::Game::IndoorFace targetFloor = {};
    targetFloor.vertexIndices = {8, 9, 10, 11};
    targetFloor.facetType = 3;
    targetFloor.roomNumber = 1;

    mapData.faces = {sourceFloor, lipFloor, targetFloor};

    OpenYAMM::Game::IndoorSector dummySector = {};
    OpenYAMM::Game::IndoorSector sector = {};
    sector.floorCount = 3;
    sector.faceCount = 3;
    sector.nonBspFaceCount = 3;
    sector.minX = -256;
    sector.maxX = 256;
    sector.minY = 0;
    sector.maxY = 384;
    sector.minZ = 0;
    sector.maxZ = 256;
    sector.floorFaceIds = {0, 1, 2};
    sector.faceIds = {0, 1, 2};
    sector.nonBspFaceIds = sector.faceIds;
    mapData.sectors = {dummySector, sector};

    std::optional<OpenYAMM::Game::MapDeltaData> mapDeltaData = OpenYAMM::Game::MapDeltaData{};
    std::optional<OpenYAMM::Game::EventRuntimeState> eventRuntimeState = OpenYAMM::Game::EventRuntimeState{};
    OpenYAMM::Game::IndoorMovementController controller(mapData, &mapDeltaData, &eventRuntimeState);
    const OpenYAMM::Game::IndoorBodyDimensions body = {};
    const OpenYAMM::Game::IndoorMoveState initial =
        controller.initializeStateFromEyePosition(0.0f, 80.0f, body.height, body);

    REQUIRE(initial.grounded);
    REQUIRE_EQ(initial.supportFaceIndex, 0u);

    const OpenYAMM::Game::IndoorMoveState moved =
        controller.resolveMove(initial, body, 0.0f, 240.0f, false, 1.0f);

    CHECK(moved.y > 224.0f);
    CHECK(moved.grounded);
    CHECK_EQ(moved.supportFaceIndex, 2u);
    CHECK_EQ(moved.footZ, doctest::Approx(0.0f));
}

TEST_CASE("indoor actor ledge guard permits falling down steps up to one hundred units")
{
    using namespace OpenYAMM::Game;
    for (const int16_t drop : {16, 96, 100, 101, 160})
    {
        CAPTURE(drop);
        IndoorMapData mapData = {};
        const int16_t lowerZ = -drop;
        mapData.vertices = {
            {-256, 0, 0}, {256, 0, 0}, {256, 128, 0}, {-256, 128, 0},
            {-256, 128, lowerZ}, {256, 128, lowerZ}, {256, 512, lowerZ}, {-256, 512, lowerZ}
        };
        IndoorFace upperFloor = {};
        upperFloor.vertexIndices = {0, 1, 2, 3};
        upperFloor.facetType = 3;
        IndoorFace lowerFloor = {};
        lowerFloor.vertexIndices = {4, 5, 6, 7};
        lowerFloor.facetType = 3;
        mapData.faces = {upperFloor, lowerFloor};
        IndoorSector sector = {};
        sector.floorCount = 2;
        sector.faceCount = 2;
        sector.nonBspFaceCount = 2;
        sector.minX = -256;
        sector.maxX = 256;
        sector.minY = 0;
        sector.maxY = 512;
        sector.minZ = -256;
        sector.maxZ = 256;
        sector.floorFaceIds = {0, 1};
        sector.faceIds = {0, 1};
        sector.nonBspFaceIds = sector.faceIds;
        mapData.sectors = {sector};
        const IndoorMovementController controller(mapData, nullptr, nullptr);
        const IndoorBodyDimensions body = {};
        IndoorMoveState state = controller.initializeStateFromEyePosition(0.0f, 64.0f, body.height, body);
        REQUIRE(state.grounded);
        bool fell = false;
        for (int step = 0; step < 256; ++step)
        {
            state = controller.resolveMove(state, body, 0.0f, 160.0f, false, 1.0f / 128.0f,
                nullptr, std::nullopt, false, nullptr, false, false, 420.0f, 1.0f, false, true);
            fell = fell || (!state.grounded && state.verticalVelocity < 0.0f);
        }
        CHECK(state.grounded);
        if (drop <= IndoorActorMaxDropHeight)
        {
            CHECK(fell);
            CHECK_GT(state.y, 300.0f);
            CHECK_EQ(state.footZ, doctest::Approx(lowerZ));
            CHECK_EQ(state.supportFaceIndex, 1u);
        }
        else
        {
            CHECK_FALSE(fell);
            CHECK_LT(state.y, 128.0f);
            CHECK_EQ(state.footZ, doctest::Approx(0.0f));
            CHECK_EQ(state.supportFaceIndex, 0u);
        }
    }
}

TEST_CASE("indoor actor ledge guard blocks grounded non-flying drops")
{
    OpenYAMM::Game::IndoorMapData mapData = {};
    mapData.vertices = {
        {-256, 0, 0},
        {256, 0, 0},
        {256, 128, 0},
        {-256, 128, 0},
        {-256, 128, -160},
        {256, 128, -160},
        {256, 512, -160},
        {-256, 512, -160},
    };

    OpenYAMM::Game::IndoorFace upperFloor = {};
    upperFloor.vertexIndices = {0, 1, 2, 3};
    upperFloor.facetType = 3;

    OpenYAMM::Game::IndoorFace lowerFloor = {};
    lowerFloor.vertexIndices = {4, 5, 6, 7};
    lowerFloor.facetType = 3;

    mapData.faces = {upperFloor, lowerFloor};

    OpenYAMM::Game::IndoorSector sector = {};
    sector.floorCount = 2;
    sector.faceCount = 2;
    sector.nonBspFaceCount = 2;
    sector.minX = -256;
    sector.maxX = 256;
    sector.minY = 0;
    sector.maxY = 512;
    sector.minZ = -256;
    sector.maxZ = 256;
    sector.floorFaceIds = {0, 1};
    sector.faceIds = {0, 1};
    sector.nonBspFaceIds = sector.faceIds;
    mapData.sectors = {sector};

    std::optional<OpenYAMM::Game::MapDeltaData> mapDeltaData = OpenYAMM::Game::MapDeltaData{};
    std::optional<OpenYAMM::Game::EventRuntimeState> eventRuntimeState = OpenYAMM::Game::EventRuntimeState{};
    OpenYAMM::Game::IndoorMovementController controller(mapData, &mapDeltaData, &eventRuntimeState);
    const OpenYAMM::Game::IndoorBodyDimensions body = {};
    const OpenYAMM::Game::IndoorMoveState initial =
        controller.initializeStateFromEyePosition(0.0f, 64.0f, body.height, body);

    REQUIRE(initial.grounded);
    REQUIRE_EQ(initial.supportFaceIndex, 0u);

    const OpenYAMM::Game::IndoorMoveState unguarded =
        controller.resolveMove(initial, body, 0.0f, 400.0f, false, 0.5f);

    CHECK_GT(unguarded.y, 128.0f);

    const OpenYAMM::Game::IndoorMoveState guarded =
        controller.resolveMove(
            initial,
            body,
            0.0f,
            400.0f,
            false,
            0.5f,
            nullptr,
            std::nullopt,
            false,
            nullptr,
            false,
            false,
            420.0f,
            1.0f,
            false,
            true);

    CHECK_LT(guarded.y, 128.0f);
    CHECK(guarded.grounded);
    CHECK_EQ(guarded.supportFaceIndex, 0u);
    CHECK_EQ(guarded.footZ, doctest::Approx(0.0f));
}

TEST_CASE("indoor actor ledge guard blocks leading footprint drops")
{
    OpenYAMM::Game::IndoorMapData mapData = {};
    mapData.vertices = {
        {-256, 0, 0},
        {256, 0, 0},
        {256, 256, 0},
        {-256, 256, 0},
        {-256, 256, -160},
        {256, 256, -160},
        {256, 512, -160},
        {-256, 512, -160},
    };

    OpenYAMM::Game::IndoorFace upperFloor = {};
    upperFloor.vertexIndices = {0, 1, 2, 3};
    upperFloor.facetType = 3;

    OpenYAMM::Game::IndoorFace lowerFloor = {};
    lowerFloor.vertexIndices = {4, 5, 6, 7};
    lowerFloor.facetType = 3;

    mapData.faces = {upperFloor, lowerFloor};

    OpenYAMM::Game::IndoorSector sector = {};
    sector.floorCount = 2;
    sector.faceCount = 2;
    sector.nonBspFaceCount = 2;
    sector.minX = -256;
    sector.maxX = 256;
    sector.minY = 0;
    sector.maxY = 512;
    sector.minZ = -256;
    sector.maxZ = 256;
    sector.floorFaceIds = {0, 1};
    sector.faceIds = {0, 1};
    sector.nonBspFaceIds = sector.faceIds;
    mapData.sectors = {sector};

    std::optional<OpenYAMM::Game::MapDeltaData> mapDeltaData = OpenYAMM::Game::MapDeltaData{};
    std::optional<OpenYAMM::Game::EventRuntimeState> eventRuntimeState = OpenYAMM::Game::EventRuntimeState{};
    OpenYAMM::Game::IndoorMovementController controller(mapData, &mapDeltaData, &eventRuntimeState);
    const OpenYAMM::Game::IndoorBodyDimensions body = {};
    const OpenYAMM::Game::IndoorMoveState initial =
        controller.initializeStateFromEyePosition(0.0f, 180.0f, body.height, body);

    REQUIRE(initial.grounded);
    REQUIRE_EQ(initial.supportFaceIndex, 0u);

    const OpenYAMM::Game::IndoorMoveState unguarded =
        controller.resolveMove(initial, body, 0.0f, 100.0f, false, 0.5f);

    CHECK_GT(unguarded.y + body.radius, 256.0f);

    const OpenYAMM::Game::IndoorMoveState guarded =
        controller.resolveMove(
            initial,
            body,
            0.0f,
            100.0f,
            false,
            0.5f,
            nullptr,
            std::nullopt,
            false,
            nullptr,
            false,
            false,
            420.0f,
            1.0f,
            false,
            true);

    CHECK_LT(guarded.y + body.radius, unguarded.y + body.radius - 8.0f);
    CHECK(guarded.grounded);
    CHECK_EQ(guarded.supportFaceIndex, 0u);
    CHECK_EQ(guarded.footZ, doctest::Approx(0.0f));
}

TEST_CASE("indoor actor movement does not use steep floor-like wall as support")
{
    OpenYAMM::Game::IndoorMapData mapData = {};
    mapData.vertices = {
        {-128, -128, 0},
        {128, -128, 0},
        {128, 0, 0},
        {-128, 0, 0},
        {-128, 0, 0},
        {128, 0, 0},
        {128, 64, 128},
        {-128, 64, 128},
    };

    OpenYAMM::Game::IndoorFace flatFloor = {};
    flatFloor.vertexIndices = {0, 1, 2, 3};
    flatFloor.facetType = 3;
    flatFloor.roomNumber = 1;

    OpenYAMM::Game::IndoorFace steepWallLikeFloor = {};
    steepWallLikeFloor.vertexIndices = {4, 5, 6, 7};
    steepWallLikeFloor.facetType = 4;
    steepWallLikeFloor.roomNumber = 1;

    mapData.faces = {flatFloor, steepWallLikeFloor};

    OpenYAMM::Game::IndoorSector dummySector = {};
    OpenYAMM::Game::IndoorSector sector = {};
    sector.floorCount = 2;
    sector.faceCount = 2;
    sector.nonBspFaceCount = 2;
    sector.minX = -128;
    sector.maxX = 128;
    sector.minY = -128;
    sector.maxY = 64;
    sector.minZ = 0;
    sector.maxZ = 320;
    sector.floorFaceIds = {0, 1};
    sector.faceIds = {0, 1};
    sector.nonBspFaceIds = sector.faceIds;
    mapData.sectors = {dummySector, sector};

    std::optional<OpenYAMM::Game::MapDeltaData> mapDeltaData = OpenYAMM::Game::MapDeltaData{};
    std::optional<OpenYAMM::Game::EventRuntimeState> eventRuntimeState = OpenYAMM::Game::EventRuntimeState{};
    OpenYAMM::Game::IndoorMovementController controller(mapData, &mapDeltaData, &eventRuntimeState);
    const OpenYAMM::Game::IndoorBodyDimensions body = {};
    const OpenYAMM::Game::IndoorMoveState initial =
        controller.initializeStateFromEyePosition(0.0f, -64.0f, body.height, body);

    REQUIRE(initial.grounded);
    REQUIRE_EQ(initial.supportFaceIndex, 0u);

    const OpenYAMM::Game::IndoorMoveState moved =
        controller.resolveMove(
            initial,
            body,
            0.0f,
            256.0f,
            false,
            0.5f,
            nullptr,
            std::nullopt,
            true,
            nullptr,
            false,
            false,
            420.0f,
            1.0f,
            false,
            true,
            false,
            true,
            true);

    CHECK_NE(moved.supportFaceIndex, 1u);
    CHECK(moved.grounded);
    CHECK_EQ(moved.supportFaceIndex, 0u);
}

TEST_CASE("indoor movement does not collide with current sloped support floor")
{
    OpenYAMM::Game::IndoorMapData mapData = {};
    mapData.vertices = {
        {9064, 4250, 112},
        {9064, 3994, 112},
        {10088, 3994, 240},
        {10088, 4250, 240},
        {11496, 3994, 240},
        {11496, 4250, 240},
        {10088, 4250, 496},
        {10088, 3994, 496},
    };

    OpenYAMM::Game::IndoorFace ramp = {};
    ramp.vertexIndices = {0, 1, 2, 3};
    ramp.facetType = 4;
    ramp.roomNumber = 19;

    OpenYAMM::Game::IndoorFace flatFloor = {};
    flatFloor.vertexIndices = {3, 2, 4, 5};
    flatFloor.facetType = 3;
    flatFloor.roomNumber = 20;

    OpenYAMM::Game::IndoorFace portal = {};
    portal.vertexIndices = {3, 6, 7, 2};
    portal.facetType = 1;
    portal.roomNumber = 20;
    portal.roomBehindNumber = 19;
    portal.attributes = OpenYAMM::Game::faceAttributeBit(OpenYAMM::Game::FaceAttribute::IsPortal);
    portal.isPortal = true;

    mapData.faces = {ramp, flatFloor, portal};

    mapData.sectors.resize(21);
    OpenYAMM::Game::IndoorSector &rampSector = mapData.sectors[19];
    rampSector.floorCount = 1;
    rampSector.portalCount = 1;
    rampSector.faceCount = 2;
    rampSector.nonBspFaceCount = 2;
    rampSector.minX = 9064;
    rampSector.maxX = 10088;
    rampSector.minY = 3994;
    rampSector.maxY = 4250;
    rampSector.minZ = 112;
    rampSector.maxZ = 496;
    rampSector.floorFaceIds = {0};
    rampSector.portalFaceIds = {2};
    rampSector.faceIds = {0, 2};
    rampSector.nonBspFaceIds = rampSector.faceIds;

    OpenYAMM::Game::IndoorSector &flatSector = mapData.sectors[20];
    flatSector.floorCount = 1;
    flatSector.portalCount = 1;
    flatSector.faceCount = 2;
    flatSector.nonBspFaceCount = 2;
    flatSector.minX = 10088;
    flatSector.maxX = 11496;
    flatSector.minY = 3994;
    flatSector.maxY = 4250;
    flatSector.minZ = 240;
    flatSector.maxZ = 496;
    flatSector.floorFaceIds = {1};
    flatSector.portalFaceIds = {2};
    flatSector.faceIds = {1, 2};
    flatSector.nonBspFaceIds = flatSector.faceIds;

    std::optional<OpenYAMM::Game::MapDeltaData> mapDeltaData = OpenYAMM::Game::MapDeltaData{};
    std::optional<OpenYAMM::Game::EventRuntimeState> eventRuntimeState = OpenYAMM::Game::EventRuntimeState{};
    OpenYAMM::Game::IndoorMovementController controller(mapData, &mapDeltaData, &eventRuntimeState);
    const OpenYAMM::Game::IndoorBodyDimensions body = {};
    const float startX = 10078.9f;
    const float startY = 4126.26f;
    const float startFootZ = 238.862f;
    const OpenYAMM::Game::IndoorMoveState initial =
        controller.initializeStateFromEyePosition(startX, startY, startFootZ + body.height, body);

    REQUIRE(initial.grounded);
    REQUIRE_EQ(initial.supportFaceIndex, 0u);
    CHECK_EQ(initial.footZ, doctest::Approx(startFootZ).epsilon(0.001));

    OpenYAMM::Game::IndoorMoveDebugInfo debugInfo = {};
    const OpenYAMM::Game::IndoorMoveState moved =
        controller.resolveMove(
            initial,
            body,
            -767.635f,
            -23.677f,
            false,
            1.0f / 64.0f,
            nullptr,
            std::nullopt,
            true,
            &debugInfo);

    CHECK(moved.x < initial.x - 1.0f);
    CHECK(moved.grounded);
    CHECK_EQ(moved.supportFaceIndex, 0u);
    CHECK(debugInfo.hitFaceIndex != 0u);
}

TEST_CASE("indoor airborne movement does not endpoint-collide with steep floor-like wall facets")
{
    OpenYAMM::Game::IndoorMapData mapData = {};
    mapData.vertices = {
        {-128, -72, -45},
        {128, -72, -45},
        {128, 0, 0},
        {-128, 0, 0},
        {-128, 0, 0},
        {128, 0, 0},
        {128, 48, 96},
        {-128, 48, 96},
    };

    OpenYAMM::Game::IndoorFace lowerSlope = {};
    lowerSlope.vertexIndices = {0, 1, 2, 3};
    lowerSlope.facetType = 4;
    lowerSlope.roomNumber = 1;

    OpenYAMM::Game::IndoorFace steepBoatSlope = {};
    steepBoatSlope.vertexIndices = {4, 5, 6, 7};
    steepBoatSlope.facetType = 4;
    steepBoatSlope.roomNumber = 1;

    mapData.faces = {lowerSlope, steepBoatSlope};

    OpenYAMM::Game::IndoorSector dummySector = {};
    OpenYAMM::Game::IndoorSector sector = {};
    sector.floorCount = 1;
    sector.wallCount = 1;
    sector.faceCount = 2;
    sector.nonBspFaceCount = 2;
    sector.minX = -128;
    sector.maxX = 128;
    sector.minY = -72;
    sector.maxY = 48;
    sector.minZ = -64;
    sector.maxZ = 256;
    sector.floorFaceIds = {0};
    sector.wallFaceIds = {1};
    sector.faceIds = {0, 1};
    sector.nonBspFaceIds = sector.faceIds;
    mapData.sectors = {dummySector, sector};

    std::optional<OpenYAMM::Game::MapDeltaData> mapDeltaData = OpenYAMM::Game::MapDeltaData{};
    std::optional<OpenYAMM::Game::EventRuntimeState> eventRuntimeState = OpenYAMM::Game::EventRuntimeState{};
    OpenYAMM::Game::IndoorMovementController controller(mapData, &mapDeltaData, &eventRuntimeState);
    const OpenYAMM::Game::IndoorBodyDimensions body = {};

    OpenYAMM::Game::IndoorMoveState initial = {};
    initial.x = 0.0f;
    initial.y = -11.65f;
    initial.footZ = 22.4f;
    initial.eyeHeight = body.height;
    initial.verticalVelocity = -9000.0f;
    initial.sectorId = 1;
    initial.eyeSectorId = 1;
    initial.supportFaceIndex = static_cast<size_t>(-1);
    initial.grounded = false;

    OpenYAMM::Game::IndoorMoveDebugInfo debugInfo = {};
    const OpenYAMM::Game::IndoorMoveState moved =
        controller.resolveMove(
            initial,
            body,
            0.0f,
            768.0f,
            false,
            1.0f / 128.0f,
            nullptr,
            std::nullopt,
            false,
            &debugInfo);

    CHECK(moved.y > initial.y + 1.0f);
    CHECK(moved.footZ < initial.footZ);
    CHECK_NE(debugInfo.hitFaceIndex, 1u);
}

TEST_CASE("indoor falling unsupported actor cannot snap upward onto higher floor")
{
    OpenYAMM::Game::IndoorMapData mapData = {};
    mapData.vertices = {
        {-256, -256, 112},
        {256, -256, 112},
        {256, 256, 112},
        {-256, 256, 112},
    };

    OpenYAMM::Game::IndoorFace higherFloor = {};
    higherFloor.vertexIndices = {0, 1, 2, 3};
    higherFloor.facetType = 3;
    higherFloor.roomNumber = 1;
    mapData.faces = {higherFloor};

    OpenYAMM::Game::IndoorSector dummySector = {};
    OpenYAMM::Game::IndoorSector sector = {};
    sector.floorCount = 1;
    sector.faceCount = 1;
    sector.nonBspFaceCount = 1;
    sector.minX = -256;
    sector.maxX = 256;
    sector.minY = -256;
    sector.maxY = 256;
    sector.minZ = 0;
    sector.maxZ = 320;
    sector.floorFaceIds = {0};
    sector.faceIds = {0};
    sector.nonBspFaceIds = {0};
    mapData.sectors = {dummySector, sector};

    std::optional<OpenYAMM::Game::MapDeltaData> mapDeltaData = OpenYAMM::Game::MapDeltaData{};
    std::optional<OpenYAMM::Game::EventRuntimeState> eventRuntimeState = OpenYAMM::Game::EventRuntimeState{};
    OpenYAMM::Game::IndoorMovementController controller(mapData, &mapDeltaData, &eventRuntimeState);
    const OpenYAMM::Game::IndoorBodyDimensions body = {};

    OpenYAMM::Game::IndoorMoveState initial = {};
    initial.x = 0.0f;
    initial.y = 0.0f;
    initial.footZ = 88.0f;
    initial.eyeHeight = body.height;
    initial.verticalVelocity = -120.0f;
    initial.sectorId = 1;
    initial.eyeSectorId = 1;
    initial.supportFaceIndex = static_cast<size_t>(-1);
    initial.grounded = false;

    OpenYAMM::Game::IndoorMoveDebugInfo debugInfo = {};
    const OpenYAMM::Game::IndoorMoveState moved =
        controller.resolveMove(
            initial,
            body,
            0.0f,
            0.0f,
            false,
            1.0f / 128.0f,
            nullptr,
            std::nullopt,
            false,
            &debugInfo);

    CHECK_FALSE(moved.grounded);
    CHECK_LE(moved.footZ, initial.footZ);
    CHECK_EQ(debugInfo.invalidPositionReason, OpenYAMM::Game::IndoorMoveInvalidPositionReason::UnsupportedStepUp);
}

TEST_CASE("indoor flying actor horizontal pass does not inherit uphill sloped face vertical response")
{
    OpenYAMM::Game::IndoorMapData mapData = {};
    mapData.vertices = {
        {-128, -72, -45},
        {128, -72, -45},
        {128, 0, 0},
        {-128, 0, 0},
        {-128, 0, 0},
        {128, 0, 0},
        {128, 48, 96},
        {-128, 48, 96},
    };

    OpenYAMM::Game::IndoorFace lowerSlope = {};
    lowerSlope.vertexIndices = {0, 1, 2, 3};
    lowerSlope.facetType = 4;
    lowerSlope.roomNumber = 1;

    OpenYAMM::Game::IndoorFace steepBoatSlope = {};
    steepBoatSlope.vertexIndices = {4, 5, 6, 7};
    steepBoatSlope.facetType = 4;
    steepBoatSlope.roomNumber = 1;

    mapData.faces = {lowerSlope, steepBoatSlope};

    OpenYAMM::Game::IndoorSector dummySector = {};
    OpenYAMM::Game::IndoorSector sector = {};
    sector.floorCount = 1;
    sector.wallCount = 1;
    sector.faceCount = 2;
    sector.nonBspFaceCount = 2;
    sector.minX = -128;
    sector.maxX = 128;
    sector.minY = -72;
    sector.maxY = 48;
    sector.minZ = -64;
    sector.maxZ = 256;
    sector.floorFaceIds = {0};
    sector.wallFaceIds = {1};
    sector.faceIds = {0, 1};
    sector.nonBspFaceIds = sector.faceIds;
    mapData.sectors = {dummySector, sector};

    std::optional<OpenYAMM::Game::MapDeltaData> mapDeltaData = OpenYAMM::Game::MapDeltaData{};
    std::optional<OpenYAMM::Game::EventRuntimeState> eventRuntimeState = OpenYAMM::Game::EventRuntimeState{};
    OpenYAMM::Game::IndoorMovementController controller(mapData, &mapDeltaData, &eventRuntimeState);
    const OpenYAMM::Game::IndoorBodyDimensions body = {};

    OpenYAMM::Game::IndoorMoveState initial = {};
    initial.x = 0.0f;
    initial.y = -11.65f;
    initial.footZ = 22.4f;
    initial.eyeHeight = body.height;
    initial.verticalVelocity = 120.0f;
    initial.sectorId = 1;
    initial.eyeSectorId = 1;
    initial.supportFaceIndex = static_cast<size_t>(-1);
    initial.grounded = false;

    OpenYAMM::Game::IndoorMoveDebugInfo horizontalDebugInfo = {};
    const OpenYAMM::Game::IndoorMoveState moved =
        controller.resolveMove(
            initial,
            body,
            0.0f,
            768.0f,
            false,
            1.0f / 128.0f,
            nullptr,
            std::nullopt,
            false,
            &horizontalDebugInfo,
            true,
            false,
            420.0f,
            1.0f,
            true);

    CHECK(moved.y > initial.y + 1.0f);
    CHECK_LE(moved.footZ, initial.footZ);
    CHECK_LE(horizontalDebugInfo.responseStep.z, 0.0f);
}

TEST_CASE("indoor movement keeps sector while walking onto steep floor-like wall facet")
{
    OpenYAMM::Game::IndoorMapData mapData = {};
    mapData.vertices = {
        {-128, 0, 0},
        {128, 0, 0},
        {128, 128, 0},
        {-128, 128, 0},
        {-128, -16, 0},
        {128, -16, 0},
        {128, 0, 0},
        {-128, 0, 0},
        {-128, -64, -96},
        {128, -64, -96},
        {128, -16, 0},
        {-128, -16, 0},
    };

    OpenYAMM::Game::IndoorFace flatFloor = {};
    flatFloor.vertexIndices = {0, 1, 2, 3};
    flatFloor.facetType = 3;
    flatFloor.roomNumber = 1;

    OpenYAMM::Game::IndoorFace narrowTread = {};
    narrowTread.vertexIndices = {4, 5, 6, 7};
    narrowTread.facetType = 3;
    narrowTread.roomNumber = 1;

    OpenYAMM::Game::IndoorFace steepRamp = {};
    steepRamp.vertexIndices = {8, 9, 10, 11};
    steepRamp.facetType = 4;
    steepRamp.roomNumber = 1;

    mapData.faces = {flatFloor, narrowTread, steepRamp};

    OpenYAMM::Game::IndoorSector dummySector = {};
    OpenYAMM::Game::IndoorSector sector = {};
    sector.floorCount = 3;
    sector.faceCount = 3;
    sector.nonBspFaceCount = 3;
    sector.minX = -128;
    sector.maxX = 128;
    sector.minY = -64;
    sector.maxY = 128;
    sector.minZ = -128;
    sector.maxZ = 256;
    sector.floorFaceIds = {0, 1, 2};
    sector.faceIds = {0, 1, 2};
    sector.nonBspFaceIds = sector.faceIds;
    mapData.sectors = {dummySector, sector};

    std::optional<OpenYAMM::Game::MapDeltaData> mapDeltaData = OpenYAMM::Game::MapDeltaData{};
    std::optional<OpenYAMM::Game::EventRuntimeState> eventRuntimeState = OpenYAMM::Game::EventRuntimeState{};
    OpenYAMM::Game::IndoorMovementController controller(mapData, &mapDeltaData, &eventRuntimeState);
    const OpenYAMM::Game::IndoorBodyDimensions body = {};
    const OpenYAMM::Game::IndoorMoveState initial =
        controller.initializeStateFromEyePosition(0.0f, 8.0f, body.height, body);

    REQUIRE(initial.grounded);
    REQUIRE_EQ(initial.supportFaceIndex, 0u);

    OpenYAMM::Game::IndoorMoveDebugInfo debugInfo = {};
    const OpenYAMM::Game::IndoorMoveState moved =
        controller.resolveMove(
            initial,
            body,
            0.0f,
            -128.0f,
            false,
            0.25f,
            nullptr,
            std::nullopt,
            false,
            &debugInfo);

    CHECK(moved.y < -20.0f);
    CHECK(moved.footZ <= initial.footZ);
    CHECK_EQ(moved.sectorId, 1);
    CHECK_EQ(moved.eyeSectorId, 1);
    CHECK_NE(debugInfo.primaryBlockKind, OpenYAMM::Game::IndoorMoveBlockKind::InvalidPosition);
}

TEST_CASE("indoor movement steps from steep floor-like wall facet onto footprint floor")
{
    OpenYAMM::Game::IndoorMapData mapData = {};
    mapData.vertices = {
        {-128, 0, 0},
        {128, 0, 0},
        {128, 128, 0},
        {-128, 128, 0},
        {-128, -64, -96},
        {128, -64, -96},
        {128, -16, 0},
        {-128, -16, 0},
    };

    OpenYAMM::Game::IndoorFace flatFloor = {};
    flatFloor.vertexIndices = {0, 1, 2, 3};
    flatFloor.facetType = 3;
    flatFloor.roomNumber = 1;

    OpenYAMM::Game::IndoorFace steepRamp = {};
    steepRamp.vertexIndices = {4, 5, 6, 7};
    steepRamp.facetType = 4;
    steepRamp.roomNumber = 1;

    mapData.faces = {flatFloor, steepRamp};

    OpenYAMM::Game::IndoorSector dummySector = {};
    OpenYAMM::Game::IndoorSector sector = {};
    sector.floorCount = 2;
    sector.faceCount = 2;
    sector.nonBspFaceCount = 2;
    sector.minX = -128;
    sector.maxX = 128;
    sector.minY = -64;
    sector.maxY = 128;
    sector.minZ = -128;
    sector.maxZ = 256;
    sector.floorFaceIds = {0, 1};
    sector.faceIds = {0, 1};
    sector.nonBspFaceIds = sector.faceIds;
    mapData.sectors = {dummySector, sector};

    std::optional<OpenYAMM::Game::MapDeltaData> mapDeltaData = OpenYAMM::Game::MapDeltaData{};
    std::optional<OpenYAMM::Game::EventRuntimeState> eventRuntimeState = OpenYAMM::Game::EventRuntimeState{};
    OpenYAMM::Game::IndoorMovementController controller(mapData, &mapDeltaData, &eventRuntimeState);
    const OpenYAMM::Game::IndoorBodyDimensions body = {};

    OpenYAMM::Game::IndoorMoveState initial = {};
    initial.x = 0.0f;
    initial.y = -26.0f;
    initial.footZ = -20.0f;
    initial.eyeHeight = body.height;
    initial.sectorId = 1;
    initial.eyeSectorId = 1;
    initial.supportFaceIndex = 1;
    initial.grounded = true;

    OpenYAMM::Game::IndoorMoveDebugInfo debugInfo = {};
    const OpenYAMM::Game::IndoorMoveState moved =
        controller.resolveMove(
            initial,
            body,
            0.0f,
            768.0f,
            false,
            1.0f / 128.0f,
            nullptr,
            std::nullopt,
            false,
            &debugInfo);

    CHECK(moved.y > initial.y + 1.0f);
    CHECK_EQ(moved.supportFaceIndex, 0u);
    CHECK_EQ(moved.footZ, doctest::Approx(0.0f));
    CHECK_NE(debugInfo.primaryBlockKind, OpenYAMM::Game::IndoorMoveBlockKind::InvalidPosition);
}

TEST_CASE("indoor movement leaves flat edge using leading footprint floor")
{
    OpenYAMM::Game::IndoorMapData mapData = {};
    mapData.vertices = {
        {-128, 0, 0},
        {128, 0, 0},
        {128, 128, 0},
        {-128, 128, 0},
        {-128, -16, -32},
        {128, -16, -32},
        {128, 0, 0},
        {-128, 0, 0},
    };

    OpenYAMM::Game::IndoorFace flatFloor = {};
    flatFloor.vertexIndices = {0, 1, 2, 3};
    flatFloor.facetType = 3;
    flatFloor.roomNumber = 1;

    OpenYAMM::Game::IndoorFace steepRamp = {};
    steepRamp.vertexIndices = {4, 5, 6, 7};
    steepRamp.facetType = 4;
    steepRamp.roomNumber = 1;

    mapData.faces = {flatFloor, steepRamp};

    OpenYAMM::Game::IndoorSector dummySector = {};
    OpenYAMM::Game::IndoorSector sector = {};
    sector.floorCount = 2;
    sector.faceCount = 2;
    sector.nonBspFaceCount = 2;
    sector.minX = -128;
    sector.maxX = 128;
    sector.minY = -16;
    sector.maxY = 128;
    sector.minZ = -64;
    sector.maxZ = 256;
    sector.floorFaceIds = {0, 1};
    sector.faceIds = {0, 1};
    sector.nonBspFaceIds = sector.faceIds;
    mapData.sectors = {dummySector, sector};

    std::optional<OpenYAMM::Game::MapDeltaData> mapDeltaData = OpenYAMM::Game::MapDeltaData{};
    std::optional<OpenYAMM::Game::EventRuntimeState> eventRuntimeState = OpenYAMM::Game::EventRuntimeState{};
    OpenYAMM::Game::IndoorMovementController controller(mapData, &mapDeltaData, &eventRuntimeState);
    const OpenYAMM::Game::IndoorBodyDimensions body{8.0f, 160.0f};
    const OpenYAMM::Game::IndoorMoveState initial =
        controller.initializeStateFromEyePosition(0.0f, 6.0f, body.height, body);

    REQUIRE(initial.grounded);
    REQUIRE_EQ(initial.supportFaceIndex, 0u);

    OpenYAMM::Game::IndoorMoveDebugInfo debugInfo = {};
    const OpenYAMM::Game::IndoorMoveState moved =
        controller.resolveMove(
            initial,
            body,
            0.0f,
            -128.0f,
            false,
            1.0f / 64.0f,
            nullptr,
            std::nullopt,
            false,
            &debugInfo);

    CHECK(moved.y < initial.y - 1.0f);
    CHECK_NE(debugInfo.primaryBlockKind, OpenYAMM::Game::IndoorMoveBlockKind::InvalidPosition);
}

TEST_CASE("indoor movement crosses d03 moat edge toward boat slope")
{
    OpenYAMM::Game::IndoorMapData mapData = {};
    mapData.vertices = {
        {-9696, 2376, -1848},
        {-9312, 2376, -1848},
        {-9312, 2976, -1848},
        {-9696, 2976, -1848},
        {-9756, 2364, -1848},
        {-9168, 2364, -1848},
        {-9168, 2376, -1848},
        {-9756, 2376, -1848},
        {-9756, 2316, -1944},
        {-9180, 2316, -1944},
        {-9180, 2364, -1848},
        {-9756, 2364, -1848},
    };

    OpenYAMM::Game::IndoorFace moatFloor = {};
    moatFloor.vertexIndices = {0, 1, 2, 3};
    moatFloor.facetType = 3;
    moatFloor.roomNumber = 1;

    OpenYAMM::Game::IndoorFace edgeFloor = {};
    edgeFloor.vertexIndices = {4, 5, 6, 7};
    edgeFloor.facetType = 3;
    edgeFloor.roomNumber = 1;

    OpenYAMM::Game::IndoorFace boatSlope = {};
    boatSlope.vertexIndices = {8, 9, 10, 11};
    boatSlope.facetType = 4;
    boatSlope.roomNumber = 1;

    mapData.faces = {moatFloor, edgeFloor, boatSlope};

    OpenYAMM::Game::IndoorSector dummySector = {};
    OpenYAMM::Game::IndoorSector sector = {};
    sector.floorCount = 3;
    sector.faceCount = 3;
    sector.nonBspFaceCount = 3;
    sector.minX = -9800;
    sector.maxX = -9100;
    sector.minY = 2300;
    sector.maxY = 3000;
    sector.minZ = -2000;
    sector.maxZ = -1600;
    sector.floorFaceIds = {0, 1, 2};
    sector.faceIds = {0, 1, 2};
    sector.nonBspFaceIds = sector.faceIds;
    mapData.sectors = {dummySector, sector};

    std::optional<OpenYAMM::Game::MapDeltaData> mapDeltaData = OpenYAMM::Game::MapDeltaData{};
    std::optional<OpenYAMM::Game::EventRuntimeState> eventRuntimeState = OpenYAMM::Game::EventRuntimeState{};
    OpenYAMM::Game::IndoorMovementController controller(mapData, &mapDeltaData, &eventRuntimeState);
    const OpenYAMM::Game::IndoorBodyDimensions body = {};

    OpenYAMM::Game::IndoorMoveState initial = {};
    initial.x = -9556.89f;
    initial.y = 2379.93f;
    initial.footZ = -1848.0f;
    initial.eyeHeight = body.height;
    initial.sectorId = 1;
    initial.eyeSectorId = 1;
    initial.supportFaceIndex = 0;
    initial.grounded = true;

    OpenYAMM::Game::IndoorMoveDebugInfo debugInfo = {};
    const OpenYAMM::Game::IndoorMoveState moved =
        controller.resolveMove(
            initial,
            body,
            -3.22991f,
            -767.993f,
            false,
            1.0f / 64.0f,
            nullptr,
            std::nullopt,
            false,
            &debugInfo);

    CHECK(moved.y < initial.y - 1.0f);
    CHECK_NE(debugInfo.primaryBlockKind, OpenYAMM::Game::IndoorMoveBlockKind::InvalidPosition);
}

TEST_CASE("indoor movement rejects positions whose eye point leaves all sectors")
{
    OpenYAMM::Game::IndoorMapData mapData = {};
    mapData.vertices = {
        {-256, -128, 0},
        {256, -128, 0},
        {256, 128, 0},
        {-256, 128, 0},
    };

    OpenYAMM::Game::IndoorFace floor = {};
    floor.vertexIndices = {0, 1, 2, 3};
    floor.facetType = 3;
    floor.roomNumber = 1;
    mapData.faces = {floor};

    OpenYAMM::Game::IndoorSector dummySector = {};
    OpenYAMM::Game::IndoorSector sector = {};
    sector.floorCount = 1;
    sector.faceCount = 1;
    sector.nonBspFaceCount = 1;
    sector.minX = -64;
    sector.maxX = 64;
    sector.minY = -128;
    sector.maxY = 128;
    sector.minZ = 0;
    sector.maxZ = 256;
    sector.floorFaceIds = {0};
    sector.faceIds = {0};
    sector.nonBspFaceIds = sector.faceIds;
    mapData.sectors = {dummySector, sector};

    std::optional<OpenYAMM::Game::MapDeltaData> mapDeltaData = OpenYAMM::Game::MapDeltaData{};
    std::optional<OpenYAMM::Game::EventRuntimeState> eventRuntimeState = OpenYAMM::Game::EventRuntimeState{};
    OpenYAMM::Game::IndoorMovementController controller(mapData, &mapDeltaData, &eventRuntimeState);
    const OpenYAMM::Game::IndoorBodyDimensions body = {};
    const OpenYAMM::Game::IndoorMoveState initial =
        controller.initializeStateFromEyePosition(0.0f, 0.0f, body.height, body);

    REQUIRE(initial.grounded);
    REQUIRE_EQ(initial.eyeSectorId, 1);

    const OpenYAMM::Game::IndoorMoveState moved =
        controller.resolveMove(
            initial,
            body,
            128.0f,
            0.0f,
            false,
            1.0f);

    CHECK_EQ(moved.x, doctest::Approx(initial.x));
    CHECK_EQ(moved.y, doctest::Approx(initial.y));
    CHECK(moved.grounded);
    CHECK_EQ(moved.supportFaceIndex, 0u);
}

TEST_CASE("indoor flying actor movement keeps horizontal progress when vertical movement is blocked")
{
    OpenYAMM::Game::IndoorMapData mapData = {};
    mapData.vertices = {
        {-128, -128, 0},
        {256, -128, 0},
        {256, 128, 0},
        {-128, 128, 0},
    };

    OpenYAMM::Game::IndoorFace floor = {};
    floor.vertexIndices = {0, 1, 2, 3};
    floor.facetType = 3;
    floor.roomNumber = 1;
    mapData.faces = {floor};

    OpenYAMM::Game::IndoorSector dummySector = {};
    OpenYAMM::Game::IndoorSector sector = {};
    sector.floorCount = 1;
    sector.faceCount = 1;
    sector.nonBspFaceCount = 1;
    sector.minX = -128;
    sector.maxX = 256;
    sector.minY = -128;
    sector.maxY = 128;
    sector.minZ = 0;
    sector.maxZ = 180;
    sector.floorFaceIds = {0};
    sector.faceIds = {0};
    sector.nonBspFaceIds = sector.faceIds;
    mapData.sectors = {dummySector, sector};

    std::optional<OpenYAMM::Game::MapDeltaData> mapDeltaData = OpenYAMM::Game::MapDeltaData{};
    std::optional<OpenYAMM::Game::EventRuntimeState> eventRuntimeState = OpenYAMM::Game::EventRuntimeState{};
    OpenYAMM::Game::IndoorMovementController controller(mapData, &mapDeltaData, &eventRuntimeState);
    const OpenYAMM::Game::IndoorBodyDimensions body = {};
    OpenYAMM::Game::IndoorMoveState initial =
        controller.initializeStateFromEyePosition(0.0f, 0.0f, body.height, body);
    initial.verticalVelocity = 128.0f;

    REQUIRE_EQ(initial.eyeSectorId, 1);

    const OpenYAMM::Game::IndoorMoveState combinedMove =
        controller.resolveMove(
            initial,
            body,
            64.0f,
            0.0f,
            false,
            1.0f,
            nullptr,
            std::nullopt,
            false,
            nullptr,
            true);

    const OpenYAMM::Game::IndoorMoveState splitMove =
        controller.resolveFlyingActorMove(
            initial,
            body,
            64.0f,
            0.0f,
            1.0f);

    CHECK_EQ(combinedMove.x, doctest::Approx(initial.x));
    CHECK(splitMove.x > initial.x + 60.0f);
    CHECK_EQ(splitMove.footZ, doctest::Approx(initial.footZ));
}

TEST_CASE("indoor flying actor movement lifts large body out of floor penetration")
{
    OpenYAMM::Game::IndoorMapData mapData = {};
    mapData.vertices = {
        {-512, -512, 0},
        {512, -512, 0},
        {512, 512, 0},
        {-512, 512, 0},
    };

    OpenYAMM::Game::IndoorFace floor = {};
    floor.vertexIndices = {0, 1, 2, 3};
    floor.facetType = 3;
    floor.roomNumber = 1;
    mapData.faces = {floor};

    OpenYAMM::Game::IndoorSector dummySector = {};
    OpenYAMM::Game::IndoorSector sector = {};
    sector.floorCount = 1;
    sector.faceCount = 1;
    sector.nonBspFaceCount = 1;
    sector.minX = -512;
    sector.maxX = 512;
    sector.minY = -512;
    sector.maxY = 512;
    sector.minZ = -512;
    sector.maxZ = 768;
    sector.floorFaceIds = {0};
    sector.faceIds = {0};
    sector.nonBspFaceIds = sector.faceIds;
    mapData.sectors = {dummySector, sector};

    std::optional<OpenYAMM::Game::MapDeltaData> mapDeltaData = OpenYAMM::Game::MapDeltaData{};
    std::optional<OpenYAMM::Game::EventRuntimeState> eventRuntimeState = OpenYAMM::Game::EventRuntimeState{};
    OpenYAMM::Game::IndoorMovementController controller(mapData, &mapDeltaData, &eventRuntimeState);
    const OpenYAMM::Game::IndoorBodyDimensions body{300.0f, 500.0f};
    OpenYAMM::Game::IndoorMoveState state = {};
    state.x = 0.0f;
    state.y = 0.0f;
    state.footZ = -260.0f;
    state.eyeHeight = body.height;
    state.verticalVelocity = -128.0f;
    state.sectorId = 1;
    state.eyeSectorId = 1;
    state.supportFaceIndex = static_cast<size_t>(-1);
    state.grounded = false;

    const OpenYAMM::Game::IndoorMoveState resolved =
        controller.resolveFlyingActorMove(
            state,
            body,
            0.0f,
            0.0f,
            0.25f);

    CHECK_EQ(resolved.footZ, doctest::Approx(0.0f));
    CHECK(resolved.verticalVelocity >= 0.0f);
    CHECK_FALSE(resolved.grounded);
    CHECK_EQ(resolved.supportFaceIndex, static_cast<size_t>(-1));
}

TEST_CASE("indoor flying actor movement does not snap to overhead floor outside body")
{
    OpenYAMM::Game::IndoorMapData mapData = {};
    mapData.vertices = {
        {-256, -256, 50},
        {256, -256, 50},
        {256, 256, 50},
        {-256, 256, 50},
        {-256, -256, 200},
        {-256, 256, 200},
        {256, 256, 200},
        {256, -256, 200},
    };

    OpenYAMM::Game::IndoorFace floor = {};
    floor.vertexIndices = {0, 1, 2, 3};
    floor.facetType = 3;
    floor.roomNumber = 1;

    OpenYAMM::Game::IndoorFace ceiling = {};
    ceiling.vertexIndices = {4, 5, 6, 7};
    ceiling.facetType = 5;
    ceiling.roomNumber = 1;

    mapData.faces = {floor, ceiling};

    OpenYAMM::Game::IndoorSector dummySector = {};
    OpenYAMM::Game::IndoorSector sector = {};
    sector.floorCount = 1;
    sector.ceilingCount = 1;
    sector.faceCount = 2;
    sector.nonBspFaceCount = 2;
    sector.minX = -256;
    sector.maxX = 256;
    sector.minY = -256;
    sector.maxY = 256;
    sector.minZ = -64;
    sector.maxZ = 256;
    sector.floorFaceIds = {0};
    sector.ceilingFaceIds = {1};
    sector.faceIds = {0, 1};
    sector.nonBspFaceIds = {0, 1};
    mapData.sectors = {dummySector, sector};

    std::optional<OpenYAMM::Game::MapDeltaData> mapDeltaData = OpenYAMM::Game::MapDeltaData{};
    std::optional<OpenYAMM::Game::EventRuntimeState> eventRuntimeState = OpenYAMM::Game::EventRuntimeState{};
    OpenYAMM::Game::IndoorMovementController controller(mapData, &mapDeltaData, &eventRuntimeState);
    const OpenYAMM::Game::IndoorBodyDimensions body{4.0f, 20.0f};
    OpenYAMM::Game::IndoorMoveState state = {};
    state.x = 0.0f;
    state.y = 0.0f;
    state.footZ = 0.0f;
    state.eyeHeight = body.height;
    state.verticalVelocity = 16.0f;
    state.sectorId = 1;
    state.eyeSectorId = 1;
    state.supportFaceIndex = static_cast<size_t>(-1);
    state.grounded = false;

    const OpenYAMM::Game::IndoorMoveState resolved =
        controller.resolveFlyingActorMove(
            state,
            body,
            0.0f,
            0.0f,
            0.25f);

    CHECK_EQ(resolved.footZ, doctest::Approx(4.0f));
    CHECK_FALSE(resolved.grounded);
}

TEST_CASE("indoor flying actor movement respects solid indoor bounds")
{
    OpenYAMM::Game::IndoorMapData mapData = {};
    mapData.vertices = {
        {-128, -128, 0},
        {128, -128, 0},
        {128, 128, 0},
        {-128, 128, 0},
        {-128, -128, 128},
        {-128, 128, 128},
        {128, 128, 128},
        {128, -128, 128},
        {128, -128, 0},
        {128, -128, 128},
        {128, 128, 128},
        {128, 128, 0},
    };

    OpenYAMM::Game::IndoorFace floor = {};
    floor.vertexIndices = {0, 1, 2, 3};
    floor.facetType = 3;
    floor.roomNumber = 1;

    OpenYAMM::Game::IndoorFace ceiling = {};
    ceiling.vertexIndices = {4, 5, 6, 7};
    ceiling.facetType = 5;
    ceiling.roomNumber = 1;

    OpenYAMM::Game::IndoorFace eastWall = {};
    eastWall.vertexIndices = {8, 9, 10, 11};
    eastWall.facetType = 1;
    eastWall.roomNumber = 1;

    mapData.faces = {floor, ceiling, eastWall};

    OpenYAMM::Game::IndoorSector dummySector = {};
    OpenYAMM::Game::IndoorSector sector = {};
    sector.floorCount = 1;
    sector.ceilingCount = 1;
    sector.wallCount = 1;
    sector.faceCount = 3;
    sector.nonBspFaceCount = 3;
    sector.minX = -128;
    sector.maxX = 128;
    sector.minY = -128;
    sector.maxY = 128;
    sector.minZ = 0;
    sector.maxZ = 128;
    sector.floorFaceIds = {0};
    sector.ceilingFaceIds = {1};
    sector.wallFaceIds = {2};
    sector.faceIds = {0, 1, 2};
    sector.nonBspFaceIds = {0, 1, 2};
    mapData.sectors = {dummySector, sector};

    std::optional<OpenYAMM::Game::MapDeltaData> mapDeltaData = OpenYAMM::Game::MapDeltaData{};
    std::optional<OpenYAMM::Game::EventRuntimeState> eventRuntimeState = OpenYAMM::Game::EventRuntimeState{};
    OpenYAMM::Game::IndoorMovementController controller(mapData, &mapDeltaData, &eventRuntimeState);
    const OpenYAMM::Game::IndoorBodyDimensions body{16.0f, 64.0f};
    OpenYAMM::Game::IndoorMoveState state = {};
    state.x = 96.0f;
    state.y = 0.0f;
    state.footZ = 32.0f;
    state.eyeHeight = body.height;
    state.verticalVelocity = 0.0f;
    state.sectorId = 1;
    state.eyeSectorId = 1;
    state.supportFaceIndex = static_cast<size_t>(-1);
    state.grounded = false;

    const OpenYAMM::Game::IndoorMoveState wallBlocked =
        controller.resolveFlyingActorMove(
            state,
            body,
            512.0f,
            0.0f,
            0.25f);

    CHECK(wallBlocked.x <= 128.0f - body.radius + 0.5f);

    state.x = 0.0f;
    state.footZ = 60.0f;
    state.verticalVelocity = 512.0f;

    const OpenYAMM::Game::IndoorMoveState ceilingBlocked =
        controller.resolveFlyingActorMove(
            state,
            body,
            0.0f,
            0.0f,
            0.25f);

    CHECK(ceilingBlocked.footZ <= 128.0f - body.height + 0.5f);
}

TEST_CASE("resolve character attack sound id uses shared weapon family mapping")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    const OpenYAMM::Game::ItemTable &itemTable = gameData.itemTable;

    OpenYAMM::Game::Character character = {};
    const uint32_t swordId = findFirstItemIdBySkillGroup(itemTable, "Sword");
    const uint32_t daggerId = findFirstItemIdBySkillGroup(itemTable, "Dagger");
    const uint32_t axeId = findFirstItemIdBySkillGroup(itemTable, "Axe");
    const uint32_t spearId = findFirstItemIdBySkillGroup(itemTable, "Spear");
    const uint32_t maceId = findFirstItemIdBySkillGroup(itemTable, "Mace");

    REQUIRE_NE(swordId, 0u);
    REQUIRE_NE(daggerId, 0u);
    REQUIRE_NE(axeId, 0u);
    REQUIRE_NE(spearId, 0u);
    REQUIRE_NE(maceId, 0u);

    character.equipment.mainHand = swordId;
    CHECK_EQ(
        OpenYAMM::Game::GameMechanics::resolveCharacterAttackSoundId(
            character,
            &itemTable,
            OpenYAMM::Game::CharacterAttackMode::Melee),
        OpenYAMM::Game::SoundId::SwingSword01);

    character.equipment.mainHand = daggerId;
    CHECK_EQ(
        OpenYAMM::Game::GameMechanics::resolveCharacterAttackSoundId(
            character,
            &itemTable,
            OpenYAMM::Game::CharacterAttackMode::Melee),
        OpenYAMM::Game::SoundId::SwingSword02);

    character.equipment.mainHand = axeId;
    CHECK_EQ(
        OpenYAMM::Game::GameMechanics::resolveCharacterAttackSoundId(
            character,
            &itemTable,
            OpenYAMM::Game::CharacterAttackMode::Melee),
        OpenYAMM::Game::SoundId::SwingAxe01);

    character.equipment.mainHand = spearId;
    CHECK_EQ(
        OpenYAMM::Game::GameMechanics::resolveCharacterAttackSoundId(
            character,
            &itemTable,
            OpenYAMM::Game::CharacterAttackMode::Melee),
        OpenYAMM::Game::SoundId::SwingAxe03);

    character.equipment.mainHand = maceId;
    CHECK_EQ(
        OpenYAMM::Game::GameMechanics::resolveCharacterAttackSoundId(
            character,
            &itemTable,
            OpenYAMM::Game::CharacterAttackMode::Melee),
        OpenYAMM::Game::SoundId::SwingBlunt03);

    CHECK_EQ(
        OpenYAMM::Game::GameMechanics::resolveCharacterAttackSoundId(
            character,
            &itemTable,
            OpenYAMM::Game::CharacterAttackMode::Bow),
        OpenYAMM::Game::SoundId::ShootBow);
    CHECK_EQ(
        OpenYAMM::Game::GameMechanics::resolveCharacterAttackSoundId(
            character,
            &itemTable,
            OpenYAMM::Game::CharacterAttackMode::Blaster),
        OpenYAMM::Game::SoundId::ShootBlaster);
    CHECK_EQ(
        OpenYAMM::Game::GameMechanics::resolveCharacterAttackSoundId(
            character,
            &itemTable,
            OpenYAMM::Game::CharacterAttackMode::DragonBreath),
        OpenYAMM::Game::SoundId::DragonBreath);
}

TEST_CASE("audio shutdown remains safe after SDL quit")
{
    SDL_Environment *pEnvironment = SDL_GetEnvironment();
    REQUIRE(pEnvironment != nullptr);
    REQUIRE(SDL_SetEnvironmentVariable(pEnvironment, "SDL_AUDIODRIVER", "dummy", true));

    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    REQUIRE(initializeTestAssetFileSystem(assetFileSystem));

    OpenYAMM::Engine::AudioSystem audioSystem;
    REQUIRE(audioSystem.initialize(assetFileSystem));

    SDL_Quit();
    audioSystem.shutdown();
    CHECK(SDL_Init(0));
}

TEST_CASE("event reputation variable mutates runtime location reputation")
{
    OpenYAMM::Game::EventRuntimeState runtimeState = {};
    OpenYAMM::Game::Party party;
    const OpenYAMM::Game::EventRuntime::VariableRef reputationVariable =
        OpenYAMM::Game::EventRuntime::decodeVariable(
            static_cast<uint32_t>(OpenYAMM::Game::EvtVariable::ReputationInCurrentLocation));

    const std::vector<size_t> targetMemberIndices = {};

    OpenYAMM::Game::EventRuntime::setVariableValue(
        runtimeState,
        reputationVariable,
        12,
        &party,
        targetMemberIndices);
    CHECK_EQ(runtimeState.currentLocationReputation, 12);
    CHECK_EQ(
        party.campaign().eventVariableValue(
            static_cast<uint16_t>(OpenYAMM::Game::EvtVariable::ReputationInCurrentLocation)),
        0);

    OpenYAMM::Game::EventRuntime::addVariableValue(
        runtimeState,
        reputationVariable,
        3,
        &party,
        targetMemberIndices);
    CHECK_EQ(runtimeState.currentLocationReputation, 15);

    OpenYAMM::Game::EventRuntime::subtractVariableValue(
        runtimeState,
        reputationVariable,
        20,
        &party,
        targetMemberIndices);
    CHECK_EQ(runtimeState.currentLocationReputation, -5);

    OpenYAMM::Game::EventRuntime::subtractVariableValue(
        runtimeState,
        reputationVariable,
        20000,
        &party,
        targetMemberIndices);
    CHECK_EQ(runtimeState.currentLocationReputation, OpenYAMM::Game::MinReputation);
}

TEST_CASE("effective reputation includes OE criminal follower penalty")
{
    OpenYAMM::Game::EventRuntimeState runtimeState = {};
    runtimeState.hiredNpcFollowers.push_back({100, 45, 0});
    runtimeState.hiredNpcFollowers.push_back({101, 51, 0});
    runtimeState.hiredNpcFollowers.push_back({102, 36, 0});
    runtimeState.hiredNpcFollowers.push_back({103, 52, 0});

    CHECK_EQ(OpenYAMM::Game::hiredNpcReputationPenalty(runtimeState), 5);
    CHECK_EQ(OpenYAMM::Game::effectivePartyReputation(-6, &runtimeState), -1);
    CHECK_EQ(OpenYAMM::Game::reputationLabel(-25), "Saintly");
    CHECK_EQ(OpenYAMM::Game::reputationLabel(25), "Notorious");
}

TEST_CASE("merchant pricing uses effective reputation")
{
    OpenYAMM::Game::Character merchant = {};
    merchant.skills["Merchant"] = {"Merchant", 4, OpenYAMM::Game::SkillMastery::Normal};

    CHECK_EQ(OpenYAMM::Game::PriceCalculator::playerMerchant(&merchant, 0), 11);
    CHECK_EQ(OpenYAMM::Game::PriceCalculator::playerMerchant(&merchant, 10), 1);
    CHECK_EQ(OpenYAMM::Game::PriceCalculator::playerMerchant(&merchant, -10), 21);
    CHECK_EQ(OpenYAMM::Game::PriceCalculator::applyMerchantDiscount(&merchant, 1000, 10), 990);
    CHECK_EQ(OpenYAMM::Game::PriceCalculator::applyMerchantDiscount(&merchant, 1000, -10), 790);

    OpenYAMM::Game::Character grandmaster = {};
    grandmaster.skills["Merchant"] = {"Merchant", 1, OpenYAMM::Game::SkillMastery::Grandmaster};
    CHECK_EQ(OpenYAMM::Game::PriceCalculator::playerMerchant(&grandmaster, 50), 100);

    // A hired Merchant (+6) helps a character without the skill as a Normal-mastery level 6 trader.
    OpenYAMM::Game::Character unskilled = {};
    CHECK_EQ(OpenYAMM::Game::PriceCalculator::playerMerchant(&unskilled, 0), 0);
    CHECK_EQ(OpenYAMM::Game::PriceCalculator::playerMerchant(&unskilled, 5), -5);
    unskilled.hiredNpcSkillBonuses["Merchant"] = 6;
    CHECK_EQ(OpenYAMM::Game::PriceCalculator::playerMerchant(&unskilled, 0), 13);
    CHECK_EQ(OpenYAMM::Game::PriceCalculator::playerMerchant(&unskilled, 6), 7);

    merchant.hiredNpcSkillBonuses["Merchant"] = 6;
    CHECK_EQ(OpenYAMM::Game::PriceCalculator::playerMerchant(&merchant, 0), 17);
}

TEST_CASE("house identify and repair service prices match OE formulas")
{
    OpenYAMM::Game::InventoryItem cheapItem = {};
    cheapItem.objectDescriptionId = 1;

    OpenYAMM::Game::ItemDefinition cheapDefinition = {};
    cheapDefinition.itemId = 1;
    cheapDefinition.value = 10;

    OpenYAMM::Game::Character noMerchant = {};

    CHECK_EQ(
        OpenYAMM::Game::PriceCalculator::itemIdentificationPrice(
            &noMerchant,
            cheapItem,
            cheapDefinition,
            1.0f),
        50);

    OpenYAMM::Game::Character merchant = {};
    merchant.skills["Merchant"] = {"Merchant", 30, OpenYAMM::Game::SkillMastery::Master};

    CHECK_EQ(
        OpenYAMM::Game::PriceCalculator::itemIdentificationPrice(
            &merchant,
            cheapItem,
            cheapDefinition,
            2.0f),
        33);

    OpenYAMM::Game::InventoryItem expensiveItem = {};
    expensiveItem.objectDescriptionId = 2;
    expensiveItem.broken = true;

    OpenYAMM::Game::ItemDefinition expensiveDefinition = {};
    expensiveDefinition.itemId = 2;
    expensiveDefinition.value = 1000;

    CHECK_EQ(
        OpenYAMM::Game::PriceCalculator::itemIdentificationPrice(
            &noMerchant,
            expensiveItem,
            expensiveDefinition,
            1.0f),
        50);
    CHECK_EQ(
        OpenYAMM::Game::PriceCalculator::itemRepairPrice(
            &noMerchant,
            expensiveItem,
            expensiveDefinition,
            1.0f),
        200);

    merchant.skills["Merchant"] = {"Merchant", 1, OpenYAMM::Game::SkillMastery::Normal};
    CHECK_EQ(OpenYAMM::Game::PriceCalculator::itemValue(expensiveItem, expensiveDefinition), 1000);
    CHECK_EQ(
        OpenYAMM::Game::ItemEnchantRuntime::itemInspectValue(expensiveItem, expensiveDefinition, nullptr, nullptr),
        1000);
    CHECK_EQ(
        OpenYAMM::Game::PriceCalculator::itemRepairPrice(&merchant, expensiveItem, expensiveDefinition, 1.0f),
        184);
    CHECK_EQ(
        OpenYAMM::Game::PriceCalculator::itemSellingPrice(&merchant, expensiveItem, expensiveDefinition, 1.0f),
        1);
    cheapItem.broken = true;
    CHECK_EQ(OpenYAMM::Game::PriceCalculator::itemRepairPrice(&merchant, cheapItem, cheapDefinition, 1.0f), 1);
}

TEST_CASE("item inspect value preserves zero value items")
{
    OpenYAMM::Game::InventoryItem item = {};
    OpenYAMM::Game::ItemDefinition zeroValueDefinition = {};
    zeroValueDefinition.itemId = 600;
    zeroValueDefinition.value = 0;

    CHECK_EQ(
        OpenYAMM::Game::ItemEnchantRuntime::itemInspectValue(item, zeroValueDefinition, nullptr, nullptr),
        0);
    CHECK_EQ(
        OpenYAMM::Game::PriceCalculator::itemValue(item, zeroValueDefinition, nullptr, nullptr),
        1);

    OpenYAMM::Game::ItemDefinition missingValueDefinition = {};
    missingValueDefinition.itemId = 601;
    CHECK_EQ(
        OpenYAMM::Game::ItemEnchantRuntime::itemInspectValue(item, missingValueDefinition, nullptr, nullptr),
        0);
}

TEST_CASE("MMerge monster kill reputation applies peasant and guard deltas")
{
    OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
    worldRuntime.setCurrentLocationReputation(0);

    OpenYAMM::Game::MonsterTable::MonsterStatsEntry peasant = {};
    peasant.kindFlags = OpenYAMM::Game::monsterKindFlag(OpenYAMM::Game::MonsterKind::Peasant);

    const OpenYAMM::Game::MonsterKillReputationResult peasantResult =
        OpenYAMM::Game::applyMonsterKillReputationPenalty(worldRuntime, &peasant, 85);

    CHECK(peasantResult.applied);
    CHECK_EQ(peasantResult.reputationDelta, 1);
    CHECK_EQ(worldRuntime.currentLocationReputation(), 1);

    OpenYAMM::Game::MonsterTable::MonsterStatsEntry guard = {};
    const OpenYAMM::Game::MonsterKillReputationResult guardResult =
        OpenYAMM::Game::applyMonsterKillReputationPenalty(worldRuntime, &guard, 55);

    CHECK(guardResult.applied);
    CHECK_EQ(guardResult.reputationDelta, 2);
    CHECK_EQ(worldRuntime.currentLocationReputation(), 3);

    const OpenYAMM::Game::MonsterKillReputationResult peasantGuardResult =
        OpenYAMM::Game::applyMonsterKillReputationPenalty(worldRuntime, &peasant, 38);

    CHECK(peasantGuardResult.applied);
    CHECK_EQ(peasantGuardResult.reputationDelta, 3);
    CHECK_EQ(worldRuntime.currentLocationReputation(), 6);
}

TEST_CASE("MMerge civilian aggression links guards and peasants")
{
    OpenYAMM::Game::MonsterTable::MonsterStatsEntry peasant = {};
    peasant.kindFlags = OpenYAMM::Game::monsterKindFlag(OpenYAMM::Game::MonsterKind::Peasant);

    OpenYAMM::Game::MonsterTable::MonsterStatsEntry monster = {};

    CHECK(OpenYAMM::Game::actorSharesCivilianAggression(55, &monster, 85, &peasant));
    CHECK(OpenYAMM::Game::actorSharesCivilianAggression(85, &peasant, 55, &monster));
    CHECK(OpenYAMM::Game::actorSharesCivilianAggression(38, &monster, 85, &peasant));
    CHECK(OpenYAMM::Game::actorSharesCivilianAggression(12, &peasant, 85, &peasant));
    CHECK_FALSE(OpenYAMM::Game::actorSharesCivilianAggression(12, &monster, 85, &peasant));
    CHECK_FALSE(OpenYAMM::Game::actorSharesCivilianAggression(55, &monster, 12, &monster));
}

TEST_CASE("MMerge monster kill reputation ignores ordinary monsters")
{
    OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
    worldRuntime.setCurrentLocationReputation(12);

    OpenYAMM::Game::MonsterTable::MonsterStatsEntry monster = {};
    const OpenYAMM::Game::MonsterKillReputationResult result =
        OpenYAMM::Game::applyMonsterKillReputationPenalty(worldRuntime, &monster, 85);

    CHECK_FALSE(result.applied);
    CHECK_EQ(result.reputationDelta, 0);
    CHECK_EQ(worldRuntime.currentLocationReputation(), 12);
}

TEST_CASE("item class restrictions accept role-only base classes and promotions")
{
    // Promotions are read from the class registry, which the shared test data registers.
    requireRegressionGameData();

    OpenYAMM::Game::ItemDefinition broderickItem = {};
    broderickItem.allowedClassRoots = {"Paladin"};

    OpenYAMM::Game::Character paladin = {};
    paladin.role = "Paladin";
    CHECK(OpenYAMM::Game::ItemRuntime::characterMeetsClassRestriction(paladin, broderickItem));

    OpenYAMM::Game::Character canonicalPaladin = {};
    canonicalPaladin.className = "Paladin";
    CHECK(OpenYAMM::Game::ItemRuntime::characterMeetsClassRestriction(canonicalPaladin, broderickItem));

    OpenYAMM::Game::Character crusader = {};
    crusader.role = "Crusader";
    CHECK(OpenYAMM::Game::ItemRuntime::characterMeetsClassRestriction(crusader, broderickItem));

    OpenYAMM::Game::Character canonicalCrusader = {};
    canonicalCrusader.className = "Crusader";
    CHECK(OpenYAMM::Game::ItemRuntime::characterMeetsClassRestriction(canonicalCrusader, broderickItem));

    OpenYAMM::Game::Character hero = {};
    hero.role = "Hero";
    CHECK(OpenYAMM::Game::ItemRuntime::characterMeetsClassRestriction(hero, broderickItem));

    OpenYAMM::Game::Character knight = {};
    knight.role = "Knight";
    CHECK_FALSE(OpenYAMM::Game::ItemRuntime::characterMeetsClassRestriction(knight, broderickItem));

    OpenYAMM::Game::Character explicitClass = {};
    explicitClass.className = "Knight";
    explicitClass.role = "Paladin";
    CHECK_FALSE(OpenYAMM::Game::ItemRuntime::characterMeetsClassRestriction(explicitClass, broderickItem));
}

TEST_CASE("party yellow alert counts only detected hostile actors within the original alert range")
{
    OpenYAMM::Game::GameplayActorRulesView actor = {};
    actor.hostileToParty = true;
    actor.hasDetectedParty = true;
    actor.radius = 100;
    actor.preciseX = 5000.0f;
    CHECK(OpenYAMM::Game::actorRaisesPartyYellowAlert(actor, 0.0f, 0.0f, 0.0f));

    // A hostile that once detected the party but was left far behind must not block Town Portal.
    actor.preciseX = 20000.0f;
    CHECK_FALSE(OpenYAMM::Game::actorRaisesPartyYellowAlert(actor, 0.0f, 0.0f, 0.0f));

    actor.preciseX = 1000.0f;
    actor.hasDetectedParty = false;
    CHECK_FALSE(OpenYAMM::Game::actorRaisesPartyYellowAlert(actor, 0.0f, 0.0f, 0.0f));

    actor.hasDetectedParty = true;
    actor.isDead = true;
    CHECK_FALSE(OpenYAMM::Game::actorRaisesPartyYellowAlert(actor, 0.0f, 0.0f, 0.0f));

    actor.isDead = false;
    actor.hostileToParty = false;
    CHECK_FALSE(OpenYAMM::Game::actorRaisesPartyYellowAlert(actor, 0.0f, 0.0f, 0.0f));
}

TEST_CASE("found item messages use the generic name of an item")
{
    OpenYAMM::Game::ItemDefinition scroll = {};
    scroll.name = "Spirit Lash";
    scroll.unidentifiedName = "Scroll";
    CHECK(OpenYAMM::Game::ItemRuntime::foundItemName(scroll) == "Scroll");

    scroll.unidentifiedName = "N / A";
    CHECK(OpenYAMM::Game::ItemRuntime::foundItemName(scroll) == "Spirit Lash");
}

TEST_CASE("outdoor party cannot be lifted through a ceiling by rising terrain")
{
    using namespace OpenYAMM::Game;
    for (const int roofHeight : {320, 2048})
    {
        CAPTURE(roofHeight);
        OutdoorMapData map;
        map.heightMap.resize(OutdoorMapData::TerrainWidth * OutdoorMapData::TerrainHeight);
        map.attributeMap.assign(map.heightMap.size(), 0);
        for (int y = 0; y < OutdoorMapData::TerrainHeight; ++y)
        {
            for (int x = 0; x < OutdoorMapData::TerrainWidth; ++x)
            {
                map.heightMap[y * OutdoorMapData::TerrainWidth + x] = uint8_t(std::clamp((x - 64) * 8, 0, 255));
            }
        }
        OutdoorBModel roof;
        roof.vertices = {{0, -512, roofHeight}, {0, 512, roofHeight},
            {1024, 512, roofHeight}, {1024, -512, roofHeight}};
        OutdoorBModelFace ceiling;
        ceiling.vertexIndices = {0, 1, 2, 3};
        ceiling.polygonType = 6;
        ceiling.planeNormalZ = -65536;
        roof.faces.push_back(ceiling);
        map.bmodels.push_back(roof);
        OutdoorMovementController controller(map, std::nullopt, std::nullopt, std::nullopt, std::nullopt);
        OutdoorMoveState state = controller.initializeState(0, 100, 0);
        for (int step = 0; step < 256; ++step)
        {
            state = controller.resolveMove(state, 256, 0, 0, false, false, false, false, false,
                512, 0, 4000, 1.0f / 128.0f);
            CHECK_LE(state.footZ + 192, float(roofHeight) + 0.02f);
        }
        CHECK_GT(state.x, 100);
        if (roofHeight == 320)
        {
            CHECK_LT(state.x, 300);
        }
        else
        {
            CHECK_GT(state.x, 500); // A generous roof must not stop ordinary uphill walking.
        }
        const float blockedX = state.x;
        for (int step = 0; step < 64; ++step)
        {
            state = controller.resolveMove(state, -256, 0, 0, false, false, false, false, false,
                512, 0, 4000, 1.0f / 128.0f);
        }
        CHECK_LT(state.x, blockedX - 64); // The party can back away from the low roof.
    }
}

TEST_CASE("an overhanging wall beside rising terrain does not stop the outdoor party")
{
    using namespace OpenYAMM::Game;
    OutdoorMapData map;
    map.heightMap.resize(OutdoorMapData::TerrainWidth * OutdoorMapData::TerrainHeight);
    map.attributeMap.assign(map.heightMap.size(), 0);
    for (int y = 0; y < OutdoorMapData::TerrainHeight; ++y)
    {
        for (int x = 0; x < OutdoorMapData::TerrainWidth; ++x)
        {
            map.heightMap[y * OutdoorMapData::TerrainWidth + x] = uint8_t(std::clamp((x - 64) * 2, 0, 255));
        }
    }
    // A wall along the walk that leans over it, about 20 degrees off the vertical.
    OutdoorBModel wall;
    wall.vertices = {{-512, 200, 0}, {2048, 200, 0}, {2048, 0, 560}, {-512, 0, 560}};
    OutdoorBModelFace face;
    face.vertexIndices = {0, 1, 2, 3};
    face.polygonType = 1;
    face.planeNormalY = -61718;
    face.planeNormalZ = -22042;
    wall.faces.push_back(face);
    map.bmodels.push_back(wall);
    OutdoorMovementController controller(map, std::nullopt, std::nullopt, std::nullopt, std::nullopt);
    OutdoorMoveState state = controller.initializeState(100, 0, 0);
    const float startZ = state.footZ;
    for (int step = 0; step < 256; ++step)
    {
        state = controller.resolveMove(state, 256, 128, 0, false, false, false, false, false,
            512, 0, 4000, 1.0f / 128.0f);
    }
    CHECK_GT(state.x, 400);          // It slides along the wall,
    CHECK_GT(state.footZ, startZ + 20); // up the slope.
}
