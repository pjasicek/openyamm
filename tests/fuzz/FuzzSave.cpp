// A shared save (.oysav): the whole game as Load reads it, and the summary the Load screen reads first (from a file,
// as it does). The co-op session's save pieces use the same reader (SaveSections).

#include "game/maps/SaveGame.h"
#include "game/maps/SaveSections.h"

#include <cstddef>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <optional>
#include <span>
#include <string>
#include <unistd.h>

namespace
{
const std::filesystem::path &summaryPath()
{
    static const std::filesystem::path path = std::filesystem::temp_directory_path()
        / ("openyamm_fuzz_save_" + std::to_string(getpid()) + ".oysav");
    return path;
}
}

extern "C" int LLVMFuzzerTestOneInput(const uint8_t *pData, size_t size)
{
    std::string error;
    OpenYAMM::Game::SaveSections::decodeGame(std::span<const uint8_t>(pData, size), error);

    {
        std::ofstream file(summaryPath(), std::ios::binary | std::ios::trunc);
        file.write(reinterpret_cast<const char *>(pData), std::streamsize(size));
    }

    OpenYAMM::Game::loadGameSaveSummaryFromPath(summaryPath(), error);
    return 0;
}
