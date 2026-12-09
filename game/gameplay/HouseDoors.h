#pragma once

#include <cstdint>
#include <map>
#include <optional>
#include <unordered_map>
#include <utility>
#include <vector>

namespace OpenYAMM::Game
{
class ScriptedEventProgram;

// A house door of the loaded map: a map event that enters the house (its contextActions enter_house) at the centre of
// the faces and decorations that carry the event, z at their top, (normalX, normalY) the way the door faces (zero when
// unknown). Each such event is one door, so a house with two entrances has two.
struct GameplayHouseDoor
{
    uint32_t houseId = 0;
    uint16_t eventId = 0;
    float x = 0.0f;
    float y = 0.0f;
    float z = 0.0f;
    float normalX = 0.0f;
    float normalY = 0.0f;
};

// Gathers the doors of a map from its faces and decorations: the world runtime adds every one that carries an event,
// and the events that enter a house become doors.
class GameplayHouseDoorCollector
{
public:
    explicit GameplayHouseDoorCollector(const std::optional<ScriptedEventProgram> *pLocalProgram);

    // Whether the event enters a house (the face or decoration carrying it is part of a door).
    bool entersHouse(uint16_t eventId) const;
    // A face or decoration of the event at (x, y), its top at topZ, facing (normalX, normalY) when known.
    void add(uint16_t eventId, float x, float y, float topZ, float normalX = 0.0f, float normalY = 0.0f);
    std::vector<GameplayHouseDoor> doors() const;

private:
    struct Accumulator
    {
        float x = 0.0f;
        float y = 0.0f;
        float topZ = 0.0f;
        float normalX = 0.0f;
        float normalY = 0.0f;
        uint32_t count = 0;
    };

    std::unordered_map<uint16_t, uint32_t> m_houseIdsByEventId;
    std::map<uint16_t, Accumulator> m_accumulators;
};
}
