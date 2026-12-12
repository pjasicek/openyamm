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
// its faces' events enters. A BModel without a door of its own that overlaps a business's ground plan (a tavern's
// back wing) is part of that business. A business's windows are lit while it is open; every other building (homes,
// buildings without a door event) is lit in the evening and goes to sleep at its own time between 23:00 and 02:30,
// around midnight, until 06:00.
// A building the scene names in rendering.window_lights_all_night (a manned guard tower) stays lit all night.
// Asleep or closed, the windows keep a faint glow in the red of embers. The shader multiplies the night factor by this
// level and turns the firelight toward embers as it drops.
class OutdoorWindowLights
{
public:
    // Buildings past this BModel index keep fully lit windows (the shader's u_windowLights holds four per vector).
    static constexpr size_t MaxBuildings = 256;
    static constexpr float AwakeLevel = 1.0f;
    static constexpr float AsleepLevel = 0.09f;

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
        bool allNight = false;
    };

    std::vector<Building> m_buildings;
    Levels m_levels = filledLevels();

    static Levels filledLevels();
};

// A BModel's ground plan (world units) and whether one of its faces is a door: an event that enters a house, and
// whether that house is a business.
struct WindowLightFootprint
{
    // Parts of one building overlap by more than this on both axes; neighbours in a row only touch.
    static constexpr int MinOverlap = 64;

    int minX = 0;
    int maxX = 0;
    int minY = 0;
    int maxY = 0;
    bool hasDoor = false;
    bool isBusiness = false;
};

// For each part without a door: the business whose ground plan overlaps it most, or -1. Parts with a door of their
// own (a business or a home) keep their own hours.
std::vector<int> windowLightHostBusinesses(const std::vector<WindowLightFootprint> &footprints);

// Homes go to sleep around midnight (counted from the start of the evening, past 1440 after midnight): normally
// distributed with this spread (one standard deviation) and held between the earliest and the latest bedtime, so
// every home is lit until 23:00 (a home drawn earlier goes to sleep then) and the last goes dark at 02:30, when
// nearly every tavern has closed.
constexpr int WindowLightMeanBedtimeMinute = 24 * 60;
constexpr float WindowLightBedtimeSpreadMinutes = 60.0f;
constexpr int WindowLightEarliestBedtimeMinute = 23 * 60;
constexpr int WindowLightLatestBedtimeMinute = 26 * 60 + 30;

// The minute a home's lights go down, counted from the start of its evening (past 1440 after midnight): drawn from
// its BModel index, the same every night.
int windowLightBedtimeMinute(size_t bModelIndex);
// A building's window light at a game time: pBusiness (or nullptr for a home) and its bedtime.
float windowLightLevel(const HouseEntry *pBusiness, int bedtimeMinute, float gameMinutes);
}
