$input v_texcoord1, v_color0, v_depth

#include "common.sh"
#include "effect_ribbon.sh"
#include "soft_particles.sh"

void main()
{
    // Round across the strip, like a tube.
    vec2 offset = vec2(v_texcoord1.y * 2.0 - 1.0, 0.0);
    float fade = softParticleFade(gl_FragCoord, v_depth, offset, v_texcoord1.w);
    gl_FragColor = effectRibbon(v_texcoord1.xyz, v_color0, fade);
}
