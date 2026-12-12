#include "doctest/doctest.h"

#include "game/outdoor/OutdoorMapData.h"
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

TEST_CASE("window lights: homes go to sleep around midnight, between 23:00 and 02:30")
{
    // Normally distributed around 00:00 with a spread of an hour; a home drawn before 23:00 sleeps at 23:00, the
    // last at 02:30.
    int atEarliest = 0;
    int beforeMidnight = 0;
    int afterOne = 0;
    constexpr size_t Count = 4096;
    for (size_t bModelIndex = 0; bModelIndex < Count; ++bModelIndex)
    {
        const int bedtime = windowLightBedtimeMinute(bModelIndex);
        CHECK(bedtime >= 23 * 60);
        CHECK(bedtime <= 26 * 60 + 30);
        CHECK(bedtime == windowLightBedtimeMinute(bModelIndex));
        atEarliest += bedtime == 23 * 60 ? 1 : 0;
        beforeMidnight += bedtime < 24 * 60 ? 1 : 0;
        afterOne += bedtime > 25 * 60 ? 1 : 0;
    }
    // About 16 % below one spread (held at 23:00), half before midnight, 16 % past one spread (01:00).
    CHECK(double(atEarliest) / Count > 0.13);
    CHECK(double(atEarliest) / Count < 0.19);
    CHECK(double(beforeMidnight) / Count > 0.46);
    CHECK(double(beforeMidnight) / Count < 0.54);
    CHECK(double(afterOne) / Count > 0.13);
    CHECK(double(afterOne) / Count < 0.19);
}

TEST_CASE("window lights: homes sleep from their bedtime, past midnight too, until 06:00")
{
    const int bedtime = 22 * 60 + 30;
    CHECK(windowLightLevel(nullptr, bedtime, gameMinutesAt(3, 21, 0)) == OutdoorWindowLights::AwakeLevel);
    CHECK(windowLightLevel(nullptr, bedtime, gameMinutesAt(3, 22, 29)) == OutdoorWindowLights::AwakeLevel);
    CHECK(windowLightLevel(nullptr, bedtime, gameMinutesAt(3, 22, 30)) == OutdoorWindowLights::AsleepLevel);
    CHECK(windowLightLevel(nullptr, bedtime, gameMinutesAt(4, 3, 0)) == OutdoorWindowLights::AsleepLevel);
    CHECK(windowLightLevel(nullptr, bedtime, gameMinutesAt(4, 6, 0)) == OutdoorWindowLights::AwakeLevel);
    // Asleep is dim, never dark.
    CHECK(OutdoorWindowLights::AsleepLevel > 0.0f);

    // A bedtime after midnight: still awake at 23:59 and at 00:10, asleep from 00:20 until morning.
    const int lateBedtime = 24 * 60 + 20;
    CHECK(windowLightLevel(nullptr, lateBedtime, gameMinutesAt(3, 23, 59)) == OutdoorWindowLights::AwakeLevel);
    CHECK(windowLightLevel(nullptr, lateBedtime, gameMinutesAt(4, 0, 10)) == OutdoorWindowLights::AwakeLevel);
    CHECK(windowLightLevel(nullptr, lateBedtime, gameMinutesAt(4, 0, 20)) == OutdoorWindowLights::AsleepLevel);
    CHECK(windowLightLevel(nullptr, lateBedtime, gameMinutesAt(4, 5, 59)) == OutdoorWindowLights::AsleepLevel);
    CHECK(windowLightLevel(nullptr, lateBedtime, gameMinutesAt(4, 6, 0)) == OutdoorWindowLights::AwakeLevel);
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

TEST_CASE("window lights: a part without a door keeps the hours of the business it stands in")
{
    // New Sorpigal's tavern: the front with the door and the back wing (BModels 80 and 79).
    WindowLightFootprint tavernFront = {-9024, -8320, -9234, -8146, true, true};
    WindowLightFootprint tavernBack = {-8736, -7136, -9234, -8146, false, false};
    // A home in a row next to the back wing: touching, not overlapping.
    WindowLightFootprint rowHome = {-7136, -6400, -9234, -8146, false, false};
    // A home with a door of its own inside the tavern's plan keeps its own hours.
    WindowLightFootprint homeWithDoor = {-8900, -8500, -9200, -8800, true, false};

    const std::vector<int> hosts = windowLightHostBusinesses({tavernFront, tavernBack, rowHome, homeWithDoor});
    CHECK(hosts[0] == -1);
    CHECK(hosts[1] == 0);
    CHECK(hosts[2] == -1);
    CHECK(hosts[3] == -1);
}

TEST_CASE("window lights: buildings without a level stay fully lit")
{
    OutdoorWindowLights lights;
    lights.update(gameMinutesAt(1, 23, 59));
    CHECK(lights.level(0) == OutdoorWindowLights::AwakeLevel);
    CHECK(lights.level(OutdoorWindowLights::MaxBuildings) == OutdoorWindowLights::AwakeLevel);
}

TEST_CASE("window lights: a building the scene keeps lit all night never goes to sleep")
{
    // New Sorpigal's Dragon Tower is manned all night; a home next to it sleeps.
    OutdoorMapData mapData;
    mapData.bmodels.resize(2);
    mapData.bmodels[0].name = "AntiFlyE3W";
    mapData.bmodels[1].name = "SmallHouse";
    mapData.windowLightsAllNight = {"AntiFlyE3W"};
    OutdoorWindowLights lights;
    lights.build(mapData, nullptr, nullptr, HouseTable {});
    for (int hour : {21, 23, 2, 5})
    {
        lights.update(gameMinutesAt(hour < 12 ? 4 : 3, hour, 59));
        CHECK(lights.level(0) == OutdoorWindowLights::AwakeLevel);
    }
    lights.update(gameMinutesAt(4, 4, 0));
    CHECK(lights.level(1) == OutdoorWindowLights::AsleepLevel);
}
