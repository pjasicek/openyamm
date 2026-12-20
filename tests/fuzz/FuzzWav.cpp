// A sound (.wav): SDL's WAV reader and the conversion to the mixer's format, as AudioSystem loads a clip.

#include "engine/AudioSystem.h"

#include <cstddef>
#include <cstdint>
#include <span>
#include <string>
#include <vector>

extern "C" int LLVMFuzzerTestOneInput(const uint8_t *pData, size_t size)
{
    SDL_AudioSpec outputSpec = {};
    outputSpec.format = SDL_AUDIO_F32LE;
    outputSpec.channels = 2;
    outputSpec.freq = 48000;
    std::vector<float> samples;
    std::string error;
    OpenYAMM::Engine::decodeWavClip(std::span<const uint8_t>(pData, size), outputSpec, samples, error);
    return 0;
}
