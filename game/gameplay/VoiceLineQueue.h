#pragma once

#include <cstddef>
#include <deque>
#include <functional>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
// The spoken lines events ask for (evt.PlayVoiceLine): one at a time and in order, each holding the queue for its
// clip's length, so two lines never talk over each other. A line may wait a while after it is queued (a companion's
// line after a map's own arrival text); no line starts while held (a cinematic hides the status bar).
class VoiceLineQueue
{
public:
    struct Line
    {
        std::string text;
        std::string soundName;
        // How long the line holds the queue: its clip's length (a text-only line: its reading time).
        float seconds = 0.0f;
        // The earliest start, counted from when the line was queued.
        float delaySeconds = 0.0f;
        // Starts right after the line queued just before it (an implant's name after the boss line).
        bool follows = false;
        // A passing remark (Kore's reactions, plan 10.6): dropped, not queued, while another line plays or waits.
        bool dropWhenBusy = false;
        // A delayed line belongs to the map that queued it (a dungeon's first line): it is dropped if the party
        // leaves before it starts. Empty: it plays wherever the party is (a goodbye said on the way out).
        std::string mapName;
    };

    // The silence between two lines.
    static constexpr float GapSeconds = 0.35f;

    // A line equal to one waiting or playing (the same text and sound) is dropped: a hook that runs in two scripts
    // asks twice. A line marked dropWhenBusy is dropped while any line plays or waits.
    void push(const Line &line);
    // Advances the clock and starts the next line when it is due and none plays; start gets the line and the clock.
    // Lines of another map than mapName are dropped.
    void update(float deltaSeconds, bool hold, const std::string &mapName,
        const std::function<void(const Line &, float)> &start);
    bool playing() const;
    // A line plays or waits: a passing remark pushed now would be dropped.
    bool busy() const;
    size_t queuedCount() const;
    float clock() const;

private:
    struct Entry
    {
        Line line;
        float readyAt = 0.0f;
        std::vector<Line> followers;
    };

    std::deque<Entry> m_queue;
    Line m_current;
    float m_clock = 0.0f;
    float m_busyUntil = 0.0f;
};
} // namespace OpenYAMM::Game
