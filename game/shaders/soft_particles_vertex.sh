#ifndef OPENYAMM_SOFT_PARTICLES_VERTEX_SH
#define OPENYAMM_SOFT_PARTICLES_VERTEX_SH

uniform vec4 u_softScreen;

// Depth-tests a soft sprite at the front of its ball: the hardware still rejects what the world hides altogether, and
// softParticleFade() decides the rest. The place on the screen does not change.
vec4 softParticlePosition(vec4 position, float thickness)
{
    if (thickness > 0.0 && position.w > 1.0)
    {
        vec4 front = mul(u_proj, vec4(0.0, 0.0, -max(position.w - thickness, 1.0), 1.0));
        // Never in front of the near plane, which would clip a sprite close to the eye.
        float depth = max(front.z / front.w, min(position.z / position.w, u_softScreen.z + 0.00001));
        position.z = depth * position.w;
    }
    return position;
}

#endif
