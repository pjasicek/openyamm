#pragma once

#include "game/outdoor/WeatherModel.h"

#include <cstdint>
#include <vector>

namespace OpenYAMM::Game
{
enum class LightningDistance : uint8_t
{
    Near = 0,
    Middle = 1,
    Far = 2,
};

// A lightning strike for the audio side: thunder follows after the sound travel delay.
struct LightningStrike
{
    LightningDistance distance = LightningDistance::Far;
    float thunderDelaySeconds = 0.0f;
    float loudness = 1.0f;
};

// A strike at a known distance from the party in world units (a scripted bolt, evt.LightningFlash): its thunder class,
// the sound's travel time, and a brightness and loudness that fall off across a map rather than over kilometres, so a
// bolt beside the party is a full flash and crack and one across the map a far one.
LightningStrike lightningStrikeAtDistance(float worldUnits);

// What the weather shows this frame, smoothed in real time from the game-time weather sample: precipitation fades
// in and out (rain, snow and ash never overlap), wind gusts, and storms throw lightning.
class WeatherPresentation
{
public:
    void snap();
    void update(const WeatherRules &rules, const WeatherSample &target, float realDeltaSeconds);
    void forceStrike(LightningDistance distance);
    // A flash and its thunder from a strike this many world units from the party (evt.LightningFlash).
    void strikeAt(float worldUnits);
    // The map's flash colour and dry-lightning distances; set before each update.
    void setLightningLook(const WeatherLightningLook &look);
    // Strikes since the last call, oldest first.
    std::vector<LightningStrike> takeStrikes();

    float rainLevel() const;
    float snowLevel() const;
    float ashLevel() const;
    float cloudCover() const;
    float wetness() const;
    float windX() const;
    float windY() const;
    // 0-1 lightning brightness this frame.
    float lightningFlash() const;
    // The flash's colour (linear multiplier; white by default).
    const std::array<float, 3> &lightningColor() const;
    bool storm() const;
    // Flashes started by strikeAt, for checks.
    uint32_t scriptedStrikes() const;

private:
    float nextRandom();
    void startStrike(LightningDistance distance);
    void beginFlash(const LightningStrike &strike);

    float m_rainLevel = 0.0f;
    float m_snowLevel = 0.0f;
    float m_ashLevel = 0.0f;
    float m_cloudCover = 0.0f;
    float m_wetness = 0.0f;
    float m_baseWindX = 0.0f;
    float m_baseWindY = 0.0f;
    float m_gust = 1.0f;
    float m_gustTarget = 1.0f;
    float m_gustCountdown = 0.0f;
    float m_gustAngle = 0.0f;
    float m_gustAngleTarget = 0.0f;
    bool m_storm = false;
    bool m_snapPending = true;
    float m_strikeCountdown = 4.0f;
    float m_flashAge = -1.0f;
    float m_flashDuration = 0.3f;
    float m_flashStrength = 0.0f;
    float m_lightningFlash = 0.0f;
    uint64_t m_randomState = 0x6c696768746e696eull;
    WeatherLightningLook m_lightningLook;
    uint32_t m_scriptedStrikes = 0;
    std::vector<LightningStrike> m_strikes;
};
}
