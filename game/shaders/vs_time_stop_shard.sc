$input a_position, a_texcoord1, a_color0
$output v_texcoord1, v_color0

#include "common.sh"

// Time Stop's shatter (CinematicGrading): shards and cracks in clip space, with the scene uv where the glass was.
void main()
{
    gl_Position = vec4(a_position.xy, 0.0, 1.0);
    v_texcoord1 = a_texcoord1;
    v_color0 = a_color0;
}
