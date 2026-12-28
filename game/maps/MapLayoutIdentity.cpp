#include "game/maps/MapLayoutIdentity.h"

#include "game/maps/MapIdentity.h"
#include "game/content/ContentModManifest.h"
#include "game/content/ContentModMapAdditions.h"

#include <algorithm>
#include <cstddef>
#include <cstdint>
#include <vector>

namespace OpenYAMM::Game
{
namespace
{
// Bump when the fields below change: every saved map state then counts as another layout and is reset once.
constexpr uint64_t LayoutIdentityAlgorithm = 1;

// FNV-1a over each value's bytes, least significant first, so the identity is the same on every platform.
class LayoutHasher
{
public:
    explicit LayoutHasher(uint64_t kind)
    {
        add(kind);
        add(LayoutIdentityAlgorithm);
    }

    void add(int64_t value)
    {
        add(static_cast<uint64_t>(value));
    }

    void add(uint64_t value)
    {
        for (int byteIndex = 0; byteIndex < 8; ++byteIndex)
        {
            m_hash ^= (value >> (byteIndex * 8)) & 0xffu;
            m_hash *= 0x100000001b3ull;
        }
    }

    template <typename T>
    void addList(const std::vector<T> &values)
    {
        add(uint64_t(values.size()));

        for (const T &value : values)
        {
            add(int64_t(value));
        }
    }

    void add(const std::string &text)
    {
        add(uint64_t(text.size()));
        for (unsigned char c : text)
        {
            add(uint64_t(c));
        }
    }

    uint64_t identity() const
    {
        return m_hash != 0 ? m_hash : 1;
    }

private:
    uint64_t m_hash = 0xcbf29ce484222325ull;
};

void addInitialStateLayout(LayoutHasher &hasher, const std::optional<MapDeltaData> &initialState)
{
    if (!initialState)
    {
        hasher.add(uint64_t(0));
        return;
    }

    hasher.add(uint64_t(1));
    hasher.add(uint64_t(initialState->actors.size()));
    // A ruleset's pack reserve (MapDeltaData::packReserve): a regenerated one resets the map, a difficulty change not.
    // Maps without one keep the identity they had.
    if (!initialState->packReserve.empty())
    {
        hasher.add(uint64_t(initialState->packReserve.size()));
    }
    if (initialState->doomfallDensity != 0)
    {
        hasher.add(uint64_t(0x44464c00u | initialState->doomfallDensity));
    }
    hasher.add(uint64_t(initialState->spriteObjects.size()));
    hasher.add(uint64_t(initialState->chests.size()));

    for (const MapDeltaChest &chest : initialState->chests)
    {
        hasher.add(uint64_t(chest.chestTypeId));
    }

    hasher.add(uint64_t(initialState->doorSlotCount));
    hasher.add(uint64_t(initialState->doors.size()));

    for (const MapDeltaDoor &door : initialState->doors)
    {
        hasher.add(uint64_t(door.slotIndex));
        hasher.add(uint64_t(door.doorId));
        hasher.add(int64_t(door.directionX));
        hasher.add(int64_t(door.directionY));
        hasher.add(int64_t(door.directionZ));
        hasher.add(uint64_t(door.moveLength));
        hasher.addList(door.vertexIds);
        hasher.addList(door.faceIds);
        hasher.addList(door.sectorIds);
    }
}
}

uint64_t contentMapRevision(const std::vector<ContentModManifest> &mods, const std::string &file)
{
    LayoutHasher hash(3);
    bool changed = false;
    for (const ContentModManifest &mod : mods)
    {
        const auto revision = mod.mapStateRevisions.find(file);
        if (revision != mod.mapStateRevisions.end() && revision->second > 1)
        {
            hash.add(mod.id);
            hash.add(uint64_t(revision->second));
            changed = true;
        }
    }
    return changed ? hash.identity() : 0;
}

uint64_t contentMapBindings(const std::vector<ContentModMapAdditionSet> &sets)
{
    LayoutHasher hash(5);
    uint32_t entity = 0;
    uint32_t chest = 0;
    bool bound = false;

    for (const ContentModMapAdditionSet &set : sets)
    {
        for (size_t index = 0; index < set.additions.size(); ++index)
        {
            const ContentModMapAddition &addition = set.additions[index];

            if (addition.kind == ContentModMapAdditionAmbientSound)
            {
                continue;
            }

            const bool numbered = index < set.numberedDecorations.size() && set.numberedDecorations[index];

            if ((addition.kind == ContentModMapAdditionDecoration || addition.kind == ContentModMapAdditionEntrance)
                && !numbered)
            {
                ++entity;
                continue;
            }

            bound = true;
            hash.add(set.mod);
            hash.add(addition.id);
            hash.add(addition.kind);
            hash.add(uint64_t(index < set.eventIds.size() ? set.eventIds[index] : 0));
            hash.add(uint64_t(index < set.groupIds.size() ? set.groupIds[index] : 0));

            if (addition.kind == ContentModMapAdditionChest)
            {
                hash.add(uint64_t(entity++));
                hash.add(uint64_t(chest++));
            }
            else if (numbered)
            {
                ++entity;
            }
            else if (index < set.actorMonsterIds.size())
            {
                hash.addList(set.actorMonsterIds[index]);
            }
        }
    }

    return bound ? hash.identity() : 0;
}

uint64_t contentMapPlacements(const std::vector<ContentModMapAdditionSet> &sets, uint32_t firstChest)
{
    LayoutHasher hash(4);
    for (const ContentModMapAdditionSet &set : sets)
    {
        for (size_t i = 0; i < set.additions.size(); ++i)
        {
            const ContentModMapAddition &addition = set.additions[i];
            if (addition.kind == ContentModMapAdditionAmbientSound)
            {
                continue;
            }

            // Owner and id are also the pickup key. Actor lists in append order identify their relative slots.
            hash.add(set.mod);
            hash.add(addition.id);
            hash.add(addition.kind);
            hash.add(uint64_t(set.eventIds.at(i)));
            hash.add(uint64_t(set.groupIds.at(i)));
            if (addition.kind == ContentModMapAdditionChest)
            {
                hash.add(uint64_t(firstChest++));
            }
            if (addition.kind == ContentModMapAdditionActor || addition.kind == ContentModMapAdditionSpawn)
            {
                hash.addList(set.actorMonsterIds.at(i));
            }
        }
    }
    return hash.identity();
}

uint64_t computeIndoorMapLayoutIdentity(const IndoorMapData &map, const std::optional<MapDeltaData> &initialState)
{
    LayoutHasher hasher('B' | ('L' << 8) | ('V' << 16));
    hasher.add(uint64_t(map.vertices.size()));

    for (const IndoorVertex &vertex : map.vertices)
    {
        hasher.add(int64_t(vertex.x));
        hasher.add(int64_t(vertex.y));
        hasher.add(int64_t(vertex.z));
    }

    hasher.add(uint64_t(map.faces.size()));

    for (const IndoorFace &face : map.faces)
    {
        hasher.add(uint64_t(face.attributes));
        hasher.addList(face.vertexIndices);
        hasher.add(uint64_t(face.cogNumber));
        hasher.add(uint64_t(face.cogTriggered));
        hasher.add(uint64_t(face.cogTriggerType));
        hasher.add(uint64_t(face.roomNumber));
        hasher.add(uint64_t(face.roomBehindNumber));
        hasher.add(uint64_t(face.facetType));
        hasher.add(uint64_t(face.isPortal ? 1 : 0));
    }

    hasher.add(uint64_t(map.sectors.size()));
    hasher.add(uint64_t(map.outlines.size()));
    hasher.add(uint64_t(map.entities.size()));

    for (const IndoorEntity &entity : map.entities)
    {
        hasher.add(uint64_t(entity.decorationListId));
        hasher.add(int64_t(entity.x));
        hasher.add(int64_t(entity.y));
        hasher.add(int64_t(entity.z));
        hasher.add(uint64_t(entity.eventIdPrimary));
        hasher.add(uint64_t(entity.eventIdSecondary));
        hasher.add(uint64_t(entity.variablePrimary));
        hasher.add(uint64_t(entity.variableSecondary));
    }

    hasher.add(uint64_t(map.spawns.size()));

    for (const IndoorSpawn &spawn : map.spawns)
    {
        hasher.add(int64_t(spawn.x));
        hasher.add(int64_t(spawn.y));
        hasher.add(int64_t(spawn.z));
        hasher.add(uint64_t(spawn.typeId));
        hasher.add(uint64_t(spawn.index));
    }

    hasher.add(uint64_t(map.moverDefinitions.size()));

    for (const IndoorMoverDefinition &mover : map.moverDefinitions)
    {
        hasher.add(uint64_t(mover.doorId));
        hasher.add(uint64_t(mover.rotation ? 1 : 0));
        hasher.add(uint64_t(mover.spin ? 1 : 0));
    }

    hasher.add(uint64_t(map.destructibles.size()));

    for (const IndoorDestructible &destructible : map.destructibles)
    {
        hasher.add(uint64_t(destructible.id));
        hasher.add(uint64_t(destructible.cog));
    }

    addInitialStateLayout(hasher, initialState);
    return hasher.identity();
}

uint64_t computeOutdoorMapLayoutIdentity(const OutdoorMapData &map, const std::optional<MapDeltaData> &initialState)
{
    return computeOutdoorMapLayoutIdentity(map, initialState, map.bmodels.size());
}

uint64_t computeOutdoorMapLayoutIdentity(
    const OutdoorMapData &map,
    const std::optional<MapDeltaData> &initialState,
    size_t bmodelCount,
    const std::vector<uint32_t> &faceAttributes)
{
    // The BModels come first, led by their count, and nothing after them depends on how many there are: the identity
    // over the first ones is the one the map had before more were added (outdoorMapOnlyGainedBModels).
    bmodelCount = std::min(bmodelCount, map.bmodels.size());
    LayoutHasher hasher('O' | ('D' << 8) | ('M' << 16));
    hasher.add(uint64_t(bmodelCount));
    size_t flattenedFaceIndex = 0;

    for (size_t bmodelIndex = 0; bmodelIndex < bmodelCount; ++bmodelIndex)
    {
        const OutdoorBModel &bmodel = map.bmodels[bmodelIndex];
        hasher.add(uint64_t(bmodel.vertices.size()));

        for (const OutdoorBModelVertex &vertex : bmodel.vertices)
        {
            hasher.add(int64_t(vertex.x));
            hasher.add(int64_t(vertex.y));
            hasher.add(int64_t(vertex.z));
        }

        hasher.add(uint64_t(bmodel.faces.size()));

        for (const OutdoorBModelFace &face : bmodel.faces)
        {
            const uint32_t attributes =
                flattenedFaceIndex < faceAttributes.size() ? faceAttributes[flattenedFaceIndex] : face.attributes;
            ++flattenedFaceIndex;
            hasher.add(uint64_t(attributes));
            hasher.addList(face.vertexIndices);
            hasher.add(uint64_t(face.cogNumber));
            hasher.add(uint64_t(face.cogTriggeredNumber));
            hasher.add(uint64_t(face.cogTrigger));
            hasher.add(uint64_t(face.polygonType));
        }
    }

    hasher.add(uint64_t(map.entities.size()));

    for (const OutdoorEntity &entity : map.entities)
    {
        hasher.add(uint64_t(entity.decorationListId));
        hasher.add(int64_t(entity.x));
        hasher.add(int64_t(entity.y));
        hasher.add(int64_t(entity.layoutZ.value_or(entity.z)));
        hasher.add(uint64_t(entity.eventIdPrimary));
        hasher.add(uint64_t(entity.eventIdSecondary));
    }

    hasher.add(uint64_t(map.spawns.size()));

    for (const OutdoorSpawn &spawn : map.spawns)
    {
        hasher.add(int64_t(spawn.x));
        hasher.add(int64_t(spawn.y));
        hasher.add(int64_t(spawn.layoutZ.value_or(spawn.z)));
        hasher.add(uint64_t(spawn.typeId));
        hasher.add(uint64_t(spawn.index));
    }

    hasher.add(uint64_t(map.mechanisms.size()));

    for (const OutdoorBModelMechanism &mechanism : map.mechanisms)
    {
        hasher.add(uint64_t(mechanism.mechanismId));
        hasher.add(uint64_t(mechanism.bmodelIndex));
    }

    hasher.add(uint64_t(map.destructibles.size()));

    for (const OutdoorDestructible &destructible : map.destructibles)
    {
        hasher.add(uint64_t(destructible.sourceObjectIndex));
        hasher.add(uint64_t(destructible.bmodelIndex));
    }

    addInitialStateLayout(hasher, initialState);
    return hasher.identity();
}

SavedMapStateVerdict judgeSavedMapState(uint64_t savedIdentity, uint64_t currentIdentity, const std::string &worldId)
{
    if (savedIdentity == 0)
    {
        const std::string world = normalizeWorldId(worldId);
        const bool nativeWorld = world == "mm6" || world == "mm7" || world == "mm8";
        return nativeWorld ? SavedMapStateVerdict::Keep : SavedMapStateVerdict::ResetUnknown;
    }

    return savedIdentity == currentIdentity ? SavedMapStateVerdict::Keep : SavedMapStateVerdict::ResetChanged;
}

bool outdoorMapOnlyGainedBModels(
    uint64_t savedIdentity,
    size_t savedFaceCount,
    const OutdoorMapData &map,
    const std::optional<MapDeltaData> &initialState,
    const std::vector<uint32_t> &faceAttributes)
{
    if (savedIdentity == 0 || savedFaceCount == 0)
    {
        return false;
    }

    // The state knew at least as many faces as it holds attributes for: the candidates are the BModel counts that
    // reach that many, newest first, as a release adds a few. A state whose attributes stop short of its map's faces
    // (an initial state written for fewer) only widens the search.
    constexpr size_t MaxCandidates = 64;
    size_t faceCount = 0;
    size_t firstCandidate = map.bmodels.size();

    for (size_t bmodelIndex = 0; bmodelIndex < map.bmodels.size(); ++bmodelIndex)
    {
        faceCount += map.bmodels[bmodelIndex].faces.size();

        if (faceCount >= savedFaceCount)
        {
            firstCandidate = bmodelIndex + 1;
            break;
        }
    }

    for (size_t bmodelCount = map.bmodels.size(); bmodelCount > firstCandidate
        && map.bmodels.size() - bmodelCount < MaxCandidates;)
    {
        --bmodelCount;

        if (computeOutdoorMapLayoutIdentity(map, initialState, bmodelCount, faceAttributes) == savedIdentity)
        {
            return true;
        }
    }

    return false;
}
}
