#pragma once

#include "game/maps/MapRuntimeRestrictions.h"
#include "game/maps/MapDeltaData.h"
#include "game/maps/MapItemSourceData.h"
#include "game/maps/OutdoorSceneProfile.h"
#include "game/outdoor/OutdoorMapData.h"
#include "game/outdoor/OutdoorWeatherProfile.h"
#include "game/render/Mist.h"
#include "game/tables/SurfaceAnimation.h"

#include <array>
#include <cstddef>
#include <cstdint>
#include <optional>
#include <string>
#include <utility>
#include <vector>

namespace OpenYAMM::Game
{
struct OutdoorSceneEnvironment
{
    struct Flags
    {
        bool foggy = false;
        bool raining = false;
        bool snowing = false;
        bool underwater = false;
        bool noTerrain = false;
        bool alwaysDark = false;
        bool alwaysLight = false;
        bool alwaysFoggy = false;
        bool redFog = false;
    };

    struct WeatherConfig
    {
        OutdoorFogMode fogMode = OutdoorFogMode::Static;
        OutdoorPrecipitationKind precipitation = OutdoorPrecipitationKind::None;
        bool hasFogTint = false;
        std::array<uint8_t, 3> fogTintRgb = {255, 255, 255};
        int smallFogChance = 0;
        int averageFogChance = 0;
        int denseFogChance = 0;
        OutdoorFogDistances smallFog = {4096, 8192};
        OutdoorFogDistances averageFog = {0, 4096};
        OutdoorFogDistances denseFog = {0, 2048};
        OutdoorAuthoredFogState authoredDayFog = {};
        OutdoorAuthoredFogState authoredNightFog = {};
        // The map's own daily chance of ash fall, percent (weather.ash_chance; a studio map's atmosphere.yml `ash`,
        // decision D-40); 0: none, unless the engine's weather.yml gives the map one.
        float ashChance = 0.0f;
    };

    std::string skyTexture;
    OutdoorLocationType locationType = OutdoorLocationType::Exterior;
    std::string groundTilesetName;
    uint8_t masterTile = 0;
    std::array<uint16_t, 4> tileSetLookupIndices = {};
    int32_t dayBitsRaw = 0;
    uint32_t mapExtraBitsRaw = 0;
    Flags flags = {};
    int32_t fogWeakDistance = 0;
    int32_t fogStrongDistance = 0;
    int32_t ceiling = 0;
    WeatherConfig weather = {};
};

struct OutdoorSceneLighting
{
    float lightmapBrightnessScale = 1.0f;
};

struct OutdoorSceneRendering
{
    std::optional<float> viewDistanceScale;
};

struct OutdoorSceneMovement
{
    // The highest the party may fly (movement.flight_ceiling); the original's 4000 when absent.
    std::optional<float> flightCeiling;
};

struct OutdoorSceneTerrainAttributeOverride
{
    int x = 0;
    int y = 0;
    uint8_t legacyAttributes = 0;
};

struct OutdoorSceneTerrainFootstepSoundOverride
{
    uint8_t tileId = 0;
    uint32_t walkSoundId = 0;
    uint32_t runSoundId = 0;
};

struct OutdoorSceneInteractiveFace
{
    size_t bmodelIndex = 0;
    size_t faceIndex = 0;
    std::string bmodelName;
    bool allFaces = false;
    bool hasLegacyAttributes = true;
    bool hasCogNumber = true;
    bool hasCogTriggeredNumber = true;
    bool hasCogTrigger = true;
    uint32_t legacyAttributes = 0;
    uint16_t cogNumber = 0;
    uint16_t cogTriggeredNumber = 0;
    uint16_t cogTrigger = 0;
};

struct OutdoorScenePerceptionFace
{
    size_t bmodelIndex = 0;
    size_t faceIndex = 0;
    int difficulty = 0;
};

struct OutdoorSceneEntity
{
    size_t entityIndex = 0;
    OutdoorEntity entity = {};
    uint16_t initialDecorationFlag = 0;
};

struct OutdoorSceneSpawn
{
    size_t spawnIndex = 0;
    OutdoorSpawn spawn = {};
};

struct OutdoorSceneFaceAttributeOverride
{
    size_t bmodelIndex = 0;
    size_t faceIndex = 0;
    uint32_t legacyAttributes = 0;
};

struct OutdoorSceneSurfaceAnimation
{
    std::string textureName;
    SurfaceAnimationSequence animation;
};

struct OutdoorSceneInitialState
{
    MapDeltaLocationInfo locationInfo = {};
    std::vector<OutdoorSceneFaceAttributeOverride> faceAttributeOverrides;
    std::vector<MapDeltaActor> actors;
    std::vector<MapDeltaSpriteObject> spriteObjects;
    std::vector<MapDeltaChest> chests;
    MapDeltaPersistentVariables eventVariables = {};
};

struct OutdoorSceneBaseContentCounts
{
    size_t entities = 0;
    size_t spawns = 0;
    size_t actors = 0;
    size_t spriteObjects = 0;
    size_t chests = 0;
};

struct OutdoorSceneData
{
    int formatVersion = 0;
    std::string geometryFile;
    std::optional<std::string> legacyCompanionFile;
    OutdoorSceneProfile sceneProfile = OutdoorSceneProfile::ClassicOdm;
    MapRuntimeRestrictions runtimeRestrictions = {};
    OutdoorSceneEnvironment environment = {};
    OutdoorSceneLighting lighting = {};
    OutdoorSceneRendering rendering = {};
    OutdoorSceneMovement movement = {};
    // Scene `mist` (devdocs/MIST.md).
    MapMist mist;
    // Scene `ambient_sounds` (devdocs/AMBIENT_SOUNDS.md).
    std::vector<WorldAmbientSound> ambientSounds;
    std::vector<OutdoorSceneTerrainAttributeOverride> terrainAttributeOverrides;
    std::vector<OutdoorSceneTerrainFootstepSoundOverride> terrainFootstepSoundOverrides;
    // `terrain.void`: cell rectangles [x0, y0, x1, y1] (inclusive, tile_map cells, y 0 the north row) where the
    // world ends: no terrain, water or ground plants are drawn and the sky shows space below the horizon.
    std::vector<std::array<int, 4>> terrainVoidRects;
    // A scene overlay's `terrain.tiles`: cell rectangles [x0, y0, x1, y1, tile] (inclusive, tile_map cells) painted
    // with a raw tile_map id over the map's own tiles, in order (a scenario repainting ground it builds on).
    std::vector<std::array<int, 5>> terrainTileRects;
    // A scene overlay's `terrain.materials`: the asset path of a terrain material file (tools/terrain_materials.py
    // weights --overlay) drawn instead of the world's own for the map; its weights lie beside it.
    std::string terrainMaterialsPath;
    // A scene overlay's `minimap_texture`: the HUD texture (icons) drawn as the map's minimap and journal map instead
    // of the one named after the map, for an overlay that repaints the ground.
    std::string minimapTextureName;
    std::vector<OutdoorSceneSurfaceAnimation> surfaceAnimations;
    std::vector<OutdoorSceneInteractiveFace> interactiveFaces;
    std::vector<OutdoorScenePerceptionFace> perceptionFaces;
    // `bmodel_faces.translucent_faces`: (bmodel, face) drawn blended by their texture's alpha
    // (OutdoorBModelFace::translucent; devdocs/INDOOR_TRANSLUCENT_FACES.md, Outdoor). An overlay's entries add.
    std::vector<std::pair<size_t, size_t>> translucentFaces;
    std::vector<OutdoorBModelMechanism> mechanisms;
    std::vector<OutdoorDestructible> destructibles;
    std::vector<OutdoorDestructibleReceiver> destructibleReceivers;
    std::vector<OutdoorTriggerVolume> triggerVolumes;
    std::vector<OutdoorMm9NpcGreeting> mm9NpcGreetings;
    std::vector<OutdoorSceneEntity> entities;
    std::vector<OutdoorSceneSpawn> spawns;
    OutdoorSceneInitialState initialState = {};
    MapItemSourceData itemSources = {};
    OutdoorSceneBaseContentCounts baseContentCounts = {};
};

class OutdoorSceneYmlLoader
{
public:
    std::optional<OutdoorSceneData> loadFromText(const std::string &yamlText, std::string &errorMessage) const;
    bool applyOverlayFromText(
        OutdoorSceneData &sceneData,
        const std::string &yamlText,
        std::string &errorMessage) const;
};

bool buildOutdoorMapStateFromScene(
    const OutdoorSceneData &sceneData,
    OutdoorMapData &outdoorMapData,
    MapDeltaData &mapDeltaData,
    std::string &errorMessage);
}
