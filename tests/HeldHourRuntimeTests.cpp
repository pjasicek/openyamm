#include "doctest/doctest.h"

#include "game/items/ItemEnchantTables.h"
#include "game/outdoor/OutdoorSunlight.h"
#include "game/outdoor/OutdoorWorldRuntime.h"
#include "game/tables/ItemTable.h"
#include "game/tables/MapStats.h"
#include "game/tables/MonsterProjectileTable.h"
#include "game/tables/MonsterTable.h"
#include "game/tables/ObjectTable.h"
#include "game/tables/SpellTable.h"
#include "game/ui/GameplayOverlayTypes.h"

#include <memory>
#include <optional>

// Kore W-1, a held hour per map (weather.yml hold_time): the world runtime's side. The parser and the chain are in
// WeatherModelTests.cpp; the scenarios in level_generation/projects/web_world2/kore/tests/engine/held_hour_*.yml.

using namespace OpenYAMM::Game;

TEST_CASE("a held hour keeps an outdoor map's atmosphere, baked weights and hour while the clock runs (Kore W-1)")
{
    const MapStatsEntry map = {};
    const MonsterTable monsters;
    const MonsterProjectileTable projectiles;
    const ObjectTable objects;
    const SpellTable spells;
    const ItemTable items;
    const StandardItemEnchantTable standardEnchants;
    const SpecialItemEnchantTable specialEnchants;

    // A map held at `hold` (nullopt: none) with the clock moved to `clockMinutes` on the third day.
    const auto atClock = [&](double clockMinutes, std::optional<float> hold)
    {
        OutdoorWeatherProfile profile = {};
        profile.weatherMap.holdMinuteOfDay = hold;
        auto pWorld = std::make_unique<OutdoorWorldRuntime>();
        pWorld->initialize(map, monsters, projectiles, objects, spells, items, nullptr, nullptr, standardEnchants,
            specialEnchants, nullptr, std::nullopt, std::nullopt, profile, std::nullopt);
        pWorld->advanceGameMinutes(float(2.0 * 1440.0 + clockMinutes - pWorld->gameMinutes()));
        return pWorld;
    };

    const std::unique_ptr<OutdoorWorldRuntime> morning = atClock(8.0 * 60.0 + 30.0, std::nullopt);
    const std::unique_ptr<OutdoorWorldRuntime> heldAtTwo = atClock(2.0 * 60.0, 510.0f);
    const std::unique_ptr<OutdoorWorldRuntime> night = atClock(2.0 * 60.0, std::nullopt);

    // The clock is the clock's; what the map shows is the held morning's.
    CHECK(heldAtTwo->gameMinutes() == doctest::Approx(night->gameMinutes()));
    CHECK(heldAtTwo->shownGameMinutes() == doctest::Approx(morning->gameMinutes()));
    CHECK(night->shownGameMinutes() == doctest::Approx(night->gameMinutes()));
    CHECK(heldAtTwo->currentHour() == 8);
    CHECK(night->currentHour() == 2);

    const OutdoorWorldRuntime::AtmosphereState &held = heldAtTwo->atmosphereState();
    const OutdoorWorldRuntime::AtmosphereState &day = morning->atmosphereState();
    CHECK_FALSE(held.isNight);
    CHECK(night->atmosphereState().isNight);
    CHECK(held.ambientBrightness == doctest::Approx(day.ambientBrightness));
    CHECK(held.fogDensity == doctest::Approx(day.fogDensity));
    CHECK(held.sunDirectionZ == doctest::Approx(day.sunDirectionZ));
    CHECK(held.visibilityDistance == doctest::Approx(day.visibilityDistance));
    CHECK(outdoorBakedLightingWeights(held)[0] == doctest::Approx(outdoorBakedLightingWeights(day)[0]));
    CHECK(outdoorBakedLightingWeights(held)[1] == doctest::Approx(outdoorBakedLightingWeights(day)[1]));
    CHECK(outdoorBakedLightingWeights(held)[0] > 0.5f);
    CHECK(outdoorBakedLightingWeights(night->atmosphereState())[0] == 0.0f);

    // Past midnight and noon the shown hour stays.
    heldAtTwo->advanceGameMinutes(23.0f * 60.0f);
    CHECK(heldAtTwo->currentHour() == 8);
    CHECK(heldAtTwo->atmosphereState().ambientBrightness == doctest::Approx(day.ambientBrightness));

    // A held night (the Rind) is night at the clock's noon.
    const std::unique_ptr<OutdoorWorldRuntime> heldNight = atClock(12.0 * 60.0, 0.0f);
    CHECK(heldNight->atmosphereState().isNight);
    CHECK(heldNight->currentHour() == 0);
    CHECK(outdoorBakedLightingWeights(heldNight->atmosphereState())[0] == 0.0f);
}
