#pragma once

#include <cstdint>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
class MapStats;

// Where an outdoor map leads into a dungeon, for the entrance markers of the minimap and the journal map. Only the
// mounted worlds' `map_entrances` table contributions fill it (world.yml tableContributions, mode append; written by
// tools/map_entrances.py); a world without one shows no markers.
struct MapEntrance
{
    // The outdoor map the entrance is on, lowercase.
    std::string mapFileName;
    // The map script event that enters (several events of one gate: the lowest), for the record.
    uint32_t eventId = 0;
    float x = 0.0f;
    float y = 0.0f;
    // The dungeon it leads into, lowercase.
    std::string targetMapFileName;
    // English: the Label column, else the target map's map_stats name. Localized where drawn.
    std::string name;
};

class MapEntranceTable
{
public:
    // Adds a world's rows (Map, Event, X, Y, Target map, Label; rows whose first cell is not a map file name are
    // headers). Each map must be one of the world's own outdoor maps in mapStats, each target a map mapStats has.
    bool appendRows(
        const std::vector<std::vector<std::string>> &rows,
        const std::string &worldId,
        const MapStats &mapStats,
        std::string &error);

    const std::vector<MapEntrance> &entries() const;
    // Indices into entries() of the entrances on this map (any case).
    std::vector<size_t> entranceIndicesOn(const std::string &mapFileName) const;

private:
    std::vector<MapEntrance> m_entries;
};
}
