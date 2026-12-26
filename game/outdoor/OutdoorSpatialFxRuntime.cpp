#include "game/outdoor/OutdoorSpatialFxRuntime.h"

#include "game/app/GameSession.h"
#include "game/fx/FxSharedTypes.h"
#include "game/gameplay/GameplayTorchLight.h"
#include "game/fx/ParticleRecipes.h"
#include "game/party/Party.h"
#include "game/StringUtils.h"
#include "game/outdoor/OutdoorGameView.h"
#include "game/outdoor/OutdoorGeometryUtils.h"
#include "game/outdoor/OutdoorInteractionController.h"
#include "game/outdoor/OutdoorLightingData.h"
#include "game/outdoor/OutdoorLightingRuntime.h"
#include "game/outdoor/OutdoorWorldRuntime.h"
#include "game/tables/SpriteTables.h"

#include <algorithm>
#include <cmath>
#include <iostream>

namespace OpenYAMM::Game
{
namespace
{
constexpr float DecorationEmitterCooldownSeconds = 0.045f;
constexpr float DecorationSmokeEmitterCooldownSeconds = 0.24f;
constexpr float SpatialFxRefreshIntervalSeconds = 1.0f / 60.0f;
// Full shade by day lights the torch at this share of its night strength: the sky still lights the shade.
constexpr float TorchShadeStrength = 0.5f;
// Per spatial refresh (60 a second): eases the torch in and out over about a quarter second.
constexpr float TorchShadeSmoothing = 0.07f;
// At most one sample per spatial refresh however fast the party moves.
constexpr float TorchShadeResampleDistance = 16.0f;
constexpr float ShadowHeightFadeDistance = 512.0f;

enum class DecorationLightPulseStyle
{
    None,
    FireFlicker,
    MagicPulse,
};

uint32_t makeAbgr(uint8_t red, uint8_t green, uint8_t blue, uint8_t alpha)
{
    return (static_cast<uint32_t>(alpha) << 24)
        | (static_cast<uint32_t>(blue) << 16)
        | (static_cast<uint32_t>(green) << 8)
        | static_cast<uint32_t>(red);
}

float clamp01(float value)
{
    return std::clamp(value, 0.0f, 1.0f);
}

float hash01(uint32_t value)
{
    return static_cast<float>(value & 0x00ffffffu) / static_cast<float>(0x01000000u);
}

float decorationEmitterSpawnZ(const DecorationBillboard &billboard)
{
    const float height = static_cast<float>(billboard.height);
    return static_cast<float>(billboard.z) + std::max(12.0f, height * 0.6f);
}

float decorationSmokeSpawnZ(const DecorationBillboard &billboard)
{
    const float height = static_cast<float>(billboard.height);
    return static_cast<float>(billboard.z) + std::max(18.0f, height * 0.35f);
}

uint64_t makeDecorationEmitterKey(const DecorationBillboard &billboard)
{
    return (static_cast<uint64_t>(billboard.entityIndex) << 32)
        ^ (static_cast<uint64_t>(static_cast<uint32_t>(billboard.x)) << 20)
        ^ (static_cast<uint64_t>(static_cast<uint32_t>(billboard.y)) << 8)
        ^ static_cast<uint64_t>(billboard.decorationId);
}

bool containsDecorationLightToken(const std::string &text, const char *token)
{
    return !text.empty() && text.find(token) != std::string::npos;
}

DecorationLightPulseStyle decorationLightPulseStyle(const DecorationEntry &decoration)
{
    if (hasDecorationFlag(decoration.flags, DecorationDescFlag::EmitFire))
    {
        return DecorationLightPulseStyle::FireFlicker;
    }

    const std::string searchableName = toLowerCopy(decoration.internalName + " " + decoration.hint);

    if (hasDecorationFlag(decoration.flags, DecorationDescFlag::FlickerFast)
        || hasDecorationFlag(decoration.flags, DecorationDescFlag::FlickerAverage)
        || containsDecorationLightToken(searchableName, "campfire")
        || containsDecorationLightToken(searchableName, "torch")
        || containsDecorationLightToken(searchableName, "beacon")
        || containsDecorationLightToken(searchableName, "brazier")
        || containsDecorationLightToken(searchableName, "fire")
        || containsDecorationLightToken(searchableName, "flame"))
    {
        return DecorationLightPulseStyle::FireFlicker;
    }

    if (hasDecorationFlag(decoration.flags, DecorationDescFlag::FlickerSlow)
        || containsDecorationLightToken(searchableName, "magic")
        || containsDecorationLightToken(searchableName, "pedestal")
        || containsDecorationLightToken(searchableName, "pedastal")
        || containsDecorationLightToken(searchableName, "altar"))
    {
        return DecorationLightPulseStyle::MagicPulse;
    }

    return DecorationLightPulseStyle::None;
}

float decorationPulseFrequencyScale(const DecorationEntry &decoration)
{
    if (hasDecorationFlag(decoration.flags, DecorationDescFlag::FlickerFast))
    {
        return 1.2f;
    }

    if (hasDecorationFlag(decoration.flags, DecorationDescFlag::FlickerSlow))
    {
        return 0.72f;
    }

    return 1.0f;
}

// elapsedTime: none for the mean of the flicker or pulse over time (each of its waves at its middle).
void applyDecorationLightPulse(
    const DecorationEntry &decoration,
    uint64_t emitterKey,
    std::optional<float> elapsedTime,
    float &radius,
    uint8_t &alpha)
{
    const DecorationLightPulseStyle style = decorationLightPulseStyle(decoration);

    if (style == DecorationLightPulseStyle::None)
    {
        return;
    }

    const float phase = hash01(
        static_cast<uint32_t>(emitterKey)
        ^ static_cast<uint32_t>(emitterKey >> 32)
        ^ 0x9e3779b9u) * 6.28318530718f;
    const float speedScale = decorationPulseFrequencyScale(decoration);
    const float pulseTime = elapsedTime.value_or(0.0f) * speedScale;
    const auto wave = [&elapsedTime](float angle)
    {
        return elapsedTime ? std::sin(angle) : 0.0f;
    };

    float radiusScale = 1.0f;
    float alphaScale = 1.0f;

    if (style == DecorationLightPulseStyle::FireFlicker)
    {
        const float flickerA = wave(pulseTime * 4.6f + phase);
        const float flickerB = wave(pulseTime * 7.4f + phase * 1.37f);
        const float flickerC = wave(pulseTime * 2.2f + phase * 0.71f);
        const float combined = 0.5f + 0.5f * (0.62f * flickerA + 0.16f * flickerB + 0.22f * flickerC);
        radiusScale = 0.96f + 0.08f * combined;
        alphaScale = 0.84f + 0.16f * combined;
    }
    else if (style == DecorationLightPulseStyle::MagicPulse)
    {
        const float baseWave = 0.5f + 0.5f * wave(pulseTime * 2.0f + phase);
        const float accentWave = 0.5f + 0.5f * wave(pulseTime * 4.1f + phase * 1.31f);
        const float combined = 0.72f * baseWave + 0.28f * accentWave;
        radiusScale = 0.94f + 0.18f * combined;
        alphaScale = 0.84f + 0.22f * combined;
    }

    radius *= radiusScale;
    alpha = static_cast<uint8_t>(std::clamp(
        static_cast<int>(std::lround(static_cast<float>(alpha) * alphaScale)),
        0,
        255));
}

}

std::optional<WorldFxLightEmitter> OutdoorSpatialFxRuntime::decorationLightEmitter(
    const DecorationBillboardSet &billboardSet, const DecorationBillboard &billboard,
    std::optional<float> elapsedSeconds)
{
    const DecorationEntry *pDecoration = billboardSet.decorationTable.get(billboard.decorationId);

    if (pDecoration == nullptr)
    {
        return std::nullopt;
    }

    const SpriteFrameEntry *pFrame = billboardSet.spriteFrameTable.getFrame(billboard.spriteId, 0);
    float radius = 0.0f;

    if (pDecoration->lightRadius > 0)
    {
        radius = static_cast<float>(pDecoration->lightRadius);
    }

    if (pFrame != nullptr && pFrame->glowRadius > 0)
    {
        radius = std::max(radius, static_cast<float>(pFrame->glowRadius));
    }

    // OpenYAMM tuning: double legacy-style decoration light reach so static emitters read outdoors.
    radius *= 2.0f;

    if (radius <= 0.0f)
    {
        return std::nullopt;
    }

    uint8_t red = 255;
    uint8_t green = 255;
    uint8_t blue = 255;

    if (pDecoration->lightRed != 0 || pDecoration->lightGreen != 0 || pDecoration->lightBlue != 0)
    {
        red = static_cast<uint8_t>(pDecoration->lightRed);
        green = static_cast<uint8_t>(pDecoration->lightGreen);
        blue = static_cast<uint8_t>(pDecoration->lightBlue);
    }

    uint8_t alpha = 208;
    const uint64_t emitterKey = makeDecorationEmitterKey(billboard);
    applyDecorationLightPulse(*pDecoration, emitterKey, elapsedSeconds, radius, alpha);

    WorldFxLightEmitter emitter = {};
    emitter.x = static_cast<float>(billboard.x);
    emitter.y = static_cast<float>(billboard.y);
    emitter.z = decorationEmitterSpawnZ(billboard);
    emitter.radius = radius;
    emitter.colorAbgr = makeAbgr(red, green, blue, alpha);
    emitter.kind = RenderLightKind::Decoration;
    emitter.stableId = static_cast<uint32_t>(emitterKey);
    return emitter;
}

bool OutdoorSpatialFxRuntime::bakedLampMatches(const WorldFxLightEmitter &steadyLight,
    const std::array<float, 3> &position, float radius, const std::array<float, 3> &light)
{
    const std::array<float, 3> steady = OutdoorLightingRuntime::surfaceLight(steadyLight);
    constexpr float PositionTolerance = 0.5f;
    constexpr float LightTolerance = 0.002f;
    return std::abs(steadyLight.x - position[0]) <= PositionTolerance
        && std::abs(steadyLight.y - position[1]) <= PositionTolerance
        && std::abs(steadyLight.z - position[2]) <= PositionTolerance
        && std::abs(steadyLight.radius - radius) <= PositionTolerance
        && std::abs(steady[0] - light[0]) <= LightTolerance
        && std::abs(steady[1] - light[1]) <= LightTolerance
        && std::abs(steady[2] - light[2]) <= LightTolerance;
}

void OutdoorSpatialFxRuntime::reset()
{
    m_pBakedLampSource = nullptr;
    m_bakedLampByEntity.clear();
    m_bakedLampsStale = false;
    m_bakedLampsHiddenLogged = false;
    m_emitterCooldownBySourceKey.clear();
    m_emitterSequenceBySourceKey.clear();
    m_spatialRefreshAccumulatorSeconds = 0.0f;
    m_hasSpatialSnapshot = false;
    m_partyTorchShade = 0.0f;
    m_partyTorchShadeTarget = 0.0f;
    m_partyTorchShadeSampled = false;
}

bool OutdoorSpatialFxRuntime::beginFrame(OutdoorGameView &view, float deltaSeconds)
{
    for (auto it = m_emitterCooldownBySourceKey.begin(); it != m_emitterCooldownBySourceKey.end();)
    {
        it->second = std::max(0.0f, it->second - deltaSeconds);

        if (it->second <= 0.0f)
        {
            it = m_emitterCooldownBySourceKey.erase(it);
        }
        else
        {
            ++it;
        }
    }

    m_spatialRefreshAccumulatorSeconds += deltaSeconds;
    const bool refreshSpatialFx =
        !m_hasSpatialSnapshot || m_spatialRefreshAccumulatorSeconds >= SpatialFxRefreshIntervalSeconds;

    if (refreshSpatialFx)
    {
        m_spatialRefreshAccumulatorSeconds = 0.0f;
        view.m_worldFxSystem.clearSpatialFx();
        m_hasSpatialSnapshot = true;
    }

    return refreshSpatialFx;
}

void OutdoorSpatialFxRuntime::syncSpatialFx(OutdoorGameView &view, bool refreshSpatialFx)
{
    syncOutdoorProjectileContactShadows(view, refreshSpatialFx);

    if (refreshSpatialFx)
    {
        syncPartyTorchLight(view);
        syncActorSpatialFx(view);
        syncDecorationEmitters(view);
        syncSpriteObjectSpatialFx(view);
    }
}

void OutdoorSpatialFxRuntime::syncOutdoorProjectileContactShadows(OutdoorGameView &view, bool refreshSpatialFx)
{
    if (!refreshSpatialFx || !view.m_gameSettings.shadows)
    {
        return;
    }

    const std::vector<GameplayProjectilePresentationState> &projectiles =
        view.m_gameSession.gameplayFxService().activeProjectilePresentationStates();
    for (const GameplayProjectilePresentationState &projectile : projectiles)
    {
        addContactShadow(
            view,
            projectile.x,
            projectile.y,
            projectile.z,
            std::max(24.0f, projectile.radius * 0.75f),
            0.0f);
    }
}

void OutdoorSpatialFxRuntime::syncPartyTorchLight(OutdoorGameView &view)
{
    if (view.m_pOutdoorPartyRuntime == nullptr || view.m_pOutdoorWorldRuntime == nullptr)
    {
        return;
    }

    const Party &party = view.m_pOutdoorPartyRuntime->party();

    if (party.partyBuff(PartyBuffId::TorchLight) == nullptr)
    {
        m_partyTorchShade = 0.0f;
        m_partyTorchShadeSampled = false;
        return;
    }

    const OutdoorWorldRuntime::AtmosphereState &atmosphere = view.m_pOutdoorWorldRuntime->atmosphereState();
    const OutdoorLightingData *pLighting =
        view.m_pOutdoorMapData != nullptr && view.m_pOutdoorMapData->lightingData
        ? &*view.m_pOutdoorMapData->lightingData : nullptr;
    const std::array<float, 3> partyPosition = {view.m_cameraTargetX, view.m_cameraTargetY, view.m_cameraTargetZ};
    const float movedX = partyPosition[0] - m_partyTorchShadePosition[0];
    const float movedY = partyPosition[1] - m_partyTorchShadePosition[1];
    const float movedZ = partyPosition[2] - m_partyTorchShadePosition[2];
    const float movedSquared = movedX * movedX + movedY * movedY + movedZ * movedZ;

    // By day the torch lights the party's shade: the baked probes' sun visibility, sampled again only after the party
    // has moved some way, as the shade is static geometry.
    if (pLighting != nullptr && !pLighting->probes.empty()
        && (!m_partyTorchShadeSampled || movedSquared > TorchShadeResampleDistance * TorchShadeResampleDistance))
    {
        // The nearest probes in sight, those of closed spaces included (a cave, a hall): the ones under a roof do not
        // darken the party standing on it, nor do the ones above it light the party below. None of the nearest in
        // sight: full shade under a cover (a closed room), none under the sky (the top of a tall tower).
        constexpr uint32_t MaximumSightTests = 32;
        const bx::Vec3 eye = {partyPosition[0], partyPosition[1], partyPosition[2]};
        uint32_t sightTests = 0;
        const std::optional<OutdoorLightingData::Probe> probe = pLighting->sampleProbe(partyPosition,
            [&view, &eye, &sightTests](const std::array<float, 3> &point)
            {
                return ++sightTests <= MaximumSightTests && view.m_pOutdoorWorldRuntime->hasClearOutdoorLineOfSight(
                    eye, {point[0], point[1], point[2]}, true);
            },
            true);
        m_partyTorchShadeTarget = probe ? std::clamp(1.0f - probe->sunVisibility, 0.0f, 1.0f)
            : sightTests > 0 && !view.m_pOutdoorWorldRuntime->hasClearOutdoorLineOfSight(
                eye, {eye.x, eye.y, eye.z + 2048.0f}, true) ? 1.0f : 0.0f;
        m_partyTorchShadePosition = partyPosition;
        m_partyTorchShadeSampled = true;
    }

    m_partyTorchShade += (m_partyTorchShadeTarget - m_partyTorchShade) * TorchShadeSmoothing;
    const float darkness = std::max(atmosphere.isNight ? 1.0f : atmosphere.fogDensity,
        m_partyTorchShade * TorchShadeStrength);
    const std::optional<GameplayTorchLight> torchLight =
        resolveGameplayTorchLight(party, true, darkness, view.m_gameSettings.warmTorchLight);

    if (!torchLight)
    {
        return;
    }

    addLightEmitter(
        view,
        view.m_cameraTargetX,
        view.m_cameraTargetY,
        view.m_cameraTargetZ,
        torchLight->radius,
        torchLight->colorAbgr,
        RenderLightKind::Torch,
        0x746f7263u,
        true);
}

void OutdoorSpatialFxRuntime::syncActorSpatialFx(OutdoorGameView &view)
{
    if (view.m_pOutdoorWorldRuntime == nullptr || !view.m_outdoorActorPreviewBillboardSet.has_value())
    {
        return;
    }

    const ActorPreviewBillboardSet &billboardSet = *view.m_outdoorActorPreviewBillboardSet;

    for (size_t actorIndex = 0; actorIndex < view.m_pOutdoorWorldRuntime->mapActorCount(); ++actorIndex)
    {
        const OutdoorWorldRuntime::MapActorState *pActor = view.m_pOutdoorWorldRuntime->mapActorState(actorIndex);

        if (pActor == nullptr || pActor->isDead || pActor->isInvisible)
        {
            continue;
        }

        addContactShadow(
            view,
            pActor->preciseX,
            pActor->preciseY,
            pActor->preciseZ,
            std::max(24.0f, static_cast<float>(pActor->radius) * 0.9f),
            static_cast<float>(pActor->height));

        const SpriteFrameEntry *pFrame = billboardSet.spriteFrameTable.getFrame(pActor->spriteFrameIndex, 0);

        if (pFrame != nullptr && pFrame->glowRadius > 0)
        {
            addLightEmitter(
                view,
                pActor->preciseX,
                pActor->preciseY,
                pActor->preciseZ + static_cast<float>(pActor->height) * 0.5f,
                static_cast<float>(pFrame->glowRadius),
                makeAbgr(255, 255, 255, 140),
                RenderLightKind::ActorGlow,
                static_cast<uint32_t>(actorIndex + 1));
        }
    }
}

void OutdoorSpatialFxRuntime::syncBakedLamps(OutdoorGameView &view)
{
    const DecorationBillboardSet &billboardSet = *view.m_outdoorDecorationBillboardSet;
    const OutdoorLightingData *pLighting = view.m_gameSettings.lightmaps && view.m_gameSettings.bakedLampsEnabled
        && view.m_pOutdoorMapData && view.m_pOutdoorMapData->lightingData
        && !view.m_pOutdoorMapData->lightingData->bakedLamps.empty()
        ? &*view.m_pOutdoorMapData->lightingData : nullptr;

    if (pLighting != m_pBakedLampSource)
    {
        m_pBakedLampSource = pLighting;
        m_bakedLampByEntity.clear();
        m_bakedLampsStale = false;
        m_bakedLampsHiddenLogged = false;

        if (pLighting != nullptr)
        {
            std::unordered_map<size_t, const DecorationBillboard *> billboardByEntity;

            for (const DecorationBillboard &billboard : billboardSet.billboards)
            {
                billboardByEntity[billboard.entityIndex] = &billboard;
                m_bakedLampByEntity.resize(std::max(m_bakedLampByEntity.size(), billboard.entityIndex + 1), 0);
            }

            for (const OutdoorLightingData::BakedLamp &lamp : pLighting->bakedLamps)
            {
                const auto found = billboardByEntity.find(lamp.decorationEntity);
                const std::optional<WorldFxLightEmitter> steady = found != billboardByEntity.end()
                    ? decorationLightEmitter(billboardSet, *found->second, std::nullopt) : std::nullopt;

                if (!steady || !bakedLampMatches(*steady, lamp.position, lamp.radius, lamp.light))
                {
                    std::cerr << "Outdoor lighting: the bake's lamp of decoration " << lamp.decorationEntity
                              << " is not that decoration's light any more; its lamps stay live until a rebake\n";
                    m_bakedLampsStale = true;
                    break;
                }

                m_bakedLampByEntity[lamp.decorationEntity] = 1;
            }
        }
    }

    bool shown = pLighting != nullptr && !m_bakedLampsStale;

    if (shown)
    {
        for (const DecorationBillboard &billboard : billboardSet.billboards)
        {
            if (m_bakedLampByEntity[billboard.entityIndex] != 0
                && OutdoorInteractionController::isDecorationEntityHidden(view, billboard.entityIndex))
            {
                // The bake leaves out the decorations the map's script hides; one hidden some other way would keep
                // its baked light on the ground.
                if (!m_bakedLampsHiddenLogged)
                {
                    std::cerr << "Outdoor lighting: decoration " << billboard.entityIndex
                              << " of the bake's lamps is hidden; the lamps are live while it is\n";
                    m_bakedLampsHiddenLogged = true;
                }

                shown = false;
                break;
            }
        }
    }

    view.m_bakedLampsShown = shown;
}

void OutdoorSpatialFxRuntime::syncDecorationEmitters(OutdoorGameView &view)
{
    if (!view.m_outdoorDecorationBillboardSet.has_value())
    {
        view.m_bakedLampsShown = false;
        return;
    }

    syncBakedLamps(view);

    const DecorationBillboardSet &billboardSet = *view.m_outdoorDecorationBillboardSet;
    for (const DecorationBillboard &billboard : billboardSet.billboards)
    {
        if (OutdoorInteractionController::isDecorationEntityHidden(view, billboard.entityIndex))
        {
            continue;
        }

        if (billboardSet.decorationTable.get(billboard.decorationId) == nullptr)
        {
            continue;
        }

        const float lightX = static_cast<float>(billboard.x);
        const float lightY = static_cast<float>(billboard.y);
        const float lightZ = decorationEmitterSpawnZ(billboard);

        if (const std::optional<WorldFxLightEmitter> light =
                decorationLightEmitter(billboardSet, billboard, view.m_elapsedTime))
        {
            // A lamp of the bake lights the surfaces from their lightmaps: only objects take it as a light
            // (RenderLightKind::Static, as the bake's authored lights).
            const bool baked = view.m_bakedLampsShown && m_bakedLampByEntity[billboard.entityIndex] != 0;
            addLightEmitter(view, light->x, light->y, light->z, light->radius, light->colorAbgr,
                baked ? RenderLightKind::Static : RenderLightKind::Decoration, light->stableId);
        }

        const uint64_t emitterKey = makeDecorationEmitterKey(billboard);

        if (hasDecorationFlag(billboard.flags, DecorationDescFlag::EmitFire))
        {
            float &cooldown = m_emitterCooldownBySourceKey[emitterKey];

            if (cooldown <= 0.0f)
            {
                cooldown = DecorationEmitterCooldownSeconds;
                const uint32_t emissionSeed =
                    static_cast<uint32_t>(emitterKey)
                    ^ (++m_emitterSequenceBySourceKey[emitterKey] * 2654435761u);
                FxRecipes::spawnDecorationFireParticles(
                    view.m_worldFxSystem.particles(),
                    emissionSeed,
                    lightX,
                    lightY,
                    lightZ,
                    static_cast<float>(billboard.radius));
            }
        }

        if (hasDecorationFlag(billboard.flags, DecorationDescFlag::EmitSmoke))
        {
            const uint64_t smokeEmitterKey = emitterKey ^ 0x9e3779b97f4a7c15ull;
            float &cooldown = m_emitterCooldownBySourceKey[smokeEmitterKey];

            if (cooldown <= 0.0f)
            {
                cooldown = DecorationSmokeEmitterCooldownSeconds;
                const uint32_t emissionSeed =
                    static_cast<uint32_t>(smokeEmitterKey)
                    ^ (++m_emitterSequenceBySourceKey[smokeEmitterKey] * 2246822519u);
                FxRecipes::spawnDecorationSmokeParticles(
                    view.m_worldFxSystem.particles(),
                    emissionSeed,
                    lightX,
                    lightY,
                    decorationSmokeSpawnZ(billboard),
                    std::max(12.0f, static_cast<float>(billboard.radius)));
            }
        }
    }
}

void OutdoorSpatialFxRuntime::syncSpriteObjectSpatialFx(OutdoorGameView &view)
{
    if (!view.m_outdoorSpriteObjectBillboardSet.has_value())
    {
        return;
    }

    const SpriteObjectBillboardSet &billboardSet = *view.m_outdoorSpriteObjectBillboardSet;

    for (const SpriteObjectBillboard &billboard : billboardSet.billboards)
    {
        if (billboard.glowRadiusMultiplier <= 0)
        {
            continue;
        }

        const SpriteFrameEntry *pFrame =
            billboardSet.spriteFrameTable.getFrame(billboard.spriteFrameIndex, billboard.timeSinceCreatedTicks);

        if (pFrame == nullptr || pFrame->glowRadius <= 0)
        {
            continue;
        }

        addLightEmitter(
            view,
            static_cast<float>(billboard.x),
            static_cast<float>(billboard.y),
            static_cast<float>(billboard.z) + static_cast<float>(billboard.height) * 0.5f,
            static_cast<float>(pFrame->glowRadius * billboard.glowRadiusMultiplier),
            makeAbgr(255, 255, 255, 120),
            RenderLightKind::SpriteGlow,
            static_cast<uint32_t>(billboard.index + 1));
        addGlowBillboard(
            view,
            static_cast<float>(billboard.x),
            static_cast<float>(billboard.y),
            static_cast<float>(billboard.z) + static_cast<float>(billboard.height) * 0.5f,
            static_cast<float>(pFrame->glowRadius * billboard.glowRadiusMultiplier),
            makeAbgr(255, 255, 255, 120));
    }
}

void OutdoorSpatialFxRuntime::addContactShadow(
    OutdoorGameView &view,
    float x,
    float y,
    float z,
    float radius,
    float heightScale)
{
    if (!view.m_gameSettings.shadows || view.m_pOutdoorMapData == nullptr)
    {
        return;
    }

    float floorHeight = 0.0f;

    if (view.m_pOutdoorWorldRuntime != nullptr)
    {
        floorHeight = view.m_pOutdoorWorldRuntime->sampleSupportFloorHeight(x, y, z, 5.0f, 5.0f);
    }
    else
    {
        floorHeight = sampleOutdoorSupportFloorHeight(*view.m_pOutdoorMapData, x, y, z);
    }

    const float heightAboveFloor = std::max(0.0f, z - floorHeight);
    const float alphaScale = 1.0f - clamp01(heightAboveFloor / ShadowHeightFadeDistance);

    if (alphaScale <= 0.05f)
    {
        return;
    }

    const float shadowRadius =
        std::max(12.0f, radius * (1.0f - clamp01(heightAboveFloor / std::max(64.0f, heightScale + 64.0f))));
    const uint32_t shadowColorAbgr = makeAbgr(0, 0, 0, static_cast<uint8_t>(std::lround(96.0f * alphaScale)));
    // On bare terrain the shadow lies on the drawn (smoothed) ground, where the creature over it is drawn standing.
    const bool onTerrain =
        std::abs(floorHeight - sampleOutdoorTerrainHeight(*view.m_pOutdoorMapData, x, y)) <= 0.01f;
    const float drawnFloorHeight = floorHeight + (onTerrain ? view.drawnTerrainDeparture(x, y) : 0.0f);
    view.m_worldFxSystem.addContactShadow(x, y, drawnFloorHeight + 1.0f, shadowRadius, shadowColorAbgr);
}

void OutdoorSpatialFxRuntime::addGlowBillboard(
    OutdoorGameView &view,
    float x,
    float y,
    float z,
    float radius,
    uint32_t colorAbgr)
{
    view.m_worldFxSystem.addGlowBillboard(x, y, z, radius, colorAbgr);
}

void OutdoorSpatialFxRuntime::addLightEmitter(
    OutdoorGameView &view,
    float x,
    float y,
    float z,
    float radius,
    uint32_t colorAbgr,
    RenderLightKind kind,
    uint32_t stableId,
    bool important)
{
    view.m_worldFxSystem.addLightEmitter(x, y, z, radius, colorAbgr, -1, kind, stableId, important);
}
}
