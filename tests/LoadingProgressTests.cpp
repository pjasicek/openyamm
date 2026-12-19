#include "doctest/doctest.h"

#include "game/ui/LoadingProgress.h"

#include <algorithm>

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
