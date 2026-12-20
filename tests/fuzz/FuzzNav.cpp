// An outdoor map's cooked navigation facets (.nav) against the map they belong to (FuzzOutdoorMap.h).

#include "game/outdoor/OutdoorNavigationData.h"
#include "tests/fuzz/FuzzOutdoorMap.h"

#include <cstddef>
#include <cstdint>
#include <string>
#include <vector>

extern "C" int LLVMFuzzerTestOneInput(const uint8_t *pData, size_t size)
{
    const OpenYAMM::Fuzz::OutdoorMap &map = OpenYAMM::Fuzz::outdoorMap();
    std::vector<uint8_t> bytes(pData, pData + size);
    OpenYAMM::Fuzz::stampOutdoorCompanionHeader(bytes, map);
    std::string error;
    OpenYAMM::Game::OutdoorNavigationDataLoader().loadFromBytes(bytes, map.bytes, map.map, error);
    return 0;
}
