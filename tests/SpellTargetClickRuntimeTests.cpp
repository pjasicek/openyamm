#include "engine/AssetFileSystem.h"
#include "game/app/GameSession.h"
#include "game/data/GameDataLoader.h"
#include "game/gameplay/GameplayInputController.h"
#include "game/gameplay/GameplayInputFrame.h"
#include "game/gameplay/GameplayInteractionController.h"
#include "game/party/SpellIds.h"
#include "tests/PartySpellTestHarness.h"

#include <doctest/doctest.h>

#include <filesystem>
#include <fstream>
#include <sstream>

using namespace OpenYAMM;
using namespace OpenYAMM::Game;

namespace
{
// A usable object always lies under the crosshair, and a hostile is what a waiting spell's click hits.
struct ClickWorld : Tests::PartySpellTestWorldRuntime
{
    bool worldInspectModeActive() const override
    {
        return true;
    }

    GameplayWorldHit pickMouseInteractionTarget(const GameplayWorldPickRequest &) override
    {
        GameplayWorldHit hit;
        hit.hasHit = true;
        hit.kind = GameplayWorldHitKind::EventTarget;
        hit.eventTarget = GameplayEventTargetHit{};
        return hit;
    }

    GameplayPendingSpellWorldTargetFacts pickPendingSpellWorldTarget(const GameplayWorldPickRequest &) override
    {
        GameplayPendingSpellWorldTargetFacts facts;
        facts.worldHit.hasHit = true;
        facts.worldHit.kind = GameplayWorldHitKind::Actor;
        facts.worldHit.actor = GameplayActorTargetHit{0};
        return facts;
    }
};
} // namespace

TEST_CASE("the click that chose a spell's target does nothing else until it is released (OY-663)")
{
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    Engine::AssetFileSystem assets;
    REQUIRE(assets.initialize(sourceRoot, sourceRoot / "assets_dev", Engine::AssetScaleTier::X1));
    GameDataLoader loader;
    REQUIRE(loader.loadForHeadlessGameplay(assets));
    GameDataRepository data;
    data.bind(loader);
    Party party;
    party.setItemTable(&loader.getItemTable());
    party.seed(Tests::createSpellRegressionPartySeed());
    ClickWorld world;
    world.bindParty(&party);
    world.setPartyPosition(0.0f, 0.0f, 0.0f);
    world.setWorldHitActivationResult(true);
    GameplayRuntimeActorState actor;
    actor.preciseX = 300.0f;
    actor.hostileToParty = true;
    actor.currentHp = actor.maxHp = 50;
    world.addActor(actor);
    GameSession session;
    session.bindDataRepository(&data);
    session.bindActiveWorldRuntime(&world);
    GameplayScreenRuntime &runtime = session.gameplayScreenRuntime();
    GameSettings settings = GameSettings::createDefault();
    settings.smartClick = true;
    KeyboardAction leftAction = KeyboardAction::Attack;

    SUBCASE("a smart click on the attack")
    {
    }
    SUBCASE("a smart click on Use")
    {
        leftAction = KeyboardAction::Use;
    }
    SUBCASE("Use on the left button without smart click")
    {
        settings.smartClick = false;
        leftAction = KeyboardAction::Use;
    }

    settings.keyboard.setBinding(KeyboardAction::Attack, keyboardInputBinding(SDL_SCANCODE_F));
    settings.keyboard.setBinding(KeyboardAction::Use, keyboardInputBinding(SDL_SCANCODE_G));
    settings.keyboard.setBinding(leftAction, mouseButtonInputBinding(SDL_BUTTON_LEFT));
    runtime.bindSettings(&settings);

    const auto frame = [&](bool held, bool pressed)
    {
        GameplayInputFrame input;
        input.screenWidth = 1600;
        input.screenHeight = 900;
        input.pointerX = 800.0f;
        input.pointerY = 450.0f;
        input.leftMouseButton = {held, pressed, !held};
        input.actions[keyboardActionIndex(leftAction)] = input.leftMouseButton;
        // Mouse look, as in play under the modern controls; a waiting spell frees the pointer.
        GameplaySharedInputFrameResult shared;
        shared.mouseLookPolicy.mouseLookActive = !session.gameplayScreenState().pendingSpellTarget().active;
        GameplayInteractionController::updateWorldInteractionFrame(session.gameplayScreenState(),
            session.overlayInteractionState(), runtime, session.gameplaySpellService(), input, shared, false);
    };

    PartySpellCastRequest request;
    request.casterMemberIndex = 3;
    request.spellId = spellIdValue(SpellId::FireBolt);
    request.skillLevelOverride = 5;
    request.skillMasteryOverride = SkillMastery::Normal;
    request.bypassRequiredMastery = true;
    session.gameplaySpellService().armPendingTargetSelection(
        runtime, request, PartySpellCastTargetKind::Actor, "Fire Bolt");
    frame(false, false);
    REQUIRE(session.gameplayScreenState().pendingSpellTarget().active);

    frame(true, true);
    REQUIRE_FALSE(session.gameplayScreenState().pendingSpellTarget().active);

    for (int index = 0; index < 10; ++index)
    {
        frame(true, false);
    }

    CHECK_EQ(world.activatedWorldHitCount(), 0);

    // The next click is an ordinary one and uses the object.
    frame(false, false);
    CHECK_EQ(world.activatedWorldHitCount(), 0);
    frame(true, true);
    frame(true, false);
    CHECK_EQ(world.activatedWorldHitCount(), 1);
}

namespace
{
struct NoScene : IGameplayOverlaySceneAdapter
{
    float gameplayCameraYawRadians() const override
    {
        return 0.0f;
    }

    void executeActiveDialogAction() override
    {
    }

    bool tryCastSpellRequest(const PartySpellCastRequest &, const std::string &) override
    {
        ++casts;
        return false;
    }

    bool trySaveToSelectedGameSlot() override
    {
        return false;
    }

    int casts = 0;
};

// A game in play whose input goes through the frame's own path (GameSession calls the same function).
struct InputGame
{
    InputGame()
    {
        const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
        REQUIRE(assets.initialize(sourceRoot, sourceRoot / "assets_dev", Engine::AssetScaleTier::X1));
        REQUIRE(loader.loadForHeadlessGameplay(assets));
        data.bind(loader);
        party.setItemTable(&loader.getItemTable());
        party.seed(Tests::createSpellRegressionPartySeed());
        world.bindParty(&party);
        session.bindDataRepository(&data);
        session.bindActiveWorldRuntime(&world);
        runtime().bindSceneAdapter(&scene);
        runtime().bindSettings(&settings);
        input.screenWidth = 1600;
        input.screenHeight = 900;
    }

    ~InputGame()
    {
        runtime().bindSceneAdapter(nullptr);
        runtime().bindSettings(nullptr);
    }

    GameplayScreenRuntime &runtime()
    {
        return session.gameplayScreenRuntime();
    }

    GameplaySharedInputFrameResult frame()
    {
        return GameplayInputController::updateSharedGameplayInputFrame(session.gameplayScreenState(), runtime(),
            session.gameplaySpellService(),
            GameplaySharedInputFrameConfig{
                .pKeyboardState = input.keyboardState(),
                .pInputFrame = &input,
                .screenWidth = input.screenWidth,
                .screenHeight = input.screenHeight,
                .pointerX = input.pointerX,
                .pointerY = input.pointerY,
                .leftButtonPressed = input.leftMouseButton.held,
                .hasReadyMember = true,
                .canBeginQuickCast = true,
            });
    }

    // The member key pressed and let go.
    void pressTab()
    {
        input.actions[keyboardActionIndex(KeyboardAction::CharCycle)] = {.held = true, .pressed = true};
        frame();
        input.actions[keyboardActionIndex(KeyboardAction::CharCycle)] = {.released = true};
        frame();
    }

    Engine::AssetFileSystem assets;
    GameDataLoader loader;
    GameDataRepository data;
    Party party;
    Tests::PartySpellTestWorldRuntime world;
    NoScene scene;
    GameSettings settings = GameSettings::createDefault();
    GameSession session;
    GameplayInputFrame input;
};
} // namespace

TEST_CASE("Tab and Shift+Tab step through the party in the game's own input frame (OY-862)")
{
    InputGame game;
    Character *pBlocked = game.party.member(1);
    REQUIRE(pBlocked != nullptr);
    REQUIRE_EQ(game.party.activeMemberIndex(), 0);

    SUBCASE("in play")
    {
        game.pressTab();
        CHECK_EQ(game.party.activeMemberIndex(), 1);
        game.input.keyboardHeld[SDL_SCANCODE_LSHIFT] = true;
        game.pressTab();
        CHECK_EQ(game.party.activeMemberIndex(), 0);
        game.pressTab();
        CHECK_EQ(game.party.activeMemberIndex(), 3);

        // Walking or running with Shift held, the key steps forward.
        game.input.actions[keyboardActionIndex(KeyboardAction::Forward)].held = true;
        game.pressTab();
        CHECK_EQ(game.party.activeMemberIndex(), 0);
    }
    SUBCASE("in play past a member who cannot act")
    {
        pBlocked->conditions.set(static_cast<size_t>(CharacterCondition::Petrified));
        game.pressTab();
        CHECK_EQ(game.party.activeMemberIndex(), 2);
        game.input.keyboardHeld[SDL_SCANCODE_LSHIFT] = true;
        game.pressTab();
        CHECK_EQ(game.party.activeMemberIndex(), 0);
    }
    SUBCASE("on the inventory page, which shows every member")
    {
        pBlocked->conditions.set(static_cast<size_t>(CharacterCondition::Petrified));
        GameplayUiController::CharacterScreenState &screen = game.runtime().characterScreen();
        screen.open = true;
        screen.page = GameplayUiController::CharacterPage::Inventory;
        screen.source = GameplayUiController::CharacterScreenSource::Party;
        screen.sourceIndex = 0;
        game.pressTab();
        CHECK_EQ(screen.sourceIndex, 1);
        game.input.keyboardHeld[SDL_SCANCODE_LSHIFT] = true;
        game.pressTab();
        CHECK_EQ(screen.sourceIndex, 0);
        game.pressTab();
        CHECK_EQ(screen.sourceIndex, 3);
    }
}

TEST_CASE("a screen closed and opened again finds the pointer where it was (OY-677)")
{
    using Share = GameplayMouseLookPointer::Share;
    InputGame game;
    game.settings.controlScheme = ControlScheme::Modern;
    GameplayMouseLookPointer pointer;
    Share mouse = GameplayMouseLookPointer::Middle;
    bool relativeMode = true;
    uint64_t tick = 1'000;

    // The views' part (syncGameplayMouseLookMode), which needs a focused window: after the frame's input it goes by
    // this frame's mouse look and the screen left open.
    const auto frame = [&]()
    {
        const bool mouseLook = game.frame().mouseLookPolicy.mouseLookActive;
        const bool screenOpen = game.runtime().currentHudScreenState() != GameplayHudScreenState::Gameplay;
        tick += 16;

        if (relativeMode && !mouseLook)
        {
            mouse = pointer.mouseLookEnded(screenOpen, tick);
        }
        else if (!mouseLook && screenOpen)
        {
            pointer.overScreen(mouse, tick);
        }

        relativeMode = mouseLook;
    };
    const auto openInventory = [&]()
    {
        GameplayUiController::CharacterScreenState &screen = game.runtime().characterScreen();
        screen.open = true;
        screen.page = GameplayUiController::CharacterPage::Inventory;
        frame();
        frame();
        REQUIRE_FALSE(relativeMode);
    };
    const auto closeWithEscape = [&]()
    {
        game.input.keyboardHeld[SDL_SCANCODE_ESCAPE] = true;
        frame();
        // The frame that closes the screen: play is back while mouse look is still off.
        REQUIRE(game.runtime().currentHudScreenState() == GameplayHudScreenState::Gameplay);
        CHECK_FALSE(relativeMode);
        game.input.keyboardHeld[SDL_SCANCODE_ESCAPE] = false;
        frame();
        CHECK(relativeMode);
    };

    frame();
    REQUIRE(relativeMode);
    openInventory();
    CHECK(mouse == GameplayMouseLookPointer::Middle);
    const Share left = {0.25f, 0.75f};
    mouse = left;
    frame();
    closeWithEscape();
    mouse = GameplayMouseLookPointer::Middle;
    tick += 5'000;
    openInventory();
    CHECK(mouse == left);
    closeWithEscape();
    tick += 11'000;
    openInventory();
    CHECK(mouse == GameplayMouseLookPointer::Middle);
}

TEST_CASE("the click that chose a spell's target starts no quick cast until it is released (OY-663)")
{
    ClickWorld world;
    InputGame game;
    world.bindParty(&game.party);
    world.setPartyPosition(0.0f, 0.0f, 0.0f);
    GameplayRuntimeActorState actor;
    actor.preciseX = 300.0f;
    actor.hostileToParty = true;
    actor.currentHp = actor.maxHp = 50;
    world.addActor(actor);
    game.session.bindActiveWorldRuntime(&world);
    std::ifstream layoutFile(
        std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/engine/ui/gameplay/gameplay.yml");
    std::ostringstream layoutText;
    layoutText << layoutFile.rdbuf();
    REQUIRE(game.session.gameplayUiRuntime().layoutManager().loadLayoutText("gameplay.yml", layoutText.str()));

    for (size_t index = 0; index < game.party.members().size(); ++index)
    {
        Character *pMember = game.party.member(index);
        pMember->skills["BodyMagic"] = {"BodyMagic", 5, SkillMastery::Normal};
        pMember->learnSpell(spellIdValue(SpellId::Heal));
        pMember->quickSpellName = "Heal";
        pMember->extraQuickSpellNames[0] = "Heal";
        pMember->health = 10;
    }

    KeyboardAction action = KeyboardAction::CastReady;
    bool onLeftButton = true;
    bool onPortrait = false;

    SUBCASE("a monster is the target, Cast Ready on the left button")
    {
    }
    SUBCASE("a portrait is the target, Cast Ready on the left button")
    {
        onPortrait = true;
    }
    SUBCASE("a monster is the target, an extra quick spell on the left button")
    {
        action = KeyboardAction::QuickSpell1;
    }
    SUBCASE("a portrait is the target, an extra quick spell on the left button")
    {
        action = KeyboardAction::QuickSpell1;
        onPortrait = true;
    }
    SUBCASE("a portrait is the target, Upkeep on the left button")
    {
        action = KeyboardAction::Upkeep;
        onPortrait = true;
    }
    SUBCASE("a key bound to Cast Ready is not held back")
    {
        onLeftButton = false;
        onPortrait = true;
    }

    game.settings.keyboard.setBinding(KeyboardAction::Attack, keyboardInputBinding(SDL_SCANCODE_F));
    game.settings.keyboard.setBinding(
        action, onLeftButton ? mouseButtonInputBinding(SDL_BUTTON_LEFT) : keyboardInputBinding(SDL_SCANCODE_C));
    game.input.pointerX = 800.0f;
    game.input.pointerY = 450.0f;

    if (onPortrait)
    {
        const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> face =
            game.runtime().resolvePartyPortraitRect(game.input.screenWidth, game.input.screenHeight, 1);
        REQUIRE(face.has_value());
        game.input.pointerX = face->x + face->width * 0.5f;
        game.input.pointerY = face->y + face->height * 0.5f;
    }

    const auto frame = [&](bool held, bool pressed)
    {
        game.input.leftMouseButton = {held, pressed, !held};
        game.input.actions[keyboardActionIndex(action)] =
            onLeftButton ? game.input.leftMouseButton : GameplayButtonInputState{.held = held && !pressed};
        const GameplaySharedInputFrameResult shared = game.frame();
        GameplayInteractionController::updateWorldInteractionFrame(game.session.gameplayScreenState(),
            game.session.overlayInteractionState(), game.runtime(), game.session.gameplaySpellService(), game.input,
            shared, false);
    };
    const auto castStarted = [&]()
    {
        GameplayScreenState &state = game.session.gameplayScreenState();
        return game.scene.casts > 0 || state.quickSpellState().castLatch || state.upkeepActionState().latch;
    };

    PartySpellCastRequest request;
    request.casterMemberIndex = 3;
    request.spellId = spellIdValue(onPortrait ? SpellId::Heal : SpellId::FireBolt);
    request.skillLevelOverride = 5;
    request.skillMasteryOverride = SkillMastery::Normal;
    request.bypassRequiredMastery = true;
    game.session.gameplaySpellService().armPendingTargetSelection(game.runtime(), request,
        onPortrait ? PartySpellCastTargetKind::Character : PartySpellCastTargetKind::Actor,
        onPortrait ? "Heal" : "Fire Bolt");
    frame(false, false);
    REQUIRE(game.session.gameplayScreenState().pendingSpellTarget().active);

    frame(true, true);
    REQUIRE_FALSE(game.session.gameplayScreenState().pendingSpellTarget().active);
    REQUIRE_FALSE(castStarted());
    // The next member is ready while the button is still down.
    game.party.setActiveMemberIndex(0);

    for (int index = 0; index < 10; ++index)
    {
        frame(true, false);
    }

    CHECK_EQ(castStarted(), !onLeftButton);

    if (!onLeftButton)
    {
        return;
    }

    // The next click is an ordinary one and casts.
    frame(false, false);
    CHECK_FALSE(castStarted());
    game.input.pointerX = 800.0f;
    game.input.pointerY = 450.0f;
    frame(true, true);
    CHECK(castStarted());
}

TEST_CASE("the spell target prompt names the buttons of what drives the pointer (OY-1150)")
{
    InputGame game;
    PartySpellCastRequest request;
    request.casterMemberIndex = 0;
    request.spellId = spellIdValue(SpellId::Heal);
    GameplaySpellService &service = game.session.gameplaySpellService();
    service.armPendingTargetSelection(game.runtime(), request, PartySpellCastTargetKind::Character, "Heal");
    game.session.bindCurrentGameplayInputFrame(&game.input);
    const std::string select = "Select character for Heal";

    // A pad that is only connected does not change the mouse's words.
    game.input.gamepadConnected = true;
    CHECK_EQ(service.pendingTargetSelectionPromptText(true), select + "  LMB cast  Esc cancel");

    game.input.gamepadPointerActive = true;
    CHECK_EQ(service.pendingTargetSelectionPromptText(true), select + "  A cast  B cancel");
    CHECK_EQ(service.pendingTargetSelectionPromptText(false), select);

    game.input.gamepadStyle = GamepadStyle::PlayStation;
    CHECK_EQ(service.pendingTargetSelectionPromptText(true), select + "  Cross cast  Circle cancel");

    // The Button names setting goes before the pad's own family, and swapped buttons show each other's name.
    game.settings.gamepad.prompts = "xbox";
    game.settings.gamepad.swapAb = true;
    CHECK_EQ(service.pendingTargetSelectionPromptText(true), select + "  B cast  A cancel");
    game.session.bindCurrentGameplayInputFrame(nullptr);
}
