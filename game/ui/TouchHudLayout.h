#pragma once

#include <cstdlib>
#include <cstring>

namespace OpenYAMM::Game
{
// Whether the gameplay HUD takes its touch screen form (touch_controls.yml over gameplay.yml, the pet HUD's touch
// compartment and Pet button): on Android and iOS; on a desktop only with OPENYAMM_TOUCH_LAYOUT=1 in the environment,
// a preview of the touch layout for captures (the mouse still clicks; touch input stays the phone's).
inline bool touchHudLayout()
{
#if defined(__ANDROID__) || defined(OPENYAMM_IOS)
    return true;
#else
    static const bool preview = []()
    {
        const char *pValue = std::getenv("OPENYAMM_TOUCH_LAYOUT");
        return pValue != nullptr && std::strcmp(pValue, "1") == 0;
    }();
    return preview;
#endif
}
}
