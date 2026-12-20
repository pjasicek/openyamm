// An outdoor bake's lamps (.lamps) over the lighting they belong to: by default the shipped Hesper hh_cinder.odm and
// hh_cinder.lighting (OPENYAMM_FUZZ_ODM and OPENYAMM_FUZZ_LIGHTING name others). The geometry hash and lighting length
// fields are set to theirs, so the fuzzer reaches the pages and lamps.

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
    size_t byteCount = 0;
    OpenYAMM::Game::OutdoorLightingData data;
};

Lighting &lighting()
{
    static Lighting loaded = []
    {
        const std::vector<uint8_t> geometryBytes = OpenYAMM::Fuzz::readRequiredFile(
            OpenYAMM::Fuzz::assetPath("worlds/hesper/maps/hh_cinder.odm", "OPENYAMM_FUZZ_ODM"));
        const std::vector<uint8_t> lightingBytes = OpenYAMM::Fuzz::readRequiredFile(
            OpenYAMM::Fuzz::assetPath("worlds/hesper/maps/hh_cinder.lighting", "OPENYAMM_FUZZ_LIGHTING"));
        const std::optional<OpenYAMM::Game::OutdoorMapData> map =
            OpenYAMM::Game::OutdoorMapDataLoader().loadFromBytes(geometryBytes);
        std::string error;
        std::optional<OpenYAMM::Game::OutdoorLightingData> data = map
            ? OpenYAMM::Game::OutdoorLightingDataLoader().loadFromBytes(lightingBytes, geometryBytes, *map, error)
            : std::nullopt;

        if (!data)
        {
            std::abort();
        }

        Lighting result;
        result.byteCount = lightingBytes.size();
        result.data = std::move(*data);
        return result;
    }();
    return loaded;
}
}

extern "C" int LLVMFuzzerTestOneInput(const uint8_t *pData, size_t size)
{
    Lighting &base = lighting();
    std::vector<uint8_t> bytes(pData, pData + size);
    OpenYAMM::Fuzz::writeLittleEndian(bytes, 16, base.data.geometryHash, 8);
    OpenYAMM::Fuzz::writeLittleEndian(bytes, 24, base.byteCount, 8);
    OpenYAMM::Game::OutdoorLightingData &data = base.data;
    std::string error;

    if (OpenYAMM::Game::OutdoorLightingDataLoader().loadLamps(bytes, base.byteCount, data, error))
    {
        std::vector<uint32_t> light;
        std::vector<uint32_t> direction;

        for (uint32_t page = 0; page < data.atlasPages.size(); page += 2)
        {
            data.decodeLocalLightPage(page, light, direction);
        }
    }

    return 0;
}
