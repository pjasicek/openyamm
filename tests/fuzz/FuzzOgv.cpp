#include "engine/ModVideo.h"

extern "C" int LLVMFuzzerTestOneInput(const uint8_t *pData, size_t size)
{
    OpenYAMM::Engine::validModVideo({pData, size});
    return 0;
}
