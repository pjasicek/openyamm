$input v_texcoord0, v_color0

#include "common.sh"
#include "particle_shading.sh"

SAMPLER2D(s_texColor, 0);
uniform vec4 u_particleParams;

void main()
{
    gl_FragColor = particleShading(texture2D(s_texColor, v_texcoord0), v_color0, u_particleParams, 1.0);
}
