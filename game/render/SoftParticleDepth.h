#pragma once

#include <bgfx/bgfx.h>

#include <algorithm>

namespace OpenYAMM::Game
{
// What soft particles read (soft_particles.sh): the solid world's distances this frame.
struct SoftParticleDepth
{
    bgfx::TextureHandle linearDepth = BGFX_INVALID_HANDLE;
    // u_softScreen: xy = 1 / world target size, z = the near plane's depth in clip space.
    float screen[4] = {};
};

// Half the depth in world units of the ball a camera-facing sprite of this half size stands for. Capped, since a ball
// just behind a thin wall reaches through it by this much.
inline float softParticleThickness(float halfSize)
{
    return std::clamp(halfSize * 0.6f, 1.0f, 48.0f);
}
}
