#pragma once

#include <array>
#include <cstddef>
#include <cstdint>
#include <vector>

namespace OpenYAMM::Game
{
class HouseTable;
class ScriptedEventProgram;
struct HouseEntry;
struct OutdoorMapData;

// How lit the windows of each outdoor building are at night (devdocs/SURFACE_MATERIALS_PLAN.md "Window lights").
// A building is a BModel; its business is the first house with a service (shop, temple, guild, tavern...) that one of
// its faces' events enters. A business's windows are lit while it is open; every other building (homes, buildings
// without a door event) is lit in the evening and goes to sleep at its own time between 22:00 and midnight until
// 06:00. Asleep or closed, the windows keep a faint glow. The shader multiplies the night factor by this level.
class OutdoorWindowLights
{
public:
    // Buildings past this BModel index keep fully lit windows (the shader's u_windowLights holds four per vector).
    static constexpr size_t MaxBuildings = 256;
    static constexpr float AwakeLevel = 1.0f;
    static constexpr float AsleepLevel = 0.12f;

    using Levels = std::array<std::array<float, 4>, MaxBuildings / 4>;

    void build(const OutdoorMapData &mapData, const ScriptedEventProgram *pLocalProgram,
        const ScriptedEventProgram *pGlobalProgram, const HouseTable &houseTable);
    void clear();
    // Sets the levels for a game time.
    void update(float gameMinutes);
    // Four buildings per vector, by BModel index.
    const Levels &levels() const;
    float level(size_t bModelIndex) const;

private:
    struct Building
    {
        const HouseEntry *pBusiness = nullptr;
        int bedtimeMinute = 0;
    };

    std::vector<Building> m_buildings;
    Levels m_levels = filledLevels();

    static Levels filledLevels();
};

// The minute of the day (22:00 to 23:59) a home's lights go down: spread by its BModel index, the same every night.
int windowLightBedtimeMinute(size_t bModelIndex);
// A building's window light at a game time: pBusiness (or nullptr for a home) and its bedtime.
float windowLightLevel(const HouseEntry *pBusiness, int bedtimeMinute, float gameMinutes);
}
