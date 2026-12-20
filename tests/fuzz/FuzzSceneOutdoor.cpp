// An outdoor map's scene file (.scene.yml), parsed and applied to the map it belongs to: by default the example mod's
// bloodmoonisle.odm (OPENYAMM_FUZZ_ODM names another). Covers yaml-cpp on hostile text and every index the scene names.

#include "game/maps/MapDeltaData.h"
#include "game/maps/OutdoorSceneYml.h"
#include "game/outdoor/OutdoorMapData.h"
#include "tests/fuzz/FuzzSupport.h"

#include <cstddef>
#include <cstdint>
#include <cstdlib>
#include <optional>
#include <string>
#include <vector>

namespace
{
const OpenYAMM::Game::OutdoorMapData &outdoorMap()
{
    static const OpenYAMM::Game::OutdoorMapData loaded = []
    {
        const std::vector<uint8_t> bytes = OpenYAMM::Fuzz::readRequiredFile(OpenYAMM::Fuzz::assetPath(
            "../examples/mods/bloodmoon_isle/mods/bloodmoon_isle/maps/bloodmoonisle.odm", "OPENYAMM_FUZZ_ODM"));
        std::optional<OpenYAMM::Game::OutdoorMapData> map =
            OpenYAMM::Game::OutdoorMapDataLoader().loadFromBytes(bytes);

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
    const std::optional<OpenYAMM::Game::OutdoorSceneData> scene =
        OpenYAMM::Game::OutdoorSceneYmlLoader().loadFromText(text, error);

    if (scene)
    {
        OpenYAMM::Game::OutdoorMapData map = outdoorMap();
        OpenYAMM::Game::MapDeltaData delta = {};
        OpenYAMM::Game::buildOutdoorMapStateFromScene(*scene, map, delta, error);
    }

    return 0;
}
