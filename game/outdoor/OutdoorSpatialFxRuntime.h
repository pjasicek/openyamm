#pragma once

#include "game/render/lighting/RenderLight.h"

#include <array>
#include <cstdint>
#include <optional>
#include <unordered_map>
#include <vector>

namespace OpenYAMM::Game
{
class OutdoorGameView;
struct DecorationBillboard;
struct DecorationBillboardSet;
struct OutdoorLightingData;
struct WorldFxLightEmitter;

class OutdoorSpatialFxRuntime
{
public:
    void reset();
    bool beginFrame(OutdoorGameView &view, float deltaSeconds);
    void syncSpatialFx(OutdoorGameView &view, bool refreshSpatialFx);

    // The light an outdoor decoration gives off, if any: as it flickers or pulses at elapsedSeconds, or, without a
    // time, at the mean of that (what a lighting bake holds of it).
    static std::optional<WorldFxLightEmitter> decorationLightEmitter(const DecorationBillboardSet &billboardSet,
        const DecorationBillboard &billboard, std::optional<float> elapsedSeconds);
    // Whether a bake's lamp is this light: a bake made before the decoration moved or its light changed is not.
    static bool bakedLampMatches(const WorldFxLightEmitter &steadyLight, const std::array<float, 3> &position,
        float radius, const std::array<float, 3> &light);

private:
    // Which decorations' lights the map's lighting bake holds (by entity), and whether the surfaces show that bake
    // now: only while every one of those decorations stands as baked.
    void syncBakedLamps(OutdoorGameView &view);
    void syncOutdoorProjectileContactShadows(OutdoorGameView &view, bool refreshSpatialFx);
    void syncPartyTorchLight(OutdoorGameView &view);
    void syncActorSpatialFx(OutdoorGameView &view);
    void syncDecorationEmitters(OutdoorGameView &view);
    void syncSpriteObjectSpatialFx(OutdoorGameView &view);
    void addContactShadow(OutdoorGameView &view, float x, float y, float z, float radius, float heightScale);
    void addGlowBillboard(OutdoorGameView &view, float x, float y, float z, float radius, uint32_t colorAbgr);
    void addLightEmitter(
        OutdoorGameView &view,
        float x,
        float y,
        float z,
        float radius,
        uint32_t colorAbgr,
        RenderLightKind kind = RenderLightKind::GenericFx,
        uint32_t stableId = 0,
        bool important = false);

    const OutdoorLightingData *m_pBakedLampSource = nullptr;
    std::vector<uint8_t> m_bakedLampByEntity;
    bool m_bakedLampsStale = false;
    bool m_bakedLampsHiddenLogged = false;
    std::unordered_map<uint64_t, float> m_emitterCooldownBySourceKey;
    std::unordered_map<uint64_t, uint32_t> m_emitterSequenceBySourceKey;
    float m_spatialRefreshAccumulatorSeconds = 0.0f;
    bool m_hasSpatialSnapshot = false;
    // The party's daytime shade for the torch (0 in sunlight, 1 in full shade), eased toward the last probe sample.
    float m_partyTorchShade = 0.0f;
    float m_partyTorchShadeTarget = 0.0f;
    std::array<float, 3> m_partyTorchShadePosition = {};
    bool m_partyTorchShadeSampled = false;
};
}
