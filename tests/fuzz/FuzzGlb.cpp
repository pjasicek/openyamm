// A glTF binary model (.glb) with its buffers and images embedded, as a mod's assets/ folder serves it.

#include "engine/models/GltfModelLoader.h"

#include <cstddef>
#include <cstdint>
#include <vector>

extern "C" int LLVMFuzzerTestOneInput(const uint8_t *pData, size_t size)
{
    const std::vector<uint8_t> bytes(pData, pData + size);
    OpenYAMM::Engine::GltfModelLoader().loadBytes(bytes, "fuzz/model.glb", nullptr);
    return 0;
}
