#pragma once

namespace OpenYAMM::Game
{
// How a map's music track plays: once (MM6-MM8 played a map's CD track once on entering the map; docs/reverse_engineering/MUSIC.md), or
// again and again with repeatGapSeconds of silence between two plays (0 loops it seamlessly; MM9 waits 10 s).
struct MusicPlayback
{
    bool repeat = true;
    float repeatGapSeconds = 0.0f;
};

// What the music decoder accepts. The game's own tracks are probed (MP3, and a WAV in the tests); a content mod's track
// is read by FFmpeg's MP3 demuxer and MP3 decoder only, so a mod's file reaches no other parser
// (docs/modding/AUDIO.md, tests/fuzz/FuzzMusic.cpp).
enum class MusicContainer
{
    Probe,
    Mp3,
};
}
