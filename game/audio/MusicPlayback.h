#pragma once

namespace OpenYAMM::Game
{
// How a map's music track plays: once (MM6-MM8 played a map's CD track once on entering the map; re_mm8/MUSIC.md), or
// again and again with repeatGapSeconds of silence between two plays (0 loops it seamlessly; MM9 waits 10 s).
struct MusicPlayback
{
    bool repeat = true;
    float repeatGapSeconds = 0.0f;
};
}
