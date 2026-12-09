#include "doctest/doctest.h"

#include "game/fx/TimeStopScreenEffect.h"

#include <algorithm>
#include <cmath>

// Time Stop's screen (game/fx/TimeStopScreenEffect.h, ARCANE_IMPLEMENTATION.md phase 4): the creation, held and
// shatter timeline against the world's stop and the sounds' moments, and the fracture the shatter breaks along.
namespace
{
using namespace OpenYAMM::Game;

constexpr float Aspect = 16.0f / 9.0f;
constexpr float Step = 1.0f / 60.0f;

// Runs the timeline over a stop of `total` seconds (the world's clock running with the frames) for `seconds`.
struct StopRun
{
    TimeStopScreenTimeline timeline;
    float remaining = 0.0f;
    float total = 0.0f;
    float elapsed = 0.0f;
    float startedAt = -1.0f;
    float shatterAt = -1.0f;

    void run(float seconds)
    {
        const float end = elapsed + seconds;
        while (elapsed < end - 1.0e-6f)
        {
            remaining = std::max(0.0f, remaining - Step);
            elapsed += Step;
            const TimeStopScreenTimeline::Events events =
                timeline.update(remaining, remaining > 0.0f ? total : 0.0f, Step);
            if (events.started)
            {
                startedAt = elapsed;
            }
            if (events.shatterStarted)
            {
                shatterAt = elapsed;
            }
        }
    }
};

TEST_CASE("Time Stop screen: the creation peaks at the cast sound's impact and drains behind its wave")
{
    StopRun stop;
    stop.remaining = stop.total = 5.0f;
    stop.run(Step);
    CHECK(stop.startedAt > 0.0f);

    // Gathering: colour kept, the picture drawing in, no wave yet.
    stop.run(TimeStopCastImpactSeconds * 0.5f);
    TimeStopScreenState state = stop.timeline.state(Aspect);
    CHECK(state.active);
    CHECK(state.drain == 0.0f);
    CHECK(state.pull > 0.0f);
    CHECK(state.sigilAlpha == 0.0f);
    CHECK(state.flash == 0.0f);

    // Just past the impact: the flash, the sigil and a wave on its way, drained behind it.
    stop.run(TimeStopCastImpactSeconds * 0.5f + 0.05f);
    state = stop.timeline.state(Aspect);
    CHECK(state.flash > 0.5f);
    CHECK(state.sigilAlpha > 0.5f);
    CHECK(state.drain == 1.0f);
    CHECK(state.waveRadius > 0.0f);
    CHECK(state.waveRadius < 0.8f);
    CHECK(state.pull < 0.0f);

    // The wave has passed every corner; the sigil burns out; the dial is up.
    stop.run(TimeStopWaveSeconds + 1.2f);
    state = stop.timeline.state(Aspect);
    const float corner = std::hypot(Aspect * 0.5f, 0.5f);
    CHECK(state.waveRadius > corner);
    CHECK(state.waveStrength == 0.0f);
    CHECK(state.sigilAlpha == 0.0f);
    CHECK(state.flash < 0.01f);
    CHECK(state.vignette > 0.4f);
    CHECK(stop.timeline.dialAlpha() == doctest::Approx(1.0f));
    CHECK_FALSE(state.shattering);
}

TEST_CASE("Time Stop screen: the shatter starts so the end sound's break meets the world's end")
{
    StopRun stop;
    stop.remaining = stop.total = 4.0f;
    stop.run(stop.total - TimeStopEndShatterSeconds - 0.1f);
    CHECK(stop.shatterAt < 0.0f);
    CHECK(stop.timeline.holding());

    stop.run(0.12f);
    // Started when the stop had the end sound's lead left; no cracks before the sound's own.
    REQUIRE(stop.shatterAt > 0.0f);
    CHECK(stop.total - stop.shatterAt == doctest::Approx(TimeStopEndShatterSeconds).epsilon(0.04));
    TimeStopScreenState state = stop.timeline.state(Aspect);
    CHECK(state.shattering);
    CHECK(state.crackProgress == 0.0f);
    CHECK(state.pull > 0.0f);

    // The cracks spread over the sound's small cracks and are whole before its break.
    stop.run(stop.shatterAt + (TimeStopEndCracksFromSeconds + TimeStopEndCracksToSeconds) * 0.5f - stop.elapsed);
    state = stop.timeline.state(Aspect);
    CHECK(state.crackProgress > 0.0f);
    CHECK(state.crackProgress < 1.0f);
    CHECK(state.breakSeconds < 0.0f);
    CHECK(state.returnRadius < 0.0f);

    // The break when the world's stop runs out: the flash, the colour flooding back, the shards flying.
    stop.run(stop.shatterAt + TimeStopEndCracksToSeconds + 0.01f - stop.elapsed);
    CHECK(stop.timeline.state(Aspect).crackProgress == 1.0f);
    CHECK(stop.timeline.state(Aspect).breakSeconds < 0.0f);
    stop.run(stop.total - stop.elapsed + 0.1f);
    state = stop.timeline.state(Aspect);
    CHECK(state.crackProgress == 1.0f);
    CHECK(state.breakSeconds > 0.0f);
    CHECK(state.breakSeconds < 0.2f);
    CHECK(state.flash > 0.2f);
    CHECK(state.returnRadius > 0.0f);
    CHECK(stop.timeline.dialAlpha() < 1.0f);

    // Then nothing is left.
    stop.run(TimeStopShardSeconds + 0.1f);
    CHECK_FALSE(stop.timeline.shown());
    CHECK_FALSE(stop.timeline.state(Aspect).active);
}

TEST_CASE("Time Stop screen: a stop already under way shows held, and one cut short still shatters whole")
{
    TimeStopScreenTimeline loaded;
    const TimeStopScreenTimeline::Events events = loaded.update(3.0f, 6.0f, Step);
    CHECK(events.started);
    TimeStopScreenState state = loaded.state(Aspect);
    CHECK(state.drain == 1.0f);
    CHECK(state.sigilAlpha == 0.0f);
    CHECK(state.flash < 0.01f);

    // A co-op guest's copy can jump straight to the end: the shatter still plays from its start.
    const TimeStopScreenTimeline::Events ended = loaded.update(0.0f, 0.0f, Step);
    CHECK(ended.shatterStarted);
    state = loaded.state(Aspect);
    CHECK(state.shattering);
    CHECK(state.breakSeconds < 0.0f);
    CHECK(state.drain == 1.0f);

    loaded.clear();
    CHECK_FALSE(loaded.shown());
}

TEST_CASE("Time Stop screen: the fracture covers the screen and every crack is reached by the spread")
{
    const TimeStopFracture fracture = buildTimeStopFracture(12345u, Aspect);
    REQUIRE(fracture.shards.size() > 60);
    REQUIRE(fracture.cracks.size() > 100);
    CHECK(fracture.impact == timeStopImpactPoint(12345u, Aspect));

    // The same seed breaks the same way; another seed elsewhere.
    const TimeStopFracture again = buildTimeStopFracture(12345u, Aspect);
    CHECK(again.shards.size() == fracture.shards.size());
    CHECK(again.shards.front().outline == fracture.shards.front().outline);
    const TimeStopFracture other = buildTimeStopFracture(777u, Aspect);
    CHECK(other.impact != fracture.impact);

    size_t beforeBreak = 0;
    for (const TimeStopCrack &crack : fracture.cracks)
    {
        CHECK(crack.arriveFrom >= 0.0f);
        CHECK(crack.arriveTo > crack.arriveFrom);
        beforeBreak += crack.arriveFrom < 1.0f ? 1 : 0;
    }
    // Nearly every crack has started by the break (the last rings by the far corners may still be running).
    CHECK(beforeBreak * 10 >= fracture.cracks.size() * 9);

    // Sampled points of the screen lie in some shard (the pieces tile it).
    const auto inside = [](const std::vector<std::array<float, 2>> &outline, float x, float y)
    {
        bool in = false;
        for (size_t index = 0, previous = outline.size() - 1; index < outline.size(); previous = index++)
        {
            const std::array<float, 2> &a = outline[index];
            const std::array<float, 2> &b = outline[previous];
            if ((a[1] > y) != (b[1] > y) && x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0])
            {
                in = !in;
            }
        }
        return in;
    };
    int covered = 0;
    int samples = 0;
    for (float y = 0.05f; y < 1.0f; y += 0.1f)
    {
        for (float x = 0.05f; x < Aspect; x += 0.1f)
        {
            ++samples;
            covered += std::any_of(fracture.shards.begin(), fracture.shards.end(),
                [&](const TimeStopShard &shard) { return inside(shard.outline, x, y); }) ? 1 : 0;
        }
    }
    CHECK(covered == samples);
}

TEST_CASE("Time Stop screen: the shatter's draws grow with the cracks and fly apart after the break")
{
    const TimeStopFracture fracture = buildTimeStopFracture(99u, Aspect);
    std::vector<TimeStopShatterVertex> shards;
    std::vector<TimeStopShatterVertex> cracks;

    appendTimeStopShatterVertices(fracture, 0.0f, -1.0f, false, shards, cracks);
    CHECK(shards.empty());
    CHECK(cracks.empty());

    appendTimeStopShatterVertices(fracture, 0.3f, -1.0f, false, shards, cracks);
    const size_t earlyCracks = cracks.size();
    CHECK(earlyCracks > 0);
    CHECK(cracks.size() % 6 == 0);

    shards.clear();
    cracks.clear();
    appendTimeStopShatterVertices(fracture, 1.0f, -1.0f, false, shards, cracks);
    CHECK(cracks.size() > earlyCracks);
    CHECK(shards.size() % 3 == 0);
    const size_t wholeShards = shards.size();
    CHECK(wholeShards > 0);

    // Before the break a shard stays where its picture is (only a slip); after it, it has moved off.
    const auto drift = [](const std::vector<TimeStopShatterVertex> &vertices)
    {
        float most = 0.0f;
        for (const TimeStopShatterVertex &vertex : vertices)
        {
            const float screenU = (vertex.x + 1.0f) * 0.5f;
            const float screenV = (1.0f - vertex.y) * 0.5f;
            most = std::max(most, std::hypot(screenU - vertex.u, screenV - vertex.v));
        }
        return most;
    };
    CHECK(drift(shards) < 0.01f);

    shards.clear();
    cracks.clear();
    appendTimeStopShatterVertices(fracture, 1.0f, 0.6f, false, shards, cracks);
    CHECK(cracks.empty());
    CHECK(shards.size() == wholeShards);
    CHECK(drift(shards) > 0.1f);

    shards.clear();
    appendTimeStopShatterVertices(fracture, 1.0f, TimeStopShardSeconds + 0.01f, false, shards, cracks);
    CHECK(shards.empty());
}
}
