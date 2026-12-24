#include "game/ui/GameplayJournalQuests.h"

#include "engine/Localization.h"
#include "engine/Utf8Text.h"
#include "game/gameplay/GameplayInputFrame.h"
#include "game/gameplay/GameplayScreenRuntime.h"
#include "game/gameplay/QuestJournal.h"
#include "game/gameplay/TrainerDirectory.h"
#include "game/party/Party.h"
#include "game/rules/GameRules.h"
#include "game/tables/HouseTable.h"
#include "game/tables/ItemTable.h"
#include "game/tables/JournalQuestTable.h"
#include "game/tables/MapStats.h"
#include "game/ui/GameplayJournalMapUi.h"
#include "game/ui/GameplayJournalTrainers.h"
#include "game/ui/GameplayObsidianPainter.h"

#include <SDL3/SDL_scancode.h>

#include <algorithm>
#include <array>
#include <cctype>
#include <chrono>
#include <cmath>
#include <filesystem>
#include <string>
#include <tuple>
#include <vector>

namespace OpenYAMM::Game
{
namespace
{
using GameplayObsidianColors::abgr;
using Rect = GameplayObsidianRect;
using PageState = GameplayUiController::JournalQuestPageState;
using Selection = PageState::Selection;
using Drag = PageState::Drag;
using TargetKind = JournalQuestTargetKind;

// The approved mockup's colours (proposal_d/book.css).
constexpr uint32_t Ink = abgr(0xe5dcc7);
constexpr uint32_t Heading = abgr(0xe4c793);
constexpr uint32_t Dim = abgr(0xb3a98f);
constexpr uint32_t Brass = abgr(0xd9bd88);
constexpr uint32_t BrassDark = abgr(0xa58f60);
constexpr uint32_t Gold = abgr(0xf0c24b);
constexpr uint32_t OpenGrey = abgr(0xc3c6c4);
constexpr uint32_t DoneGreen = abgr(0x93b184);
constexpr uint32_t ClosedRed = abgr(0xcf7a5f);
constexpr uint32_t Unmet = abgr(0x9a937f);
constexpr uint32_t Marker = abgr(0xff5a3c);
constexpr uint32_t Ribbon = abgr(0x9a3527);
constexpr uint32_t FinishedText = abgr(0xbdb69f);
constexpr uint32_t ButtonText = abgr(0xe8d1a4);
constexpr uint32_t ButtonHover = abgr(0xffe7b8);
constexpr uint32_t NoteText = abgr(0xf0dcae);
constexpr uint32_t SpeechText = abgr(0xd6ccb2);
constexpr uint32_t Rule = abgr(0x8f7d56, 0x70);
constexpr uint32_t WellFill = abgr(0x0a110c, 0xb0);
constexpr uint32_t SoftWell = abgr(0x0a110c, 0x59);
constexpr uint32_t PlateFill = abgr(0x0b120d, 0xf0);
constexpr uint32_t HoverFill = abgr(0xc9a85e, 0x1c);
constexpr uint32_t HoverFrame = abgr(0xb39a66, 0x99);
constexpr uint32_t ChosenFill = abgr(0xc9a85e, 0x38);
constexpr uint32_t ChosenFrame = abgr(0xd2b370);
constexpr uint32_t MatchFill = abgr(0xc9a85e, 0x66);
constexpr uint32_t MapFrame = abgr(0xa68f63);

constexpr char TitleFont[] = "BOOK2";
constexpr char BodyFont[] = "AUTONOTE";
constexpr char LabelFont[] = "Create";
constexpr char ButtonFont[] = "Fondamento";

// The layout in page units (518 x 456, JournalQuestPage at the journal's (34, 12)).
constexpr float PageWidth = 518;
constexpr float TabTop = 4;
constexpr float TabHeight = 26;
constexpr float TabGap = 4;
constexpr float LeafTop = 35;
constexpr float LeafHeight = 415;
constexpr float LeftWidth = 250;
constexpr float RightLeft = 262;
constexpr float RightWidth = 252;
constexpr float ListLeft = 7;
constexpr float ListWidth = 228;
constexpr float ToDoTop = 97;
constexpr float LogTop = 125;
constexpr float ListBottom = 425;
constexpr float ListBarLeft = 237;
constexpr float BarWidth = 6;
constexpr float FolioTop = 426;
constexpr float RowHeight = 22;
constexpr float SecondLine = 13;
constexpr float PlaceHeight = 26;
constexpr float SectionHeight = 21;
constexpr float RowText = 13;
constexpr float SmallText = 11;
constexpr size_t UnmetPerLine = 5;
constexpr size_t UnmetMost = 30;
constexpr float EntryLeft = 273;
constexpr float EntryWidth = 230;
constexpr float EntryTop = 40;
constexpr float EntryBottom = 446;
constexpr float EntryBarLeft = 507;
constexpr float Gap = 5;
constexpr float SmallestMap = 120;
constexpr float TitleStrip = 30;
constexpr float SheetLeft = 4;
constexpr float SheetTop = 40;
constexpr float SheetSize = 406;
constexpr float SideLeft = 418;
constexpr float SideWidth = 93;
constexpr float LargestZoom = 4;
// Marks nearer than this share of the picture stand at one door.
constexpr float SameDoor = 0.008f;
constexpr size_t LongestSearch = 32;
constexpr size_t LongestNote = 110;

enum class Glyph : uint8_t
{
    Ready,
    Open,
    Done,
    Closed,
    NotMet,
    All,
    House,
};

Glyph stateGlyph(QuestState state)
{
    return Glyph(uint8_t(state));
}

uint32_t stateColour(QuestState state)
{
    constexpr std::array<uint32_t, QuestStateCount> Colours = {Gold, OpenGrey, DoneGreen, ClosedRed, Unmet};
    return Colours[size_t(state)];
}

std::string stateName(QuestState state)
{
    switch (state)
    {
    case QuestState::Ready:
        return Engine::tr("Ready to hand in");
    case QuestState::Open:
        return Engine::trc("quest state", "Open");
    case QuestState::Done:
        return Engine::trc("quest state", "Done");
    case QuestState::Closed:
        return Engine::tr("Can no longer be done");
    case QuestState::NotMet:
        break;
    }

    return Engine::tr("Not met yet");
}

std::string filterName(uint8_t filter)
{
    return filter == 0 ? Engine::tr("All quests")
        : filter == 1 + uint8_t(QuestState::Done) ? Engine::tr("Done, or closed to you")
                                                 : stateName(QuestState(filter - 1));
}

// The log's five filters, in the order shown; the closed quests go with the done ones.
constexpr std::array<uint8_t, 5> Filters = {0, 1 + uint8_t(QuestState::Ready), 1 + uint8_t(QuestState::Open),
    1 + uint8_t(QuestState::Done), 1 + uint8_t(QuestState::NotMet)};

bool passesFilter(QuestState state, uint8_t filter)
{
    return filter == 0 || uint8_t(state) + 1 == filter
        || (filter == 1 + uint8_t(QuestState::Done) && state == QuestState::Closed);
}

std::string oneLine(const std::string &text)
{
    std::string result;

    for (const char c : text)
    {
        const bool space = c == ' ' || c == '\n' || c == '\r' || c == '\t';

        if (!space)
        {
            result += c;
        }
        else if (!result.empty() && result.back() != ' ')
        {
            result += ' ';
        }
    }

    while (!result.empty() && result.back() == ' ')
    {
        result.pop_back();
    }

    return result;
}

// The start of a quest's text for one whose table row has no title: its first sentence, cut at a word.
std::string titleFromText(const std::string &text)
{
    constexpr size_t Longest = 44;
    const std::string line = oneLine(text);
    size_t end = line.size();

    for (size_t at = 0; at + 1 < line.size(); ++at)
    {
        if ((line[at] == '.' || line[at] == '!' || line[at] == '?') && line[at + 1] == ' ')
        {
            end = line[at] == '.' ? at : at + 1;
            break;
        }
    }

    if (end == line.size() && !line.empty() && line.back() == '.')
    {
        --end;
    }

    if (end <= Longest)
    {
        return line.substr(0, end);
    }

    size_t cut = line.rfind(' ', Longest);

    if (cut == std::string::npos || cut == 0)
    {
        cut = Longest;

        // Never inside a character of several bytes.
        while (cut > 0 && (static_cast<unsigned char>(line[cut]) & 0xc0) == 0x80)
        {
            --cut;
        }
    }

    return line.substr(0, cut) + "...";
}

// A speech's paragraphs: its own breaks, and the places where the original texts ran two together without a space.
std::vector<std::string> speechParagraphs(const std::string &speech)
{
    std::vector<std::string> paragraphs(1);

    for (size_t at = 0; at < speech.size(); ++at)
    {
        const char c = speech[at];

        if (c == '\n')
        {
            paragraphs.emplace_back();
            continue;
        }

        paragraphs.back() += c;
        const bool sentenceEnd = c == '.' || c == '!' || c == '?';

        if (sentenceEnd && at > 0 && at + 1 < speech.size() && std::islower(static_cast<unsigned char>(speech[at - 1]))
            && std::isupper(static_cast<unsigned char>(speech[at + 1])))
        {
            paragraphs.emplace_back();
        }
    }

    for (std::string &paragraph : paragraphs)
    {
        paragraph = oneLine(paragraph);
    }

    std::erase(paragraphs, std::string());
    return paragraphs;
}

std::vector<std::string> searchWords(const std::string &search)
{
    std::vector<std::string> words(1);

    for (const char c : Engine::Utf8::lower(search))
    {
        if (c != ' ')
        {
            words.back() += c;
        }
        else if (!words.back().empty())
        {
            words.emplace_back();
        }
    }

    if (words.back().empty())
    {
        words.pop_back();
    }

    return words;
}

std::string lowerFileName(std::string name)
{
    std::transform(name.begin(), name.end(), name.begin(), [](unsigned char c) { return char(std::tolower(c)); });
    return name;
}

// One pass over the page: lays it out, draws it when `draw` is set, and collects what can be pressed.
class QuestsPage
{
public:
    struct Hit
    {
        Rect area;
        JournalQuestTarget target;
    };

    QuestsPage(GameplayScreenRuntime &context, GameplayUiController::JournalScreenState &journal,
        const GameplayResolvedHudLayoutElement &page, bool draw, float pointerX, float pointerY, bool pointerHeld)
        : m_context(context)
        , m_journal(journal)
        , m_state(journal.quests)
        , m_page(page)
        , m_paint(context, page)
        , m_draw(draw)
        , m_pointerX((pointerX - page.x) / page.scale)
        , m_pointerY((pointerY - page.y) / page.scale)
        , m_pointerHeld(pointerHeld)
        , m_lands(journalOwnerTabs(context))
        , m_land(journalOwner(context, journal))
        , m_words(searchWords(journal.quests.search))
    {
        refreshModel();
        const Party *pParty = m_context.partyReadOnly();
        m_partyMap = lowerFileName(m_context.currentMapFileName());

        // Indoors the party is at the outdoor map it came from, unless quests begin in this very place (MM9's towns).
        if (pParty != nullptr && !m_partyMap.ends_with(".odm")
            && std::none_of(m_state.pModel->quests.begin(), m_state.pModel->quests.end(),
                [this](const QuestJournalQuest &quest) { return quest.placeMapFileName == m_partyMap; }))
        {
            m_partyMap = lowerFileName(pParty->lastOutdoorMapFileName());
        }

        if (m_state.openPlacesLand != m_land)
        {
            openFirstPlace();
        }

        buildItems();

        if (m_state.selection == Selection::None)
        {
            selectFirst();
        }
    }

    void run()
    {
        layoutLeaves();
        layoutLands();

        if (m_state.openMap.empty())
        {
            layoutLeft();
            layoutRight();
        }
        else
        {
            layoutUnfoldedMap();
        }

        drawQueued();
    }

    const std::vector<Hit> &hits() const
    {
        return m_hits;
    }

    JournalQuestTarget targetAt(float x, float y) const
    {
        const float px = (x - m_page.x) / m_page.scale;
        const float py = (y - m_page.y) / m_page.scale;

        // What is laid out last lies on top.
        for (size_t index = m_hits.size(); index-- > 0;)
        {
            if (m_hits[index].area.contains(px, py))
            {
                return m_hits[index].target;
            }
        }

        return {};
    }

    // The actions; the caller lays the page out again afterwards.
    void activate(const JournalQuestTarget &target);
    void scroll(float x, float y, float delta);
    void dragBars(float y);
    void step(int by);
    void stepSideways(int by);
    void toggleMap();
    void selectFirst();
    void searchChanged();
    void clampMap();

private:
    struct Item
    {
        enum class Kind : uint8_t
        {
            Section,
            Quest,
            Place,
            // A line of up to five "???", and a place's unmet quests as one number.
            UnmetLine,
            UnmetCount,
            Message,
        };

        Kind kind = Kind::Message;
        float height = 0;
        std::string text;
        std::string extra;
        bool gold = false;
        const QuestJournalQuest *pQuest = nullptr;
        std::vector<const QuestJournalQuest *> unmet;
        // The quest's title or the message, wrapped; the person and place under the title.
        std::vector<std::string> lines;
        std::string person;
        std::string place;
        size_t placeIndex = 0;
        size_t done = 0;
        size_t total = 0;
        std::optional<QuestState> best;
        bool here = false;
        bool unfolded = false;
    };

    // A map's picture laid into page units.
    struct Picture
    {
        std::string texture;
        GameplayMinimapState state;
        float aspect = 1.0f;
    };

    struct Plate
    {
        float u = 0;
        float v = 0;
        std::vector<const QuestJournalQuest *> quests;
        bool chosen = false;
        Rect area;
        bool moved = false;
    };

    // ---- What the page shows ----

    void refreshModel()
    {
        const Party *pParty = m_context.partyReadOnly();
        const uint64_t stamp = pParty == nullptr ? 0
            : pParty->dialogueEligibilityRevision() * 1099511628211ULL ^ pParty->campaign().questRevision();

        if (m_state.pModel == nullptr || m_state.modelStamp != stamp)
        {
            m_state.pModel = m_context.buildQuestJournal();
            m_state.modelStamp = stamp;
        }

        if (m_state.pModel == nullptr)
        {
            m_state.pModel = std::make_shared<const QuestJournal>();
        }
    }

    // The tab a quest is listed under; an owner without a tab is Shared.
    const std::string &landOf(const QuestJournalQuest &quest) const
    {
        for (const auto &[id, name] : m_lands)
        {
            if (name == quest.owner)
            {
                return name;
            }
        }

        return m_lands.back().second;
    }

    std::string landLabel(const std::string &name) const
    {
        return name == "Shared" ? Engine::tr("Shared") : Engine::localizeKnown(name);
    }

    // The quest's translated text; a text of a title line, a blank line and a body gives the two apart.
    std::string questText(const QuestJournalQuest &quest) const
    {
        return Engine::localizeRecord(quest.pEntry->text, "qbit", quest.pEntry->qbitId, "text");
    }

    bool textStartsWithTitle(const QuestJournalQuest &quest) const
    {
        return !quest.title.empty() && quest.pEntry->text.size() > quest.title.size()
            && quest.pEntry->text.starts_with(quest.title) && quest.pEntry->text[quest.title.size()] == '\n';
    }

    std::string questTitle(const QuestJournalQuest &quest) const
    {
        if (textStartsWithTitle(quest))
        {
            const std::string text = questText(quest);
            return oneLine(text.substr(0, text.find('\n')));
        }

        return quest.title.empty() ? titleFromText(questText(quest))
                                   : Engine::localizeRecord(quest.title, "qbit", quest.id, "title");
    }

    std::string questBody(const QuestJournalQuest &quest) const
    {
        const std::string text = questText(quest);
        const size_t end = textStartsWithTitle(quest) ? text.find('\n') : std::string::npos;
        return oneLine(end == std::string::npos ? text : text.substr(end));
    }

    std::string mapName(const std::string &fileName) const
    {
        const MapStatsEntry *pMap = fileName.empty() ? nullptr : m_context.mapStats().findByFileName(fileName);
        return pMap != nullptr ? Engine::localizeKnown(pMap->name) : std::string();
    }

    std::string placeName(const std::string &fileName) const
    {
        const std::string name = mapName(fileName);
        return name.empty() ? Engine::tr("Location unknown") : name;
    }

    // The outdoor map or town to go to: the hand-in's, else where the quest began.
    std::string goalOf(const QuestJournalQuest &quest) const
    {
        return quest.pHandIn != nullptr && !quest.pHandIn->mapFileName.empty()
            ? quest.pHandIn->mapFileName : quest.placeMapFileName;
    }

    // Where the person is, as a player would say it: the house, else the map.
    std::string spotName(const QuestPerson &person) const
    {
        const HouseTable *pHouses = m_context.houseTable();
        const HouseEntry *pHouse =
            pHouses != nullptr && person.houseId != 0 ? pHouses->get(person.houseId) : nullptr;
        // MM6 calls the ordinary homes "House".
        return pHouse == nullptr || pHouse->name.empty() || pHouse->name == "House"
            ? mapName(person.mapFileName)
            : Engine::localizeRecord(pHouse->name, "house", pHouse->id, "name", "house");
    }

    // The spot and the region it is in.
    std::string whereabouts(const QuestPerson &person) const
    {
        const std::string spot = spotName(person);
        const std::string region = mapName(person.mapFileName);
        const std::string text = spot.empty() || spot == region ? region : region.empty() ? spot : spot + ", " + region;
        return text.empty() ? Engine::tr("Location unknown") : text;
    }

    std::string personName(const QuestPerson &person) const
    {
        return person.npcId != 0 ? Engine::localizeRecord(person.name, "npc", person.npcId, "name")
                                 : Engine::localizeKnown(person.name);
    }

    static bool samePerson(const QuestPerson *pLeft, const QuestPerson *pRight)
    {
        return pLeft != nullptr && pRight != nullptr && pLeft->name == pRight->name;
    }

    bool bookmarked(const QuestJournalQuest &quest) const
    {
        const Party *pParty = m_context.partyReadOnly();
        return pParty != nullptr && pParty->questMark(quest.id).bookmarked;
    }

    std::string noteOf(const QuestJournalQuest &quest) const
    {
        const Party *pParty = m_context.partyReadOnly();
        return pParty != nullptr ? pParty->questMark(quest.id).note : std::string();
    }

    const QuestJournalQuest *selectedQuest() const
    {
        return m_state.selection == Selection::Quest ? m_state.pModel->find(m_state.selectedQuest) : nullptr;
    }

    std::vector<const QuestJournalQuest *> questsOf(const std::string &land) const
    {
        std::vector<const QuestJournalQuest *> result;

        for (const QuestJournalQuest &quest : m_state.pModel->quests)
        {
            if (landOf(quest) == land)
            {
                result.push_back(&quest);
            }
        }

        return result;
    }

    // The party's place first, then the maps in the game's order, the unknown place last.
    std::tuple<int, int, std::string> placeRank(const std::string &fileName) const
    {
        const MapStatsEntry *pMap = fileName.empty() ? nullptr : m_context.mapStats().findByFileName(fileName);
        return {fileName.empty() || pMap == nullptr ? 2 : fileName == m_partyMap ? 0 : 1,
            pMap != nullptr ? int(pMap->id) : 0, fileName};
    }

    struct PlaceGroup
    {
        std::string place;
        std::vector<const QuestJournalQuest *> quests;
    };

    template <typename Key>
    std::vector<PlaceGroup> groupByPlace(const std::vector<const QuestJournalQuest *> &quests, Key key) const
    {
        std::vector<PlaceGroup> groups;

        for (const QuestJournalQuest *pQuest : quests)
        {
            const std::string place = key(*pQuest);
            auto group = std::find_if(groups.begin(), groups.end(),
                [&place](const PlaceGroup &other) { return other.place == place; });

            if (group == groups.end())
            {
                groups.push_back({place, {}});
                group = groups.end() - 1;
            }

            group->quests.push_back(pQuest);
        }

        std::sort(groups.begin(), groups.end(), [this](const PlaceGroup &left, const PlaceGroup &right)
            { return placeRank(left.place) < placeRank(right.place); });
        return groups;
    }

    static void sortByState(std::vector<const QuestJournalQuest *> &quests)
    {
        std::stable_sort(quests.begin(), quests.end(), [](const QuestJournalQuest *pLeft,
            const QuestJournalQuest *pRight) { return pLeft->state < pRight->state; });
    }

    // Done and all that count: a closed quest cannot be done any more.
    static std::pair<size_t, size_t> tally(const std::vector<const QuestJournalQuest *> &quests)
    {
        std::pair<size_t, size_t> result;

        for (const QuestJournalQuest *pQuest : quests)
        {
            result.first += pQuest->state == QuestState::Done ? 1 : 0;
            result.second += pQuest->state != QuestState::Closed ? 1 : 0;
        }

        return result;
    }

    bool matchesSearch(const QuestJournalQuest &quest) const
    {
        // The search must not give an unmet quest away.
        if (quest.state == QuestState::NotMet)
        {
            return false;
        }

        std::string text = questTitle(quest) + ' ' + questBody(quest) + ' ' + noteOf(quest) + ' '
            + mapName(quest.placeMapFileName);
        std::vector<const QuestPerson *> people = quest.otherHandIns;
        people.push_back(quest.pGiver);
        people.push_back(quest.pHandIn);

        for (const QuestPerson *pPerson : people)
        {
            if (pPerson != nullptr)
            {
                text += ' ' + personName(*pPerson) + ' ' + whereabouts(*pPerson);
            }
        }

        text = Engine::Utf8::lower(text);
        return std::all_of(m_words.begin(), m_words.end(),
            [&text](const std::string &word) { return text.find(word) != std::string::npos; });
    }

    bool placeUnfolded(const std::string &place) const
    {
        return m_state.filter == 0 ? m_state.openPlaces.contains(place) : !m_state.foldedPlaces.contains(place);
    }

    void unfoldPlace(const std::string &place, bool unfolded)
    {
        std::set<std::string> &places = m_state.filter == 0 ? m_state.openPlaces : m_state.foldedPlaces;

        if (unfolded == (m_state.filter == 0))
        {
            places.insert(place);
        }
        else
        {
            places.erase(place);
        }
    }

    // The log opens on the party's place, or the land's first.
    void openFirstPlace()
    {
        m_state.openPlacesLand = m_land;
        m_state.openPlaces.clear();
        m_state.foldedPlaces.clear();
        const std::vector<PlaceGroup> groups = groupByPlace(questsOf(m_land),
            [](const QuestJournalQuest &quest) { return quest.placeMapFileName; });

        if (!groups.empty())
        {
            m_state.openPlaces.insert(groups.front().place);
        }
    }

    // ---- The left page's items ----

    Item questItem(const QuestJournalQuest &quest, const std::string &person) const
    {
        Item item;
        item.kind = Item::Kind::Quest;
        item.pQuest = &quest;
        item.person = person;
        item.lines = m_paint.wrapped(BodyFont, RowText, questTitle(quest),
            ListWidth - 26 - (bookmarked(quest) ? 11 : 0));
        item.height = std::max(RowHeight, float(item.lines.size()) * (RowText + 1) + 7)
            + (person.empty() ? 0 : SecondLine - 2);
        return item;
    }

    // Who the quest is brought to and where, under its title; within a place's group without the place's own name.
    std::string personLine(const QuestJournalQuest &quest, bool grouped) const
    {
        const QuestPerson *pPerson = quest.pHandIn != nullptr ? quest.pHandIn
            : quest.standing() ? nullptr : quest.pGiver;

        if (pPerson != nullptr)
        {
            const std::string name = quest.pHandIn != nullptr && quest.otherHandIns.size() == 1
                    && !samePerson(pPerson, quest.otherHandIns.front())
                ? Engine::tr("{name} or {other}", {{"name", personName(*pPerson)},
                    {"other", personName(*quest.otherHandIns.front())}})
                : personName(*pPerson);
            const std::string spot =
                grouped ? spotName(*pPerson) : mapName(pPerson->mapFileName);
            return spot.empty() || (grouped && spot == mapName(goalOf(quest))) ? name : name + ", " + spot;
        }

        if (quest.pGiver != nullptr)
        {
            return Engine::tr("Given by {name}", {{"name", personName(*quest.pGiver)}});
        }

        return quest.placeMapFileName.empty() ? Engine::tr("No name was noted")
            : Engine::tr("Given in {place}", {{"place", placeName(quest.placeMapFileName)}});
    }

    void addSection(const std::string &text, const std::string &extra, bool gold = false)
    {
        Item item;
        item.kind = Item::Kind::Section;
        item.text = text;
        item.extra = extra;
        item.gold = gold;
        item.height = SectionHeight;
        m_items.push_back(std::move(item));
    }

    void addMessage(const std::string &text)
    {
        Item item;
        item.lines = wrappedWords(BodyFont, RowText, text, ListWidth - 14);
        item.height = float(item.lines.size()) * (RowText + 2) + 20;
        m_items.push_back(std::move(item));
    }

    void buildItems()
    {
        m_items.clear();
        m_places.clear();

        if (!m_words.empty())
        {
            buildSearchItems();
        }
        else if (m_state.log)
        {
            buildLogItems();
        }
        else
        {
            buildToDoItems();
        }
    }

    void buildToDoItems()
    {
        std::vector<const QuestJournalQuest *> ready;
        std::vector<const QuestJournalQuest *> marked;
        std::vector<const QuestJournalQuest *> open;

        for (const QuestJournalQuest *pQuest : questsOf(m_land))
        {
            if (pQuest->standing())
            {
                (pQuest->state == QuestState::Ready ? ready : bookmarked(*pQuest) ? marked : open).push_back(pQuest);
            }
        }

        std::stable_sort(ready.begin(), ready.end(), [this](const QuestJournalQuest *pLeft,
            const QuestJournalQuest *pRight)
            {
                const bool left = bookmarked(*pLeft);
                const bool right = bookmarked(*pRight);
                return left != right ? left : placeRank(goalOf(*pLeft)) < placeRank(goalOf(*pRight));
            });

        if (!ready.empty())
        {
            addSection(Engine::tr("Ready to hand in"), std::to_string(ready.size()), true);
        }

        for (const QuestJournalQuest *pQuest : ready)
        {
            m_items.push_back(questItem(*pQuest, personLine(*pQuest, false)));
        }

        if (!marked.empty())
        {
            addSection(Engine::tr("Bookmarked"), {});
        }

        for (const QuestJournalQuest *pQuest : marked)
        {
            m_items.push_back(questItem(*pQuest, personLine(*pQuest, false)));
        }

        for (const PlaceGroup &group : groupByPlace(open, [this](const QuestJournalQuest &quest)
                 { return goalOf(quest); }))
        {
            addSection(placeName(group.place),
                !group.place.empty() && group.place == m_partyMap ? Engine::tr("you are here") : std::string());

            for (const QuestJournalQuest *pQuest : group.quests)
            {
                m_items.push_back(questItem(*pQuest, personLine(*pQuest, true)));
            }
        }

        const size_t standing = ready.size() + marked.size() + open.size();

        if (standing == 0)
        {
            addMessage(m_land == "Shared" ? Engine::tr("You have no open quest here.")
                : Engine::tr("You have no open quest in {land}.", {{"land", landLabel(m_land)}}));
        }

        if (standing < 4)
        {
            addMessage(Engine::tr("Talk to the people you meet: who needs help is written down here."));
        }
    }

    void buildLogItems()
    {
        const std::string &unmetStyle = m_context.settingsSnapshot().unmetQuests;
        const std::vector<const QuestJournalQuest *> all = questsOf(m_land);

        for (const PlaceGroup &group : groupByPlace(all, [](const QuestJournalQuest &quest)
                 { return quest.placeMapFileName; }))
        {
            std::vector<const QuestJournalQuest *> known;
            std::vector<const QuestJournalQuest *> unmet;
            std::optional<QuestState> best;

            for (const QuestJournalQuest *pQuest : group.quests)
            {
                if (pQuest->standing())
                {
                    best = best ? std::min(*best, pQuest->state) : pQuest->state;
                }

                if (passesFilter(pQuest->state, m_state.filter))
                {
                    (pQuest->state == QuestState::NotMet ? unmet : known).push_back(pQuest);
                }
            }

            if (known.empty() && unmet.empty())
            {
                continue;
            }

            Item heading;
            heading.kind = Item::Kind::Place;
            heading.place = group.place;
            heading.placeIndex = m_places.size();
            heading.text = placeName(group.place);
            heading.height = PlaceHeight;
            std::tie(heading.done, heading.total) = tally(group.quests);
            heading.best = best;
            heading.here = !group.place.empty() && group.place == m_partyMap;
            heading.unfolded = placeUnfolded(group.place);
            m_places.push_back(group.place);
            const bool unfolded = heading.unfolded;
            const size_t placeIndex = heading.placeIndex;
            m_items.push_back(std::move(heading));

            if (!unfolded)
            {
                continue;
            }

            sortByState(known);

            for (const QuestJournalQuest *pQuest : known)
            {
                m_items.push_back(questItem(*pQuest, {}));
            }

            // A long run of identical question marks says no more than its number.
            if (!unmet.empty() && (unmetStyle == "count" || unmet.size() > UnmetMost))
            {
                Item item;
                item.kind = Item::Kind::UnmetCount;
                item.place = group.place;
                item.placeIndex = placeIndex;
                item.text = Engine::trn("{count} not met yet", "{count} not met yet", unmet.size(),
                    {{"count", unmet.size()}});
                item.height = RowHeight;
                m_items.push_back(std::move(item));
                continue;
            }

            for (size_t first = 0; first < unmet.size(); first += UnmetPerLine)
            {
                Item item;
                item.kind = Item::Kind::UnmetLine;
                item.unmet.assign(unmet.begin() + ptrdiff_t(first),
                    unmet.begin() + ptrdiff_t(std::min(first + UnmetPerLine, unmet.size())));
                item.height = RowHeight;
                m_items.push_back(std::move(item));
            }
        }

        if (m_items.empty())
        {
            addMessage(all.empty() ? Engine::tr("Nothing is recorded here yet.")
                                   : Engine::tr("No quest here is in this state."));
        }
    }

    void buildSearchItems()
    {
        std::vector<std::string> lands = {m_land};

        for (const auto &[id, name] : m_lands)
        {
            if (name != m_land)
            {
                lands.push_back(name);
            }
        }

        for (const std::string &land : lands)
        {
            std::vector<const QuestJournalQuest *> found;

            for (const QuestJournalQuest *pQuest : questsOf(land))
            {
                if (matchesSearch(*pQuest) && (!m_state.log || passesFilter(pQuest->state, m_state.filter)))
                {
                    found.push_back(pQuest);
                }
            }

            if (found.empty())
            {
                continue;
            }

            sortByState(found);
            addSection(landLabel(land), std::to_string(found.size()));

            for (const QuestJournalQuest *pQuest : found)
            {
                m_items.push_back(questItem(*pQuest, personLine(*pQuest, false)));
            }
        }

        if (m_items.empty())
        {
            addMessage(Engine::tr("No quest you know matches \"{search}\".", {{"search", m_state.search}}));
        }
    }

    float listTop() const
    {
        return m_state.log ? LogTop : ToDoTop;
    }

    float listHeight() const
    {
        return ListBottom - listTop();
    }

    float itemsHeight(size_t first, size_t last) const
    {
        float height = 0;

        for (size_t index = first; index < last; ++index)
        {
            height += m_items[index].height;
        }

        return height;
    }

    // The last first item: the one from which the rest still fills the page.
    size_t largestFirst() const
    {
        float height = 0;
        size_t first = m_items.size();

        while (first > 0 && height + m_items[first - 1].height <= listHeight())
        {
            height += m_items[--first].height;
        }

        return std::min(first, m_items.empty() ? 0 : m_items.size() - 1);
    }

    bool itemSelected(const Item &item) const
    {
        switch (item.kind)
        {
        case Item::Kind::Quest:
            return m_state.selection == Selection::Quest && item.pQuest->id == m_state.selectedQuest;
        case Item::Kind::Place:
            return m_state.selection == Selection::Place && item.place == m_state.selectedPlace;
        case Item::Kind::UnmetCount:
            return m_state.selection == Selection::Unmet && item.place == m_state.selectedPlace;
        case Item::Kind::UnmetLine:
            return m_state.selection == Selection::Quest
                && std::any_of(item.unmet.begin(), item.unmet.end(), [this](const QuestJournalQuest *pQuest)
                    { return pQuest->id == m_state.selectedQuest; });
        case Item::Kind::Section:
        case Item::Kind::Message:
            break;
        }

        return false;
    }

    // ---- Drawing in page units ----

    Rect screen(const Rect &area) const
    {
        return m_paint.rect(area.x, area.y, area.width, area.height);
    }

    bool hovered(const Rect &area) const
    {
        return area.contains(m_pointerX, m_pointerY) && m_state.drag == Drag::None;
    }

    void hit(const Rect &area, TargetKind kind, uint32_t value = 0)
    {
        m_hits.push_back({area, {kind, value}});

        // What a pad's D-pad goes to; not the bars and the map, which only drag.
        if (m_draw && kind != TargetKind::Page && kind != TargetKind::ListBar && kind != TargetKind::EntryBar
            && kind != TargetKind::Sheet)
        {
            const Rect box = screen(area);
            m_context.gameplayUiRuntime().addRenderedGamepadButton(box.x, box.y, box.width, box.height);
        }
    }

    void fill(const Rect &area, uint32_t colour) const
    {
        if (m_draw && colour >> 24 != 0)
        {
            m_paint.fill(screen(area), colour);
        }
    }

    void frame(const Rect &area, uint32_t colour) const
    {
        if (m_draw && colour >> 24 != 0)
        {
            m_paint.frame(screen(area), colour);
        }
    }

    float text(const char *pFont, float height, uint32_t colour, const std::string &value, float x, float y,
        int align = 0) const
    {
        if (!m_draw)
        {
            return 0;
        }

        m_labels[{pFont, height, colour}].push_back({value, x, y, align});
        return m_paint.width(pFont, height, value);
    }

    // The marks and the writing lie on top of everything else on the page, so they wait until it is laid out and are
    // drawn by texture and by font: a page has a hundred lines of text, each of which would break the batch twice.
    void drawQueued()
    {
        for (const auto &[area, colour] : m_questionMarks)
        {
            m_paint.texture("quest-marker", area, colour);
        }

        for (const auto &[style, labels] : m_labels)
        {
            const auto &[font, height, colour] = style;
            m_paint.texts(font, height, colour, labels);
        }

        // A closed quest's title is struck through over its letters.
        for (const Rect &strike : m_strikes)
        {
            m_paint.fill(screen(strike), ClosedRed);
        }

        m_questionMarks.clear();
        m_labels.clear();
        m_strikes.clear();
    }

    void lines(const std::vector<GameplayObsidianPainter::Segment> &segments, uint32_t colour, float width) const
    {
        if (m_draw)
        {
            m_paint.lines(segments, colour, width);
        }
    }

    void ring(float cx, float cy, float radius, uint32_t colour, float width) const
    {
        constexpr int Segments = 28;
        std::vector<GameplayObsidianPainter::Segment> segments;

        for (int index = 0; index < Segments; ++index)
        {
            const float from = 6.2831853f * float(index) / float(Segments);
            const float to = 6.2831853f * float(index + 1) / float(Segments);
            segments.push_back({cx + radius * std::cos(from), cy + radius * std::sin(from),
                cx + radius * std::cos(to), cy + radius * std::sin(to)});
        }

        lines(segments, colour, width);
    }

    void disc(float cx, float cy, float radius, uint32_t colour) const
    {
        if (m_draw)
        {
            m_paint.ellipse(m_paint.solid(colour), screen({cx - radius, cy - radius, 2 * radius, 2 * radius}));
        }
    }

    void glyph(Glyph kind, float x, float y, float size) const
    {
        if (!m_draw)
        {
            return;
        }

        const auto at = [x, y, size](float u1, float v1, float u2, float v2) -> GameplayObsidianPainter::Segment
        {
            return {x + u1 * size, y + v1 * size, x + u2 * size, y + v2 * size};
        };
        const float width = std::max(1.1f, size * 0.12f);

        switch (kind)
        {
        case Glyph::Ready:
            ring(x + size / 2, y + size / 2, size / 2 - 0.5f, Gold, 1.0f);
            m_questionMarks.emplace_back(screen({x + 2, y + 1.5f, size - 4, size - 3}), abgr(0xffc933));
            break;
        case Glyph::Open:
            m_questionMarks.emplace_back(screen({x + 0.5f, y + 0.5f, size - 1, size - 1}), abgr(0xd6dad8));
            break;
        case Glyph::Done:
            lines({at(0.12f, 0.55f, 0.4f, 0.82f), at(0.4f, 0.82f, 0.9f, 0.2f)}, DoneGreen, width);
            break;
        case Glyph::Closed:
            lines({at(0.2f, 0.2f, 0.8f, 0.8f), at(0.8f, 0.2f, 0.2f, 0.8f)}, ClosedRed, width);
            break;
        case Glyph::NotMet:
            lines({at(0.5f, 0.15f, 0.85f, 0.5f), at(0.85f, 0.5f, 0.5f, 0.85f), at(0.5f, 0.85f, 0.15f, 0.5f),
                at(0.15f, 0.5f, 0.5f, 0.15f)}, Unmet, 1.0f);
            break;
        case Glyph::All:
            lines({at(0.1f, 0.25f, 0.9f, 0.25f), at(0.1f, 0.5f, 0.9f, 0.5f), at(0.1f, 0.75f, 0.9f, 0.75f)}, Brass,
                1.2f);
            break;
        case Glyph::House:
            lines({at(0.05f, 0.5f, 0.5f, 0.08f), at(0.5f, 0.08f, 0.95f, 0.5f), at(0.2f, 0.45f, 0.2f, 0.92f),
                at(0.8f, 0.45f, 0.8f, 0.92f), at(0.2f, 0.92f, 0.8f, 0.92f)}, abgr(0xfff4d6), 1.2f);
            break;
        }
    }

    void lens(float x, float y, float size, uint32_t colour) const
    {
        ring(x + size * 0.42f, y + size * 0.42f, size * 0.32f, colour, 1.1f);
        lines({{x + size * 0.66f, y + size * 0.66f, x + size * 0.94f, y + size * 0.94f}}, colour, 1.5f);
    }

    // An Obsidian tab plate; the label is drawn by the caller. Returns whether the pointer is on it.
    bool plate(const Rect &area, bool chosen, TargetKind kind, uint32_t value = 0, bool enabled = true)
    {
        const bool hover = enabled && hovered(area);

        if (m_draw)
        {
            m_paint.texture(!enabled ? "obsidian_button_tab_disabled"
                    : hover && m_pointerHeld ? "obsidian_button_tab_pressed"
                    : hover ? "obsidian_button_tab_hover"
                    : chosen ? "obsidian_button_tab_selected" : "obsidian_button_tab_normal",
                screen(area));
        }

        if (enabled)
        {
            hit(area, kind, value);
        }

        return hover;
    }

    void button(const Rect &area, const std::string &label, bool chosen, TargetKind kind, uint32_t value = 0,
        bool enabled = true)
    {
        const bool hover = plate(area, chosen, kind, value, enabled);

        if (m_draw)
        {
            const float height = fittedHeight(ButtonFont, 13, label, area.width - 6);
            text(ButtonFont, height, !enabled ? Unmet : hover ? ButtonHover : ButtonText, label,
                area.x + area.width / 2, area.y + (area.height - height) / 2, 1);
        }
    }

    // The text height, at most `height`, at which the value fits the width: a long translation is set smaller.
    float fittedHeight(const char *pFont, float height, const std::string &value, float available) const
    {
        while (height > 8 && m_paint.width(pFont, height, value) > available)
        {
            height -= 0.5f;
        }

        return height;
    }

    // Wrapped as the painter does, and a word wider than the line is broken: a player's own text may have one.
    std::vector<std::string> wrappedWords(const char *pFont, float height, const std::string &value,
        float available) const
    {
        std::vector<std::string> result;

        for (std::string line : m_paint.wrapped(pFont, height, value, available))
        {
            while (Engine::Utf8::length(line) > 1 && m_paint.width(pFont, height, line) > available)
            {
                std::string head = line;

                while (Engine::Utf8::length(head) > 1 && m_paint.width(pFont, height, head) > available)
                {
                    Engine::Utf8::popBack(head);
                }

                line.erase(0, head.size());
                result.push_back(std::move(head));
            }

            result.push_back(std::move(line));
        }

        return result;
    }

    // The end of a text being typed, as much as fits.
    std::string typedEnd(const char *pFont, float height, std::string value, float available) const
    {
        while (Engine::Utf8::length(value) > 1 && m_paint.width(pFont, height, value) > available)
        {
            size_t next = 1;

            while (next < value.size() && (static_cast<unsigned char>(value[next]) & 0xc0) == 0x80)
            {
                ++next;
            }

            value.erase(0, next);
        }

        return value;
    }

    // Marks the search's words behind a line of text.
    void markWords(const char *pFont, float height, const std::string &value, float x, float y) const
    {
        const std::string lower = Engine::Utf8::lower(value);

        for (const std::string &word : m_words)
        {
            const size_t at = lower.find(word);

            // Lowering may change a character's length; then the places no longer agree.
            if (at != std::string::npos && lower.size() == value.size())
            {
                fill({x + m_paint.width(pFont, height, value.substr(0, at)) - 0.5f, y - 1,
                    m_paint.width(pFont, height, value.substr(at, word.size())) + 1, height + 2}, MatchFill);
            }
        }
    }

    void scrollBar(const Rect &track, float shown, float total, float offset, TargetKind kind)
    {
        fill(track, WellFill);
        frame(track, abgr(0x6f6143, 0x7a));
        const float size = std::max(24.0f, track.height * shown / total);
        const float at = (track.height - size) * std::clamp(offset / std::max(1.0f, total - shown), 0.0f, 1.0f);
        fill({track.x + 0.5f, track.y + at, track.width - 1, size}, hovered(track) ? Brass : BrassDark);
        // A little wider than drawn, to be easy to take.
        hit({track.x - 3, track.y, track.width + 6, track.height}, kind);
    }

    void layoutLeaves();
    void layoutLands();
    void layoutLeft();
    void layoutItem(const Item &item, float y);
    void layoutQuestRow(const QuestJournalQuest &quest, const std::vector<std::string> &title,
        const std::string &person, const Rect &area);
    void layoutFolio();

    // The right page. A block draws at m_y and moves it down; what does not lie wholly on the page is not drawn.
    void layoutRight();
    float layoutEntry(float mapHeight, bool final);
    bool onEntry(float top, float height) const;
    void entryText(const char *pFont, float height, float lineHeight, uint32_t colour, const std::string &value,
        float x, float width);
    void entryQuest(const QuestJournalQuest &quest, float mapHeight);
    void entryUnmet(const QuestJournalQuest &quest, float mapHeight);
    void entryPlace(const std::string &place, float mapHeight);
    void entryState(QuestState state);
    void entryPerson(const std::string &label, const QuestPerson &person, bool named,
        const std::vector<const QuestPerson *> &others, bool shown, TargetKind kind, bool speech);
    void entryPeople(const QuestJournalQuest &quest);
    void entryFacts(const QuestJournalQuest &quest);
    std::pair<int64_t, int64_t> payNow(const QuestPerson &person) const;
    void entryStory(const QuestJournalQuest &quest);
    void entryChoice(const QuestJournalQuest &quest);
    void entryNote(const QuestJournalQuest &quest);
    void entryMap(const std::string &map, float height, const QuestJournalQuest *pQuest);
    void questPlaque(const QuestJournalQuest &quest, const Rect &area);

    // The person the map is about: who takes the quest, or the giver when chosen or when nobody else has a mark.
    const QuestPerson *shownPerson(const QuestJournalQuest &quest) const;
    std::string entryMapFile() const;
    std::optional<Picture> picture(const std::string &map, float z = 0) const;
    static std::pair<float, float> markOn(const Picture &picture, const QuestPerson &person);
    bool hasMark(const QuestPerson *pPerson) const;
    void drawPicture(const Picture &picture, const Rect &whole, const Rect &window) const;
    void drawMark(float x, float y, Glyph glyph, bool pulsing, bool giver) const;
    void drawPlate(const Plate &plate, bool hover) const;
    std::vector<Plate> platesOn(const std::string &map, const Picture &picture, float reach,
        const QuestJournalQuest *pChosen) const;

    void layoutUnfoldedMap();
    std::vector<Plate> placedPlates(const Picture &picture, const Rect &whole, const QuestJournalQuest *pChosen,
        const QuestPerson *pShown, Rect &label) const;
    Rect wholeSheet(const Picture &picture) const;
    static std::optional<std::pair<float, float>> chosenSpot(const Rect &whole, float u, float v);
    static Rect doorCounter(float markX, float markY);
    std::optional<std::pair<float, float>> unfoldedSpot() const;
    void zoomAbout(float x, float y, float by);
    void centreMap();
    void selectQuest(uint32_t id, bool fromList);

    GameplayScreenRuntime &m_context;
    GameplayUiController::JournalScreenState &m_journal;
    PageState &m_state;
    const GameplayResolvedHudLayoutElement &m_page;
    GameplayObsidianPainter m_paint;
    // What drawQueued draws: the question marks, and the texts by font, height and colour.
    mutable std::vector<std::pair<Rect, uint32_t>> m_questionMarks;
    mutable std::map<std::tuple<std::string, float, uint32_t>, std::vector<GameplayObsidianPainter::Label>> m_labels;
    std::vector<Rect> m_strikes;
    bool m_draw = false;
    float m_pointerX = 0;
    float m_pointerY = 0;
    bool m_pointerHeld = false;
    std::vector<std::pair<uint32_t, std::string>> m_lands;
    std::string m_land;
    std::vector<std::string> m_words;
    std::string m_partyMap;
    std::vector<Item> m_items;
    std::vector<std::string> m_places;
    std::vector<Hit> m_hits;
    std::vector<Plate> m_plates;
    std::string m_hoveredFilter;
    // The right page's cursor, its height, and whether this pass over it is the one that counts.
    float m_y = 0;
    float m_entryTop = 0;
    float m_entryHeight = 0;
    bool m_final = false;
};

// ---- The book ----

void QuestsPage::layoutLeaves()
{
    hit({0, 0, PageWidth, 456}, TargetKind::Page);

    for (const auto &[x, width, outward] :
        {std::tuple(0.0f, LeftWidth, -1.0f), std::tuple(RightLeft, RightWidth, 1.0f)})
    {
        // The pages below show past the outer and lower edges.
        for (int sheet = 2; sheet > 0; --sheet)
        {
            const Rect below = {x + outward * 2.0f * float(sheet), LeafTop + 2.0f * float(sheet), width, LeafHeight};
            fill(below, abgr(0x131b14));
            frame(below, abgr(0x8f7d56, 0x50));
        }

        fill({x, LeafTop, width, LeafHeight}, abgr(0x1c271f));
        frame({x, LeafTop, width, LeafHeight}, Rule);
    }

    // The fold's shadow, then the spine with its bands.
    for (int step = 0; step < 6; ++step)
    {
        const uint32_t shade = abgr(0x000000, uint32_t(0x12 * (step + 1)));
        fill({LeftWidth - 18 + 3.0f * float(step), LeafTop, 3, LeafHeight}, shade);
        fill({RightLeft + 15 - 3.0f * float(step), LeafTop, 3, LeafHeight}, shade);
    }

    constexpr std::array<uint32_t, 5> Spine = {0x0a100b, 0x1d261d, 0x2c3529, 0x1d261d, 0x0a100b};

    for (size_t strip = 0; strip < Spine.size(); ++strip)
    {
        fill({LeftWidth + 2.4f * float(strip), LeafTop - 2, 2.4f, LeafHeight + 4}, abgr(Spine[strip]));
    }

    for (const float y : {LeafTop + 26, LeafTop + 206, LeafTop + LeafHeight - 26})
    {
        fill({LeftWidth + 2, y, 8, 2}, Brass);
        fill({LeftWidth + 2, y + 2, 8, 2}, abgr(0x7b6236));
    }
}

void QuestsPage::layoutLands()
{
    struct Tab
    {
        std::string label;
        std::string count;
        bool ready = false;
        float width = 0;
    };

    std::vector<Tab> tabs;

    for (const auto &[id, name] : m_lands)
    {
        const std::vector<const QuestJournalQuest *> quests = questsOf(name);
        const auto [done, total] = tally(quests);
        Tab tab;
        tab.label = landLabel(name);
        tab.count = total != 0 ? std::to_string(done) + "/" + std::to_string(total) : std::string();
        tab.ready = std::any_of(quests.begin(), quests.end(),
            [](const QuestJournalQuest *pQuest) { return pQuest->state == QuestState::Ready; });
        tabs.push_back(std::move(tab));
    }

    // One size for the whole row: normal, small, small without the numbers, then smaller still.
    const float available = PageWidth - TabGap * float(tabs.size() - 1);
    float labelHeight = 13;
    bool counts = true;
    float used = 0;

    for (const auto &[height, withCounts] : {std::pair(13.0f, true), std::pair(11.0f, true), std::pair(11.0f, false),
             std::pair(9.0f, false)})
    {
        labelHeight = height;
        counts = withCounts;
        used = 0;

        for (Tab &tab : tabs)
        {
            tab.width = m_paint.width(ButtonFont, labelHeight, tab.label) + 10
                + (tab.ready ? 16 : 0)
                + (counts && !tab.count.empty() ? m_paint.width(LabelFont, SmallText, tab.count) + 4 : 0);
            used += tab.width;
        }

        if (used <= available)
        {
            break;
        }
    }

    const float spare = (available - used) / float(tabs.size());
    float x = 0;

    for (size_t index = 0; index < tabs.size(); ++index)
    {
        const Tab &tab = tabs[index];
        const Rect area = {x, TabTop, tab.width + spare, TabHeight};
        const bool chosen = m_lands[index].second == m_land;
        const bool hover = plate(area, chosen, TargetKind::Land, uint32_t(index));
        float at = x + 5 + spare / 2;

        if (tab.ready)
        {
            glyph(Glyph::Ready, at, TabTop + 6.5f, 13);
            at += 16;
        }

        text(ButtonFont, labelHeight, hover ? ButtonHover : ButtonText, tab.label, at,
            TabTop + (TabHeight - labelHeight) / 2);

        if (counts)
        {
            text(LabelFont, SmallText, chosen ? Heading : Dim, tab.count, x + area.width - 5 - spare / 2,
                TabTop + (TabHeight - SmallText) / 2, 2);
        }

        x += area.width + TabGap;
    }
}

void QuestsPage::layoutLeft()
{
    button({ListLeft, LeafTop + 6, 116, 24}, Engine::tr("To do"), !m_state.log, TargetKind::ViewToDo);
    button({ListLeft + 120, LeafTop + 6, 116, 24}, Engine::tr("Quest log"), m_state.log, TargetKind::ViewLog);

    // The search.
    const Rect search = {ListLeft, LeafTop + 34, 236, 24};
    fill(search, WellFill);
    frame(search, m_state.searchActive ? ChosenFrame : hovered(search) ? HoverFrame : Rule);
    hit(search, TargetKind::Search);
    lens(search.x + 6, search.y + 6, 12, abgr(0xbfa772));
    const bool typed = !m_state.search.empty();
    const bool caret = m_state.searchActive
        && std::chrono::duration_cast<std::chrono::milliseconds>(
               std::chrono::steady_clock::now().time_since_epoch()).count() / 500 % 2 == 0;
    const float shown = text(LabelFont, 12, typed ? Ink : abgr(0xa0967c),
        typed || m_state.searchActive ? typedEnd(LabelFont, 12, m_state.search, 184)
                                      : Engine::tr("Quest, person or town"),
        search.x + 24, search.y + 6);

    if (caret)
    {
        fill({search.x + 25 + shown, search.y + 5, 1, 14}, Ink);
    }

    if (typed)
    {
        const Rect clear = {search.x + 212, search.y, 24, 24};
        const uint32_t colour = hovered(clear) ? ButtonHover : abgr(0xcdb27a);
        lines({{clear.x + 8, clear.y + 8, clear.x + 16, clear.y + 16}, {clear.x + 16, clear.y + 8, clear.x + 8,
            clear.y + 16}}, colour, 1.4f);
        hit(clear, TargetKind::ClearSearch);
    }

    if (m_state.log)
    {
        const std::vector<const QuestJournalQuest *> quests = questsOf(m_land);

        for (size_t index = 0; index < Filters.size(); ++index)
        {
            const uint8_t filter = Filters[index];
            const size_t count = size_t(std::count_if(quests.begin(), quests.end(),
                [filter](const QuestJournalQuest *pQuest) { return passesFilter(pQuest->state, filter); }));
            const Rect area = {ListLeft + 48 * float(index), LeafTop + 62, 44, 24};

            if (plate(area, m_state.filter == filter, TargetKind::Filter, filter))
            {
                m_hoveredFilter = filterName(filter) + ": " + std::to_string(count);
            }

            const std::string number = std::to_string(count);
            const float width = 13 + 3 + m_paint.width(LabelFont, 12, number);
            const float x = area.x + (area.width - width) / 2;
            glyph(filter == 0 ? Glyph::All : stateGlyph(QuestState(filter - 1)), x, area.y + 5.5f, 13);
            text(LabelFont, 12, ButtonText, number, x + 16, area.y + 6);
        }
    }

    // The list, by whole items.
    const size_t largest = largestFirst();

    if (m_state.revealSelection)
    {
        m_state.revealSelection = false;

        for (size_t index = 0; index < m_items.size(); ++index)
        {
            if (!itemSelected(m_items[index]))
            {
                continue;
            }

            if (index <= m_state.listFirst)
            {
                // With its heading.
                m_state.listFirst = index > 0 && m_items[index - 1].kind != Item::Kind::Quest ? index - 1 : index;
            }

            while (m_state.listFirst < index && itemsHeight(m_state.listFirst, index + 1) > listHeight())
            {
                ++m_state.listFirst;
            }

            break;
        }
    }

    m_state.listFirst = std::min(m_state.listFirst, largest);
    float y = listTop();

    for (size_t index = m_state.listFirst; index < m_items.size(); ++index)
    {
        if (y + m_items[index].height > ListBottom + 0.5f)
        {
            break;
        }

        layoutItem(m_items[index], y);
        y += m_items[index].height;
    }

    if (largest > 0)
    {
        scrollBar({ListBarLeft, listTop(), BarWidth, listHeight()}, listHeight(), itemsHeight(0, m_items.size()),
            m_state.listFirst == largest ? itemsHeight(0, m_items.size()) : itemsHeight(0, m_state.listFirst),
            TargetKind::ListBar);
    }

    layoutFolio();
}

void QuestsPage::layoutItem(const Item &item, float y)
{
    switch (item.kind)
    {
    case Item::Kind::Section:
        text(LabelFont, 12, item.gold ? Gold : Heading, item.text, ListLeft + 2, y + 5);
        text(LabelFont, SmallText, Dim, item.extra, ListLeft + ListWidth - 2, y + 6, 2);
        fill({ListLeft, y + SectionHeight - 2, ListWidth, 0.6f}, abgr(0xa58f60, 0x80));
        break;

    case Item::Kind::Quest:
        layoutQuestRow(*item.pQuest, item.lines, item.person, {ListLeft, y, ListWidth, item.height});
        break;

    case Item::Kind::Place:
    {
        const Rect area = {ListLeft, y, ListWidth, PlaceHeight - 2};
        const bool chosen = itemSelected(item);
        fill(area, chosen ? abgr(0x4a4630) : abgr(0x263027));
        frame(area, chosen ? ChosenFrame : hovered(area) ? abgr(0xcdb27a) : Rule);
        const float cx = area.x + 8;
        const float cy = area.y + 11.5f;

        if (item.unfolded)
        {
            lines({{cx - 3.5f, cy - 2, cx, cy + 2}, {cx, cy + 2, cx + 3.5f, cy - 2}}, Brass, 1.6f);
        }
        else
        {
            lines({{cx - 2, cy - 3.5f, cx + 2, cy}, {cx + 2, cy, cx - 2, cy + 3.5f}}, Brass, 1.6f);
        }

        const std::string count = std::to_string(item.done) + "/" + std::to_string(item.total);
        float right = area.x + area.width - 5;
        text(LabelFont, SmallText, Ink, count, right, area.y + 6, 2);
        right -= m_paint.width(LabelFont, SmallText, count) + 5;

        if (item.best)
        {
            glyph(stateGlyph(*item.best), right - 12, area.y + 5.5f, 12);
            right -= 17;
        }

        if (item.here)
        {
            const std::string here = Engine::trc("the party is at this place", "Here");
            text(LabelFont, SmallText, Gold, here, right, area.y + 6, 2);
            right -= m_paint.width(LabelFont, SmallText, here) + 5;
        }

        text(LabelFont, 12, Heading, m_paint.fitted(LabelFont, 12, item.text, right - area.x - 17), area.x + 17,
            area.y + 5.5f);

        if (item.total != 0)
        {
            fill({area.x, area.y + area.height - 2, area.width * float(item.done) / float(item.total), 2},
                abgr(0xc39f5c));
        }

        hit(area, TargetKind::Place, uint32_t(item.placeIndex));
        break;
    }

    case Item::Kind::UnmetLine:
        for (size_t index = 0; index < item.unmet.size(); ++index)
        {
            const Rect area = {ListLeft + 46 * float(index), y, 44, RowHeight - 1};
            const bool chosen =
                m_state.selection == Selection::Quest && item.unmet[index]->id == m_state.selectedQuest;

            if (chosen || hovered(area))
            {
                fill(area, chosen ? ChosenFill : HoverFill);
                frame(area, chosen ? ChosenFrame : HoverFrame);
            }

            glyph(Glyph::NotMet, area.x + 3, area.y + 4, 13);
            text(BodyFont, RowText, chosen ? Ink : Unmet, "???", area.x + 19, area.y + 4);
            hit(area, TargetKind::Quest, item.unmet[index]->id);
        }

        break;

    case Item::Kind::UnmetCount:
    {
        const Rect area = {ListLeft, y, ListWidth, RowHeight - 1};
        const bool chosen = itemSelected(item);

        if (chosen || hovered(area))
        {
            fill(area, chosen ? ChosenFill : HoverFill);
            frame(area, chosen ? ChosenFrame : HoverFrame);
        }

        glyph(Glyph::NotMet, area.x + 3, area.y + 4, 13);
        text(BodyFont, RowText, chosen ? Ink : Unmet, item.text, area.x + 22, area.y + 4);
        hit(area, TargetKind::Unmet, uint32_t(item.placeIndex));
        break;
    }

    case Item::Kind::Message:
        for (size_t line = 0; line < item.lines.size(); ++line)
        {
            text(BodyFont, RowText, Dim, item.lines[line], ListLeft + 7, y + 10 + float(line) * (RowText + 2));
        }

        break;
    }
}

void QuestsPage::layoutQuestRow(const QuestJournalQuest &quest, const std::vector<std::string> &title,
    const std::string &person, const Rect &area)
{
    const Rect box = {area.x, area.y, area.width, area.height - 1};
    const bool chosen = m_state.selection == Selection::Quest && quest.id == m_state.selectedQuest;

    if (chosen || hovered(box))
    {
        fill(box, chosen ? ChosenFill : HoverFill);
        frame(box, chosen ? ChosenFrame : HoverFrame);
    }

    glyph(stateGlyph(quest.state), box.x + 3, box.y + (box.height - 14) / 2, 14);
    const uint32_t colour = chosen || quest.standing() ? Ink : FinishedText;
    float y = box.y + (person.empty() ? (box.height - float(title.size()) * (RowText + 1)) / 2 : 3);

    for (const std::string &line : title)
    {
        markWords(BodyFont, RowText, line, box.x + 22, y);
        text(BodyFont, RowText, colour, line, box.x + 22, y);

        if (quest.state == QuestState::Closed && m_draw)
        {
            m_strikes.push_back({box.x + 22, y + RowText * 0.55f, m_paint.width(BodyFont, RowText, line), 0.8f});
        }

        y += RowText + 1;
    }

    if (!person.empty())
    {
        const std::string line = m_paint.fitted(LabelFont, SmallText, person, box.width - 26);
        markWords(LabelFont, SmallText, line, box.x + 22, y);
        text(LabelFont, SmallText, chosen ? Ink : Dim, line, box.x + 22, y);
    }

    if (bookmarked(quest) && quest.state != QuestState::NotMet)
    {
        fill({box.x + box.width - 11, box.y + 1, 7, 10}, Ribbon);
        fill({box.x + box.width - 11, box.y + 11, 2.5f, 2}, Ribbon);
        fill({box.x + box.width - 6.5f, box.y + 11, 2.5f, 2}, Ribbon);
    }

    hit(box, TargetKind::Quest, quest.id);
}

// The left page's foot: a tally, or what the pointed-at filter shows.
void QuestsPage::layoutFolio()
{
    fill({ListLeft, FolioTop, 236, 0.6f}, Rule);
    const std::vector<const QuestJournalQuest *> quests = questsOf(m_land);
    const auto count = [&quests](QuestState state)
    {
        return int64_t(std::count_if(quests.begin(), quests.end(),
            [state](const QuestJournalQuest *pQuest) { return pQuest->state == state; }));
    };
    std::string line;

    if (!m_hoveredFilter.empty())
    {
        line = m_hoveredFilter;
    }
    else if (!m_words.empty())
    {
        const int64_t found = int64_t(std::count_if(m_items.begin(), m_items.end(),
            [](const Item &item) { return item.kind == Item::Kind::Quest; }));
        line = Engine::trn("{count} quest found", "{count} quests found", uint64_t(found),
            {{"count", found}});
    }
    else if (!m_state.log)
    {
        line = Engine::tr("{ready} ready, {open} open",
            {{"ready", count(QuestState::Ready)}, {"open", count(QuestState::Open)}});
    }
    else if (m_state.filter != 0)
    {
        line = filterName(m_state.filter);
    }
    else if (!quests.empty())
    {
        const auto [done, total] = tally(quests);
        const int64_t closed = count(QuestState::Closed);
        line = closed != 0
            ? Engine::tr("{done} of {total} done, {closed} closed",
                {{"done", done}, {"total", total}, {"closed", closed}})
            : Engine::tr("{done} of {total} done", {{"done", done}, {"total", total}});
    }

    text(LabelFont, SmallText, m_hoveredFilter.empty() ? Dim : Heading, line, ListLeft + 118, FolioTop + 7, 1);
}

// ---- The right page ----

bool QuestsPage::onEntry(float top, float height) const
{
    return top >= m_entryTop - 1 && top + height <= EntryBottom + 1;
}

void QuestsPage::entryText(const char *pFont, float height, float lineHeight, uint32_t colour,
    const std::string &value, float x, float width)
{
    if (value.empty())
    {
        return;
    }

    for (const std::string &line : m_paint.wrapped(pFont, height, value, width))
    {
        if (onEntry(m_y, height))
        {
            text(pFont, height, colour, line, x, m_y);
        }

        m_y += lineHeight;
    }
}

void QuestsPage::layoutRight()
{
    const float room = EntryBottom - EntryTop;
    m_entryTop = EntryTop;
    const float bare = layoutEntry(0, false);
    const std::string map = entryMapFile();
    const QuestJournalQuest *pQuest = selectedQuest();
    const bool marked = pQuest != nullptr && shownPerson(*pQuest) != nullptr;
    float mapHeight = 0;

    // The map takes the height the text leaves, up to a square; a marked one never gets lower than SmallestMap.
    if (!map.empty() && picture(map))
    {
        const float left = room - bare - Gap;

        if (marked || left >= SmallestMap)
        {
            mapHeight = std::clamp(left, SmallestMap, EntryWidth);
        }
    }

    const float height = mapHeight > 0 ? layoutEntry(mapHeight, false) : bare;
    const float over = std::max(0.0f, height - room);
    // The note is the entry's end, and stays in view while it is written.
    m_state.entryScroll = m_state.noteEditing ? over : std::clamp(m_state.entryScroll, 0.0f, over);

    if (over > 1)
    {
        scrollBar({EntryBarLeft, EntryTop + 34, BarWidth, room - 34}, room, height, m_state.entryScroll,
            TargetKind::EntryBar);
    }

    m_entryHeight = height;

    // A scrolled quest keeps its title at the top, beside the bookmark.
    if (pQuest != nullptr && pQuest->state != QuestState::NotMet && m_state.entryScroll > 0)
    {
        m_entryTop = EntryTop + TitleStrip;
        text(TitleFont, 15, Heading, m_paint.fitted(TitleFont, 15, questTitle(*pQuest), EntryWidth - 26), EntryLeft,
            EntryTop + 3);
        fill({EntryLeft, m_entryTop - 4, EntryWidth, 0.6f}, Rule);
    }

    layoutEntry(mapHeight, true);

    // A page without a map and with much room ends in a small ornament.
    const float left = room - height;

    if (m_draw && mapHeight == 0 && left >= 110)
    {
        const float cx = EntryLeft + EntryWidth / 2;
        const float cy = EntryBottom - 28 - (left - 28) / 2;
        m_paint.texture("obsidian_journal_icon_quests", screen({cx - 32, cy - 36, 64, 64}), 0x80ffffffu);
        m_paint.texture("obsidian_value_divider", screen({cx - 65, cy + 34, 130, 1}), 0x80ffffffu);
    }

    if (pQuest != nullptr && pQuest->state != QuestState::NotMet)
    {
        // The bookmark hangs from the page's top edge: an outline until the quest is marked.
        const Rect ribbon = {RightLeft + RightWidth - 28, LeafTop - 3, 17, 33};
        const bool marked = bookmarked(*pQuest);
        const uint32_t edge = hovered(ribbon) ? ButtonHover : BrassDark;
        fill({ribbon.x, ribbon.y, ribbon.width, 27}, marked ? Ribbon : abgr(0x1a241c));
        fill({ribbon.x, ribbon.y, 1, 32}, edge);
        fill({ribbon.x + ribbon.width - 1, ribbon.y, 1, 32}, edge);
        fill({ribbon.x, ribbon.y, ribbon.width, 1}, edge);

        if (marked)
        {
            for (int step = 0; step < 5; ++step)
            {
                const float width = ribbon.width / 2 - 1.6f * float(step + 1);
                fill({ribbon.x, ribbon.y + 27 + float(step), width, 1}, Ribbon);
                fill({ribbon.x + ribbon.width - width, ribbon.y + 27 + float(step), width, 1}, Ribbon);
            }
        }

        lines({{ribbon.x + 0.5f, ribbon.y + 32, ribbon.x + 8.5f, ribbon.y + 26.5f}, {ribbon.x + 8.5f,
            ribbon.y + 26.5f, ribbon.x + 16.5f, ribbon.y + 32}}, edge, 1);
        hit({ribbon.x - 3, ribbon.y, ribbon.width + 6, ribbon.height + 3}, TargetKind::Bookmark);
    }
}

// Lays the entry out from the top and returns its height; only the final pass draws and leaves targets.
float QuestsPage::layoutEntry(float mapHeight, bool final)
{
    const bool drawing = m_draw;
    const size_t hits = m_hits.size();
    m_draw = drawing && final;
    m_final = final;
    const float top = EntryTop - m_state.entryScroll;
    m_y = top;
    const QuestJournalQuest *pQuest = selectedQuest();

    if (pQuest != nullptr && pQuest->state == QuestState::NotMet)
    {
        entryUnmet(*pQuest, mapHeight);
    }
    else if (pQuest != nullptr)
    {
        entryQuest(*pQuest, mapHeight);
    }
    else
    {
        entryPlace(m_state.selection == Selection::None ? std::string() : m_state.selectedPlace, mapHeight);
    }

    m_draw = drawing;

    if (!final)
    {
        m_hits.resize(hits);
    }

    return m_y - top;
}

void QuestsPage::entryState(QuestState state)
{
    if (onEntry(m_y, 14))
    {
        glyph(stateGlyph(state), EntryLeft, m_y, 14);
        text(LabelFont, 12, state == QuestState::NotMet ? Dim : stateColour(state), stateName(state), EntryLeft + 18,
            m_y + 1.5f);
    }

    m_y += 14 + Gap;
}

void QuestsPage::entryQuest(const QuestJournalQuest &quest, float mapHeight)
{
    const std::string title = questTitle(quest);
    const float titleHeight = Engine::Utf8::length(title) > 34 ? 15.0f : 18.0f;
    entryText(TitleFont, titleHeight, titleHeight + 1, Heading, title, EntryLeft, EntryWidth - 26);
    m_y += Gap - 1;
    entryState(quest.state);
    entryText(BodyFont, RowText, RowText + 2, Ink, questBody(quest), EntryLeft, EntryWidth);

    for (const JournalQuestEntry *pLine : quest.progress)
    {
        m_y += 2;
        entryText(BodyFont, 12, 14, Dim, oneLine(Engine::localizeRecord(pLine->text, "qbit", pLine->qbitId, "text")),
            EntryLeft, EntryWidth);
    }

    m_y += Gap;
    entryPeople(quest);
    entryMap(entryMapFile(), mapHeight, &quest);
    entryFacts(quest);
    entryStory(quest);
    entryChoice(quest);
    entryNote(quest);
}

void QuestsPage::entryUnmet(const QuestJournalQuest &quest, float mapHeight)
{
    entryText(TitleFont, 18, 19, Heading, "???", EntryLeft, EntryWidth);
    m_y += Gap - 1;
    entryState(quest.state);
    const bool hint = m_context.settingsSnapshot().unmetQuests == "hint";
    const QuestPerson *pGiver = hint ? quest.pGiver : nullptr;
    const std::string place =
        mapName(pGiver != nullptr ? pGiver->mapFileName : quest.placeMapFileName);
    entryText(BodyFont, RowText, RowText + 2, Ink,
        place.empty() ? Engine::tr("Nobody has asked you yet.")
            : pGiver != nullptr
            ? Engine::tr("Somebody in {place} is waiting to ask you something.", {{"place", place}})
            : Engine::tr("Somebody in {place} has not asked you yet.", {{"place", place}}),
        EntryLeft, EntryWidth);
    m_y += Gap;

    if (pGiver != nullptr)
    {
        // The person stays unnamed: the door is the hint.
        entryPerson(Engine::tr("Ask at"), *pGiver, false, {}, true, TargetKind::None, false);
    }
    else
    {
        entryText(BodyFont, 12, 14, Dim, Engine::tr("The entry is written when you take the quest."), EntryLeft,
            EntryWidth);
        m_y += Gap;
    }

    entryMap(entryMapFile(), mapHeight, &quest);
    m_y -= Gap;
}

void QuestsPage::entryPlace(const std::string &place, float mapHeight)
{
    const bool wholeLand = m_state.selection == Selection::None;
    std::vector<const QuestJournalQuest *> quests = questsOf(m_land);

    if (!wholeLand)
    {
        std::erase_if(quests,
            [&place](const QuestJournalQuest *pQuest) { return pQuest->placeMapFileName != place; });
    }

    entryText(TitleFont, 18, 19, Heading, wholeLand ? landLabel(m_land) : placeName(place), EntryLeft, EntryWidth);
    m_y += Gap - 1;
    entryText(LabelFont, 12, 14, Dim,
        wholeLand || place.empty() ? Engine::trn("{count} quest", "{count} quests", quests.size(),
            {{"count", quests.size()}})
            : Engine::trn("{count} quest begins here", "{count} quests begin here", quests.size(),
                {{"count", quests.size()}}),
        EntryLeft, EntryWidth);
    m_y += Gap;
    int64_t unmet = 0;

    for (size_t state = 0; state < QuestStateCount; ++state)
    {
        const int64_t count = int64_t(std::count_if(quests.begin(), quests.end(),
            [state](const QuestJournalQuest *pQuest) { return size_t(pQuest->state) == state; }));
        unmet = QuestState(state) == QuestState::NotMet ? count : unmet;

        if (count == 0)
        {
            continue;
        }

        if (onEntry(m_y, 14))
        {
            glyph(stateGlyph(QuestState(state)), EntryLeft, m_y, 14);
            text(BodyFont, RowText, Ink, stateName(QuestState(state)), EntryLeft + 20, m_y);
            text(LabelFont, 12, Heading, std::to_string(count), EntryLeft + EntryWidth - 4, m_y + 1, 2);
        }

        m_y += 19;
    }

    if (unmet != 0)
    {
        m_y += 2;
        entryText(BodyFont, 12, 14, Dim,
            wholeLand || place.empty()
                ? Engine::tr("Each quest gets its own entry when you take it.")
                : Engine::tr("Knock on doors here: each quest gets its own entry when you take it."),
            EntryLeft, EntryWidth);
    }

    m_y += Gap;
    entryMap(entryMapFile(), mapHeight, nullptr);
    m_y -= Gap;
}

// A person as a row above the map: the portrait, what they are to the quest and their name, and where they are. The
// brass edge marks the one the map shows; the giver's row folds the speech in and out.
void QuestsPage::entryPerson(const std::string &label, const QuestPerson &person, bool named,
    const std::vector<const QuestPerson *> &others, bool shown, TargetKind kind, bool speech)
{
    const std::string portrait = named ? person.portrait : std::string();
    const bool pictured = !portrait.empty() && m_context.gameplayUiRuntime().ensureHudTextureLoaded(portrait);
    const float x = EntryLeft + 6 + (pictured ? 29 : 0);
    const float width = EntryLeft + EntryWidth - x - 2;
    const std::string speechLabel = Engine::trc("unfolds what a quest giver said", "Speech");
    const float speechWidth = speech ? m_paint.width(LabelFont, SmallText, speechLabel) + 19 : 0;
    // A home is named after who lives there: the name is on the line above.
    const std::string lead = named ? personName(person) : spotName(person);
    std::string place = spotName(person) == lead && !person.mapFileName.empty()
        ? mapName(person.mapFileName) : whereabouts(person);

    for (const QuestPerson *pOther : others)
    {
        if (!samePerson(pOther, &person))
        {
            place = Engine::tr("{place}, or {other}", {{"place", place}, {"other", personName(*pOther)}});
        }
    }

    const std::vector<std::string> placeLines = m_paint.wrapped(LabelFont, SmallText, place, width);
    const float labelWidth = m_paint.width(LabelFont, SmallText, label) + 4;
    const std::string name = named ? personName(person) : spotName(person);
    const std::vector<std::string> nameLines =
        m_paint.wrapped(BodyFont, RowText, name, std::max(60.0f, width - labelWidth - speechWidth));
    const float height =
        std::max(pictured ? 30.0f : 28.0f, 3 + 14 * float(nameLines.size()) + 12.5f * float(placeLines.size()) + 2);
    const Rect area = {EntryLeft, m_y, EntryWidth, height};

    if (onEntry(m_y, height))
    {
        const bool pressable = kind != TargetKind::None && hasMark(&person);
        const bool hover = pressable && hovered(area);
        fill(area, hover ? HoverFill : SoftWell);
        fill({area.x, area.y, 2, area.height}, shown ? Brass : Rule);

        if (pictured && m_draw)
        {
            // The portrait's middle, a little above its centre, in a 24 x 28 frame.
            const Rect frameArea = {area.x + 5, area.y + 1, 24, 28};
            m_paint.textureRegion(portrait, screen(frameArea), 0.04f, 0, 0.96f, 1);
            frame(frameArea, MapFrame);
        }

        text(LabelFont, SmallText, Heading, label, x, area.y + 3.5f);
        float y = area.y + 2;

        for (const std::string &line : nameLines)
        {
            text(BodyFont, RowText, hover ? ButtonHover : Ink, line, x + labelWidth, y);
            y += 14;
        }

        for (const std::string &line : placeLines)
        {
            text(LabelFont, SmallText, Dim, line, x, y);
            y += 12.5f;
        }

        if (pressable)
        {
            hit(area, kind);
        }

        if (speech)
        {
            const Rect fold = {area.x + area.width - speechWidth, area.y, speechWidth, 17};
            const uint32_t colour = hovered(fold) ? ButtonHover : Brass;
            text(LabelFont, SmallText, colour, speechLabel, fold.x + 4, fold.y + 3);
            const float ax = fold.x + fold.width - 7;
            const float ay = fold.y + 8.5f;
            const float turn = m_state.speechOpen ? -1.0f : 1.0f;
            lines({{ax - 3.5f, ay - 2 * turn, ax, ay + 2 * turn}, {ax, ay + 2 * turn, ax + 3.5f, ay - 2 * turn}},
                colour, 1.4f);
            hit(fold, TargetKind::Speech);
        }
    }

    m_y += height;

    if (speech && m_state.speechOpen)
    {
        const std::vector<std::string> paragraphs = speechParagraphs(Engine::localizeKnown(person.speech));

        // The well behind each line, so that the page can cut the speech anywhere.
        for (size_t index = 0; index < paragraphs.size(); ++index)
        {
            const std::string quoted = (index == 0 ? "\"" : "") + paragraphs[index]
                + (index + 1 == paragraphs.size() ? "\"" : "");

            for (const std::string &line : m_paint.wrapped(BodyFont, 12, quoted, EntryWidth - 12))
            {
                if (onEntry(m_y, 14))
                {
                    fill({EntryLeft, m_y, EntryWidth, 14}, WellFill);
                    text(BodyFont, 12, SpeechText, line, EntryLeft + 6, m_y + 1);
                }

                m_y += 14;
            }

            if (index + 1 < paragraphs.size())
            {
                if (onEntry(m_y, 4))
                {
                    fill({EntryLeft, m_y, EntryWidth, 4}, WellFill);
                }

                m_y += 4;
            }
        }
    }

    m_y += Gap;
}

void QuestsPage::entryPeople(const QuestJournalQuest &quest)
{
    const QuestPerson *pHandIn = quest.state == QuestState::Closed ? nullptr : quest.pHandIn;
    const QuestPerson *pGiver = quest.pGiver;
    const QuestPerson *pShown = shownPerson(quest);
    const bool same = samePerson(pHandIn, pGiver);
    const bool speech = pGiver != nullptr && !pGiver->speech.empty();

    if (pHandIn != nullptr)
    {
        QuestPerson person = *pHandIn;

        // One row for a giver who takes the quest too: their speech is the giving one's.
        if (same && speech)
        {
            person.speech = pGiver->speech;
        }

        entryPerson(quest.state == QuestState::Done ? Engine::tr("Handed in to")
                : same ? Engine::tr("Return to") : Engine::tr("Hand in to"),
            person, true, quest.otherHandIns, pShown == pHandIn, TargetKind::HandIn, same && speech);
    }

    if (pGiver != nullptr && !same)
    {
        entryPerson(Engine::tr("Given by"), *pGiver, true, {}, pShown == pGiver, TargetKind::Giver, speech);
    }

    if (quest.standing() && (pHandIn == nullptr || pHandIn->mapFileName.empty()))
    {
        // Nobody wrote the place down (quests.txt's optional turn-in columns).
        entryText(LabelFont, 12, 14, Dim, Engine::tr("Turn-in location unknown"), EntryLeft, EntryWidth);
        m_y += Gap;
    }

    if (pHandIn == nullptr && pGiver == nullptr && !quest.placeMapFileName.empty())
    {
        entryText(LabelFont, 12, 14, Dim,
            Engine::tr("Given in {place}", {{"place", placeName(quest.placeMapFileName)}}), EntryLeft, EntryWidth);
        m_y += Gap;
    }
}

// What the person's gold and experience come to under the game's rules (MAW scales both by the party's levels).
std::pair<int64_t, int64_t> QuestsPage::payNow(const QuestPerson &person) const
{
    const Party *pParty = m_context.partyReadOnly();
    int64_t gold = person.gold;
    int64_t experience = person.experience;

    if (pParty != nullptr && experience > 0)
    {
        const MapStatsEntry *pMap = m_context.mapStats().findByFileName(person.mapFileName);
        const uint32_t continentId = pMap != nullptr ? pMap->mergedContinentId : 0;
        const ExperienceRules &rules = pParty->rules().experience;
        gold += gold > 0 ? rules.questGoldBonus(int(gold), continentId) : 0;
        experience = rules.eventExperiencePreview(*pParty, experience, continentId);
    }

    return {gold, experience};
}

void QuestsPage::entryFacts(const QuestJournalQuest &quest)
{
    if (quest.pHandIn == nullptr || quest.state == QuestState::Closed)
    {
        return;
    }

    const float before = m_y;
    const ItemTable *pItems = m_context.itemTable();
    std::string items;

    for (const uint32_t itemId : quest.pHandIn->itemIds)
    {
        const ItemDefinition *pItem = pItems != nullptr ? pItems->get(itemId) : nullptr;

        if (pItem != nullptr)
        {
            items += (items.empty() ? "" : ", ")
                + Engine::localizeRecord(pItem->name, "item", pItem->itemId, "name", "item");
        }
    }

    if (!items.empty() && quest.state != QuestState::Done)
    {
        entryText(LabelFont, SmallText, 13, Ink, Engine::tr("Bring: {items}", {{"items", items}}), EntryLeft,
            EntryWidth);
    }

    const auto [gold, experience] = payNow(*quest.pHandIn);
    // What a scaling ruleset paid then, nobody wrote down.
    const bool known = quest.state != QuestState::Done
        || (gold == quest.pHandIn->gold && experience == quest.pHandIn->experience);

    if (known && (gold != 0 || experience != 0))
    {
        const std::string pay = gold == 0 ? Engine::tr("{experience} experience", {{"experience", experience}})
            : experience == 0 ? Engine::tr("{gold} gold", {{"gold", gold}})
            : Engine::tr("{gold} gold, {experience} experience", {{"gold", gold}, {"experience", experience}});
        entryText(LabelFont, SmallText, 13, Ink,
            quest.state == QuestState::Done ? Engine::tr("Received: {pay}", {{"pay", pay}})
                                            : Engine::tr("Reward: {pay}", {{"pay", pay}}),
            EntryLeft, EntryWidth);
    }

    m_y += m_y > before ? Gap - 1 : 0;
}

// The story chain as beads: the quests met and the next one, never how many are still to come.
void QuestsPage::entryStory(const QuestJournalQuest &quest)
{
    constexpr float BeadSize = 22;
    std::vector<const QuestJournalQuest *> shown;

    for (const uint32_t id : m_state.pModel->chain(quest.id))
    {
        const QuestJournalQuest *pStep = m_state.pModel->find(id);

        if (pStep == nullptr)
        {
            continue;
        }

        if (pStep->state != QuestState::NotMet)
        {
            shown.push_back(pStep);
        }
        else if (m_context.settingsSnapshot().unmetQuests != "count"
            && (shown.empty() || shown.back()->state != QuestState::NotMet))
        {
            shown.push_back(pStep);
        }
    }

    // An unmet quest between two met ones is no next one; only the last may be unmet.
    std::erase_if(shown, [&shown](const QuestJournalQuest *pStep)
        { return pStep->state == QuestState::NotMet && pStep != shown.back(); });

    if (shown.size() < 2)
    {
        return;
    }

    const float spacing = std::min(36.0f, (EntryWidth - BeadSize) / float(shown.size() - 1));
    const auto name = [this](const QuestJournalQuest &step)
    {
        return step.state == QuestState::NotMet ? std::string("???") : questTitle(step);
    };

    if (onEntry(m_y, BeadSize))
    {
        fill({EntryLeft + 4, m_y + BeadSize / 2 - 0.7f, spacing * float(shown.size() - 1), 1.4f}, BrassDark);

        for (size_t index = 0; index < shown.size(); ++index)
        {
            const Rect bead = {EntryLeft + spacing * float(index), m_y, BeadSize, BeadSize};
            const bool chosen = shown[index] == &quest;
            fill(bead, chosen ? abgr(0x4a4630) : abgr(0x0a110c));
            frame(bead, chosen ? ChosenFrame : hovered(bead) ? ButtonHover : Rule);
            glyph(stateGlyph(shown[index]->state), bead.x + 4, bead.y + 4, 14);
            hit(bead, TargetKind::Quest, shown[index]->id);
        }
    }

    m_y += BeadSize + 3;
    const size_t at = size_t(std::find(shown.begin(), shown.end(), &quest) - shown.begin());

    if (at > 0 && at < shown.size())
    {
        entryText(LabelFont, SmallText, 13, Dim, Engine::tr("After: {quest}", {{"quest", name(*shown[at - 1])}}),
            EntryLeft, EntryWidth);
    }

    if (at + 1 < shown.size())
    {
        entryText(LabelFont, SmallText, 13, Dim, Engine::tr("Then: {quest}", {{"quest", name(*shown[at + 1])}}),
            EntryLeft, EntryWidth);
    }

    m_y += Gap - 1;
}

void QuestsPage::questPlaque(const QuestJournalQuest &quest, const Rect &area)
{
    const bool chosen = quest.id == m_state.selectedQuest;
    fill(area, chosen ? abgr(0x4a4630) : abgr(0x202a22));
    frame(area, chosen ? ChosenFrame : hovered(area) ? ButtonHover : Rule);
    glyph(stateGlyph(quest.state), area.x + 4, area.y + (area.height - 13) / 2, 13);
    std::vector<std::string> title = m_paint.wrapped(BodyFont, SmallText,
        quest.state == QuestState::NotMet ? "???" : questTitle(quest), area.width - 25);

    if (title.size() > 2)
    {
        title.resize(2);
        title.back() = m_paint.fitted(BodyFont, SmallText, title.back() + "...", area.width - 25);
    }

    float y = area.y + (area.height - 12 * float(title.size())) / 2;

    for (const std::string &line : title)
    {
        text(BodyFont, SmallText, quest.state == QuestState::Closed ? Dim : Ink, line, area.x + 21, y);
        y += 12;
    }

    hit(area, TargetKind::Quest, quest.id);
}

// Either/or: the quest and the one it closes, or the pairs given together with it.
void QuestsPage::entryChoice(const QuestJournalQuest &quest)
{
    constexpr float PlaqueWidth = 107;
    constexpr float PlaqueHeight = 29;
    const QuestJournal &journal = *m_state.pModel;
    std::vector<std::vector<const QuestJournalQuest *>> rows;
    std::string heading;
    // Counted unmet quests have no entry to go to.
    const auto shows = [this](const QuestJournalQuest *pQuest)
    {
        return pQuest != nullptr
            && (pQuest->state != QuestState::NotMet || m_context.settingsSnapshot().unmetQuests != "count");
    };

    if (!quest.with.empty())
    {
        std::vector<uint32_t> rest = quest.with;

        while (!rest.empty())
        {
            const QuestJournalQuest *pFirst = journal.find(rest.front());
            rest.erase(rest.begin());

            if (!shows(pFirst))
            {
                continue;
            }

            rows.push_back({pFirst});

            for (const uint32_t other : pFirst->either)
            {
                const auto place = std::find(rest.begin(), rest.end(), other);
                const QuestJournalQuest *pOther = journal.find(other);

                if (place != rest.end() && shows(pOther) && rows.back().size() < 2)
                {
                    rows.back().push_back(pOther);
                    rest.erase(place);
                }
            }
        }

        heading = Engine::tr("Given with it");
    }
    else if (!quest.either.empty())
    {
        const QuestJournalQuest *pOther = journal.find(quest.either.front());

        if (!shows(pOther))
        {
            return;
        }

        rows.push_back(quest.id < pOther->id ? std::vector{&quest, pOther} : std::vector{pOther, &quest});
        heading = quest.state == QuestState::Done ? Engine::tr("You chose this side")
            : pOther->state == QuestState::Done ? Engine::tr("You took the other side")
                                                : Engine::tr("A choice: one closes the other");
    }

    if (rows.empty())
    {
        return;
    }

    // Without pairs the quests stand in two columns.
    const bool pairs = std::any_of(rows.begin(), rows.end(), [](const auto &row) { return row.size() > 1; });

    for (size_t index = 0; !pairs && index + 1 < rows.size(); ++index)
    {
        rows[index].push_back(rows[index + 1].front());
        rows.erase(rows.begin() + ptrdiff_t(index) + 1);
    }

    entryText(LabelFont, SmallText, 13, Heading, heading, EntryLeft, EntryWidth);

    for (const std::vector<const QuestJournalQuest *> &row : rows)
    {
        if (onEntry(m_y, PlaqueHeight))
        {
            questPlaque(*row[0], {EntryLeft, m_y, PlaqueWidth, PlaqueHeight});

            if (row.size() > 1)
            {
                if (pairs)
                {
                    text(LabelFont, SmallText, Dim, Engine::trc("between two quests of a choice", "or"),
                        EntryLeft + EntryWidth / 2, m_y + 9, 1);
                }

                questPlaque(*row[1], {EntryLeft + EntryWidth - PlaqueWidth, m_y, PlaqueWidth, PlaqueHeight});
            }
        }

        m_y += PlaqueHeight + 3;
    }

    m_y += Gap - 3;
}

void QuestsPage::entryNote(const QuestJournalQuest &quest)
{
    const std::string note = m_state.noteEditing ? m_state.noteText : noteOf(quest);
    const bool written = !note.empty() || m_state.noteEditing;
    std::vector<std::string> noteLines =
        wrappedWords(ButtonFont, 12, written ? note : Engine::tr("Write a note"), EntryWidth - 26);

    if (noteLines.empty())
    {
        noteLines.emplace_back();
    }

    const float height = std::max(24.0f, 14 * float(noteLines.size()) + 8);

    // At the foot of a page with room to spare.
    if (m_final && m_state.entryScroll == 0)
    {
        m_y = std::max(m_y, EntryBottom - height);
    }

    if (onEntry(m_y, height))
    {
        const Rect area = {EntryLeft, m_y, EntryWidth, height};

        if (m_state.noteEditing)
        {
            fill(area, WellFill);
            frame(area, ChosenFrame);
        }
        else
        {
            fill({area.x, area.y, area.width, 0.6f}, Rule);
            fill(area, hovered(area) ? HoverFill : abgr(0x000000, 0));
        }

        // A quill.
        lines({{area.x + 4, area.y + 17, area.x + 13, area.y + 6}, {area.x + 13, area.y + 6, area.x + 14.5f,
            area.y + 11}, {area.x + 14.5f, area.y + 11, area.x + 7, area.y + 15.5f}}, Brass, 1.1f);
        const uint32_t colour = !written ? Dim : hovered(area) ? ButtonHover : NoteText;
        float y = area.y + (height - 14 * float(noteLines.size())) / 2;

        for (size_t index = 0; index < noteLines.size(); ++index)
        {
            const float end = area.x + 21 + text(ButtonFont, 12, colour, noteLines[index], area.x + 21, y);
            const bool blink = std::chrono::duration_cast<std::chrono::milliseconds>(
                                   std::chrono::steady_clock::now().time_since_epoch()).count() / 500 % 2 == 0;

            if (m_state.noteEditing && index + 1 == noteLines.size() && blink)
            {
                fill({end + 1, y, 1, 13}, NoteText);
            }

            y += 14;
        }

        hit(area, TargetKind::Note);
    }

    m_y += height;
}

// ---- Maps ----

std::optional<QuestsPage::Picture> QuestsPage::picture(const std::string &map, float z) const
{
    if (map.empty())
    {
        return std::nullopt;
    }

    Picture result;
    const QuestJournalTable *pTable = m_context.questJournalTable();
    const MapPresentation *pPresentation = pTable != nullptr ? pTable->mapPresentation(map) : nullptr;

    if (pPresentation != nullptr && applyMapPresentationToMinimapState(*pPresentation, z, result.state))
    {
        result.texture = result.state.textureName;
        result.aspect = result.state.zoomWidth / std::max(1.0f, result.state.zoomHeight);
    }
    else if (pTable != nullptr && map.ends_with(".odm"))
    {
        // A classic outdoor map's own picture, square over the whole terrain.
        result.texture = pTable->mapPicture(map);
    }

    if (result.texture.empty() || !m_context.gameplayUiRuntime().ensureHudTextureLoaded(result.texture))
    {
        return std::nullopt;
    }

    return result;
}

std::pair<float, float> QuestsPage::markOn(const Picture &picture, const QuestPerson &person)
{
    const GameplayMinimapPoint point = gameplayMinimapWorldToUv(picture.state, person.x, person.y);
    return {point.x, point.y};
}

bool QuestsPage::hasMark(const QuestPerson *pPerson) const
{
    return pPerson != nullptr && pPerson->hasPosition && picture(pPerson->mapFileName, pPerson->z);
}

const QuestPerson *QuestsPage::shownPerson(const QuestJournalQuest &quest) const
{
    if (quest.state == QuestState::NotMet)
    {
        return m_context.settingsSnapshot().unmetQuests == "hint" && hasMark(quest.pGiver) ? quest.pGiver : nullptr;
    }

    const QuestPerson *pHandIn = quest.state == QuestState::Closed || !hasMark(quest.pHandIn) ? nullptr : quest.pHandIn;
    const QuestPerson *pGiver = hasMark(quest.pGiver) ? quest.pGiver : nullptr;
    return pHandIn == nullptr || (m_state.showGiver && pGiver != nullptr) ? pGiver : pHandIn;
}

// The map the right page shows: the shown person's, else the region the quest is of.
std::string QuestsPage::entryMapFile() const
{
    if (const QuestJournalQuest *pQuest = selectedQuest())
    {
        const QuestPerson *pPerson = shownPerson(*pQuest);
        return pPerson != nullptr ? pPerson->mapFileName : pQuest->placeMapFileName;
    }

    return m_state.selection == Selection::None ? std::string() : m_state.selectedPlace;
}

// The part of the picture laid over `whole` that falls into the window.
void QuestsPage::drawPicture(const Picture &picture, const Rect &whole, const Rect &window) const
{
    fill(window, abgr(0x040704));
    const float left = std::max(whole.x, window.x);
    const float top = std::max(whole.y, window.y);
    const float right = std::min(whole.x + whole.width, window.x + window.width);
    const float bottom = std::min(whole.y + whole.height, window.y + window.height);

    if (m_draw && left < right && top < bottom)
    {
        m_paint.textureRegion(picture.texture, screen({left, top, right - left, bottom - top}),
            (left - whole.x) / whole.width, (top - whole.y) / whole.height, (right - whole.x) / whole.width,
            (bottom - whole.y) / whole.height);
    }
}

void QuestsPage::drawMark(float x, float y, Glyph kind, bool pulsing, bool giver) const
{
    if (giver)
    {
        disc(x, y, 8, abgr(0xfff4d6));
        disc(x, y, 7, abgr(0x0b120d));
        glyph(Glyph::House, x - 5, y - 5, 10);
        return;
    }

    if (pulsing)
    {
        const double seconds =
            std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count();
        const float phase = float(std::fmod(seconds, 1.6) / 1.6);
        // Eight steps of fading: each colour is a texture of its own.
        const uint32_t alpha = 28 * uint32_t(8 * (1 - phase) + 0.5f);
        ring(x, y, 11 + 8 * phase, (Marker & 0x00ffffffu) | alpha << 24, 1.2f);
    }

    disc(x, y, 12, Marker);
    disc(x, y, 11, abgr(0x0b120d));
    glyph(kind, x - 8, y - 8, 16);
}

void QuestsPage::drawPlate(const Plate &plate, bool hover) const
{
    fill(plate.area, hover ? abgr(0x2b362c) : PlateFill);
    frame(plate.area, hover ? ButtonHover : abgr(0xcdb27a));
    glyph(stateGlyph(plate.quests.front()->state), plate.area.x + 3, plate.area.y + 3, 12);

    if (plate.quests.size() > 1)
    {
        text(LabelFont, SmallText, Ink, std::to_string(plate.quests.size()), plate.area.x + 17, plate.area.y + 4);
    }
}

// Every quest the party knows that is marked on the map, by door: at whoever takes it, a closed one at its giver.
std::vector<QuestsPage::Plate> QuestsPage::platesOn(const std::string &map, const Picture &shown, float reach,
    const QuestJournalQuest *pChosen) const
{
    std::vector<Plate> plates;
    std::vector<const QuestJournalQuest *> quests;

    if (pChosen != nullptr)
    {
        const auto [u, v] = markOn(shown, *shownPerson(*pChosen));
        Plate plate;
        plate.u = u;
        plate.v = v;
        plate.quests = {pChosen};
        plate.chosen = true;
        plates.push_back(std::move(plate));
    }

    for (const QuestJournalQuest &quest : m_state.pModel->quests)
    {
        if (&quest != pChosen && quest.state != QuestState::NotMet)
        {
            quests.push_back(&quest);
        }
    }

    sortByState(quests);

    for (const QuestJournalQuest *pQuest : quests)
    {
        const QuestPerson *pPerson = pQuest->state != QuestState::Closed && pQuest->pHandIn != nullptr
                && pQuest->pHandIn->hasPosition ? pQuest->pHandIn : pQuest->pGiver;

        if (pPerson == nullptr || !pPerson->hasPosition || pPerson->mapFileName != map)
        {
            continue;
        }

        // On a map of several floors, only the shown one's.
        const std::optional<Picture> own = picture(map, pPerson->z);

        if (!own || own->texture != shown.texture)
        {
            continue;
        }

        const auto [u, v] = markOn(shown, *pPerson);
        const auto near = std::find_if(plates.begin(), plates.end(),
            [&](const Plate &plate) { return std::hypot(plate.u - u, plate.v - v) < reach; });

        if (near != plates.end())
        {
            near->quests.push_back(pQuest);
        }
        else
        {
            Plate plate;
            plate.u = u;
            plate.v = v;
            plate.quests = {pQuest};
            plates.push_back(std::move(plate));
        }
    }

    return plates;
}

// The page's map window: the picture as wide as the window, moved up or down to its mark. It unfolds when pressed.
void QuestsPage::entryMap(const std::string &map, float height, const QuestJournalQuest *pQuest)
{
    if (height <= 0)
    {
        return;
    }

    const QuestPerson *pShown = pQuest != nullptr ? shownPerson(*pQuest) : nullptr;
    const std::optional<Picture> shown = picture(map, pShown != nullptr ? pShown->z : 0);
    Rect window = {EntryLeft, m_y, EntryWidth, height};
    // On a scrolled page the part of the map that is on it.
    const float top = std::max(m_y, m_entryTop);
    const Rect seen = {EntryLeft, top, EntryWidth, std::min(m_y + height, EntryBottom + 1) - top};

    if (shown && seen.height >= 24)
    {
        Rect whole;
        whole.width = std::max(window.width, window.height * shown->aspect);
        whole.height = whole.width / shown->aspect;
        std::vector<Plate> plates;
        float u = 0.5f;
        float v = 0.5f;

        if (pShown != nullptr)
        {
            std::tie(u, v) = markOn(*shown, *pShown);
        }
        else if (pQuest == nullptr)
        {
            plates = platesOn(map, *shown, 15 / EntryWidth, nullptr);

            if (!plates.empty())
            {
                v = 0;

                for (const Plate &plate : plates)
                {
                    v += plate.v / float(plates.size());
                }
            }
        }

        whole.x = window.x
            + std::clamp(window.width / 2 - u * whole.width, std::min(0.0f, window.width - whole.width), 0.0f);
        whole.y = window.y
            + std::clamp(window.height / 2 - v * whole.height, std::min(0.0f, window.height - whole.height), 0.0f);
        window = seen;
        drawPicture(*shown, whole, window);

        for (Plate &plate : plates)
        {
            const float width = plate.quests.size() > 1 ? 30.0f : 18.0f;
            plate.area = {whole.x + plate.u * whole.width - width / 2, whole.y + plate.v * whole.height - 9, width, 18};

            if (plate.area.x >= window.x && plate.area.y >= window.y
                && plate.area.x + width <= window.x + window.width
                && plate.area.y + 18 <= window.y + window.height)
            {
                drawPlate(plate, false);
            }
        }

        if (pShown != nullptr)
        {
            const auto draw = [&](const QuestPerson &person, bool giver, Glyph kind)
            {
                const auto [pu, pv] = markOn(*shown, person);
                const float x = whole.x + pu * whole.width;
                const float y = whole.y + pv * whole.height;
                const float room = giver ? 8.0f : 12.0f;

                if (y >= window.y + room && y <= window.y + window.height - room && x >= window.x + room
                    && x <= window.x + window.width - room)
                {
                    drawMark(x, y, kind, !giver, giver);
                }
                else if (!giver && y >= window.y && y <= window.y + window.height)
                {
                    // At the map's very edge the mark is drawn just inside it.
                    drawMark(std::clamp(x, window.x + room, window.x + window.width - room),
                        std::clamp(y, window.y + room, window.y + window.height - room), kind, false, false);
                }
            };
            const QuestPerson *pOther = pShown == pQuest->pGiver ? pQuest->pHandIn : pQuest->pGiver;

            if (pQuest->state != QuestState::NotMet && pQuest->state != QuestState::Closed && pOther != nullptr
                && !samePerson(pOther, pShown) && pOther->hasPosition && pOther->mapFileName == map
                && std::hypot(pOther->x - pShown->x, pOther->y - pShown->y) > 1)
            {
                draw(*pOther, true, Glyph::House);
            }

            draw(*pShown, false,
                pShown == pQuest->pHandIn ? stateGlyph(pQuest->state) : Glyph::House);
        }
        else if (pQuest != nullptr)
        {
            const std::string name = mapName(map);
            const Rect label = {window.x + 4, window.y + window.height - 21,
                m_paint.width(LabelFont, SmallText, name) + 10, 17};
            fill(label, PlateFill);
            frame(label, HoverFrame);
            text(LabelFont, SmallText, Heading, name, label.x + 5, label.y + 3);
        }

        const bool hover = hovered(window);
        frame(window, hover ? ButtonHover : MapFrame);
        const Rect corner = {window.x + window.width - 18, window.y + window.height - 18, 18, 18};
        fill(corner, PlateFill);
        frame(corner, hover ? ButtonHover : MapFrame);
        lens(corner.x + 3, corner.y + 3, 12, hover ? ButtonHover : Brass);
        hit(window, TargetKind::Map);
    }

    m_y += height + Gap;
}

// The unfolded map's whole picture in page units, at the zoom and where it was dragged.
Rect QuestsPage::wholeSheet(const Picture &shown) const
{
    const float size = SheetSize * m_state.mapZoom;
    const float width = shown.aspect >= 1 ? size : size * shown.aspect;
    const float height = width / shown.aspect;
    return {SheetLeft + (width < SheetSize ? (SheetSize - width) / 2 : m_state.mapX),
        SheetTop + (height < SheetSize ? (SheetSize - height) / 2 : m_state.mapY), width, height};
}

void QuestsPage::clampMap()
{
    const std::optional<Picture> shown = picture(m_state.openMap);

    if (shown)
    {
        m_state.mapZoom = std::clamp(m_state.mapZoom, 1.0f, LargestZoom);
        const Rect whole = wholeSheet(*shown);
        m_state.mapX = std::clamp(m_state.mapX, std::min(0.0f, SheetSize - whole.width), 0.0f);
        m_state.mapY = std::clamp(m_state.mapY, std::min(0.0f, SheetSize - whole.height), 0.0f);
    }
}

// Where the chosen quest's mark is drawn: just inside the sheet when its spot is at the very edge, nowhere when the
// spot is out of the shown part.
std::optional<std::pair<float, float>> QuestsPage::chosenSpot(const Rect &whole, float u, float v)
{
    const float x = whole.x + u * whole.width;
    const float y = whole.y + v * whole.height;

    if (!Rect{SheetLeft - 0.5f, SheetTop - 0.5f, SheetSize + 1, SheetSize + 1}.contains(x, y))
    {
        return std::nullopt;
    }

    return std::pair(std::clamp(x, SheetLeft + 13, SheetLeft + SheetSize - 13),
        std::clamp(y, SheetTop + 13, SheetTop + SheetSize - 13));
}

// The number of quests at the chosen one's door: under its mark, or over it at the sheet's foot.
Rect QuestsPage::doorCounter(float markX, float markY)
{
    return {std::clamp(markX - 17, SheetLeft + 1, SheetLeft + SheetSize - 35),
        markY + 34 > SheetTop + SheetSize ? markY - 33 : markY + 17, 34, 16};
}

// Zooms the unfolded map with this point of the page staying where it is.
void QuestsPage::zoomAbout(float x, float y, float by)
{
    const float before = m_state.mapZoom;
    m_state.mapZoom = std::clamp(before + by, 1.0f, LargestZoom);
    const float grow = m_state.mapZoom / before;
    m_state.mapX = x - SheetLeft - (x - SheetLeft - m_state.mapX) * grow;
    m_state.mapY = y - SheetTop - (y - SheetTop - m_state.mapY) * grow;
    clampMap();
}

// The shown person's spot on the unfolded map; none when it is of another map.
std::optional<std::pair<float, float>> QuestsPage::unfoldedSpot() const
{
    const QuestJournalQuest *pQuest = selectedQuest();
    const QuestPerson *pShown = pQuest != nullptr ? shownPerson(*pQuest) : nullptr;
    const bool here = pShown != nullptr && pShown->mapFileName == m_state.openMap;
    const std::optional<Picture> shown = here ? picture(m_state.openMap, pShown->z) : std::nullopt;
    return shown ? std::optional(markOn(*shown, *pShown)) : std::nullopt;
}

// Nothing on the map covers anything else: the chosen quest's name goes to the freest side of its mark, and a plate
// that would touch the mark, the name or another plate moves off its door.
std::vector<QuestsPage::Plate> QuestsPage::placedPlates(const Picture &shown, const Rect &whole,
    const QuestJournalQuest *pChosen, const QuestPerson *pShown, Rect &label) const
{
    std::vector<Plate> plates = platesOn(m_state.openMap, shown, SameDoor, pChosen);
    std::vector<Rect> taken;
    const auto touches = [](const Rect &left, const Rect &right)
    {
        return left.x < right.x + right.width + 1 && left.x + left.width > right.x - 1
            && left.y < right.y + right.height + 1 && left.y + left.height > right.y - 1;
    };
    const Rect sheet = {SheetLeft, SheetTop, SheetSize, SheetSize};
    const auto inside = [&sheet](const Rect &area)
    {
        return area.x >= sheet.x + 1 && area.y >= sheet.y + 1 && area.x + area.width <= sheet.x + sheet.width - 1
            && area.y + area.height <= sheet.y + sheet.height - 1;
    };

    for (Plate &plate : plates)
    {
        const float x = whole.x + plate.u * whole.width;
        const float y = whole.y + plate.v * whole.height;
        const float width = plate.chosen ? 32.0f : plate.quests.size() > 1 ? 30.0f : 18.0f;
        plate.area = {x - width / 2, y - (plate.chosen ? 16.0f : 9.0f), width, plate.chosen ? 32.0f : 18.0f};
    }

    const std::optional<std::pair<float, float>> spot = pChosen != nullptr && pShown != nullptr
        ? chosenSpot(whole, plates.front().u, plates.front().v) : std::nullopt;

    if (spot)
    {
        const auto [cx, cy] = *spot;
        plates.front().area = {cx - 16, cy - 16, 32, 32};
        taken.push_back(plates.front().area);

        if (plates.front().quests.size() > 1)
        {
            taken.push_back(doorCounter(cx, cy));
        }

        int least = 1000;

        for (const auto &[x, y] : {std::pair(cx + 19, cy - label.height / 2),
                 std::pair(cx - 19 - label.width, cy - label.height / 2),
                 std::pair(cx - label.width / 2, cy - 19 - label.height), std::pair(cx - label.width / 2, cy + 19)})
        {
            const Rect side = {x, y, label.width, label.height};
            const int cost = int(std::count_if(plates.begin() + 1, plates.end(),
                [&](const Plate &plate) { return touches(plate.area, side); }));

            const bool covers = std::any_of(taken.begin(), taken.end(),
                [&](const Rect &other) { return touches(other, side); });

            if (inside(side) && !covers && cost < least)
            {
                least = cost;
                label.x = x;
                label.y = y;
            }
        }

        if (least == 1000)
        {
            label.width = 0;
        }
        else
        {
            taken.push_back(label);
        }
    }

    const auto free = [&](const Rect &area)
    {
        return inside(area) && std::none_of(taken.begin(), taken.end(),
            [&](const Rect &other) { return touches(area, other); });
    };

    // First those that can stay at their door, then the rest around theirs.
    std::vector<Plate *> crowded;

    for (Plate &plate : plates)
    {
        if (plate.chosen)
        {
            continue;
        }

        if (!sheet.contains(plate.area.x + plate.area.width / 2, plate.area.y + 9))
        {
            // Out of the shown part.
            plate.area.width = 0;
        }
        else if (free(plate.area))
        {
            taken.push_back(plate.area);
        }
        else
        {
            crowded.push_back(&plate);
        }
    }

    for (Plate *pPlate : crowded)
    {
        bool placed = false;

        for (float distance = 6; distance <= 72 && !placed; distance += 3)
        {
            for (int turn = 0; turn < 24 && !placed; ++turn)
            {
                Rect area = pPlate->area;
                area.x += distance * std::cos(float(turn) * 0.2617994f);
                area.y += distance * std::sin(float(turn) * 0.2617994f);

                if (free(area))
                {
                    pPlate->area = area;
                    pPlate->moved = true;
                    placed = true;
                    taken.push_back(area);
                }
            }
        }
    }

    return plates;
}

void QuestsPage::layoutUnfoldedMap()
{
    const Rect fold = {-3, LeafTop - 2, 521, 421};
    fill(fold, abgr(0x182219));
    frame(fold, BrassDark);
    hit(fold, TargetKind::Page);
    const QuestJournalQuest *pQuest = selectedQuest();
    const QuestPerson *pShown = pQuest != nullptr ? shownPerson(*pQuest) : nullptr;
    const bool own = pShown != nullptr && pShown->mapFileName == m_state.openMap;
    const std::optional<Picture> shown = picture(m_state.openMap, own ? pShown->z : 0);

    if (!shown)
    {
        m_state.openMap.clear();
        return;
    }

    const Rect sheet = {SheetLeft, SheetTop, SheetSize, SheetSize};
    const Rect whole = wholeSheet(*shown);
    drawPicture(*shown, whole, sheet);
    hit(sheet, TargetKind::Sheet);
    const std::string name = own ? spotName(*pShown) : std::string();
    Rect label = {0, 0, m_paint.width(LabelFont, 12, name) + 10, 18};
    m_plates = placedPlates(*shown, whole, own ? pQuest : nullptr, own ? pShown : nullptr, label);

    for (const Plate &plate : m_plates)
    {
        if (plate.moved)
        {
            lines({{whole.x + plate.u * whole.width, whole.y + plate.v * whole.height,
                plate.area.x + plate.area.width / 2, plate.area.y + 9}}, abgr(0xffe3a8), 0.8f);
        }
    }

    for (size_t index = 0; index < m_plates.size(); ++index)
    {
        const Plate &plate = m_plates[index];

        if (!plate.chosen && plate.area.width > 0)
        {
            drawPlate(plate, hovered(plate.area));
            hit(plate.area, TargetKind::Plate, uint32_t(index));
        }
    }

    if (const std::optional<std::pair<float, float>> spot =
            own ? chosenSpot(whole, m_plates.front().u, m_plates.front().v) : std::nullopt)
    {
        const auto [markX, markY] = *spot;
        drawMark(markX, markY, pShown == pQuest->pHandIn ? stateGlyph(pQuest->state) : Glyph::House, true, false);

        if (label.width > 0 && !name.empty())
        {
            fill(label, PlateFill);
            frame(label, HoverFrame);
            text(LabelFont, 12, Ink, name, label.x + 5, label.y + 3);
        }

        // Several quests at this door: a press on their number goes on to the next.
        if (const std::vector<const QuestJournalQuest *> &here = m_plates.front().quests; here.size() > 1)
        {
            std::vector<uint32_t> ids;

            for (const QuestJournalQuest *pHere : here)
            {
                ids.push_back(pHere->id);
            }

            std::sort(ids.begin(), ids.end());
            const size_t at = size_t(std::find(ids.begin(), ids.end(), pQuest->id) - ids.begin());
            const Rect turn = doorCounter(markX, markY);
            fill(turn, PlateFill);
            frame(turn, hovered(turn) ? ButtonHover : Marker);
            text(LabelFont, SmallText, Ink, std::to_string(at + 1) + " / " + std::to_string(ids.size()), turn.x + 17,
                turn.y + 2.5f, 1);
            hit(turn, TargetKind::Plate, 0);
        }
    }

    frame(sheet, MapFrame);

    // The strip beside it.
    float y = SheetTop;
    const auto write = [this, &y](const char *pFont, float height, float step, uint32_t colour,
        const std::string &value)
    {
        for (const std::string &line : m_paint.wrapped(pFont, height, value, SideWidth))
        {
            text(pFont, height, colour, line, SideLeft, y);
            y += step;
        }
    };
    write(LabelFont, 12, 13, Heading, mapName(m_state.openMap));
    fill({SideLeft, y + 1, SideWidth, 0.6f}, abgr(0xa58f60, 0x80));
    y += 6;

    if (pQuest == nullptr)
    {
        write(LabelFont, SmallText, 13, Dim, Engine::tr("Choose a mark to read its quest."));
    }
    else
    {
        const bool met = pQuest->state != QuestState::NotMet;
        write(BodyFont, RowText, 14, Ink, met ? questTitle(*pQuest) : "???");
        y += 2;
        glyph(stateGlyph(pQuest->state), SideLeft, y, 12);
        const std::vector<std::string> state =
            m_paint.wrapped(LabelFont, SmallText, stateName(pQuest->state), SideWidth - 16);

        for (const std::string &line : state)
        {
            text(LabelFont, SmallText, stateColour(pQuest->state), line, SideLeft + 16, y);
            y += 12.5f;
        }

        y += 5;
        const auto person = [&](const std::string &role, const QuestPerson &who, TargetKind kind)
        {
            const float top = y;
            y += 2;
            write(LabelFont, SmallText, 12.5f, Heading, role);

            if (met)
            {
                write(BodyFont, 12, 13, Ink, personName(who));
            }

            write(LabelFont, SmallText, 12.5f, Dim, whereabouts(who));
            const Rect area = {SideLeft - 3, top, SideWidth + 3, y - top + 1};
            fill({area.x, area.y, 1.5f, area.height}, &who == pShown ? Brass : Rule);

            if (hasMark(&who))
            {
                frame(area, hovered(area) ? HoverFrame : abgr(0x000000, 0));
                hit(area, kind);
            }

            y += Gap;
        };
        const bool same = samePerson(pQuest->pHandIn, pQuest->pGiver);

        if (met && pQuest->pHandIn != nullptr && pQuest->state != QuestState::Closed)
        {
            person(pQuest->state == QuestState::Done ? Engine::tr("Handed in to")
                    : same ? Engine::tr("Return to") : Engine::tr("Hand in to"),
                *pQuest->pHandIn, TargetKind::HandIn);
        }

        if (pQuest->pGiver != nullptr && (!same || pQuest->state == QuestState::Closed)
            && (met || m_context.settingsSnapshot().unmetQuests == "hint"))
        {
            person(met ? Engine::tr("Given by") : Engine::tr("Ask at"), *pQuest->pGiver, TargetKind::Giver);
        }
    }

    const float buttons = SheetTop + SheetSize - 88;
    button({SideLeft, buttons, SideWidth, 26}, Engine::tr("Zoom in"), false, TargetKind::ZoomIn, 0,
        m_state.mapZoom < LargestZoom);
    button({SideLeft, buttons + 31, SideWidth, 26}, Engine::tr("Zoom out"), false, TargetKind::ZoomOut, 0,
        m_state.mapZoom > 1);
    button({SideLeft, buttons + 62, SideWidth, 26}, Engine::tr("Fold up"), false, TargetKind::Fold);
}

// ---- Actions ----

void QuestsPage::selectFirst()
{
    m_state.speechOpen = false;
    m_state.showGiver = false;
    m_state.entryScroll = 0;

    for (const Item &item : m_items)
    {
        if (item.kind == Item::Kind::Quest || item.kind == Item::Kind::UnmetLine)
        {
            m_state.selection = Selection::Quest;
            m_state.selectedQuest = item.kind == Item::Kind::Quest ? item.pQuest->id : item.unmet.front()->id;
            return;
        }
    }

    if (!m_places.empty())
    {
        m_state.selection = Selection::Place;
        m_state.selectedPlace = m_places.front();
        return;
    }

    m_state.selection = Selection::None;
}

void QuestsPage::searchChanged()
{
    m_words = searchWords(m_state.search);
    m_state.listFirst = 0;
    // Among the quests of every state; a filter pressed afterwards narrows what was found.
    m_state.filter = m_words.empty() ? m_state.filter : 0;
    buildItems();

    if (!m_words.empty())
    {
        const bool found = std::any_of(m_items.begin(), m_items.end(),
            [](const Item &item) { return item.kind == Item::Kind::Quest; });

        if (found)
        {
            selectFirst();
        }
    }
}

// Chooses a quest; one reached from the right page or the map may be on another tab or view of the left page.
void QuestsPage::selectQuest(uint32_t id, bool fromList)
{
    const QuestJournalQuest *pQuest = m_state.pModel->find(id);

    if (pQuest == nullptr)
    {
        return;
    }

    m_state.selection = Selection::Quest;
    m_state.selectedQuest = id;
    m_state.speechOpen = false;
    m_state.showGiver = false;
    m_state.entryScroll = 0;

    if (fromList)
    {
        return;
    }

    for (const auto &[landId, name] : m_lands)
    {
        if (name == landOf(*pQuest) && name != m_land)
        {
            m_journal.questContinent = landId;
            m_land = name;
            openFirstPlace();
        }
    }

    if (!m_words.empty() && !matchesSearch(*pQuest))
    {
        m_state.search.clear();
    }

    m_state.log = m_state.log || (m_state.search.empty() && !pQuest->standing());
    m_state.filter = passesFilter(pQuest->state, m_state.filter) ? m_state.filter : 0;
    unfoldPlace(pQuest->placeMapFileName, true);
    m_state.revealSelection = true;
}

void QuestsPage::toggleMap()
{
    if (!m_state.openMap.empty())
    {
        m_state.openMap.clear();
        return;
    }

    const std::string map = entryMapFile();

    if (picture(map))
    {
        m_state.openMap = map;
        m_state.mapZoom = 1;
        m_state.mapX = 0;
        m_state.mapY = 0;
    }
}

// Moves the unfolded map until the shown person's mark is in its middle, as far as the map reaches.
void QuestsPage::centreMap()
{
    const std::optional<Picture> shown = picture(m_state.openMap);
    const std::optional<std::pair<float, float>> spot = unfoldedSpot();

    if (shown && spot)
    {
        const Rect whole = wholeSheet(*shown);
        m_state.mapX = SheetSize / 2 - spot->first * whole.width;
        m_state.mapY = SheetSize / 2 - spot->second * whole.height;
        clampMap();
    }
}

void QuestsPage::activate(const JournalQuestTarget &target)
{
    const auto toView = [this](bool log)
    {
        m_state.search.clear();
        m_state.log = log;
        m_state.listFirst = 0;
        const QuestJournalQuest *pQuest = selectedQuest();
        m_words.clear();

        if (log && pQuest != nullptr)
        {
            m_state.filter = passesFilter(pQuest->state, m_state.filter) ? m_state.filter : 0;
            unfoldPlace(pQuest->placeMapFileName, true);
        }

        buildItems();

        if (!log && (pQuest == nullptr || !pQuest->standing()))
        {
            selectFirst();
        }

        m_state.revealSelection = true;
    };
    // About the chosen quest's mark while it is in view, else the sheet's middle.
    const auto zoom = [this](float by)
    {
        const std::optional<Picture> shown = picture(m_state.openMap);
        const std::optional<std::pair<float, float>> spot = unfoldedSpot();
        const std::optional<std::pair<float, float>> mark =
            shown && spot ? chosenSpot(wholeSheet(*shown), spot->first, spot->second) : std::nullopt;
        const auto [x, y] = mark.value_or(std::pair(SheetLeft + SheetSize / 2, SheetTop + SheetSize / 2));
        zoomAbout(x, y, by);
    };

    switch (target.kind)
    {
    case TargetKind::None:
    case TargetKind::Page:
    case TargetKind::ListBar:
    case TargetKind::EntryBar:
    case TargetKind::Sheet:
        break;

    case TargetKind::Land:
        if (target.value < m_lands.size())
        {
            m_journal.questContinent = m_lands[target.value].first;
            m_land = m_lands[target.value].second;
            m_state.search.clear();
            m_words.clear();
            m_state.selection = Selection::None;
            m_state.openMap.clear();
            m_state.listFirst = 0;
            openFirstPlace();
            buildItems();
            selectFirst();
        }

        break;

    case TargetKind::ViewToDo:
        toView(false);
        break;

    case TargetKind::ViewLog:
        toView(true);
        break;

    case TargetKind::Search:
        m_state.searchActive = true;
        break;

    case TargetKind::ClearSearch:
        m_state.search.clear();
        m_state.searchActive = false;
        m_state.listFirst = 0;
        m_words.clear();

        // The found quest stays chosen, on its own tab.
        if (m_state.selection == Selection::Quest)
        {
            selectQuest(m_state.selectedQuest, false);
        }

        m_state.revealSelection = true;
        break;

    case TargetKind::Filter:
    {
        m_state.filter = uint8_t(target.value);
        m_state.foldedPlaces.clear();
        m_state.listFirst = 0;
        buildItems();
        const QuestJournalQuest *pQuest = selectedQuest();

        if (pQuest == nullptr || !passesFilter(pQuest->state, m_state.filter))
        {
            selectFirst();
        }

        m_state.revealSelection = true;
        break;
    }

    case TargetKind::Quest:
    {
        const bool listed = std::any_of(m_items.begin(), m_items.end(), [&target](const Item &item)
            {
                return (item.kind == Item::Kind::Quest && item.pQuest->id == target.value)
                    || std::any_of(item.unmet.begin(), item.unmet.end(),
                        [&target](const QuestJournalQuest *pQuest) { return pQuest->id == target.value; });
            });
        selectQuest(target.value, listed);
        m_state.revealSelection = true;
        break;
    }

    case TargetKind::Place:
        if (target.value < m_places.size())
        {
            const std::string place = m_places[target.value];
            unfoldPlace(place, !placeUnfolded(place));
            m_state.selection = Selection::Place;
            m_state.selectedPlace = place;
            m_state.entryScroll = 0;
        }

        break;

    case TargetKind::Unmet:
        if (target.value < m_places.size())
        {
            m_state.selection = Selection::Unmet;
            m_state.selectedPlace = m_places[target.value];
            m_state.entryScroll = 0;
        }

        break;

    case TargetKind::Bookmark:
        if (const QuestJournalQuest *pQuest = selectedQuest(); pQuest != nullptr && m_context.party() != nullptr)
        {
            Party::QuestMark mark = m_context.party()->questMark(pQuest->id);
            mark.bookmarked = !mark.bookmarked;
            m_context.party()->setQuestMark(pQuest->id, mark);
            m_state.revealSelection = true;
        }

        break;

    case TargetKind::Giver:
    case TargetKind::HandIn:
        m_state.showGiver = target.kind == TargetKind::Giver;

        if (!m_state.openMap.empty() && m_state.openMap != entryMapFile())
        {
            m_state.openMap.clear();
            toggleMap();
        }
        else if (!m_state.openMap.empty())
        {
            centreMap();
        }

        break;

    case TargetKind::Speech:
        m_state.speechOpen = !m_state.speechOpen;
        m_state.entryScroll = 0;
        break;

    case TargetKind::Note:
        if (const QuestJournalQuest *pQuest = selectedQuest(); pQuest != nullptr && !m_state.noteEditing)
        {
            m_state.noteText = noteOf(*pQuest);
            m_state.noteEditing = true;
        }

        break;

    case TargetKind::Map:
    case TargetKind::Fold:
        toggleMap();
        break;

    case TargetKind::Plate:
        if (target.value < m_plates.size())
        {
            // The first quest at the door; the chosen quest's door goes on to its next.
            std::vector<uint32_t> ids;

            for (const QuestJournalQuest *pQuest : m_plates[target.value].quests)
            {
                ids.push_back(pQuest->id);
            }

            if (m_plates[target.value].chosen)
            {
                std::sort(ids.begin(), ids.end());
                const auto at = std::find(ids.begin(), ids.end(), m_state.selectedQuest);
                selectQuest(at == ids.end() || at + 1 == ids.end() ? ids.front() : *(at + 1), false);
            }
            else
            {
                selectQuest(ids.front(), false);
            }
        }

        break;

    case TargetKind::ZoomIn:
        zoom(0.5f);
        break;

    case TargetKind::ZoomOut:
        zoom(-0.5f);
        break;
    }
}

void QuestsPage::scroll(float x, float y, float delta)
{
    const float px = (x - m_page.x) / m_page.scale;
    const float py = (y - m_page.y) / m_page.scale;
    const int by = delta > 0 ? -1 : 1;

    if (!m_state.openMap.empty())
    {
        const Rect sheet = {SheetLeft, SheetTop, SheetSize, SheetSize};

        if (sheet.contains(px, py))
        {
            zoomAbout(px, py, -0.25f * float(by));
        }

        return;
    }

    if (px >= RightLeft)
    {
        // Clamped to the page when it is laid out.
        m_state.entryScroll = std::max(0.0f, m_state.entryScroll + 30.0f * float(by));
    }
    else if (by > 0)
    {
        m_state.listFirst = std::min(m_state.listFirst + 2, largestFirst());
    }
    else
    {
        m_state.listFirst -= std::min<size_t>(m_state.listFirst, 2);
    }
}

void QuestsPage::dragBars(float y)
{
    const float py = (y - m_page.y) / m_page.scale;

    if (m_state.drag == Drag::ListBar)
    {
        const float total = itemsHeight(0, m_items.size());
        const float wanted = ((py - listTop()) / listHeight() - 0.5f * listHeight() / total) * total;
        size_t first = 0;
        float height = 0;

        while (first < m_items.size() && height + m_items[first].height / 2 < wanted)
        {
            height += m_items[first++].height;
        }

        m_state.listFirst = std::min(first, largestFirst());
    }
    else if (m_state.drag == Drag::EntryBar)
    {
        const float room = EntryBottom - EntryTop;
        layoutRight();
        const float total = m_entryHeight;
        m_state.entryScroll =
            std::clamp(((py - EntryTop - 34) / (room - 34) - 0.5f * room / total) * total, 0.0f,
                std::max(0.0f, total - room));
    }
}

// Moves the choice by items; on a line of question marks the column is kept.
void QuestsPage::step(int by)
{
    std::vector<size_t> choices;
    size_t at = m_items.size();
    size_t column = 0;

    for (size_t index = 0; index < m_items.size(); ++index)
    {
        const Item &item = m_items[index];

        if (item.kind == Item::Kind::Section || item.kind == Item::Kind::Message)
        {
            continue;
        }

        if (itemSelected(item))
        {
            at = choices.size();

            for (size_t cell = 0; cell < item.unmet.size(); ++cell)
            {
                column = item.unmet[cell]->id == m_state.selectedQuest ? cell : column;
            }
        }

        choices.push_back(index);
    }

    if (choices.empty())
    {
        return;
    }

    const size_t next = at == m_items.size() ? 0
        : size_t(std::clamp<int64_t>(int64_t(at) + by, 0, int64_t(choices.size()) - 1));
    const Item &item = m_items[choices[next]];
    m_state.speechOpen = false;
    m_state.showGiver = false;
    m_state.entryScroll = 0;
    m_state.revealSelection = true;

    if (item.kind == Item::Kind::Quest || item.kind == Item::Kind::UnmetLine)
    {
        m_state.selection = Selection::Quest;
        m_state.selectedQuest = item.kind == Item::Kind::Quest
            ? item.pQuest->id : item.unmet[std::min(column, item.unmet.size() - 1)]->id;
    }
    else
    {
        m_state.selection = item.kind == Item::Kind::Place ? Selection::Place : Selection::Unmet;
        m_state.selectedPlace = item.place;
    }
}

// Left and Right: along a line of question marks, a place folds and unfolds, else the other view.
void QuestsPage::stepSideways(int by)
{
    for (const Item &item : m_items)
    {
        if (item.kind != Item::Kind::UnmetLine || !itemSelected(item))
        {
            continue;
        }

        for (size_t cell = 0; cell < item.unmet.size(); ++cell)
        {
            if (item.unmet[cell]->id == m_state.selectedQuest)
            {
                const int64_t next =
                    std::clamp<int64_t>(int64_t(cell) + by, 0, int64_t(item.unmet.size()) - 1);
                m_state.selectedQuest = item.unmet[size_t(next)]->id;
                return;
            }
        }
    }

    if (m_state.selection == Selection::Place)
    {
        unfoldPlace(m_state.selectedPlace, by > 0);
    }
    else if (m_state.log != (by > 0))
    {
        activate({by > 0 ? TargetKind::ViewLog : TargetKind::ViewToDo, 0});
    }
}
}

uint32_t packJournalQuestTarget(const JournalQuestTarget &target)
{
    return uint32_t(target.kind) << 24 | (target.value & 0xffffffu);
}

JournalQuestTarget unpackJournalQuestTarget(uint32_t packed)
{
    return {JournalQuestTargetKind(packed >> 24), packed & 0xffffffu};
}

JournalQuestTarget journalQuestTargetAt(
    GameplayScreenRuntime &context,
    GameplayUiController::JournalScreenState &journal,
    const GameplayResolvedHudLayoutElement &page,
    float x,
    float y)
{
    QuestsPage layout(context, journal, page, false, x, y, false);
    layout.run();
    return layout.targetAt(x, y);
}

void activateJournalQuestTarget(
    GameplayScreenRuntime &context,
    GameplayUiController::JournalScreenState &journal,
    const GameplayResolvedHudLayoutElement &page,
    const JournalQuestTarget &target)
{
    if (target.kind != JournalQuestTargetKind::Search && target.kind != JournalQuestTargetKind::ClearSearch)
    {
        journal.quests.searchActive = false;
    }

    if (target.kind != JournalQuestTargetKind::Note)
    {
        finishJournalQuestNote(context, journal);
    }

    QuestsPage layout(context, journal, page, false, -1, -1, false);
    // The plates of the unfolded map are laid out by the pass.
    layout.run();
    layout.activate(target);
}

bool beginJournalQuestDrag(
    GameplayScreenRuntime &context,
    GameplayUiController::JournalScreenState &journal,
    const GameplayResolvedHudLayoutElement &page,
    const JournalQuestTarget &target,
    float x,
    float y)
{
    PageState &state = journal.quests;
    const Drag drag = target.kind == JournalQuestTargetKind::ListBar ? Drag::ListBar
        : target.kind == JournalQuestTargetKind::EntryBar ? Drag::EntryBar
        : target.kind == JournalQuestTargetKind::Sheet ? Drag::Map : Drag::None;

    if (drag == Drag::None)
    {
        return false;
    }

    finishJournalQuestNote(context, journal);
    state.searchActive = false;
    state.drag = drag;
    state.dragPointerX = x;
    state.dragPointerY = y;
    state.dragMapX = state.mapX;
    state.dragMapY = state.mapY;
    continueJournalQuestDrag(context, journal, page, x, y);
    return true;
}

void continueJournalQuestDrag(
    GameplayScreenRuntime &context,
    GameplayUiController::JournalScreenState &journal,
    const GameplayResolvedHudLayoutElement &page,
    float x,
    float y)
{
    PageState &state = journal.quests;
    QuestsPage layout(context, journal, page, false, -1, -1, false);

    if (state.drag == Drag::Map)
    {
        state.mapX = state.dragMapX + (x - state.dragPointerX) / page.scale;
        state.mapY = state.dragMapY + (y - state.dragPointerY) / page.scale;
        layout.clampMap();
    }
    else
    {
        layout.dragBars(y);
    }
}

void scrollJournalQuests(
    GameplayScreenRuntime &context,
    GameplayUiController::JournalScreenState &journal,
    const GameplayResolvedHudLayoutElement &page,
    float x,
    float y,
    float delta)
{
    QuestsPage(context, journal, page, false, x, y, false).scroll(x, y, delta);
}

void handleJournalQuestKeys(
    GameplayScreenRuntime &context,
    GameplayUiController::JournalScreenState &journal,
    const GameplayResolvedHudLayoutElement &page,
    const GameplayInputFrame &input)
{
    PageState &state = journal.quests;
    const auto pressed = [&input](SDL_Scancode code) { return input.scancodePressCount(code) > 0; };
    const bool enter = pressed(SDL_SCANCODE_RETURN) || pressed(SDL_SCANCODE_KP_ENTER);

    if (state.noteEditing || state.searchActive)
    {
        std::string &text = state.noteEditing ? state.noteText : state.search;
        const std::string before = text;
        Engine::Utf8::appendPrintable(text, input.textInput, state.noteEditing ? LongestNote : LongestSearch);

        for (uint16_t count = input.scancodePressCount(SDL_SCANCODE_BACKSPACE); count > 0 && !text.empty(); --count)
        {
            Engine::Utf8::popBack(text);
        }

        if (!state.noteEditing && text != before)
        {
            QuestsPage(context, journal, page, false, -1, -1, false).searchChanged();
        }

        if (enter)
        {
            state.searchActive = false;
            finishJournalQuestNote(context, journal);
        }

        return;
    }

    constexpr int PageStep = 8;
    constexpr int WholeList = 100000;
    const int by = pressed(SDL_SCANCODE_DOWN) ? 1 : pressed(SDL_SCANCODE_UP) ? -1
        : pressed(SDL_SCANCODE_PAGEDOWN) ? PageStep : pressed(SDL_SCANCODE_PAGEUP) ? -PageStep
        : pressed(SDL_SCANCODE_END) ? WholeList : pressed(SDL_SCANCODE_HOME) ? -WholeList : 0;
    const int sideways = pressed(SDL_SCANCODE_RIGHT) ? 1 : pressed(SDL_SCANCODE_LEFT) ? -1 : 0;

    const int zoom = pressed(SDL_SCANCODE_EQUALS) || pressed(SDL_SCANCODE_KP_PLUS) ? 1
        : pressed(SDL_SCANCODE_MINUS) || pressed(SDL_SCANCODE_KP_MINUS) ? -1 : 0;

    if (enter)
    {
        QuestsPage(context, journal, page, false, -1, -1, false).toggleMap();
    }
    else if (zoom != 0 && !state.openMap.empty())
    {
        QuestsPage(context, journal, page, false, -1, -1, false)
            .activate({zoom > 0 ? JournalQuestTargetKind::ZoomIn : JournalQuestTargetKind::ZoomOut, 0});
    }
    else if (pressed(SDL_SCANCODE_SLASH) && state.openMap.empty())
    {
        state.searchActive = true;
    }
    else if (by != 0 && state.openMap.empty())
    {
        QuestsPage(context, journal, page, false, -1, -1, false).step(by);
    }
    else if (sideways != 0 && state.openMap.empty())
    {
        QuestsPage(context, journal, page, false, -1, -1, false).stepSideways(sideways);
    }
}

bool escapeJournalQuests(GameplayUiController::JournalScreenState &journal)
{
    PageState &state = journal.quests;

    if (state.noteEditing)
    {
        state.noteEditing = false;
    }
    else if (state.searchActive)
    {
        state.searchActive = false;
    }
    else if (!state.openMap.empty())
    {
        state.openMap.clear();
    }
    else
    {
        return false;
    }

    return true;
}

void finishJournalQuestNote(GameplayScreenRuntime &context, GameplayUiController::JournalScreenState &journal)
{
    PageState &state = journal.quests;

    if (!state.noteEditing)
    {
        return;
    }

    state.noteEditing = false;

    if (Party *pParty = context.party())
    {
        Party::QuestMark mark = pParty->questMark(state.selectedQuest);
        mark.note = oneLine(state.noteText);
        pParty->setQuestMark(state.selectedQuest, mark);
    }
}

void renderJournalQuests(
    GameplayScreenRuntime &context,
    GameplayUiController::JournalScreenState &journal,
    const GameplayResolvedHudLayoutElement &page,
    float pointerX,
    float pointerY,
    bool pointerHeld)
{
    QuestsPage(context, journal, page, true, pointerX, pointerY, pointerHeld).run();
}
}
