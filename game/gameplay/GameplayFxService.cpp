#include "game/gameplay/GameplayFxService.h"

#include "game/app/GameSession.h"
#include "game/audio/GameAudioSystem.h"
#include "game/fx/WorldFxSystem.h"
#include "game/fx/ParticleRecipes.h"
#include "game/gameplay/GameplayScreenRuntime.h"
#include "game/gameplay/ViewModelPoint.h"
#include "game/party/Party.h"
#include "game/party/SpellIds.h"
#include "game/ui/GameplayObsidianPainter.h"
#include "game/ui/GameplayUiSkin.h"
#include "game/ui/MinimapClusterLayout.h"

#include "engine/AssetFileSystem.h"
#include "engine/models/ModelAnimation.h"

#include <algorithm>
#include <cmath>
#include <iostream>
#include <string>
#include <utility>

namespace OpenYAMM::Game
{
namespace
{
constexpr float Pi = 3.14159265358979323846f;
constexpr float NormalEpsilonSquared = 1.0e-8f;
// Time Stop's sounds (assets_dev/engine/data_tables/sounds.txt, the Arcane school's rows).
constexpr uint32_t TimeStopLoopSoundId = 47016;
constexpr uint32_t TimeStopTickSoundId = 47017;
constexpr uint32_t TimeStopFinalTickSoundId = 47018;
constexpr uint32_t TimeStopEndSoundId = 47019;
constexpr uint32_t ArcaneMissilesChannelSoundId = 47022;
// The last seconds that tick with the final tick.
constexpr int TimeStopFinalTickSeconds = 3;
// Its pictures (assets_dev/engine/icons_x2): the dial and its hand on the HUD, the great clock sigil of the creation
// (drawn by the world's screen pass).
constexpr char TimeStopDialTexture[] = "hud_time_stop_dial";
constexpr char TimeStopHandTexture[] = "hud_time_stop_hand";
constexpr char TimeStopSigilTexture[] = "time_stop_sigil";

uint32_t withAlpha(uint32_t colorAbgr, uint8_t alpha)
{
    return (colorAbgr & 0x00ffffffu) | (static_cast<uint32_t>(alpha) << 24);
}

std::optional<std::array<float, 4>> rotationFromPositiveZ(const std::array<float, 3> &direction)
{
    const float lengthSquared = direction[0] * direction[0]
        + direction[1] * direction[1]
        + direction[2] * direction[2];
    if (!std::isfinite(lengthSquared) || lengthSquared <= NormalEpsilonSquared)
    {
        return std::nullopt;
    }

    const float inverseLength = 1.0f / std::sqrt(lengthSquared);
    const std::array<float, 3> normal = {
        direction[0] * inverseLength,
        direction[1] * inverseLength,
        direction[2] * inverseLength,
    };
    if (normal[2] < -0.9999f)
    {
        return std::array<float, 4>{1.0f, 0.0f, 0.0f, 0.0f};
    }

    std::array<float, 4> rotation = {-normal[1], normal[0], 0.0f, 1.0f + normal[2]};
    const float quaternionLength = std::sqrt(
        rotation[0] * rotation[0]
        + rotation[1] * rotation[1]
        + rotation[2] * rotation[2]
        + rotation[3] * rotation[3]);
    for (float &component : rotation)
    {
        component /= quaternionLength;
    }
    return rotation;
}
}

GameplayFxService::GameplayFxService(GameSession &session)
    : m_session(session)
{
}

void GameplayFxService::clear()
{
    if (m_timeStopLoopInstance != 0)
    {
        if (GameAudioSystem *pAudioSystem = m_session.gameplayScreenRuntime().audioSystem())
        {
            pAudioSystem->stopSoundInstance(m_timeStopLoopInstance);
        }
    }

    m_timeStopScreen.clear();
    m_timeStopLoopInstance = 0;
    m_timeStopTickedSecond = 0;
    m_gameplayScreenOverlayState = {};
    m_spellHud = {};
    m_blasterMuzzle.reset();
    m_blasterLaunches.clear();
    m_activeProjectilePresentationStates.clear();
    m_activeProjectileImpactPresentationStates.clear();
    m_endedProjectilePresentationStates.clear();
    m_pendingWorldEffects.clear();
    m_pendingSpellJumps.clear();
    m_nextWorldEffectSeed = 1;
}

void GameplayFxService::setBlasterMuzzle(std::optional<std::array<float, 2>> screenPoint)
{
    m_blasterMuzzle = screenPoint;
}

std::optional<GameplayWorldPoint> GameplayFxService::blasterSource(const IGameplayWorldRuntime &world) const
{
    if (!m_blasterMuzzle || m_session.gameplayProjectileService().spawningPlayer() != LocalPlayer)
    {
        return std::nullopt;
    }

    // Like a casting hand, the muzzle stays inside the party radius so a wall still stops the shot.
    const auto source = viewModelWorldPoint(*m_blasterMuzzle, 32.0f, {world.partyX(), world.partyY(), world.partyEyeZ()},
        world.gameplayCameraYawRadians(), world.gameplayCameraPitchRadians(), world.gameplayViewAspectRatio(),
        world.gameplayViewVerticalFovDegrees());
    return GameplayWorldPoint{source[0], source[1], source[2]};
}

void GameplayFxService::noteBlasterShot(const IGameplayWorldRuntime &world, uint32_t firstProjectileId)
{
    if (!m_blasterMuzzle)
    {
        return;
    }
    for (const auto &shot : m_session.gameplayProjectileService().projectiles())
    {
        if (shot.projectileId >= firstProjectileId && shot.sourcePlayer == LocalPlayer
            && shot.sourceKind == GameplayProjectileService::ProjectileState::SourceKind::Party && shot.spellId == 0)
        {
            const auto recipe = FxRecipes::classifyProjectileRecipe(
                shot.spellId, shot.objectName, shot.objectSpriteName, shot.objectFlags);
            m_blasterLaunches[shot.projectileId] = {
                {world.partyX(), world.partyY(), world.partyEyeZ()}, {shot.sourceX, shot.sourceY, shot.sourceZ},
                FxRecipes::projectileRecipeAnchorOffset(recipe, shot.radius, shot.height)};
        }
    }
}

void GameplayFxService::syncProjectilePresentation()
{
    m_activeProjectilePresentationStates.clear();
    m_activeProjectileImpactPresentationStates.clear();

    m_session.gameplayProjectileService().collectProjectilePresentationState(
        m_activeProjectilePresentationStates,
        m_activeProjectileImpactPresentationStates);
    m_endedProjectilePresentationStates = m_session.gameplayProjectileService().takeEndedProjectiles();

    for (auto it = m_blasterLaunches.begin(); it != m_blasterLaunches.end();)
    {
        auto &shots = m_activeProjectilePresentationStates;
        const auto shot = std::find_if(shots.begin(), shots.end(),
            [&](const auto &state) { return state.projectileId == it->first; });
        if (shot == shots.end())
        {
            it = m_blasterLaunches.erase(it);
            continue;
        }
        BlasterLaunch &launch = it->second;
        // Seed the ribbon at release even if simulation advanced before the first draw.
        if (!launch.started)
        {
            launch.started = true;
            shot->x = launch.source[0];
            shot->y = launch.source[1];
            shot->z = launch.source[2];
        }
        // Keep a world-sized glow from filling the screen. Move it only along the ray through the
        // actual bolt so the projected heading never changes, even beyond the picked aim point.
        const auto &eye = launch.eye;
        const float distance = std::hypot(shot->x - eye[0], shot->y - eye[1], shot->z - eye[2]);
        constexpr float MinGlowDistance = 192.0f;
        if (distance > 0.0f && distance < MinGlowDistance)
        {
            const float scale = MinGlowDistance / distance;
            shot->x = eye[0] + (shot->x - eye[0]) * scale;
            shot->y = eye[1] + (shot->y - eye[1]) * scale;
            shot->z = eye[2] + (shot->z - eye[2]) * scale;
        }
        shot->z -= launch.anchorOffset;
        ++it;
    }
}

GameplayProjectileService::ProjectileImpactSpawnResult GameplayFxService::spawnProjectileImpactVisual(
    const GameplayProjectileService::ProjectileState &projectile,
    const GameplayProjectileService::ProjectileImpactVisualDefinition &definition,
    float x,
    float y,
    float z,
    bool centerVertically,
    size_t targetActorIndex)
{
    return m_session.gameplayProjectileService().spawnProjectileImpactVisual(
        projectile,
        definition,
        x,
        y,
        z,
        centerVertically,
        targetActorIndex);
}

GameplayProjectileService::ProjectileImpactSpawnResult GameplayFxService::spawnWaterSplashImpactVisual(
    const GameplayProjectileService::ProjectileImpactVisualDefinition &definition,
    float x,
    float y,
    float z)
{
    return m_session.gameplayProjectileService().spawnWaterSplashImpactVisual(definition, x, y, z);
}

GameplayProjectileService::ProjectileImpactSpawnResult GameplayFxService::spawnImmediateSpellImpactVisual(
    const GameplayProjectileService::ProjectileImpactVisualDefinition &definition,
    int sourceSpellId,
    const std::string &sourceObjectName,
    const std::string &sourceObjectSpriteName,
    float x,
    float y,
    float z,
    bool centerVertically,
    bool freezeAnimation,
    size_t targetActorIndex)
{
    return m_session.gameplayProjectileService().spawnImmediateSpellImpactVisual(
        definition,
        sourceSpellId,
        sourceObjectName,
        sourceObjectSpriteName,
        x,
        y,
        z,
        centerVertically,
        freezeAnimation,
        targetActorIndex);
}

void GameplayFxService::triggerPortraitEventFxWithoutSpeech(
    GameplayScreenRuntime &runtime,
    size_t memberIndex,
    PortraitFxEventKind kind) const
{
    GameplayUiRuntime &uiRuntime = m_session.gameplayUiRuntime();
    const PortraitFxEventEntry *pEntry = uiRuntime.findPortraitFxEvent(kind);

    if (pEntry == nullptr)
    {
        return;
    }

    uiRuntime.triggerPortraitFxAnimation(pEntry->animationName, {memberIndex});

    if (pEntry->faceAnimationId.has_value())
    {
        runtime.triggerPortraitFaceAnimation(memberIndex, *pEntry->faceAnimationId);
    }

    if (runtime.audioSystem() == nullptr)
    {
        return;
    }

    switch (kind)
    {
        case PortraitFxEventKind::AutoNote:
        case PortraitFxEventKind::QuestComplete:
        case PortraitFxEventKind::StatIncrease:
        case PortraitFxEventKind::StatBaseIncrease:
            runtime.audioSystem()->playCommonSound(SoundId::Quest, GameAudioSystem::PlaybackGroup::Ui);
            break;

        case PortraitFxEventKind::AwardGain:
            runtime.audioSystem()->playCommonSound(SoundId::Chimes, GameAudioSystem::PlaybackGroup::Ui);
            break;

        case PortraitFxEventKind::StatDecrease:
        case PortraitFxEventKind::Disease:
        case PortraitFxEventKind::MonsterSpecial:
        case PortraitFxEventKind::None:
            break;
    }
}

void GameplayFxService::triggerPortraitSpellFx(const PartySpellCastResult &result) const
{
    m_session.gameplayUiRuntime().triggerPortraitSpellFx(result);
}

void GameplayFxService::triggerGameplayScreenOverlay(
    const PartySpellCastResult::ScreenOverlayRequest &request)
{
    m_gameplayScreenOverlayState.colorAbgr = request.colorAbgr;
    m_gameplayScreenOverlayState.durationSeconds = std::max(request.durationSeconds, 0.0f);
    m_gameplayScreenOverlayState.remainingSeconds = m_gameplayScreenOverlayState.durationSeconds;
    m_gameplayScreenOverlayState.peakAlpha = std::clamp(request.peakAlpha, 0.0f, 1.0f);
}

void GameplayFxService::advanceGameplayScreenOverlay(float deltaSeconds)
{
    updateTimeStopPresentation(deltaSeconds);
    updateChannelSound();
    if (m_spellHud.spellId && (m_spellHud.elapsed += std::max(0.0f, deltaSeconds)) >= 0.9f)
    {
        m_spellHud = {};
    }

    if (m_gameplayScreenOverlayState.remainingSeconds <= 0.0f)
    {
        return;
    }

    m_gameplayScreenOverlayState.remainingSeconds =
        std::max(0.0f, m_gameplayScreenOverlayState.remainingSeconds - std::max(deltaSeconds, 0.0f));
}

void GameplayFxService::updateChannelSound()
{
    const Party *pParty = m_session.gameplayScreenRuntime().partyReadOnly();
    const Character *pMember = pParty != nullptr ? pParty->activeMember() : nullptr;
    const bool channelling = pMember != nullptr && pMember->channelledSpellId != 0;
    GameAudioSystem *pAudioSystem = m_session.gameplayScreenRuntime().audioSystem();

    if (pAudioSystem == nullptr)
    {
        return;
    }

    if (channelling && m_channelLoopInstance == 0)
    {
        m_channelLoopInstance = pAudioSystem->playSoundInstance(
            ArcaneMissilesChannelSoundId, GameAudioSystem::PlaybackGroup::Ui, std::nullopt, true);
    }
    else if (!channelling && m_channelLoopInstance != 0)
    {
        pAudioSystem->stopSoundInstance(m_channelLoopInstance);
        m_channelLoopInstance = 0;
    }
}

void GameplayFxService::updateTimeStopPresentation(float deltaSeconds)
{
    const IGameplayWorldRuntime *pWorldRuntime = m_session.activeWorldRuntime();
    const std::pair<float, float> seconds =
        pWorldRuntime != nullptr ? pWorldRuntime->timeStopSeconds() : std::pair<float, float>{0.0f, 0.0f};
    const bool active = seconds.first > 0.0f && seconds.second > 0.0f;
    GameAudioSystem *pAudioSystem = m_session.gameplayScreenRuntime().audioSystem();
    const TimeStopScreenTimeline::Events events =
        m_timeStopScreen.update(seconds.first, seconds.second, deltaSeconds);

    if (events.started)
    {
        // The sigil is decoded now, on the cast's frame, rather than on the impact's flash 1.1 s later (about 40 ms
        // for the 1024 px picture the first time in a session).
        m_session.gameplayUiRuntime().ensureHudTextureLoaded(TimeStopSigilTexture);
        m_timeStopTickedSecond = int(std::ceil(seconds.first));
        if (m_timeStopLoopInstance == 0 && pAudioSystem != nullptr)
        {
            m_timeStopLoopInstance = pAudioSystem->playSoundInstance(
                TimeStopLoopSoundId, GameAudioSystem::PlaybackGroup::Ui, std::nullopt, true);
        }
    }
    else if (active && m_timeStopScreen.holding())
    {
        // A tick for each whole second that runs out; the last ones with the final tick.
        const int second = int(std::ceil(seconds.first));

        if (second < m_timeStopTickedSecond)
        {
            m_timeStopTickedSecond = second;

            if (pAudioSystem != nullptr && second >= 1)
            {
                pAudioSystem->playSound(second <= TimeStopFinalTickSeconds ? TimeStopFinalTickSoundId
                                                                          : TimeStopTickSoundId,
                    GameAudioSystem::PlaybackGroup::Ui);
            }
        }
    }

    if (events.shatterStarted)
    {
        // The shatter: its sound starts now so that its break lands as the world's stop runs out
        // (TimeStopEndShatterSeconds); the world's screen pass cracks and breaks the picture on the same clock.
        if (pAudioSystem != nullptr)
        {
            if (m_timeStopLoopInstance != 0)
            {
                pAudioSystem->stopSoundInstance(m_timeStopLoopInstance);
            }

            pAudioSystem->playSound(TimeStopEndSoundId, GameAudioSystem::PlaybackGroup::Ui);
        }

        m_timeStopLoopInstance = 0;
    }
}

TimeStopScreenState GameplayFxService::timeStopScreen(int width, int height) const
{
    if (!m_timeStopScreen.shown() || width <= 0 || height <= 0)
    {
        return {};
    }

    TimeStopScreenState state = m_timeStopScreen.state(float(width) / float(height));

    if (state.sigilAlpha > 0.0f)
    {
        if (const std::optional<GameplayScreenRuntime::HudTextureHandle> sigil =
                m_session.gameplayUiRuntime().ensureHudTextureLoaded(TimeStopSigilTexture))
        {
            state.sigilTexture = sigil->textureHandle.idx;
        }
    }

    return state;
}

void GameplayFxService::renderTimeStopOverlay(GameplayScreenRuntime &runtime, int width, int height) const
{
    const float dialAlpha = m_timeStopScreen.dialAlpha();

    if (dialAlpha <= 0.0f || width <= 0 || height <= 0)
    {
        return;
    }

    const IGameplayWorldRuntime *pWorldRuntime = m_session.activeWorldRuntime();
    const std::pair<float, float> seconds =
        pWorldRuntime != nullptr ? pWorldRuntime->timeStopSeconds() : std::pair<float, float>{0.0f, 0.0f};
    const float remaining = std::max(seconds.first, 0.0f);
    const float total = std::max(seconds.first, seconds.second);
    GameplayUiRuntime &ui = runtime.gameplayUiRuntime();
    runtime.prepareHudView(width, height);
    const float screenWidth = float(width);
    const float screenHeight = float(height);

    // The dial top centre, set down from larger as the creation's wave passes; its hand sweeping once round over the
    // stop and the seconds left under it.
    const float dialSize = std::round(screenHeight * 0.15f);
    const float shownSize = dialSize * (1.0f + 0.5f * (1.0f - dialAlpha) * (1.0f - dialAlpha));
    const float dialX = std::round((screenWidth - shownSize) * 0.5f);
    const float dialY = std::round(screenHeight * 0.03f + (dialSize - shownSize) * 0.5f);
    const uint32_t alphaBits = uint32_t(std::lround(dialAlpha * 255.0f)) << 24;
    const std::optional<GameplayScreenRuntime::HudTextureHandle> dial = ui.ensureHudTextureLoaded(TimeStopDialTexture);
    const std::optional<GameplayScreenRuntime::HudTextureHandle> hand = ui.ensureHudTextureLoaded(TimeStopHandTexture);

    if (dial)
    {
        GameplayHudBatchQuad quad = {};
        quad.textureHandle = dial->textureHandle;
        quad.x = dialX;
        quad.y = dialY;
        quad.width = shownSize;
        quad.height = shownSize;
        quad.tintAbgr = alphaBits | 0x00ffffffu;
        ui.submitHudQuadBatch(std::span<const GameplayHudBatchQuad>(&quad, 1), TextureFilterProfile::Ui);
    }

    // The hand and the seconds once the dial has settled (the hand's rotated draw takes no opacity).
    if (dialAlpha < 0.6f || remaining <= 0.0f || total <= 0.0f)
    {
        return;
    }

    if (hand)
    {
        const float sweep = std::clamp(1.0f - remaining / total, 0.0f, 1.0f) * 2.0f * Pi;
        ui.submitHudTexturedQuad(hand->textureHandle, dialX, dialY, shownSize, shownSize, 0.0f, 0.0f, 1.0f, 1.0f,
            TextureFilterProfile::Ui, sweep);
    }

    const std::string secondsText = std::to_string(int(std::ceil(remaining)));
    const float fontScale = std::max(1.0f, dialSize / 96.0f);
    const float textWidth = runtime.measureHudTextWidth(GameplayUiSkin::CombatFontName, secondsText) * fontScale;
    const float textHeight = float(runtime.hudFontHeight(GameplayUiSkin::CombatFontName)) * fontScale;
    runtime.renderHudTextLine(GameplayUiSkin::CombatFontName, alphaBits | 0x00fff0f4u, secondsText,
        std::round(dialX + (shownSize - textWidth) * 0.5f), std::round(dialY + shownSize + textHeight * 0.1f),
        fontScale);
}

void GameplayFxService::triggerSpellHud(uint32_t spellId, const std::vector<size_t> &healed)
{
    if (isSpellId(spellId, SpellId::CreateFood)
        || isSpellId(spellId, SpellId::GuardianAngel) || (isSpellId(spellId, SpellId::MoonRay) && !healed.empty()))
    {
        m_spellHud = {spellId, 0.0f, healed};
    }
}

void GameplayFxService::renderSpellHud(GameplayScreenRuntime &runtime, int width, int height) const
{
    if (!m_spellHud.spellId || width <= 0 || height <= 0)
    {
        return;
    }

    const SpellId spell = spellIdFromValue(m_spellHud.spellId);
    const float t = m_spellHud.elapsed;
    const float scale = std::min(width / 640.0f, height / 480.0f);
    GameplayObsidianPainter ink(runtime, {0, 0, float(width), float(height), scale});
    std::vector<GameplayObsidianPainter::Segment> lines;
    constexpr uint32_t Gold = 0xff4ccaff;
    constexpr uint32_t Ivory = 0xffd5faff;

    if (spell == SpellId::GuardianAngel || spell == SpellId::MoonRay)
    {
        const Party *pParty = runtime.partyReadOnly();
        const float pulse = std::sin(Pi * t / 0.9f);
        for (size_t i = 0; pParty && i < pParty->combatantCount(); ++i)
        {
            if (spell == SpellId::MoonRay && std::ranges::find(m_spellHud.healed, i) == m_spellHud.healed.end())
            {
                continue;
            }
            const auto portrait = runtime.resolvePartyPortraitRect(width, height, i);
            if (!portrait)
            {
                continue;
            }
            const float cx = (portrait->x + portrait->width * 0.5f) / scale;
            const float r = portrait->width * 0.47f / scale;
            const float y = portrait->y / scale;
            if (spell == SpellId::MoonRay)
            {
                const float sweep = y + (1 - t / 0.9f) * portrait->height / scale;
                for (int j = -10; j < 10; ++j)
                {
                    const float a = j * 0.1f;
                    const float b = a + 0.1f;
                    lines.push_back({cx + r * a * pulse, sweep - r * a * a * 0.4f,
                        cx + r * b * pulse, sweep - r * b * b * 0.4f});
                }
            }
            else
            {
                for (const float side : {-1.0f, 1.0f})
                {
                    // Fan the flight feathers from a curved leading edge above each portrait.
                    const float span = side * r * pulse;
                    const float lift = r * pulse;
                    const float root = y - 0.18f * lift;
                    for (int j = 0; j < 5; ++j)
                    {
                        const float bendX = cx + span * (0.43f - 0.06f * j);
                        const float bendY = root - lift * (0.78f - 0.18f * j);
                        const float tipX = cx + span * (1.22f - 0.13f * j);
                        const float tipY = root - lift * (1.24f - 0.31f * j);
                        lines.push_back({cx, root, bendX, bendY});
                        lines.push_back({bendX, bendY, tipX, tipY});
                        lines.push_back({tipX, tipY, bendX + span * 0.17f, bendY + lift * 0.11f});
                    }
                }
            }
        }
        ink.lines(lines, spell == SpellId::MoonRay ? 0xbaffb258 : Gold, 2.4f);
        ink.lines(lines, Ivory, 0.85f);
        return;
    }

    const auto frame = runtime.resolveHudLayoutElement("OutdoorMinimapFrame", width, height, 0, 0);
    if (!frame)
    {
        return;
    }
    const MinimapCluster::Rect segment = MinimapCluster::foodSegment();
    const float x = (frame->x + segment.centerX() * frame->scale) / scale;
    const float y = (frame->y + segment.centerY() * frame->scale) / scale;
    const float growth = std::sin(Pi * t / 0.9f);
    const float stem = y + growth * 35;
    lines.push_back({x, stem, x, stem - growth * 25});
    for (int i = 0; i < 5; ++i)
    {
        const float joint = stem - growth * (6 + i * 4);
        for (const float side : {-1.0f, 1.0f})
        {
            lines.push_back({x, joint, x + side * growth * (6 - i), joint - 6 * growth});
        }
    }
    ink.lines(lines, Gold, 2.7f);
    ink.lines(lines, Ivory, 1.1f);
    for (int i = 0; i < 6; ++i)
    {
        const float u = (t - 0.32f - i * 0.045f) / 0.32f;
        if (u >= 0 && u < 1)
        {
            const float grainX = x + (i % 2 ? 1 : -1) * (1 - u) * (5 + 6 * std::sin(Pi * u));
            const float grainY = y + (1 - u) * (15 + 2 * i);
            ink.ellipse(ink.solid(Gold), ink.rect(grainX - 1, grainY - 2, 2, 4));
        }
    }
}

void GameplayFxService::renderGameplayScreenOverlay(
    GameplayScreenRuntime &runtime,
    int width,
    int height) const
{
    renderTimeStopOverlay(runtime, width, height);

    if (width <= 0
        || height <= 0
        || m_gameplayScreenOverlayState.remainingSeconds <= 0.0f
        || m_gameplayScreenOverlayState.durationSeconds <= 0.0f)
    {
        return;
    }

    const float elapsedSeconds =
        m_gameplayScreenOverlayState.durationSeconds - m_gameplayScreenOverlayState.remainingSeconds;
    const float normalizedTime =
        std::clamp(elapsedSeconds / m_gameplayScreenOverlayState.durationSeconds, 0.0f, 1.0f);
    const float overlayAlpha =
        std::sin(normalizedTime * Pi) * m_gameplayScreenOverlayState.peakAlpha;

    if (overlayAlpha <= 0.0f)
    {
        return;
    }

    const long alpha =
        std::clamp(std::lround(overlayAlpha * 255.0f), 0l, 255l);
    const std::optional<GameplayScreenRuntime::HudTextureHandle> texture =
        runtime.gameplayUiRuntime().ensureSolidHudTextureLoaded(
            "GameplayScreenOverlay",
            withAlpha(m_gameplayScreenOverlayState.colorAbgr, static_cast<uint8_t>(alpha)));

    if (!texture.has_value())
    {
        return;
    }

    runtime.prepareHudView(width, height);
    runtime.submitHudTexturedQuad(*texture, 0.0f, 0.0f, static_cast<float>(width), static_cast<float>(height));
}

void GameplayFxService::queueSurfaceEffect(
    const std::string &effectId,
    const std::array<float, 3> &contactPosition,
    const std::array<float, 3> &outwardNormal,
    float scale)
{
    const std::optional<std::array<float, 4>> rotation = rotationFromPositiveZ(outwardNormal);
    if (!rotation)
    {
        return;
    }

    queueWorldEffect(effectId, contactPosition, *rotation, scale);
}

void GameplayFxService::queueWorldEffect(
    const std::string &effectId,
    const std::array<float, 3> &position,
    const std::array<float, 4> &rotation,
    float scale)
{
    if (!std::isfinite(position[0]) || !std::isfinite(position[1]) || !std::isfinite(position[2])
        || !std::isfinite(scale) || scale <= 0.0f)
    {
        return;
    }

    m_pendingWorldEffects.push_back({
        .id = effectId,
        .position = position,
        .rotation = rotation,
        .scale = scale,
        .seed = m_nextWorldEffectSeed++,
    });
}

void GameplayFxService::consumePendingEventFxRequests(GameplayScreenRuntime &runtime) const
{
    IGameplayWorldRuntime *pWorldRuntime = runtime.worldRuntime();

    if (pWorldRuntime == nullptr)
    {
        return;
    }

    EventRuntimeState *pEventRuntimeState = pWorldRuntime->eventRuntimeState();

    if (pEventRuntimeState == nullptr)
    {
        return;
    }

    for (const EventRuntimeState::PortraitFxRequest &request : pEventRuntimeState->portraitFxRequests)
    {
        consumePendingPortraitEventFxRequest(runtime, request);
    }

    pEventRuntimeState->portraitFxRequests.clear();

    for (const EventRuntimeState::SpellFxRequest &request : pEventRuntimeState->spellFxRequests)
    {
        consumePendingSpellFxRequest(runtime, request);
    }

    pEventRuntimeState->spellFxRequests.clear();
}

void GameplayFxService::queueSpellJump(
    uint32_t spellId,
    const std::array<float, 3> &origin,
    size_t targetActorIndex,
    const std::array<float, 3> &target)
{
    m_pendingSpellJumps.push_back({
        .spellId = spellId,
        .origin = origin,
        .targetActorIndex = targetActorIndex,
        .target = target,
        .seed = m_nextWorldEffectSeed++,
    });
}

void GameplayFxService::consumePendingWorldFxRequests(
    EventRuntimeState *pEventRuntimeState,
    WorldFxSystem &worldFxSystem,
    Engine::AssetFileSystem &assetFileSystem)
{
    for (const PendingSpellJump &jump : m_pendingSpellJumps)
    {
        worldFxSystem.spawnSpellJumpFx(jump.spellId, jump.origin, jump.targetActorIndex, jump.target, jump.seed);
    }
    m_pendingSpellJumps.clear();

    for (const PendingWorldEffect &request : m_pendingWorldEffects)
    {
        EffectSpawnParams params;
        params.position = request.position;
        params.rotation = request.rotation;
        params.scale = request.scale;
        params.seed = request.seed;
        const EffectHandle handle = worldFxSystem.namedEffects().spawn(request.id, params);
        if (!worldFxSystem.namedEffects().contains(handle))
        {
            std::cerr << "Gameplay world effect spawn failed: " << request.id << '\n';
        }
    }
    m_pendingWorldEffects.clear();

    if (pEventRuntimeState == nullptr)
    {
        return;
    }

    for (const EventRuntimeState::WorldEffectRequest &request : pEventRuntimeState->worldEffectRequests)
    {
        const bool validTransform =
            std::isfinite(request.position[0])
            && std::isfinite(request.position[1])
            && std::isfinite(request.position[2])
            && std::isfinite(request.scale)
            && request.scale > 0.0f
            && std::isfinite(request.yawRadians);
        if (request.id.empty() || !validTransform)
        {
            std::cerr << "Ignored invalid scripted world effect request\n";
            continue;
        }

        EffectSpawnParams params;
        params.position = request.position;
        params.rotation = {
            0.0f,
            0.0f,
            std::sin(request.yawRadians * 0.5f),
            std::cos(request.yawRadians * 0.5f),
        };
        params.scale = request.scale;
        const EffectHandle handle = worldFxSystem.namedEffects().spawn(request.id, params);
        if (!worldFxSystem.namedEffects().contains(handle))
        {
            std::cerr << "Scripted world effect spawn failed: " << request.id << '\n';
        }
    }
    pEventRuntimeState->worldEffectRequests.clear();

    for (const EventRuntimeState::WorldModelRequest &request : pEventRuntimeState->worldModelRequests)
    {
        const bool validTransform =
            std::isfinite(request.position[0])
            && std::isfinite(request.position[1])
            && std::isfinite(request.position[2])
            && std::isfinite(request.scale)
            && request.scale > 0.0f
            && std::isfinite(request.yawRadians);
        if (request.assetPath.empty() || !validTransform)
        {
            std::cerr << "Ignored invalid scripted world model request\n";
            continue;
        }

        const Engine::ModelLoadResult loaded =
            worldFxSystem.modelAssets().load(assetFileSystem, request.assetPath);
        if (!loaded)
        {
            std::cerr << "Scripted world model load failed: " << loaded.error << '\n';
            continue;
        }

        const Engine::ModelTransform transform = Engine::gltfModelPlacement(
            request.position,
            request.yawRadians,
            request.scale);
        const Engine::ModelInstanceHandle handle = worldFxSystem.models().create(loaded.asset, transform);
        if (!worldFxSystem.models().contains(handle))
        {
            std::cerr << "Scripted world model spawn failed: " << request.assetPath << '\n';
            continue;
        }
        if (!request.clipName.empty()
            && !worldFxSystem.models().play(handle, request.clipName, Engine::ModelPlaybackMode::Loop))
        {
            worldFxSystem.models().destroy(handle);
            std::cerr << "Scripted world model clip was not found: " << request.clipName << '\n';
        }
    }
    pEventRuntimeState->worldModelRequests.clear();
}

const std::vector<GameplayProjectilePresentationState> &GameplayFxService::activeProjectilePresentationStates() const
{
    return m_activeProjectilePresentationStates;
}

const std::vector<GameplayProjectileEndPresentationState> &GameplayFxService::endedProjectilePresentationStates() const
{
    return m_endedProjectilePresentationStates;
}

const std::vector<GameplayProjectileImpactPresentationState> &
GameplayFxService::activeProjectileImpactPresentationStates() const
{
    return m_activeProjectileImpactPresentationStates;
}

void GameplayFxService::consumePendingPortraitEventFxRequest(
    GameplayScreenRuntime &runtime,
    const EventRuntimeState::PortraitFxRequest &request) const
{
    GameplayUiRuntime &uiRuntime = m_session.gameplayUiRuntime();
    const PortraitFxEventEntry *pEntry = uiRuntime.findPortraitFxEvent(request.kind);

    if (pEntry == nullptr)
    {
        return;
    }

    uiRuntime.triggerPortraitFxAnimation(pEntry->animationName, request.memberIndices);

    if (pEntry->faceAnimationId.has_value())
    {
        for (size_t memberIndex : request.memberIndices)
        {
            runtime.triggerPortraitFaceAnimation(memberIndex, *pEntry->faceAnimationId);
        }
    }

    if (request.memberIndices.empty())
    {
        return;
    }

    switch (request.kind)
    {
        case PortraitFxEventKind::AutoNote:
            break;

        case PortraitFxEventKind::AwardGain:
            runtime.playSpeechReaction(request.memberIndices.front(), SpeechId::AwardGot, false);
            break;

        case PortraitFxEventKind::QuestComplete:
            runtime.playSpeechReaction(request.memberIndices.front(), SpeechId::QuestGot, false);
            break;

        case PortraitFxEventKind::StatIncrease:
            runtime.playSpeechReaction(request.memberIndices.front(), SpeechId::StatBonusIncreased, false);
            break;

        case PortraitFxEventKind::StatBaseIncrease:
            runtime.playSpeechReaction(request.memberIndices.front(), SpeechId::StatBaseIncreased, false);
            break;

        case PortraitFxEventKind::StatDecrease:
            break;

        case PortraitFxEventKind::Disease:
            runtime.playSpeechReaction(request.memberIndices.front(), SpeechId::Poisoned, false);
            break;

        case PortraitFxEventKind::MonsterSpecial:
            break;

        case PortraitFxEventKind::None:
            break;
    }
}

void GameplayFxService::consumePendingSpellFxRequest(
    GameplayScreenRuntime &runtime,
    const EventRuntimeState::SpellFxRequest &request) const
{
    triggerPortraitSpellFx(PartySpellCastResult{
        .spellId = request.spellId,
        .affectedCharacterIndices = request.memberIndices
    });

    if (runtime.audioSystem() == nullptr || runtime.spellTable() == nullptr)
    {
        return;
    }

    const SpellEntry *pSpellEntry = runtime.spellTable()->findById(request.spellId);

    if (pSpellEntry != nullptr && pSpellEntry->effectSoundId > 0)
    {
        runtime.audioSystem()->playSound(pSpellEntry->effectSoundId, GameAudioSystem::PlaybackGroup::Ui);
    }
}
}
