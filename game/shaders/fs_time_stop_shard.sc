$input v_texcoord1, v_color0

#include "common.sh"
#include "time_stop.sh"

SAMPLER2D(s_gradeScene, 0);
// The screen pass's numbers (fs_cinematic_grading TIME_STOP); [3].z is the white flash, which lies over the shards too.
uniform vec4 u_timeStop[6];

// Time Stop's shatter (TimeStopShatterVertex): v_texcoord1 = scene uv, edge or side, kind.
// A shard (kind 0) shows the drained world where it was, shaded as it tumbles (colour r), with a glint (g) and a
// light rim along its broken edges (b), at opacity a. A crack (kind 1) is a hot white core in a violet glow, added
// (brightness r, opacity a).
void main()
{
    if (v_texcoord1.w > 0.5)
    {
        float side = v_texcoord1.z;
        float core = exp(-side * side * 22.0);
        float halo = exp(-side * side * 3.0) * 0.35;
        vec3 crack = vec3(0.6, 0.4, 1.0) * halo + vec3(1.0, 0.96, 1.0) * core;
        gl_FragColor = vec4(crack * (v_color0.r * v_color0.a), 1.0);
        return;
    }

    vec3 scene = texture2D(s_gradeScene, v_texcoord1.xy).rgb;
    vec3 color = timeStopDrained(scene) * v_color0.r;
    float rim = (1.0 - smoothstep(0.0, 0.05, v_texcoord1.z)) * v_color0.b;
    color += vec3(0.85, 0.75, 1.0) * rim * 0.8 + vec3(1.0, 0.97, 1.0) * v_color0.g;
    color = mix(color, vec3(0.96, 0.92, 1.0), u_timeStop[3].z);
    gl_FragColor = vec4(clamp(color, 0.0, 1.0), v_color0.a);
}
