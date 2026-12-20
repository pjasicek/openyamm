// An outdoor bake's land-shade states (.landshade) over the lighting they belong to: by default the shipped mm7
// 7out03.odm and 7out03.lighting (OPENYAMM_FUZZ_ODM and OPENYAMM_FUZZ_LIGHTING name others). The geometry and
// lighting hash fields are set to theirs, so the fuzzer reaches the groups and states.

#include "game/outdoor/OutdoorLightingData.h"
#include "game/outdoor/OutdoorMapData.h"
#include "tests/fuzz/FuzzSupport.h"

#include <cstddef>
#include <cstdint>
#include <optional>
#include <string>
#include <vector>

namespace
{
struct Lighting
{
    std::vector<uint8_t> bytes;
    uint64_t hash = 0;
    OpenYAMM::Game::OutdoorLightingData data;
};

// One loaded bake: loadLandShade replaces only its land-shade fields, and the probes swapped in below are swapped
// back before the next input.
Lighting &lighting()
{
    static Lighting loaded = []
    {
        const std::vector<uint8_t> geometryBytes = OpenYAMM::Fuzz::readRequiredFile(
            OpenYAMM::Fuzz::assetPath("worlds/mm7/maps/7out03.odm", "OPENYAMM_FUZZ_ODM"));
        Lighting result;
        result.bytes = OpenYAMM::Fuzz::readRequiredFile(
            OpenYAMM::Fuzz::assetPath("worlds/mm7/maps/7out03.lighting", "OPENYAMM_FUZZ_LIGHTING"));
        result.hash = OpenYAMM::Fuzz::fnv1a64(result.bytes);
        const std::optional<OpenYAMM::Game::OutdoorMapData> map =
            OpenYAMM::Game::OutdoorMapDataLoader().loadFromBytes(geometryBytes);
        std::string error;
        std::optional<OpenYAMM::Game::OutdoorLightingData> data = map
            ? OpenYAMM::Game::OutdoorLightingDataLoader().loadFromBytes(result.bytes, geometryBytes, *map, error)
            : std::nullopt;

        if (!data)
        {
            std::abort();
        }

        result.data = std::move(*data);
        return result;
    }();
    return loaded;
}
}

extern "C" int LLVMFuzzerTestOneInput(const uint8_t *pData, size_t size)
{
    Lighting &base = lighting();
    OpenYAMM::Game::OutdoorLightingData &data = base.data;
    std::vector<uint8_t> bytes(pData, pData + size);
    OpenYAMM::Fuzz::writeLittleEndian(bytes, 16, data.geometryHash, 8);
    OpenYAMM::Fuzz::writeLittleEndian(bytes, 24, base.hash, 8);
    std::string error;

    if (OpenYAMM::Game::OutdoorLightingDataLoader().loadLandShade(bytes, base.bytes, data, error))
    {
        // Every group applied, the pages composed, then every group lifted again (the base probes back).
        data.selectLandShade(std::vector<bool>(data.landShadeGroups.size(), true));
        std::vector<uint32_t> sun;
        std::vector<uint32_t> sky;
        std::vector<uint32_t> direct;
        data.composeLandShadePages(sun, sky, direct);
        data.selectLandShade({});
    }

    return 0;
}
