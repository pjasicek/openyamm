#include "doctest/doctest.h"

#include "game/events/EventRuntime.h"
#include "game/events/ScriptedEventProgram.h"
#include "game/gameplay/QuestHandInMarkers.h"
#include "game/party/Party.h"
#include "game/tables/HouseTable.h"
#include "game/tables/JournalQuestTable.h"
#include "game/tables/NpcDialogTable.h"

#include <filesystem>
#include <fstream>
#include <iterator>
#include <optional>
#include <string>
#include <vector>

using namespace OpenYAMM::Game;

namespace
{
std::string eventSupportLua()
{
    std::ifstream stream(
        std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/engine/scripts/common/event_support.lua");
    REQUIRE(stream.good());
    return std::string(std::istreambuf_iterator<char>(stream), std::istreambuf_iterator<char>());
}

// Topic 28 hands in quest 3 with item 741; topic 30 hands in quest 113 with four items of 200-204; topic 31 hands in
// quest 3 but is hidden by its condition; topic 32 hands in quest 3 by a way the metadata cannot state.
std::optional<ScriptedEventProgram> globalProgram()
{
    std::string error;
    std::optional<ScriptedEventProgram> program = ScriptedEventProgram::loadFromLuaText(eventSupportLua() + R"(
SetGlobalMetadata({
    questHandIns = {
    [28] = { { clears = {3}, items = {741} }, },
    [30] = { { clears = {113}, itemCounts = {{200, 204, 4}} }, },
    [31] = { { clears = {3} }, },
    [32] = { { clears = {3}, unknown = true }, },
    },
})
RegisterGlobalEvent(28, "Letter", function() end)
RegisterGlobalEvent(30, "Ingredients", function() end)
RegisterGlobalEvent(31, "Hidden", function() end)
RegisterCanShowTopic(31, function() return false end)
RegisterGlobalEvent(32, "Rumour", function() end)
)", "@quest_hand_in_test.lua", ScriptedEventScope::Global, error);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());
    return program;
}

struct Fixture
{
    Fixture()
    {
        const auto npcRow = [](const std::string &id, const std::string &name, const std::string &topic)
        {
            return std::vector<std::string>{id, name, "1", "0", "0", "0", "0", "0", "0", "0", topic, "0", "0", "0",
                "0", "0", "Notes"};
        };
        REQUIRE(npcs.loadNpcRows({{"#", "Name"}, npcRow("1", "Fellmoon", "28"), npcRow("2", "Hidden", "31"),
            npcRow("3", "Thistle", "30"), npcRow("4", "Gossip", "32")}));
        REQUIRE(npcs.loadTopicsFromRows({{"#", "Topic"}, {"28", "Letter", "", "", "0", "Jadame"},
            {"30", "Ingredients", "", "", "0", "Jadame"}, {"31", "Hidden", "", "", "0", "Jadame"},
            {"32", "Rumour", "", "", "0", "Jadame"}}));
        REQUIRE(journal.loadFromRows({{"3", "Deliver the letter", "", "Jadame"},
            {"113", "Bring the ingredients", "", "Jadame"}}));
        PartySeed seed;
        Character member;
        member.name = "Zoltan";
        seed.members.push_back(member);
        party.seed(seed);
        sources = {&party, &journal, &npcs, &houses, &runtimeState, &program, nullptr};
    }

    void carry(uint32_t item, uint8_t x)
    {
        InventoryItem inventoryItem;
        inventoryItem.objectDescriptionId = item;
        inventoryItem.width = 1;
        inventoryItem.height = 1;
        REQUIRE(party.member(0)->addInventoryItemAt(inventoryItem, x, 0));
    }

    Mm9QuestMarkerState marker(uint32_t npcId)
    {
        std::vector<uint32_t> watched;
        return questHandInMarkerForNpc(npcId, sources, eventRuntime, watched);
    }

    NpcDialogTable npcs;
    JournalQuestTable journal;
    HouseTable houses;
    Party party;
    EventRuntimeState runtimeState;
    std::optional<ScriptedEventProgram> program = globalProgram();
    EventRuntime eventRuntime;
    QuestHandInMarkerSources sources;
};
}

TEST_CASE("a hand-in topic marks its NPC grey while the quest is open and gold once the party meets its checks")
{
    Fixture fixture;
    CHECK(fixture.marker(1) == Mm9QuestMarkerState::None);

    fixture.party.campaign().setQuestBit(3, true);
    CHECK(fixture.marker(1) == Mm9QuestMarkerState::InProgress);

    fixture.carry(741, 0);
    CHECK(fixture.marker(1) == Mm9QuestMarkerState::Ready);

    // A topic its condition hides marks nothing; a hand-in the metadata cannot state stays grey.
    CHECK(fixture.marker(2) == Mm9QuestMarkerState::None);
    CHECK(fixture.marker(4) == Mm9QuestMarkerState::InProgress);

    // The quest handed in: the topic marks nothing any more.
    fixture.party.campaign().setQuestBit(3, false);
    CHECK(fixture.marker(1) == Mm9QuestMarkerState::None);

    // An NPC the events sent away marks nothing.
    fixture.party.campaign().setQuestBit(3, true);
    fixture.runtimeState.unavailableNpcIds.insert(1);
    CHECK(fixture.marker(1) == Mm9QuestMarkerState::None);
}

TEST_CASE("an item range hand-in turns gold when the party carries enough of the range")
{
    Fixture fixture;
    fixture.party.campaign().setQuestBit(113, true);

    for (uint8_t index = 0; index < 3; ++index)
    {
        fixture.carry(200 + index, index);
    }

    CHECK(fixture.marker(3) == Mm9QuestMarkerState::InProgress);
    fixture.carry(204, 3);
    CHECK(fixture.marker(3) == Mm9QuestMarkerState::Ready);
}

TEST_CASE("the quest marker cache rebuilds only when the stamp or a watched item changes")
{
    Fixture fixture;
    QuestHandInMarkerCache cache;
    const std::vector<QuestMarkerNpcActor> actors = {{5, 1}, {6, 3}};
    fixture.party.campaign().setQuestBit(3, true);

    cache.update(1, {}, actors, fixture.sources);
    CHECK(cache.markerForActor(5) == Mm9QuestMarkerState::InProgress);
    CHECK(cache.markerForActor(6) == Mm9QuestMarkerState::None);
    CHECK(cache.doorMarkers().empty());
    const uint64_t rebuilds = cache.rebuildCount();

    cache.update(1, {}, actors, fixture.sources);
    CHECK(cache.rebuildCount() == rebuilds);

    // The letter is watched: carrying it rebuilds under the same stamp.
    fixture.carry(741, 0);
    cache.update(1, {}, actors, fixture.sources);
    CHECK(cache.rebuildCount() == rebuilds + 1);
    CHECK(cache.markerForActor(5) == Mm9QuestMarkerState::Ready);

    cache.update(2, {}, {}, fixture.sources);
    CHECK(cache.rebuildCount() == rebuilds + 2);
    CHECK(cache.markerForActor(5) == Mm9QuestMarkerState::None);
}

TEST_CASE("NPC topic and house changes count as dialogue changes")
{
    Party party;
    const uint64_t before = party.dialogueEligibilityRevision();
    party.campaign().setNpcTopicOverride(1, 0, 28);
    CHECK(party.dialogueEligibilityRevision() > before);
    const uint64_t afterTopic = party.dialogueEligibilityRevision();
    party.campaign().setNpcHouseOverride(1, 7);
    CHECK(party.dialogueEligibilityRevision() > afterTopic);
    const uint64_t afterHouse = party.dialogueEligibilityRevision();
    party.campaign().setNpcUnavailable(1, true);
    CHECK(party.dialogueEligibilityRevision() > afterHouse);
    const uint64_t afterUnavailable = party.dialogueEligibilityRevision();
    party.campaign().setNpcUnavailable(1, true);
    CHECK(party.dialogueEligibilityRevision() == afterUnavailable);
}

TEST_CASE("an NPC lists each open quest it takes, at the state the party can hand it in")
{
    Fixture fixture;
    std::vector<uint32_t> watched;
    std::vector<QuestMarkerHandIn> handIns;
    fixture.party.campaign().setQuestBit(3, true);
    CHECK(questHandInMarkerForNpc(1, fixture.sources, fixture.eventRuntime, watched, &handIns)
        == Mm9QuestMarkerState::InProgress);
    REQUIRE(handIns.size() == 1);
    CHECK(handIns.front().npcId == 1);
    CHECK(handIns.front().qbitId == 3);
    CHECK(handIns.front().state == Mm9QuestMarkerState::InProgress);
    CHECK(watched == std::vector<uint32_t>{741});

    // A topic its condition hides lists nothing.
    handIns.clear();
    questHandInMarkerForNpc(2, fixture.sources, fixture.eventRuntime, watched, &handIns);
    CHECK(handIns.empty());

    fixture.carry(741, 0);
    handIns.clear();
    questHandInMarkerForNpc(1, fixture.sources, fixture.eventRuntime, watched, &handIns);
    REQUIRE(handIns.size() == 1);
    CHECK(handIns.front().state == Mm9QuestMarkerState::Ready);
}
