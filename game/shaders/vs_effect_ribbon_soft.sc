$input a_position, a_texcoord1, a_color0
$output v_texcoord1, v_color0, v_depth

#include "common.sh"
#include "soft_particles_vertex.sh"

// vs_effect_ribbon for soft particles: texcoord1.w is the strip's half depth, v_depth its distance along the view axis.
void main()
{
    vec4 position = mul(u_modelViewProj, vec4(a_position, 1.0));
    gl_Position = softParticlePosition(position, a_texcoord1.w);
    v_texcoord1 = a_texcoord1;
    v_color0 = a_color0;
    v_depth = position.w;
}
