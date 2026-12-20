// An outdoor map's baked lighting (.lighting) against the map it belongs to (FuzzOutdoorMap.h). The geometry hash
// field is set to the map's, so the fuzzer reaches the sections.

#include "game/outdoor/OutdoorLightingData.h"
#include "tests/fuzz/FuzzOutdoorMap.h"

#include <cstddef>
#include <cstdint>
#include <optional>
#include <string>
#include <vector>

extern "C" int LLVMFuzzerTestOneInput(const uint8_t *pData, size_t size)
{
    const OpenYAMM::Fuzz::OutdoorMap &map = OpenYAMM::Fuzz::outdoorMap();
    std::vector<uint8_t> bytes(pData, pData + size);
    OpenYAMM::Fuzz::writeLittleEndian(bytes, 16, map.hash, 8);
    std::string error;
    const std::optional<OpenYAMM::Game::OutdoorLightingData> lighting =
        OpenYAMM::Game::OutdoorLightingDataLoader().loadFromBytes(bytes, map.bytes, map.map, error);

    if (lighting)
    {
        for (uint32_t page = 0; page < lighting->atlasPages.size(); page += 2)
        {
            lighting->decodeDirectSunPage(page);
        }
    }

    return 0;
}
