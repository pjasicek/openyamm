#include "engine/AssetFileSystem.h"
#include "engine/ImageAssetLoader.h"
#include "game/app/GameSession.h"
#include "game/content/ContentManifest.h"
#include "game/content/RulesetDefinition.h"
#include "game/content/RulesetOptions.h"
#include "game/data/GameDataLoader.h"
#include "game/gameplay/CinematicLibrary.h"
#include "game/gameplay/CinematicRuntime.h"
#include "game/gameplay/GameplayInputController.h"
#include "game/gameplay/GameplayInputFrame.h"
#include "game/gameplay/GameplayInteractionController.h"
#include "game/gameplay/GameplayOverlayInputController.h"
#include "game/gameplay/GameplayPartyOverlayInputController.h"
#include "game/gameplay/GameplayScreenController.h"
#include "game/gameplay/TrainerDirectory.h"
#include "game/items/InventoryBags.h"
#include "game/items/ItemRuntime.h"
#include "game/party/Party.h"
#include "game/rules/GameRules.h"
#include "game/rules/maw/MawRules.h"
#include "game/events/EventRuntime.h"
#include "game/ui/GameplayHudCommon.h"
#include "game/ui/GameplayHudOverlaySupport.h"
#include "game/ui/GameplayModalOverlays.h"
#include "game/ui/GameplaySoloBarSelector.h"
#include "game/ui/GameplayTransportSchedule.h"
#include "game/tables/WebOfWorldsTable.h"
#include "game/ui/GameplayUiRuntime.h"

#include "tests/PartySpellTestHarness.h"
#include "tests/RegressionGameData.h"

#include <doctest/doctest.h>

#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <filesystem>
#include <fstream>
#include <string>
#include <vector>

TEST_CASE("headless HUD icon dimensions are cached until the mounted assets change")
{
    using namespace OpenYAMM;
    const std::filesystem::path root = std::filesystem::temp_directory_path()
        / ("openyamm_headless_pins_" + std::to_string(std::chrono::steady_clock::now().time_since_epoch().count()));
    const std::filesystem::path icon = root / "engine/icons/probe.bmp";
    std::filesystem::create_directories(icon.parent_path());
    Engine::AssetFileSystem assets;
    REQUIRE(assets.initialize(root, root, Engine::AssetScaleTier::X1));
    Game::GameplayUiRuntime ui;
    ui.bindAssetFileSystem(&assets);
    int width = -1;
    int height = -1;
    CHECK_FALSE(ui.ensureHudTextureDimensions("engine/icons/probe", width, height));

    // The headless input path reads just the native bitmap header.
    std::array<uint8_t, 54> header = {'B', 'M'};
    header[14] = 40;
    header[18] = 32;
    header[22] = 18;
    {
        std::ofstream file(icon, std::ios::binary);
        file.write(reinterpret_cast<const char *>(header.data()), header.size());
    }
    CHECK_FALSE(ui.ensureHudTextureDimensions("engine/icons/probe", width, height));
    assets.refreshLookupCache();
    CHECK(ui.ensureHudTextureDimensions("engine/icons/probe", width, height));
    CHECK_EQ(width, 32);
    CHECK_EQ(height, 18);

    std::filesystem::remove(icon);
    CHECK(ui.ensureHudTextureDimensions("engine/icons/probe", width, height));
    assets.refreshLookupCache();
    CHECK_FALSE(ui.ensureHudTextureDimensions("engine/icons/probe", width, height));
    CHECK_EQ(width, 0);
    CHECK_EQ(height, 0);
    ui.clear();
    assets.shutdown();
    std::filesystem::remove_all(root);
}

TEST_CASE("the journal's continents are the new-game cards in their order, a world's other continents in its card")
{
    // The Quests and Notes owner tabs, the Trainers tabs, the Ledgers of Teachers and the Arcomage notes (the user,
    // 2026-11-22: a Xeen section, in the new-game screen's order).
    using namespace OpenYAMM;
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    Engine::AssetFileSystem assets;
    REQUIRE(assets.initialize(sourceRoot, sourceRoot / "assets_dev", Engine::AssetScaleTier::X1));
    Game::GameDataLoader loader;
    REQUIRE(loader.loadForHeadlessGameplay(assets));
    const Game::TrainerDirectory &directory = loader.getTrainerDirectory();
    const bool xeen = Game::isWorldPackageMounted(assets, "xeen");

    std::vector<std::string> names;
    for (const Game::TrainerContinent &continent : directory.continents())
    {
        names.push_back(continent.name);
    }
    std::vector<std::string> expected = {"Enroth", "Antagarich", "Jadame", "Chedian"};
    if (xeen)
    {
        expected.insert(expected.begin(), "Xeen");
    }
    CHECK_EQ(names, expected);
    CHECK_EQ(directory.continentName(3), "Enroth");
    CHECK_EQ(directory.continentName(5), "Chedian");
    // MMerge's Between Time (4) is a new-game continent without a card: no tab of its own, none of Jadame's.
    CHECK_FALSE(directory.cardContinent(4).has_value());

    if (xeen)
    {
        // Xeen's Darkside (continent 7, no card) is Xeen's, the Cloudside card's (6): one tab, one Ledger of Teachers.
        CHECK_EQ(directory.cardContinent(7), std::optional<uint32_t>(6));
        CHECK_EQ(directory.continentName(7), "Xeen");
        const Game::MapStatsEntry *pDarkside = loader.getMapStats().findByFileName("xeen_d1.odm");
        REQUIRE(pDarkside != nullptr);
        CHECK_EQ(directory.mapContinent(uint32_t(pDarkside->id)), std::optional<uint32_t>(6));

        // Xeen's quests and notes have the Owner its tab shows, and its teachers are listed under it.
        const auto ownedByXeen = [](const auto &entry) { return entry.owner == "Xeen"; };
        CHECK(std::any_of(loader.getJournalQuestTable().entries().begin(),
            loader.getJournalQuestTable().entries().end(), ownedByXeen));
        CHECK(std::any_of(loader.getJournalAutonoteTable().entries().begin(),
            loader.getJournalAutonoteTable().entries().end(), ownedByXeen));
        size_t xeenTeachers = 0;
        for (const auto &[skill, masteries] : directory.skills())
        {
            for (const std::vector<Game::TrainerEntry> &teachers : masteries)
            {
                xeenTeachers += size_t(std::count_if(teachers.begin(), teachers.end(),
                    [](const Game::TrainerEntry &entry) { return entry.continent == std::optional<uint32_t>(6); }));
            }
        }
        CHECK_GT(xeenTeachers, 0u);
    }

    // Every quest and note owner is a tab: a card's short title or Shared (empty).
    std::vector<std::string> owners;
    for (const Game::JournalQuestEntry &entry : loader.getJournalQuestTable().entries())
    {
        CHECK_MESSAGE((entry.owner.empty() || entry.owner == "Shared"
                          || std::find(names.begin(), names.end(), entry.owner) != names.end()),
            entry.qbitId, " ", entry.owner);
        owners.push_back(entry.owner);
    }
    for (const auto &entry : loader.getJournalAutonoteTable().entries())
    {
        CHECK_MESSAGE((entry.owner.empty() || entry.owner == "Shared"
                          || std::find(names.begin(), names.end(), entry.owner) != names.end()),
            entry.id, " ", entry.owner);
        owners.push_back(entry.owner);
    }

    // And every tab names an owner: a card titled differently ("Xeen (alpha)") names its tab by its short title.
    for (const std::string &name : names)
    {
        CHECK_MESSAGE(std::find(owners.begin(), owners.end(), name) != owners.end(), "tab without an owner: ", name);
    }
}

TEST_CASE("dimensional travel shows a portal per continent with a column of the screen as each one's hover region")
{
    using namespace OpenYAMM;
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    Engine::AssetFileSystem assets;
    REQUIRE(assets.initialize(sourceRoot, sourceRoot / "assets_dev", Engine::AssetScaleTier::X1));
    Game::GameDataLoader loader;
    REQUIRE(loader.loadForHeadlessGameplay(assets));
    Game::GameDataRepository data;
    data.bind(loader);
    Game::GameplayUiRuntime ui;
    ui.bindDataRepository(&data);
    ui.bindAssetFileSystem(&assets);
    REQUIRE(ui.ensureDimensionDoorDestinationsLoaded());
    // Chedian's portal is offered only with the MM9 world installed (1.22 ships without it); a mounted world that adds
    // a door (Xeen's dimension_doors contribution, git-ignored while it is built) brings the five-door screen.
    const bool mm9Mounted = Game::isWorldPackageMounted(assets, "mm9");
    REQUIRE(data.mergedDimensionDoorTable().screen() != nullptr);
    const bool fiveDoors = data.mergedDimensionDoorTable().screen()->places.size() == 5;
    REQUIRE_EQ(ui.townPortalDestinations().size(), (mm9Mounted ? 4 : 3) + (fiveDoors ? 1 : 0));

    // tpglobal4 (level_generation/ui/mm9_world_menu_study_20261106) and Xeen's tpglobal5 are drawn at x2 into the
    // 640x480 screen. A world's pictures name their package: this session has no active world.
    Engine::BinaryAssetCache images;
    const std::optional<Engine::ImagePixelsBgra> background =
        Engine::loadImageAssetPixelsBgra(assets, ui.townPortalBackgroundTextureName() + ".png", images);
    REQUIRE_MESSAGE(background.has_value(), ui.townPortalBackgroundTextureName());
    CHECK_EQ(background->width, 1280);
    CHECK_EQ(background->height, 960);

    struct ExpectedDestination
    {
        const char *pLabel;
        const char *pMapName;
        int32_t hitX;
        int32_t iconX;
        int32_t iconY;
    };
    // The doors stand in the new-game screen's card order (the user, 2026-11-22).
    const std::array<ExpectedDestination, 5> fourDoorScreen = {{
        {"Enroth", "oute3.odm", 0, 17, 92},
        {"Antagarich", "7out01.odm", 160, 177, 92},
        {"Jadame", "out01.odm", 320, 337, 92},
        {"Chedian", "bootcamp.blv", 480, 498, 92},
        {nullptr, nullptr, 0, 0, 0},
    }};
    // docs/xeen/lanes/TABLES.md, "Dimension Door".
    const std::array<ExpectedDestination, 5> fiveDoorScreen = {{
        {"Xeen", "xeen_x1.odm", 0, 17, 100},
        {"Enroth", "oute3.odm", 128, 146, 99},
        {"Antagarich", "7out01.odm", 256, 266, 99},
        {"Jadame", "out01.odm", 384, 386, 99},
        {"Chedian", "bootcamp.blv", 512, 516, 99},
    }};
    const uint32_t hitWidth = fiveDoors ? 128u : 160u;
    const uint32_t iconWidth = fiveDoors ? 107u : 126u;
    const uint32_t iconHeight = fiveDoors ? 136u : 151u;
    for (const ExpectedDestination &entry : fiveDoors ? fiveDoorScreen : fourDoorScreen)
    {
        if (entry.pLabel == nullptr)
        {
            continue;
        }
        const auto destination = std::find_if(ui.townPortalDestinations().begin(), ui.townPortalDestinations().end(),
            [&entry](const Game::GameplayTownPortalDestination &candidate) { return candidate.label == entry.pLabel; });
        if (!mm9Mounted && std::string(entry.pLabel) == "Chedian")
        {
            CHECK(destination == ui.townPortalDestinations().end());
            continue;
        }
        REQUIRE(destination != ui.townPortalDestinations().end());
        CHECK_EQ(destination->mapName, entry.pMapName);
        CHECK_EQ(destination->hitX, entry.hitX);
        CHECK_EQ(destination->hitWidth, hitWidth);
        CHECK_EQ(destination->hitY, 0);
        CHECK_EQ(destination->hitHeight, 480);
        CHECK_EQ(destination->iconX, entry.iconX);
        CHECK_EQ(destination->iconY, entry.iconY);
        CHECK_EQ(destination->iconWidth, iconWidth);
        CHECK_EQ(destination->iconHeight, iconHeight);
        // No name under the portal (the user removed them on 2026-11-22): the hovered door's name is on the status
        // line.
        CHECK_EQ(destination->nameWidth, 0u);
        CHECK_EQ(destination->nameHeight, 0u);
        const std::optional<Engine::ImagePixelsBgra> icon =
            Engine::loadImageAssetPixelsBgra(assets, destination->iconTextureName + ".png", images);
        REQUIRE_MESSAGE(icon.has_value(), destination->iconTextureName);
        CHECK(std::abs(icon->width - 2 * int(iconWidth)) <= 1);
    }
    // dimension_doors.yml's landings: Jadame's map start, or Ravenshore once Dadeross's letter is delivered (QBit 4).
    const auto jadameDestination = std::find_if(ui.townPortalDestinations().begin(),
        ui.townPortalDestinations().end(),
        [](const Game::GameplayTownPortalDestination &candidate) { return candidate.label == "Jadame"; });
    REQUIRE(jadameDestination != ui.townPortalDestinations().end());
    const Game::GameplayTownPortalDestination &jadame = *jadameDestination;
    CHECK(jadame.useMapStartPosition);
    REQUIRE_EQ(jadame.qbitLandings.size(), 1u);
    CHECK_EQ(jadame.qbitLandings[0].qbit, 4u);
    CHECK_EQ(jadame.qbitLandings[0].mapName, "out02.odm");
    CHECK_EQ(jadame.qbitLandings[0].x, 10296);
    CHECK_FALSE(jadame.qbitLandings[0].useMapStartPosition);

    // Portrait sets carry their world for the party creation picker's world filter; a world that is not installed
    // contributes none (MM9's portraits without MM9).
    const Game::CharacterDollTable &dolls = data.characterDollTable();
    const std::array<std::pair<uint32_t, const char *>, 4> worlds = {{{1, "mm8"}, {38, "mm6"}, {50, "mm7"},
                                                                      {9001, "mm9"}}};
    for (const auto &[characterId, pWorldId] : worlds)
    {
        const Game::CharacterDollEntry *pEntry = dolls.getCharacter(characterId);
        if (std::string(pWorldId) == "mm9" && !mm9Mounted)
        {
            CHECK(pEntry == nullptr);
            continue;
        }
        REQUIRE(pEntry != nullptr);
        CHECK_EQ(pEntry->worldId, pWorldId);
    }
}

TEST_CASE("town portal loads every continent's map and starts on the current map's")
{
    using namespace OpenYAMM;
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    Engine::AssetFileSystem assets;
    REQUIRE(assets.initialize(sourceRoot, sourceRoot / "assets_dev", Engine::AssetScaleTier::X1));
    Game::GameDataLoader loader;
    REQUIRE(loader.loadForHeadlessGameplay(assets));
    Game::GameDataRepository data;
    data.bind(loader);
    Game::GameplayUiRuntime ui;
    ui.bindDataRepository(&data);
    ui.bindAssetFileSystem(&assets);
    const bool mm9Mounted = Game::isWorldPackageMounted(assets, "mm9");

    // New Sorpigal (Enroth): the continents in the order the worlds came out, Chedian only with MM9 installed.
    // A mounted Xeen adds its Cloudside page (Vertigo), and its Darkside page once Castleview's map (D1) has its row.
    const bool xeenMounted = Game::isWorldPackageMounted(assets, "xeen")
        && data.mapStats().findByFileName("xeen_x1.odm") != nullptr;
    const bool darksideMounted = xeenMounted && data.mapStats().findByFileName("xeen_d1.odm") != nullptr;
    // A mounted planet (Hesper, in assets_dev since 2026-11-27) adds the Web of Worlds page, last.
    const bool webMounted = !data.webOfWorldsTable().planets().empty();
    REQUIRE(ui.ensureTownPortalDestinationsLoaded("oute3.odm", ""));
    const std::vector<Game::GameplayTownPortalContinent> &continents = ui.townPortalContinents();
    REQUIRE_EQ(continents.size(),
        3u + (mm9Mounted ? 1u : 0u) + (xeenMounted ? 1u : 0u) + (darksideMounted ? 1u : 0u) + (webMounted ? 1u : 0u));
    CHECK(continents.back().webOfWorlds == webMounted);
    CHECK_EQ(continents[0].label, "Enroth");
    CHECK_EQ(continents[1].label, "Antagarich");
    CHECK_EQ(continents[2].label, "Jadame");
    CHECK_EQ(ui.townPortalHomeContinentIndex(), 0u);
    CHECK_EQ(ui.townPortalContinentIndex(), 0u);
    CHECK_EQ(ui.townPortalBackgroundTextureName(), "tpenroth");
    REQUIRE_EQ(ui.townPortalDestinations().size(), 6u);
    CHECK_EQ(ui.townPortalDestinations()[3].label, "New Sorpigal");

    // Switching to Jadame shows its map and towns; the cast stays from New Sorpigal.
    REQUIRE(ui.ensureTownPortalDestinationsLoaded("oute3.odm", "townport"));
    CHECK_EQ(ui.townPortalContinentIndex(), 2u);
    CHECK_EQ(ui.townPortalBackgroundTextureName(), "townport");
    const auto shadowspire = std::find_if(ui.townPortalDestinations().begin(), ui.townPortalDestinations().end(),
        [](const Game::GameplayTownPortalDestination &candidate) { return candidate.label == "Shadowspire"; });
    REQUIRE(shadowspire != ui.townPortalDestinations().end());
    CHECK_EQ(shadowspire->mapName, "out06.odm");
    CHECK_EQ(shadowspire->unlockQBitId, 305u);

    // A continent that is not on offer falls back to the current map's.
    REQUIRE(ui.ensureTownPortalDestinationsLoaded("oute3.odm", "TPGlobal"));
    CHECK_EQ(ui.townPortalContinentIndex(), 0u);

    // From Jadame its own map comes first.
    REQUIRE(ui.ensureTownPortalDestinationsLoaded("out01.odm", ""));
    CHECK_EQ(ui.townPortalBackgroundTextureName(), "townport");
    CHECK_EQ(ui.townPortalContinentIndex(), ui.townPortalHomeContinentIndex());

    // From Vertigo Meadows Xeen's Cloudside page is home: A4's page picture and Vertigo, unlocked by its mirror.
    if (xeenMounted)
    {
        REQUIRE(ui.ensureTownPortalDestinationsLoaded("xeen_x1.odm", ""));
        CHECK_EQ(ui.townPortalContinents()[ui.townPortalHomeContinentIndex()].label, "Cloudside");
        CHECK_EQ(ui.townPortalBackgroundTextureName(), "tpcloudside");
        REQUIRE_FALSE(ui.townPortalDestinations().empty());
        CHECK_EQ(ui.townPortalDestinations()[0].label, "Vertigo");
        CHECK_EQ(ui.townPortalDestinations()[0].mapName, "xeen_x1.odm");
        CHECK_EQ(ui.townPortalDestinations()[0].unlockQBitId, 119001u);
    }
}

TEST_CASE("chest and inventory tints show unidentified items on inspect or Shift and keep broken items red")
{
    using namespace OpenYAMM::Game;
    GameplayInputFrame input;
    GameSession session;
    session.bindCurrentGameplayInputFrame(&input);
    InventoryItem item;
    item.identified = false;
    ItemDefinition definition;
    definition.name = "Fine ring";
    definition.unidentifiedName = "Ring";
    definition.identifyRepairDifficulty = 1;
    const auto tint = [&]()
    {
        return GameplayHudOverlaySupport::itemStateTint(&item, &definition,
            GameplayHudOverlaySupport::showsUnidentifiedItems(session.gameplayScreenRuntime()));
    };

    CHECK(tint() == 0xffffffffu);
    input.rightMouseButton.held = true;
    CHECK(tint() == 0x80ff0000u);
    input.rightMouseButton.held = false;
    CHECK(tint() == 0xffffffffu);
    input.actions[keyboardActionIndex(KeyboardAction::ShowItemStates)].held = true;
    CHECK(tint() == 0x80ff0000u);
    item.identified = true;
    CHECK(tint() == 0xffffffffu);
    item.identified = false;
    item.broken = true;
    CHECK(tint() == 0x800000ffu);
    input.actions[keyboardActionIndex(KeyboardAction::ShowItemStates)].held = false;
    CHECK(tint() == 0x800000ffu);
}

TEST_CASE("the press that opens a chest or dialogue is consumed before the overlay reacts to it")
{
    using namespace OpenYAMM;
    Game::GameSession session;
    Game::GameplayScreenRuntime &runtime = session.gameplayScreenRuntime();
    Game::GameplayOverlayInteractionState &state = runtime.interactionState();
    state.chestClickLatch = false;
    state.chestItemClickLatch = false;
    state.lootChestItemLatch = false;
    state.dialogueClickLatch = false;

    // A frame without a loot view or dialogue: the button that is about to open one is still held.
    Game::GameplayInputFrame input;
    input.leftMouseButton.held = true;
    Game::GameplayOverlayInputController::handleLootOverlayInput(runtime, input, false);
    runtime.resetDialogueOverlayInteractionState();

    // The overlay's first frame sees these latches set, so it neither grabs the item under the cursor nor arms a
    // button or topic for the release; each latch clears once the button is up.
    CHECK(state.chestClickLatch);
    CHECK(state.chestItemClickLatch);
    CHECK(state.lootChestItemLatch);
    CHECK(state.chestPressedTarget.type == Game::GameplayChestPointerTargetType::None);
    CHECK(state.dialogueClickLatch);
    CHECK(state.dialoguePressedTarget.type == Game::GameplayDialoguePointerTargetType::None);
}

TEST_CASE("Space, Enter and Escape press Cancel on the dungeon reset popup, one press at a time (OY-1151)")
{
    using namespace OpenYAMM::Game;

    for (const SDL_Scancode key : {SDL_SCANCODE_SPACE, SDL_SCANCODE_RETURN, SDL_SCANCODE_ESCAPE})
    {
        CAPTURE(int(key));
        GameSession session;
        GameplayScreenRuntime &runtime = session.gameplayScreenRuntime();
        EventDialogContent &dialog = runtime.activeEventDialog();
        dialog.isActive = true;
        dialog.presentation = EventDialogPresentation::Transition;
        dialog.resetPrompt = "You have cleared this dungeon.";

        for (const EventDialogActionKind kind : {EventDialogActionKind::MapTransitionConfirm,
                 EventDialogActionKind::MapTransitionCancel, EventDialogActionKind::MapTransitionReset})
        {
            EventDialogAction action;
            action.kind = kind;
            dialog.actions.push_back(action);
        }

        // The screen's hotkeys see a frame before the dialogue does, as in GameplayScreenController.
        const auto frame = [&runtime, key](bool held)
        {
            GameplayInputFrame input;
            input.keyboardHeld[key] = held;
            GameplayStandardUiHotkeyConfig hotkeys;
            hotkeys.pKeyboardState = input.keyboardState();
            hotkeys.pInputFrame = &input;
            GameplayInputController::handleStandardUiHotkeys(runtime, hotkeys);
            GameplayOverlayInputController::handleDialogueOverlayInput(runtime, input, false);
            runtime.updatePreviousKeyboardStateSnapshot(input.keyboardState());
        };

        if (key != SDL_SCANCODE_ESCAPE)
        {
            // The key that opened the entrance is still down: it presses nothing until it is let go.
            runtime.interactionState().eventDialogAcceptLatch = true;
            frame(true);
            CHECK(transitionResetPopupOpen(dialog));
        }

        frame(false);
        CHECK(transitionResetPopupOpen(dialog));

        // Cancel: the entrance question stays without its Reset, its OK selected, however long the key is held.
        for (int held = 0; held < 3; ++held)
        {
            frame(true);
            CHECK(dialog.isActive);
            CHECK_FALSE(transitionResetPopupOpen(dialog));
            REQUIRE_EQ(dialog.actions.size(), 2u);
            CHECK(dialog.actions[0].kind == EventDialogActionKind::MapTransitionConfirm);
            CHECK(dialog.actions[1].kind == EventDialogActionKind::MapTransitionCancel);
            CHECK_EQ(runtime.eventDialogSelectionIndex(), 0u);
        }
    }
}

TEST_CASE("HUD text colour codes take no room, carry across wrapped lines and tint only the main layer")
{
    using namespace OpenYAMM::Game;
    GameplayHudFontData font;
    font.firstChar = 32;
    font.lastChar = 126;
    font.fontHeight = 10;
    font.atlasCellWidth = 6;
    font.atlasWidth = 256;
    font.atlasHeight = 256;
    font.atlasScale = 1;

    for (int character = font.firstChar; character <= font.lastChar; ++character)
    {
        font.glyphMetrics[size_t(character)] = {0, 5, 1, 0};
    }

    font.mainTextureHandle = bgfx::TextureHandle {1};
    font.shadowTextureHandle = bgfx::TextureHandle {2};
    font.tintTextureHandle = bgfx::TextureHandle {3};

    // "\f02016" is Might and Magic's green; "\f00000" returns to the line's own colour.
    CHECK(GameplayHudCommon::measureHudTextWidth(font, "ab") == doctest::Approx(12));
    CHECK(GameplayHudCommon::measureHudTextWidth(font, "a\f02016b\f00000") == doctest::Approx(12));

    const std::vector<std::string> lines = GameplayHudCommon::wrapHudTextToWidth(font, "x \f02016aaaa bbbb\f00000 c", 30);
    REQUIRE_EQ(lines.size(), 4u);
    CHECK_EQ(lines[1], "\f02016aaaa");
    CHECK_EQ(lines[2], "\f02016bbbb\f00000");
    CHECK_EQ(lines[3], "c");

    std::vector<std::pair<uint16_t, uint32_t>> quads;
    const auto collect = [&quads](bgfx::TextureHandle texture, float, float, float, float, float, float, float, float,
                             TextureFilterProfile, uint32_t tint)
    {
        quads.emplace_back(texture.idx, tint);
    };
    GameplayHudCommon::renderHudFontLayer(
        font, GameplayHudFontLayer(font.mainTextureHandle), "a\f02016b\f00000c", 0, 0, 1, collect);
    REQUIRE_EQ(quads.size(), 3u);
    CHECK_EQ(quads[0].first, 1);
    CHECK_EQ(quads[1].first, 3);
    CHECK_EQ(quads[1].second, 0xff00ff00u);
    CHECK_EQ(quads[2].first, 1);

    quads.clear();
    GameplayHudCommon::renderHudFontLayer(
        font, font.shadowLayer(), "a\f02016b", 0, 0, 1, collect);
    REQUIRE_EQ(quads.size(), 2u);
    CHECK_EQ(quads[1].first, 2);
}

TEST_CASE("MAW bag overview: identify and repair act on the inspected item's bag, not the open one")
{
    using namespace OpenYAMM::Game;
    REQUIRE_MESSAGE(OpenYAMM::Tests::regressionGameDataLoaded(), OpenYAMM::Tests::regressionGameDataFailure().c_str());
    const ItemTable &itemTable = OpenYAMM::Tests::regressionGameData().itemTable;
    const ItemDefinition *pDefinition = nullptr;

    for (const ItemDefinition &definition : itemTable.entries())
    {
        if (definition.itemId != 0 && ItemRuntime::requiresIdentification(definition))
        {
            pDefinition = &definition;
            break;
        }
    }

    REQUIRE(pDefinition != nullptr);

    MawRules rules(RulesetOptions{}, MawMapLevels{});
    Character member = {};
    member.name = "Member";
    member.skills["IdentifyItem"] = {"IdentifyItem", 60, SkillMastery::Grandmaster};
    member.skills["RepairItem"] = {"RepairItem", 60, SkillMastery::Grandmaster};
    PartySeed seed = {};
    seed.members.assign(2, member);
    Party party = {};
    party.seed(seed);
    party.setRules(&rules.gameRules());
    party.setItemTable(&itemTable);
    const int bagCount = rules.gameRules().items.bagCount(party);
    REQUIRE(bagCount > 2);

    // The same cell holds an unidentified, broken item in the open bag 0 and in bag 2.
    InventoryItem item = {};
    item.objectDescriptionId = pDefinition->itemId;
    item.width = std::max<uint8_t>(1, pDefinition->inventoryWidth);
    item.height = std::max<uint8_t>(1, pDefinition->inventoryHeight);
    item.identified = false;
    item.broken = true;
    Character &holder = *party.member(0);
    REQUIRE(holder.addInventoryItemAt(item, 0, 0));
    REQUIRE(InventoryBags::openBag(holder, 2, bagCount));
    REQUIRE(holder.addInventoryItemAt(item, 0, 0));
    REQUIRE(InventoryBags::openBag(holder, 0, bagCount));

    std::string statusText;
    CHECK(InventoryBags::withBagOpen(party, 0, 2, bagCount,
        [&]() { return party.tryIdentifyMemberInventoryItem(0, 0, 0, 1, statusText); }));
    CHECK(InventoryBags::withBagOpen(party, 0, 2, bagCount,
        [&]() { return party.tryRepairMemberInventoryItem(0, 0, 0, 1, statusText); }));

    CHECK_EQ(holder.rulesetState.currentBag, 0);
    const InventoryItem *pOtherBagItem = InventoryBags::itemInBagAt(holder, 2, 0, 0);
    REQUIRE(pOtherBagItem != nullptr);
    CHECK(pOtherBagItem->identified);
    CHECK_FALSE(pOtherBagItem->broken);
    const InventoryItem *pOpenBagItem = holder.inventoryItemAt(0, 0);
    REQUIRE(pOpenBagItem != nullptr);
    CHECK_FALSE(pOpenBagItem->identified);
    CHECK(pOpenBagItem->broken);

    // Held right button moving onto the same cell of another bag tries that item too.
    GameplayUiController::ItemInspectOverlayState openBagOverlay = {};
    openBagOverlay.objectDescriptionId = pDefinition->itemId;
    openBagOverlay.sourceType = GameplayUiController::ItemInspectSourceType::Inventory;
    GameplayUiController::ItemInspectOverlayState otherBagOverlay = openBagOverlay;
    otherBagOverlay.sourceBag = 2;
    CHECK_NE(GameplayScreenController::itemInspectInteractionKey(openBagOverlay),
        GameplayScreenController::itemInspectInteractionKey(otherBagOverlay));
}

TEST_CASE("a shop's shelves and its party inventory hide the house dialogue's body text")
{
    // Player pin X1 p13 (2026-11-22): a talking proprietor's greeting stayed drawn over the shelves' lowest plank.
    using OpenYAMM::Game::GameplayUiController;
    GameplayUiController::HouseShopOverlayState shop;
    GameplayUiController::InventoryNestedOverlayState nested;
    CHECK_FALSE(GameplayUiController::houseShopCoversDialogueBody(shop, nested));

    shop.active = true;
    for (const GameplayUiController::HouseShopMode mode : {GameplayUiController::HouseShopMode::BuyStandard,
             GameplayUiController::HouseShopMode::BuySpecial, GameplayUiController::HouseShopMode::BuySpellbooks})
    {
        shop.mode = mode;
        CHECK(GameplayUiController::houseShopCoversDialogueBody(shop, nested));
    }

    shop = {};
    nested.active = true;
    for (const GameplayUiController::InventoryNestedOverlayMode mode :
        {GameplayUiController::InventoryNestedOverlayMode::ShopDisplay,
            GameplayUiController::InventoryNestedOverlayMode::ShopSell,
            GameplayUiController::InventoryNestedOverlayMode::ShopIdentify,
            GameplayUiController::InventoryNestedOverlayMode::ShopRepair})
    {
        nested.mode = mode;
        CHECK(GameplayUiController::houseShopCoversDialogueBody(shop, nested));
    }

    // A chest's transfer screen is no house screen: its message stays.
    nested.mode = GameplayUiController::InventoryNestedOverlayMode::ChestTransfer;
    CHECK_FALSE(GameplayUiController::houseShopCoversDialogueBody(shop, nested));
}

TEST_CASE("a stable's Schedule shows over its own screen and over its talking proprietor's talk")
{
    // Feedback F52 (2026-11-24): Hob in Vertigo Stables (house 4016) talks, so the house opens on his talk (source NPC
    // 4016, host house 4016); his Schedule opened and closed at once. Another talking stablemaster at house 4130.
    using OpenYAMM::Game::GameplayTransportSchedule::dialogueIsInHouse;
    OpenYAMM::Game::EventDialogContent dialog;
    OpenYAMM::Game::EventRuntimeState eventState;
    dialog.isActive = true;
    dialog.isHouseDialog = true;
    dialog.sourceId = 4016;
    CHECK(dialogueIsInHouse(dialog, &eventState, 4016));
    CHECK_FALSE(dialogueIsInHouse(dialog, &eventState, 4001));

    dialog.isHouseDialog = false;
    dialog.sourceId = 4016;
    eventState.dialogueState.hostHouseId = 4016;
    CHECK(dialogueIsInHouse(dialog, &eventState, 4016));
    dialog.sourceId = 4142;
    eventState.dialogueState.hostHouseId = 4130;
    CHECK(dialogueIsInHouse(dialog, &eventState, 4130));
    CHECK_FALSE(dialogueIsInHouse(dialog, &eventState, 4016));
    CHECK_FALSE(dialogueIsInHouse(dialog, nullptr, 4130));
}

TEST_CASE("a cinematic that takes the view draws no first-person arms; an ambient one keeps them")
{
    using namespace OpenYAMM::Game;

    // Nothing of the world is needed: the cinematics below move no actor and run no event.
    class StillWorld : public ICinematicWorld
    {
    public:
        std::optional<GameplayWorldPoint> actorFeet(size_t) const override
        {
            return std::nullopt;
        }
        float actorHeight(size_t) const override
        {
            return 0.0f;
        }
        GameplayWorldPoint partyEye() const override
        {
            return {0.0f, 0.0f, 100.0f};
        }
        void runEvent(uint16_t) override
        {
        }
        void playSound(const std::string &) override
        {
        }
        void setActorHidden(size_t, bool) override
        {
        }
        void placeActor(size_t, const GameplayWorldPoint &) override
        {
        }
        void faceActor(size_t, float, float) override
        {
        }
        void playActorClip(size_t, const std::string &, bool) override
        {
        }
        void clearActorPresentation(size_t) override
        {
        }
        void moveDecoration(uint32_t, const GameplayWorldPoint &, float) override
        {
        }
    };

    std::string error;
    const std::optional<CinematicLibrary> library = parseCinematicLibrary(
        "format_version: 1\nkind: openyamm_cinematics\ncinematics:\n"
        "  talk:\n    ambient: true\n    cues:\n"
        "      - {at: 0, subtitle: Hello, seconds: 2}\n"
        "  pan:\n    shots:\n      - duration: 4\n        keys:\n"
        "          - {at: 0, position: [0, 0, 0], yaw: 0, pitch: 0}\n"
        "          - {at: 4, position: [1, 0, 0], yaw: 10, pitch: 0}\n",
        error);
    REQUIRE_MESSAGE(library.has_value(), error);
    const CinematicDefinition *pTalk = library->find("talk");
    const CinematicDefinition *pPan = library->find("pan");
    REQUIRE(pTalk != nullptr);
    REQUIRE(pPan != nullptr);
    GameSettings settings;
    settings.soloHudPreview = true;
    GameSession session;
    GameplayScreenRuntime &screen = session.gameplayScreenRuntime();
    // A party game has no arms to draw.
    CHECK_FALSE(screen.firstPersonArmsShown());
    screen.bindSettings(&settings);
    REQUIRE(screen.soloHud());
    CHECK(screen.firstPersonArmsShown());

    // The pan draws the frame from its own camera: the staff in the party's hand is not in that picture (a player's
    // pins on Xeen's DD-17 and XD-19, 2026-11-30).
    StillWorld world;
    session.cinematicRuntime().start(*pPan, 0, world);
    REQUIRE(session.cinematicRuntime().takesOverView());
    CHECK(screen.soloHud());
    CHECK_FALSE(screen.firstPersonArmsShown());
    session.stopCinematics();
    CHECK(screen.firstPersonArmsShown());

    // A voiced scene around the party keeps its view, its HUD and its arms.
    session.cinematicRuntime().start(*pTalk, 0, world);
    REQUIRE(session.cinematicRuntime().active());
    CHECK(screen.firstPersonArmsShown());
    screen.bindSettings(nullptr);
}

TEST_CASE("Classic left click drops the held item while gamepad Use stows it (issue #132)")
{
    using namespace OpenYAMM::Game;
    struct World : OpenYAMM::Tests::PartySpellTestWorldRuntime
    {
        std::optional<GameplayHeldItemDropRequest> buildHeldItemDropRequest() const override
        {
            return GameplayHeldItemDropRequest{};
        }

        bool dropHeldItemToWorld(const GameplayHeldItemDropRequest &request) override
        {
            droppedItem = request.item.objectDescriptionId;
            return true;
        }

        uint32_t droppedItem = 0;
    } world;
    PartySeed seed;
    seed.members.resize(1);
    Party party;
    party.seed(seed);
    world.bindParty(&party);
    GameSettings settings;
    settings.controlScheme = ControlScheme::Classic;
    settings.keyboard.restoreDefaults(settings.controlScheme);
    GameDataRepository data;
    GameSession session;
    session.bindDataRepository(&data);
    session.bindActiveWorldRuntime(&world);
    GameplayScreenRuntime &screen = session.gameplayScreenRuntime();
    screen.bindSettings(&settings);
    screen.heldInventoryItem().active = true;
    screen.heldInventoryItem().item.objectDescriptionId = 1;

    GameplayInputFrame input = {.screenWidth = 640, .screenHeight = 480, .pointerX = 320, .pointerY = 200};
    const auto frame = [&]()
    {
        GameplayInteractionController::updateWorldInteractionFrame(session.gameplayScreenState(),
            session.overlayInteractionState(), screen, session.gameplaySpellService(), input, {}, false);
    };
    const size_t use = keyboardActionIndex(KeyboardAction::Use);
    input.actions[use] = {.held = true, .pressed = true};
    SUBCASE("left click also presses Use")
    {
        input.leftMouseButton = input.actions[use];
        frame();
        REQUIRE(screen.heldInventoryItem().active);
        input.leftMouseButton = {.released = true};
        input.actions[use] = input.leftMouseButton;
        frame();
        CHECK_EQ(world.droppedItem, 1u);
        CHECK(party.member(0)->inventory.empty());
    }
    SUBCASE("gamepad")
    {
        input.gamepadActions[use] = input.actions[use];
        frame();
        CHECK_EQ(world.droppedItem, 0u);
        REQUIRE_EQ(party.member(0)->inventory.size(), 1u);
        CHECK_EQ(party.member(0)->inventory.front().objectDescriptionId, 1u);
    }
    CHECK_FALSE(screen.heldInventoryItem().active);
}

TEST_CASE("the item popup's numbers are the active member's, or the owner's of an item in a bag or worn (OY-572)")
{
    using namespace OpenYAMM::Game;
    PartySeed seed;
    seed.members.resize(3);
    Party party;
    party.seed(seed);
    Character guest;
    guest.name = "Guest";
    REQUIRE(party.addAdventurersInnMember(guest, 0));
    OpenYAMM::Tests::PartySpellTestWorldRuntime world;
    world.bindParty(&party);
    GameDataRepository data;
    GameSession session;
    session.bindDataRepository(&data);
    session.bindActiveWorldRuntime(&world);
    GameplayScreenRuntime &screen = session.gameplayScreenRuntime();
    GameplayUiController::ItemInspectOverlayState &overlay = screen.itemInspectOverlay();
    const auto viewer = [&screen]()
    {
        return GameplayHudOverlaySupport::itemInspectViewer(screen).memberIndex;
    };

    // A shop's shelf, a chest and the ground: the active member, and another portrait at once.
    using Source = GameplayUiController::ItemInspectSourceType;
    REQUIRE(party.setActiveMemberIndex(1));

    for (Source source : {Source::None, Source::Chest, Source::Corpse, Source::WorldItem})
    {
        overlay.sourceType = source;
        REQUIRE(party.setActiveMemberIndex(1));
        CHECK_EQ(viewer().value_or(99), 1u);
        REQUIRE(party.setActiveMemberIndex(2));
        CHECK_EQ(viewer().value_or(99), 2u);
    }

    // An item in a bag or worn keeps its owner.
    for (Source source : {Source::Inventory, Source::Equipment})
    {
        overlay.sourceType = source;
        overlay.sourceMemberIndex = 0;
        CHECK_EQ(viewer().value_or(99), 0u);
        CHECK_EQ(GameplayHudOverlaySupport::itemInspectViewer(screen).pCharacter, party.member(0));
    }

    // The Adventurers' Inn shows a character who is not in the party.
    GameplayUiController::CharacterScreenState &character = screen.characterScreen();
    character.open = true;
    character.source = GameplayUiController::CharacterScreenSource::AdventurersInn;
    character.sourceIndex = 0;
    CHECK_FALSE(viewer().has_value());
    CHECK_EQ(GameplayHudOverlaySupport::itemInspectViewer(screen).pCharacter, party.adventurersInnCharacter(0));
}

TEST_CASE("Escape on a pouch tab goes back to the bags, then closes the inventory (GitHub 186)")
{
    using namespace OpenYAMM::Game;
    PartySeed seed;
    seed.members.resize(1);
    Party party;
    party.seed(seed);
    party.setPartyPouches(true);
    REQUIRE(party.hasPouch(ItemPouch::Alchemy));
    OpenYAMM::Tests::PartySpellTestWorldRuntime world;
    world.bindParty(&party);
    GameDataRepository data;
    GameSession session;
    session.bindDataRepository(&data);
    session.bindActiveWorldRuntime(&world);
    GameSettings settings;
    settings.keyboard.restoreDefaults(settings.controlScheme);
    GameplayScreenRuntime &screen = session.gameplayScreenRuntime();
    screen.bindSettings(&settings);
    const auto pressEscape = [&screen]()
    {
        std::array<bool, SDL_SCANCODE_COUNT> keys = {};
        keys[SDL_SCANCODE_ESCAPE] = true;
        GameplayStandardUiHotkeyConfig config = {};
        config.pKeyboardState = keys.data();
        screen.updatePreviousKeyboardStateSnapshot(nullptr);
        GameplayInputController::handleStandardUiHotkeys(screen, config);
        screen.updatePreviousKeyboardStateSnapshot(nullptr);
    };

    SUBCASE("the character screen's own input takes the pouch's Escape")
    {
        GameplayUiController::CharacterScreenState &character = screen.characterScreen();
        character.open = true;
        character.page = GameplayUiController::CharacterPage::Inventory;
        character.inventoryPouch.shown = ItemPouch::Alchemy;
        pressEscape();
        CHECK(character.open);
        character.inventoryPouch.shown.reset();
        pressEscape();
        CHECK_FALSE(character.open);
    }
    SUBCASE("the party's inventory opened in a shop")
    {
        GameplayUiController::InventoryNestedOverlayState &overlay = screen.inventoryNestedOverlay();
        overlay.active = true;
        overlay.mode = GameplayUiController::InventoryNestedOverlayMode::ShopSell;
        overlay.pouch.shown = ItemPouch::Alchemy;
        pressEscape();
        CHECK(overlay.active);
        CHECK_FALSE(overlay.pouch.shown.has_value());
        // No pouch shown: Escape is the shop's again.
        CHECK_FALSE(GameplayPartyOverlayInputController::closeNestedPouchFromEscape(screen));
    }
    SUBCASE("an event's window over a chest is on top and takes the Escape")
    {
        GameplayUiController::InventoryNestedOverlayState &overlay = screen.inventoryNestedOverlay();
        overlay.active = true;
        overlay.mode = GameplayUiController::InventoryNestedOverlayMode::ChestTransfer;
        overlay.pouch.shown = ItemPouch::Alchemy;
        screen.activeEventDialog().isActive = true;
        CHECK_FALSE(GameplayPartyOverlayInputController::closeNestedPouchFromEscape(screen));
        CHECK(overlay.pouch.shown.has_value());
        screen.activeEventDialog().isActive = false;
        CHECK(GameplayPartyOverlayInputController::closeNestedPouchFromEscape(screen));
        CHECK_FALSE(overlay.pouch.shown.has_value());
    }
    screen.bindSettings(nullptr);
}

TEST_CASE("the wheel moves the Adventurers' Inn roster by a row of two (OY-334)")
{
    using Input = OpenYAMM::Game::GameplayPartyOverlayInputController;
    // Eleven characters, eight portraits shown: the list ends at 3.
    CHECK_EQ(Input::adventurersInnScrollAfterWheel(0, 11, -1.0f), 2u);
    CHECK_EQ(Input::adventurersInnScrollAfterWheel(2, 11, -1.0f), 3u);
    CHECK_EQ(Input::adventurersInnScrollAfterWheel(3, 11, 1.0f), 2u);
    CHECK_EQ(Input::adventurersInnScrollAfterWheel(1, 11, 1.0f), 0u);
    CHECK_EQ(Input::adventurersInnScrollAfterWheel(0, 11, 1.0f), 0u);
    CHECK_EQ(Input::adventurersInnScrollAfterWheel(0, 20, -3.0f), 6u);
    CHECK_EQ(Input::adventurersInnScrollAfterWheel(4, 11, 0.0f), 3u);
    CHECK_EQ(Input::adventurersInnScrollAfterWheel(0, 8, -1.0f), 0u);
}

TEST_CASE("solo run: a Ctrl click off the action bar goes to the world, and the bar waits for Ctrl pressed anew")
{
    // Ctrl+click is a Thief's steal in the world; the armed bar swallowed it (issue #73).
    using namespace OpenYAMM::Game;
    GameSettings settings;
    settings.soloHudPreview = true;
    GameSession session;
    GameplayScreenRuntime &screen = session.gameplayScreenRuntime();
    screen.bindSettings(&settings);
    REQUIRE(screen.soloHud());

    GameplayInputFrame input = {};
    input.screenWidth = 1600;
    input.screenHeight = 900;
    input.pointerX = 800.0f;
    input.pointerY = 300.0f;
    input.keyboardHeld[SDL_SCANCODE_LCTRL] = true;
    CHECK_FALSE(GameplaySoloBarSelector::handleBarInput(screen, input, 1600, 900, true, true));
    REQUIRE(GameplaySoloBarSelector::armed(screen));

    // The click lands on no key of the bar: it is the world's, and the bar lets go of this press of Ctrl.
    input.leftMouseButton = {.held = true, .pressed = true};
    CHECK_FALSE(GameplaySoloBarSelector::handleBarInput(screen, input, 1600, 900, true, true));
    CHECK_FALSE(GameplaySoloBarSelector::armed(screen));
    CHECK_FALSE(GameplaySoloBarSelector::takesPointer(screen));

    input.leftMouseButton = {.held = true};
    GameplaySoloBarSelector::handleBarInput(screen, input, 1600, 900, true, true);
    CHECK_FALSE(GameplaySoloBarSelector::armed(screen));

    // Ctrl let go and pressed again arms the bar once more.
    input.leftMouseButton = {};
    input.keyboardHeld[SDL_SCANCODE_LCTRL] = false;
    GameplaySoloBarSelector::handleBarInput(screen, input, 1600, 900, true, true);
    input.keyboardHeld[SDL_SCANCODE_LCTRL] = true;
    GameplaySoloBarSelector::handleBarInput(screen, input, 1600, 900, true, true);
    CHECK(GameplaySoloBarSelector::armed(screen));
    screen.bindSettings(nullptr);
}

TEST_CASE("every window over play takes every touch and stops the world, from the one list of them")
{
    // A list of the touch controls' own had missed the loot summary: on a phone its Close took no tap (a Discord
    // report after 3.14). A window added to GameplayModalOverlays needs a row here too.
    using namespace OpenYAMM::Game;
    GameSession session;
    GameplayScreenRuntime &screen = session.gameplayScreenRuntime();
    const std::array<std::pair<const char *, bool *>, 4> windows = {{
        {"loot summary", &screen.lootSummaryOverlay().active},
        {"menu ring", &screen.interactionState().menuRing.open},
        {"formation builder", &screen.interactionState().formationBuilder.open},
        {"solo bar slot selector", &screen.interactionState().soloBarSelector.open},
    }};
    REQUIRE(windows.size() == GameplayModalOverlays::all().size());

    const auto takesEveryTouch = [&screen]()
    {
        const std::vector<GameplayTouchControl> controls = screen.mobileTouchControls(1600, 900);
        return std::any_of(controls.begin(), controls.end(), [](const GameplayTouchControl &control)
        {
            return control.role == GameplayTouchRole::Hud && control.x <= 0 && control.y <= 0
                && control.width >= 1600 && control.height >= 900;
        });
    };
    const auto blocksWorld = [&screen]()
    {
        return GameplayScreenController::gateStandardWorldInput(screen, {.width = 1600, .height = 900}).blocked;
    };

    REQUIRE(screen.currentHudScreenState() == GameplayHudScreenState::Gameplay);
    CHECK_FALSE(screen.modalOverlayOpen());
    CHECK_FALSE(takesEveryTouch());

    for (const auto &[pName, pOpen] : windows)
    {
        CAPTURE(pName);
        *pOpen = true;
        const GameplayModalOverlays::Overlay *pOverlay = GameplayModalOverlays::open(screen);
        REQUIRE(pOverlay != nullptr);
        CHECK(std::string(pOverlay->pName) == pName);
        CHECK(screen.modalOverlayOpen());
        CHECK(takesEveryTouch());
        CHECK(blocksWorld());
        *pOpen = false;
        CHECK_FALSE(GameplayModalOverlays::anyOpen(screen));
    }

    // A scroll being read closes on a tap anywhere.
    screen.readableScrollOverlay().active = true;
    CHECK(screen.modalOverlayOpen());
    CHECK(takesEveryTouch());
}

TEST_CASE("a bow talent finds the bow drawn in the Marksman's blaster, not in the Ranger's (OY-696)")
{
    using namespace OpenYAMM;
    using namespace OpenYAMM::Game;
    constexpr uint32_t HuntingBow = 56;
    constexpr uint32_t Blaster = 866;
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    Engine::AssetFileSystem assets;
    REQUIRE(assets.initialize(sourceRoot, sourceRoot / "assets_dev", Engine::AssetScaleTier::X1, "mm8"));
    std::vector<RulesetDefinition> rulesets;
    std::string error;
    REQUIRE_MESSAGE(loadAvailableRulesets(assets, rulesets, error), error);
    const auto ruleset = std::find_if(rulesets.begin(), rulesets.end(),
        [](const RulesetDefinition &definition) { return definition.id == StandardRulesetId; });
    REQUIRE(ruleset != rulesets.end());
    GameDataLoader loader;
    loader.setActiveRuleset(*ruleset);
    REQUIRE(loader.loadCommonForGameplay(assets));
    GameDataRepository data;
    data.bind(loader);
    GameSession session;
    session.bindDataRepository(&data);
    RulesetSelection selection = session.ruleset();
    selection.options.soloRun = true;
    session.setRuleset(selection);
    GameplayScreenRuntime &screen = session.gameplayScreenRuntime();
    REQUIRE(screen.soloRun());
    Character marksman;
    marksman.className = "Marksman";
    marksman.health = 100;
    Character ranger = marksman;
    ranger.className = "Ranger";
    marksman.equipment.mainHand = Blaster;
    ranger.equipment.mainHand = Blaster;
    ranger.equipment.bow = HuntingBow;
    CHECK(GameplayInteractionController::soloBowTalentDrawn(screen, &marksman));
    CHECK_FALSE(GameplayInteractionController::soloBowTalentDrawn(screen, &ranger));
    // With the bow swapped in both shoot, and so does the Ranger without a main-hand weapon.
    screen.viewModelLink().bowSelected = true;
    CHECK(GameplayInteractionController::soloBowTalentDrawn(screen, &marksman));
    CHECK(GameplayInteractionController::soloBowTalentDrawn(screen, &ranger));
    screen.viewModelLink().bowSelected = false;
    ranger.equipment.mainHand = 0;
    CHECK(GameplayInteractionController::soloBowTalentDrawn(screen, &ranger));
    // A broken blaster shoots nothing, and a party has no drawn bow at all.
    marksman.equipmentRuntime.mainHand.broken = true;
    CHECK_FALSE(GameplayInteractionController::soloBowTalentDrawn(screen, &marksman));
    marksman.equipmentRuntime.mainHand.broken = false;
    selection.options.soloRun = false;
    session.setRuleset(selection);
    CHECK_FALSE(GameplayInteractionController::soloBowTalentDrawn(screen, &marksman));
}
