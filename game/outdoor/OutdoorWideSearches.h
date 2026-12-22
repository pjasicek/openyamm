#pragma once

#include "game/pathfinding/PathfindingTypes.h"

#include <array>
#include <cstddef>

namespace OpenYAMM::Game
{
// Which walkers may search the land for a way to the full node limit: one at a time from about one place toward about
// one target. A pack below a plateau or across the water from the party would otherwise run the same long, fruitless
// search once per member and keep the path workers from everybody else. A short search finds the way in all but the
// long detours, and a way found gives the next walker its turn at once.
class OutdoorWideSearches
{
public:
    bool held(const PathPoint &source, const PathPoint &target, double nowSeconds) const
    {
        for (const Search &search : m_searches)
        {
            if (nowSeconds < search.untilSeconds && isNear(search, source, target))
            {
                return true;
            }
        }

        return false;
    }

    void hold(const PathPoint &source, const PathPoint &target, double nowSeconds)
    {
        constexpr double HoldSeconds = 10.0;
        m_searches[m_next] = {source, target, nowSeconds + HoldSeconds};
        m_next = (m_next + 1) % m_searches.size();
    }

    void release(const PathPoint &source, const PathPoint &target)
    {
        for (Search &search : m_searches)
        {
            if (isNear(search, source, target))
            {
                search.untilSeconds = 0.0;
            }
        }
    }

    void clear()
    {
        m_searches = {};
        m_next = 0;
    }

private:
    struct Search
    {
        PathPoint source;
        PathPoint target;
        double untilSeconds = 0.0;
    };

    static bool isWithin(const PathPoint &left, const PathPoint &right, float distance)
    {
        const float deltaX = left.x - right.x;
        const float deltaY = left.y - right.y;
        return deltaX * deltaX + deltaY * deltaY <= distance * distance;
    }

    static bool isNear(const Search &search, const PathPoint &source, const PathPoint &target)
    {
        constexpr float SourceDistance = 1024.0f;
        constexpr float TargetDistance = 512.0f;
        return isWithin(search.source, source, SourceDistance) && isWithin(search.target, target, TargetDistance);
    }

    std::array<Search, 16> m_searches = {};
    size_t m_next = 0;
};
}
