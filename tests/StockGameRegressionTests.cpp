#include "doctest/doctest.h"
#include "game/events/EventRuntime.h"
#include "game/events/ScriptedEventProgram.h"
#include "game/gameplay/GameMechanics.h"
#include "game/maps/SaveGame.h"
#include "game/party/CampaignState.h"
#include "game/party/Party.h"
#include "game/tables/CharacterDollTable.h"
#include "tests/PartySpellTestHarness.h"
#include "tests/RegressionGameData.h"
#include "tests/TestTempPath.h"

#include <cctype>
#include <filesystem>
#include <fstream>
#include <iterator>
#include <optional>
#include <string>

// Stock-game controls for shared code the content mod work changed (review_5 finding 11): the shipped scripts and
// tables, no mod mounted.

using namespace OpenYAMM::Game;

namespace
{
std::string readSourceText(const std::filesystem::path &relativePath)
{
    std::ifstream stream(std::filesystem::path(OPENYAMM_SOURCE_DIR) / relativePath);
    REQUIRE_MESSAGE(stream.good(), relativePath.string().c_str());
    return std::string(std::istreambuf_iterator<char>(stream), std::istreambuf_iterator<char>());
}

std::string toLowerText(std::string text)
{
    for (char &character : text)
    {
        character = char(std::tolower(static_cast<unsigned char>(character)));
    }

    return text;
}

const OpenYAMM::Tests::RegressionGameData &requireGameData()
{
    REQUIRE_MESSAGE(OpenYAMM::Tests::regressionGameDataLoaded(), OpenYAMM::Tests::regressionGameDataFailure().c_str());
    return OpenYAMM::Tests::regressionGameData();
}
}

TEST_CASE("stock MM6: the sword in New Sorpigal's stone reads ActualMight with ageing on the stat and the amulet unscaled")
{
    // oute3.lua event 226: "The Sword won't budge!" below ActualMight 25, else the Claymore and the stone's sprite.
    // Package BF moved the event variable to the sheet's value (resolveCharacterDisplayedActualPrimaryStat): ageing
    // scales the character's own Might only, an item's bonus is added after (MM6 0x47da54).
    const OpenYAMM::Tests::RegressionGameData &gameData = requireGameData();
    std::string error;
    const std::optional<ScriptedEventProgram> program = ScriptedEventProgram::loadFromLuaText(
        readSourceText("assets_dev/engine/scripts/common/event_support.lua") + "\n"
            + readSourceText("assets_dev/worlds/mm6/events/maps/oute3.lua"),
        "@oute3.lua", ScriptedEventScope::Map, error);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());

    Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    REQUIRE(party.setActiveMemberIndex(0));
    Character &member = *party.member(0);
    member.might = 30;
    member.playedYears = 0;
    member.ageModifier = 0;

    const auto pullSword = [&]()
    {
        EventRuntime eventRuntime = {};
        EventRuntimeState runtimeState = {};
        runtimeState.mapFileName = "oute3.odm";
        REQUIRE(eventRuntime.executeEventById(program, std::nullopt, 226, runtimeState, &party));
        const bool budged = runtimeState.spriteOverrides.contains(339);
        const bool refused = !runtimeState.statusMessages.empty()
            && runtimeState.statusMessages.back() == "The Sword won't budge!";
        CHECK(budged != refused);
        // Pulled once, QBit 1326 keeps the event from running again: cleared for the next try.
        CHECK_EQ(party.campaign().hasQuestBit(1326), budged);
        party.campaign().setQuestBit(1326, false);
        return budged;
    };
    const auto actualMight = [&]()
    {
        return GameMechanics::resolveCharacterDisplayedActualPrimaryStat(member, 0x27, &gameData.itemTable,
            &gameData.standardItemEnchantTable, &gameData.specialItemEnchantTable);
    };
    const auto wearAmulet = [&](int power)
    {
        InventoryItem amulet;
        amulet.objectDescriptionId = 147;
        amulet.standardEnchantId = 1;
        amulet.standardEnchantPower = uint16_t(power);
        REQUIRE_EQ(gameData.itemTable.get(147)->equipStat, "Amulet");
        REQUIRE(party.forceEquippedItem(0, EquipmentSlot::Amulet, amulet));
    };

    // Young: 30 Might pulls it.
    member.birthYear = CharacterAgeReferenceYear - 20;
    CHECK_EQ(GameMechanics::characterAge(member), 20);
    CHECK_EQ(actualMight(), 30);
    CHECK(pullSword());

    // Sixty: Might to 75 %, 22; the stone holds.
    member.birthYear = CharacterAgeReferenceYear - 60;
    CHECK_EQ(GameMechanics::characterAge(member), 60);
    CHECK_EQ(actualMight(), 22);
    CHECK_FALSE(pullSword());

    // An amulet of Might +2 is one short (24); +3 reaches the threshold (25). Scaled with the stat it would be 24.
    wearAmulet(2);
    CHECK_EQ(actualMight(), 24);
    CHECK_FALSE(pullSword());
    wearAmulet(3);
    CHECK_EQ(actualMight(), 25);
    CHECK(pullSword());

    // A hundred and ten: 40 % of 30 is 12, plus the amulet's 3 is 15; the stone holds again.
    member.birthYear = CharacterAgeReferenceYear - 110;
    CHECK_EQ(actualMight(), 15);
    CHECK_FALSE(pullSword());
}

TEST_CASE("stock MM8: a roster recruit takes face, sex, race and voice from the doll table and keeps them across a save")
{
    // Party::recruitRosterMember applies the doll table's identity since package S (game/party/Party.cpp). The earlier
    // recruit tests (TableRegressionTests.cpp) set no doll table; the game always does.
    const OpenYAMM::Tests::RegressionGameData &gameData = requireGameData();

    struct Expected
    {
        uint32_t rosterId;
        const char *name;
        uint32_t characterDataId;
    };

    // Elsbeth Lamentia (vampire, picture 13), Arius (minotaur, picture 20), Ithilgore (dragon, picture 24).
    const Expected expectedRecruits[] = {{7, "Elsbeth Lamentia", 14}, {5, "Arius", 21}, {8, "Ithilgore", 25}};

    Party party = {};
    party.setItemTable(&gameData.itemTable);
    party.setItemEnchantTables(&gameData.standardItemEnchantTable, &gameData.specialItemEnchantTable);
    party.setClassMultiplierTable(&gameData.classMultiplierTable);
    party.setClassSkillTable(&gameData.classSkillTable);
    party.setCharacterDollTable(&gameData.characterDollTable);

    for (const Expected &expected : expectedRecruits)
    {
        const RosterEntry *pEntry = gameData.rosterTable.get(expected.rosterId);
        REQUIRE(pEntry != nullptr);
        CHECK_EQ(pEntry->name, expected.name);
        REQUIRE(party.recruitRosterMember(*pEntry));
    }

    REQUIRE_EQ(party.members().size(), 3u);

    const auto checkIdentity = [&](const Character &member, const Expected &expected)
    {
        INFO(expected.name);
        const RosterEntry *pEntry = gameData.rosterTable.get(expected.rosterId);
        const CharacterDollEntry *pDoll = gameData.characterDollTable.getCharacter(expected.characterDataId);
        REQUIRE(pEntry != nullptr);
        REQUIRE(pDoll != nullptr);
        CHECK_EQ(member.characterDataId, expected.characterDataId);
        CHECK_EQ(member.sexId, pDoll->defaultSex);
        REQUIRE(pDoll->raceId >= 0);
        CHECK_EQ(member.raceId, uint32_t(pDoll->raceId));
        // The roster row names the voice; the doll table's default is only for a recruit without one.
        CHECK_EQ(member.voiceId, pEntry->voiceId);
        // The face is the row's own art (Face pics prefix, "pc14-" for Elsbeth), as at party creation.
        REQUIRE_FALSE(pDoll->facePicturesPrefix.empty());
        CHECK_EQ(toLowerText(member.portraitTextureName), toLowerText(pDoll->facePicturesPrefix + "01"));
    };

    for (size_t index = 0; index < 3; ++index)
    {
        checkIdentity(*party.member(index), expectedRecruits[index]);
    }

    // The races differ (vampire, minotaur, dragon) and Elsbeth is the one woman: the doll table, not a default.
    CHECK_EQ(party.member(0)->sexId, 1u);
    CHECK_EQ(party.member(1)->sexId, 0u);
    CHECK_NE(party.member(0)->raceId, party.member(1)->raceId);
    CHECK_NE(party.member(1)->raceId, party.member(2)->raceId);

    GameSaveData saveData = {};
    saveData.mapFileName = "out01.odm";
    saveData.party = party.snapshot();
    const std::filesystem::path savePath = OpenYAMM::Tests::processTempPath("openyamm_stock_mm8_recruits.oysav");
    std::string error;
    REQUIRE_MESSAGE(saveGameDataToPath(savePath, saveData, error), error.c_str());
    const std::optional<GameSaveData> loaded = loadGameDataFromPath(savePath, error);
    std::filesystem::remove(savePath);
    REQUIRE_MESSAGE(loaded.has_value(), error.c_str());

    // What the save holds, and the party the game restores from it (with the doll table set again, as on a load).
    Party restored = {};
    restored.setItemTable(&gameData.itemTable);
    restored.setItemEnchantTables(&gameData.standardItemEnchantTable, &gameData.specialItemEnchantTable);
    restored.restoreSnapshot(loaded->party);
    restored.setCharacterDollTable(&gameData.characterDollTable);
    REQUIRE_EQ(restored.members().size(), 3u);

    for (size_t index = 0; index < 3; ++index)
    {
        checkIdentity(*restored.member(index), expectedRecruits[index]);
    }
}
