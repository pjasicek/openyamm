#include "doctest/doctest.h"
#include "engine/AssetFileSystem.h"
#include "engine/AssetScaleTier.h"
#include "engine/Localization.h"
#include "game/events/EventDialogContent.h"
#include "game/events/EventRuntime.h"
#include "game/events/ISceneEventContext.h"
#include "game/events/ScriptedEventProgram.h"
#include "game/events/ScriptedEventTimer.h"
#include "game/gameplay/GameMechanics.h"
#include "game/gameplay/GameplayMonsterSpawn.h"
#include "game/gameplay/ScriptedActorMoves.h"
#include "game/indoor/IndoorLightingRuntime.h"
#include "game/indoor/IndoorMapData.h"
#include "game/maps/SaveGame.h"
#include "game/party/Party.h"
#include "game/party/PartySpellSystem.h"
#include "game/party/SpellIds.h"
#include "game/rules/maw/MawRules.h"
#include "game/tables/SpellTable.h"
#include "game/ui/GameplayUiController.h"
#include "tests/PartySpellTestHarness.h"

#include <chrono>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <iterator>
#include <optional>
#include <sstream>
#include <string>

using namespace OpenYAMM::Game;

namespace
{
std::string eventSupportText()
{
    std::ifstream stream(
        std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/engine/scripts/common/event_support.lua");
    REQUIRE(stream.good());
    return std::string(std::istreambuf_iterator<char>(stream), std::istreambuf_iterator<char>());
}

// A scene that records the missiles events fire.
class MissileScene : public ISceneEventContext
{
public:
    std::vector<EventMissileRequest> missiles;

    float currentGameMinutes() const override
    {
        return 0.0f;
    }
    const MapDeltaData *mapDeltaData() const override
    {
        return nullptr;
    }
    MapDeltaData *mapDeltaData() override
    {
        return nullptr;
    }
    bool setFacetBit(uint32_t, uint32_t, bool) override
    {
        return false;
    }
    bool fireEventMissile(const EventMissileRequest &request) override
    {
        missiles.push_back(request);
        return request.missile == "CrownIon";
    }
    bool castEventSpell(uint32_t, uint32_t, uint32_t, int32_t, int32_t, int32_t, int32_t, int32_t, int32_t) override
    {
        return false;
    }
    bool summonMonsters(uint32_t, uint32_t, uint32_t, int32_t, int32_t, int32_t, uint32_t, uint32_t) override
    {
        return false;
    }
    bool summonEventItem(uint32_t, int32_t, int32_t, int32_t, int32_t, uint32_t, bool) override
    {
        return false;
    }
    bool summonEventObject(uint32_t, int32_t, int32_t, int32_t, int32_t, uint32_t, bool) override
    {
        return false;
    }
    bool checkMonstersKilled(uint32_t, uint32_t, uint32_t, bool) const override
    {
        return false;
    }
};

// Captures std::cerr for its lifetime.
struct CerrCapture
{
    std::ostringstream text;
    std::streambuf *pPrevious = std::cerr.rdbuf(text.rdbuf());

    ~CerrCapture()
    {
        std::cerr.rdbuf(pPrevious);
    }
};
}

TEST_CASE("a map script's local faction relations reach its program, and malformed rows fail the load")
{
    std::string error;
    const std::optional<ScriptedEventProgram> program = ScriptedEventProgram::loadFromLuaText(
        eventSupportText() + "\nSetLocalFactionRelations({{211, 0, 0}, {211, 173, 2}})\n"
            "SetLocalFactionRelations({{173, 211, 1}})\n",
        "@faction_relations_test.lua",
        ScriptedEventScope::Map,
        error);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());
    const std::vector<ScriptedEventProgram::FactionRelation> &relations = program->factionRelations();
    REQUIRE_EQ(relations.size(), 3);
    CHECK_EQ(relations[0].faction, 211u);
    CHECK_EQ(relations[0].otherFaction, 0u);
    CHECK_EQ(relations[0].relation, 0);
    CHECK_EQ(relations[1].otherFaction, 173u);
    CHECK_EQ(relations[1].relation, 2);
    CHECK_EQ(relations[2].faction, 173u);

    CHECK_FALSE(ScriptedEventProgram::loadFromLuaText(
        eventSupportText() + "\nSetLocalFactionRelations({{211, 0, 7}})\n",
        "@faction_relations_bad.lua",
        ScriptedEventScope::Map,
        error));
    CHECK(error.find("factionRelations entry 1") != std::string::npos);
}

TEST_CASE("evt.CallMapHook asks for the map event titled hook:<name>, which the map's program finds by title")
{
    std::string error;
    const std::optional<ScriptedEventProgram> global = ScriptedEventProgram::loadFromLuaText(
        eventSupportText() + "\nRegisterGlobalEvent(9010, \"Boss phase\", function()\n"
            "    evt.CallMapHook(\"queen_phase\")\n    evt.CallMapHook(\"spire\")\nend)\n",
        "@hook_global.lua", ScriptedEventScope::Global, error);
    REQUIRE_MESSAGE(global.has_value(), error.c_str());
    const std::optional<ScriptedEventProgram> map = ScriptedEventProgram::loadFromLuaText(
        eventSupportText() + "\nRegisterEvent(7, \"hook:queen_phase\", function()\n"
            "    evt.SetMapVar(\"hooked\", 1)\nend)\nRegisterEvent(8, \"Chest\", function() end)\n",
        "@hook_map.lua", ScriptedEventScope::Map, error);
    REQUIRE_MESSAGE(map.has_value(), error.c_str());

    CHECK(map->findEventByTitle("hook:queen_phase") == std::optional<uint16_t>(7));
    CHECK_FALSE(map->findEventByTitle("hook:spire").has_value());

    EventRuntime eventRuntime = {};
    EventRuntimeState runtimeState = {};
    runtimeState.mapFileName = "hh_test.blv";
    REQUIRE(eventRuntime.executeEventById(map, global, 9010, runtimeState, nullptr));
    CHECK(runtimeState.mapHookRequests == std::vector<std::string>{"queen_phase", "spire"});

    // The world runtime runs the request as the map's own event, in the map's program.
    REQUIRE(eventRuntime.executeEventById(map, global, *map->findEventByTitle("hook:queen_phase"), runtimeState,
        nullptr));
    CHECK(runtimeState.namedMapVars.at("hooked") == 1);
}

TEST_CASE("a map hook asked for by a load event runs during the load and hides the decoration it names")
{
    // Hesper asks for Vharakesh's hook:crown on every load once the Crown is broken; the hook hides the shield dome
    // (evt.SetSprite). An outdoor world runtime has no view yet while its map loads, so the load itself runs it.
    std::string error;
    const std::optional<ScriptedEventProgram> map = ScriptedEventProgram::loadFromLuaText(
        eventSupportText() + "\nSetMapMetadata({onLoad = {5}})\n"
            "RegisterEvent(5, nil, function()\n    evt.CallMapHook(\"crown\")\nend)\n"
            "RegisterEvent(7, \"hook:crown\", function()\n    evt.SetSprite(30019, 0)\n"
            "    evt.CallMapHook(\"chain\")\nend)\n"
            "RegisterEvent(8, \"hook:chain\", function()\n    evt.SetMapVar(\"chained\", 1)\nend)\n",
        "@load_hook_map.lua", ScriptedEventScope::Map, error);
    REQUIRE_MESSAGE(map.has_value(), error.c_str());

    EventRuntime eventRuntime = {};
    EventRuntimeState runtimeState = {};
    runtimeState.mapFileName = "hh_test.odm";
    REQUIRE(eventRuntime.executeOnLoadEvents(map, std::nullopt, runtimeState, nullptr, nullptr));

    CHECK(runtimeState.mapHookRequests.empty());
    CHECK(runtimeState.spriteOverrides.contains(30019));
    CHECK((runtimeState.spriteOverrides.contains(30019) && runtimeState.spriteOverrides.at(30019).hidden));
    // A hook may ask for another: it runs in the same load.
    CHECK(runtimeState.namedMapVars.contains("chained"));
}

TEST_CASE("a Lua error in an event handler is logged once with its map and event, and ends only that handler")
{
    const std::string source = eventSupportText() + "\n"
        "RegisterGlobalEvent(9002, \"Broken timer\", function()\n"
        "    local missing = nil\n"
        "    missing.call()\n"
        "end)\n"
        "RegisterGlobalEvent(9003, \"Fine\", function()\n"
        "    evt.StatusText(\"fine\")\n"
        "end)\n";
    std::string error;
    const std::optional<ScriptedEventProgram> program =
        ScriptedEventProgram::loadFromLuaText(source, "@lua_error_test.lua", ScriptedEventScope::Global, error);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());
    EventRuntime eventRuntime = {};
    EventRuntimeState runtimeState = {};
    runtimeState.mapFileName = "hes_test.odm";

    CerrCapture capture;
    CHECK_FALSE(eventRuntime.executeEventById(std::nullopt, program, 9002, runtimeState, nullptr));
    CHECK_FALSE(eventRuntime.executeEventById(std::nullopt, program, 9002, runtimeState, nullptr));
    const std::string logged = capture.text.str();
    CHECK(logged.find("Lua event error: map hes_test.odm event 9002") != std::string::npos);
    CHECK(logged.find("missing") != std::string::npos);
    // A repeating timer that fails each time logs once.
    CHECK(logged.find("Lua event error", logged.find("Lua event error") + 1) == std::string::npos);

    // The session stays usable for the other handlers.
    CHECK(eventRuntime.executeEventById(std::nullopt, program, 9003, runtimeState, nullptr));
    REQUIRE_EQ(runtimeState.statusMessages.size(), 1u);
    CHECK_EQ(runtimeState.statusMessages.front(), "fine");
}

TEST_CASE("a world's common scripts hide an engine teacher topic until their qbit (Xeen's Grandmaster offers)")
{
    // A world's events/common scripts are prepended to the global script (GameDataLoader), whose RegisterCanShowTopic
    // handlers the dialogue asks for every topic, teacher topics included. Xeen's generated xeen_quests.lua hides the
    // engine's Perception and Armsmaster Grandmaster topics (389, 407) at Kalindra's Gem and Errol until m26.stage4.
    const std::filesystem::path common =
        std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/worlds/xeen/events/common";

    if (!std::filesystem::is_regular_file(common / "xeen_quests.lua"))
    {
        MESSAGE("skipped: the Xeen world is not in assets_dev");
        return;
    }

    std::string source = eventSupportText();

    for (const char *pName : {"xeen_common.lua", "xeen_quests.lua"})
    {
        std::ifstream stream(common / pName);
        REQUIRE(stream.good());
        source += "\n\n" + std::string(std::istreambuf_iterator<char>(stream), std::istreambuf_iterator<char>());
    }

    std::string error;
    const std::optional<ScriptedEventProgram> program =
        ScriptedEventProgram::loadFromLuaText(source, "@xeen_common_test.lua", ScriptedEventScope::Global, error);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());
    EventRuntime eventRuntime = {};
    EventRuntimeState runtimeState = {};
    CHECK_FALSE(eventRuntime.canShowTopic(program, 389, runtimeState, nullptr, nullptr));
    CHECK_FALSE(eventRuntime.canShowTopic(program, 407, runtimeState, nullptr, nullptr));
    // Their Master topics (388, 406) are not gated.
    CHECK(eventRuntime.canShowTopic(program, 388, runtimeState, nullptr, nullptr));
    // m26.stage4 is qbit 111522 (xeen_quests.lua).
    runtimeState.variables[111522] = 1;
    CHECK(eventRuntime.canShowTopic(program, 389, runtimeState, nullptr, nullptr));
    CHECK(eventRuntime.canShowTopic(program, 407, runtimeState, nullptr, nullptr));
}

TEST_CASE("evt.StatusText keeps its text on the status bar for the seconds it gives, else 2 seconds")
{
    const std::string source = eventSupportText() + "\n"
        "RegisterGlobalEvent(9010, \"Cage\", function()\n"
        "    evt.StatusText(\"The cage is locked.\", 10)\n"
        "end)\n"
        "RegisterGlobalEvent(9011, \"Door\", function()\n"
        "    evt.StatusText(\"The door is locked.\")\n"
        "end)\n"
        "RegisterGlobalEvent(9012, \"Bounds\", function()\n"
        "    evt.StatusText(\"long\", 60)\n"
        "    evt.StatusText(\"short\", 0.25)\n"
        "    evt.StatusText(\"none\", nil)\n"
        "end)\n";
    std::string error;
    const std::optional<ScriptedEventProgram> program =
        ScriptedEventProgram::loadFromLuaText(source, "@status_text_test.lua", ScriptedEventScope::Global, error);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());
    EventRuntime eventRuntime = {};
    EventRuntimeState runtimeState = {};

    // As the game views show them (IndoorGameView::presentPendingEventFeedback).
    const auto present = [&runtimeState](GameplayUiController &uiController)
    {
        for (size_t index = 0; index < runtimeState.statusMessages.size(); ++index)
        {
            uiController.setStatusBarEvent(
                runtimeState.statusMessages[index],
                statusMessageSeconds(runtimeState, index),
                GameplayUiController::StatusBarEventPriority::High);
        }

        runtimeState.statusMessages.clear();
        runtimeState.statusMessageSeconds.clear();
    };

    // A message the game adds without seconds comes first: the seconds stay with their own message.
    runtimeState.statusMessages.push_back("You find 5 food");
    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9010, runtimeState, nullptr));
    REQUIRE_EQ(runtimeState.statusMessages.size(), 2u);
    CHECK_EQ(statusMessageSeconds(runtimeState, 0), doctest::Approx(DefaultStatusMessageSeconds));
    CHECK_EQ(statusMessageSeconds(runtimeState, 1), doctest::Approx(10.0f));

    GameplayUiController uiController = {};
    present(uiController);
    CHECK_EQ(uiController.statusBar().eventText, "The cage is locked.");
    uiController.updateStatusBarEvent(9.5f);
    CHECK(uiController.statusBarEventActive());
    // Ordinary feedback does not cut it short.
    uiController.setStatusBarEvent("You are burning!", 2.0f);
    CHECK_EQ(uiController.statusBar().eventText, "The cage is locked.");
    uiController.updateStatusBarEvent(0.6f);
    CHECK_FALSE(uiController.statusBarEventActive());

    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9011, runtimeState, nullptr));
    present(uiController);
    CHECK_EQ(uiController.statusBar().eventText, "The door is locked.");
    uiController.updateStatusBarEvent(1.9f);
    CHECK(uiController.statusBarEventActive());
    uiController.updateStatusBarEvent(0.2f);
    CHECK_FALSE(uiController.statusBarEventActive());

    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9012, runtimeState, nullptr));
    REQUIRE_EQ(runtimeState.statusMessages.size(), 3u);
    CHECK_EQ(statusMessageSeconds(runtimeState, 0), doctest::Approx(MaxStatusMessageSeconds));
    CHECK_EQ(statusMessageSeconds(runtimeState, 1), doctest::Approx(MinStatusMessageSeconds));
    CHECK_EQ(statusMessageSeconds(runtimeState, 2), doctest::Approx(DefaultStatusMessageSeconds));
    // The seconds are not kept past the messages they belong to.
    clearTransientEventRuntimeState(runtimeState);
    CHECK(runtimeState.statusMessageSeconds.empty());
    runtimeState.statusMessages.push_back("Refreshing!");
    CHECK_EQ(statusMessageSeconds(runtimeState, 0), doctest::Approx(DefaultStatusMessageSeconds));
}

TEST_CASE("an item an event gives waits for the hand-over through the events that run before it")
{
    // A dialogue's close gives the item in the frame's input step; the world step's timers run events before the game
    // hands it over (GameplayHeldItemController::applyGrantedEventItemsToHeldInventory). They lost it (MM9 Johannes's
    // Book Key, 2026-11-08).
    const std::string source = eventSupportText() + "\n"
        "RegisterGlobalEvent(9020, \"Give\", function()\n"
        "    GiveItem(244)\n"
        "end)\n"
        "RegisterGlobalEvent(9021, \"A timer\", function()\n"
        "end)\n";
    std::string error;
    const std::optional<ScriptedEventProgram> program =
        ScriptedEventProgram::loadFromLuaText(source, "@granted_items_test.lua", ScriptedEventScope::Global, error);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());
    EventRuntime eventRuntime = {};
    EventRuntimeState runtimeState = {};

    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9020, runtimeState, nullptr));
    CHECK_EQ(runtimeState.grantedItems.size(), 1u);
    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9021, runtimeState, nullptr));
    REQUIRE_EQ(runtimeState.grantedItems.size(), 1u);
    CHECK_EQ(runtimeState.grantedItems.front().objectDescriptionId, 244u);
}

TEST_CASE("evt.AddMonsterLoot hands the scene an item for an actor's loot and gives the party nothing")
{
    // Hesper's implant drops (lane IL): the item lies in the corpse with its other loot, never on the cursor.
    class LootScene : public MissileScene
    {
    public:
        std::vector<std::pair<size_t, InventoryItem>> loot;

        // Actor 2 is the dead one.
        bool addMapActorLootItem(size_t actorIndex, const InventoryItem &item) override
        {
            if (actorIndex != 2)
            {
                return false;
            }

            loot.emplace_back(actorIndex, item);
            return true;
        }
    };

    REQUIRE_MESSAGE(OpenYAMM::Tests::regressionGameDataLoaded(), OpenYAMM::Tests::regressionGameDataFailure().c_str());
    const std::string source = eventSupportText() + "\n"
        "RegisterGlobalEvent(9040, \"Loot\", function()\n"
        "    local results = {evt.AddMonsterLoot(2, 1, {identified = true}),\n"
        "        evt.AddMonsterLoot(2, 1, {identified = false}), evt.AddMonsterLoot(1, 1), evt.AddMonsterLoot(2, 0),\n"
        "        evt.AddMonsterLoot(-1, 1)}\n"
        "    for index, result in ipairs(results) do results[index] = tostring(result) end\n"
        "    evt.StatusText(table.concat(results, \" \"))\n"
        "end)\n";
    std::string error;
    const std::optional<ScriptedEventProgram> program =
        ScriptedEventProgram::loadFromLuaText(source, "@monster_loot_test.lua", ScriptedEventScope::Global, error);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());
    Party party = OpenYAMM::Tests::makeSpellRegressionParty(OpenYAMM::Tests::regressionGameData());
    EventRuntime eventRuntime = {};
    EventRuntimeState runtimeState = {};
    LootScene scene;

    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9040, runtimeState, &party, &scene));
    REQUIRE_FALSE(runtimeState.statusMessages.empty());
    CHECK_EQ(runtimeState.statusMessages.back(), "true true false false false");
    REQUIRE_EQ(scene.loot.size(), 2u);
    CHECK_EQ(scene.loot[0].second.objectDescriptionId, 1u);
    CHECK(scene.loot[0].second.identified);
    CHECK_FALSE(scene.loot[1].second.identified);
    CHECK(runtimeState.grantedItems.empty());
    CHECK(runtimeState.grantedItemIds.empty());

    // Without a scene (no world) it adds nothing.
    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9040, runtimeState, &party));
    CHECK_EQ(runtimeState.statusMessages.back(), "false false false false false");
}

TEST_CASE("evt.GetCurrentMapFileName gives the map's file name, which ported scripts compare")
{
    const std::string source = eventSupportText() + "\n"
        "RegisterGlobalEvent(9007, \"Map name\", function()\n"
        "    evt.StatusText(evt.GetCurrentMapFileName())\n"
        "end)\n";
    std::string error;
    const std::optional<ScriptedEventProgram> program =
        ScriptedEventProgram::loadFromLuaText(source, "@map_name_test.lua", ScriptedEventScope::Global, error);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());
    EventRuntime eventRuntime = {};
    EventRuntimeState runtimeState = {};
    runtimeState.mapFileName = "oakhome.blv";

    CHECK(eventRuntime.executeEventById(std::nullopt, program, 9007, runtimeState, nullptr));
    REQUIRE_EQ(runtimeState.statusMessages.size(), 1u);
    CHECK_EQ(runtimeState.statusMessages.front(), "oakhome.blv");
}

TEST_CASE("evt.QuestGold scales a sum as the party's rules scale quest gold; evt.TopicTitle names a listed topic")
{
    const std::string source = eventSupportText() + "\n"
        "RegisterGlobalEvent(9020, \"Sums\", function()\n"
        "    evt.StatusText(tostring(evt.QuestGold(1000)) .. \" \" .. tostring(evt.QuestGold(0)))\n"
        "end)\n"
        "RegisterCanShowTopic(9021, function()\n"
        "    evt.TopicTitle((\"Pay: Ransom (%dg)\"):format(evt.QuestGold(1000)))\n"
        "    return true\n"
        "end)\n"
        "RegisterCanShowTopic(9022, function() return true end)\n";
    std::string error;
    const std::optional<ScriptedEventProgram> program =
        ScriptedEventProgram::loadFromLuaText(source, "@quest_gold_test.lua", ScriptedEventScope::Global, error);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());
    EventRuntime eventRuntime = {};
    EventRuntimeState runtimeState = {};
    const auto title = [&](uint16_t topicId, const Party &party)
    {
        std::string named = "row";
        CHECK(eventRuntime.canShowTopic(program, topicId, runtimeState, &party, nullptr, &named));
        return named;
    };
    Party party = {};
    PartySeed seed = {};
    Character member = {};
    member.name = "Ada";
    seed.members = {member};
    party.seed(seed);

    // The standard rules add nothing.
    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9020, runtimeState, &party));
    REQUIRE_EQ(runtimeState.statusMessages.size(), 1u);
    CHECK_EQ(runtimeState.statusMessages.back(), "1000 0");
    CHECK_EQ(title(9021, party), "Pay: Ransom (1000g)");
    // A handler that names no title leaves the caller's.
    CHECK_EQ(title(9022, party), "row");

    // MAW's calculateGold: gold * level / 100 + 250 * level on top, level 83.
    MawRules rules(RulesetOptions{}, MawMapLevels{});
    rules.state().continentLevels[1] = 83;     // levels banked on another continent (levelOutside)
    party.setRules(&rules.gameRules());
    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9020, runtimeState, &party));
    const int scaled = 1000 + rules.gameRules().experience.questGoldBonus(1000, runtimeState.activeHistoryContinentId);
    CHECK_GT(scaled, 1000);
    CHECK_EQ(runtimeState.statusMessages.back(), std::to_string(scaled) + " 0");
    CHECK_EQ(title(9021, party), "Pay: Ransom (" + std::to_string(scaled) + "g)");
}

TEST_CASE("event Lua shows a topic title, tr() and trn() sentences in the interface language")
{
    using namespace OpenYAMM::Engine;
    const std::filesystem::path temporaryRoot = std::filesystem::temp_directory_path()
        / ("openyamm_event_language_" + std::to_string(std::chrono::steady_clock::now().time_since_epoch().count()));
    const std::filesystem::path developmentRoot = temporaryRoot / "assets_dev";
    const auto writeFile = [](const std::filesystem::path &path, const std::string &contents)
    {
        std::filesystem::create_directories(path.parent_path());
        std::ofstream(path, std::ios::binary) << contents;
    };
    writeFile(developmentRoot / "engine" / "data_tables" / "items.txt", "game-items");
    writeFile(developmentRoot / "languages" / "ts" / "language.yml", "name: Test\n");
    // A Czech-like plural rule: one, a few (2-4), many.
    writeFile(developmentRoot / "languages" / "ts" / "text" / "engine.po",
        "msgid \"\"\nmsgstr \"\"\n\"Plural-Forms: nplurals=3; plural=(n==1) ? 0 : (n>=2 && n<=4) ? 1 : 2;\\n\"\n\n"
        "msgid \"Learn {spell} ({gold}g)\"\nmsgstr \"Lesson: {spell}, {gold} gold\"\n\n"
        "msgid \"Fire Bolt\"\nmsgstr \"Ohnivy sip\"\n\n"
        "msgid \"Open Chest\"\nmsgstr \"Otevrit truhlu\"\n\n"
        "msgid \"{count} day\"\nmsgid_plural \"{count} days\"\n"
        "msgstr[0] \"{count} den\"\nmsgstr[1] \"{count} dny\"\nmsgstr[2] \"{count} dni\"\n");

    InstalledContentOptions options;
    options.languageId = "ts";
    AssetFileSystem fs;
    REQUIRE(fs.initialize(temporaryRoot, developmentRoot, AssetScaleTier::X1,
        createUniformAssetScaleProfile(AssetScaleTier::X1), "mm7", options));
    REQUIRE(activateLanguage(fs, "ts"));

    const std::string source = eventSupportText() + "\n"
        "RegisterGlobalEvent(9030, \"Days\", function()\n"
        "    for _, n in ipairs({1, 3, 7}) do\n"
        "        evt.StatusText(trn(\"{count} day\", \"{count} days\", n, {count = n}))\n"
        "    end\n"
        "end)\n"
        "RegisterCanShowTopic(9031, function()\n"
        "    evt.TopicTitle(tr(\"Learn {spell} ({gold}g)\", {spell = tr(\"Fire Bolt\"), gold = 250}))\n"
        "    return true\n"
        "end)\n"
        "RegisterCanShowTopic(9032, function()\n"
        "    evt.TopicTitle(\"Open Chest\")\n"
        "    return true\n"
        "end)\n";
    std::string error;
    const std::optional<ScriptedEventProgram> program =
        ScriptedEventProgram::loadFromLuaText(source, "@event_language_test.lua", ScriptedEventScope::Global, error);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());
    EventRuntime eventRuntime = {};
    EventRuntimeState runtimeState = {};
    Party party = {};
    const auto title = [&](uint16_t topicId)
    {
        std::string named = "row";
        CHECK(eventRuntime.canShowTopic(program, topicId, runtimeState, &party, nullptr, &named));
        return named;
    };

    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9030, runtimeState, &party));
    CHECK(runtimeState.statusMessages == std::vector<std::string>{"1 den", "3 dny", "7 dni"});
    // A title the script builds with tr() is not translated a second time; a plain one is translated as it is listed.
    CHECK_EQ(title(9031), "Lesson: Ohnivy sip, 250 gold");
    CHECK_EQ(title(9032), "Otevrit truhlu");

    REQUIRE(activateLanguage(fs, EnglishLanguageId));
    runtimeState.statusMessages.clear();
    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9030, runtimeState, &party));
    CHECK(runtimeState.statusMessages == std::vector<std::string>{"1 day", "3 days", "7 days"});
    CHECK_EQ(title(9031), "Learn Fire Bolt (250g)");
    std::filesystem::remove_all(temporaryRoot);
}

TEST_CASE("a topic's can-show handler reads a map actor's position (read-only scene)")
{
    // A captive offers a topic only while the party stands near his actor.
    struct ActorScene : MissileScene
    {
        bool mapActorPosition(size_t actorIndex, float &x, float &y, float &z) const override
        {
            if (actorIndex != 17)
            {
                return false;
            }
            x = -4709.0f;
            y = -929.0f;
            z = -770.0f;
            return true;
        }
    };
    const std::string source = eventSupportText() + "\n"
        "RegisterCanShowTopic(9023, function()\n"
        "    local x, y, z = evt.GetMapActorPosition(17)\n"
        "    evt.TopicTitle(x and (\"%d %d %d\"):format(x, y, z) or \"none\")\n"
        "    return x ~= nil\n"
        "end)\n";
    std::string error;
    const std::optional<ScriptedEventProgram> program =
        ScriptedEventProgram::loadFromLuaText(source, "@actor_position_test.lua", ScriptedEventScope::Global, error);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());
    EventRuntime eventRuntime = {};
    EventRuntimeState runtimeState = {};
    ActorScene scene;
    std::string title;
    CHECK(eventRuntime.canShowTopic(program, 9023, runtimeState, nullptr, &scene, &title));
    CHECK_EQ(title, "-4709 -929 -770");
}

TEST_CASE("evt.SetSectorAmbient overrides a sector's ambient level until a negative level restores the map's")
{
    const std::string source = eventSupportText() + "\n"
        "RegisterGlobalEvent(9004, \"Power off\", function()\n"
        "    evt.SetSectorAmbient(2, 28)\n"
        "end)\n"
        "RegisterGlobalEvent(9005, \"Power on\", function()\n"
        "    evt.SetSectorAmbient(2, -1)\n"
        "end)\n"
        "RegisterGlobalEvent(9006, \"Out of range\", function()\n"
        "    evt.SetSectorAmbient(2, 40)\n"
        "end)\n";
    std::string error;
    const std::optional<ScriptedEventProgram> program =
        ScriptedEventProgram::loadFromLuaText(source, "@sector_ambient_test.lua", ScriptedEventScope::Global, error);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());
    IndoorMapData map = {};
    map.sectors.resize(3);
    map.sectors[2].minAmbientLightLevel = 16;
    EventRuntime eventRuntime = {};
    EventRuntimeState runtimeState = {};

    CHECK_EQ(IndoorLightingRuntime::sectorAmbientLevel(map, &runtimeState, 2), 16);
    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9004, runtimeState, nullptr));
    CHECK_EQ(IndoorLightingRuntime::sectorAmbientLevel(map, &runtimeState, 2), 28);
    CHECK_EQ(IndoorLightingRuntime::sectorAmbientLevel(map, nullptr, 2), 16);
    CHECK_EQ(runtimeState.indoorLightRevision, 1u);
    // Setting the same level again changes nothing.
    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9004, runtimeState, nullptr));
    CHECK_EQ(runtimeState.indoorLightRevision, 1u);
    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9005, runtimeState, nullptr));
    CHECK_EQ(IndoorLightingRuntime::sectorAmbientLevel(map, &runtimeState, 2), 16);
    CHECK_EQ(runtimeState.indoorLightRevision, 2u);

    CerrCapture capture;
    CHECK_FALSE(eventRuntime.executeEventById(std::nullopt, program, 9006, runtimeState, nullptr));
    CHECK(capture.text.str().find("SetSectorAmbient") != std::string::npos);
    CHECK_EQ(IndoorLightingRuntime::sectorAmbientLevel(map, &runtimeState, 2), 16);
}

TEST_CASE("evt.GetDoorState reads a door's state as the world runs it, the map delta's until the door is touched")
{
    // A scene whose map delta has door 7 shut.
    class DoorScene : public MissileScene
    {
    public:
        MapDeltaData delta = {};

        const MapDeltaData *mapDeltaData() const override
        {
            return &delta;
        }
        MapDeltaData *mapDeltaData() override
        {
            return &delta;
        }
    };

    const std::string source = eventSupportText() + "\n"
        "RegisterGlobalEvent(9030, \"Click\", function()\n"
        "    assert(evt.GetDoorState(7) == MechanismState.Closed)\n"
        "    assert(evt.GetDoorState(99) == nil)\n"
        "    evt.SetDoorState(7, DoorAction.Trigger)\n"
        "    assert(evt.GetDoorState(7) == MechanismState.Opening)\n"
        "end)\n"
        "RegisterGlobalEvent(9031, \"Shut?\", function()\n"
        "    assert(evt.GetDoorState(7) == MechanismState.Closed)\n"
        "end)\n";
    std::string error;
    const std::optional<ScriptedEventProgram> program =
        ScriptedEventProgram::loadFromLuaText(source, "@door_state_test.lua", ScriptedEventScope::Global, error);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());
    DoorScene scene;
    MapDeltaDoor door = {};
    door.doorId = 7;
    door.moveLength = 100;
    door.openSpeed = 50;
    door.closeSpeed = 50;
    door.state = static_cast<uint16_t>(EvtMechanismState::Closed);
    scene.delta.doors.push_back(door);
    EventRuntime eventRuntime = {};
    EventRuntimeState runtimeState = {};

    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9030, runtimeState, nullptr, &scene));
    CHECK_EQ(runtimeState.mechanisms.at(7).state, static_cast<uint16_t>(EvtMechanismState::Opening));
    // The world shuts the door by itself (an auto-close): the script sees it shut.
    runtimeState.mechanisms.at(7).state = static_cast<uint16_t>(EvtMechanismState::Closed);
    CHECK(eventRuntime.executeEventById(std::nullopt, program, 9031, runtimeState, nullptr, &scene));
}

TEST_CASE("evt.FireMissile hands the scene its missile; evt.AimDecoration and evt.RecoilDecoration pose a decoration")
{
    const std::string source = eventSupportText() + "\n"
        "RegisterGlobalEvent(9007, \"Fire\", function()\n"
        "    local fired = evt.FireMissile(\"CrownIon\", 1, 2, 3, 400, 500, 600, 1500, \"Energy\", 600, 0.15)\n"
        "    local unknown = evt.FireMissile(\"Nothing\", 0, 0, 0, 1, 1, 1, 1, \"Fire\", 0)\n"
        "    if fired and not unknown then evt.StatusText(\"fired\") end\n"
        "end)\n"
        "RegisterGlobalEvent(9008, \"Aim\", function()\n"
        "    evt.AimDecoration(9311, 90, 45)\n"
        "    evt.RecoilDecoration(9311, 350, 1.0)\n"
        "end)\n"
        "RegisterGlobalEvent(9009, \"Read\", function()\n"
        "    evt.StatusText(string.format(\"%.0f\", evt.DecorationAim(9311)))\n"
        "end)\n";
    std::string error;
    const std::optional<ScriptedEventProgram> program =
        ScriptedEventProgram::loadFromLuaText(source, "@missile_test.lua", ScriptedEventScope::Global, error);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());
    EventRuntime eventRuntime = {};
    EventRuntimeState runtimeState = {};
    MissileScene scene;

    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9007, runtimeState, nullptr, &scene));
    REQUIRE_EQ(scene.missiles.size(), 2u);
    const EventMissileRequest &missile = scene.missiles.front();
    CHECK_EQ(missile.missile, "CrownIon");
    CHECK_EQ(missile.fromZ, doctest::Approx(3.0f));
    CHECK_EQ(missile.toY, doctest::Approx(500.0f));
    CHECK_EQ(missile.damage, 1500);
    CHECK_EQ(missile.damageType, "Energy");
    CHECK_EQ(missile.radius, doctest::Approx(600.0f));
    CHECK_EQ(missile.flightSeconds, doctest::Approx(0.15f));
    CHECK_EQ(scene.missiles.back().flightSeconds, doctest::Approx(0.0f));
    REQUIRE_EQ(runtimeState.statusMessages.size(), 1u);

    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9008, runtimeState, nullptr, &scene));
    REQUIRE(runtimeState.decorationAims.contains(9311));
    // 45 degrees a second: half way after a second, there after two, and no further.
    advanceDecorationAims(runtimeState, 1.0f);
    const EventRuntimeState::DecorationAim &aim = runtimeState.decorationAims.at(9311);
    CHECK_EQ(aim.currentRadians, doctest::Approx(0.7853982f));
    CHECK_EQ(aim.back(), doctest::Approx(0.0f));
    advanceDecorationAims(runtimeState, 1.5f);
    CHECK_EQ(aim.currentRadians, doctest::Approx(1.5707964f));
    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9009, runtimeState, nullptr, &scene));
    CHECK_EQ(runtimeState.statusMessages.back(), "90");

    // The recoil kicks out over its first tenth, then eases home.
    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9008, runtimeState, nullptr, &scene));
    advanceDecorationAims(runtimeState, 0.1f);
    CHECK_EQ(aim.back(), doctest::Approx(350.0f));
    advanceDecorationAims(runtimeState, 0.45f);
    CHECK_EQ(aim.back(), doctest::Approx(87.5f));
    advanceDecorationAims(runtimeState, 0.5f);
    CHECK_EQ(aim.back(), doctest::Approx(0.0f));
}

TEST_CASE("evt.PlayDecorationClip plays, loops, ends and clears a decoration part's clip")
{
    const std::string source = eventSupportText() + "\n"
        "RegisterGlobalEvent(9020, \"Open\", function() evt.PlayDecorationClip(315, \"open\") end)\n"
        "RegisterGlobalEvent(9021, \"Spin\", function() evt.PlayDecorationClip(316, \"spin\", \"loop\") end)\n"
        "RegisterGlobalEvent(9022, \"Left open\", function() evt.PlayDecorationClip(317, \"open\", \"end\") end)\n"
        "RegisterGlobalEvent(9023, \"Shut\", function() evt.PlayDecorationClip(315, \"\") end)\n";
    std::string error;
    const std::optional<ScriptedEventProgram> program =
        ScriptedEventProgram::loadFromLuaText(source, "@decoration_clip_test.lua", ScriptedEventScope::Global, error);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());
    EventRuntime eventRuntime = {};
    EventRuntimeState runtimeState = {};

    for (const uint16_t eventId : {9020, 9021, 9022})
    {
        REQUIRE(eventRuntime.executeEventById(std::nullopt, program, eventId, runtimeState, nullptr, nullptr));
    }
    advanceDecorationClips(runtimeState, 0.75f);
    const EventRuntimeState::DecorationClip &open = runtimeState.decorationClips.at(315);
    CHECK_EQ(open.clip, "open");
    CHECK_FALSE(open.loop);
    CHECK_EQ(open.seconds, doctest::Approx(0.75f));
    CHECK(runtimeState.decorationClips.at(316).loop);
    // "end" stands at the clip's last frame whatever its length, and stays there.
    CHECK_EQ(runtimeState.decorationClips.at(317).seconds, std::numeric_limits<float>::max());
    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9023, runtimeState, nullptr, nullptr));
    CHECK_FALSE(runtimeState.decorationClips.contains(315));
}

TEST_CASE("evt.StopTimer stops an event's timer until evt.StartTimer runs it again after its delay")
{
    const std::string source = eventSupportText() + "\n"
        "RegisterGlobalEvent(9010, \"Stop\", function() evt.StopTimer(77) end)\n"
        "RegisterGlobalEvent(9011, \"Start\", function() evt.StartTimer(77, 120) end)\n";
    std::string error;
    const std::optional<ScriptedEventProgram> program =
        ScriptedEventProgram::loadFromLuaText(source, "@timer_test.lua", ScriptedEventScope::Global, error);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());
    EventRuntime eventRuntime = {};
    EventRuntimeState runtimeState = {};

    ScriptedEventTimerState timer = {};
    timer.definition.eventId = 77;
    timer.definition.repeating = true;
    timer.definition.intervalGameMinutes = 1.0;
    timer.nextAlarmGameMinutes = 1.0;
    std::vector<ScriptedEventTimerState> timers = {timer};
    int fired = 0;
    const auto run = [&](double now)
    {
        updateScriptedEventTimers(
            timers, now, [&](const ScriptedEventTimerDefinition &) { return ++fired > 0; },
            &runtimeState.timerControls);
    };

    run(1.0);
    CHECK_EQ(fired, 1);
    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9010, runtimeState, nullptr));
    run(2.0);
    run(5.0);
    CHECK_EQ(fired, 1);
    CHECK(timers.front().stopped);
    // 120 game seconds: two game minutes after the start.
    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9011, runtimeState, nullptr));
    run(6.0);
    CHECK_EQ(fired, 1);
    run(8.0);
    CHECK_EQ(fired, 2);
    run(9.0);
    CHECK_EQ(fired, 3);
}

TEST_CASE("evt.SpendAction gives the active character the console's recovery")
{
    const std::string source = eventSupportText() + "\n"
        "RegisterGlobalEvent(9012, \"Console\", function() evt.SpendAction(2.5) end)\n";
    std::string error;
    const std::optional<ScriptedEventProgram> program =
        ScriptedEventProgram::loadFromLuaText(source, "@action_test.lua", ScriptedEventScope::Global, error);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());
    EventRuntime eventRuntime = {};
    EventRuntimeState runtimeState = {};
    Party party = {};
    PartySeed seed = {};
    Character member = {};
    member.name = "Ada";
    member.maxHealth = 10;
    member.health = 10;
    seed.members = {member, member};
    party.seed(seed);

    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9012, runtimeState, &party));
    REQUIRE(party.activeMember() != nullptr);
    CHECK_EQ(party.activeMember()->recoverySecondsRemaining, doctest::Approx(2.5f));
}

TEST_CASE("AdvanceGameMinutes runs out the party's buffs with the clock")
{
    const std::string source = eventSupportText() + "\n"
        "RegisterGlobalEvent(9013, \"Cast Off\", function() AdvanceGameMinutes(14 * 24 * 60) end)\n";
    std::string error;
    const std::optional<ScriptedEventProgram> program =
        ScriptedEventProgram::loadFromLuaText(source, "@advance_test.lua", ScriptedEventScope::Global, error);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());
    EventRuntime eventRuntime = {};
    EventRuntimeState runtimeState = {};
    Party party = {};
    PartySeed seed = {};
    Character member = {};
    member.name = "Ada";
    member.maxHealth = 10;
    member.health = 10;
    seed.members = {member};
    party.seed(seed);
    party.applyPartyBuff(PartyBuffId::DayOfGods, 50.0f * 3600.0f, 30, 83, 10, SkillMastery::Grandmaster, 0);
    REQUIRE(party.hasPartyBuff(PartyBuffId::DayOfGods));

    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9013, runtimeState, &party));
    CHECK_FALSE(party.hasPartyBuff(PartyBuffId::DayOfGods));
}

TEST_CASE("Cmp of a character variable under ForPlayer All passes when any member passes")
{
    const std::string source = eventSupportText() + "\n"
        "RegisterGlobalEvent(9014, \"Check\", function()\n"
        "    evt.ForPlayer(Players.All)\n"
        "    if IsAtLeast(BlasterSkill, 1) then evt.StatusText(\"blaster\") else evt.StatusText(\"none\") end\n"
        "    if IsAtLeast(BaseLevel, 20) then evt.StatusText(\"veteran\") else evt.StatusText(\"novice\") end\n"
        "end)\n";
    std::string error;
    const std::optional<ScriptedEventProgram> program =
        ScriptedEventProgram::loadFromLuaText(source, "@cmp_all_test.lua", ScriptedEventScope::Global, error);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());
    EventRuntime eventRuntime = {};
    EventRuntimeState runtimeState = {};
    Party party = {};
    PartySeed seed = {};
    Character member = {};
    member.name = "Ada";
    member.level = 5;
    member.maxHealth = 10;
    member.health = 10;
    seed.members = {member, member, member};
    party.seed(seed);

    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9014, runtimeState, &party));
    CHECK_EQ(runtimeState.statusMessages, std::vector<std::string>{"none", "novice"});

    // The last member alone has Blaster and the level: the party passes both checks.
    party.member(2)->skills["Blaster"] = {"Blaster", 7, SkillMastery::Master};
    party.member(2)->level = 25;
    runtimeState.statusMessages.clear();
    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9014, runtimeState, &party));
    CHECK_EQ(runtimeState.statusMessages, std::vector<std::string>{"blaster", "veteran"});
}

namespace
{
// A map whose decoration with cog 404 runs event 304 (Sturmford City's Ake the Righteous).
class TalkingPropScene : public MissileScene
{
public:
    std::optional<uint32_t> decorationSpriteKeyForScriptEvent(uint16_t eventId) const override
    {
        return eventId == 304 ? std::optional<uint32_t>(404) : std::nullopt;
    }
};
}

TEST_CASE("evt.OpenMm9Rude from a decoration's click event records that decoration for the dialogue")
{
    const std::string source = eventSupportText() + "\n"
        "RegisterGlobalEvent(304, \"Ake\", function() evt.OpenMm9Rude(86) end)\n"
        "RegisterGlobalEvent(305, \"Elsewhere\", function() evt.OpenMm9Rude(43) end)\n";
    std::string error;
    const std::optional<ScriptedEventProgram> program =
        ScriptedEventProgram::loadFromLuaText(source, "@talking_prop_test.lua", ScriptedEventScope::Global, error);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());
    EventRuntime eventRuntime = {};
    EventRuntimeState runtimeState = {};
    TalkingPropScene scene;

    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 304, runtimeState, nullptr, &scene));
    REQUIRE(runtimeState.pendingDialogueContext.has_value());
    CHECK(runtimeState.pendingDialogueContext->kind == DialogueContextKind::Mm9Rude);
    CHECK_EQ(runtimeState.pendingDialogueContext->sourceId, 86u);
    CHECK(runtimeState.pendingDialogueContext->sourceDecorationKey == std::optional<uint32_t>(404));

    runtimeState.pendingDialogueContext.reset();
    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 305, runtimeState, nullptr, &scene));
    REQUIRE(runtimeState.pendingDialogueContext.has_value());
    CHECK_FALSE(runtimeState.pendingDialogueContext->sourceDecorationKey.has_value());
}

namespace
{
// A scene with actors 0-9 standing at (index * 100, 0, 0), whose spawns are actors 20, 21 ... (standing likewise)
class ActorScene : public MissileScene
{
public:
    std::vector<GameplayMonsterSpawnRequest> spawns;
    std::vector<std::pair<size_t, std::optional<size_t>>> targetOrders;

    bool setMapActorTarget(size_t actorIndex, std::optional<size_t> targetActorIndex) override
    {
        if (actorIndex >= 10 || (targetActorIndex && *targetActorIndex >= 10))
        {
            return false;
        }

        targetOrders.emplace_back(actorIndex, targetActorIndex);
        return true;
    }

    bool mapActorPosition(size_t actorIndex, float &x, float &y, float &z) const override
    {
        if (actorIndex >= 10 && actorIndex < 20)
        {
            return false;
        }

        x = float(actorIndex) * 100.0f;
        y = 0.0f;
        z = 0.0f;
        return true;
    }

    std::vector<size_t> spawnMonsters(const GameplayMonsterSpawnRequest &request) override
    {
        spawns.push_back(request);
        std::vector<size_t> indices;

        for (uint32_t index = 0; index < request.count; ++index)
        {
            indices.push_back(20 + index);
        }

        return indices;
    }
};
}

TEST_CASE("evt.SummonMonstersById plays its effect where each spawned monster stands")
{
    const std::string source = eventSupportText() + "\n"
        "RegisterGlobalEvent(9024, \"Gate\", function()\n"
        "    evt.SummonMonstersById({monster = 9079, x = 1, y = 2, z = 3, count = 2, effect = \"mm9:fireblue\",\n"
        "        effectScale = 0.5})\n"
        "    evt.SummonMonstersById({monster = 9079, x = 1, y = 2, z = 3})\n"
        "end)\n";
    std::string error;
    const std::optional<ScriptedEventProgram> program =
        ScriptedEventProgram::loadFromLuaText(source, "@summon_effect_test.lua", ScriptedEventScope::Global, error);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());
    EventRuntime eventRuntime = {};
    EventRuntimeState runtimeState = {};
    ActorScene scene;

    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9024, runtimeState, nullptr, &scene));
    REQUIRE_EQ(runtimeState.worldEffectRequests.size(), 2u);
    CHECK_EQ(runtimeState.worldEffectRequests[0].id, "mm9:fireblue");
    CHECK_EQ(runtimeState.worldEffectRequests[0].position[0], doctest::Approx(2000.0f));
    CHECK_EQ(runtimeState.worldEffectRequests[1].position[0], doctest::Approx(2100.0f));
    CHECK_EQ(runtimeState.worldEffectRequests[1].scale, doctest::Approx(0.5f));
}

TEST_CASE("evt.SpawnActorEffect and evt.StopActorEffect queue effects carried on an actor, in call order")
{
    const std::string source = eventSupportText() + "\n"
        "RegisterGlobalEvent(9025, \"Carry\", function()\n"
        "    evt.SpawnActorEffect(3, \"mm9:bluedots\", \"palm_left\", 2.5, 0.5)\n"
        "    evt.SpawnActorEffect(4, \"mm9:greenyeldots\")\n"
        "    evt.StopActorEffect(3, \"mm9:bluedots\")\n"
        "    evt.StopActorEffect(4)\n"
        "end)\n"
        "RegisterGlobalEvent(9026, \"Bad\", function()\n"
        "    evt.SpawnActorEffect(3, \"mm9:bluedots\", \"palm_left\", -1)\n"
        "end)\n";
    std::string error;
    const std::optional<ScriptedEventProgram> program =
        ScriptedEventProgram::loadFromLuaText(source, "@actor_effect_test.lua", ScriptedEventScope::Global, error);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());
    EventRuntime eventRuntime = {};
    EventRuntimeState runtimeState = {};
    ActorScene scene;

    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9025, runtimeState, nullptr, &scene));
    REQUIRE_EQ(runtimeState.actorEffectRequests.size(), 4u);
    const EventRuntimeState::ActorEffectRequest &first = runtimeState.actorEffectRequests[0];
    CHECK_EQ(first.actorIndex, 3u);
    CHECK_EQ(first.effectId, "mm9:bluedots");
    CHECK_EQ(first.socket, "palm_left");
    CHECK_EQ(first.seconds, doctest::Approx(2.5f));
    CHECK_EQ(first.scale, doctest::Approx(0.5f));
    CHECK_FALSE(first.stop);
    CHECK(runtimeState.actorEffectRequests[1].socket.empty());
    CHECK_EQ(runtimeState.actorEffectRequests[1].seconds, doctest::Approx(0.0f));
    CHECK(runtimeState.actorEffectRequests[2].stop);
    CHECK_EQ(runtimeState.actorEffectRequests[2].effectId, "mm9:bluedots");
    CHECK(runtimeState.actorEffectRequests[3].stop);
    CHECK(runtimeState.actorEffectRequests[3].effectId.empty());

    runtimeState.actorEffectRequests.clear();
    eventRuntime.executeEventById(std::nullopt, program, 9026, runtimeState, nullptr, &scene);
    CHECK(runtimeState.actorEffectRequests.empty());
}

TEST_CASE("evt.MoveActorTo walks a map actor until it arrives; evt.SummonMonstersById names the spawned actors")
{
    const std::string source = eventSupportText() + "\n"
        "RegisterGlobalEvent(9020, \"Walk\", function()\n"
        "    local walking = evt.MoveActorTo(3, 1000, 50, 0, 9022, true)\n"
        "    local nobody = evt.MoveActorTo(15, 0, 0, 0)\n"
        "    evt.MoveActorTo(4, 400, 0, 0)\n"
        "    if walking and not nobody and evt.IsActorMoving(3) then evt.StatusText(\"walking\") end\n"
        "end)\n"
        "RegisterGlobalEvent(9021, \"Stop\", function()\n"
        "    local stopped = evt.StopActorMove(4)\n"
        "    local again = evt.StopActorMove(4)\n"
        "    if stopped and not again and not evt.IsActorMoving(4) then evt.StatusText(\"stopped\") end\n"
        "end)\n"
        "RegisterGlobalEvent(9023, \"Spawn\", function()\n"
        "    local count, made = evt.SummonMonstersById({monster = 9158, x = 1, y = 2, z = 3, count = 2, hostile = false, yawDegrees = 180})\n"
        "    evt.StatusText(count .. \":\" .. made[1] .. \",\" .. made[2])\n"
        "end)\n";
    std::string error;
    const std::optional<ScriptedEventProgram> program =
        ScriptedEventProgram::loadFromLuaText(source, "@move_actor_test.lua", ScriptedEventScope::Global, error);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());
    EventRuntime eventRuntime = {};
    EventRuntimeState runtimeState = {};
    ActorScene scene;

    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9020, runtimeState, nullptr, &scene));
    REQUIRE_EQ(runtimeState.statusMessages.size(), 1u);
    CHECK_EQ(runtimeState.statusMessages.back(), "walking");
    REQUIRE(runtimeState.scriptedActorMoves.contains(3));
    CHECK_FALSE(runtimeState.scriptedActorMoves.contains(15));
    const EventRuntimeState::ScriptedActorMove &move = runtimeState.scriptedActorMoves.at(3);
    CHECK_EQ(move.point[0], doctest::Approx(1000.0f));
    CHECK_EQ(move.arrivalEventId, 9022);
    CHECK(move.run);
    CHECK_FALSE(runtimeState.scriptedActorMoves.at(4).run);

    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9021, runtimeState, nullptr, &scene));
    CHECK_EQ(runtimeState.statusMessages.back(), "stopped");
    CHECK_FALSE(runtimeState.scriptedActorMoves.contains(4));

    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9023, runtimeState, nullptr, &scene));
    CHECK_EQ(runtimeState.statusMessages.back(), "2:20,21");
    REQUIRE_EQ(scene.spawns.size(), 1u);
    CHECK_FALSE(scene.spawns.front().hostile);
    REQUIRE(scene.spawns.front().yawRadians.has_value());
    CHECK_EQ(*scene.spawns.front().yawRadians, doctest::Approx(3.1415927f));
}

TEST_CASE("applyScriptedActorMoves steers a walker, queues its arrival and drops a dead walker's move")
{
    EventRuntimeState state = {};
    state.scriptedActorMoves[1] = {{1000.0f, 0.0f, 0.0f}, 77, true};
    state.scriptedActorMoves[2] = {{500.0f, 0.0f, 0.0f}, 78, false};
    state.scriptedActorMoves[3] = {{0.0f, 0.0f, 0.0f}, 79, false};
    state.scriptedActorMoves[5] = {{0.0f, 0.0f, 0.0f}, 80, false};

    const auto actorAt = [](size_t index, float x)
    {
        ActorAiFacts actor = {};
        actor.actorIndex = index;
        actor.stats.currentHp = 10;
        actor.stats.radius = 40;
        actor.movement.position = {x, 0.0f, 0.0f};
        return actor;
    };
    ActorAiFrameFacts facts = {};
    facts.activeActors = {actorAt(0, 0.0f), actorAt(1, 0.0f), actorAt(2, 430.0f)};
    ActorAiFacts dead = actorAt(3, 600.0f);
    dead.stats.currentHp = 0;
    facts.backgroundActors = {dead};
    applyScriptedActorMoves(state, facts);

    // Actor 1 walks on; actor 2 is within its radius and 32 of its point and arrives.
    REQUIRE(facts.activeActors[1].movement.scriptedMoveTarget.has_value());
    CHECK_EQ(facts.activeActors[1].movement.scriptedMoveTarget->x, doctest::Approx(1000.0f));
    CHECK(facts.activeActors[1].movement.scriptedMoveRun);
    CHECK_FALSE(facts.activeActors[0].movement.scriptedMoveTarget.has_value());
    CHECK_FALSE(facts.activeActors[2].movement.scriptedMoveTarget.has_value());
    REQUIRE_EQ(state.pendingActorArrivals.size(), 1u);
    CHECK_EQ(state.pendingActorArrivals.front().actorIndex, 2u);
    CHECK_EQ(state.pendingActorArrivals.front().eventId, 78);
    // The dead one's move ends without its event; actor 5, in neither list, keeps its move.
    CHECK(state.scriptedActorMoves.contains(1));
    CHECK_FALSE(state.scriptedActorMoves.contains(2));
    CHECK_FALSE(state.scriptedActorMoves.contains(3));
    CHECK(state.scriptedActorMoves.contains(5));
}

TEST_CASE("applyScriptedActorMoves ends a walk that gets nowhere without its arrival")
{
    EventRuntimeState state = {};
    state.scriptedActorMoves[1] = {{1000.0f, 0.0f, 0.0f}, 77, false};
    state.scriptedActorMoves[2] = {{1000.0f, 0.0f, 0.0f}, 78, false};
    state.scriptedActorMoves[3] = {{1000.0f, 0.0f, 0.0f}, 79, false};

    const auto walkerAt = [](size_t index, float x, ActorAiMotionState motion)
    {
        ActorAiFacts actor = {};
        actor.actorIndex = index;
        actor.stats.currentHp = 10;
        actor.stats.radius = 40;
        actor.movement.position = {x, 0.0f, 0.0f};
        actor.runtime.motionState = motion;
        actor.runtime.animationState =
            motion == ActorAiMotionState::Wandering ? ActorAiAnimationState::Walking : ActorAiAnimationState::Standing;
        return actor;
    };
    constexpr float StepSeconds = 1.0f / 128.0f;
    const int steps = int(ScriptedActorMoveGiveUpSeconds / StepSeconds) + 2;

    for (int step = 0; step < steps; ++step)
    {
        ActorAiFrameFacts facts = {};
        facts.fixedStepSeconds = StepSeconds;
        // Actor 1 walks into a wall for good; actor 2 walks on; actor 3 stands (an attack, a status, a hold).
        facts.activeActors = {walkerAt(1, 0.0f, ActorAiMotionState::Wandering),
            walkerAt(2, 0.5f * float(step), ActorAiMotionState::Wandering),
            walkerAt(3, 0.0f, ActorAiMotionState::Standing)};
        applyScriptedActorMoves(state, facts);

        if (step == 0)
        {
            CHECK_EQ(facts.activeActors[0].movement.scriptedMoveArrivalDistance,
                doctest::Approx(40.0f + ScriptedActorMoveArrivalDistance));
        }
    }

    CHECK_FALSE(state.scriptedActorMoves.contains(1));
    CHECK(state.scriptedActorMoves.contains(2));
    CHECK(state.scriptedActorMoves.contains(3));
    CHECK(state.pendingActorArrivals.empty());
}

TEST_CASE("evt.SetActorTarget hands the world a party or actor target; SummonMonstersById keeps patrol and mm9")
{
    const std::string source = eventSupportText() + "\n"
        "RegisterGlobalEvent(9030, \"Loose\", function()\n"
        "    local a = evt.SetActorTarget(2, \"party\")\n"
        "    local b = evt.SetActorTarget(3, 5)\n"
        "    local c = evt.SetActorTarget(12, \"party\")\n"
        "    if a and b and not c then evt.StatusText(\"targets\") end\n"
        "end)\n"
        "RegisterGlobalEvent(9031, \"Demon\", function()\n"
        "    evt.SummonMonstersById({monster = 9158, x = 1, y = 2, z = 3, patrol = {{10, 20, 30}, {40, 50.4, 60}},\n"
        "        mm9 = {script_params = \"1\", path = {{100, 200, 0}, {300, 400, 0}}, path_random = true}})\n"
        "end)\n"
        "RegisterGlobalEvent(9032, \"Bad\", function()\n"
        "    evt.SummonMonstersById({monster = 9158, x = 1, y = 2, z = 3, mm9 = {wander_speed = 5}})\n"
        "end)\n";
    std::string error;
    const std::optional<ScriptedEventProgram> program =
        ScriptedEventProgram::loadFromLuaText(source, "@actor_target_test.lua", ScriptedEventScope::Global, error);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());
    EventRuntime eventRuntime = {};
    EventRuntimeState runtimeState = {};
    ActorScene scene;

    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9030, runtimeState, nullptr, &scene));
    CHECK_EQ(runtimeState.statusMessages.back(), "targets");
    REQUIRE_EQ(scene.targetOrders.size(), 2u);
    CHECK_EQ(scene.targetOrders[0].first, 2u);
    CHECK_FALSE(scene.targetOrders[0].second.has_value());
    CHECK_EQ(scene.targetOrders[1].second, std::optional<size_t>(5));

    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9031, runtimeState, nullptr, &scene));
    REQUIRE_EQ(scene.spawns.size(), 1u);
    const GameplayMonsterSpawnRequest &demon = scene.spawns.front();
    REQUIRE_EQ(demon.patrolPoints.size(), 2u);
    CHECK_EQ(demon.patrolPoints[1][1], 50);
    CHECK_EQ(demon.patrolPoints[1][2], 60);
    REQUIRE(demon.mm9Ai.has_value());
    CHECK(mm9SpawnedWithParam(*demon.mm9Ai));
    REQUIRE_EQ(demon.mm9Ai->pathPoints.size(), 2u);
    CHECK_EQ(demon.mm9Ai->pathPoints[1][0], 300);
    CHECK(demon.mm9Ai->settings.pathRandom);

    // An unknown mm9 key is the script's error, as in a scene.
    CHECK_FALSE(eventRuntime.executeEventById(std::nullopt, program, 9032, runtimeState, nullptr, &scene));
    CHECK_EQ(scene.spawns.size(), 1u);
}

TEST_CASE("applyScriptedActorTargets gives an active MM9 monster its target and drops orders it cannot use")
{
    EventRuntimeState state = {};
    state.scriptedActorTargets[1] = {};
    state.scriptedActorTargets[2] = {7u};
    state.scriptedActorTargets[3] = {};
    state.scriptedActorTargets[4] = {};
    state.scriptedActorTargets[5] = {};

    const auto actorAt = [](size_t index, bool mm9)
    {
        ActorAiFacts actor = {};
        actor.actorIndex = index;
        actor.stats.currentHp = 10;

        if (mm9)
        {
            actor.tactics.mm9Profile = Mm9AiProfile{};
        }

        return actor;
    };
    ActorAiFrameFacts facts = {};
    ActorAiFacts dead = actorAt(4, true);
    dead.stats.currentHp = 0;
    facts.activeActors = {actorAt(1, true), actorAt(2, true), actorAt(3, false), dead};
    facts.backgroundActors = {actorAt(5, true)};
    applyScriptedActorTargets(state, facts);

    CHECK(facts.activeActors[0].behavior.mm9Script.setTarget);
    CHECK(facts.activeActors[0].behavior.mm9Script.targetKind == ActorAiTargetKind::Party);
    CHECK(facts.activeActors[1].behavior.mm9Script.targetKind == ActorAiTargetKind::Actor);
    CHECK_EQ(facts.activeActors[1].behavior.mm9Script.targetActorIndex, 7u);
    CHECK_FALSE(facts.activeActors[2].behavior.mm9Script.setTarget);
    // Taken, without the MM9 loop, dead: gone; the background one waits.
    CHECK_FALSE(state.scriptedActorTargets.contains(1));
    CHECK_FALSE(state.scriptedActorTargets.contains(2));
    CHECK_FALSE(state.scriptedActorTargets.contains(3));
    CHECK_FALSE(state.scriptedActorTargets.contains(4));
    CHECK(state.scriptedActorTargets.contains(5));
}

namespace
{
// A scene whose evt.KillMapActor runs the map's kill hook at once, as the indoor world does.
class KillHookScene : public ActorScene
{
public:
    const EventRuntime *pRuntime = nullptr;
    const std::optional<ScriptedEventProgram> *pProgram = nullptr;
    EventRuntimeState *pState = nullptr;

    bool killMapActor(size_t) override
    {
        return pRuntime->executeEventById(std::nullopt, *pProgram, 9031, *pState, nullptr, this);
    }
};
}

TEST_CASE("a handler that runs another one from inside keeps its own context afterwards")
{
    const std::string source = eventSupportText() + "\n"
        "RegisterGlobalEvent(9030, \"Outer\", function()\n"
        "    evt.KillMapActor(3)\n"
        "    evt.SetMapVar(\"AfterKill\", 7)\n"
        "    evt.ChangeGroupAlly(2, 0)\n"
        "end)\n"
        "RegisterGlobalEvent(9031, \"Inner\", function() evt.SetMapVar(\"Inner\", 1) end)\n";
    std::string error;
    const std::optional<ScriptedEventProgram> program =
        ScriptedEventProgram::loadFromLuaText(source, "@nested_test.lua", ScriptedEventScope::Global, error);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());
    EventRuntime eventRuntime = {};
    EventRuntimeState runtimeState = {};
    KillHookScene scene;
    scene.pRuntime = &eventRuntime;
    scene.pProgram = &program;
    scene.pState = &runtimeState;

    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9030, runtimeState, nullptr, &scene));
    CHECK_EQ(runtimeState.namedMapVars.at("Inner"), 1);
    CHECK_EQ(runtimeState.namedMapVars.at("AfterKill"), 7);
    REQUIRE(runtimeState.actorGroupAllyOverrides.contains(2));
}

TEST_CASE("an event adds and takes magical age; a member immune to aging gains none (D-27, the Jewel of Ages)")
{
    // MM6's burial niches add five years, DD-09's black barrel one; Subtract takes years off as the originals do.
    const std::string source = eventSupportText() + "\n"
        "RegisterGlobalEvent(9030, \"Old bones\", function()\n"
        "    evt.ForPlayer(Players.All)\n"
        "    AddValue(Age, 5)\n"
        "end)\n"
        "RegisterGlobalEvent(9031, \"Youth\", function()\n"
        "    evt.ForPlayer(Players.All)\n"
        "    SubtractValue(Age, 2)\n"
        "end)\n"
        "RegisterGlobalEvent(9032, \"Renewed\", function()\n"
        "    evt.ForPlayer(Players.All)\n"
        "    SetValue(Age, 0)\n"
        "end)\n";
    std::string error;
    const std::optional<ScriptedEventProgram> program =
        ScriptedEventProgram::loadFromLuaText(source, "@age_test.lua", ScriptedEventScope::Global, error);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());
    Party party = {};
    PartySeed seed = {};
    seed.members.resize(2);
    party.seed(seed);
    party.member(1)->agingImmune = true;
    EventRuntime eventRuntime = {};
    EventRuntimeState runtimeState = {};

    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9030, runtimeState, &party));
    CHECK_EQ(party.member(0)->ageModifier, 5);
    CHECK_EQ(party.member(1)->ageModifier, 0);

    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9031, runtimeState, &party));
    CHECK_EQ(party.member(0)->ageModifier, 3);
    CHECK_EQ(party.member(1)->ageModifier, -2);

    // Setting it to 0 takes all magical age away (Xeen's Fountain of Youth, Q-C1: xeen_common's Xeen.renewAges).
    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9032, runtimeState, &party));
    CHECK_EQ(party.member(0)->ageModifier, 0);
    CHECK_EQ(party.member(1)->ageModifier, 0);
}

TEST_CASE("evt.AddStatUntilRest adds or takes a primary stat of the selected members until the party rests")
{
    const std::string source = eventSupportText() + "\n"
        "RegisterGlobalEvent(9040, \"Trial\", function()\n"
        "    evt.ForPlayer(Players.Member0)\n"
        "    evt.AddStatUntilRest(\"Might\", 40)\n"
        "    evt.AddStatUntilRest(\"Intellect\", -40)\n"
        "end)\n"
        "RegisterGlobalEvent(9041, \"Bad\", function() evt.AddStatUntilRest(\"Strength\", 1) end)\n"
        "RegisterGlobalEvent(9042, \"Crush\", function()\n"
        "    evt.ForPlayer(Players.Member0)\n"
        "    for i = 1, 10 do evt.AddStatUntilRest(\"Intellect\", -100) end\n"
        "end)\n";
    std::string error;
    const std::optional<ScriptedEventProgram> program =
        ScriptedEventProgram::loadFromLuaText(source, "@stat_until_rest_test.lua", ScriptedEventScope::Global, error);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());
    Party party = {};
    PartySeed seed = {};
    Character member = {};
    member.name = "Ada";
    member.might = 20;
    member.intellect = 30;
    member.maxHealth = 10;
    member.health = 10;
    seed.members = {member, member};
    party.seed(seed);
    EventRuntime eventRuntime = {};
    EventRuntimeState runtimeState = {};
    const auto actual = [&party](size_t index, uint32_t rawStatId)
    {
        return GameMechanics::resolveCharacterDisplayedActualPrimaryStat(
            *party.member(index), rawStatId, nullptr, nullptr, nullptr);
    };
    constexpr uint32_t ActualMight = 0x27;
    constexpr uint32_t ActualIntellect = 0x28;

    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9040, runtimeState, &party));
    CHECK_EQ(party.member(0)->temporaryEventBonuses.might, 40);
    CHECK_EQ(party.member(0)->temporaryEventBonuses.intellect, -40);
    CHECK_EQ(actual(0, ActualMight), 60);
    CHECK_EQ(actual(0, ActualIntellect), -10);
    CHECK_EQ(actual(1, ActualMight), 20);
    CHECK_EQ(actual(1, ActualIntellect), 30);
    CHECK_EQ(party.member(1)->temporaryEventBonuses.might, 0);
    CHECK_EQ(party.member(1)->temporaryEventBonuses.intellect, 0);

    // The bonus stays within [-255, 255]; an unknown stat ends the handler with an error.
    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9042, runtimeState, &party));
    CHECK_EQ(party.member(0)->temporaryEventBonuses.intellect, -255);
    {
        CerrCapture capture;
        eventRuntime.executeEventById(std::nullopt, program, 9041, runtimeState, &party);
        CHECK(capture.text.str().find("unknown stat 'Strength'") != std::string::npos);
    }

    party.restAndHealAll();
    CHECK_EQ(party.member(0)->temporaryEventBonuses.might, 0);
    CHECK_EQ(party.member(0)->temporaryEventBonuses.intellect, 0);
    CHECK_EQ(actual(0, ActualMight), 20);
    CHECK_EQ(actual(0, ActualIntellect), 30);
}

TEST_CASE("the event variable ActualMight counts an equipped item's and a spell's bonus once each, as the sheet")
{
    REQUIRE_MESSAGE(OpenYAMM::Tests::regressionGameDataLoaded(), OpenYAMM::Tests::regressionGameDataFailure().c_str());
    const OpenYAMM::Tests::RegressionGameData &gameData = OpenYAMM::Tests::regressionGameData();
    const std::string source = eventSupportText() + "\n"
        "RegisterGlobalEvent(9050, \"Strong\", function()\n"
        "    evt.ForPlayer(Players.Member0)\n"
        "    local results = {}\n"
        "    for _, value in ipairs({19, 20, 29, 30}) do\n"
        "        results[#results + 1] = IsAtLeast(ActualMight, value) and \"y\" or \"n\"\n"
        "    end\n"
        "    evt.StatusText(table.concat(results))\n"
        "end)\n";
    std::string error;
    const std::optional<ScriptedEventProgram> program =
        ScriptedEventProgram::loadFromLuaText(source, "@actual_might_test.lua", ScriptedEventScope::Global, error);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());
    Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    REQUIRE_EQ(party.member(0)->might, 14u);
    const auto statusAfterEvent = [&]()
    {
        EventRuntime eventRuntime = {};
        EventRuntimeState runtimeState = {};
        REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9050, runtimeState, &party));
        REQUIRE_FALSE(runtimeState.statusMessages.empty());
        return runtimeState.statusMessages.back();
    };
    const auto actualMight = [&]()
    {
        return GameMechanics::resolveCharacterDisplayedActualPrimaryStat(*party.member(0), 0x27, &gameData.itemTable,
            &gameData.standardItemEnchantTable, &gameData.specialItemEnchantTable);
    };
    const auto sheetMight = [&]()
    {
        return GameMechanics::buildCharacterSheetSummary(*party.member(0), &gameData.itemTable,
            &gameData.standardItemEnchantTable, &gameData.specialItemEnchantTable).might.actual;
    };

    // An amulet of Might +5: 14 + 5, not 14 + 5 + 5.
    InventoryItem amulet;
    amulet.objectDescriptionId = 147;
    amulet.standardEnchantId = 1;
    amulet.standardEnchantPower = 5;
    REQUIRE_EQ(gameData.itemTable.get(147)->equipStat, "Amulet");
    REQUIRE(party.forceEquippedItem(0, EquipmentSlot::Amulet, amulet));
    CHECK_EQ(actualMight(), 19);
    CHECK_EQ(sheetMight(), 19);
    CHECK_EQ(statusAfterEvent(), "ynnn");

    // Day of the Gods +10 on top: each bonus once.
    party.applyPartyBuff(PartyBuffId::DayOfGods, 3600.0f, 10, spellIdValue(SpellId::DayOfGods), 10,
        SkillMastery::Master, 0);
    CHECK_EQ(actualMight(), 29);
    CHECK_EQ(sheetMight(), 29);
    CHECK_EQ(statusAfterEvent(), "yyyn");
}

namespace
{
// A scene that is also a world runtime, for queries that read the world (turn-based mode).
class TurnBasedScene : public MissileScene, public OpenYAMM::Tests::PartySpellTestWorldRuntime
{
public:
    // Ground at z 100 for x >= 0, none west of it; the given height is passed on.
    std::optional<float> eventFloorHeight(float x, float, std::optional<float> z) const override
    {
        return x >= 0.0f ? std::optional<float>(100.0f + z.value_or(0.0f)) : std::nullopt;
    }
};
}

TEST_CASE("evt.IsTurnBased is true while the world runs turn-based combat")
{
    const std::string source = eventSupportText() + "\n"
        "RegisterGlobalEvent(9043, \"Tick\", function()\n"
        "    if evt.IsTurnBased() then evt.StatusText(\"turn\") else evt.StatusText(\"real\") end\n"
        "end)\n";
    std::string error;
    const std::optional<ScriptedEventProgram> program =
        ScriptedEventProgram::loadFromLuaText(source, "@turn_based_test.lua", ScriptedEventScope::Global, error);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());
    EventRuntime eventRuntime = {};
    EventRuntimeState runtimeState = {};
    TurnBasedScene scene;

    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9043, runtimeState, nullptr, &scene));
    scene.setTurnBasedActorMode(ActorTurnBasedMode::Hold);
    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9043, runtimeState, nullptr, &scene));
    scene.setTurnBasedActorMode(ActorTurnBasedMode::MoveOnly);
    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9043, runtimeState, nullptr, &scene));
    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9043, runtimeState, nullptr));
    CHECK_EQ(runtimeState.statusMessages, std::vector<std::string>{"real", "turn", "turn", "real"});
}

TEST_CASE("evt.FloorHeight returns the world's floor under a point, or nil")
{
    const std::string source = eventSupportText() + "\n"
        "RegisterGlobalEvent(9044, \"Ground\", function()\n"
        "    local function show(h) evt.StatusText(h and string.format('%.0f', h) or 'nil') end\n"
        "    show(evt.FloorHeight(10, 20))\n"
        "    show(evt.FloorHeight(10, 20, 5))\n"
        "    show(evt.FloorHeight(-10, 20))\n"
        "end)\n";
    std::string error;
    const std::optional<ScriptedEventProgram> program =
        ScriptedEventProgram::loadFromLuaText(source, "@floor_height_test.lua", ScriptedEventScope::Global, error);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());
    EventRuntime eventRuntime = {};
    EventRuntimeState runtimeState = {};
    TurnBasedScene scene;

    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9044, runtimeState, nullptr, &scene));
    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9044, runtimeState, nullptr));
    CHECK_EQ(runtimeState.statusMessages,
        std::vector<std::string>{"100", "105", "nil", "nil", "nil", "nil"});
}

TEST_CASE("an event that gives experience and shows no text of its own says how much (OY-489)")
{
    const std::string source = eventSupportText() + "\n"
        "RegisterGlobalEvent(9030, \"Quiet reward\", function()\n"
        "    AddValue(Experience, 500)\n"
        "end)\n"
        "RegisterGlobalEvent(9031, \"Told reward\", function()\n"
        "    AddValue(Experience, 500)\n"
        "    evt.StatusText(\"+500 Experience.\")\n"
        "end)\n";
    std::string error;
    const std::optional<ScriptedEventProgram> program =
        ScriptedEventProgram::loadFromLuaText(source, "@experience_notice_test.lua", ScriptedEventScope::Global, error);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());
    Party party = {};
    PartySeed seed = {};
    seed.members.resize(2);
    party.seed(seed);
    EventRuntime eventRuntime = {};
    EventRuntimeState runtimeState = {};
    runtimeState.unscaledExperience = true;

    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9030, runtimeState, &party));
    REQUIRE_EQ(runtimeState.statusMessages.size(), 1u);
    CHECK_EQ(runtimeState.statusMessages.front(), "+500 experience");
    CHECK_EQ(runtimeState.handlerExperienceAward, 0);

    runtimeState.statusMessages.clear();
    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9031, runtimeState, &party));
    REQUIRE_EQ(runtimeState.statusMessages.size(), 1u);
    CHECK_EQ(runtimeState.statusMessages.front(), "+500 Experience.");
}

TEST_CASE("evt.TownPortalRefusal says why a Town Portal would be refused here and now, as the cast does (Kore S-13)")
{
    const std::string source = eventSupportText() + "\n"
        "RegisterGlobalEvent(9045, \"Way home\", function()\n"
        "    evt.StatusText(evt.TownPortalRefusal() or \"free\")\n"
        "end)\n";
    std::string error;
    const std::optional<ScriptedEventProgram> program =
        ScriptedEventProgram::loadFromLuaText(source, "@town_portal_test.lua", ScriptedEventScope::Global, error);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());
    EventRuntime eventRuntime = {};
    EventRuntimeState runtimeState = {};
    TurnBasedScene scene;
    Party party = {};
    PartySeed seed = {};
    seed.members.resize(1);
    party.seed(seed);
    const auto ask = [&]()
    {
        REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9045, runtimeState, &party, &scene));
        return PartySpellSystem::townPortalRefusal(party, scene);
    };

    // Free: a map that allows it, nobody near.
    CHECK_FALSE(ask().has_value());

    // A hostile that has seen the party, beside it: Standard still allows it here (its skill rule is the caster's).
    GameplayRuntimeActorState hostile = {};
    hostile.hostileToParty = true;
    hostile.hasDetectedParty = true;
    hostile.preciseX = 300.0f;
    hostile.radius = 40;
    scene.addActor(hostile);
    CHECK_FALSE(ask().has_value());

    // Under MAW's Beyond Madness the ruleset refuses it with enemies near, in its own words.
    RulesetOptions options;
    options.challengeMode = RulesetChallengeMode::BeyondMadness;
    const std::unique_ptr<MawRules> madness = std::make_unique<MawRules>(options, MawMapLevels{});
    party.setRules(&madness->gameRules());
    REQUIRE(ask().has_value());
    CHECK_EQ(*PartySpellSystem::townPortalRefusal(party, scene), "Madness is not a place for cowards");

    // A map that forbids Town Portal refuses before anything else.
    scene.setNoTeleportMap(true);
    REQUIRE(ask().has_value());
    CHECK_EQ(*PartySpellSystem::townPortalRefusal(party, scene), "Spell failed");

    CHECK_EQ(runtimeState.statusMessages,
        std::vector<std::string>{"free", "free", "Madness is not a place for cowards", "Spell failed"});

    // Without a party or a world (a script run outside a map) the call answers nil.
    runtimeState.statusMessages.clear();
    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9045, runtimeState, &party));
    CHECK_EQ(runtimeState.statusMessages, std::vector<std::string>{"free"});
    party.setRules(nullptr);
}

namespace
{
// Records the actor placements an event asks for, in both forms (Kore W-12).
class PlacementScene : public MissileScene
{
public:
    bool setMapActorPosition(size_t actorIndex, float, float, float z) override
    {
        calls.push_back("ground " + std::to_string(actorIndex) + " " + std::to_string(static_cast<int>(z)));
        return true;
    }

    bool setMapActorPositionInAir(size_t actorIndex, float, float, float z) override
    {
        calls.push_back("air " + std::to_string(actorIndex) + " " + std::to_string(static_cast<int>(z)));
        return true;
    }

    std::vector<std::string> calls;
};
}

TEST_CASE("evt.SetMapActorPosition with a fifth argument true asks the world to put the walker in the air (Kore W-12)")
{
    const std::string source = eventSupportText() + "\n"
        "RegisterGlobalEvent(9046, \"Drop\", function()\n"
        "    evt.SetMapActorPosition(2, 10, 20, 448)\n"
        "    evt.SetMapActorPosition(3, 10, 20, 448, true)\n"
        "    evt.SetMapActorPosition(4, 10, 20, 448, false)\n"
        "end)\n";
    std::string error;
    const std::optional<ScriptedEventProgram> program =
        ScriptedEventProgram::loadFromLuaText(source, "@actor_position_test.lua", ScriptedEventScope::Global, error);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());
    EventRuntime eventRuntime = {};
    EventRuntimeState runtimeState = {};
    PlacementScene scene;

    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9046, runtimeState, nullptr, &scene));
    CHECK_EQ(scene.calls, std::vector<std::string>{"ground 2 448", "air 3 448", "ground 4 448"});
}

TEST_CASE("evt.GetPartyMemberName names a member; evt.SetMapNote and evt.RemoveMapNote pin the map (Kore S-1, S-2)")
{
    const std::string source = eventSupportText() + "\n"
        "RegisterGlobalEvent(9047, \"Names\", function()\n"
        "    evt.StatusText(evt.GetPartyMemberName(1) .. \"/\" .. tostring(evt.GetPartyMemberName(2))\n"
        "        .. \"/\" .. tostring(evt.GetPartyMemberName(-1)))\n"
        "    evt.StatusText(tostring(evt.SetMapNote(121101, 100.4, -200, \"A ripe Cradle\")))\n"
        "    evt.StatusText(tostring(evt.SetMapNote(121102, 5, 6, \"Elsewhere\", \"KR_LASTLEAF.odm\")))\n"
        "    evt.StatusText(tostring(evt.SetMapNote(1000000, 0, 0, \"The player's own range\")))\n"
        "end)\n"
        "RegisterGlobalEvent(9048, \"Unpin\", function()\n"
        "    evt.StatusText(tostring(evt.RemoveMapNote(121101)) .. \"/\" .. tostring(evt.RemoveMapNote(121101)))\n"
        "end)\n";
    std::string error;
    const std::optional<ScriptedEventProgram> program =
        ScriptedEventProgram::loadFromLuaText(source, "@map_note_test.lua", ScriptedEventScope::Global, error);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());
    EventRuntime eventRuntime = {};
    EventRuntimeState runtimeState = {};
    runtimeState.mapFileName = "kr_firstleaf.odm";
    Party party = {};
    PartySeed seed = {};
    Character member = {};
    member.name = "Ada";
    seed.members.push_back(member);
    member.name = "Brom";
    seed.members.push_back(member);
    party.seed(seed);

    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9047, runtimeState, &party));
    CHECK_EQ(runtimeState.statusMessages, std::vector<std::string>{"Brom/nil/nil", "true", "true", "false"});
    const JournalMapNote *pNote = party.campaign().findJournalMapNote("kr_firstleaf.odm", 121101);
    REQUIRE(pNote != nullptr);
    CHECK_EQ(pNote->x, 100);
    CHECK_EQ(pNote->y, -200);
    CHECK_EQ(pNote->text, "A ripe Cradle");
    CHECK_FALSE(pNote->personal);
    CHECK(party.campaign().findJournalMapNote("kr_lastleaf.odm", 121102) != nullptr);
    CHECK(party.campaign().findJournalMapNote("kr_firstleaf.odm", 1000000) == nullptr);

    runtimeState.statusMessages.clear();
    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9048, runtimeState, &party));
    CHECK_EQ(runtimeState.statusMessages, std::vector<std::string>{"true/false"});
    CHECK(party.campaign().findJournalMapNote("kr_firstleaf.odm", 121101) == nullptr);
}

TEST_CASE("evt.PlayActorClip's fourth argument plays the clip over the actor's motion (Kore, lane C's held clip)")
{
    const std::string source = eventSupportText() + "\n"
        "RegisterGlobalEvent(9049, \"Clips\", function()\n"
        "    evt.PlayActorClip(3, \"Sleep\", \"hold\", true)\n"
        "    evt.PlayActorClip(4, \"Dock\", \"hold\")\n"
        "    evt.PlayActorClip(5, \"Wake\", false, true)\n"
        "end)\n";
    std::string error;
    const std::optional<ScriptedEventProgram> program =
        ScriptedEventProgram::loadFromLuaText(source, "@held_clip_test.lua", ScriptedEventScope::Global, error);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());
    EventRuntime eventRuntime = {};
    EventRuntimeState runtimeState = {};
    Party party = {};

    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9049, runtimeState, &party));
    REQUIRE(runtimeState.actorPresentations.contains(3));
    CHECK(runtimeState.actorPresentations[3].hold);
    CHECK(runtimeState.actorPresentations[3].overMotion);
    CHECK(runtimeState.actorPresentations[4].hold);
    CHECK_FALSE(runtimeState.actorPresentations[4].overMotion);
    CHECK_FALSE(runtimeState.actorPresentations[5].hold);
    CHECK_FALSE(runtimeState.actorPresentations[5].loop);
    CHECK(runtimeState.actorPresentations[5].overMotion);
}

TEST_CASE("evt.AskChoiceWithAnswerSteps' fifth argument heads an event's box with a title and a picture (Kore S-4)")
{
    const std::string source = eventSupportText() + "\n"
        "RegisterGlobalEvent(9050, \"Cradle\", function()\n"
        "    evt.AskChoiceWithAnswerSteps(9050, 2, \"A Cradle.\", {{Answer = \"Ironwood nut\", Step = 1}},\n"
        "        {Title = \"Cradle\", Picture = \"kr_box_cradle\"})\n"
        "end)\n"
        "RegisterGlobalEvent(9051, \"No seed\", function()\n"
        "    evt.AskChoiceWithAnswerSteps(9051, 2, \"A Cradle. You carry no seed.\", {},\n"
        "        {Title = \"Cradle\", Picture = \"kr_box_cradle\"})\n"
        "end)\n"
        "RegisterGlobalEvent(9052, \"Plain\", function()\n"
        "    evt.AskChoiceWithAnswerSteps(9052, 2, \"Which way?\", {{Answer = \"North\", Step = 1}})\n"
        "end)\n";
    std::string error;
    const std::optional<ScriptedEventProgram> program =
        ScriptedEventProgram::loadFromLuaText(source, "@box_heading_test.lua", ScriptedEventScope::Global, error);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());
    EventRuntime eventRuntime = {};
    Party party = {};
    const auto build =
        [](EventRuntimeState &state)
        {
            return buildEventDialogContent(
                state, 0, true, nullptr, nullptr, nullptr, nullptr, nullptr, nullptr, nullptr, nullptr, nullptr, 0.0f);
        };

    EventRuntimeState boxState = {};
    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9050, boxState, &party));
    REQUIRE(boxState.pendingDialogueContext.has_value());
    CHECK_EQ(boxState.pendingDialogueContext->headingTitle, "Cradle");
    CHECK_EQ(boxState.pendingDialogueContext->headingPicture, "kr_box_cradle");
    const EventDialogContent box = build(boxState);
    CHECK_EQ(box.houseTitle, "Cradle");
    CHECK(box.participantVisual == EventDialogParticipantVisual::Picture);
    CHECK_EQ(box.participantTextureName, "kr_box_cradle");
    REQUIRE_EQ(box.actions.size(), 1u);
    CHECK_EQ(box.actions[0].label, "Ironwood nut");

    // An open box keeps its heading over a save and a load (save version 209).
    GameSaveData save = {};
    save.hasOutdoorRuntimeState = true;
    save.outdoorWorld.eventRuntimeState = boxState;
    const uint64_t ticks = uint64_t(std::chrono::steady_clock::now().time_since_epoch().count());
    const std::filesystem::path path =
        std::filesystem::temp_directory_path() / ("openyamm_box_heading_" + std::to_string(ticks) + ".oysav");
    REQUIRE_MESSAGE(saveGameDataToPath(path, save, error), error.c_str());
    const std::optional<GameSaveData> loaded = loadGameDataFromPath(path, error);
    std::filesystem::remove(path);
    REQUIRE_MESSAGE(loaded.has_value(), error.c_str());
    REQUIRE(loaded->outdoorWorld.eventRuntimeState.has_value());
    REQUIRE(loaded->outdoorWorld.eventRuntimeState->pendingDialogueContext.has_value());
    CHECK_EQ(loaded->outdoorWorld.eventRuntimeState->pendingDialogueContext->headingTitle, "Cradle");
    CHECK_EQ(loaded->outdoorWorld.eventRuntimeState->pendingDialogueContext->headingPicture, "kr_box_cradle");

    // No answers: the message alone, under the same title and picture.
    EventRuntimeState messageState = {};
    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9051, messageState, &party));
    const EventDialogContent message = build(messageState);
    CHECK_EQ(message.houseTitle, "Cradle");
    CHECK(message.participantVisual == EventDialogParticipantVisual::Picture);
    CHECK(message.actions.empty());
    REQUIRE_FALSE(message.lines.empty());

    // Without the fifth argument the box is as before.
    EventRuntimeState plainState = {};
    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9052, plainState, &party));
    const EventDialogContent plain = build(plainState);
    CHECK(plain.houseTitle.empty());
    CHECK(plain.participantVisual == EventDialogParticipantVisual::Portrait);
    CHECK(plain.participantTextureName.empty());
}

TEST_CASE("event spell lessons learn only catalogued spells on the selected writable party member")
{
    struct SpellScene : MissileScene
    {
        SpellTable spells;
        const SpellTable *spellTable() const override { return &spells; }
    } scene;
    REQUIRE(scene.spells.loadFromRows({{"1", "", "Fire Bolt", "Fire", "Bolt", "A spark"}}));
    const std::string source = eventSupportText() + R"lua(
RegisterGlobalEvent(9040, "Learn", function()
    evt.SetGlobalVar("learned", evt.LearnPartyMemberSpell(1, 1) and 1 or 0)
end)
RegisterGlobalEvent(9041, "Invalid", function()
    assert(not evt.LearnPartyMemberSpell(-1, 1))
    assert(not evt.LearnPartyMemberSpell(99, 1))
    assert(not evt.LearnPartyMemberSpell(0, 0))
    assert(not evt.LearnPartyMemberSpell(0, -1))
    assert(not evt.LearnPartyMemberSpell(0, 9999))
    assert(evt.GetSpellName(9999) == nil)
end)
RegisterCanShowTopic(9042, function()
    assert(not evt.LearnPartyMemberSpell(0, 1))
    evt.TopicTitle(evt.GetSpellName(1))
    return true
end)
)lua";
    std::string error;
    const std::optional<ScriptedEventProgram> program =
        ScriptedEventProgram::loadFromLuaText(source, "@spell_lesson.lua", ScriptedEventScope::Global, error);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());
    EventRuntime runtime;
    EventRuntimeState state;
    Party party;
    PartySeed seed;
    seed.members.resize(2);
    party.seed(seed);
    std::string title;
    CHECK(runtime.canShowTopic(program, 9042, state, &party, &scene, &title));
    CHECK_EQ(title, "Fire Bolt");
    CHECK_FALSE(party.member(0)->knowsSpell(1));
    REQUIRE(runtime.executeEventById(std::nullopt, program, 9041, state, &party, &scene));
    REQUIRE(runtime.executeEventById(std::nullopt, program, 9040, state, &party, &scene));
    CHECK_EQ(state.namedGlobalVars.at("learned"), 1);
    CHECK(party.member(1)->knowsSpell(1));
    CHECK_FALSE(party.member(0)->knowsSpell(1));
    REQUIRE(runtime.executeEventById(std::nullopt, program, 9040, state, &party, &scene));
    CHECK_EQ(state.namedGlobalVars.at("learned"), 0);
    Party restored;
    restored.restoreSnapshot(party.snapshot());
    CHECK(restored.member(1)->knowsSpell(1));
    // No catalogue is not permission to add arbitrary spell ids.
    CHECK(runtime.executeEventById(std::nullopt, program, 9040, state, &party));
    CHECK_EQ(state.namedGlobalVars.at("learned"), 0);
}

TEST_CASE("a scripted dialogue close is a transient topic output and cannot be requested by can-show or map events")
{
    const std::string source = eventSupportText() + R"lua(
RegisterGlobalEvent(9043, "Close", function() evt.CloseDialog() end)
RegisterGlobalEvent(9044, "Ordinary", function() end)
RegisterCanShowTopic(9043, function() evt.CloseDialog(); return true end)
)lua";
    std::string error;
    const std::optional<ScriptedEventProgram> program =
        ScriptedEventProgram::loadFromLuaText(source, "@dialogue_close.lua", ScriptedEventScope::Global, error);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());
    EventRuntime runtime;
    EventRuntimeState state;
    CHECK(runtime.canShowTopic(program, 9043, state, nullptr));
    CHECK_FALSE(state.pendingDialogueClose);
    REQUIRE(runtime.executeEventById(std::nullopt, program, 9043, state));
    CHECK_FALSE(state.pendingDialogueClose);
    REQUIRE(runtime.executeNpcTopicEventById(std::nullopt, program, 9043, state));
    CHECK(state.pendingDialogueClose);
    REQUIRE(runtime.executeNpcTopicEventById(std::nullopt, program, 9044, state));
    CHECK_FALSE(state.pendingDialogueClose);
    REQUIRE(runtime.executeNpcTopicEventById(std::nullopt, program, 9043, state));
    clearTransientEventRuntimeState(state);
    CHECK_FALSE(state.pendingDialogueClose);
}


namespace
{
class EventActorScene : public MissileScene, public OpenYAMM::Tests::PartySpellTestWorldRuntime
{
public:
    std::vector<GameplayRuntimeActorState> actors;
    std::vector<GameplayMonsterSpawnRequest> spawns;
    int lastHealAmount = 0;

    size_t mapActorCount() const override { return actors.size(); }
    bool actorRuntimeState(size_t index, GameplayRuntimeActorState &state) const override
    {
        if (index >= actors.size())
        {
            return false;
        }
        state = actors[index];
        return true;
    }
    bool actorInspectState(size_t index, uint32_t, GameplayActorInspectState &state) const override
    {
        if (index >= actors.size())
        {
            return false;
        }
        state.currentHp = actors[index].currentHp;
        state.maxHp = actors[index].maxHp;
        return true;
    }
    bool healMapActor(size_t index, int amount) override
    {
        lastHealAmount = amount;
        actors[index].currentHp += amount;
        return true;
    }
    std::vector<size_t> spawnMonsters(const GameplayMonsterSpawnRequest &request) override
    {
        spawns.push_back(request);
        std::vector<size_t> indices;
        for (uint32_t n = 0; n < request.count; ++n)
        {
            GameplayRuntimeActorState actor;
            actor.npcId = request.npcId;
            actor.monsterId = request.monsterId;
            actor.group = request.group;
            actor.currentHp = actor.maxHp = 100;
            indices.push_back(actors.size());
            actors.push_back(actor);
        }
        return indices;
    }
};

class EventMapItemScene : public EventActorScene
{
public:
    std::vector<GameplayWorldItemInspectState> items;
    bool worldItemInspectState(size_t index, GameplayWorldItemInspectState &item) const override
    {
        if (index >= items.size())
        {
            return false;
        }
        item = items[index];
        return true;
    }
    bool takeWorldItemInspectState(size_t index, GameplayWorldItemInspectState &item) override
    {
        if (!worldItemInspectState(index, item))
        {
            return false;
        }
        items.erase(items.begin() + std::ptrdiff_t(index));
        return true;
    }
};
}

TEST_CASE("Lua ground item removal checks identity and read-only access without granting items or gold")
{
    EventMapItemScene scene;
    GameplayWorldItemInspectState item;
    item.item.objectDescriptionId = 1009;
    scene.items.push_back(item);
    item.item.objectDescriptionId = 198;
    item.isGold = true;
    item.goldAmount = 1000;
    scene.items.push_back(item);
    const std::string source = eventSupportText() + R"lua(
RegisterCanShowTopic(9065, function()
    assert(not evt.RemoveMapItem(1, 198))
    return true
end)
RegisterEvent(9066, nil, function()
    assert(not evt.RemoveMapItem(-1, 1009))
    assert(not evt.RemoveMapItem(99, 1009))
    assert(not evt.RemoveMapItem(0, 0))
    assert(not evt.RemoveMapItem(0, -1))
    assert(not evt.RemoveMapItem(0, 0x100000000))
    assert(not evt.RemoveMapItem(0, 198))
    assert(evt.RemoveMapItem(1, 198))
    assert(evt.RemoveMapItem(0, 1009))
    assert(not evt.RemoveMapItem(0, 1009))
end)
)lua";
    std::string error;
    const std::optional<ScriptedEventProgram> program = ScriptedEventProgram::loadFromLuaText(
        source, "@remove_map_item.lua", ScriptedEventScope::Map, error);
    REQUIRE_MESSAGE(program, error);
    EventRuntime runtime;
    EventRuntimeState state;
    Party party;
    party.seed(Party::createDefaultSeed());
    const int gold = party.gold();
    CHECK(runtime.canShowTopic(program, 9065, state, &party, &scene));
    REQUIRE_EQ(scene.items.size(), 2);
    CHECK(runtime.executeEventById(program, std::nullopt, 9066, state, &party, &scene));
    CHECK(scene.items.empty());
    CHECK_EQ(party.gold(), gold);
    CHECK_EQ(party.inventoryItemCount(1009), 0);
    CHECK(state.grantedItemIds.empty());
    CHECK(state.grantedItems.empty());
}

TEST_CASE("event actor queries include live summons, dead and hidden identities; healing is bounded and writable only")
{
    EventActorScene scene;
    GameplayRuntimeActorState actor;
    actor.npcId = 41;
    actor.group = 7;
    actor.monsterId = 10;
    actor.currentHp = actor.maxHp = 100;
    scene.actors.push_back(actor);
    actor.monsterId = 11;
    actor.currentHp = 0;
    actor.isDead = true;
    scene.actors.push_back(actor);
    actor.npcId = 42;
    actor.group = 8;
    actor.monsterId = 10;
    actor.currentHp = 300;
    actor.maxHp = 400;
    actor.isDead = false;
    actor.isInvisible = true;
    scene.actors.push_back(actor);
    const std::string source = eventSupportText() + R"lua(
RegisterCanShowTopic(9060, function()
    assert(#evt.GetMapActors{npcId = 41} == 2)
    assert(not evt.HealMapActor(2, 100))
    return true
end)
RegisterGlobalEvent(9061, "Queries", function()
    assert(#evt.GetMapActors{} == 3)
    assert(#evt.GetMapActors{alive = true} == 2)
    assert(evt.GetMapActors{alive = false}[1] == 1)
    assert(evt.GetMapActors{group = 8, monsterId = 10, alive = true}[1] == 2)
    assert(#evt.GetMapActors{npcId = 99} == 0)
    assert(not pcall(function() evt.GetMapActors{npcId = -1} end))
end)
RegisterGlobalEvent(9062, "Heal", function()
    assert(not evt.HealMapActor(-1, 10))
    assert(not evt.HealMapActor(0, 10))
    assert(not evt.HealMapActor(1, 10))
    assert(not evt.HealMapActor(99, 10))
    assert(not evt.HealMapActor(2, 0))
    assert(not evt.HealMapActor(2, -1))
    assert(evt.HealMapActor(2, 0x7fffffff))
    local hp, maxHp = evt.GetMapActorHealth(2)
    assert(hp == maxHp and hp == 400)
end)
)lua";
    std::string error;
    const std::optional<ScriptedEventProgram> program =
        ScriptedEventProgram::loadFromLuaText(source, "@actor_queries.lua", ScriptedEventScope::Global, error);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());
    EventRuntime runtime;
    EventRuntimeState state;
    CHECK(runtime.canShowTopic(program, 9060, state, nullptr, &scene));
    CHECK_EQ(scene.actors[2].currentHp, 300);
    CHECK_EQ(scene.lastHealAmount, 0);
    CHECK(runtime.executeEventById(std::nullopt, program, 9061, state, nullptr, &scene));
    CHECK(runtime.executeEventById(std::nullopt, program, 9062, state, nullptr, &scene));
    CHECK_EQ(scene.lastHealAmount, 100);
    CHECK_EQ(scene.actors[2].currentHp, 400);
}


TEST_CASE("NPC summons return count and live indices, reject invalid identity requests and retain non-NPC calls")
{
    REQUIRE_MESSAGE(OpenYAMM::Tests::regressionGameDataLoaded(),
        OpenYAMM::Tests::regressionGameDataFailure().c_str());
    const std::string source = eventSupportText() + R"lua(
RegisterGlobalEvent(9063, "NPC spawn", function()
    local count, actors = evt.SummonMonstersById{monster = 10, count = 1, npcId = 41, group = 17}
    assert(count == 1 and #actors == 1 and actors[1] == 0)
    assert(evt.GetMapActors{npcId = 41, group = 17}[1] == actors[1])
end)
RegisterGlobalEvent(9064, "Reject invalid identities", function()
    for _, request in ipairs{
        {monster = 10, count = 1, npcId = -1},
        {monster = 10, count = 1, npcId = 32768},
        {monster = 10, count = 1, npcId = 30000},
        {monster = 10, count = 2, npcId = 41},
    } do assert(not pcall(function() evt.SummonMonstersById(request) end)) end
end)
RegisterGlobalEvent(9065, "Existing MAW summon", function()
    local count = evt.SummonMonstersById{monster = 11, count = 2, group = 20}
    assert(count == 2)
    local actors = evt.GetMapActors{monsterId = 11, group = 20}
    assert(#actors == 2 and actors[1] == 1 and actors[2] == 2)
end)
RegisterCanShowTopic(9066, function()
    local count, actors = evt.SummonMonstersById{monster = 10}
    return count == 0 and #actors == 0
end)
)lua";
    std::string error;
    const std::optional<ScriptedEventProgram> program =
        ScriptedEventProgram::loadFromLuaText(source, "@npc_summons.lua", ScriptedEventScope::Global, error);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());
    EventRuntime runtime(nullptr, &OpenYAMM::Tests::regressionGameData().npcDialogTable);
    EventRuntimeState state;
    EventActorScene scene;
    REQUIRE(runtime.executeEventById(std::nullopt, program, 9063, state, nullptr, &scene));
    REQUIRE_EQ(scene.spawns.size(), 1u);
    CHECK_EQ(scene.spawns.front().npcId, 41u);
    CHECK_EQ(scene.spawns.front().group, 17u);
    REQUIRE(runtime.executeEventById(std::nullopt, program, 9064, state, nullptr, &scene));
    CHECK_EQ(scene.spawns.size(), 1u);
    REQUIRE(runtime.executeEventById(std::nullopt, program, 9065, state, nullptr, &scene));
    CHECK_EQ(scene.spawns.back().npcId, 0u);
    CHECK(runtime.canShowTopic(program, 9066, state, nullptr, &scene));
    CHECK_EQ(scene.spawns.size(), 2u);
}

