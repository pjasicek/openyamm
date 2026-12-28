#include "game/data/GameDataLoader.h"
#include "game/maps/SaveGame.h"
#include "game/data/GameDataRepository.h"
#include "game/rules/maw/MawRules.h"
#include "game/rules/maw/MawRulesFactory.h"
#include "game/gameplay/GenericActorDialog.h"
#include "engine/PumpedTask.h"
#include "game/data/MapScriptSources.h"
#include "game/render/SkyPresets.h"

#include "game/arcomage/ArcomageLoader.h"
#include "engine/ImageAssetLoader.h"
#include "engine/TextTable.h"
#include "engine/models/GltfModelLoader.h"
#include "game/FaceEnums.h"
#include "game/content/ContentManifest.h"
#include "game/content/ContentModBehaviors.h"
#include "game/content/ContentModCharacters.h"
#include "game/content/ContentModMaw.h"
#include "game/content/ContentModMedia.h"
#include "game/content/ContentModSurfaces.h"
#include "engine/render/CookedTexture.h"
#include "game/content/ContentModTableCatalog.h"
#include "game/content/ContentTableComposer.h"
#include "game/content/WorldDecorations.h"
#include "game/events/EventRuntime.h"
#include "game/gameplay/InteractiveDecorationRules.h"
#include "game/maps/ActorModelManifest.h"
#include "game/maps/DecorationModelManifest.h"
#include "game/maps/MapBackFaceCulling.h"
#include "game/maps/MapIdentity.h"
#include "game/maps/UndefinedMapItems.h"
#include "game/outdoor/OutdoorDecorationMeshCollision.h"
#include "game/party/SpellSchool.h"
#include "game/rules/GameRules.h"
#include "game/rules/MonsterRules.h"
#include "game/rules/maw/MawNpcPresence.h"
#include "game/StringUtils.h"

#include <algorithm>
#include <array>
#include <charconv>
#include <chrono>
#include <cctype>
#include <cstdlib>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <optional>
#include <random>
#include <set>
#include <sstream>
#include <string>
#include <string_view>
#include <unordered_set>
#include <vector>

#include <yaml-cpp/yaml.h>

namespace OpenYAMM::Game
{
namespace
{
constexpr bool VerboseMapLoadLogging = false;
constexpr const char *WeatherRulesPath = "engine/rendering/weather/weather.yml";

double millisecondsFromNanoseconds(uint64_t nanoseconds)
{
    return static_cast<double>(nanoseconds) / 1000000.0;
}

bool mapLoadTimingEnabled()
{
    const char *pValue = std::getenv("OPENYAMM_MAP_LOAD_TIMING");
    return pValue != nullptr && std::string_view(pValue) != "0" && std::string_view(pValue) != "false";
}

void updateBitmapAlphaInfo(OutdoorBitmapTexture &texture, const std::vector<uint8_t> &pixels)
{
    for (size_t offset = 3; offset < pixels.size(); offset += 4)
    {
        const uint8_t alpha = pixels[offset];
        if (alpha < 255)
        {
            texture.hasTransparentPixels = true;
        }
        if (alpha > 0 && alpha < 255)
        {
            texture.hasPartialAlphaPixels = true;
        }
        if (texture.hasTransparentPixels && texture.hasPartialAlphaPixels)
        {
            return;
        }
    }
}

class GameDataLoadTimingLogger
{
public:
    GameDataLoadTimingLogger(const std::string &mapFileName, const std::string &scope)
        : m_enabled(mapLoadTimingEnabled())
        , m_mapFileName(mapFileName)
        , m_scope(scope)
        , m_startTime(std::chrono::steady_clock::now())
        , m_lastTime(m_startTime)
    {
        if (m_enabled)
        {
            std::cerr
                << "[MapLoadTiming] map=" << m_mapFileName
                << " begin=" << m_scope
                << '\n';
        }
    }

    void stage(const std::string &stageName)
    {
        if (!m_enabled)
        {
            return;
        }

        const std::chrono::steady_clock::time_point now = std::chrono::steady_clock::now();
        const uint64_t stageNanoseconds =
            static_cast<uint64_t>(std::chrono::duration_cast<std::chrono::nanoseconds>(now - m_lastTime).count());
        const uint64_t totalNanoseconds =
            static_cast<uint64_t>(std::chrono::duration_cast<std::chrono::nanoseconds>(now - m_startTime).count());
        m_lastTime = now;

        std::cerr
            << "[MapLoadTiming] map=" << m_mapFileName
            << " scope=" << m_scope
            << " stage=\"" << stageName << "\""
            << " delta_ms=" << millisecondsFromNanoseconds(stageNanoseconds)
            << " total_ms=" << millisecondsFromNanoseconds(totalNanoseconds)
            << '\n';
    }

private:
    bool m_enabled = false;
    std::string m_mapFileName;
    std::string m_scope;
    std::chrono::steady_clock::time_point m_startTime;
    std::chrono::steady_clock::time_point m_lastTime;
};

bool readPhysicalTextFile(const std::filesystem::path &path, std::string &text)
{
    std::ifstream stream(path, std::ios::binary);

    if (!stream.is_open())
    {
        return false;
    }

    text.assign(std::istreambuf_iterator<char>(stream), std::istreambuf_iterator<char>());
    return true;
}

std::optional<std::string> readFirstExistingPhysicalText(
    const std::vector<std::filesystem::path> &candidates,
    std::string &resolvedPath)
{
    for (const std::filesystem::path &candidate : candidates)
    {
        if (candidate.empty() || !std::filesystem::exists(candidate) || !std::filesystem::is_regular_file(candidate))
        {
            continue;
        }

        std::string text;

        if (!readPhysicalTextFile(candidate, text))
        {
            continue;
        }

        resolvedPath = candidate.lexically_normal().generic_string();
        return text;
    }

    return std::nullopt;
}

std::string dataTablePath(std::string_view fileName)
{
    return "engine/data_tables/" + std::string(fileName);
}

std::string trimCopy(std::string_view value)
{
    size_t first = 0;

    while (first < value.size() && std::isspace(static_cast<unsigned char>(value[first])) != 0)
    {
        ++first;
    }

    size_t last = value.size();

    while (last > first && std::isspace(static_cast<unsigned char>(value[last - 1])) != 0)
    {
        --last;
    }

    return std::string(value.substr(first, last - first));
}

std::string normalizedTableTextureName(const std::string &value)
{
    return toLowerCopy(trimCopy(value));
}

// The legacy sky names the enhanced sky knows (the sky library's aliases, the worlds' included): every name the data
// can select.
// MMerge sky names resolve to the first of their world-prefixed candidates the library knows.
std::unordered_set<std::string> buildKnownSkyNameSet(const Engine::AssetFileSystem &assetFileSystem)
{
    std::string error;
    const std::optional<std::string> text = readSkyLibraryYaml(assetFileSystem, error);
    SkyPresetLibrary library;
    if (!text || !library.loadFromYaml(*text, error))
    {
        throw std::runtime_error("Cannot load the sky library for sky name resolution: " + error);
    }
    const std::vector<std::string> names = library.skyNames();
    return {names.begin(), names.end()};
}

void appendCandidateIfMissing(std::vector<std::string> &candidates, const std::string &candidate)
{
    if (!candidate.empty() && std::find(candidates.begin(), candidates.end(), candidate) == candidates.end())
    {
        candidates.push_back(candidate);
    }
}

std::string stripMergedWorldSkyPrefix(const std::string &textureName)
{
    if (textureName.size() > 1 && (textureName.front() == '6' || textureName.front() == '7'))
    {
        const std::string withoutPrefix = textureName.substr(1);

        if (withoutPrefix.starts_with("sky") || withoutPrefix.starts_with("plansky"))
        {
            return withoutPrefix;
        }
    }

    return {};
}

std::vector<std::string> buildMergedSkyTextureCandidates(
    const std::string &activeWorldId,
    const std::string &textureName)
{
    std::vector<std::string> candidates;
    const std::string normalizedTextureName = normalizedTableTextureName(textureName);

    appendCandidateIfMissing(candidates, normalizedTextureName);

    const std::string unprefixedTextureName = stripMergedWorldSkyPrefix(normalizedTextureName);
    appendCandidateIfMissing(candidates, unprefixedTextureName);

    if (activeWorldId == "mm6")
    {
        if (unprefixedTextureName.empty()
            && (normalizedTextureName.starts_with("sky") || normalizedTextureName.starts_with("plansky")))
        {
            appendCandidateIfMissing(candidates, "6" + normalizedTextureName);
        }
        else if (!unprefixedTextureName.empty())
        {
            appendCandidateIfMissing(candidates, "6" + unprefixedTextureName);
        }

        if (normalizedTextureName == "plansky3")
        {
            appendCandidateIfMissing(candidates, "6plansky1");
        }
        else if (unprefixedTextureName == "plansky3")
        {
            appendCandidateIfMissing(candidates, "6plansky1");
        }
        else if (normalizedTextureName == "plansky1")
        {
            appendCandidateIfMissing(candidates, "6plansky1");
        }
        else if (normalizedTextureName == "cloudsabove")
        {
            appendCandidateIfMissing(candidates, "6sky12");
        }
        else if (normalizedTextureName == "stormclds")
        {
            appendCandidateIfMissing(candidates, "6sky19");
        }
        else if (normalizedTextureName == "sunsetclouds")
        {
            appendCandidateIfMissing(candidates, "6sky02");
        }
    }
    else if (activeWorldId == "mm7")
    {
        if (normalizedTextureName.starts_with("plansky"))
        {
            appendCandidateIfMissing(candidates, "7" + normalizedTextureName);
        }
        else if (normalizedTextureName.starts_with("sky"))
        {
            appendCandidateIfMissing(candidates, "7" + normalizedTextureName);
        }
        else if (!unprefixedTextureName.empty())
        {
            appendCandidateIfMissing(candidates, "7" + unprefixedTextureName);
        }

        if (normalizedTextureName == "cloudsabove")
        {
            appendCandidateIfMissing(candidates, "sky12");
        }
        else if (normalizedTextureName == "stormclds")
        {
            appendCandidateIfMissing(candidates, "sky19");
        }
        else if (normalizedTextureName == "sunsetclouds")
        {
            appendCandidateIfMissing(candidates, "7sky02");
        }
    }
    else if (activeWorldId == "mm8")
    {
        if (normalizedTextureName == "7plansky3")
        {
            appendCandidateIfMissing(candidates, "plansky3");
        }
        else if (normalizedTextureName == "7sky01")
        {
            appendCandidateIfMissing(candidates, "sky01");
        }
        else if (normalizedTextureName == "6sky02")
        {
            appendCandidateIfMissing(candidates, "sky02");
        }
        else if (normalizedTextureName == "6sky12")
        {
            appendCandidateIfMissing(candidates, "cloudsabove");
        }
        else if (normalizedTextureName == "6sky19")
        {
            appendCandidateIfMissing(candidates, "stormclds");
        }
    }

    return candidates;
}

std::string resolveMergedSkyTextureName(
    const std::unordered_set<std::string> &knownSkyNames,
    const std::string &activeWorldId,
    const std::string &textureName)
{
    for (const std::string &candidate : buildMergedSkyTextureCandidates(activeWorldId, textureName))
    {
        if (knownSkyNames.contains(toLowerCopy(candidate)))
        {
            return candidate;
        }
    }

    return {};
}

std::string engineDataTablePath(std::string_view fileName)
{
    return "engine/data_tables/" + std::string(fileName);
}

std::string engineEnglishDataTablePath(std::string_view fileName)
{
    return "engine/data_tables/english/" + std::string(fileName);
}

size_t countChestItemSlots(const MapDeltaChest &chest)
{
    size_t occupiedSlots = 0;

    for (int16_t itemIndex : chest.inventoryMatrix)
    {
        if (itemIndex > 0)
        {
            ++occupiedSlots;
        }
    }

    return occupiedSlots;
}

std::vector<uint32_t> getOpenedChestIds(
    uint16_t eventId,
    const std::optional<ScriptedEventProgram> &localEventProgram,
    const std::optional<ScriptedEventProgram> &globalEventProgram
)
{
    if (eventId == 0)
    {
        return {};
    }

    if (localEventProgram && localEventProgram->hasEvent(eventId))
    {
        return localEventProgram->getOpenedChestIds(eventId);
    }

    if (globalEventProgram && globalEventProgram->hasEvent(eventId))
    {
        return globalEventProgram->getOpenedChestIds(eventId);
    }

    return {};
}

const ScriptedEventProgram *findOwningEventProgram(
    uint16_t eventId,
    const std::optional<ScriptedEventProgram> &localEventProgram,
    const std::optional<ScriptedEventProgram> &globalEventProgram)
{
    if (eventId == 0)
    {
        return nullptr;
    }

    if (localEventProgram && localEventProgram->hasEvent(eventId))
    {
        return &*localEventProgram;
    }

    if (localEventProgram && localEventProgram->isHintOnlyEvent(eventId))
    {
        return &*localEventProgram;
    }

    if (globalEventProgram && globalEventProgram->hasEvent(eventId))
    {
        return &*globalEventProgram;
    }

    if (globalEventProgram && globalEventProgram->isHintOnlyEvent(eventId))
    {
        return &*globalEventProgram;
    }

    return nullptr;
}

uint32_t normalizedHintOnlyAttributes(uint32_t attributes, bool hintOnly)
{
    if (hintOnly)
    {
        return attributes | faceAttributeBit(FaceAttribute::HasHint);
    }

    return attributes & ~faceAttributeBit(FaceAttribute::HasHint);
}

void normalizeOutdoorFaceHintOnlyAttributes(
    OutdoorMapData &outdoorMapData,
    const std::optional<ScriptedEventProgram> &localEventProgram,
    const std::optional<ScriptedEventProgram> &globalEventProgram)
{
    for (OutdoorBModel &bmodel : outdoorMapData.bmodels)
    {
        for (OutdoorBModelFace &face : bmodel.faces)
        {
            if (face.cogTriggeredNumber == 0)
            {
                continue;
            }

            const ScriptedEventProgram *pProgram =
                findOwningEventProgram(face.cogTriggeredNumber, localEventProgram, globalEventProgram);

            if (pProgram == nullptr)
            {
                continue;
            }

            face.attributes =
                normalizedHintOnlyAttributes(face.attributes, pProgram->isHintOnlyEvent(face.cogTriggeredNumber));
        }
    }
}

void normalizeIndoorFaceHintOnlyAttributes(
    IndoorMapData &indoorMapData,
    const std::optional<ScriptedEventProgram> &localEventProgram,
    const std::optional<ScriptedEventProgram> &globalEventProgram)
{
    for (IndoorFace &face : indoorMapData.faces)
    {
        if (face.cogTriggered == 0)
        {
            continue;
        }

        const ScriptedEventProgram *pProgram =
            findOwningEventProgram(face.cogTriggered, localEventProgram, globalEventProgram);

        if (pProgram == nullptr)
        {
            continue;
        }

        face.attributes = normalizedHintOnlyAttributes(face.attributes, pProgram->isHintOnlyEvent(face.cogTriggered));
    }
}

void normalizeMapFaceHintOnlyAttributes(
    MapAssetInfo &mapAssetInfo,
    const std::optional<ScriptedEventProgram> &localEventProgram,
    const std::optional<ScriptedEventProgram> &globalEventProgram)
{
    if (mapAssetInfo.outdoorMapData)
    {
        normalizeOutdoorFaceHintOnlyAttributes(*mapAssetInfo.outdoorMapData, localEventProgram, globalEventProgram);
    }

    if (mapAssetInfo.indoorMapData)
    {
        normalizeIndoorFaceHintOnlyAttributes(*mapAssetInfo.indoorMapData, localEventProgram, globalEventProgram);
    }
}

std::string summarizeChestTargets(
    const std::vector<uint32_t> &chestIds,
    const MapDeltaData &mapDeltaData,
    const ChestTable &chestTable
)
{
    if (chestIds.empty())
    {
        return {};
    }

    std::string summary;

    for (size_t chestIndex = 0; chestIndex < chestIds.size(); ++chestIndex)
    {
        if (chestIndex > 0)
        {
            summary += " | ";
        }

        const uint32_t chestId = chestIds[chestIndex];
        summary += "#" + std::to_string(chestId);

        if (chestId >= mapDeltaData.chests.size())
        {
            summary += ":out";
            continue;
        }

        const MapDeltaChest &chest = mapDeltaData.chests[chestId];
        const ChestEntry *pChestEntry = chestTable.get(chest.chestTypeId);
        summary += ":" + std::to_string(chest.chestTypeId);

        if (pChestEntry != nullptr && !pChestEntry->name.empty())
        {
            summary += ":" + pChestEntry->name;
        }

        summary += " s=" + std::to_string(countChestItemSlots(chest));
    }

    return summary;
}

void logOutdoorChestLinks(
    const OutdoorMapData &outdoorMapData,
    const MapDeltaData &mapDeltaData,
    const ChestTable &chestTable,
    const std::optional<ScriptedEventProgram> &localEventProgram,
    const std::optional<ScriptedEventProgram> &globalEventProgram
)
{
    bool anyLinks = false;

    for (size_t entityIndex = 0; entityIndex < outdoorMapData.entities.size(); ++entityIndex)
    {
        const OutdoorEntity &entity = outdoorMapData.entities[entityIndex];

        for (const uint16_t eventId : {entity.eventIdPrimary, entity.eventIdSecondary})
        {
            const std::vector<uint32_t> chestIds = getOpenedChestIds(eventId, localEventProgram, globalEventProgram);

            if (chestIds.empty())
            {
                continue;
            }

            if (!anyLinks)
            {
                std::cout << "  chest_links:\n";
                anyLinks = true;
            }

            std::cout << "    entity=" << entityIndex
                      << " evt=" << eventId
                      << " chests=" << summarizeChestTargets(chestIds, mapDeltaData, chestTable)
                      << '\n';
        }
    }

    for (size_t bmodelIndex = 0; bmodelIndex < outdoorMapData.bmodels.size(); ++bmodelIndex)
    {
        const OutdoorBModel &bmodel = outdoorMapData.bmodels[bmodelIndex];

        for (size_t faceIndex = 0; faceIndex < bmodel.faces.size(); ++faceIndex)
        {
            const OutdoorBModelFace &face = bmodel.faces[faceIndex];
            const std::vector<uint32_t> chestIds = getOpenedChestIds(
                face.cogTriggeredNumber,
                localEventProgram,
                globalEventProgram
            );

            if (chestIds.empty())
            {
                continue;
            }

            if (!anyLinks)
            {
                std::cout << "  chest_links:\n";
                anyLinks = true;
            }

            std::cout << "    bmodel=" << bmodelIndex
                      << " face=" << faceIndex
                      << " evt=" << face.cogTriggeredNumber
                      << " chests=" << summarizeChestTargets(chestIds, mapDeltaData, chestTable)
                      << '\n';
        }
    }
}

void logIndoorChestLinks(
    const IndoorMapData &indoorMapData,
    const MapDeltaData &mapDeltaData,
    const ChestTable &chestTable,
    const std::optional<ScriptedEventProgram> &localEventProgram,
    const std::optional<ScriptedEventProgram> &globalEventProgram
)
{
    bool anyLinks = false;

    for (size_t entityIndex = 0; entityIndex < indoorMapData.entities.size(); ++entityIndex)
    {
        const IndoorEntity &entity = indoorMapData.entities[entityIndex];

        for (const uint16_t eventId : {entity.eventIdPrimary, entity.eventIdSecondary})
        {
            const std::vector<uint32_t> chestIds = getOpenedChestIds(eventId, localEventProgram, globalEventProgram);

            if (chestIds.empty())
            {
                continue;
            }

            if (!anyLinks)
            {
                std::cout << "  chest_links:\n";
                anyLinks = true;
            }

            std::cout << "    entity=" << entityIndex
                      << " evt=" << eventId
                      << " chests=" << summarizeChestTargets(chestIds, mapDeltaData, chestTable)
                      << '\n';
        }
    }

    for (size_t faceIndex = 0; faceIndex < indoorMapData.faces.size(); ++faceIndex)
    {
        const IndoorFace &face = indoorMapData.faces[faceIndex];
        const std::vector<uint32_t> chestIds = getOpenedChestIds(face.cogTriggered, localEventProgram, globalEventProgram);

        if (chestIds.empty())
        {
            continue;
        }

        if (!anyLinks)
        {
            std::cout << "  chest_links:\n";
            anyLinks = true;
        }

        std::cout << "    face=" << faceIndex
                  << " evt=" << face.cogTriggered
                  << " chests=" << summarizeChestTargets(chestIds, mapDeltaData, chestTable)
                  << '\n';
    }

    for (size_t mechanismIndex = 0; mechanismIndex < mapDeltaData.doors.size(); ++mechanismIndex)
    {
        const MapDeltaDoor &door = mapDeltaData.doors[mechanismIndex];
        uint16_t eventId = static_cast<uint16_t>(door.doorId);

        for (uint16_t faceId : door.faceIds)
        {
            if (faceId >= indoorMapData.faces.size())
            {
                continue;
            }

            const uint16_t linkedEventId = indoorMapData.faces[faceId].cogTriggered;

            if (linkedEventId != 0)
            {
                eventId = linkedEventId;
                break;
            }
        }

        const std::vector<uint32_t> chestIds = getOpenedChestIds(eventId, localEventProgram, globalEventProgram);

        if (chestIds.empty())
        {
            continue;
        }

        if (!anyLinks)
        {
            std::cout << "  chest_links:\n";
            anyLinks = true;
        }

        std::cout << "    mechanism=" << mechanismIndex
                  << " id=" << door.doorId
                  << " evt=" << eventId
                  << " chests=" << summarizeChestTargets(chestIds, mapDeltaData, chestTable)
                  << '\n';
    }
}

std::optional<std::string> findBitmapPath(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::string &directoryPath,
    const std::string &textureName,
    std::unordered_map<std::string, std::unordered_map<std::string, std::string>> &directoryAssetPathsByPath,
    std::unordered_map<std::string, std::optional<std::string>> &bitmapPathByKey
)
{
    return Engine::findImageAssetPath(
        assetFileSystem,
        directoryPath,
        textureName,
        directoryAssetPathsByPath,
        bitmapPathByKey);
}

std::optional<std::vector<uint8_t>> loadBitmapPixelsBgra(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::string &directoryPath,
    const std::string &textureName,
    int &width,
    int &height,
    bool applyTransparencyKey,
    std::unordered_map<std::string, std::unordered_map<std::string, std::string>> &directoryAssetPathsByPath,
    std::unordered_map<std::string, std::optional<std::string>> &bitmapPathByKey,
    std::unordered_map<std::string, std::optional<MapAssetBitmapPixelsResult>> &pixelsByKey,
    Engine::AssetScaleTier *pLoadedTier = nullptr
)
{
    const std::string cacheKey =
        directoryPath + "|" + toLowerCopy(textureName) + "|" + (applyTransparencyKey ? "transparent" : "opaque");
    const auto cachedPixelsIt = pixelsByKey.find(cacheKey);

    if (cachedPixelsIt != pixelsByKey.end())
    {
        if (!cachedPixelsIt->second)
        {
            return std::nullopt;
        }

        width = cachedPixelsIt->second->width;
        height = cachedPixelsIt->second->height;
        if (pLoadedTier != nullptr)
        {
            *pLoadedTier = cachedPixelsIt->second->assetScaleTier;
        }
        return cachedPixelsIt->second->pixels;
    }

    const std::optional<std::string> bitmapPath =
        findBitmapPath(
            assetFileSystem,
            directoryPath,
            textureName,
            directoryAssetPathsByPath,
            bitmapPathByKey);

    if (!bitmapPath)
    {
        pixelsByKey[cacheKey] = std::nullopt;
        return std::nullopt;
    }

    const std::optional<std::vector<uint8_t>> bitmapBytes = assetFileSystem.readBinaryFile(*bitmapPath);

    if (!bitmapBytes || bitmapBytes->empty())
    {
        pixelsByKey[cacheKey] = std::nullopt;
        return std::nullopt;
    }

    Engine::ImageDecodeOptions decodeOptions = {};
    decodeOptions.applyPaletteZeroTransparencyKey = applyTransparencyKey;
    decodeOptions.applyTealTransparencyKey = applyTransparencyKey;

    const std::optional<Engine::ImagePixelsBgra> image =
        Engine::decodeImagePixelsBgra(*bitmapBytes, *bitmapPath, decodeOptions);

    if (!image)
    {
        pixelsByKey[cacheKey] = std::nullopt;
        return std::nullopt;
    }

    width = image->width;
    height = image->height;
    const Engine::AssetScaleTier loadedTier = Engine::assetScaleTierFromResolvedPath(*bitmapPath);
    if (pLoadedTier != nullptr)
    {
        *pLoadedTier = loadedTier;
    }
    pixelsByKey[cacheKey] = MapAssetBitmapPixelsResult{width, height, image->pixels, loadedTier};
    return image->pixels;
}

void appendDecorationScriptBillboardTextures(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::optional<ScriptedEventProgram> &localEventProgram,
    const std::optional<ScriptedEventProgram> &globalEventProgram,
    std::optional<DecorationBillboardSet> &billboardSet,
    std::unordered_map<std::string, std::unordered_map<std::string, std::string>> &directoryAssetPathsByPath,
    std::unordered_map<std::string, std::optional<std::string>> &bitmapPathByKey,
    std::unordered_map<std::string, std::optional<MapAssetBitmapPixelsResult>> &pixelsByKey
)
{
    if (!billboardSet)
    {
        return;
    }

    std::vector<std::string> spriteNames;

    if (localEventProgram)
    {
        spriteNames.insert(
            spriteNames.end(),
            localEventProgram->spriteNames().begin(),
            localEventProgram->spriteNames().end());
    }

    if (globalEventProgram)
    {
        spriteNames.insert(
            spriteNames.end(),
            globalEventProgram->spriteNames().begin(),
            globalEventProgram->spriteNames().end());
    }

    std::sort(spriteNames.begin(), spriteNames.end());
    spriteNames.erase(std::unique(spriteNames.begin(), spriteNames.end()), spriteNames.end());

    if (spriteNames.empty())
    {
        return;
    }

    const Engine::AssetScaleTier decorationAssetScaleTier =
        assetFileSystem.getAssetScaleTier(Engine::AssetScaleCategory::Decorations);

    for (const std::string &spriteName : spriteNames)
    {
        uint16_t spriteId = 0;

        if (const DecorationEntry *pDecoration = billboardSet->decorationTable.findByInternalName(spriteName))
        {
            spriteId = pDecoration->spriteId;
        }
        else if (const std::optional<uint16_t> frameIndex =
                     billboardSet->spriteFrameTable.findFrameIndexBySpriteName(spriteName))
        {
            spriteId = *frameIndex;
        }

        if (spriteId == 0)
        {
            continue;
        }

        const std::vector<std::string> textureNames = billboardSet->spriteFrameTable.collectTextureNames(spriteId);

        for (const std::string &textureName : textureNames)
        {
            bool alreadyPresent = false;

            for (const OutdoorBitmapTexture &texture : billboardSet->textures)
            {
                if (toLowerCopy(texture.textureName) == toLowerCopy(textureName))
                {
                    alreadyPresent = true;
                    break;
                }
            }

            if (alreadyPresent)
            {
                continue;
            }

            int textureWidth = 0;
            int textureHeight = 0;
            const std::optional<std::vector<uint8_t>> pixels =
                loadBitmapPixelsBgra(
                    assetFileSystem,
                    "Data/sprites",
                    textureName,
                    textureWidth,
                    textureHeight,
                    true,
                    directoryAssetPathsByPath,
                    bitmapPathByKey,
                    pixelsByKey);

            if (!pixels || textureWidth <= 0 || textureHeight <= 0)
            {
                continue;
            }

            OutdoorBitmapTexture texture = {};
            texture.textureName = toLowerCopy(textureName);
            texture.width = Engine::scalePhysicalPixelsToLogical(textureWidth, decorationAssetScaleTier);
            texture.height = Engine::scalePhysicalPixelsToLogical(textureHeight, decorationAssetScaleTier);
            texture.physicalWidth = textureWidth;
            texture.physicalHeight = textureHeight;
            updateBitmapAlphaInfo(texture, *pixels);
            texture.pixels = *pixels;
            billboardSet->textures.push_back(std::move(texture));
        }
    }
}

void appendIndoorScriptTextures(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::optional<ScriptedEventProgram> &localEventProgram,
    const std::optional<ScriptedEventProgram> &globalEventProgram,
    std::optional<IndoorTextureSet> &indoorTextureSet,
    std::unordered_map<std::string, std::unordered_map<std::string, std::string>> &directoryAssetPathsByPath,
    std::unordered_map<std::string, std::optional<std::string>> &bitmapPathByKey,
    std::unordered_map<std::string, std::optional<MapAssetBitmapPixelsResult>> &pixelsByKey
)
{
    if (!indoorTextureSet)
    {
        return;
    }

    std::vector<std::string> textureNames;

    if (localEventProgram)
    {
        textureNames.insert(
            textureNames.end(),
            localEventProgram->textureNames().begin(),
            localEventProgram->textureNames().end());
    }

    if (globalEventProgram)
    {
        textureNames.insert(
            textureNames.end(),
            globalEventProgram->textureNames().begin(),
            globalEventProgram->textureNames().end());
    }

    std::sort(textureNames.begin(), textureNames.end());
    textureNames.erase(std::unique(textureNames.begin(), textureNames.end()), textureNames.end());

    for (const std::string &textureName : textureNames)
    {
        bool alreadyPresent = false;

        for (const OutdoorBitmapTexture &texture : indoorTextureSet->textures)
        {
            if (toLowerCopy(texture.textureName) == textureName)
            {
                alreadyPresent = true;
                break;
            }
        }

        if (alreadyPresent)
        {
            continue;
        }

        if (std::optional<OutdoorBitmapTexture> cooked = loadCookedSurfaceTexture(
                assetFileSystem, textureName, directoryAssetPathsByPath, bitmapPathByKey, nullptr))
        {
            indoorTextureSet->textures.push_back(std::move(*cooked));
            continue;
        }

        int textureWidth = 0;
        int textureHeight = 0;
        Engine::AssetScaleTier loadedTier = Engine::AssetScaleTier::X1;
        const std::optional<std::vector<uint8_t>> pixels =
            loadBitmapPixelsBgra(
                assetFileSystem,
                "Data/bitmaps",
                textureName,
                textureWidth,
                textureHeight,
                false,
                directoryAssetPathsByPath,
                bitmapPathByKey,
                pixelsByKey,
                &loadedTier);

        if (!pixels || textureWidth <= 0 || textureHeight <= 0)
        {
            continue;
        }

        OutdoorBitmapTexture texture = {};
        texture.textureName = textureName;
        texture.width = Engine::scalePhysicalPixelsToLogical(textureWidth, loadedTier);
        texture.height = Engine::scalePhysicalPixelsToLogical(textureHeight, loadedTier);
        texture.physicalWidth = textureWidth;
        texture.physicalHeight = textureHeight;
        updateBitmapAlphaInfo(texture, *pixels);
        texture.pixels = *pixels;
        indoorTextureSet->textures.push_back(std::move(texture));
    }
}

void logIndoorDoors(
    const IndoorMapData &indoorMapData,
    const MapDeltaData &mapDeltaData
)
{
        std::cout << "  door_records:\n";

    for (size_t doorIndex = 0; doorIndex < mapDeltaData.doors.size(); ++doorIndex)
    {
        const MapDeltaDoor &door = mapDeltaData.doors[doorIndex];
        bool hasValidVertex = false;
        int minX = 0;
        int minY = 0;
        int minZ = 0;
        int maxX = 0;
        int maxY = 0;
        int maxZ = 0;
        int64_t sumX = 0;
        int64_t sumY = 0;
        int64_t sumZ = 0;
        uint32_t validVertexCount = 0;

        for (uint16_t vertexId : door.vertexIds)
        {
            if (vertexId >= indoorMapData.vertices.size())
            {
                continue;
            }

            const IndoorVertex &vertex = indoorMapData.vertices[vertexId];

            if (!hasValidVertex)
            {
                minX = maxX = vertex.x;
                minY = maxY = vertex.y;
                minZ = maxZ = vertex.z;
                hasValidVertex = true;
            }
            else
            {
                if (vertex.x < minX)
                {
                    minX = vertex.x;
                }

                if (vertex.y < minY)
                {
                    minY = vertex.y;
                }

                if (vertex.z < minZ)
                {
                    minZ = vertex.z;
                }

                if (vertex.x > maxX)
                {
                    maxX = vertex.x;
                }

                if (vertex.y > maxY)
                {
                    maxY = vertex.y;
                }

                if (vertex.z > maxZ)
                {
                    maxZ = vertex.z;
                }
            }

            sumX += vertex.x;
            sumY += vertex.y;
            sumZ += vertex.z;
            ++validVertexCount;
        }

        std::cout << "    door=" << doorIndex
                  << " slot=" << door.slotIndex
                  << " id=" << door.doorId
                  << " attr=0x" << std::hex << door.attributes << std::dec
                  << " state=" << door.state
                  << " trig_ms=" << door.timeSinceTriggered
                  << " dir=(" << door.directionX << "," << door.directionY << "," << door.directionZ << ")"
                  << " move=" << door.moveLength
                  << " open=" << door.openSpeed
                  << " close=" << door.closeSpeed
                  << " verts=" << door.numVertices
                  << " faces=" << door.numFaces
                  << " sectors=" << door.numSectors
                  << " offsets=" << door.numOffsets
                  << " valid_verts=" << validVertexCount;

        if (hasValidVertex && validVertexCount > 0)
        {
            std::cout << " center=("
                      << (sumX / static_cast<int64_t>(validVertexCount)) << ","
                      << (sumY / static_cast<int64_t>(validVertexCount)) << ","
                      << (sumZ / static_cast<int64_t>(validVertexCount)) << ")"
                      << " bounds=("
                      << minX << "," << minY << "," << minZ << ")->("
                      << maxX << "," << maxY << "," << maxZ << ")";
        }

        std::cout << '\n';
    }
}
}

bool GameDataLoader::load(const Engine::AssetFileSystem &assetFileSystem)
{
    return loadInternal(assetFileSystem, MapLoadPurpose::Full, true);
}

void GameDataLoader::setActiveWorldId(const std::string &worldId)
{
    const std::string normalizedWorldId = normalizeWorldId(worldId);

    if (m_activeWorldId != normalizedWorldId)
    {
        m_mapAssetLoadSharedCache = {};
        m_knownSkyNames.reset();
        m_resolvedMergedSkyTextureNameByKey.clear();
        m_scriptBitmapDirectoryAssetPathsByPath.clear();
        m_scriptBitmapPathByKey.clear();
        m_scriptBitmapPixelsByKey.clear();
    }

    m_activeWorldId = normalizedWorldId;
}

void GameDataLoader::setActiveRuleset(const RulesetDefinition &ruleset, AdventureScenario scenario)
{
    if (m_activeScenario != scenario)
    {
        m_pActorModelManifest.reset();
        m_activeScenario = scenario;
    }

    m_activeRuleset = ruleset;
    m_appliedRulesetContributions.clear();
    // The cached decoration rows carry the ruleset's edits.
    m_mapAssetLoadSharedCache.decorationRows.reset();
    setSkillDisplayNameOverrides(ruleset.skillNames);
    recordActiveRulesetSchema();
}

void GameDataLoader::recordActiveRulesetSchema()
{
    // A ruleset's saves need its package at the schema they were written with ("rulesets/<id>").
    std::erase_if(m_loadedContentPackageSchemas,
        [](const auto &entry) { return entry.first.starts_with(RulesetContentPackagePrefix); });

    if (m_activeRuleset.id != StandardRulesetId)
    {
        m_loadedContentPackageSchemas[RulesetContentPackagePrefix + m_activeRuleset.id] =
            m_activeRuleset.contentSchemaVersion;
    }
}

void GameDataLoader::setNamedMods(std::vector<NamedModManifest> mods)
{
    m_namedMods = std::move(mods);
    // The cached decoration rows carry the mods' rows.
    m_mapAssetLoadSharedCache.decorationRows.reset();
}

namespace
{
// The mods' actor_models and actor_sounds files, each with the descriptors its mod adds (monster_descriptors).
std::vector<ActorModelManifest::ModBindings> contentModActorModelBindings(const std::vector<ContentModManifest> &mods,
    const ContentModTableProvenance *pDescriptors, const MonsterTable &monsters)
{
    std::vector<ActorModelManifest::ModBindings> bindings;

    for (const ContentModManifest &mod : mods)
    {
        const ContentModBinding *pModels = mod.findBinding("actor_models");
        const ContentModBinding *pSounds = mod.findBinding("actor_sounds");

        if (pModels == nullptr && pSounds == nullptr)
        {
            continue;
        }

        ActorModelManifest::ModBindings binding;
        binding.modId = mod.id;
        binding.modelsPath = pModels != nullptr ? Engine::AssetFileSystem::privateModPath(mod.id, pModels->path)
                                                : std::string();
        binding.soundsPath = pSounds != nullptr ? Engine::AssetFileSystem::privateModPath(mod.id, pSounds->path)
                                                : std::string();

        for (size_t index = 0; pDescriptors != nullptr && index < pDescriptors->records.size(); ++index)
        {
            const ContentModRecordOrigin &origin = pDescriptors->records[index];
            const std::optional<uint32_t> number = contentModMonsterNumber(origin.key);
            const MonsterEntry *pMonster = number ? monsters.findById(int16_t(*number)) : nullptr;

            if (origin.source.mod == mod.id && pMonster != nullptr)
            {
                binding.descriptors.push_back(pMonster->internalName);
            }
        }

        bindings.push_back(std::move(binding));
    }

    return bindings;
}
}

void GameDataLoader::setContentMods(std::vector<ContentModManifest> mods)
{
    m_contentMods = std::move(mods);
    m_contentModProvenance.clear();
    m_contentModProblems.clear();
    m_contentModSaveRecord = {};
    // The mods' monsters and their model bindings are read again with the next manifest, their decorations with the
    // next map load.
    m_pActorModelManifest.reset();
    m_mapAssetLoadSharedCache.decorationRows.reset();

    for (const ContentModManifest &mod : m_contentMods)
    {
        if (!mod.isTranslationAddOn())
        {
            m_contentModSaveRecord.mods.push_back(
                {mod.id, mod.versionText, mod.apiMajor, mod.apiMinor, mod.saveSchema, mod.gameplayFingerprint});
            for (const ContentIdClaim &claim : contentModFixedClaims(mod))
            {
                m_contentModSaveRecord.owners.push_back({claim.domain, mod.id, claim.id});
            }
            m_contentModSaveRecord.facts.push_back(savedContentModFacts(mod));
        }
    }
}

const ContentModTableProvenance *GameDataLoader::contentModProvenance(const std::string &table) const
{
    const auto provenance = m_contentModProvenance.find(table);
    return provenance != m_contentModProvenance.end() ? &provenance->second : nullptr;
}

const std::vector<std::string> &GameDataLoader::contentModProblems() const
{
    return m_contentModProblems;
}

const std::vector<ContentModManifest> &GameDataLoader::contentMods() const
{
    return m_contentMods;
}

const ContentModSaveRecord &GameDataLoader::contentModSaveRecord() const
{
    return m_contentModSaveRecord;
}

bool GameDataLoader::loadContentModHandIns()
{
    m_contentHandIns.clear();
    m_contentTopicLines.clear();

    // Every topic a mod adds gets its event in the global script (contentModTopicsLua).
    for (const ContentModRecordOrigin &origin : m_contentModProvenance["npc_topics"].records)
    {
        const std::string prefix = "engine:npc_topic/";
        const uint32_t topicId = static_cast<uint32_t>(std::stoul(origin.key.substr(prefix.size())));

        if (const std::optional<NpcDialogTable::ResolvedTopic> topic = m_npcDialogTable.getTopicById(topicId))
        {
            // The answer is the npc_texts record's: its adder's, or a mod's that patched it.
            m_contentTopicLines.push_back({origin.source.mod, topicId, topic->topic, topic->text, topic->textId,
                topic->textId != 0 ? m_contentModProvenance["npc_texts"].fieldOwner(
                    "engine:npc_text/" + std::to_string(topic->textId), "text") : std::string()});
        }
    }

    const ContentModTableDescriptor *pDescriptor = findContentModTable("hand_ins");

    if (pDescriptor == nullptr || !contentModsTouch("hand_ins"))
    {
        return true;
    }

    std::vector<std::vector<std::string>> rows;
    std::string error;

    if (!applyContentModTable(*pDescriptor, rows)
        || !readContentModHandIns(rows, m_contentModProvenance["hand_ins"], m_contentHandIns, error))
    {
        if (!error.empty())
        {
            m_contentModProblems.push_back(error);
            std::cerr << "Mods: " << error << '\n';
        }

        return false;
    }

    const ContentModTableProvenance &topics = m_contentModProvenance["npc_topics"];
    std::vector<std::string> problems;

    for (const ContentModHandIn &handIn : m_contentHandIns)
    {
        const std::string where = handIn.source.text() + ": hand-in of topic " + std::to_string(handIn.topic) + ": ";
        const ContentModRecordOrigin *pTopic = topics.findRecord("engine:npc_topic/" + std::to_string(handIn.topic));

        if (pTopic == nullptr || pTopic->source.mod != handIn.mod)
        {
            problems.push_back(where + "the topic is not one the mod adds (npc_topics): a hand-in answers its own "
                "mod's topic");
        }
        else if (const std::optional<NpcDialogTable::ResolvedTopic> topic = m_npcDialogTable.getTopicById(handIn.topic);
            topic && topic->textId != 0)
        {
            problems.push_back(where + "the topic has text " + std::to_string(topic->textId) + "; give it text 0, "
                "the hand-in speaks (its text and not_ready_text)");
        }

        const auto modOf = [this](const std::string &id)
        {
            return std::find_if(m_contentMods.begin(), m_contentMods.end(),
                [&id](const ContentModManifest &mod) { return mod.id == id; });
        };
        const ContentModTableProvenance &items = m_contentModProvenance["items"];

        // An item of the game, or of a mod the one that named it reaches (the hand-in's mod, or the mod whose patch
        // set the field): another mod's item is there only while that mod is on.
        for (const auto &[itemId, namer] : {std::pair(handIn.consumeItem, handIn.ownerOf(handIn.consumeItemMod)),
                 std::pair(handIn.rewardItem, handIn.ownerOf(handIn.rewardItemMod))})
        {
            const ContentModRecordOrigin *pItem =
                itemId != 0 ? items.findRecord("engine:item/" + std::to_string(itemId)) : nullptr;
            const auto namerMod = modOf(namer);

            if (itemId != 0 && m_itemTable.get(itemId) == nullptr)
            {
                problems.push_back(where + "the game has no item " + std::to_string(itemId));
            }
            else if (pItem != nullptr && namerMod != m_contentMods.end() && !namerMod->reaches(pItem->source.mod))
            {
                problems.push_back(where + "item " + std::to_string(itemId) + " belongs to mod " + pItem->source.mod
                    + ": add it to the requires of " + namer + " to name it");
            }
        }

        // A mod changes only its own QBits; it may read anyone's.
        const auto owner = modOf(handIn.mod);

        for (const std::vector<uint32_t> *pChanged : {&handIn.setQBits, &handIn.clearQBits})
        {
            for (const uint32_t qbit : *pChanged)
            {
                const bool owned = owner != m_contentMods.end()
                    && std::any_of(owner->idRanges.begin(), owner->idRanges.end(), [qbit](const ContentModIdRange &range)
                        { return range.domain == "qbits" && qbit >= range.begin && qbit <= range.end; });

                if (!owned)
                {
                    problems.push_back(where + "QBit " + std::to_string(qbit) + " is not inside the mod's idRanges "
                        "qbits: a hand-in sets and clears only its own mod's QBits");
                }
            }
        }
    }

    for (const std::string &problem : problems)
    {
        m_contentModProblems.push_back(problem);
        std::cerr << "Mods: " << problem << '\n';
    }

    return problems.empty();
}

bool GameDataLoader::checkContentBolsterMaps(const Engine::AssetFileSystem &assetFileSystem)
{
    bool valid = true;

    for (const ContentModRecordOrigin &origin : m_contentModProvenance["bolster_maps"].records)
    {
        const std::string prefix = "engine:bolster_map/";
        const uint32_t mapId = static_cast<uint32_t>(std::stoul(origin.key.substr(prefix.size())));
        const MapStatsEntry *pMap = m_mapStats.findById(mapId);

        if (pMap == nullptr || pMap->contentOwner != origin.source.mod)
        {
            const std::string problem = origin.source.text() + ": bolster_maps " + std::to_string(mapId)
                + ": the map is not one of the mod's own new maps (map_stats and maps: kind new)";
            m_contentModProblems.push_back(problem);
            std::cerr << "Mods: " << problem << '\n';
            valid = false;
        }
    }

    // Every new map of a mod belongs to a continent: a party defeated there wakes on the continent's death map, and
    // the journal, news and MAW's levels follow it. Its own bolster_maps row names it; a map without one (releases
    // packed before 2026-12-20 have none for their dungeons) is on its world's continent, the continent of the world's
    // start map (contentModWorldContinent), as Map Studio's pack writes it. Refused only when neither says one.
    m_contentMapWorldContinents.clear();
    const std::vector<WorldManifest> *pWorlds = mountedWorldManifests(assetFileSystem);

    for (const MapStatsEntry &map : m_mapStats.getEntries())
    {
        if (map.contentOwner.empty())
        {
            continue;
        }

        const MergedBolsterMapEntry *pRow = m_mergedBolsterMapTable.findById(static_cast<uint32_t>(map.id));
        uint32_t continent = pRow != nullptr ? pRow->continent : 0;

        if (continent == 0 && pWorlds != nullptr)
        {
            const auto world = std::find_if(pWorlds->begin(), pWorlds->end(), [&map](const WorldManifest &manifest)
                { return normalizeWorldId(manifest.id) == normalizeWorldId(map.worldId); });
            const MapStatsEntry *pStart =
                world != pWorlds->end() ? m_mapStats.findByFileName(world->start.mapFileName) : nullptr;
            const MergedBolsterMapEntry *pStartRow = pStart != nullptr && pStart->contentOwner.empty()
                ? m_mergedBolsterMapTable.findById(static_cast<uint32_t>(pStart->id))
                : nullptr;
            continent = pStartRow != nullptr ? pStartRow->continent : 0;

            if (continent != 0)
            {
                m_contentMapWorldContinents[static_cast<uint32_t>(map.id)] = continent;
            }
        }

        const std::string problem = continent == 0
            ? contentModMapWithoutContinentProblem(map.contentOwner, map.fileName, map.id)
            : m_mergedContinentSettingTable.findById(continent) == nullptr
            ? map.contentOwner + ": its new map " + map.fileName + " is on continent " + std::to_string(continent)
                + ", which continent_settings has no row for"
            : std::string();

        if (!problem.empty())
        {
            m_contentModProblems.push_back(problem);
            std::cerr << "Mods: " << problem << '\n';
            valid = false;
        }
    }

    return valid;
}

bool GameDataLoader::checkContentModCharacters(const Engine::AssetFileSystem &assetFileSystem)
{
    const bool recruits = std::any_of(m_contentHandIns.begin(), m_contentHandIns.end(),
        [](const ContentModHandIn &handIn) { return handIn.recruit != 0; });

    if (!contentModsTouch("character_data") && !contentModsTouch("roster") && !recruits)
    {
        return true;
    }

    // Only what the mods touch was kept: the full tables when either is asked for.
    std::vector<std::vector<std::string>> characterRows = m_contentCharacterRows;
    std::vector<std::vector<std::string>> rosterRows = m_contentRosterRows;

    if ((characterRows.empty() && !loadTextTableRows(assetFileSystem, engineDataTablePath("character_data.txt"),
            characterRows))
        || (rosterRows.empty() && (!loadTextTableRows(assetFileSystem, engineDataTablePath("roster.txt"), rosterRows)
            || !appendWorldTableRows(assetFileSystem, "roster", 0, rosterRows))))
    {
        return false;
    }

    // An icon of the mod's own: its PNG, or a portrait frame its face atlas lists (a release leaves those PNGs out).
    const auto modIconExists = [&assetFileSystem](const std::string &mod, const std::string &icon)
    {
        const std::string modRoot = Engine::AssetFileSystem::privateModPath(mod, "");
        const auto own = [&modRoot](const std::string &path) { return path.starts_with(modRoot); };
        const std::vector<std::string> paths = assetFileSystem.privateModIconPaths(icon + ".png");
        const std::string manifest = contentModFaceAtlasManifestName(icon);
        const std::vector<std::string> atlases = manifest.empty() ? std::vector<std::string>()
                                                                  : assetFileSystem.privateModIconPaths(manifest);
        const auto atlas = std::find_if(atlases.begin(), atlases.end(), own);
        const std::optional<std::string> text = atlas != atlases.end() ? assetFileSystem.readTextFile(*atlas)
                                                                       : std::nullopt;
        const std::vector<std::string> frames = text ? contentModFaceAtlasFrames(*text) : std::vector<std::string>();
        return std::any_of(paths.begin(), paths.end(), own)
            || std::find(frames.begin(), frames.end(), contentModPathKey(icon)) != frames.end();
    };
    std::vector<std::string> warnings;
    std::vector<std::string> problems = contentModCharacterProblems(characterRows,
        m_contentModProvenance["character_data"], rosterRows, m_contentModProvenance["roster"], m_contentHandIns,
        modIconExists, warnings);
    // A portrait of another mod is there only while that mod is on: the picture's writer requires it.
    const std::vector<std::string> ownerProblems = contentModRosterPictureOwnerProblems(rosterRows,
        m_contentModProvenance["roster"], m_contentModProvenance["character_data"],
        [this](const std::string &writer, const std::string &owner)
        {
            const auto mod = std::find_if(m_contentMods.begin(), m_contentMods.end(),
                [&writer](const ContentModManifest &candidate) { return candidate.id == writer; });
            return mod != m_contentMods.end() && mod->reaches(owner);
        });
    problems.insert(problems.end(), ownerProblems.begin(), ownerProblems.end());
    m_contentCharacterRows.clear();
    m_contentRosterRows.clear();

    // An adventurer's class is one the game has (the roster names it as the class table does).
    for (const ContentModRecordOrigin &record : m_contentModProvenance["roster"].records)
    {
        const std::optional<uint32_t> id = contentModRosterNumber(record.key);
        const RosterEntry *pEntry = id ? m_rosterTable.get(*id) : nullptr;

        if (pEntry != nullptr && !m_classSkillTable.hasClass(pEntry->className))
        {
            problems.push_back(record.source.text() + ": roster " + std::to_string(*id) + ": class '"
                + pEntry->className + "' is no class of the game (class_multipliers.txt: Ranger, Cleric, ...)");
        }
    }

    for (const std::string &warning : warnings)
    {
        std::cerr << "Mods: " << warning << '\n';
    }

    for (const std::string &problem : problems)
    {
        m_contentModProblems.push_back(problem);
        std::cerr << "Mods: " << problem << '\n';
    }

    return problems.empty();
}

bool GameDataLoader::checkContentModAttachments(const Engine::AssetFileSystem &assetFileSystem)
{
    std::vector<std::string> problems;
    // The keys of the game's own records of each table numbers are attached from, read once: the base table's rows and
    // those the mounted worlds add to it (Xeen's destinations 401-499), as the composed table holds them.
    std::map<std::string, std::set<std::string>> gameKeys;
    const std::vector<WorldManifest> *pWorlds = mountedWorldManifests(assetFileSystem);
    const auto gameRecords = [&assetFileSystem, &gameKeys, pWorlds](const std::string &table)
        -> const std::set<std::string> &
    {
        auto found = gameKeys.find(table);

        if (found == gameKeys.end())
        {
            std::set<std::string> keys;
            const ContentModTableDescriptor *pValues = findContentModTable(table);
            const auto addKeys = [&assetFileSystem, &keys, pValues](const std::string &path)
            {
                const std::optional<std::string> text = assetFileSystem.readTextFile(path);
                const std::optional<Engine::TextTable> rows =
                    text ? Engine::TextTable::parseTabSeparated(*text) : std::nullopt;

                for (size_t rowIndex = 0; rows && rowIndex < rows->getRowCount(); ++rowIndex)
                {
                    if (const std::optional<ContentModRowIdentity> identity = pValues->identify(rows->getRow(rowIndex)))
                    {
                        keys.insert(identity->key);
                    }
                }
            };

            if (pValues != nullptr)
            {
                addKeys(pValues->sourcePath);
            }

            for (size_t worldIndex = 0; pValues != nullptr && pWorlds != nullptr && worldIndex < pWorlds->size();
                 ++worldIndex)
            {
                const WorldManifest &world = (*pWorlds)[worldIndex];

                for (const TableContributionDefinition &contribution : world.tableContributions)
                {
                    // Rows renumbered as they load (their own id columns) are not in the base table's layout.
                    if (findContentModTableOfWorldFile(contribution.path) == pValues && contribution.sourceIdColumn == 0
                        && contribution.canonicalIdColumn == 0)
                    {
                        addKeys("worlds/" + world.id + "/" + contribution.path);
                    }
                }
            }

            found = gameKeys.emplace(table, std::move(keys)).first;
        }

        return found->second;
    };

    for (const std::string &table : contentModTableNames())
    {
        const ContentModTableDescriptor *pDescriptor = findContentModTable(table);
        const ContentModTableProvenance *pProvenance = contentModProvenance(table);

        if (pDescriptor == nullptr || pProvenance == nullptr || pDescriptor->slotGroups.empty())
        {
            continue;
        }

        for (const ContentModFieldOrigin &origin : pProvenance->fields)
        {
            // An attached number: a field of a slot group that no patch wrote.
            const ContentModSlotGroup *pGroup = origin.patched ? nullptr : pDescriptor->findSlotGroup(origin.field);

            if (pGroup == nullptr || pGroup->valueTable.empty())
            {
                continue;
            }

            const std::string valueKey = pGroup->valueKeyPrefix + origin.value;
            const ContentModTableProvenance *pValues = contentModProvenance(pGroup->valueTable);
            const ContentModRecordOrigin *pValue = pValues != nullptr ? pValues->findRecord(valueKey) : nullptr;
            const auto mod = std::find_if(m_contentMods.begin(), m_contentMods.end(),
                [&origin](const ContentModManifest &candidate) { return candidate.id == origin.source.mod; });

            // A number no record has: the game's, the mod's own or a required mod's.
            if (pValue == nullptr && !gameRecords(pGroup->valueTable).contains(valueKey))
            {
                problems.push_back(origin.source.text() + ": " + table + " " + origin.key + ": attaches "
                    + pGroup->valueKind + " " + origin.value + ", which neither the game nor a mod that is on has (a "
                    "mod's record needs that mod required)");
            }
            // Another mod's record is there only while that mod is on, which `requires` alone makes sure of.
            else if (pValue != nullptr && mod != m_contentMods.end() && !mod->reaches(pValue->source.mod))
            {
                problems.push_back(origin.source.text() + ": " + table + " " + origin.key + ": attaches "
                    + pGroup->valueKind + " " + origin.value + " of mod " + pValue->source.mod
                    + ": add it to this mod's requires to attach it");
            }
        }
    }

    for (const std::string &problem : problems)
    {
        m_contentModProblems.push_back(problem);
        std::cerr << "Mods: " << problem << '\n';
    }

    return problems.empty();
}

bool GameDataLoader::checkContentModReferences()
{
    std::vector<std::string> problems;
    const auto reaches = [this](const std::string &writer, const std::string &owner)
    {
        const auto mod = std::find_if(m_contentMods.begin(), m_contentMods.end(),
            [&writer](const ContentModManifest &candidate) { return candidate.id == writer; });
        return writer.empty() || (mod != m_contentMods.end() && mod->reaches(owner));
    };
    // A topic's answer: a text of the game, of the topic's writer or of a mod it requires.
    const ContentModTableProvenance *pTexts = contentModProvenance("npc_texts");

    if (const ContentModTableProvenance *pTopics = contentModProvenance("npc_topics"))
    {
        const std::string prefix = "engine:npc_topic/";

        for (const auto &[key, writer] : pTopics->writersOf({"text"}))
        {
            const std::optional<NpcDialogTable::ResolvedTopic> topic = key.starts_with(prefix)
                ? m_npcDialogTable.getTopicById(static_cast<uint32_t>(std::stoul(key.substr(prefix.size()))))
                : std::nullopt;

            if (!topic || topic->textId == 0)
            {
                continue;
            }

            const std::string where = writer.text() + ": npc_topics " + key.substr(prefix.size()) + ": its text "
                + std::to_string(topic->textId);
            const ContentModRecordOrigin *pText = pTexts != nullptr
                ? pTexts->findRecord("engine:npc_text/" + std::to_string(topic->textId)) : nullptr;

            if (!m_npcDialogTable.getText(topic->textId))
            {
                problems.push_back(where + " is no npc_texts record of the game or of a mod that is on");
            }
            else if (pText != nullptr && !reaches(writer.mod, pText->source.mod))
            {
                problems.push_back(where + " belongs to mod " + pText->source.mod + ": add it to this mod's requires "
                    "to answer with it");
            }
        }
    }

    // A transport location's map: a map the registry holds, of the game, of the location's writer or of a mod it
    // requires (the trip arrives there).
    if (const ContentModTableProvenance *pLocations = contentModProvenance("transport_locations"))
    {
        for (const auto &[key, writer] : pLocations->writersOf({"map"}))
        {
            const std::string prefix = "engine:transport_location/";
            const std::string number = key.starts_with(prefix) ? key.substr(prefix.size()) : std::string();
            const auto location = std::find_if(m_mergedTransportLocationTable.entries().begin(),
                m_mergedTransportLocationTable.entries().end(), [&number](const MergedTransportLocationEntry &entry)
                { return std::to_string(entry.id) == number; });

            if (location == m_mergedTransportLocationTable.entries().end())
            {
                continue;
            }

            const std::string where = writer.text() + ": transport_locations " + number + ": its map "
                + location->mapName;
            const MapStatsEntry *pMap = m_mapStats.findByFileName(location->mapName);

            if (pMap == nullptr)
            {
                problems.push_back(where + " is no map the game knows (a mod's map needs that mod on and required)");
            }
            else if (!reaches(writer.mod, pMap->contentOwner))
            {
                problems.push_back(where + " is a map of mod " + pMap->contentOwner + ": require that mod to travel "
                    "there");
            }
        }
    }

    for (const std::string &problem : problems)
    {
        m_contentModProblems.push_back(problem);
        std::cerr << "Mods: " << problem << '\n';
    }

    return problems.empty();
}

bool GameDataLoader::checkContentModHouses()
{
    const ContentModTableProvenance *pHouses = contentModProvenance("houses");

    if (pHouses == nullptr)
    {
        return true;
    }

    const auto hasRule = [this](const std::string &name, uint32_t id)
    {
        const auto &sections = m_mergedHouseRuleTable.sections();
        const auto section = std::find_if(sections.begin(), sections.end(),
            [&name](const MergedHouseRuleSection &candidate) { return candidate.name == name; });
        return section != sections.end()
            && std::any_of(section->numericRows.begin(), section->numericRows.end(),
                [id](const std::vector<int32_t> &row) { return !row.empty() && row[0] == static_cast<int32_t>(id); });
    };

    std::vector<std::string> problems;
    for (const auto &[key, writer] : pHouses->writersOf({"type", "type_index", "map", "price_multiplier"}))
    {
        const std::string prefix = "engine:house/";
        const uint32_t houseId = static_cast<uint32_t>(std::stoul(key.substr(prefix.size())));
        if (const HouseEntry *pHouse = m_houseTable.get(houseId))
        {
            checkContentModHouseRules(writer, houseId, pHouse->type, pHouse->typeIndex, pHouse->mapId,
                pHouse->priceMultiplier, hasRule, problems);
        }
    }

    for (const std::string &problem : problems)
    {
        m_contentModProblems.push_back(problem);
        std::cerr << "Mods: " << problem << '\n';
    }

    return problems.empty();
}

bool GameDataLoader::checkContentModMediaAndLinks(const Engine::AssetFileSystem &assetFileSystem)
{
    if (m_contentMods.empty())
    {
        return true;
    }

    // The sounds a house may name: the game's (the engine's and the mounted worlds' sounds.txt rows, by number and
    // lower case name) and the mods' (by owner), read once a house names one.
    struct KnownSounds
    {
        std::set<uint32_t> gameNumbers;
        std::set<std::string> gameNames;
        std::vector<ContentModSound> modSounds;
    };
    std::optional<KnownSounds> known;
    const auto knownSounds = [&]() -> const KnownSounds &
    {
        if (known)
        {
            return *known;
        }

        known.emplace();
        std::vector<std::vector<std::string>> rows;
        std::vector<std::vector<std::string>> worldRows;
        std::string error;

        if (loadTextTableRows(assetFileSystem, engineDataTablePath("sounds.txt"), rows))
        {
            loadWorldSoundRows(assetFileSystem, rows, worldRows, error);
        }

        rows.insert(rows.end(), worldRows.begin(), worldRows.end());

        for (const std::vector<std::string> &row : rows)
        {
            const std::string name = row.empty() ? std::string() : toLowerCopy(trimCopy(row[0]));
            const std::string number = row.size() > 1 ? trimCopy(row[1]) : std::string();

            if (name.empty() || name.front() == '/' || number.empty()
                || !std::all_of(number.begin(), number.end(), [](unsigned char c) { return std::isdigit(c) != 0; }))
            {
                continue;
            }

            known->gameNumbers.insert(static_cast<uint32_t>(std::stoul(number.substr(0, 9))));
            known->gameNames.insert(name);
        }

        loadContentModSounds(assetFileSystem, known->modSounds);
        return *known;
    };
    const auto findMod = [this](const std::string &id) -> const ContentModManifest *
    {
        const auto mod = std::find_if(m_contentMods.begin(), m_contentMods.end(),
            [&id](const ContentModManifest &candidate) { return candidate.id == id; });
        return mod != m_contentMods.end() ? &*mod : nullptr;
    };
    Engine::DirectoryAssetPathCache directories;
    Engine::AssetPathLookupCache paths;
    std::optional<std::vector<ContentModRow>> movies;
    const auto exists = [&](const std::string &domain, uint32_t id)
    {
        if (domain == "items")
        {
            return m_itemTable.get(id) != nullptr;
        }
        if (domain == "characters")
        {
            return m_characterDollTable.getCharacter(id) != nullptr;
        }
        if (domain == "voices")
        {
            // The original voice sets have no display names. Sparse columns between sets are not voices.
            const auto &entries = m_mergedCharacterVoiceTable.entries();
            return std::any_of(entries.begin(), entries.end(), [id](const MergedCharacterVoiceEntry &entry)
            {
                return id < entry.soundIdsByVoiceSetId.size() && entry.soundIdsByVoiceSetId[id] != 0;
            });
        }
        if (domain == "objects")
        {
            return id <= 32767 && m_objectTable.findByObjectId(int16_t(id)) != nullptr;
        }
        if (domain == "transport_locations")
        {
            const auto &locations = m_mergedTransportLocationTable.entries();
            return std::any_of(locations.begin(), locations.end(),
                [id](const MergedTransportLocationEntry &location) { return location.id == id; });
        }
        if (domain == "npc_texts")
        {
            return m_npcDialogTable.getText(id).has_value();
        }
        if (domain == "npc_greetings")
        {
            return m_npcDialogTable.getGreeting(id) != nullptr;
        }
        if (domain == "transitions")
        {
            return m_transitionTable.get(id) != nullptr;
        }
        if (domain == "houses")
        {
            return m_houseTable.get(id) != nullptr;
        }
        if (domain == "maps")
        {
            return m_mapStats.findById(id) != nullptr;
        }
        if (domain == "sounds")
        {
            return knownSounds().gameNumbers.contains(id);
        }
        if (domain == "house_movies")
        {
            if (!movies)
            {
                movies.emplace();
                loadTextTableRows(assetFileSystem, engineDataTablePath("house_movies.txt"), *movies);
                appendWorldTableRows(assetFileSystem, "house_movies", 0, *movies);
            }
            return std::any_of(movies->begin(), movies->end(), [id](const ContentModRow &row)
                { return row.size() > 1 && row[0] == std::to_string(id) && !row[1].empty(); });
        }
        return false;
    };
    std::vector<std::string> problems = contentModLinkProblems(m_contentMods, exists,
        [this](const std::string &file) { return m_mapStats.findByFileName(file) != nullptr; },
        [&](const std::string &stem)
        {
            return assetFileSystem.exists("Videos/Houses/" + stem + ".ogv")
                || assetFileSystem.exists("Anims/mightdod/" + stem + ".ogv")
                || assetFileSystem.exists("Videos/Transitions/" + stem + ".ogv");
        });
    const ContentModTableProvenance *pHouses = contentModProvenance("houses");
    std::vector<ContentModRecordOrigin> houses;
    if (pHouses)
    {
        houses = pHouses->records;
    }
    if (const auto *pAnimations = contentModProvenance("house_animations"))
    {
        for (const auto &[key, source] : pAnimations->writersOf({"enter_sound", "sound_base"}))
        {
            houses.push_back({key, source});
        }
    }

    for (const ContentModRecordOrigin &origin : houses)
    {
        const uint32_t houseId = std::stoul(origin.key.substr(origin.key.rfind('/') + 1));
        const HouseEntry *pHouse = m_houseTable.get(houseId);
        const ContentModManifest *pMod = findMod(origin.source.mod);

        if (pHouse == nullptr || pMod == nullptr)
        {
            continue;
        }

        const std::string where = origin.source.text() + ": house " + std::to_string(houseId) + ": ";

        // As the dialogue finds it: the icon lookup, which serves the mod's assets/icons_x2/ after the game's icons.
        if (origin.key.starts_with("engine:house/") && !pHouse->pictureName.empty())
        {
            const std::optional<std::string> found = Engine::findCookedOrImageAssetPath(
                assetFileSystem, "Data/icons", pHouse->pictureName, directories, paths);
            std::optional<std::string> iconOwner;

            if (found)
            {
                const std::string modsPrefix = found->starts_with("/") ? "/@mods/" : "@mods/";
                const size_t end = found->find('/', modsPrefix.size());
                iconOwner = found->starts_with(modsPrefix) && end != std::string::npos
                    ? found->substr(modsPrefix.size(), end - modsPrefix.size()) : std::string();
            }

            if (const std::string problem = contentModPictureProblem(pMod->id, pHouse->pictureName, iconOwner);
                !problem.empty())
            {
                problems.push_back(where + "picture: " + problem);
            }
        }

        // A mod's sound counts when it is the mod's own or a required mod's.
        const auto modSoundReachable = [&](const auto &matches)
        {
            const std::vector<ContentModSound> &modSounds = knownSounds().modSounds;
            return std::any_of(modSounds.begin(), modSounds.end(), [&](const ContentModSound &sound)
                { return matches(sound) && pMod->reaches(sound.mod); });
        };

        if (!pHouse->enterSoundName.empty())
        {
            const std::string name = toLowerCopy(pHouse->enterSoundName);

            if (!knownSounds().gameNames.contains(name)
                && !modSoundReachable([&name](const ContentModSound &sound) { return sound.name == name; }))
            {
                problems.push_back(where + "enter_sound '" + pHouse->enterSoundName + "' is no sound of the game "
                    "(sounds.txt) nor of the mod's sounds table or a mod it requires");
            }
        }

        if (pHouse->houseSoundBaseId != 0)
        {
            const uint32_t greeting = pHouse->houseSoundBaseId + 1;

            if (!knownSounds().gameNumbers.contains(greeting)
                && !modSoundReachable([greeting](const ContentModSound &sound) { return sound.soundId == greeting; }))
            {
                problems.push_back(where + "sound_base " + std::to_string(pHouse->houseSoundBaseId) + ": its greeting "
                    + std::to_string(greeting) + " (sound_base + 1) is no sound of the game nor of the mod's sounds "
                    "table or a mod it requires");
            }
        }
    }

    for (const std::string &problem : problems)
    {
        m_contentModProblems.push_back(problem);
        std::cerr << "Mods: " << problem << '\n';
    }

    return problems.empty();
}

bool GameDataLoader::composeContentModItems(
    const std::vector<ContentModRow> &randomItemRows,
    std::vector<std::vector<std::string>> &itemRows,
    std::vector<KeyedTableContributionRows> &effectContributions)
{
    // The cells of items.txt that ItemTable::load reads for these.
    constexpr size_t PackageColumn = 17;
    constexpr size_t ContentFlagsColumn = 20;
    constexpr size_t EffectProfileColumn = 25;
    const auto idOf = [](const std::string &key)
    {
        return static_cast<uint32_t>(std::stoul(key.substr(key.rfind('/') + 1)));
    };
    std::map<uint32_t, std::string> owners;

    if (const ContentModTableProvenance *pItems = contentModProvenance("items"))
    {
        for (const ContentModRecordOrigin &origin : pItems->records)
        {
            owners.emplace(idOf(origin.key), origin.source.mod);
        }
    }

    // Each mod's item_effects rows, composed on no rows of the game, become its contribution with its items range;
    // the profile they share with their item is the game's to give.
    std::map<uint32_t, std::string> profiles;
    std::vector<std::string> problems;
    const ContentModTableDescriptor *pEffects = findContentModTable("item_effects");

    if (pEffects != nullptr && contentModsTouch("item_effects"))
    {
        std::vector<std::vector<std::string>> rows;

        if (!applyContentModTable(*pEffects, rows))
        {
            return false;
        }

        const ContentModTableProvenance &provenance = m_contentModProvenance["item_effects"];
        std::map<std::string, KeyedTableContributionRows> byMod;

        for (std::vector<std::string> &row : rows)
        {
            const std::optional<ContentModRowIdentity> identity = pEffects->identify(row);
            const ContentModRecordOrigin *pOrigin = identity ? provenance.findRecord(identity->key) : nullptr;

            if (pOrigin == nullptr)
            {
                continue;
            }

            const std::string &mod = pOrigin->source.mod;
            const uint32_t itemId = idOf(identity->key);
            const auto owner = owners.find(itemId);
            const auto manifest = std::find_if(m_contentMods.begin(), m_contentMods.end(),
                [&mod](const ContentModManifest &candidate) { return candidate.id == mod; });
            const ContentModIdRange *pRange = manifest != m_contentMods.end() ? manifest->findIdRange("items")
                                                                              : nullptr;

            if (owner == owners.end() || owner->second != mod || pRange == nullptr)
            {
                problems.push_back(pOrigin->source.text() + ": item_effects " + std::to_string(itemId) + ": the item "
                    "is not one the mod adds (items, inside its idRanges items): a mod gives bonuses to its own items");
                continue;
            }

            row.resize(std::max(row.size(), ContentModItemEffectProfileColumn + 1));
            row[ContentModItemEffectProfileColumn] = contentModItemEffectProfile(mod, itemId);
            profiles[itemId] = row[ContentModItemEffectProfileColumn];
            KeyedTableContributionRows &contribution = byMod[mod];
            contribution.packageId = mod;
            contribution.idRange = {"items", pRange->begin, pRange->end};
            contribution.idColumn = ContentModItemEffectItemColumn;
            contribution.rows.push_back(std::move(row));
        }

        for (auto &[mod, contribution] : byMod)
        {
            effectContributions.push_back(std::move(contribution));
        }
    }

    // Only an explicit random_items row opts a mod item into the shared loot pool. Keep the mod as the
    // item's package (save identity) and limit availability to the worlds the mod declares.
    std::set<std::string> weighted;
    if (const auto *pWeights = contentModProvenance("random_items"))
    {
        // Appends follow all engine and world rows. Use the final weights after every patch.
        for (size_t i = randomItemRows.size() - pWeights->records.size(); i < randomItemRows.size(); ++i)
        {
            const ContentModRow &row = randomItemRows[i];
            if (std::any_of(row.begin() + 2, row.begin() + 8, [](const std::string &value) { return value != "0"; }))
            {
                weighted.insert(row[0]);
            }
        }
    }
    for (std::vector<std::string> &row : itemRows)
    {
        if (owners.empty())
        {
            break;
        }

        const std::string idCell = row.empty() ? std::string() : trimCopy(row[0]);
        const bool numbered = !idCell.empty() && idCell.size() <= 9
            && std::all_of(idCell.begin(), idCell.end(), [](unsigned char c) { return std::isdigit(c) != 0; });

        if (!numbered)
        {
            continue;
        }

        const uint32_t itemId = static_cast<uint32_t>(std::stoul(idCell));
        const auto owner = owners.find(itemId);

        if (owner == owners.end())
        {
            continue;
        }

        row.resize(std::max(row.size(), EffectProfileColumn + 1));
        row[PackageColumn] = owner->second;
        std::string &flags = row[ContentFlagsColumn];
        bool noRandom = false;

        for (size_t begin = 0; begin <= flags.size();)
        {
            const size_t bar = std::min(flags.find('|', begin), flags.size());
            noRandom = noRandom || toLowerCopy(trimCopy(flags.substr(begin, bar - begin))) == "norandom";
            begin = bar + 1;
        }

        if (!noRandom && weighted.contains(idCell))
        {
            flags += flags.empty() ? "ModLoot" : "|ModLoot";
            for (const ContentModManifest &mod : m_contentMods)
            {
                if (mod.id == owner->second)
                {
                    for (const std::string &world : mod.worlds)
                    {
                        flags += "|World:" + world;
                    }
                    break;
                }
            }
        }
        else if (!noRandom)
        {
            flags += flags.empty() ? "NoRandom" : "|NoRandom";
        }

        if (const auto profile = profiles.find(itemId); profile != profiles.end())
        {
            row[EffectProfileColumn] = profile->second;
        }
    }

    for (const std::string &problem : problems)
    {
        m_contentModProblems.push_back(problem);
        std::cerr << "Mods: " << problem << '\n';
    }

    return problems.empty();
}

bool GameDataLoader::checkContentMapActors()
{
    std::vector<std::string> problems;
    // Which mod adds each monster a mod adds, by its number; the game's own are not listed.
    std::map<uint32_t, std::string> monsterMods;

    if (const ContentModTableProvenance *pStats = contentModProvenance("monster_stats"))
    {
        for (const ContentModRecordOrigin &record : pStats->records)
        {
            if (const std::optional<uint32_t> number = contentModMonsterNumber(record.key))
            {
                monsterMods.emplace(*number, record.source.mod);
            }
        }
    }

    for (auto &[mapFile, sets] : m_contentMapAdditions)
    {
        for (ContentModMapAdditionSet &set : sets)
        {
            const auto pMod = std::find_if(m_contentMods.begin(), m_contentMods.end(),
                [&set](const ContentModManifest &candidate) { return candidate.id == set.mod; });
            set.actorMonsterIds.resize(set.additions.size());

            for (size_t index = 0; index < set.additions.size() && index < set.monsterIds.size(); ++index)
            {
                const ContentModMapAddition &addition = set.additions[index];
                const bool spawn = addition.kind == ContentModMapAdditionSpawn;

                if (addition.kind != ContentModMapAdditionActor && !spawn)
                {
                    continue;
                }

                const std::string where = set.mod + " " + mapFile + " addition " + addition.id + " (line "
                    + std::to_string(addition.line) + "): ";
                // A picture names one monster; a spawn's family name its A, B and C (pictures "<family> A", ...).
                const MonsterTable::MonsterStatsEntry *pStats = m_monsterTable.findStatsByPictureName(addition.monster);
                const MonsterTable::MonsterStatsEntry *pFamily = pStats == nullptr && spawn
                    ? m_monsterTable.findStatsByPictureName(addition.monster + " A")
                    : nullptr;
                std::vector<int16_t> tiers;

                if (pStats != nullptr && m_monsterTable.findById(int16_t(pStats->id)) != nullptr)
                {
                    tiers = {int16_t(pStats->id)};
                }
                else if (pFamily != nullptr)
                {
                    for (int tier = 0; tier < 3; ++tier)
                    {
                        const int16_t id = int16_t(pFamily->id + tier);
                        const MonsterTable::MonsterStatsEntry *pTier = m_monsterTable.findStatsById(id);

                        if (pTier == nullptr || m_monsterTable.findById(id) == nullptr
                            || pTier->pictureName != addition.monster + " " + char('A' + tier))
                        {
                            tiers.clear();
                            break;
                        }

                        tiers.push_back(id);
                    }
                }

                if (tiers.empty())
                {
                    problems.push_back(where + (spawn ? "no monster or family has the picture or name '"
                        : "no monster of the game has the picture '") + addition.monster + "' (monster_data.txt"
                        + (spawn ? "; a family is the pictures' name without the tier, \"Goblin\" for Goblin A, B "
                            "and C)" : ")"));
                    continue;
                }

                // A mod's monster: this mod's own or one of a mod it requires.
                const auto owner = monsterMods.find(uint32_t(tiers.front()));

                if (owner != monsterMods.end() && owner->second != set.mod
                    && (pMod == m_contentMods.end()
                        || std::none_of(pMod->requirements.begin(), pMod->requirements.end(),
                            [&owner](const ContentModRequirement &requirement)
                            {
                                return requirement.id == owner->second;
                            })))
                {
                    problems.push_back(where + "monster '" + addition.monster + "' is mod " + owner->second
                        + "'s: require that mod to place it");
                    continue;
                }

                set.monsterIds[index] = tiers.front();
                std::vector<int16_t> &actors = set.actorMonsterIds[index];
                actors.clear();

                for (size_t point = 0; point < contentModAdditionPoints(addition).size(); ++point)
                {
                    actors.push_back(tiers.size() == 1
                        ? tiers.front() : int16_t(tiers.front() + (contentModSpawnTier(set.mod, addition.id, point)
                            - 'A')));
                }
            }
        }
    }

    for (const std::string &problem : problems)
    {
        std::cerr << "Mods: " << problem << '\n';
    }

    m_contentModProblems.insert(m_contentModProblems.end(), problems.begin(), problems.end());
    return problems.empty();
}

bool GameDataLoader::checkContentMapItems()
{
    std::vector<std::string> problems;
    const ContentModTableProvenance *pItems = contentModProvenance("items");

    for (const auto &[mapFile, sets] : m_contentMapAdditions)
    {
        for (const ContentModMapAdditionSet &set : sets)
        {
            const auto pMod = std::find_if(m_contentMods.begin(), m_contentMods.end(),
                [&set](const ContentModManifest &candidate) { return candidate.id == set.mod; });

            for (const ContentModMapAddition &addition : set.additions)
            {
                const std::string where = set.mod + " " + mapFile + " addition " + addition.id + " (line "
                    + std::to_string(addition.line) + "): ";

                for (const uint32_t itemId : addition.items)
                {
                    const ItemDefinition *pItem = m_itemTable.get(itemId);
                    const ContentModRecordOrigin *pOrigin =
                        pItems != nullptr ? pItems->findRecord("engine:item/" + std::to_string(itemId)) : nullptr;

                    if (pItem == nullptr)
                    {
                        problems.push_back(where + "no item has the number " + std::to_string(itemId) + " (items.txt)");
                    }
                    else if (pOrigin != nullptr && pOrigin->source.mod != set.mod
                        && (pMod == m_contentMods.end()
                            || std::none_of(pMod->requirements.begin(), pMod->requirements.end(),
                                [pOrigin](const ContentModRequirement &requirement)
                                {
                                    return requirement.id == pOrigin->source.mod;
                                })))
                    {
                        problems.push_back(where + "item " + std::to_string(itemId) + " is mod " + pOrigin->source.mod
                            + "'s: require that mod to place it");
                    }
                    else if (addition.kind == ContentModMapAdditionItem
                        && !m_objectTable.findDescriptionIdByObjectId(int16_t(pItem->spriteIndex)))
                    {
                        problems.push_back(where + "item " + std::to_string(itemId) + " has no object to lie on the "
                            "ground as (its items row's sprite names none of objects.txt)");
                    }
                }
            }
        }
    }

    for (const std::string &problem : problems)
    {
        std::cerr << "Mods: " << problem << '\n';
    }

    m_contentModProblems.insert(m_contentModProblems.end(), problems.begin(), problems.end());
    return problems.empty();
}

bool GameDataLoader::checkContentModMonsters(const Engine::AssetFileSystem &assetFileSystem)
{
    const ContentModTableProvenance *pStats = contentModProvenance("monster_stats");
    const ContentModTableProvenance *pDescriptors = contentModProvenance("monster_descriptors");
    const ContentModTableProvenance *pDrops = contentModProvenance("monster_drops");
    const ContentModTableProvenance *pItems = contentModProvenance("items");
    std::vector<std::string> problems;
    const auto findMod = [this](const std::string &id) -> const ContentModManifest *
    {
        const auto mod = std::find_if(m_contentMods.begin(), m_contentMods.end(),
            [&id](const ContentModManifest &candidate) { return candidate.id == id; });
        return mod != m_contentMods.end() ? &*mod : nullptr;
    };
    // The records of one of the two tables by number: the row's origin.
    const auto byNumber = [](const ContentModTableProvenance *pProvenance)
    {
        std::map<uint32_t, const ContentModRecordOrigin *> records;

        for (size_t index = 0; pProvenance != nullptr && index < pProvenance->records.size(); ++index)
        {
            if (const std::optional<uint32_t> number = contentModMonsterNumber(pProvenance->records[index].key))
            {
                records.emplace(*number, &pProvenance->records[index]);
            }
        }

        return records;
    };
    const std::map<uint32_t, const ContentModRecordOrigin *> stats = byNumber(pStats);
    const std::map<uint32_t, const ContentModRecordOrigin *> descriptors = byNumber(pDescriptors);
    const auto where = [](const ContentModSource &source)
    {
        return source.mod + " " + source.file + ":" + std::to_string(source.line) + ": ";
    };
    // The tier letter of a picture ("Blood Ghoul B": 'B') and its family ("Blood Ghoul"); 0 for none.
    const auto tierOf = [](const std::string &picture) -> std::pair<char, std::string>
    {
        if (picture.size() < 3 || picture[picture.size() - 2] != ' ' || picture.back() < 'A' || picture.back() > 'C')
        {
            return {0, {}};
        }

        return {picture.back(), picture.substr(0, picture.size() - 2)};
    };
    std::set<uint32_t> checkedFamilies;

    for (const auto &[number, pOrigin] : descriptors)
    {
        if (!stats.contains(number))
        {
            problems.push_back(where(pOrigin->source) + "monster " + std::to_string(number) + " has a "
                "monster_descriptors row and no monster_stats row: a mod adds both rows of a monster");
        }
    }

    for (const auto &[number, pOrigin] : stats)
    {
        const std::string &modId = pOrigin->source.mod;
        const std::string what = where(pOrigin->source) + "monster " + std::to_string(number) + ": ";
        const auto descriptor = descriptors.find(number);

        if (descriptor == descriptors.end() || descriptor->second->source.mod != modId)
        {
            problems.push_back(what + "the mod adds its monster_stats row and no monster_descriptors row: a mod adds "
                "both rows of a monster, under one number");
            continue;
        }

        const ContentModManifest *pMod = findMod(modId);
        const ContentModIdRange *pRange = pMod != nullptr ? pMod->findIdRange("monsters") : nullptr;

        if (pRange == nullptr || number < pRange->begin || number > pRange->end)
        {
            problems.push_back(what + (pRange == nullptr ? "a mod's monsters lie in its idRanges monsters, which it "
                "does not declare" : "it lies outside the mod's idRanges monsters"));
            continue;
        }

        const MonsterTable::MonsterStatsEntry *pEntry = m_monsterTable.findStatsById(int16_t(number));
        const MonsterEntry *pDescriptor = m_monsterTable.findById(int16_t(number));

        if (pEntry == nullptr || pDescriptor == nullptr)
        {
            problems.push_back(what + "the monster table did not read its rows");
            continue;
        }

        if (pEntry->pictureName != pDescriptor->internalName)
        {
            problems.push_back(what + "its picture '" + pEntry->pictureName + "' and its descriptor's internal_name '"
                + pDescriptor->internalName + "' differ: they are one name");
        }

        // A family is three numbers from one past a multiple of three (MonsterTable::relationIndexForMonsterId,
        // GameplayMonsterSpawn's tiers): A, B and C of one name, all the mod's.
        const uint32_t first = (number - 1) / 3 * 3 + 1;
        const auto [tier, family] = tierOf(pEntry->pictureName);

        if (tier != char('A' + (number - first)))
        {
            problems.push_back(what + "its picture '" + pEntry->pictureName + "' must end in ' "
                + char('A' + (number - first)) + "': it is that tier of the family " + std::to_string(first) + "-"
                + std::to_string(first + 2) + " (a family is A, B and C, its first number one past a multiple of "
                "three)");
        }
        else if (checkedFamilies.insert(first).second)
        {
            for (uint32_t kin = first; kin < first + 3; ++kin)
            {
                const auto kinStats = stats.find(kin);
                const MonsterTable::MonsterStatsEntry *pKin = m_monsterTable.findStatsById(int16_t(kin));

                if (kinStats == stats.end() || kinStats->second->source.mod != modId || pKin == nullptr)
                {
                    problems.push_back(what + "its family " + family + " needs " + family + " "
                        + char('A' + (kin - first)) + " as monster " + std::to_string(kin) + ", from the same mod: a "
                        "family is A, B and C");
                }
                else if (tierOf(pKin->pictureName).second != family)
                {
                    problems.push_back(what + "monster " + std::to_string(kin) + " of its family is '"
                        + pKin->pictureName + "', not " + family + ": a family's three monsters share one name");
                }
            }
        }

        for (const std::string &missile : {pEntry->attack1MissileType, pEntry->attack2MissileType})
        {
            if (missile.empty() || missile == "0")
            {
                continue;
            }
            const auto *pTokens = contentModProvenance("monster_projectiles");
            const auto *pToken = pTokens ? pTokens->findRecord("engine:monster_projectile/" + toLowerCopy(missile))
                                         : nullptr;
            if (m_monsterProjectileTable.findByToken(missile) == nullptr)
            {
                problems.push_back(what + "the missile '" + missile + "' is no token of monster_projectiles.txt");
            }
            else if (pToken && !pMod->reaches(pToken->source.mod))
            {
                problems.push_back(what + "the missile " + missile + " needs requires: " + pToken->source.mod);
            }
        }
    }

    // A model draws every mod monster: no billboards. Checked on the mods' own binding files alone (the models load
    // at preflight: checkContentModActorModels).
    const std::vector<ActorModelManifest::ModBindings> bindings = contentModActorModelBindings(
        m_contentMods, contentModProvenance("monster_descriptors"), m_monsterTable);

    if (!bindings.empty() || !stats.empty())
    {
        ActorModelManifest manifest;
        std::string error;

        if (!manifest.load(assetFileSystem, {}, {}, m_monsterTable, error, bindings))
        {
            problems.push_back(error);
        }
        else
        {
            for (const auto &[number, pOrigin] : stats)
            {
                const MonsterEntry *pDescriptor = m_monsterTable.findById(int16_t(number));

                if (pDescriptor != nullptr && !manifest.binds(pDescriptor->internalName))
                {
                    problems.push_back(where(pOrigin->source) + "monster " + std::to_string(number) + " '"
                        + pDescriptor->internalName + "' has no model: bind it in the mod's actor_models file "
                        "(mod.yml bindings), a mod's monsters are drawn by models");
                }
            }
        }
    }

    // Drops: of a monster of the game, the mod's or a required mod's, and of an item that exists.
    for (size_t index = 0; pDrops != nullptr && index < pDrops->records.size(); ++index)
    {
        const ContentModRecordOrigin &origin = pDrops->records[index];
        const std::optional<std::pair<uint32_t, uint32_t>> key = contentModMonsterDropKey(origin.key);
        const ContentModManifest *pMod = findMod(origin.source.mod);

        if (!key || pMod == nullptr)
        {
            continue;
        }

        const std::string what = where(origin.source) + "monster_drops " + std::to_string(key->first) + "/"
            + std::to_string(key->second) + ": ";
        const auto monsterOwner = stats.find(key->first);
        const std::string itemOwner = pItems != nullptr
            ? [&]() -> std::string
            {
                const ContentModRecordOrigin *pItem = pItems->findRecord("engine:item/" + std::to_string(key->second));
                return pItem != nullptr ? pItem->source.mod : std::string();
            }()
            : std::string();

        if (m_monsterTable.findStatsById(int16_t(key->first)) == nullptr)
        {
            problems.push_back(what + "no monster has the number " + std::to_string(key->first));
        }
        else if (monsterOwner != stats.end() && monsterOwner->second->source.mod != pMod->id
            && !pMod->requiresMod(monsterOwner->second->source.mod))
        {
            problems.push_back(what + "the monster belongs to mod " + monsterOwner->second->source.mod + ": add it "
                "to this mod's requires to give its monster a drop");
        }

        if (m_itemTable.get(key->second) == nullptr)
        {
            problems.push_back(what + "no item has the number " + std::to_string(key->second));
        }
        else if (!itemOwner.empty() && itemOwner != pMod->id && !pMod->requiresMod(itemOwner))
        {
            problems.push_back(what + "the item belongs to mod " + itemOwner + ": add it to this mod's requires to "
                "drop it");
        }
    }

    // Encounters of a mod's map rows name families that exist (else the map would spawn nothing, silently).
    const ContentModTableProvenance *pMaps = contentModProvenance("map_stats");
    std::set<std::string> encounterSlots;

    for (size_t index = 0; pMaps != nullptr && index < pMaps->records.size(); ++index)
    {
        for (const char *pSlot : {"encounter1", "encounter2", "encounter3"})
        {
            encounterSlots.insert(pMaps->records[index].key + "\n" + pSlot);
        }
    }

    for (size_t index = 0; pMaps != nullptr && index < pMaps->fields.size(); ++index)
    {
        const std::string &field = pMaps->fields[index].field;

        if (field.starts_with("encounter") && (field.ends_with("_picture") || field.ends_with("_monster")))
        {
            encounterSlots.insert(pMaps->fields[index].key + "\n" + field.substr(0, field.find('_')));
        }
    }

    for (const std::string &slot : encounterSlots)
    {
        const std::string key = slot.substr(0, slot.find('\n'));
        const std::string name = slot.substr(slot.find('\n') + 1);
        const ContentModRecordOrigin *pRecord = pMaps->findRecord(key);
        const MapStatsEntry *pMap = nullptr;

        for (const MapStatsEntry &entry : m_mapStats.getEntries())
        {
            pMap = entry.canonicalId == key ? &entry : pMap;
        }

        if (pMap == nullptr)
        {
            continue;
        }

        const MapEncounterInfo &encounter = name == "encounter1" ? pMap->encounter1
            : name == "encounter2" ? pMap->encounter2 : pMap->encounter3;
        // As MapAssetLoader picks the family: the picture, else the monster. Its namer is whoever wrote that field
        // (a patch), else the row's adder; a field of a game row no mod wrote names nothing of a mod's.
        const bool fromPicture = !encounter.pictureName.empty();
        const std::string family = trimCopy(fromPicture ? encounter.pictureName : encounter.monsterName);
        const ContentModFieldOrigin *pField = pMaps->findField(key, name + (fromPicture ? "_picture" : "_monster"));
        const ContentModSource source = pField != nullptr ? pField->source
                                                          : pRecord != nullptr ? pRecord->source : ContentModSource();

        if (family.empty() || family == "0")
        {
            continue;
        }

        const ContentModManifest *pNamer = findMod(source.mod);

        for (const char tier : {'A', 'B', 'C'})
        {
            const MonsterTable::MonsterStatsEntry *pTier = m_monsterTable.findStatsByPictureName(family + " " + tier);

            if (pTier == nullptr)
            {
                problems.push_back(where(source) + "map_stats " + key + ": " + name + " names the family '" + family
                    + "', which has no monster '" + family + " " + tier + "' (monster_stats picture): an encounter "
                    "needs A, B and C");
                break;
            }

            // Another mod's family is there only while that mod is on: the mod that names it requires it.
            const auto tierOwner = stats.find(uint32_t(pTier->id));

            if (pNamer != nullptr && tierOwner != stats.end() && !pNamer->reaches(tierOwner->second->source.mod))
            {
                problems.push_back(where(source) + "map_stats " + key + ": " + name + " names the family '" + family
                    + "' of mod " + tierOwner->second->source.mod + ": add it to this mod's requires to spawn its "
                    "monsters");
                break;
            }
        }
    }

    for (const std::string &problem : problems)
    {
        m_contentModProblems.push_back(problem);
        std::cerr << "Mods: " << problem << '\n';
    }

    return problems.empty();
}

bool GameDataLoader::checkContentModActorModels(const Engine::AssetFileSystem &assetFileSystem)
{
    const std::vector<ActorModelManifest::ModBindings> bindings = contentModActorModelBindings(
        m_contentMods, contentModProvenance("monster_descriptors"), m_monsterTable);

    if (bindings.empty())
    {
        return true;
    }

    // Each mod binding's files (model and textures, skins, clips) before any map loads it: a map's load quits on a
    // broken binding, a refused mod does not start.
    ActorModelManifest manifest;
    std::string error;

    if (!manifest.load(assetFileSystem, {}, {}, m_monsterTable, error, bindings))
    {
        m_contentModProblems.push_back(error);
        return false;
    }

    std::vector<std::string> problems;

    for (const ActorModelManifest::ModBindings &binding : bindings)
    {
        for (const std::string &descriptor : binding.descriptors)
        {
            std::string bindingError;

            if (manifest.binds(descriptor)
                && !manifest.checkBindingFiles(descriptor, m_monsterTable, bindingError))
            {
                problems.push_back(binding.modelsPath + ": " + descriptor + ": " + bindingError);
            }
        }
    }

    for (const std::string &problem : problems)
    {
        m_contentModProblems.push_back(problem);
        std::cerr << "Mods: " << problem << '\n';
    }

    return problems.empty();
}

const std::vector<ContentModMapAdditionSet> &GameDataLoader::contentMapAdditions(const std::string &mapFileName) const
{
    static const std::vector<ContentModMapAdditionSet> None;
    std::string key = mapFileName;
    std::transform(key.begin(), key.end(), key.begin(),
        [](unsigned char character) { return static_cast<char>(std::tolower(character)); });
    const auto additions = m_contentMapAdditions.find(key);
    return additions != m_contentMapAdditions.end() ? additions->second : None;
}

const std::vector<ContentModKillCredit> &GameDataLoader::contentKillCredits(const std::string &mapFileName) const
{
    static const std::vector<ContentModKillCredit> None;
    const std::string key = toLowerCopy(mapFileName);
    const auto credits = m_contentKillCredits.find(key);
    return credits != m_contentKillCredits.end() ? credits->second : None;
}

const std::unordered_map<int, std::string> &GameDataLoader::contentModMusicPaths() const
{
    return m_contentModMusicPaths;
}

std::vector<std::string> GameDataLoader::contentModLoadingPictures(const std::string &mapFileName) const
{
    return contentModMapLoadingPictures(m_contentModLoadingPictures, mapFileName);
}

std::string GameDataLoader::contentModMapLua(const std::string &mapFileName) const
{
    // The chests the additions placed when the map loaded (MapAssetInfo::contentModFirstChest).
    const uint32_t firstChest = m_selectedMap && toLowerCopy(m_selectedMap->map.fileName) == toLowerCopy(mapFileName)
        ? m_selectedMap->contentModFirstChest
        : 0;
    return contentModMapAdditionsLua(contentMapAdditions(mapFileName), firstChest)
        + contentModKillCreditsLua(contentKillCredits(mapFileName));
}

std::optional<std::string> GameDataLoader::composeMapLuaSource(
    const Engine::AssetFileSystem &assetFileSystem,
    const MapStatsEntry &map,
    const std::optional<std::string> &ownSource,
    std::string &resolvedPath) const
{
    const std::string generated = contentModMapLua(map.fileName);

    if (!ownSource && generated.empty())
    {
        return std::nullopt;
    }

    const std::string baseName = mapScriptBaseName(map.fileName);

    if (!ownSource)
    {
        resolvedPath = baseName + ".lua";
        return generated;
    }

    // A mod's own map's script runs as the mod's, in its environment (contentModMapScriptChunks), after the mods'
    // additions and kill credits; a map of the game's runs its script with its overlays, then those.
    const std::string own = !map.contentOwner.empty() ? std::string()
        : appendLuaScriptOverlays(assetFileSystem, baseName, activeRulesetRoot(), *ownSource, resolvedPath,
            activeScenarioRoot());
    return own + generated;
}

bool GameDataLoader::loadContentKillCredits(std::vector<std::string> &problems)
{
    m_contentKillCredits.clear();
    const ContentModTableDescriptor *pDescriptor = findContentModTable("kill_credits");

    if (pDescriptor == nullptr || !contentModsTouch("kill_credits"))
    {
        return true;
    }

    std::vector<std::vector<std::string>> rows;

    // A row that does not compose is reported by the composition.
    if (!applyContentModTable(*pDescriptor, rows))
    {
        return false;
    }

    const ContentModTableProvenance &provenance = m_contentModProvenance["kill_credits"];
    const auto numbers = [](const std::string &cell)
    {
        std::vector<uint32_t> values;
        std::istringstream stream(cell);
        uint32_t value = 0;

        while (stream >> value)
        {
            values.push_back(value);
        }

        return values;
    };

    for (const std::vector<std::string> &row : rows)
    {
        const std::optional<ContentModRowIdentity> identity = pDescriptor->identify(row);
        const ContentModRecordOrigin *pOrigin = identity ? provenance.findRecord(identity->key) : nullptr;

        if (pOrigin == nullptr)
        {
            continue;
        }

        const std::string map = toLowerCopy(row[ContentModKillCreditMapColumn]);
        const uint32_t group = static_cast<uint32_t>(std::stoul(row[ContentModKillCreditGroupColumn]));
        const std::string where = pOrigin->source.text() + ": kill_credits " + map + " group " + std::to_string(group)
            + ": ";
        const MapStatsEntry *pMap = m_mapStats.findByFileName(map);

        if (pMap == nullptr || pMap->contentOwner != pOrigin->source.mod)
        {
            problems.push_back(where + "the map is not one of the mod's own new maps (maps: kind new); on a map of "
                "the game, give the added actor on_killed");
            continue;
        }

        ContentModKillCredit credit;
        credit.mod = pOrigin->source.mod;
        credit.label = map + " group " + std::to_string(group);
        credit.group = group;
        credit.action.setQBits = numbers(row.size() > ContentModKillCreditSetColumn
            ? row[ContentModKillCreditSetColumn] : std::string());
        credit.action.clearQBits = numbers(row.size() > ContentModKillCreditClearColumn
            ? row[ContentModKillCreditClearColumn] : std::string());

        if (credit.action.setQBits.empty() && credit.action.clearQBits.empty())
        {
            problems.push_back(where + "it names no QBit to set or clear");
            continue;
        }

        m_contentKillCredits[map].push_back(std::move(credit));
    }

    // A map's kill credits take the events after its additions' (one band, numbered once) and a group no added
    // actor carries.
    for (auto &[map, credits] : m_contentKillCredits)
    {
        uint32_t nextEvent = ContentModMapEventFirst;
        std::set<uint32_t> addedGroups;

        for (const ContentModMapAdditionSet &set : contentMapAdditions(map))
        {
            for (const uint16_t eventId : set.eventIds)
            {
                nextEvent = eventId != 0 ? std::max<uint32_t>(nextEvent, eventId + 1u) : nextEvent;
            }

            addedGroups.insert(set.groupIds.begin(), set.groupIds.end());
        }

        for (ContentModKillCredit &credit : credits)
        {
            const std::string where = credit.mod + " kill_credits " + credit.label + ": ";

            if (addedGroups.contains(credit.group))
            {
                problems.push_back(where + "a mod that requires this one adds an actor with on_killed to the map, and "
                    "the game gives it this group (from " + std::to_string(ContentModMapGroupFirst) + "); give the "
                    "map's own actors a group below that");
            }

            if (nextEvent > ContentModMapEventLast)
            {
                problems.push_back(where + "the mods add more entrances and kill credits to the map than the game has "
                    "event numbers for");
                continue;
            }

            credit.eventId = static_cast<uint16_t>(nextEvent++);
        }
    }

    return true;
}

bool GameDataLoader::checkContentMapEvents(const Engine::AssetFileSystem &assetFileSystem)
{
    // The events each map gives the mods, and to which mod.
    std::map<std::string, std::vector<std::pair<uint16_t, std::string>>> givenEvents;

    for (const auto &[map, sets] : m_contentMapAdditions)
    {
        for (const ContentModMapAdditionSet &set : sets)
        {
            for (const uint16_t eventId : set.eventIds)
            {
                if (eventId != 0)
                {
                    givenEvents[map].emplace_back(eventId, set.mod);
                }
            }
        }
    }

    for (const auto &[map, credits] : m_contentKillCredits)
    {
        for (const ContentModKillCredit &credit : credits)
        {
            if (credit.eventId != 0)
            {
                givenEvents[map].emplace_back(credit.eventId, credit.mod);
            }
        }
    }

    std::string supportPath;
    const std::optional<std::string> supportSource =
        readFirstExistingText(assetFileSystem, buildLuaSupportPathCandidates(), supportPath);
    // The mods' scripts, each mod's on its own: one that does not load, or writes a QBit that is not the mod's, is
    // refused before the game starts.
    std::vector<std::string> problems = checkContentModScripts(assetFileSystem, m_contentMods, supportSource);

    for (const auto &[mapFile, events] : givenEvents)
    {
        const MapStatsEntry *pMap = m_mapStats.findByFileName(mapFile);

        if (pMap == nullptr)
        {
            continue;
        }

        // The map's own script as the map load reads it (sidecar scripts beside a working map's geometry aside).
        const std::string baseName = mapScriptBaseName(pMap->fileName);
        std::string resolvedPath;
        std::optional<std::string> ownSource = readFirstExistingText(assetFileSystem,
            pMap->contentOwner.empty() ? buildLuaScriptPathCandidates(baseName, false)
                                       : std::vector<std::string>{Engine::AssetFileSystem::privateModPath(
                                             pMap->contentOwner, contentModMapFilePath(baseName + ".lua"))},
            resolvedPath);

        if (!ownSource)
        {
            continue;
        }

        // A mod's own map's script runs as the mod's (mod Lua API).
        const std::string own = !pMap->contentOwner.empty() ? std::string()
            : appendLuaScriptOverlays(assetFileSystem, baseName, activeRulesetRoot(), *ownSource, resolvedPath,
                activeScenarioRoot());
        std::vector<std::string> chunkProblems;
        const std::vector<ModLuaChunk> ownChunks = pMap->contentOwner.empty() ? std::vector<ModLuaChunk>()
            : contentModMapScriptChunks(assetFileSystem, m_contentMods, pMap->fileName, pMap->contentOwner,
                chunkProblems);
        std::string worldCommonPath;
        const std::optional<std::string> worldCommonSource = readExistingTexts(assetFileSystem,
            buildLuaWorldCommonPathCandidates(assetFileSystem, pMap->worldId,
                worldSharedScriptPaths(assetFileSystem, pMap->worldId)),
            worldCommonPath);
        std::string error;
        const std::optional<ScriptedEventProgram> program = ScriptedEventProgram::loadFromLuaText(
            prependLuaSupport(supportSource, worldCommonSource, own), "@" + resolvedPath, ScriptedEventScope::Map,
            ownChunks, error, chunkProblems);

        if (!program)
        {
            // A script of the game that does not load is not the mods' to answer for; a mod's own map's is.
            if (!pMap->contentOwner.empty())
            {
                problems.push_back(pMap->contentOwner + " " + mapFile + ": the map's script does not load: " + error);
            }

            continue;
        }

        for (const auto &[eventId, mod] : events)
        {
            if (program->hasEvent(eventId))
            {
                problems.push_back(mod + " " + mapFile + ": the map's own script has event " + std::to_string(eventId)
                    + ", which the game gives the content mods' entrances and kill credits on this map (events "
                    + std::to_string(ContentModMapEventFirst) + "-" + std::to_string(ContentModMapEventLast)
                    + " must stay free in a map's script)");
            }
        }
    }

    checkContentModPrograms(assetFileSystem, supportSource, problems);

    for (const std::string &problem : problems)
    {
        m_contentModProblems.push_back(problem);
        std::cerr << "Mods: " << problem << '\n';
    }

    return problems.empty();
}

void GameDataLoader::checkContentModPrograms(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::optional<std::string> &supportSource,
    std::vector<std::string> &problems) const
{
    // A script the check of each mod alone reported already is not named twice.
    const auto addModErrors = [&problems](const std::vector<std::string> &modErrors, const std::string &program)
    {
        for (const std::string &modError : modErrors)
        {
            // "Mod <id>: <file>:<line>: ..." as the program reports it; "<id>: ..." as checkContentModScripts does.
            const std::string problem = modError.starts_with("Mod ") ? modError.substr(4) : modError;

            if (std::find(problems.begin(), problems.end(), problem) == problems.end())
            {
                problems.push_back(problem + " (beside every mod's script of " + program + ")");
            }
        }
    };

    // The global program as a map load builds it: the game's Global.lua with its overlays and the mods' topics and
    // hand-ins, then every mod's global script in the enabled order.
    std::vector<std::string> readProblems;
    const std::vector<ModLuaChunk> globalChunks =
        contentModGlobalScriptChunks(assetFileSystem, m_contentMods, readProblems);
    const std::string topics = contentModTopicsLua(m_contentTopicLines, m_contentHandIns);
    std::string globalPath;
    const std::optional<std::string> globalSource =
        readFirstExistingText(assetFileSystem, buildLuaScriptPathCandidates("Global", true), globalPath);
    std::string worldCommonPath;
    const std::optional<std::string> activeWorldCommon = readExistingTexts(assetFileSystem,
        buildLuaWorldCommonPathCandidates(assetFileSystem, m_activeWorldId,
            worldSharedScriptPaths(assetFileSystem, m_activeWorldId)),
        worldCommonPath);

    if (globalSource && (!globalChunks.empty() || !topics.empty()))
    {
        const std::string source = appendLuaGlobalScriptOverlays(assetFileSystem, activeRulesetRoot(), *globalSource,
            globalPath, activeScenarioRoot()) + topics;
        std::string error;
        std::vector<std::string> modErrors;
        const std::optional<ScriptedEventProgram> program = ScriptedEventProgram::loadFromLuaText(
            prependLuaSupport(supportSource, activeWorldCommon, source), "@" + globalPath, ScriptedEventScope::Global,
            globalChunks, error, modErrors);
        addModErrors(modErrors, "the global program");

        if (!program)
        {
            problems.push_back("the global script does not load with the mods' topics and hand-ins: " + error);
        }
    }

    // Each map a mod's script, addition or kill credit is for, as its load builds it: the map's script, the
    // generated events, and every mod's script for the map.
    std::set<std::string> maps;

    for (const auto &[map, sets] : m_contentMapAdditions)
    {
        maps.insert(toLowerCopy(map));
    }

    for (const auto &[map, credits] : m_contentKillCredits)
    {
        maps.insert(toLowerCopy(map));
    }

    for (const ContentModManifest &mod : m_contentMods)
    {
        for (const std::string &map : mod.scriptMaps)
        {
            if (!map.empty())
            {
                maps.insert(toLowerCopy(map));
            }
        }

        for (const ContentModMapEntry &map : mod.maps)
        {
            if (map.kind == ContentModMapKindNew)
            {
                maps.insert(toLowerCopy(map.file));
            }
        }
    }

    for (const std::string &mapFile : maps)
    {
        const MapStatsEntry *pMap = m_mapStats.findByFileName(mapFile);

        if (pMap == nullptr)
        {
            continue;
        }

        const std::string baseName = mapScriptBaseName(pMap->fileName);
        std::string resolvedPath;
        const std::optional<std::string> ownSource = readFirstExistingText(assetFileSystem,
            pMap->contentOwner.empty() ? buildLuaScriptPathCandidates(baseName, false)
                                       : std::vector<std::string>{Engine::AssetFileSystem::privateModPath(
                                             pMap->contentOwner, contentModMapFilePath(baseName + ".lua"))},
            resolvedPath);
        const std::optional<std::string> source = composeMapLuaSource(assetFileSystem, *pMap, ownSource, resolvedPath);
        const std::vector<ModLuaChunk> chunks =
            contentModMapScriptChunks(assetFileSystem, m_contentMods, pMap->fileName, pMap->contentOwner, readProblems);

        if (!source && chunks.empty())
        {
            continue;
        }

        if (!source)
        {
            resolvedPath = baseName + ".lua";
        }

        std::string worldCommonPathOfMap;
        const std::optional<std::string> worldCommon = readExistingTexts(assetFileSystem,
            buildLuaWorldCommonPathCandidates(assetFileSystem, pMap->worldId,
                worldSharedScriptPaths(assetFileSystem, pMap->worldId)),
            worldCommonPathOfMap);
        std::string error;
        std::vector<std::string> modErrors;
        const std::optional<ScriptedEventProgram> program = ScriptedEventProgram::loadFromLuaText(
            prependLuaSupport(supportSource, worldCommon, source.value_or(std::string())), "@" + resolvedPath,
            ScriptedEventScope::Map, chunks, error, modErrors);
        addModErrors(modErrors, mapFile);

        if (!program)
        {
            problems.push_back(mapFile + ": the map's script does not load with the mods' additions and scripts: "
                + error);
        }
    }
}

bool GameDataLoader::contentModsTouch(const std::string &table) const
{
    return std::any_of(m_contentMods.begin(), m_contentMods.end(),
        [&table](const ContentModManifest &mod)
        {
            return std::any_of(mod.tables.begin(), mod.tables.end(),
                [&table](const ContentModTableEntry &entry) { return entry.table == table; });
        });
}

bool GameDataLoader::applyContentModTable(
    const ContentModTableDescriptor &descriptor,
    std::vector<std::vector<std::string>> &rows)
{
    m_contentModProvenance.erase(descriptor.table);
    const std::vector<ContentModTableContribution> contributions =
        contentModTableContributions(m_contentMods, descriptor.table);

    if (contributions.empty())
    {
        return true;
    }

    ContentModTableProvenance provenance;
    std::vector<ContentModDiagnostic> diagnostics;

    if (!composeContentModTable(descriptor, contributions, rows, provenance, diagnostics))
    {
        // Under this ruleset and these worlds the mods do not compose: the selection is refused whole.
        for (const ContentModDiagnostic &diagnostic : diagnostics)
        {
            m_contentModProblems.push_back(diagnostic.text());
            std::cerr << "Mods: " << diagnostic.text() << '\n';
        }

        return false;
    }

    m_contentModProvenance.emplace(descriptor.table, std::move(provenance));
    return true;
}

bool GameDataLoader::applyContentModTables(const std::string &sourcePath, std::vector<std::vector<std::string>> &rows)
{
    if (m_contentMods.empty())
    {
        return true;
    }

    // map_stats needs the worlds' map files (loadMapStats), and the routes are sections of house_rules.txt
    // (applyContentModRouteSections).
    for (const std::string &table : contentModTableNames())
    {
        const ContentModTableDescriptor *pDescriptor = findContentModTable(table);

        if (pDescriptor == nullptr || pDescriptor->sourcePath != sourcePath || table == "map_stats"
            || table.ends_with("_routes") || !contentModsTouch(table))
        {
            continue;
        }

        if (!applyContentModTable(*pDescriptor, rows))
        {
            return false;
        }
    }

    return true;
}

bool GameDataLoader::applyContentModRouteSections(std::vector<std::vector<std::string>> &rows)
{
    // house_rules.txt is sections, each a title row ("Boats  Loc1 ...") and numbered rows; a section's table (the
    // routes, a mod's shop stock, training hall, Arcomage rules: ContentModHouseRuleSections) is composed on its own
    // section's rows and put back, the rows a mod appends at the section's end. A ruleset's patch of the file came
    // first (loadTextTableRows), so it never sees a mod's row; the worlds' rows follow (appendWorldHouseRuleRows).
    for (const ContentModHouseRuleSection &ruleSection : ContentModHouseRuleSections)
    {
        const std::string table = ruleSection.table;
        const std::string title = ruleSection.section;

        if (!contentModsTouch(table))
        {
            continue;
        }

        const auto isTitle = [](const std::vector<std::string> &row)
        {
            return !row.empty() && !row[0].empty()
                && !std::all_of(row[0].begin(), row[0].end(), [](unsigned char c) { return std::isdigit(c) != 0; });
        };
        const auto begin = std::find_if(rows.begin(), rows.end(),
            [title](const std::vector<std::string> &row) { return !row.empty() && trimCopy(row[0]) == title; });

        if (begin == rows.end())
        {
            m_contentModProblems.push_back(std::string(table) + ": house_rules.txt has no " + title + " section");
            return false;
        }

        const auto end = std::find_if(std::next(begin), rows.end(), isTitle);
        std::vector<std::vector<std::string>> section(begin, end);

        if (!applyContentModTable(*findContentModTable(table), section))
        {
            return false;
        }

        const auto erased = rows.erase(begin, end);
        rows.insert(erased, section.begin(), section.end());
    }

    return true;
}

bool GameDataLoader::bindContentModMaps(const Engine::AssetFileSystem &assetFileSystem)
{
    const ContentModTableProvenance *pProvenance = contentModProvenance("map_stats");
    // Each mod's new maps by the key of the row that must add them: world.<world>.map.<stem>.
    std::map<std::pair<std::string, std::string>, const ContentModMapEntry *> newMaps;
    std::vector<std::string> problems;

    for (const ContentModManifest &mod : m_contentMods)
    {
        for (const ContentModMapEntry &map : mod.maps)
        {
            if (map.kind == ContentModMapKindNew)
            {
                const std::string key = "world." + map.world + ".map." + map.file.substr(0, map.file.size() - 4);
                newMaps.emplace(std::pair(mod.id, key), &map);
            }
        }
    }

    // A row a mod added names a map that mod ships.
    if (pProvenance != nullptr)
    {
        for (const ContentModRecordOrigin &record : pProvenance->records)
        {
            if (!newMaps.contains(std::pair(record.source.mod, record.key)))
            {
                problems.push_back(record.source.text() + ": map_stats " + record.key + " adds a map its mod does not "
                    "ship: declare the map under maps: with kind new and put its file under maps/");
            }
        }
    }

    // A map a mod ships has its row from that mod, and reads its files from that mod's folder.
    for (const auto &[modAndKey, pMap] : newMaps)
    {
        const ContentModRecordOrigin *pRecord = pProvenance != nullptr ? pProvenance->findRecord(modAndKey.second)
                                                                       : nullptr;
        const MapStatsEntry *pEntry = m_mapStats.findByFileName(pMap->file);

        if (pRecord == nullptr || pRecord->source.mod != modAndKey.first || pEntry == nullptr
            || normalizeWorldId(pEntry->worldId) != normalizeWorldId(pMap->world))
        {
            problems.push_back(modAndKey.first + ": its new map " + pMap->file + " of world " + pMap->world
                + " has no row: append one to map_stats in the same mod, with world " + pMap->world);
            continue;
        }

        m_mapStats.setContentOwner(pMap->file, modAndKey.first);
    }

    // A script bound to a map runs only there: a map the registry holds, of the game, of the mod or of a mod it
    // requires (another mod's map is there only while that mod is on). checkContentModPrograms builds its program.
    for (const ContentModManifest &mod : m_contentMods)
    {
        for (size_t index = 0; index < mod.scripts.size() && index < mod.scriptMaps.size(); ++index)
        {
            const std::string &mapFile = mod.scriptMaps[index];

            if (mapFile.empty())
            {
                continue;
            }

            const MapStatsEntry *pMap = m_mapStats.findByFileName(mapFile);
            const std::string where = mod.id + " " + mod.scripts[index] + ": ";

            if (pMap == nullptr)
            {
                problems.push_back(where + "it runs on " + mapFile + ", which is no map the game knows (a mod's map "
                    "needs that mod on and required)");
            }
            else if (!mod.reaches(pMap->contentOwner))
            {
                problems.push_back(where + "it runs on " + mapFile + ", a map of mod " + pMap->contentOwner
                    + ": require that mod to run a script there");
            }
        }
    }

    // The additions to maps a mod does not own (ContentModMapAdditions.h): each to a map of the game or of a mod it
    // requires, on its terrain or in a sector of it, each decoration one of the game's or a reachable mod's, each
    // entrance to a map the registry holds (an indoor one at a point in a sector), and each entrance, chest and kill
    // hook an event number of the reserved band, given in the order of the mods and of their additions
    // (numberContentModMapAdditions).
    m_contentMapAdditions.clear();
    std::optional<DecorationTable> decorations;
    // The mods' sounds, read once when an ambient_sound addition names one.
    std::optional<std::vector<ContentModSound>> modSounds;
    // The indoor maps' geometry the additions stand in or lead to, each read once (nullopt: it could not be read).
    std::map<std::string, std::optional<IndoorMapData>> indoorMaps;
    const auto indoorGeometry = [&assetFileSystem, &indoorMaps](const MapStatsEntry &entry) -> const IndoorMapData *
    {
        auto found = indoorMaps.find(entry.fileName);

        if (found == indoorMaps.end())
        {
            const std::optional<std::string> path = MapAssetLoader::findMapFile(assetFileSystem, entry, entry.fileName);
            const std::optional<std::vector<uint8_t>> bytes =
                path ? assetFileSystem.readBinaryFile(*path) : std::nullopt;
            found = indoorMaps.emplace(entry.fileName,
                bytes ? IndoorMapDataLoader().loadFromBytes(*bytes) : std::nullopt).first;
        }

        return found->second ? &*found->second : nullptr;
    };

    // Where a party defeated on the mods' maps wakes (mod.yml `defeats`): the map, the place on it and the movie exist.
    for (const std::string &problem : contentModDefeatProblems(m_contentMods,
             [this](const std::string &file) { return m_mapStats.findByFileName(file) != nullptr; },
             [&assetFileSystem](const std::string &stem)
             {
                 const std::vector<std::string> movies = assetFileSystem.enumerate("Videos/Cutscenes");
                 return std::any_of(movies.begin(), movies.end(),
                     [&stem](const std::string &movie) { return toLowerCopy(movie) == stem + ".ogv"; });
             }))
    {
        problems.push_back(problem);
    }

    for (const ContentModManifest &mod : m_contentMods)
    {
        for (size_t index = 0; index < mod.defeats.size(); ++index)
        {
            const ContentModDefeat &defeat = mod.defeats[index];
            const MapStatsEntry *pWakeMap = m_mapStats.findByFileName(defeat.wakeMap);

            if (pWakeMap == nullptr)
            {
                continue;
            }

            const auto &[x, y, z] = defeat.position;
            const std::string place = mod.id + " mod.yml: defeats rule " + std::to_string(index + 1) + ": ["
                + std::to_string(x) + ", " + std::to_string(y) + ", " + std::to_string(z) + "] ";

            if (defeat.wakeMap.ends_with(".odm"))
            {
                if (std::abs(x) > ContentModOutdoorTerrainLimit || std::abs(y) > ContentModOutdoorTerrainLimit)
                {
                    problems.push_back(place + "lies outside the terrain of " + defeat.wakeMap);
                }
            }
            else if (const IndoorMapData *pGeometry = indoorGeometry(*pWakeMap); pGeometry == nullptr)
            {
                problems.push_back(place + "could not be checked: the geometry of " + defeat.wakeMap
                    + " could not be read");
            }
            else if (!MapAssetLoader::findContentModAdditionSector(*pGeometry, x, y, z))
            {
                problems.push_back(place + "lies in no sector of " + defeat.wakeMap + ": the party wakes on a floor "
                    "of the map");
            }
        }
    }

    for (const ContentModManifest &mod : m_contentMods)
    {
        for (const ContentModMapEntry &map : mod.maps)
        {
            if (map.kind != ContentModMapKindOverlay)
            {
                continue;
            }

            const std::string where = mod.id + " " + map.operationsPath;
            std::string error;
            std::optional<std::vector<ContentModMapAddition>> additions =
                parseContentModMapAdditions(map.operationsText, error);

            if (!additions)
            {
                problems.push_back(where + ": " + error);
                continue;
            }

            const MapStatsEntry *pTarget = m_mapStats.findByFileName(map.file);
            const bool required = pTarget != nullptr && std::any_of(mod.requirements.begin(), mod.requirements.end(),
                [pTarget](const ContentModRequirement &requirement) { return requirement.id == pTarget->contentOwner; });

            if (pTarget == nullptr || normalizeWorldId(pTarget->worldId) != normalizeWorldId(map.world))
            {
                problems.push_back(where + ": it adds to " + map.file + " of world " + map.world + ", which is no "
                    "map the game knows");
                continue;
            }

            if (pTarget->contentOwner == mod.id)
            {
                problems.push_back(where + ": " + map.file + " is the mod's own map: build what it adds into the map");
                continue;
            }

            if (!pTarget->contentOwner.empty() && !required)
            {
                problems.push_back(where + ": " + map.file + " is a map of mod " + pTarget->contentOwner + ": require "
                    "that mod to add to it");
                continue;
            }

            // Additions are records of the map's scene file: a map without one (a mod's map built with a legacy
            // companion only) would load without them.
            if (!MapAssetLoader::hasSceneFile(assetFileSystem, *pTarget))
            {
                const std::string stem = map.file.substr(0, map.file.size() - 4);
                problems.push_back(where + ": " + map.file + " has no scene file (" + stem + ".scene.yml), which "
                    "holds what a map's additions are added to: nothing can be added to this map");
                continue;
            }

            const IndoorMapData *pIndoorTarget = nullptr;

            if (map.file.ends_with(".blv"))
            {
                pIndoorTarget = indoorGeometry(*pTarget);

                if (pIndoorTarget == nullptr)
                {
                    problems.push_back(where + ": the geometry of " + map.file + " could not be read");
                    continue;
                }
            }

            if (!decorations)
            {
                if (!ensureDecorationRows(assetFileSystem))
                {
                    problems.push_back(where + ": the decoration table could not be read");
                    continue;
                }

                decorations.emplace();
                decorations->loadRows(*m_mapAssetLoadSharedCache.decorationRows);
            }

            ContentModMapAdditionSet set;
            set.mod = mod.id;
            set.map = map.file;

            for (const ContentModMapAddition &addition : *additions)
            {
                const std::string line = where + ":" + std::to_string(addition.line) + ": ";

                // Where it stands: on an outdoor map's terrain, in a sector of an indoor map.
                if (pIndoorTarget != nullptr && !addition.hasZ)
                {
                    problems.push_back(line + "an addition to an indoor map gives its height: at is [x, y, z]");
                }
                else
                {
                    for (const std::array<int, 2> &point : contentModAdditionPoints(addition))
                    {
                        const std::string place = "[" + std::to_string(point[0]) + ", " + std::to_string(point[1])
                            + (addition.hasZ ? ", " + std::to_string(addition.z) : std::string()) + "]";

                        if (pIndoorTarget == nullptr
                            && (std::abs(point[0]) > ContentModOutdoorTerrainLimit
                                || std::abs(point[1]) > ContentModOutdoorTerrainLimit))
                        {
                            problems.push_back(line + place + " lies outside the terrain: an outdoor map's x and y "
                                "are from -" + std::to_string(ContentModOutdoorTerrainLimit) + " to "
                                + std::to_string(ContentModOutdoorTerrainLimit));
                            break;
                        }

                        if (pIndoorTarget != nullptr
                            && !MapAssetLoader::findContentModAdditionSector(
                                *pIndoorTarget, point[0], point[1], addition.z))
                        {
                            problems.push_back(line + place + " lies in no sector of " + map.file + ": an indoor "
                                "addition stands on a floor of the map");
                            break;
                        }
                    }
                }

                const std::optional<uint16_t> decorationId = addition.decoration.empty() ? std::optional<uint16_t>(0)
                    : decorations->findIdByInternalName(addition.decoration);

                // A content mod's decoration: this mod's own or one of a mod it requires.
                const ContentModTableProvenance *pDecorationOrigins = contentModProvenance("decorations");
                const ContentModRecordOrigin *pOrigin = decorationId && pDecorationOrigins != nullptr
                    ? pDecorationOrigins->findRecord("engine:decoration/" + std::to_string(*decorationId + 1))
                    : nullptr;
                const bool reachable = pOrigin == nullptr || pOrigin->source.mod == mod.id
                    || std::any_of(mod.requirements.begin(), mod.requirements.end(),
                        [pOrigin](const ContentModRequirement &requirement)
                        {
                            return requirement.id == pOrigin->source.mod;
                        });

                if (!decorationId)
                {
                    problems.push_back(line + "no decoration of the game is named '" + addition.decoration
                        + "', nor one of the mod's or of a mod it requires");
                }
                else if (!reachable)
                {
                    problems.push_back(line + "decoration '" + addition.decoration + "' is mod "
                        + pOrigin->source.mod + "'s: require that mod to place it");
                }

                // An ambient sound: one of the mod's sounds (or of a mod it requires), or one of the game's.
                if (addition.kind == ContentModMapAdditionAmbientSound)
                {
                    if (!modSounds)
                    {
                        modSounds.emplace();
                        loadContentModSounds(assetFileSystem, *modSounds);
                    }

                    const auto modSound = std::find_if(modSounds->begin(), modSounds->end(),
                        [&addition](const ContentModSound &sound) { return sound.name == addition.sound; });
                    const std::optional<std::string> owner =
                        modSound != modSounds->end() ? std::optional<std::string>(modSound->mod) : std::nullopt;
                    const std::string problem = contentModAmbientSoundProblem(addition.sound, owner,
                        owner && mod.reaches(*owner), assetFileSystem.exists("audio/" + addition.sound + ".wav"));

                    if (!problem.empty())
                    {
                        problems.push_back(line + problem);
                    }
                }

                set.decorationIds.push_back(decorationId.value_or(0));
                const DecorationEntry *pDecoration =
                    addition.kind == ContentModMapAdditionDecoration && decorationId
                    ? decorations->resolveMapDecoration(*decorationId, addition.decoration).pEntry : nullptr;
                set.numberedDecorations.push_back(pDecoration != nullptr
                    && resolveInteractiveDecorationBindingSpec(*pDecoration, addition.decoration).has_value());
                set.monsterIds.push_back(0);
                set.actorMonsterIds.emplace_back();

                const MapStatsEntry *pDestination =
                    addition.travel ? m_mapStats.findByFileName(addition.travel->map) : nullptr;

                if (addition.travel && pDestination == nullptr)
                {
                    problems.push_back(line + "the entrance leads to " + addition.travel->map + ", which is no map "
                        "the game knows (a mod's map needs that mod on and required)");
                }
                else if (pDestination != nullptr && !mod.reaches(pDestination->contentOwner))
                {
                    // Another mod's map is there only while that mod is on, which `requires` alone makes sure of.
                    problems.push_back(line + "the entrance leads to " + addition.travel->map + ", a map of mod "
                        + pDestination->contentOwner + ": require that mod to lead there");
                }
                else if (pDestination != nullptr && addition.travel->map.ends_with(".blv"))
                {
                    // An indoor destination: a point on a floor of that map, where the party arrives.
                    const ContentModMapTravel &travel = *addition.travel;
                    const IndoorMapData *pDestinationGeometry = indoorGeometry(*pDestination);

                    if (pDestinationGeometry == nullptr)
                    {
                        problems.push_back(line + "the geometry of " + travel.map + " could not be read");
                    }
                    else if (!MapAssetLoader::findContentModAdditionSector(
                                 *pDestinationGeometry, travel.x, travel.y, travel.z))
                    {
                        problems.push_back(line + "the entrance leads to [" + std::to_string(travel.x) + ", "
                            + std::to_string(travel.y) + ", " + std::to_string(travel.z) + "], which lies in no "
                            "sector of " + travel.map);
                    }
                }
            }

            set.additions = std::move(*additions);
            m_contentMapAdditions[map.file].push_back(std::move(set));
        }
    }

    for (auto &[mapFile, sets] : m_contentMapAdditions)
    {
        for (const std::string &problem : numberContentModMapAdditions(sets))
        {
            problems.push_back(mapFile + ": " + problem);
        }
    }

    const bool creditsComposed = loadContentKillCredits(problems);
    const bool mediaComposed = bindContentModMedia(assetFileSystem, problems);

    for (const std::string &problem : problems)
    {
        m_contentModProblems.push_back(problem);
        std::cerr << "Mods: " << problem << '\n';
    }

    return creditsComposed && mediaComposed && problems.empty();
}

bool GameDataLoader::bindContentModMedia(
    const Engine::AssetFileSystem &assetFileSystem,
    std::vector<std::string> &problems)
{
    m_contentModMusicPaths.clear();
    m_contentModLoadingPictures.clear();

    if (m_contentMods.empty())
    {
        return true;
    }

    const auto findMod = [this](const std::string &modId) -> const ContentModManifest *
    {
        const auto found = std::find_if(m_contentMods.begin(), m_contentMods.end(),
            [&modId](const ContentModManifest &mod) { return mod.id == modId; });
        return found != m_contentMods.end() ? &*found : nullptr;
    };
    // A mod's file by its lower case path inside the mod, as the folder spells it; empty when it has none.
    const auto modFile = [&assetFileSystem](const std::string &modId, const std::string &loweredPath)
    {
        for (const std::string &file : assetFileSystem.privateModFiles(modId))
        {
            if (toLowerCopy(file) == loweredPath)
            {
                return file;
            }
        }

        return std::string();
    };
    bool composed = true;
    // The mods' tracks: the owner of each number.
    std::unordered_map<uint32_t, std::string> trackOwners;

    if (const ContentModTableDescriptor *pDescriptor = findContentModTable("music");
        pDescriptor != nullptr && contentModsTouch("music"))
    {
        std::vector<std::vector<std::string>> rows;
        composed = applyContentModTable(*pDescriptor, rows) && composed;

        for (const ContentModMusicTrack &track : contentModMusicTracks(rows, m_contentModProvenance["music"]))
        {
            const ContentModManifest *pMod = findMod(track.mod);
            const ContentModIdRange *pRange = pMod != nullptr ? pMod->findIdRange("music") : nullptr;
            const std::string file = modFile(track.mod, contentModMusicFile(track.name));
            const bool gameTrack = assetFileSystem.exists("Music/" + std::to_string(track.track) + ".mp3");
            const std::string problem = contentModMusicProblem(pRange, track, !file.empty(), gameTrack);

            if (!problem.empty())
            {
                problems.push_back(track.where + ": " + problem);
                continue;
            }

            trackOwners[track.track] = track.mod;
            m_contentModMusicPaths[static_cast<int>(track.track)] =
                Engine::AssetFileSystem::privateModPath(track.mod, file);
        }
    }

    // Each map that plays a mod's track is one of that mod's own maps, or of a mod that requires it.
    for (const MapStatsEntry &entry : m_mapStats.getEntries())
    {
        if (entry.redbookTrack < static_cast<int>(ContentModMusicFirstTrack))
        {
            continue;
        }

        const uint32_t track = static_cast<uint32_t>(entry.redbookTrack);
        const auto owner = trackOwners.find(track);
        const std::string trackOwner = owner != trackOwners.end() ? owner->second : std::string();
        const ContentModManifest *pMapMod = findMod(entry.contentOwner);
        const bool mayUse = pMapMod != nullptr && (trackOwner == pMapMod->id || pMapMod->requiresMod(trackOwner));
        const std::string problem =
            contentModMapMusicProblem(entry.fileName, entry.contentOwner, track, trackOwner, mayUse);

        if (!problem.empty())
        {
            problems.push_back(problem);
        }
    }

    if (const ContentModTableDescriptor *pDescriptor = findContentModTable("loading_pictures");
        pDescriptor != nullptr && contentModsTouch("loading_pictures"))
    {
        std::vector<std::vector<std::string>> rows;
        composed = applyContentModTable(*pDescriptor, rows) && composed;
        Engine::DirectoryAssetPathCache directories;
        Engine::AssetPathLookupCache paths;

        for (const ContentModLoadingPicture &picture :
            Game::contentModLoadingPictures(rows, m_contentModProvenance["loading_pictures"]))
        {
            const std::string where = picture.where + ": loading_pictures " + picture.map + ": ";
            const MapStatsEntry *pMap = m_mapStats.findByFileName(picture.map);

            if (pMap == nullptr || pMap->contentOwner != picture.mod)
            {
                problems.push_back(where + "the map is not one of the mod's own new maps (maps: kind new)");
                continue;
            }

            // As the loading screen finds it: the cooked page first, else the PNG.
            const std::optional<std::string> found =
                Engine::findCookedOrImageAssetPath(assetFileSystem, "Data/icons", picture.picture, directories, paths);
            std::optional<std::string> iconOwner;

            if (found)
            {
                const std::string prefix = found->starts_with("/") ? "/@mods/" : "@mods/";
                const size_t end = found->find('/', prefix.size());
                iconOwner = found->starts_with(prefix) && end != std::string::npos
                    ? found->substr(prefix.size(), end - prefix.size()) : std::string();
            }

            const std::string problem = contentModPictureProblem(picture.mod, picture.picture, iconOwner);
            std::vector<std::string> &pictures = m_contentModLoadingPictures[picture.map];

            if (!problem.empty())
            {
                problems.push_back(where + problem);
            }
            else if (pictures.size() >= ContentModLoadingPicturesPerMap)
            {
                problems.push_back(where + "a map has at most " + std::to_string(ContentModLoadingPicturesPerMap)
                    + " loading pictures");
            }
            else
            {
                pictures.push_back(picture.picture);
            }
        }
    }

    return composed;
}

const RulesetDefinition &GameDataLoader::activeRuleset() const
{
    return m_activeRuleset;
}

const std::set<std::string> &GameDataLoader::appliedRulesetContributions() const
{
    return m_appliedRulesetContributions;
}

AdventureScenario GameDataLoader::activeScenario() const
{
    return m_activeScenario;
}

std::string GameDataLoader::activeScenarioRoot() const
{
    return m_activeScenario == AdventureScenario::Original
        ? std::string() : layerPackageRoot(std::string(adventureScenarioId(m_activeScenario)));
}

bool GameDataLoader::layersKeepGoldOnDefeat() const
{
    return std::any_of(m_layers.begin(), m_layers.end(), [](const LayerDefinition &layer)
    {
        return layer.keepGoldOnDefeat;
    });
}

bool GameDataLoader::layersShowClassSchoolsOnly() const
{
    return std::any_of(m_layers.begin(), m_layers.end(), [](const LayerDefinition &layer)
    {
        return layer.spellbookClassSchoolsOnly;
    });
}

std::vector<uint32_t> GameDataLoader::layerObjectiveQBits() const
{
    std::vector<uint32_t> qbits;

    for (const LayerDefinition &layer : m_layers)
    {
        qbits.insert(qbits.end(), layer.objectiveQBits.begin(), layer.objectiveQBits.end());
    }

    return qbits;
}

std::string GameDataLoader::activeRulesetRoot() const
{
    return m_activeRuleset.id != StandardRulesetId ? rulesetPackageRoot(m_activeRuleset.id) : std::string();
}

void GameDataLoader::setActorModels(bool enabled, const std::string &overrideManifestPath)
{
    if (m_actorModelsEnabled != enabled || m_actorModelManifestOverride != overrideManifestPath)
    {
        m_actorModelsEnabled = enabled;
        m_actorModelManifestOverride = overrideManifestPath;
        m_pActorModelManifest.reset();
        m_actorModelManifestWorldId.clear();
    }
}

void GameDataLoader::setOriginalMonsterSprites(bool shown)
{
    m_originalMonsterSprites = shown;
    if (m_pActorModelManifest != nullptr)
    {
        m_pActorModelManifest->showOriginalSprites(shown);
    }
}

const std::shared_ptr<const ActorModelManifest> &GameDataLoader::actorModelManifest() const
{
    return m_pActorModelManifest;
}

bool GameDataLoader::ensureActorModelManifest(const Engine::AssetFileSystem &assetFileSystem,
    const MapLoadProgressPump &progressPump)
{
    if (!m_actorModelsEnabled)
    {
        m_pActorModelManifest.reset();
        m_monsterTable.setActorModels(nullptr);
        return true;
    }
    if (m_pActorModelManifest != nullptr && m_actorModelManifestWorldId == m_activeWorldId
        && m_actorModelManifestGeneration == assetFileSystem.contentGeneration())
    {
        m_monsterTable.setActorModels(m_pActorModelManifest);
        return true;
    }
    std::vector<std::string> paths;
    std::string activePath;
    if (!m_actorModelManifestOverride.empty())
    {
        paths.push_back(m_actorModelManifestOverride);
    }
    else
    {
        for (const std::string &worldPackageId : assetFileSystem.enumerate("worlds"))
        {
            const std::string worldId = normalizeWorldId(worldPackageId);
            if (!worldId.empty())
            {
                paths.push_back("worlds/" + worldId + "/models/actors.yml");
            }
        }
        std::sort(paths.begin(), paths.end());
        // The selected scenario contributes its actors after the permanent layers.
        for (const LayerDefinition &layer : m_layers)
        {
            paths.push_back(layerPackageRoot(layer.id) + "actors.yml");
        }
        activePath = "worlds/" + m_activeWorldId + "/models/actors.yml";
    }
    std::shared_ptr<ActorModelManifest> pManifest = std::make_shared<ActorModelManifest>();
    std::string error;
    const std::vector<ActorModelManifest::ModBindings> modBindings = contentModActorModelBindings(
        m_contentMods, contentModProvenance("monster_descriptors"), m_monsterTable);
    const bool loaded = Engine::runPumped(progressPump, [&]()
    {
        return pManifest->load(assetFileSystem, paths, activePath, m_monsterTable, error, modBindings);
    });
    if (!loaded)
    {
        std::cerr << "Actor model manifest failed to load: " << error << '\n';
        m_pActorModelManifest.reset();
        m_monsterTable.setActorModels(nullptr);
        return false;
    }
    m_pActorModelManifest = std::move(pManifest);
    m_pActorModelManifest->showOriginalSprites(m_originalMonsterSprites);
    // The models' attack clips time the monsters' attacks (resolveActorAttackTiming).
    m_monsterTable.setActorModels(m_pActorModelManifest);
    m_actorModelManifestWorldId = m_activeWorldId;
    m_actorModelManifestGeneration = assetFileSystem.contentGeneration();
    return true;
}

void GameDataLoader::setInitialMapFileName(const std::string &fileName)
{
    m_initialMapFileName = fileName;
}

bool GameDataLoader::loadForGameplay(const Engine::AssetFileSystem &assetFileSystem)
{
    return loadInternal(assetFileSystem, MapLoadPurpose::FullGameplay, true);
}

bool GameDataLoader::loadCommonForGameplay(const Engine::AssetFileSystem &assetFileSystem)
{
    return loadInternal(assetFileSystem, MapLoadPurpose::FullGameplay, false);
}

bool GameDataLoader::loadForHeadlessGameplay(const Engine::AssetFileSystem &assetFileSystem)
{
    return loadInternal(assetFileSystem, MapLoadPurpose::HeadlessGameplay, true);
}

bool GameDataLoader::loadInternal(
    const Engine::AssetFileSystem &assetFileSystem,
    MapLoadPurpose mapLoadPurpose,
    bool loadInitialMap, const std::string &world)
{
    m_activeWorldId = normalizeWorldId(world.empty() ? assetFileSystem.getActiveWorldId() : world);
    m_mountedWorldManifests.reset();
    m_loadedTables.clear();
    m_selectedMap.reset();
    m_selectedMapRenderSourcePixelsReleased = false;
    m_lastReleasedMapRenderSourcePixelBytes = 0;
    m_mapAssetLoadSharedCache = {};
    m_knownSkyNames.reset();
    m_resolvedMergedSkyTextureNameByKey.clear();
    m_scriptBitmapDirectoryAssetPathsByPath.clear();
    m_scriptBitmapPathByKey.clear();
    m_scriptBitmapPixelsByKey.clear();
    m_contentModProvenance.clear();
    m_contentModProblems.clear();

    if (!loadLayers(assetFileSystem) || !loadClassRegistry(assetFileSystem))
    {
        return false;
    }

    if (!loadMapStats(assetFileSystem))
    {
        return false;
    }

    if (!loadMonsterTable(assetFileSystem) || !checkContentMapActors())
    {
        return false;
    }

    if (!loadMonsterProjectileTable(assetFileSystem))
    {
        return false;
    }

    if (!loadObjectTable(assetFileSystem))
    {
        return false;
    }

    if (!loadSpellTable(assetFileSystem))
    {
        return false;
    }

    // The mods' monsters are checked against the projectiles, the items their drops name and the maps' encounters;
    // the items of their map additions against the items and objects.
    if (!loadItemTable(assetFileSystem) || !checkContentModMonsters(assetFileSystem) || !checkContentMapItems())
    {
        return false;
    }

    if (!loadItemEnchantTables(assetFileSystem))
    {
        return false;
    }

    if (!loadChestTable(assetFileSystem))
    {
        return false;
    }

    if (!loadHouseTable(assetFileSystem))
    {
        return false;
    }

    if (!loadAwardTable(assetFileSystem))
    {
        return false;
    }

    if (!loadJournalTables(assetFileSystem))
    {
        return false;
    }

    if (!loadClassMultiplierTable(assetFileSystem))
    {
        return false;
    }

    if (!loadClassSkillTable(assetFileSystem))
    {
        return false;
    }

    if (!loadCharacterInspectTable(assetFileSystem))
    {
        return false;
    }

    if (!loadRaceStartingStatsTable(assetFileSystem))
    {
        return false;
    }

    if (!loadReadableScrollTable(assetFileSystem))
    {
        return false;
    }

    if (!loadPotionMixingTable(assetFileSystem))
    {
        return false;
    }

    if (!loadPotionNoteTable(assetFileSystem))
    {
        return false;
    }

    if (!loadPortraitFrameTable(assetFileSystem))
    {
        return false;
    }

    if (!loadIconFrameTable(assetFileSystem))
    {
        return false;
    }

    if (!loadSpellFxTable(assetFileSystem))
    {
        return false;
    }

    if (!loadPortraitFxEventTable(assetFileSystem))
    {
        return false;
    }

    if (!loadFaceAnimationTable(assetFileSystem))
    {
        return false;
    }

    if (!loadTransitionTable(assetFileSystem))
    {
        return false;
    }

    if (!loadNpcDialogTable(assetFileSystem) || !loadContentModHandIns())
    {
        return false;
    }

    if (!loadWorldScopedTables(assetFileSystem))
    {
        return false;
    }

    if (!loadRosterTable(assetFileSystem))
    {
        return false;
    }

    if (!loadCharacterDollTable(assetFileSystem) || !checkContentModCharacters(assetFileSystem))
    {
        return false;
    }

    m_npcDialogTable.resolveSpecialTopics(m_rosterTable);

    if (!loadMergedBaseTables(assetFileSystem) || !checkContentBolsterMaps(assetFileSystem)
        || !checkContentModHouses() || !checkContentModMediaAndLinks(assetFileSystem)
        || !checkContentModAttachments(assetFileSystem) || !checkContentModReferences())
    {
        return false;
    }

    if (!applyMergedRuntimeTables())
    {
        return false;
    }

    // The content mods under MAW, once the items, houses, routes and maps are known.
    if (m_mawMapLevels && m_mawItemData)
    {
        std::vector<std::string> problems;

        if (!applyContentModMaw(assetFileSystem, *m_mawMapLevels, *m_mawItemData, problems))
        {
            for (const std::string &problem : problems)
            {
                m_contentModProblems.push_back(problem);
                std::cerr << "Mods: " << problem << '\n';
            }

            return false;
        }
    }

    // The mounted worlds' map edges that lead to more than one map (tableContributions `edge_spans`, mode append).
    const std::vector<WorldManifest> *pEdgeSpanManifests = mountedWorldManifests(assetFileSystem);

    if (pEdgeSpanManifests == nullptr)
    {
        return false;
    }

    for (const WorldManifest &manifest : *pEdgeSpanManifests)
    {
        for (const TableContributionDefinition &contribution : manifest.tableContributions)
        {
            if (contribution.table != "edge_spans")
            {
                continue;
            }

            const std::string path = "worlds/" + manifest.id + "/" + contribution.path;
            const std::optional<std::string> text = assetFileSystem.readTextFile(path);
            std::string error = contribution.mode != TableContributionMode::Append ? "must be mode append"
                                                                                    : "cannot read " + path;

            if (contribution.mode != TableContributionMode::Append || !text
                || !m_mapStats.applyEdgeSpans(manifest.id, *text, error))
            {
                std::cerr << "edge_spans contribution of world '" << manifest.id << "': " << error << '\n';
                return false;
            }

            // The registry holds copies of the entries (applyMergedRuntimeTables): they take the spans too.
            m_mapRegistry.initialize(m_mapStats.getEntries());
        }
    }

    if (!loadMapEntranceTable(assetFileSystem) || !loadTrainerDirectory(assetFileSystem)
        || !loadQuestJournalTable(assetFileSystem))
    {
        return false;
    }

    if (!loadArcomageLibrary(assetFileSystem))
    {
        return false;
    }

    if (loadInitialMap && !this->loadInitialMap(assetFileSystem, mapLoadPurpose))
    {
        return false;
    }

    const std::vector<std::string> tablePaths = {
        engineDataTablePath("spells.txt"),
        engineDataTablePath("random_items.txt"),
        engineEnglishDataTablePath("scroll.txt")
    };

    for (const std::string &tablePath : tablePaths)
    {
        size_t dataRowCount = 0;
        size_t columnCount = 0;

        if (!loadTable(assetFileSystem, tablePath, dataRowCount, columnCount))
        {
            return false;
        }

        m_loadedTables.push_back({tablePath, dataRowCount, columnCount});
    }

    if constexpr (VerboseMapLoadLogging)
    {
        std::cout << "Loaded gameplay tables:\n";
        std::cout << "  " << dataTablePath("map_stats.txt")
                  << " entries=" << m_mapStats.getEntries().size() << '\n';

        for (const LoadedTableSummary &loadedTable : m_loadedTables)
        {
            std::cout << "  " << loadedTable.virtualPath
                      << " rows=" << loadedTable.dataRowCount
                      << " columns=" << loadedTable.columnCount << '\n';
        }
    }

    return true;
}

bool GameDataLoader::loadMapById(const Engine::AssetFileSystem &assetFileSystem, int mapId)
{
    return loadSelectedMap(assetFileSystem, mapId, MapLoadPurpose::Full);
}

bool GameDataLoader::loadMapByIdForGameplay(
    const Engine::AssetFileSystem &assetFileSystem, int mapId, uint8_t doomfallDensity)
{
    return loadSelectedMap(assetFileSystem, mapId, MapLoadPurpose::FullGameplay, {}, doomfallDensity);
}

bool GameDataLoader::loadMapByIdForHeadlessGameplay(const Engine::AssetFileSystem &assetFileSystem, int mapId)
{
    return loadSelectedMap(assetFileSystem, mapId, MapLoadPurpose::HeadlessGameplay);
}

bool GameDataLoader::loadMapByFileName(const Engine::AssetFileSystem &assetFileSystem, const std::string &fileName)
{
    const std::optional<MapStatsEntry> selectedMap = m_mapRegistry.findByFileName(fileName);

    if (!selectedMap)
    {
        return false;
    }

    return loadSelectedMap(assetFileSystem, selectedMap->id, MapLoadPurpose::Full);
}

bool GameDataLoader::loadMapByFileNameForGameplay(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::string &fileName,
    const MapLoadProgressPump &progressPump,
    uint8_t doomfallDensity)
{
    const std::optional<MapStatsEntry> selectedMap = m_mapRegistry.findByFileName(fileName);

    if (!selectedMap)
    {
        return false;
    }

    return loadSelectedMap(
        assetFileSystem, selectedMap->id, MapLoadPurpose::FullGameplay, progressPump, doomfallDensity);
}

bool GameDataLoader::loadMapByFileNameForHeadlessGameplay(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::string &fileName
)
{
    const std::optional<MapStatsEntry> selectedMap = m_mapRegistry.findByFileName(fileName);

    if (!selectedMap)
    {
        return false;
    }

    return loadSelectedMap(assetFileSystem, selectedMap->id, MapLoadPurpose::HeadlessGameplay);
}

bool GameDataLoader::loadMapByFileNameForDecorationPlacements(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::string &fileName
)
{
    const std::optional<MapStatsEntry> selectedMap = m_mapRegistry.findByFileName(fileName);

    if (!selectedMap)
    {
        return false;
    }

    return loadSelectedMap(assetFileSystem, selectedMap->id, MapLoadPurpose::DecorationPlacements);
}

const std::vector<LoadedTableSummary> &GameDataLoader::getLoadedTables() const
{
    return m_loadedTables;
}

const std::optional<MapAssetInfo> &GameDataLoader::getSelectedMap() const
{
    return m_selectedMap;
}

size_t GameDataLoader::releaseSelectedMapRenderSourcePixels()
{
    if (!m_selectedMap || m_selectedMapRenderSourcePixelsReleased)
    {
        return 0;
    }

    m_lastReleasedMapRenderSourcePixelBytes = mapRenderSourcePixelBytes(*m_selectedMap);
    clearMapRenderSourcePixels(*m_selectedMap);
    m_selectedMapRenderSourcePixelsReleased = true;
    return m_lastReleasedMapRenderSourcePixelBytes;
}

bool GameDataLoader::selectedMapRenderSourcePixelsReleased() const
{
    return m_selectedMapRenderSourcePixelsReleased;
}

uint64_t GameDataLoader::selectedMapRulesVariant() const
{
    return m_selectedMapRulesVariant;
}

size_t GameDataLoader::lastReleasedMapRenderSourcePixelBytes() const
{
    return m_lastReleasedMapRenderSourcePixelBytes;
}

const MapStats &GameDataLoader::getMapStats() const
{
    return m_mapStats;
}

const MapRegistry &GameDataLoader::getMapRegistry() const
{
    return m_mapRegistry;
}

const MonsterTable &GameDataLoader::getMonsterTable() const
{
    return m_monsterTable;
}

const MonsterProjectileTable &GameDataLoader::getMonsterProjectileTable() const
{
    return m_monsterProjectileTable;
}

const ObjectTable &GameDataLoader::getObjectTable() const
{
    return m_objectTable;
}

const SpellTable &GameDataLoader::getSpellTable() const
{
    return m_spellTable;
}

const ItemTable &GameDataLoader::getItemTable() const
{
    return m_itemTable;
}

const std::unordered_map<std::string, uint32_t> &GameDataLoader::getLoadedContentPackageSchemas() const
{
    return m_loadedContentPackageSchemas;
}

const StandardItemEnchantTable &GameDataLoader::getStandardItemEnchantTable() const
{
    return m_standardItemEnchantTable;
}

const SpecialItemEnchantTable &GameDataLoader::getSpecialItemEnchantTable() const
{
    return m_specialItemEnchantTable;
}

const ChestTable &GameDataLoader::getChestTable() const
{
    return m_chestTable;
}

const HouseTable &GameDataLoader::getHouseTable() const
{
    return m_houseTable;
}

const AwardTable &GameDataLoader::getAwardTable() const
{
    return m_awardTable;
}

const JournalQuestTable &GameDataLoader::getJournalQuestTable() const
{
    return m_journalQuestTable;
}

const JournalHistoryTable &GameDataLoader::getJournalHistoryTable() const
{
    return m_journalHistoryTable;
}

const JournalAutonoteTable &GameDataLoader::getJournalAutonoteTable() const
{
    return m_journalAutonoteTable;
}

const ClassMultiplierTable &GameDataLoader::getClassMultiplierTable() const
{
    return m_classMultiplierTable;
}

const ClassSkillTable &GameDataLoader::getClassSkillTable() const
{
    return m_classSkillTable;
}

const NpcDialogTable &GameDataLoader::getNpcDialogTable() const
{
    return m_npcDialogTable;
}

const Mm9MapTransitionTable &GameDataLoader::getMm9MapTransitionTable() const
{
    static const Mm9MapTransitionTable EmptyTable;
    return m_pMm9MapTransitionTable != nullptr ? *m_pMm9MapTransitionTable : EmptyTable;
}

const Mm9TeacherScheduleTable &GameDataLoader::getMm9TeacherScheduleTable() const
{
    static const Mm9TeacherScheduleTable EmptyTable;
    return m_pMm9TeacherScheduleTable != nullptr ? *m_pMm9TeacherScheduleTable : EmptyTable;
}

const Mm9RudeDialogueTable &GameDataLoader::getMm9RudeDialogueTable() const
{
    static const Mm9RudeDialogueTable EmptyTable;
    return m_pMm9RudeDialogueTable != nullptr ? *m_pMm9RudeDialogueTable : EmptyTable;
}

const Mm9SkillTrainerTable &GameDataLoader::getMm9SkillTrainerTable() const
{
    static const Mm9SkillTrainerTable EmptyTable;
    return m_pMm9SkillTrainerTable != nullptr ? *m_pMm9SkillTrainerTable : EmptyTable;
}

const Mm9HirelingTable &GameDataLoader::getMm9HirelingTable() const
{
    static const Mm9HirelingTable EmptyTable;
    return m_pMm9HirelingTable != nullptr ? *m_pMm9HirelingTable : EmptyTable;
}

const SummonerPetTable *GameDataLoader::getSummonerPetTable() const
{
    return m_summonerPetTable ? &*m_summonerPetTable : nullptr;
}

const HiveMindTable *GameDataLoader::getHiveMindTable() const
{
    return m_hiveMindTable ? &*m_hiveMindTable : nullptr;
}

bool GameDataLoader::loadLayers(const Engine::AssetFileSystem &assetFileSystem)
{
    m_layers.clear();

    std::vector<std::string_view> layers = rulesetLayers();
    if (m_activeScenario != AdventureScenario::Original)
    {
        layers.push_back(adventureScenarioId(m_activeScenario));
    }

    for (const std::string_view id : layers)
    {
        std::string error;
        std::optional<LayerDefinition> layer = loadLayerDefinition(assetFileSystem, std::string(id), error);

        if (!layer)
        {
            std::cerr << "Failed to load layer " << id << ": " << error << '\n';
            return false;
        }

        if (const std::optional<std::string> domain =
                overlappingContentIdRange(layer->idRanges, m_activeRuleset.idRanges))
        {
            std::cerr << "Layer " << id << " overlaps ruleset " << m_activeRuleset.id << " in " << *domain << '\n';
            return false;
        }

        for (const LayerDefinition &previous : m_layers)
        {
            if (const std::optional<std::string> domain = overlappingContentIdRange(layer->idRanges, previous.idRanges))
            {
                std::cerr << "Layer " << id << " overlaps layer " << previous.id << " in " << *domain << '\n';
                return false;
            }
        }

        m_layers.push_back(std::move(*layer));
    }

    return true;
}

bool GameDataLoader::loadClassRegistry(const Engine::AssetFileSystem &assetFileSystem)
{
    const std::string tablePath = engineDataTablePath("class_extra.txt");
    std::vector<std::vector<std::string>> rows;

    if (!loadTextTableRows(assetFileSystem, tablePath, rows) || !m_mergedClassExtraTable.loadFromRows(rows))
    {
        std::cerr << "Failed to load the class registry: " << tablePath << '\n';
        return false;
    }

    registerClasses(m_mergedClassExtraTable.classRecords());
    return true;
}

bool GameDataLoader::loadSummonerPetTable(const Engine::AssetFileSystem &assetFileSystem)
{
    m_summonerPetTable.reset();

    // The last layer (in id order) that has one.
    for (const LayerDefinition &layer : m_layers)
    {
        const std::string path = layerPackageRoot(layer.id) + "pets.yml";

        if (!assetFileSystem.exists(path))
        {
            continue;
        }

        const std::optional<std::string> text = assetFileSystem.readTextFile(path);
        std::string error;
        std::optional<SummonerPetTable> table =
            text ? SummonerPetTable::parse(*text, error) : std::optional<SummonerPetTable>();

        if (!table)
        {
            std::cerr << "Failed to load " << path << ": " << (text ? error : "unreadable") << '\n';
            return false;
        }

        m_summonerPetTable = std::move(table);
    }

    return true;
}

bool GameDataLoader::loadHiveMindTable(const Engine::AssetFileSystem &assetFileSystem)
{
    m_hiveMindTable.reset();

    // The last layer that has one (the Kreegan scenario's).
    for (const LayerDefinition &layer : m_layers)
    {
        const std::string path = layerPackageRoot(layer.id) + "hive_mind.yml";

        if (!assetFileSystem.exists(path))
        {
            continue;
        }

        const std::optional<std::string> text = assetFileSystem.readTextFile(path);
        std::string error;
        std::optional<HiveMindTable> table = text ? HiveMindTable::parse(*text, error) : std::nullopt;

        if (!table)
        {
            std::cerr << "Failed to load " << path << ": " << (text ? error : "unreadable") << '\n';
            return false;
        }

        m_hiveMindTable = std::move(table);
    }

    return true;
}

bool GameDataLoader::loadClassResourceTable(const Engine::AssetFileSystem &assetFileSystem)
{
    m_classResourceTable = {};

    // Every layer's, in layer order; a class kind two layers name takes the later one's bar.
    for (const LayerDefinition &layer : m_layers)
    {
        const std::string path = layerPackageRoot(layer.id) + "class_resources.yml";

        if (!assetFileSystem.exists(path))
        {
            continue;
        }

        const std::optional<std::string> text = assetFileSystem.readTextFile(path);
        std::string error;
        const std::optional<ClassResourceTable> table =
            text ? ClassResourceTable::parse(*text, error) : std::optional<ClassResourceTable>();

        if (!table)
        {
            std::cerr << "Failed to load " << path << ": " << (text ? error : "unreadable") << '\n';
            return false;
        }

        m_classResourceTable.append(*table);
    }

    bindClassResourceTable(&m_classResourceTable);
    return loadClassAbilityTable(assetFileSystem);
}

bool GameDataLoader::loadClassAbilityTable(const Engine::AssetFileSystem &assetFileSystem)
{
    m_classAbilityTable = {};

    // Every layer's class ability pages (ClassAbilities.h), in layer order; a spell two layers name takes the later
    // one's numbers.
    for (const LayerDefinition &layer : m_layers)
    {
        const std::string path = layerPackageRoot(layer.id) + "class_abilities.yml";

        if (!assetFileSystem.exists(path))
        {
            continue;
        }

        const std::optional<std::string> text = assetFileSystem.readTextFile(path);
        std::string error;
        const std::optional<ClassAbilityTable> table =
            text ? ClassAbilityTable::parse(*text, error) : std::optional<ClassAbilityTable>();

        if (!table)
        {
            std::cerr << "Failed to load " << path << ": " << (text ? error : "unreadable") << '\n';
            return false;
        }

        m_classAbilityTable.append(*table);
    }

    bindClassAbilityTable(&m_classAbilityTable);
    return loadClassWeaponTable(assetFileSystem) && loadClassTraitTable();
}

bool GameDataLoader::loadClassTraitTable()
{
    m_classTraitTable = {};

    // The layer classes' traits (ClassTraits.h) by class kind: the ones for every ruleset and the active ruleset's own,
    // each placeholder one the class's rule tables fill (a misspelt one fails the load rather than show braces).
    for (const LayerDefinition &layer : m_layers)
    {
        for (const LayerDefinition::OfferedClass &offered : layer.classes)
        {
            const ClassRecord *pClass = registeredClass(offered.className);

            if (offered.traits.empty() || pClass == nullptr)
            {
                continue;
            }

            std::vector<ClassTraitLine> traits;

            for (const LayerDefinition::ClassTrait &trait : offered.traits)
            {
                if (!trait.rulesetId.empty() && trait.rulesetId != m_activeRuleset.id)
                {
                    continue;
                }

                if (const std::vector<std::string> unknown = ClassTraits::unknownPlaceholders(pClass->kind, trait.text);
                    !unknown.empty())
                {
                    std::cerr << "Layer " << layer.id << " class " << offered.className << ": trait placeholder {"
                              << unknown.front() << "} is not one of the class's (ClassTraits.h)\n";
                    return false;
                }

                traits.push_back({trait.kind, trait.text});
            }

            m_classTraitTable.setTraits(pClass->kind, std::move(traits));
        }
    }

    bindClassTraitTable(&m_classTraitTable);
    return true;
}

bool GameDataLoader::loadClassWeaponTable(const Engine::AssetFileSystem &assetFileSystem)
{
    m_classWeaponTable = {};

    // Every layer's class weapon rules (ClassWeapons.h), in layer order; a class kind two layers name takes the later
    // one's.
    for (const LayerDefinition &layer : m_layers)
    {
        const std::string path = layerPackageRoot(layer.id) + "class_weapons.yml";

        if (!assetFileSystem.exists(path))
        {
            continue;
        }

        const std::optional<std::string> text = assetFileSystem.readTextFile(path);
        std::string error;
        const std::optional<ClassWeaponTable> table =
            text ? ClassWeaponTable::parse(*text, error) : std::optional<ClassWeaponTable>();

        if (!table)
        {
            std::cerr << "Failed to load " << path << ": " << (text ? error : "unreadable") << '\n';
            return false;
        }

        m_classWeaponTable.append(*table);
    }

    bindClassWeaponTable(&m_classWeaponTable);
    return true;
}

const Mm9TransportRouteTable &GameDataLoader::getMm9TransportRouteTable() const
{
    static const Mm9TransportRouteTable EmptyTable;
    return m_pMm9TransportRouteTable != nullptr ? *m_pMm9TransportRouteTable : EmptyTable;
}

const Mm9QuestInteractionTable &GameDataLoader::getMm9QuestInteractionTable() const
{
    return m_mm9QuestInteractionTable;
}

const RosterTable &GameDataLoader::getRosterTable() const
{
    return m_rosterTable;
}

const CharacterDollTable &GameDataLoader::getCharacterDollTable() const
{
    return m_characterDollTable;
}

const CharacterInspectTable &GameDataLoader::getCharacterInspectTable() const
{
    return m_characterInspectTable;
}

const RaceStartingStatsTable &GameDataLoader::getRaceStartingStatsTable() const
{
    return m_raceStartingStatsTable;
}

const ReadableScrollTable &GameDataLoader::getReadableScrollTable() const
{
    return m_readableScrollTable;
}

const PotionMixingTable &GameDataLoader::getPotionMixingTable() const
{
    return m_potionMixingTable;
}

const PotionNoteTable &GameDataLoader::getPotionNoteTable() const
{
    return m_potionNoteTable;
}

const ArcomageLibrary &GameDataLoader::getArcomageLibrary() const
{
    return m_arcomageLibrary;
}

const PortraitFrameTable &GameDataLoader::getPortraitFrameTable() const
{
    return m_portraitFrameTable;
}

const IconFrameTable &GameDataLoader::getIconFrameTable() const
{
    return m_iconFrameTable;
}

const SpellFxTable &GameDataLoader::getSpellFxTable() const
{
    return m_spellFxTable;
}

const PortraitFxEventTable &GameDataLoader::getPortraitFxEventTable() const
{
    return m_portraitFxEventTable;
}

const FaceAnimationTable &GameDataLoader::getFaceAnimationTable() const
{
    return m_faceAnimationTable;
}

const TransitionTable &GameDataLoader::getTransitionTable() const
{
    return m_transitionTable;
}

const MergedClassExtraTable &GameDataLoader::getMergedClassExtraTable() const
{
    return m_mergedClassExtraTable;
}

const MergedCharacterSelectionTable &GameDataLoader::getMergedCharacterSelectionTable() const
{
    return m_mergedCharacterSelectionTable;
}

const MergedRaceSkillTable &GameDataLoader::getMergedRaceSkillTable() const
{
    return m_mergedRaceSkillTable;
}

const MergedTeacherTopicTable &GameDataLoader::getMergedTeacherTopicTable() const
{
    return m_mergedTeacherTopicTable;
}

const MergedTeacherAutonoteTable &GameDataLoader::getMergedTeacherAutonoteTable() const
{
    return m_mergedTeacherAutonoteTable;
}

const QuestJournalTable &GameDataLoader::getQuestJournalTable() const
{
    return m_questJournalTable;
}

const TrainerDirectory &GameDataLoader::getTrainerDirectory() const
{
    return m_trainerDirectory;
}

bool GameDataLoader::loadMapEntranceTable(const Engine::AssetFileSystem &assetFileSystem)
{
    m_mapEntranceTable = {};
    const std::vector<WorldManifest> *pManifests = mountedWorldManifests(assetFileSystem);

    if (pManifests == nullptr)
    {
        return false;
    }

    for (const WorldManifest &manifest : *pManifests)
    {
        for (const TableContributionDefinition &contribution : manifest.tableContributions)
        {
            if (contribution.table != "map_entrances")
            {
                continue;
            }

            const std::string path = "worlds/" + manifest.id + "/" + contribution.path;
            std::vector<std::vector<std::string>> rows;
            std::string error = contribution.mode != TableContributionMode::Append ? "must be mode append"
                                                                                   : "cannot read " + path;

            if (contribution.mode != TableContributionMode::Append || !loadTextTableRows(assetFileSystem, path, rows)
                || !m_mapEntranceTable.appendRows(rows, manifest.id, m_mapStats, error))
            {
                std::cerr << "map_entrances contribution of world '" << manifest.id << "': " << error << '\n';
                return false;
            }
        }
    }

    return true;
}

bool GameDataLoader::loadQuestJournalTable(const Engine::AssetFileSystem &assetFileSystem)
{
    const std::vector<WorldManifest> *pManifests = mountedWorldManifests(assetFileSystem);

    if (pManifests == nullptr)
    {
        return false;
    }

    QuestJournalTable table;
    std::string scripts;
    std::string path;
    std::set<std::string> mapFileNames;

    for (const JournalQuestEntry &entry : m_journalQuestTable.entries())
    {
        mapFileNames.insert(entry.givenInMapFileName);

        for (const JournalQuestPlace &place : entry.turnInPlaces)
        {
            mapFileNames.insert(place.mapFileName);
        }
    }

    mapFileNames.erase(std::string());

    for (const std::string &mapFileName : mapFileNames)
    {
        if (const MapStatsEntry *pMap = m_mapStats.findByFileName(mapFileName);
            pMap != nullptr && !pMap->contentOwner.empty())
        {
            table.setMapPicture(mapFileName, contentModMinimapName(pMap->contentOwner, mapFileName));
        }
    }

    // Every mounted world's topics, whichever world the game is in: the journal lists all their quests.
    for (const WorldManifest &manifest : *pManifests)
    {
        scripts += readExistingTexts(assetFileSystem,
            buildLuaWorldCommonPathCandidates(assetFileSystem, manifest.id, {}), path).value_or("") + "\n";

        // Painted maps with their own bounds and floors (MM9's); every other map is a classic outdoor picture.
        const std::string catalogPath = "worlds/" + manifest.id + "/ui/maps/catalog.yml";
        const std::optional<std::string> catalog = assetFileSystem.readTextFile(catalogPath);
        std::string error;

        if (catalog && !loadMapPresentationsFromCatalog(*catalog, {mapFileNames.begin(), mapFileNames.end()},
                [&table](const std::string &mapFileName, MapPresentation presentation)
                {
                    table.setMapPresentation(mapFileName, std::move(presentation));
                },
                error))
        {
            std::cerr << "Failed to load " << catalogPath << ": " << error << '\n';
            return false;
        }
    }

    // The global program's text as a map load puts it together.
    if (const std::optional<std::string> global =
            readFirstExistingText(assetFileSystem, buildLuaScriptPathCandidates("Global", true), path))
    {
        scripts += appendLuaGlobalScriptOverlays(assetFileSystem, activeRulesetRoot(), *global, path,
            activeScenarioRoot());
    }

    table.readScripts(scripts);

    for (const ContentModHandIn &handIn : m_contentHandIns)
    {
        table.addHandIn(handIn);
    }

    m_questJournalTable = std::move(table);
    return true;
}

bool GameDataLoader::loadTrainerDirectory(const Engine::AssetFileSystem &assetFileSystem)
{
    TrainerPlaceTable places;
    std::vector<std::vector<std::string>> rows;
    std::string error;
    const std::string placesPath = engineDataTablePath("trainer_places.txt");

    if (!loadTextTableRows(assetFileSystem, placesPath, rows) || !places.loadFromRows(rows, error))
    {
        std::cerr << "Failed to load " << placesPath << (error.empty() ? "" : ": " + error) << '\n';
        return false;
    }

    // Every mounted world's own teachers' houses (world.yml: table trainer_places, mode append): the directory is
    // built once and lists every continent, whichever world the game started in.
    std::vector<WorldManifest> mountedWorlds;
    std::string manifestError;

    if (!loadMountedWorldManifests(assetFileSystem, mountedWorlds, manifestError))
    {
        std::cerr << "Failed to resolve trainer_places contributions: " << manifestError << '\n';
        return false;
    }

    for (const WorldManifest &manifest : mountedWorlds)
    {
        for (const TableContributionDefinition &contribution : manifest.tableContributions)
        {
            if (contribution.table != "trainer_places" || contribution.mode != TableContributionMode::Append)
            {
                continue;
            }

            const std::string path = "worlds/" + manifest.id + "/" + contribution.path;

            if (!loadTextTableRows(assetFileSystem, path, rows) || !places.loadFromRows(rows, error))
            {
                std::cerr << "Failed to load " << path << (error.empty() ? "" : ": " + error) << '\n';
                return false;
            }
        }
    }

    TeacherLedgerSettings ledger;
    const std::string ledgerPath = engineDataTablePath("teacher_ledger.yml");
    const std::optional<std::string> ledgerText = readRulesetDataFile(assetFileSystem, ledgerPath);

    if (!ledgerText || !ledger.loadFromYaml(*ledgerText, error))
    {
        std::cerr << "Failed to load " << ledgerPath << (error.empty() ? "" : ": " + error) << '\n';
        return false;
    }

    // Chedian's teachers are actors, listed from MM9's dialogue and lesson tables. The directory is built once and
    // serves every continent's page whichever world the game started in (the Chedian ledger is bought after
    // travelling there), so a start in another world reads the two tables here, for this list alone.
    std::vector<TrainerEntry> actorTeachers;
    std::shared_ptr<const Mm9RudeDialogueTable> pMm9Dialogue = m_pMm9RudeDialogueTable;
    std::shared_ptr<const Mm9SkillTrainerTable> pMm9Lessons = m_pMm9SkillTrainerTable;

    if (pMm9Lessons == nullptr && isWorldPackageMounted(assetFileSystem, "mm9"))
    {
        const std::shared_ptr<Mm9RudeDialogueTable> pDialogue = std::make_shared<Mm9RudeDialogueTable>();

        if (!pDialogue->load(assetFileSystem, "worlds/mm9/") || !addRulesetMm9DialogueRows(assetFileSystem, *pDialogue))
        {
            std::cerr << "Failed to load MM9 RUDE dialogue for the Chedian journal teachers\n";

            for (const std::string &dialogueError : pDialogue->errors())
            {
                std::cerr << "  " << dialogueError << '\n';
            }

            return false;
        }

        pMm9Dialogue = pDialogue;
        pMm9Lessons = readMm9SkillTrainerTable(assetFileSystem, *pDialogue);

        if (pMm9Lessons == nullptr)
        {
            return false;
        }
    }

    if (pMm9Lessons != nullptr)
    {
        const auto catalog = assetFileSystem.readTextFile("worlds/mm9/ui/maps/catalog.yml");
        if (!catalog || !loadTextTableRows(assetFileSystem, "worlds/mm9/data_tables/trainer_places.txt", rows)
            || !buildMm9JournalTeachers(rows, *pMm9Lessons, *pMm9Dialogue, m_mapStats, *catalog, actorTeachers,
                error))
        {
            std::cerr << "Failed to load Chedian journal teachers: " << error << '\n';
            return false;
        }
    }
    m_trainerDirectory = TrainerDirectory::build(m_npcDialogTable, m_mergedTeacherTopicTable,
        m_mergedTeacherAutonoteTable, m_houseTable, m_mapStats, std::move(places), std::move(ledger),
        std::move(actorTeachers),
        buildTrainerContinents(m_mergedCharacterSelectionTable, m_mergedContinentSettingTable, m_mapStats));
    return true;
}

const MergedNpcProfessionTable &GameDataLoader::getMergedNpcProfessionTable() const
{
    return m_mergedNpcProfessionTable;
}

const MergedNpcNameTable &GameDataLoader::getMergedNpcNameTable() const
{
    return m_mergedNpcNameTable;
}

const MergedNpcBtbTable &GameDataLoader::getMergedNpcBtbTable() const
{
    return m_mergedNpcBtbTable;
}

const MergedNewsTopicTable &GameDataLoader::getMergedNewsAreaTopicTable() const
{
    return m_mergedNewsAreaTopicTable;
}

const MergedNewsTopicTable &GameDataLoader::getMergedNewsContinentTopicTable() const
{
    return m_mergedNewsContinentTopicTable;
}

const MergedNewsProfessionTopicTable &GameDataLoader::getMergedNewsProfessionTopicTable() const
{
    return m_mergedNewsProfessionTopicTable;
}

const MergedMonsterPortraitTable &GameDataLoader::getMergedMonsterPortraitTable() const
{
    return m_mergedMonsterPortraitTable;
}

const MergedPotionSettingTable &GameDataLoader::getMergedPotionSettingTable() const
{
    return m_mergedPotionSettingTable;
}

const MergedReagentSettingTable &GameDataLoader::getMergedReagentSettingTable() const
{
    return m_mergedReagentSettingTable;
}

const MergedAdditionalUiTable &GameDataLoader::getMergedAdditionalUiTable() const
{
    return m_mergedAdditionalUiTable;
}

const MergedBolsterFormulaTable &GameDataLoader::getMergedBolsterFormulaTable() const
{
    return m_mergedBolsterFormulaTable;
}

const MergedBolsterMapTable &GameDataLoader::getMergedBolsterMapTable() const
{
    return m_mergedBolsterMapTable;
}

const MergedBolsterMonsterTable &GameDataLoader::getMergedBolsterMonsterTable() const
{
    return m_mergedBolsterMonsterTable;
}

const MergedCharacterVoiceTable &GameDataLoader::getMergedCharacterVoiceTable() const
{
    return m_mergedCharacterVoiceTable;
}

const MergedClassStartingStatTable &GameDataLoader::getMergedClassStartingStatsSourceTable() const
{
    return m_mergedClassStartingStatsSourceTable;
}

const MergedComplexItemPictureOffsetTable &GameDataLoader::getMergedComplexItemPictureOffsetTable() const
{
    return m_mergedComplexItemPictureOffsetTable;
}

const MergedComplexItemPictureTable &GameDataLoader::getMergedComplexItemPictureTable() const
{
    return m_mergedComplexItemPictureTable;
}

const MergedContinentSettingTable &GameDataLoader::getMergedContinentSettingTable() const
{
    return m_mergedContinentSettingTable;
}

const MergedContinentSettingEntry *GameDataLoader::findMergedContinentSettingsForMap(
    const MapStatsEntry &map) const
{
    const MergedBolsterMapEntry *pBolsterMap = m_mergedBolsterMapTable.findById(static_cast<uint32_t>(map.id));

    if (pBolsterMap == nullptr || pBolsterMap->continent == 0)
    {
        // A mod's new map without a row of its own is on its world's continent (checkContentBolsterMaps).
        const auto derived = m_contentMapWorldContinents.find(static_cast<uint32_t>(map.id));
        return derived != m_contentMapWorldContinents.end() ? m_mergedContinentSettingTable.findById(derived->second)
                                                           : nullptr;
    }

    return m_mergedContinentSettingTable.findById(pBolsterMap->continent);
}

const MergedHardwareWaterTextureTable &GameDataLoader::getMergedHardwareWaterTextureTable() const
{
    return m_mergedHardwareWaterTextureTable;
}

const MergedHouseExitTable &GameDataLoader::getMergedHouseExitTable() const
{
    return m_mergedHouseExitTable;
}

const MergedHouseRuleTable &GameDataLoader::getMergedHouseRuleTable() const
{
    return m_mergedHouseRuleTable;
}

const MergedHistoryTable &GameDataLoader::getMergedMm7HistoryTable() const
{
    return m_mergedMm7HistoryTable;
}

const MergedOutdoorTravelTable &GameDataLoader::getMergedOutdoorTravelTable() const
{
    return m_mergedOutdoorTravelTable;
}

const MergedOverlayTable &GameDataLoader::getMergedOverlayTable() const
{
    return m_mergedOverlayTable;
}

const MergedTownPortalSwitchTable &GameDataLoader::getMergedTownPortalSwitchTable() const
{
    return m_mergedTownPortalSwitchTable;
}

const MergedDimensionDoorTable &GameDataLoader::getMergedDimensionDoorTable() const
{
    return m_mergedDimensionDoorTable;
}

const WebOfWorldsTable &GameDataLoader::getWebOfWorldsTable() const
{
    return m_webOfWorldsTable;
}

const MapEntranceTable &GameDataLoader::getMapEntranceTable() const
{
    return m_mapEntranceTable;
}

const MergedTransportIndexTable &GameDataLoader::getMergedTransportIndexTable() const
{
    return m_mergedTransportIndexTable;
}

const MergedTransportLocationTable &GameDataLoader::getMergedTransportLocationTable() const
{
    return m_mergedTransportLocationTable;
}

bool GameDataLoader::loadTable(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::string &virtualPath,
    size_t &dataRowCount,
    size_t &columnCount
)
{
    const std::optional<std::string> fileContents = assetFileSystem.readTextFile(virtualPath);

    if (!fileContents)
    {
        std::cerr << "Failed to read gameplay table: " << virtualPath << '\n';
        return false;
    }

    const std::optional<Engine::TextTable> parsedTable = Engine::TextTable::parseTabSeparated(*fileContents);

    if (!parsedTable)
    {
        std::cerr << "Failed to parse gameplay table: " << virtualPath << '\n';
        return false;
    }

    dataRowCount = 0;
    columnCount = 0;

    for (size_t rowIndex = 0; rowIndex < parsedTable->getRowCount(); ++rowIndex)
    {
        const std::vector<std::string> &row = parsedTable->getRow(rowIndex);

        if (!isDataRow(row))
        {
            continue;
        }

        ++dataRowCount;

        if (row.size() > columnCount)
        {
            columnCount = row.size();
        }
    }

    if (dataRowCount == 0)
    {
        std::cerr << "Gameplay table contains no data rows: " << virtualPath << '\n';
        return false;
    }

    return true;
}

bool GameDataLoader::isDataRow(const std::vector<std::string> &row)
{
    if (row.empty() || row.front().empty())
    {
        return false;
    }

    for (const char character : row.front())
    {
        if (!std::isdigit(static_cast<unsigned char>(character)))
        {
            return false;
        }
    }

    return true;
}

bool GameDataLoader::loadMapStats(const Engine::AssetFileSystem &assetFileSystem)
{
    const std::string mapStatsPath = dataTablePath("map_stats.txt");
    const std::optional<std::string> fileContents = assetFileSystem.readTextFile(mapStatsPath);

    if (!fileContents)
    {
        std::cerr << "Failed to read typed gameplay table: " << mapStatsPath << '\n';
        return false;
    }

    const std::optional<Engine::TextTable> parsedTable = Engine::TextTable::parseTabSeparated(*fileContents);

    if (!parsedTable)
    {
        std::cerr << "Failed to parse typed gameplay table: " << mapStatsPath << '\n';
        return false;
    }

    std::vector<std::vector<std::string>> rows;

    for (size_t rowIndex = 0; rowIndex < parsedTable->getRowCount(); ++rowIndex)
    {
        rows.push_back(parsedTable->getRow(rowIndex));
    }

    // The ruleset's map changes (treasure levels, encounter monsters and counts; audit DAT-1), then the mounted worlds'
    // own maps (a world's rows belong to it unless their world_id column says otherwise).
    constexpr size_t MapStatsIdColumn = 0;
    constexpr size_t MapStatsWorldIdColumn = 34;

    if (!applyActiveRulesetTable(assetFileSystem, mapStatsPath, rows)
        || !appendWorldTableRows(assetFileSystem, "map_stats", MapStatsIdColumn, rows, MapStatsWorldIdColumn))
    {
        return false;
    }

    std::vector<std::pair<std::string, std::string>> worldMapFiles;

    for (const char *pWorldId : {"mm6", "mm7", "mm8"})
    {
        for (const std::string &fileName : assetFileSystem.enumerate(std::string("worlds/") + pWorldId + "/maps"))
        {
            worldMapFiles.emplace_back(pWorldId, fileName);
        }
    }

    // The content mods' maps and map fields, on the rows as the ruleset, the layers and the worlds left them: the
    // typed reader below sees the result once. Their keys name a map as the registry will (its world by ownership).
    if (contentModsTouch("map_stats") && !applyContentModTable(mapStatsModTable(worldMapFiles), rows))
    {
        return false;
    }

    if (!m_mapStats.loadFromRows(rows, DefaultWorldId))
    {
        return false;
    }

    if (!m_mapStats.applyWorldOwnership(worldMapFiles) || !bindContentModMaps(assetFileSystem))
    {
        return false;
    }

    const std::string navigationPath = dataTablePath("map_navigation.txt");
    const std::optional<std::string> navigationContents = assetFileSystem.readTextFile(navigationPath);

    if (navigationContents.has_value())
    {
        const std::optional<Engine::TextTable> navigationTable =
            Engine::TextTable::parseTabSeparated(*navigationContents);

        if (!navigationTable)
        {
            std::cerr << "Failed to parse typed gameplay table: " << navigationPath << '\n';
            return false;
        }

        std::vector<std::vector<std::string>> navigationRows;

        for (size_t rowIndex = 0; rowIndex < navigationTable->getRowCount(); ++rowIndex)
        {
            navigationRows.push_back(navigationTable->getRow(rowIndex));
        }

        // The content mods' rows for their own new outdoor maps (the selection checks the maps), on the rows as the
        // worlds left them.
        if (!appendWorldMapKeyedTableRows(assetFileSystem, "map_navigation", 0, navigationRows)
            || (contentModsTouch("map_navigation") && !applyContentModTable(mapNavigationModTable(), navigationRows))
            || !m_mapStats.applyOutdoorNavigationRows(navigationRows))
        {
            return false;
        }
    }

    std::vector<WorldManifest> mountedWorlds;
    std::string manifestError;

    if (!loadMountedWorldManifests(assetFileSystem, mountedWorlds, manifestError))
    {
        std::cerr << "Failed to resolve the open-air maps: " << manifestError << '\n';
        return false;
    }

    for (const WorldManifest &manifest : mountedWorlds)
    {
        if (!m_mapStats.applyOpenAirMaps(manifest.id, manifest.openAirMaps)
            || !m_mapStats.applyNoTeleportMaps(manifest.id, manifest.noTeleportMaps))
        {
            return false;
        }
    }

    m_mapRegistry.initialize(m_mapStats.getEntries());
    return true;
}

bool GameDataLoader::loadPlacedMonsterNames(const Engine::AssetFileSystem &assetFileSystem)
{
    std::vector<std::vector<std::string>> placedMonsterRows;
    const std::string placeMonPath = engineEnglishDataTablePath("place_mon.txt");

    // A world adds its placed monsters' own names (the `place_mon` contribution, id domain `placed_monster_names`),
    // then the content mods theirs, on the rows as the ruleset and the worlds left them.
    if (!loadTextTableRows(assetFileSystem, placeMonPath, placedMonsterRows)
        || !appendWorldTableRows(assetFileSystem, "place_mon", 0, placedMonsterRows)
        || (contentModsTouch("placed_monster_names")
            && !applyContentModTable(placedMonsterNamesModTable(), placedMonsterRows)))
    {
        return false;
    }

    if (!m_monsterTable.loadUniqueNamesFromRows(placedMonsterRows))
    {
        std::cerr << "Failed to parse placed monster names: " << placeMonPath << '\n';
        return false;
    }

    return true;
}

bool GameDataLoader::loadContentModTables(const Engine::AssetFileSystem &assetFileSystem, bool full)
{
    // Every table a content mod can contribute to, through the function that loads it in play. A table none of the
    // mods touches is not read.
    // A mod that ships or adds to a map, or has a script bound to one, is checked against the registry too
    // (bindContentModMaps), and each map's program with every mod's script for it (checkContentModPrograms).
    const bool touchesMaps = std::any_of(m_contentMods.begin(), m_contentMods.end(),
        [](const ContentModManifest &mod)
        {
            return !mod.maps.empty() || std::any_of(mod.scriptMaps.begin(), mod.scriptMaps.end(),
                [](const std::string &map) { return !map.empty(); });
        });
    const auto touchesAny = [this](std::initializer_list<const char *> tables)
    {
        return std::any_of(tables.begin(), tables.end(), [this](const char *pTable) { return contentModsTouch(pTable); });
    };

    // Their decorations and decoration models (the decoration rows of the map loads) and their sounds (the sound
    // catalog's) stand apart from the other tables.
    const bool touchesDecorations = contentModsTouch("decorations")
        || std::any_of(m_contentMods.begin(), m_contentMods.end(), [](const ContentModManifest &mod)
            {
                return mod.findBinding("decoration_models") != nullptr
                    || mod.findBinding("indoor_decoration_models") != nullptr;
            });
    std::vector<ContentModSound> sounds;

    if ((touchesDecorations
            && !(ensureDecorationRows(assetFileSystem) && checkContentModDecorationModels(assetFileSystem)))
        || !loadContentModSounds(assetFileSystem, sounds))
    {
        return false;
    }

    // The quest, dialogue, house, item and route tables are read in play after tables they check against (vendor
    // stock against items, routes against houses): a mod that touches one is checked by the whole load of play.
    // Once they are loaded, no map's own script may hold an event the game gives the mods there.
    // So are the monster tables and bindings (their drops name items, their models load).
    const bool touchesMonsters = std::any_of(m_contentMods.begin(), m_contentMods.end(),
        [](const ContentModManifest &mod)
        {
            return std::any_of(mod.bindings.begin(), mod.bindings.end(), [](const ContentModBinding &binding)
                {
                    return binding.kind == "actor_models" || binding.kind == "actor_sounds"
                        || binding.kind == "relations" || binding.kind == "modifiers" || binding.kind == "shields"
                        || binding.kind == "behaviors"
                        || binding.kind == "maw_items" || binding.kind == "maw_balance"
                        || binding.kind == "item_models";
                });
        });
    // What the mods add to maps, by kind: chests and items name items, which the whole load checks.
    const auto addsAny = [this](std::initializer_list<const char *> kinds)
    {
        return std::any_of(m_contentMapAdditions.begin(), m_contentMapAdditions.end(), [kinds](const auto &entry)
            {
                return std::any_of(entry.second.begin(), entry.second.end(),
                    [kinds](const ContentModMapAdditionSet &set)
                    {
                        return std::any_of(set.additions.begin(), set.additions.end(),
                            [kinds](const ContentModMapAddition &addition)
                            {
                                return std::any_of(kinds.begin(), kinds.end(),
                                    [&addition](const char *pKind) { return addition.kind == pKind; });
                            });
                    });
            });
    };

    // Their items and MAW files are checked under MAW too, whichever ruleset this is (checkContentModMaw).
    const auto loadWhole = [this, &assetFileSystem]()
    {
        return loadInternal(assetFileSystem, MapLoadPurpose::FullGameplay, false, m_activeWorldId)
            && checkContentMapEvents(assetFileSystem)
            && checkContentModActorModels(assetFileSystem) && checkContentModMaw(assetFileSystem);
    };

    // Only these tables have a separate, complete check below or above. New tables take the gameplay path.
    const auto needsGameplay = [](const ContentModManifest &mod)
    {
        return std::any_of(mod.tables.begin(), mod.tables.end(), [](const ContentModTableEntry &entry)
        {
            const std::string &table = entry.table;
            return table != "sounds" && table != "decorations" && table != "map_stats" && table != "kill_credits"
                && table != "music" && table != "loading_pictures" && table != "map_navigation"
                && table != "placed_monster_names";
        });
    };
    if (full || touchesMonsters || std::any_of(m_contentMods.begin(), m_contentMods.end(), needsGameplay))
    {
        return loadWhole();
    }

    if (!((!(touchesMaps || touchesAny({"map_stats", "kill_credits", "music", "loading_pictures", "map_navigation"}))
                || loadMapStats(assetFileSystem))
            && (!contentModsTouch("placed_monster_names") || loadPlacedMonsterNames(assetFileSystem))))
    {
        return false;
    }

    // A new map of a mod is on its world's continent when no mod gives it a row (a mod that does takes the whole load
    // above): checkContentBolsterMaps finds it in the game's tables, which the whole load reads.
    if (std::any_of(m_mapStats.getEntries().begin(), m_mapStats.getEntries().end(),
            [](const MapStatsEntry &map) { return !map.contentOwner.empty(); }))
    {
        return loadWhole();
    }

    // The map additions are known once the map registry is read (bindContentModMaps): chests and items name items,
    // which the whole load checks (checkContentMapItems).
    if (addsAny({ContentModMapAdditionChest, ContentModMapAdditionItem}))
    {
        return loadWhole();
    }

    // Even a script-only mod can ship icons. Item rows and model bindings already took the full load above.
    ItemModelBindings groundModels;
    if (!bindContentModItemArt(assetFileSystem, groundModels))
    {
        return false;
    }

    // Actors and spawns added to maps name their monsters, which only the monster table knows. So do the encounters of
    // the mods' map rows (checkContentModMonsters).
    const bool needsMonsters =
        addsAny({ContentModMapAdditionActor, ContentModMapAdditionSpawn}) || contentModsTouch("map_stats");
    return (!needsMonsters
               || (loadMonsterTable(assetFileSystem) && checkContentMapActors()
                   && checkContentModMonsters(assetFileSystem)))
        && checkContentMapEvents(assetFileSystem);
}

bool GameDataLoader::activateContentMods(
    Engine::AssetFileSystem &assetFileSystem,
    NamedModCatalog &catalog,
    std::vector<SkyLibraryModText> &skyTexts,
    std::string &refusal)
{
    skyTexts.clear();
    refusal.clear();
    setNamedMods(catalog.mountedManifests());
    setContentMods(catalog.contentManifests());
    std::vector<std::string> problems;
    std::optional<std::vector<SkyLibraryModText>> texts;

    if (preflightContentMods(assetFileSystem, m_activeRuleset, m_activeScenario, problems))
    {
        std::string skyProblem;
        texts = readContentModSkyTexts(assetFileSystem, m_contentMods, skyProblem);

        if (!texts)
        {
            problems.push_back(skyProblem);
        }
    }

    if (texts)
    {
        skyTexts = std::move(*texts);
        return true;
    }

    refusal = problems.empty() ? std::string("the mods' tables failed to load") : problems.front();
    refuseContentModSelection(catalog, refusal);
    std::cerr << "Mods: no content mod is on: " << refusal << '\n';
    setContentMods({});
    return assetFileSystem.setPrivateMods({});
}

bool GameDataLoader::preflightContentMods(
    const Engine::AssetFileSystem &assetFileSystem,
    const RulesetDefinition &ruleset,
    AdventureScenario scenario,
    std::vector<std::string> &problems, const GameSaveData *pSave) const
{
    if (m_contentMods.empty() && pSave == nullptr)
    {
        return true;
    }

    // A loader of its own with this one's selection: what it loads is thrown away with it. Its selection is set
    // field by field, because setActiveRuleset also renames the skills of the running game.
    const std::unique_ptr<GameDataLoader> pCandidate = std::make_unique<GameDataLoader>();
    const MapStatsEntry *pMap = pSave ? m_mapStats.findByFileName(pSave->mapFileName) : nullptr;
    pCandidate->m_activeWorldId = pMap ? pMap->worldId : m_activeWorldId;
    pCandidate->m_namedMods = m_namedMods;
    pCandidate->m_contentMods = m_contentMods;
    pCandidate->m_activeRuleset = ruleset;
    pCandidate->m_activeScenario = scenario;

    if (!pCandidate->loadLayers(assetFileSystem))
    {
        problems.push_back("the layers of " + ruleset.name + " could not be loaded");
        return false;
    }

    if (pCandidate->loadContentModTables(assetFileSystem, pSave != nullptr))
    {
        std::string error;
        const auto fits = [&pCandidate, &error](const GameSaveData &save)
        {
            return validateRequiredContentPackages(save, pCandidate->getItemTable(), pCandidate->getHouseTable(),
                pCandidate->getLoadedContentPackageSchemas(), error);
        };
        if (pSave && !fits(*pSave))
        {
            // The load takes undefined items off the save's maps (dropUndefinedWorldItems): judged as it will be then.
            const std::unique_ptr<GameSaveData> repaired = std::make_unique<GameSaveData>(*pSave);

            if (dropUndefinedWorldItems(*repaired, pCandidate->getItemTable()).empty() || !fits(*repaired))
            {
                problems.push_back(error);
                return false;
            }
        }
        if (pSave)
        {
            const MapStats &maps = pCandidate->getMapStats();
            const auto known = [&](const std::string &key)
            {
                const std::string id = key.substr(0, key.find('#'));
                return maps.findByFileName(id) || std::ranges::find(maps.getEntries(), id, &MapStatsEntry::canonicalId)
                    != maps.getEntries().end();
            };
            const auto validBeacons = [&](const Character &member)
            {
                return std::ranges::all_of(member.lloydsBeacons, [&](const std::optional<LloydBeacon> &beacon)
                    { return !beacon || known(beacon->mapName); });
            };
            for (const HiredNpcFollower &follower : pSave->party.hiredNpcFollowers)
            {
                if (!isGeneratedNpcSlot(follower.npcId) && !pCandidate->getNpcDialogTable().getNpc(follower.npcId))
                {
                    problems.push_back("missing follower " + std::to_string(follower.npcId));
                    return false;
                }
            }
            // enterMap updates MAW's current map, rift origin and monster levels. Keep those changes local.
            GameDataRepository tables;
            std::unique_ptr<MawRules> maw;
            const DoomfallOptions &doomfall = pSave->currentSceneKind == SceneKind::Indoor
                ? pSave->indoorScene.doomfall : pSave->outdoorWorld.doomfall;
            if (ruleset.id == MawRulesetId)
            {
                tables.bindTables(*pCandidate);
                RulesetOptions options = pSave->ruleset.options;
                options.doomfall = doomfall;
                maw = createMawRules(tables, options);
                if (!maw)
                {
                    problems.push_back("the saved MAW rules are unavailable");
                    return false;
                }
                maw->setMapInstanceId(pSave->mapInstanceId);
                if (pSave->mawState)
                {
                    maw->setState(*pSave->mawState);
                }
            }
            const GameRules &rules = maw ? maw->gameRules() : standardGameRules();
            const auto validMap = [&](const auto &entry) { return known(entry.first); };
            const auto target = pCandidate->m_mapRegistry.findByFileName(pSave->mapFileName);
            if (!pMap || !target || target->worldId != pMap->worldId || !ruleset.supportsWorld(target->worldId)
                || (!pSave->party.lastOutdoorMapFileName.empty() && !known(pSave->party.lastOutdoorMapFileName))
                || !std::ranges::all_of(pSave->outdoorWorldStates, validMap)
                || !std::ranges::all_of(pSave->indoorSceneStates, validMap)
                || !std::ranges::all_of(pSave->party.members, validBeacons)
                || !std::ranges::all_of(pSave->party.adventurersInnMembers, validBeacons,
                    &AdventurersInnMember::character)
                || !pCandidate->loadSelectedMap(assetFileSystem, target->id, MapLoadPurpose::FullGameplay, {},
                    doomfall.density, &rules.monsters))
            {
                problems.push_back("a map or beacon destination in this save is unavailable");
                return false;
            }
        }
        return true;
    }

    problems.insert(problems.end(), pCandidate->m_contentModProblems.begin(),
        pCandidate->m_contentModProblems.end());

    if (pCandidate->m_contentModProblems.empty())
    {
        problems.push_back("a table the mods contribute to could not be read under " + ruleset.name);
    }

    return false;
}

bool GameDataLoader::loadMonsterTable(const Engine::AssetFileSystem &assetFileSystem)
{
    std::vector<std::vector<std::string>> baseMonsterDataRows;

    const std::string monsterDataPath = engineDataTablePath("monster_data.txt");

    if (!loadTextTableRows(assetFileSystem, monsterDataPath, baseMonsterDataRows))
    {
        return false;
    }

    std::vector<std::vector<std::string>> baseMonsterDescriptorRows;

    const std::string monsterDescriptorPath = engineDataTablePath("monster_descriptors.txt");

    if (!loadTextTableRows(assetFileSystem, monsterDescriptorPath, baseMonsterDescriptorRows))
    {
        return false;
    }

    std::vector<WorldManifest> mountedWorlds;
    std::string manifestError;

    if (!loadMountedWorldManifests(assetFileSystem, mountedWorlds, manifestError))
    {
        std::cerr << "Failed to resolve monster table contributions: " << manifestError << '\n';
        return false;
    }

    const auto composeMonsterRows =
        [&](const std::string &tableName,
            const std::vector<std::vector<std::string>> &baseRows,
            std::vector<std::vector<std::string>> &composedRows) -> bool
        {
            std::vector<KeyedTableContributionRows> contributions;

            for (const WorldManifest &manifest : mountedWorlds)
            {
                for (const TableContributionDefinition &contribution : manifest.tableContributions)
                {
                    if (contribution.table != tableName)
                    {
                        continue;
                    }

                    if (contribution.mode != TableContributionMode::Append)
                    {
                        std::cerr << "Unsupported " << tableName << " contribution mode in package '"
                                  << manifest.id << "'\n";
                        return false;
                    }

                    const ContentIdRangeDefinition *pMonsterRange =
                        manifest.findIdRange(contribution.idDomain);

                    if (pMonsterRange == nullptr)
                    {
                        std::cerr << tableName << " contribution from package '" << manifest.id
                                  << "' has no monster id range\n";
                        return false;
                    }

                    KeyedTableContributionRows contributionRows = {};
                    contributionRows.packageId = manifest.id;
                    contributionRows.idRange = *pMonsterRange;
                    const std::string contributionPath =
                        "worlds/" + manifest.id + "/" + contribution.path;

                    if (!loadTextTableRows(assetFileSystem, contributionPath, contributionRows.rows))
                    {
                        std::cerr << "Failed to read " << tableName << " contribution from package '"
                                  << manifest.id << "': " << contributionPath << '\n';
                        return false;
                    }

                    contributions.push_back(std::move(contributionRows));
                }
            }

            std::string compositionError;

            if (!composeKeyedAppendTableRows(baseRows, contributions, composedRows, compositionError))
            {
                std::cerr << "Failed to compose " << tableName << ": " << compositionError << '\n';
                return false;
            }

            return true;
        };

    std::vector<std::vector<std::string>> monsterDataRows;
    std::vector<std::vector<std::string>> monsterDescriptorRows;

    // The content mods' monsters after the worlds' (monster_stats, monster_descriptors; checkContentModMonsters).
    if (!composeMonsterRows("monster_data", baseMonsterDataRows, monsterDataRows)
        || !composeMonsterRows("monster_descriptors", baseMonsterDescriptorRows, monsterDescriptorRows)
        || !applyContentModTables(monsterDataPath, monsterDataRows)
        || !applyContentModTables(monsterDescriptorPath, monsterDescriptorRows))
    {
        return false;
    }

    if (!m_monsterTable.loadEntriesFromRows(monsterDescriptorRows))
    {
        std::cerr << "Failed to parse monster descriptor data: " << monsterDescriptorPath << '\n';
        return false;
    }

    if (!m_monsterTable.loadDisplayNamesFromRows(monsterDataRows))
    {
        std::cerr << "Failed to parse monster display names: " << monsterDataPath << '\n';
        return false;
    }

    if (!m_monsterTable.loadStatsFromRows(monsterDataRows))
    {
        std::cerr << "Failed to parse monster runtime stats: " << monsterDataPath << '\n';
        return false;
    }

    std::vector<std::vector<std::string>> monsterDeathDropRows;

    const std::string monsterDeathDropPath = dataTablePath("monster_death_drops.txt");

    if (!loadTextTableRows(assetFileSystem, monsterDeathDropPath, monsterDeathDropRows)
        || !applyContentModTables(monsterDeathDropPath, monsterDeathDropRows))
    {
        return false;
    }

    if (!m_monsterTable.loadDeathDropsFromRows(monsterDeathDropRows))
    {
        std::cerr << "Failed to parse monster death drops: " << monsterDeathDropPath << '\n';
        return false;
    }

    if (!loadPlacedMonsterNames(assetFileSystem))
    {
        return false;
    }

    std::vector<std::vector<std::string>> monsterRelationRows;

    const std::string monsterRelationPath = engineDataTablePath("hostile.txt");

    if (!loadTextTableRows(assetFileSystem, monsterRelationPath, monsterRelationRows))
    {
        return false;
    }

    if (!m_monsterTable.loadRelationsFromRows(monsterRelationRows))
    {
        std::cerr << "Failed to parse monster relation table: " << monsterRelationPath << '\n';
        return false;
    }

    // World add-ons over the engine tables: relations.yml (factions and relations), shields.yml (energy shields) and
    // modifiers.yml (true aim, blink, ...), keyed by the world's own monster ids. Monsters no world lists keep the
    // engine's behaviour.
    m_monsterTable.relationAddOns().clear();
    m_monsterTable.shields().clear();
    m_monsterTable.modifiers().clear();

    // One add-on file (kind relations, shields or modifiers) of a package whose monsters are [begin, end].
    const auto loadAddOn = [&](const std::string &kind, const std::string &text, const std::string &owner,
                               uint32_t begin, uint32_t end, std::string &addOnError)
    {
        return kind == "relations" ? m_monsterTable.relationAddOns().loadWorldYaml(text, owner, begin, end, addOnError)
            : kind == "shields"    ? m_monsterTable.shields().loadWorldYaml(text, owner, begin, end, addOnError)
                                   : m_monsterTable.modifiers().loadWorldYaml(text, owner, begin, end, addOnError);
    };
    const auto loadAddOns = [&](const std::string &root, const std::string &owner,
                                const ContentIdRangeDefinition *pMonsterRange)
    {
        for (const char *pKind : {"relations", "shields", "modifiers"})
        {
            const std::string addOnPath = root + pKind + ".yml";

            if (!assetFileSystem.exists(addOnPath))
            {
                continue;
            }

            const std::optional<std::string> text = assetFileSystem.readTextFile(addOnPath);
            std::string addOnError;

            if (pMonsterRange == nullptr || !text)
            {
                std::cerr << "Failed to load " << addOnPath << ": the package needs a monsters id range\n";
                return false;
            }

            if (!loadAddOn(pKind, *text, owner, pMonsterRange->begin, pMonsterRange->end, addOnError))
            {
                std::cerr << "Failed to load " << addOnError << '\n';
                return false;
            }
        }
        return true;
    };

    for (const WorldManifest &manifest : mountedWorlds)
    {
        if (!loadAddOns("worlds/" + manifest.id + "/", manifest.id, manifest.findIdRange("monsters")))
        {
            return false;
        }
    }

    for (const LayerDefinition &layer : m_layers)
    {
        if (layer.idRanges.empty())
        {
            continue;
        }

        const auto range = std::find_if(layer.idRanges.begin(), layer.idRanges.end(),
            [](const ContentIdRangeDefinition &entry) { return entry.domain == "monsters"; });
        if (!loadAddOns(layerPackageRoot(layer.id), layer.id, range != layer.idRanges.end() ? &*range : nullptr))
        {
            return false;
        }
    }

    // The content mods' add-ons (bindings relations, shields, modifiers), over the mod's own monsters range.
    std::vector<std::string> addOnProblems;

    for (const ContentModManifest &mod : m_contentMods)
    {
        for (const ContentModBinding &binding : mod.bindings)
        {
            if (binding.kind != "relations" && binding.kind != "shields" && binding.kind != "modifiers")
            {
                continue;
            }

            const ContentModIdRange *pRange = mod.findIdRange("monsters");
            const std::optional<std::string> text =
                assetFileSystem.readTextFile(Engine::AssetFileSystem::privateModPath(mod.id, binding.path));
            std::string addOnError;

            if (pRange == nullptr)
            {
                addOnProblems.push_back(mod.id + " " + binding.path + ": " + binding.kind + " name the mod's own "
                    "monsters, which need idRanges monsters");
            }
            else if (!text)
            {
                addOnProblems.push_back(mod.id + " " + binding.path + ": the " + binding.kind + " file could not be "
                    "read");
            }
            else if (!loadAddOn(binding.kind, *text, mod.id, pRange->begin, pRange->end, addOnError))
            {
                addOnProblems.push_back(mod.id + " " + binding.path + ": " + addOnError);
            }
        }

        if (mod.findBinding("behaviors") != nullptr)
        {
            const std::vector<std::string> behaviorProblems = contentModBehaviorProblems(mod,
                [&assetFileSystem, &mod](const std::string &path)
                {
                    return assetFileSystem.readTextFile(Engine::AssetFileSystem::privateModPath(mod.id, path));
                },
                assetFileSystem.readTextFile("engine/behaviors/behavior.lua").value_or(std::string()));

            for (const std::string &problem : behaviorProblems)
            {
                addOnProblems.push_back(mod.id + " " + problem);
            }
        }
    }

    for (const std::string &problem : addOnProblems)
    {
        m_contentModProblems.push_back(problem);
        std::cerr << "Mods: " << problem << '\n';
    }

    if (!addOnProblems.empty())
    {
        return false;
    }

    std::vector<std::vector<std::string>> meleeHitMaterialRows;
    const std::string meleeHitMaterialPath = engineDataTablePath("melee_hit_materials.txt");

    if (!loadTextTableRows(assetFileSystem, meleeHitMaterialPath, meleeHitMaterialRows))
    {
        return false;
    }

    if (!m_monsterTable.loadMeleeHitMaterialsFromRows(meleeHitMaterialRows))
    {
        std::cerr << "Failed to parse melee hit materials: " << meleeHitMaterialPath << '\n';
        return false;
    }

    return true;
}

bool GameDataLoader::loadHouseTable(const Engine::AssetFileSystem &assetFileSystem)
{
    std::vector<std::vector<std::string>> rows;
    const std::string sourcePath = dataTablePath("house_data.txt");

    if (!loadTextTableRows(assetFileSystem, sourcePath, rows)
        || !appendWorldTableRows(assetFileSystem, "house_data", 0, rows)
        || !applyContentModTables(sourcePath, rows))
    {
        return false;
    }

    if (!m_houseTable.loadFromRows(rows))
    {
        std::cerr << "Failed to parse house table: " << sourcePath << '\n';
        return false;
    }

    // Every mounted world's shops and services, whichever world the game started in: a game started in MM7 that
    // loads an MM9 save or travels to Chedian talks to MM9's merchants (their ids lie in MM9's own range).
    std::vector<WorldManifest> mountedWorlds;
    std::string manifestError;
    if (!loadMountedWorldManifests(assetFileSystem, mountedWorlds, manifestError))
    {
        std::cerr << "Failed to resolve house table contributions: " << manifestError << '\n';
        return false;
    }

    const auto loadHouseContributionRows =
        [&](
            const std::string &tableName,
            const std::string &idColumnHeader,
            const std::string &rangeLabel,
            std::vector<std::vector<std::string>> &resultRows) -> bool
        {
            for (const WorldManifest &manifest : mountedWorlds)
            {
                for (const TableContributionDefinition &contribution : manifest.tableContributions)
                {
                    if (contribution.table != tableName)
                    {
                        continue;
                    }
                    if (contribution.mode != TableContributionMode::Append)
                    {
                        std::cerr << "Unsupported " << tableName << " contribution mode in package '"
                                  << manifest.id << "'\n";
                        return false;
                    }

                    const ContentIdRangeDefinition *pIdRange = manifest.findIdRange(contribution.idDomain);
                    if (pIdRange == nullptr)
                    {
                        std::cerr << tableName << " contribution from package '" << manifest.id
                                  << "' has no " << rangeLabel << " id range\n";
                        return false;
                    }

                    std::vector<std::vector<std::string>> contributionRows;
                    const std::string contributionPath = "worlds/" + manifest.id + "/" + contribution.path;
                    if (!loadTextTableRows(assetFileSystem, contributionPath, contributionRows))
                    {
                        std::cerr << "Failed to read " << tableName << " contribution from package '"
                                  << manifest.id << "': " << contributionPath << '\n';
                        return false;
                    }

                    for (const std::vector<std::string> &row : contributionRows)
                    {
                        if (row.empty() || row[0].empty() || row[0] == idColumnHeader)
                        {
                            resultRows.push_back(row);
                            continue;
                        }
                        char *pEnd = nullptr;
                        const unsigned long rowId = std::strtoul(row[0].c_str(), &pEnd, 10);
                        if (pEnd == row[0].c_str() || *pEnd != '\0'
                            || rowId < pIdRange->begin || rowId > pIdRange->end)
                        {
                            std::cerr << tableName << " row id is outside package '" << manifest.id
                                      << "' " << rangeLabel << " range: " << row[0] << '\n';
                            return false;
                        }
                        resultRows.push_back(row);
                    }
                }
            }

            // A loaded layer's rows (layer.yml `table: vendors.txt` with an `append` file), in its houses range: a
            // scenario's shops with fixed stock, such as the Kreegans' Forge.
            for (const LayerDefinition &layer : m_layers)
            {
                for (const RulesetTableContribution *pTable :
                    layer.findTables(std::string("engine/data_tables/") + tableName + ".txt", m_activeRuleset.id))
                {
                    const auto range = std::find_if(layer.idRanges.begin(), layer.idRanges.end(),
                        [](const ContentIdRangeDefinition &entry) { return entry.domain == "houses"; });
                    std::vector<std::vector<std::string>> contributionRows;
                    const std::string contributionPath = layerPackageRoot(layer.id) + pTable->appendPath;

                    if (range == layer.idRanges.end() || pTable->appendPath.empty()
                        || !loadTextTableRows(assetFileSystem, contributionPath, contributionRows))
                    {
                        std::cerr << "Failed to read " << tableName << " rows of layer '" << layer.id
                                  << "' (an append file in its houses range): " << contributionPath << '\n';
                        return false;
                    }

                    for (const std::vector<std::string> &row : contributionRows)
                    {
                        if (row.empty() || row[0].empty() || row[0] == idColumnHeader)
                        {
                            continue;
                        }
                        const unsigned long rowId = std::strtoul(row[0].c_str(), nullptr, 10);
                        if (rowId < range->begin || rowId > range->end)
                        {
                            std::cerr << tableName << " row id is outside layer '" << layer.id
                                      << "' houses range: " << row[0] << '\n';
                            return false;
                        }
                        // A layer ships inside the engine package: a shop naming another package would make every
                        // save with its stock ask for a package no game has.
                        if (tableName != "vendor_stock" && (row.size() < 2 || row[1] != "engine"))
                        {
                            std::cerr << tableName << " row " << row[0] << " of layer '" << layer.id
                                      << "' must name the engine package\n";
                            return false;
                        }
                        resultRows.push_back(row);
                    }
                }
            }
            return true;
        };

    std::vector<std::vector<std::string>> vendorRows;
    std::vector<std::vector<std::string>> vendorAliasRows;
    std::vector<std::vector<std::string>> vendorStockRows;
    if (!loadHouseContributionRows("vendors", "vendor_id", "vendor", vendorRows)
        || !loadHouseContributionRows("vendor_aliases", "vendor_id", "vendor", vendorAliasRows)
        || !loadHouseContributionRows("vendor_stock", "vendor_id", "vendor", vendorStockRows))
    {
        return false;
    }
    if (!vendorRows.empty())
    {
        std::string vendorError;
        if (!m_houseTable.appendVendorRows(vendorRows, vendorAliasRows, vendorStockRows, vendorError))
        {
            std::cerr << "Failed to compose vendor tables: " << vendorError << '\n';
            return false;
        }
        // A world's fixed stock is rolled against the Standard enchantment table; under a ruleset that stops rolling
        // an enchantment on a slot (MAW, special_item_enchants.txt), that slot's stock is sold without it. Standard
        // keeps the strict check below.
        if (!m_activeRuleset.isStandard())
        {
            m_houseTable.removeSpecialEnchantsTheRulesetDoesNotRoll(m_itemTable, m_specialItemEnchantTable);
        }
        if (!m_houseTable.validateVendorStock(
                m_itemTable,
                m_standardItemEnchantTable,
                m_specialItemEnchantTable,
                vendorError))
        {
            std::cerr << "Failed to validate vendor stock: " << vendorError << '\n';
            return false;
        }
    }

    std::vector<std::vector<std::string>> serviceVenueRows;
    std::vector<std::vector<std::string>> serviceVenueAliasRows;
    if (!loadHouseContributionRows("service_venues", "service_id", "service venue", serviceVenueRows)
        || !loadHouseContributionRows(
            "service_venue_aliases",
            "service_id",
            "service venue",
            serviceVenueAliasRows))
    {
        return false;
    }
    if (!serviceVenueRows.empty())
    {
        std::string serviceVenueError;
        if (!m_houseTable.appendServiceVenueRows(
                serviceVenueRows,
                serviceVenueAliasRows,
                serviceVenueError, &m_mapStats))
        {
            std::cerr << "Failed to compose service venue tables: " << serviceVenueError << '\n';
            return false;
        }
    }

    std::vector<std::vector<std::string>> animationRows;

    if (loadTextTableRows(assetFileSystem, dataTablePath("house_animations.txt"), animationRows))
    {
        if (!appendWorldTableRows(assetFileSystem, "house_animations", 0, animationRows)
            || !applyContentModTables(engineDataTablePath("house_animations.txt"), animationRows))
        {
            return false;
        }

        // Animation loading can create an otherwise empty house. Resolve new rows against real houses first.
        if (const auto *pAnimations = contentModProvenance("house_animations"))
        {
            for (const ContentModRecordOrigin &origin : pAnimations->records)
            {
                const uint32_t id = std::stoul(origin.key.substr(origin.key.rfind('/') + 1));
                if (!m_houseTable.get(id))
                {
                    m_contentModProblems.push_back(origin.source.text() + ": no house " + std::to_string(id));
                    return false;
                }
            }
        }

        std::vector<std::vector<std::string>> movieRows;

        if (loadTextTableRows(assetFileSystem, dataTablePath("house_movies.txt"), movieRows))
        {
            if (!appendWorldTableRows(assetFileSystem, "house_movies", 0, movieRows)
                || !applyContentModTables(engineDataTablePath("house_movies.txt"), movieRows))
            {
                return false;
            }

            m_houseTable.loadAnimationRows(animationRows, movieRows);
        }
        else
        {
            m_houseTable.loadAnimationRows(animationRows);
        }
    }

    const std::string soloStockPath = engineDataTablePath("solo_shop_stock.yml");
    const std::optional<std::string> soloStockText = readRulesetDataFile(assetFileSystem, soloStockPath);
    std::string soloStockError;

    if (!soloStockText || !m_houseTable.loadSoloStockYaml(*soloStockText, soloStockError))
    {
        std::cerr << "Failed to load " << soloStockPath << (soloStockError.empty() ? "" : ": " + soloStockError)
                  << '\n';
        return false;
    }

    return true;
}

bool GameDataLoader::loadNpcDialogTable(const Engine::AssetFileSystem &assetFileSystem)
{
    std::vector<std::vector<std::string>> greetingRows;

    if (!loadFirstTextTableRows(
            assetFileSystem,
            {engineDataTablePath("npc_greet.txt")},
            greetingRows)
        || !appendWorldTableRows(assetFileSystem, "npc_greet", 0, greetingRows)
        || !applyContentModTables(engineDataTablePath("npc_greet.txt"), greetingRows))
    {
        return false;
    }

    std::vector<std::vector<std::string>> textRows;

    if (!loadFirstTextTableRows(
            assetFileSystem,
            {engineDataTablePath("npc_topic_text.txt")},
            textRows)
        || !appendWorldTableRows(assetFileSystem, "npc_topic_text", 0, textRows)
        || !applyContentModTables(engineDataTablePath("npc_topic_text.txt"), textRows))
    {
        return false;
    }

    std::vector<std::vector<std::string>> topicRows;

    if (!loadFirstTextTableRows(
            assetFileSystem,
            {engineDataTablePath("npc_topic.txt")},
            topicRows)
        || !appendWorldTableRows(assetFileSystem, "npc_topic", 0, topicRows)
        || !applyContentModTables(engineDataTablePath("npc_topic.txt"), topicRows))
    {
        return false;
    }

    std::vector<std::vector<std::string>> npcRows;

    if (!loadFirstTextTableRows(
            assetFileSystem,
            {engineDataTablePath("npc.txt")},
            npcRows)
        || !appendWorldTableRows(assetFileSystem, "npc", 0, npcRows)
        || !applyContentModTables(engineDataTablePath("npc.txt"), npcRows))
    {
        return false;
    }

    std::vector<std::vector<std::string>> newsRows;

    if (!loadFirstTextTableRows(
            assetFileSystem,
            {engineDataTablePath("npc_news.txt")},
            newsRows)
        || !appendWorldTableRows(assetFileSystem, "npc_news", 0, newsRows))
    {
        return false;
    }

    std::vector<std::vector<std::string>> groupRows;

    if (!loadFirstTextTableRows(
            assetFileSystem,
            {engineEnglishDataTablePath("npc_group.txt")},
            groupRows))
    {
        return false;
    }

    if (!m_npcDialogTable.loadGreetingsFromRows(greetingRows)
        || !m_npcDialogTable.loadNewsFromRows(newsRows)
        || !m_npcDialogTable.loadGroupNewsFromRows(groupRows)
        || !m_npcDialogTable.loadTextsFromRows(textRows)
        || !m_npcDialogTable.loadTopicsFromRows(topicRows)
        || !m_npcDialogTable.loadNpcRows(npcRows))
    {
        std::cerr << "Failed to parse NPC dialog tables\n";
        return false;
    }

    return true;
}

bool GameDataLoader::loadWorldScopedTables(const Engine::AssetFileSystem &assetFileSystem)
{
    // The active world's own tables, empty in a world without them. Map transitions, teacher schedules, transport
    // routes and hirelings are world.yml `distribution` contributions any world may declare (MM9 must); the RUDE
    // dialogue, its skill trainers and the quest interactions are MM9's own formats. A world switch loads them again
    // for the new world: GameApplication::activateWorldForMap.
    std::string manifestError;
    const WorldManifest manifest = loadActiveWorldManifestOrDefault(assetFileSystem, m_activeWorldId, manifestError);

    if (!manifestError.empty() || (m_activeWorldId == "mm9" && !manifest.loadedFromFile))
    {
        std::cerr << "Failed to resolve the world tables of " << m_activeWorldId << ": " << manifestError << '\n';
        return false;
    }

    // npc_group.txt's group news is MMerge's, for MM6-MM8's groups; a world whose groups are its own turns it off.
    m_npcDialogTable.setGroupNewsDefaults(manifest.streetNpcGroupNews);

    return loadWorldAwardTextOverrides(assetFileSystem, manifest)
        && loadMm9MapTransitionTable(assetFileSystem, manifest)
        && loadMm9TeacherScheduleTable(assetFileSystem, manifest)
        && loadMm9RudeDialogueTable(assetFileSystem)
        && loadMm9TransportRouteTable(assetFileSystem, manifest)
        && loadMm9SkillTrainerTable(assetFileSystem)
        && loadMm9HirelingTable(assetFileSystem, manifest)
        && loadMm9QuestInteractionTable(assetFileSystem);
}

namespace
{
// A world's one distribution-mode contribution of `table`: null when the world declares none. MM9 must declare it; a
// table given twice or in another mode stops the load.
bool worldDistributionContribution(
    const WorldManifest &manifest,
    const std::string &table,
    const TableContributionDefinition *&pContribution)
{
    pContribution = nullptr;

    for (const TableContributionDefinition &contribution : manifest.tableContributions)
    {
        if (contribution.table != table)
        {
            continue;
        }

        if (pContribution != nullptr || contribution.mode != TableContributionMode::Distribution)
        {
            std::cerr << "World " << manifest.id << " needs one distribution-mode " << table << " contribution\n";
            return false;
        }

        pContribution = &contribution;
    }

    if (pContribution == nullptr && manifest.id == "mm9")
    {
        std::cerr << "MM9 world manifest has no " << table << " contribution\n";
        return false;
    }

    return true;
}
}

bool GameDataLoader::loadMm9RudeDialogueTable(const Engine::AssetFileSystem &assetFileSystem)
{
    m_pMm9RudeDialogueTable.reset();
    if (m_activeWorldId != "mm9")
    {
        return true;
    }

    m_pMm9RudeDialogueTable = std::make_shared<Mm9RudeDialogueTable>();
    if (!m_pMm9RudeDialogueTable->load(assetFileSystem))
    {
        std::cerr << "Failed to load MM9 RUDE dialogue assets\n";
        for (const std::string &error : m_pMm9RudeDialogueTable->errors())
        {
            std::cerr << "  " << error << '\n';
        }
        return false;
    }

    // A world switch into MM9 builds the table again: the ruleset's rows go back on it.
    return loadRulesetMm9DialogueRows(assetFileSystem);
}

bool GameDataLoader::loadRulesetMm9DialogueRows(const Engine::AssetFileSystem &assetFileSystem)
{
    // The ruleset's rows on MM9 people (MAW: the skill reset and Dimensional Maps on Hjordisa the Hag, the Jarls'
    // bounties), on the MM9 table whenever it is built: at a start in MM9 and at every world switch into it.
    return m_pMm9RudeDialogueTable == nullptr || addRulesetMm9DialogueRows(assetFileSystem, *m_pMm9RudeDialogueTable);
}

bool GameDataLoader::addRulesetMm9DialogueRows(
    const Engine::AssetFileSystem &assetFileSystem,
    Mm9RudeDialogueTable &table) const
{
    if (m_activeRuleset.id != MawRulesetId)
    {
        return true;
    }

    const std::string path = rulesetPackageRoot(m_activeRuleset.id) + "worlds/mm9/dialogue.yml";
    const std::optional<std::string> text = assetFileSystem.readTextFile(path);

    if (text && !table.loadRulesetRowsText(path, *text))
    {
        for (const std::string &rowError : table.errors())
        {
            std::cerr << "Failed to load MAW's MM9 dialogue rows: " << rowError << '\n';
        }
        return false;
    }

    return true;
}

bool GameDataLoader::loadMm9SkillTrainerTable(const Engine::AssetFileSystem &assetFileSystem)
{
    m_pMm9SkillTrainerTable.reset();
    if (m_activeWorldId != "mm9")
    {
        return true;
    }

    m_pMm9SkillTrainerTable = readMm9SkillTrainerTable(assetFileSystem, getMm9RudeDialogueTable());
    return m_pMm9SkillTrainerTable != nullptr;
}

std::shared_ptr<Mm9SkillTrainerTable> GameDataLoader::readMm9SkillTrainerTable(
    const Engine::AssetFileSystem &assetFileSystem,
    const Mm9RudeDialogueTable &dialogue)
{
    std::string manifestError;
    const std::optional<WorldManifest> manifest =
        loadWorldManifest(assetFileSystem, "worlds/mm9/world.yml", "mm9", manifestError);
    if (!manifest || !manifestError.empty())
    {
        std::cerr << "Failed to resolve MM9 skill-trainer contribution: " << manifestError << '\n';
        return nullptr;
    }

    const TableContributionDefinition *pTrainerContribution = nullptr;
    for (const TableContributionDefinition &contribution : manifest->tableContributions)
    {
        if (contribution.table != "skill_trainers")
        {
            continue;
        }
        if (pTrainerContribution != nullptr || contribution.mode != TableContributionMode::Distribution)
        {
            std::cerr << "MM9 requires one distribution-mode skill_trainers contribution\n";
            return nullptr;
        }
        pTrainerContribution = &contribution;
    }
    if (pTrainerContribution == nullptr)
    {
        std::cerr << "MM9 world manifest has no skill_trainers contribution\n";
        return nullptr;
    }

    std::shared_ptr<Mm9SkillTrainerTable> pTable = std::make_shared<Mm9SkillTrainerTable>();
    std::vector<std::vector<std::string>> rows;
    const std::string path = "worlds/" + manifest->id + "/" + pTrainerContribution->path;
    if (!loadTextTableRows(assetFileSystem, path, rows) || !pTable->loadFromRows(rows, dialogue))
    {
        std::cerr << "Failed to load MM9 skill-trainer contribution: " << path << '\n';
        for (const std::string &error : pTable->errors())
        {
            std::cerr << "  " << error << '\n';
        }
        return nullptr;
    }
    return pTable;
}

bool GameDataLoader::loadMm9HirelingTable(
    const Engine::AssetFileSystem &assetFileSystem,
    const WorldManifest &manifest)
{
    m_pMm9HirelingTable.reset();
    const TableContributionDefinition *pHirelingContribution = nullptr;

    if (!worldDistributionContribution(manifest, "hirelings", pHirelingContribution))
    {
        return false;
    }

    // A world that declares no such table reads nothing.
    if (pHirelingContribution == nullptr)
    {
        return true;
    }

    m_pMm9HirelingTable = std::make_shared<Mm9HirelingTable>();
    std::vector<std::vector<std::string>> rows;
    const std::string path = "worlds/" + manifest.id + "/" + pHirelingContribution->path;
    if (!loadTextTableRows(assetFileSystem, path, rows) || !m_pMm9HirelingTable->loadFromRows(rows))
    {
        std::cerr << "Failed to load MM9 hireling contribution: " << path << '\n';
        for (const std::string &error : m_pMm9HirelingTable->errors())
        {
            std::cerr << "  " << error << '\n';
        }
        return false;
    }
    return true;
}

bool GameDataLoader::loadMm9TransportRouteTable(
    const Engine::AssetFileSystem &assetFileSystem,
    const WorldManifest &manifest)
{
    m_pMm9TransportRouteTable.reset();
    const TableContributionDefinition *pRouteContribution = nullptr;

    if (!worldDistributionContribution(manifest, "transport_routes", pRouteContribution))
    {
        return false;
    }

    // A world that declares no such table reads nothing.
    if (pRouteContribution == nullptr)
    {
        return true;
    }

    m_pMm9TransportRouteTable = std::make_shared<Mm9TransportRouteTable>();
    std::vector<std::vector<std::string>> rows;
    const std::string path = "worlds/" + manifest.id + "/" + pRouteContribution->path;
    if (!loadTextTableRows(assetFileSystem, path, rows)
        || !m_pMm9TransportRouteTable->loadFromRows(rows, m_mapRegistry, getMm9RudeDialogueTable()))
    {
        std::cerr << "Failed to load MM9 transport-route contribution: " << path << '\n';
        for (const std::string &error : m_pMm9TransportRouteTable->errors())
        {
            std::cerr << "  " << error << '\n';
        }
        return false;
    }
    return true;
}

bool GameDataLoader::loadMm9QuestInteractionTable(const Engine::AssetFileSystem &assetFileSystem)
{
    m_mm9QuestInteractionTable.clear();
    if (m_activeWorldId != "mm9")
    {
        return true;
    }

    if (!m_mm9QuestInteractionTable.load(assetFileSystem))
    {
        std::cerr << "Failed to load MM9 quest-interaction metadata\n";
        for (const std::string &error : m_mm9QuestInteractionTable.errors())
        {
            std::cerr << "  " << error << '\n';
        }
        return false;
    }
    return true;
}

bool GameDataLoader::loadMm9MapTransitionTable(
    const Engine::AssetFileSystem &assetFileSystem,
    const WorldManifest &manifest)
{
    m_pMm9MapTransitionTable.reset();
    const TableContributionDefinition *pTransitionContribution = nullptr;

    if (!worldDistributionContribution(manifest, "map_transitions", pTransitionContribution))
    {
        return false;
    }

    // A world that declares no such table reads nothing.
    if (pTransitionContribution == nullptr)
    {
        return true;
    }

    m_pMm9MapTransitionTable = std::make_shared<Mm9MapTransitionTable>();
    std::vector<std::vector<std::string>> rows;
    const std::string path = "worlds/" + manifest.id + "/" + pTransitionContribution->path;
    if (!loadTextTableRows(assetFileSystem, path, rows)
        || !m_pMm9MapTransitionTable->loadFromRows(rows, m_mapRegistry))
    {
        std::cerr << "Failed to load MM9 map transition contribution: " << path << '\n';
        for (const std::string &error : m_pMm9MapTransitionTable->errors())
        {
            std::cerr << "  " << error << '\n';
        }
        return false;
    }
    return true;
}

bool GameDataLoader::loadMm9TeacherScheduleTable(
    const Engine::AssetFileSystem &assetFileSystem,
    const WorldManifest &manifest)
{
    m_pMm9TeacherScheduleTable.reset();
    const TableContributionDefinition *pScheduleContribution = nullptr;

    if (!worldDistributionContribution(manifest, "teacher_schedules", pScheduleContribution))
    {
        return false;
    }

    // A world that declares no such table reads nothing.
    if (pScheduleContribution == nullptr)
    {
        return true;
    }

    m_pMm9TeacherScheduleTable = std::make_shared<Mm9TeacherScheduleTable>();
    std::vector<std::vector<std::string>> rows;
    const std::string path = "worlds/" + manifest.id + "/" + pScheduleContribution->path;
    if (!loadTextTableRows(assetFileSystem, path, rows)
        || !m_pMm9TeacherScheduleTable->loadFromRows(rows, m_mapRegistry))
    {
        std::cerr << "Failed to load MM9 teacher schedule contribution: " << path << '\n';
        for (const std::string &error : m_pMm9TeacherScheduleTable->errors())
        {
            std::cerr << "  " << error << '\n';
        }
        return false;
    }
    return true;
}

bool GameDataLoader::loadAwardTable(const Engine::AssetFileSystem &assetFileSystem)
{
    std::vector<std::vector<std::string>> awardRows;
    std::vector<std::vector<std::string>> aliasRows;

    if (!loadFirstTextTableRows(assetFileSystem, {engineEnglishDataTablePath("awards.txt")}, awardRows)
        || !appendWorldTableRows(assetFileSystem, "awards", 0, awardRows)
        || !applyContentModTables(engineDataTablePath("english/awards.txt"), awardRows))
    {
        std::cerr << "Failed to read award table\n";
        return false;
    }

    if (!loadFirstTextTableRows(
            assetFileSystem,
            {engineEnglishDataTablePath("award_display_aliases.txt")},
            aliasRows))
    {
        std::cerr << "Failed to read award display alias table\n";
        return false;
    }

    if (!m_awardTable.loadFromRows(awardRows, aliasRows))
    {
        std::cerr << "Failed to parse award tables\n";
        return false;
    }

    return true;
}

bool GameDataLoader::loadWorldAwardTextOverrides(
    const Engine::AssetFileSystem &assetFileSystem,
    const WorldManifest &manifest)
{
    // The active world's wording of engine award rows (Xeen's arena awards 46-49, D-39): `award_texts` contributions in
    // mode override. Every other world, and a world switch away, shows the loaded texts again.
    std::vector<std::vector<std::string>> rows;

    for (const TableContributionDefinition &contribution : manifest.tableContributions)
    {
        if (contribution.table != "award_texts")
        {
            continue;
        }

        const std::string path = "worlds/" + manifest.id + "/" + contribution.path;
        std::vector<std::vector<std::string>> contributionRows;

        if (contribution.mode != TableContributionMode::Override
            || !loadTextTableRows(assetFileSystem, path, contributionRows))
        {
            std::cerr << "World " << manifest.id << ": award_texts must be mode override with a readable file: " << path
                      << '\n';
            return false;
        }

        rows.insert(rows.end(), contributionRows.begin(), contributionRows.end());
    }

    std::string errorMessage;

    if (!m_awardTable.applyTextOverrides(rows, errorMessage))
    {
        std::cerr << "World " << manifest.id << ": " << errorMessage << '\n';
        return false;
    }

    return true;
}

bool GameDataLoader::loadJournalTables(const Engine::AssetFileSystem &assetFileSystem)
{
    std::vector<std::vector<std::string>> questRows;

    if (!loadFirstTextTableRows(assetFileSystem, {engineEnglishDataTablePath("quests.txt")}, questRows))
    {
        std::cerr << "Failed to read journal quest table\n";
        return false;
    }

    // Every mounted world's quest notes, whichever world the game started in: QBits are the party's own, and a game
    // started in MM7 that loads an MM9 save or travels to Chedian keeps its quest log (each world's notes lie in its
    // own QBit range).
    std::vector<WorldManifest> mountedWorlds;
    std::string manifestError;

    if (!loadMountedWorldManifests(assetFileSystem, mountedWorlds, manifestError))
    {
        std::cerr << "Failed to resolve journal quest overlays: " << manifestError << '\n';
        return false;
    }

    for (const WorldManifest &manifest : mountedWorlds)
    {
        const std::string questOverlayPath = "worlds/" + manifest.id + "/data_tables/english/quests_overlay.txt";
        const std::optional<std::string> overlayContents = assetFileSystem.readTextFile(questOverlayPath);

        if (!overlayContents)
        {
            continue;
        }

        const std::optional<Engine::TextTable> overlayTable =
            Engine::TextTable::parseTabSeparated(*overlayContents);

        if (!overlayTable)
        {
            std::cerr << "Failed to parse journal quest overlay: " << questOverlayPath << '\n';
            return false;
        }

        for (size_t rowIndex = 0; rowIndex < overlayTable->getRowCount(); ++rowIndex)
        {
            questRows.push_back(overlayTable->getRow(rowIndex));
        }
    }

    if (!appendWorldTableRows(assetFileSystem, "quests", 0, questRows)
        || !applyContentModTables(engineEnglishDataTablePath("quests.txt"), questRows))
    {
        return false;
    }

    std::vector<std::vector<std::string>> historyRows;

    if (!loadFirstTextTableRows(assetFileSystem, {engineEnglishDataTablePath("history.txt")}, historyRows))
    {
        std::cerr << "Failed to read journal history table\n";
        return false;
    }

    std::vector<std::vector<std::string>> autonoteRows;

    if (!loadFirstTextTableRows(assetFileSystem, {engineEnglishDataTablePath("autonote.txt")}, autonoteRows)
        || !appendWorldTableRows(assetFileSystem, "autonote", 0, autonoteRows)
        || !applyContentModTables(engineDataTablePath("english/autonote.txt"), autonoteRows))
    {
        std::cerr << "Failed to read journal autonote table\n";
        return false;
    }

    if (!m_journalQuestTable.loadFromRows(questRows))
    {
        std::cerr << "Failed to parse journal quest table\n";
        return false;
    }

    for (const ContentModRecordOrigin &record : m_contentModProvenance["quests"].records)
    {
        uint32_t qbitId = 0;
        const size_t name = record.key.rfind('/') + 1;

        if (std::from_chars(record.key.data() + name, record.key.data() + record.key.size(), qbitId).ec == std::errc())
        {
            m_journalQuestTable.setMod(qbitId, record.source.mod);
        }
    }

    if (!m_journalHistoryTable.loadFromRows(historyRows))
    {
        std::cerr << "Failed to parse journal history table\n";
        return false;
    }

    std::vector<std::vector<std::string>> mm7HistoryRows;

    if (!loadFirstTextTableRows(assetFileSystem, {engineEnglishDataTablePath("mm7_history.txt")}, mm7HistoryRows))
    {
        std::cerr << "Failed to read MM7 journal history table\n";
        return false;
    }

    if (!m_journalHistoryTable.loadFromRowsForContinent(2u, mm7HistoryRows))
    {
        std::cerr << "Failed to parse MM7 journal history table\n";
        return false;
    }

    if (!m_journalAutonoteTable.loadFromRows(autonoteRows))
    {
        std::cerr << "Failed to parse journal autonote table\n";
        return false;
    }

    return true;
}

bool GameDataLoader::loadClassSkillTable(const Engine::AssetFileSystem &assetFileSystem)
{
    std::vector<std::vector<std::string>> capRows;

    if (!loadTextTableRows(assetFileSystem, engineDataTablePath("class_skills.txt"), capRows))
    {
        return false;
    }

    std::vector<std::vector<std::string>> startingRows;

    if (!loadTextTableRows(assetFileSystem, engineDataTablePath("class_starting_skills.txt"), startingRows))
    {
        return false;
    }

    std::vector<std::vector<std::string>> classExtraRows;

    if (!loadTextTableRows(assetFileSystem, engineDataTablePath("class_extra.txt"), classExtraRows))
    {
        return false;
    }

    std::vector<std::vector<std::string>> classMultiplierRows;

    if (!loadTextTableRows(assetFileSystem, engineDataTablePath("class_multipliers.txt"), classMultiplierRows))
    {
        return false;
    }

    if (!m_classSkillTable.loadCapsFromRows(capRows)
        || !m_classSkillTable.loadStartingSkillsFromRows(startingRows)
        || !m_classSkillTable.loadClassMetadataFromRows(classExtraRows)
        || !m_classSkillTable.loadClassSpellPointMetadataFromRows(classMultiplierRows))
    {
        std::cerr << "Failed to parse class skill tables\n";
        return false;
    }

    std::map<uint32_t, uint32_t> promotionLines;

    for (const LayerDefinition &layer : m_layers)
    {
        promotionLines.insert(layer.promotionLines.begin(), layer.promotionLines.end());
    }

    m_classSkillTable.setPromotionLines(promotionLines);
    registerClassPromotionLines(promotionLines);
    return true;
}

bool GameDataLoader::loadClassMultiplierTable(const Engine::AssetFileSystem &assetFileSystem)
{
    std::vector<std::vector<std::string>> rows;

    if (!loadTextTableRows(assetFileSystem, engineDataTablePath("class_multipliers.txt"), rows))
    {
        return false;
    }

    if (!m_classMultiplierTable.loadFromRows(rows))
    {
        std::cerr << "Failed to parse class multiplier table\n";
        return false;
    }

    std::vector<std::vector<std::string>> classExtraRows;

    if (!loadTextTableRows(assetFileSystem, engineDataTablePath("class_extra.txt"), classExtraRows))
    {
        return false;
    }

    if (!m_classMultiplierTable.applyClassExtraRows(classExtraRows))
    {
        std::cerr << "Failed to apply class metadata table\n";
        return false;
    }

    return true;
}

bool GameDataLoader::loadRosterTable(const Engine::AssetFileSystem &assetFileSystem)
{
    std::vector<std::vector<std::string>> rows;

    const std::string rosterPath = engineDataTablePath("roster.txt");

    if (!loadTextTableRows(assetFileSystem, rosterPath, rows)
        || !appendWorldTableRows(assetFileSystem, "roster", 0, rows) || !applyContentModTables(rosterPath, rows))
    {
        return false;
    }

    // The mods' adventurers are checked against their portraits (checkContentModCharacters).
    m_contentRosterRows = contentModsTouch("roster") ? rows : std::vector<std::vector<std::string>>();

    if (!m_rosterTable.loadFromRows(rows, &m_classSkillTable))
    {
        std::cerr << "Failed to parse roster table: " << rosterPath << '\n';
        return false;
    }

    return true;
}

bool GameDataLoader::loadCharacterDollTable(const Engine::AssetFileSystem &assetFileSystem)
{
    std::vector<std::vector<std::string>> characterRows;

    const std::string characterDataPath = engineDataTablePath("character_data.txt");

    if (!loadTextTableRows(assetFileSystem, characterDataPath, characterRows))
    {
        std::cerr << "Failed to read character doll table: " << characterDataPath << '\n';
        return false;
    }

    if (!applyContentModTables(characterDataPath, characterRows))
    {
        return false;
    }

    // The mods' portraits are checked against the game's rows (checkContentModCharacters).
    m_contentCharacterRows =
        contentModsTouch("character_data") ? characterRows : std::vector<std::vector<std::string>>();

    std::vector<std::vector<std::string>> dollTypeRows;

    const std::string dollTypesPath = engineDataTablePath("doll_types.txt");

    if (!loadTextTableRows(assetFileSystem, dollTypesPath, dollTypeRows))
    {
        std::cerr << "Failed to read doll type table: " << dollTypesPath << '\n';
        return false;
    }

    if (!m_characterDollTable.loadCharacterRows(characterRows))
    {
        std::cerr << "Failed to parse character doll table: " << characterDataPath << '\n';
        return false;
    }

    if (!m_characterDollTable.loadDollTypeRows(dollTypeRows))
    {
        std::cerr << "Failed to parse doll type table: " << dollTypesPath << '\n';
        return false;
    }

    std::vector<std::string> unmountedWorldIds;

    for (const auto &[characterId, entry] : m_characterDollTable.characters())
    {
        (void)characterId;

        if (!entry.worldId.empty()
            && std::find(unmountedWorldIds.begin(), unmountedWorldIds.end(), entry.worldId) == unmountedWorldIds.end()
            && !isWorldPackageMounted(assetFileSystem, entry.worldId))
        {
            unmountedWorldIds.push_back(entry.worldId);
        }
    }

    for (const std::string &worldId : unmountedWorldIds)
    {
        m_characterDollTable.removeCharactersOfWorld(worldId);
    }

    return true;
}

bool GameDataLoader::loadCharacterInspectTable(const Engine::AssetFileSystem &assetFileSystem)
{
    std::vector<std::vector<std::string>> statRows;

    const std::string statsPath = engineEnglishDataTablePath("stats.txt");

    if (!loadTextTableRows(assetFileSystem, statsPath, statRows))
    {
        std::cerr << "Failed to read character inspect table: " << statsPath << '\n';
        return false;
    }

    std::vector<std::vector<std::string>> skillRows;

    const std::string skillDesPath = engineEnglishDataTablePath("skill_des.txt");

    if (!loadTextTableRows(assetFileSystem, skillDesPath, skillRows))
    {
        std::cerr << "Failed to read character inspect table: " << skillDesPath << '\n';
        return false;
    }

    std::vector<std::vector<std::string>> classRows;

    const std::string classPath = engineEnglishDataTablePath("class.txt");

    if (!loadTextTableRows(assetFileSystem, classPath, classRows))
    {
        std::cerr << "Failed to read character inspect table: " << classPath << '\n';
        return false;
    }

    if (!m_characterInspectTable.loadStatRows(statRows)
        || !m_characterInspectTable.loadSkillRows(skillRows)
        || !m_characterInspectTable.loadClassRows(classRows))
    {
        std::cerr << "Failed to parse character inspect tables\n";
        return false;
    }

    return true;
}

bool GameDataLoader::loadRaceStartingStatsTable(const Engine::AssetFileSystem &assetFileSystem)
{
    std::vector<std::vector<std::string>> rows;
    const std::string tablePath = engineDataTablePath("class_starting_stats.txt");

    if (!loadTextTableRows(assetFileSystem, tablePath, rows))
    {
        std::cerr << "Failed to read class starting stats table: " << tablePath << '\n';
        return false;
    }

    if (!m_raceStartingStatsTable.loadFromRows(rows))
    {
        std::cerr << "Failed to parse class starting stats table: " << tablePath << '\n';
        return false;
    }

    return true;
}

bool GameDataLoader::loadReadableScrollTable(const Engine::AssetFileSystem &assetFileSystem)
{
    std::vector<std::vector<std::string>> baseRows;

    if (!loadFirstTextTableRows(assetFileSystem, {engineEnglishDataTablePath("scroll.txt")}, baseRows))
    {
        std::cerr << "Failed to read readable scroll table\n";
        return false;
    }

    std::vector<WorldManifest> mountedWorlds;
    std::string manifestError;

    if (!loadMountedWorldManifests(assetFileSystem, mountedWorlds, manifestError))
    {
        std::cerr << "Failed to resolve readable table contributions: " << manifestError << '\n';
        return false;
    }

    std::vector<KeyedTableContributionRows> readableContributions;

    for (const WorldManifest &manifest : mountedWorlds)
    {
        for (const TableContributionDefinition &contribution : manifest.tableContributions)
        {
            if (contribution.table != "readable_scrolls")
            {
                continue;
            }

            if (contribution.mode != TableContributionMode::Append)
            {
                std::cerr << "Unsupported readable table contribution mode in package '" << manifest.id << "'\n";
                return false;
            }

            const ContentIdRangeDefinition *pIdRange = manifest.findIdRange(contribution.idDomain);

            if (pIdRange == nullptr)
            {
                std::cerr << "Readable contribution from package '" << manifest.id << "' has no id range\n";
                return false;
            }

            KeyedTableContributionRows contributionRows = {};
            contributionRows.packageId = manifest.id;
            contributionRows.idRange = *pIdRange;
            const std::string contributionPath = "worlds/" + manifest.id + "/" + contribution.path;

            if (!loadTextTableRows(assetFileSystem, contributionPath, contributionRows.rows))
            {
                std::cerr << "Failed to read readable contribution from package '" << manifest.id << "': "
                          << contributionPath << '\n';
                return false;
            }

            readableContributions.push_back(std::move(contributionRows));
        }
    }

    std::vector<std::vector<std::string>> rows;
    std::string compositionError;

    if (!composeKeyedAppendTableRows(baseRows, readableContributions, rows, compositionError))
    {
        std::cerr << "Failed to compose readable scroll table: " << compositionError << '\n';
        return false;
    }

    if (!applyContentModTables(engineEnglishDataTablePath("scroll.txt"), rows)
        || !m_readableScrollTable.loadFromRows(rows))
    {
        std::cerr << "Failed to parse readable scroll table\n";
        return false;
    }

    return true;
}

bool GameDataLoader::loadPotionMixingTable(const Engine::AssetFileSystem &assetFileSystem)
{
    std::vector<std::vector<std::string>> rows;

    if (!loadFirstTextTableRows(assetFileSystem, {engineEnglishDataTablePath("potion.txt")}, rows))
    {
        return false;
    }

    if (!m_potionMixingTable.loadFromRows(rows))
    {
        std::cerr << "Failed to parse potion mixing table\n";
        return false;
    }

    return true;
}

bool GameDataLoader::loadPotionNoteTable(const Engine::AssetFileSystem &assetFileSystem)
{
    std::vector<std::vector<std::string>> rows;

    if (!loadFirstTextTableRows(assetFileSystem, {engineEnglishDataTablePath("potnotes.txt")}, rows))
    {
        return false;
    }

    if (!m_potionNoteTable.loadFromRows(rows))
    {
        std::cerr << "Failed to parse potion note table\n";
        return false;
    }

    return true;
}

bool GameDataLoader::loadTransitionTable(const Engine::AssetFileSystem &assetFileSystem)
{
    std::vector<std::vector<std::string>> rows;

    if (!loadFirstTextTableRows(assetFileSystem, {engineEnglishDataTablePath("trans.txt")}, rows))
    {
        return false;
    }

    // A world's entrance texts (its data_tables/english/trans.txt, ids in its declared range): the line a MoveToMap
    // with that id shows in the entrance window in place of "Do you wish to enter X?".
    if (!appendWorldTableRows(assetFileSystem, "trans", 0, rows)
        || !applyContentModTables(engineDataTablePath("english/trans.txt"), rows))
    {
        return false;
    }

    if (!m_transitionTable.loadFromRows(rows))
    {
        std::cerr << "Failed to parse transition table.\n";
        return false;
    }

    // MMerge's per-destination entrance texts, for MM6-MM8 entrances whose own text is missing or belongs elsewhere.
    std::vector<std::vector<std::string>> mapTextRows;

    if (!loadFirstTextTableRows(assetFileSystem, {engineDataTablePath("transition_map_texts.txt")}, mapTextRows)
        || !applyContentModTables(engineDataTablePath("transition_map_texts.txt"), mapTextRows)
        || !m_transitionTable.loadMapTextsFromRows(mapTextRows))
    {
        std::cerr << "Failed to parse transition map text table.\n";
        return false;
    }

    return true;
}

bool GameDataLoader::loadMergedBaseTables(const Engine::AssetFileSystem &assetFileSystem)
{
    const auto loadBaseTable =
        [this, &assetFileSystem](const char *pFileName, auto &table, const char *pDisplayName) -> bool
        {
            const std::string tablePath = engineDataTablePath(pFileName);
            std::vector<std::vector<std::string>> rows;

            if (!loadTextTableRows(assetFileSystem, tablePath, rows))
            {
                std::cerr << "Failed to read merged base table: " << tablePath << '\n';
                return false;
            }

            if (!applyContentModTables(tablePath, rows) || !table.loadFromRows(rows))
            {
                std::cerr << "Failed to parse merged base table: " << pDisplayName << '\n';
                return false;
            }

            return true;
        };

    // A base table with the rows the mounted worlds add to it (appendWorldTableRows), keyed by an id in
    // contributionIdColumn.
    const auto loadComposedKeyedTable =
        [this, &assetFileSystem](
            const char *pFileName,
            const char *pContributionName,
            size_t contributionIdColumn,
            auto &table,
            const char *pDisplayName) -> bool
        {
            const std::string tablePath = engineDataTablePath(pFileName);
            std::vector<std::vector<std::string>> rows;

            if (!loadTextTableRows(assetFileSystem, tablePath, rows))
            {
                std::cerr << "Failed to read merged base table: " << tablePath << '\n';
                return false;
            }

            if (!appendWorldTableRows(assetFileSystem, pContributionName, contributionIdColumn, rows)
                || !applyContentModTables(tablePath, rows))
            {
                return false;
            }

            if (!table.loadFromRows(rows))
            {
                std::cerr << "Failed to parse merged base table: " << pDisplayName << '\n';
                return false;
            }

            return true;
        };

    // The same for a table keyed by a map file name in its first column (appendWorldMapKeyedTableRows).
    const auto loadComposedMapKeyedTable =
        [this, &assetFileSystem](
            const char *pFileName,
            const char *pContributionName,
            auto &table,
            const char *pDisplayName) -> bool
        {
            const std::string tablePath = engineDataTablePath(pFileName);
            std::vector<std::vector<std::string>> rows;

            if (!loadTextTableRows(assetFileSystem, tablePath, rows)
                || !appendWorldMapKeyedTableRows(assetFileSystem, pContributionName, 0, rows)
                || !applyContentModTables(tablePath, rows))
            {
                std::cerr << "Failed to read merged base table: " << tablePath << '\n';
                return false;
            }

            if (!table.loadFromRows(rows))
            {
                std::cerr << "Failed to parse merged base table: " << pDisplayName << '\n';
                return false;
            }

            return true;
        };

    // The new-game continents the mounted worlds add (tableContributions `new_game_continents`, mode append, ids in
    // the world's `continents` range): a world's card on the new-game screen.
    const auto appendWorldNewGameContinents = [this, &assetFileSystem]() -> bool
    {
        const std::vector<WorldManifest> *pManifests = mountedWorldManifests(assetFileSystem);

        if (pManifests == nullptr)
        {
            return false;
        }

        for (const WorldManifest &manifest : *pManifests)
        {
            for (const TableContributionDefinition &contribution : manifest.tableContributions)
            {
                if (contribution.table != "new_game_continents")
                {
                    continue;
                }

                const ContentIdRangeDefinition *pIdRange = manifest.findIdRange(contribution.idDomain);
                const std::string path = "worlds/" + manifest.id + "/" + contribution.path;
                const bool declared = contribution.mode == TableContributionMode::Append && pIdRange != nullptr;
                // A ruleset may put its own card in place of the world's (MAW's Xeen card with its new class lines).
                const std::optional<std::string> text = readRulesetDataFile(assetFileSystem, path);
                std::string error = !declared ? "must be mode append with a declared id range" : "cannot read " + path;

                if (!declared || !text
                    || !m_mergedCharacterSelectionTable.appendNewGameContinentsFromYaml(
                        *text, pIdRange->begin, pIdRange->end, error))
                {
                    std::cerr << "new_game_continents contribution of world '" << manifest.id << "': " << error
                              << '\n';
                    return false;
                }
            }
        }

        return true;
    };

    // The races and classes the layers add to character creation (LayerDefinition::races, classes), the classes by
    // their class_extra ids; a layer with exclusive_creation then offers only its own races.
    const auto addLayerClasses = [this]() -> bool
    {
        std::vector<uint32_t> exclusiveRaceIds;
        bool exclusive = false;

        for (const LayerDefinition &layer : m_layers)
        {
            for (const LayerDefinition::OfferedRace &race : layer.races)
            {
                for (const auto &[element, value] : race.resistances)
                {
                    if (!MergedCharacterSelectionTable::isResistanceElement(element))
                    {
                        std::cerr << "Layer " << layer.id << " gives race " << race.name << " a resistance to '"
                                  << element << "', which is no element\n";
                        return false;
                    }
                }

                if (!m_mergedCharacterSelectionTable.addRace(race.raceId, race.name, race.resistances))
                {
                    std::cerr << "Layer " << layer.id << " adds race " << race.raceId << ", which already exists\n";
                    return false;
                }

                if (layer.exclusiveCreation)
                {
                    exclusiveRaceIds.push_back(race.raceId);
                }
            }

            exclusive = exclusive || layer.exclusiveCreation;

            for (const LayerDefinition::OfferedClass &offered : layer.classes)
            {
                std::optional<uint32_t> classId;

                for (const MergedClassExtraEntry &entry : m_mergedClassExtraTable.entries())
                {
                    if (canonicalClassName(entry.note) == offered.className)
                    {
                        classId = entry.classId;
                    }
                }

                if (!classId)
                {
                    std::cerr << "Layer " << layer.id << " offers " << offered.className
                              << ", which its class tables do not add\n";
                    return false;
                }

                if (!offered.races.empty())
                {
                    if (!m_mergedCharacterSelectionTable.addClassForRaces(offered.className, *classId, offered.races))
                    {
                        std::cerr << "Layer " << layer.id << " offers " << offered.className << " to a race no table "
                                  << "or layer adds\n";
                        return false;
                    }

                    continue;
                }

                m_mergedCharacterSelectionTable.addClassLike(offered.className, *classId, offered.racesLike);
            }
        }

        if (exclusive)
        {
            m_mergedCharacterSelectionTable.offerOnlyRaces(exclusiveRaceIds);
        }

        return true;
    };

    // town_portal_switch.txt with the mounted worlds' own groups (tableContributions `town_portal_switch`, mode
    // append): whole groups, each from its "@" row, with a new name and a continent in the world's range of the
    // contribution's idDomain (continents).
    const auto loadTownPortalTable = [this, &assetFileSystem]() -> bool
    {
        std::vector<std::vector<std::string>> rows;
        const std::vector<WorldManifest> *pManifests = mountedWorldManifests(assetFileSystem);

        if (pManifests == nullptr
            || !loadTextTableRows(assetFileSystem, engineDataTablePath("town_portal_switch.txt"), rows))
        {
            return false;
        }

        std::unordered_set<std::string> groupNames;

        for (const std::vector<std::string> &row : rows)
        {
            if (row.size() > 1 && trimCopy(row[0]) == "@")
            {
                groupNames.insert(toLowerCopy(trimCopy(row[1])));
            }
        }

        for (const WorldManifest &manifest : *pManifests)
        {
            for (const TableContributionDefinition &contribution : manifest.tableContributions)
            {
                if (contribution.table != "town_portal_switch")
                {
                    continue;
                }

                const ContentIdRangeDefinition *pIdRange = manifest.findIdRange(contribution.idDomain);
                std::vector<std::vector<std::string>> worldRows;

                const std::string path = "worlds/" + manifest.id + "/" + contribution.path;

                if (contribution.mode != TableContributionMode::Append || pIdRange == nullptr
                    || !loadTextTableRows(assetFileSystem, path, worldRows))
                {
                    std::cerr << "town_portal_switch contribution of world '" << manifest.id
                              << "' must be mode append with a declared continent range and a readable file\n";
                    return false;
                }

                bool inGroup = false;

                for (const std::vector<std::string> &row : worldRows)
                {
                    const std::string firstCell = row.empty() ? std::string() : trimCopy(row[0]);

                    if (firstCell == "@")
                    {
                        uint32_t continentId = 0;
                        const std::string name = row.size() > 1 ? toLowerCopy(trimCopy(row[1])) : std::string();
                        const std::string continentCell = row.size() > 4 ? trimCopy(row[4]) : std::string();
                        const auto [pEnd, parseError] = std::from_chars(
                            continentCell.data(), continentCell.data() + continentCell.size(), continentId);

                        if (name.empty() || !groupNames.insert(name).second || parseError != std::errc()
                            || pEnd != continentCell.data() + continentCell.size()
                            || continentId < pIdRange->begin || continentId > pIdRange->end)
                        {
                            std::cerr << "town_portal_switch group '" << name << "' of world '" << manifest.id
                                      << "' needs a new name and a continent in the world's range\n";
                            return false;
                        }

                        inGroup = true;
                    }
                    else if (!inGroup || firstCell.empty() || !std::isdigit(static_cast<unsigned char>(firstCell[0])))
                    {
                        continue;
                    }

                    rows.push_back(row);
                }
            }
        }

        if (!m_mergedTownPortalSwitchTable.loadFromRows(rows))
        {
            std::cerr << "Failed to parse merged base table: TownPortalSwitch.txt\n";
            return false;
        }

        return true;
    };

    // dimension_doors.yml with the mounted worlds' doors and screens (tableContributions `dimension_doors`, mode
    // append): new keys, places and door counts.
    const auto loadDimensionDoorTable = [this, &assetFileSystem]() -> bool
    {
        const std::string enginePath = engineDataTablePath("dimension_doors.yml");
        const std::optional<std::string> engineText = readRulesetDataFile(assetFileSystem, enginePath);
        const std::vector<WorldManifest> *pManifests = mountedWorldManifests(assetFileSystem);
        std::string error = "cannot read " + enginePath;

        if (!engineText || pManifests == nullptr || !m_mergedDimensionDoorTable.loadFromYaml(*engineText, error))
        {
            std::cerr << "Failed to load dimension_doors.yml: " << error << '\n';
            return false;
        }

        for (const WorldManifest &manifest : *pManifests)
        {
            for (const TableContributionDefinition &contribution : manifest.tableContributions)
            {
                if (contribution.table != "dimension_doors")
                {
                    continue;
                }

                const std::string path = "worlds/" + manifest.id + "/" + contribution.path;
                const std::optional<std::string> text = assetFileSystem.readTextFile(path);
                error = contribution.mode != TableContributionMode::Append ? "must be mode append"
                                                                            : "cannot read " + path;

                if (contribution.mode != TableContributionMode::Append || !text
                    || !m_mergedDimensionDoorTable.appendFromYaml(*text, error))
                {
                    std::cerr << "dimension_doors contribution of world '" << manifest.id << "': " << error << '\n';
                    return false;
                }
            }
        }

        return true;
    };

    // The Web of Worlds: only the mounted worlds' planets (tableContributions `web_of_worlds`, mode append); no
    // contribution, no table and no Town Portal tab.
    const auto loadWebOfWorldsTable = [this, &assetFileSystem]() -> bool
    {
        m_webOfWorldsTable = {};
        const std::vector<WorldManifest> *pManifests = mountedWorldManifests(assetFileSystem);

        for (size_t index = 0; pManifests != nullptr && index < pManifests->size(); ++index)
        {
            const WorldManifest &manifest = (*pManifests)[index];

            for (const TableContributionDefinition &contribution : manifest.tableContributions)
            {
                if (contribution.table != "web_of_worlds")
                {
                    continue;
                }

                const std::string path = "worlds/" + manifest.id + "/" + contribution.path;
                const std::optional<std::string> text = assetFileSystem.readTextFile(path);
                std::string error = contribution.mode != TableContributionMode::Append ? "must be mode append"
                                                                                       : "cannot read " + path;

                if (contribution.mode != TableContributionMode::Append || !text
                    || !m_webOfWorldsTable.appendFromYaml(*text, error))
                {
                    std::cerr << "web_of_worlds contribution of world '" << manifest.id << "': " << error << '\n';
                    return false;
                }
            }
        }

        return true;
    };

    const auto loadBaseYamlTable =
        [this, &assetFileSystem](const char *pFileName, auto &table, const char *pDisplayName) -> bool
        {
            const std::string tablePath = engineDataTablePath(pFileName);
            const std::optional<std::string> fileContents = readRulesetDataFile(assetFileSystem, tablePath);

            if (!fileContents)
            {
                std::cerr << "Failed to read merged base table: " << tablePath << '\n';
                return false;
            }

            std::string errorMessage;

            if (!table.loadFromYaml(*fileContents, errorMessage))
            {
                std::cerr << "Failed to parse merged base table: " << pDisplayName << ": " << errorMessage << '\n';
                return false;
            }

            return true;
        };

    // class_extra.txt is loaded first of all, by loadClassRegistry.
    return loadBaseYamlTable(
            "character_selection.yml",
            m_mergedCharacterSelectionTable,
            "character_selection.yml")
        && appendWorldNewGameContinents()
        && addLayerClasses()
        && loadSummonerPetTable(assetFileSystem)
        && loadHiveMindTable(assetFileSystem)
        && loadClassResourceTable(assetFileSystem)
        && loadBaseYamlTable(
            "race_skills.yml",
            m_mergedRaceSkillTable,
            "race_skills.yml")
        && loadComposedKeyedTable(
            "teacher_topics.txt",
            "teacher_topics",
            0,
            m_mergedTeacherTopicTable,
            "Teacher topics.txt")
        && loadBaseTable(
            "teacher_autonotes.txt",
            m_mergedTeacherAutonoteTable,
            "Teacher autonotes.txt")
        && loadBaseTable(
            "npc_professions.txt",
            m_mergedNpcProfessionTable,
            "NPC professions.txt")
        && loadBaseTable(
            "npc_names.txt",
            m_mergedNpcNameTable,
            "NPC names.txt")
        && loadBaseTable(
            "npc_btb.txt",
            m_mergedNpcBtbTable,
            "NPC BTB.txt")
        && loadBaseTable(
            "news_topics_area.txt",
            m_mergedNewsAreaTopicTable,
            "News topics - area.txt")
        && loadBaseTable(
            "news_topics_continent.txt",
            m_mergedNewsContinentTopicTable,
            "News topics - continent.txt")
        && loadBaseTable(
            "news_topics_profession.txt",
            m_mergedNewsProfessionTopicTable,
            "News topics - profession.txt")
        && loadBaseTable(
            "monster_portraits.txt",
            m_mergedMonsterPortraitTable,
            "MonPortraits.txt")
        && loadBaseTable(
            "potion_settings.txt",
            m_mergedPotionSettingTable,
            "Potion settings.txt")
        // A world adds its own reagents (Kore S-8): rows keyed by the reagent's item id, in the world's item range.
        && loadComposedKeyedTable(
            "reagent_settings.txt",
            "reagent_settings",
            1,
            m_mergedReagentSettingTable,
            "Reagent settings.txt")
        && loadBaseTable(
            "additional_ui.txt",
            m_mergedAdditionalUiTable,
            "Additional UI.txt")
        && loadBaseTable(
            "bolster_formulas.txt",
            m_mergedBolsterFormulaTable,
            "Bolster - formulas.txt")
        && loadComposedKeyedTable(
            "bolster_maps.txt",
            "bolster_maps",
            0,
            m_mergedBolsterMapTable,
            "Bolster - maps.txt")
        && loadComposedKeyedTable(
            "bolster_monsters.txt",
            "bolster_monsters",
            0,
            m_mergedBolsterMonsterTable,
            "Bolster - monsters.txt")
        && loadBaseTable(
            "character_voices.txt",
            m_mergedCharacterVoiceTable,
            "Character voices.txt")
        && loadBaseTable(
            "class_starting_stats.txt",
            m_mergedClassStartingStatsSourceTable,
            "Class Starting Stats.txt")
        && loadBaseTable(
            "complex_item_picture_offsets.txt",
            m_mergedComplexItemPictureOffsetTable,
            "Complex item pictures offsets.txt")
        && loadComposedKeyedTable(
            "complex_item_pictures.txt",
            "complex_item_pictures",
            1,
            m_mergedComplexItemPictureTable,
            "Complex item pictures.txt")
        && loadComposedKeyedTable(
            "continent_settings.txt",
            "continent_settings",
            0,
            m_mergedContinentSettingTable,
            "Continent settings.txt")
        && loadBaseTable(
            "hw_water_textures.txt",
            m_mergedHardwareWaterTextureTable,
            "HW water textures.txt")
        && loadComposedMapKeyedTable(
            "house_exits.txt",
            "house_exits",
            m_mergedHouseExitTable,
            "House exits.txt")
        && [&]() -> bool
            {
                // The routes content mods attach to boats and stables go into their sections first.
                const std::string tablePath = engineDataTablePath("house_rules.txt");
                std::vector<std::vector<std::string>> rows;

                if (!loadTextTableRows(assetFileSystem, tablePath, rows))
                {
                    std::cerr << "Failed to read merged base table: " << tablePath << '\n';
                    return false;
                }

                // A refused attachment has logged its own reason.
                if (!applyContentModRouteSections(rows))
                {
                    return false;
                }

                if (!m_mergedHouseRuleTable.loadFromRows(rows))
                {
                    std::cerr << "Failed to parse merged base table: House rules.txt\n";
                    return false;
                }

                return true;
            }()
        && appendWorldHouseRuleRows(assetFileSystem)
        && loadBaseTable(
            "english/mm7_history.txt",
            m_mergedMm7HistoryTable,
            "MM7history.txt")
        && loadComposedMapKeyedTable(
            "outdoor_travels.txt",
            "outdoor_travels",
            m_mergedOutdoorTravelTable,
            "Outdoor travels.txt")
        && loadBaseTable(
            "overlay.txt",
            m_mergedOverlayTable,
            "Overlay.txt")
        && loadTownPortalTable()
        && loadDimensionDoorTable()
        && loadWebOfWorldsTable()
        && loadComposedKeyedTable(
            "transport_index.txt",
            "transport_index",
            0,
            m_mergedTransportIndexTable,
            "Transport Index.txt")
        && loadComposedKeyedTable(
            "transport_locations.txt",
            "transport_locations",
            0,
            m_mergedTransportLocationTable,
            "Transport Locations.txt")
        && loadPotionEffects(assetFileSystem)
        && loadSoloTalents(assetFileSystem)
        && loadRulesetData(assetFileSystem);
}

bool GameDataLoader::loadMawMapAndItemData(const Engine::AssetFileSystem &assetFileSystem, MawMapLevels &mapLevels,
    MawItemData &itemData)
{
    const std::string path = rulesetPackageRoot(MawRulesetId) + "data/map_levels.yml";
    const std::optional<std::string> text = assetFileSystem.readTextFile(path);
    std::string error;

    if (!text || !mapLevels.loadFromYaml(*text, error))
    {
        std::cerr << "Failed to load " << path << (error.empty() ? "" : ": " + error) << '\n';
        return false;
    }

    const std::string itemPath = rulesetPackageRoot(MawRulesetId) + "data/items.yml";
    const std::optional<std::string> itemText = assetFileSystem.readTextFile(itemPath);

    if (!itemText || !itemData.loadFromYaml(*itemText, error))
    {
        std::cerr << "Failed to load " << itemPath << (error.empty() ? "" : ": " + error) << '\n';
        return false;
    }

    // A mounted world's MAW balance (rulesets/maw/worlds/<world>/: balance.yml, the single source of its numbers,
    // and item_bases.yml, which tools/maw/mm9_balance.py writes from it); a world without them plays MAW's defaults.
    std::vector<WorldManifest> mountedWorlds;

    if (!loadMountedWorldManifests(assetFileSystem, mountedWorlds, error))
    {
        std::cerr << "Failed to resolve the worlds' MAW balance: " << error << '\n';
        return false;
    }

    for (const WorldManifest &manifest : mountedWorlds)
    {
        const std::string worldRoot = rulesetPackageRoot(MawRulesetId) + "worlds/" + manifest.id + "/";

        if (const std::optional<std::string> balanceText = assetFileSystem.readTextFile(worldRoot + "balance.yml");
            balanceText && !mapLevels.loadWorldBalance(*balanceText, error))
        {
            std::cerr << "Failed to load " << worldRoot << "balance.yml: " << error << '\n';
            return false;
        }

        if (const std::optional<std::string> basesText = assetFileSystem.readTextFile(worldRoot + "item_bases.yml");
            basesText && !itemData.loadWorldBases(*basesText, error))
        {
            std::cerr << "Failed to load " << worldRoot << "item_bases.yml: " << error << '\n';
            return false;
        }

    }

    // Scenario balance follows the world's, in the same order as the scenario's table contributions.
    if (m_activeScenario != AdventureScenario::Original)
    {
        const std::string balancePath = activeScenarioRoot() + "rulesets/maw/balance.yml";
        if (const std::optional<std::string> balance = assetFileSystem.readTextFile(balancePath);
            balance && !mapLevels.loadWorldBalance(*balance, error))
        {
            std::cerr << "Failed to load " << balancePath << ": " << error << '\n';
            return false;
        }

        // The scenario's own MAW base items (its blaster ladder's rungs), as a world's item_bases.yml.
        const std::string basesPath = activeScenarioRoot() + "rulesets/maw/item_bases.yml";
        if (const std::optional<std::string> bases = assetFileSystem.readTextFile(basesPath);
            bases && !itemData.loadWorldBases(*bases, error))
        {
            std::cerr << "Failed to load " << basesPath << ": " << error << '\n';
            return false;
        }
    }

    return true;
}

namespace
{
ContentModMawItem contentModMawItemOf(const ItemDefinition &definition)
{
    ContentModMawItem item;
    item.itemId = definition.itemId;
    item.name = definition.name;
    item.equipStat = definition.equipStat;
    item.skillGroup = definition.skillGroup;
    item.mod1 = definition.mod1;
    item.mod2 = definition.mod2;
    item.value = definition.value;
    item.artifact = definition.rarity == ItemRarity::Artifact;
    item.relic = definition.rarity == ItemRarity::Relic;
    return item;
}

// An item's item_effects bonuses that make an artifact's budget (as contentModMawBonusesFromEffectRow reads them).
std::vector<ContentModMawBonus> contentModMawBonusesOf(const ItemContentEffect &effect)
{
    std::vector<ContentModMawBonus> bonuses;
    const auto add = [&bonuses](const char *pName, int amount)
    {
        if (amount != 0)
        {
            bonuses.push_back({pName, amount, false});
        }
    };
    add("Might", effect.might);
    add("Intellect", effect.intellect);
    add("Personality", effect.personality);
    add("Endurance", effect.endurance);
    add("Speed", effect.speed);
    add("Accuracy", effect.accuracy);
    add("Luck", effect.luck);
    add("HP", effect.maxHealth);
    add("SP", effect.maxSpellPoints);
    add("ArmorClass", effect.armorClass);
    add("FireResistance", effect.fireResistance + effect.allResistances);
    add("AirResistance", effect.airResistance + effect.allResistances);
    add("WaterResistance", effect.waterResistance + effect.allResistances);
    add("EarthResistance", effect.earthResistance + effect.allResistances);
    add("MindResistance", effect.mindResistance + effect.allResistances);
    add("BodyResistance", effect.bodyResistance + effect.allResistances);
    add("SpiritResistance", effect.spiritResistance);
    std::vector<std::pair<std::string, int>> skills(effect.skillBonuses.begin(), effect.skillBonuses.end());
    std::sort(skills.begin(), skills.end());

    for (const auto &[skill, amount] : skills)
    {
        if (amount != 0)
        {
            bonuses.push_back({skill, amount, true});
        }
    }

    return bonuses;
}
}

bool GameDataLoader::applyContentModMaw(const Engine::AssetFileSystem &assetFileSystem, MawMapLevels &mapLevels,
    MawItemData &itemData, std::vector<std::string> &problems)
{
    m_contentModMawReport.clear();
    const size_t problemsBefore = problems.size();
    std::set<std::string> modIds;

    if (m_contentMods.empty())
    {
        return true;
    }

    for (const ContentModManifest &mod : m_contentMods)
    {
        if (mod.isTranslationAddOn())
        {
            continue;
        }

        modIds.insert(mod.id);
        std::set<uint32_t> ownItems;

        for (const ItemDefinition &definition : m_itemTable.entries())
        {
            if (definition.itemId != 0 && definition.packageId == mod.id)
            {
                ownItems.insert(definition.itemId);
            }
        }

        // The monsters the mod adds: a number of its range that holds no monster of its own is no one's to level.
        std::set<uint32_t> ownMonsters;

        if (const ContentModTableProvenance *pStats = contentModProvenance("monster_stats"))
        {
            for (const ContentModRecordOrigin &record : pStats->records)
            {
                const std::optional<uint32_t> number = contentModMonsterNumber(record.key);

                if (number && record.source.mod == mod.id)
                {
                    ownMonsters.insert(*number);
                }
            }
        }

        // The mod's own MAW files, read as a world's (MawItemData::loadWorldBases, MawMapLevels::loadWorldBalance).
        for (const char *pKind : {"maw_items", "maw_balance"})
        {
            const ContentModBinding *pBinding = mod.findBinding(pKind);

            if (pBinding == nullptr)
            {
                continue;
            }

            const std::string where = mod.id + " " + pBinding->path;
            const std::optional<std::string> text =
                assetFileSystem.readTextFile(Engine::AssetFileSystem::privateModPath(mod.id, pBinding->path));

            if (!text)
            {
                problems.push_back(where + ": the " + std::string(pKind) + " file could not be read");
                continue;
            }

            std::vector<uint32_t> ids;
            std::vector<std::string> maps;
            const std::vector<std::string> ownership = std::string(pKind) == "maw_items"
                ? contentModMawItemProblems(where, *text, ownItems, ids)
                : contentModMawBalanceProblems(mod, where, *text, ownMonsters, maps);
            std::string error;

            if (!ownership.empty())
            {
                problems.insert(problems.end(), ownership.begin(), ownership.end());
            }
            else if (std::string(pKind) == "maw_items" ? !itemData.loadWorldBases(*text, error)
                                                       : !mapLevels.loadWorldBalance(*text, error))
            {
                problems.push_back(where + ": " + error);
            }

            for (const uint32_t id : ids)
            {
                m_contentModMawReport["item:" + std::to_string(id)] = "MAW: explicit";
            }

            for (const std::string &map : maps)
            {
                m_contentModMawReport["map:" + map] = "MAW: explicit";
            }
        }
    }

    if (problems.size() != problemsBefore)
    {
        return false;
    }

    // The mods' items no file gives: a base borrowed from the nearest shipped peer, or an artifact's budget.
    std::vector<ContentModMawItem> bases;

    for (const ItemDefinition &definition : m_itemTable.entries())
    {
        if (definition.itemId != 0 && definition.packageId == "engine"
            && itemData.baseItem(definition.itemId) != nullptr)
        {
            bases.push_back(contentModMawItemOf(definition));
        }
    }

    std::sort(bases.begin(), bases.end(),
        [](const ContentModMawItem &left, const ContentModMawItem &right) { return left.itemId < right.itemId; });

    for (const ItemDefinition &definition : m_itemTable.entries())
    {
        const uint32_t itemId = definition.itemId;

        if (itemId == 0 || !modIds.contains(definition.packageId) || itemData.baseItem(itemId) != nullptr
            || itemData.artifact(itemId) != nullptr)
        {
            continue;
        }

        const ContentModMawItemDerivation derivation = deriveContentModMawItem(
            contentModMawItemOf(definition), contentModMawBonusesOf(definition.contentEffect), bases);
        const ItemDefinition *pBorrowed = derivation.borrowedItemId != 0 ? m_itemTable.get(derivation.borrowedItemId)
                                                                         : nullptr;
        m_contentModMawReport["item:" + std::to_string(itemId)] =
            contentModMawItemText(derivation, pBorrowed != nullptr ? pBorrowed->name : std::string());

        if (!derivation.problem.empty())
        {
            problems.push_back(definition.packageId + ": " + derivation.problem);
        }
        else if (derivation.origin == ContentModMawItemOrigin::Borrowed)
        {
            itemData.addDerivedBase(itemId, *itemData.baseItem(derivation.borrowedItemId));
        }
        else if (derivation.origin == ContentModMawItemOrigin::DerivedArtifact)
        {
            itemData.addDerivedArtifact(derivation.artifact);
        }
    }

    // The mods' new maps no file levels: the band of the map they are reached from.
    std::vector<ContentModMawArrival> arrivals;
    std::map<std::string, std::vector<std::string>> mapsByWorld;

    for (const auto &[map, sets] : m_contentMapAdditions)
    {
        for (const ContentModMapAdditionSet &set : sets)
        {
            for (const ContentModMapAddition &addition : set.additions)
            {
                if (addition.travel)
                {
                    arrivals.push_back({map, addition.travel->map});
                }
            }
        }
    }

    for (const auto &[houseId, house] : m_houseTable.entries())
    {
        const MapStatsEntry *pHouseMap = m_mapStats.findById(house.mapId);

        if (pHouseMap == nullptr)
        {
            continue;
        }

        for (const HouseEntry::TransportRoute &route : house.transportRoutes)
        {
            arrivals.push_back({pHouseMap->fileName, route.mapFileName});
        }

        if (house.extraExit)
        {
            arrivals.push_back({pHouseMap->fileName, house.extraExit->destinationMapFileName});
        }
    }

    for (const ContentModManifest &mod : m_contentMods)
    {
        for (const ContentModMapEntry &map : mod.maps)
        {
            if (map.kind != ContentModMapKindNew)
            {
                continue;
            }

            const std::string stem = map.file.substr(0, map.file.rfind('.'));
            const std::optional<std::string> script = assetFileSystem.readTextFile(
                Engine::AssetFileSystem::privateModPath(mod.id, contentModMapFilePath(stem + ".lua")));

            for (const std::string &to : contentModScriptMapMoves(script.value_or(std::string())))
            {
                arrivals.push_back({map.file, to});
            }

            if (!mapLevels.lists(map.file))
            {
                mapsByWorld[map.world].push_back(map.file);
            }
        }

        // Its `scripts:` move the party too (an NPC's topic that sends it to a new map): a script bound to a map
        // leads from that map, a global one from the map of each house where an NPC that offers one of the mod's
        // own topics (its idRanges npc_topics) stands. `oymap mod check` reads the same ways in.
        std::optional<std::set<std::string>> topicMaps;
        const auto mapsOfTopics = [&]() -> const std::set<std::string> &
        {
            if (topicMaps)
            {
                return *topicMaps;
            }

            topicMaps.emplace();
            const ContentModIdRange *pTopics = mod.findIdRange("npc_topics");

            for (const NpcEntry &npc : m_npcDialogTable.entries())
            {
                const HouseEntry *pHouse = npc.houseId != 0 ? m_houseTable.get(npc.houseId) : nullptr;
                const MapStatsEntry *pMap = pHouse != nullptr ? m_mapStats.findById(pHouse->mapId) : nullptr;
                const bool offers = pTopics != nullptr && std::any_of(npc.topicIds.begin(), npc.topicIds.end(),
                    [pTopics](uint32_t topic) { return topic >= pTopics->begin && topic <= pTopics->end; });

                if (offers && pMap != nullptr)
                {
                    topicMaps->insert(toLowerCopy(pMap->fileName));
                }
            }

            return *topicMaps;
        };

        for (size_t index = 0; index < mod.scripts.size(); ++index)
        {
            const std::optional<std::string> script =
                assetFileSystem.readTextFile(Engine::AssetFileSystem::privateModPath(mod.id, mod.scripts[index]));
            const std::vector<std::string> moves = contentModScriptMapMoves(script.value_or(std::string()));
            const std::string boundMap = index < mod.scriptMaps.size() ? mod.scriptMaps[index] : std::string();

            if (moves.empty())
            {
                continue;
            }

            for (const std::string &from : boundMap.empty() ? mapsOfTopics() : std::set<std::string>{boundMap})
            {
                for (const std::string &to : moves)
                {
                    arrivals.push_back({from, to});
                }
            }
        }
    }

    const std::vector<WorldManifest> *pWorlds = mountedWorldManifests(assetFileSystem);
    const auto listed = [&mapLevels](const std::string &map) -> std::optional<ContentModMawMapLevel>
    {
        if (!mapLevels.lists(map))
        {
            return std::nullopt;
        }

        return ContentModMawMapLevel{mapLevels.band(map), mapLevels.madnessLevel(map)};
    };

    std::vector<ContentModMawMapDerivation> derivedMaps;

    for (const auto &[world, maps] : mapsByWorld)
    {
        std::string starterMap;

        for (size_t index = 0; pWorlds != nullptr && index < pWorlds->size(); ++index)
        {
            starterMap = (*pWorlds)[index].id == world ? (*pWorlds)[index].start.mapFileName : starterMap;
        }

        // All derived before any is added, so that each map's band comes from the maps leading to it, not the order.
        for (const ContentModMawMapDerivation &derived : deriveContentModMawMaps(maps, listed, arrivals, starterMap))
        {
            m_contentModMawReport["map:" + derived.map] = contentModMawMapText(derived);
            derivedMaps.push_back(derived);

            if (derived.from.empty())
            {
                std::cerr << "Mods: under MAW, " << derived.map << " has no way in from a map MAW levels: it takes "
                          << "the band of " << world << "'s start map, " << starterMap << '\n';
            }
        }
    }

    for (const ContentModMawMapDerivation &derived : derivedMaps)
    {
        mapLevels.addDerivedMap(derived.map, derived.level.band, derived.level.madnessLevel);
    }

    return problems.size() == problemsBefore;
}

bool GameDataLoader::checkContentModMaw(const Engine::AssetFileSystem &assetFileSystem)
{
    const bool needed = std::any_of(m_contentMods.begin(), m_contentMods.end(), [](const ContentModManifest &mod)
        {
            return mod.findBinding("maw_items") != nullptr || mod.findBinding("maw_balance") != nullptr;
        }) || contentModsTouch("items");

    if (!needed || m_mawItemData)
    {
        return true;
    }

    MawMapLevels mapLevels;
    MawItemData itemData;
    std::vector<std::string> problems;

    if (!loadMawMapAndItemData(assetFileSystem, mapLevels, itemData))
    {
        problems.push_back("MAW's own data could not be read to check the mods under MAW");
    }
    else
    {
        applyContentModMaw(assetFileSystem, mapLevels, itemData, problems);
    }

    for (const std::string &problem : problems)
    {
        m_contentModProblems.push_back(problem + " (under MAW)");
        std::cerr << "Mods: " << problem << " (under MAW)\n";
    }

    return problems.empty();
}

const std::map<std::string, std::string> &GameDataLoader::contentModMawReport() const
{
    return m_contentModMawReport;
}

bool GameDataLoader::loadRulesetData(const Engine::AssetFileSystem &assetFileSystem)
{
    m_mawMapLevels.reset();
    m_mawItemData.reset();
    m_contentModMawReport.clear();
    m_mawPromotionData.reset();
    m_mawCraftingData.reset();
    m_mawDimensionData.reset();
    m_mawTextData.reset();
    m_npcDialogTable.setExtraHouses({});

    if (m_pMm9RudeDialogueTable)
    {
        m_pMm9RudeDialogueTable->clearRulesetRows();
    }

    if (m_activeRuleset.id != MawRulesetId)
    {
        return true;
    }

    MawMapLevels mapLevels;
    MawItemData itemData;
    std::string error;

    // The content mods' MAW data follows once the runtime tables are applied (applyContentModMaw).
    if (!loadMawMapAndItemData(assetFileSystem, mapLevels, itemData) || !loadRulesetMm9DialogueRows(assetFileSystem))
    {
        return false;
    }

    m_mawMapLevels = std::move(mapLevels);

    m_mawItemData = std::move(itemData);

    const std::string npcPath = rulesetPackageRoot(m_activeRuleset.id) + "data/npc_extra_houses.yml";
    const std::optional<std::string> npcText = assetFileSystem.readTextFile(npcPath);
    std::unordered_map<uint32_t, std::vector<uint32_t>> extraHouses;

    if (!npcText || !loadMawNpcExtraHouses(*npcText, extraHouses, error))
    {
        std::cerr << "Failed to load " << npcPath << (error.empty() ? "" : ": " + error) << '\n';
        return false;
    }

    m_npcDialogTable.setExtraHouses(std::move(extraHouses));

    const std::string promotionPath = rulesetPackageRoot(m_activeRuleset.id) + "data/promotions.yml";
    const std::optional<std::string> promotionText = assetFileSystem.readTextFile(promotionPath);
    MawPromotionData promotionData;

    if (!promotionText || !promotionData.loadFromYaml(*promotionText, error))
    {
        std::cerr << "Failed to load " << promotionPath << (error.empty() ? "" : ": " + error) << '\n';
        return false;
    }

    m_mawPromotionData = std::move(promotionData);

    const std::string craftingPath = rulesetPackageRoot(m_activeRuleset.id) + "data/crafting.yml";
    const std::optional<std::string> craftingText = assetFileSystem.readTextFile(craftingPath);
    MawCraftingData craftingData;

    if (!craftingText || !craftingData.loadFromYaml(*craftingText, error))
    {
        std::cerr << "Failed to load " << craftingPath << (error.empty() ? "" : ": " + error) << '\n';
        return false;
    }

    m_mawCraftingData = std::move(craftingData);

    const std::string dimensionPath = rulesetPackageRoot(m_activeRuleset.id) + "data/dimension_maps.yml";
    const std::optional<std::string> dimensionText = assetFileSystem.readTextFile(dimensionPath);
    MawDimensionData dimensionData;

    if (!dimensionText || !dimensionData.loadFromYaml(*dimensionText, error))
    {
        std::cerr << "Failed to load " << dimensionPath << (error.empty() ? "" : ": " + error) << '\n';
        return false;
    }

    m_mawDimensionData = std::move(dimensionData);

    const std::string textsPath = rulesetPackageRoot(m_activeRuleset.id) + "data/texts.yml";
    const std::optional<std::string> textsText = assetFileSystem.readTextFile(textsPath);
    MawTextData textData;

    if (!textsText || !textData.loadFromYaml(*textsText, error))
    {
        std::cerr << "Failed to load " << textsPath << (error.empty() ? "" : ": " + error) << '\n';
        return false;
    }

    m_mawTextData = std::move(textData);
    return true;
}

const MawMapLevels *GameDataLoader::mawMapLevels() const
{
    return m_mawMapLevels ? &*m_mawMapLevels : nullptr;
}

const MawPromotionData *GameDataLoader::mawPromotionData() const
{
    return m_mawPromotionData ? &*m_mawPromotionData : nullptr;
}

const MawCraftingData *GameDataLoader::mawCraftingData() const
{
    return m_mawCraftingData ? &*m_mawCraftingData : nullptr;
}

const MawDimensionData *GameDataLoader::mawDimensionData() const
{
    return m_mawDimensionData ? &*m_mawDimensionData : nullptr;
}

const MawTextData *GameDataLoader::mawTextData() const
{
    return m_mawTextData ? &*m_mawTextData : nullptr;
}

const MawItemData *GameDataLoader::mawItemData() const
{
    return m_mawItemData ? &*m_mawItemData : nullptr;
}

bool GameDataLoader::loadSoloTalents(const Engine::AssetFileSystem &assetFileSystem)
{
    const std::string path = engineDataTablePath("talents.yml");
    const std::optional<std::string> text = readRulesetDataFile(assetFileSystem, path);
    SoloTalentTable table;
    std::string error;

    // The table is optional content: without it (an older engine package) solo runs simply have no talents.
    if (text && !table.loadFromYaml(*text, error))
    {
        std::cerr << "Failed to load talents " << path << ": " << error << '\n';
        return false;
    }

    m_soloTalentTable = std::move(table);
    bindSoloTalentTable(&m_soloTalentTable);
    return true;
}

GameDataLoader::~GameDataLoader()
{
    if (&soloTalentTable() == &m_soloTalentTable)
    {
        bindSoloTalentTable(nullptr);
    }

    if (&classResourceTable() == &m_classResourceTable)
    {
        bindClassResourceTable(nullptr);
    }

    if (&classAbilityTable() == &m_classAbilityTable)
    {
        bindClassAbilityTable(nullptr);
    }

    if (&classWeaponTable() == &m_classWeaponTable)
    {
        bindClassWeaponTable(nullptr);
    }

    if (&classTraitTable() == &m_classTraitTable)
    {
        bindClassTraitTable(nullptr);
    }
}

bool GameDataLoader::loadPotionEffects(const Engine::AssetFileSystem &assetFileSystem)
{
    const std::string path = engineDataTablePath("potion_effects.yml");
    const std::optional<std::string> text = readRulesetDataFile(assetFileSystem, path);
    PotionEffectTable effects;
    std::string error;

    if (!text || !effects.loadFromYaml(*text, error))
    {
        std::cerr << "Failed to load potion effects " << path << (error.empty() ? "" : ": " + error) << '\n';
        return false;
    }

    const std::vector<WorldManifest> *pManifests = mountedWorldManifests(assetFileSystem);
    if (pManifests == nullptr)
    {
        return false;
    }

    for (const WorldManifest &world : *pManifests)
    {
        for (const TableContributionDefinition &contribution : world.tableContributions)
        {
            if (contribution.table != "potion_effects")
            {
                continue;
            }

            const ContentIdRangeDefinition *pItems = world.findIdRange("items");
            if (contribution.mode != TableContributionMode::Append || contribution.idDomain != "items" || !pItems)
            {
                std::cerr << "potion_effects in " << world.id << " must append in its items range\n";
                return false;
            }
            const std::string worldPath = "worlds/" + world.id + "/" + contribution.path;
            const std::optional<std::string> worldText = assetFileSystem.readTextFile(worldPath);
            if (!worldText || !effects.appendWorldYaml(*worldText, pItems->begin, pItems->end, error))
            {
                std::cerr << "Failed to load potion effects " << worldPath << ": " << error << '\n';
                return false;
            }
        }
    }

    m_mergedPotionSettingTable.setEffects(std::move(effects));
    return true;
}

bool GameDataLoader::applyMergedRuntimeTables()
{
    if (!m_classSkillTable.applyRaceSkillOverrides(m_mergedRaceSkillTable))
    {
        std::cerr << "Failed to apply merged race skill rules.\n";
        return false;
    }

    if (!m_mapStats.applyMergedBolsterMaps(m_mergedBolsterMapTable, m_contentMapWorldContinents))
    {
        std::cerr << "Failed to apply merged bolster maps.\n";
        return false;
    }

    m_mapStats.applyMergedContinentSettings(m_mergedContinentSettingTable);

    if (!m_monsterTable.applyKindFlagsFromBolsterMonsterTable(m_mergedBolsterMonsterTable))
    {
        std::cerr << "Failed to apply merged bolster monster kind flags.\n";
        return false;
    }

    if (!m_houseTable.applyHouseRules(
            m_mergedHouseRuleTable,
            m_mergedTransportIndexTable,
            m_mergedTransportLocationTable,
            m_mapStats))
    {
        std::cerr << "Failed to apply merged house rules.\n";
        return false;
    }

    if (!m_houseTable.applyHouseExits(m_mergedHouseExitTable, m_mapStats))
    {
        std::cerr << "Failed to apply merged house exits.\n";
        return false;
    }

    m_houseTable.applyMapWorlds(m_mapStats);
    m_itemTable.applyPotionSettings(m_mergedPotionSettingTable);

    if (!m_mapStats.applyMergedOutdoorTravels(m_mergedOutdoorTravelTable))
    {
        std::cerr << "Failed to apply merged outdoor travels.\n";
        return false;
    }

    m_mapRegistry.initialize(m_mapStats.getEntries());
    return true;
}

bool GameDataLoader::loadArcomageLibrary(const Engine::AssetFileSystem &assetFileSystem)
{
    std::vector<std::vector<std::string>> cardRows;

    if (!loadTextTableRows(assetFileSystem, engineDataTablePath("arcomage_cards.txt"), cardRows))
    {
        std::cerr << "Failed to read Arcomage card table\n";
        return false;
    }

    ArcomageLoader loader;

    if (!loader.loadFromHouseRules(m_mergedHouseRuleTable, m_houseTable, cardRows))
    {
        std::cerr << "Failed to parse Arcomage tables\n";
        return false;
    }

    m_arcomageLibrary = loader.library();
    return true;
}

bool GameDataLoader::loadPortraitFrameTable(const Engine::AssetFileSystem &assetFileSystem)
{
    std::vector<std::vector<std::string>> rows;
    const std::string tablePath = engineDataTablePath("portrait_frame_data.txt");

    if (!loadTextTableRows(assetFileSystem, tablePath, rows))
    {
        std::cerr << "Failed to read portrait frame table: " << tablePath << '\n';
        return false;
    }

    if (!m_portraitFrameTable.loadRows(rows))
    {
        std::cerr << "Failed to parse portrait frame table: " << tablePath << '\n';
        return false;
    }

    return true;
}

bool GameDataLoader::loadIconFrameTable(const Engine::AssetFileSystem &assetFileSystem)
{
    std::vector<std::vector<std::string>> rows;
    const std::string tablePath = engineDataTablePath("icon_frame_data.txt");

    if (!loadTextTableRows(assetFileSystem, tablePath, rows))
    {
        std::cerr << "Failed to read icon frame table: " << tablePath << '\n';
        return false;
    }

    if (!m_iconFrameTable.loadRows(rows))
    {
        std::cerr << "Failed to parse icon frame table: " << tablePath << '\n';
        return false;
    }

    return true;
}

bool GameDataLoader::loadSpellFxTable(const Engine::AssetFileSystem &assetFileSystem)
{
    std::vector<std::vector<std::string>> rows;
    const std::string tablePath = engineDataTablePath("spell_fx.txt");

    if (!loadTextTableRows(assetFileSystem, tablePath, rows))
    {
        std::cerr << "Failed to read spell FX table: " << tablePath << '\n';
        return false;
    }

    if (!m_spellFxTable.loadFromRows(rows))
    {
        std::cerr << "Failed to parse spell FX table: " << tablePath << '\n';
        return false;
    }

    return true;
}

bool GameDataLoader::loadPortraitFxEventTable(const Engine::AssetFileSystem &assetFileSystem)
{
    std::vector<std::vector<std::string>> rows;
    const std::string tablePath = engineDataTablePath("portrait_fx_events.txt");

    if (!loadTextTableRows(assetFileSystem, tablePath, rows))
    {
        std::cerr << "Failed to read portrait FX event table: " << tablePath << '\n';
        return false;
    }

    if (!m_portraitFxEventTable.loadFromRows(rows))
    {
        std::cerr << "Failed to parse portrait FX event table: " << tablePath << '\n';
        return false;
    }

    return true;
}

bool GameDataLoader::loadFaceAnimationTable(const Engine::AssetFileSystem &assetFileSystem)
{
    std::vector<std::vector<std::string>> rows;
    const std::string tablePath = engineDataTablePath("face_animations.txt");

    if (!loadTextTableRows(assetFileSystem, tablePath, rows))
    {
        std::cerr << "Failed to read face animation table: " << tablePath << '\n';
        return false;
    }

    if (!m_faceAnimationTable.loadFromRows(rows))
    {
        std::cerr << "Failed to parse face animation table: " << tablePath << '\n';
        return false;
    }

    return true;
}

bool GameDataLoader::loadFirstTextTableRows(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::vector<std::string> &virtualPaths,
    std::vector<std::vector<std::string>> &rows
)
{
    for (const std::string &virtualPath : virtualPaths)
    {
        const std::optional<std::string> fileContents = assetFileSystem.readTextFile(virtualPath);

        if (!fileContents)
        {
            continue;
        }

        const std::optional<Engine::TextTable> parsedTable = Engine::TextTable::parseTabSeparated(*fileContents);

        if (!parsedTable)
        {
            std::cerr << "Failed to parse gameplay table: " << virtualPath << '\n';
            return false;
        }

        rows.clear();

        for (size_t rowIndex = 0; rowIndex < parsedTable->getRowCount(); ++rowIndex)
        {
            rows.push_back(parsedTable->getRow(rowIndex));
        }

        if (!rows.empty())
        {
            return applyActiveRulesetTable(assetFileSystem, virtualPath, rows);
        }
    }

    if (!virtualPaths.empty())
    {
        std::cerr << "Failed to read gameplay table: " << virtualPaths.front() << '\n';
    }

    return false;
}

bool GameDataLoader::loadObjectTable(const Engine::AssetFileSystem &assetFileSystem)
{
    std::vector<std::vector<std::string>> baseObjectRows;
    const std::string objectListPath = engineDataTablePath("object_list.txt");

    if (!loadTextTableRows(assetFileSystem, objectListPath, baseObjectRows))
    {
        return false;
    }

    std::vector<WorldManifest> mountedWorlds;
    std::string manifestError;

    if (!loadMountedWorldManifests(assetFileSystem, mountedWorlds, manifestError))
    {
        std::cerr << "Failed to resolve object descriptor contributions: " << manifestError << '\n';
        return false;
    }

    std::vector<KeyedTableContributionRows> contributions;

    for (const WorldManifest &manifest : mountedWorlds)
    {
        for (const TableContributionDefinition &contribution : manifest.tableContributions)
        {
            if (contribution.table != "object_descriptors")
            {
                continue;
            }

            if (contribution.mode != TableContributionMode::Append)
            {
                std::cerr << "Unsupported object descriptor contribution mode in package '"
                          << manifest.id << "'\n";
                return false;
            }

            const ContentIdRangeDefinition *pObjectRange = manifest.findIdRange(contribution.idDomain);

            if (pObjectRange == nullptr)
            {
                std::cerr << "Object descriptor contribution from package '" << manifest.id
                          << "' has no object id range\n";
                return false;
            }

            KeyedTableContributionRows contributionRows = {};
            contributionRows.packageId = manifest.id;
            contributionRows.idRange = *pObjectRange;
            contributionRows.idColumn = 2;
            const std::string contributionPath = "worlds/" + manifest.id + "/" + contribution.path;

            if (!loadTextTableRows(assetFileSystem, contributionPath, contributionRows.rows))
            {
                std::cerr << "Failed to read object descriptor contribution from package '"
                          << manifest.id << "': " << contributionPath << '\n';
                return false;
            }

            contributions.push_back(std::move(contributionRows));
        }
    }

    std::vector<std::vector<std::string>> objectRows;
    std::string compositionError;

    if (!composeKeyedAppendTableRows(baseObjectRows, contributions, objectRows, compositionError, 2))
    {
        std::cerr << "Failed to compose object descriptors: " << compositionError << '\n';
        return false;
    }

    if (!applyContentModTables(objectListPath, objectRows)
        || !m_objectTable.loadRows(objectRows))
    {
        std::cerr << "Failed to parse object table from " << objectListPath << '\n';
        return false;
    }

    return true;
}

bool GameDataLoader::loadMonsterProjectileTable(const Engine::AssetFileSystem &assetFileSystem)
{
    std::vector<std::vector<std::string>> rows;

    const std::string monsterProjectilesPath = dataTablePath("monster_projectiles.txt");

    if (!loadTextTableRows(assetFileSystem, monsterProjectilesPath, rows))
    {
        return false;
    }

    if (!applyContentModTables(monsterProjectilesPath, rows)
        || !m_monsterProjectileTable.loadFromRows(rows))
    {
        std::cerr << "Failed to parse monster projectile table: " << monsterProjectilesPath << '\n';
        return false;
    }

    // World add-ons: a world's own missile tokens and their objects (worlds/<world>/monster_projectiles.yml, objects
    // in the world's objects id range). MM's tokens stay as they are; monsters naming a world token become ranged.
    std::vector<WorldManifest> mountedWorlds;
    std::string manifestError;

    if (!loadMountedWorldManifests(assetFileSystem, mountedWorlds, manifestError))
    {
        std::cerr << "Failed to resolve monster projectile add-ons: " << manifestError << '\n';
        return false;
    }

    std::vector<std::string> worldTokens;
    // The monster reader recognises only the original missile vocabulary until this pass.
    if (const auto *pTokens = contentModProvenance("monster_projectiles"))
    {
        for (const ContentModRecordOrigin &record : pTokens->records)
        {
            worldTokens.push_back(record.key.substr(record.key.find('/') + 1));
        }
    }
    const size_t engineTokenCount = m_monsterProjectileTable.entries().size();

    for (const WorldManifest &manifest : mountedWorlds)
    {
        const std::string addOnPath = "worlds/" + manifest.id + "/monster_projectiles.yml";

        if (!assetFileSystem.exists(addOnPath))
        {
            continue;
        }

        const ContentIdRangeDefinition *pObjectRange = manifest.findIdRange("objects");
        const std::optional<std::string> text = assetFileSystem.readTextFile(addOnPath);
        std::string addOnError;

        if (pObjectRange == nullptr || !text)
        {
            std::cerr << "Failed to load " << addOnPath << ": the world needs an objects id range\n";
            return false;
        }

        if (!m_monsterProjectileTable.loadWorldYaml(
                *text, manifest.id, pObjectRange->begin, pObjectRange->end, addOnError))
        {
            std::cerr << "Failed to load " << addOnError << '\n';
            return false;
        }
    }

    // A layer's own missile tokens and party guns (layers/<id>/monster_projectiles.yml, objects in the layer's objects
    // id range), after the worlds': a scenario's blasters (the Kreegans' six tiers).
    for (const LayerDefinition &layer : m_layers)
    {
        const std::string addOnPath = layerPackageRoot(layer.id) + "monster_projectiles.yml";

        if (!assetFileSystem.exists(addOnPath))
        {
            continue;
        }

        const auto objectRange = std::find_if(layer.idRanges.begin(), layer.idRanges.end(),
            [](const ContentIdRangeDefinition &range) { return range.domain == "objects"; });
        const std::optional<std::string> text = assetFileSystem.readTextFile(addOnPath);
        std::string addOnError;

        if (objectRange == layer.idRanges.end() || !text)
        {
            std::cerr << "Failed to load " << addOnPath << ": the layer needs an objects id range\n";
            return false;
        }

        if (!m_monsterProjectileTable.loadWorldYaml(
                *text, layer.id, objectRange->begin, objectRange->end, addOnError))
        {
            std::cerr << "Failed to load " << addOnPath << ": " << addOnError << '\n';
            return false;
        }
    }

    for (size_t index = engineTokenCount; index < m_monsterProjectileTable.entries().size(); ++index)
    {
        worldTokens.push_back(m_monsterProjectileTable.entries()[index].token);
    }

    m_monsterTable.acceptWorldMissileTokens(worldTokens);
    return true;
}

bool GameDataLoader::loadSpellTable(const Engine::AssetFileSystem &assetFileSystem)
{
    std::vector<std::vector<std::string>> rows;

    const std::string spellsPath = engineDataTablePath("spells.txt");

    if (!loadTextTableRows(assetFileSystem, spellsPath, rows) || !applyContentModTables(spellsPath, rows))
    {
        return false;
    }

    if (!m_spellTable.loadFromRows(rows))
    {
        std::cerr << "Failed to parse spell table: " << spellsPath << '\n';
        return false;
    }

    std::string castsAsError;
    std::unordered_map<uint32_t, uint32_t> castsAs = m_spellTable.castsAsSpells(castsAsError);

    if (!castsAsError.empty())
    {
        std::cerr << "Invalid spell table " << spellsPath << ": " << castsAsError << '\n';
        return false;
    }

    registerCastsAsSpells(std::move(castsAs));
    return true;
}

bool GameDataLoader::loadItemTable(const Engine::AssetFileSystem &assetFileSystem)
{
    std::vector<std::vector<std::string>> baseItemRows;

    const std::string itemsPath = engineDataTablePath("items.txt");

    if (!loadTextTableRows(assetFileSystem, itemsPath, baseItemRows))
    {
        return false;
    }

    std::vector<WorldManifest> mountedWorlds;
    std::string manifestError;

    if (!loadMountedWorldManifests(assetFileSystem, mountedWorlds, manifestError))
    {
        std::cerr << "Failed to resolve item table contributions: " << manifestError << '\n';
        return false;
    }

    m_loadedContentPackageSchemas = {{"engine", 1}};

    // A content mod's items are its package's (composeContentModItems): a save that holds one needs the mod at the
    // save schema it was written with.
    for (const ContentModManifest &mod : m_contentMods)
    {
        if (!mod.isTranslationAddOn())
        {
            m_loadedContentPackageSchemas[mod.id] = mod.saveSchema;
        }
    }

    for (const WorldManifest &manifest : mountedWorlds)
    {
        m_loadedContentPackageSchemas[manifest.id] = manifest.contentSchemaVersion;

        for (const LayerDefinition &layer : m_layers)
        {
            if (const std::optional<std::string> domain = overlappingContentIdRange(layer.idRanges, manifest.idRanges))
            {
                std::cerr << "Layer " << layer.id << " overlaps world " << manifest.id << " in " << *domain << '\n';
                return false;
            }
        }

        if (const std::optional<std::string> domain =
                overlappingContentIdRange(m_activeRuleset.idRanges, manifest.idRanges))
        {
            std::cerr << "Ruleset " << m_activeRuleset.id << " and world " << manifest.id << " both claim " << *domain
                      << " ids\n";
            return false;
        }
    }

    recordActiveRulesetSchema();

    std::vector<ItemTableContributionRows> itemContributions;

    for (const WorldManifest &manifest : mountedWorlds)
    {
        for (const TableContributionDefinition &contribution : manifest.tableContributions)
        {
            if (contribution.table != "items")
            {
                continue;
            }

            if (contribution.mode != TableContributionMode::Append)
            {
                std::cerr << "Unsupported item contribution mode in package '" << manifest.id << "'\n";
                return false;
            }

            const ContentIdRangeDefinition *pItemRange = manifest.findIdRange(contribution.idDomain);

            if (pItemRange == nullptr)
            {
                std::cerr << "Item contribution from package '" << manifest.id << "' has no item id range\n";
                return false;
            }

            ItemTableContributionRows contributionRows = {};
            contributionRows.packageId = manifest.id;
            contributionRows.idRange = *pItemRange;
            contributionRows.sourceIdColumn = contribution.sourceIdColumn;
            contributionRows.canonicalIdColumn = contribution.canonicalIdColumn;
            const std::string contributionPath =
                "worlds/" + manifest.id + "/" + contribution.path;

            if (!loadTextTableRows(assetFileSystem, contributionPath, contributionRows.rows))
            {
                std::cerr << "Failed to read item contribution from package '" << manifest.id << "': "
                          << contributionPath << '\n';
                return false;
            }

            itemContributions.push_back(std::move(contributionRows));
        }
    }

    std::vector<std::vector<std::string>> itemRows;
    std::string compositionError;

    if (!composeItemTableRows(baseItemRows, itemContributions, itemRows, compositionError))
    {
        std::cerr << "Failed to compose item table: " << compositionError << '\n';
        return false;
    }

    std::vector<KeyedTableContributionRows> itemEffectContributions;

    if (!applyContentModTables(itemsPath, itemRows))
    {
        return false;
    }

    std::vector<std::vector<std::string>> baseRandomItemRows;

    const std::string randomItemsPath = engineDataTablePath("random_items.txt");

    if (!loadTextTableRows(assetFileSystem, randomItemsPath, baseRandomItemRows))
    {
        return false;
    }

    // A world weights its own items for random treasure (random_items contributions, same rows as the engine's
    // random_items.txt), inside its item id range.
    std::vector<KeyedTableContributionRows> randomItemContributions;

    for (const WorldManifest &manifest : mountedWorlds)
    {
        for (const TableContributionDefinition &contribution : manifest.tableContributions)
        {
            if (contribution.table != "random_items")
            {
                continue;
            }

            const ContentIdRangeDefinition *pItemRange = manifest.findIdRange(contribution.idDomain);

            if (contribution.mode != TableContributionMode::Append || pItemRange == nullptr)
            {
                std::cerr << "random_items contribution from package '" << manifest.id
                          << "' needs mode append and an item id range\n";
                return false;
            }

            KeyedTableContributionRows contributionRows = {};
            contributionRows.packageId = manifest.id;
            contributionRows.idRange = *pItemRange;
            const std::string contributionPath = "worlds/" + manifest.id + "/" + contribution.path;

            if (!loadTextTableRows(assetFileSystem, contributionPath, contributionRows.rows))
            {
                std::cerr << "Failed to read random_items contribution from package '" << manifest.id << "': "
                          << contributionPath << '\n';
                return false;
            }

            randomItemContributions.push_back(std::move(contributionRows));
        }
    }

    std::vector<std::vector<std::string>> randomItemRows;

    if (!composeKeyedAppendTableRows(baseRandomItemRows, randomItemContributions, randomItemRows, compositionError))
    {
        std::cerr << "Failed to compose random item table: " << compositionError << '\n';
        return false;
    }

    if (!applyContentModTables(randomItemsPath, randomItemRows)
        || !composeContentModItems(randomItemRows, itemRows, itemEffectContributions)
        || !m_itemTable.load(assetFileSystem, itemRows, randomItemRows))
    {
        std::cerr << "Failed to parse item table: " << itemsPath << " / " << randomItemsPath << '\n';
        return false;
    }

    const std::string itemVisualsPath = engineDataTablePath("item_visuals.txt");
    if (assetFileSystem.exists(itemVisualsPath))
    {
        std::vector<std::vector<std::string>> visualRows;
        std::string error;
        if (!loadTextTableRows(assetFileSystem, itemVisualsPath, visualRows)
            || !applyContentModTables(itemVisualsPath, visualRows)
            || !m_itemTable.loadVisualRows(visualRows, error))
        {
            std::cerr << "Failed to load item visuals: " << itemVisualsPath << ": " << error << '\n';
            return false;
        }
    }

    std::vector<std::vector<std::string>> itemSetRows;
    if (contentModsTouch("item_sets") && !applyContentModTable(*findContentModTable("item_sets"), itemSetRows))
    {
        return false;
    }
    std::vector<std::vector<std::string>> workshopModRows;
    std::vector<std::vector<std::string>> itemAliasRows;
    std::vector<std::vector<std::string>> implantRows;

    for (const WorldManifest &manifest : mountedWorlds)
    {
        for (const TableContributionDefinition &contribution : manifest.tableContributions)
        {
            if (contribution.table != "item_effects"
                && contribution.table != "item_sets"
                && contribution.table != "workshop_mods"
                && contribution.table != "item_aliases"
                && contribution.table != "implants")
            {
                continue;
            }

            if (contribution.mode != TableContributionMode::Append)
            {
                std::cerr << "Unsupported " << contribution.table << " contribution mode in package '"
                          << manifest.id << "'\n";
                return false;
            }

            const ContentIdRangeDefinition *pItemRange = manifest.findIdRange(contribution.idDomain);

            if (pItemRange == nullptr)
            {
                std::cerr << contribution.table << " contribution from package '" << manifest.id
                          << "' has no item id range\n";
                return false;
            }

            std::vector<std::vector<std::string>> contributionRows;
            const std::string contributionPath = "worlds/" + manifest.id + "/" + contribution.path;

            if (!loadTextTableRows(assetFileSystem, contributionPath, contributionRows))
            {
                std::cerr << "Failed to read " << contribution.table << " contribution from package '"
                          << manifest.id << "': " << contributionPath << '\n';
                return false;
            }

            if (contribution.table == "item_effects")
            {
                KeyedTableContributionRows effectRows = {};
                effectRows.packageId = manifest.id;
                effectRows.idRange = *pItemRange;
                effectRows.rows = std::move(contributionRows);
                itemEffectContributions.push_back(std::move(effectRows));
            }
            else if (contribution.table == "item_sets")
            {
                itemSetRows.insert(itemSetRows.end(), contributionRows.begin(), contributionRows.end());
            }
            else if (contribution.table == "workshop_mods")
            {
                workshopModRows.insert(workshopModRows.end(), contributionRows.begin(), contributionRows.end());
            }
            else if (contribution.table == "implants")
            {
                implantRows.insert(implantRows.end(), contributionRows.begin(), contributionRows.end());
            }
            else
            {
                itemAliasRows.insert(itemAliasRows.end(), contributionRows.begin(), contributionRows.end());
            }
        }
    }

    std::vector<std::vector<std::string>> itemEffectRows;

    // A content mod's item_effects rows are a contribution like a world's; what fails with them is the mods' problem.
    const auto refuseModEffects = [this, &compositionError]()
    {
        if (contentModsTouch("item_effects"))
        {
            m_contentModProblems.push_back("item_effects: " + compositionError);
        }
    };

    if (!composeKeyedAppendTableRows({}, itemEffectContributions, itemEffectRows, compositionError))
    {
        std::cerr << "Failed to compose item effect table: " << compositionError << '\n';
        refuseModEffects();
        return false;
    }

    if (!m_itemTable.loadContentEffectRows(itemEffectRows, compositionError))
    {
        std::cerr << "Failed to parse contributed item effects: " << compositionError << '\n';
        refuseModEffects();
        return false;
    }

    if (!m_itemTable.loadItemSetRows(itemSetRows, compositionError))
    {
        if (contentModsTouch("item_sets"))
        {
            m_contentModProblems.push_back("item_sets: " + compositionError);
        }
        std::cerr << "Failed to parse item sets: " << compositionError << '\n';
        return false;
    }

    if (!m_itemTable.loadWorkshopModRows(workshopModRows, compositionError)
        || !m_itemTable.loadImplantRows(implantRows, compositionError)
        || !m_itemTable.loadSourceAliasRows(itemAliasRows, compositionError))
    {
        std::cerr << "Failed to parse contributed item effects: " << compositionError << '\n';
        return false;
    }

    // Hesper's Implants exist only while a mounted world provides them (decided once here, never per frame).
    setImplantsAvailable(m_itemTable.implantsAvailable());

    for (const WorldManifest &manifest : mountedWorlds)
    {
        const std::string lootPath = "worlds/" + manifest.id + "/loot.yml";

        if (!assetFileSystem.exists(lootPath))
        {
            continue;
        }

        const std::optional<std::string> text = assetFileSystem.readTextFile(lootPath);
        std::string lootError = "worlds/" + manifest.id + "/loot.yml: unreadable";

        if (!text || !m_itemTable.loadWorldLootYaml(*text, manifest.id, lootError))
        {
            std::cerr << "Failed to load " << lootError << '\n';
            return false;
        }
    }

    std::unordered_set<std::string> chestArtifactsOnlyWorlds;
    std::unordered_set<std::string> groundGoldByItemTierWorlds;
    std::unordered_map<std::string, std::pair<uint32_t, uint32_t>> baseItemRanges;

    for (const WorldManifest &manifest : mountedWorlds)
    {
        if (manifest.chestArtifactsOnly)
        {
            chestArtifactsOnlyWorlds.insert(manifest.id);
        }

        if (manifest.groundGoldByItemTier)
        {
            groundGoldByItemTierWorlds.insert(manifest.id);
        }

        if (manifest.baseItemIds)
        {
            baseItemRanges[manifest.id] = *manifest.baseItemIds;
        }
    }

    m_itemTable.setChestArtifactsOnlyWorlds(std::move(chestArtifactsOnlyWorlds));
    m_itemTable.setGroundGoldByItemTierWorlds(std::move(groundGoldByItemTierWorlds));
    m_itemTable.setBaseItemRanges(std::move(baseItemRanges));

    // The worlds a world borrows from (world.yml dependencies naming mounted worlds) lend it their loot pools.
    std::unordered_map<std::string, std::vector<std::string>> worldDependencies;

    for (const WorldManifest &manifest : mountedWorlds)
    {
        for (const std::string &dependency : manifest.dependencies)
        {
            const bool mountedWorld = std::any_of(mountedWorlds.begin(), mountedWorlds.end(),
                [&dependency](const WorldManifest &other) { return other.id == dependency; });

            if (mountedWorld && dependency != manifest.id)
            {
                worldDependencies[manifest.id].push_back(dependency);
            }
        }
    }

    m_itemTable.setWorldDependencies(std::move(worldDependencies));

    ItemModelBindings groundModels;
    std::string groundModelError;

    if (!loadItemModelBindings(assetFileSystem, "engine/world_items/items.yml", groundModels, groundModelError))
    {
        std::cerr << "Failed to load ground item models: " << groundModelError << '\n';
        return false;
    }

    // A mounted world's own items (MM9) bind their models in the world package; an icon bound twice fails.
    for (const WorldManifest &manifest : mountedWorlds)
    {
        const std::string worldBindingsPath = "worlds/" + manifest.id + "/world_items/items.yml";

        if (assetFileSystem.exists(worldBindingsPath)
            && !loadItemModelBindings(assetFileSystem, worldBindingsPath, groundModels, groundModelError))
        {
            std::cerr << "Failed to load ground item models: " << groundModelError << '\n';
            return false;
        }
    }

    // The content mods' icons and models (docs/NAMED_MODS.md "Content mods").
    if (!m_contentMods.empty() && !bindContentModItemArt(assetFileSystem, groundModels))
    {
        return false;
    }

    m_itemTable.setGroundModels(groundModels);
    return true;
}

bool GameDataLoader::bindContentModItemArt(
    const Engine::AssetFileSystem &assetFileSystem, ItemModelBindings &groundModels)
{
    static const std::string ItemModelsPath = "world_items/items.yml";
    std::vector<std::string> problems;
    Engine::DirectoryAssetPathCache directories;
    Engine::AssetPathLookupCache paths;
    // The mod whose private folder holds a path (@mods/<id>/...); empty for a file of the game.
    const auto modOfPath = [](const std::string &path) -> std::string
    {
        const std::string prefix = path.starts_with("/") ? "/@mods/" : "@mods/";
        const size_t end = path.find('/', prefix.size());
        return path.starts_with(prefix) && end != std::string::npos ? path.substr(prefix.size(), end - prefix.size())
                                                                    : std::string();
    };

    const auto checkPicture = [&](const std::string &mod, const std::string &file, const auto &bytes)
    {
        if (toLowerCopy(file).ends_with(".png"))
        {
            if (!Engine::decodeImagePixelsBgra(bytes, file))
            {
                problems.push_back(mod + " " + file + ": cannot decode PNG");
            }
            return;
        }
        try
        {
            Engine::decodeCookedTexture(bytes);
        }
        catch (const std::exception &error)
        {
            problems.push_back(mod + " " + file + ": " + error.what());
        }
    };
    ContentModSurfaces surfaces;
    // The mods' icons: named for the mod (contentModIconNameProblem, the rule `oymap mod check` applies too), and no
    // other icon has the name (the lookup finds the mod's own file).
    for (const ContentModManifest &mod : m_contentMods)
    {
        for (const std::string &file : assetFileSystem.privateModFiles(mod.id))
        {
            const std::string lowered = toLowerCopy(file);
            const bool icon = (lowered.starts_with("assets/icons/") || lowered.starts_with("assets/icons_x2/"))
                && std::count(lowered.begin(), lowered.end(), '/') == 2;
            const std::string name = std::filesystem::path(lowered).filename().string();

            if (isContentModSurface(lowered))
            {
                const std::string stem = name.substr(0, name.rfind('.'));
                const auto found = Engine::findCookedOrImageAssetPath(
                    assetFileSystem, "Data/bitmaps", stem, directories, paths);
                const std::string path = Engine::AssetFileSystem::privateModPath(mod.id, file);
                const auto resolved = assetFileSystem.resolveExistingFilePath(path);
                const auto bytes = assetFileSystem.readBinaryFile(path);
                const std::string problem = resolved && bytes
                    ? surfaces.add(mod.id, toLowerCopy(*resolved), *bytes) : "cannot read surface";
                if (!problem.empty())
                {
                    problems.push_back(mod.id + " " + file + ": " + problem);
                }
                else if (!found || modOfPath(*found) != mod.id)
                {
                    problems.push_back(mod.id + " " + file + ": surface name is already in use");
                }
                else
                {
                    checkPicture(mod.id, file, *bytes);
                }
                continue;
            }

            if (!icon || (!name.ends_with(".png") && !name.ends_with(".oytex")))
            {
                continue;
            }

            const std::string stem = name.substr(0, name.rfind('.'));
            const std::optional<std::string> found =
                Engine::findCookedOrImageAssetPath(assetFileSystem, "Data/icons", stem, directories, paths);

            const bool atlas = name.starts_with("faces_" + mod.id + "_") && name.ends_with(".oytex");
            if (const std::string nameProblem = contentModIconNameProblem(mod, stem); !atlas && !nameProblem.empty())
            {
                problems.push_back(mod.id + " " + file + ": " + nameProblem);
            }
            else if (!found || modOfPath(*found) != mod.id)
            {
                const std::string owner = found ? modOfPath(*found) : std::string();
                problems.push_back(mod.id + " " + file + ": " + (owner.empty() ? "the game" : "mod " + owner)
                    + " has an icon named " + stem + ": a mod adds icons, it never replaces one");
            }
            else if (const auto bytes = assetFileSystem.readBinaryFile(
                         Engine::AssetFileSystem::privateModPath(mod.id, file)))
            {
                checkPicture(mod.id, file, *bytes);
            }
            else
            {
                problems.push_back(mod.id + " " + file + ": cannot read icon");
            }
        }
    }

    // The mods' items: each drawn by an icon it may name.
    const ContentModTableProvenance *pItems = contentModProvenance("items");
    std::set<std::string> modIcons;

    if (pItems != nullptr)
    {
        for (const auto &[key, writer] : pItems->writersOf({"picture"}))
        {
            static const std::string KeyPrefix = "engine:item/";
            uint32_t itemId = 0;

            if (!key.starts_with(KeyPrefix)
                || std::from_chars(key.data() + KeyPrefix.size(), key.data() + key.size(), itemId)
                    .ec != std::errc())
            {
                continue;
            }

            const ItemDefinition *pItem = m_itemTable.get(itemId);
            const auto pMod = std::find_if(m_contentMods.begin(), m_contentMods.end(),
                [&writer](const ContentModManifest &candidate) { return candidate.id == writer.mod; });

            if (pItem == nullptr || pMod == m_contentMods.end())
            {
                continue;
            }

            const std::string where = writer.text() + ": item " + std::to_string(itemId) + ": ";
            const std::string owner = modOfPath(pItem->iconVirtualPath);

            if (pItem->iconVirtualPath.empty())
            {
                problems.push_back(where + "its picture '" + pItem->iconName + "' is no icon of the game or of the "
                    "mod: ship it as assets/icons/" + toLowerCopy(pItem->iconName) + ".png");
            }
            else if (!pMod->reaches(owner))
            {
                problems.push_back(where + "its picture '" + pItem->iconName + "' is mod " + owner
                    + "'s icon: require that mod to use it");
            }
            else if (!owner.empty())
            {
                modIcons.insert(toLowerCopy(pItem->iconName));
            }
        }
    }

    // The mods' ground models: their own icons, each bound once, by models the mod may name.
    for (const ContentModManifest &mod : m_contentMods)
    {
        const ContentModBinding *pBinding = mod.findBinding("item_models");

        if (pBinding == nullptr)
        {
            continue;
        }

        if (pBinding->path != ItemModelsPath)
        {
            problems.push_back(mod.id + " mod.yml: the item_models binding is the file " + ItemModelsPath + ", not "
                + pBinding->path);
            continue;
        }

        const std::optional<std::string> text =
            assetFileSystem.readTextFile(Engine::AssetFileSystem::privateModPath(mod.id, ItemModelsPath));
        ItemModelBindings bindings;
        std::string error;

        if (!text || !parseItemModelBindings(*text, mod.id + " " + ItemModelsPath, bindings, error))
        {
            problems.push_back(text ? error : mod.id + " " + ItemModelsPath + ": the file could not be read");
            continue;
        }

        for (auto &[icon, binding] : bindings)
        {
            const std::string where = mod.id + " " + ItemModelsPath + ": icon " + icon + ": ";
            const std::optional<std::string> found =
                Engine::findImageAssetPath(assetFileSystem, "Data/icons", icon, directories, paths);
            const std::optional<std::string> model = resolveContentModAssetPath(mod.id, binding.model, error);

            if (!found || modOfPath(*found) != mod.id)
            {
                problems.push_back(where + "a mod binds models to its own icons only (assets/icons/" + icon + ".png)");
            }
            else if (!model)
            {
                problems.push_back(where + error);
            }
            else if (!model->ends_with(".glb") || !assetFileSystem.exists(*model))
            {
                problems.push_back(where + "the model " + binding.model + " is no .glb file of the mod or the game");
            }
            else
            {
                ItemModelBinding modBinding = binding;
                modBinding.model = *model;

                if (!groundModels.emplace(icon, std::move(modBinding)).second)
                {
                    problems.push_back(where + "it is bound twice");
                }
            }
        }
    }

    // A mod item drawn by its own icon and bound to no model lies on the ground as the loot satchel: plain, never the
    // magenta cube of a missing binding.
    for (const std::string &icon : modIcons)
    {
        groundModels.try_emplace(icon, lootBagModelBinding());
    }

    for (const std::string &problem : problems)
    {
        std::cerr << "Mods: " << problem << '\n';
    }

    m_contentModProblems.insert(m_contentModProblems.end(), problems.begin(), problems.end());
    return problems.empty();
}

bool GameDataLoader::loadItemEnchantTables(const Engine::AssetFileSystem &assetFileSystem)
{
    std::vector<std::vector<std::string>> standardRows;
    std::vector<std::vector<std::string>> specialRows;

    if (!loadFirstTextTableRows(
            assetFileSystem,
            {engineDataTablePath("standard_item_enchants.txt")},
            standardRows))
    {
        std::cerr << "Failed to read standard item enchant table: STDITEMS.TXT\n";
        return false;
    }

    if (!loadFirstTextTableRows(
            assetFileSystem,
            {engineDataTablePath("special_item_enchants.txt")},
            specialRows))
    {
        std::cerr << "Failed to read special item enchant table: SPCITEMS.TXT\n";
        return false;
    }

    if (!m_standardItemEnchantTable.load(standardRows) || !m_specialItemEnchantTable.load(specialRows))
    {
        std::cerr << "Failed to parse item enchant tables: STDITEMS / SPCITEMS\n";
        return false;
    }

    // World add-ons: a world's own enchantments (worlds/<world>/enchantments.yml), rolled only on its items.
    std::vector<WorldManifest> mountedWorlds;
    std::string manifestError;

    if (!loadMountedWorldManifests(assetFileSystem, mountedWorlds, manifestError))
    {
        std::cerr << "Failed to resolve world enchantments: " << manifestError << '\n';
        return false;
    }

    for (const WorldManifest &manifest : mountedWorlds)
    {
        const std::string path = "worlds/" + manifest.id + "/enchantments.yml";
        const std::optional<std::string> text =
            assetFileSystem.exists(path) ? assetFileSystem.readTextFile(path) : std::nullopt;
        std::string error;

        if (text && !loadWorldEnchantments(*text, manifest.id, m_standardItemEnchantTable, m_specialItemEnchantTable,
                error))
        {
            std::cerr << "Failed to load " << error << '\n';
            return false;
        }
    }

    // Special items (Noblebone Bow "of Carnage") name their enchantment in items.txt (OY-553).
    m_itemTable.resolveSpecialItemEnchants(m_standardItemEnchantTable, m_specialItemEnchantTable);
    return true;
}

bool GameDataLoader::loadChestTable(const Engine::AssetFileSystem &assetFileSystem)
{
    std::vector<std::vector<std::string>> chestRows;

    const std::string chestDataPath = dataTablePath("chest_data.txt");

    if (!loadTextTableRows(assetFileSystem, chestDataPath, chestRows))
    {
        return false;
    }

    if (!m_chestTable.loadRows(chestRows))
    {
        std::cerr << "Failed to parse chest table: " << chestDataPath << '\n';
        return false;
    }

    return true;
}

const std::vector<WorldManifest> *GameDataLoader::mountedWorldManifests(
    const Engine::AssetFileSystem &assetFileSystem)
{
    if (!m_mountedWorldManifests)
    {
        std::vector<WorldManifest> manifests;
        std::string manifestError;

        if (!loadMountedWorldManifests(assetFileSystem, manifests, manifestError))
        {
            std::cerr << "Failed to resolve world table contributions: " << manifestError << '\n';
            return nullptr;
        }

        m_mountedWorldManifests = std::move(manifests);
    }

    return &*m_mountedWorldManifests;
}

const std::vector<WorldManifest> *GameDataLoader::loadedWorldManifests() const
{
    return m_mountedWorldManifests ? &*m_mountedWorldManifests : nullptr;
}

bool GameDataLoader::appendWorldTableRows(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::string &tableName,
    size_t idColumn,
    std::vector<std::vector<std::string>> &rows,
    size_t worldIdColumn)
{
    const std::vector<WorldManifest> *pManifests = mountedWorldManifests(assetFileSystem);

    if (pManifests == nullptr)
    {
        return false;
    }

    std::vector<KeyedTableContributionRows> contributions;

    for (const WorldManifest &manifest : *pManifests)
    {
        for (const TableContributionDefinition &contribution : manifest.tableContributions)
        {
            if (contribution.table != tableName)
            {
                continue;
            }

            const ContentIdRangeDefinition *pIdRange = manifest.findIdRange(contribution.idDomain);

            if (contribution.mode != TableContributionMode::Append || pIdRange == nullptr)
            {
                std::cerr << tableName << " contribution of world '" << manifest.id
                          << "' must be mode append with a declared id range\n";
                return false;
            }

            KeyedTableContributionRows contributionRows = {};
            contributionRows.packageId = manifest.id;
            contributionRows.idRange = *pIdRange;
            contributionRows.idColumn = idColumn;
            const std::string path = "worlds/" + manifest.id + "/" + contribution.path;

            if (!loadTextTableRows(assetFileSystem, path, contributionRows.rows))
            {
                std::cerr << "Failed to read " << tableName << " contribution of world '" << manifest.id << "'\n";
                return false;
            }

            if (worldIdColumn != SIZE_MAX)
            {
                for (std::vector<std::string> &row : contributionRows.rows)
                {
                    if (row.size() <= worldIdColumn)
                    {
                        row.resize(worldIdColumn + 1);
                    }

                    if (row[worldIdColumn].empty())
                    {
                        row[worldIdColumn] = manifest.id;
                    }
                }
            }

            contributions.push_back(std::move(contributionRows));
        }
    }

    if (contributions.empty())
    {
        return true;
    }

    std::vector<std::vector<std::string>> composedRows;
    std::string compositionError;

    if (!composeKeyedAppendTableRows(rows, contributions, composedRows, compositionError, idColumn))
    {
        std::cerr << "Failed to compose " << tableName << ": " << compositionError << '\n';
        return false;
    }

    rows = std::move(composedRows);
    return true;
}

bool GameDataLoader::appendWorldHouseRuleRows(const Engine::AssetFileSystem &assetFileSystem)
{
    const std::vector<WorldManifest> *pManifests = mountedWorldManifests(assetFileSystem);

    if (pManifests == nullptr)
    {
        return false;
    }

    for (const WorldManifest &manifest : *pManifests)
    {
        for (const TableContributionDefinition &contribution : manifest.tableContributions)
        {
            if (contribution.table != "house_rules")
            {
                continue;
            }

            const ContentIdRangeDefinition *pIdRange = manifest.findIdRange(contribution.idDomain);
            const std::string path = "worlds/" + manifest.id + "/" + contribution.path;
            std::vector<std::vector<std::string>> rows;
            std::string error = "must be mode append with a declared id range";

            if (contribution.mode == TableContributionMode::Append && pIdRange != nullptr)
            {
                error = "cannot read " + path;

                if (loadTextTableRows(assetFileSystem, path, rows)
                    && m_mergedHouseRuleTable.appendWorldRows(rows, pIdRange->begin, pIdRange->end, error))
                {
                    continue;
                }
            }

            std::cerr << "house_rules contribution of world '" << manifest.id << "': " << error << '\n';
            return false;
        }
    }

    return true;
}

bool GameDataLoader::appendWorldMapKeyedTableRows(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::string &tableName,
    size_t keyColumn,
    std::vector<std::vector<std::string>> &rows)
{
    const std::vector<WorldManifest> *pManifests = mountedWorldManifests(assetFileSystem);

    if (pManifests == nullptr)
    {
        return false;
    }

    std::vector<MapKeyedTableContributionRows> contributions;

    for (const WorldManifest &manifest : *pManifests)
    {
        for (const TableContributionDefinition &contribution : manifest.tableContributions)
        {
            if (contribution.table != tableName)
            {
                continue;
            }

            const ContentIdRangeDefinition *pIdRange = manifest.findIdRange(contribution.idDomain);

            if (contribution.mode != TableContributionMode::Append || pIdRange == nullptr)
            {
                std::cerr << tableName << " contribution of world '" << manifest.id
                          << "' must be mode append with a declared map id range\n";
                return false;
            }

            MapKeyedTableContributionRows contributionRows = {};
            contributionRows.packageId = manifest.id;

            for (const MapStatsEntry &entry : m_mapStats.getEntries())
            {
                if (entry.id >= 0 && uint32_t(entry.id) >= pIdRange->begin && uint32_t(entry.id) <= pIdRange->end)
                {
                    contributionRows.mapFileNames.insert(toLowerCopy(entry.fileName));
                }
            }

            const std::string path = "worlds/" + manifest.id + "/" + contribution.path;

            if (!loadTextTableRows(assetFileSystem, path, contributionRows.rows))
            {
                std::cerr << "Failed to read " << tableName << " contribution of world '" << manifest.id << "'\n";
                return false;
            }

            contributions.push_back(std::move(contributionRows));
        }
    }

    if (contributions.empty())
    {
        return true;
    }

    std::vector<std::vector<std::string>> composedRows;
    std::string compositionError;

    if (!composeMapKeyedAppendTableRows(rows, contributions, keyColumn, composedRows, compositionError))
    {
        std::cerr << "Failed to compose " << tableName << ": " << compositionError << '\n';
        return false;
    }

    rows = std::move(composedRows);
    return true;
}

bool GameDataLoader::loadTextTableRows(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::string &virtualPath,
    std::vector<std::vector<std::string>> &rows
)
{
    const std::optional<std::string> fileContents = assetFileSystem.readTextFile(virtualPath);

    if (!fileContents)
    {
        std::cerr << "Failed to read gameplay table: " << virtualPath << '\n';
        return false;
    }

    const std::optional<Engine::TextTable> parsedTable = Engine::TextTable::parseTabSeparated(*fileContents);

    if (!parsedTable)
    {
        std::cerr << "Failed to parse gameplay table: " << virtualPath << '\n';
        return false;
    }

    rows.clear();

    for (size_t rowIndex = 0; rowIndex < parsedTable->getRowCount(); ++rowIndex)
    {
        rows.push_back(parsedTable->getRow(rowIndex));
    }

    return applyActiveRulesetTable(assetFileSystem, virtualPath, rows);
}

std::optional<std::string> GameDataLoader::readRulesetDataFile(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::string &virtualPath
) const
{
    // A layer's replacement wins over the ruleset's (the last layer's, in id order).
    for (std::vector<LayerDefinition>::const_reverse_iterator layer = m_layers.rbegin();
         layer != m_layers.rend();
         ++layer)
    {
        const std::vector<const RulesetTableContribution *> layerTables =
            layer->findTables(virtualPath, m_activeRuleset.id);

        if (layerTables.empty())
        {
            continue;
        }

        if (layerTables.size() != 1 || layerTables.front()->mode != TableContributionMode::Replace)
        {
            std::cerr << "Layer " << layer->id << " can only replace " << virtualPath << '\n';
            return std::nullopt;
        }

        return assetFileSystem.readTextFile(layerPackageRoot(layer->id) + layerTables.front()->path);
    }

    const std::vector<const RulesetTableContribution *> tables = m_activeRuleset.findTables(virtualPath);

    if (tables.empty())
    {
        return assetFileSystem.readTextFile(virtualPath);
    }

    if (tables.size() != 1 || tables.front()->mode != TableContributionMode::Replace)
    {
        std::cerr << "Ruleset " << m_activeRuleset.id << " can only replace " << virtualPath << '\n';
        return std::nullopt;
    }

    m_appliedRulesetContributions.insert(tables.front()->path);
    return assetFileSystem.readTextFile(rulesetPackageRoot(m_activeRuleset.id) + tables.front()->path);
}

bool GameDataLoader::applyActiveRulesetTable(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::string &virtualPath,
    std::vector<std::vector<std::string>> &rows
) const
{
    const auto readRows = [&](const std::string &path) -> std::optional<std::vector<std::vector<std::string>>>
    {
        const std::optional<std::string> contents = assetFileSystem.readTextFile(path);
        const std::optional<Engine::TextTable> table =
            contents ? Engine::TextTable::parseTabSeparated(*contents) : std::nullopt;

        if (!table)
        {
            std::cerr << "Failed to read ruleset table: " << path << '\n';
            return std::nullopt;
        }

        std::vector<std::vector<std::string>> tableRows;

        for (size_t rowIndex = 0; rowIndex < table->getRowCount(); ++rowIndex)
        {
            tableRows.push_back(table->getRow(rowIndex));
        }

        return tableRows;
    };

    // One contribution of the ruleset's or a layer's package: the overrides (a layer's may have only appends), then
    // the appended rows, then the appended columns.
    const auto applyContribution = [&](const std::string &packageRoot, const RulesetTableContribution &table) -> bool
    {
        std::string error;

        if (!table.path.empty())
        {
            const std::string patchPath = packageRoot + table.path;
            std::optional<std::vector<std::vector<std::string>>> patchRows = readRows(patchPath);

            if (!patchRows)
            {
                return false;
            }

            if (table.mode == TableContributionMode::Replace)
            {
                rows = std::move(*patchRows);
                return true;
            }

            if (!applyTableCellOverrides(rows, *patchRows, table.keyColumn, table.headerRow, error))
            {
                std::cerr << "Failed to apply ruleset table " << patchPath << ": " << error << '\n';
                return false;
            }
        }

        if (!table.appendPath.empty())
        {
            const std::string appendPath = packageRoot + table.appendPath;
            const std::optional<std::vector<std::vector<std::string>>> appendRows = readRows(appendPath);

            if (!appendRows || !appendTableRows(rows, *appendRows, table.keyColumn, table.headerRow, error))
            {
                std::cerr << "Failed to append ruleset table " << appendPath << ": " << error << '\n';
                return false;
            }
        }

        if (!table.appendColumnsPath.empty())
        {
            const std::string columnsPath = packageRoot + table.appendColumnsPath;
            const std::optional<std::vector<std::vector<std::string>>> columns = readRows(columnsPath);

            if (!columns || !appendTableColumns(rows, *columns, table.keyColumn, table.headerRow, error))
            {
                std::cerr << "Failed to append ruleset table columns " << columnsPath << ": " << error << '\n';
                return false;
            }
        }

        return true;
    };

    for (const RulesetTableContribution *pTable : m_activeRuleset.findTables(virtualPath))
    {
        m_appliedRulesetContributions.insert(pTable->path);

        if (!applyContribution(rulesetPackageRoot(m_activeRuleset.id), *pTable))
        {
            return false;
        }
    }

    // The layers' patches, after the ruleset's, in id order.
    for (const LayerDefinition &layer : m_layers)
    {
        for (const RulesetTableContribution *pTable : layer.findTables(virtualPath, m_activeRuleset.id))
        {
            if (!applyContribution(layerPackageRoot(layer.id), *pTable))
            {
                return false;
            }
        }
    }

    // The named mods' rows, after the ruleset's. The start checked them against the tables without a ruleset
    // (mountNamedMods); rows that do not apply under this one are left out, said in the log, and the game goes on.
    if (!m_namedMods.empty())
    {
        std::vector<std::string> errors;
        applyNamedModTables(rows, m_namedMods, virtualPath, errors);

        for (const std::string &error : errors)
        {
            std::cerr << "Mods: rows left out of " << virtualPath << " under ruleset " << m_activeRuleset.id << ": "
                      << error << '\n';
        }
    }

    return true;
}

bool GameDataLoader::loadInitialMap(const Engine::AssetFileSystem &assetFileSystem, MapLoadPurpose mapLoadPurpose)
{
    if (!m_initialMapFileName.empty())
    {
        const std::optional<MapStatsEntry> selectedMap = m_mapRegistry.findByFileName(m_initialMapFileName);

        if (!selectedMap)
        {
            std::cerr << "Failed to select initial map from map registry: file=" << m_initialMapFileName << '\n';
            return false;
        }

        return loadSelectedMap(assetFileSystem, selectedMap->id, mapLoadPurpose);
    }

    const std::string activeWorldCanonicalPrefix = "world." + m_activeWorldId + ".map.";

    for (const MapStatsEntry &entry : m_mapRegistry.getEntries())
    {
        if (toLowerCopy(entry.canonicalId).starts_with(activeWorldCanonicalPrefix))
        {
            return loadSelectedMap(assetFileSystem, entry.id, mapLoadPurpose);
        }
    }

    const std::optional<MapStatsEntry> defaultMap = m_mapRegistry.findById(1);

    if (defaultMap)
    {
        return loadSelectedMap(assetFileSystem, defaultMap->id, mapLoadPurpose);
    }

    const std::vector<MapStatsEntry> &entries = m_mapRegistry.getEntries();

    if (entries.empty())
    {
        std::cerr << "Failed to select initial map from empty map registry\n";
        return false;
    }

    return loadSelectedMap(assetFileSystem, entries.front().id, mapLoadPurpose);
}

bool GameDataLoader::ensureDecorationRows(const Engine::AssetFileSystem &assetFileSystem)
{
    if (m_mapAssetLoadSharedCache.decorationRows)
    {
        return true;
    }

    std::vector<std::vector<std::string>> rows;
    std::string decorationError;

    if (!loadDecorationTableRows(assetFileSystem, rows, decorationError))
    {
        std::cerr << "Failed to load the decoration table: " << decorationError << '\n';
        return false;
    }

    // The active ruleset and the named mods may edit the decoration table as any other engine table, and the content
    // mods add their decorations after them.
    if (!applyActiveRulesetTable(assetFileSystem, engineDataTablePath("decoration_data.txt"), rows)
        || (contentModsTouch("decorations") && !composeContentModDecorations(assetFileSystem, rows)))
    {
        return false;
    }

    sortDecorationRowsByNumber(rows);
    m_mapAssetLoadSharedCache.decorationRows = std::move(rows);
    return true;
}

const std::vector<std::vector<std::string>> &GameDataLoader::decorationRows() const
{
    static const std::vector<std::vector<std::string>> None;
    return m_mapAssetLoadSharedCache.decorationRows ? *m_mapAssetLoadSharedCache.decorationRows : None;
}

bool GameDataLoader::composeContentModDecorations(
    const Engine::AssetFileSystem &assetFileSystem,
    std::vector<std::vector<std::string>> &rows)
{
    std::vector<std::vector<std::string>> engineRows;

    if (!loadTextTableRows(assetFileSystem, EngineDecorationTablePath, engineRows))
    {
        return false;
    }

    // The sprite of every decoration of the game: a mod's decoration takes one of its own.
    std::set<uint32_t> takenSprites;

    for (const std::vector<std::string> &row : rows)
    {
        const std::string sprite = row.size() > ContentModDecorationSpriteColumn
            ? trimCopy(row[ContentModDecorationSpriteColumn]) : std::string();

        if (!sprite.empty() && sprite.size() <= 9 && std::all_of(sprite.begin(), sprite.end(),
                [](unsigned char character) { return std::isdigit(character) != 0; }))
        {
            takenSprites.insert(uint32_t(std::stoul(sprite)));
        }
    }

    takenSprites.erase(0);
    const size_t gameRowCount = rows.size();

    if (!applyContentModTable(decorationsModTable(), rows))
    {
        return false;
    }

    const uint32_t engineLastNumber = lastDecorationNumber(engineRows);
    const ContentModTableProvenance *pProvenance = contentModProvenance("decorations");
    std::vector<std::string> problems;

    for (size_t index = 0; pProvenance != nullptr && index < pProvenance->records.size(); ++index)
    {
        const ContentModRecordOrigin &origin = pProvenance->records[index];
        const std::optional<uint32_t> number = contentModDecorationNumber(origin.key);
        const auto mod = std::find_if(m_contentMods.begin(), m_contentMods.end(),
            [&origin](const ContentModManifest &candidate) { return candidate.id == origin.source.mod; });
        const auto row = std::find_if(rows.begin() + std::ptrdiff_t(gameRowCount), rows.end(),
            [&number](const std::vector<std::string> &candidate)
            {
                return number && !candidate.empty() && trimCopy(candidate[0]) == std::to_string(*number);
            });

        if (!number || mod == m_contentMods.end() || row == rows.end())
        {
            continue;
        }

        const auto cell = [&row](size_t column)
        {
            return column < row->size() ? trimCopy((*row)[column]) : std::string();
        };
        const std::string sprite = cell(ContentModDecorationSpriteColumn);
        const uint32_t spriteId = sprite.empty() || sprite.size() > 9 ? 0 : uint32_t(std::stoul(sprite));
        const std::string problem = contentModDecorationProblem(mod->findIdRange("decorations"),
            mod->findIdRange("sprites"), mod->id, *number, engineLastNumber, cell(ContentModDecorationNameColumn),
            cell(ContentModDecorationFlagsColumn), spriteId, !takenSprites.insert(spriteId).second);

        if (!problem.empty())
        {
            problems.push_back(origin.source.mod + " " + origin.source.file + ":" + std::to_string(origin.source.line)
                + ": " + problem);
        }
    }

    for (const std::string &problem : problems)
    {
        m_contentModProblems.push_back(problem);
        std::cerr << "Mods: " << problem << '\n';
    }

    return problems.empty();
}

bool GameDataLoader::checkContentModDecorationModels(const Engine::AssetFileSystem &assetFileSystem)
{
    // The decorations each mod adds, by internal name (the rows ensureDecorationRows composed).
    const ContentModTableProvenance *pProvenance = contentModProvenance("decorations");
    std::map<std::string, std::string> modOfDecoration;

    for (size_t index = 0; pProvenance != nullptr && index < pProvenance->records.size(); ++index)
    {
        const std::optional<uint32_t> number = contentModDecorationNumber(pProvenance->records[index].key);

        for (const std::vector<std::string> &row : decorationRows())
        {
            if (number && row.size() > ContentModDecorationNameColumn && trimCopy(row[0]) == std::to_string(*number))
            {
                modOfDecoration[toLowerCopy(trimCopy(row[ContentModDecorationNameColumn]))] =
                    pProvenance->records[index].source.mod;
            }
        }
    }

    std::vector<std::string> problems;

    for (const ContentModManifest &mod : m_contentMods)
    {
        for (const ContentModBinding &binding : mod.bindings)
        {
            if (binding.kind != "decoration_models" && binding.kind != "indoor_decoration_models")
            {
                continue;
            }

            const std::string fixedPath = contentModDecorationModelsPath(binding.kind);

            if (binding.path != fixedPath)
            {
                problems.push_back(mod.id + " mod.yml: the " + binding.kind + " binding is the file " + fixedPath
                    + ", not " + binding.path);
                continue;
            }

            const std::string path = Engine::AssetFileSystem::privateModPath(mod.id, fixedPath);
            const std::optional<std::string> text = assetFileSystem.readTextFile(path);

            if (!text)
            {
                problems.push_back(mod.id + " " + fixedPath + ": the file could not be read");
                continue;
            }

            try
            {
                const YAML::Node document = YAML::Load(*text);

                if (!document["decorations"] || !document["decorations"].IsSequence())
                {
                    problems.push_back(mod.id + " " + fixedPath + ": the file needs a decorations list");
                    continue;
                }

                const Engine::GltfModelLoader loader;

                for (const YAML::Node &entry : document["decorations"])
                {
                    const std::string name = toLowerCopy(entry["name"].as<std::string>(""));
                    const std::string what = mod.id + " " + fixedPath + ": decoration '" + name + "': ";
                    const auto owner = modOfDecoration.find(name);

                    if (owner == modOfDecoration.end() || owner->second != mod.id)
                    {
                        problems.push_back(what + "a mod binds only the decorations it adds (its decorations table)");
                        continue;
                    }

                    std::vector<std::string> modelPaths = {entry["model"].as<std::string>("")};

                    for (const char *pKey : {"animated", "free_model"})
                    {
                        if (entry[pKey] && entry[pKey].IsScalar())
                        {
                            modelPaths.push_back(entry[pKey].as<std::string>());
                        }
                    }

                    for (const YAML::Node &part : entry["parts"])
                    {
                        modelPaths.push_back(part.as<std::string>());
                    }

                    for (const std::string &modelPath : modelPaths)
                    {
                        std::string pathError;
                        const std::optional<std::string> resolved =
                            resolveContentModAssetPath(mod.id, modelPath, pathError);
                        const Engine::ModelLoadResult loaded = resolved ? loader.load(assetFileSystem, *resolved)
                                                                        : Engine::ModelLoadResult{};

                        if (!resolved || !loaded)
                        {
                            problems.push_back(what + (resolved ? modelPath + ": " + loaded.error : pathError));
                        }
                    }

                    if (!(entry["height"].as<float>(0.0f) > 0.0f))
                    {
                        problems.push_back(what + "it needs a height above 0 (the model's height in game units)");
                    }

                    // collision: mesh (outdoor maps): the model's cooked collision mesh, within the caps.
                    DecorationModelCollision collision = DecorationModelCollision::Cylinder;
                    std::string collisionError;

                    if (!decorationModelCollisionOf(entry, collision, collisionError))
                    {
                        problems.push_back(what + collisionError);
                    }
                    else if (collision == DecorationModelCollision::Mesh
                        && binding.kind == "indoor_decoration_models")
                    {
                        problems.push_back(what + "collision: mesh is for outdoor maps (decoration_models) only");
                    }
                    else if (collision == DecorationModelCollision::Mesh)
                    {
                        std::string pathError;
                        const std::string modelPath = entry["model"].as<std::string>("");
                        const std::optional<std::string> resolved =
                            resolveContentModAssetPath(mod.id, modelPath, pathError);

                        if (resolved && !readDecorationCollisionMesh(assetFileSystem, *resolved, collisionError))
                        {
                            problems.push_back(what + "collision: mesh: " + modelPath + ": " + collisionError);
                        }
                    }
                }
            }
            catch (const YAML::Exception &exception)
            {
                problems.push_back(mod.id + " " + fixedPath + ": " + exception.what());
            }
        }
    }

    for (const std::string &problem : problems)
    {
        m_contentModProblems.push_back(problem);
        std::cerr << "Mods: " << problem << '\n';
    }

    return problems.empty();
}

bool GameDataLoader::loadContentModSounds(
    const Engine::AssetFileSystem &assetFileSystem,
    std::vector<ContentModSound> &sounds)
{
    sounds.clear();

    if (!contentModsTouch("sounds"))
    {
        return true;
    }

    // Composed over the engine's and the mounted worlds' sounds, so that a number or name any of them has is refused.
    std::vector<std::vector<std::string>> rows;
    std::vector<std::vector<std::string>> worldRows;
    std::string error;

    if (!loadTextTableRows(assetFileSystem, engineDataTablePath("sounds.txt"), rows)
        || !loadWorldSoundRows(assetFileSystem, rows, worldRows, error))
    {
        m_contentModProblems.push_back("the game's sound tables did not load: " + error);
        return false;
    }

    rows.insert(rows.end(), worldRows.begin(), worldRows.end());
    const size_t gameRowCount = rows.size();

    if (!applyContentModTable(soundsModTable(), rows))
    {
        return false;
    }

    const ContentModTableProvenance *pProvenance = contentModProvenance("sounds");
    std::vector<std::string> problems;

    for (size_t index = 0; pProvenance != nullptr && index < pProvenance->records.size(); ++index)
    {
        const ContentModRecordOrigin &origin = pProvenance->records[index];
        const std::optional<uint32_t> number = contentModSoundNumber(origin.key);
        const auto mod = std::find_if(m_contentMods.begin(), m_contentMods.end(),
            [&origin](const ContentModManifest &candidate) { return candidate.id == origin.source.mod; });
        const auto row = std::find_if(rows.begin() + std::ptrdiff_t(gameRowCount), rows.end(),
            [&number](const std::vector<std::string> &candidate)
            {
                return number && candidate.size() > ContentModSoundNumberColumn
                    && trimCopy(candidate[ContentModSoundNumberColumn]) == std::to_string(*number);
            });

        if (!number || mod == m_contentMods.end() || row == rows.end())
        {
            continue;
        }

        ContentModSound sound;
        sound.mod = mod->id;
        sound.soundId = *number;
        sound.name = toLowerCopy(trimCopy((*row)[ContentModSoundNameColumn]));
        sound.virtualPath = Engine::AssetFileSystem::privateModPath(mod->id, "assets/audio/" + sound.name + ".wav");
        const std::string positional =
            row->size() > ContentModSoundPositionalColumn ? (*row)[ContentModSoundPositionalColumn] : std::string();
        sound.positional = toLowerCopy(trimCopy(positional)) == "3d";
        const std::string problem = contentModSoundProblem(mod->findIdRange("sounds"), mod->id, sound.soundId,
            sound.name, positional, assetFileSystem.exists(sound.virtualPath),
            assetFileSystem.exists("audio/" + sound.name + ".wav"));

        if (!problem.empty())
        {
            problems.push_back(origin.source.mod + " " + origin.source.file + ":" + std::to_string(origin.source.line)
                + ": " + problem);
            continue;
        }

        sounds.push_back(std::move(sound));
    }

    for (const std::string &problem : problems)
    {
        m_contentModProblems.push_back(problem);
        std::cerr << "Mods: " << problem << '\n';
    }

    if (!problems.empty())
    {
        sounds.clear();
    }

    return problems.empty();
}

bool GameDataLoader::loadSelectedMap(
    const Engine::AssetFileSystem &assetFileSystem,
    int mapId,
    MapLoadPurpose mapLoadPurpose,
    const MapLoadProgressPump &progressPump,
    uint8_t doomfallDensity,
    const MonsterRules *pMonsterRules
)
{
    m_selectedMap.reset();
    m_monsterTable.clearMapFactionRelations();
    m_selectedMapRenderSourcePixelsReleased = false;
    m_lastReleasedMapRenderSourcePixelBytes = 0;
    m_mapAssetLoadSharedCache.beginLoad(assetFileSystem.contentGeneration());

    if (!ensureDecorationRows(assetFileSystem))
    {
        return false;
    }

    std::optional<MapStatsEntry> selectedMap = m_mapRegistry.findById(mapId);

    if (!selectedMap)
    {
        std::cerr << "Failed to select map from map registry: id=" << mapId << '\n';
        return false;
    }

    m_selectedMapRulesVariant = 0;

    if (mapLoadPurpose == MapLoadPurpose::FullGameplay || mapLoadPurpose == MapLoadPurpose::HeadlessGameplay)
    {
        const MonsterRules &rules = pMonsterRules ? *pMonsterRules : boundGameRules().monsters;
        rules.enterMap(*selectedMap, m_monsterTable);
        m_selectedMapRulesVariant = rules.mapAssetVariant(selectedMap->fileName);
    }

    GameDataLoadTimingLogger timingLogger(selectedMap->fileName, "game_data_loader");
    if (!ensureActorModelManifest(assetFileSystem, progressPump))
    {
        return false;
    }
    // D-55: a world whose glow is content draws it with Surface materials off.
    std::vector<std::string> surfaceGlowWorlds;
    if (!m_surfaceMaterials)
    {
        if (const std::vector<WorldManifest> *pWorlds = mountedWorldManifests(assetFileSystem))
        {
            surfaceGlowWorlds = surfaceGlowListWorlds(*pWorlds, selectedMap->worldId, m_surfaceMaterials);
        }
    }
    const MapAssetLoader mapAssetLoader;
    std::optional<MapAssetInfo> loadedMap = mapAssetLoader.load(
        assetFileSystem,
        *selectedMap,
        m_monsterTable,
        m_objectTable,
        mapLoadPurpose,
        MapCompanionLoadOptions{.rulesetRoot = activeRulesetRoot(), .scenarioRoot = activeScenarioRoot(),
            .doomfallDensity = doomfallDensity,
            .surfaceMaterials = m_surfaceMaterials,
            .surfaceGlowWorlds = surfaceGlowWorlds,
            .actorNpcNames = {&m_npcDialogTable, &m_mergedNpcProfessionTable},
            // No pointer for a map no mod adds to: its load does nothing for mods.
            .pContentAdditions = contentModHasMapAdditions(contentMapAdditions(selectedMap->fileName))
                ? &contentMapAdditions(selectedMap->fileName) : nullptr},
        progressPump,
        &m_mapAssetLoadSharedCache,
        m_pActorModelManifest);
    m_mapAssetLoadSharedCache.trimBitmapData();

    if (!loadedMap)
    {
        std::cerr << "Failed to load initial map asset for " << selectedMap->fileName << '\n';
        return false;
    }

    // A mod's new outdoor map shows the mod's own icon on the minimap: the one its scene names, else
    // <mod>_<map stem> (a mod's icons are named for it: contentModIconNameProblem).
    if (loadedMap->outdoorMapData && !selectedMap->contentOwner.empty())
    {
        const auto pOwner = std::find_if(m_contentMods.begin(), m_contentMods.end(),
            [&selectedMap](const ContentModManifest &mod) { return mod.id == selectedMap->contentOwner; });
        std::string &minimap = loadedMap->outdoorMapData->minimapTextureName;

        if (pOwner != m_contentMods.end())
        {
            if (const std::string problem = contentModMinimapProblem(*pOwner, minimap); !problem.empty())
            {
                std::cerr << "Failed to load " << selectedMap->fileName << " of mod " << pOwner->id << ": "
                          << problem << '\n';
                return false;
            }

            if (minimap.empty())
            {
                minimap = contentModMinimapName(pOwner->id, selectedMap->fileName);
            }
        }
    }

    if (mapLoadPurpose == MapLoadPurpose::FullGameplay || mapLoadPurpose == MapLoadPurpose::HeadlessGameplay)
    {
        for (std::optional<MapDeltaData> *pMapDelta : {&loadedMap->outdoorMapDeltaData, &loadedMap->indoorMapDeltaData})
        {
            if (!*pMapDelta)
            {
                continue;
            }

            for (const UndefinedMapItem &item : dropUndefinedMapItems((*pMapDelta)->actors, (*pMapDelta)->spriteObjects,
                     [this](uint32_t itemId) { return m_itemTable.get(itemId) != nullptr; }))
            {
                std::cerr << "Map " << selectedMap->fileName << ": " << item.holder << " item " << item.itemId
                          << ", which no items table defines; the map loads without it\n";
            }
        }
    }

    timingLogger.stage("map assets loaded");
    if (progressPump)
    {
        progressPump();
    }

    m_selectedMap.emplace(std::move(*loadedMap));
    m_selectedMapRenderSourcePixelsReleased = false;
    // world.yml backFaceCulling: which of the map's faces the renderers draw from their front side only.
    if (const std::vector<WorldManifest> *pWorlds = mountedWorldManifests(assetFileSystem))
    {
        const std::string worldId = normalizeWorldId(selectedMap->worldId);
        const auto world = std::find_if(pWorlds->begin(), pWorlds->end(),
            [&worldId](const WorldManifest &manifest) { return manifest.id == worldId; });
        const BackFaceCulling culling = m_backFaceCullingOverride.value_or(
            world != pWorlds->end() ? world->backFaceCulling : BackFaceCulling::Off);
        if (m_selectedMap->outdoorMapData)
        {
            const BackFaceCulling outdoorCulling = !m_backFaceCullingOverride && world != pWorlds->end()
                ? world->backFaceCullingOutdoor.value_or(culling) : culling;
            applyBackFaceCulling(*m_selectedMap->outdoorMapData, outdoorCulling);
        }
        if (m_selectedMap->indoorMapData)
        {
            applyBackFaceCulling(*m_selectedMap->indoorMapData, culling);
        }
    }
    m_lastReleasedMapRenderSourcePixelBytes = 0;

    applyMergedContinentSettingsToSelectedMap(assetFileSystem);
    applyOpenSkyWeatherToSelectedMap(assetFileSystem);
    timingLogger.stage("continent settings applied");
    if (progressPump)
    {
        progressPump();
    }

    const std::string localScriptBaseName = mapScriptBaseName(selectedMap->fileName);
    std::string resolvedSupportLuaPath;
    const std::optional<std::string> supportLuaSource = readFirstExistingText(
        assetFileSystem,
        buildLuaSupportPathCandidates(),
        resolvedSupportLuaPath);
    std::string resolvedWorldCommonLuaPath;
    const std::optional<std::string> worldCommonLuaSource = readExistingTexts(
        assetFileSystem,
        buildLuaWorldCommonPathCandidates(assetFileSystem, selectedMap->worldId,
            worldSharedScriptPaths(assetFileSystem, selectedMap->worldId)),
        resolvedWorldCommonLuaPath);
    // A map a content mod ships has its own script beside it in the mod's folder (maps/<stem>.lua) and nothing from a
    // game path: no sidecar, no overlay.
    const std::string &contentOwner = selectedMap->contentOwner;
    const std::vector<std::filesystem::path> localLuaSidecarCandidates = contentOwner.empty()
        ? buildLuaScriptSidecarPathCandidates(
            localScriptBaseName,
            assetFileSystem.resolvePhysicalPath(m_selectedMap->geometryPath),
            m_selectedMap->scenePath ? assetFileSystem.resolvePhysicalPath(*m_selectedMap->scenePath) : std::nullopt)
        : std::vector<std::filesystem::path>();
    timingLogger.stage("lua support sources resolved");
    if (progressPump)
    {
        progressPump();
    }

    {
        std::string resolvedLuaPath;
        std::optional<std::string> luaSource =
            readFirstExistingPhysicalText(localLuaSidecarCandidates, resolvedLuaPath);

        if (!luaSource)
        {
            luaSource = readFirstExistingText(
                assetFileSystem,
                contentOwner.empty() ? buildLuaScriptPathCandidates(localScriptBaseName, false)
                                     : std::vector<std::string>{Engine::AssetFileSystem::privateModPath(
                                           contentOwner, contentModMapFilePath(localScriptBaseName + ".lua"))},
                resolvedLuaPath
            );
        }

        std::optional<std::string> mapLuaSource =
            composeMapLuaSource(assetFileSystem, *selectedMap, luaSource, resolvedLuaPath);
        // Content mods' scripts for this map (mod Lua API): each in its mod's environment after the map's text.
        std::vector<std::string> modScriptProblems;
        const std::vector<ModLuaChunk> modChunks = contentModMapScriptChunks(
            assetFileSystem, m_contentMods, selectedMap->fileName, contentOwner, modScriptProblems);

        if (!mapLuaSource && !modChunks.empty())
        {
            mapLuaSource = std::string();
            resolvedLuaPath = localScriptBaseName + ".lua";
        }

        if (mapLuaSource)
        {
            std::string error;
            const std::string combinedLuaSource =
                prependLuaSupport(supportLuaSource, worldCommonLuaSource, *mapLuaSource);
            std::optional<ScriptedEventProgram> program = ScriptedEventProgram::loadFromLuaText(
                combinedLuaSource,
                "@" + resolvedLuaPath,
                ScriptedEventScope::Map,
                modChunks,
                error,
                modScriptProblems);

            for (const std::string &problem : modScriptProblems)
            {
                std::cerr << "Mods: " << problem << '\n';
            }

            if (!program)
            {
                std::cerr << "Failed to load local event Lua: " << resolvedLuaPath << ": " << error << '\n';
                return false;
            }

            // The map's own faction relations replace hostile.txt cells while it is loaded, before its actors take
            // their starting hostility from the table.
            for (const ScriptedEventProgram::FactionRelation &relation : program->factionRelations())
            {
                m_monsterTable.setMapFactionRelation(relation.faction, relation.otherFaction, relation.relation);
            }

            m_selectedMap->localEventProgram = std::move(program);
        }
    }
    timingLogger.stage("local lua loaded");

    {
        std::string resolvedLuaPath;
        const std::optional<std::string> luaSource = readFirstExistingText(
            assetFileSystem,
            buildLuaScriptPathCandidates("Global", true),
            resolvedLuaPath
        );

        if (luaSource)
        {
            std::string error;
            const std::string globalLuaSource =
                appendLuaGlobalScriptOverlays(
                    assetFileSystem,
                    activeRulesetRoot(),
                    *luaSource,
                    resolvedLuaPath,
                    activeScenarioRoot())
                + contentModTopicsLua(m_contentTopicLines, m_contentHandIns);
            const std::string combinedLuaSource =
                prependLuaSupport(supportLuaSource, worldCommonLuaSource, globalLuaSource);
            // Content mods' global scripts (mod Lua API), each in its mod's environment after the game's.
            std::vector<std::string> modScriptProblems;
            const std::vector<ModLuaChunk> modChunks =
                contentModGlobalScriptChunks(assetFileSystem, m_contentMods, modScriptProblems);
            std::optional<ScriptedEventProgram> program = ScriptedEventProgram::loadFromLuaText(
                combinedLuaSource,
                "@" + resolvedLuaPath,
                ScriptedEventScope::Global,
                modChunks,
                error,
                modScriptProblems);

            for (const std::string &problem : modScriptProblems)
            {
                std::cerr << "Mods: " << problem << '\n';
            }

            if (!program)
            {
                std::cerr << "Failed to load global event Lua: " << resolvedLuaPath << ": " << error << '\n';
                return false;
            }

            m_selectedMap->globalEventProgram = std::move(program);
        }
    }
    timingLogger.stage("global lua loaded");

    normalizeMapFaceHintOnlyAttributes(
        *m_selectedMap,
        m_selectedMap->localEventProgram,
        m_selectedMap->globalEventProgram);
    timingLogger.stage("map face hints normalized");

    appendIndoorScriptTextures(
        assetFileSystem,
        m_selectedMap->localEventProgram,
        m_selectedMap->globalEventProgram,
        m_selectedMap->indoorTextureSet,
        m_scriptBitmapDirectoryAssetPathsByPath,
        m_scriptBitmapPathByKey,
        m_scriptBitmapPixelsByKey
    );
    appendDecorationScriptBillboardTextures(
        assetFileSystem,
        m_selectedMap->localEventProgram,
        m_selectedMap->globalEventProgram,
        m_selectedMap->indoorDecorationBillboardSet,
        m_scriptBitmapDirectoryAssetPathsByPath,
        m_scriptBitmapPathByKey,
        m_scriptBitmapPixelsByKey
    );
    appendDecorationScriptBillboardTextures(
        assetFileSystem,
        m_selectedMap->localEventProgram,
        m_selectedMap->globalEventProgram,
        m_selectedMap->outdoorDecorationBillboardSet,
        m_scriptBitmapDirectoryAssetPathsByPath,
        m_scriptBitmapPathByKey,
        m_scriptBitmapPixelsByKey
    );
    timingLogger.stage("script textures appended");

    {
        EventRuntime eventRuntime(&m_houseTable, &m_npcDialogTable);
        const std::optional<MapDeltaData> &mapDeltaData = m_selectedMap->outdoorMapDeltaData
            ? m_selectedMap->outdoorMapDeltaData
            : m_selectedMap->indoorMapDeltaData;
        EventRuntimeState runtimeState = {};
        eventRuntime.initializeMapRuntimeState(mapDeltaData, runtimeState);

        // The gameplay registry, also for headless maps that load no sprite textures (rows from ensureDecorationRows).
        DecorationTable decorationTable;
        if (!decorationTable.loadRows(*m_mapAssetLoadSharedCache.decorationRows))
        {
            std::cerr << "Failed to parse gameplay decoration table (decoration numbers must increase)\n";
            return false;
        }

        // Entities naming a decoration the table does not have (a skipped number or past its end) are not drawn.
        const std::vector<UnresolvedMapDecoration> unresolvedDecorations = m_selectedMap->outdoorMapData
            ? unresolvedMapDecorations(decorationTable, m_selectedMap->outdoorMapData->entities)
            : m_selectedMap->indoorMapData
                ? unresolvedMapDecorations(decorationTable, m_selectedMap->indoorMapData->entities)
                : std::vector<UnresolvedMapDecoration>{};
        for (const UnresolvedMapDecoration &decoration : unresolvedDecorations)
        {
            std::cerr << "Map " << m_selectedMap->map.fileName << ": " << decoration.entityCount
                      << " entities (first '" << decoration.firstEntityName << "') place decoration_list_id "
                      << decoration.decorationId << " (decoration_data # " << decoration.decorationId + 1
                      << "), which the decoration table does not have; they are not drawn\n";
        }

        if (m_selectedMap->outdoorMapData)
        {
            initializeMapInteractiveDecorations(
                m_selectedMap->outdoorMapData->entities,
                decorationTable,
                runtimeState.decorVars,
                std::random_device{}());
        }
        else if (m_selectedMap->indoorMapData)
        {
            initializeMapInteractiveDecorations(
                m_selectedMap->indoorMapData->entities,
                decorationTable,
                runtimeState.decorVars,
                std::random_device{}());
        }
        runtimeState.mapFileName = m_selectedMap->map.fileName;
        m_selectedMap->eventRuntimeState = std::move(runtimeState);
    }
    timingLogger.stage("event runtime state built");

    if constexpr (VerboseMapLoadLogging)
    {
        std::cout << "Selected map:\n";
        std::cout << "  id=" << m_selectedMap->map.id << '\n';
        std::cout << "  name=" << m_selectedMap->map.name << '\n';
        std::cout << "  file=" << m_selectedMap->geometryPath << '\n';
        std::cout << "  size=" << m_selectedMap->geometrySize << " bytes\n";
        std::cout << "  environment=" << m_selectedMap->map.environmentName << '\n';
        std::cout << "  top_level_area=" << (m_selectedMap->map.isTopLevelArea ? "yes" : "no") << '\n';

        if (m_selectedMap->companionPath && m_selectedMap->companionSize)
        {
            std::cout << "  legacy_companion=" << *m_selectedMap->companionPath
                      << " (" << *m_selectedMap->companionSize << " bytes)\n";
        }

        if (m_selectedMap->scenePath && m_selectedMap->sceneSize)
        {
            std::cout << "  scene=" << *m_selectedMap->scenePath
                      << " (" << *m_selectedMap->sceneSize << " bytes)\n";
        }

        if (m_selectedMap->authoredCompanionSource == AuthoredCompanionSource::SceneYml)
        {
            std::cout << "  authored_source=scene_yml\n";
        }
        else if (m_selectedMap->authoredCompanionSource == AuthoredCompanionSource::LegacyCompanion)
        {
            std::cout << "  authored_source=legacy_companion\n";
        }

        if (m_selectedMap->localEventProgram)
        {
            std::cout << "  local_lua_events=" << m_selectedMap->localEventProgram->eventIds().size() << '\n';

            if (m_selectedMap->localEventProgram->luaSourceName())
            {
                std::cout << "  local_lua_source=" << *m_selectedMap->localEventProgram->luaSourceName() << '\n';
            }
        }

        if (m_selectedMap->globalEventProgram)
        {
            std::cout << "  global_lua_events=" << m_selectedMap->globalEventProgram->eventIds().size() << '\n';

            if (m_selectedMap->globalEventProgram->luaSourceName())
            {
                std::cout << "  global_lua_source=" << *m_selectedMap->globalEventProgram->luaSourceName() << '\n';
            }
        }

        if (m_selectedMap->eventRuntimeState)
        {
            std::cout << "  onload_local_events=" << m_selectedMap->eventRuntimeState->localOnLoadEventsExecuted << '\n';
            std::cout << "  onload_global_events=" << m_selectedMap->eventRuntimeState->globalOnLoadEventsExecuted << '\n';
            std::cout << "  onload_facet_overrides=" << m_selectedMap->eventRuntimeState->facetSetMasks.size() << '\n';
            std::cout << "  onload_mechanisms=" << m_selectedMap->eventRuntimeState->mechanisms.size() << '\n';
            std::cout << "  onload_texture_overrides=" << m_selectedMap->eventRuntimeState->textureOverrides.size() << '\n';
            std::cout << "  onload_light_overrides=" << m_selectedMap->eventRuntimeState->indoorLightsEnabled.size() << '\n';
            std::cout << "  onload_npc_topic_overrides="
                      << m_selectedMap->eventRuntimeState->npcTopicOverrides.size() << '\n';
            std::cout << "  onload_messages=" << m_selectedMap->eventRuntimeState->messages.size() << '\n';

            for (const std::string &message : m_selectedMap->eventRuntimeState->messages)
            {
                std::cout << "    message=" << message << '\n';
            }
        }

        if (m_selectedMap->outdoorMapData)
        {
            const OutdoorMapData &outdoorMapData = *m_selectedMap->outdoorMapData;
            size_t outdoorBModelVertexCount = 0;
            size_t outdoorBModelFaceCount = 0;

            for (const OutdoorBModel &bmodel : outdoorMapData.bmodels)
            {
                outdoorBModelVertexCount += bmodel.vertices.size();
                outdoorBModelFaceCount += bmodel.faces.size();
            }

            std::cout << "Outdoor terrain:\n";
            std::cout << "  version=" << outdoorMapData.version << '\n';
            std::cout << "  terrain=" << outdoorMapData.terrainSide
                      << "x" << outdoorMapData.terrainSide << '\n';
            std::cout << "  tile_size=" << OutdoorMapData::TerrainTileSize << '\n';
            std::cout << "  height_range_samples=" << outdoorMapData.minHeightSample
                      << ".." << outdoorMapData.maxHeightSample << '\n';
            std::cout << "  height_range_world="
                      << (outdoorMapData.minHeightSample * OutdoorMapData::TerrainHeightScale)
                      << ".." << (outdoorMapData.maxHeightSample * OutdoorMapData::TerrainHeightScale) << '\n';
            std::cout << "  unique_tiles=" << outdoorMapData.uniqueTileCount << '\n';
            std::cout << "  terrain_normals=" << outdoorMapData.terrainNormalCount << '\n';
            std::cout << "  bmodels=" << outdoorMapData.bmodelCount << '\n';
            std::cout << "  bmodel_vertices=" << outdoorBModelVertexCount << '\n';
            std::cout << "  bmodel_faces=" << outdoorBModelFaceCount << '\n';
            std::cout << "  entities=" << outdoorMapData.entityCount << '\n';
            std::cout << "  id_list=" << outdoorMapData.idListCount << '\n';
            std::cout << "  spawns=" << outdoorMapData.spawnCount << '\n';

            if (m_selectedMap->outdoorMapDeltaData)
            {
                std::cout << "Outdoor map delta:\n";
                std::cout << "  respawn_count=" << m_selectedMap->outdoorMapDeltaData->locationInfo.respawnCount << '\n';
                std::cout << "  last_respawn_day=" << m_selectedMap->outdoorMapDeltaData->locationInfo.lastRespawnDay << '\n';
                std::cout << "  reputation=" << m_selectedMap->outdoorMapDeltaData->locationInfo.reputation << '\n';
                std::cout << "  alert_status=" << m_selectedMap->outdoorMapDeltaData->locationInfo.alertStatus << '\n';
                std::cout << "  sprite_objects=" << m_selectedMap->outdoorMapDeltaData->spriteObjects.size() << '\n';
                std::cout << "  chests=" << m_selectedMap->outdoorMapDeltaData->chests.size() << '\n';

                for (size_t chestIndex = 0; chestIndex < m_selectedMap->outdoorMapDeltaData->chests.size(); ++chestIndex)
                {
                    const MapDeltaChest &chest = m_selectedMap->outdoorMapDeltaData->chests[chestIndex];
                    const ChestEntry *pChestEntry = m_chestTable.get(chest.chestTypeId);
                    std::cout << "    chest=" << chestIndex
                              << " type=" << chest.chestTypeId
                              << " flags=0x" << std::hex << chest.flags << std::dec
                              << " slots=" << countChestItemSlots(chest);

                    if (pChestEntry != nullptr)
                    {
                        std::cout << " name=" << pChestEntry->name
                                  << " size=" << static_cast<unsigned>(pChestEntry->width)
                                  << "x" << static_cast<unsigned>(pChestEntry->height)
                                  << " tex=" << pChestEntry->textureName
                                  << " grid=" << pChestEntry->gridOffsetX
                                  << "," << pChestEntry->gridOffsetY;
                    }

                    std::cout << '\n';
                }
            }
        }

        if (m_selectedMap->indoorMapData)
        {
            const IndoorMapData &indoorMapData = *m_selectedMap->indoorMapData;
            std::cout << "Indoor geometry:\n";
            std::cout << "  version=" << indoorMapData.version << '\n';
            std::cout << "  vertices=" << indoorMapData.vertices.size() << '\n';
            std::cout << "  faces=" << indoorMapData.faces.size() << '\n';
            std::cout << "  sectors=" << indoorMapData.sectorCount << '\n';
            std::cout << "  sprites=" << indoorMapData.spriteCount << '\n';
            std::cout << "  entities=" << indoorMapData.entities.size() << '\n';
            std::cout << "  lights=" << indoorMapData.lightCount << '\n';
            std::cout << "  spawns=" << indoorMapData.spawns.size() << '\n';

            if (m_selectedMap->indoorMapDeltaData)
            {
                std::cout << "Indoor map delta:\n";
                std::cout << "  respawn_count=" << m_selectedMap->indoorMapDeltaData->locationInfo.respawnCount << '\n';
                std::cout << "  last_respawn_day=" << m_selectedMap->indoorMapDeltaData->locationInfo.lastRespawnDay << '\n';
                std::cout << "  reputation=" << m_selectedMap->indoorMapDeltaData->locationInfo.reputation << '\n';
                std::cout << "  alert_status=" << m_selectedMap->indoorMapDeltaData->locationInfo.alertStatus << '\n';
                std::cout << "  sprite_objects=" << m_selectedMap->indoorMapDeltaData->spriteObjects.size() << '\n';
                std::cout << "  chests=" << m_selectedMap->indoorMapDeltaData->chests.size() << '\n';
                std::cout << "  door_slots=" << m_selectedMap->indoorMapDeltaData->doorSlotCount << '\n';
                std::cout << "  doors=" << m_selectedMap->indoorMapDeltaData->doors.size() << '\n';

                for (size_t chestIndex = 0; chestIndex < m_selectedMap->indoorMapDeltaData->chests.size(); ++chestIndex)
                {
                    const MapDeltaChest &chest = m_selectedMap->indoorMapDeltaData->chests[chestIndex];
                    const ChestEntry *pChestEntry = m_chestTable.get(chest.chestTypeId);
                    std::cout << "    chest=" << chestIndex
                              << " type=" << chest.chestTypeId
                              << " flags=0x" << std::hex << chest.flags << std::dec
                              << " slots=" << countChestItemSlots(chest);

                    if (pChestEntry != nullptr)
                    {
                        std::cout << " name=" << pChestEntry->name
                                  << " size=" << static_cast<unsigned>(pChestEntry->width)
                                  << "x" << static_cast<unsigned>(pChestEntry->height)
                                  << " tex=" << pChestEntry->textureName
                                  << " grid=" << pChestEntry->gridOffsetX
                                  << "," << pChestEntry->gridOffsetY;
                    }

                    std::cout << '\n';
                }
                logIndoorDoors(indoorMapData, *m_selectedMap->indoorMapDeltaData);
            }
        }
    }

    timingLogger.stage("selected map data load complete");
    return true;
}

const WeatherRules &GameDataLoader::weatherRules(const Engine::AssetFileSystem &assetFileSystem)
{
    if (!m_weatherRules)
    {
        m_weatherRules.emplace();
        const std::optional<std::string> text = assetFileSystem.readTextFile(WeatherRulesPath);
        std::string errorMessage = text ? std::string() : std::string("file not found");

        if (!text || !m_weatherRules->loadFromYaml(*text, errorMessage))
        {
            std::cerr << "Cannot load " << WeatherRulesPath << ": " << errorMessage << '\n';
        }

        // The mounted worlds' own maps and flake looks (worlds/<id>/rendering/weather/weather.yml), if any.
        const std::vector<WorldManifest> *pManifests = mountedWorldManifests(assetFileSystem);

        for (size_t index = 0; pManifests != nullptr && index < pManifests->size(); ++index)
        {
            const std::string path = "worlds/" + (*pManifests)[index].id + "/rendering/weather/weather.yml";

            if (!assetFileSystem.exists(path))
            {
                continue;
            }

            const std::optional<std::string> worldText = assetFileSystem.readTextFile(path);
            errorMessage = worldText ? std::string() : std::string("cannot read");

            if (!worldText || !m_weatherRules->appendWorldYaml(*worldText, errorMessage))
            {
                std::cerr << "Cannot load " << path << ": " << errorMessage << '\n';
            }
        }
    }

    return *m_weatherRules;
}

std::shared_ptr<const WeatherMapChances> GameDataLoader::heldClockEntry(
    const Engine::AssetFileSystem &assetFileSystem, const std::string &mapFileName)
{
    const WeatherMapChances *pEntry = findWeatherMapEntry(weatherRules(assetFileSystem), mapFileName);
    return pEntry != nullptr && weatherEntryHoldsClock(*pEntry) ? std::make_shared<const WeatherMapChances>(*pEntry)
                                                                : nullptr;
}

void GameDataLoader::applyOpenSkyWeatherToSelectedMap(const Engine::AssetFileSystem &assetFileSystem)
{
    if (!m_selectedMap || !m_selectedMap->indoorMapData)
    {
        return;
    }

    const IndoorOpenSky &sky = m_selectedMap->indoorMapData->openSky;

    if (!sky.enabled || (!sky.weatherRain && !sky.weatherSnow))
    {
        return;
    }

    OutdoorWeatherProfile profile = {};
    profile.weatherRules = weatherRules(assetFileSystem);
    profile.weatherMap = resolveWeatherMapSettings(profile.weatherRules, static_cast<uint32_t>(m_selectedMap->map.id),
        m_selectedMap->map.fileName, sky.weatherRain, sky.weatherSnow);
    m_selectedMap->outdoorWeatherProfile = std::move(profile);
}

void GameDataLoader::applyMergedContinentSettingsToSelectedMap(const Engine::AssetFileSystem &assetFileSystem)
{
    if (!m_selectedMap || !m_selectedMap->outdoorMapData || !m_selectedMap->outdoorMapDeltaData)
    {
        return;
    }

    if (m_selectedMap->outdoorWeatherProfile)
    {
        m_selectedMap->outdoorWeatherProfile->weatherRules = weatherRules(assetFileSystem);
        // weather.yml alone decides ash; rain and snow need a bolster_maps.txt row (below).
        m_selectedMap->outdoorWeatherProfile->weatherMap = resolveWeatherMapSettings(
            m_selectedMap->outdoorWeatherProfile->weatherRules, static_cast<uint32_t>(m_selectedMap->map.id),
            m_selectedMap->map.fileName, false, false, m_selectedMap->outdoorWeatherProfile->sceneAshChancePercent);
    }

    const MergedBolsterMapEntry *pBolsterMap =
        m_mergedBolsterMapTable.findById(static_cast<uint32_t>(m_selectedMap->map.id));

    if (pBolsterMap == nullptr || pBolsterMap->continent == 0)
    {
        return;
    }

    const MergedContinentSettingEntry *pContinentSetting =
        m_mergedContinentSettingTable.findById(pBolsterMap->continent);

    if (pContinentSetting == nullptr)
    {
        return;
    }

    if (!m_knownSkyNames)
    {
        m_knownSkyNames = buildKnownSkyNameSet(assetFileSystem);
    }

    auto resolveMergedSkyTextureNameCached =
        [this](const std::string &textureName) -> std::string
        {
            const std::string cacheKey = m_activeWorldId + "|" + normalizedTableTextureName(textureName);
            const auto cachedNameIt = m_resolvedMergedSkyTextureNameByKey.find(cacheKey);

            if (cachedNameIt != m_resolvedMergedSkyTextureNameByKey.end())
            {
                return cachedNameIt->second;
            }

            const std::string resolvedName = resolveMergedSkyTextureName(*m_knownSkyNames, m_activeWorldId, textureName);
            m_resolvedMergedSkyTextureNameByKey[cacheKey] = resolvedName;
            return resolvedName;
        };

    OutdoorWeatherProfile profile = m_selectedMap->outdoorWeatherProfile.value_or(OutdoorWeatherProfile{});
    profile.mergedWeatherConfigured = true;
    profile.mergedMapId = static_cast<uint32_t>(m_selectedMap->map.id);
    profile.mergedWeatherEnabled = pBolsterMap->weather;
    profile.weatherRules = weatherRules(assetFileSystem);
    profile.weatherMap = resolveWeatherMapSettings(profile.weatherRules, profile.mergedMapId,
        m_selectedMap->map.fileName, pBolsterMap->weather && pBolsterMap->rain,
        pBolsterMap->weather && pBolsterMap->snow, profile.sceneAshChancePercent);
    profile.mergedCustomSkyTextureName = resolveMergedSkyTextureNameCached(pBolsterMap->customSky);
    profile.mergedSkyTextureNames.clear();

    for (const std::string &skyTextureName : pContinentSetting->skies)
    {
        const std::string resolvedSkyTextureName = resolveMergedSkyTextureNameCached(skyTextureName);

        if (!resolvedSkyTextureName.empty())
        {
            profile.mergedSkyTextureNames.push_back(resolvedSkyTextureName);
        }
    }

    const std::string initialSkyTextureName = !profile.mergedCustomSkyTextureName.empty()
        ? profile.mergedCustomSkyTextureName
        : (!profile.mergedSkyTextureNames.empty() ? profile.mergedSkyTextureNames.front() : std::string{});

    if (!initialSkyTextureName.empty())
    {
        m_selectedMap->outdoorMapData->skyTexture = initialSkyTextureName;
        m_selectedMap->outdoorMapDeltaData->locationTime.skyTextureName = initialSkyTextureName;
    }

    m_selectedMap->outdoorWeatherProfile = std::move(profile);
}
}
