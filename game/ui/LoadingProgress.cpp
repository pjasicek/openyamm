#include "game/ui/LoadingProgress.h"

#include <algorithm>

namespace OpenYAMM::Game
{
void LoadingProgress::begin(double nowSeconds, double expectedSeconds)
{
    *this = {};
    m_startSeconds = nowSeconds;
    m_lastSeconds = nowSeconds;
    m_expectedSeconds = std::clamp(expectedSeconds, 0.25, 120.0);
    m_expectedEndSeconds = nowSeconds + m_expectedSeconds;
}

void LoadingProgress::reach(double nowSeconds, float fraction)
{
    if (fraction <= m_reached || fraction >= 1.0f)
    {
        return;
    }

    m_reached = fraction;
    // What this load's own pace says is left, trusted more the further the load is.
    const double ownPace = elapsedSeconds(nowSeconds) / fraction;
    const double pace = m_expectedSeconds + (ownPace - m_expectedSeconds) * fraction;
    m_expectedEndSeconds = nowSeconds + pace * (1.0 - fraction);
}

float LoadingProgress::advance(double nowSeconds)
{
    const double passed = nowSeconds - m_lastSeconds;

    if (m_fraction >= 1.0f || passed <= 0.0)
    {
        return m_fraction;
    }

    m_lastSeconds = nowSeconds;
    // A load that takes longer than expected slows the bar down instead of stopping it short of the end.
    const double remaining = std::max(
        {m_expectedEndSeconds - nowSeconds, elapsedSeconds(nowSeconds) * 0.15, 0.05});
    m_fraction = float(1.0 - (1.0 - m_fraction) * remaining / (remaining + passed));
    return m_fraction;
}

void LoadingProgress::complete()
{
    m_fraction = 1.0f;
}

float LoadingProgress::fraction() const
{
    return m_fraction;
}

double LoadingProgress::elapsedSeconds(double nowSeconds) const
{
    return std::max(0.0, nowSeconds - m_startSeconds);
}
}
