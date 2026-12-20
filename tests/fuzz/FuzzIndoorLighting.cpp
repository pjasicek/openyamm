// An indoor map's baked lighting (.lighting) against the map it belongs to: by default the shipped xeen_xd20.blv
// (OPENYAMM_FUZZ_BLV names another). The geometry hash field is set to the map's, so the fuzzer reaches the sections.

#include "game/indoor/IndoorBakedLighting.h"
#include "game/indoor/IndoorMapData.h"
#include "tests/fuzz/FuzzSupport.h"

#include <cstddef>
#include <cstdint>
#include <optional>
#include <string>
#include <vector>

namespace
{
struct Geometry
{
    std::vector<uint8_t> bytes;
    OpenYAMM::Game::IndoorMapData map;
};

const Geometry &geometry()
{
    static const Geometry loaded = []
    {
        Geometry result;
        result.bytes = OpenYAMM::Fuzz::readRequiredFile(
            OpenYAMM::Fuzz::assetPath("worlds/xeen/maps/xeen_xd20.blv", "OPENYAMM_FUZZ_BLV"));
        std::optional<OpenYAMM::Game::IndoorMapData> map = OpenYAMM::Game::IndoorMapDataLoader().loadFromBytes(
            result.bytes);

        if (!map)
        {
            std::abort();
        }

        result.map = std::move(*map);
        return result;
    }();
    return loaded;
}
}

extern "C" int LLVMFuzzerTestOneInput(const uint8_t *pData, size_t size)
{
    const Geometry &map = geometry();
    std::vector<uint8_t> bytes(pData, pData + size);
    OpenYAMM::Fuzz::writeLittleEndian(bytes, 16, OpenYAMM::Fuzz::fnv1a64(map.bytes), 8);
    std::string error;
    const std::optional<OpenYAMM::Game::IndoorBakedLighting> lighting =
        OpenYAMM::Game::loadIndoorBakedLighting(bytes, map.bytes, map.map, error);

    // What the renderer does with a loaded file: every page decoded.
    if (lighting)
    {
        for (const OpenYAMM::Game::IndoorBakedLightingPage &page : lighting->pages)
        {
            page.decodePixels();
        }
    }

    return 0;
}
