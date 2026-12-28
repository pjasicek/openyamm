$input v_texcoord1, v_color0

#include "common.sh"
#include "effect_ribbon.sh"

void main()
{
    gl_FragColor = effectRibbon(v_texcoord1.xyz, v_color0, 1.0);
}
