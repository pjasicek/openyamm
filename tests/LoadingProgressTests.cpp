#include "doctest/doctest.h"

#include "game/ui/LoadingProgress.h"

#include <algorithm>
#include <cstdint>
#include <string>
#include <vector>

using OpenYAMM::Game::LoadingProgress;

namespace
{
constexpr double FrameSeconds = 1.0 / 30.0;

struct Run
{
    float largestStep = 0.0f;
    float last = 0.0f;
    bool ranBack = false;
};

// A load of the given length whose stages end where their fractions say, or later by stageDelay of the load.
Run runLoad(double expectedSeconds, double loadSeconds, double stageDelay)
{
    LoadingProgress progress;
    Run run;
    progress.begin(100.0, expectedSeconds);

    for (double elapsed = FrameSeconds; elapsed < loadSeconds; elapsed += FrameSeconds)
    {
        for (const float stage : {0.27f, 0.70f, 0.80f})
        {
            if (elapsed >= (stage + stageDelay) * loadSeconds)
            {
                progress.reach(100.0 + elapsed, stage);
            }
        }

        const float shown = progress.advance(100.0 + elapsed);
        run.largestStep = std::max(run.largestStep, shown - run.last);
        run.ranBack = run.ranBack || shown < run.last;
        run.last = shown;
    }

    return run;
}
}

TEST_CASE("the loading bar runs evenly when the load takes as long as expected")
{
    const Run run = runLoad(3.0, 3.0, 0.0);
    CHECK_FALSE(run.ranBack);
    CHECK(run.largestStep < 0.02f);
    CHECK(run.last > 0.9f);
    CHECK(run.last < 1.0f);
}

TEST_CASE("the loading bar neither jumps nor fills early when the load differs from the expectation")
{
    for (const double loadSeconds : {1.0, 6.0, 25.0})
    {
        for (const double stageDelay : {-0.1, 0.0, 0.1})
        {
            const Run run = runLoad(3.0, loadSeconds, stageDelay);
            CAPTURE(loadSeconds);
            CAPTURE(stageDelay);
            CHECK_FALSE(run.ranBack);
            CHECK(run.largestStep < 0.12f);
            CHECK(run.last > 0.6f);
            CHECK(run.last < 1.0f);
        }
    }
}

TEST_CASE("the loading bar is full only when the load is complete")
{
    LoadingProgress progress;
    progress.begin(0.0, 1.0);
    progress.reach(0.5, 1.0f);
    CHECK(progress.advance(600.0) < 1.0f);
    progress.complete();
    CHECK(progress.fraction() == 1.0f);
    CHECK(progress.advance(601.0) == 1.0f);
    progress.begin(700.0, 1.0);
    CHECK(progress.fraction() == 0.0f);
}

namespace
{
// A bar two pixels high whose columns are blue where the pattern has a '#', opaque black at '.' and clear at ' '.
std::vector<uint8_t> barArt(const std::string &pattern)
{
    std::vector<uint8_t> pixels;

    for (int row = 0; row < 2; ++row)
    {
        for (const char column : pattern)
        {
            const uint8_t blue = column == '.' ? 0 : 134;
            pixels.insert(pixels.end(), {blue, uint8_t(blue / 2), 0, uint8_t(column == ' ' ? 0 : 255)});
        }
    }

    return pixels;
}
}

TEST_CASE("a loading bar drawn as rectangles lights only whole ones")
{
    using OpenYAMM::Game::loadingBarShownWidth;

    for (const char *pPattern : {"###.###.###.###.", "### ### ### ### "})
    {
        const std::vector<float> ends = OpenYAMM::Game::loadingBarRectangleEnds(barArt(pPattern), 16, 2);
        REQUIRE(ends == std::vector<float>{3.0f / 16.0f, 7.0f / 16.0f, 11.0f / 16.0f, 15.0f / 16.0f});
        CHECK(loadingBarShownWidth(ends, 0.0f) == 0.0f);
        CHECK(loadingBarShownWidth(ends, 0.24f) == 0.0f);
        CHECK(loadingBarShownWidth(ends, 0.25f) == ends[0]);
        CHECK(loadingBarShownWidth(ends, 0.6f) == ends[1]);
        CHECK(loadingBarShownWidth(ends, 0.99f) == ends[2]);
        CHECK(loadingBarShownWidth(ends, 1.0f) == ends[3]);
    }

    CHECK(OpenYAMM::Game::loadingBarRectangleEnds(barArt("##.##"), 5, 2) == std::vector<float>{0.4f, 1.0f});
}

TEST_CASE("a loading bar drawn in one piece fills evenly")
{
    const std::vector<float> ends = OpenYAMM::Game::loadingBarRectangleEnds(barArt(".######."), 8, 2);
    CHECK(ends.empty());
    CHECK(OpenYAMM::Game::loadingBarShownWidth(ends, 0.37f) == 0.37f);
    CHECK(OpenYAMM::Game::loadingBarRectangleEnds({}, 8, 2).empty());
}
