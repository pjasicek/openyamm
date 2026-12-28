#include "game/maps/SaveGame.h"
#include "game/maps/SaveSections.h"
#include "tests/SaveIndoorResetCarryCuts.h"

#include <doctest/doctest.h>

#include <cstddef>
#include <cstdint>
#include <cstring>
#include <optional>
#include <string>
#include <vector>

using namespace OpenYAMM::Game;

namespace
{
constexpr CharacterResistanceSet AllResistances =
    {.fire = 1, .air = 2, .water = 3, .earth = 4, .mind = 5, .body = 6, .spirit = 7, .light = 8, .dark = 9,
     .physical = 10, .magic = 11};

void checkImmunities(const CharacterResistanceImmunitySet &immunities, bool lower, bool higher)
{
    CHECK_EQ(immunities.fire, lower);
    CHECK_EQ(immunities.spirit, lower);
    CHECK_EQ(immunities.light, higher);
    CHECK_EQ(immunities.dark, higher);
    CHECK_EQ(immunities.physical, higher);
    CHECK_EQ(immunities.magic, higher);
}
}

TEST_CASE("a save keeps every resistance and immunity of a character (GH-243)")
{
    GameSaveData save = {};
    Character &member = save.party.members.emplace_back();
    member.baseResistances = AllResistances;
    member.permanentBonuses.resistances = AllResistances;
    member.temporaryEventBonuses.resistances = AllResistances;
    member.magicalBonuses.resistances = AllResistances;
    member.permanentImmunities =
        {.fire = true, .spirit = true, .light = true, .dark = true, .physical = true, .magic = true};
    member.magicalImmunities = member.permanentImmunities;
    save.party.adventurersInnMembers.emplace_back().character = member;

    std::string error;
    const std::optional<GameSaveData> restored = SaveSections::decodeGame(SaveSections::encodeGame(save), error);
    REQUIRE_MESSAGE(restored.has_value(), error);
    REQUIRE_EQ(restored->party.members.size(), 1u);
    REQUIRE_EQ(restored->party.adventurersInnMembers.size(), 1u);

    for (const Character *pCharacter :
         {&restored->party.members.front(), &restored->party.adventurersInnMembers.front().character})
    {
        CHECK(pCharacter->baseResistances == AllResistances);
        CHECK(pCharacter->permanentBonuses.resistances == AllResistances);
        CHECK(pCharacter->temporaryEventBonuses.resistances == AllResistances);
        CHECK(pCharacter->magicalBonuses.resistances == AllResistances);
        checkImmunities(pCharacter->permanentImmunities, true, true);
        checkImmunities(pCharacter->magicalImmunities, true, true);
    }
}

TEST_CASE("a version 243 save loads with the resistances it has and without the four it lacks (GH-243)")
{
    GameSaveData save = {};
    CharacterResistanceSet lower = AllResistances;
    lower.light = lower.dark = lower.physical = lower.magic = 0;
    Character &member = save.party.members.emplace_back();
    member.name = "Before";
    member.baseResistances = lower;
    member.permanentBonuses.resistances = lower;
    member.magicalBonuses.resistances = lower;
    member.permanentImmunities = {.fire = true, .spirit = true};
    member.level = 42;
    member.recoverySecondsRemaining = 1.5f;
    save.party.members.push_back(member);
    save.party.members.back().name = "Second";
    save.party.gold = 4321;

    std::vector<uint8_t> bytes = SaveIndoorResetCarryCuts::serialize(save);
    const std::vector<size_t> cuts = SaveIndoorResetCarryCuts::higherResistanceOffsets(save);
    REQUIRE_FALSE(cuts.empty());

    for (auto it = cuts.rbegin(); it != cuts.rend(); ++it)
    {
        bytes.erase(bytes.begin() + std::ptrdiff_t(*it));
    }

    const uint32_t version = 243;
    std::memcpy(bytes.data() + 8, &version, sizeof(version));
    std::string error;
    const std::optional<GameSaveData> restored = SaveSections::decodeGame(bytes, error);
    REQUIRE_MESSAGE(restored.has_value(), error);
    CHECK_EQ(restored->sourceSaveVersion, version);
    CHECK_EQ(restored->party.gold, 4321);
    REQUIRE_EQ(restored->party.members.size(), 2u);
    CHECK_EQ(restored->party.members.back().name, "Second");

    for (const Character &character : restored->party.members)
    {
        CHECK(character.baseResistances == lower);
        CHECK(character.permanentBonuses.resistances == lower);
        CHECK(character.magicalBonuses.resistances == lower);
        checkImmunities(character.permanentImmunities, true, false);
        CHECK_EQ(character.level, 42);
        CHECK_EQ(character.recoverySecondsRemaining, 1.5f);
    }
}
