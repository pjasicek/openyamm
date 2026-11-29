#include "doctest/doctest.h"
#include "game/events/EventRuntime.h"
#include "game/events/ScriptedEventProgram.h"
#include "game/gameplay/VoiceLineQueue.h"

#include <filesystem>
#include <fstream>
#include <iterator>
#include <optional>
#include <string>
#include <vector>

using namespace OpenYAMM::Game;

namespace
{
struct Started
{
    std::string text;
    float clock = 0.0f;
};

std::vector<Started> run(VoiceLineQueue &queue, float seconds, bool hold = false)
{
    std::vector<Started> started;
    constexpr float Step = 1.0f / 30.0f;

    for (float elapsed = 0.0f; elapsed < seconds; elapsed += Step)
    {
        queue.update(Step, hold, "hh_d02.blv",
            [&started](const VoiceLineQueue::Line &line, float clock)
            {
                started.push_back({line.text, clock});
            });
    }

    return started;
}
}

TEST_CASE("voice lines play one at a time, each holding the queue for its clip's length")
{
    VoiceLineQueue queue;
    queue.push({"First.", "first", 4.0f, 0.0f});
    queue.push({"Second.", "second", 2.0f, 0.0f});
    queue.push({"First.", "first", 4.0f, 0.0f});   // the same line from a second script: dropped
    const std::vector<Started> started = run(queue, 10.0f);

    REQUIRE_EQ(started.size(), 2u);
    CHECK_EQ(started[0].text, "First.");
    CHECK_EQ(started[1].text, "Second.");
    CHECK(started[1].clock >= started[0].clock + 4.0f + VoiceLineQueue::GapSeconds - 0.001f);
    CHECK(started[1].clock < started[0].clock + 4.0f + VoiceLineQueue::GapSeconds + 0.1f);
    CHECK_FALSE(queue.playing());
}

TEST_CASE("a delayed voice line waits its time, and no line starts while the queue is held")
{
    VoiceLineQueue queue;
    queue.push({"After the narration.", "late", 3.0f, 6.0f});
    queue.push({"Now.", "now", 2.0f, 0.0f});
    std::vector<Started> started = run(queue, 1.0f, true);
    CHECK(started.empty());

    started = run(queue, 12.0f);
    REQUIRE_EQ(started.size(), 2u);
    // The line with no wait goes first; the delayed one starts when its six seconds are over.
    CHECK_EQ(started[0].text, "Now.");
    CHECK_EQ(started[1].text, "After the narration.");
    CHECK(started[1].clock >= 6.0f);
    CHECK(started[1].clock < 6.1f);
}

TEST_CASE("a following line starts right after its line, and a delayed line of a map left behind is dropped")
{
    VoiceLineQueue queue;
    VoiceLineQueue::Line entry = {"A dungeon's first line.", "enter", 3.0f, 1.0f};
    entry.mapName = "hh_d05.blv";
    queue.push(entry);
    queue.push({"The boss is dead.", "boss", 4.0f, 0.0f});
    queue.push({"Waiting.", "other", 2.0f, 0.5f});
    VoiceLineQueue::Line tag = {"Implant: Siphoner.", "", 2.0f, 0.0f};
    tag.follows = true;
    queue.push({"The Hierarch is dead.", "hierarch", 3.0f, 0.0f});
    queue.push(tag);
    // A line that waits until after the Hierarch's has started: it must not come between his line and its implant.
    queue.push({"Waiting longer.", "later", 2.0f, 7.0f});
    // The party is on D02: D05's line goes; the rest play in order, the implant right after the Hierarch's line.
    const std::vector<Started> started = run(queue, 20.0f);
    REQUIRE_EQ(started.size(), 5u);
    CHECK_EQ(started[0].text, "The boss is dead.");
    CHECK_EQ(started[1].text, "Waiting.");
    CHECK_EQ(started[2].text, "The Hierarch is dead.");
    CHECK_EQ(started[3].text, "Implant: Siphoner.");
    CHECK_EQ(started[4].text, "Waiting longer.");
}

TEST_CASE("evt.PlayVoiceLine queues a spoken line with its text, clip, length and wait")
{
    std::ifstream stream(
        std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/engine/scripts/common/event_support.lua");
    REQUIRE(stream.good());
    const std::string support(std::istreambuf_iterator<char>(stream), {});
    std::string error;
    const std::optional<ScriptedEventProgram> map = ScriptedEventProgram::loadFromLuaText(
        support + "\nRegisterEvent(3, nil, function()\n"
            "    evt.PlayVoiceLine(\"The Queen is dead.\", \"hh_lantern_brood\", 5.5, 2)\n"
            "    evt.PlayVoiceLine(\"Implant: Siphoner.\", \"\", 0, 0, true)\n"
            "    assert(#evt.VoiceLinesStarted() == 0)\nend)\n",
        "@voice_map.lua", ScriptedEventScope::Map, error);
    REQUIRE_MESSAGE(map.has_value(), error.c_str());

    EventRuntime eventRuntime = {};
    EventRuntimeState runtimeState = {};
    REQUIRE(eventRuntime.executeEventById(map, std::nullopt, 3, runtimeState, nullptr));
    REQUIRE_EQ(runtimeState.pendingVoiceLines.size(), 2u);
    CHECK_EQ(runtimeState.pendingVoiceLines[0].text, "The Queen is dead.");
    CHECK_EQ(runtimeState.pendingVoiceLines[0].soundName, "hh_lantern_brood");
    CHECK_EQ(runtimeState.pendingVoiceLines[0].seconds, doctest::Approx(5.5f));
    CHECK_EQ(runtimeState.pendingVoiceLines[0].delaySeconds, doctest::Approx(2.0f));
    CHECK(runtimeState.pendingVoiceLines[1].soundName.empty());
    CHECK(runtimeState.pendingVoiceLines[1].follows);
    CHECK_FALSE(runtimeState.pendingVoiceLines[0].follows);
    // A voice line is no sound of its own until the queue starts it (then a speech sound).
    CHECK(runtimeState.pendingSounds.empty());
}
