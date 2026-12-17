#pragma once

#include <bgfx/defines.h>

#include <cstdint>

namespace OpenYAMM::Game
{
// The render state that draws a face from its front only (world.yml backFaceCulling, game/maps/BackFaceCulling.h).
// MM6-MM8 faces wind counter-clockwise seen from their front, as the terrain does, so on screen their backs are the
// clockwise triangles; a mirrored view (a water or mirror reflection) turns every winding over. 0 when not culled.
inline uint64_t backFaceCullState(bool culled, bool mirrored)
{
    if (!culled)
    {
        return 0;
    }
    return mirrored ? BGFX_STATE_CULL_CCW : BGFX_STATE_CULL_CW;
}
}
