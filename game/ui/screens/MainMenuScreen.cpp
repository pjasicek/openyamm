#include "game/ui/screens/MainMenuScreen.h"

#include "game/app/GamepadDevices.h"

#include "engine/Localization.h"
#include "engine/Utf8Text.h"
#include "game/app/GameUpdater.h"
#include "game/data/GameDataRepository.h"
#include "game/gameplay/GameplaySaveLoadUiSupport.h"
#include "game/ui/MenuSettingsModel.h"
#include "game/maps/SaveGame.h"

#include <yaml-cpp/yaml.h>
#include <algorithm>
#include <tuple>
#include <cmath>
#include <cstdlib>
#include <set>
#include <stdexcept>
#include <unordered_set>

namespace OpenYAMM::Game
{
namespace
{
std::string capitalized(const std::string &value)
{
    std::string result;
    bool upper = true;
    for (const unsigned char c : value)
    {
        if (c == '_' || c == '-')
        {
            upper = true;
            continue;
        }
        result += upper ? char(std::toupper(c)) : char(c);
        upper = false;
    }
    return result;
}
// The search compares the displayed (translated) names, so it lowers every letter, not only ASCII ones.
std::string lower(const std::string &value)
{
    return Engine::Utf8::lower(value);
}

// The catalog section whose rows are the ruleset options of the game in progress.
constexpr const char *GameSection = "game";
// The language list and the Language row draw each language's name in its own script, whatever the interface
// language's faces cover (tools/language_names_font.py).
constexpr const char *LanguageNamesFont = "menu_language_names";

std::string rulesetSettingValue(const RulesetOptions &options, const std::string &id)
{
    const auto flag = [](bool value) { return std::string(value ? "true" : "false"); };
    if (id == "ruleset_difficulty")
    {
        return std::string(rulesetDifficultyId(options.difficulty));
    }
    if (id == "ruleset_progression")
    {
        return std::string(rulesetProgressionId(options.progression));
    }
    if (id == "ruleset_challenge")
    {
        return std::string(rulesetChallengeModeId(options.challengeMode));
    }
    if (id == "ruleset_randomizer")
    {
        return flag(options.randomizer);
    }
    if (id == "ruleset_solo")
    {
        return flag(options.soloRun);
    }
    if (id == "ruleset_homing")
    {
        return flag(options.preferences.homingProjectiles);
    }
    if (id == "ruleset_friendly_fire")
    {
        return flag(options.preferences.friendlyFire);
    }
    if (id == "ruleset_disintegrate")
    {
        return flag(options.preferences.disintegration);
    }
    if (id == "ruleset_trainer_hints")
    {
        return flag(options.preferences.trainerHints);
    }
    if (id == "ruleset_bow")
    {
        // On: the bow shoots (the preference is stored the other way round, as MAW's disableBow).
        return flag(!options.preferences.bowDisabled);
    }
    if (id == "ruleset_loot_filter")
    {
        // The whole filter, so a changed kind, "stay on the ground" or a Custom rule counts as a change too.
        return rulesetLootFilterValue(options.preferences.lootFilter);
    }
    return {};
}

void setRulesetSettingValue(RulesetOptions &options, const std::string &id, const std::string &value)
{
    if (id == "ruleset_difficulty")
    {
        options.difficulty = parseRulesetDifficulty(value).value_or(options.difficulty);
    }
    else if (id == "ruleset_progression")
    {
        options.progression = parseRulesetProgression(value).value_or(options.progression);
    }
    else if (id == "ruleset_solo")
    {
        options.soloRun = value == "true";
    }
    else if (id == "ruleset_homing")
    {
        options.preferences.homingProjectiles = value == "true";
    }
    else if (id == "ruleset_friendly_fire")
    {
        options.preferences.friendlyFire = value == "true";
    }
    else if (id == "ruleset_disintegrate")
    {
        options.preferences.disintegration = value == "true";
    }
    else if (id == "ruleset_trainer_hints")
    {
        options.preferences.trainerHints = value == "true";
    }
    else if (id == "ruleset_bow")
    {
        options.preferences.bowDisabled = value != "true";
    }
    else if (id == "ruleset_loot_filter")
    {
        // A preset id, or a preset filter as rulesetSettingValue writes it (Custom rules are made in the window).
        const size_t separator = value.find(':');
        const std::optional<RulesetLootFilterPreset> preset = parseRulesetLootFilterPreset(value.substr(0, separator));
        if (preset)
        {
            options.preferences.lootFilter =
                rulesetLootFilterWithPreset(*preset, options.preferences.lootFilter.leaveOnGround,
                    options.preferences.lootFilter.keepSkillBonuses);
            const size_t second = separator == std::string::npos ? std::string::npos : value.find(':', separator + 1);
            if (second != std::string::npos)
            {
                options.preferences.lootFilter.goldKinds =
                    uint8_t(std::strtoul(value.substr(separator + 1, second - separator - 1).c_str(), nullptr, 10)
                            & ((1u << RulesetLootKindCount) - 1));
                const std::string fate = value.substr(second + 1);
                options.preferences.lootFilter.leaveOnGround = fate.starts_with("ground");
                options.preferences.lootFilter.keepSkillBonuses = fate.ends_with(":skills");
            }
        }
    }
}
std::string fixedGamepadControlsText(GamepadStyle style, bool swapAb)
{
    const auto name = [style, swapAb](GamepadButton button)
    {
        return gamepadButtonDisplayName(button, style, swapAb);
    };
    return Engine::tr("The left stick walks, the right stick looks around, {start} opens and closes "
                      "the menu.\nOn screens the right stick or the D-pad moves the pointer: {a} clicks, "
                      "{x} right-clicks, {b} closes.",
                      {{"start", name(GamepadButton::Start)},
                       {"a", name(GamepadButton::A)},
                       {"x", name(GamepadButton::X)},
                       {"b", name(GamepadButton::B)}});
}
} // namespace

MainMenuScreen::MainMenuScreen(const Engine::AssetFileSystem &assets, const GameDataRepository &gameData,
                               GameAudioSystem *pAudio, const GameSettings &settings, Actions actions,
                               std::string &settingsSection, bool paused, std::string location, std::string date,
                               GameUpdater *pUpdater, std::optional<CurrentGame> currentGame)
    : MenuDesignScreen(assets, paused, pAudio), m_actions(std::move(actions)), m_gameData(gameData),
      m_committed(settings), m_draft(settings), m_currentGame(std::move(currentGame)), m_section(settingsSection),
      m_location(std::move(location)), m_date(std::move(date)), m_paused(paused),
      m_pUpdater(paused ? nullptr : pUpdater)
{
    if (m_currentGame)
    {
        m_rulesetDraft = m_currentGame->selection.options;
    }
    // A section left open in another game may not exist in this one.
    if (m_section == GameSection && !m_currentGame)
    {
        m_section = "gameplay";
    }
    if (!paused)
    {
        m_latestSave = mostRecentSave("saves", m_latestSaveMap, m_hasLoadableSave);
    }
}

AppMode MainMenuScreen::mode() const
{
    return m_paused ? AppMode::PauseMenu : AppMode::MainMenu;
}

void MainMenuScreen::prepareForFirstFrame()
{
    loadDesign(m_paused ? "gameplay/menu" : "menu/main_menu");
}

void MainMenuScreen::onExit()
{
    if (m_displayPreview)
    {
        revertDisplay();
    }
}

void MainMenuScreen::loadCatalog()
{
    if (!m_settings.empty())
    {
        return;
    }
    const std::optional<std::string> text = assetFileSystem().readTextFile("ui/menu/settings_catalog.yml");
    if (!text)
    {
        throw std::runtime_error("Missing menu settings catalog");
    }
    const YAML::Node catalog = YAML::Load(*text);
    const bool hasRulesTab = m_currentGame.has_value();
    for (const YAML::Node &item : catalog["sections"])
    {
        if ((item["updater_only"].as<bool>(false) && m_pUpdater == nullptr)
            || (item["game_only"].as<bool>(false) && !hasRulesTab))
        {
            continue;
        }
        m_sections.push_back({item["id"].as<std::string>(), Engine::localize(item["name"].as<std::string>())});
    }
    for (const YAML::Node &item : catalog["settings"])
    {
        Setting setting;
        setting.id = item["id"].as<std::string>();
        setting.section = item["section"].as<std::string>();
        setting.group = item["group"].as<std::string>();
        // Names, descriptions and choices show in the interface language; ids, values and groups stay English.
        setting.name = Engine::localize(item["name"].as<std::string>());
        setting.description = Engine::localize(item["desc"].as<std::string>());
        if (hasRulesTab && !m_currentGame->selection.isStandard() && item["ruleset_desc"])
        {
            setting.description = Engine::localize(item["ruleset_desc"].as<std::string>());
        }
        setting.type = item["type"].as<std::string>();
        setting.unit = Engine::localize(item["unit"].as<std::string>(""));
        setting.depends = item["depends"].as<std::string>("");
        setting.follows = item["follows"].as<std::string>("");
        setting.minimum = item["min"].as<int>(0);
        setting.maximum = item["max"].as<int>(100);
        if (item["options"])
        {
            for (const YAML::Node &option : item["options"])
            {
                setting.options.emplace_back(option[0].as<std::string>(),
                                             Engine::localize(option[1].as<std::string>()));
            }
        }
        // An action row stores no setting; drawUpdateSettings draws the only one, update_now.
        if (setting.type == "action")
        {
            continue;
        }
        // English and the pseudo-language come from the catalog, the rest from the installed language packs. The
        // pseudo-language is a testing aid (`--set gameplay.language=qps`): listed only while it is the language.
        if (setting.id == "language")
        {
            if (Engine::activeLanguageId() != Engine::PseudoLanguageId)
            {
                std::erase_if(setting.options,
                              [](const auto &option) { return option.first == Engine::PseudoLanguageId; });
            }
            for (const Engine::LanguagePack &pack : Engine::findLanguagePacks(assetFileSystem()))
            {
                // A release language whose voices and videos are not downloaded yet: the next start fetches them.
                const uint64_t download = assetFileSystem().missingLanguagePackBytes(pack.id);
                setting.options.emplace_back(pack.id, download == 0 ? pack.name
                    : Engine::tr("{language} (download {size} MB)",
                                 {{"language", pack.name}, {"size", (download + 1024 * 1024 - 1) / (1024 * 1024)}}));
            }
        }
        if (setting.section == GameSection)
        {
            if (!hasRulesTab || (m_currentGame->selection.isStandard()
                    && setting.id != "ruleset_name" && setting.id != "ruleset_friendly_fire"))
            {
                continue;
            }
            // The choices are the ruleset's own.
            const RulesetDefinition &definition = m_currentGame->definition;
            const auto offered = [&](const std::string &value)
            {
                if (setting.id == "ruleset_difficulty")
                {
                    const std::optional<RulesetDifficulty> difficulty = parseRulesetDifficulty(value);
                    return difficulty && std::find(definition.choices.difficulties.begin(),
                                                   definition.choices.difficulties.end(),
                                                   *difficulty) != definition.choices.difficulties.end();
                }
                if (setting.id == "ruleset_progression")
                {
                    const std::optional<RulesetProgression> progression = parseRulesetProgression(value);
                    return progression && std::find(definition.choices.progressions.begin(),
                                                    definition.choices.progressions.end(),
                                                    *progression) != definition.choices.progressions.end();
                }
                return true;
            };
            std::erase_if(setting.options, [&](const auto &option) { return !offered(option.first); });
            if (setting.id == "ruleset_name")
            {
                setting.options = {{m_currentGame->selection.id, definition.name}};
            }
            if ((setting.id == "ruleset_progression" && definition.choices.progressions.empty())
                || (setting.id == "ruleset_randomizer" && !definition.choices.randomizer)
                // Disintegration happens only in Road to Insanity and Beyond Madness.
                || (setting.id == "ruleset_disintegrate"
                    && m_currentGame->selection.options.challengeMode != RulesetChallengeMode::RoadToInsanity
                    && m_currentGame->selection.options.challengeMode != RulesetChallengeMode::BeyondMadness)
                || (setting.id.starts_with("ruleset_") && setting.group == "Preferences"
                    && !definition.choices.preferences && !definition.isStandard()))
            {
                continue;
            }
            m_settings.push_back(std::move(setting));
            continue;
        }
        menuSettingValue(m_draft, setting.id); // An unknown catalog field is an installation error.
        // Settings of the self-updater only exist where the game updates itself.
        if (item["updater_only"].as<bool>(false) && m_pUpdater == nullptr)
        {
            continue;
        }
        // A setting only one ruleset uses is left out of the pause menu of another ruleset's game; the main menu lists
        // it for all rulesets.
        const std::string gameRuleset = item["game_ruleset"].as<std::string>("");
        if (!gameRuleset.empty() && m_paused
            && (m_currentGame ? m_currentGame->selection.id : std::string(StandardRulesetId)) != gameRuleset)
        {
            continue;
        }
#if defined(__ANDROID__)
        if (item["desktop_only"].as<bool>(false))
        {
            continue;
        }
#endif
        m_settings.push_back(std::move(setting));
    }
    for (const YAML::Node &item : catalog["bindings"])
    {
        const std::string id = item["id"].as<std::string>();
        // A ruleset's keys are listed only in the pause menu of a game with that ruleset.
        const std::string ruleset = item["ruleset"].as<std::string>("");
        const bool listed = ruleset.empty() || (m_currentGame && m_currentGame->selection.id == ruleset);
        bool found = false;
        for (const KeyboardBindingDefinition &definition : keyboardBindingDefinitions())
        {
            if (definition.implemented && definition.iniKey == id)
            {
                if (listed)
                {
                    m_bindings.push_back({definition.action, id, Engine::localize(item["name"].as<std::string>()),
                                          Engine::localize(item["group"].as<std::string>()),
                                          item["context"].as<std::string>("")});
                }
                found = true;
            }
        }
        if (!found)
        {
            throw std::runtime_error("Unknown menu binding: " + id);
        }
    }
}

void MainMenuScreen::drawScreen(float deltaSeconds)
{
    if (m_page == Page::Home)
    {
        drawHome();
    }
    else if (m_page == Page::Settings)
    {
        drawSettings(deltaSeconds);
    }
    else
    {
        drawCredits();
    }
    drawConfirmation();
    m_suppressEscape = false;
}

void MainMenuScreen::loadCredits()
{
    if (!m_credits.empty())
    {
        return;
    }
    const std::optional<std::string> text = assetFileSystem().readTextFile("ui/menu/credits_entries.yml");
    if (!text)
    {
        throw std::runtime_error("Missing menu credits");
    }
    const YAML::Node credits = YAML::Load(*text);
    for (const YAML::Node &item : credits["entries"])
    {
        CreditsEntry entry;
        entry.heading = item["heading"].as<std::string>();
        entry.text = item["text"].as<std::string>("");
        entry.note = item["note"].as<std::string>("");
        for (const YAML::Node &person : item["people"])
        {
            entry.people.emplace_back(person["name"].as<std::string>(), person["role"].as<std::string>());
        }
        if (const YAML::Node link = item["link"])
        {
            entry.linkLabel = link["label"].as<std::string>();
            entry.linkUrl = link["url"].as<std::string>();
        }
        m_credits.push_back(std::move(entry));
    }
}

void MainMenuScreen::drawCredits()
{
    // The wheel's and the arrow keys' step, and the space between two people's rows, in design units.
    constexpr float LineStep = 33;
    constexpr float RowGap = 4;
    // The size button() sets a quiet button's label in, and the room each of the button's ends takes beside it.
    constexpr float LinkLabelSize = 13.8667f;
    constexpr float LinkEnd = 18;
    loadDesign("menu/credits");
    beginDesign("Credits");
    drawDesign();
    loadCredits();
    const float unit = designScale();
    const Rect viewport = designRect("CreditsScrollViewport");
    // The screen is one scroll box: the wheel (a gamepad's left stick) scrolls it wherever the pointer is, and the
    // arrow, page, Home and End keys move it.
    if (!modalOpen())
    {
        if (!pointerInside(viewport))
        {
            m_scroll -= mouseWheelDelta() * LineStep;
        }
        const float page = viewport.height / unit - LineStep;
        m_scroll += LineStep * float(int(keyPressed(SDL_SCANCODE_DOWN)) - int(keyPressed(SDL_SCANCODE_UP)));
        m_scroll += page * float(int(keyPressed(SDL_SCANCODE_PAGEDOWN)) - int(keyPressed(SDL_SCANCODE_PAGEUP)));
        if (keyPressed(SDL_SCANCODE_HOME))
        {
            m_scroll = 0;
        }
        if (keyPressed(SDL_SCANCODE_END))
        {
            m_scroll = m_creditsHeight;
        }
    }
    scrollViewport(viewport, m_creditsHeight, m_scroll, LineStep);
    setDesignClip(viewport);
    // A template's offset_y is the space above it.
    const auto gap = [this](const char *pId) { return m_designLayouts.findElement(pId)->gapY; };
    float y = 0;
    for (size_t index = 0; index < m_credits.size(); ++index)
    {
        const CreditsEntry &entry = m_credits[index];
        y += index == 0 ? 0 : gap("CreditsEntryHeading");
        y += drawCreditsText("CreditsEntryHeading", Engine::localize(entry.heading), y);
        if (!entry.text.empty())
        {
            y += gap("CreditsEntryText");
            y += drawCreditsText("CreditsEntryText", Engine::localize(entry.text), y);
        }
        for (size_t row = 0; row < entry.people.size(); ++row)
        {
            y += row == 0 ? gap("CreditsEntryName") : RowGap;
            const float nameHeight = drawCreditsText("CreditsEntryName", entry.people[row].first, y);
            const float roleHeight =
                drawCreditsText("CreditsEntryRole", Engine::localize(entry.people[row].second), y);
            y += std::max(nameHeight, roleHeight);
        }
        if (!entry.note.empty())
        {
            y += gap("CreditsEntryNote");
            y += drawCreditsText("CreditsEntryNote", Engine::localize(entry.note), y);
        }
        if (!entry.linkUrl.empty())
        {
            y += gap("CreditsEntryLink");
            const std::string label = Engine::localize(entry.linkLabel);
            const float labelWidth =
                measureTextWidth("fondamento", label, unit * LinkLabelSize / std::max(1, fontHeight("fondamento")));
            Rect rect = designRect("CreditsEntryLink");
            rect.y = viewport.y + (y - m_scroll) * unit;
            rect.width = std::clamp(labelWidth + 2 * LinkEnd * unit, rect.width, designRect("CreditsEntryText").width);
            if (button("credits-link-" + std::to_string(index), rect, label, "button_quiet"))
            {
                SDL_OpenURL(entry.linkUrl.c_str());
            }
            y += rect.height / unit;
        }
    }
    // Room under the last entry for the frame of a link.
    m_creditsHeight = y + 6;
    setDesignClip(std::nullopt);
    if (action("CreditsBackButton") || (!modalOpen() && keyPressed(SDL_SCANCODE_ESCAPE)))
    {
        m_page = Page::Home;
    }
}

float MainMenuScreen::drawCreditsText(const std::string &id, const std::string &text, float top)
{
    const UiLayoutManager::LayoutElement *pElement = m_designLayouts.findElement(id);
    const float size = fontHeight(pElement->fontName) * pElement->textScale;
    Rect rect = designRect(id);
    rect.y = designRect("CreditsScrollViewport").y + (top - m_scroll) * designScale();
    rect.height = textBlockHeight(text, pElement->fontName, size, rect.width);
    textInRect(rect, text, pElement->fontName, size, pElement->textColorAbgr);
    return rect.height / designScale();
}

void MainMenuScreen::drawHome()
{
    loadDesign(m_paused ? "gameplay/menu" : "menu/main_menu");
    beginDesign(m_paused ? "Menu" : "MainMenu");

    if (!m_paused)
    {
        // The title panel is taller than its art (the Mods row): only the plain middle grows, so the corner
        // ornaments (the art's top and bottom quarters) keep their shape.
        stretchDesignElementBand("MainMenuActionPanel", 0.25f, 0.75f);
    }

    drawDesign();
    const auto settings = [this]()
    {
        loadCatalog();
        m_page = Page::Settings;
        m_scroll = 0;
    };
    // A table that fails to load stops New Game: say so, where the button would only seem dead.
    const auto startNewGame = [this]()
    {
        if (!m_actions.newGame())
        {
            confirm(Engine::tr("The game's tables could not be loaded"),
                    Engine::tr("The game's log file, openyamm.log, says why."), {Engine::tr("OK")}, [](int) {});
        }
    };
    const auto newGame = [this, startNewGame]()
    {
        if (m_paused)
        {
            confirm(Engine::tr("Start a New Adventure?"),
                    Engine::tr("Unsaved progress in this adventure will be lost."),
                    {Engine::tr("Cancel"), Engine::tr("New Game")},
                    [startNewGame](int choice)
                    {
                        if (choice == 1)
                        {
                            startNewGame();
                        }
                    });
        }
        else
        {
            startNewGame();
        }
    };
    const auto quit = [this]()
    {
        confirm(Engine::tr("Leave OpenYAMM?"),
                m_paused ? Engine::tr("Unsaved progress will be lost. Return to your desktop?")
                         : Engine::tr("Return to your desktop?"),
                {Engine::tr("Cancel"), Engine::tr("Quit")},
                [this](int choice)
                {
                    if (choice == 1)
                    {
                        m_actions.quit();
                    }
                });
    };
    if (m_paused)
    {
        label("MenuTitle", m_location);
        label("MenuWorldAndDate", m_date);
        if (action("MenuButtonReturn") || (!modalOpen() && keyPressed(SDL_SCANCODE_ESCAPE)))
        {
            m_actions.resume();
            return;
        }
        if (action("MenuButtonSaveGame"))
        {
            m_actions.saveGame();
        }
        if (action("MenuButtonLoadGame"))
        {
            m_actions.loadGame();
        }
        if (action("MenuButtonMultiplayer") && m_actions.multiplayer)
        {
            m_actions.multiplayer();
            return;
        }
        if (action("MenuButtonSettings"))
        {
            settings();
        }
        if (action("MenuButtonNewGame"))
        {
            newGame();
        }
        if (action("MenuButtonMainMenu"))
        {
            confirm(Engine::tr("Return to Main Menu?"), Engine::tr("Unsaved progress in this adventure will be lost."),
                    {Engine::tr("Cancel"), Engine::tr("Main Menu")},
                    [this](int choice)
                    {
                        if (choice == 1)
                        {
                            m_actions.mainMenu();
                        }
                    });
        }
        if (action("MenuButtonQuit"))
        {
            quit();
        }
    }
    else
    {
        if (m_latestSave && m_latestSaveLocation.empty() && m_gameData.isBound())
        {
            m_latestSaveLocation = resolveSaveLocationName(m_gameData.mapEntries(), m_latestSaveMap);
        }
        label("MainMenuContinueInfo",
              m_latestSave ? m_latestSaveLocation : Engine::tr("Your adventure begins here"));
        // Mods changed since this start take effect at the next: a game is not started with the old ones unasked.
        const auto unlessModsChanged = [this](std::function<void()> start)
        {
            if (!m_actions.modsRestartPending)
            {
                start();
                return;
            }

            confirm(Engine::tr("Mods changed. Restart now?"),
                Engine::tr("The mods you turned on, off or moved take effect when the game starts again."),
                {Engine::tr("Cancel"), Engine::tr("Restart")},
                [this](int choice)
                {
                    if (choice == 1 && m_actions.restartForMods)
                    {
                        m_actions.restartForMods();
                    }
                });
        };
        const auto continueLatest = [this]()
        {
            if (!m_actions.continueGame(*m_latestSave))
            {
                const std::string refusal = m_actions.lastLoadRefusal ? m_actions.lastLoadRefusal() : std::string();
                m_status = refusal.empty() ? Engine::tr("The saved adventure could not be loaded.") : refusal;
            }
        };
        if (action("MainMenuContinueButton", m_latestSave.has_value()))
        {
            unlessModsChanged(continueLatest);
        }
        if (action("MainMenuNewGameButton"))
        {
            unlessModsChanged(newGame);
        }
        if (action("MainMenuLoadGameButton", m_hasLoadableSave))
        {
            unlessModsChanged([this]() { m_actions.loadGame(); });
        }
        if (action("MainMenuMultiplayerButton") && m_actions.multiplayer)
        {
            // Hosting and joining are done with a game in progress: the latest adventure, or a new one, and the
            // Multiplayer screen opens when it runs.
            unlessModsChanged([this, newGame, continueLatest]()
                {
                    m_actions.multiplayer();

                    if (!m_latestSave)
                    {
                        newGame();
                    }
                    else
                    {
                        continueLatest();
                    }
                });
        }
        if (m_actions.openMods && action("MainMenuModsButton"))
        {
            m_actions.openMods();
        }
        drawModsMark();
        if (action("MainMenuSettingsButton"))
        {
            settings();
        }
        if (action("MainMenuCreditsButton"))
        {
            m_page = Page::Credits;
            m_scroll = 0;
        }
        if (action("MainMenuQuitButton"))
        {
            quit();
        }
        if (m_committed.quickGodLich && m_actions.quickGodLich && action("MainMenuQuickGodLichButton")
            && !m_actions.quickGodLich())
        {
            m_status = Engine::tr("The game's log file, openyamm.log, says why.");
        }
        drawUpdates();
    }
    if (!m_status.empty())
    {
        const Rect status = m_paused ? canvasRect(310, 416, 420, 35) : canvasRect(563.2f, 450, 231.4667f, 28);
        textInRect(status, m_status, "menu_lucida", 11);
    }
}

void MainMenuScreen::drawModsMark()
{
    if (!m_actions.openMods || (!m_actions.modsRestartPending && m_actions.refusedModCount == 0))
    {
        return;
    }

    const Rect button = designRect("MainMenuModsButton");
    const float unit = designScale();
    const float size = 13.0f * unit;
    const Rect mark = {button.x + button.width - size - 9 * unit, button.y + (button.height - size) / 2, size, size};
    drawSolidRect(mark, 0xd01a2a2cu);

    if (m_actions.modsRestartPending)
    {
        // Gold: changes wait for a restart.
        outline(mark, 0xff60a6c9u);
        drawTextureColor("hud_x2/menus/omenu_glyph_spark.png",
            {mark.x + 2 * unit, mark.y + 2 * unit, size - 4 * unit, size - 4 * unit}, 0xffa0e1ffu);
    }
    else
    {
        // Red: mods this start refused.
        outline(mark, 0xff495a8du);
        textInRect({mark.x, mark.y + 0.5f * unit, mark.width, mark.height},
            std::to_string(std::min<size_t>(m_actions.refusedModCount, 99)), "menu_lucida", 8.5f, 0xff829ae3u, true);
    }
}

void MainMenuScreen::drawUpdates()
{
    if (m_pUpdater == nullptr)
    {
        return;
    }

    textInRect(canvasRect(14, 456, 260, 16), "OpenYAMM " + m_pUpdater->installedVersion(), "menu_lucida", 9,
               0xff9fb6c4u);

    if (!m_updatesStarted)
    {
        m_updatesStarted = true;

        if (const std::optional<std::string> failed = m_pUpdater->takeRollbackNotice())
        {
            confirm(Engine::tr("Update Undone"),
                    Engine::tr("OpenYAMM {failed} did not start, so OpenYAMM {installed} was restored. Your saves "
                               "are unchanged.",
                               {{"failed", *failed}, {"installed", m_pUpdater->installedVersion()}}),
                    {Engine::tr("OK")}, [](int) {});
        }
        else if (m_committed.keepModifiedPacks)
        {
            // Updates are off and would replace the packs the player changed; Check Now says so (GameUpdater).
        }
        else if (m_committed.updateCheck == "ask")
        {
            askAboutUpdates();
        }
        else if (m_committed.updateCheck == "auto" && m_pUpdater->status().state == Engine::UpdateState::Idle)
        {
            m_pUpdater->check();
        }
    }

    const Engine::UpdateStatus status = m_pUpdater->status();

    if (m_followingUpdate)
    {
        followUpdate();
        return;
    }

    if (status.state == Engine::UpdateState::Available)
    {
        m_updateRelease = status.release;
    }

    std::string text;

    if (status.state == Engine::UpdateState::Ready)
    {
        text = Engine::tr("Restart to play OpenYAMM {release}", {{"release", status.release}});
    }
    else if (status.state == Engine::UpdateState::Available
             || (status.state == Engine::UpdateState::Failed && !m_updateRelease.empty()))
    {
        text = Engine::tr("Update to OpenYAMM {release} ({megabytes} MB)", {{"release", m_updateRelease},
            {"megabytes", int64_t((status.totalBytes + 999999) / 1000000)}});
    }

    if (!text.empty() && button("update", canvasRect(14, 430, 250, 22), text, "button_quiet") && !modalOpen())
    {
        offerUpdate();
    }
}

void MainMenuScreen::drawUpdateSettings(const std::string &prefix)
{
    // The Updates tab's version row: the installed version, the update status and one button that checks again or,
    // in the main menu, installs what a check found. From the pause menu it only checks: on Android an update closes
    // the game, and the unsaved game with it.
    if (m_followingUpdate)
    {
        followUpdate();
    }

    const Engine::UpdateStatus status = m_pUpdater->status();
    const int64_t megabytes = int64_t((status.totalBytes + 999999) / 1000000);
    std::string text =
        Engine::tr("Check Now looks for a new version on jasicek.net. Nothing downloads without asking.");
    std::string buttonText = Engine::tr("Check Now");
    bool enabled = true;
    bool install = false;

    if (status.state == Engine::UpdateState::Checking)
    {
        text = Engine::tr("Looking for a new version on jasicek.net...");
        buttonText = Engine::tr("Checking...");
        enabled = false;
    }
    else if (status.state == Engine::UpdateState::UpToDate)
    {
        text = Engine::tr("This is the newest version.");
    }
    else if (status.state == Engine::UpdateState::Failed)
    {
        text = Engine::tr("The last check failed: {reason}", {{"reason", status.message}});
    }
    else if (status.state == Engine::UpdateState::Available)
    {
        m_updateRelease = status.release;
        text = m_paused ? Engine::tr("OpenYAMM {release} is available ({megabytes} MB). Update it from the main menu.",
                                     {{"release", status.release}, {"megabytes", megabytes}})
                        : Engine::tr("OpenYAMM {release} is available ({megabytes} MB).",
                                     {{"release", status.release}, {"megabytes", megabytes}});
        buttonText = m_paused ? Engine::tr("Check Now") : Engine::tr("Update");
        install = !m_paused;
    }
    else if (status.state == Engine::UpdateState::Downloading)
    {
        text = Engine::tr("Downloading OpenYAMM {release}: {done} of {megabytes} MB.",
                          {{"release", m_updateRelease}, {"done", int64_t(status.doneBytes / 1000000)},
                           {"megabytes", megabytes}});
        buttonText = Engine::tr("Downloading...");
        enabled = false;
    }
    else if (status.state == Engine::UpdateState::Ready)
    {
        text = m_paused ? Engine::tr("OpenYAMM {release} is downloaded. Restart from the main menu to play it.",
                                     {{"release", status.release}})
                        : Engine::tr("OpenYAMM {release} is downloaded. Restart to play it.",
                                     {{"release", status.release}});
        buttonText = Engine::tr("Restart");
        enabled = !m_paused;
        install = !m_paused;
    }

    const std::string id = prefix + "UpdateNow";
    label(id + "Label", Engine::tr("Installed: OpenYAMM {version}", {{"version", m_pUpdater->installedVersion()}}), 0,
          -m_scroll);
    label(id + "Description", text, 0, -m_scroll);
    Rect rect = designRect(id + "Control");
    rect.y -= m_scroll * designScale();

    if (button("update-now", rect, buttonText, "button_small", enabled) && !modalOpen())
    {
        if (install)
        {
            offerUpdate();
        }
        else
        {
            m_pUpdater->check();
        }
    }
}

void MainMenuScreen::askAboutUpdates()
{
    confirm(Engine::tr("Check for Updates?"),
            Engine::tr("OpenYAMM can look for a new version on jasicek.net when it starts. Nothing is downloaded "
                       "without asking."),
            {Engine::tr("Never"), Engine::tr("At start")},
            [this](int choice)
            {
                if (choice < 0)
                {
                    return;
                }
                setUpdateCheck(choice == 1 ? "auto" : "off");
                if (choice == 1)
                {
                    m_pUpdater->check();
                }
            });
}

void MainMenuScreen::setUpdateCheck(const std::string &mode)
{
    GameSettings settings = m_committed;
    settings.updateCheck = mode;
    std::string error;
    if (m_actions.applySettings(settings, true, error))
    {
        m_committed.updateCheck = mode;
        m_draft.updateCheck = mode;
    }
}

void MainMenuScreen::offerUpdate()
{
    const Engine::UpdateStatus status = m_pUpdater->status();

    if (status.state == Engine::UpdateState::Ready)
    {
        followUpdate();
        return;
    }

    const int64_t megabytes = int64_t((status.totalBytes + 999999) / 1000000);
    const std::string body = m_pUpdater->updatesInGame()
        ? Engine::tr("Downloads {megabytes} MB. Your saves and settings stay as they are.", {{"megabytes", megabytes}})
        : Engine::tr("Downloads {megabytes} MB in the update screen. Your saves and settings stay as they are.",
                     {{"megabytes", megabytes}});
    const bool hasNotesPage = !status.notesUrl.empty();
    std::vector<std::string> choices = {Engine::tr("Later"), Engine::tr("Update")};

    if (hasNotesPage)
    {
        choices.insert(choices.begin() + 1, Engine::tr("Release Notes"));
    }

    confirm(Engine::tr("Update to OpenYAMM {release}?", {{"release", m_updateRelease}}), body, choices,
            [this, hasNotesPage, url = status.notesUrl](int choice)
            {
                if (hasNotesPage && choice == 1)
                {
                    SDL_OpenURL(url.c_str());
                    return;
                }
                if (choice != (hasNotesPage ? 2 : 1))
                {
                    return;
                }
                m_pUpdater->startUpdate();
                if (!m_pUpdater->updatesInGame())
                {
                    // The Android update screen takes over; the game starts again from it.
                    m_actions.quit();
                    return;
                }
                m_followingUpdate = true;
                confirm(Engine::tr("Updating OpenYAMM"), Engine::tr("Starting the download..."), {Engine::tr("Cancel")},
                        [this](int)
                        {
                            m_pUpdater->cancel();
                            m_followingUpdate = false;
                        });
            });
    // The signed manifest's notes (the release tag's message), whole: the box scrolls when they are long.
    setModalNotes(status.notes);
}

void MainMenuScreen::followUpdate()
{
    const Engine::UpdateStatus status = m_pUpdater->status();

    // Until the worker reports its first progress, the update is still Available.
    if (status.state == Engine::UpdateState::Downloading || status.state == Engine::UpdateState::Available)
    {
        setModalBody(status.state == Engine::UpdateState::Available
                         ? Engine::tr("Starting the download...")
                         : status.message + "\n"
                             + Engine::tr("{done} of {megabytes} MB", {{"done", int64_t(status.doneBytes / 1000000)},
                                 {"megabytes", int64_t((status.totalBytes + 999999) / 1000000)}}));
        return;
    }

    if (m_followingUpdate)
    {
        closeConfirmation();
        m_followingUpdate = false;
    }

    if (status.state == Engine::UpdateState::Failed)
    {
        confirm(Engine::tr("Update Failed"), status.message, {Engine::tr("OK")}, [](int) {});
        return;
    }

    if (status.state == Engine::UpdateState::Ready)
    {
        confirm(Engine::tr("OpenYAMM {release} Is Ready", {{"release", status.release}}),
                Engine::tr("Restart now to play the new version."),
                {Engine::tr("Later"), Engine::tr("Restart Now")},
                [this](int choice)
                {
                    if (choice != 1)
                    {
                        return;
                    }
                    std::string error;
                    if (m_pUpdater->restartIntoUpdate(error))
                    {
                        m_actions.quit();
                    }
                    else
                    {
                        confirm(Engine::tr("Update Failed"), error, {Engine::tr("OK")}, [](int) {});
                    }
                });
    }
}

size_t MainMenuScreen::dirtyCount() const
{
    size_t count = m_currentGame && m_rulesetDraft.doomfall != m_currentGame->selection.options.doomfall ? 1 : 0;
    if (m_currentGame)
    {
        for (const ModOption &option : m_currentGame->modOptions)
        {
            count += option.applied != option.draft;
        }
    }
    for (const Setting &setting : m_settings)
    {
        // A HUD group that starts or stops following the HUD size may keep its number.
        if (settingValue(setting) != settingValue(setting, true)
            || (!setting.follows.empty()
                && menuSettingFollowsGlobal(m_draft, setting.id) != menuSettingFollowsGlobal(m_committed, setting.id)))
        {
            ++count;
        }
    }
    for (const Binding &binding : m_bindings)
    {
        if (!sameMenuBinding(m_draft.keyboard.binding(binding.action), m_committed.keyboard.binding(binding.action)))
        {
            ++count;
        }
        if (m_draft.gamepad.binding(binding.action) != m_committed.gamepad.binding(binding.action))
        {
            ++count;
        }
    }
    // Restoring values that already equal their defaults still releases them from the player's file.
    if (count == 0 && m_draft.fileState.storedKeys != m_committed.fileState.storedKeys)
    {
        ++count;
    }
    return count;
}

std::string MainMenuScreen::settingValue(const Setting &setting, bool applied) const
{
    if (setting.section != GameSection)
    {
        return menuSettingValue(applied ? m_committed : m_draft, setting.id);
    }
    if (setting.id == "ruleset_name")
    {
        return m_currentGame->selection.id;
    }
    return rulesetSettingValue(applied ? m_currentGame->selection.options : m_rulesetDraft, setting.id);
}

bool MainMenuScreen::settingEnabled(const Setting &setting) const
{
    if (setting.section != GameSection)
    {
        return (setting.depends.empty() || menuSettingValue(m_draft, setting.depends) == "true")
            && !(setting.id == "resolution" && m_draft.windowMode == WindowMode::WindowedFullscreen);
    }
    const RulesetOptions &applied = m_currentGame->selection.options;
    if (setting.id == "ruleset_difficulty")
    {
        // Nightmare and the challenge modes keep their difficulty.
        return !applied.difficultyLocked() && setting.options.size() > 1;
    }
    if (setting.id == "ruleset_progression")
    {
        return !rulesetChallengeModeProgression(applied.challengeMode) && setting.options.size() > 1;
    }
    if (setting.id == "ruleset_solo")
    {
        // A party of one may become a solo run; a solo run stays one.
        return !applied.soloRun && m_currentGame->partySize == 1;
    }
    return setting.group == "Preferences";
}

void MainMenuScreen::leaveSettings()
{
    if (dirtyCount() == 0)
    {
        m_page = Page::Home;
        setTextEditing(false);
        return;
    }
    confirm(Engine::tr("Unapplied Changes"), Engine::tr("Apply your changes before leaving Settings?"),
            {Engine::tr("Stay"), Engine::tr("Discard"), Engine::tr("Apply")},
            [this](int choice)
            {
                if (choice == 1)
                {
                    m_draft = m_committed;
                    if (m_currentGame)
                    {
                        m_rulesetDraft = m_currentGame->selection.options;
                        for (ModOption &option : m_currentGame->modOptions)
                        {
                            option.draft = option.applied;
                        }
                    }
                    m_page = Page::Home;
                    setTextEditing(false);
                }
                if (choice == 2)
                {
                    applySettings(true);
                }
            }, true);
}

void MainMenuScreen::revertDisplay()
{
    std::string error;
    m_actions.applySettings(m_committed, false, error);
    m_displayPreview = false;
    m_draft.windowMode = m_committed.windowMode;
    m_draft.resolutionWidth = m_committed.resolutionWidth;
    m_draft.resolutionHeight = m_committed.resolutionHeight;
    m_draft.verticalSync = m_committed.verticalSync;
    m_status = error.empty() ? Engine::tr("Previous display settings restored.") : error;
}

void MainMenuScreen::applySettings(bool leaveAfter)
{
    if (m_currentGame && m_rulesetDraft != m_currentGame->selection.options)
    {
        std::string rulesetError;
        if (!m_actions.applyRuleset || !m_actions.applyRuleset(m_rulesetDraft, rulesetError))
        {
            m_status = rulesetError;
            return;
        }
        m_currentGame->selection.options = m_rulesetDraft;
    }
    const bool displayChanged =
        m_draft.windowMode != m_committed.windowMode || m_draft.resolutionWidth != m_committed.resolutionWidth ||
        m_draft.resolutionHeight != m_committed.resolutionHeight || m_draft.verticalSync != m_committed.verticalSync;
    std::string error;
    const auto commitModSettings = [this]
    {
        if (m_currentGame && m_actions.applyModSetting)
        {
            for (ModOption &option : m_currentGame->modOptions)
            {
                if (option.applied != option.draft)
                {
                    m_actions.applyModSetting(option.key, option.draft);
                    option.applied = option.draft;
                }
            }
        }
    };
    if (!m_actions.applySettings(m_draft, !displayChanged, error))
    {
        m_status = error;
        return;
    }
    if (displayChanged)
    {
        m_displayPreview = true;
        m_displaySeconds = 15;
        m_leaveAfterApply = leaveAfter;
        confirm(Engine::tr("Keep Display Settings?"), Engine::tr("Reverting in {seconds} seconds.", {{"seconds", 15}}),
                {Engine::tr("Revert"), Engine::tr("Keep")},
                [this, commitModSettings](int choice)
                {
                    if (choice != 1)
                    {
                        revertDisplay();
                        return;
                    }
                    std::string message;
                    if (m_actions.applySettings(m_draft, true, message))
                    {
                        commitModSettings();
                        m_displayPreview = false;
                        m_committed = m_draft;
                        m_status = Engine::tr("Settings saved.");
                        if (m_leaveAfterApply)
                        {
                            m_page = Page::Home;
                        }
                    }
                    else
                    {
                        revertDisplay();
                        m_status = message;
                    }
                }, true);
    }
    else
    {
        commitModSettings();
        m_committed = m_draft;
        m_status = Engine::tr("Settings saved.");
        if (leaveAfter)
        {
            m_page = Page::Home;
        }
    }
}

void MainMenuScreen::restoreDefaults()
{
    confirm(Engine::tr("Restore Defaults?"),
            m_section == "controls"
                ? Engine::tr("Restore mouse controls, the control preset and its keyboard bindings?")
                : Engine::tr("Restore the current Settings section to its defaults?"),
            {Engine::tr("Cancel"), Engine::tr("Restore")},
            [this](int choice)
            {
                if (choice != 1)
                {
                    return;
                }
                const GameSettings defaults = GameSettings::createDefault();
                // Menu setting ids are the INI key names; released keys follow later default changes again.
                std::vector<std::string> restoredKeys;
                if (m_section == GameSection)
                {
                    // What the ruleset lets the player change: its default preferences, difficulty and progression.
                    const RulesetOptions defaults = m_currentGame->definition.defaultOptions();
                    const RulesetOptions &applied = m_currentGame->selection.options;
                    for (ModOption &option : m_currentGame->modOptions)
                    {
                        option.draft = option.initial;
                    }
                    m_rulesetDraft.preferences = defaults.preferences;
                    if (!applied.difficultyLocked())
                    {
                        m_rulesetDraft.difficulty = defaults.difficulty;
                    }
                    if (!rulesetChallengeModeProgression(applied.challengeMode))
                    {
                        m_rulesetDraft.progression = defaults.progression;
                    }
                    return;
                }
                if (m_section == "keyboard" && m_gamepadBindings)
                {
                    m_draft.gamepad.bindings = createDefaultGamepadBindings();
                    restoredKeys.push_back("gamepad_input.");
                }
                else if (m_section == "keyboard")
                {
                    m_draft.keyboard.restoreDefaults(m_draft.controlScheme);
                    restoredKeys.push_back("input.");
                }
                else
                {
                    for (const Setting &setting : m_settings)
                    {
                        if (setting.section == m_section)
                        {
                            setMenuSettingValue(m_draft, setting.id, menuSettingValue(defaults, setting.id));
                            restoredKeys.push_back(setting.id);
                        }
                    }
                    if (m_section == "controls")
                    {
                        m_draft.keyboard.restoreDefaults(m_draft.controlScheme);
                        // The gamepad rows' INI keys are not their menu ids: release the whole [gamepad] section.
                        restoredKeys.insert(restoredKeys.end(), {"input.", "gamepad."});
                    }
                    if (m_section == "video")
                    {
                        // Graphics quality presets also set these INI-only fields.
                        m_draft.terrainSubdivision = defaults.terrainSubdivision;
                        m_draft.terrainAntiTiling = defaults.terrainAntiTiling;
                        m_draft.skyResolutionScale = defaults.skyResolutionScale;
                        restoredKeys.insert(
                            restoredKeys.end(), {"terrain_subdivision", "terrain_antitiling", "sky_resolution_scale"});
                    }
                }
                releaseStoredSettings(m_draft, restoredKeys);
            });
}

void MainMenuScreen::editSetting(const Setting &setting, const std::string &value)
{
    if (setting.section == GameSection)
    {
        if (setting.id == "ruleset_solo" && value == "true" && !m_rulesetDraft.soloRun)
        {
            const std::string hirelings = m_currentGame->hirelingCount > 0
                ? " " + Engine::tr("Your hirelings stay with you but take no part in combat.")
                : std::string();
            confirm(Engine::tr("Make This a Solo Run?"),
                    Engine::tr("Your adventurer goes on in first person, with an action bar and talents, and the "
                               "party stays one for the rest of the adventure. This cannot be undone.")
                        + hirelings,
                    {Engine::tr("Cancel"), Engine::tr("Solo Run")},
                    [this, setting, value](int choice)
                    {
                        if (choice == 1)
                        {
                            setRulesetSettingValue(m_rulesetDraft, setting.id, value);
                        }
                    });
            m_status.clear();
            return;
        }
        if (setting.id == "ruleset_difficulty" && value == rulesetDifficultyId(RulesetDifficulty::Nightmare)
            && m_rulesetDraft.difficulty != RulesetDifficulty::Nightmare)
        {
            confirm(Engine::tr("Choose Nightmare?"),
                    Engine::tr("Nightmare can never be lowered again in this adventure."),
                    {Engine::tr("Cancel"), Engine::tr("Nightmare")},
                    [this, setting, value](int choice)
                    {
                        if (choice == 1)
                        {
                            setRulesetSettingValue(m_rulesetDraft, setting.id, value);
                        }
                    });
        }
        else
        {
            setRulesetSettingValue(m_rulesetDraft, setting.id, value);
        }
        m_status.clear();
        return;
    }
    if (setting.id == "control_scheme" && menuSettingValue(m_draft, setting.id) != value)
    {
        confirm(Engine::tr("Change Control Preset?"),
                Engine::tr("This also resets the keyboard bindings for the selected preset."),
                {Engine::tr("Cancel"), Engine::tr("Change")},
                [this, value](int choice)
                {
                    if (choice == 1)
                    {
                        setMenuSettingValue(m_draft, "control_scheme", value);
                        m_draft.keyboard.restoreDefaults(m_draft.controlScheme);
                    }
                });
    }
    else
    {
        setMenuSettingValue(m_draft, setting.id, value);
    }
    m_status.clear();
}

void MainMenuScreen::chooseSetting(const Setting &setting)
{
    std::vector<std::pair<std::string, std::string>> choices = setting.options;
    if (setting.id == "resolution")
    {
        std::set<std::pair<int, int>> sizes;
        SDL_Window *pWindow = SDL_GetKeyboardFocus();
        const SDL_DisplayID display = pWindow ? SDL_GetDisplayForWindow(pWindow) : SDL_GetPrimaryDisplay();
        int count = 0;
        SDL_DisplayMode **pModes = SDL_GetFullscreenDisplayModes(display, &count);
        for (int i = 0; pModes != nullptr && i < count; ++i)
        {
            if (pModes[i]->w >= 640 && pModes[i]->h >= 480)
            {
                sizes.emplace(pModes[i]->w, pModes[i]->h);
            }
        }
        SDL_free(pModes);
        if (m_draft.windowMode == WindowMode::Windowed)
        {
            SDL_Rect bounds{};
            if (SDL_GetDisplayUsableBounds(display, &bounds))
            {
                for (const std::pair<int, int> size :
                     {std::pair{800, 600}, {1024, 768}, {1280, 720}, {1280, 800}, {1600, 900}, {1920, 1080}})
                {
                    if (size.first <= bounds.w && size.second <= bounds.h)
                    {
                        sizes.insert(size);
                    }
                }
            }
        }
        sizes.emplace(m_draft.resolutionWidth, m_draft.resolutionHeight);
        for (const auto &[width, height] : sizes)
        {
            const std::string value = std::to_string(width) + "x" + std::to_string(height);
            choices.emplace_back(value, std::to_string(width) + " x " + std::to_string(height));
        }
    }
    std::vector<std::string> labels;
    for (const auto &[value, label] : choices)
    {
        labels.push_back(label);
    }
    // The single-column list needs a wheel or keyboard past eight rows. Keep every language tappable.
    const bool language = setting.id == "language";
    confirm(setting.name, Engine::tr("Choose a value"), labels,
            [this, setting, choices](int index)
            {
                if (index >= 0)
                {
                    editSetting(setting, choices[size_t(index)].first);
                }
            }, true, language);
    if (language)
    {
        setModalChoiceFont(LanguageNamesFont);
    }
}

void MainMenuScreen::drawMutators()
{
    const bool editable = !m_currentGame->mutatorsLocked;
    DoomfallOptions &draft = *m_mutators;
    const DoomfallOptions &current = m_currentGame->mapDoomfall;
    constexpr uint32_t Gold = 0xff95c4d9u;
    constexpr uint32_t Muted = 0xffb8c7c2u;
    const auto at = [this](float x, float y, float w, float h) { return canvasRect(96 + x, 38 + y, w, h); };
    drawTexture("hud_x2/menus/omenu_modal_veil.png", {0, 0, float(frameWidth()), float(frameHeight())});
    drawTexture("hud_x2/menus/omenu_frame.png", at(0, 0, 661, 404));
    textInRect(at(25, 16, 612, 26), Engine::tr("Doomfall mutators"), "fondamento", 21);
    textInRect(at(25, 43, 612, 28), editable
        ? Engine::tr("Changes apply when you first visit a map or it repopulates. Existing encounters keep "
                     "their monsters and rewards.")
        : Engine::tr("Doomfall is locked in co-op, Nightmare and challenge games."), "alegreya_semibold", 12, Muted);
    const auto slider = [&](float y, const std::string &id, const std::string &title, uint8_t &value, int steps,
                            std::string_view (*name)(uint8_t))
    {
        drawSolidRect(at(24, y, 613, 0.6f), 0xff3d5163u);
        value = uint8_t(stepSlider(id, at(206, y + 6, 301, 24), value, steps, editable));
        textInRect(at(25, y + 6, 174, 24), title, "fondamento", 14, Gold);
        textInRect(at(516, y + 6, 122, 24), Engine::trc("doomfall", name(value)), "menu_arrus", 14, Gold, true);
    };
    const auto percent = [](double factor) { return int(std::round(100 * factor)); };
    slider(75, "doomfall-difficulty", Engine::tr("Monster difficulty"), draft.difficulty, 7, doomfallDifficultyName);
    const DoomfallDifficultyFactors factors = draft.factors();
    textInRect(at(25, 105, 612, 29),
        Engine::tr("Health {hp}% · Damage {damage}% · Speed {speed}% · Spell skill {spell}% · Loot upgrade {loot}%",
            {{"hp", percent(factors.health)}, {"damage", percent(factors.damage)}, {"speed", percent(factors.speed)},
             {"spell", percent(factors.spell)}, {"loot", factors.lootUpgradePercent}}), "alegreya_semibold", 12, Muted);
    slider(135, "doomfall-density", Engine::tr("Monster density"), draft.density, 5, doomfallDensityName);
    textInRect(at(25, 165, 612, 29),
        Engine::tr("Encounters {encounters}% · Placed groups {placed}% where space permits",
            {{"encounters", percent(draft.encounterFactor())}, {"placed", percent(draft.reserveFactor())}}),
        "alegreya_semibold", 12, Muted);
    slider(195, "doomfall-bosses", Engine::tr("Bosses"), draft.bosses, 5, doomfallBossesName);
    textInRect(at(25, 225, 612, 29), m_currentGame->selection.isStandard()
        ? Engine::tr("Give some enemies Doomfall boss powers. Elite bosses have several.")
        : Engine::tr("Adjust the number of bosses. Off keeps MAW's own boss rules."), "alegreya_semibold", 12, Muted);
    drawSolidRect(at(24, 255, 613, 0.6f), 0xff3d5163u);
    textInRect(at(25, 261, 494, 25), Engine::tr("Scale XP and gold with density"), "fondamento", 14, Gold);
    if (button("doomfall-rewards", at(542, 261, 68, 26), "",
            draft.densityRewards ? "toggle_on" : "toggle_off", editable))
    {
        draft.densityRewards = !draft.densityRewards;
    }
    textInRect(at(571, 261, 31, 26), draft.densityRewards ? Engine::tr("On") : Engine::tr("Off"),
        "menu_lucida", 12, Gold, true);
    textInRect(at(25, 287, 612, 20), Engine::tr("With these settings, kills grant {xp}% XP and {gold}% gold.",
        {{"xp", percent(draft.killExperienceFactor())}, {"gold", percent(draft.rewardFactor())}}),
        "alegreya_semibold", 12, Muted);
    drawSolidRect(at(24, 311, 613, 0.6f), 0xff3d5163u);
    textInRect(at(25, 314, 612, 32),
        Engine::tr("This map · {difficulty} · Density {density} · Bosses {bosses} · XP {xp}% · Gold {gold}%",
            {{"difficulty", Engine::trc("doomfall", doomfallDifficultyName(current.difficulty))},
             {"density", Engine::trc("doomfall", doomfallDensityName(current.density))},
             {"bosses", Engine::trc("doomfall", doomfallBossesName(current.bosses))},
             {"xp", percent(current.killExperienceFactor())}, {"gold", percent(current.rewardFactor())}}),
        "alegreya_semibold", 13, Gold);

    if (editable && button("doomfall-defaults", at(25, 352, 116, 28), Engine::tr("Defaults")))
    {
        draft = {};
    }
    if ((editable && button("doomfall-cancel", at(394, 352, 115, 28), Engine::tr("Cancel")))
        || keyPressed(SDL_SCANCODE_ESCAPE))
    {
        m_mutators.reset();
        return;
    }
    if (button("doomfall-done", at(522, 352, 115, 28), Engine::tr("Done")))
    {
        m_rulesetDraft.doomfall = draft;
        m_mutators.reset();
    }
}

void MainMenuScreen::drawSettings(float deltaSeconds)
{
    loadCatalog();
    const std::string prefix = "Settings" + capitalized(m_section);
    loadDesign("gameplay/settings_" + m_section);
    beginDesign(prefix);
    if (m_section == "keyboard" && m_gamepadBindings)
    {
        for (const char *pColumn : {"Column0", "Column1", "Column2", "Column3"})
        {
            hideDesignElement(prefix + pColumn);
        }
    }
    drawDesign();
    if (m_mutators)
    {
        drawMutators();
        return;
    }
    if (m_lootFilterOpen)
    {
        drawLootFilter();
        return;
    }
    if (m_displayPreview)
    {
        m_displaySeconds -= deltaSeconds;
        const int seconds = std::max(0, int(std::ceil(m_displaySeconds)));
        setModalBody(Engine::tr("Reverting in {seconds} seconds.", {{"seconds", seconds}}));
        if (m_displaySeconds <= 0)
        {
            closeConfirmation();
            revertDisplay();
        }
    }
    if (!modalOpen() && !m_suppressEscape && keyPressed(SDL_SCANCODE_ESCAPE))
    {
        leaveSettings();
        return;
    }
    for (const Section &section : m_sections)
    {
        const std::string id = prefix + "Tab" + capitalized(section.id);
        if (button(id, designRect(id), section.name, "tab", true, section.id == m_section))
        {
            m_section = section.id;
            m_scroll = 0;
            m_searchEditing = false;
            setTextEditing(false);
            return;
        }
    }
    if (m_section == "gameplay" && m_currentGame && action("SettingsGameplayDoomfallButton"))
    {
        m_mutators = m_rulesetDraft.doomfall;
        m_searchEditing = false;
        setTextEditing(false);
        return;
    }
    if (action(prefix + "DefaultsButton"))
    {
        restoreDefaults();
    }
    if (action(prefix + "BackButton"))
    {
        leaveSettings();
        return;
    }
    if (action(prefix + "RevertButton", dirtyCount() > 0))
    {
        m_draft = m_committed;
        if (m_currentGame)
        {
            m_rulesetDraft = m_currentGame->selection.options;
            for (ModOption &option : m_currentGame->modOptions)
            {
                option.draft = option.applied;
            }
        }
        m_status.clear();
    }
    if (action(prefix + "ApplyButton", dirtyCount() > 0))
    {
        applySettings();
    }
    label(prefix + "DirtyStatus", !m_status.empty()   ? m_status
                                  : dirtyCount() == 0 ? Engine::tr("Your settings are up to date.")
                                                      : Engine::tr("{count} unapplied changes",
                                                                   {{"count", int64_t(dirtyCount())}}));
    const Rect viewport = designRect(prefix + "ScrollViewport");
    if (m_section == "keyboard")
    {
        drawKeyboard(prefix, viewport);
        return;
    }
    // A row left out of this menu (game_ruleset) leaves no scroll room or group heading behind; such rows close their
    // section.
    std::unordered_set<std::string> listedDescriptions;
    std::unordered_set<std::string> listedGroups;
    for (const Setting &setting : m_settings)
    {
        if (setting.section == m_section)
        {
            listedDescriptions.insert(prefix + capitalized(setting.id) + "Description");
            listedGroups.insert(setting.group);
        }
    }
    // The shared layout reserves space for MAW's difficulty and challenge rows. In Standard place
    // Preferences just below the ruleset name, with Friendly fire in the first preference row.
    float preferenceHeadingOffset = 0;
    float friendlyFireOffset = 0;
    if (m_section == GameSection && m_currentGame->selection.isStandard())
    {
        preferenceHeadingOffset = (designRect("SettingsGameRulesetDifficultyLabel").y
            - designRect("SettingsGameGroup1").y) / designScale();
        friendlyFireOffset = preferenceHeadingOffset + (designRect("SettingsGameRulesetHomingLabel").y
            - designRect("SettingsGameRulesetFriendlyFireLabel").y) / designScale();
    }
    float contentHeight = 0;
    for (const std::string &id : m_designLayouts.sortedLayoutIdsForScreenCached(prefix))
    {
        if (id.find("Description") == std::string::npos || id == prefix + "Description"
            || (id.ends_with("Description") && !listedDescriptions.contains(id)))
        {
            continue;
        }
        const Rect rect = designRect(id);
        const float offset = id == "SettingsGameRulesetFriendlyFireDescription" ? friendlyFireOffset : 0;
        contentHeight = std::max(contentHeight, (rect.y + rect.height - viewport.y) / designScale() + offset + 14);
    }
    // Configure Keyboard goes below the last row listed (Android leaves out the desktop-only rows).
    const float keyboardButtonY = contentHeight + 7.5f;
    if (m_section == "controls")
    {
        contentHeight += 55;
    }
    const float optionsStart = contentHeight;
    if (m_section == GameSection)
    {
        contentHeight += 42 * m_currentGame->modOptions.size();
    }
    scrollViewport(viewport, contentHeight, m_scroll);
    setDesignClip(viewport);
    if (m_section == GameSection && !m_currentGame->modOptions.empty())
    {
        Rect control = designRect("SettingsGameRulesetFriendlyFireControl");
        float offset = optionsStart - m_scroll;
        for (ModOption &option : m_currentGame->modOptions)
        {
            control.y = viewport.y + offset * designScale();
            const Rect title = {viewport.x, control.y, control.x - viewport.x - 8 * designScale(), control.height};
            textInRect(title, option.label, "menu_lucida", 12, 0xffc6dfeau, false);
            if (selectBox(option.key, control, option.values[option.draft], true))
            {
                confirm(option.label, Engine::tr("Choose a value"), option.values,
                    [&option](int index)
                    {
                        if (index >= 0)
                        {
                            option.draft = index;
                        }
                    }, true);
            }
            offset += 42;
        }
    }
    for (int group = 0;; ++group)
    {
        const std::string id = prefix + "Group" + std::to_string(group);
        const auto *pItem = m_designLayouts.findElement(id);
        if (!pItem)
        {
            break;
        }
        // The layout's heading is in the interface language already, the catalogue's groups are English.
        const auto listed = std::find_if(listedGroups.begin(), listedGroups.end(),
            [&id, pItem](const std::string &name)
            {
                return Engine::localizeKnown(name, "ui:" + id) == pItem->labelText;
            });
        if (listed != listedGroups.end())
        {
            label(id, pItem->labelText, 0, (*listed == "Preferences" ? preferenceHeadingOffset : 0) - m_scroll);
        }
    }
    for (const Setting &setting : m_settings)
    {
        if (setting.section != m_section)
        {
            continue;
        }
        const std::string id = prefix + capitalized(setting.id);
        const float offset = (setting.id == "ruleset_friendly_fire" ? friendlyFireOffset : 0) - m_scroll;
        label(id + "Label", setting.name, 0, offset);
        label(id + "Description", setting.description, 0, offset);
        Rect rect = designRect(id + "Control");
        rect.y += offset * designScale();
        const bool enabled = settingEnabled(setting);
        const std::string value = settingValue(setting);
        if (setting.type == "toggle")
        {
            if (button(id, rect, "", value == "true" ? "toggle_on" : "toggle_off", enabled))
            {
                editSetting(setting, value == "true" ? "false" : "true");
            }
            textInRect({rect.x + 35 * designScale(), rect.y, rect.width - 40 * designScale(), rect.height},
                       value == "true" ? Engine::tr("On") : Engine::tr("Off"), "menu_lucida", 13.3333f,
                       enabled ? 0xffc6dfeau : 0xff6b777au, true);
        }
        else if (setting.type == "select")
        {
            std::string display = value;
            for (const auto &[option, name] : setting.options)
            {
                if (option == value)
                {
                    display = name;
                }
            }
            // The names face is drawn a size smaller to match menu_lucida's height.
            const bool language = setting.id == "language";
            if (selectBox(id, rect, display, enabled, language ? 9.0f : 11.52f,
                          language ? LanguageNamesFont : "menu_lucida"))
            {
                chooseSetting(setting);
            }
        }
        else if (setting.type == "window")
        {
            // The loot filter: its preset, and a window with the rest.
            std::string display = value.substr(0, value.find(':'));
            for (const auto &[option, name] : setting.options)
            {
                if (option == display)
                {
                    display = name;
                }
            }
            if (selectBox(id, rect, display, enabled))
            {
                // A Custom filter opens on its rules.
                m_lootFilterOpen = true;
                m_lootFilterRules = m_rulesetDraft.preferences.lootFilter.preset == RulesetLootFilterPreset::Custom;
                m_lootFilterRule = m_rulesetDraft.preferences.lootFilter.rules.empty() ? -1 : 0;
            }
        }
        else if (setting.type == "steps")
        {
            const int count = int(setting.options.size());
            int current = -1;
            std::string display = capitalized(value);
            for (int index = 0; index < count; ++index)
            {
                if (setting.options[size_t(index)].first == value)
                {
                    current = index;
                    display = setting.options[size_t(index)].second;
                }
            }
            const int chosen = stepSlider(id, rect, current, count, enabled);
            if (chosen >= 0 && chosen != current)
            {
                editSetting(setting, setting.options[size_t(chosen)].first);
            }
            label(id + "Value", display, 0, -m_scroll);
        }
        else
        {
            button(id, rect, "", "text_field", enabled);
            if (enabled)
            {
                addGamepadTarget(rect, true);
            }
            const int amount = std::stoi(value);
            const float fraction = float(amount - setting.minimum) / std::max(1, setting.maximum - setting.minimum);
            const float y = rect.y + rect.height / 2;
            drawSolidRect({rect.x, y - 2, rect.width, 4}, 0xff273629u);
            drawSolidRect({rect.x, y - 2, rect.width * fraction, 4}, 0xff6a93acu);
            drawSolidRect({rect.x + rect.width * fraction - 4, y - 7, 8, 14}, 0xff7bbad8u);
            if (const std::optional<float> position = sliderDragPosition(id, rect, enabled))
            {
                editSetting(setting, std::to_string(int(std::round(setting.minimum +
                                                                   *position * (setting.maximum - setting.minimum)))));
            }
            if (enabled && focused(id))
            {
                const int delta = int(keyPressed(SDL_SCANCODE_RIGHT)) - int(keyPressed(SDL_SCANCODE_LEFT));
                if (delta != 0)
                {
                    editSetting(setting, std::to_string(std::clamp(amount + delta, setting.minimum, setting.maximum)));
                }
            }
            label(id + "Value", value + setting.unit, 0, -m_scroll);
            if (!setting.follows.empty())
            {
                // Moving the slider gives the group its own size; Reset makes it follow the HUD size again.
                Rect reset = designRect(id + "Reset");
                reset.y -= m_scroll * designScale();
                const bool own = !menuSettingFollowsGlobal(m_draft, setting.id);
                if (button(id + "Reset", reset, Engine::tr("Reset"), "button_small", enabled && own))
                {
                    editSetting(setting, "global");
                }
            }
        }
    }
    if (m_section == "updates" && m_pUpdater != nullptr)
    {
        drawUpdateSettings(prefix);
    }
    if (m_section == "controls")
    {
        Rect rect = designRect(prefix + "KeyboardButton");
        rect.y = viewport.y + (keyboardButtonY - m_scroll) * designScale();
        if (button("configure-keyboard", rect, Engine::tr("Configure Keyboard"), "button_small"))
        {
            m_section = "keyboard";
            m_scroll = 0;
        }
    }
    setDesignClip(std::nullopt);
}

void MainMenuScreen::drawKeyboard(const std::string &prefix, const Rect &viewport)
{
    const float scale = designScale();
    // The search field gives the right of its place to the Keyboard / Gamepad switch.
    Rect searchRect = designRect(prefix + "Search");
    const Rect deviceRect{searchRect.x + searchRect.width - 116 * scale, searchRect.y, 116 * scale, searchRect.height};
    searchRect.width -= 122 * scale;
    if (m_searchEditing &&
        (keyPressed(SDL_SCANCODE_TAB) || (leftMouseJustPressed() && !pointerInside(searchRect))))
    {
        m_searchEditing = false;
        setTextEditing(false);
    }
    const bool layoutView = m_gamepadBindings && m_gamepadLayout;
    if (!layoutView && button("binding-search", searchRect, "", "text_field"))
    {
        m_searchEditing = true;
        setTextEditing(true);
    }
    const std::string deviceLabel = layoutView          ? Engine::tr("Gamepad layout")
                                    : m_gamepadBindings ? Engine::tr("Gamepad")
                                                        : Engine::tr("Keyboard");
    if (selectBox("binding-device", deviceRect, deviceLabel, true, 12.16f))
    {
        confirm(Engine::tr("Bindings"), "",
                {Engine::tr("Keyboard and mouse"), Engine::tr("Gamepad"), Engine::tr("Gamepad layout")},
                [this](int index)
                {
                    if (index >= 0)
                    {
                        m_gamepadBindings = index >= 1;
                        m_gamepadLayout = index == 2;
                        m_scroll = 0;
                    }
                }, true);
    }
    const GamepadStyle gamepadStyle = shownGamepadStyle();
    if (layoutView)
    {
        drawGamepadLayout(viewport, gamepadStyle);
        return;
    }
    if (m_gamepadBindings)
    {
        // The headings over the wider pad keycaps.
        label(prefix + "Column0", Engine::tr("Action"));
        label(prefix + "Column1", Engine::tr("Assigned button"), 0, 0, -28);
        label(prefix + "Column2", Engine::tr("Action"));
        label(prefix + "Column3", Engine::tr("Assigned button"), 0, 0, -28);
    }
    // The names shown follow the draft's A/B swap, so a change is seen before it is applied.
    const auto bindingText = [this, gamepadStyle](KeyboardAction action)
    {
        return m_gamepadBindings
                   ? gamepadBindingDisplayName(m_draft.gamepad.binding(action), gamepadStyle, m_draft.gamepad.swapAb)
                   : inputBindingDisplayName(m_draft.keyboard.binding(action));
    };
    label(prefix + "Search",
          m_search.empty() ? Engine::tr("Search actions or keys...") : m_search + (m_searchEditing ? "_" : ""));
    if (selectBox("binding-filter", designRect(prefix + "GroupFilter"), m_bindingGroup, true, 12.16f))
    {
        std::vector<std::string> groups = {Engine::tr("All actions")};
        for (const Binding &binding : m_bindings)
        {
            if (std::find(groups.begin(), groups.end(), binding.group) == groups.end())
            {
                groups.push_back(binding.group);
            }
        }
        confirm(Engine::tr("Action Group"), "", groups,
                [this, groups](int index)
                {
                    if (index >= 0)
                    {
                        m_bindingGroup = groups[index];
                        m_scroll = 0;
                    }
                }, true);
    }
    std::vector<const Binding *> filtered;
    for (const Binding &binding : m_bindings)
    {
        // On a pad the left stick walks and turns: the four movement actions have no buttons of their own.
        if (m_gamepadBindings
            && (binding.action == KeyboardAction::Forward || binding.action == KeyboardAction::Backward
                || binding.action == KeyboardAction::Left || binding.action == KeyboardAction::Right))
        {
            continue;
        }
        const std::string key = bindingText(binding.action);
        if ((m_bindingGroup == Engine::tr("All actions") || m_bindingGroup == binding.group) &&
            lower(binding.name + " " + binding.group + " " + key).find(lower(m_search)) != std::string::npos)
        {
            filtered.push_back(&binding);
        }
    }
    // The group filter holds the shown group name, as the catalogue's groups are translated when loaded.
    const bool fixed =
        (m_bindingGroup == Engine::tr("All actions") || m_bindingGroup == Engine::tr("System")) && m_search.empty();
    const float contentHeight = std::ceil(filtered.size() / 2.0f) * 30 + (fixed ? 85 : 0);
    scrollViewport(viewport, contentHeight, m_scroll);
    if (m_capture && !m_captureGamepad && mouseWheelDelta() != 0.0f)
    {
        acceptBinding(mouseWheelInputBinding(mouseWheelDelta()));
    }
    setDesignClip(viewport);
    // A gamepad binding such as "Share + Triangle" needs a wider keycap.
    const float keyWidth = m_gamepadBindings ? 92.0f : 64.0f;
    for (size_t i = 0; i < filtered.size(); ++i)
    {
        const Binding &binding = *filtered[i];
        // Two columns, short of the scrollbar's track.
        const float width = (viewport.width - 26 * scale) / 2;
        const Rect rect{viewport.x + float(i % 2) * (width + 10 * scale),
                        viewport.y + (float(i / 2) * 30 - m_scroll) * scale, width, 29 * scale};
        const float nameWidth = width - (keyWidth + 12) * scale;
        textInRect({rect.x + 5 * scale, rect.y, nameWidth, 18 * scale}, binding.name, "menu_arrus", 12.8f);
        textInRect({rect.x + 5 * scale, rect.y + 17 * scale, nameWidth, 10 * scale}, binding.group,
                   "menu_lucida", 7.68f, 0xff99aaa0u);
        const Rect keyRect{rect.x + width - (keyWidth + 2) * scale, rect.y + 3 * scale, keyWidth * scale, 23 * scale};
        if (button("binding-" + binding.id, keyRect, "", "keycap"))
        {
            if (m_gamepadBindings)
            {
                captureGamepadBinding(binding.action);
            }
            else
            {
                captureBinding(binding.action);
            }
        }
        textInRect(keyRect, bindingText(binding.action), "menu_lucida", 10.88f, 0xffc6dfeau, true);
    }
    if (fixed)
    {
        const float y = viewport.y + (std::ceil(filtered.size() / 2.0f) * 30 + 8 - m_scroll) * scale;
        if (m_gamepadBindings)
        {
            textInRect({viewport.x + 5 * scale, y, viewport.width, 24 * scale}, Engine::tr("Fixed controls"),
                       "fondamento", 14);
            textInRect({viewport.x + 5 * scale, y + 25 * scale, viewport.width, 50 * scale},
                       fixedGamepadControlsText(gamepadStyle, m_draft.gamepad.swapAb), "menu_lucida", 11);
        }
        else
        {
            textInRect({viewport.x + 5 * scale, y, viewport.width, 24 * scale}, Engine::tr("Fixed shortcuts"),
                       "fondamento", 14);
            textInRect({viewport.x + 5 * scale, y + 25 * scale, viewport.width, 50 * scale},
                       Engine::tr("F9  Quicksave       F10  Quickload\n"
                                  "1-5  Select party member       Escape  Open / close menu"),
                       "menu_lucida", 11);
        }
    }
    if (filtered.empty() && !fixed)
    {
        textInRect(viewport, Engine::tr("No matching actions"), "menu_arrus", 15, 0xffc6dfeau, true);
    }
    setDesignClip(std::nullopt);
}

GamepadStyle MainMenuScreen::shownGamepadStyle() const
{
    return gamepadPromptStyle(m_draft.gamepad.prompts).value_or(inputFrame().gamepadStyle);
}

void MainMenuScreen::drawGamepadLayout(const Rect &viewport, GamepadStyle style)
{
    // Design units inside the viewport: 526 wide, short of the scrollbar's track; callouts down both sides, the pad
    // in the middle, the fixed controls below. A callout's keycap opens the list at its action, where it is reassigned.
    const float scale = designScale();
    const auto at = [&](float x, float y, float width, float height)
    {
        return Rect{viewport.x + x * scale, viewport.y + (y - m_scroll) * scale, width * scale, height * scale};
    };
    // The pad's shapes are drawn 188..338 across.
    const auto padAt = [&](float x, float y, float width, float height) { return at(x - 7, y, width, height); };
    scrollViewport(viewport, 226, m_scroll);
    setDesignClip(viewport);

    const std::string back = gamepadButtonDisplayName(GamepadLayerButton, style);
    if (button("pad-layout-plain", at(179, 0, 82, 18), Engine::tr("Buttons"), "tab", true,
               !m_gamepadLayoutLayer, "menu_lucida"))
    {
        m_gamepadLayoutLayer = false;
    }
    if (button("pad-layout-layer", at(265, 0, 82, 18), Engine::tr("With {back} held", {{"back", back}}),
               "tab", true, m_gamepadLayoutLayer, "menu_lucida"))
    {
        m_gamepadLayoutLayer = true;
    }

    // Where each button sits on the drawn pad. PlayStation pads have the D-pad above the left stick.
    const bool playStation = style == GamepadStyle::PlayStation;
    const float leftStickX = playStation ? 236 : 209;
    const float leftStickY = playStation ? 92 : 58;
    const float dpadX = playStation ? 221 : 251;
    const float dpadY = playStation ? 72 : 104;
    struct Part
    {
        GamepadButton button;
        float x, y, width, height;
    };
    const Part parts[] = {
        {GamepadButton::LeftTrigger, 205, 30, 34, 8},
        {GamepadButton::RightTrigger, 301, 30, 34, 8},
        {GamepadButton::LeftShoulder, 200, 40, 44, 8},
        {GamepadButton::RightShoulder, 296, 40, 44, 8},
        {GamepadButton::DpadUp, dpadX - 4.5f, dpadY - 13.5f, 9, 9},
        {GamepadButton::DpadDown, dpadX - 4.5f, dpadY + 4.5f, 9, 9},
        {GamepadButton::DpadLeft, dpadX - 13.5f, dpadY - 4.5f, 9, 9},
        {GamepadButton::DpadRight, dpadX + 4.5f, dpadY - 4.5f, 9, 9},
        {GamepadButton::LeftStick, leftStickX, leftStickY, 22, 22},
        {GamepadButton::RightStick, 281, 92, 22, 22},
        {GamepadButton::Back, 255, 62, 12, 7},
        {GamepadButton::Start, 273, 62, 12, 7},
        {GamepadButton::Y, 313.5f, 56.5f, 9, 9},
        {GamepadButton::X, 304.5f, 65.5f, 9, 9},
        {GamepadButton::B, 322.5f, 65.5f, 9, 9},
        {GamepadButton::A, 313.5f, 74.5f, 9, 9},
    };
    // The callouts, top to bottom: left side, then right side.
    const GamepadButton leftSide[] = {GamepadButton::LeftTrigger, GamepadButton::LeftShoulder, GamepadButton::DpadUp,
                                      GamepadButton::DpadLeft, GamepadButton::DpadRight, GamepadButton::DpadDown,
                                      GamepadButton::LeftStick, GamepadButton::Back};
    const GamepadButton rightSide[] = {GamepadButton::RightTrigger, GamepadButton::RightShoulder, GamepadButton::Y,
                                       GamepadButton::X, GamepadButton::B, GamepadButton::A,
                                       GamepadButton::RightStick, GamepadButton::Start};

    const auto actionsOn = [this](GamepadBinding binding)
    {
        std::string text;
        const Binding *pFirst = nullptr;
        for (const Binding &entry : m_bindings)
        {
            if (m_draft.gamepad.binding(entry.action) == binding)
            {
                text += (text.empty() ? "" : ", ") + entry.name;
                pFirst = pFirst != nullptr ? pFirst : &entry;
            }
        }
        return std::pair<std::string, const Binding *>{text, pFirst};
    };

    std::optional<GamepadButton> hovered;
    const auto callout = [&](GamepadButton padButton, size_t row, bool left)
    {
        const float y = 26 + float(row) * 21;
        const Rect keyRect = at(left ? 0 : 474, y, 52, 19);
        const Rect textRect = at(left ? 56 : 350, y - 1, 120, 21);
        const GamepadBinding binding{swapFaceButtons(padButton, m_draft.gamepad.swapAb), m_gamepadLayoutLayer};
        std::string text;
        const Binding *pFirst = nullptr;
        bool fixed = false;
        if (padButton == GamepadButton::Start && !m_gamepadLayoutLayer)
        {
            text = Engine::tr("Menu");
            fixed = true;
        }
        else if (padButton == GamepadLayerButton && m_gamepadLayoutLayer)
        {
            text = Engine::tr("Held: the second layer");
            fixed = true;
        }
        else
        {
            std::tie(text, pFirst) = actionsOn(binding);
            if (padButton == GamepadLayerButton && !text.empty())
            {
                text = Engine::tr("{actions} (tap)", {{"actions", text}});
            }
        }
        if (pointerInside(keyRect) || pointerInside(textRect))
        {
            hovered = padButton;
        }
        const std::string id = std::string("pad-callout-") + gamepadBindingName({padButton, false});
        if (button(id, keyRect, "", "keycap", !fixed) && !fixed)
        {
            // The list, at this button's action (or the whole list for a free button), where it is reassigned.
            m_gamepadLayout = false;
            m_search = pFirst != nullptr ? pFirst->name : std::string();
            m_bindingGroup = Engine::tr("All actions");
            m_scroll = 0;
        }
        textInRect(keyRect, gamepadButtonDisplayName(padButton, style), "menu_lucida", 10.88f, 0xffc6dfeau, true);
        textInRect(textRect, text.empty() ? Engine::tr("Unbound") : text, "menu_lucida", 9.6f,
                   text.empty() ? 0xff8a9a90u : (fixed ? 0xffb6c9d4u : 0xffc6dfeau));
    };
    for (size_t row = 0; row < std::size(leftSide); ++row)
    {
        callout(leftSide[row], row, true);
        callout(rightSide[row], row, false);
    }

    // The pad: body and grips, then its buttons; the one under the pointer's callout lights up, as Back does
    // while its layer is shown.
    constexpr uint32_t BodyColor = 0xff2b3a31u;
    constexpr uint32_t EdgeColor = 0xff6f8a96u;
    constexpr uint32_t PartColor = 0xff415848u;
    constexpr uint32_t LitColor = 0xff7bbad8u;
    for (const Rect &shape : {padAt(195, 50, 150, 70), padAt(195, 118, 46, 40), padAt(299, 118, 46, 40)})
    {
        drawSolidRect(shape, BodyColor);
        outline(shape, EdgeColor);
    }
    const Rect dpadCentre = padAt(dpadX - 4.5f, dpadY - 4.5f, 9, 9);
    drawSolidRect(dpadCentre, PartColor);
    for (const Part &part : parts)
    {
        const Rect rect = padAt(part.x, part.y, part.width, part.height);
        const bool lit = hovered == part.button || (m_gamepadLayoutLayer && part.button == GamepadLayerButton);
        drawSolidRect(rect, lit ? LitColor : PartColor);
        outline(rect, EdgeColor);
        const std::string name = gamepadButtonDisplayName(part.button, style);
        if (name.size() <= 2 && part.width >= 9)
        {
            textInRect(rect, name, "menu_lucida", part.width >= 20 ? 8.0f : 6.4f,
                       lit ? 0xff1d2a22u : 0xffc6dfeau, true);
        }
    }

    textInRect(at(5, 196, 516, 30), fixedGamepadControlsText(style, m_draft.gamepad.swapAb), "menu_lucida", 10);
    setDesignClip(std::nullopt);
}

void MainMenuScreen::captureBinding(KeyboardAction action)
{
    m_searchEditing = false;
    setTextEditing(false);
    m_capture = action;
    m_captureGamepad = false;
    m_captureModifier.reset();
    confirm(Engine::tr("Assign Key"),
            Engine::tr("{action}\nPress a key, mouse button, or scroll the wheel.",
                       {{"action", Engine::tr(keyboardBindingDefinition(action).label)}}),
            {Engine::tr("Cancel"), Engine::tr("Clear"), Engine::tr("Left Mouse")},
            [this, action](int choice)
            {
                if (choice == 2)
                {
                    acceptBinding(mouseButtonInputBinding(SDL_BUTTON_LEFT));
                    return;
                }
                if (choice == 1)
                {
                    m_draft.keyboard.setBinding(action, InputBinding{});
                }
                m_capture.reset();
            });
}

void MainMenuScreen::captureGamepadBinding(KeyboardAction action)
{
    m_searchEditing = false;
    setTextEditing(false);
    m_capture = action;
    m_captureGamepad = true;
    m_captureBackHeld = false;
    m_captureBackUsed = false;
    m_captureLeftTriggerDown = false;
    m_captureRightTriggerDown = false;
    m_captureGamepadStyle = shownGamepadStyle();
    std::string body = Engine::tr(
        "{action}\nPress a gamepad button. Hold {back} with it for its second layer; {start} cancels.",
        {{"action", Engine::tr(keyboardBindingDefinition(action).label)},
         {"back", gamepadButtonDisplayName(GamepadLayerButton, m_captureGamepadStyle)},
         {"start", gamepadButtonDisplayName(GamepadButton::Start, m_captureGamepadStyle)}});
    if (!inputFrame().gamepadConnected)
    {
        body += "\n" + Engine::tr("No gamepad is connected.");
    }
    confirm(Engine::tr("Assign Button"), body, {Engine::tr("Cancel"), Engine::tr("Clear")},
            [this, action](int choice)
            {
                if (choice == 1)
                {
                    m_draft.gamepad.setBinding(action, GamepadBinding{});
                }
                m_capture.reset();
                m_captureGamepad = false;
            });
}

bool MainMenuScreen::capturesGamepadButtons() const
{
    return m_capture.has_value() && m_captureGamepad;
}

void MainMenuScreen::cancelGamepadCapture()
{
    m_capture.reset();
    m_captureGamepad = false;
    closeConfirmation();
}

void MainMenuScreen::handleGamepadCaptureEvent(const SDL_Event &event)
{
    if (event.type == SDL_EVENT_KEY_DOWN && !event.key.repeat && event.key.scancode == SDL_SCANCODE_ESCAPE)
    {
        cancelGamepadCapture();
        m_suppressEscape = true;
        return;
    }
    std::optional<GamepadButton> pressed;
    std::optional<GamepadButton> released;
    if (event.type == SDL_EVENT_GAMEPAD_BUTTON_DOWN)
    {
        pressed = gamepadButtonFromSdl(event.gbutton.button);
        if (pressed)
        {
            pressed = swapFaceButtons(*pressed, m_draft.gamepad.swapAb);
        }
    }
    else if (event.type == SDL_EVENT_GAMEPAD_BUTTON_UP)
    {
        released = gamepadButtonFromSdl(event.gbutton.button);
        if (released)
        {
            released = swapFaceButtons(*released, m_draft.gamepad.swapAb);
        }
    }
    else if (event.type == SDL_EVENT_GAMEPAD_AXIS_MOTION
             && (event.gaxis.axis == SDL_GAMEPAD_AXIS_LEFT_TRIGGER
                 || event.gaxis.axis == SDL_GAMEPAD_AXIS_RIGHT_TRIGGER))
    {
        const bool left = event.gaxis.axis == SDL_GAMEPAD_AXIS_LEFT_TRIGGER;
        bool &down = left ? m_captureLeftTriggerDown : m_captureRightTriggerDown;
        const float value = float(event.gaxis.value) / 32767.0f;
        if (!down && value > GamepadMapper::TriggerPressThreshold)
        {
            down = true;
            pressed = left ? GamepadButton::LeftTrigger : GamepadButton::RightTrigger;
        }
        else if (down && value < GamepadMapper::TriggerReleaseThreshold)
        {
            down = false;
        }
    }
    if (pressed)
    {
        if (*pressed == GamepadLayerButton)
        {
            m_captureBackHeld = true;
            m_captureBackUsed = false;
            return;
        }
        // Start alone is the menu's: it cancels.
        if (*pressed == GamepadButton::Start && !m_captureBackHeld)
        {
            cancelGamepadCapture();
            return;
        }
        m_captureBackUsed = m_captureBackHeld;
        acceptGamepadBinding({*pressed, m_captureBackHeld});
        return;
    }
    if (released && *released == GamepadLayerButton && m_captureBackHeld)
    {
        m_captureBackHeld = false;
        if (!m_captureBackUsed)
        {
            acceptGamepadBinding({GamepadLayerButton, false});
        }
    }
}

void MainMenuScreen::acceptGamepadBinding(GamepadBinding binding)
{
    if (!m_capture)
    {
        return;
    }
    const KeyboardAction target = *m_capture;
    if (!gamepadBindingAllowed(binding))
    {
        setModalBody(Engine::tr("That button is reserved. Choose another button."));
        return;
    }
    const auto targetBinding = std::find_if(m_bindings.begin(), m_bindings.end(),
                                            [target](const Binding &candidate) { return candidate.action == target; });
    const std::string context = targetBinding != m_bindings.end() ? targetBinding->context : "";
    std::optional<KeyboardAction> conflict;
    for (const Binding &candidate : m_bindings)
    {
        if (candidate.action != target && candidate.context == context
            && m_draft.gamepad.binding(candidate.action) == binding)
        {
            conflict = candidate.action;
        }
    }
    m_capture.reset();
    m_captureGamepad = false;
    closeConfirmation();
    if (conflict)
    {
        const std::string buttonName =
            gamepadBindingDisplayName(binding, m_captureGamepadStyle, m_draft.gamepad.swapAb);
        confirm(Engine::tr("Button Already Assigned"),
                Engine::tr("{button} is assigned to {action}. Swap the two actions?",
                           {{"button", buttonName},
                            {"action", Engine::tr(keyboardBindingDefinition(*conflict).label)}}),
                {Engine::tr("Cancel"), Engine::tr("Swap")},
                [this, target, binding, conflict](int choice)
                {
                    if (choice == 1)
                    {
                        m_draft.gamepad.setBinding(*conflict, m_draft.gamepad.binding(target));
                        m_draft.gamepad.setBinding(target, binding);
                    }
                });
    }
    else
    {
        m_draft.gamepad.setBinding(target, binding);
    }
}

void MainMenuScreen::acceptBinding(InputBinding binding)
{
    if (!m_capture)
    {
        return;
    }
    const KeyboardAction target = *m_capture;
    if (reservedMenuBinding(binding, target))
    {
        setModalBody(Engine::tr("That key is reserved. Choose another key."));
        return;
    }
    const auto targetBinding = std::find_if(m_bindings.begin(), m_bindings.end(),
                                            [target](const Binding &candidate) { return candidate.action == target; });
    const std::string context = targetBinding != m_bindings.end() ? targetBinding->context : "";
    std::optional<KeyboardAction> conflict;
    for (const Binding &candidate : m_bindings)
    {
        if (candidate.action != target && candidate.context == context
            && sameMenuBinding(m_draft.keyboard.binding(candidate.action), binding))
        {
            conflict = candidate.action;
        }
    }
    m_capture.reset();
    closeConfirmation();
    if (conflict)
    {
        confirm(Engine::tr("Key Already Assigned"),
                Engine::tr("{key} is assigned to {action}. Swap the two actions?",
                           {{"key", inputBindingDisplayName(binding)},
                            {"action", Engine::tr(keyboardBindingDefinition(*conflict).label)}}),
                {Engine::tr("Cancel"), Engine::tr("Swap")},
                [this, target, binding, conflict](int choice)
                {
                    if (choice == 1)
                    {
                        m_draft.keyboard.setBinding(*conflict, m_draft.keyboard.binding(target));
                        m_draft.keyboard.setBinding(target, binding);
                    }
                });
    }
    else
    {
        m_draft.keyboard.setBinding(target, binding);
    }
}

void MainMenuScreen::handleSdlEvent(const SDL_Event &event)
{
    if (m_capture && m_captureGamepad)
    {
        handleGamepadCaptureEvent(event);
        return;
    }
    if (m_capture)
    {
        if (event.type == SDL_EVENT_KEY_DOWN && !event.key.repeat)
        {
            if (event.key.scancode == SDL_SCANCODE_ESCAPE)
            {
                m_capture.reset();
                closeConfirmation();
                m_suppressEscape = true;
                return;
            }
            const bool modifierKey =
                event.key.scancode >= SDL_SCANCODE_LCTRL && event.key.scancode <= SDL_SCANCODE_RGUI;
            if (modifierKey)
            {
                if (!m_captureModifier)
                {
                    m_captureModifier = event.key.scancode;
                }
                return;
            }
            // Bindings are single keys: a combination binds its key.
            m_captureModifier.reset();
            acceptBinding(keyboardInputBinding(event.key.scancode));
        }
        if (event.type == SDL_EVENT_KEY_UP && m_captureModifier && event.key.scancode == *m_captureModifier)
        {
            const SDL_Scancode modifier = *m_captureModifier;
            m_captureModifier.reset();
            acceptBinding(keyboardInputBinding(modifier));
        }
        if (event.type == SDL_EVENT_MOUSE_BUTTON_DOWN && event.button.button != SDL_BUTTON_LEFT)
        {
            acceptBinding(mouseButtonInputBinding(event.button.button));
        }
        return;
    }
    if (m_searchEditing && !modalOpen())
    {
        if (event.type == SDL_EVENT_KEY_DOWN &&
            (event.key.scancode == SDL_SCANCODE_ESCAPE || event.key.scancode == SDL_SCANCODE_RETURN))
        {
            m_searchEditing = false;
            setTextEditing(false);
            m_suppressEscape = true;
            return;
        }
        if (event.type == SDL_EVENT_TEXT_INPUT)
        {
            m_search += event.text.text;
            m_scroll = 0;
        }
        if (event.type == SDL_EVENT_KEY_DOWN && event.key.scancode == SDL_SCANCODE_BACKSPACE && !m_search.empty())
        {
            Engine::Utf8::popBack(m_search);
            m_scroll = 0;
        }
    }
}
} // namespace OpenYAMM::Game
