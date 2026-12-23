#include "game/ui/LoadingProgress.h"

#include <algorithm>
#include <cstddef>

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

std::vector<float> loadingBarRectangleEnds(const std::vector<uint8_t> &pixelsBgra, int width, int height)
{
    if (width <= 0 || height <= 0 || pixelsBgra.size() < size_t(width) * size_t(height) * 4)
    {
        return {};
    }

    constexpr uint8_t DarkestDrawn = 16;
    std::vector<float> ends;
    bool insideRectangle = false;

    for (int x = 0; x < width; ++x)
    {
        bool drawn = false;

        for (int y = 0; y < height && !drawn; ++y)
        {
            const uint8_t *pPixel = &pixelsBgra[(size_t(y) * size_t(width) + size_t(x)) * 4];
            drawn = pPixel[3] > DarkestDrawn && std::max({pPixel[0], pPixel[1], pPixel[2]}) > DarkestDrawn;
        }

        if (insideRectangle && !drawn)
        {
            ends.push_back(float(x) / float(width));
        }

        insideRectangle = drawn;
    }

    if (insideRectangle)
    {
        ends.push_back(1.0f);
    }

    return ends.size() > 1 ? ends : std::vector<float>{};
}

float loadingBarShownWidth(const std::vector<float> &rectangleEnds, float progress)
{
    const float shown = std::clamp(progress, 0.0f, 1.0f);

    if (rectangleEnds.empty())
    {
        return shown;
    }

    const size_t rectangles = std::min(size_t(shown * float(rectangleEnds.size())), rectangleEnds.size());
    return rectangles == 0 ? 0.0f : rectangleEnds[rectangles - 1];
}
}
