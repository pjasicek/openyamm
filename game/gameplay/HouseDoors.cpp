#include "game/gameplay/HouseDoors.h"

#include "game/events/ScriptedEventProgram.h"

#include <algorithm>
#include <cmath>

namespace OpenYAMM::Game
{
GameplayHouseDoorCollector::GameplayHouseDoorCollector(const std::optional<ScriptedEventProgram> *pLocalProgram)
{
    if (pLocalProgram == nullptr || !*pLocalProgram)
    {
        return;
    }

    for (const uint16_t eventId : (*pLocalProgram)->eventIds())
    {
        const std::optional<ScriptedEventProgram::ContextActionMetadata> action =
            (*pLocalProgram)->getContextActionMetadata(eventId);

        if (action && action->kind == "enter_house" && action->houseId && *action->houseId != 0)
        {
            m_houseIdsByEventId[eventId] = *action->houseId;
        }
    }
}

bool GameplayHouseDoorCollector::entersHouse(uint16_t eventId) const
{
    return eventId != 0 && m_houseIdsByEventId.contains(eventId);
}

void GameplayHouseDoorCollector::add(uint16_t eventId, float x, float y, float topZ, float normalX, float normalY)
{
    if (!entersHouse(eventId))
    {
        return;
    }

    Accumulator &accumulator = m_accumulators[eventId];
    accumulator.topZ = accumulator.count == 0 ? topZ : std::max(accumulator.topZ, topZ);
    accumulator.x += x;
    accumulator.y += y;
    accumulator.normalX += normalX;
    accumulator.normalY += normalY;
    ++accumulator.count;
}

std::vector<GameplayHouseDoor> GameplayHouseDoorCollector::doors() const
{
    std::vector<GameplayHouseDoor> doors;
    doors.reserve(m_accumulators.size());

    for (const auto &[eventId, accumulator] : m_accumulators)
    {
        const float count = float(accumulator.count);
        const float normalLength = std::hypot(accumulator.normalX, accumulator.normalY);
        GameplayHouseDoor door;
        door.houseId = m_houseIdsByEventId.at(eventId);
        door.eventId = eventId;
        door.x = accumulator.x / count;
        door.y = accumulator.y / count;
        door.z = accumulator.topZ;

        if (normalLength > 0.001f)
        {
            door.normalX = accumulator.normalX / normalLength;
            door.normalY = accumulator.normalY / normalLength;
        }

        doors.push_back(door);
    }

    return doors;
}
}
