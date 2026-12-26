// RGBM4 stores linear incident diffuse lighting, independently of receiver albedo.
SAMPLER2D(s_texBakedSky, 3);
uniform vec4 u_bakedLighting[2];
#if SUN_SHADOWS
#include "sun_shadows.sh"
SAMPLER2D(s_texBakedSunDirect, 5);
#endif

// BAKED_LOCAL_LIGHT: the surface also takes the bake's lamps (<map>.lamps): decoration lights that never change,
// summed for the surface into one more page laid over each sun/sky pair and added at full strength at every hour
// (the sun and sky pages fade with the day). The including shader declares s_texBakedLocal at its free stage.
// Layer 0: the lamps' light with no surface angle, as the dynamic lights' sum it stands in for (RGBM4); layer 1: the
// direction toward the lamp that shows in a surface there (rgb, xyz * 0.5 + 0.5) and the share of the light that
// comes from about that way (a).
#ifndef BAKED_LOCAL_LIGHT
#define BAKED_LOCAL_LIGHT 0
#endif
#if BAKED_LOCAL_LIGHT
// x: 1 while the map's lamp pages are bound; y, z: the camera distances between which the lamps fade out, as they
// did while they were dynamic lights of the light grid. The pages have one level, so they are sampled as they come
// (also behind the conditions below).
uniform vec4 u_bakedLocal;

vec3 bakedLocalLight(vec2 uv, float cameraDistance)
{
    float reach = 1.0 - smoothstep(u_bakedLocal.y, u_bakedLocal.z, cameraDistance);
    if (u_bakedLocal.x < 0.5 || reach <= 0.0)
    {
        return vec3_splat(0.0);
    }
    vec4 light = texture2DArray(s_texBakedLocal, vec3(uv, 0.0));
    return light.rgb * (light.a * 4.0 * reach);
}

// xyz: toward the lamps; w: how much of their light comes from there (0: from all round).
vec4 bakedLocalLightDirection(vec2 uv)
{
    vec4 direction = texture2DArray(s_texBakedLocal, vec3(uv, 1.0));
    vec3 toward = direction.xyz * 2.0 - 1.0;
    return vec4(toward * inversesqrt(max(dot(toward, toward), 0.0001)), direction.a);
}
#endif

// Distance fog takes the sky's colour, so a point the open sky cannot reach (a cave, a deep overhang) would fade into a
// bright haze while the point itself is dark. The bake's sky page says how much of the open sky a point sees;
// u_bakedLighting[1].w is the map's open-sky value (OutdoorLightingData::openSkyIrradiance, 0 for none). Below
// FogCoverOpenShare of it the fog colour darkens with the point; at or above it the fog is exactly as before, so open
// ground, walls and eaves keep their look.
#define FogCoverOpenShare 0.25

float bakedFogCoverShade(vec4 sky)
{
    if (u_bakedLighting[1].w <= 0.0)
    {
        return 1.0;
    }
    float seen = max(max(sky.r, sky.g), sky.b) * (sky.a * 4.0) / u_bakedLighting[1].w;
    return smoothstep(0.0, FogCoverOpenShare, seen);
}

vec3 bakedSourceLighting(vec4 sun, vec4 sky)
{
    return sun.rgb * (sun.a * 4.0) * u_bakedLighting[0].rgb
        + sky.rgb * (sky.a * 4.0) * u_bakedLighting[1].rgb;
}

vec3 bakedShadowedSourceLighting(vec4 sun, vec4 sky, vec2 uv, vec3 position)
{
#if SUN_SHADOWS
    if (u_sunShadowParams[0].x < 0.5)
    {
        return bakedSourceLighting(sun, sky);
    }
    vec3 normal = cross(dFdx(position), dFdy(position));
    normal *= inversesqrt(max(dot(normal, normal), 0.000001));
    if (dot(normal, u_sunShadowParams[3].xyz) < 0.0)
    {
        normal = -normal;
    }
    float visibility = sunShadowVisibility(position, normal, 1.0);
    vec3 totalSun = sun.rgb * (sun.a * 4.0);
    vec4 directSample = texture2D(s_texBakedSunDirect, uv);
    // Both pages already contain static occlusion. Remove only moving-actor occlusion of direct sunlight.
    // Independent RGBM quantization can exceed total sun slightly; clamp the subtraction to that total.
    vec3 directSun = min(directSample.rgb * (directSample.a * 4.0), totalSun);
    return (totalSun - directSun * (1.0 - visibility)) * u_bakedLighting[0].rgb
        + sky.rgb * (sky.a * 4.0) * u_bakedLighting[1].rgb;
#else
    return bakedSourceLighting(sun, sky);
#endif
}

vec3 bakedSurfaceColor(vec3 color, vec3 lighting)
{
    // Native bitmap textures and the existing output are display encoded.
    return pow(
        max(pow(max(color, vec3_splat(0.0)), vec3_splat(2.2)) * lighting, vec3_splat(0.0)),
        vec3_splat(1.0 / 2.2));
}
