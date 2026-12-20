// A cooked texture (.oytex): its header, the zstd payload and the CPU decode of every level, as the game reads it for
// models, surfaces and sky layers.

#include "engine/render/CookedTexture.h"
#include "engine/render/CookedTextureHeader.h"

#include <cstddef>
#include <cstdint>
#include <exception>
#include <span>

extern "C" int LLVMFuzzerTestOneInput(const uint8_t *pData, size_t size)
{
    const std::span<const uint8_t> bytes(pData, size);
    OpenYAMM::Engine::readCookedTextureSize(bytes);

    try
    {
        const OpenYAMM::Engine::CookedTexture texture = OpenYAMM::Engine::decodeCookedTexture(bytes);

        for (uint8_t level = 0; level < texture.levels; ++level)
        {
            OpenYAMM::Engine::decodeCookedTextureLevelBgra(texture, level);
        }
    }
    catch (const std::exception &)
    {
        // A refusal: what the loaders report.
    }

    return 0;
}
