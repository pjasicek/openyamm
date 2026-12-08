#include "doctest/doctest.h"

#include "game/outdoor/OutdoorWindowLights.h"
#include "game/tables/HouseTable.h"

using namespace OpenYAMM::Game;

namespace
{
float gameMinutesAt(int day, int hour, int minute)
{
    return float(day * 24 * 60 + hour * 60 + minute);
}
}

TEST_CASE("window lights: homes go to sleep between 22:00 and midnight and wake at 06:00")
{
    for (size_t bModelIndex = 0; bModelIndex < OutdoorWindowLights::MaxBuildings; ++bModelIndex)
    {
        const int bedtime = windowLightBedtimeMinute(bModelIndex);
        CHECK(bedtime >= 22 * 60);
        CHECK(bedtime < 24 * 60);
    }
    CHECK(windowLightBedtimeMinute(0) != windowLightBedtimeMinute(1));

    const int bedtime = 22 * 60 + 30;
    CHECK(windowLightLevel(nullptr, bedtime, gameMinutesAt(3, 21, 0)) == OutdoorWindowLights::AwakeLevel);
    CHECK(windowLightLevel(nullptr, bedtime, gameMinutesAt(3, 22, 29)) == OutdoorWindowLights::AwakeLevel);
    CHECK(windowLightLevel(nullptr, bedtime, gameMinutesAt(3, 22, 30)) == OutdoorWindowLights::AsleepLevel);
    CHECK(windowLightLevel(nullptr, bedtime, gameMinutesAt(4, 3, 0)) == OutdoorWindowLights::AsleepLevel);
    CHECK(windowLightLevel(nullptr, bedtime, gameMinutesAt(4, 6, 0)) == OutdoorWindowLights::AwakeLevel);
    // Asleep is dim, never dark.
    CHECK(OutdoorWindowLights::AsleepLevel > 0.0f);
}

TEST_CASE("window lights: a business is lit while it is open")
{
    HouseEntry shop = {};
    shop.openHour = 6;
    shop.closeHour = 18;
    CHECK(windowLightLevel(&shop, 23 * 60, gameMinutesAt(2, 12, 0)) == OutdoorWindowLights::AwakeLevel);
    CHECK(windowLightLevel(&shop, 23 * 60, gameMinutesAt(2, 20, 0)) == OutdoorWindowLights::AsleepLevel);

    // Open round the clock (a tavern): lit all night, past any bedtime.
    HouseEntry tavern = {};
    CHECK(windowLightLevel(&tavern, 22 * 60, gameMinutesAt(2, 23, 30)) == OutdoorWindowLights::AwakeLevel);

    // Open overnight.
    HouseEntry nightShop = {};
    nightShop.openHour = 20;
    nightShop.closeHour = 4;
    CHECK(windowLightLevel(&nightShop, 22 * 60, gameMinutesAt(2, 23, 30)) == OutdoorWindowLights::AwakeLevel);
    CHECK(windowLightLevel(&nightShop, 22 * 60, gameMinutesAt(2, 12, 0)) == OutdoorWindowLights::AsleepLevel);
}

TEST_CASE("window lights: buildings without a level stay fully lit")
{
    OutdoorWindowLights lights;
    lights.update(gameMinutesAt(1, 23, 59));
    CHECK(lights.level(0) == OutdoorWindowLights::AwakeLevel);
    CHECK(lights.level(OutdoorWindowLights::MaxBuildings) == OutdoorWindowLights::AwakeLevel);
}
