#include "game/maps/BackFaceCullingExport.h"

#include "engine/AssetFileSystem.h"
#include "game/FaceEnums.h"
#include "game/data/GameDataLoader.h"
#include "game/indoor/IndoorMapData.h"
#include "game/maps/MapBackFaceCulling.h"
#include "game/maps/MapIdentity.h"
#include "game/outdoor/OutdoorMapData.h"

#include <algorithm>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <unordered_map>

namespace OpenYAMM::Game
{
namespace
{
void writeJsonString(std::ostream &out, const std::string &text)
{
    out << '"';
    for (char character : text)
    {
        if (character == '"' || character == '\\')
        {
            out << '\\';
        }
        out << character;
    }
    out << '"';
}

std::unordered_map<std::string, const OutdoorBitmapTexture *> texturesByName(
    const std::vector<OutdoorBitmapTexture> &textures)
{
    std::unordered_map<std::string, const OutdoorBitmapTexture *> result;
    for (const OutdoorBitmapTexture &texture : textures)
    {
        std::string name = texture.textureName;
        std::transform(name.begin(), name.end(), name.begin(), [](unsigned char c) { return char(std::tolower(c)); });
        result.emplace(name, &texture);
    }
    return result;
}

const OutdoorBitmapTexture *findTexture(const std::unordered_map<std::string, const OutdoorBitmapTexture *> &textures,
    std::string name)
{
    std::transform(name.begin(), name.end(), name.begin(), [](unsigned char c) { return char(std::tolower(c)); });
    const auto found = textures.find(name);
    return found != textures.end() ? found->second : nullptr;
}

bool seeThroughTexture(const std::unordered_map<std::string, const OutdoorBitmapTexture *> &textures,
    const std::string &name)
{
    const OutdoorBitmapTexture *pTexture = findTexture(textures, name);
    return pTexture != nullptr && pTexture->hasTransparentPixels;
}

// Drawn by the liquid renderer, never culled.
bool liquidTexture(const std::unordered_map<std::string, const OutdoorBitmapTexture *> &textures,
    const std::string &name)
{
    const OutdoorBitmapTexture *pTexture = findTexture(textures, name);
    return pTexture != nullptr && pTexture->waterColorAbgr != 0;
}

void writeFace(std::ostream &out, const BackFaceCullingFace &face, uint8_t twin, uint8_t culled)
{
    out << "\"eligible\": " << (face.eligible ? "true" : "false") << ", \"twin\": " << (twin ? "true" : "false")
        << ", \"culled_original\": " << (culled ? "true" : "false") << ", \"points\": [";
    for (size_t corner = 0; corner < face.points.size(); ++corner)
    {
        out << (corner == 0 ? "" : ", ") << "[" << face.points[corner][0] << ", " << face.points[corner][1] << ", "
            << face.points[corner][2] << "]";
    }
    out << "]";
}
}

namespace
{
int exportMap(const Engine::AssetFileSystem &assetFileSystem, GameDataLoader &gameDataLoader,
    const std::string &mapFileName, const std::filesystem::path &outputPath);
}

int exportBackFaceCulling(
    const Engine::ApplicationConfig &config,
    const std::filesystem::path &basePath,
    const std::string &mapFileName,
    const std::filesystem::path &outputPath)
{
    Engine::AssetFileSystem assetFileSystem;
    if (!assetFileSystem.initialize(basePath, config.assetRoot, config.assetScaleTier, config.assetScaleProfile,
            config.activeWorldId))
    {
        std::cerr << "Face culling export failed: could not initialize asset file system\n";
        return 1;
    }
    GameDataLoader gameDataLoader;
    if (!gameDataLoader.loadForHeadlessGameplay(assetFileSystem))
    {
        std::cerr << "Face culling export failed: could not load the game data\n";
        return 1;
    }
    // @list: one "<map> <output>" pair per line, all from one load of the game data.
    if (!mapFileName.empty() && mapFileName.front() == '@')
    {
        std::ifstream list(mapFileName.substr(1));
        std::string listedMap;
        std::string listedOutput;
        int failures = 0;
        while (list >> listedMap >> listedOutput)
        {
            failures += exportMap(assetFileSystem, gameDataLoader, listedMap, listedOutput) != 0 ? 1 : 0;
        }
        return failures == 0 ? 0 : 1;
    }
    return exportMap(assetFileSystem, gameDataLoader, mapFileName, outputPath);
}

namespace
{
int exportMap(const Engine::AssetFileSystem &assetFileSystem, GameDataLoader &gameDataLoader,
    const std::string &mapFileName, const std::filesystem::path &outputPath)
{
    if (!gameDataLoader.loadMapByFileName(assetFileSystem, mapFileName))
    {
        std::cerr << "Face culling export failed: could not load map \"" << mapFileName << "\"\n";
        return 1;
    }
    const std::optional<MapAssetInfo> &map = gameDataLoader.getSelectedMap();
    if (!map || (!map->outdoorMapData && !map->indoorMapData))
    {
        std::cerr << "Face culling export failed: no map data\n";
        return 1;
    }
    BackFaceCulling worldMode = BackFaceCulling::Off;
    if (const std::vector<WorldManifest> *pWorlds = gameDataLoader.loadedWorldManifests())
    {
        for (const WorldManifest &world : *pWorlds)
        {
            if (world.id == normalizeWorldId(map->map.worldId))
            {
                worldMode = map->outdoorMapData ? world.backFaceCullingOutdoor.value_or(world.backFaceCulling)
                                                : world.backFaceCulling;
            }
        }
    }

    std::ofstream out(outputPath);
    out << std::setprecision(9);
    out << "{\"map\": ";
    writeJsonString(out, map->map.fileName);
    out << ", \"world\": ";
    writeJsonString(out, map->map.worldId);
    out << ", \"world_mode\": \"" << backFaceCullingName(worldMode) << "\", \"kind\": \""
        << (map->outdoorMapData ? "outdoor" : "indoor") << "\"";

    std::vector<BackFaceCullingFace> faces;
    if (map->outdoorMapData)
    {
        const OutdoorMapData &mapData = *map->outdoorMapData;
        faces = backFaceCullingFaces(mapData);
        const std::vector<uint8_t> twins = findBackToBackTwins(faces);
        const std::vector<uint8_t> culled = backCulledFaces(BackFaceCulling::Original, faces);
        const auto textures = texturesByName(map->outdoorBModelTextureSet
            ? map->outdoorBModelTextureSet->textures : std::vector<OutdoorBitmapTexture>());
        out << ", \"terrain_side\": " << mapData.terrainSide << ", \"no_terrain\": "
            << (mapData.noTerrain ? "true" : "false") << ",\n \"heights\": [";
        for (size_t index = 0; index < mapData.heightMap.size(); ++index)
        {
            out << (index == 0 ? "" : ",") << int(mapData.heightMap[index]);
        }
        out << "],\n \"faces\": [";
        size_t faceId = 0;
        for (size_t modelIndex = 0; modelIndex < mapData.bmodels.size(); ++modelIndex)
        {
            const OutdoorBModel &model = mapData.bmodels[modelIndex];
            for (size_t faceIndex = 0; faceIndex < model.faces.size(); ++faceIndex, ++faceId)
            {
                const OutdoorBModelFace &face = model.faces[faceIndex];
                out << (faceId == 0 ? "" : ",") << "\n  {\"id\": " << faceId << ", \"model\": " << modelIndex
                    << ", \"model_name\": ";
                writeJsonString(out, model.name);
                out << ", \"face\": " << faceIndex << ", \"texture\": ";
                writeJsonString(out, face.textureName);
                out << ", \"attributes\": " << face.attributes << ", \"translucent\": "
                    << (face.translucent ? "true" : "false") << ", \"see_through\": "
                    << (seeThroughTexture(textures, face.textureName) ? "true" : "false")
                    << ", \"liquid\": " << (liquidTexture(textures, face.textureName) ? "true" : "false")
                    << ", \"plane_normal\": [" << face.planeNormalX << ", " << face.planeNormalY << ", "
                    << face.planeNormalZ << "], \"back_culled\": " << (face.backCulled ? "true" : "false") << ", ";
                writeFace(out, faces[faceId], twins[faceId], culled[faceId]);
                out << "}";
            }
        }
    }
    else
    {
        const IndoorMapData &mapData = *map->indoorMapData;
        faces = backFaceCullingFaces(mapData);
        const std::vector<uint8_t> twins = findBackToBackTwins(faces);
        const std::vector<uint8_t> culled = backCulledFaces(BackFaceCulling::Original, faces);
        const auto textures = texturesByName(map->indoorTextureSet
            ? map->indoorTextureSet->textures : std::vector<OutdoorBitmapTexture>());
        out << ",\n \"faces\": [";
        for (size_t faceIndex = 0; faceIndex < mapData.faces.size(); ++faceIndex)
        {
            const IndoorFace &face = mapData.faces[faceIndex];
            std::string textureName = face.textureName;
            std::transform(textureName.begin(), textureName.end(), textureName.begin(),
                [](unsigned char c) { return char(std::tolower(c)); });
            const bool terrain = mapData.terrain
                && std::binary_search(mapData.terrain->textureNames.begin(), mapData.terrain->textureNames.end(),
                    textureName)
                && !std::binary_search(mapData.terrain->excludedFaces.begin(), mapData.terrain->excludedFaces.end(),
                    uint32_t(faceIndex));
            out << (faceIndex == 0 ? "" : ",") << "\n  {\"id\": " << faceIndex << ", \"sector\": "
                << face.roomNumber << ", \"back_sector\": " << face.roomBehindNumber << ", \"texture\": ";
            writeJsonString(out, face.textureName);
            out << ", \"attributes\": " << face.attributes << ", \"portal\": " << (face.isPortal ? "true" : "false")
                << ", \"translucent\": " << (findIndoorFaceTranslucency(mapData, faceIndex) ? "true" : "false")
                << ", \"terrain\": " << (terrain ? "true" : "false") << ", \"liquid\": "
                << (liquidTexture(textures, face.textureName) ? "true" : "false") << ", \"see_through\": "
                << (seeThroughTexture(textures, face.textureName) && !isIndoorFaceOpaque(mapData, faceIndex)
                    ? "true" : "false")
                << ", \"plane_normal\": ";
            if (face.planeNormal)
            {
                out << "[" << (*face.planeNormal)[0] << ", " << (*face.planeNormal)[1] << ", "
                    << (*face.planeNormal)[2] << "]";
            }
            else
            {
                out << "null";
            }
            out << ", \"back_culled\": " << (face.backCulled ? "true" : "false") << ", ";
            writeFace(out, faces[faceIndex], twins[faceIndex], culled[faceIndex]);
            out << "}";
        }
    }
    out << "\n]}\n";
    if (!out)
    {
        std::cerr << "Face culling export failed: cannot write " << outputPath << '\n';
        return 1;
    }
    std::cout << "Exported " << faces.size() << " faces of " << map->map.fileName << " to " << outputPath << '\n';
    return 0;
}
}
}
