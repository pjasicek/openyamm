// An indoor map's scene file (.scene.yml), parsed and applied to the map it belongs to: by default the example mod's
// bloodmoon.blv (OPENYAMM_FUZZ_BLV names another). Covers yaml-cpp on hostile text and every index the scene names.

#include "game/indoor/IndoorMapData.h"
#include "game/maps/IndoorSceneYml.h"
#include "game/maps/MapDeltaData.h"
#include "tests/fuzz/FuzzSupport.h"

#include <cstddef>
#include <cstdint>
#include <cstdlib>
#include <optional>
#include <string>
#include <vector>

namespace
{
const OpenYAMM::Game::IndoorMapData &indoorMap()
{
    static const OpenYAMM::Game::IndoorMapData loaded = []
    {
        const std::vector<uint8_t> bytes = OpenYAMM::Fuzz::readRequiredFile(OpenYAMM::Fuzz::assetPath(
            "../examples/mods/bloodmoon_isle/mods/bloodmoon_isle/maps/bloodmoon.blv", "OPENYAMM_FUZZ_BLV"));
        std::optional<OpenYAMM::Game::IndoorMapData> map = OpenYAMM::Game::IndoorMapDataLoader().loadFromBytes(bytes);

        if (!map)
        {
            std::abort();
        }

        return std::move(*map);
    }();
    return loaded;
}
}

extern "C" int LLVMFuzzerTestOneInput(const uint8_t *pData, size_t size)
{
    const std::string text(reinterpret_cast<const char *>(pData), size);
    std::string error;
    const std::optional<OpenYAMM::Game::IndoorSceneData> scene =
        OpenYAMM::Game::IndoorSceneYmlLoader().loadFromText(text, error);

    if (scene)
    {
        OpenYAMM::Game::IndoorMapData map = indoorMap();
        OpenYAMM::Game::MapDeltaData delta = {};
        OpenYAMM::Game::buildIndoorMapStateFromScene(*scene, map, delta, error);
    }

    return 0;
}
