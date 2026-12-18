#include "game/data/GameDataLoader.h"
#include "game/data/MapScriptSources.h"
#include "game/render/SkyPresets.h"

#include "game/arcomage/ArcomageLoader.h"
#include "engine/ImageAssetLoader.h"
#include "engine/TextTable.h"
#include "game/FaceEnums.h"
#include "game/content/ContentManifest.h"
#include "game/content/ContentTableComposer.h"
#include "game/content/WorldDecorations.h"
#include "game/events/EventRuntime.h"
#include "game/gameplay/InteractiveDecorationRules.h"
#include "game/maps/ActorModelManifest.h"
#include "game/maps/MapBackFaceCulling.h"
#include "game/maps/MapIdentity.h"
#include "game/party/SpellSchool.h"
#include "game/rules/GameRules.h"
#include "game/rules/MonsterRules.h"
#include "game/rules/maw/MawNpcPresence.h"
#include "game/StringUtils.h"

#include <algorithm>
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
#include <string>
#include <string_view>
#include <unordered_set>
#include <vector>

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

const std::shared_ptr<const ActorModelManifest> &GameDataLoader::actorModelManifest() const
{
    return m_pActorModelManifest;
}

bool GameDataLoader::ensureActorModelManifest(const Engine::AssetFileSystem &assetFileSystem)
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
    if (!pManifest->load(assetFileSystem, paths, activePath, m_monsterTable, error))
    {
        std::cerr << "Actor model manifest failed to load: " << error << '\n';
        m_pActorModelManifest.reset();
        m_monsterTable.setActorModels(nullptr);
        return false;
    }
    m_pActorModelManifest = std::move(pManifest);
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
    bool loadInitialMap)
{
    m_activeWorldId = normalizeWorldId(assetFileSystem.getActiveWorldId());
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

    if (!loadLayers(assetFileSystem) || !loadClassRegistry(assetFileSystem))
    {
        return false;
    }

    if (!loadMapStats(assetFileSystem))
    {
        return false;
    }

    if (!loadMonsterTable(assetFileSystem))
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

    if (!loadSpellTable(assetFileSystem) || !loadActorProfiles(assetFileSystem))
    {
        return false;
    }

    if (!loadItemTable(assetFileSystem))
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

    if (!loadNpcDialogTable(assetFileSystem))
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

    if (!loadCharacterDollTable(assetFileSystem))
    {
        return false;
    }

    m_npcDialogTable.resolveSpecialTopics(m_rosterTable);

    if (!loadMergedBaseTables(assetFileSystem))
    {
        return false;
    }

    if (!applyMergedRuntimeTables())
    {
        return false;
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

    if (!loadMapEntranceTable(assetFileSystem) || !loadTrainerDirectory(assetFileSystem))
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
        return nullptr;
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
        || !appendWorldTableRows(assetFileSystem, "map_stats", MapStatsIdColumn, rows, MapStatsWorldIdColumn)
        || !m_mapStats.loadFromRows(rows, DefaultWorldId))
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

    if (!m_mapStats.applyWorldOwnership(worldMapFiles))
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

        if (!appendWorldMapKeyedTableRows(assetFileSystem, "map_navigation", 0, navigationRows)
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

bool GameDataLoader::loadActorProfiles(const Engine::AssetFileSystem &assetFileSystem)
{
    m_monsterTable.clearActorProfiles();
    std::vector<WorldManifest> worlds;
    std::string error;
    if (!loadMountedWorldManifests(assetFileSystem, worlds, error))
    {
        std::cerr << "Failed to resolve actor profiles: " << error << '\n';
        return false;
    }
    for (const WorldManifest &world : worlds)
    {
        if (world.actorProfilesPath.empty())
        {
            continue;
        }
        const std::string path = "worlds/" + world.id + "/" + world.actorProfilesPath;
        const std::optional<std::string> text = assetFileSystem.readTextFile(path);
        if (!text || !m_monsterTable.loadActorProfiles(*text, world.id, m_spellTable, error))
        {
            std::cerr << "Failed to load " << path << ": " << error << '\n';
            return false;
        }
    }
    return true;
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

    if (!composeMonsterRows("monster_data", baseMonsterDataRows, monsterDataRows)
        || !composeMonsterRows("monster_descriptors", baseMonsterDescriptorRows, monsterDescriptorRows))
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

    if (!loadTextTableRows(assetFileSystem, monsterDeathDropPath, monsterDeathDropRows))
    {
        return false;
    }

    if (!m_monsterTable.loadDeathDropsFromRows(monsterDeathDropRows))
    {
        std::cerr << "Failed to parse monster death drops: " << monsterDeathDropPath << '\n';
        return false;
    }

    std::vector<std::vector<std::string>> placedMonsterRows;

    const std::string placeMonPath = engineEnglishDataTablePath("place_mon.txt");

    // A world adds its placed monsters' own names (the `place_mon` contribution, id domain `placed_monster_names`).
    if (!loadTextTableRows(assetFileSystem, placeMonPath, placedMonsterRows)
        || !appendWorldTableRows(assetFileSystem, "place_mon", 0, placedMonsterRows))
    {
        return false;
    }

    if (!m_monsterTable.loadUniqueNamesFromRows(placedMonsterRows))
    {
        std::cerr << "Failed to parse placed monster names: " << placeMonPath << '\n';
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

    const auto loadAddOns = [&](const std::string &root, const std::string &owner,
                                const ContentIdRangeDefinition *pMonsterRange)
    {
        for (const char *pFileName : {"relations.yml", "shields.yml", "modifiers.yml"})
        {
            const std::string addOnPath = root + pFileName;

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

            const std::string fileName = pFileName;
            const bool loaded = fileName == "relations.yml"
                ? m_monsterTable.relationAddOns().loadWorldYaml(
                    *text, owner, pMonsterRange->begin, pMonsterRange->end, addOnError)
                : fileName == "shields.yml"
                ? m_monsterTable.shields().loadWorldYaml(
                    *text, owner, pMonsterRange->begin, pMonsterRange->end, addOnError)
                : m_monsterTable.modifiers().loadWorldYaml(
                    *text, owner, pMonsterRange->begin, pMonsterRange->end, addOnError);

            if (!loaded)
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
        || !appendWorldTableRows(assetFileSystem, "house_data", 0, rows))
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
        if (!appendWorldTableRows(assetFileSystem, "house_animations", 0, animationRows))
        {
            return false;
        }

        std::vector<std::vector<std::string>> movieRows;

        if (loadTextTableRows(assetFileSystem, dataTablePath("house_movies.txt"), movieRows))
        {
            if (!appendWorldTableRows(assetFileSystem, "house_movies", 0, movieRows))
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
        || !appendWorldTableRows(assetFileSystem, "npc_greet", 0, greetingRows))
    {
        return false;
    }

    std::vector<std::vector<std::string>> textRows;

    if (!loadFirstTextTableRows(
            assetFileSystem,
            {engineDataTablePath("npc_topic_text.txt")},
            textRows)
        || !appendWorldTableRows(assetFileSystem, "npc_topic_text", 0, textRows))
    {
        return false;
    }

    std::vector<std::vector<std::string>> topicRows;

    if (!loadFirstTextTableRows(
            assetFileSystem,
            {engineDataTablePath("npc_topic.txt")},
            topicRows)
        || !appendWorldTableRows(assetFileSystem, "npc_topic", 0, topicRows))
    {
        return false;
    }

    std::vector<std::vector<std::string>> npcRows;

    if (!loadFirstTextTableRows(
            assetFileSystem,
            {engineDataTablePath("npc.txt")},
            npcRows)
        || !appendWorldTableRows(assetFileSystem, "npc", 0, npcRows))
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
        || !appendWorldTableRows(assetFileSystem, "awards", 0, awardRows))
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

    if (!appendWorldTableRows(assetFileSystem, "quests", 0, questRows))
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
        || !appendWorldTableRows(assetFileSystem, "autonote", 0, autonoteRows))
    {
        std::cerr << "Failed to read journal autonote table\n";
        return false;
    }

    if (!m_journalQuestTable.loadFromRows(questRows))
    {
        std::cerr << "Failed to parse journal quest table\n";
        return false;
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
        || !appendWorldTableRows(assetFileSystem, "roster", 0, rows))
    {
        return false;
    }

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

    if (!m_readableScrollTable.loadFromRows(rows))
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
    if (!appendWorldTableRows(assetFileSystem, "trans", 0, rows))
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

            if (!table.loadFromRows(rows))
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

            if (!appendWorldTableRows(assetFileSystem, pContributionName, contributionIdColumn, rows))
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
                || !appendWorldMapKeyedTableRows(assetFileSystem, pContributionName, 0, rows))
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
        && loadBaseTable(
            "house_rules.txt",
            m_mergedHouseRuleTable,
            "House rules.txt")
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

bool GameDataLoader::loadRulesetData(const Engine::AssetFileSystem &assetFileSystem)
{
    m_mawMapLevels.reset();
    m_mawItemData.reset();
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

    const std::string path = rulesetPackageRoot(m_activeRuleset.id) + "data/map_levels.yml";
    const std::optional<std::string> text = assetFileSystem.readTextFile(path);
    MawMapLevels mapLevels;
    std::string error;

    if (!text || !mapLevels.loadFromYaml(*text, error))
    {
        std::cerr << "Failed to load " << path << (error.empty() ? "" : ": " + error) << '\n';
        return false;
    }

    const std::string itemPath = rulesetPackageRoot(m_activeRuleset.id) + "data/items.yml";
    const std::optional<std::string> itemText = assetFileSystem.readTextFile(itemPath);
    MawItemData itemData;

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
        const std::string worldRoot = rulesetPackageRoot(m_activeRuleset.id) + "worlds/" + manifest.id + "/";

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

    if (!loadRulesetMm9DialogueRows(assetFileSystem))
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

std::string GameDataLoader::ruleWorldId(const std::string &worldId) const
{
    const auto found = m_ruleWorldIds.find(normalizeWorldId(worldId));
    return found != m_ruleWorldIds.end() ? found->second : worldId;
}

const std::unordered_map<std::string, std::string> &GameDataLoader::ruleWorldIds() const
{
    return m_ruleWorldIds;
}

bool GameDataLoader::applyMergedRuntimeTables()
{
    if (!m_classSkillTable.applyRaceSkillOverrides(m_mergedRaceSkillTable))
    {
        std::cerr << "Failed to apply merged race skill rules.\n";
        return false;
    }

    if (!m_mapStats.applyMergedBolsterMaps(m_mergedBolsterMapTable))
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

    m_houseTable.applyMapWorlds(m_mapStats, [this](const std::string &worldId) { return ruleWorldId(worldId); });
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

    if (!m_objectTable.loadRows(objectRows))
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

    if (!m_monsterProjectileTable.loadFromRows(rows))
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

    if (!loadTextTableRows(assetFileSystem, spellsPath, rows))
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

    if (!m_itemTable.load(assetFileSystem, itemRows, randomItemRows))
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
            || !m_itemTable.loadVisualRows(visualRows, error))
        {
            std::cerr << "Failed to load item visuals: " << itemVisualsPath << ": " << error << '\n';
            return false;
        }
    }

    std::vector<KeyedTableContributionRows> itemEffectContributions;
    std::vector<std::vector<std::string>> itemSetRows;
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

    if (!composeKeyedAppendTableRows({}, itemEffectContributions, itemEffectRows, compositionError))
    {
        std::cerr << "Failed to compose item effect table: " << compositionError << '\n';
        return false;
    }

    if (!m_itemTable.loadContentEffectRows(itemEffectRows, compositionError)
        || !m_itemTable.loadItemSetRows(itemSetRows, compositionError)
        || !m_itemTable.loadWorkshopModRows(workshopModRows, compositionError)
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

    // A world that plays as one of MM6-MM8 (world.yml sourceGame: Amber Island's mm7, a world of its own built on that
    // game) takes the game's item gates, and its houses and skies follow the game (ruleWorldId).
    m_ruleWorldIds.clear();

    for (const WorldManifest &manifest : mountedWorlds)
    {
        const std::string game = normalizeWorldId(manifest.sourceGame);

        if (game != manifest.id && (game == "mm6" || game == "mm7" || game == "mm8"))
        {
            m_ruleWorldIds[manifest.id] = game;
            m_itemTable.shareWorldGates(manifest.id, game);
        }
    }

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

    // A world whose items join another pool (world.yml lootPool: engine, a mod's items in mm7) keeps that pool.
    std::unordered_map<std::string, std::string> worldLootPools;

    for (const WorldManifest &manifest : mountedWorlds)
    {
        if (!manifest.lootPool.empty())
        {
            worldLootPools[manifest.id] = manifest.lootPool;
        }
    }

    m_itemTable.setWorldLootPools(std::move(worldLootPools));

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

    m_itemTable.setGroundModels(groundModels);
    return true;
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

    // The active ruleset and the named mods may edit the decoration table as any other engine table.
    if (!applyActiveRulesetTable(assetFileSystem, engineDataTablePath("decoration_data.txt"), rows))
    {
        return false;
    }

    sortDecorationRowsByNumber(rows);
    m_mapAssetLoadSharedCache.decorationRows = std::move(rows);
    return true;
}

bool GameDataLoader::loadSelectedMap(
    const Engine::AssetFileSystem &assetFileSystem,
    int mapId,
    MapLoadPurpose mapLoadPurpose,
    const MapLoadProgressPump &progressPump,
    uint8_t doomfallDensity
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
        boundGameRules().monsters.enterMap(*selectedMap, m_monsterTable);
        m_selectedMapRulesVariant = boundGameRules().monsters.mapAssetVariant(selectedMap->fileName);
    }

    GameDataLoadTimingLogger timingLogger(selectedMap->fileName, "game_data_loader");
    if (!ensureActorModelManifest(assetFileSystem))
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
            .actorNpcNames = {&m_npcDialogTable, &m_mergedNpcProfessionTable}},
        progressPump,
        &m_mapAssetLoadSharedCache,
        m_pActorModelManifest);
    m_mapAssetLoadSharedCache.trimBitmapData();

    if (!loadedMap)
    {
        std::cerr << "Failed to load initial map asset for " << selectedMap->fileName << '\n';
        return false;
    }
    timingLogger.stage("map assets loaded");

    for (const MapDeltaData *pDelta : {
        loadedMap->indoorMapDeltaData ? &*loadedMap->indoorMapDeltaData : nullptr,
        loadedMap->outdoorMapDeltaData ? &*loadedMap->outdoorMapDeltaData : nullptr})
    {
        if (pDelta == nullptr)
        {
            continue;
        }
        for (const MapDeltaActor &actor : pDelta->actors)
        {
            const int16_t monsterId = actor.monsterInfoId > 0 ? actor.monsterInfoId : actor.monsterId;
            if (!actor.actorProfile.empty() && m_monsterTable.findStatsById(monsterId, actor.actorProfile) == nullptr)
            {
                std::cerr << selectedMap->fileName << ": unknown or incompatible actor profile "
                          << actor.actorProfile << '\n';
                return false;
            }
        }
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
            applyBackFaceCulling(*m_selectedMap->outdoorMapData, culling);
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
    const std::vector<std::filesystem::path> localLuaSidecarCandidates =
        buildLuaScriptSidecarPathCandidates(
            localScriptBaseName,
            assetFileSystem.resolvePhysicalPath(m_selectedMap->geometryPath),
            m_selectedMap->scenePath ? assetFileSystem.resolvePhysicalPath(*m_selectedMap->scenePath) : std::nullopt);
    timingLogger.stage("lua support sources resolved");

    {
        std::string resolvedLuaPath;
        std::optional<std::string> luaSource =
            readFirstExistingPhysicalText(localLuaSidecarCandidates, resolvedLuaPath);

        if (!luaSource)
        {
            luaSource = readFirstExistingText(
                assetFileSystem,
                buildLuaScriptPathCandidates(localScriptBaseName, false),
                resolvedLuaPath
            );
        }

        if (luaSource)
        {
            std::string error;
            const std::string mapLuaSource = appendLuaScriptOverlays(
                assetFileSystem,
                localScriptBaseName,
                activeRulesetRoot(),
                *luaSource,
                resolvedLuaPath,
                activeScenarioRoot());
            const std::string combinedLuaSource =
                prependLuaSupport(supportLuaSource, worldCommonLuaSource, mapLuaSource);
            std::optional<ScriptedEventProgram> program = ScriptedEventProgram::loadFromLuaText(
                combinedLuaSource,
                "@" + resolvedLuaPath,
                ScriptedEventScope::Map,
                error);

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
                    activeScenarioRoot());
            // The common scripts of the worlds that serve every map's global scripts (world.yml globalCommon), after
            // the map's own world's.
            std::optional<std::string> globalCommonLuaSource = worldCommonLuaSource;

            if (const std::vector<WorldManifest> *pWorlds = mountedWorldManifests(assetFileSystem))
            {
                for (const WorldManifest &world : *pWorlds)
                {
                    if (!world.globalCommon || world.id == normalizeWorldId(selectedMap->worldId))
                    {
                        continue;
                    }

                    std::string resolvedCommonPath;

                    if (const std::optional<std::string> commonSource = readExistingTexts(
                            assetFileSystem,
                            buildLuaWorldCommonPathCandidates(assetFileSystem, world.id),
                            resolvedCommonPath))
                    {
                        globalCommonLuaSource = globalCommonLuaSource.value_or("") + "\n\n" + *commonSource;
                        resolvedLuaPath += " + " + resolvedCommonPath;
                    }
                }
            }

            const std::string combinedLuaSource =
                prependLuaSupport(supportLuaSource, globalCommonLuaSource, globalLuaSource);
            std::optional<ScriptedEventProgram> program = ScriptedEventProgram::loadFromLuaText(
                combinedLuaSource,
                "@" + resolvedLuaPath,
                ScriptedEventScope::Global,
                error);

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

            const std::string resolvedName = resolveMergedSkyTextureName(*m_knownSkyNames, ruleWorldId(m_activeWorldId), textureName);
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
