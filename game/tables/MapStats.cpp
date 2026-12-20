#include "game/tables/MapStats.h"

#include "game/maps/MapIdentity.h"
#include "game/tables/MergedBaseTables.h"

#include <yaml-cpp/yaml.h>

#include <algorithm>
#include <cctype>
#include <iostream>
#include <optional>
#include <sstream>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>

namespace OpenYAMM::Game
{
namespace
{
constexpr size_t MapIdColumn = 0;
constexpr size_t NameColumn = 1;
constexpr size_t FileNameColumn = 2;
constexpr size_t RespawnIntervalDaysColumn = 6;
constexpr size_t PerceptionDifficultyColumn = 5;
constexpr size_t BaseStealingFineColumn = 8;
constexpr size_t DisarmDifficultyColumn = 9;
constexpr size_t TrapDamageD20DiceCountColumn = 10;
constexpr size_t NavigationMapFileNameColumn = 0;
constexpr size_t NavigationMinXColumn = 1;
constexpr size_t NavigationMaxXColumn = 2;
constexpr size_t NavigationMinYColumn = 3;
constexpr size_t NavigationMaxYColumn = 4;
constexpr size_t NavigationNorthMapColumn = 5;
constexpr size_t NavigationNorthTravelDaysColumn = 6;
constexpr size_t NavigationNorthHeadingColumn = 7;
constexpr size_t NavigationSouthMapColumn = 8;
constexpr size_t NavigationSouthTravelDaysColumn = 9;
constexpr size_t NavigationSouthHeadingColumn = 10;
constexpr size_t NavigationEastMapColumn = 11;
constexpr size_t NavigationEastTravelDaysColumn = 12;
constexpr size_t NavigationEastHeadingColumn = 13;
constexpr size_t NavigationWestMapColumn = 14;
constexpr size_t NavigationWestTravelDaysColumn = 15;
constexpr size_t NavigationWestHeadingColumn = 16;
constexpr size_t NavigationNorthArrivalXColumn = 17;
constexpr size_t NavigationNorthArrivalYColumn = 18;
constexpr size_t NavigationNorthArrivalZColumn = 19;
constexpr size_t NavigationSouthArrivalXColumn = 20;
constexpr size_t NavigationSouthArrivalYColumn = 21;
constexpr size_t NavigationSouthArrivalZColumn = 22;
constexpr size_t NavigationEastArrivalXColumn = 23;
constexpr size_t NavigationEastArrivalYColumn = 24;
constexpr size_t NavigationEastArrivalZColumn = 25;
constexpr size_t NavigationWestArrivalXColumn = 26;
constexpr size_t NavigationWestArrivalYColumn = 27;
constexpr size_t NavigationWestArrivalZColumn = 28;
constexpr size_t TreasureLevelColumn = 11;
constexpr size_t EncounterChanceColumn = 12;
constexpr size_t Encounter1ChanceColumn = 13;
constexpr size_t Encounter2ChanceColumn = 14;
constexpr size_t Encounter3ChanceColumn = 15;
constexpr size_t Encounter1PictureColumn = 16;
constexpr size_t Encounter1NameColumn = 17;
constexpr size_t Encounter1DifficultyColumn = 18;
constexpr size_t Encounter1CountColumn = 19;
constexpr size_t Encounter2PictureColumn = 20;
constexpr size_t Encounter2NameColumn = 21;
constexpr size_t Encounter2DifficultyColumn = 22;
constexpr size_t Encounter2CountColumn = 23;
constexpr size_t Encounter3PictureColumn = 24;
constexpr size_t Encounter3NameColumn = 25;
constexpr size_t Encounter3DifficultyColumn = 26;
constexpr size_t Encounter3CountColumn = 27;
constexpr size_t RedbookTrackColumn = 28;
constexpr size_t EnvironmentColumn = 29;
constexpr size_t AreaIdColumn = 32;
constexpr size_t InAreaColumn = 33;
constexpr size_t WorldIdColumn = 34;
constexpr int MergedOutdoorBoundsMinX = -23143;
constexpr int MergedOutdoorBoundsMaxX = 23143;
constexpr int MergedOutdoorBoundsMinY = -23143;
constexpr int MergedOutdoorBoundsMaxY = 23143;

std::string getColumnValue(const std::vector<std::string> &row, size_t index)
{
    if (index >= row.size())
    {
        return {};
    }

    return row[index];
}

std::string trimCopy(const std::string &value)
{
    size_t start = 0;
    size_t end = value.size();

    while (start < end && std::isspace(static_cast<unsigned char>(value[start])))
    {
        ++start;
    }

    while (end > start && std::isspace(static_cast<unsigned char>(value[end - 1])))
    {
        --end;
    }

    return value.substr(start, end - start);
}

bool parseCountRange(const std::string &value, int &minCount, int &maxCount)
{
    const std::string trimmedValue = trimCopy(value);

    if (trimmedValue.empty())
    {
        minCount = 0;
        maxCount = 0;
        return true;
    }

    const size_t dashPosition = trimmedValue.find('-');

    if (dashPosition == std::string::npos)
    {
        try
        {
            minCount = std::stoi(trimmedValue);
            maxCount = minCount;
        }
        catch (...)
        {
            return false;
        }

        return true;
    }

    try
    {
        minCount = std::stoi(trimCopy(trimmedValue.substr(0, dashPosition)));
        maxCount = std::stoi(trimCopy(trimmedValue.substr(dashPosition + 1)));
    }
    catch (...)
    {
        return false;
    }

    return true;
}

bool parseIntegerLocal(const std::string &value, int &result)
{
    const std::string trimmedValue = trimCopy(value);

    if (trimmedValue.empty())
    {
        result = 0;
        return true;
    }

    size_t processedCharacters = 0;

    try
    {
        result = std::stoi(trimmedValue, &processedCharacters);
    }
    catch (...)
    {
        return false;
    }

    return processedCharacters == trimmedValue.size();
}

std::string lowercaseCopy(const std::string &value)
{
    std::string result = value;
    std::transform(
        result.begin(),
        result.end(),
        result.begin(),
        [](unsigned char character)
        {
            return static_cast<char>(std::tolower(character));
        });
    return result;
}

std::vector<std::string> splitString(const std::string &value, char separator)
{
    std::vector<std::string> parts;
    std::stringstream stream(value);
    std::string part;

    while (std::getline(stream, part, separator))
    {
        parts.push_back(trimCopy(part));
    }

    return parts;
}

// The destination edge the party enters by. MMerge's "left" and "right" enter by the east and west start
// decorations respectively (Erathia's "left" leads to Tatalia's only start, "east start").
std::optional<MapBoundaryEdge> parseMergedOutdoorTravelSide(const std::string &value)
{
    const std::string side = lowercaseCopy(trimCopy(value));

    if (side == "up" || side == "1")
    {
        return MapBoundaryEdge::North;
    }

    if (side == "down" || side == "2")
    {
        return MapBoundaryEdge::South;
    }

    if (side == "left" || side == "3")
    {
        return MapBoundaryEdge::East;
    }

    if (side == "right" || side == "4")
    {
        return MapBoundaryEdge::West;
    }

    return std::nullopt;
}

bool parseRequiredQBitsAny(const std::string &value, std::vector<uint32_t> &qbits)
{
    qbits.clear();

    for (const std::string &part : splitString(value, '|'))
    {
        if (part.empty())
        {
            continue;
        }

        int parsedQBit = 0;

        if (!parseIntegerLocal(part, parsedQBit) || parsedQBit <= 0)
        {
            return false;
        }

        qbits.push_back(static_cast<uint32_t>(parsedQBit));
    }

    return true;
}

bool applyTransitionRequirements(
    const std::string &requirements,
    MapEdgeTransition &transition,
    std::string &errorMessage)
{
    for (const std::string &part : splitString(requirements, ';'))
    {
        if (part.empty())
        {
            continue;
        }

        const size_t equalsPosition = part.find('=');

        if (equalsPosition == std::string::npos)
        {
            errorMessage = "missing '=' in transition requirement: " + part;
            return false;
        }

        const std::string key = lowercaseCopy(trimCopy(part.substr(0, equalsPosition)));
        const std::string value = trimCopy(part.substr(equalsPosition + 1));
        const std::string lowerValue = lowercaseCopy(value);

        if (key == "surface")
        {
            if (lowerValue == "land")
            {
                transition.requiredOriginSurface = MapTransitionSurfaceRequirement::Land;
            }
            else if (lowerValue == "water")
            {
                transition.requiredOriginSurface = MapTransitionSurfaceRequirement::Water;
            }
            else
            {
                errorMessage = "invalid transition surface requirement: " + value;
                return false;
            }
        }
        else if (key == "qbit" || key == "qbits")
        {
            if (!parseRequiredQBitsAny(value, transition.requiredQuestBitsAny))
            {
                errorMessage = "invalid transition qbit requirement: " + value;
                return false;
            }
        }
        else
        {
            errorMessage = "unknown transition requirement: " + key;
            return false;
        }
    }

    return true;
}

bool parseEncounterInfo(
    const std::vector<std::string> &row,
    MapEncounterInfo &encounterInfo,
    size_t chanceColumn,
    size_t pictureColumn,
    size_t nameColumn,
    size_t difficultyColumn,
    size_t countColumn
)
{
    int chance = 0;
    int difficulty = 0;
    int minCount = 0;
    int maxCount = 0;

    if (!parseIntegerLocal(getColumnValue(row, chanceColumn), chance)
        || !parseIntegerLocal(getColumnValue(row, difficultyColumn), difficulty)
        || !parseCountRange(getColumnValue(row, countColumn), minCount, maxCount))
    {
        return false;
    }

    encounterInfo.chance = chance;
    encounterInfo.pictureName = getColumnValue(row, pictureColumn);
    encounterInfo.monsterName = getColumnValue(row, nameColumn);
    encounterInfo.difficulty = difficulty;
    encounterInfo.minCount = minCount;
    encounterInfo.maxCount = maxCount;
    return true;
}

std::optional<MapBoundaryEdge> parseNavigationEdgeByColumn(size_t mapColumn)
{
    switch (mapColumn)
    {
        case NavigationNorthMapColumn:
            return MapBoundaryEdge::North;

        case NavigationSouthMapColumn:
            return MapBoundaryEdge::South;

        case NavigationEastMapColumn:
            return MapBoundaryEdge::East;

        case NavigationWestMapColumn:
            return MapBoundaryEdge::West;

        default:
            return std::nullopt;
    }
}

size_t navigationTravelDaysColumn(MapBoundaryEdge edge)
{
    switch (edge)
    {
        case MapBoundaryEdge::North:
            return NavigationNorthTravelDaysColumn;

        case MapBoundaryEdge::South:
            return NavigationSouthTravelDaysColumn;

        case MapBoundaryEdge::East:
            return NavigationEastTravelDaysColumn;

        case MapBoundaryEdge::West:
            return NavigationWestTravelDaysColumn;
    }

    return NavigationNorthTravelDaysColumn;
}

size_t navigationHeadingColumn(MapBoundaryEdge edge)
{
    switch (edge)
    {
        case MapBoundaryEdge::North:
            return NavigationNorthHeadingColumn;

        case MapBoundaryEdge::South:
            return NavigationSouthHeadingColumn;

        case MapBoundaryEdge::East:
            return NavigationEastHeadingColumn;

        case MapBoundaryEdge::West:
            return NavigationWestHeadingColumn;
    }

    return NavigationNorthHeadingColumn;
}

size_t navigationArrivalXColumn(MapBoundaryEdge edge)
{
    switch (edge)
    {
        case MapBoundaryEdge::North:
            return NavigationNorthArrivalXColumn;

        case MapBoundaryEdge::South:
            return NavigationSouthArrivalXColumn;

        case MapBoundaryEdge::East:
            return NavigationEastArrivalXColumn;

        case MapBoundaryEdge::West:
            return NavigationWestArrivalXColumn;
    }

    return NavigationNorthArrivalXColumn;
}

size_t navigationArrivalYColumn(MapBoundaryEdge edge)
{
    switch (edge)
    {
        case MapBoundaryEdge::North:
            return NavigationNorthArrivalYColumn;

        case MapBoundaryEdge::South:
            return NavigationSouthArrivalYColumn;

        case MapBoundaryEdge::East:
            return NavigationEastArrivalYColumn;

        case MapBoundaryEdge::West:
            return NavigationWestArrivalYColumn;
    }

    return NavigationNorthArrivalYColumn;
}

size_t navigationArrivalZColumn(MapBoundaryEdge edge)
{
    switch (edge)
    {
        case MapBoundaryEdge::North:
            return NavigationNorthArrivalZColumn;

        case MapBoundaryEdge::South:
            return NavigationSouthArrivalZColumn;

        case MapBoundaryEdge::East:
            return NavigationEastArrivalZColumn;

        case MapBoundaryEdge::West:
            return NavigationWestArrivalZColumn;
    }

    return NavigationNorthArrivalZColumn;
}

bool applyMergedOutdoorTravelDirection(
    MapStatsEntry &entry,
    MapBoundaryEdge edge,
    const MergedOutdoorTravelDirection &direction,
    bool straightTravel)
{
    std::optional<MapEdgeTransition> *pTransition = entry.edgeTransition(edge);

    if (pTransition == nullptr)
    {
        return true;
    }

    if (direction.mapName.empty())
    {
        pTransition->reset();
        return true;
    }

    MapEdgeTransition transition = {};
    transition.destinationMapFileName = direction.mapName;
    transition.travelDays = static_cast<int>(direction.days.value_or(0));
    transition.straightTravel = straightTravel;
    transition.arrivalSide = parseMergedOutdoorTravelSide(direction.side);
    // Straight travel keeps the party's own heading, as MMerge does; the arrival is mirrored from the departure.
    // Otherwise the party enters at the destination's start decoration for that side.
    transition.useMapStartPosition = !straightTravel || !transition.arrivalSide.has_value();

    std::string errorMessage;

    if (!applyTransitionRequirements(direction.requirements, transition, errorMessage))
    {
        std::cerr << "merged outdoor travel row for " << entry.fileName << " has invalid requirements: "
            << errorMessage << '\n';
        return false;
    }

    *pTransition = std::move(transition);
    return true;
}
}

std::string mapStartPointName(std::optional<MapBoundaryEdge> side)
{
    if (!side.has_value())
    {
        return {};
    }

    switch (*side)
    {
        case MapBoundaryEdge::North:
            return "north start";

        case MapBoundaryEdge::South:
            return "south start";

        case MapBoundaryEdge::East:
            return "east start";

        case MapBoundaryEdge::West:
            return "west start";
    }

    return {};
}

const std::optional<MapEdgeTransition> *MapStatsEntry::edgeTransition(MapBoundaryEdge edge) const
{
    switch (edge)
    {
        case MapBoundaryEdge::North:
            return &northTransition;

        case MapBoundaryEdge::South:
            return &southTransition;

        case MapBoundaryEdge::East:
            return &eastTransition;

        case MapBoundaryEdge::West:
            return &westTransition;
    }

    return &northTransition;
}

const std::optional<MapEdgeTransition> *MapStatsEntry::edgeTransitionAt(
    MapBoundaryEdge edge, float x, float y, uint32_t &sourceId) const
{
    const float along = edge == MapBoundaryEdge::North || edge == MapBoundaryEdge::South ? x : y;

    for (size_t index = 0; index < edgeSpans.size(); ++index)
    {
        const MapEdgeSpan &span = edgeSpans[index];

        if (span.edge == edge && along >= float(span.from) && along < float(span.to))
        {
            sourceId = uint32_t(edge) + 4 * uint32_t(index + 1);
            return &span.transition;
        }
    }

    sourceId = uint32_t(edge);
    return edgeTransition(edge);
}

const std::optional<MapEdgeTransition> *MapStatsEntry::mapTransitionAtSource(uint32_t sourceId) const
{
    const MapBoundaryEdge edge = mapTransitionSourceEdge(sourceId);

    if (sourceId < 4)
    {
        return edgeTransition(edge);
    }

    const size_t index = sourceId / 4 - 1;
    return index < edgeSpans.size() && edgeSpans[index].edge == edge ? &edgeSpans[index].transition : nullptr;
}

MapBoundaryEdge mapTransitionSourceEdge(uint32_t sourceId)
{
    return static_cast<MapBoundaryEdge>(sourceId % 4);
}

std::optional<MapEdgeTransition> *MapStatsEntry::edgeTransition(MapBoundaryEdge edge)
{
    switch (edge)
    {
        case MapBoundaryEdge::North:
            return &northTransition;

        case MapBoundaryEdge::South:
            return &southTransition;

        case MapBoundaryEdge::East:
            return &eastTransition;

        case MapBoundaryEdge::West:
            return &westTransition;
    }

    return &northTransition;
}

bool MapStats::loadFromRows(const std::vector<std::vector<std::string>> &rows, const std::string &worldId)
{
    m_entries.clear();

    for (const std::vector<std::string> &row : rows)
    {
        if (!isDataRow(row))
        {
            continue;
        }

        MapStatsEntry entry = {};

        if (!parseInteger(row[MapIdColumn], entry.id))
        {
            std::cerr << "MapStats row has invalid map id: " << row[MapIdColumn] << '\n';
            return false;
        }

        const std::string encounterChanceValue = getColumnValue(row, EncounterChanceColumn);
        const std::string redbookTrackValue = getColumnValue(row, RedbookTrackColumn);

        if (!parseInteger(getColumnValue(row, RespawnIntervalDaysColumn), entry.respawnIntervalDays))
        {
            std::cerr << "MapStats row has invalid respawn interval for map id " << entry.id << '\n';
            return false;
        }

        if (!parseInteger(getColumnValue(row, PerceptionDifficultyColumn), entry.perceptionDifficulty))
        {
            std::cerr << "MapStats row has invalid perception difficulty for map id " << entry.id << '\n';
            return false;
        }

        if (!parseInteger(getColumnValue(row, BaseStealingFineColumn), entry.baseStealingFine))
        {
            std::cerr << "MapStats row has invalid base stealing fine for map id " << entry.id << '\n';
            return false;
        }

        if (!parseInteger(getColumnValue(row, DisarmDifficultyColumn), entry.disarmDifficulty))
        {
            std::cerr << "MapStats row has invalid disarm difficulty for map id " << entry.id << '\n';
            return false;
        }

        if (!parseInteger(getColumnValue(row, TrapDamageD20DiceCountColumn), entry.trapDamageD20DiceCount))
        {
            std::cerr << "MapStats row has invalid trap damage dice for map id " << entry.id << '\n';
            return false;
        }

        if (!parseInteger(getColumnValue(row, TreasureLevelColumn), entry.treasureLevel))
        {
            std::cerr << "MapStats row has invalid treasure level for map id " << entry.id << '\n';
            return false;
        }

        if (!parseInteger(encounterChanceValue, entry.encounterChance))
        {
            std::cerr << "MapStats row has invalid encounter chance for map id " << entry.id << '\n';
            return false;
        }

        if (!parseInteger(redbookTrackValue, entry.redbookTrack))
        {
            std::cerr << "MapStats row has invalid redbook track for map id " << entry.id << '\n';
            return false;
        }

        if (!parseEncounterInfo(
                row,
                entry.encounter1,
                Encounter1ChanceColumn,
                Encounter1PictureColumn,
                Encounter1NameColumn,
                Encounter1DifficultyColumn,
                Encounter1CountColumn)
            || !parseEncounterInfo(
                row,
                entry.encounter2,
                Encounter2ChanceColumn,
                Encounter2PictureColumn,
                Encounter2NameColumn,
                Encounter2DifficultyColumn,
                Encounter2CountColumn)
            || !parseEncounterInfo(
                row,
                entry.encounter3,
                Encounter3ChanceColumn,
                Encounter3PictureColumn,
                Encounter3NameColumn,
                Encounter3DifficultyColumn,
                Encounter3CountColumn))
        {
            std::cerr << "MapStats row has invalid encounter data for map id " << entry.id << '\n';
            return false;
        }

        entry.name = getColumnValue(row, NameColumn);
        entry.fileName = getColumnValue(row, FileNameColumn);
        const std::string explicitWorldId = trimCopy(getColumnValue(row, WorldIdColumn));
        entry.explicitWorldId = !explicitWorldId.empty();
        entry.worldId = explicitWorldId.empty()
            ? inferWorldIdFromMapFileName(entry.fileName, worldId)
            : normalizeWorldId(explicitWorldId);
        entry.canonicalId = buildCanonicalMapId(entry.worldId, entry.fileName);
        entry.environmentName = getColumnValue(row, EnvironmentColumn);
        entry.areaId = 0;
        parseIntegerLocal(getColumnValue(row, AreaIdColumn), entry.areaId);
        entry.isTopLevelArea = !getColumnValue(row, InAreaColumn).empty();

        m_entries.push_back(entry);
    }

    if (m_entries.empty())
    {
        std::cerr << "MapStats contains no typed entries.\n";
        return false;
    }

    return true;
}

bool MapStats::applyMergedBolsterMaps(const MergedBolsterMapTable &bolsterMaps,
    const std::unordered_map<uint32_t, uint32_t> &derivedContinents)
{
    for (MapStatsEntry &entry : m_entries)
    {
        const MergedBolsterMapEntry *pBolsterMap = bolsterMaps.findById(static_cast<uint32_t>(entry.id));

        if (pBolsterMap != nullptr && pBolsterMap->continent != 0)
        {
            entry.mergedContinentId = pBolsterMap->continent;
        }
        else if (const auto derived = derivedContinents.find(static_cast<uint32_t>(entry.id));
                 derived != derivedContinents.end())
        {
            entry.mergedContinentId = derived->second;
        }
    }

    return true;
}

void MapStats::applyMergedContinentSettings(const MergedContinentSettingTable &continentSettings)
{
    for (MapStatsEntry &entry : m_entries)
    {
        const MergedContinentSettingEntry *pContinent = continentSettings.findById(entry.mergedContinentId);
        entry.reputationTurnsGuards = pContinent != nullptr && pContinent->reputationAffectsGuards;
    }
}

bool MapStats::applyOutdoorNavigationRows(const std::vector<std::vector<std::string>> &rows)
{
    for (const std::vector<std::string> &row : rows)
    {
        const std::string fileName = trimCopy(getColumnValue(row, NavigationMapFileNameColumn));

        if (fileName.empty() || fileName[0] == '/')
        {
            continue;
        }

        MapStatsEntry *pEntry = findMutableByFileName(fileName);

        if (pEntry == nullptr)
        {
            std::cerr << "Map navigation row references unknown map file: " << fileName << '\n';
            return false;
        }

        MapBounds bounds = {};
        bounds.enabled = true;

        if (!parseIntegerLocal(getColumnValue(row, NavigationMinXColumn), bounds.minX)
            || !parseIntegerLocal(getColumnValue(row, NavigationMaxXColumn), bounds.maxX)
            || !parseIntegerLocal(getColumnValue(row, NavigationMinYColumn), bounds.minY)
            || !parseIntegerLocal(getColumnValue(row, NavigationMaxYColumn), bounds.maxY))
        {
            std::cerr << "Map navigation row has invalid bounds for map file: " << fileName << '\n';
            return false;
        }

        if (bounds.minX > bounds.maxX || bounds.minY > bounds.maxY)
        {
            std::cerr << "Map navigation row has inverted bounds for map file: " << fileName << '\n';
            return false;
        }

        pEntry->outdoorBounds = bounds;

        for (size_t mapColumn : {
                 NavigationNorthMapColumn,
                 NavigationSouthMapColumn,
                 NavigationEastMapColumn,
                 NavigationWestMapColumn})
        {
            const std::optional<MapBoundaryEdge> edge = parseNavigationEdgeByColumn(mapColumn);

            if (!edge.has_value())
            {
                continue;
            }

            std::optional<MapEdgeTransition> *pTransition = pEntry->edgeTransition(*edge);

            if (pTransition == nullptr)
            {
                continue;
            }

            const std::string destinationMap = trimCopy(getColumnValue(row, mapColumn));

            if (destinationMap.empty() || destinationMap == "0")
            {
                pTransition->reset();
                continue;
            }

            MapEdgeTransition transition = {};
            transition.destinationMapFileName = destinationMap;

            int travelDays = 0;

            if (!parseIntegerLocal(getColumnValue(row, navigationTravelDaysColumn(*edge)), travelDays))
            {
                std::cerr << "Map navigation row has invalid travel days for map file: " << fileName << '\n';
                return false;
            }

            transition.travelDays = std::max(0, travelDays);
            const std::string headingValue = trimCopy(getColumnValue(row, navigationHeadingColumn(*edge)));

            if (!headingValue.empty() && headingValue != "0")
            {
                int directionDegrees = 0;

                if (!parseIntegerLocal(headingValue, directionDegrees))
                {
                    std::cerr << "Map navigation row has invalid heading for map file: " << fileName << '\n';
                    return false;
                }

                transition.directionDegrees = directionDegrees;
            }

            const std::string arrivalXValue = trimCopy(getColumnValue(row, navigationArrivalXColumn(*edge)));
            const std::string arrivalYValue = trimCopy(getColumnValue(row, navigationArrivalYColumn(*edge)));
            const std::string arrivalZValue = trimCopy(getColumnValue(row, navigationArrivalZColumn(*edge)));
            const bool hasExplicitArrivalPosition =
                !arrivalXValue.empty() || !arrivalYValue.empty() || !arrivalZValue.empty();

            if (hasExplicitArrivalPosition)
            {
                int arrivalX = 0;
                int arrivalY = 0;
                int arrivalZ = 0;

                if (!parseIntegerLocal(arrivalXValue, arrivalX)
                    || !parseIntegerLocal(arrivalYValue, arrivalY)
                    || !parseIntegerLocal(arrivalZValue, arrivalZ))
                {
                    std::cerr << "Map navigation row has invalid arrival position for map file: " << fileName << '\n';
                    return false;
                }

                transition.arrivalX = arrivalX;
                transition.arrivalY = arrivalY;
                transition.arrivalZ = arrivalZ;
                transition.useMapStartPosition = false;
            }

            *pTransition = std::move(transition);
        }
    }

    return true;
}

bool MapStats::applyMergedOutdoorTravels(const MergedOutdoorTravelTable &outdoorTravels)
{
    for (const MergedOutdoorTravelEntry &outdoorTravel : outdoorTravels.entries())
    {
        MapStatsEntry *pEntry = findMutableByFileName(outdoorTravel.keyMap);

        if (pEntry == nullptr)
        {
            std::cerr << "merged outdoor travel row references unknown map file: " << outdoorTravel.keyMap << '\n';
            return false;
        }

        MapBounds bounds = {};
        bounds.enabled = true;
        bounds.minX = MergedOutdoorBoundsMinX;
        bounds.maxX = MergedOutdoorBoundsMaxX;
        bounds.minY = MergedOutdoorBoundsMinY;
        bounds.maxY = MergedOutdoorBoundsMaxY;
        pEntry->outdoorBounds = bounds;

        if (!applyMergedOutdoorTravelDirection(
                *pEntry,
                MapBoundaryEdge::North,
                outdoorTravel.up,
                outdoorTravel.straightTravel)
            || !applyMergedOutdoorTravelDirection(
                *pEntry,
                MapBoundaryEdge::South,
                outdoorTravel.down,
                outdoorTravel.straightTravel)
            || !applyMergedOutdoorTravelDirection(
                *pEntry,
                MapBoundaryEdge::West,
                outdoorTravel.left,
                outdoorTravel.straightTravel)
            || !applyMergedOutdoorTravelDirection(
                *pEntry,
                MapBoundaryEdge::East,
                outdoorTravel.right,
                outdoorTravel.straightTravel))
        {
            return false;
        }
    }

    return true;
}

bool MapStats::applyEdgeSpans(const std::string &worldId, const std::string &yamlText, std::string &errorMessage)
{
    YAML::Node root;

    try
    {
        root = YAML::Load(yamlText);
    }
    catch (const YAML::Exception &exception)
    {
        errorMessage = exception.what();
        return false;
    }

    const YAML::Node spans = root["edge_spans"];

    if (!spans || !spans.IsSequence())
    {
        errorMessage = "no edge_spans list";
        return false;
    }

    for (const YAML::Node &node : spans)
    {
        const std::string mapName = node["map"].as<std::string>("");
        const std::string label = "span of " + (mapName.empty() ? std::string("(no map)") : mapName) + ": ";
        MapStatsEntry *pEntry = findMutableByFileName(mapName);

        if (pEntry == nullptr || pEntry->worldId != normalizeWorldId(worldId))
        {
            errorMessage = label + "not a map of world " + worldId;
            return false;
        }

        const std::string edgeName = lowercaseCopy(node["edge"].as<std::string>(""));
        std::optional<MapBoundaryEdge> edge;

        if (edgeName == "north")
        {
            edge = MapBoundaryEdge::North;
        }
        else if (edgeName == "south")
        {
            edge = MapBoundaryEdge::South;
        }
        else if (edgeName == "east")
        {
            edge = MapBoundaryEdge::East;
        }
        else if (edgeName == "west")
        {
            edge = MapBoundaryEdge::West;
        }

        if (!edge)
        {
            errorMessage = label + "edge '" + edgeName + "' is not north, south, east or west";
            return false;
        }

        MapEdgeSpan span = {};
        span.edge = *edge;
        MapEdgeTransition transition = {};

        try
        {
            span.from = node["from"].as<int>();
            span.to = node["to"].as<int>();
            transition.destinationMapFileName = node["to_map"].as<std::string>();
            transition.travelDays = node["days"].as<int>(0);

            if (const YAML::Node at = node["at"])
            {
                if (!at.IsSequence() || at.size() != 3)
                {
                    errorMessage = label + "at is not [x, y, z]";
                    return false;
                }

                transition.useMapStartPosition = false;
                transition.arrivalX = at[0].as<int>();
                transition.arrivalY = at[1].as<int>();
                transition.arrivalZ = at[2].as<int>();
            }

            if (const YAML::Node facing = node["facing"])
            {
                // MM units, as evt.MoveToMap's: 2048 a full turn.
                transition.directionDegrees = ((facing.as<int>() % 2048 + 2048) % 2048) * 360 / 2048;
            }
        }
        catch (const YAML::Exception &exception)
        {
            errorMessage = label + exception.what();
            return false;
        }

        transition.arrivalSide = parseMergedOutdoorTravelSide(node["side"].as<std::string>(""));
        const MapStatsEntry *pDestination = findByFileName(transition.destinationMapFileName);

        if (span.from >= span.to || pDestination == nullptr || transition.travelDays < 0
            || (transition.useMapStartPosition && !transition.arrivalSide))
        {
            errorMessage = label + (span.from >= span.to ? "from is not below to"
                : pDestination == nullptr ? "to_map " + transition.destinationMapFileName + " is no known map"
                : transition.travelDays < 0 ? "days below 0"
                : "neither at nor a side (up, down, left, right)");
            return false;
        }

        transition.destinationMapFileName = pDestination->fileName;

        for (const MapEdgeSpan &other : pEntry->edgeSpans)
        {
            if (other.edge == span.edge && span.from < other.to && other.from < span.to)
            {
                errorMessage = label + edgeName + " spans overlap";
                return false;
            }
        }

        span.transition = std::move(transition);
        pEntry->edgeSpans.push_back(std::move(span));
    }

    return true;
}

bool MapStats::applyWorldOwnership(const std::vector<std::pair<std::string, std::string>> &worldMapFiles)
{
    std::unordered_map<std::string, std::string> ownerByFileName;
    std::unordered_set<std::string> sharedFileNames;

    for (const auto &[worldId, fileName] : worldMapFiles)
    {
        const std::string normalizedFileName = normalizeFileName(fileName);
        const std::string normalizedWorldId = normalizeWorldId(worldId);
        const auto [iterator, inserted] = ownerByFileName.emplace(normalizedFileName, normalizedWorldId);

        if (!inserted && iterator->second != normalizedWorldId)
        {
            sharedFileNames.insert(normalizedFileName);
        }
    }

    for (MapStatsEntry &entry : m_entries)
    {
        if (entry.explicitWorldId)
        {
            continue;
        }

        const std::string normalizedFileName = normalizeFileName(entry.fileName);

        if (sharedFileNames.contains(normalizedFileName))
        {
            std::cerr << "MapStats map " << entry.fileName
                      << " is shipped by more than one world; set its world id column\n";
            return false;
        }

        const auto owner = ownerByFileName.find(normalizedFileName);

        if (owner != ownerByFileName.end())
        {
            entry.worldId = owner->second;
            entry.canonicalId = buildCanonicalMapId(entry.worldId, entry.fileName);
        }
    }

    return true;
}

bool MapStats::applyOpenAirMaps(const std::string &worldId, const std::vector<std::string> &fileNames)
{
    for (const std::string &fileName : fileNames)
    {
        MapStatsEntry *pEntry = findMutableByFileName(fileName);
        const std::string normalizedFileName = normalizeFileName(fileName);

        if (pEntry == nullptr || pEntry->worldId != normalizeWorldId(worldId)
            || !normalizedFileName.ends_with(".blv"))
        {
            std::cerr << "world.yml openAirMaps of " << worldId << ": " << fileName
                      << " is not a BLV map of that world\n";
            return false;
        }

        pEntry->openAir = true;
    }

    return true;
}

bool MapStats::applyNoTeleportMaps(const std::string &worldId, const std::vector<std::string> &fileNames)
{
    for (const std::string &fileName : fileNames)
    {
        MapStatsEntry *pEntry = findMutableByFileName(fileName);

        if (pEntry == nullptr || pEntry->worldId != normalizeWorldId(worldId))
        {
            std::cerr << "world.yml noTeleportMaps of " << worldId << ": " << fileName << " is not a map of that world\n";
            return false;
        }

        pEntry->noTeleport = true;
    }

    return true;
}

std::vector<std::pair<std::string, std::string>> MapStats::legacyCanonicalIdRenames() const
{
    std::vector<std::pair<std::string, std::string>> renames;

    for (const MapStatsEntry &entry : m_entries)
    {
        // Before world ownership, maps without an explicit world were assigned by file name alone.
        const std::string legacyCanonicalId =
            buildCanonicalMapId(inferWorldIdFromMapFileName(entry.fileName, DefaultWorldId), entry.fileName);

        if (!entry.explicitWorldId && legacyCanonicalId != entry.canonicalId)
        {
            renames.emplace_back(legacyCanonicalId, entry.canonicalId);
        }
    }

    return renames;
}

const std::vector<MapStatsEntry> &MapStats::getEntries() const
{
    return m_entries;
}

const MapStatsEntry *MapStats::findById(uint32_t id) const
{
    for (const MapStatsEntry &entry : m_entries)
    {
        if (entry.id >= 0 && static_cast<uint32_t>(entry.id) == id)
        {
            return &entry;
        }
    }

    return nullptr;
}

bool MapStats::setContentOwner(const std::string &fileName, const std::string &modId)
{
    MapStatsEntry *pEntry = findMutableByFileName(fileName);

    if (pEntry == nullptr)
    {
        return false;
    }

    pEntry->contentOwner = modId;
    return true;
}

const MapStatsEntry *MapStats::findByFileName(const std::string &fileName) const
{
    const std::string normalizedFileName = normalizeFileName(fileName);

    for (const MapStatsEntry &entry : m_entries)
    {
        if (normalizeFileName(entry.fileName) == normalizedFileName)
        {
            return &entry;
        }
    }

    return nullptr;
}

bool MapStats::isDataRow(const std::vector<std::string> &row)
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

bool MapStats::parseInteger(const std::string &value, int &result)
{
    const std::string trimmedValue = trimCopy(value);

    if (trimmedValue.empty())
    {
        result = 0;
        return true;
    }

    size_t processedCharacters = 0;

    try
    {
        result = std::stoi(trimmedValue, &processedCharacters);
    }
    catch (...)
    {
        return false;
    }

    return processedCharacters == trimmedValue.size();
}

std::string MapStats::normalizeFileName(const std::string &value)
{
    std::string result = trimCopy(value);

    for (char &character : result)
    {
        character = static_cast<char>(std::tolower(static_cast<unsigned char>(character)));
    }

    return result;
}

MapStatsEntry *MapStats::findMutableByFileName(const std::string &fileName)
{
    const std::string normalizedFileName = normalizeFileName(fileName);

    for (MapStatsEntry &entry : m_entries)
    {
        if (normalizeFileName(entry.fileName) == normalizedFileName)
        {
            return &entry;
        }
    }

    return nullptr;
}
}
