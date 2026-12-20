#include "doctest/doctest.h"

#include "game/content/ContentModHandIns.h"
#include "game/content/ContentModMapAdditions.h"
#include "game/events/EventRuntime.h"
#include "game/events/ScriptedEventProgram.h"
#include "game/gameplay/QuestHandInMarkers.h"
#include "game/party/Party.h"
#include "game/tables/HouseTable.h"
#include "game/tables/JournalQuestTable.h"
#include "game/tables/NpcDialogTable.h"

#include <algorithm>
#include <filesystem>
#include <fstream>
#include <iterator>
#include <optional>
#include <string>
#include <vector>

using namespace OpenYAMM::Game;

namespace
{
constexpr uint32_t Seal = 14002;
constexpr uint32_t Blade = 14001;
constexpr uint32_t QuestTaken = 140001;
constexpr uint32_t QuestDone = 140002;
constexpr uint16_t TakeTopic = 61002;
constexpr uint16_t SealTopic = 61003;
constexpr char NotReadyText[] = "Bring me the seal.";

std::string eventSupportLua()
{
    std::ifstream stream(
        std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/engine/scripts/common/event_support.lua");
    REQUIRE(stream.good());
    return std::string(std::istreambuf_iterator<char>(stream), std::istreambuf_iterator<char>());
}

// The example's two hand-ins (examples/mods/bloodmoon_isle/mods/bloodmoon_isle/tables/hand_ins.yml): taking the quest,
// then handing in `count` seals for the blade and 1000 gold.
std::vector<ContentModHandIn> velaHandIns(uint32_t count)
{
    ContentModHandIn take;
    take.mod = "isle";
    take.topic = TakeTopic;
    take.forbidsQBits = {QuestTaken, QuestDone};
    take.setQBits = {QuestTaken};
    take.text = "Bring me the Blood Moon Seal.";
    take.show = ContentModHandInShow::QuestState;

    ContentModHandIn seal;
    seal.mod = "isle";
    seal.topic = SealTopic;
    seal.requiresQBits = {QuestTaken};
    seal.forbidsQBits = {QuestDone};
    seal.consumeItem = Seal;
    seal.consumeCount = count;
    seal.rewardItem = Blade;
    seal.rewardGold = 1000;
    seal.setQBits = {QuestDone};
    seal.clearQBits = {QuestTaken};
    seal.text = "The pact is broken.";
    seal.notReadyText = NotReadyText;
    seal.show = ContentModHandInShow::QuestState;
    return {take, seal};
}

std::optional<ScriptedEventProgram> velaProgram(uint32_t count)
{
    const std::string lua = contentModTopicsLua(
        {{"isle", TakeTopic, "The cult", ""}, {"isle", SealTopic, "The seal", ""}}, velaHandIns(count));
    std::string error;
    std::optional<ScriptedEventProgram> program = ScriptedEventProgram::loadFromLuaText(
        eventSupportLua() + lua, "@content_hand_in_test.lua", ScriptedEventScope::Global, error);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());
    return program;
}

InventoryItem sealItem()
{
    InventoryItem item;
    item.objectDescriptionId = Seal;
    item.width = 1;
    item.height = 1;
    return item;
}

struct HandInFixture
{
    explicit HandInFixture(uint32_t count = 1, size_t memberCount = 1)
        : program(velaProgram(count))
    {
        PartySeed seed;

        for (size_t index = 0; index < memberCount; ++index)
        {
            Character member;
            member.name = "Member " + std::to_string(index);
            seed.members.push_back(member);
        }

        party.seed(seed);
        party.campaign().setQuestBit(QuestTaken, true);
        goldBefore = party.gold();
    }

    void carry(size_t memberIndex, uint8_t x)
    {
        REQUIRE(party.member(memberIndex)->addInventoryItemAt(sealItem(), x, 0));
    }

    void handIn()
    {
        runtimeState.messages.clear();
        eventRuntime.executeNpcTopicEventById(std::nullopt, program, SealTopic, runtimeState, &party);
    }

    bool handedIn() const
    {
        return party.campaign().hasQuestBit(QuestDone) && !party.campaign().hasQuestBit(QuestTaken);
    }

    bool rewardGiven() const
    {
        return party.gold() != goldBefore
            || std::any_of(runtimeState.grantedItems.begin(), runtimeState.grantedItems.end(),
                [](const InventoryItem &item) { return item.objectDescriptionId == Blade; });
    }

    bool questSoundQueued() const
    {
        return std::any_of(runtimeState.portraitFxRequests.begin(), runtimeState.portraitFxRequests.end(),
            [](const EventRuntimeState::PortraitFxRequest &request)
            {
                return request.kind == PortraitFxEventKind::QuestComplete;
            });
    }

    // Nothing changed: the quest stays taken, no reward, no status line, no sound; the NPC says not_ready_text.
    void checkRefused() const
    {
        CHECK_FALSE(handedIn());
        CHECK_FALSE(rewardGiven());
        CHECK(runtimeState.statusMessages.empty());
        CHECK_FALSE(questSoundQueued());
        CHECK(runtimeState.messages == std::vector<std::string>{NotReadyText});
    }

    Party party;
    EventRuntimeState runtimeState;
    EventRuntime eventRuntime;
    std::optional<ScriptedEventProgram> program;
    int goldBefore = 0;
};
}

TEST_CASE("content hand-in waiting seal does not count")
{
    // A seal an event gave that waits for room is not in the party's hands: the hand-in neither counts nor takes it.
    HandInFixture fixture;
    fixture.party.waitingGivenItems().push_back(sealItem());
    CHECK_FALSE(fixture.party.planItemTake(Seal, 1).has_value());

    fixture.handIn();
    fixture.checkRefused();
    REQUIRE(fixture.party.waitingGivenItems().size() == 1);
    CHECK(fixture.party.waitingGivenItems().front().objectDescriptionId == Seal);

    // Nor one an event is still giving.
    fixture.party.waitingGivenItems().clear();
    fixture.runtimeState.grantedItems.push_back(sealItem());
    fixture.handIn();
    CHECK_FALSE(fixture.handedIn());
    CHECK(fixture.runtimeState.grantedItems.size() == 1);
}

TEST_CASE("content hand-in held seal")
{
    // The seal on the cursor is taken first, and leaves the cursor with the next frame (takenHeldItemId); a second
    // seal in a bag stays.
    HandInFixture fixture;
    fixture.carry(0, 0);
    fixture.party.setHeldItemForQueries(sealItem());
    const std::optional<ItemTakePlan> plan = fixture.party.planItemTake(Seal, 1);
    REQUIRE(plan.has_value());
    CHECK(plan->takesHeldItem());
    REQUIRE(plan->locations.size() == 1);

    fixture.handIn();
    CHECK(fixture.handedIn());
    CHECK(fixture.party.heldItemIdForQueries() == 0);
    CHECK(fixture.runtimeState.takenHeldItemId == Seal);
    CHECK(fixture.party.inventoryItemCount(Seal) == 1);
    CHECK(fixture.party.gold() == fixture.goldBefore + 1000);
    REQUIRE(fixture.runtimeState.grantedItems.size() == 1);
    CHECK(fixture.runtimeState.grantedItems.front().objectDescriptionId == Blade);
    CHECK(fixture.runtimeState.messages == std::vector<std::string>{"The pact is broken."});
    // Success alone gives the status line and the quest sound.
    CHECK(fixture.runtimeState.statusMessages.size() == 1);
    CHECK(fixture.questSoundQueued());

    // Handed in once: a second click changes nothing (the done QBit forbids it).
    fixture.handIn();
    CHECK(fixture.party.inventoryItemCount(Seal) == 1);
    CHECK(fixture.party.gold() == fixture.goldBefore + 1000);
    CHECK(fixture.runtimeState.grantedItems.size() == 1);
}

TEST_CASE("content hand-in pouch counted once")
{
    // A seal in the shared quest pouch is the party's, not each member's: one seal for two members is one.
    HandInFixture fixture(2, 2);
    REQUIRE(fixture.party.addToPouch(ItemPouch::Quest, sealItem()));
    CHECK(fixture.party.inventoryItemCount(Seal) == 1);
    CHECK_FALSE(fixture.party.planItemTake(Seal, 2).has_value());

    fixture.handIn();
    fixture.checkRefused();
    CHECK(fixture.party.pouchItems(ItemPouch::Quest).size() == 1);

    // A second seal in a bag makes two: the bag's goes before the pouch's, equipment last.
    fixture.carry(1, 0);
    fixture.party.member(0)->equipment.ring1 = Seal;
    const std::optional<ItemTakePlan> plan = fixture.party.planItemTake(Seal, 3);
    REQUIRE(plan.has_value());
    REQUIRE(plan->locations.size() == 3);
    CHECK(plan->locations[0].source == ItemTakeSource::MemberBag);
    CHECK(plan->locations[0].memberIndex == 1);
    CHECK(plan->locations[1].source == ItemTakeSource::Pouch);
    CHECK(plan->locations[2].source == ItemTakeSource::Equipment);
    CHECK_FALSE(fixture.party.planItemTake(Seal, 4).has_value());

    fixture.handIn();
    CHECK(fixture.handedIn());
    CHECK(fixture.party.pouchItems(ItemPouch::Quest).empty());
    CHECK(fixture.party.member(1)->inventory.empty());
    // The worn one was not needed.
    CHECK(fixture.party.equippedItemId(0, EquipmentSlot::Ring1) == Seal);
}

TEST_CASE("content hand-in missing seal keeps reward")
{
    HandInFixture fixture;
    fixture.handIn();
    fixture.checkRefused();

    // One seal of two is not enough: the one there stays.
    fixture.carry(0, 0);
    CHECK_FALSE(fixture.party.planItemTake(Seal, 2).has_value());

    // A plan with a place that emptied since it was made takes nothing, not even from the places still full.
    fixture.party.setHeldItemForQueries(sealItem());
    const std::optional<ItemTakePlan> plan = fixture.party.planItemTake(Seal, 2);
    REQUIRE(plan.has_value());
    fixture.party.clearHeldItemForQueries();
    CHECK_FALSE(fixture.party.applyItemTake(*plan));
    CHECK(fixture.party.inventoryItemCount(Seal) == 1);
}

TEST_CASE("content hand-in marker metadata")
{
    // The `?` marker comes from the same record as the hand-in's check and the topic's visibility.
    const std::string lua = contentModTopicsLua(
        {{"isle", TakeTopic, "The cult", ""}, {"isle", SealTopic, "The seal", ""}}, velaHandIns(1));
    CAPTURE(lua);
    CHECK(lua.find("evt.meta.global.questHandIns[61003] = {{clears = {140001}, qbits = {140001}, "
                   "notQBits = {140002}, items = {14002}}}")
        != std::string::npos);
    // Every message goes through _ModText, with its owner and its record's field.
    CHECK(lua.find("evt.SetMessage(_ModText(\"isle\", \"hand_in:61003.text\", \"The pact is broken.\"))")
        != std::string::npos);
    CHECK(lua.find("_ModText(\"isle\", \"hand_in:61003.not_ready_text\", \"Bring me the seal.\")")
        != std::string::npos);
    CHECK(contentModTopicsLua({{"isle", 61001, "The moon", "It bleeds.", 61005}}, {}).find(
              "_ModText(\"isle\", \"npc_text:61005.text\", \"It bleeds.\")")
        != std::string::npos);
    // More than one item is a count.
    CHECK(contentModTopicsLua({{"isle", SealTopic, "The seal", ""}}, velaHandIns(3)).find(
              "itemCounts = {{14002, 14002, 3}}")
        != std::string::npos);

    HandInFixture fixture;
    fixture.party.campaign().setQuestBit(QuestTaken, false);
    const std::vector<ScriptedEventProgram::QuestHandIn> *pHandIns = fixture.program->questHandIns(SealTopic);
    REQUIRE(pHandIns != nullptr);
    REQUIRE(pHandIns->size() == 1);
    CHECK(pHandIns->front().clearedQBits == std::vector<uint32_t>{QuestTaken});
    CHECK(pHandIns->front().setQBits == std::vector<uint32_t>{QuestTaken});
    CHECK(pHandIns->front().unsetQBits == std::vector<uint32_t>{QuestDone});
    CHECK(pHandIns->front().heldItems == std::vector<uint32_t>{Seal});
    // Taking the quest clears nothing: no marker.
    CHECK(fixture.program->questHandIns(TakeTopic) == nullptr);

    // Sister Vela (npc 7001) with both topics: no marker until the quest is taken, grey while the seal is missing,
    // gold with the seal held, none once handed in.
    NpcDialogTable npcs;
    REQUIRE(npcs.loadNpcRows({{"#", "Name"}, {"7001", "Sister Vela", "1", "0", "0", "0", "0", "0", "0", "0",
        std::to_string(TakeTopic), std::to_string(SealTopic), "0", "0", "0", "0", "Notes"}}));
    REQUIRE(npcs.loadTopicsFromRows({{"#", "Topic"}, {std::to_string(TakeTopic), "The cult", "", "", "0", "Isle"},
        {std::to_string(SealTopic), "The seal", "", "", "0", "Isle"}}));
    JournalQuestTable journal;
    REQUIRE(journal.loadFromRows({{std::to_string(QuestTaken), "Find the Blood Moon Seal", "", "Isle"},
        {std::to_string(QuestDone), "You broke the pact", "", "Isle"}}));
    HouseTable houses;
    const QuestHandInMarkerSources sources = {&fixture.party, &journal, &npcs, &houses, &fixture.runtimeState,
        &fixture.program, nullptr};
    const auto marker = [&]()
    {
        std::vector<uint32_t> watched;
        return questHandInMarkerForNpc(7001, sources, fixture.eventRuntime, watched);
    };

    CHECK(marker() == Mm9QuestMarkerState::None);
    fixture.party.campaign().setQuestBit(QuestTaken, true);
    CHECK(marker() == Mm9QuestMarkerState::InProgress);
    fixture.party.setHeldItemForQueries(sealItem());
    CHECK(marker() == Mm9QuestMarkerState::Ready);
    fixture.handIn();
    CHECK(fixture.handedIn());
    CHECK(marker() == Mm9QuestMarkerState::None);
}

TEST_CASE("content mod kill hook context group")
{
    // B's generated kill hook (contentModKillCreditsLua) credits only the party's kill of its own group: the hook
    // context carries the actor's group (both kill paths fill it).
    ContentModKillCredit credit;
    credit.mod = "isle";
    credit.label = "bloodmoon.blv group 7";
    credit.eventId = 62001;
    credit.group = 7;
    credit.action.setQBits = {140010};
    std::string error;
    const std::optional<ScriptedEventProgram> map = ScriptedEventProgram::loadFromLuaText(
        eventSupportLua() + contentModKillCreditsLua({credit}), "@content_kill_hook_test.lua", ScriptedEventScope::Map,
        error);
    REQUIRE_MESSAGE(map.has_value(), error.c_str());

    PartySeed seed;
    seed.members.push_back(Character{});
    Party party;
    party.seed(seed);
    EventRuntime eventRuntime;
    EventRuntimeState runtimeState;
    const auto kill = [&](uint32_t group, bool byParty)
    {
        EventRuntimeState::ActiveHookContext context = {};
        context.kind = EventRuntimeHookKind::MonsterKilled;
        context.actorIndex = 3;
        context.monsterId = 214;
        context.group = group;
        context.byParty = byParty;
        runtimeState.activeHookContext = context;
        eventRuntime.executeHooks(map, std::nullopt, EventRuntimeHookKind::MonsterKilled, runtimeState, &party);
        runtimeState.activeHookContext.reset();
        return party.campaign().hasQuestBit(140010);
    };

    CHECK_FALSE(kill(8, true));
    CHECK_FALSE(kill(7, false));
    CHECK(kill(7, true));
}
