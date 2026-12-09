#pragma once

#include "game/maps/SaveGame.h"

#include <doctest/doctest.h>

#include <algorithm>
#include <chrono>
#include <cstddef>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iterator>
#include <string>
#include <vector>

// Tests that turn a save into an older version's cut what each later version added. These are the bytes version 214
// added to every indoor map state (devdocs/SAVED_MAP_STATE_IDENTITY.md): its revealed automap line keys, an empty
// list in a test's save, and its placed actor count.
namespace SaveIndoorResetCarryCuts
{
inline std::vector<uint8_t> serialize(const OpenYAMM::Game::GameSaveData &save)
{
    const uint64_t ticks = uint64_t(std::chrono::steady_clock::now().time_since_epoch().count());
    const std::filesystem::path path =
        std::filesystem::temp_directory_path() / ("openyamm_reset_carry_cut_" + std::to_string(ticks) + ".oysav");
    std::string error;
    REQUIRE_MESSAGE(OpenYAMM::Game::saveGameDataToPath(path, save, error), error);
    std::ifstream file(path, std::ios::binary);
    std::vector<uint8_t> bytes((std::istreambuf_iterator<char>(file)), std::istreambuf_iterator<char>());
    file.close();
    std::filesystem::remove(path);
    return bytes;
}

// The save with every indoor map state's placed actor count set to `count`, which keeps its size.
inline OpenYAMM::Game::GameSaveData withPlacedActorCounts(const OpenYAMM::Game::GameSaveData &save, uint32_t count)
{
    OpenYAMM::Game::GameSaveData marked = save;
    marked.indoorScene.placedActorCount = count;

    for (auto &[key, state] : marked.indoorSceneStates)
    {
        state.placedActorCount = count;
    }

    return marked;
}

// The offsets, in `save` as it serializes, of each byte version 214 added.
inline std::vector<size_t> offsets(const OpenYAMM::Game::GameSaveData &save)
{
    const std::vector<uint8_t> first = serialize(withPlacedActorCounts(save, 0x5a5a5a5au));
    const std::vector<uint8_t> second = serialize(withPlacedActorCounts(save, 0xa5a5a5a5u));
    REQUIRE_EQ(first.size(), second.size());
    std::vector<size_t> cuts;

    for (size_t index = 0; index < first.size();)
    {
        if (first[index] == second[index])
        {
            ++index;
            continue;
        }

        // The count, and before it the line keys: an empty list, its zero length.
        REQUIRE(index >= sizeof(uint64_t));
        REQUIRE(index + sizeof(uint32_t) <= first.size());

        for (size_t offset = index - sizeof(uint64_t); offset < index; ++offset)
        {
            REQUIRE_EQ(first[offset], 0);
        }

        for (size_t offset = index - sizeof(uint64_t); offset < index + sizeof(uint32_t); ++offset)
        {
            cuts.push_back(offset);
        }

        index += sizeof(uint32_t);
    }

    return cuts;
}

// Cuts them from `bytes`, which must still be `save` as it serializes.
inline void erase(const OpenYAMM::Game::GameSaveData &save, std::vector<uint8_t> &bytes)
{
    REQUIRE_EQ(serialize(save).size(), bytes.size());
    std::vector<size_t> cuts = offsets(save);
    std::sort(cuts.rbegin(), cuts.rend());

    for (const size_t offset : cuts)
    {
        bytes.erase(bytes.begin() + std::ptrdiff_t(offset));
    }
}
}
