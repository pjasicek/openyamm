// Time Stop's drained world (devdocs/plans/ARCANE_IMPLEMENTATION.md phase 4), shared by the world's screen pass and
// the shatter's shards: a cold violet monochrome from deep violet shadows to lilac-white highlights, the contrast
// raised a little and a trace of the colours kept.
vec3 timeStopDrained(vec3 color)
{
    float luminance = dot(color, vec3(0.2126, 0.7152, 0.0722));
    float tone = smoothstep(0.0, 1.0, luminance);
    vec3 cold = mix(vec3(0.06, 0.03, 0.14), vec3(0.84, 0.81, 0.98), tone);
    return clamp(cold + (color - vec3_splat(luminance)) * 0.12, 0.0, 1.0);
}
