#include "game/ui/GameplayUiRuntime.h"

#include "game/render/ActorModelPreview.h"
#include "game/gameplay/Mm9DialogueSpeaker.h"
#include "game/ui/GameplayHudGeometry.h"

#include "engine/BgfxContext.h"
#include "engine/Localization.h"
#include "game/StringUtils.h"
#include "game/content/ContentManifest.h"
#include "game/render/SpriteAtlasCache.h"
#include "game/render/TextureFiltering.h"
#include "game/tables/MapStats.h"
#include "game/tables/MergedBaseTables.h"

#include <SDL3/SDL.h>
#include <bgfx/bgfx.h>
#include <bx/math.h>

#include <array>
#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <cstring>
#include <iostream>
#include <cstdio>
#include <cctype>
#include <functional>
#include <optional>
#include <string_view>
#include <utility>

namespace OpenYAMM::Game
{
namespace
{
template <typename T>
void hashCombine(size_t &seed, const T &value)
{
    seed ^= std::hash<T>{}(value) + 0x9e3779b97f4a7c15ull + (seed << 6) + (seed >> 2);
}

bool canUseBgfxResources()
{
    return Engine::BgfxContext::isBgfxInitialized();
}

constexpr int32_t MergedYawUnitsPerTurn = 2048;
constexpr int32_t DegreesPerTurn = 360;
constexpr size_t MaxPerformanceAssetLoadEvents = 32;
constexpr std::string_view EagerGameplayHudScreen = "outdoorhud";

int32_t directionDegreesFromMergedYawUnits(int32_t yawUnits)
{
    const int32_t normalizedYawUnits =
        ((yawUnits % MergedYawUnitsPerTurn) + MergedYawUnitsPerTurn) % MergedYawUnitsPerTurn;
    return normalizedYawUnits * DegreesPerTurn / MergedYawUnitsPerTurn;
}

std::string townPortalIconTextureName(const std::string &iconName)
{
    const std::string normalizedIconName = toLowerCopy(iconName);

    if (normalizedIconName == "tpharmndy")
    {
        return "tp_alvar";
    }

    if (normalizedIconName == "tpelf")
    {
        return "tp_ravenshore";
    }

    if (normalizedIconName == "tpwarlock")
    {
        return "tp_balthazarlair";
    }

    if (normalizedIconName == "tpisland")
    {
        return "tp_regna";
    }

    if (normalizedIconName == "tpheaven")
    {
        return "tp_shadowspire";
    }

    if (normalizedIconName == "tphell")
    {
        return "tp_daggerwoundislands";
    }

    return normalizedIconName;
}

const MapStatsEntry *findMapEntryById(const std::vector<MapStatsEntry> &mapEntries, uint32_t mapId)
{
    for (const MapStatsEntry &entry : mapEntries)
    {
        if (entry.id == static_cast<int>(mapId))
        {
            return &entry;
        }
    }

    return nullptr;
}

// A portal into a world this installation lacks (Chedian without MM9), or one the party's ruleset does not play in
// (MAW's `worlds`), is not offered.
bool destinationMapOffered(
    const MapStatsEntry *pMap,
    const Engine::AssetFileSystem *pAssetFileSystem,
    const GameDataRepository *pDataRepository)
{
    return pMap != nullptr
        && (pMap->worldId.empty()
            || ((pAssetFileSystem == nullptr || isWorldPackageMounted(*pAssetFileSystem, pMap->worldId))
                && (pDataRepository == nullptr || pDataRepository->rulesetSupportsWorld(pMap->worldId))));
}

bool appendTownPortalDestination(
    std::vector<GameplayTownPortalDestination> &destinations,
    const MergedTownPortalSwitchGroup &group,
    const MergedTownPortalDestination &sourceDestination,
    const std::vector<MapStatsEntry> &mapEntries,
    const Engine::AssetFileSystem *pAssetFileSystem,
    const GameDataRepository *pDataRepository)
{
    const std::string &iconName = sourceDestination.iconName;

    if (iconName.empty() || toLowerCopy(iconName) == "none")
    {
        return false;
    }

    const MapStatsEntry *pDestinationMap = findMapEntryById(mapEntries, sourceDestination.mapId);

    if (!destinationMapOffered(pDestinationMap, pAssetFileSystem, pDataRepository))
    {
        return false;
    }

    GameplayTownPortalDestination destination = {};
    destination.id = group.name + ":" + std::to_string(sourceDestination.id);
    destination.label =
        sourceDestination.description.empty() ? pDestinationMap->name : sourceDestination.description;
    destination.iconTextureName = townPortalIconTextureName(iconName);
    destination.mapName = pDestinationMap->fileName;
    destination.x = sourceDestination.x;
    destination.y = sourceDestination.y;
    destination.z = sourceDestination.z;
    destination.directionDegrees = directionDegreesFromMergedYawUnits(sourceDestination.direction);
    destination.unlockQBitId = sourceDestination.qbitIndex;
    destination.iconX = sourceDestination.iconX;
    destination.iconY = sourceDestination.iconY;
    destination.iconWidth = sourceDestination.iconWidth.value_or(0);
    destination.iconHeight = sourceDestination.iconHeight.value_or(0);
    destination.hitX = destination.iconX;
    destination.hitY = destination.iconY;
    destination.hitWidth = destination.iconWidth;
    destination.hitHeight = destination.iconHeight;
    destinations.push_back(std::move(destination));
    return true;
}

uint32_t currentAnimationTicks()
{
    return (static_cast<uint64_t>(SDL_GetTicks()) * 128ULL) / 1000ULL;
}

std::string portraitTextureNameForPictureFrame(uint32_t pictureId, uint16_t frameIndex)
{
    char buffer[16] = {};
    std::snprintf(buffer, sizeof(buffer), "PC%02u-%02u", pictureId + 1, std::max<uint16_t>(1, frameIndex));
    return buffer;
}

std::string portraitTextureNameForTextureFrame(const std::string &textureName, uint16_t frameIndex)
{
    if (textureName.empty())
    {
        return {};
    }

    std::string frameTextureName = textureName;

    if (frameTextureName.size() >= 2
        && std::isdigit(static_cast<unsigned char>(frameTextureName[frameTextureName.size() - 2])) != 0
        && std::isdigit(static_cast<unsigned char>(frameTextureName[frameTextureName.size() - 1])) != 0)
    {
        char frameSuffix[8] = {};
        std::snprintf(frameSuffix, sizeof(frameSuffix), "%02u", std::max<uint16_t>(1, frameIndex));
        frameTextureName.replace(frameTextureName.size() - 2, 2, frameSuffix);
    }

    return frameTextureName;
}

std::string portraitTextureNameForCharacterFrame(const Character &character, uint16_t frameIndex)
{
    const std::string textureFrameName =
        portraitTextureNameForTextureFrame(character.portraitTextureName, frameIndex);

    if (!textureFrameName.empty())
    {
        return textureFrameName;
    }

    return portraitTextureNameForPictureFrame(character.portraitPictureId, frameIndex);
}

const bgfx::VertexLayout &gameplayHudQuadVertexLayout()
{
    static const bgfx::VertexLayout layout = []()
    {
        bgfx::VertexLayout result;
        result.begin()
            .add(bgfx::Attrib::Position, 3, bgfx::AttribType::Float)
            .add(bgfx::Attrib::TexCoord0, 2, bgfx::AttribType::Float)
            .end();
        return result;
    }();

    return layout;
}
}

size_t GameplayUiRuntime::HudLayoutResolutionCacheKeyHash::operator()(
    const HudLayoutResolutionCacheKey &key) const
{
    return (*this)(HudLayoutResolutionCacheView{
        key.layoutId, key.screenWidth, key.screenHeight, key.fallbackWidth, key.fallbackHeight});
}

size_t GameplayUiRuntime::HudLayoutResolutionCacheKeyHash::operator()(
    const HudLayoutResolutionCacheView &key) const
{
    size_t seed = 0;
    hashCombine(seed, key.layoutId);
    hashCombine(seed, key.screenWidth);
    hashCombine(seed, key.screenHeight);
    hashCombine(seed, key.fallbackWidth);
    hashCombine(seed, key.fallbackHeight);
    return seed;
}

void GameplayUiRuntime::beginPerformanceFrame(bool enabled)
{
    m_performanceFrameEnabled = enabled;

    if (!enabled)
    {
        return;
    }

    m_performanceAssetLoadEvents.clear();
    m_performanceAssetLoadEventOverflowCount = 0;
    m_lastOverlayFramePerformanceDiagnostics = {};
}

const std::vector<GameplayUiAssetLoadPerformanceEvent> &GameplayUiRuntime::performanceAssetLoadEvents() const
{
    return m_performanceAssetLoadEvents;
}

size_t GameplayUiRuntime::performanceAssetLoadEventOverflowCount() const
{
    return m_performanceAssetLoadEventOverflowCount;
}

void GameplayUiRuntime::setLastOverlayFramePerformanceDiagnostics(
    const GameplayUiOverlayFramePerformanceDiagnostics &diagnostics)
{
    m_lastOverlayFramePerformanceDiagnostics = diagnostics;
}

const GameplayUiOverlayFramePerformanceDiagnostics &
GameplayUiRuntime::lastOverlayFramePerformanceDiagnostics() const
{
    return m_lastOverlayFramePerformanceDiagnostics;
}

void GameplayUiRuntime::recordPerformanceAssetLoad(
    GameplayUiAssetLoadKind kind,
    const std::string &name,
    uint64_t loadNanoseconds,
    bool success,
    int width,
    int height,
    bool hasColor,
    uint32_t colorAbgr)
{
    if (!m_performanceFrameEnabled)
    {
        return;
    }

    if (m_performanceAssetLoadEvents.size() >= MaxPerformanceAssetLoadEvents)
    {
        ++m_performanceAssetLoadEventOverflowCount;
        return;
    }

    m_performanceAssetLoadEvents.push_back(GameplayUiAssetLoadPerformanceEvent{
        .kind = kind,
        .name = name,
        .loadNanoseconds = loadNanoseconds,
        .colorAbgr = colorAbgr,
        .width = width,
        .height = height,
        .success = success,
        .hasColor = hasColor,
    });
}

void GameplayUiRuntime::clearHudLayoutLookupCaches() const
{
    m_hudLayoutElementLookupCache.clear();
    m_staticHudLayoutElementLookupCache.clear();
    m_hudLayoutResolutionCache.clear();
}

void GameplayUiRuntime::clear()
{
    shutdownHouseVideoPlayer();
    clearPortraitRuntime();
    clearHudResources();
    m_hudArcMeshCache.clear();
    m_layoutManager.clear();
    clearHudLayoutLookupCaches();
    m_hudLayoutRuntimeWidthOverrides.clear();
    m_hudLayoutRuntimeHeightOverrides.clear();
    m_renderedInspectableHudItems.clear();
    m_renderedInspectableHudScreenState = GameplayHudScreenState::Gameplay;
    m_townPortalDestinationsMapFileName.clear();
    m_townPortalContinents.clear();
    m_townPortalContinentIndex = 0;
    m_townPortalHomeContinentIndex = 0;
    m_townPortalDestinationsLoaded = false;
    m_hudRenderBackend = {};
    m_movementIconAnimationStates.clear();
    m_actorInspectClock = {};
    m_assetLoadCache = {};
    m_hudHitPixelsByKey.clear();
    m_performanceFrameEnabled = false;
    m_performanceAssetLoadEvents.clear();
    m_performanceAssetLoadEventOverflowCount = 0;
    m_lastOverlayFramePerformanceDiagnostics = {};
    m_pAssetFileSystem = nullptr;
    m_assetWorldId.clear();
    m_iconAssetScaleTier = Engine::AssetScaleTier::X1;
    m_layoutsLoaded = false;
    m_assetsPreloaded = false;
}

void GameplayUiRuntime::bindDataRepository(const GameDataRepository *pDataRepository)
{
    if (m_pDataRepository == pDataRepository)
    {
        return;
    }

    clearPortraitRuntime();
    m_townPortalDestinationsMapFileName.clear();
    m_townPortalContinents.clear();
    m_townPortalContinentIndex = 0;
    m_townPortalHomeContinentIndex = 0;
    m_townPortalDestinationsLoaded = false;
    m_pDataRepository = pDataRepository;
}

void GameplayUiRuntime::bindAssetFileSystem(const Engine::AssetFileSystem *pAssetFileSystem)
{
    const bool bindingsMatch =
        pAssetFileSystem != nullptr
        && m_pAssetFileSystem == pAssetFileSystem
        && m_assetWorldId == pAssetFileSystem->getActiveWorldId()
        && m_iconAssetScaleTier == pAssetFileSystem->getAssetScaleTier(Engine::AssetScaleCategory::Icons);

    if (bindingsMatch || (pAssetFileSystem == nullptr && m_pAssetFileSystem == nullptr))
    {
        return;
    }

    clear();
    m_pAssetFileSystem = pAssetFileSystem;

    if (pAssetFileSystem != nullptr)
    {
        m_assetWorldId = pAssetFileSystem->getActiveWorldId();
        m_iconAssetScaleTier = pAssetFileSystem->getAssetScaleTier(Engine::AssetScaleCategory::Icons);
    }
}

const Engine::AssetFileSystem *GameplayUiRuntime::assetFileSystem() const
{
    return m_pAssetFileSystem;
}

bool GameplayUiRuntime::ensureGameplayLayoutsLoaded(const GameplayUiController &uiController)
{
    if (m_layoutsLoaded)
    {
        return true;
    }

    if (m_pAssetFileSystem == nullptr)
    {
        return false;
    }

    m_layoutManager.clear();
    clearHudLayoutLookupCaches();

    const bool loaded = uiController.loadGameplayLayouts(
        *m_pAssetFileSystem,
        [this](const std::string &path) -> bool
        {
            return m_layoutManager.loadLayoutFile(*m_pAssetFileSystem, path);
        });

    if (!loaded)
    {
        clearHudLayoutLookupCaches();
        return false;
    }

    clearHudLayoutLookupCaches();
    m_layoutsLoaded = true;
    return true;
}

void GameplayUiRuntime::preloadReferencedAssets()
{
    if (m_assetsPreloaded)
    {
        return;
    }

    if (!canUseBgfxResources())
    {
        return;
    }

    std::vector<std::string> fontNames;
    for (const auto &[id, element] : m_layoutManager.elements())
    {
        (void)id;

        const bool inspection = element.normalizedScreen == "iteminspect"
            || element.normalizedScreen == "spellinspect"
            || element.normalizedScreen == "actorinspect";
        if (element.normalizedScreen != EagerGameplayHudScreen && !inspection)
        {
            continue;
        }

        for (const std::string *pAssetName : {
                 &element.primaryAsset,
                 &element.hoverAsset,
                 &element.pressedAsset,
                 &element.secondaryAsset,
                 &element.tertiaryAsset,
                 &element.quaternaryAsset,
                 &element.quinaryAsset})
        {
            if (!pAssetName->empty())
            {
                loadHudTexture(*pAssetName);
            }
        }

        // Common inspection panels must be ready before the first world-item or spell hover.
        if (!element.fontName.empty())
        {
            fontNames.push_back(element.fontName);
        }
    }

    // Rasterized and mip-filtered together on the load workers.
    GameplayHudCommon::loadHudFonts(m_pAssetFileSystem, fontNames, m_hudFontHandles);
    m_assetsPreloaded = true;
}

GameplayAssetLoadCache &GameplayUiRuntime::assetLoadCache()
{
    return m_assetLoadCache;
}

const GameplayAssetLoadCache &GameplayUiRuntime::assetLoadCache() const
{
    return m_assetLoadCache;
}

const std::vector<GameplayHudLayoutEntry> &GameplayUiRuntime::gameplayHudLayoutEntries()
{
    return m_gameplayHudLayoutCache.entries(m_layoutManager);
}

UiLayoutManager &GameplayUiRuntime::layoutManager()
{
    return m_layoutManager;
}

const UiLayoutManager &GameplayUiRuntime::layoutManager() const
{
    return m_layoutManager;
}

std::vector<GameplayHudTextureData> &GameplayUiRuntime::hudTextureHandles()
{
    return m_hudTextureHandles;
}

const std::vector<GameplayHudTextureData> &GameplayUiRuntime::hudTextureHandles() const
{
    return m_hudTextureHandles;
}

std::unordered_map<std::string, size_t> &GameplayUiRuntime::hudTextureIndexByName()
{
    return m_hudTextureIndexByName;
}

const std::unordered_map<std::string, size_t> &GameplayUiRuntime::hudTextureIndexByName() const
{
    return m_hudTextureIndexByName;
}

std::vector<GameplayHudFontData> &GameplayUiRuntime::hudFontHandles()
{
    return m_hudFontHandles;
}

const std::vector<GameplayHudFontData> &GameplayUiRuntime::hudFontHandles() const
{
    return m_hudFontHandles;
}

std::vector<GameplayHudTextureColorTextureData> &GameplayUiRuntime::hudTextureColorTextureHandles()
{
    return m_hudTextureColorTextureHandles;
}

const std::vector<GameplayHudTextureColorTextureData> &GameplayUiRuntime::hudTextureColorTextureHandles() const
{
    return m_hudTextureColorTextureHandles;
}

std::unordered_map<std::string, float> &GameplayUiRuntime::hudLayoutRuntimeHeightOverrides()
{
    return m_hudLayoutRuntimeHeightOverrides;
}

const std::unordered_map<std::string, float> &GameplayUiRuntime::hudLayoutRuntimeHeightOverrides() const
{
    return m_hudLayoutRuntimeHeightOverrides;
}

std::vector<GameplayRenderedInspectableHudItem> &GameplayUiRuntime::renderedInspectableHudItems()
{
    return m_renderedInspectableHudItems;
}

const std::vector<GameplayRenderedInspectableHudItem> &GameplayUiRuntime::renderedInspectableHudItems() const
{
    return m_renderedInspectableHudItems;
}

void GameplayUiRuntime::clearRenderedInspectableHudItems()
{
    m_renderedInspectableHudItems.clear();
    m_renderedGamepadButtons.clear();
}

void GameplayUiRuntime::addRenderedGamepadButton(float x, float y, float width, float height)
{
    if (!m_gamepadTargetRecordingSuppressed && width > 0.0f && height > 0.0f
        && m_renderedGamepadButtons.size() < 512)
    {
        m_renderedGamepadButtons.push_back({x, y, width, height});
    }
}

const std::vector<GameplayRenderedGamepadButton> &GameplayUiRuntime::renderedGamepadButtons() const
{
    return m_renderedGamepadButtons;
}

void GameplayUiRuntime::setGamepadTargetRecordingSuppressed(bool suppressed)
{
    m_gamepadTargetRecordingSuppressed = suppressed;
}

GameplayHudScreenState GameplayUiRuntime::renderedInspectableHudScreenState() const
{
    return m_renderedInspectableHudScreenState;
}

void GameplayUiRuntime::setRenderedInspectableHudScreenState(GameplayHudScreenState state)
{
    m_renderedInspectableHudScreenState = state;
}

bool GameplayUiRuntime::ensureTownPortalDestinationsLoaded(
    const std::string &currentMapFileName,
    const std::string &continentGroupName)
{
    const auto selectContinent =
        [this, &continentGroupName]()
        {
            m_townPortalContinentIndex = m_townPortalHomeContinentIndex;

            for (size_t index = 0; index < m_townPortalContinents.size() && !continentGroupName.empty(); ++index)
            {
                if (toLowerCopy(m_townPortalContinents[index].groupName) == toLowerCopy(continentGroupName))
                {
                    m_townPortalContinentIndex = index;
                    break;
                }
            }

            return !townPortalDestinations().empty()
                || (m_townPortalContinentIndex < m_townPortalContinents.size()
                    && m_townPortalContinents[m_townPortalContinentIndex].webOfWorlds);
        };

    if (m_townPortalDestinationsLoaded
        && toLowerCopy(m_townPortalDestinationsMapFileName) == toLowerCopy(currentMapFileName))
    {
        return selectContinent();
    }

    m_townPortalDestinationsMapFileName = currentMapFileName;
    m_townPortalContinents.clear();
    m_townPortalContinentIndex = 0;
    m_townPortalHomeContinentIndex = 0;
    m_townPortalDestinationsLoaded = false;

    if (m_pDataRepository == nullptr || !m_pDataRepository->isBound())
    {
        return false;
    }

    const MapStatsEntry *pCurrentMap = m_pDataRepository->mapStats().findByFileName(currentMapFileName);

    if (pCurrentMap == nullptr)
    {
        return false;
    }

    const std::vector<MapStatsEntry> &mapEntries = m_pDataRepository->mapEntries();
    bool homeFound = false;

    // Each continent's page (town_portal_switch.txt groups with a continent, in the table's order: the worlds in the
    // order they came out, then the worlds' own); the party's map's continent is home.
    for (const MergedTownPortalSwitchGroup &group : m_pDataRepository->mergedTownPortalSwitchTable().groups())
    {
        if (group.continentId == 0)
        {
            continue;
        }

        const MergedTownPortalSwitchGroup *pGroup = &group;
        GameplayTownPortalContinent continent = {};
        continent.groupName = pGroup->name;
        continent.label = pGroup->label;
        continent.backgroundTextureName = townPortalIconTextureName(pGroup->name);

        for (const MergedTownPortalDestination &sourceDestination : pGroup->destinations)
        {
            appendTownPortalDestination(
                continent.destinations, *pGroup, sourceDestination, mapEntries, m_pAssetFileSystem, m_pDataRepository);
        }

        const bool isHome = pGroup->continentId == pCurrentMap->mergedContinentId;

        // A continent this installation or ruleset has no towns of (Chedian without MM9) gets no button.
        if (!isHome && continent.destinations.empty())
        {
            continue;
        }

        if (isHome)
        {
            m_townPortalHomeContinentIndex = m_townPortalContinents.size();
            homeFound = true;
        }

        m_townPortalContinents.push_back(std::move(continent));
    }

    // The Web of Worlds, last: the star chart of the mounted planets (web_of_worlds contributions); a planet's maps
    // have it as their home page.
    const WebOfWorldsTable &web = m_pDataRepository->webOfWorldsTable();
    const bool webOffered = std::any_of(web.planets().begin(), web.planets().end(),
        [this](const WebOfWorldsPlanet &planet) { return m_pDataRepository->rulesetSupportsWorld(planet.worldId); });

    if (webOffered)
    {
        GameplayTownPortalContinent page = {};
        page.groupName = WebOfWorldsTownPortalGroupName;
        page.label = Engine::trNoop("Web of Worlds");
        page.webOfWorlds = true;

        if (!homeFound && web.findPlanetByWorld(pCurrentMap->worldId) != nullptr)
        {
            m_townPortalHomeContinentIndex = m_townPortalContinents.size();
            homeFound = true;
        }

        m_townPortalContinents.push_back(std::move(page));
    }

    if (!homeFound)
    {
        m_townPortalContinents.clear();
        return false;
    }

    m_townPortalDestinationsLoaded = true;
    return selectContinent();
}

bool GameplayUiRuntime::ensureDimensionDoorDestinationsLoaded()
{
    const std::string cacheKey = "__dimension_door";

    if (m_townPortalDestinationsLoaded
        && toLowerCopy(m_townPortalDestinationsMapFileName) == toLowerCopy(cacheKey))
    {
        return !townPortalDestinations().empty();
    }

    m_townPortalDestinationsMapFileName = cacheKey;
    m_townPortalContinents.clear();
    m_townPortalContinentIndex = 0;
    m_townPortalHomeContinentIndex = 0;
    m_townPortalDestinationsLoaded = false;

    if (m_pDataRepository == nullptr || !m_pDataRepository->isBound())
    {
        return false;
    }

    const MergedDimensionDoorScreen *pScreen = m_pDataRepository->mergedDimensionDoorTable().screen();

    if (pScreen == nullptr)
    {
        return false;
    }

    GameplayTownPortalContinent continent = {};
    continent.groupName = "DimensionDoor";
    continent.backgroundTextureName = pScreen->backdrop;
    continent.destinations = dimensionDoorDestinations();
    m_townPortalContinents.push_back(std::move(continent));
    m_townPortalDestinationsLoaded = true;
    return !townPortalDestinations().empty();
}

std::vector<GameplayTownPortalDestination> GameplayUiRuntime::dimensionDoorDestinations() const
{
    std::vector<GameplayTownPortalDestination> destinations;

    if (m_pDataRepository == nullptr || !m_pDataRepository->isBound())
    {
        return destinations;
    }

    // One door per continent (dimension_doors.yml and the worlds' own) on the screen with a place for each; a door
    // into a world this installation or ruleset lacks stays dark.
    const MergedDimensionDoorTable &doorTable = m_pDataRepository->mergedDimensionDoorTable();
    const MergedDimensionDoorScreen *pScreen = doorTable.screen();

    if (pScreen == nullptr)
    {
        return destinations;
    }

    const uint32_t doorCount = uint32_t(pScreen->places.size());

    // The doors take the screen's places in their order (the new-game card order); a dark door keeps its place.
    for (size_t doorIndex = 0; doorIndex < doorTable.doors().size() && doorIndex < doorCount; ++doorIndex)
    {
        const MergedDimensionDoor &door = doorTable.doors()[doorIndex];
        const auto picture = door.pictures.find(doorCount);
        const MergedDimensionDoorLanding &home = door.landings.back();
        const MapStatsEntry *pMap = m_pDataRepository->mapStats().findByFileName(home.mapFileName);

        if (picture == door.pictures.end() || !destinationMapOffered(pMap, m_pAssetFileSystem, m_pDataRepository))
        {
            continue;
        }

        const MergedDimensionDoorPlace &place = pScreen->places[doorIndex];
        const auto toLanding = [](const MergedDimensionDoorLanding &landing)
        {
            GameplayTownPortalDestination::QBitLanding result;
            result.qbit = landing.qbit;
            result.mapName = landing.mapFileName;
            result.x = landing.position ? (*landing.position)[0] : 0;
            result.y = landing.position ? (*landing.position)[1] : 0;
            result.z = landing.position ? (*landing.position)[2] : 0;
            result.directionDegrees = landing.directionDegrees;
            result.useMapStartPosition = !landing.position;
            return result;
        };
        const GameplayTownPortalDestination::QBitLanding homeLanding = toLanding(home);
        GameplayTownPortalDestination destination = {};
        destination.id = DimensionDoorActionPrefix + door.key;
        destination.label = door.label;
        destination.iconTextureName = toLowerCopy(picture->second);
        destination.mapName = pMap->fileName;
        destination.x = homeLanding.x;
        destination.y = homeLanding.y;
        destination.z = homeLanding.z;
        destination.directionDegrees = homeLanding.directionDegrees;
        destination.useMapStartPosition = homeLanding.useMapStartPosition;
        destination.iconX = place.picture[0];
        destination.iconY = place.picture[1];
        destination.iconWidth = uint32_t(place.picture[2]);
        destination.iconHeight = uint32_t(place.picture[3]);
        destination.hitX = place.hover[0];
        destination.hitY = place.hover[1];
        destination.hitWidth = uint32_t(place.hover[2]);
        destination.hitHeight = uint32_t(place.hover[3]);

        if (place.label.has_value())
        {
            destination.nameX = (*place.label)[0];
            destination.nameY = (*place.label)[1];
            destination.nameWidth = uint32_t((*place.label)[2]);
            destination.nameHeight = uint32_t((*place.label)[3]);
        }

        for (size_t index = 0; index + 1 < door.landings.size(); ++index)
        {
            destination.qbitLandings.push_back(toLanding(door.landings[index]));
        }

        destinations.push_back(std::move(destination));
    }

    return destinations;
}

const std::string &GameplayUiRuntime::townPortalBackgroundTextureName() const
{
    static const std::string NoBackground;
    return m_townPortalContinentIndex < m_townPortalContinents.size()
        ? m_townPortalContinents[m_townPortalContinentIndex].backgroundTextureName
        : NoBackground;
}

const std::vector<GameplayTownPortalDestination> &GameplayUiRuntime::townPortalDestinations() const
{
    static const std::vector<GameplayTownPortalDestination> NoDestinations;
    return m_townPortalContinentIndex < m_townPortalContinents.size()
        ? m_townPortalContinents[m_townPortalContinentIndex].destinations
        : NoDestinations;
}

const std::vector<GameplayTownPortalContinent> &GameplayUiRuntime::townPortalContinents() const
{
    return m_townPortalContinents;
}

size_t GameplayUiRuntime::townPortalContinentIndex() const
{
    return m_townPortalContinentIndex;
}

size_t GameplayUiRuntime::townPortalHomeContinentIndex() const
{
    return m_townPortalHomeContinentIndex;
}

const WebOfWorldsTable *GameplayUiRuntime::webOfWorldsTable() const
{
    return m_pDataRepository != nullptr && m_pDataRepository->isBound() ? &m_pDataRepository->webOfWorldsTable()
                                                                        : nullptr;
}

bool GameplayUiRuntime::webOfWorldsPlanetOffered(const WebOfWorldsPlanet &planet) const
{
    return m_pDataRepository != nullptr && m_pDataRepository->isBound()
        && m_pDataRepository->rulesetSupportsWorld(planet.worldId);
}

const std::string &GameplayUiRuntime::webOfWorldsLastPlanetKey() const
{
    return m_webOfWorldsLastPlanetKey;
}

void GameplayUiRuntime::setWebOfWorldsLastPlanetKey(const std::string &key)
{
    m_webOfWorldsLastPlanetKey = key;
}

bool GameplayUiRuntime::loadHudTexture(const std::string &textureName)
{
    if (!canUseBgfxResources())
    {
        return false;
    }

    const bool cacheMiss =
        m_performanceFrameEnabled
        && GameplayHudCommon::findHudTexture(m_hudTextureHandles, m_hudTextureIndexByName, textureName) == nullptr;
    const uint64_t loadBeginTickCount = cacheMiss ? SDL_GetTicksNS() : 0;
    const size_t firstNewTexture = m_hudTextureHandles.size();
    const bool loaded = GameplayHudCommon::loadHudTexture(
        m_pAssetFileSystem,
        m_assetLoadCache,
        textureName,
        m_hudTextureHandles,
        m_hudTextureIndexByName);
    registerHudTextureUvScales(firstNewTexture);

    if (cacheMiss)
    {
        const GameplayHudTextureData *pTexture =
            GameplayHudCommon::findHudTexture(m_hudTextureHandles, m_hudTextureIndexByName, textureName);
        recordPerformanceAssetLoad(
            GameplayUiAssetLoadKind::HudTexture,
            textureName,
            SDL_GetTicksNS() - loadBeginTickCount,
            loaded,
            pTexture != nullptr ? pTexture->physicalWidth : 0,
            pTexture != nullptr ? pTexture->physicalHeight : 0);
    }

    return loaded;
}

bool GameplayUiRuntime::loadItemIconTexture(const std::string &textureName)
{
    if (!canUseBgfxResources())
    {
        return false;
    }

    const bool cacheMiss =
        m_performanceFrameEnabled
        && GameplayHudCommon::findHudTexture(m_hudTextureHandles, m_hudTextureIndexByName, textureName) == nullptr;
    const uint64_t loadBeginTickCount = cacheMiss ? SDL_GetTicksNS() : 0;
    const size_t firstNewTexture = m_hudTextureHandles.size();
    const bool loaded = GameplayHudCommon::loadHudTexture(
        m_pAssetFileSystem,
        m_assetLoadCache,
        textureName,
        m_hudTextureHandles,
        m_hudTextureIndexByName,
        GameplayHudBitmapTransparencyMode::ItemIcon);
    registerHudTextureUvScales(firstNewTexture);

    if (cacheMiss)
    {
        const GameplayHudTextureData *pTexture =
            GameplayHudCommon::findHudTexture(m_hudTextureHandles, m_hudTextureIndexByName, textureName);
        recordPerformanceAssetLoad(
            GameplayUiAssetLoadKind::ItemIcon,
            textureName,
            SDL_GetTicksNS() - loadBeginTickCount,
            loaded,
            pTexture != nullptr ? pTexture->physicalWidth : 0,
            pTexture != nullptr ? pTexture->physicalHeight : 0);
    }

    return loaded;
}

bool GameplayUiRuntime::loadHudFont(const std::string &fontName)
{
    if (!canUseBgfxResources())
    {
        return false;
    }

    const bool cacheMiss =
        m_performanceFrameEnabled && GameplayHudCommon::findHudFont(m_hudFontHandles, fontName) == nullptr;
    const uint64_t loadBeginTickCount = cacheMiss ? SDL_GetTicksNS() : 0;
    const bool loaded = GameplayHudCommon::loadHudFont(m_pAssetFileSystem, fontName, m_hudFontHandles);

    if (cacheMiss)
    {
        const GameplayHudFontData *pFont = GameplayHudCommon::findHudFont(m_hudFontHandles, fontName);
        recordPerformanceAssetLoad(
            GameplayUiAssetLoadKind::HudFont,
            fontName,
            SDL_GetTicksNS() - loadBeginTickCount,
            loaded,
            pFont != nullptr ? pFont->atlasWidth : 0,
            pFont != nullptr ? pFont->atlasHeight : 0);
    }

    return loaded;
}

std::optional<std::vector<uint8_t>> GameplayUiRuntime::loadHudBitmapPixelsBgraCached(
    const std::string &textureName,
    int &width,
    int &height,
    Engine::AssetScaleTier *pLoadedTier)
{
    return GameplayHudCommon::loadHudBitmapPixelsBgraCached(
        m_pAssetFileSystem,
        m_assetLoadCache,
        textureName,
        width,
        height,
        GameplayHudBitmapTransparencyMode::HudColorKey,
        pLoadedTier);
}

std::optional<std::vector<uint8_t>> GameplayUiRuntime::loadItemIconBitmapPixelsBgraCached(
    const std::string &textureName,
    int &width,
    int &height,
    Engine::AssetScaleTier *pLoadedTier)
{
    return GameplayHudCommon::loadHudBitmapPixelsBgraCached(
        m_pAssetFileSystem,
        m_assetLoadCache,
        textureName,
        width,
        height,
        GameplayHudBitmapTransparencyMode::ItemIcon,
        pLoadedTier);
}

std::optional<std::vector<uint8_t>> GameplayUiRuntime::loadSpriteBitmapPixelsBgraCached(
    const std::string &textureName,
    int16_t paletteId,
    int &width,
    int &height,
    Engine::AssetScaleTier *pLoadedTier)
{
    return GameplayHudCommon::loadSpriteBitmapPixelsBgraCached(
        m_pAssetFileSystem,
        m_assetLoadCache,
        textureName,
        paletteId,
        width,
        height,
        m_assetWorldId,
        pLoadedTier);
}

void GameplayUiRuntime::clearHudLayoutRuntimeHeightOverrides()
{
    m_hudLayoutRuntimeWidthOverrides.clear();
    m_hudLayoutRuntimeHeightOverrides.clear();
    m_hudLayoutResolutionCache.clear();
}

void GameplayUiRuntime::setHudScaleFactors(const HudScaleFactors &factors)
{
    if (factors != m_hudScaleFactors)
    {
        m_hudScaleFactors = factors;
        m_hudLayoutResolutionCache.clear();
    }
}

void GameplayUiRuntime::setHudLayoutRuntimeWidthOverride(const std::string &layoutId, float width)
{
    m_hudLayoutRuntimeWidthOverrides[toLowerCopy(layoutId)] = width;
    m_hudLayoutResolutionCache.clear();
}

void GameplayUiRuntime::setHudLayoutRuntimeHeightOverride(const std::string &layoutId, float height)
{
    m_hudLayoutRuntimeHeightOverrides[toLowerCopy(layoutId)] = height;
    m_hudLayoutResolutionCache.clear();
}

const UiLayoutManager::LayoutElement *GameplayUiRuntime::findHudLayoutElement(const std::string &layoutId) const
{
    const std::unordered_map<std::string, const UiLayoutManager::LayoutElement *>::const_iterator cachedIterator =
        m_hudLayoutElementLookupCache.find(layoutId);

    if (cachedIterator != m_hudLayoutElementLookupCache.end())
    {
        return cachedIterator->second;
    }

    const UiLayoutManager::LayoutElement *pElement = m_layoutManager.findElement(layoutId);
    m_hudLayoutElementLookupCache.emplace(layoutId, pElement);
    return pElement;
}

const UiLayoutManager::LayoutElement *GameplayUiRuntime::findStaticHudLayoutElement(const char *pLayoutId) const
{
    const std::unordered_map<const char *, const UiLayoutManager::LayoutElement *>::const_iterator cachedIterator =
        m_staticHudLayoutElementLookupCache.find(pLayoutId);

    if (cachedIterator != m_staticHudLayoutElementLookupCache.end())
    {
        return cachedIterator->second;
    }

    const UiLayoutManager::LayoutElement *pElement = m_layoutManager.findElement(pLayoutId);
    m_staticHudLayoutElementLookupCache.emplace(pLayoutId, pElement);
    return pElement;
}

int GameplayUiRuntime::defaultHudLayoutZIndexForScreen(const std::string &screen) const
{
    return UiLayoutManager::defaultZIndexForScreen(screen);
}

const std::vector<std::string> &GameplayUiRuntime::sortedHudLayoutIdsForScreen(const std::string &screen) const
{
    return m_layoutManager.sortedLayoutIdsForScreenCached(screen);
}

std::optional<GameplayResolvedHudLayoutElement> GameplayUiRuntime::resolveHudLayoutElement(
    const std::string &layoutId,
    int screenWidth,
    int screenHeight,
    float fallbackWidth,
    float fallbackHeight) const
{
    const HudLayoutResolutionCacheView cacheView = {layoutId, screenWidth, screenHeight, fallbackWidth, fallbackHeight};
    const auto cachedIterator = m_hudLayoutResolutionCache.find(cacheView);

    if (cachedIterator != m_hudLayoutResolutionCache.end())
    {
        return cachedIterator->second;
    }

    std::optional<GameplayResolvedHudLayoutElement> resolved =
        GameplayHudCommon::resolveHudLayoutElement(
            m_layoutManager,
            m_hudLayoutRuntimeWidthOverrides,
            m_hudLayoutRuntimeHeightOverrides,
            m_hudScaleFactors,
            layoutId,
            screenWidth,
            screenHeight,
            fallbackWidth,
            fallbackHeight);
    m_hudLayoutResolutionCache.emplace(
        HudLayoutResolutionCacheKey{layoutId, screenWidth, screenHeight, fallbackWidth, fallbackHeight}, resolved);
    return resolved;
}

EventDialogTopicLayout &GameplayUiRuntime::eventDialogTopicLayout()
{
    return m_eventDialogTopicLayout;
}

std::optional<GameplayHudTextureHandle> GameplayUiRuntime::ensureHudTextureLoaded(const std::string &textureName)
{
    if (textureName.empty() || !canUseBgfxResources())
    {
        return std::nullopt;
    }

    const GameplayHudTextureData *pTexture =
        GameplayHudCommon::findHudTexture(m_hudTextureHandles, m_hudTextureIndexByName, textureName);
    if (pTexture == nullptr && loadHudTexture(textureName))
    {
        pTexture = GameplayHudCommon::findHudTexture(m_hudTextureHandles, m_hudTextureIndexByName, textureName);
    }

    if (pTexture == nullptr)
    {
        return std::nullopt;
    }

    GameplayHudTextureHandle result = {};
    result.textureName = pTexture->textureName;
    result.width = pTexture->width;
    result.height = pTexture->height;
    result.textureHandle = pTexture->textureHandle;
    return result;
}

std::optional<GameplayHudTextureHandle> GameplayUiRuntime::ensureItemIconTextureLoaded(const std::string &textureName)
{
    if (textureName.empty() || !canUseBgfxResources())
    {
        return std::nullopt;
    }

    const GameplayHudTextureData *pTexture =
        GameplayHudCommon::findHudTexture(m_hudTextureHandles, m_hudTextureIndexByName, textureName);
    if (pTexture == nullptr && loadItemIconTexture(textureName))
    {
        pTexture = GameplayHudCommon::findHudTexture(m_hudTextureHandles, m_hudTextureIndexByName, textureName);
    }

    if (pTexture == nullptr)
    {
        return std::nullopt;
    }

    GameplayHudTextureHandle result = {};
    result.textureName = pTexture->textureName;
    result.width = pTexture->width;
    result.height = pTexture->height;
    result.textureHandle = pTexture->textureHandle;
    return result;
}

std::optional<std::string> GameplayUiRuntime::iconAnimationFrameTextureName(
    const std::string &animationName,
    std::optional<uint32_t> elapsedTicks) const
{
    if (m_pDataRepository == nullptr || animationName.empty())
    {
        return std::nullopt;
    }

    const std::optional<size_t> animationId = m_pDataRepository->iconFrameTable().findAnimationIdByName(animationName);

    if (!animationId)
    {
        return std::nullopt;
    }

    const IconFrameEntry *pFrame = m_pDataRepository->iconFrameTable().getFrame(
        *animationId, elapsedTicks ? *elapsedTicks : currentAnimationTicks());

    if (pFrame == nullptr || pFrame->textureName.empty())
    {
        return std::nullopt;
    }

    return pFrame->textureName;
}

std::optional<std::string> GameplayUiRuntime::movementIconAnimationFrameTextureName(
    const std::string &animationName,
    bool active)
{
    const uint32_t nowTicks = currentAnimationTicks();
    GameplayHudLoopingAnimationState &state = m_movementIconAnimationStates[animationName];

    if (!state.initialized)
    {
        state.initialized = true;
        state.lastSourceTicks = nowTicks;
    }

    if (active && state.advancing)
    {
        state.accumulatedSourceTicks += nowTicks - state.lastSourceTicks;
    }

    state.advancing = active;
    state.lastSourceTicks = nowTicks;

    // OE UIGame: "Flight / water walk animation is purposefully slowed down compared to what's in the data files."
    return iconAnimationFrameTextureName(
        animationName, uint32_t(uint64_t(state.accumulatedSourceTicks) * 50 / 128));
}

GameplayHudBatchQuad gameplayHudPaletteQuad(
    const GameplayHudPaletteColor &color, float x, float y, float width, float height)
{
    GameplayHudBatchQuad quad;
    quad.textureHandle = color.textureHandle;
    quad.x = x;
    quad.y = y;
    quad.width = width;
    quad.height = height;
    quad.u0 = color.u;
    quad.u1 = color.u;
    quad.v0 = color.v;
    quad.v1 = color.v;
    return quad;
}

std::optional<GameplayHudPaletteColor> GameplayUiRuntime::ensureHudPaletteColor(uint32_t abgrColor)
{
    constexpr uint16_t PaletteSize = 64;
    auto slot = m_hudPaletteSlotByColor.find(abgrColor);

    if (slot == m_hudPaletteSlotByColor.end())
    {
        if (m_hudPaletteSlotByColor.size() >= size_t(PaletteSize) * PaletteSize)
        {
            return std::nullopt;
        }

        if (!bgfx::isValid(m_hudPaletteTextureHandle))
        {
            m_hudPaletteTextureHandle = bgfx::createTexture2D(PaletteSize, PaletteSize, false, 1,
                bgraTextureUploadFormat(), BGFX_SAMPLER_U_CLAMP | BGFX_SAMPLER_V_CLAMP);

            if (!bgfx::isValid(m_hudPaletteTextureHandle))
            {
                return std::nullopt;
            }
        }

        const uint16_t index = uint16_t(m_hudPaletteSlotByColor.size());
        const std::array<uint8_t, 4> pixel = {
            uint8_t((abgrColor >> 16) & 0xffu),
            uint8_t((abgrColor >> 8) & 0xffu),
            uint8_t(abgrColor & 0xffu),
            uint8_t((abgrColor >> 24) & 0xffu)
        };
        bgfx::updateTexture2D(m_hudPaletteTextureHandle, 0, 0, index % PaletteSize, index / PaletteSize, 1, 1,
            copyBgraTextureUploadMemory(pixel.data(), uint32_t(pixel.size())));
        slot = m_hudPaletteSlotByColor.emplace(abgrColor, index).first;
    }

    // The texel centre: every sample of a quad with constant UVs reads only this colour, whatever the filtering.
    GameplayHudPaletteColor color;
    color.textureHandle = m_hudPaletteTextureHandle;
    color.u = (float(slot->second % PaletteSize) + 0.5f) / PaletteSize;
    color.v = (float(slot->second / PaletteSize) + 0.5f) / PaletteSize;
    return color;
}

std::optional<GameplayHudTextureHandle> GameplayUiRuntime::ensureSolidHudTextureLoaded(
    const std::string &textureName,
    uint32_t abgrColor)
{
    if (textureName.empty())
    {
        return std::nullopt;
    }

    const std::string cacheTextureName =
        toLowerCopy(textureName)
        + "_"
        + std::to_string((abgrColor >> 24) & 0xffu)
        + "_"
        + std::to_string((abgrColor >> 16) & 0xffu)
        + "_"
        + std::to_string((abgrColor >> 8) & 0xffu)
        + "_"
        + std::to_string(abgrColor & 0xffu);
    const auto existingIterator = m_hudTextureIndexByName.find(cacheTextureName);

    if (existingIterator != m_hudTextureIndexByName.end() && existingIterator->second < m_hudTextureHandles.size())
    {
        const GameplayHudTextureData &existing = m_hudTextureHandles[existingIterator->second];
        GameplayHudTextureHandle result = {};
        result.textureName = existing.textureName;
        result.width = existing.width;
        result.height = existing.height;
        result.textureHandle = existing.textureHandle;
        return result;
    }

    const uint64_t loadBeginTickCount = m_performanceFrameEnabled ? SDL_GetTicksNS() : 0;

    const std::array<uint8_t, 4> pixel = {
        static_cast<uint8_t>((abgrColor >> 16) & 0xffu),
        static_cast<uint8_t>((abgrColor >> 8) & 0xffu),
        static_cast<uint8_t>(abgrColor & 0xffu),
        static_cast<uint8_t>((abgrColor >> 24) & 0xffu)
    };

    GameplayHudTextureData textureHandle = {};
    textureHandle.textureName = cacheTextureName;
    textureHandle.width = 1;
    textureHandle.height = 1;
    textureHandle.physicalWidth = 1;
    textureHandle.physicalHeight = 1;
    textureHandle.bgraPixels.assign(pixel.begin(), pixel.end());
    textureHandle.textureHandle = createBgraTexture2D(
        1,
        1,
        pixel.data(),
        uint32_t(pixel.size()),
        TextureFilterProfile::Ui,
        BGFX_SAMPLER_U_CLAMP | BGFX_SAMPLER_V_CLAMP);

    if (!bgfx::isValid(textureHandle.textureHandle))
    {
        if (m_performanceFrameEnabled)
        {
            recordPerformanceAssetLoad(
                GameplayUiAssetLoadKind::SolidTexture,
                cacheTextureName,
                SDL_GetTicksNS() - loadBeginTickCount,
                false,
                1,
                1,
                true,
                abgrColor);
        }

        return std::nullopt;
    }

    const size_t index = m_hudTextureHandles.size();
    m_hudTextureHandles.push_back(std::move(textureHandle));
    m_hudTextureIndexByName[m_hudTextureHandles.back().textureName] = index;
    // On the HUD the colour draws from the shared palette (with the palette full, from this texture).
    m_hudDrawTextures[m_hudTextureHandles.back().textureHandle.idx].paletteColor = ensureHudPaletteColor(abgrColor);

    GameplayHudTextureHandle result = {};
    result.textureName = m_hudTextureHandles.back().textureName;
    result.width = m_hudTextureHandles.back().width;
    result.height = m_hudTextureHandles.back().height;
    result.textureHandle = m_hudTextureHandles.back().textureHandle;

    if (m_performanceFrameEnabled)
    {
        recordPerformanceAssetLoad(
            GameplayUiAssetLoadKind::SolidTexture,
            cacheTextureName,
            SDL_GetTicksNS() - loadBeginTickCount,
            true,
            1,
            1,
            true,
            abgrColor);
    }

    return result;
}

std::optional<GameplayHudTextureHandle> GameplayUiRuntime::ensureDynamicHudTexture(
    const std::string &textureName,
    int width,
    int height,
    const std::vector<uint8_t> &bgraPixels)
{
    const GameplayHudTextureData *pExistingTexture =
        m_performanceFrameEnabled
            ? GameplayHudCommon::findHudTexture(m_hudTextureHandles, m_hudTextureIndexByName, textureName)
            : nullptr;
    const bool createsResource =
        m_performanceFrameEnabled
        && (pExistingTexture == nullptr
            || pExistingTexture->physicalWidth != width
            || pExistingTexture->physicalHeight != height);
    const uint64_t loadBeginTickCount = createsResource ? SDL_GetTicksNS() : 0;
    const std::optional<GameplayHudTextureHandle> result = GameplayHudCommon::ensureDynamicHudTexture(
        textureName,
        width,
        height,
        bgraPixels,
        m_hudTextureHandles,
        m_hudTextureIndexByName);

    if (createsResource)
    {
        recordPerformanceAssetLoad(
            GameplayUiAssetLoadKind::DynamicTexture,
            textureName,
            SDL_GetTicksNS() - loadBeginTickCount,
            result.has_value(),
            width,
            height);
    }

    return result;
}

std::optional<GameplayHudTextureHandle> GameplayUiRuntime::findCachedDynamicHudTexture(
    const std::string &textureName,
    const std::string &contentSignature) const
{
    auto signatureIterator = m_dynamicHudTextureContentSignatures.find(textureName);
    if (signatureIterator == m_dynamicHudTextureContentSignatures.end())
    {
        signatureIterator = m_dynamicHudTextureContentSignatures.find(toLowerCopy(textureName));
    }

    if (signatureIterator == m_dynamicHudTextureContentSignatures.end()
        || signatureIterator->second != contentSignature)
    {
        return std::nullopt;
    }

    const GameplayHudTextureData *pTexture = GameplayHudCommon::findHudTexture(
        m_hudTextureHandles,
        m_hudTextureIndexByName,
        textureName);

    if (pTexture == nullptr || !bgfx::isValid(pTexture->textureHandle))
    {
        return std::nullopt;
    }

    return GameplayHudTextureHandle{
        .textureName = pTexture->textureName,
        .width = pTexture->width,
        .height = pTexture->height,
        .textureHandle = pTexture->textureHandle,
    };
}

void GameplayUiRuntime::setDynamicHudTextureContentSignature(
    const std::string &textureName,
    const std::string &contentSignature)
{
    m_dynamicHudTextureContentSignatures[toLowerCopy(textureName)] = contentSignature;
}

const std::vector<uint8_t> *GameplayUiRuntime::hudTexturePixels(
    const std::string &textureName,
    int &width,
    int &height)
{
    const std::optional<GameplayHudTextureHandle> texture = ensureHudTextureLoaded(textureName);

    if (!texture)
    {
        width = 0;
        height = 0;
        return nullptr;
    }

    const auto textureIt = m_hudTextureIndexByName.find(toLowerCopy(textureName));

    if (textureIt == m_hudTextureIndexByName.end() || textureIt->second >= m_hudTextureHandles.size())
    {
        width = 0;
        height = 0;
        return nullptr;
    }

    const GameplayHudTextureData &sourceTexture = m_hudTextureHandles[textureIt->second];
    width = sourceTexture.physicalWidth;
    height = sourceTexture.physicalHeight;
    return &GameplayHudCommon::hudTexturePixels(sourceTexture);
}

bool GameplayUiRuntime::ensureHudTextureDimensions(const std::string &textureName, int &width, int &height)
{
    if (!canUseBgfxResources() && m_pAssetFileSystem != nullptr)
    {
        // Only input needing an icon's bounds reads its header, once per asset context, including missing art.
        const uint64_t generation = m_pAssetFileSystem->contentGeneration();
        if (m_assetLoadCache.headlessHudIconGeneration != generation)
        {
            m_assetLoadCache.headlessHudIconSizes.clear();
            m_assetLoadCache.directoryAssetPathsByPath.clear();
            m_assetLoadCache.assetPathByKey.clear();
            m_assetLoadCache.headlessHudIconGeneration = generation;
        }
        auto [entry, inserted] = m_assetLoadCache.headlessHudIconSizes.try_emplace(textureName);
        if (inserted)
        {
            const size_t slash = textureName.find_last_of('/');
            const std::string directory = slash == std::string::npos ? "Data/icons" : textureName.substr(0, slash);
            const std::string name = slash == std::string::npos ? textureName : textureName.substr(slash + 1);
            const std::optional<std::string> path = Engine::findCookedOrImageAssetPath(*m_pAssetFileSystem,
                directory, name, m_assetLoadCache.directoryAssetPathsByPath, m_assetLoadCache.assetPathByKey);
            if (path)
            {
                if (const std::optional<Engine::ImageDimensions> size =
                        Engine::loadImageDimensions(*m_pAssetFileSystem, *path))
                {
                    const Engine::AssetScaleTier tier = Engine::assetScaleTierFromResolvedPath(*path);
                    entry->second = {Engine::scalePhysicalPixelsToLogical(size->width, tier),
                        Engine::scalePhysicalPixelsToLogical(size->height, tier)};
                }
            }
        }
        width = entry->second[0];
        height = entry->second[1];
        return width > 0 && height > 0;
    }
    const std::optional<GameplayHudTextureHandle> texture = ensureHudTextureLoaded(textureName);

    if (!texture)
    {
        width = 0;
        height = 0;
        return false;
    }

    width = texture->width;
    height = texture->height;
    return true;
}

bool GameplayUiRuntime::ensureItemIconTextureDimensions(const std::string &textureName, int &width, int &height)
{
    const std::optional<GameplayHudTextureHandle> texture = ensureItemIconTextureLoaded(textureName);

    if (!texture)
    {
        width = 0;
        height = 0;
        return false;
    }

    width = texture->width;
    height = texture->height;
    return true;
}

bool GameplayUiRuntime::tryGetOpaqueHudTextureBounds(
    const std::string &textureName,
    int &width,
    int &height,
    int &opaqueMinX,
    int &opaqueMinY,
    int &opaqueMaxX,
    int &opaqueMaxY)
{
    const std::optional<GameplayHudTextureHandle> texture = ensureHudTextureLoaded(textureName);

    if (!texture)
    {
        width = 0;
        height = 0;
        opaqueMinX = -1;
        opaqueMinY = -1;
        opaqueMaxX = -1;
        opaqueMaxY = -1;
        return false;
    }

    const GameplayHudTextureData *pTexture =
        GameplayHudCommon::findHudTexture(m_hudTextureHandles, m_hudTextureIndexByName, textureName);

    if (pTexture == nullptr)
    {
        return false;
    }

    return GameplayHudCommon::tryGetOpaqueHudTextureBounds(
        *pTexture,
        pTexture->assetScaleTier,
        width,
        height,
        opaqueMinX,
        opaqueMinY,
        opaqueMaxX,
        opaqueMaxY);
}

std::optional<GameplayHudFontHandle> GameplayUiRuntime::findHudFont(const std::string &fontName)
{
    if (fontName.empty() || !loadHudFont(fontName))
    {
        return std::nullopt;
    }

    const GameplayHudFontData *pFont = GameplayHudCommon::findHudFont(m_hudFontHandles, fontName);

    if (pFont == nullptr)
    {
        return std::nullopt;
    }

    GameplayHudFontHandle result = {};
    result.fontName = pFont->fontName;
    result.fontHeight = pFont->fontHeight;
    result.mainTextureHandle = pFont->mainTextureHandle;
    result.shadowTextureHandle = pFont->shadowTextureHandle;
    return result;
}

std::optional<GameplayHudFontHandle> GameplayUiRuntime::findHudFont(const std::string &fontName, int pixelHeight)
{
    if (pixelHeight <= 0)
    {
        return findHudFont(fontName);
    }

    if (fontName.empty() || !canUseBgfxResources() || m_pAssetFileSystem == nullptr)
    {
        return std::nullopt;
    }

    const GameplayHudFontData *pFont = SharedFontCache::find(fontName, pixelHeight);

    if (pFont == nullptr)
    {
        SharedFontCache::ensure(*m_pAssetFileSystem, {{fontName, pixelHeight}});
        pFont = SharedFontCache::find(fontName, pixelHeight);
    }

    if (pFont == nullptr)
    {
        return std::nullopt;
    }

    GameplayHudFontHandle result = {};
    result.fontName = pFont->fontName;
    result.pixelHeight = pixelHeight;
    result.fontHeight = pFont->fontHeight;
    result.mainTextureHandle = pFont->mainTextureHandle;
    result.shadowTextureHandle = pFont->shadowTextureHandle;
    return result;
}

const GameplayHudFontData *GameplayUiRuntime::hudFontData(const GameplayHudFontHandle &font) const
{
    return font.pixelHeight > 0
        ? SharedFontCache::find(font.fontName, font.pixelHeight)
        : GameplayHudCommon::findHudFont(m_hudFontHandles, font.fontName);
}

float GameplayUiRuntime::measureHudTextWidth(const GameplayHudFontHandle &font, const std::string &text) const
{
    const GameplayHudFontData *pFont = hudFontData(font);
    return pFont != nullptr ? GameplayHudCommon::measureHudTextWidth(*pFont, text) : 0.0f;
}

std::vector<std::string> GameplayUiRuntime::wrapHudTextToWidth(
    const GameplayHudFontHandle &font,
    const std::string &text,
    float maxWidth) const
{
    const GameplayHudFontData *pFont = hudFontData(font);
    return pFont != nullptr ? GameplayHudCommon::wrapHudTextToWidth(*pFont, text, maxWidth)
                            : std::vector<std::string>{text};
}

bgfx::TextureHandle GameplayUiRuntime::ensureHudTextureColor(
    const GameplayHudTextureHandle &texture,
    uint32_t colorAbgr)
{
    const GameplayHudTextureData *pTexture =
        GameplayHudCommon::findHudTexture(m_hudTextureHandles, m_hudTextureIndexByName, texture.textureName);

    if (pTexture == nullptr)
    {
        bgfx::TextureHandle invalidHandle = BGFX_INVALID_HANDLE;
        return invalidHandle;
    }

    const bool cacheMiss =
        m_performanceFrameEnabled
        && std::none_of(
            m_hudTextureColorTextureHandles.begin(),
            m_hudTextureColorTextureHandles.end(),
            [&texture, colorAbgr](const GameplayHudTextureColorTextureData &entry)
            {
                return entry.textureName == texture.textureName
                    && entry.colorAbgr == colorAbgr
                    && entry.colorMode == GameplayHudTextureColorMode::Solid;
            });
    const uint64_t loadBeginTickCount = cacheMiss ? SDL_GetTicksNS() : 0;
    const bgfx::TextureHandle result =
        GameplayHudCommon::ensureHudTextureColor(*pTexture, colorAbgr, m_hudTextureColorTextureHandles);

    if (cacheMiss)
    {
        recordPerformanceAssetLoad(
            GameplayUiAssetLoadKind::HudTextureColor,
            texture.textureName,
            SDL_GetTicksNS() - loadBeginTickCount,
            bgfx::isValid(result),
            pTexture->physicalWidth,
            pTexture->physicalHeight,
            true,
            colorAbgr);
    }

    return result;
}

bgfx::TextureHandle GameplayUiRuntime::ensureHudTextureColorModulated(
    const GameplayHudTextureHandle &texture,
    uint32_t colorAbgr)
{
    const GameplayHudTextureData *pTexture =
        GameplayHudCommon::findHudTexture(m_hudTextureHandles, m_hudTextureIndexByName, texture.textureName);

    if (pTexture == nullptr)
    {
        return BGFX_INVALID_HANDLE;
    }

    const bool cacheMiss =
        m_performanceFrameEnabled
        && std::none_of(
            m_hudTextureColorTextureHandles.begin(),
            m_hudTextureColorTextureHandles.end(),
            [&texture, colorAbgr](const GameplayHudTextureColorTextureData &entry)
            {
                return entry.textureName == texture.textureName
                    && entry.colorAbgr == colorAbgr
                    && entry.colorMode == GameplayHudTextureColorMode::Modulated;
            });
    const uint64_t loadBeginTickCount = cacheMiss ? SDL_GetTicksNS() : 0;
    const bgfx::TextureHandle result = GameplayHudCommon::ensureHudTextureColorModulated(
        *pTexture,
        colorAbgr,
        m_hudTextureColorTextureHandles);

    if (cacheMiss)
    {
        recordPerformanceAssetLoad(
            GameplayUiAssetLoadKind::HudTextureColorModulated,
            texture.textureName,
            SDL_GetTicksNS() - loadBeginTickCount,
            bgfx::isValid(result),
            pTexture->physicalWidth,
            pTexture->physicalHeight,
            true,
            colorAbgr);
    }

    return result;
}

GameplayHudFontLayer GameplayUiRuntime::hudFontMainLayer(const GameplayHudFontHandle &font, uint32_t colorAbgr) const
{
    const GameplayHudFontData *pFont = hudFontData(font);
    return pFont != nullptr ? GameplayHudCommon::hudFontMainLayer(*pFont, colorAbgr) : GameplayHudFontLayer();
}

void GameplayUiRuntime::addRenderedInspectableHudItem(const GameplayRenderedInspectableHudItem &item)
{
    m_renderedInspectableHudItems.push_back(item);
    m_renderedInspectableHudItems.back().gamepadTarget = !m_gamepadTargetRecordingSuppressed;
}

bool GameplayUiRuntime::isOpaqueHudPixelAtPoint(const GameplayRenderedInspectableHudItem &item, float x, float y)
{
    if (item.textureName.empty()
        || item.width <= 0.0f
        || item.height <= 0.0f
        || x < item.x
        || x >= item.x + item.width
        || y < item.y
        || y >= item.y + item.height)
    {
        return false;
    }

    std::string cacheKey = item.textureName;
    cacheKey += item.textureUsesItemIconTransparency ? "|icon" : "|hud";
    auto cached = m_hudHitPixelsByKey.find(cacheKey);

    if (cached == m_hudHitPixelsByKey.end())
    {
        HudHitPixels entry;
        int decodedWidth = 0;
        int decodedHeight = 0;
        std::optional<std::vector<uint8_t>> decodedPixels =
            GameplayHudCommon::loadHudBitmapPixelsBgraCached(
                m_pAssetFileSystem,
                m_assetLoadCache,
                item.textureName,
                decodedWidth,
                decodedHeight,
                item.textureUsesItemIconTransparency
                    ? GameplayHudBitmapTransparencyMode::ItemIcon
                    : GameplayHudBitmapTransparencyMode::HudColorKey);

        if (decodedPixels)
        {
            entry.found = true;
            entry.width = decodedWidth;
            entry.height = decodedHeight;
            entry.opaque = opacityOfBgraPixels(*decodedPixels);
        }
        // Cooked-only art (Obsidian, cook_ui_textures.py) has no image to decode: use the loaded texture's pixels.
        else if (!item.textureUsesItemIconTransparency && ensureHudTextureLoaded(item.textureName))
        {
            const GameplayHudTextureData *pTexture =
                GameplayHudCommon::findHudTexture(m_hudTextureHandles, m_hudTextureIndexByName, item.textureName);

            if (pTexture != nullptr
                && (pTexture->cookedSource != nullptr || pTexture->pCookedAssetFileSystem != nullptr))
            {
                entry.found = true;
                entry.width = pTexture->physicalWidth;
                entry.height = pTexture->physicalHeight;
                entry.opaque = opacityOfBgraPixels(GameplayHudCommon::hudTexturePixels(*pTexture));
            }
        }

        cached = m_hudHitPixelsByKey.emplace(std::move(cacheKey), std::move(entry)).first;
    }

    const int textureWidth = cached->second.width;
    const int textureHeight = cached->second.height;
    const std::vector<uint8_t> *pOpaque = cached->second.found ? &cached->second.opaque : nullptr;

    if (pOpaque == nullptr || textureWidth <= 0 || textureHeight <= 0)
    {
        return true;
    }

    float normalizedX = std::clamp((x - item.x) / item.width, 0.0f, 0.999999f);
    float normalizedY = std::clamp((y - item.y) / item.height, 0.0f, 0.999999f);

    if (item.rotatedCounterClockwise)
    {
        const float rotatedX = std::clamp(1.0f - ((y - item.y) / item.height), 0.0f, 0.999999f);
        const float rotatedY = normalizedX;
        normalizedX = rotatedX;
        normalizedY = rotatedY;
    }

    const int pixelX = std::clamp(int(normalizedX * textureWidth), 0, textureWidth - 1);
    const int pixelY = std::clamp(int(normalizedY * textureHeight), 0, textureHeight - 1);
    const size_t pixelIndex = size_t(pixelY) * size_t(textureWidth) + size_t(pixelX);

    if (pixelIndex >= pOpaque->size())
    {
        return false;
    }

    return (*pOpaque)[pixelIndex] != 0;
}

std::vector<uint8_t> GameplayUiRuntime::opacityOfBgraPixels(const std::vector<uint8_t> &pixels)
{
    std::vector<uint8_t> opaque(pixels.size() / 4);

    for (size_t index = 0; index < opaque.size(); ++index)
    {
        opaque[index] = pixels[index * 4 + 3] > 0 ? 1 : 0;
    }

    return opaque;
}

void GameplayUiRuntime::releaseHudGpuResources(bool destroyBgfxResources)
{
    // Collected quads name textures that are about to go: the frame's HUD is dropped, not drawn with other art.
    m_hudDrawList.clear();
    for (bgfx::UniformHandle &uniform : m_previewUniforms)
    {
        if (destroyBgfxResources && bgfx::isValid(uniform))
        {
            bgfx::destroy(uniform);
        }
        uniform = BGFX_INVALID_HANDLE;
    }
    if (destroyBgfxResources)
    {
        clearHudResources();
        return;
    }

    for (GameplayHudTextureData &textureHandle : m_hudTextureHandles)
    {
        textureHandle.textureHandle = BGFX_INVALID_HANDLE;
    }

    for (GameplayHudFontData &fontHandle : m_hudFontHandles)
    {
        fontHandle.mainTextureHandle = BGFX_INVALID_HANDLE;
        fontHandle.shadowTextureHandle = BGFX_INVALID_HANDLE;
        fontHandle.tintTextureHandle = BGFX_INVALID_HANDLE;
    }

    for (GameplayHudTextureColorTextureData &textureHandle : m_hudTextureColorTextureHandles)
    {
        textureHandle.textureHandle = BGFX_INVALID_HANDLE;
    }

    m_hudTextureHandles.clear();
    m_hudDrawTextures.clear();
    m_hudTextureIndexByName.clear();
    m_missingPortraitFrames.clear();
    m_hudFontHandles.clear();
    m_hudTextureColorTextureHandles.clear();
    m_hudPaletteTextureHandle = BGFX_INVALID_HANDLE;
    m_hudPaletteSlotByColor.clear();
}

void GameplayUiRuntime::bindHudRenderBackend(const GameplayHudRenderBackend &backend)
{
    m_hudRenderBackend = backend;
}

void GameplayUiRuntime::bindSpriteAtlasCache(SpriteAtlasCache &cache)
{
    m_pSpriteAtlasCache = &cache;
}

uint32_t GameplayUiRuntime::actorInspectAnimationTicks(bool visible, uint32_t nowTicks)
{
    return m_actorInspectClock.update(visible, nowTicks);
}

void GameplayUiRuntime::bindActorModelPreview(ActorModelPreview &preview)
{
    m_pActorModelPreview = &preview;
}

void GameplayUiRuntime::bindActorTalkPortrait(ActorModelPreview &preview)
{
    m_pActorTalkPortrait = &preview;
}

bool GameplayUiRuntime::renderTalkPortrait(const IGameplayWorldRuntime &world, const Mm9DialogueSpeaker &speaker,
    const GameplayResolvedHudLayoutElement &rect, bool round)
{
    if (!hasHudRenderResources() || m_pActorTalkPortrait == nullptr || m_pAssetFileSystem == nullptr || !speaker)
    {
        return false;
    }
    // On the real clock; the portrait limits each step to a quarter second.
    const float pixelSize = std::max(rect.width, rect.height);
    const bgfx::TextureHandle portrait = speaker.actorIndex
        ? m_pActorTalkPortrait->render(world, *speaker.actorIndex, pixelSize, currentAnimationTicks(),
            *m_pAssetFileSystem)
        : m_pActorTalkPortrait->renderDecoration(*speaker.decorationKey, pixelSize, *m_pAssetFileSystem);
    if (!bgfx::isValid(portrait))
    {
        return false;
    }
    // The square portrait cropped to the rectangle's shape about its centre.
    const float aspect = rect.width / std::max(1.0f, rect.height);
    const float uInset = aspect < 1.0f ? (1.0f - aspect) * 0.5f : 0.0f;
    const float vInset = aspect > 1.0f ? (1.0f - 1.0f / aspect) * 0.5f : 0.0f;
    const bool bottomUp = bgfx::getCaps()->originBottomLeft;
    const float v0 = bottomUp ? 1.0f - vInset : vInset;
    const float v1 = bottomUp ? vInset : 1.0f - vInset;
    if (round)
    {
        submitHudTexturedEllipse(portrait, rect.x, rect.y, rect.width, rect.height, uInset, v0, 1.0f - uInset, v1);
    }
    else
    {
        submitHudTexturedQuad(portrait, rect.x, rect.y, rect.width, rect.height, uInset, v0, 1.0f - uInset, v1,
            TextureFilterProfile::UiIllustration);
    }
    return true;
}

void GameplayUiRuntime::renderActorInspectPreview(const IGameplayWorldRuntime &world, size_t actorIndex,
    uint32_t animationTicks, const std::string &name, int16_t paletteId, const GameplayResolvedHudLayoutElement &rect,
    float scale, int yOffset)
{
    if (!hasHudRenderResources())
    {
        return;
    }
    if (m_pActorModelPreview != nullptr && m_pAssetFileSystem != nullptr)
    {
        const bgfx::TextureHandle portrait =
            m_pActorModelPreview->render(world, actorIndex, rect.width, animationTicks, *m_pAssetFileSystem);
        if (bgfx::isValid(portrait))
        {
            const bool bottomUp = bgfx::getCaps()->originBottomLeft;
            submitHudTexturedQuad(portrait, rect.x, rect.y, rect.width, rect.width, 0.0f, bottomUp ? 1.0f : 0.0f,
                1.0f, bottomUp ? 0.0f : 1.0f, TextureFilterProfile::UiIllustration);
            return;
        }
    }
    if (m_pAssetFileSystem == nullptr || name.empty())
    {
        return;
    }
    SpriteBillboardTexture texture;
    if (Engine::parseSpriteAtlasReference(name))
    {
        if (m_pSpriteAtlasCache == nullptr
            || !m_pSpriteAtlasCache->load(*m_pAssetFileSystem, name, paletteId, texture))
        {
            return;
        }
    }
    else
    {
        int width = 0;
        int height = 0;
        Engine::AssetScaleTier loadedTier = Engine::AssetScaleTier::X1;
        const std::optional<std::vector<uint8_t>> pixels =
            loadSpriteBitmapPixelsBgraCached(name, paletteId, width, height, &loadedTier);
        if (!pixels || width <= 0 || height <= 0)
        {
            return;
        }
        const std::optional<GameplayHudTextureHandle> bitmap = ensureDynamicHudTexture(
            "__actor_inspect_preview_" + name + "_" + std::to_string(paletteId), width, height, *pixels);
        if (!bitmap)
        {
            return;
        }
        texture.textureHandle = bitmap->textureHandle;
        texture.width = Engine::scalePhysicalPixelsToLogical(width, loadedTier);
        texture.height = Engine::scalePhysicalPixelsToLogical(height, loadedTier);
        texture.canvasWidth = texture.width;
        texture.canvasHeight = texture.height;
    }
    const HudSpritePreviewQuad quad = actorInspectSpriteQuad(rect.x, rect.y, rect.width, scale,
        texture.width, texture.height, texture.offsetX, texture.offsetY, texture.canvasHeight, yOffset);
    if (quad.width <= 0 || quad.height <= 0)
    {
        return;
    }
    if (!texture.atlas)
    {
        submitHudTexturedQuad(texture.textureHandle, quad.x, quad.y, quad.width, quad.height,
            quad.u0, quad.v0, quad.u1, quad.v1, TextureFilterProfile::Billboard);
        return;
    }
    bgfx::VertexLayout layout;
    layout.begin().add(bgfx::Attrib::Position, 3, bgfx::AttribType::Float)
        .add(bgfx::Attrib::TexCoord0, 2, bgfx::AttribType::Float)
        .add(bgfx::Attrib::Color0, 4, bgfx::AttribType::Uint8, true).end();
    bgfx::TransientVertexBuffer vertices = {};
    bgfx::TransientIndexBuffer indices = {};
    if (!bgfx::allocTransientBuffers(&vertices, layout, 4, &indices, 6))
    {
        return;
    }
    struct Vertex { float x; float y; float z; float u; float v; uint32_t color; };
    Vertex *pVertices = reinterpret_cast<Vertex *>(vertices.data);
    pVertices[0] = {quad.x, quad.y, 0, quad.u0, quad.v0, 0xffffffffu};
    pVertices[1] = {quad.x + quad.width, quad.y, 0, quad.u1, quad.v0, 0xffffffffu};
    pVertices[2] = {quad.x + quad.width, quad.y + quad.height, 0, quad.u1, quad.v1, 0xffffffffu};
    pVertices[3] = {quad.x, quad.y + quad.height, 0, quad.u0, quad.v1, 0xffffffffu};
    const std::array<uint16_t, 6> corners = {{0, 1, 2, 0, 2, 3}};
    std::copy(corners.begin(), corners.end(), reinterpret_cast<uint16_t *>(indices.data));
    constexpr std::array<const char *, 6> names = {{"u_billboardAmbient", "u_billboardOverrideColor",
        "u_billboardOutlineParams", "u_fogColor", "u_fogDensities", "u_fogDistances"}};
    const float clear[4] = {0, 0, 0, 0};
    const float distances[4] = {1, 2, 3, 0};
    for (size_t i = 0; i < names.size(); ++i)
    {
        if (!bgfx::isValid(m_previewUniforms[i]))
        {
            m_previewUniforms[i] = bgfx::createUniform(names[i], bgfx::UniformType::Vec4);
        }
        bgfx::setUniform(m_previewUniforms[i], i == names.size() - 1 ? distances : clear);
    }
    // This sprite draws with the palette program, not through the draw list: what the list holds comes first.
    flushHudDrawList();
    float model[16] = {};
    bx::mtxIdentity(model);
    bgfx::setTransform(model);
    bgfx::setVertexBuffer(0, &vertices);
    bgfx::setIndexBuffer(&indices);
    bindTexture(0, m_hudRenderBackend.textureSamplerHandle, texture.textureHandle,
        TextureFilterProfile::Billboard, BGFX_SAMPLER_U_CLAMP | BGFX_SAMPLER_V_CLAMP);
    bgfx::setState(BGFX_STATE_WRITE_RGB | BGFX_STATE_WRITE_A | BGFX_STATE_BLEND_ALPHA);
    bgfx::submit(m_hudRenderBackend.viewId, m_pSpriteAtlasCache->bind(texture, BGFX_INVALID_HANDLE));
}

void GameplayUiRuntime::clearHudRenderBackend()
{
    m_hudRenderBackend = {};
}

bool GameplayUiRuntime::hasHudRenderResources() const
{
    return bgfx::isValid(m_hudRenderBackend.drawListProgramHandle)
        && bgfx::isValid(m_hudRenderBackend.texturedProgramHandle)
        && bgfx::isValid(m_hudRenderBackend.tintedProgramHandle)
        && bgfx::isValid(m_hudRenderBackend.tintUniformHandle)
        && bgfx::isValid(m_hudRenderBackend.textureSamplerHandle);
}

void GameplayUiRuntime::prepareHudView(int width, int height) const
{
    if (!hasHudRenderResources() || width <= 0 || height <= 0)
    {
        return;
    }

    float projectionMatrix[16] = {};
    bx::mtxOrtho(
        projectionMatrix,
        0.0f,
        static_cast<float>(width),
        static_cast<float>(height),
        0.0f,
        0.0f,
        1000.0f,
        0.0f,
        bgfx::getCaps()->homogeneousDepth);
    bgfx::setViewRect(m_hudRenderBackend.viewId, 0, 0, static_cast<uint16_t>(width), static_cast<uint16_t>(height));
    bgfx::setViewMode(m_hudRenderBackend.viewId, bgfx::ViewMode::Sequential);
    bgfx::setViewTransform(m_hudRenderBackend.viewId, nullptr, projectionMatrix);
    bgfx::touch(m_hudRenderBackend.viewId);
}

void GameplayUiRuntime::registerHudTextureUvScales(size_t firstTexture)
{
    for (size_t index = firstTexture; index < m_hudTextureHandles.size(); ++index)
    {
        const GameplayHudTextureData &texture = m_hudTextureHandles[index];
        if (texture.uScale != 1.0f || texture.vScale != 1.0f)
        {
            HudDrawTexture &drawTexture = m_hudDrawTextures[texture.textureHandle.idx];
            drawTexture.uScale = texture.uScale;
            drawTexture.vScale = texture.vScale;
        }
    }
}

std::array<float, 2> GameplayUiRuntime::hudTextureUvScale(bgfx::TextureHandle textureHandle) const
{
    const auto texture = m_hudDrawTextures.find(textureHandle.idx);
    return texture != m_hudDrawTextures.end()
        ? std::array<float, 2>{texture->second.uScale, texture->second.vScale} : std::array<float, 2>{1.0f, 1.0f};
}

namespace
{
// The draw list's vertex: HudVertex as bgfx reads it (x, y and the alpha cut as the position).
const bgfx::VertexLayout &hudDrawListVertexLayout()
{
    static const bgfx::VertexLayout layout = []()
    {
        bgfx::VertexLayout result;
        result.begin()
            .add(bgfx::Attrib::Position, 3, bgfx::AttribType::Float)
            .add(bgfx::Attrib::TexCoord0, 2, bgfx::AttribType::Float)
            .add(bgfx::Attrib::Color0, 4, bgfx::AttribType::Uint8, true)
            .end();
        return result;
    }();

    return layout;
}

static_assert(sizeof(HudVertex) == 24, "HudVertex is the draw list program's vertex, without padding");

constexpr uint32_t HudClampSampler = BGFX_SAMPLER_U_CLAMP | BGFX_SAMPLER_V_CLAMP;

// OPENYAMM_HUD_UNBATCHED=1 draws every HUD call at once, as the HUD did before the draw list. For finding an
// ordering fault: if a wrong overlap goes away with it, something draws into the HUD view outside the list and
// needs a flushHudDrawList() before it.
bool hudDrawListUnbatched()
{
    static const bool unbatched = std::getenv("OPENYAMM_HUD_UNBATCHED") != nullptr;
    return unbatched;
}

// The cut the HUD's two former programs applied: untinted quads dropped their faintest texels, tinted ones none.
float hudAlphaCutForTint(uint32_t tintAbgr)
{
    return tintAbgr == 0xffffffffu ? HudAlphaCutUntinted : HudAlphaCutNone;
}
}

GameplayUiRuntime::HudDrawTarget GameplayUiRuntime::hudDrawTarget(bgfx::TextureHandle textureHandle,
    TextureFilterProfile filterProfile, uint32_t samplerFlags) const
{
    HudDrawTarget target;
    const auto texture = m_hudDrawTextures.find(textureHandle.idx);

    if (texture != m_hudDrawTextures.end())
    {
        target.texture = texture->second;
    }

    if (target.texture.paletteColor)
    {
        target.state.textureIndex = target.texture.paletteColor->textureHandle.idx;
    }
    else
    {
        target.state.textureIndex = textureHandle.idx;
    }

    // A palette texel reads the same under any sampler: one sampler for all of them, so they share draws.
    const bool palette = target.state.textureIndex == m_hudPaletteTextureHandle.idx;
    target.state.samplerFlags = palette ? textureBindingSamplerFlags(TextureFilterProfile::Ui, HudClampSampler)
        : textureBindingSamplerFlags(filterProfile, samplerFlags);
    return target;
}

void GameplayUiRuntime::hudPrimitivesAdded() const
{
    if (hudDrawListUnbatched())
    {
        flushHudDrawList();
    }
}

void GameplayUiRuntime::flushHudDrawList() const
{
    if (m_hudDrawList.empty())
    {
        return;
    }

    const uint32_t vertexCount = uint32_t(m_hudDrawList.vertices().size());
    const uint32_t indexCount = uint32_t(m_hudDrawList.indices().size());
    bgfx::TransientVertexBuffer vertices = {};
    bgfx::TransientIndexBuffer indices = {};

    // Without the program or the room the frame's HUD is dropped whole, never drawn in part or a frame late.
    if (hasHudRenderResources()
        && bgfx::allocTransientBuffers(&vertices, hudDrawListVertexLayout(), vertexCount, &indices, indexCount))
    {
        std::memcpy(vertices.data, m_hudDrawList.vertices().data(), size_t(vertexCount) * sizeof(HudVertex));
        std::memcpy(indices.data, m_hudDrawList.indices().data(), size_t(indexCount) * sizeof(uint16_t));

        for (const HudDrawCommand &command : m_hudDrawList.commands())
        {
            bgfx::setVertexBuffer(0, &vertices, command.firstVertex, command.vertexCount);
            bgfx::setIndexBuffer(&indices, command.firstIndex, command.indexCount);
            bgfx::setTexture(0, m_hudRenderBackend.textureSamplerHandle,
                bgfx::TextureHandle{command.state.textureIndex}, command.state.samplerFlags);

            if (command.state.clipped)
            {
                bgfx::setScissor(command.state.scissorX, command.state.scissorY, command.state.scissorWidth,
                    command.state.scissorHeight);
            }

            bgfx::setState(BGFX_STATE_WRITE_RGB | BGFX_STATE_WRITE_A | BGFX_STATE_BLEND_ALPHA);
            bgfx::submit(m_hudRenderBackend.viewId, m_hudRenderBackend.drawListProgramHandle);
        }

        if (m_logNextHudDrawList)
        {
            m_logNextHudDrawList = false;
            logHudDrawList();
        }

        m_hudDrawListStats.draws += m_hudDrawList.commands().size();
        m_hudDrawListStats.primitives += m_hudDrawList.primitiveCount();
        m_hudDrawListStats.vertices += vertexCount;
    }

    m_hudDrawList.clear();
}

const GameplayUiRuntime::HudDrawListStats &GameplayUiRuntime::hudDrawListStats() const
{
    return m_hudDrawListStats;
}

void GameplayUiRuntime::logNextHudDrawList() const
{
    m_logNextHudDrawList = true;
}

void GameplayUiRuntime::logHudDrawList() const
{
    const auto textureName = [this](uint16_t textureIndex) -> std::string
    {
        if (textureIndex == m_hudPaletteTextureHandle.idx)
        {
            return "solid colours";
        }

        for (const GameplayHudTextureData &texture : m_hudTextureHandles)
        {
            if (texture.textureHandle.idx == textureIndex)
            {
                return texture.textureName;
            }
        }

        for (const GameplayHudFontData &font : m_hudFontHandles)
        {
            if (font.mainTextureHandle.idx == textureIndex || font.shadowTextureHandle.idx == textureIndex
                || font.tintTextureHandle.idx == textureIndex)
            {
                return "font " + font.fontName + (font.shadowTextureHandle.idx == textureIndex ? " shadow" : "");
            }
        }

        return "texture " + std::to_string(textureIndex);
    };

    std::cout << "[HudDraws] draws=" << m_hudDrawList.commands().size()
              << " primitives=" << m_hudDrawList.primitiveCount()
              << " vertices=" << m_hudDrawList.vertices().size() << '\n';

    for (const HudDrawCommand &command : m_hudDrawList.commands())
    {
        std::cout << "[HudDraw] vertices=" << command.vertexCount
                  << (command.state.clipped ? " clipped" : "")
                  << " texture=" << textureName(command.state.textureIndex) << '\n';
    }
}

void GameplayUiRuntime::submitHudTexturedQuad(
    bgfx::TextureHandle textureHandle,
    float x,
    float y,
    float quadWidth,
    float quadHeight,
    float u0,
    float v0,
    float u1,
    float v1,
    TextureFilterProfile filterProfile,
    float rotationRadians) const
{
    if (!hasHudRenderResources()
        || !bgfx::isValid(textureHandle)
        || quadWidth <= 0.0f
        || quadHeight <= 0.0f)
    {
        return;
    }

    const HudDrawTarget target = hudDrawTarget(textureHandle, filterProfile, HudClampSampler);
    u0 = target.u(u0);
    u1 = target.u(u1);
    v0 = target.v(v0);
    v1 = target.v(v1);
    std::array<HudVertex, 4> corners = {{
        {x, y, HudAlphaCutUntinted, u0, v0},
        {x + quadWidth, y, HudAlphaCutUntinted, u1, v0},
        {x + quadWidth, y + quadHeight, HudAlphaCutUntinted, u1, v1},
        {x, y + quadHeight, HudAlphaCutUntinted, u0, v1}}};

    if (rotationRadians != 0.0f)
    {
        const float centerX = x + quadWidth * 0.5f;
        const float centerY = y + quadHeight * 0.5f;
        const float cosine = std::cos(rotationRadians);
        const float sine = std::sin(rotationRadians);
        for (HudVertex &corner : corners)
        {
            const float dx = corner.x - centerX;
            const float dy = corner.y - centerY;
            corner.x = centerX + dx * cosine - dy * sine;
            corner.y = centerY + dx * sine + dy * cosine;
        }
    }

    m_hudDrawList.addQuad(target.state, corners);
    hudPrimitivesAdded();
}

void GameplayUiRuntime::submitHudTexturedEllipse(
    bgfx::TextureHandle textureHandle, float x, float y, float width, float height,
    float u0, float v0, float u1, float v1) const
{
    const GameplayUiViewportRect rect{x, y, width, height};
    submitHudTexturedEllipses(textureHandle, std::span(&rect, 1), u0, v0, u1, v1);
}

void GameplayUiRuntime::submitHudTexturedEllipses(bgfx::TextureHandle textureHandle,
    std::span<const GameplayUiViewportRect> rects, float u0, float v0, float u1, float v1) const
{
    submitHudEllipseFans(textureHandle, rects, u0, v0, u1, v1, 0, 0, 1, 1);
}

void GameplayUiRuntime::submitHudTexturedEllipseCropped(bgfx::TextureHandle textureHandle,
    const GameplayUiViewportRect &rect, float u0, float v0, float u1, float v1, float cropU0, float cropV0,
    float cropU1, float cropV1) const
{
    submitHudEllipseFans(textureHandle, std::span(&rect, 1), u0, v0, u1, v1, cropU0, cropV0, cropU1, cropV1);
}

void GameplayUiRuntime::submitHudEllipseFans(bgfx::TextureHandle textureHandle,
    std::span<const GameplayUiViewportRect> rects, float u0, float v0, float u1, float v1, float cropU0,
    float cropV0, float cropU1, float cropV1) const
{
    if (!hasHudRenderResources() || !bgfx::isValid(textureHandle) || rects.empty())
    {
        return;
    }
    // The ellipse is clipped to the part whose UVs lie inside the crop (the whole image unless asked), so a view that
    // reaches past the image's edge (the minimap centred on a party near the map border) draws nothing there instead
    // of smeared edge texels.
    struct EllipsePoint
    {
        float x;
        float y;
        float u;
        float v;
    };
    constexpr uint16_t segments = 96;
    constexpr size_t maxPoints = segments + 8;
    static const auto unitCircle = []
    {
        std::array<std::array<float, 2>, segments> circle;
        for (size_t i = 0; i < circle.size(); ++i)
        {
            const float angle = float(i) * 6.28318530718f / segments;
            circle[i] = {0.5f + 0.5f * std::cos(angle), 0.5f + 0.5f * std::sin(angle)};
        }
        return circle;
    }();
    std::array<EllipsePoint, maxPoints> points = {};
    size_t pointCount = 0;
    for (const auto &[x, y] : unitCircle)
    {
        points[pointCount++] = {x, y, u0 + (u1 - u0) * x, v0 + (v1 - v0) * y};
    }
    const auto clipAgainst = [&](auto distance)
    {
        std::array<EllipsePoint, maxPoints> clipped = {};
        size_t clippedCount = 0;
        for (size_t i = 0; i < pointCount && clippedCount + 2 <= maxPoints; ++i)
        {
            const EllipsePoint &a = points[i];
            const EllipsePoint &b = points[(i + 1) % pointCount];
            const float da = distance(a);
            const float db = distance(b);
            if (da >= 0.0f)
            {
                clipped[clippedCount++] = a;
            }
            if ((da >= 0.0f) != (db >= 0.0f))
            {
                const float f = da / (da - db);
                clipped[clippedCount++] = {a.x + (b.x - a.x) * f, a.y + (b.y - a.y) * f, a.u + (b.u - a.u) * f,
                    a.v + (b.v - a.v) * f};
            }
        }
        points = clipped;
        pointCount = clippedCount;
    };
    if (std::min(u0, u1) < cropU0) clipAgainst([cropU0](const EllipsePoint &p) { return p.u - cropU0; });
    if (std::max(u0, u1) > cropU1) clipAgainst([cropU1](const EllipsePoint &p) { return cropU1 - p.u; });
    if (std::min(v0, v1) < cropV0) clipAgainst([cropV0](const EllipsePoint &p) { return p.v - cropV0; });
    if (std::max(v0, v1) > cropV1) clipAgainst([cropV1](const EllipsePoint &p) { return cropV1 - p.v; });
    if (pointCount < 3)
    {
        return;
    }

    const HudDrawTarget target = hudDrawTarget(textureHandle, TextureFilterProfile::Ui, HudClampSampler);
    const uint32_t triangleCount = uint32_t(pointCount - 2);
    for (const GameplayUiViewportRect &rect : rects)
    {
        if (rect.width <= 0 || rect.height <= 0)
        {
            continue;
        }
        const HudDrawList::Primitive fan = m_hudDrawList.add(target.state, uint32_t(pointCount), triangleCount * 3);
        if (!fan.pVertices)
        {
            continue;
        }
        for (size_t i = 0; i < pointCount; ++i)
        {
            fan.pVertices[i] = {rect.x + rect.width * points[i].x, rect.y + rect.height * points[i].y,
                HudAlphaCutUntinted, target.u(points[i].u), target.v(points[i].v)};
        }
        for (uint32_t i = 0; i < triangleCount; ++i)
        {
            fan.pIndices[i * 3] = fan.firstVertex;
            fan.pIndices[i * 3 + 1] = uint16_t(fan.firstVertex + i + 1);
            fan.pIndices[i * 3 + 2] = uint16_t(fan.firstVertex + i + 2);
        }
    }
    hudPrimitivesAdded();
}

void GameplayUiRuntime::submitHudTexturedArc(bgfx::TextureHandle textureHandle,
    const GameplayResolvedHudLayoutElement &rect, float strokeWidth, float startDegrees, float sweepDegrees,
    float begin, float end, float uRepeat) const
{
    const HudArcRange range = hudArcRange(sweepDegrees, begin, end);
    if (!hasHudRenderResources() || !bgfx::isValid(textureHandle) || range.segments == 0
        || rect.width <= 0 || rect.height <= 0 || strokeWidth <= 0 || !std::isfinite(startDegrees))
    {
        return;
    }
    const HudArcMesh &mesh = m_hudArcMeshCache.get({rect.x, rect.y, rect.width, rect.height,
        strokeWidth, startDegrees, sweepDegrees, range.begin, range.end});
    const HudDrawTarget target = hudDrawTarget(textureHandle, TextureFilterProfile::Ui,
        (uRepeat == 1 ? BGFX_SAMPLER_U_CLAMP : 0) | BGFX_SAMPLER_V_CLAMP);
    const HudDrawList::Primitive arc = m_hudDrawList.add(target.state, uint32_t(mesh.vertices.size()),
        uint32_t(mesh.indices.size()));
    if (arc.pVertices == nullptr)
    {
        return;
    }
    for (size_t index = 0; index < mesh.vertices.size(); ++index)
    {
        const HudArcMeshVertex &vertex = mesh.vertices[index];
        arc.pVertices[index] = {vertex.x, vertex.y, HudAlphaCutUntinted, target.u(vertex.u * uRepeat),
            target.v(vertex.v)};
    }
    for (size_t index = 0; index < mesh.indices.size(); ++index)
    {
        arc.pIndices[index] = uint16_t(arc.firstVertex + mesh.indices[index]);
    }
    hudPrimitivesAdded();
}

void GameplayUiRuntime::submitHudTexturedQuadRotatedCounterClockwise(
    bgfx::TextureHandle textureHandle,
    float x,
    float y,
    float quadWidth,
    float quadHeight,
    TextureFilterProfile filterProfile) const
{
    if (!hasHudRenderResources()
        || !bgfx::isValid(textureHandle)
        || quadWidth <= 0.0f
        || quadHeight <= 0.0f)
    {
        return;
    }

    const HudDrawTarget target = hudDrawTarget(textureHandle, filterProfile, HudClampSampler);
    m_hudDrawList.addQuad(target.state, {{
        {x, y, HudAlphaCutUntinted, target.u(1.0f), target.v(0.0f)},
        {x + quadWidth, y, HudAlphaCutUntinted, target.u(1.0f), target.v(1.0f)},
        {x + quadWidth, y + quadHeight, HudAlphaCutUntinted, target.u(0.0f), target.v(1.0f)},
        {x, y + quadHeight, HudAlphaCutUntinted, target.u(0.0f), target.v(0.0f)}}});
    hudPrimitivesAdded();
}

void GameplayUiRuntime::submitHudQuadBatch(
    std::span<const GameplayHudBatchQuad> quads,
    TextureFilterProfile filterProfile) const
{
    if (!hasHudRenderResources())
    {
        return;
    }

    for (const GameplayHudBatchQuad &quad : quads)
    {
        const HudDrawTarget target = hudDrawTarget(quad.textureHandle, filterProfile, HudClampSampler);
        HudDrawState state = target.state;

        if (quad.clipped)
        {
            state.clipped = true;
            state.scissorX = quad.scissorX;
            state.scissorY = quad.scissorY;
            state.scissorWidth = quad.scissorWidth;
            state.scissorHeight = quad.scissorHeight;
        }

        const float u0 = target.u(quad.u0);
        const float u1 = target.u(quad.u1);
        const float v0 = target.v(quad.v0);
        const float v1 = target.v(quad.v1);
        const float cut = hudAlphaCutForTint(quad.tintAbgr);
        const uint32_t color = quad.tintAbgr;

        if (quad.line)
        {
            const float dx = quad.x2 - quad.x;
            const float dy = quad.y2 - quad.y;
            const float length = std::sqrt(dx * dx + dy * dy);
            float normalX = 0.0f;
            float normalY = 0.0f;

            if (length > 0.0001f)
            {
                const float halfThickness = std::max(1.0f, quad.width) * 0.5f;
                normalX = -dy / length * halfThickness;
                normalY = dx / length * halfThickness;
            }

            m_hudDrawList.addQuad(state, {{
                {quad.x + normalX, quad.y + normalY, cut, u0, v0, color},
                {quad.x2 + normalX, quad.y2 + normalY, cut, u1, v0, color},
                {quad.x2 - normalX, quad.y2 - normalY, cut, u1, v1, color},
                {quad.x - normalX, quad.y - normalY, cut, u0, v1, color}}});
        }
        else
        {
            m_hudDrawList.addQuad(state, {{
                {quad.x, quad.y, cut, u0, v0, color},
                {quad.x + quad.width, quad.y, cut, u1, v0, color},
                {quad.x + quad.width, quad.y + quad.height, cut, u1, v1, color},
                {quad.x, quad.y + quad.height, cut, u0, v1, color}}});
        }
    }

    hudPrimitivesAdded();
}

bgfx::ProgramHandle GameplayUiRuntime::hudProgramForTint(uint32_t tintAbgr) const
{
    if (tintAbgr == 0xffffffffu)
    {
        return m_hudRenderBackend.texturedProgramHandle;
    }

    const float tint[4] = {
        float(tintAbgr & 0xffu) / 255.0f,
        float((tintAbgr >> 8) & 0xffu) / 255.0f,
        float((tintAbgr >> 16) & 0xffu) / 255.0f,
        float((tintAbgr >> 24) & 0xffu) / 255.0f};
    bgfx::setUniform(m_hudRenderBackend.tintUniformHandle, tint);
    return m_hudRenderBackend.tintedProgramHandle;
}

void GameplayUiRuntime::submitWorldHudQuadBatch(std::span<const GameplayHudBatchQuad> quads,
    uint16_t viewId, const bx::Vec3 &origin, const bx::Vec3 &right, const bx::Vec3 &up,
    TextureFilterProfile filterProfile) const
{
    if (!hasHudRenderResources())
    {
        return;
    }
    float identity[16];
    bx::mtxIdentity(identity);
    size_t first = 0;
    while (first < quads.size())
    {
        size_t end = first + 1;
        while (end < quads.size()
            && quads[end].textureHandle.idx == quads[first].textureHandle.idx
            && quads[end].tintAbgr == quads[first].tintAbgr)
        {
            ++end;
        }
        const uint32_t count = uint32_t((end - first) * 6);
        bgfx::TransientVertexBuffer buffer;
        if (bgfx::getAvailTransientVertexBuffer(count, gameplayHudQuadVertexLayout()) != count)
        {
            return;
        }
        bgfx::allocTransientVertexBuffer(&buffer, count, gameplayHudQuadVertexLayout());
        HudArcMeshVertex *pVertices = reinterpret_cast<HudArcMeshVertex *>(buffer.data);
        const auto vertex = [&](float x, float y, float u, float v)
        {
            return HudArcMeshVertex{origin.x + right.x * x - up.x * y,
                origin.y + right.y * x - up.y * y, origin.z + right.z * x - up.z * y, u, v};
        };
        for (size_t index = first; index < end; ++index)
        {
            const GameplayHudBatchQuad &q = quads[index];
            const std::array<float, 2> uvScale = hudTextureUvScale(q.textureHandle);
            const float u0 = q.u0 * uvScale[0];
            const float u1 = q.u1 * uvScale[0];
            const float v0 = q.v0 * uvScale[1];
            const float v1 = q.v1 * uvScale[1];
            const HudArcMeshVertex tl = vertex(q.x, q.y, u0, v0);
            const HudArcMeshVertex tr = vertex(q.x + q.width, q.y, u1, v0);
            const HudArcMeshVertex br = vertex(q.x + q.width, q.y + q.height, u1, v1);
            const HudArcMeshVertex bl = vertex(q.x, q.y + q.height, u0, v1);
            *pVertices++ = tl;
            *pVertices++ = tr;
            *pVertices++ = br;
            *pVertices++ = tl;
            *pVertices++ = br;
            *pVertices++ = bl;
        }
        bgfx::setTransform(identity);
        bgfx::setVertexBuffer(0, &buffer);
        bindTexture(0, m_hudRenderBackend.textureSamplerHandle, quads[first].textureHandle,
            filterProfile, BGFX_SAMPLER_U_CLAMP | BGFX_SAMPLER_V_CLAMP);
        bgfx::setState(BGFX_STATE_WRITE_RGB | BGFX_STATE_WRITE_A | BGFX_STATE_BLEND_ALPHA
            | BGFX_STATE_DEPTH_TEST_LEQUAL);
        bgfx::submit(viewId, hudProgramForTint(quads[first].tintAbgr));
        first = end;
    }
}

namespace
{
// A font layer's glyph quads, submitted in bounded batches in the order they were added.
class HudFontQuadBatch
{
public:
    HudFontQuadBatch(const GameplayUiRuntime &runtime, TextureFilterProfile filter,
        const GameplayResolvedHudLayoutElement *pClip)
        : m_runtime(runtime)
        , m_filter(filter)
        , m_pClip(pClip)
    {
    }

    void add(bgfx::TextureHandle textureHandle, float x, float y, float quadWidth, float quadHeight, float u0,
        float v0, float u1, float v1, uint32_t tintAbgr)
    {
        if (quadWidth <= 0.0f || quadHeight <= 0.0f)
        {
            return;
        }
        if (m_pClip != nullptr)
        {
            const float left = std::max(x, m_pClip->x);
            const float top = std::max(y, m_pClip->y);
            const float right = std::min(x + quadWidth, m_pClip->x + m_pClip->width);
            const float bottom = std::min(y + quadHeight, m_pClip->y + m_pClip->height);
            if (left >= right || top >= bottom)
            {
                return;
            }
            const float uSpan = u1 - u0;
            const float vSpan = v1 - v0;
            u1 = u0 + uSpan * (right - x) / quadWidth;
            v1 = v0 + vSpan * (bottom - y) / quadHeight;
            u0 += uSpan * (left - x) / quadWidth;
            v0 += vSpan * (top - y) / quadHeight;
            x = left;
            y = top;
            quadWidth = right - left;
            quadHeight = bottom - top;
        }
        GameplayHudBatchQuad &quad = m_quads[m_quadCount++];
        quad = {};
        quad.textureHandle = textureHandle;
        quad.tintAbgr = tintAbgr;
        quad.x = x;
        quad.y = y;
        quad.width = quadWidth;
        quad.height = quadHeight;
        quad.u0 = u0;
        quad.v0 = v0;
        quad.u1 = u1;
        quad.v1 = v1;
        if (m_quadCount == m_quads.size())
        {
            flush();
        }
    }

    void flush()
    {
        // Font quads do not use per-quad scissor overrides.
        m_runtime.submitHudQuadBatch(std::span<const GameplayHudBatchQuad>(m_quads.data(), m_quadCount), m_filter);
        m_quadCount = 0;
    }

private:
    const GameplayUiRuntime &m_runtime;
    TextureFilterProfile m_filter;
    const GameplayResolvedHudLayoutElement *m_pClip = nullptr;
    // Bound scratch space and preserve glyph/layer order, including unusually long unwrapped lines.
    std::array<GameplayHudBatchQuad, 128> m_quads;
    size_t m_quadCount = 0;
};
}

void GameplayUiRuntime::renderHudFontLayer(
    const GameplayHudFontHandle &font,
    const GameplayHudFontLayer &layer,
    const std::string &text,
    float textX,
    float textY,
    float fontScale,
    const GameplayResolvedHudLayoutElement *pClip) const
{
    const GameplayHudFontData *pFont = hudFontData(font);

    if (pFont == nullptr || !hasHudRenderResources() || !bgfx::isValid(layer.textureHandle))
    {
        return;
    }

    HudFontQuadBatch batch(*this, pFont->smooth ? TextureFilterProfile::SmoothText : TextureFilterProfile::Text,
        pClip);
    GameplayHudCommon::renderHudFontLayer(*pFont, layer, text, textX, textY, fontScale,
        [&batch](bgfx::TextureHandle textureHandle, float x, float y, float quadWidth, float quadHeight, float u0,
            float v0, float u1, float v1, TextureFilterProfile, uint32_t tintAbgr)
        {
            batch.add(textureHandle, x, y, quadWidth, quadHeight, u0, v0, u1, v1, tintAbgr);
        });
    batch.flush();
}

void GameplayUiRuntime::renderHudFontLayerRuns(
    const GameplayHudFontHandle &font,
    const GameplayHudFontLayer &layer,
    std::span<const GameplayHudTextRun> runs,
    float fontScale) const
{
    const GameplayHudFontData *pFont = hudFontData(font);

    if (pFont == nullptr || !hasHudRenderResources() || !bgfx::isValid(layer.textureHandle))
    {
        return;
    }

    HudFontQuadBatch batch(*this, pFont->smooth ? TextureFilterProfile::SmoothText : TextureFilterProfile::Text,
        nullptr);

    // A run that repeats the one before it (an outline's copies) takes that run's glyphs, moved: laid out once.
    struct Glyph
    {
        bgfx::TextureHandle textureHandle;
        float x;
        float y;
        float width;
        float height;
        float u0;
        float v0;
        float u1;
        float v1;
        uint32_t tintAbgr;
    };

    std::vector<Glyph> glyphs;
    const GameplayHudTextRun *pLaidOut = nullptr;

    for (const GameplayHudTextRun &run : runs)
    {
        if (pLaidOut == nullptr || pLaidOut->text != run.text)
        {
            glyphs.clear();
            pLaidOut = &run;
            GameplayHudCommon::renderHudFontLayer(*pFont, layer, run.text, run.x, run.y, fontScale,
                [&glyphs](bgfx::TextureHandle textureHandle, float x, float y, float quadWidth, float quadHeight,
                    float u0, float v0, float u1, float v1, TextureFilterProfile, uint32_t tintAbgr)
                {
                    glyphs.push_back({textureHandle, x, y, quadWidth, quadHeight, u0, v0, u1, v1, tintAbgr});
                });
        }

        const float moveX = run.x - pLaidOut->x;
        const float moveY = run.y - pLaidOut->y;

        for (const Glyph &glyph : glyphs)
        {
            batch.add(glyph.textureHandle, glyph.x + moveX, glyph.y + moveY, glyph.width, glyph.height, glyph.u0,
                glyph.v0, glyph.u1, glyph.v1, glyph.tintAbgr);
        }
    }

    batch.flush();
}

bool GameplayUiRuntime::ensurePortraitRuntimeLoaded()
{
    if (m_portraitRuntimeLoaded)
    {
        return true;
    }

    if (m_pDataRepository == nullptr)
    {
        return false;
    }

    m_portraitRuntimeLoaded = true;
    return true;
}

void GameplayUiRuntime::resetPortraitFxStates(size_t memberCount)
{
    m_portraitFxStates.assign(memberCount, {});
}

void GameplayUiRuntime::resetPortraitPresentationState(size_t memberCount)
{
    m_portraitPresentationState.meters = {};
    m_portraitPresentationState.lastAnimationUpdateTicks = 0;
    m_portraitPresentationState.memberSpeechCooldownUntilTicks.assign(memberCount, 0);
    m_portraitPresentationState.memberCombatSpeechCooldownUntilTicks.assign(memberCount, 0);
    m_portraitPresentationState.memberSpeechLastPlayedTicks.assign(memberCount, {});
}

GameplayPortraitPresentationState &GameplayUiRuntime::portraitPresentationState()
{
    return m_portraitPresentationState;
}

const GameplayPortraitPresentationState &GameplayUiRuntime::portraitPresentationState() const
{
    return m_portraitPresentationState;
}

std::string GameplayUiRuntime::portraitTextureNameForPicture(uint32_t pictureId)
{
    return portraitTextureNameForPictureFrame(pictureId, 1);
}

std::string GameplayUiRuntime::restingPortraitTextureName(const std::string &portraitTextureName, uint32_t pictureId)
{
    const std::string ownArt = portraitTextureNameForTextureFrame(portraitTextureName, 1);
    return !ownArt.empty() ? ownArt : portraitTextureNameForPictureFrame(pictureId, 1);
}

std::string GameplayUiRuntime::resolvePortraitTextureName(const Character &character)
{
    if (character.portraitState == PortraitId::Eradicated)
    {
        return "ERADCATE";
    }

    if (character.portraitState == PortraitId::Dead)
    {
        return "DEAD";
    }

    if (!m_portraitRuntimeLoaded)
    {
        return character.portraitTextureName;
    }

    if (character.portraitState == PortraitId::Normal)
    {
        return portraitTextureNameForCharacterFrame(character, 1);
    }

    const PortraitFrameEntry *pFrame =
        m_pDataRepository->portraitFrameTable().getFrame(character.portraitState, character.portraitElapsedTicks);

    if (pFrame == nullptr || pFrame->textureIndex == 0)
    {
        return character.portraitTextureName;
    }

    const std::string frameName = portraitTextureNameForCharacterFrame(character, pFrame->textureIndex);

    if (pFrame->textureIndex == 1 || !canUseBgfxResources())
    {
        return frameName;
    }

    if (!m_missingPortraitFrames.contains(frameName) && ensureHudTextureLoaded(frameName))
    {
        return frameName;
    }

    m_missingPortraitFrames.insert(frameName);
    return portraitTextureNameForCharacterFrame(character, 1);
}

bool GameplayUiRuntime::triggerPortraitFxAnimation(
    const std::string &animationName,
    const std::vector<size_t> &memberIndices)
{
    if (!ensurePortraitRuntimeLoaded() || memberIndices.empty())
    {
        return false;
    }

    const std::optional<size_t> animationId = m_pDataRepository->iconFrameTable().findAnimationIdByName(animationName);

    if (!animationId)
    {
        return false;
    }

    const uint32_t startedTicks = currentAnimationTicks();
    bool triggered = false;

    for (size_t memberIndex : memberIndices)
    {
        if (memberIndex >= m_portraitFxStates.size())
        {
            // Party members can be recruited without reinitializing the current map UI.
            m_portraitFxStates.resize(memberIndex + 1);
        }

        GameplayPortraitFxState &state = m_portraitFxStates[memberIndex];
        state.active = true;
        state.animationId = *animationId;
        state.startedTicks = startedTicks;
        triggered = true;
    }

    return triggered;
}

void GameplayUiRuntime::triggerPortraitSpellFx(const PartySpellCastResult &result)
{
    if (!ensurePortraitRuntimeLoaded())
    {
        return;
    }

    const SpellFxEntry *pSpellFxEntry = m_pDataRepository->spellFxTable().findBySpellId(result.spellId);

    if (pSpellFxEntry == nullptr)
    {
        return;
    }

    triggerPortraitFxAnimation(pSpellFxEntry->animationName, result.affectedCharacterIndices);
}

const PortraitFxEventEntry *GameplayUiRuntime::findPortraitFxEvent(PortraitFxEventKind kind) const
{
    return m_pDataRepository != nullptr ? m_pDataRepository->portraitFxEventTable().findByKind(kind) : nullptr;
}

const FaceAnimationEntry *GameplayUiRuntime::findFaceAnimation(FaceAnimationId animationId) const
{
    return m_portraitRuntimeLoaded ? m_pDataRepository->faceAnimationTable().find(animationId) : nullptr;
}

uint32_t GameplayUiRuntime::defaultPortraitAnimationLengthTicks(PortraitId portraitId) const
{
    const int32_t animationLengthTicks = m_pDataRepository->portraitFrameTable().animationLengthTicks(portraitId);

    if (animationLengthTicks > 0)
    {
        return animationLengthTicks;
    }

    return 48u;
}

void GameplayUiRuntime::renderPortraitFx(
    size_t memberIndex,
    float portraitX,
    float portraitY,
    float portraitWidth,
    float portraitHeight) const
{
    if (memberIndex >= m_portraitFxStates.size() || !m_portraitRuntimeLoaded)
    {
        return;
    }

    const GameplayPortraitFxState &state = m_portraitFxStates[memberIndex];

    if (!state.active)
    {
        return;
    }

    const int32_t animationLengthTicks = m_pDataRepository->iconFrameTable().animationLengthTicks(state.animationId);
    const uint32_t nowTicks = currentAnimationTicks();
    const uint32_t elapsedTicks = nowTicks - state.startedTicks;

    if (animationLengthTicks <= 0 || elapsedTicks >= static_cast<uint32_t>(animationLengthTicks))
    {
        return;
    }

    const IconFrameEntry *pFrame = m_pDataRepository->iconFrameTable().getFrame(state.animationId, elapsedTicks);

    if (pFrame == nullptr || pFrame->textureName.empty())
    {
        return;
    }

    const std::optional<GameplayHudTextureHandle> texture =
        const_cast<GameplayUiRuntime *>(this)->ensureHudTextureLoaded(pFrame->textureName);

    if (!texture || texture->width <= 0 || texture->height <= 0)
    {
        return;
    }

    const float textureAspectRatio = static_cast<float>(texture->width) / static_cast<float>(texture->height);
    const float renderHeight = portraitHeight;
    const float renderWidth = renderHeight * textureAspectRatio;
    const float renderX = portraitX + (portraitWidth - renderWidth) * 0.5f;
    const float renderY = portraitY;
    submitHudTexturedQuad(texture->textureHandle, renderX, renderY, renderWidth, renderHeight);
}

bool GameplayUiRuntime::initializeHouseVideoPlayer()
{
    if (m_houseVideoPlayerInitialized)
    {
        return true;
    }

    m_houseVideoPlayerInitialized = m_houseVideoPlayer.initialize();
    return m_houseVideoPlayerInitialized;
}

void GameplayUiRuntime::shutdownHouseVideoPlayer()
{
    if (!m_houseVideoPlayerInitialized)
    {
        return;
    }

    m_houseVideoPlayer.shutdown();
    m_houseVideoPlayerInitialized = false;
}

void GameplayUiRuntime::stopHouseVideoPlayback()
{
    if (m_houseVideoPlayerInitialized)
    {
        m_houseVideoPlayer.stop();
    }
}

bool GameplayUiRuntime::playHouseVideo(const std::string &videoStem)
{
    return initializeHouseVideoPlayer()
        && m_pAssetFileSystem != nullptr
        && m_houseVideoPlayer.play(*m_pAssetFileSystem, videoStem);
}

bool GameplayUiRuntime::playHouseVideo(const std::string &videoStem, const std::string &videoDirectory)
{
    return initializeHouseVideoPlayer()
        && m_pAssetFileSystem != nullptr
        && m_houseVideoPlayer.play(*m_pAssetFileSystem, videoStem, videoDirectory);
}

void GameplayUiRuntime::setHouseVideoAudioVolume(float volume)
{
    if (initializeHouseVideoPlayer())
    {
        m_houseVideoPlayer.setAudioVolume(volume);
    }
}

void GameplayUiRuntime::updateHouseVideoPlayback(float deltaSeconds)
{
    if (m_houseVideoPlayerInitialized)
    {
        m_houseVideoPlayer.update(deltaSeconds);
    }
}

bool GameplayUiRuntime::renderHouseVideoFrame(float x, float y, float quadWidth, float quadHeight) const
{
    if (!m_houseVideoPlayerInitialized || !m_houseVideoPlayer.hasActiveFrame())
    {
        return false;
    }

    submitHudTexturedQuad(m_houseVideoPlayer.textureHandle(), x, y, quadWidth, quadHeight);
    return true;
}

void GameplayUiRuntime::clearPortraitRuntime()
{
    m_portraitRuntimeLoaded = false;
    m_portraitFxStates.clear();
    m_portraitPresentationState = {};
}

void GameplayUiRuntime::clearHudResources()
{
    m_hudDrawList.clear();
    m_hudHitPixelsByKey.clear();
    for (bgfx::UniformHandle &uniform : m_previewUniforms)
    {
        if (canUseBgfxResources() && bgfx::isValid(uniform))
        {
            bgfx::destroy(uniform);
        }
        uniform = BGFX_INVALID_HANDLE;
    }
    if (!canUseBgfxResources())
    {
        for (GameplayHudTextureData &textureHandle : m_hudTextureHandles)
        {
            textureHandle.textureHandle = BGFX_INVALID_HANDLE;
        }

        for (GameplayHudFontData &fontHandle : m_hudFontHandles)
        {
            fontHandle.mainTextureHandle = BGFX_INVALID_HANDLE;
            fontHandle.shadowTextureHandle = BGFX_INVALID_HANDLE;
            fontHandle.tintTextureHandle = BGFX_INVALID_HANDLE;
        }

        for (GameplayHudTextureColorTextureData &textureHandle : m_hudTextureColorTextureHandles)
        {
            textureHandle.textureHandle = BGFX_INVALID_HANDLE;
        }

        m_hudTextureHandles.clear();
    m_hudDrawTextures.clear();
        m_hudTextureIndexByName.clear();
        m_missingPortraitFrames.clear();
        m_dynamicHudTextureContentSignatures.clear();
        m_hudFontHandles.clear();
            m_hudTextureColorTextureHandles.clear();
        m_hudPaletteTextureHandle = BGFX_INVALID_HANDLE;
        m_hudPaletteSlotByColor.clear();
        return;
    }

    for (GameplayHudTextureData &textureHandle : m_hudTextureHandles)
    {
        if (bgfx::isValid(textureHandle.textureHandle))
        {
            bgfx::destroy(textureHandle.textureHandle);
            textureHandle.textureHandle = BGFX_INVALID_HANDLE;
        }
    }

    // The font textures belong to SharedFontCache; m_hudFontHandles only views them.

    for (GameplayHudTextureColorTextureData &textureHandle : m_hudTextureColorTextureHandles)
    {
        if (bgfx::isValid(textureHandle.textureHandle))
        {
            bgfx::destroy(textureHandle.textureHandle);
            textureHandle.textureHandle = BGFX_INVALID_HANDLE;
        }
    }

    if (bgfx::isValid(m_hudPaletteTextureHandle))
    {
        bgfx::destroy(m_hudPaletteTextureHandle);
        m_hudPaletteTextureHandle = BGFX_INVALID_HANDLE;
    }

    m_hudTextureHandles.clear();
    m_hudDrawTextures.clear();
    m_hudTextureIndexByName.clear();
    m_missingPortraitFrames.clear();
    m_dynamicHudTextureContentSignatures.clear();
    m_hudFontHandles.clear();
    m_hudTextureColorTextureHandles.clear();
    m_hudPaletteSlotByColor.clear();
}
}
