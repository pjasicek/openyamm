#pragma once

#include "game/events/EventRuntime.h"
#include "game/fx/TimeStopScreenEffect.h"
#include "game/gameplay/GameplayProjectileService.h"
#include "game/gameplay/GameplayRuntimeInterfaces.h"
#include "game/party/PartySpellSystem.h"
#include "game/tables/PortraitFxEventTable.h"

#include <array>
#include <cstdint>
#include <optional>
#include <string>
#include <unordered_map>
#include <vector>

namespace OpenYAMM::Engine
{
class AssetFileSystem;
}

namespace OpenYAMM::Game
{
class GameSession;
class GameplayScreenRuntime;
class WorldFxSystem;

class GameplayFxService
{
public:
    struct GameplayScreenOverlayState
    {
        float remainingSeconds = 0.0f;
        float durationSeconds = 0.0f;
        float peakAlpha = 0.0f;
        uint32_t colorAbgr = 0x00000000u;
    };

    explicit GameplayFxService(GameSession &session);

    void clear();
    void syncProjectilePresentation();
    void setBlasterMuzzle(std::optional<std::array<float, 2>> screenPoint);
    std::optional<GameplayWorldPoint> blasterSource(const IGameplayWorldRuntime &world) const;
    void noteBlasterShot(const IGameplayWorldRuntime &world, uint32_t firstProjectileId);
    GameplayProjectileService::ProjectileImpactSpawnResult spawnProjectileImpactVisual(
        const GameplayProjectileService::ProjectileState &projectile,
        const GameplayProjectileService::ProjectileImpactVisualDefinition &definition,
        float x,
        float y,
        float z,
        bool centerVertically,
        size_t targetActorIndex = static_cast<size_t>(-1));
    GameplayProjectileService::ProjectileImpactSpawnResult spawnWaterSplashImpactVisual(
        const GameplayProjectileService::ProjectileImpactVisualDefinition &definition,
        float x,
        float y,
        float z);
    GameplayProjectileService::ProjectileImpactSpawnResult spawnImmediateSpellImpactVisual(
        const GameplayProjectileService::ProjectileImpactVisualDefinition &definition,
        int sourceSpellId,
        const std::string &sourceObjectName,
        const std::string &sourceObjectSpriteName,
        float x,
        float y,
        float z,
        bool centerVertically,
        bool freezeAnimation,
        size_t targetActorIndex = static_cast<size_t>(-1));
    void triggerPortraitEventFxWithoutSpeech(
        GameplayScreenRuntime &runtime,
        size_t memberIndex,
        PortraitFxEventKind kind) const;
    void triggerPortraitSpellFx(const PartySpellCastResult &result) const;
    void triggerSpellHud(uint32_t spellId, const std::vector<size_t> &healed = {});
    void renderSpellHud(GameplayScreenRuntime &runtime, int width, int height) const;
    void triggerGameplayScreenOverlay(const PartySpellCastResult::ScreenOverlayRequest &request);
    void advanceGameplayScreenOverlay(float deltaSeconds);
    void renderGameplayScreenOverlay(GameplayScreenRuntime &runtime, int width, int height) const;
    // Time Stop's creation, held look and shatter for the world's screen pass (CinematicGrading::setTimeStopScreen),
    // as of the last frame's update.
    TimeStopScreenState timeStopScreen(int width, int height) const;
    // Spawns a named effect on a surface point with its local +Z along the outward normal (melee contact blood,
    // sparks, chips).
    void queueSurfaceEffect(
        const std::string &effectId,
        const std::array<float, 3> &contactPosition,
        const std::array<float, 3> &outwardNormal,
        float scale);
    // Spawns a named effect from the library on the next world FX update.
    void queueWorldEffect(
        const std::string &effectId,
        const std::array<float, 3> &position,
        const std::array<float, 4> &rotation,
        float scale);
    // A spell's visual leap from a point to a creature on the next world FX update (WorldFxSystem::spawnSpellJumpFx:
    // Thunder Rune's lightning jumping from the struck monster to the next).
    void queueSpellJump(
        uint32_t spellId,
        const std::array<float, 3> &origin,
        size_t targetActorIndex,
        const std::array<float, 3> &target);
    void consumePendingEventFxRequests(GameplayScreenRuntime &runtime) const;
    void consumePendingWorldFxRequests(
        EventRuntimeState *pEventRuntimeState,
        WorldFxSystem &worldFxSystem,
        Engine::AssetFileSystem &assetFileSystem);
    const std::vector<GameplayProjectilePresentationState> &activeProjectilePresentationStates() const;
    const std::vector<GameplayProjectileImpactPresentationState> &activeProjectileImpactPresentationStates() const;
    const std::vector<GameplayProjectileEndPresentationState> &endedProjectilePresentationStates() const;

private:
    struct PendingWorldEffect
    {
        std::string id;
        std::array<float, 3> position = {};
        std::array<float, 4> rotation = {0.0f, 0.0f, 0.0f, 1.0f};
        float scale = 1.0f;
        uint32_t seed = 1;
    };

    struct PendingSpellJump
    {
        uint32_t spellId = 0;
        std::array<float, 3> origin = {};
        size_t targetActorIndex = 0;
        std::array<float, 3> target = {};
        uint32_t seed = 1;
    };

    void consumePendingPortraitEventFxRequest(
        GameplayScreenRuntime &runtime,
        const EventRuntimeState::PortraitFxRequest &request) const;
    void consumePendingSpellFxRequest(
        GameplayScreenRuntime &runtime,
        const EventRuntimeState::SpellFxRequest &request) const;
    // Time Stop (ARCANE_IMPLEMENTATION.md phases 2B and 4), read from the active world each frame: its loop, the
    // ticks of its seconds and the shatter's sound, timed by m_timeStopScreen (the world's screen pass draws the
    // creation, the drained world and the shatter); and on the HUD the dial top centre.
    void updateTimeStopPresentation(float deltaSeconds);
    void renderTimeStopOverlay(GameplayScreenRuntime &runtime, int width, int height) const;
    // A solo hero's Arcane Missiles channel (Character::channelledSpellId on the active member) hums in a loop while
    // it lasts.
    void updateChannelSound();

    GameSession &m_session;
    GameplayScreenOverlayState m_gameplayScreenOverlayState;
    struct SpellHud
    {
        uint32_t spellId = 0;
        float elapsed = 0.0f;
        std::vector<size_t> healed;
    };
    SpellHud m_spellHud;
    struct BlasterLaunch
    {
        std::array<float, 3> eye;
        std::array<float, 3> source;
        float anchorOffset;
        bool started = false;
    };
    std::optional<std::array<float, 2>> m_blasterMuzzle;
    std::unordered_map<uint32_t, BlasterLaunch> m_blasterLaunches;
    std::vector<GameplayProjectilePresentationState> m_activeProjectilePresentationStates;
    std::vector<GameplayProjectileImpactPresentationState> m_activeProjectileImpactPresentationStates;
    std::vector<GameplayProjectileEndPresentationState> m_endedProjectilePresentationStates;
    std::vector<PendingWorldEffect> m_pendingWorldEffects;
    std::vector<PendingSpellJump> m_pendingSpellJumps;
    uint32_t m_nextWorldEffectSeed = 1;
    TimeStopScreenTimeline m_timeStopScreen;
    uint64_t m_timeStopLoopInstance = 0;
    // The whole seconds left the last tick sounded for.
    int m_timeStopTickedSecond = 0;
    uint64_t m_channelLoopInstance = 0;
};
}
