$input v_texcoord0, v_texcoord1, v_color0

#include "common.sh"
#include "particle_shading.sh"
#include "soft_particles.sh"

SAMPLER2D(s_texColor, 0);
uniform vec4 u_particleParams;

void main()
{
    float fade = softParticleFade(gl_FragCoord, v_texcoord1.w, v_texcoord1.xy, v_texcoord1.z);
    gl_FragColor = particleShading(texture2D(s_texColor, v_texcoord0), v_color0, u_particleParams, fade);
}
