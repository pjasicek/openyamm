#include "game/gameplay/VoiceLineQueue.h"

#include <algorithm>

namespace OpenYAMM::Game
{
namespace
{
bool sameLine(const VoiceLineQueue::Line &left, const VoiceLineQueue::Line &right)
{
    return left.text == right.text && left.soundName == right.soundName;
}
}

void VoiceLineQueue::push(const Line &line)
{
    if (line.text.empty() && line.soundName.empty())
    {
        return;
    }

    if (playing() && sameLine(m_current, line))
    {
        return;
    }

    if (line.dropWhenBusy && busy())
    {
        return;
    }

    for (const Entry &entry : m_queue)
    {
        if (sameLine(entry.line, line))
        {
            return;
        }
    }

    if (line.follows && !m_queue.empty())
    {
        m_queue.back().followers.push_back(line);
        return;
    }

    m_queue.push_back({line, m_clock + std::max(line.delaySeconds, 0.0f), {}});
}

void VoiceLineQueue::update(float deltaSeconds, bool hold, const std::string &mapName,
    const std::function<void(const Line &, float)> &start)
{
    m_clock += std::max(deltaSeconds, 0.0f);
    m_queue.erase(std::remove_if(m_queue.begin(), m_queue.end(),
        [&mapName](const Entry &entry)
        {
            return !entry.line.mapName.empty() && entry.line.mapName != mapName;
        }),
        m_queue.end());

    if (hold || m_queue.empty() || m_clock < m_busyUntil)
    {
        return;
    }

    // The first line that is due: a later line whose wait is over goes before an earlier one still waiting.
    std::deque<Entry>::iterator next = std::find_if(m_queue.begin(), m_queue.end(),
        [this](const Entry &entry)
        {
            return entry.readyAt <= m_clock;
        });

    if (next == m_queue.end())
    {
        return;
    }

    m_current = next->line;
    std::vector<Line> followers = std::move(next->followers);
    m_queue.erase(next);

    // Its followers go next, at the front: before anything else that is due by then.
    for (std::vector<Line>::reverse_iterator follower = followers.rbegin(); follower != followers.rend(); ++follower)
    {
        m_queue.push_front(Entry{*follower, m_clock, {}});
    }

    m_busyUntil = m_clock + std::max(m_current.seconds, 0.0f) + GapSeconds;
    start(m_current, m_clock);
}

bool VoiceLineQueue::playing() const
{
    return m_clock < m_busyUntil;
}

bool VoiceLineQueue::busy() const
{
    return playing() || !m_queue.empty();
}

size_t VoiceLineQueue::queuedCount() const
{
    return m_queue.size();
}

float VoiceLineQueue::clock() const
{
    return m_clock;
}
} // namespace OpenYAMM::Game
