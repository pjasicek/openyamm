#pragma once

#include "game/app/GameSettings.h"
#include "engine/Localization.h"
#include "game/content/RulesetDefinition.h"
#include "game/rules/LootFilter.h"
#include "game/ui/MenuDesignScreen.h"

#include <filesystem>
#include <functional>

namespace OpenYAMM::Game
{
class GameAudioSystem;
class GameDataRepository;
class GameUpdater;

class MainMenuScreen : public MenuDesignScreen
{
  public:
    using Action = std::function<void()>;
    struct Actions
    {
        Action loadGame, saveGame, quit, resume, mainMenu;
        // Opens the New Game screen; false when the game's tables could not be loaded for it.
        std::function<bool()> newGame;
        // Development: starts the debug God Lich in a Standard game in New Sorpigal ([debug] quick_god_lich); false when
        // the game did not start.
        std::function<bool()> quickGodLich;
        // The Multiplayer screen (CoopMenuScreen): at once from the game menu; from the title menu once the game
        // that the title menu then continues or starts is running.
        Action multiplayer;
        std::function<bool(const std::filesystem::path &)> continueGame;
        std::function<bool(const GameSettings &, bool, std::string &)> applySettings;
        // Changes the options of the game in progress (the pause menu's Rules tab).
        std::function<bool(const RulesetOptions &, std::string &)> applyRuleset;
        // The title menu's Mods screen (ModsScreen).
        Action openMods;
        std::function<void(const std::string &, int)> applyModSetting;
        // The mods refused at this start, counted on the Mods button.
        size_t refusedModCount = 0;
        // The mods folder changed since this start: the Mods button is marked, and Continue, New Game, Load Game
        // and Multiplayer ask for a restart first (restartForMods) instead of playing with the mods of this start.
        bool modsRestartPending = false;
        Action restartForMods;
        // The player's sentence for why the content mods refused the last load; empty otherwise.
        std::function<std::string()> lastLoadRefusal;
    };
    // The ruleset of the game in progress; the pause menu of a game with a ruleset shows it in a Rules tab.
    struct ModOption
    {
        std::string key;
        std::string label;
        std::vector<std::string> values;
        int initial;
        int applied;
        int draft;
    };

    struct CurrentGame
    {
        RulesetSelection selection;
        RulesetDefinition definition;
        // The drops the loot filter saw this session, to try a preset on (ItemRules::recentLootDrops).
        std::deque<RecentLootDrop> recentLootDrops;
        // The party's adventurers and MM9 hirelings: a party of one may become a solo run (the Solo run row).
        size_t partySize = 0;
        size_t hirelingCount = 0;
        bool mutatorsLocked = false;
        DoomfallOptions mapDoomfall;
        std::vector<ModOption> modOptions;
    };
    MainMenuScreen(const Engine::AssetFileSystem &assets, const GameDataRepository &gameData, GameAudioSystem *pAudio,
                   const GameSettings &settings, Actions actions, std::string &settingsSection, bool paused = false,
                   std::string location = {}, std::string date = {}, GameUpdater *pUpdater = nullptr,
                   std::optional<CurrentGame> currentGame = std::nullopt);
    AppMode mode() const override;
    void prepareForFirstFrame();
    void onExit() override;
    void handleSdlEvent(const SDL_Event &event) override;
    bool capturesGamepadButtons() const override;

  private:
    struct Setting
    {
        std::string id, section, group, name, description, type, unit, depends;
        // A range that follows another until it is moved, with a Reset button to follow it again (the HUD groups).
        std::string follows;
        int minimum = 0, maximum = 100;
        std::vector<std::pair<std::string, std::string>> options;
    };
    struct Binding
    {
        KeyboardAction action;
        std::string id, name, group;
        // Where the key acts (catalog `context`, empty for play); keys of different contexts may be the same.
        std::string context;
    };
    struct Section
    {
        std::string id, name;
    };
    // An entry of the Credits screen (ui/menu/credits_entries.yml) in English; drawn translated, names as written.
    struct CreditsEntry
    {
        std::string heading, text, note, linkLabel, linkUrl;
        // Each person's name and role.
        std::vector<std::pair<std::string, std::string>> people;
    };
    enum class Page
    {
        Home,
        Settings,
        Credits
    };
    void drawScreen(float deltaSeconds) override;
    void drawHome();
    void drawSettings(float deltaSeconds);
    void drawMutators();
    // The credits, one entry under another in a scroll box (menu/credits.yml).
    void drawCredits();
    void loadCredits();
    // Draws text in a template of the credits scroll box, its top `top` design units into the content; returns the
    // text's height in design units.
    float drawCreditsText(const std::string &id, const std::string &text, float top);
    void drawKeyboard(const std::string &prefix, const Rect &viewport);
    void drawGamepadLayout(const Rect &viewport, GamepadStyle style);
    // The pad family whose button names the menu shows: the Button names setting being edited, else the pad's.
    GamepadStyle shownGamepadStyle() const;
    // The loot filter's window over Settings (MainMenuLootFilter.cpp, level_generation/ui/maw_loot_progress_20261025
    // view A): it edits the ruleset draft's filter, applied with the other settings.
    void drawLootFilter();
    void drawLootFilterRules();
    void loadCatalog();
    void editSetting(const Setting &setting, const std::string &value);
    void chooseSetting(const Setting &setting);
    size_t dirtyCount() const;
    // A row's value in the draft or as applied; the Rules tab's rows read the game's ruleset options.
    std::string settingValue(const Setting &setting, bool applied = false) const;
    bool settingEnabled(const Setting &setting) const;
    void leaveSettings();
    void applySettings(bool leaveAfter = false);
    void restoreDefaults();
    void captureBinding(KeyboardAction action);
    void acceptBinding(InputBinding binding);
    // Assigning a gamepad button: the pad's events while the dialog shows (Back held makes a second-layer binding).
    void captureGamepadBinding(KeyboardAction action);
    void handleGamepadCaptureEvent(const SDL_Event &event);
    void acceptGamepadBinding(GamepadBinding binding);
    void cancelGamepadCapture();
    void revertDisplay();
    // The main menu's update notice, question and progress (packaging/UPDATER_PLAN.md 10).
    void drawUpdates();
    // The Mods button's mark: a restart pending, else the count of refused mods.
    void drawModsMark();
    void drawUpdateSettings(const std::string &prefix);
    void askAboutUpdates();
    void setUpdateCheck(const std::string &mode);
    void offerUpdate();
    void followUpdate();
    Actions m_actions;
    const GameDataRepository &m_gameData;
    GameSettings m_committed;
    GameSettings m_draft;
    std::optional<CurrentGame> m_currentGame;
    RulesetOptions m_rulesetDraft;
    std::optional<DoomfallOptions> m_mutators;
    std::vector<Setting> m_settings;
    std::vector<Binding> m_bindings;
    std::vector<Section> m_sections;
    std::vector<CreditsEntry> m_credits;
    // The credits' height in design units as last drawn, which the scroll box needs before it draws them.
    float m_creditsHeight = 0;
    std::optional<std::filesystem::path> m_latestSave;
    bool m_hasLoadableSave = false;
    std::string m_latestSaveMap;
    std::string m_latestSaveLocation;
    std::optional<KeyboardAction> m_capture;
    // A modifier pressed while capturing: bound when released alone, passed over when a key follows (a mouse's side
    // button that sends a combination such as Ctrl+F9 binds F9).
    std::optional<SDL_Scancode> m_captureModifier;
    // The Keyboard tab shows and assigns the gamepad's bindings, as a list or (m_gamepadLayout) as a picture of the
    // pad, its plain buttons or (m_gamepadLayoutLayer) the second layer with Back held.
    bool m_gamepadBindings = false;
    bool m_gamepadLayout = false;
    bool m_gamepadLayoutLayer = false;
    // The binding being captured is a gamepad button.
    bool m_captureGamepad = false;
    // Back is down while capturing, and whether another button went down with it.
    bool m_captureBackHeld = false;
    bool m_captureBackUsed = false;
    bool m_captureLeftTriggerDown = false;
    bool m_captureRightTriggerDown = false;
    GamepadStyle m_captureGamepadStyle = GamepadStyle::Xbox;
    Page m_page = Page::Home;
    // Owned by the application so that reopening the menu returns to the last Settings section this session.
    std::string &m_section;
    std::string m_location, m_date, m_status, m_search;
    std::string m_bindingGroup = Engine::localize("All actions");
    bool m_paused = false;
    bool m_searchEditing = false;
    bool m_displayPreview = false;
    bool m_leaveAfterApply = false;
    bool m_suppressEscape = false;
    bool m_lootFilterOpen = false;
    // The loot filter window shows the Custom rules, editing this one (-1: "Everything else").
    bool m_lootFilterRules = false;
    int m_lootFilterRule = -1;
    float m_displaySeconds = 0;
    float m_scroll = 0;
    GameUpdater *m_pUpdater = nullptr;
    bool m_updatesStarted = false;
    bool m_followingUpdate = false;
    std::string m_updateRelease;
};
} // namespace OpenYAMM::Game
