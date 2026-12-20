#pragma once

#include "game/maps/MapRuntimeRestrictions.h"
#include "game/maps/MapArenaDefinition.h"

#include <cstdint>
#include <optional>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>

namespace OpenYAMM::Game
{
class MergedOutdoorTravelTable;
class MergedBolsterMapTable;
class MergedContinentSettingTable;

enum class MapBoundaryEdge : uint8_t
{
    North = 0,
    South = 1,
    East = 2,
    West = 3,
};

enum class MapTransitionSurfaceRequirement : uint8_t
{
    Land = 0,
    Water = 1,
};

struct MapEncounterInfo
{
    int chance = 0;
    std::string pictureName;
    std::string monsterName;
    int difficulty = 0;
    int minCount = 0;
    int maxCount = 0;
};

struct MapBounds
{
    bool enabled = false;
    int minX = 0;
    int maxX = 0;
    int minY = 0;
    int maxY = 0;
};

struct MapEdgeTransition
{
    std::string destinationMapFileName;
    int travelDays = 0;
    std::optional<int> directionDegrees;
    bool useMapStartPosition = true;
    std::optional<int> arrivalX;
    std::optional<int> arrivalY;
    std::optional<int> arrivalZ;
    bool straightTravel = false;
    // The side of the destination the party enters: its "<side> start" decoration, or the mirrored crossing point
    // for straight travel.
    std::optional<MapBoundaryEdge> arrivalSide;
    MapTransitionSurfaceRequirement requiredOriginSurface = MapTransitionSurfaceRequirement::Land;
    std::vector<uint32_t> requiredQuestBitsAny;
};

// A stretch of one map edge that leads somewhere else than the rest of it (a world's edge_spans): from `from` to `to`
// in map units along the edge (x for north and south, y for east and west).
struct MapEdgeSpan
{
    MapBoundaryEdge edge = MapBoundaryEdge::North;
    int from = 0;
    int to = 0;
    std::optional<MapEdgeTransition> transition;
};

struct MapStatsEntry
{
    int id;
    std::string worldId;
    bool explicitWorldId = false;
    std::string canonicalId;
    std::string name;
    std::string fileName;
    int respawnIntervalDays = 0;
    int perceptionDifficulty = 0;
    int baseStealingFine = 0;
    int disarmDifficulty = 0;
    int trapDamageD20DiceCount = 0;
    int treasureLevel;
    int encounterChance;
    MapEncounterInfo encounter1;
    MapEncounterInfo encounter2;
    MapEncounterInfo encounter3;
    int redbookTrack;
    std::string environmentName;
    int areaId = 0;
    uint32_t mergedContinentId = 1;
    bool isTopLevelArea;
    MapBounds outdoorBounds = {};
    std::optional<MapEdgeTransition> northTransition;
    std::optional<MapEdgeTransition> southTransition;
    std::optional<MapEdgeTransition> eastTransition;
    std::optional<MapEdgeTransition> westTransition;
    std::vector<MapEdgeSpan> edgeSpans;
    MapRuntimeRestrictions runtimeRestrictions = {};
    std::optional<MapArenaDefinition> arena;
    // A BLV its world declares open to the sky (world.yml openAirMaps): spells follow the outdoor rules there
    // (IGameplayWorldRuntime::isOpenAirMap). False for every other map.
    bool openAir = false;
    // Town Portal and Lloyd's Beacon fail here (world.yml noTeleportMaps). False for every other map.
    bool noTeleport = false;
    // The party's reputation turns this map's guard groups 38 and 55 hostile or peaceful: its continent's "Rep affects
    // guards" (continent_settings.txt; MMMerge's Enroth only). Elsewhere those groups are the map scripts' alone, as
    // MM7 gives group 55 to Celeste's guards and other hostile groups (IGameplayWorldRuntime::reputationTurnsGuards).
    bool reputationTurnsGuards = false;
    // The content mod (mod.yml format 2) that ships this map, whose folder holds its files (maps/<file> and the files
    // beside it); empty for a map of the game's own worlds.
    std::string contentOwner;

    const std::optional<MapEdgeTransition> *edgeTransition(MapBoundaryEdge edge) const;
    std::optional<MapEdgeTransition> *edgeTransition(MapBoundaryEdge edge);
    // The transition a party meets where it reaches the edge at (x, y): the span's that covers the point, else the
    // edge's own. sourceId names it for the map-transition dialogue (mapTransitionAtSource).
    const std::optional<MapEdgeTransition> *edgeTransitionAt(
        MapBoundaryEdge edge, float x, float y, uint32_t &sourceId) const;
    // The transition a map-transition dialogue's source id names: an edge (0-3), or a span (edge + 4 * (index + 1)).
    const std::optional<MapEdgeTransition> *mapTransitionAtSource(uint32_t sourceId) const;
};

// The edge a map-transition dialogue's source id names (its span left out).
MapBoundaryEdge mapTransitionSourceEdge(uint32_t sourceId);

// The start decoration a party entering from the given side uses ("north start", ...); empty without a side.
std::string mapStartPointName(std::optional<MapBoundaryEdge> side);

class MapStats
{
public:
    bool loadFromRows(
        const std::vector<std::vector<std::string>> &rows,
        const std::string &worldId = "mm8"
    );
    // Each map's continent from its bolster_maps row; a map without one takes its entry of `derivedContinents` (map id
    // to continent: the mods' new maps on their world's continent), else keeps the default.
    bool applyMergedBolsterMaps(const MergedBolsterMapTable &bolsterMaps,
        const std::unordered_map<uint32_t, uint32_t> &derivedContinents = {});
    // After applyMergedBolsterMaps: marks the maps of the continents whose reputation turns their guards
    // (MapStatsEntry::reputationTurnsGuards).
    void applyMergedContinentSettings(const MergedContinentSettingTable &continentSettings);
    bool applyOutdoorNavigationRows(const std::vector<std::vector<std::string>> &rows);
    bool applyMergedOutdoorTravels(const MergedOutdoorTravelTable &outdoorTravels);
    // A world's edge_spans.yml (`edge_spans:` list of {map, edge, from, to, to_map, side, days, at, facing}): spans of
    // the world's own maps' edges, each to a known map, not overlapping on one edge. `at` [x, y, z] and `facing`
    // (0-2047) give the arrival, else the destination's start point of `side`.
    bool applyEdgeSpans(const std::string &worldId, const std::string &yamlText, std::string &errorMessage);
    // Assigns each map without an explicit world column to the world package that ships its file
    // (pairs of world id and file name found under worlds/<world>/maps). A file shipped by two worlds is an error.
    bool applyWorldOwnership(const std::vector<std::pair<std::string, std::string>> &worldMapFiles);
    // Marks the world's maps open to the sky (world.yml openAirMaps). A name that is no BLV of that world is an error.
    bool applyOpenAirMaps(const std::string &worldId, const std::vector<std::string> &fileNames);
    // Marks the world's maps where Town Portal and Lloyd's Beacon fail (world.yml noTeleportMaps). A name that is no
    // map of that world is an error.
    bool applyNoTeleportMaps(const std::string &worldId, const std::vector<std::string> &fileNames);
    // Canonical ids that older saves used for maps whose world is now resolved differently (legacy, current).
    std::vector<std::pair<std::string, std::string>> legacyCanonicalIdRenames() const;
    const std::vector<MapStatsEntry> &getEntries() const;
    const MapStatsEntry *findById(uint32_t id) const;
    const MapStatsEntry *findByFileName(const std::string &fileName) const;
    // Marks the map as one a content mod ships (MapStatsEntry::contentOwner); false when there is no such map.
    bool setContentOwner(const std::string &fileName, const std::string &modId);

private:
    static bool isDataRow(const std::vector<std::string> &row);
    static bool parseInteger(const std::string &value, int &result);
    static std::string normalizeFileName(const std::string &value);

    MapStatsEntry *findMutableByFileName(const std::string &fileName);

    std::vector<MapStatsEntry> m_entries;
};
}
