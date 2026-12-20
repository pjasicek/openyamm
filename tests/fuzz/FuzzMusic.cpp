// A mod's music track (assets/music/<name>.mp3): FFmpeg's MP3 demuxer and decoder and the resampler, as MusicStream
// plays a mod's track (MusicContainer::Mp3). Decodes up to a minute of each input.

#include "game/audio/MusicStream.h"

#include <cstddef>
#include <cstdint>
#include <vector>

extern "C" int LLVMFuzzerTestOneInput(const uint8_t *pData, size_t size)
{
    const std::vector<uint8_t> bytes(pData, pData + size);
    OpenYAMM::Game::decodeMusicTrack(bytes, OpenYAMM::Game::MusicContainer::Mp3, 60 * 48000);
    return 0;
}
