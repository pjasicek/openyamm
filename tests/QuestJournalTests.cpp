#include "doctest/doctest.h"

#include "game/content/ContentModHandIns.h"
#include "game/gameplay/QuestJournal.h"
#include "game/maps/SaveGame.h"
#include "game/party/Party.h"
#include "game/tables/JournalQuestTable.h"
#include "game/tables/NpcDialogTable.h"

#include <filesystem>
#include <optional>
#include <string>
#include <vector>

using namespace OpenYAMM::Game;

namespace
{
std::vector<std::string> row(const char *pId, const char *pText, const char *pOwner,
    const std::vector<std::string> &page = {}, const char *pRequired = nullptr, const char *pForbidden = "")
{
    std::vector<std::string> cells = {pId, pText, "", pOwner, pRequired != nullptr ? pRequired : pId, pForbidden, ""};
    cells.insert(cells.end(), page.begin(), page.end());
    return cells;
}

constexpr const char *Script = R"(
RegisterGlobalEvent(40, "Quest", function()
    if IsQBitSet(QBit(3)) then
        evt.SetMessage("Hurry!")
        return
    end
    evt.SetMessage("Join \"us\",\nplease.")
    SetQBit(QBit(1))
end)
RegisterGlobalEvent(50, "Choose", function()
    ClearQBit(QBit(1))
    ClearQBit(QBit(2))
end)
RegisterGlobalEvent(41, "Banner", function()
    if IsQBitSet(QBit(90)) then
        AddValue(Gold, 1000)
        AddValue(Experience, 2500)
        ClearQBit(QBit(3))
        return
    end
    AddValue(Gold, 7)
end)
RegisterGlobalEvent(42, "Told later", function()
    SetQBit(QBit(6))
    evt.SetMessage(Game.NPCText[5])
end)
)";

// Quests 1 and 2 exclude each other (event 50 drops the other one), 3 follows 1, 4 only reports progress of 3, 5 has no
// place, 6 has no columns, and 11 and 12 are two steps of one quest.
struct Fixture
{
    JournalQuestTable quests;
    QuestJournalTable details;
    NpcDialogTable npcs;
    Party party;

    Fixture()
    {
        REQUIRE(quests.loadFromRows({
            {"Q Bit", "Quest Note Text"},
            row("1", "Join the knights.", "Jadame",
                {"The Knights", "20", "Out01.ODM", "", "", "", "", "", "either 2; closed by 50; done a7"}),
            row("2", "Join the dragons.", "Jadame",
                {"The Dragons", "", "out01.odm", "", "", "", "", "", "either 1; closed by 50"}),
            row("3", "Raise the banner.", "Jadame",
                {"The Banner", "", "out01.odm", "21; The Squire", "out02.odm", "1", "-2.5", "3",
                    "after 1; done q77; needs q90 i500*2"}),
            row("4", "One banner is raised.", "Jadame", {"The Banner"}, "3", "4"),
            row("5", "Never given.", "Jadame", {"Nothing"}),
            {"6", "Somebody's mod quest.", "", ""},
            row("11", "Find the map.", "Enroth", {"The Map", "", "oute3.odm"}),
            row("12", "Bring the map back.", "Enroth", {"The Map"}),
            row("13", "One event completes or drops it.", "Enroth",
                {"By Proof", "", "oute3.odm", "", "", "", "", "", "closed by 0 60; done q78"}),
            row("14", "A map event drops it.", "Enroth",
                {"By Map", "", "oute3.odm", "", "", "", "", "", "closed by 0"}),
            row("15", "Congratulations", "Enroth", {"-"}),
        }));
        details.readScripts(Script);
        const auto npc = [](const char *pId, const char *pName, const char *pPicture, const char *pHouse,
            const char *pTopic)
        {
            std::vector<std::string> cells(16);
            cells[0] = pId;
            cells[1] = pName;
            cells[2] = pPicture;
            cells[6] = pHouse;
            cells[10] = pTopic;
            return cells;
        };
        REQUIRE(npcs.loadNpcRows({npc("20", "Sir Charles", "1089", "3", "40"), npc("21", "The Smith", "", "", "41"),
            npc("22", "The Elder", "", "", "42")}));
        REQUIRE(npcs.loadTextsFromRows({{"5", "Told by number."}}));
    }

    QuestJournal journal() const
    {
        return buildQuestJournal(quests, party, {.pDetails = &details, .pNpcDialogTable = &npcs,
            .handInReady = [this](const QuestPerson &person, uint32_t)
            { return person.name == "The Squire" && party.campaign().hasQuestBit(91); }});
    }

    QuestState state(uint32_t id) const
    {
        const QuestJournal built = journal();
        const QuestJournalQuest *pQuest = built.find(id);
        REQUIRE(pQuest != nullptr);
        return pQuest->state;
    }
};
}

TEST_CASE("quests.txt reads its optional page columns and refuses malformed ones")
{
    const Fixture fixture;
    const JournalQuestEntry &banner = *fixture.quests.find(3);
    CHECK_EQ(banner.title, "The Banner");
    CHECK_EQ(banner.turnInTo, std::vector<std::string>{"21", "The Squire"});
    REQUIRE_EQ(banner.turnInPlaces.size(), 1u);
    CHECK_EQ(banner.turnInPlaces[0].mapFileName, "out02.odm");
    CHECK(banner.turnInPlaces[0].hasPosition);
    CHECK_EQ(banner.turnInPlaces[0].y, -2.5f);
    CHECK_EQ(banner.links.after, 1u);
    REQUIRE_EQ(banner.links.needs.size(), 2u);
    CHECK_EQ(banner.links.needs[0].qbitId, 90u);
    CHECK_EQ(banner.links.needs[1].itemId, 500u);
    CHECK_EQ(banner.links.needs[1].count, 2u);
    CHECK_EQ(fixture.quests.find(1)->givenInMapFileName, "out01.odm");
    CHECK_EQ(fixture.quests.find(1)->links.doneAwards, std::vector<uint32_t>{7});
    CHECK(fixture.quests.find(6)->turnInPlaces.empty());

    const auto loads = [](const std::vector<std::string> &page)
    {
        return JournalQuestTable().loadFromRows({row("1", "A quest.", "", page)});
    };
    CHECK(loads({"", "", "", "", "out01.odm"}));
    CHECK_FALSE(loads({"", "", "", "", "out01.odm", "x", "2"}));
    CHECK_FALSE(loads({"", "", "", "", "out01.odm", "1"}));
    CHECK_FALSE(loads({"", "", "", "", "", "1", "2"}));
    CHECK_FALSE(loads({"", "", "", "", "", "", "", "", "before 2"}));
    CHECK_FALSE(loads({"", "", "", "", "", "", "", "", "needs x2"}));
    for (const char *pLinks : {"after", "done", "after 1 2", "needs", "needs i5*0", "needs q", "needs i741*",
             "after 2; after 3", ", ;", "waits 3", "pays 500"})
    {
        CAPTURE(pLinks);
        CHECK_FALSE(loads({"", "", "", "", "", "", "", "", pLinks}));
    }

    for (const char *pLinks : {"", "waits; done q5", "finished", "pays g1500 x40000", "pays x25000", "needs !q12 i7*3"})
    {
        CAPTURE(pLinks);
        CHECK(loads({"", "", "", "", "", "", "", "", pLinks}));
    }

    // A spot for each person, on one map or on several.
    CHECK(loads({"", "", "", "", "out01.odm", "1; 2", "3; 4"}));
    CHECK(loads({"", "", "", "", "out01.odm; out02.odm", "1; 2", "3; 4", "5; 6"}));
    CHECK_FALSE(loads({"", "", "", "", "out01.odm; out02.odm", "1; 2; 3", "3; 4; 5"}));
    CHECK_FALSE(loads({"", "", "", "", "out01.odm", "1; 2", "3; 4", "5"}));
}

TEST_CASE("quest journal takes its people from the tables and scripts")
{
    const Fixture fixture;
    const QuestJournal journal = fixture.journal();
    const QuestPerson &knight = *journal.find(1)->pGiver;
    CHECK_EQ(knight.name, "Sir Charles");
    CHECK_EQ(knight.portrait, "npc1089");
    CHECK_EQ(knight.houseId, 3u);
    CHECK_EQ(knight.mapFileName, "out01.odm");
    CHECK_FALSE(knight.hasPosition);
    CHECK_EQ(knight.speech, "Join \"us\",\nplease.");
    // The event that only drops the quest takes it from nobody.
    CHECK(journal.find(1)->pHandIn == nullptr);

    const QuestPerson &smith = *journal.find(3)->pHandIn;
    CHECK_EQ(smith.name, "The Smith");
    CHECK_EQ(smith.mapFileName, "out02.odm");
    CHECK_EQ(smith.x, 1.0f);
    CHECK_EQ(smith.gold, 1000u);
    CHECK_EQ(smith.experience, 2500u);
    CHECK_EQ(smith.itemIds, std::vector<uint32_t>{500});
    REQUIRE_EQ(journal.find(3)->otherHandIns.size(), 1u);
    CHECK_FALSE(journal.find(3)->otherHandIns.front()->hasPosition);

    // The giver of a quest that a mod's topic hands out is read from its data.
    QuestJournalTable details;
    ContentModHandIn topic;
    topic.topic = 41;
    topic.setQBits = {5};
    topic.text = "From a mod.";
    details.addHandIn(topic);
    REQUIRE_EQ(details.scripts().giving(5).size(), 1u);
    CHECK_EQ(details.scripts().giving(5).front().speech, "From a mod.");

    // A quest without any column: its people by their topics, no place.
    Fixture met;
    met.party.campaign().setQuestBit(6, true);
    const QuestJournal known = met.journal();
    REQUIRE(known.find(6) != nullptr);
    CHECK_EQ(known.find(6)->pGiver->name, "The Elder");
    CHECK_EQ(known.find(6)->pGiver->speech, "Told by number.");
    CHECK(known.find(6)->pGiver->mapFileName.empty());
}

TEST_CASE("quest journal follows a quest from unmet to done")
{
    Fixture fixture;
    CHECK(fixture.state(3) == QuestState::NotMet);
    fixture.party.campaign().setQuestBit(3, true);
    CHECK(fixture.state(3) == QuestState::Open);
    // The second person takes it: they come first then.
    fixture.party.campaign().setQuestBit(91, true);
    const QuestJournal ready = fixture.journal();
    REQUIRE(ready.find(3) != nullptr);
    CHECK(ready.find(3)->state == QuestState::Ready);
    CHECK_EQ(ready.find(3)->pHandIn->name, "The Squire");
    REQUIRE_EQ(ready.find(3)->otherHandIns.size(), 1u);
    CHECK_EQ(ready.find(3)->otherHandIns.front()->name, "The Smith");
    fixture.party.campaign().setQuestBit(3, false);
    CHECK(fixture.state(3) == QuestState::Done);
    // Given again.
    fixture.party.campaign().setQuestBit(3, true);
    CHECK(fixture.state(3) == QuestState::Ready);
}

TEST_CASE("quest journal closes the quest another one replaced")
{
    Fixture fixture;
    CampaignState &campaign = fixture.party.campaign();
    campaign.setQuestBit(1, true);
    campaign.setQuestBit(2, true);
    const uint32_t before = campaign.setRunningTopicEvent(50);
    campaign.setQuestBit(2, false);
    campaign.setRunningTopicEvent(before);
    CHECK(fixture.state(2) == QuestState::Closed);
    CHECK(fixture.state(1) == QuestState::Open);
    campaign.setQuestBit(1, false);
    CHECK(fixture.state(1) == QuestState::Done);

    // The other side never taken closes too once this one is done.
    Fixture other;
    other.party.campaign().setQuestBit(1, true);
    CHECK(other.state(2) == QuestState::NotMet);
    other.party.campaign().setQuestBit(1, false);
    CHECK(other.state(2) == QuestState::Closed);
}

TEST_CASE("quest journal tells a dropped quest by its proof and by a map's script")
{
    Fixture fixture;
    CampaignState &campaign = fixture.party.campaign();

    for (const uint32_t bit : {13u, 14u, 15u})
    {
        campaign.setQuestBit(bit, true);
    }

    CHECK(fixture.journal().find(15) == nullptr);
    const uint32_t before = campaign.setRunningTopicEvent(60);
    campaign.setQuestBit(13, false);
    campaign.setRunningTopicEvent(before);
    campaign.setQuestBit(14, false);
    CHECK(fixture.state(13) == QuestState::Closed);
    CHECK(fixture.state(14) == QuestState::Closed);
    campaign.setQuestBit(78, true);
    CHECK(fixture.state(13) == QuestState::Done);
}

TEST_CASE("quest journal joins steps, progress lines and chains")
{
    Fixture fixture;
    fixture.party.campaign().setQuestBit(3, true);
    fixture.party.campaign().setQuestBit(11, true);
    fixture.party.campaign().setQuestBit(11, false);
    fixture.party.campaign().setQuestBit(12, true);
    const QuestJournal journal = fixture.journal();
    CHECK(journal.find(4) == nullptr);
    REQUIRE_EQ(journal.find(3)->progress.size(), 1u);
    CHECK_EQ(journal.find(3)->progress.front()->qbitId, 4u);
    CHECK_EQ(journal.chain(3), std::vector<uint32_t>{1, 3});
    CHECK_EQ(journal.chain(1), std::vector<uint32_t>{1, 3});
    CHECK_EQ(journal.chain(2), std::vector<uint32_t>{2});
    CHECK(journal.find(12) == nullptr);
    CHECK(journal.find(11)->state == QuestState::Open);
    CHECK_EQ(journal.find(11)->pEntry->qbitId, 12u);
    CHECK_EQ(journal.find(11)->title, "The Map");
    // Without a place a quest is listed once the party has met it.
    CHECK(journal.find(5) == nullptr);
    CHECK(journal.find(6) == nullptr);
    fixture.party.campaign().setQuestBit(5, true);
    fixture.party.campaign().setQuestBit(6, true);
    CHECK_EQ(fixture.journal().find(6)->owner, "Shared");
    CHECK(fixture.state(5) == QuestState::Open);
}

TEST_CASE("quest journal lists a deed once it is done, and knows a mod map's picture")
{
    JournalQuestTable quests;
    REQUIRE(quests.loadFromRows({
        {"Q Bit", "Quest Note Text"},
        row("1", "You killed the abbot.", "", {"The Abbot", "", "isle.odm", "", "", "", "", "", "finished"}),
        row("2", "Bring the seal.", "", {"The Seal", "", "isle.odm"}),
        row("3", "You brought the seal.", "", {"The Seal", "", "", "", "", "", "", "", "finished"}),
    }));
    Party party;
    CHECK(buildQuestJournal(quests, party, {}).find(1) == nullptr);
    REQUIRE(buildQuestJournal(quests, party, {}).find(2) != nullptr);
    CHECK(buildQuestJournal(quests, party, {}).find(2)->state == QuestState::NotMet);
    party.campaign().setQuestBit(1, true);
    REQUIRE(buildQuestJournal(quests, party, {}).find(1) != nullptr);
    CHECK(buildQuestJournal(quests, party, {}).find(1)->state == QuestState::Done);

    QuestJournalTable details;
    details.setMapPicture("isle.odm", "a_mod_isle");
    CHECK(details.mapPicture("isle.odm") == "a_mod_isle");
    CHECK(details.mapPicture("out01.odm") == "out01");
}

TEST_CASE("quest journal finds finished quests of an older save by their traces")
{
    for (const bool untracked : {true, false})
    {
        CAPTURE(untracked);
        Fixture fixture;
        fixture.party.campaign().setQuestBit(77, true);
        Party::Snapshot snapshot = fixture.party.snapshot();
        snapshot.campaign.questHistoryUntracked = untracked;
        rememberFinishedQuests(fixture.quests, snapshot);
        fixture.party.restoreSnapshot(snapshot);
        // A tracked game needs no guess.
        CHECK(fixture.state(3) == (untracked ? QuestState::Done : QuestState::NotMet));
        CHECK(fixture.state(11) == QuestState::NotMet);
    }

    // By an award, and a quest that is under way stays so.
    Fixture fixture;
    fixture.party.campaign().setQuestBit(3, true);
    fixture.party.campaign().setQuestBit(77, true);
    Party::Snapshot snapshot = fixture.party.snapshot();
    snapshot.campaign.questHistoryUntracked = true;
    snapshot.members.resize(1);
    snapshot.members.front().awards.insert(7);
    rememberFinishedQuests(fixture.quests, snapshot);
    CHECK_EQ(snapshot.campaign.clearedQuestBits.at(1), CampaignState::UnknownEvent);
    CHECK_FALSE(snapshot.campaign.clearedQuestBits.contains(3));
}

TEST_CASE("quest needs")
{
    Party party;
    party.campaign().setQuestBit(12, true);
    CHECK(questNeedsHold({}, party));
    CHECK(questNeedsHold({{.qbitId = 12}, {.qbitId = 13, .negated = true}}, party));
    CHECK_FALSE(questNeedsHold({{.qbitId = 12, .negated = true}}, party));
    CHECK_FALSE(questNeedsHold({{.itemId = 741}}, party));
    CHECK(questNeedsHold({{.itemId = 741, .negated = true}}, party));
}

TEST_CASE("quest journal steps: a wait between them, their own people, and a finishing line")
{
    JournalQuestTable quests;
    REQUIRE(quests.loadFromRows({
        row("1", "Find the ore.", "Shared",
            {"The Ore", "", "", "The Smith; The Mason", "a.odm; b.odm", "1; 5", "2; 6", "", "waits; done q9"}),
        row("2", "Bring the sword.", "Shared", {"The Ore"}),
        row("3", "It is over.", "Shared", {"The Ore", "", "", "", "", "", "", "", "finished"}),
        row("4", "Pays both.", "Shared", {"The Pay", "", "", "The Smith", "", "", "", "", "pays g5 x7"}),
        row("5", "Always there.", "Shared", {"The Training"}, "", "8"),
    }));
    Party party;
    const auto built = [&]() { return buildQuestJournal(quests, party, {}); };
    CampaignState &campaign = party.campaign();
    campaign.setQuestBit(1, true);
    campaign.setQuestBit(4, true);
    QuestJournal journal = built();
    const QuestJournalQuest &ore = *journal.find(1);
    REQUIRE_EQ(ore.otherHandIns.size(), 1u);
    CHECK_EQ(ore.pHandIn->mapFileName, "a.odm");
    CHECK_EQ(ore.otherHandIns.front()->mapFileName, "b.odm");
    CHECK_EQ(ore.otherHandIns.front()->y, 6.0f);
    CHECK_EQ(journal.find(4)->pHandIn->gold, 5u);
    CHECK_EQ(journal.find(4)->pHandIn->experience, 7u);

    // Between the steps the quest is still open, at its step's people.
    campaign.setQuestBit(1, false);
    journal = built();
    CHECK(journal.find(1)->state == QuestState::Open);
    CHECK(journal.find(1)->pHandIn != nullptr);
    // The next step has nobody written down: the smith of the last one is not theirs.
    campaign.setQuestBit(2, true);
    journal = built();
    CHECK(journal.find(1)->state == QuestState::Open);
    CHECK_EQ(journal.find(1)->pEntry->qbitId, 2u);
    CHECK(journal.find(1)->pHandIn == nullptr);
    // A line that says the quest is over.
    campaign.setQuestBit(2, false);
    campaign.setQuestBit(3, true);
    CHECK(built().find(1)->state == QuestState::Done);

    // A wait that its trace ends.
    Party finished;
    finished.campaign().setQuestBit(1, true);
    finished.campaign().setQuestBit(1, false);
    CHECK(buildQuestJournal(quests, finished, {}).find(1)->state == QuestState::Open);
    finished.campaign().setQuestBit(9, true);
    CHECK(buildQuestJournal(quests, finished, {}).find(1)->state == QuestState::Done);

    // Without a required bit it stands from the start, and is over once the forbidden one is set.
    CHECK(journal.find(5)->state == QuestState::Open);
    campaign.setQuestBit(8, true);
    CHECK(built().find(5)->state == QuestState::Done);
}

TEST_CASE("quest journal keeps two mods' quests of one title apart, on their own map's continent")
{
    JournalQuestTable quests;
    REQUIRE(quests.loadFromRows({row("1", "One.", "", {"The Relic", "", "a.odm"}),
        row("2", "Two.", "", {"The Relic", "", "b.odm"}), row("3", "Two, later.", "", {"The Relic"})}));
    quests.setMod(1, "one");
    quests.setMod(2, "two");
    quests.setMod(3, "two");
    Party party;

    for (const uint32_t bit : {1u, 2u, 3u})
    {
        party.campaign().setQuestBit(bit, true);
    }

    const QuestJournal journal = buildQuestJournal(quests, party, {.continentOfMap = [](const std::string &map)
        { return map == "a.odm" ? std::string("Enroth") : std::string(); }});
    REQUIRE_EQ(journal.quests.size(), 2u);
    CHECK_EQ(journal.find(1)->owner, "Enroth");
    CHECK_EQ(journal.find(2)->owner, "Shared");
    CHECK_EQ(journal.find(2)->pEntry->qbitId, 3u);
}

TEST_CASE("quest script index joins continued lines and keeps one way's pay together")
{
    QuestJournalTable details;
    details.readScripts(R"(
RegisterGlobalEvent(1, "Give", function()
    evt.SetMessage("One, "
        .. "two "
        .. "and three.")
    SetQBit(QBit(5))
end)
RegisterGlobalEvent(2, "Take", function()
    if HasItem(7) then
        AddValue(Gold, 5000)
        AddValue(Experience, 10000)
        ClearQBit(QBit(5))
        return
    end
    AddValue(Experience, 12500)
    ClearQBit(QBit(5))
end)
)");
    REQUIRE_EQ(details.scripts().giving(5).size(), 1u);
    CHECK_EQ(details.scripts().giving(5).front().speech, "One, two and three.");
    REQUIRE_EQ(details.scripts().taking(5).size(), 1u);
    CHECK_EQ(details.scripts().taking(5).front().experience, 12500u);
    CHECK_EQ(details.scripts().taking(5).front().gold, 0u);
}

TEST_CASE("quest history, bookmarks and notes are saved")
{
    Fixture fixture;
    CampaignState &campaign = fixture.party.campaign();
    campaign.setQuestBit(1, true);
    campaign.setRunningTopicEvent(50);
    campaign.setQuestBit(1, false);
    campaign.setRunningTopicEvent(0);
    fixture.party.setQuestMark(3, {true, "Ask the smith"});
    fixture.party.setQuestMark(4, {true, ""});
    fixture.party.setQuestMark(4, {});
    GameSaveData save;
    save.party = fixture.party.snapshot();
    const std::filesystem::path path = std::filesystem::temp_directory_path() / "openyamm_quest_journal_test.oysav";
    std::string error;
    REQUIRE_MESSAGE(saveGameDataToPath(path, save, error), error);
    const std::optional<GameSaveData> loaded = loadGameDataFromPath(path, error);
    std::filesystem::remove(path);
    REQUIRE_MESSAGE(loaded, error);
    Party restored;
    restored.restoreSnapshot(loaded->party);
    CHECK_FALSE(restored.campaign().questHistoryUntracked());
    CHECK(restored.campaign().everHadQuestBit(1));
    CHECK_FALSE(restored.campaign().everHadQuestBit(3));
    CHECK_EQ(restored.campaign().clearedQuestBits().at(1), 50u);
    CHECK(restored.questMark(3).bookmarked);
    CHECK_EQ(restored.questMark(3).note, "Ask the smith");
    CHECK_FALSE(restored.questMark(4).bookmarked);
}
