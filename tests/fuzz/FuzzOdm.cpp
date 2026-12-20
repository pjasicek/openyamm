// An outdoor map's geometry (.odm) as a mod's new map serves it.

#include "game/outdoor/OutdoorMapData.h"

#include <cstddef>
#include <cstdint>
#include <vector>

extern "C" int LLVMFuzzerTestOneInput(const uint8_t *pData, size_t size)
{
    const std::vector<uint8_t> bytes(pData, pData + size);
    const OpenYAMM::Game::OutdoorMapDataLoader loader;
    loader.loadFromBytes(bytes);
    return 0;
}
