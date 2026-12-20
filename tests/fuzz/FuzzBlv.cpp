// An indoor map's geometry (.blv) as a mod's new map serves it.

#include "game/indoor/IndoorMapData.h"

#include <cstddef>
#include <cstdint>
#include <vector>

extern "C" int LLVMFuzzerTestOneInput(const uint8_t *pData, size_t size)
{
    const std::vector<uint8_t> bytes(pData, pData + size);
    const OpenYAMM::Game::IndoorMapDataLoader loader;
    loader.loadFromBytes(bytes);
    return 0;
}
