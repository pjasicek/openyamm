#include "doctest/doctest.h"

#include "game/maps/SaveGame.h"
#include "game/party/SpellIds.h"
#include "game/ui/GameplayUiController.h"
#include "game/ui/SpellbookUiLayout.h"
#include "tests/TestTempPath.h"

#include <filesystem>
#include <optional>
#include <string>

using OpenYAMM::Game::findSpellbookSchoolUiDefinition;
using OpenYAMM::Game::findSpellbookSchoolUiDefinitionForSpellId;
using OpenYAMM::Game::GameplayUiController;
using OpenYAMM::Game::GameSaveData;
using OpenYAMM::Game::loadGameDataFromPath;
using OpenYAMM::Game::saveGameDataToPath;
using OpenYAMM::Game::SpellbookSchoolUiDefinition;
using OpenYAMM::Game::SpellId;
using OpenYAMM::Game::spellbookSpellLayoutId;
using OpenYAMM::Game::spellIdValue;
using OpenYAMM::Game::statusTextReadingSeconds;

TEST_CASE("spellbook ui layout uses canonical school slot mapping")
{
    const SpellbookSchoolUiDefinition *pBodyDefinition =
        findSpellbookSchoolUiDefinition(GameplayUiController::SpellbookSchool::Body);
    const SpellbookSchoolUiDefinition *pLightDefinition =
        findSpellbookSchoolUiDefinition(GameplayUiController::SpellbookSchool::Light);
    const SpellbookSchoolUiDefinition *pMindDefinition =
        findSpellbookSchoolUiDefinition(GameplayUiController::SpellbookSchool::Mind);

    REQUIRE(pBodyDefinition != nullptr);
    REQUIRE(pLightDefinition != nullptr);
    REQUIRE(pMindDefinition != nullptr);

    CHECK_EQ(pBodyDefinition->firstSpellId, spellIdValue(SpellId::CureWeakness));
    CHECK_EQ(pLightDefinition->firstSpellId, spellIdValue(SpellId::LightBolt));
    CHECK_EQ(pMindDefinition->firstSpellId, spellIdValue(SpellId::Telepathy));

    CHECK_EQ(
        spellbookSpellLayoutId(GameplayUiController::SpellbookSchool::Body, 2),
        "SpellbookPageBodySpellHeal");
    CHECK_EQ(
        spellbookSpellLayoutId(GameplayUiController::SpellbookSchool::Body, 5),
        "SpellbookPageBodySpellRegeneration");
    CHECK_EQ(
        spellbookSpellLayoutId(GameplayUiController::SpellbookSchool::Body, 7),
        "SpellbookPageBodySpellHammerhands");
    CHECK_EQ(
        spellbookSpellLayoutId(GameplayUiController::SpellbookSchool::Light, 9),
        "SpellbookPageLightSpellHourofpower");
    CHECK_EQ(
        spellbookSpellLayoutId(GameplayUiController::SpellbookSchool::Mind, 2),
        "SpellbookPageMindSpellRemovefear");

    const SpellbookSchoolUiDefinition *pHourOfPowerDefinition =
        findSpellbookSchoolUiDefinitionForSpellId(spellIdValue(SpellId::HourOfPower));

    REQUIRE(pHourOfPowerDefinition != nullptr);
    CHECK(pHourOfPowerDefinition->school == GameplayUiController::SpellbookSchool::Light);
    CHECK(spellbookSpellLayoutId(GameplayUiController::SpellbookSchool::Light, 13).empty());
}

TEST_CASE("spellbook keeps its school and drops the selected spell when closed")
{
    GameplayUiController uiController = {};

    uiController.openSpellbook(GameplayUiController::SpellbookSchool::Body);
    uiController.spellbook().selectedSpellId = spellIdValue(SpellId::Heal);
    uiController.closeSpellbook();

    CHECK_FALSE(uiController.spellbook().active);
    CHECK(uiController.spellbook().school == GameplayUiController::SpellbookSchool::Body);
    CHECK_EQ(uiController.spellbook().selectedSpellId, 0u);
}

TEST_CASE("a character's spellbook page survives a save and load")
{
    GameSaveData save;
    save.party.members.resize(2);
    save.party.members[0].spellbookSchool = int32_t(GameplayUiController::SpellbookSchool::Body);
    const std::filesystem::path path = OpenYAMM::Tests::processTempPath("openyamm_spellbook_school.oysav");
    std::string error;
    REQUIRE_MESSAGE(saveGameDataToPath(path, save, error), error.c_str());
    const std::optional<GameSaveData> restored = loadGameDataFromPath(path, error);
    std::filesystem::remove(path);
    REQUIRE_MESSAGE(restored.has_value(), error.c_str());
    REQUIRE_EQ(restored->party.members.size(), 2u);
    CHECK_EQ(restored->party.members[0].spellbookSchool, int32_t(GameplayUiController::SpellbookSchool::Body));
    CHECK_EQ(restored->party.members[1].spellbookSchool, -1);
}

TEST_CASE("a long status line stays up long enough to read; a short one keeps the original 2 seconds")
{
    // Feedback F53 (2026-11-24): Xeen's event texts vanished before they could be read.
    GameplayUiController uiController = {};
    uiController.setStatusBarEvent("You found an item!", 2.0f);
    CHECK_EQ(uiController.statusBar().eventRemainingSeconds, doctest::Approx(2.0f));

    const std::string riverText =
        "The river roars in through the grate. The old sluice wall makes a catwalk across the race.";
    uiController.setStatusBarEvent(riverText, 2.0f);
    CHECK_EQ(uiController.statusBar().eventRemainingSeconds, doctest::Approx(float(riverText.size()) / 12.0f));
    // A script's longer time stays.
    uiController.setStatusBarEvent(riverText, 10.0f);
    CHECK_EQ(uiController.statusBar().eventRemainingSeconds, doctest::Approx(10.0f));
    // No time shows nothing, whatever the length.
    uiController.setStatusBarEvent(riverText, 0.0f);
    CHECK_FALSE(uiController.statusBarEventActive());

    CHECK_EQ(statusTextReadingSeconds(std::string(400, 'a')), doctest::Approx(12.0f));
    // Wide characters read slower: six ideographs (three bytes each) count as fifteen letters.
    CHECK_EQ(statusTextReadingSeconds("\xe4\xbd\xa0\xe5\xa5\xbd\xe4\xbd\xa0\xe5\xa5\xbd\xe4\xbd\xa0\xe5\xa5\xbd"),
        doctest::Approx(15.0f / 12.0f));
}

TEST_CASE("status bar hover text does not replace active event text")
{
    GameplayUiController uiController = {};

    uiController.setStatusBarHoverText("Old hover");
    CHECK_EQ(uiController.statusBar().hoverText, "Old hover");

    uiController.setStatusBarEvent("You found an item!", 2.0f);
    uiController.setStatusBarHoverText("New hover");

    CHECK(uiController.statusBarEventActive());
    CHECK_EQ(uiController.statusBar().eventText, "You found an item!");
    CHECK_EQ(uiController.statusBar().hoverText, "Old hover");

    uiController.updateStatusBarEvent(2.0f);
    CHECK_FALSE(uiController.statusBarEventActive());

    uiController.setStatusBarHoverText("New hover");
    CHECK_EQ(uiController.statusBar().hoverText, "New hover");
}

TEST_CASE("status bar hover text can clear while event text is active")
{
    GameplayUiController uiController = {};

    uiController.setStatusBarHoverText("Old hover");
    uiController.setStatusBarEvent("You found gold!", 2.0f);
    uiController.clearStatusBarHoverText();

    CHECK(uiController.statusBarEventActive());
    CHECK_EQ(uiController.statusBar().eventText, "You found gold!");
    CHECK(uiController.statusBar().hoverText.empty());
}

TEST_CASE("high priority status bar event resists normal overwrite until expiry")
{
    GameplayUiController uiController = {};

    uiController.setStatusBarEvent(
        "You have killed all of the Ogres",
        2.0f,
        GameplayUiController::StatusBarEventPriority::High);
    uiController.setStatusBarEvent("You are burning!", 2.0f);

    CHECK(uiController.statusBarEventActive());
    CHECK_EQ(uiController.statusBar().eventText, "You have killed all of the Ogres");

    uiController.setStatusBarEvent(
        "Another quest update",
        2.0f,
        GameplayUiController::StatusBarEventPriority::High);
    CHECK_EQ(uiController.statusBar().eventText, "Another quest update");

    uiController.updateStatusBarEvent(2.0f);
    CHECK_FALSE(uiController.statusBarEventActive());

    uiController.setStatusBarEvent("You are burning!", 2.0f);
    CHECK_EQ(uiController.statusBar().eventText, "You are burning!");
}
