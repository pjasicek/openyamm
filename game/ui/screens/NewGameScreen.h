#pragma once

#include "game/app/NewGameOptions.h"
#include "game/content/RulesetDefinition.h"
#include "game/content/StartParty.h"
#include "game/data/GameDataRepository.h"
#include "game/party/Party.h"
#include "game/party/SpeechIds.h"
#include "game/ui/MenuDesignScreen.h"
#include "game/ui/screens/PartyCreationSheet.h"
#include "game/ui/UiLayoutManager.h"

#include <SDL3/SDL.h>

#include <array>
#include <filesystem>
#include <functional>
#include <map>
#include <memory>
#include <optional>
#include <random>
#include <string>
#include <unordered_map>
#include <vector>

namespace OpenYAMM::Game
{
class GameAudioSystem;
class MawRules;
struct ContentModManifest;
struct GameRules;

class NewGameScreen : public MenuDesignScreen
{
public:
    enum class StatId
    {
        Might = 0,
        Intellect,
        Personality,
        Endurance,
        Accuracy,
        Speed,
        Luck,
        Count,
    };

    struct CreationCandidate
    {
        uint32_t characterDataId = 0;
        uint32_t classId = 0;
        uint32_t raceId = 0;
        std::string defaultName;
        std::string className;
        std::string raceName;
        std::vector<uint32_t> availableClassIds;
        bool hasCustomDefaultStats = false;
        std::array<int, static_cast<size_t>(StatId::Count)> defaultStats = {};
        std::array<std::string, 2> defaultOptionalSkills = {};
    };

    using ContinueAction = std::function<void(const std::vector<Character> &, const NewGameOptions &)>;
    // Loads the common data under the chosen ruleset's tables before party creation reads them.
    using ActivateRulesetAction = std::function<bool(const RulesetSelection &selection, std::string &error)>;
    using BackAction = std::function<void()>;

    NewGameScreen(
        const Engine::AssetFileSystem &assetFileSystem,
        GameAudioSystem *pGameAudioSystem,
        const GameDataRepository &gameData,
        bool debugGodLichRoster,
        bool includeGodLichCandidate,
        bool allowIncompleteCharacterCreation,
        ContinueAction continueAction,
        ActivateRulesetAction activateRulesetAction,
        BackAction backAction);
    ~NewGameScreen() override;

    AppMode mode() const override;
    // Where the starts are kept (savedStartFolder) and the content mods of this start of the game; without it the
    // screen keeps none and offers none.
    void configureSavedStarts(std::filesystem::path folder, const std::vector<ContentModManifest> *pMods);
    void prepareForFirstFrame();
    void onEnter() override;
    void onExit() override;
    void handleSdlEvent(const SDL_Event &event) override;
    bool textInputActive() const override;

  private:
    friend struct NewGameScreenTestAccess;
    // Draws the class detail panel (ClassInfoPanel.h) with the sheet's text and art.
    friend class NewGameScreenClassCanvas;

    enum class FlowStage
    {
        ContinentSelection,
        SavedStarts,
        CharacterCreation
    };

    struct SelectedContinent
    {
        uint32_t id = 1;
        std::string key = "jadame";
        std::string name = "Jadame";
    };

    struct CreationState
    {
        size_t selectedCandidateIndex = 0;
        uint32_t selectedClassId = 0;
        int selectedVoiceId = 0;
        std::string name;
        std::array<int, static_cast<size_t>(StatId::Count)> baseStats = {};
        std::array<int, static_cast<size_t>(StatId::Count)> currentStats = {};
        std::vector<std::string> defaultSkills;
        std::vector<std::string> optionalSkills;
        std::vector<std::string> selectedOptionalSkills;
        // How many optional skills the character picks: two, plus one for each of the class's free skills its race
        // cannot learn (a MAW dragon Knight picks four: OY-165).
        size_t skillPickCount = 2;
        bool nameEditing = false;
        // The player typed the name: a new portrait or Default keeps it.
        bool nameTyped = false;
        std::string nameEditBuffer;
        std::string statusMessage;
        // A saved start's hero whose class or portrait is not offered here: the class they had (English), and whether
        // a new portrait has to be chosen. They are not ready until the player chooses; nothing is put in its place.
        std::string lostClassName;
        bool lostPortrait = false;
    };

    // The party creation sheet's popups (approach C2, level_generation/ui/party_creation_study_20261101).
    enum class SheetPopup
    {
        None,
        Portrait,
        Voice,
        Class,
        MasteryTable,
        PartyBoard,
        StartingAlone,
        ReadyParties,
    };

    // How a party of one starts (issue #218): open to companions, a solo run, or MAW's one-hero challenge.
    enum class AloneStyle
    {
        OpenParty,
        SoloRun,
        LoneHero
    };

    // A right-button explanation (attributes, the class) drawn over the sheet.
    struct CreationHelp
    {
        std::string title;
        std::string body;
        std::vector<std::pair<std::string, uint32_t>> lines;
        Rect anchor;
    };

    void drawScreen(float deltaSeconds) override;
    void drawContinentSelection(float deltaSeconds);
    // Whether the continent can start a game: its selection row, its start map (continent_settings.txt death map 1)
    // and that map in its world's package.
    bool continentOffered(const std::string &continentKey) const;
    bool continentOffered(const std::string &continentKey, const RulesetSelection &ruleset) const;
    // A continent card's start line: the chosen scenario layer's own (LayerDefinition::cardCaptions), else the card's.
    std::string continentCardCaption(const MergedCharacterSelectionContinent &continent);
    void drawCharacterCreation(float deltaSeconds);
    void drawCreationHeader();
    void drawCreationRoster(bool input);
    void drawCreationIdentity(bool input);
    void drawCreationAttributes(bool input);
    void drawCreationRaceCard(bool input);
    void drawCreationSkills(bool input, float deltaSeconds);
    void drawCreationDoll(bool input);
    // Returns false when Cancel left the screen.
    bool drawCreationFooter(bool input);
    void drawCreationSkillCard(size_t slotIndex, const std::string &skill, const Rect &anchor);
    void drawCreationHelp();
    void drawPortraitPicker();
    void drawVoicePicker();
    void drawClassPicker();
    void drawMasteryTablePopup();
    void drawPartyBoard();
    // The veil and frame of a popup over the sheet (mockup pixels); returns false when its Close button or Escape
    // closed it. The content area starts below the title row.
    bool drawPopupFrame(const std::string &title, float x, float y, float width, float height);
    // Mockup pixels (1600x900) to screen pixels, and a mockup rect on screen.
    float sheetPx(float browserPixels) const;
    Rect sheetRect(float x, float y, float width, float height) const;
    // Text in a screen rect at the mockup's CSS size; align -1 left, 0 centre, 1 right.
    void sheetText(const Rect &rect, const std::string &text, const std::string &font, float cssPixels,
                   uint32_t color, int align = -1);
    float sheetTextWidth(const std::string &text, const std::string &font, float cssPixels);
    // The font size (css pixels) at which the voice lines' buttons fit in a row of the given width: 15, or less for a
    // language whose lines are longer.
    float voiceLineSize(float rowWidth);
    // The width of a button whose label is text: at least minimum, wider for a longer label.
    float labelButtonWidth(const std::string &text, float minimum);
    void glyph(const std::string &name, const Rect &rect, uint32_t color);
    void horizontalGradient(const Rect &rect, uint32_t left, uint32_t right);
    void verticalGradient(const Rect &rect, uint32_t top, uint32_t bottom);
    void playCreationVoiceLine(int voiceId, SpeechId speech);
    // The voice's number as players see it: the lowest portrait whose own voice it is (portrait #N speaks with
    // Voice N), or the voice id plus one for a voice no portrait owns.
    int voiceDisplayNumber(int voiceId) const;
    std::string voiceLabel(int voiceId) const;
    void openSheetPopup(SheetPopup popup);
    void chooseCandidateForActiveSlot(size_t candidateIndex);
    void removePartySlotAt(size_t slotIndex);
    bool toggleOptionalSkillForSlot(size_t slotIndex, const std::string &skillName);
    bool stateComplete(const CreationState &state) const;
    size_t requiredSkillCount(const CreationState &state) const;
    std::array<RaceStatLine, CreationStatCount> raceStatLinesForState(const CreationState &state) const;
    CreationPartyMember creationPartyMember(const CreationState &state) const;
    std::vector<CreationPartyMember> creationPartyMembers() const;
    void drawRulesetSwitch();
    void switchRuleset(const RulesetDefinition &next);
    void drawRulesPanel();
    void drawAdventureScenarios();
    void drawDoomfall();
    // One rule setting: name and control on a line, description below; returns the y after it.
    float drawRulesSetting(const std::string &id, const std::string &name, const std::string &description,
                           bool select, const std::string &value, bool enabled, bool last, float y, bool &activated);
    // Text of a Rules panel element at content position y (logical units), word-wrapped; returns its height.
    float drawRulesText(const std::string &id, const std::string &text, float y, uint32_t color = 0);
    Rect rulesRect(const std::string &id, float y) const;
    // A row of tabs inside a brass outline; returns the clicked tab.
    std::optional<size_t> drawSegmentedSwitch(const std::string &id, const Rect &frame,
                                              const std::vector<std::string> &labels, size_t selected, bool enabled);
    const RulesetDefinition &chosenRulesetDefinition() const;
    void loadRulesets();
    void selectContinent(const std::string &continentKey);
    void initializeCharacterCreationForSelectedContinent();
    void ensurePartyStates();
    void saveActivePartyState();
    void switchActivePartySlot(size_t slotIndex);
    void addPartySlot();
    void resetStateForCandidate(size_t candidateIndex);
    void rebuildCandidates();
    void refreshSkillChoices(bool applyCandidateDefaults);
    // Chooses how a party of one starts and brings the adventurer's starting skills in line with it.
    void setAloneStyle(AloneStyle style);
    bool soloRunChosen() const;
    // The rows that choose it, below the button that adds an adventurer; true when one was clicked.
    bool drawAloneStyles(const Rect &roster, float top, bool input);
    void drawStartingAlonePopup();

    // Ready-made parties and saved starts (NewGameScreenStarts.cpp;
    // level_generation/ui/start_presets_20261227/README.md).
    enum class StartDialog
    {
        None,
        Save,
        Keep,
        Rename,
    };
    struct BuiltHero
    {
        CreationState state;
        // Whether everything the start names is there: portrait, class, attributes and skills.
        bool whole = false;
    };
    // The heroes as party creation would make them on the chosen continent, under m_aloneStyle.
    // swapCasters: the continent's own caster class stands in for another's, as in the portrait defaults.
    std::vector<BuiltHero> buildStartHeroes(const std::vector<StartMember> &members, bool swapCasters);
    void setPartyStates(std::vector<BuiltHero> heroes);
    // The ready-made parties whose every hero can be made here, those without a promotion warning first.
    void rebuildReadyParties();
    // The party's classes that Standard's quests do not promote on the chosen continent.
    std::vector<std::string> unpromotedClasses(const std::vector<BuiltHero> &heroes) const;
    std::string promotionWarning(const std::vector<std::string> &classNames) const;
    void drawReadyParties();
    void useReadyParty(size_t index);
    // Whether the player changed something since the screen opened or a ready-made party filled it.
    bool partyChanged() const;
    void rememberUnchangedParty();
    const MergedCharacterSelectionContinent *findContinent(const std::string &key) const;
    std::string continentShortName(const std::string &key, const std::string &fallback) const;
    NewGameOptions creationOptions() const;
    SavedStart currentStart() const;
    void keepLastStart();
    void loadSavedStarts();
    void openSavedStarts();
    // Why a start cannot begin as it is (a missing mod, ruleset, continent or portrait) and what to do; empty when it
    // can.
    struct StartProblem
    {
        std::string text;
        std::string advice;
    };
    StartProblem savedStartProblem(const SavedStart &start) const;
    std::string savedStartLine(const SavedStart &start) const;
    // The start's rules, when its ruleset is installed and still offers its options.
    bool rulesOffered(const RulesetSelection &ruleset) const;
    void drawSavedStarts();
    void drawSavedStartDetails(const SavedStart &start, const StartProblem &problem, bool input);
    void askToDeleteStart(const SavedStart &start);
    void replaceParty(size_t readyIndex);
    // Writes the start under its name, over the one that has it, and shows it in the list.
    void storeStart(SavedStart start);
    // Opens party creation on the start's continent under its rules with its party; false with a message when that
    // cannot be done.
    bool openSavedStart(const SavedStart &start, const std::string &continentKey);
    void applySavedStart(const SavedStart &start);
    void beginSavedStart(const SavedStart &start);
    void changeSavedStart(const SavedStart &start);
    // The strip over the continent cards while a saved start looks for its continent; true when its button drops
    // the party.
    bool drawComingStart();
    void openStartDialog(StartDialog dialog, const std::string &name);
    void closeStartDialog();
    void drawStartDialog();
    void commitStartDialog(const std::string &name);
    std::string suggestedStartName(const SavedStart &start) const;
    // "MAW · Hell difficulty · Free progression", or a ruleset's name alone when it has no options.
    std::string rulesLine(const RulesetSelection &ruleset, const std::string &fallbackName) const;

    size_t candidateCount() const;
    const CreationCandidate &candidateAt(size_t candidateIndex) const;
    void beginNameEditing();
    // Desktop: the window sends typed text (phones follow textInputActive).
    void startTextInput();
    void endNameEditing(bool commitEdit);
    void deleteNameEditCharacter();
    void resetNameBackspaceRepeat();
    void updateNameBackspaceRepeat(float deltaSeconds);
    void ensurePcNamesLoaded();
    std::string generateDefaultNameForState(const CreationState &state);
    bool partyNameAlreadyUsed(const std::string &name) const;
    size_t pcNameColumnForState(const CreationState &state) const;
    bool tryIncreaseStat(StatId statId);
    bool tryDecreaseStat(StatId statId);
    bool tryToggleOptionalSkill(const std::string &skillName);
    int currentBonusPool() const;
    int bonusPoolForState(const CreationState &state) const;
    Character buildCharacter() const;
    Character buildCharacterFromState(const CreationState &state) const;
    std::vector<Character> buildPartyCharacters() const;
    std::string selectedClassName() const;
    std::string classNameForState(const CreationState &state) const;
    std::vector<int> availableVoiceIdsForSelectedCandidate() const;
    std::vector<std::string> wrapTextToWidth(const std::string &fontName, const std::string &text, float maxWidth, float scale);
    const CharacterDollEntry *selectedCharacterEntry() const;
    const CharacterDollEntry *characterEntryForState(const CreationState &state) const;
    const CreationCandidate &selectedCandidate() const;
    const CreationCandidate &candidateForState(const CreationState &state) const;
    bool isGodLichState(const CreationState &state) const;
    bool isGodLichSelected() const;
    std::array<int, static_cast<size_t>(StatId::Count)> statsForRace(const std::string &raceName) const;
    void resetCurrentState(bool applyCandidateDefaults = false);
    void confirmCreation();
    void cancelCreation();
    Character buildVoicePreviewCharacter() const;
    void showCreationCompletionError();
    // The rules the creation popups read (a ruleset's skill texts, race card and skill matrix): a throwaway copy of the
    // chosen ruleset's rules, never given to the party the game starts with; Standard's for Standard.
    const GameRules &creationRules();
    // What the class line with the race can reach in the skill: the class table's caps, lifted where the game's
    // rules lift them (MAW's Lone Discipline in a solo run, a lone character's utility skills).
    CreationSkillReach ruledSkillReach(const std::string &className, uint32_t raceId, const std::string &skill);
    // The same for the party's numbers and the class table.
    CreationPartyCoverage ruledPartyCoverage(const std::vector<CreationPartyMember> &members);
    std::function<SkillMastery(const std::string &className, const std::string &skill)> ruledClassReach(
        uint32_t raceId);
    // The class/skill matrix of a character's class line with its race: the best cap of each skill, best first; a skill
    // that needs a promotion for it carries a "*".
    std::vector<std::pair<std::string, uint32_t>> creationSkillMatrixLines(const Character &character);
    std::optional<TexturePixelsBgra> buildCreationPreviewDollPixels(
        const CharacterDollEntry &entry,
        const CharacterDollTypeEntry *pDollType);

    GameAudioSystem *m_pGameAudioSystem = nullptr;
    const GameDataRepository *m_pGameData = nullptr;
    bool m_debugGodLichRoster = false;
    bool m_includeGodLichCandidate = false;
    bool m_allowIncompleteCharacterCreation = false;
    ContinueAction m_continueAction;
    ActivateRulesetAction m_activateRulesetAction;
    BackAction m_backAction;
    FlowStage m_stage = FlowStage::ContinentSelection;
    SelectedContinent m_selectedContinent = {};
    RulesetSelection m_ruleset;
    std::unique_ptr<MawRules> m_pCreationRules;
    RulesetSelection m_creationRulesSelection;
    // Standard first, then the installed ruleset packages.
    std::vector<RulesetDefinition> m_rulesets;
    // The chosen scenario layer's card captions, read when the scenario changes (the screen runs on the tables loaded
    // before the scenario's layer).
    AdventureScenario m_cardCaptionsScenario = AdventureScenario::Original;
    std::map<std::string, std::string> m_scenarioCardCaptions;
    // The options last chosen for each ruleset in this run, so switching rulesets back and forth keeps them.
    std::unordered_map<std::string, RulesetOptions> m_rulesetOptions;
    enum class RulesPage
    {
        Closed,
        Ruleset,
        Scenario,
        Doomfall,
    };
    RulesPage m_rulesPage = RulesPage::Closed;
    RulesetOptions m_rulesDraft;
    // The difficulty and progression chosen before a challenge mode forced others, restored when it no longer does.
    std::optional<RulesetDifficulty> m_unforcedDifficulty;
    std::optional<RulesetProgression> m_unforcedProgression;
    float m_rulesScroll = 0;
    float m_rulesContentHeight = 0;
    std::vector<CreationCandidate> m_candidates;
    std::vector<CreationState> m_partyStates;
    std::array<std::vector<std::string>, 8> m_pcNameColumns;
    CreationState m_state = {};
    size_t m_partySize = 1;
    // Offered while the party is one adventurer; a solo run and a Lone hero keep it one.
    AloneStyle m_aloneStyle = AloneStyle::OpenParty;
    size_t m_activePartySlot = 0;
    std::mt19937 m_nameRng;
    bool m_pcNamesLoaded = false;
    bool m_nameBackspaceHeld = false;
    float m_nameBackspaceRepeatTimer = 0.0f;
    std::string m_creationPreviewDollCacheKey;
    std::optional<TexturePixelsBgra> m_creationPreviewDollPixels;
    bool m_characterCreationInitialized = false;
    SheetPopup m_sheetPopup = SheetPopup::None;
    float m_popupScroll = 0;
    float m_popupContentHeight = 0;
    // The class picker's mastery table scrolls on its own.
    float m_tableScroll = 0;
    // The race card scrolls when a race has more rules than fit; a new race starts at the top.
    float m_raceCardScroll = 0;
    uint32_t m_raceCardRaceId = 0;
    float m_tableContentHeight = 0;
    // The portrait grid's filter: 0 everyone, 1 men, 2 women.
    int m_portraitFilter = 0;
    // The portrait picker's world filter: a world id (CharacterDollEntry::worldId), or empty for every world.
    // No value: every world; an empty id: the Custom group (portraits of no world's set).
    std::optional<std::string> m_portraitWorldFilter;
    uint32_t m_classPreviewId = 0;
    // The skill under the pointer and for how long, for the skill card.
    std::string m_hoverSkill;
    size_t m_hoverSkillSlot = 0;
    Rect m_hoverSkillAnchor;
    float m_hoverSkillSeconds = 0;
    float m_frameSeconds = 0;
    CreationHelp m_help;
    std::filesystem::path m_startsFolder;
    const std::vector<ContentModManifest> *m_pStartMods = nullptr;
    std::optional<ReadyPartyTable> m_readyPartyTable;
    // Indices into m_readyPartyTable, in the order they are shown.
    std::vector<size_t> m_readyParties;
    // The previewed party: a position in m_readyParties, and its heroes.
    size_t m_readySelection = 0;
    std::vector<std::vector<BuiltHero>> m_readyHeroes;
    std::vector<CreationState> m_unchangedParty;
    // Nobody has touched the screen yet, not even a ready-made party.
    bool m_partyFresh = false;
    std::vector<SavedStart> m_starts;
    // Of each start, found when the list is read.
    std::vector<StartProblem> m_startProblems;
    size_t m_startSelection = 0;
    float m_startsScroll = 0;
    // The start Change… takes through the continent screen, and the rules chosen before it.
    std::optional<SavedStart> m_comingStart;
    RulesetSelection m_rulesetBeforeChange;
    std::unordered_map<std::string, RulesetOptions> m_rulesetOptionsBeforeChange;
    StartDialog m_startDialog = StartDialog::None;
    std::string m_startName;
    // The party screen's "Saved." message, shown until something else is said.
    bool m_startSaved = false;
    bool m_escapePressed = false;
    bool m_returnPressed = false;
};

// The debug God Lich as party creation builds it (settings.ini [debug] new_game_god_lich and quick_god_lich).
Character buildDebugGodLichCharacter(const GameDataRepository &gameData);
}
