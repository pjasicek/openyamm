#pragma once

#include "game/audio/WorldAmbientSounds.h"
#include "game/maps/MapPresentation.h"
#include "game/render/Mist.h"

#include "game/maps/OutdoorSceneProfile.h"
#include "game/outdoor/OutdoorNavigationData.h"
#include "game/outdoor/OutdoorRenderData.h"
#include "game/outdoor/OutdoorLightingData.h"
#include "game/events/MechanismAudioProfile.h"

#include <cstddef>
#include <cstdint>
#include <array>
#include <optional>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
struct OutdoorBModelVertex
{
    int x = 0;
    int y = 0;
    int z = 0;
};

struct OutdoorBspNode
{
    int16_t front = 0;
    int16_t back = 0;
    int16_t faceIdOffset = 0;
    int16_t faceCount = 0;
};

struct OutdoorBModelFace
{
    int32_t planeNormalX = 0;
    int32_t planeNormalY = 0;
    int32_t planeNormalZ = 0;
    int32_t planeDistance = 0;
    uint32_t attributes = 0;
    std::vector<uint16_t> vertexIndices;
    std::vector<int16_t> textureUs;
    std::vector<int16_t> textureVs;
    int16_t bitmapIndex = 0;
    int16_t textureDeltaU = 0;
    int16_t textureDeltaV = 0;
    uint16_t cogNumber = 0;
    uint16_t cogTriggeredNumber = 0;
    uint16_t cogTrigger = 0;
    uint16_t reserved = 0;
    uint8_t polygonType = 0;
    uint8_t shade = 0;
    uint8_t visibility = 0;
    int perceptionDifficulty = -1;
    // The scene's `bmodel_faces.translucent_faces`: drawn blended by the texture's alpha, sorted back to front, after
    // the opaque world (OutdoorRenderer); still solid.
    bool translucent = false;
    // The world's backFaceCulling (game/maps/BackFaceCulling.h) culls this face's back, decided when the map loads.
    bool backCulled = false;
    std::string textureName;
};

struct OutdoorBModel
{
    std::string name;
    std::string secondaryName;
    int positionX = 0;
    int positionY = 0;
    int positionZ = 0;
    int minX = 0;
    int minY = 0;
    int minZ = 0;
    int maxX = 0;
    int maxY = 0;
    int maxZ = 0;
    int boundingCenterX = 0;
    int boundingCenterY = 0;
    int boundingCenterZ = 0;
    int boundingRadius = 0;
    std::vector<OutdoorBModelVertex> vertices;
    std::vector<OutdoorBModelFace> faces;
    std::vector<OutdoorBspNode> bspNodes;
};

struct OutdoorEntity
{
    uint16_t decorationListId = 0;
    uint16_t aiAttributes = 0;
    int x = 0;
    int y = 0;
    int z = 0;
    int facing = 0;
    uint16_t eventIdPrimary = 0;
    uint16_t eventIdSecondary = 0;
    uint16_t variablePrimary = 0;
    uint16_t variableSecondary = 0;
    uint16_t specialTrigger = 0;
    std::string name;
    // The height before the ground under it was smoothed (the scene's layout_z): the saved map identity and overlay
    // removals go by it, so both hold across the change (docs/TERRAIN_SMOOTHING.md). Absent: z.
    std::optional<int> layoutZ;

    uint16_t scriptEventId() const
    {
        return eventIdSecondary;
    }

    uint32_t spriteOverrideKey(size_t entityIndex) const
    {
        return eventIdPrimary != 0 ? eventIdPrimary : static_cast<uint32_t>(entityIndex);
    }
};

struct OutdoorSpawn
{
    int x = 0;
    int y = 0;
    int z = 0;
    uint16_t radius = 0;
    uint16_t typeId = 0;
    uint16_t index = 0;
    uint16_t attributes = 0;
    uint32_t group = 0;
    // As OutdoorEntity::layoutZ.
    std::optional<int> layoutZ;
};

struct OutdoorTerrainFootstepSoundOverride
{
    uint8_t tileId = 0;
    uint32_t walkSoundId = 0;
    uint32_t runSoundId = 0;
};

enum class OutdoorBModelMechanismKind
{
    LinearDoor,
    WeightedLift,
    RotatingDoor,
    RotatingBrush,
    CollisionVolume,
    Unsupported
};

enum class OutdoorBModelMechanismMotionKind
{
    None,
    Linear,
    Rotation
};

struct OutdoorBModelMechanism
{
    bool hasRuntimeEndpointMotion() const
    {
        return motionKind == OutdoorBModelMechanismMotionKind::Linear
            || motionKind == OutdoorBModelMechanismMotionKind::Rotation;
    }

    uint32_t mechanismId = 0;
    uint16_t interactionEventId = 0;
    uint32_t sourceObjectIndex = 0;
    std::string sourceClass;
    std::string sourceName;
    std::string sourceKind;
    OutdoorBModelMechanismKind kind = OutdoorBModelMechanismKind::Unsupported;
    OutdoorBModelMechanismMotionKind motionKind = OutdoorBModelMechanismMotionKind::None;
    bool hasBModelBinding = false;
    size_t bmodelIndex = static_cast<size_t>(-1);
    std::string bmodelName;
    std::string bindingConfidence;
    int32_t deltaX = 0;
    int32_t deltaY = 0;
    int32_t deltaZ = 0;
    int32_t pivotX = 0;
    int32_t pivotY = 0;
    int32_t pivotZ = 0;
    float rotationDegreesX = 0.0f;
    float rotationDegreesY = 0.0f;
    float rotationDegreesZ = 0.0f;
    uint32_t moveTimeMs = 0;
    bool startOpen = false;
    bool startOn = false;
    bool pushOpen = false;
    bool touchToOpen = false;
    bool locked = false;
    bool openAway = false;
    bool moveParty = false;
    MechanismAudioProfile audio = {};
};

struct OutdoorDestructible
{
    uint32_t sourceObjectIndex = 0;
    uint32_t runtimeObjectId = 0;
    std::string sourceName;
    size_t bmodelIndex = static_cast<size_t>(-1);
    std::string bmodelName;
    std::vector<size_t> auxiliaryBmodelIndices;
    int initialHp = 1;
    bool initiallyDamageEnabled = false;
    bool triggerDestroyOnly = false;
    bool shouldMiniSave = true;
    std::string destructionSound;
    uint32_t deathTargetSourceObjectIndex = 0;
    std::string deathMessage;
    // The indoor contract's additions (Kore W-9, docs/INDOOR_DESTRUCTIBLES.md "Outdoor maps"): the effect spawned at
    // its centre when it breaks (an effect library id; empty: none), the map events run at the next world update after
    // it breaks (once) and after each hit that damages it (0: none), its right-click inspect title and line (empty
    // title: none), and `thin` for the outdoor bake (a pane or a panel: no baked shadow).
    std::string effect;
    float effectScale = 1.0f;
    uint16_t destroyedEvent = 0;
    uint16_t damagedEvent = 0;
    std::string title;
    std::string description;
    bool thin = false;
};

struct OutdoorDestructibleReceiver
{
    uint32_t sourceObjectIndex = 0;
    std::string sourceName;
    uint32_t requiredDestructionCount = 0;
    int32_t rewardRawQuestKey = 0;
    uint32_t rewardExperience = 0;
};

enum class OutdoorTriggerAction
{
    DamageOn,
    DamageOff,
    Damage,
    Destroy,
    Remove,
    // Runs the map event `eventId` (Kore W-9); no target.
    Event,
};

struct OutdoorTriggerOutput
{
    uint32_t targetSourceObjectIndex = 0;
    OutdoorTriggerAction action = OutdoorTriggerAction::Destroy;
    int damage = 1;
    uint16_t eventId = 0;
};

struct OutdoorTriggerVolume
{
    uint32_t sourceObjectIndex = 0;
    std::string sourceName;
    int32_t x = 0;
    int32_t y = 0;
    int32_t z = 0;
    int32_t halfExtentX = 0;
    int32_t halfExtentY = 0;
    int32_t halfExtentZ = 0;
    bool startOn = true;
    std::vector<OutdoorTriggerOutput> outputs;
};

struct OutdoorMm9NpcGreeting
{
    uint32_t sourceObjectIndex = 0;
    std::string soundName;
};

struct OutdoorMapData
{
    // The classic grid side (MM6-MM8, MM9, Xeen): every map without the ODM v2 tag. A map's own side is terrainSide.
    static constexpr int TerrainWidth = 128;
    static constexpr int TerrainHeight = 128;
    static constexpr int TerrainTileSize = 512;
    static constexpr int TerrainHeightScale = 32;
    // ODM v2 (opt-in, "OpenYAMM ODM v2" at the version field): the v8 layout with its own square side.
    static constexpr int MinTerrainSide = 32;
    static constexpr int MaxTerrainSide = 256;
    // The journal reveal mask's side on a classic map; it keeps its cell size on larger maps.
    static constexpr int ClassicJournalRevealSide = 88;
    // How far from the middle the party may walk on a classic map (MM6-MM8's map edge, in every map_navigation and
    // outdoor_travels row); Map Studio's playable area follows the same rule.
    static constexpr int ClassicPartyBounds = 23143;

    // The party's reach on a map of `side` cells: 23143 on a classic map, the same share of a larger or smaller one.
    // The edge of an outdoor map no navigation row bounds (MapAssetLoader).
    static constexpr int partyBoundsForSide(int side)
    {
        return ClassicPartyBounds * side / TerrainWidth;
    }

    // Height samples per side (side x side samples, side - 1 cells); 128 on every classic map.
    int terrainSide = TerrainWidth;

    size_t terrainSampleCount() const
    {
        return size_t(terrainSide) * size_t(terrainSide);
    }

    int terrainHalfSide() const
    {
        return terrainSide / 2;
    }

    // The world half extent of the terrain frame: 32768 on a classic map.
    float terrainHalfExtent() const
    {
        return float(terrainHalfSide() * TerrainTileSize);
    }

    bool isOdmV2() const
    {
        return terrainSide != TerrainWidth;
    }

    // The journal map reveal mask's cells per side: 88 on a classic map, as many cells of the same size on others.
    int journalRevealSide() const
    {
        return terrainSide * ClassicJournalRevealSide / TerrainWidth;
    }

    int version = 0;
    std::string worldId;
    std::string name;
    std::string fileName;
    // The terrain material file drawn instead of worlds/<world>/terrain_materials/<map>.yml (a scene overlay's
    // terrain.materials); empty for the world's own.
    std::string terrainMaterialsPath;
    // The minimap picture drawn instead of the one named after the map (a scene overlay's minimap_texture).
    std::string minimapTextureName;
    std::string description;
    OutdoorSceneProfile sceneProfile = OutdoorSceneProfile::ClassicOdm;
    OutdoorLocationType locationType = OutdoorLocationType::Exterior;
    float lightmapBrightnessScale = 1.0f;
    float viewDistanceScale = 1.0f;
    // The scene's mist (none for every map without it).
    MapMist mist;
    // The scene's `ambient_sounds` (docs/AMBIENT_SOUNDS.md; none for every shipped map).
    std::vector<WorldAmbientSound> ambientSounds;
    // The scene's movement.flight_ceiling; the default ceiling when absent.
    std::optional<float> flightCeiling;
    bool noTerrain = false;
    std::string skyTexture;
    std::string groundTilesetName;
    uint8_t masterTile = 0;
    std::array<uint16_t, 4> tileSetLookupIndices = {};
    std::vector<uint8_t> heightMap;
    // The heights before the map's ground was smoothed (<map>.oldheights, docs/TERRAIN_SMOOTHING.md); empty for every
    // other map. Saved states from before the change are put on the new ground by them (OutdoorOldGround.h).
    std::vector<uint8_t> oldHeightMap;
    std::vector<uint8_t> tileMap;
    // Tileset of each of the 256 tile ids (applyTerrainTileDescriptorAttributes); empty when the table was not read.
    std::vector<uint8_t> tileTilesets;
    std::vector<uint8_t> attributeMap;
    std::vector<uint32_t> someOtherMap;
    std::vector<uint16_t> normalMap;
    std::vector<float> normals;
    std::vector<OutdoorBModel> bmodels;
    std::vector<OutdoorEntity> entities;
    std::vector<uint16_t> decorationPidList;
    std::vector<uint32_t> decorationMap;
    std::vector<OutdoorSpawn> spawns;
    std::vector<OutdoorTerrainFootstepSoundOverride> terrainFootstepSoundOverrides;
    // Void cells (the scene's terrain.void): empty, or terrainSide x terrainSide with 1 where the world ends.
    std::vector<uint8_t> voidCells;
    std::vector<OutdoorBModelMechanism> mechanisms;
    std::vector<OutdoorDestructible> destructibles;
    std::vector<OutdoorDestructibleReceiver> destructibleReceivers;
    std::vector<OutdoorTriggerVolume> triggerVolumes;
    std::vector<OutdoorMm9NpcGreeting> mm9NpcGreetings;
    std::optional<OutdoorNavigationData> navigationData;
    std::optional<OutdoorRenderData> renderData;
    std::optional<OutdoorLightingData> lightingData;
    std::optional<MapPresentation> mapPresentation;
    size_t terrainNormalCount = 0;
    size_t bmodelCount = 0;
    size_t entityCount = 0;
    size_t idListCount = 0;
    size_t spawnCount = 0;
    int minHeightSample = 0;
    int maxHeightSample = 0;
    size_t uniqueTileCount = 0;
};

class OutdoorMapDataLoader
{
public:
    std::optional<OutdoorMapData> loadFromBytes(const std::vector<uint8_t> &bytes) const;
};

class OutdoorMapDataWriter
{
public:
    std::optional<std::vector<uint8_t>> buildBytes(const OutdoorMapData &outdoorMapData) const;
    std::optional<std::vector<uint8_t>> patchBytes(
        const OutdoorMapData &outdoorMapData,
        const std::vector<uint8_t> &baseBytes) const;
};
}
