#pragma once

// The shipped outdoor map the outdoor companion targets read their input against: mm8 out07.odm by default
// (OPENYAMM_FUZZ_ODM names another).

#include "game/outdoor/OutdoorMapData.h"
#include "tests/fuzz/FuzzSupport.h"

#include <cstdint>
#include <cstdlib>
#include <optional>
#include <vector>

namespace OpenYAMM::Fuzz
{
struct OutdoorMap
{
    std::vector<uint8_t> bytes;
    uint64_t hash = 0;
    uint32_t bModelCount = 0;
    uint32_t faceCount = 0;
    Game::OutdoorMapData map;
};

inline const OutdoorMap &outdoorMap()
{
    static const OutdoorMap loaded = []
    {
        OutdoorMap result;
        result.bytes = readRequiredFile(assetPath("worlds/mm8/maps/out07.odm", "OPENYAMM_FUZZ_ODM"));
        result.hash = fnv1a64(result.bytes);
        std::optional<Game::OutdoorMapData> map = Game::OutdoorMapDataLoader().loadFromBytes(result.bytes);

        if (!map)
        {
            std::abort();
        }

        result.map = std::move(*map);
        result.bModelCount = uint32_t(result.map.bmodels.size());

        for (const Game::OutdoorBModel &bModel : result.map.bmodels)
        {
            result.faceCount += uint32_t(bModel.faces.size());
        }

        return result;
    }();
    return loaded;
}

// The header fields a cooked companion copies from its map (hash at 24, bmodel and face counts at 32 and 36), set to
// the map's so the fuzzer reaches the records.
inline void stampOutdoorCompanionHeader(std::vector<uint8_t> &bytes, const OutdoorMap &map)
{
    writeLittleEndian(bytes, 24, map.hash, 8);
    writeLittleEndian(bytes, 32, map.bModelCount, 4);
    writeLittleEndian(bytes, 36, map.faceCount, 4);
}
}
