#include "core/OutdoorPits.h"

#include "core/Json.h"

#include <algorithm>
#include <cmath>
#include <deque>
#include <set>

namespace OpenYAMM::Studio
{
namespace
{
constexpr double CellSize = 512.0;
// game/outdoor/OutdoorMovementController.cpp terrainSlopeTooHigh: a triangle whose corners lie more than this apart
// in height (OutdoorMapData::TerrainTileSize).
constexpr double SteepSpan = 512.0;

// The land's triangles: two a cell, t = (cell y * (side - 1) + cell x) * 2 + k. k 0: the north-east half (corners
// (x, y), (x + 1, y), (x + 1, y + 1)), k 1: the south-west half ((x, y), (x, y + 1), (x + 1, y + 1)), as the game
// splits a cell (game/outdoor/OutdoorMovementController.cpp: fraction x >= fraction y takes z00, z10, z11).
class Triangles
{
public:
    explicit Triangles(const OutdoorPitLand &land)
        : m_land(land)
        , m_cells(std::max(0, land.side - 1))
    {
    }

    size_t count() const
    {
        return static_cast<size_t>(m_cells) * static_cast<size_t>(m_cells) * 2;
    }

    std::array<size_t, 3> corners(size_t triangle) const
    {
        const int cell = static_cast<int>(triangle / 2);
        const int x = cell % m_cells;
        const int y = cell / m_cells;
        return triangle % 2 == 0 ? std::array<size_t, 3>{node(x, y), node(x + 1, y), node(x + 1, y + 1)}
                                 : std::array<size_t, 3>{node(x, y), node(x, y + 1), node(x + 1, y + 1)};
    }

    // The triangles across its three edges, each with the corner of the neighbour off the shared edge; none where
    // the map ends.
    std::vector<std::pair<size_t, size_t>> neighbours(size_t triangle) const
    {
        const int cell = static_cast<int>(triangle / 2);
        const int x = cell % m_cells;
        const int y = cell / m_cells;
        std::vector<std::pair<size_t, size_t>> found;
        const auto add = [&](int cellX, int cellY, size_t half, size_t far)
        {
            if (cellX >= 0 && cellY >= 0 && cellX < m_cells && cellY < m_cells)
            {
                found.emplace_back(static_cast<size_t>(cellY * m_cells + cellX) * 2 + half, far);
            }
        };

        if (triangle % 2 == 0)
        {
            add(x, y, 1, node(x, y + 1));
            add(x, y - 1, 1, node(x, y - 1));
            add(x + 1, y, 1, node(x + 2, y + 1));
        }
        else
        {
            add(x, y, 0, node(x + 1, y));
            add(x - 1, y, 0, node(x - 1, y));
            add(x, y + 1, 0, node(x + 1, y + 2));
        }

        return found;
    }

    double height(size_t node) const
    {
        return m_land.heights[node];
    }

    double middle(size_t triangle) const
    {
        const std::array<size_t, 3> at = corners(triangle);
        return (height(at[0]) + height(at[1]) + height(at[2])) / 3.0;
    }

    bool steep(size_t triangle) const
    {
        const std::array<size_t, 3> at = corners(triangle);
        const double low = std::min({height(at[0]), height(at[1]), height(at[2])});
        const double high = std::max({height(at[0]), height(at[1]), height(at[2])});
        return high - low > SteepSpan;
    }

    // Its middle in the sketch's cells.
    std::array<double, 2> cellOf(size_t triangle) const
    {
        const int cell = static_cast<int>(triangle / 2);
        const double x = cell % m_cells;
        const double y = cell / m_cells;
        return triangle % 2 == 0 ? std::array<double, 2>{x + 2.0 / 3.0, y + 1.0 / 3.0}
                                 : std::array<double, 2>{x + 1.0 / 3.0, y + 2.0 / 3.0};
    }

    // Within the square the party walks, on land.
    bool walked(size_t triangle) const
    {
        const size_t cellIndex = triangle / 2;
        const size_t voidIndex = (cellIndex / static_cast<size_t>(m_cells)) * static_cast<size_t>(m_land.side)
            + cellIndex % static_cast<size_t>(m_cells);

        if (voidIndex < m_land.voidCells.size() && m_land.voidCells[voidIndex] != 0)
        {
            return false;
        }

        if (m_land.bounds <= 0.0)
        {
            return true;
        }

        const std::array<double, 2> cell = cellOf(triangle);
        const double half = m_land.side / 2;
        return std::abs((cell[0] - half) * CellSize) <= m_land.bounds
            && std::abs((half - cell[1]) * CellSize) <= m_land.bounds;
    }

    // Whether the party on `from` steps onto `to` across their shared edge (`far`: the corner of `to` off it).
    bool steps(size_t from, size_t to, size_t far) const
    {
        if (!walked(to))
        {
            return false;
        }

        if (!steep(to) || steep(from))
        {
            return true;
        }

        // Onto a steep triangle from gentle ground only where it does not rise from the edge.
        double edge = 0.0;

        for (const size_t corner : corners(to))
        {
            edge += corner == far ? 0.0 : height(corner) * 0.5;
        }

        return height(far) <= edge + 0.5;
    }

    // The triangle under a place in map units, or count() off the map.
    size_t under(const std::array<double, 2> &place) const
    {
        const double gridX = place[0] / CellSize + m_land.side / 2;
        const double gridY = m_land.side / 2 - place[1] / CellSize;
        const int x = static_cast<int>(std::floor(gridX));
        const int y = static_cast<int>(std::floor(gridY));

        if (x < 0 || y < 0 || x >= m_cells || y >= m_cells)
        {
            return count();
        }

        return static_cast<size_t>(y * m_cells + x) * 2 + (gridX - x >= gridY - y ? 0 : 1);
    }

private:
    size_t node(int x, int y) const
    {
        return static_cast<size_t>(y) * static_cast<size_t>(m_land.side) + static_cast<size_t>(x);
    }

    const OutdoorPitLand &m_land;
    int m_cells = 0;
};

// The triangles from which the party walks to one of `targets` (`targets` included).
std::vector<bool> walksTo(const Triangles &triangles, const std::vector<size_t> &targets)
{
    std::vector<bool> reaches(triangles.count(), false);
    std::deque<size_t> queue;

    for (const size_t target : targets)
    {
        if (!reaches[target])
        {
            reaches[target] = true;
            queue.push_back(target);
        }
    }

    while (!queue.empty())
    {
        const size_t to = queue.front();
        queue.pop_front();
        const std::vector<std::pair<size_t, size_t>> around = triangles.neighbours(to);

        for (const std::pair<size_t, size_t> &from : around)
        {
            // The corner of `to` off the edge it shares with `from`.
            size_t far = 0;

            for (const std::pair<size_t, size_t> &back : triangles.neighbours(from.first))
            {
                far = back.first == to ? back.second : far;
            }

            if (!reaches[from.first] && triangles.walked(from.first) && triangles.steps(from.first, to, far))
            {
                reaches[from.first] = true;
                queue.push_back(from.first);
            }
        }
    }

    return reaches;
}
}

std::vector<OutdoorPit> findOutdoorPits(const OutdoorPitLand &land, const std::array<double, 2> &start)
{
    std::vector<OutdoorPit> pits;

    if (land.side < 2 || land.heights.size() != static_cast<size_t>(land.side) * static_cast<size_t>(land.side))
    {
        return pits;
    }

    const Triangles triangles(land);
    const size_t first = triangles.under(start);

    if (first >= triangles.count())
    {
        return pits;
    }

    // Where the party walks from the start.
    std::vector<bool> reached(triangles.count(), false);
    std::deque<size_t> queue = {first};
    reached[first] = true;

    while (!queue.empty())
    {
        const size_t from = queue.front();
        queue.pop_front();

        for (const std::pair<size_t, size_t> &to : triangles.neighbours(from))
        {
            if (!reached[to.first] && triangles.steps(from, to.first, to.second))
            {
                reached[to.first] = true;
                queue.push_back(to.first);
            }
        }
    }

    // Where it walks back to the start from; what it reaches and cannot leave, side by side, is a pit.
    const std::vector<bool> returns = walksTo(triangles, {first});
    std::vector<bool> taken(triangles.count(), false);

    for (size_t seed = 0; seed < triangles.count(); ++seed)
    {
        if (!reached[seed] || returns[seed] || taken[seed])
        {
            continue;
        }

        OutdoorPit pit;
        pit.floor = triangles.middle(seed);
        std::array<double, 2> sum = {0.0, 0.0};
        size_t count = 0;
        std::deque<size_t> region = {seed};
        taken[seed] = true;

        while (!region.empty())
        {
            const size_t at = region.front();
            region.pop_front();
            const std::array<double, 2> cell = triangles.cellOf(at);
            sum = {sum[0] + cell[0], sum[1] + cell[1]};
            ++count;
            pit.floor = std::min(pit.floor, triangles.middle(at));

            for (const std::pair<size_t, size_t> &next : triangles.neighbours(at))
            {
                if (reached[next.first] && !returns[next.first] && !taken[next.first])
                {
                    taken[next.first] = true;
                    region.push_back(next.first);
                }
            }
        }

        pit.cells = count * 0.5;
        pit.cell = {sum[0] / count, sum[1] / count};
        pits.push_back(pit);
    }

    std::stable_sort(pits.begin(), pits.end(), [](const OutdoorPit &one, const OutdoorPit &other)
    {
        return one.cells > other.cells;
    });
    return pits;
}

bool outdoorRegionHasWayOut(const OutdoorPitLand &land, const std::vector<size_t> &region)
{
    if (land.side < 2 || land.heights.size() != static_cast<size_t>(land.side) * static_cast<size_t>(land.side)
        || region.empty())
    {
        return true;
    }

    const Triangles triangles(land);
    const std::set<size_t> nodes(region.begin(), region.end());
    std::vector<size_t> outside;
    std::vector<size_t> standing;

    for (size_t triangle = 0; triangle < triangles.count(); ++triangle)
    {
        const std::array<size_t, 3> at = triangles.corners(triangle);
        const bool touches = nodes.contains(at[0]) || nodes.contains(at[1]) || nodes.contains(at[2]);

        if (!touches && triangles.walked(triangle))
        {
            outside.push_back(triangle);
        }
        else if (touches && !triangles.steep(triangle) && triangles.walked(triangle))
        {
            standing.push_back(triangle);
        }
    }

    const std::vector<bool> leaves = walksTo(triangles, outside);
    return std::all_of(standing.begin(), standing.end(), [&leaves](size_t triangle)
    {
        return leaves[triangle];
    });
}

std::string outdoorPitWarning(const OutdoorPit &pit)
{
    return "land: a pit the party walks or falls into and cannot walk out of: " + formatNumber(pit.cells)
        + " cells round cell [" + formatNumber(std::round(pit.cell[0] * 10.0) / 10.0) + ", "
        + formatNumber(std::round(pit.cell[1] * 10.0) / 10.0) + "], its floor at " + formatNumber(std::round(pit.floor))
        + ", ringed by ground that rises more than 512 a cell (too steep to step up onto). Give it a way out (a ramp, "
        "a cut's `open` edge, a slope of 512 a cell or less) or fill it in; a model's stairs out of it are not "
        "counted";
}
}
