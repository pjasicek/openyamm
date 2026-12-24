#pragma once

#include "game/tables/ClassSkillTable.h"
#include "game/events/EventRuntime.h"
#include "game/events/ScriptedEventProgram.h"
#include "game/gameplay/GameplayRuntimeInterfaces.h"
#include "game/tables/HouseTable.h"
#include "game/tables/MapStats.h"
#include "game/tables/NpcDialogTable.h"
#include "game/tables/TransitionTable.h"

#include <cstddef>
#include <cstdint>
#include <functional>
#include <optional>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
class Party;
class MergedNpcProfessionTable;
class MergedNewsProfessionTopicTable;
class MergedNpcBtbTable;
class MergedTeacherTopicTable;
class MergedContinentSettingTable;
struct MergedNpcProfessionEntry;

enum class EventDialogActionKind
{
    None,
    HouseService,
    HouseProprietor,
    HouseExtraExit,
    HouseResident,
    NpcTopic,
    ArenaChallenge,
    NpcProfessionNews,
    NpcProfessionAction,
    NpcProfessionDescription,
    NpcHireOffer,
    NpcHireAccept,
    NpcHireDecline,
    NpcDismiss,
    NpcBtb,
    MapTransitionConfirm,
    // Enter a completed dungeon reset to its first state, harder (MAW).
    MapTransitionReset,
    MapTransitionCancel,
    RosterJoinOffer,
    RosterJoinAccept,
    RosterJoinDecline,
    MasteryTeacherOffer,
    MasteryTeacherLearn,
    GuildMembershipOffer,
    GuildMembershipJoin,
    GeneratedMercenaryJoinOffer,
    Mm9RudeTopic,
    // An MM9 trainer's topic (id its RUDE row): its skills, or with one skill that skill's member rows.
    Mm9RudeSkillTrainerOffer,
    // One skill of a trainer that teaches several (id the row, secondaryId the skill): its member rows.
    Mm9RudeSkillTrainerSkill,
    // One member's lesson (id the row, secondaryId the skill, memberIndex the member).
    Mm9RudeSkillTrainerLearn,
    Mm9RudeSkillTrainerBack,
    // An MM9 dock's boat: argument its route's canonical id; secondaryId 0 for today's, else the weekday it waits for
    // plus one (a departure chosen in the Schedule popup).
    Mm9RudeTransportRoute,
    Mm9RudeTransportBack,
    // An MM9 dock's Schedule: the week's boats in the transport Schedule popup.
    Mm9RudeTransportSchedule,
    // An MM9 promoter's standing topic (Mm9PromotionService): promote the members eligible now.
    Mm9RudePromotionService,
    // An MM9 lost-item keeper's standing topic (Mm9RudeDialogueTable::isLostItemKeeper): give back a lost item.
    Mm9RudeLostItemService,
    // An MM9 racial trainer's standing topic (Mm9RacialTrainer): a racial-ability lesson row per party member.
    Mm9RudeRacialTrainerOffer,
    // One member's racial-ability lesson (memberIndex the member).
    Mm9RudeRacialTrainerLearn,
    // A ruleset's row on an MM9 person (Mm9RulesetRow): id the global event it runs.
    Mm9RudeRulesetEvent,
    // A ruleset's bounty office on an MM9 person (Mm9RulesetRow): argument the map file the hunt is on.
    Mm9RudeBountyOffice,
    // An event's choice box (AskChoiceWithAnswerSteps): id is the answer's index.
    EventChoice,
};

enum class EventDialogParticipantVisual
{
    Portrait,
    MapIcon,
    // A picture by texture name (participantTextureName) in the portrait's frame: an event box's (Kore S-4).
    Picture,
};

enum class EventDialogPresentation
{
    Standard,
    Transition,
    Mm9Rude,
};

enum class NpcFollowerActionTopicId : uint32_t
{
    HealParty = 1714,
    MakeFood = 1715,
    CastFly = 1716,
    CastWaterWalk = 1717,
    CastTownPortal = 1718,
    CastBless = 1719,
    CastHeroism = 1720,
};

// How the MM9 conversation bar marks a choice (level_generation/ui/mm9_talk_dialogue_study_20261102, A): a quest row
// the party has not chosen yet, one it has, or the row that ends the talk.
enum class EventDialogChoiceMark
{
    None,
    New,
    Visited,
    Exit,
    // A row that says why it cannot be taken (an MM9 trainer's member who cannot learn): shown muted.
    Locked,
};

struct EventDialogAction
{
    EventDialogActionKind kind = EventDialogActionKind::None;
    uint32_t id = 0;
    uint32_t secondaryId = 0;
    // The party member a per-member row acts on (an MM9 trainer's lesson).
    size_t memberIndex = 0;
    uint32_t participantPictureId = 0;
    EventDialogParticipantVisual participantVisual = EventDialogParticipantVisual::Portrait;
    std::string label;
    std::string argument;
    bool enabled = true;
    bool textOnly = false;
    std::string disabledReason;
    EventDialogChoiceMark choiceMark = EventDialogChoiceMark::None;
    // A service row's tag on the conversation bar ("Shop", "Train · Expert").
    std::string choiceTag;
};

struct EventDialogContent
{
    bool isActive = false;
    bool isHouseDialog = false;
    uint32_t sourceId = 0;
    int32_t dialogueNodeId = 0;
    std::optional<uint32_t> sourceActorIndex;
    uint32_t participantPictureId = 0;
    EventDialogParticipantVisual participantVisual = EventDialogParticipantVisual::Portrait;
    EventDialogPresentation presentation = EventDialogPresentation::Standard;
    DialogueScenePolicy scenePolicy = DialogueScenePolicy::HouseVideo;
    bool mm9RudeExitCallbackExecuted = false;
    std::string participantTextureName;
    std::string videoName;
    std::string videoDirectory;
    // The panel's heading: a house's name, or an event box's title (evt.AskChoiceWithAnswerSteps' Title, Kore S-4).
    std::string houseTitle;
    std::string title;
    std::vector<std::string> lines;
    // The party's sentence the reply in `lines` answers (MM9 talk): quoted above it on the conversation bar.
    std::string echo;
    std::vector<EventDialogAction> actions;
    // The rules' offer to reset the cleared dungeon on the way in (MAW): a transition shows it in a popup over the
    // scene with its MapTransitionReset action and Cancel, before the ordinary OK and Close.
    std::string resetPrompt;
};

bool transitionResetPopupOpen(const EventDialogContent &dialog);

// The buttons a dialog's panel shows at a time: all of them when they fit the panel, else (GH-219: a shop can teach
// twelve skills) a page of them with a "Next" row below that leads to the page after it, from the last to the first.
struct EventDialogTopicPage
{
    size_t firstAction = 0;
    size_t actionCount = 0;
    bool hasNextRow = false;
    // The action the "Next" row selects: the first of the page it leads to.
    size_t nextFirstAction = 0;
};

// The page that shows the selected action. Every page has at least one button, so none is ever out of reach.
EventDialogTopicPage eventDialogTopicPage(
    const std::vector<float> &rowHeights,
    float rowGap,
    float nextRowHeight,
    float availableHeight,
    size_t selectedAction);

// What the rows of a dialog's panel are laid out by, in pixels: the interface unit, the topic row template's measures,
// its font and the height from the first row's place to the panel's inner frame line.
struct EventDialogTopicSpace
{
    float unit = 1.0f;
    float scale = 1.0f;
    float textScale = 1.0f;
    float textPadX = 0.0f;
    float rowWidth = 0.0f;
    float rowHeight = 0.0f;
    float height = 0.0f;
    // The font by name, height (0: none, the labels stay whole) and texture, and the interface language: what the
    // measured widths come from.
    std::string font;
    std::string language;
    int fontHeight = 0;
    uint16_t fontTexture = 0;

    bool operator==(const EventDialogTopicSpace &) const = default;
};

struct EventDialogTopicRows
{
    // The action of the first row; the rows after it are the actions after it, but for the "Next" row.
    size_t firstAction = 0;
    // Set when the last row is "Next": the action it selects, whose page then shows.
    std::optional<size_t> nextPageAction;
    float scale = 1.0f;
    float lineHeight = 0.0f;
    float rowGap = 0.0f;
    std::vector<std::vector<std::string>> lines;
    std::vector<float> rowHeights;
    std::vector<float> textHeights;
    float totalHeight = 0.0f;
    // The first row's place, from the top of the space (EventDialogTopicSpace::height): a little above the middle, and
    // above the top only as far as the last row's text needs to stay inside the frame.
    float top = 0.0f;
};

// Wraps a text to a width in the font's own pixels.
using EventDialogTextWrap = std::function<std::vector<std::string>(const std::string &text, float width)>;

// The buttons of a dialog's panel. Up to five rows keep the topic row template's size while their text stays inside
// the panel's frame (OY-938: long Russian and German rows ran over it). Otherwise, and always for more rows (an event's
// choice box, Kore S-3; a shop that teaches eight skills, GH-219), they stand closer and are drawn smaller, in steps,
// until they fit. When the smallest does not fit, the rows are one page of the list with a "Next" row at its end.
EventDialogTopicRows layoutEventDialogTopicRows(
    const EventDialogTopicSpace &space,
    const std::vector<std::string> &labels,
    const std::string &nextLabel,
    size_t selectedAction,
    const EventDialogTextWrap &wrap);

// The last list laid out. The panel's two drawing passes and its hit test ask for the same rows every frame, and the
// text is measured again only when something the rows come from has changed.
class EventDialogTopicLayout
{
public:
    // Valid until the next call.
    const EventDialogTopicRows &rows(
        const EventDialogTopicSpace &space,
        const std::vector<std::string> &labels,
        const std::string &nextLabel,
        size_t selectedAction,
        const EventDialogTextWrap &wrap);

private:
    std::optional<EventDialogTopicRows> m_rows;
    EventDialogTopicSpace m_space;
    std::vector<std::string> m_labels;
    std::string m_nextLabel;
    size_t m_selectedAction = 0;
};

// Up to this many residents of a house stand under each other with their names; more stand in two columns without.
constexpr size_t EventDialogNamedResidents = 3;

// What the residents' portraits in a dialog's panel are placed by, in pixels.
struct EventDialogPortraitSpace
{
    float left = 0.0f;
    float width = 0.0f;
    // The first portrait's top.
    float top = 0.0f;
    // The left edge of portraits in one column.
    float portraitX = 0.0f;
    float portraitWidth = 0.0f;
    float portraitHeight = 0.0f;
    // A name's top from its portrait's.
    float nameOffset = 0.0f;
    float gap = 0.0f;
};

struct EventDialogPortraitRect
{
    float x = 0.0f;
    float y = 0.0f;
    float width = 0.0f;
    float height = 0.0f;
};

// One portrait for each name height (0: no name), where the panel draws it and a click finds it.
std::vector<EventDialogPortraitRect> eventDialogResidentPortraits(
    const EventDialogPortraitSpace &space, const std::vector<float> &nameHeights);

// Cancel of the reset popup: the dialog goes on as an ordinary transition without the reset.
void dismissTransitionResetPopup(EventDialogContent &dialog);

std::vector<uint32_t> collectSelectableResidentNpcIds(
    const HouseEntry &houseEntry,
    const NpcDialogTable &npcDialogTable,
    const EventRuntimeState &eventRuntimeState
);

// The resident who is the house's proprietor himself (his portrait is the house's non-zero proprietor picture, in a
// house with services): he is listed once, and his talk carries the house's services.
std::optional<uint32_t> houseProprietorResidentNpcId(
    const HouseEntry &houseEntry,
    const NpcDialogTable &npcDialogTable,
    const EventRuntimeState &eventRuntimeState
);

std::string formatNpcProfessionText(
    std::string text,
    const NpcEntry &npc,
    const MergedNpcProfessionEntry &profession,
    const Party *pParty,
    int effectiveReputation = 0,
    std::optional<int> requiredReputation = std::nullopt,
    float currentGameMinutes = 0.0f);

uint32_t npcBtbDialogueAccessVariableKey(uint32_t npcId);
uint32_t npcBtbDialogueAccessDay(float currentGameMinutes);
bool npcProfessionActionTopicHasDailyCooldown(uint32_t topicId);
uint32_t npcProfessionActionCooldownVariableKey(uint32_t npcId);
uint32_t npcProfessionActionCooldownDay(float currentGameMinutes);
bool npcProfessionActionUsedToday(
    const EventRuntimeState &eventRuntimeState,
    uint32_t npcId,
    float currentGameMinutes);

EventDialogContent buildEventDialogContent(
    EventRuntimeState &eventRuntimeState,
    size_t previousMessageCount,
    bool allowNpcFallbackContent,
    const std::optional<ScriptedEventProgram> *pGlobalEventProgram,
    const HouseTable *pHouseTable,
    const ClassSkillTable *pClassSkillTable,
    const NpcDialogTable *pNpcDialogTable,
    const TransitionTable *pTransitionTable,
    const MapStatsEntry *pCurrentMap,
    const std::vector<MapStatsEntry> *pMapEntries,
    const Party *pParty,
    const IGameplayWorldRuntime *pWorldRuntime,
    float currentGameMinutes,
    const MergedNpcProfessionTable *pNpcProfessionTable = nullptr,
    const MergedNewsProfessionTopicTable *pNewsProfessionTopicTable = nullptr,
    const MergedNpcBtbTable *pNpcBtbTable = nullptr,
    const MergedTeacherTopicTable *pTeacherTopicTable = nullptr,
    const MergedContinentSettingTable *pContinentSettingTable = nullptr
);
}
