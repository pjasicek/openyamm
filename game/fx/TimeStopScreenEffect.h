#pragma once

#include <array>
#include <cstdint>
#include <vector>

namespace OpenYAMM::Game
{
// Time Stop's screen (devdocs/plans/ARCANE_IMPLEMENTATION.md phase 4): the creation when a stop starts, the drained
// world while it holds and the shatter when it ends, drawn by the world's screen pass (CinematicGrading).
//
// Timed to the sounds, in seconds from each file's start: time_stop_cast (played at the cast;
// level_generation/sounds/arcane_school_v3_20261209/) strikes at its impact almost at once, where the creation's
// shockwave and sigil burst out, so the stop shows the moment it takes hold (user, 2026-12-09); time_stop_end
// (played when the shatter starts; ../arcane_school_v2_20261208/) breaks at its shatter, where the cracked screen
// flies apart.
constexpr float TimeStopCastImpactSeconds = 0.12f;
constexpr float TimeStopEndShatterSeconds = 0.55f;
// time_stop_end's small glass cracks, before its break: the screen's cracks spread over them.
constexpr float TimeStopEndCracksFromSeconds = 0.25f;
constexpr float TimeStopEndCracksToSeconds = 0.51f;
// The creation's shockwave crosses the screen in this time after the impact.
constexpr float TimeStopWaveSeconds = 0.35f;
// After the break: the shards fly this long; the colour comes back from the impact point in the shorter time.
constexpr float TimeStopShardSeconds = 1.3f;
constexpr float TimeStopColourReturnSeconds = 0.55f;

// What the screen pass draws for the stop this frame. Points are in screen units (x 0..aspect from the left edge,
// y 0..1 from the top edge), distances in screen heights.
struct TimeStopScreenState
{
    bool active = false;
    float aspect = 1.0f;
    // The creation's shockwave from the caster (the screen centre): drained behind its front, a bright rippling band
    // at it.
    std::array<float, 2> waveCentre = {};
    float waveRadius = 0.0f;
    float waveStrength = 0.0f;
    // How far the world is drained to cold violet behind the front (0..1).
    float drain = 0.0f;
    // The shatter's impact point, and the colour coming back as a wave from it (negative radius: not yet).
    std::array<float, 2> impact = {};
    float returnRadius = -1.0f;
    float returnStrength = 0.0f;
    // Screen-wide: the inward pull (positive) or outward kick (negative) of the picture, the chromatic split, the
    // white-violet flash, the dark violet edges and the glow gathering at the centre before the impact.
    float pull = 0.0f;
    float chroma = 0.0f;
    float flash = 0.0f;
    float vignette = 0.0f;
    float glow = 0.0f;
    // The great clock sigil across the screen: opacity, radius and turn (radians, clockwise on screen).
    float sigilAlpha = 0.0f;
    float sigilRadius = 0.0f;
    float sigilAngle = 0.0f;
    // The sigil's picture (a bgfx texture index, the HUD picture time_stop_sigil), or UINT16_MAX.
    uint16_t sigilTexture = UINT16_MAX;
    // The shatter: how far the cracks have spread (0..1) and the seconds since the break (negative before it).
    float crackProgress = 0.0f;
    float breakSeconds = -1.0f;
    bool shattering = false;
    // Which fracture this stop breaks along (buildTimeStopFracture).
    uint32_t fractureSeed = 0;
};

// Follows the world's stop (its remaining and total seconds, the world's IGameplayWorldRuntime::timeStopSeconds)
// frame by frame and keeps the presentation's own clock, so the creation and the shatter play out whole whatever
// the world's stop does (a co-op guest's copy jumps with the records).
class TimeStopScreenTimeline
{
public:
    struct Events
    {
        // A stop was first seen this frame (its creation plays unless it was already well under way).
        bool started = false;
        // The shatter starts this frame: time_stop_end is due now.
        bool shatterStarted = false;
    };

    Events update(float remainingSeconds, float totalSeconds, float deltaSeconds);
    void clear();
    TimeStopScreenState state(float aspect) const;
    // The dial's opacity on the HUD (0: hidden).
    float dialAlpha() const;
    // The stop is held (between its start and its shatter).
    bool holding() const
    {
        return m_phase == Phase::Stopped;
    }
    bool shown() const
    {
        return m_phase != Phase::Idle;
    }

private:
    enum class Phase
    {
        Idle,
        Stopped,
        Shattering,
    };

    Phase m_phase = Phase::Idle;
    float m_sinceStart = 0.0f;
    float m_sinceShatter = 0.0f;
    uint32_t m_stopCount = 0;
};

// The impact point a fracture breaks from (screen units), for the colour's return.
std::array<float, 2> timeStopImpactPoint(uint32_t seed, float aspect);

// A pane of glass broken from one impact point (a spider web: cracks running out from the point and rings of chords
// between them), in screen units.
struct TimeStopShard
{
    std::vector<std::array<float, 2>> outline;
    std::array<float, 2> centroid = {};
    // When the cracks reach it (0..1 of the spread).
    float arrival = 0.0f;
    // Flight after the break: outward direction and speed (screen heights per second), the delay before it moves,
    // its spin (radians per second), its tumble (radians per second about the axis at tumbleAxis radians), how fast
    // it comes towards the viewer (scale per second) and its small slip while cracking.
    std::array<float, 2> direction = {1.0f, 0.0f};
    float speed = 0.0f;
    float delay = 0.0f;
    float spin = 0.0f;
    float tumble = 0.0f;
    float tumbleAxis = 0.0f;
    float approach = 0.0f;
    std::array<float, 2> slip = {};
};

struct TimeStopCrack
{
    std::array<float, 2> from = {};
    std::array<float, 2> to = {};
    // The spread (0..1) at which the crack leaves `from` and reaches `to`.
    float arriveFrom = 0.0f;
    float arriveTo = 0.0f;
    float width = 0.0f;
};

struct TimeStopFracture
{
    uint32_t seed = 0;
    float aspect = 0.0f;
    std::array<float, 2> impact = {};
    std::vector<TimeStopShard> shards;
    std::vector<TimeStopCrack> cracks;
};

TimeStopFracture buildTimeStopFracture(uint32_t seed, float aspect);

// A vertex of the shatter's draws: clip-space position, the scene picture's uv where the glass was, then for a shard
// its edge (1 at its centre, 0 on its outline) and for a crack the side (-1..1 across it), and kind (0 shard,
// 1 crack). Colour: shard = shade, glint, rim, opacity; crack = brightness, 0, 0, opacity.
struct TimeStopShatterVertex
{
    float x = 0.0f;
    float y = 0.0f;
    float z = 0.0f;
    float u = 0.0f;
    float v = 0.0f;
    float edge = 0.0f;
    float kind = 0.0f;
    uint32_t abgr = 0;
};

// This frame's shards and cracks as triangle lists. originBottomLeft: the renderer's texture v runs upwards.
void appendTimeStopShatterVertices(
    const TimeStopFracture &fracture,
    float crackProgress,
    float breakSeconds,
    bool originBottomLeft,
    std::vector<TimeStopShatterVertex> &shards,
    std::vector<TimeStopShatterVertex> &cracks);
}
