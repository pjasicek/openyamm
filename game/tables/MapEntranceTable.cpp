#include "game/tables/MapEntranceTable.h"

#include "game/StringUtils.h"
#include "game/tables/MapStats.h"

#include <charconv>

namespace OpenYAMM::Game
{
namespace
{
std::string trimmedCell(const std::vector<std::string> &row, size_t index)
{
    if (index >= row.size())
    {
        return {};
    }

    const std::string &value = row[index];
    const size_t first = value.find_first_not_of(" \t\r\n");

    if (first == std::string::npos)
    {
        return {};
    }

    const size_t last = value.find_last_not_of(" \t\r\n");
    return value.substr(first, last - first + 1);
}

bool parseInteger(const std::string &text, int32_t &value)
{
    const std::from_chars_result result = std::from_chars(text.data(), text.data() + text.size(), value);
    return result.ec == std::errc() && result.ptr == text.data() + text.size();
}
}

bool MapEntranceTable::appendRows(
    const std::vector<std::vector<std::string>> &rows,
    const std::string &worldId,
    const MapStats &mapStats,
    std::string &error)
{
    for (const std::vector<std::string> &row : rows)
    {
        const std::string mapFileName = toLowerCopy(trimmedCell(row, 0));

        if (!mapFileName.ends_with(".odm") && !mapFileName.ends_with(".blv"))
        {
            continue;
        }

        const std::string where = "map_entrances of world '" + worldId + "', " + mapFileName + ": ";
        MapEntrance entrance;
        entrance.mapFileName = mapFileName;
        entrance.targetMapFileName = toLowerCopy(trimmedCell(row, 4));
        int32_t eventId = 0;
        int32_t x = 0;
        int32_t y = 0;

        if (!parseInteger(trimmedCell(row, 1), eventId) || eventId < 0 || !parseInteger(trimmedCell(row, 2), x)
            || !parseInteger(trimmedCell(row, 3), y))
        {
            error = where + "Event, X and Y must be whole numbers";
            return false;
        }

        entrance.eventId = uint32_t(eventId);
        entrance.x = float(x);
        entrance.y = float(y);
        const MapStatsEntry *pMap = mapStats.findByFileName(mapFileName);

        if (pMap == nullptr || toLowerCopy(pMap->worldId) != toLowerCopy(worldId))
        {
            error = where + "the map is not one of the world's own maps";
            return false;
        }

        // The markers are drawn where the reveal mask of an outdoor map says the party has been.
        if (!mapFileName.ends_with(".odm"))
        {
            error = where + "entrances are marked on outdoor maps only";
            return false;
        }

        const MapStatsEntry *pTarget = mapStats.findByFileName(entrance.targetMapFileName);

        if (pTarget == nullptr)
        {
            error = where + "no map_stats row for the target '" + entrance.targetMapFileName + "'";
            return false;
        }

        entrance.name = trimmedCell(row, 5);

        if (entrance.name.empty())
        {
            entrance.name = pTarget->name;
        }

        m_entries.push_back(std::move(entrance));
    }

    return true;
}

const std::vector<MapEntrance> &MapEntranceTable::entries() const
{
    return m_entries;
}

std::vector<size_t> MapEntranceTable::entranceIndicesOn(const std::string &mapFileName) const
{
    const std::string key = toLowerCopy(mapFileName);
    std::vector<size_t> indices;

    for (size_t index = 0; index < m_entries.size(); ++index)
    {
        if (m_entries[index].mapFileName == key)
        {
            indices.push_back(index);
        }
    }

    return indices;
}
}
