$input a_position, a_texcoord0, a_texcoord1, a_color0
$output v_texcoord0, v_texcoord1, v_color0

#include "common.sh"
#include "soft_particles_vertex.sh"

// vs_particle for soft particles: texcoord1 is the place on the sprite (xy, -1 to 1) and the ball's half depth.
// v_texcoord1 passes them on with the sprite's distance along the view axis in w.
void main()
{
    vec4 position = mul(u_modelViewProj, vec4(a_position, 1.0));
    gl_Position = softParticlePosition(position, a_texcoord1.z);
    v_texcoord0 = a_texcoord0;
    v_texcoord1 = vec4(a_texcoord1.xyz, position.w);
    v_color0 = a_color0;
}
