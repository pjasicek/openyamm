#include "game/outdoor/OutdoorWindowLights.h"

#include "game/events/ScriptedEventProgram.h"
#include "game/gameplay/HouseInteraction.h"
#include "game/outdoor/OutdoorMapData.h"
#include "game/tables/HouseTable.h"

#include <algorithm>
#include <cmath>
#include <initializer_list>
#include <optional>

namespace OpenYAMM::Game
{
namespace
{
constexpr int MinutesPerDay = 24 * 60;
constexpr int WakeMinute = 6 * 60;

// A well-mixed 32-bit hash (lowbias32), so neighbouring BModel indices give unrelated values.
uint32_t mixHash(uint32_t value)
{
    value ^= value >> 16;
    value *= 0x7feb352du;
    value ^= value >> 15;
    value *= 0x846ca68bu;
    value ^= value >> 16;
    return value;
}

// A uniform value in (0, 1] from a hash.
float unitInterval(uint32_t hash)
{
    return (float(hash >> 8) + 1.0f) / 16777216.0f;
}

// The house an event enters, or nullptr.
const HouseEntry *houseOfEvent(uint16_t eventId, const ScriptedEventProgram *pLocalProgram,
    const ScriptedEventProgram *pGlobalProgram, const HouseTable &houseTable)
{
    for (const ScriptedEventProgram *pProgram : {pLocalProgram, pGlobalProgram})
    {
        if (pProgram == nullptr)
        {
            continue;
        }
        const std::optional<ScriptedEventProgram::ContextActionMetadata> metadata =
            pProgram->getContextActionMetadata(eventId);
        if (metadata && metadata->kind == "enter_house" && metadata->houseId)
        {
            return houseTable.get(*metadata->houseId);
        }
    }
    return nullptr;
}

WindowLightFootprint footprintOf(const OutdoorBModel &bmodel)
{
    WindowLightFootprint footprint = {};
    if (bmodel.vertices.empty())
    {
        return footprint;
    }
    footprint.minX = footprint.maxX = bmodel.vertices.front().x;
    footprint.minY = footprint.maxY = bmodel.vertices.front().y;
    for (const OutdoorBModelVertex &vertex : bmodel.vertices)
    {
        footprint.minX = std::min(footprint.minX, vertex.x);
        footprint.maxX = std::max(footprint.maxX, vertex.x);
        footprint.minY = std::min(footprint.minY, vertex.y);
        footprint.maxY = std::max(footprint.maxY, vertex.y);
    }
    return footprint;
}
}

std::vector<int> windowLightHostBusinesses(const std::vector<WindowLightFootprint> &footprints)
{
    std::vector<int> hosts(footprints.size(), -1);
    for (size_t index = 0; index < footprints.size(); ++index)
    {
        const WindowLightFootprint &part = footprints[index];
        if (part.hasDoor)
        {
            continue;
        }
        int64_t bestOverlap = 0;
        for (size_t other = 0; other < footprints.size(); ++other)
        {
            const WindowLightFootprint &business = footprints[other];
            if (other == index || !business.isBusiness)
            {
                continue;
            }
            const int overlapX = std::min(part.maxX, business.maxX) - std::max(part.minX, business.minX);
            const int overlapY = std::min(part.maxY, business.maxY) - std::max(part.minY, business.minY);
            if (overlapX < WindowLightFootprint::MinOverlap || overlapY < WindowLightFootprint::MinOverlap)
            {
                continue;
            }
            const int64_t overlap = int64_t(overlapX) * overlapY;
            if (overlap > bestOverlap)
            {
                bestOverlap = overlap;
                hosts[index] = int(other);
            }
        }
    }
    return hosts;
}

int windowLightBedtimeMinute(size_t bModelIndex)
{
    // A normal deviate from two uniforms of the index (Box-Muller), the same every night.
    const uint32_t seed = uint32_t(bModelIndex) * 2u;
    const float radius = std::sqrt(-2.0f * std::log(unitInterval(mixHash(seed + 1u))));
    const float angle = 6.2831853f * unitInterval(mixHash(seed + 2u));
    const int bedtime =
        WindowLightMeanBedtimeMinute + int(std::lround(radius * std::cos(angle) * WindowLightBedtimeSpreadMinutes));
    return std::clamp(bedtime, WindowLightEarliestBedtimeMinute, WindowLightLatestBedtimeMinute);
}

float windowLightLevel(const HouseEntry *pBusiness, int bedtimeMinute, float gameMinutes)
{
    if (pBusiness != nullptr)
    {
        return isHouseOpenAtGameMinute(*pBusiness, gameMinutes) ? OutdoorWindowLights::AwakeLevel
                                                                 : OutdoorWindowLights::AsleepLevel;
    }
    // The night runs from the morning's wake-up past midnight, so a bedtime after midnight (past 1440) compares.
    int minuteOfNight = int(std::fmod(std::max(gameMinutes, 0.0f), float(MinutesPerDay)));
    if (minuteOfNight < WakeMinute)
    {
        minuteOfNight += MinutesPerDay;
    }
    return minuteOfNight >= bedtimeMinute ? OutdoorWindowLights::AsleepLevel : OutdoorWindowLights::AwakeLevel;
}

void OutdoorWindowLights::build(const OutdoorMapData &mapData, const ScriptedEventProgram *pLocalProgram,
    const ScriptedEventProgram *pGlobalProgram, const HouseTable &houseTable)
{
    m_levels = filledLevels();
    m_buildings.assign(std::min(mapData.bmodels.size(), MaxBuildings), Building {});
    std::vector<WindowLightFootprint> footprints(m_buildings.size());
    for (size_t bModelIndex = 0; bModelIndex < m_buildings.size(); ++bModelIndex)
    {
        Building &building = m_buildings[bModelIndex];
        WindowLightFootprint &footprint = footprints[bModelIndex];
        footprint = footprintOf(mapData.bmodels[bModelIndex]);
        building.allNight = std::find(mapData.windowLightsAllNight.begin(), mapData.windowLightsAllNight.end(),
            mapData.bmodels[bModelIndex].name) != mapData.windowLightsAllNight.end();
        for (const OutdoorBModelFace &face : mapData.bmodels[bModelIndex].faces)
        {
            const HouseEntry *pHouse = face.cogTriggeredNumber != 0
                ? houseOfEvent(face.cogTriggeredNumber, pLocalProgram, pGlobalProgram, houseTable) : nullptr;
            if (pHouse == nullptr)
            {
                continue;
            }
            footprint.hasDoor = true;
            if (resolveHouseServiceType(*pHouse) != HouseServiceType::None)
            {
                building.pBusiness = pHouse;
                footprint.isBusiness = true;
                break;
            }
        }
    }
    // A part of a building without a door of its own (a tavern's back wing) keeps the hours of the business it
    // stands in.
    const std::vector<int> hosts = windowLightHostBusinesses(footprints);
    for (size_t bModelIndex = 0; bModelIndex < m_buildings.size(); ++bModelIndex)
    {
        m_buildings[bModelIndex].bedtimeMinute = windowLightBedtimeMinute(bModelIndex);
        if (hosts[bModelIndex] >= 0)
        {
            m_buildings[bModelIndex].pBusiness = m_buildings[size_t(hosts[bModelIndex])].pBusiness;
        }
    }
}

void OutdoorWindowLights::clear()
{
    m_buildings.clear();
    m_levels = filledLevels();
}

void OutdoorWindowLights::update(float gameMinutes)
{
    for (size_t index = 0; index < m_buildings.size(); ++index)
    {
        const Building &building = m_buildings[index];
        m_levels[index / 4][index % 4] = building.allNight
            ? AwakeLevel
            : windowLightLevel(building.pBusiness, building.bedtimeMinute, gameMinutes);
    }
}

const OutdoorWindowLights::Levels &OutdoorWindowLights::levels() const
{
    return m_levels;
}

float OutdoorWindowLights::level(size_t bModelIndex) const
{
    return bModelIndex < MaxBuildings ? m_levels[bModelIndex / 4][bModelIndex % 4] : AwakeLevel;
}

OutdoorWindowLights::Levels OutdoorWindowLights::filledLevels()
{
    Levels levels = {};
    for (std::array<float, 4> &group : levels)
    {
        group.fill(AwakeLevel);
    }
    return levels;
}
}
