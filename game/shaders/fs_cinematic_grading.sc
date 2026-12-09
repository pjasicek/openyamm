$input v_texcoord0
#include "common.sh"

SAMPLER2D(s_gradeScene, 0);
// The blurred half-resolution glow (bloom, lighting plan phase 7).
SAMPLER2D(s_gradeBloom, 2);
// x: grade strength, w: sharpening 0..1.
uniform vec4 u_gradeParams;
// x: bloom strength (0: none).
uniform vec4 u_gradeBloom;

// Contrast-adaptive sharpening (after AMD FidelityFX CAS): subtracts the four direct neighbours, weighted down
// where the neighbourhood already spans most of the range, so hard edges do not ring or brighten aliasing.
// Full strength sits between CAS's lowest and highest sharpness: its highest turns the sky's dithering into grain.
// Lower strengths fade towards none.
vec3 sharpen(vec3 centre, vec2 uv, float strength)
{
    vec2 texel = u_viewTexel.xy;
    vec3 up = texture2D(s_gradeScene, uv - vec2(0.0, texel.y)).rgb;
    vec3 down = texture2D(s_gradeScene, uv + vec2(0.0, texel.y)).rgb;
    vec3 left = texture2D(s_gradeScene, uv - vec2(texel.x, 0.0)).rgb;
    vec3 right = texture2D(s_gradeScene, uv + vec2(texel.x, 0.0)).rgb;
    vec3 low = min(centre, min(min(up, down), min(left, right)));
    vec3 high = max(centre, max(max(up, down), max(left, right)));
    vec3 headroom = sqrt(clamp(min(low, 1.0 - high) / max(high, vec3_splat(0.0001)), 0.0, 1.0));
    vec3 weight = headroom * (-0.15 * strength);
    return clamp((centre + (up + down + left + right) * weight) / (1.0 + 4.0 * weight), 0.0, 1.0);
}

// The display-referred grade: lifts shadow and midtone detail with black and white anchored, working on luminance
// so neutral stone stays neutral, and mutes orange roofs and earth more than red foliage, greens and blues less.
// Computed per pixel: a 3D LUT fetch cost more (about 11 us of the 52 us pass at 1600x900 on an RTX 3060 Ti).
vec3 gradeColor(vec3 color)
{
    float luminance = dot(color, vec3(0.2126, 0.7152, 0.0722));
    float remaining = 1.0 - luminance;
    float tone = luminance + 0.16 * luminance * remaining * remaining - 0.06 * luminance * luminance * remaining;
    float chroma = max(max(color.r, color.g), color.b) - min(min(color.r, color.g), color.b);
    float inverseChroma = 1.0 / max(chroma, 0.0001);
    // Smooth hue weights; near-neutral colours fade out of the masks.
    float orange = 4.0 * max(0.0, color.r - color.g) * max(0.0, color.g - color.b) * inverseChroma * inverseChroma;
    float green = max(0.0, color.g - max(color.r, color.b)) * inverseChroma;
    float blue = max(0.0, color.b - max(color.r, color.g)) * inverseChroma;
    float hueWeight = min(chroma / 0.08, 1.0);
    float saturation = 0.92 - hueWeight * (0.25 * orange + 0.10 * green + 0.08 * blue);
    return clamp(tone + (color - luminance) * saturation, 0.0, 1.0);
}

#if TIME_STOP
// Time Stop's screen (fs_cinematic_grading_time_stop, devdocs/plans/ARCANE_IMPLEMENTATION.md phase 4; the numbers
// come from TimeStopScreenTimeline). Points in screen units: x 0..aspect from the left, y 0..1 from the top.
#include "time_stop.sh"

// The great clock sigil (the HUD picture time_stop_sigil: its alpha is the line).
SAMPLER2D(s_timeStopSigil, 3);
// [0] wave centre xy, aspect, 1 when texture v runs upwards; [1] wave radius, front width, front strength, drain;
// [2] impact xy, colour return radius (negative: none), its front strength; [3] pull, chroma, flash, vignette;
// [4] sigil opacity, radius, cos and sin of its turn; [5] x: the glow gathering at the centre.
uniform vec4 u_timeStop[6];

vec2 timeStopScreen(vec2 uv)
{
    return vec2(uv.x * u_timeStop[0].z, u_timeStop[0].w > 0.5 ? 1.0 - uv.y : uv.y);
}

vec2 timeStopUv(vec2 screen)
{
    return vec2(screen.x / u_timeStop[0].z, u_timeStop[0].w > 0.5 ? 1.0 - screen.y : screen.y);
}

// The sigil's line at a screen point, centred and turned clockwise by the angle (cos, sin).
float timeStopSigil(vec2 screen, vec2 centre, float radius, vec2 turn)
{
    vec2 p = (screen - centre) / radius;
    vec2 st = vec2(turn.x * p.x + turn.y * p.y, -turn.y * p.x + turn.x * p.y) * 0.5 + 0.5;
    if (st.x < 0.0 || st.y < 0.0 || st.x > 1.0 || st.y > 1.0)
    {
        return 0.0;
    }
    return texture2D(s_timeStopSigil, st).a;
}

void main()
{
    vec2 screen = timeStopScreen(v_texcoord0);
    vec2 centre = u_timeStop[0].xy;
    vec2 fromCentre = screen - centre;
    float centreDistance = length(fromCentre);
    vec2 outward = fromCentre / max(centreDistance, 0.0001);
    float waveRadius = u_timeStop[1].x;
    float frontWidth = u_timeStop[1].y;
    float front = (centreDistance - waveRadius) / frontWidth;
    float band = u_timeStop[1].z * exp(-front * front);
    vec2 fromImpact = screen - u_timeStop[2].xy;
    float impactDistance = length(fromImpact);
    float returnFront = (impactDistance - u_timeStop[2].z) / 0.16;
    float returnBand = u_timeStop[2].z < 0.0 ? 0.0 : u_timeStop[2].w * exp(-returnFront * returnFront);

    // The picture pulled in towards the caster (or kicked out), bulged like a lens at each front, its colours split
    // outward.
    vec2 offset = fromCentre * u_timeStop[3].x - outward * (0.035 * band * front)
        - fromImpact / max(impactDistance, 0.0001) * (0.02 * returnBand * returnFront);
    float split = u_timeStop[3].y * (0.35 + centreDistance) + 0.006 * (band + returnBand);
    vec2 base = screen + offset;
    vec4 middle = texture2D(s_gradeScene, timeStopUv(base));
    vec3 color = vec3(texture2D(s_gradeScene, timeStopUv(base + outward * split)).r, middle.g,
        texture2D(s_gradeScene, timeStopUv(base - outward * split)).b);
    color = clamp(color, 0.0, 1.0);
    if (u_gradeParams.x > 0.0)
    {
        color = mix(color, gradeColor(color), u_gradeParams.x);
    }
    if (u_gradeBloom.x > 0.0)
    {
        vec3 bloom = clamp(texture2D(s_gradeBloom, timeStopUv(base)).rgb * u_gradeBloom.x, 0.0, 1.0);
        color = 1.0 - (1.0 - color) * (1.0 - bloom);
    }

    // Drained behind the creation's front, until the colour floods back from the shatter's impact.
    float inside = 1.0 - smoothstep(waveRadius - frontWidth * 0.6, waveRadius + frontWidth * 0.2, centreDistance);
    float back = u_timeStop[2].z < 0.0 ? 0.0 : 1.0 - smoothstep(u_timeStop[2].z - 0.2, u_timeStop[2].z, impactDistance);
    color = mix(color, timeStopDrained(color), u_timeStop[1].w * inside * (1.0 - back));
    // The fronts' light: violet in the band, white at its crest; the colour's return a paler white.
    color += mix(vec3(0.5, 0.3, 1.0), vec3(1.0, 0.96, 1.0), band * band) * band * 0.65;
    color += vec3(0.95, 0.92, 1.0) * returnBand * 0.35;

    // Dark violet edges.
    vec2 edge = (v_texcoord0 - 0.5) * 2.0;
    float edgeWeight = smoothstep(0.45, 1.45, length(edge));
    color = mix(color, vec3(0.05, 0.015, 0.11), u_timeStop[3].w * edgeWeight * edgeWeight);
    // The glow gathering round the caster before the impact.
    color += vec3(0.6, 0.38, 1.0) * u_timeStop[5].x * exp(-centreDistance * centreDistance * 7.0);

    // The great clock sigil, with two fading echoes outside it (its burst outward) and a smaller copy turning
    // the other way inside it.
    if (u_timeStop[4].x > 0.0)
    {
        float radius = u_timeStop[4].y;
        vec2 turn = u_timeStop[4].zw;
        float sigilLine = timeStopSigil(screen, centre, radius, turn)
            + 0.4 * timeStopSigil(screen, centre, radius * 1.045, turn)
            + 0.2 * timeStopSigil(screen, centre, radius * 1.1, turn)
            + 0.6 * timeStopSigil(screen, centre, radius * 0.56, vec2(turn.x, -turn.y));
        float light = clamp(sigilLine, 0.0, 1.6) * u_timeStop[4].x;
        color += vec3(0.62, 0.44, 1.0) * light;
        color = mix(color, vec3(1.0, 0.97, 1.0), clamp(light, 0.0, 1.0) * 0.25);
    }

    color = mix(color, vec3(0.96, 0.92, 1.0), u_timeStop[3].z);
    gl_FragColor = vec4(clamp(color, 0.0, 1.0), middle.a);
}
#else
void main()
{
    vec4 original = texture2D(s_gradeScene, v_texcoord0);
    if (u_gradeParams.x <= 0.0 && u_gradeParams.w <= 0.0 && u_gradeBloom.x <= 0.0)
    {
        gl_FragColor = original;
        return;
    }
    vec3 color = clamp(original.rgb, 0.0, 1.0);
    if (u_gradeParams.w > 0.0)
    {
        color = sharpen(color, v_texcoord0, u_gradeParams.w);
    }
    if (u_gradeParams.x > 0.0)
    {
        color = mix(color, gradeColor(color), u_gradeParams.x);
    }
    if (u_gradeBloom.x > 0.0)
    {
        // Screen blend in display space: the glow lifts what is around an emitter without clipping it.
        vec3 bloom = clamp(texture2D(s_gradeBloom, v_texcoord0).rgb * u_gradeBloom.x, 0.0, 1.0);
        color = 1.0 - (1.0 - color) * (1.0 - bloom);
    }
    gl_FragColor = vec4(color, original.a);
}
#endif
