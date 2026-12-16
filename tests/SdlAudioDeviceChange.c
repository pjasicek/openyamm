#undef NDEBUG
#include "audio/SDL_sysaudio.h"

#include <assert.h>

int main(void)
{
    assert(SDL_SetHintWithPriority(SDL_HINT_AUDIO_DRIVER, "dummy", SDL_HINT_OVERRIDE));
    assert(SDL_Init(SDL_INIT_AUDIO));

    const SDL_AudioSpec spec = {SDL_AUDIO_F32, 2, 48000};
    SDL_AudioStream *pGame = SDL_OpenAudioDeviceStream(SDL_AUDIO_DEVICE_DEFAULT_PLAYBACK, &spec, NULL, NULL);
    SDL_AudioStream *pVideo = SDL_OpenAudioDeviceStream(SDL_AUDIO_DEVICE_DEFAULT_PLAYBACK, &spec, NULL, NULL);
    assert(pGame && pVideo);
    assert(SDL_ResumeAudioStreamDevice(pGame));
    assert(SDL_ResumeAudioStreamDevice(pVideo));

    int handle = 0;
    SDL_AudioDevice *pOutput = SDL_AddAudioDevice(false, "second output", &spec, &handle);
    assert(pOutput);
    SDL_DefaultAudioDeviceChanged(pOutput);

    // Keep the mixer from walking a stale link before the assertion can report it.
    SDL_LockMutex(pOutput->lock);
    assert(pOutput->logical_devices == pGame->bound_device);
    assert(pGame->bound_device->next == pVideo->bound_device);
    SDL_DestroyAudioStream(pVideo);
    assert(pGame->bound_device->next == NULL);
    SDL_UnlockMutex(pOutput->lock);

    SDL_DestroyAudioStream(pGame);
    SDL_Quit();
    return 0;
}
