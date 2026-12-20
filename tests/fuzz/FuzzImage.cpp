// An image file by its signature (PNG, which a mod may ship, and the BMP and PCX decoders behind the same call), and
// the header reader that sizes images before they load.

#include "engine/ImageAssetLoader.h"

#include <cstddef>
#include <cstdint>
#include <span>
#include <vector>

extern "C" int LLVMFuzzerTestOneInput(const uint8_t *pData, size_t size)
{
    const std::vector<uint8_t> bytes(pData, pData + size);
    OpenYAMM::Engine::readImageDimensions(std::span<const uint8_t>(bytes));
    OpenYAMM::Engine::ImageDecodeOptions options = {};
    OpenYAMM::Engine::decodeImagePixelsBgra(bytes, "fuzz/image", options);
    options.applyPaletteZeroTransparencyKey = true;
    OpenYAMM::Engine::decodeImagePixelsBgra(bytes, "fuzz/image.png", options);
    return 0;
}
