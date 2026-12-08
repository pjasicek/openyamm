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
constexpr int EarliestBedtimeMinute = 22 * 60;
constexpr int WakeMinute = 6 * 60;

const HouseEntry *businessOfEvent(uint16_t eventId, const ScriptedEventProgram *pLocalProgram,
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
        if (!metadata || metadata->kind != "enter_house" || !metadata->houseId)
        {
            continue;
        }
        const HouseEntry *pHouse = houseTable.get(*metadata->houseId);
        return pHouse != nullptr && resolveHouseServiceType(*pHouse) != HouseServiceType::None ? pHouse : nullptr;
    }
    return nullptr;
}
}

int windowLightBedtimeMinute(size_t bModelIndex)
{
    // A multiplicative hash, so neighbouring buildings do not go dark in index order.
    const uint32_t hash = (uint32_t(bModelIndex) + 1u) * 2654435761u;
    return EarliestBedtimeMinute + int((hash >> 16) % uint32_t(MinutesPerDay - EarliestBedtimeMinute));
}

float windowLightLevel(const HouseEntry *pBusiness, int bedtimeMinute, float gameMinutes)
{
    if (pBusiness != nullptr)
    {
        return isHouseOpenAtGameMinute(*pBusiness, gameMinutes) ? OutdoorWindowLights::AwakeLevel
                                                                 : OutdoorWindowLights::AsleepLevel;
    }
    const int minuteOfDay = int(std::fmod(std::max(gameMinutes, 0.0f), float(MinutesPerDay)));
    const bool asleep = minuteOfDay >= bedtimeMinute || minuteOfDay < WakeMinute;
    return asleep ? OutdoorWindowLights::AsleepLevel : OutdoorWindowLights::AwakeLevel;
}

void OutdoorWindowLights::build(const OutdoorMapData &mapData, const ScriptedEventProgram *pLocalProgram,
    const ScriptedEventProgram *pGlobalProgram, const HouseTable &houseTable)
{
    m_levels = filledLevels();
    m_buildings.assign(std::min(mapData.bmodels.size(), MaxBuildings), Building {});
    for (size_t bModelIndex = 0; bModelIndex < m_buildings.size(); ++bModelIndex)
    {
        Building &building = m_buildings[bModelIndex];
        building.bedtimeMinute = windowLightBedtimeMinute(bModelIndex);
        for (const OutdoorBModelFace &face : mapData.bmodels[bModelIndex].faces)
        {
            if (face.cogTriggeredNumber != 0)
            {
                building.pBusiness = businessOfEvent(face.cogTriggeredNumber, pLocalProgram, pGlobalProgram,
                    houseTable);
                if (building.pBusiness != nullptr)
                {
                    break;
                }
            }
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
        m_levels[index / 4][index % 4] =
            windowLightLevel(m_buildings[index].pBusiness, m_buildings[index].bedtimeMinute, gameMinutes);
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
