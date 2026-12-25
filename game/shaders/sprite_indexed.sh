// Indexed sprite atlases (docs/ORIGINAL_SPRITES.md): s_texColor holds 8-bit palette indices, s_spriteLookup the 256
// colours of the sprite's tier. Index 0 is transparent. Both are sampled as points: a mean of two indices is an
// unrelated colour, so colours are averaged here, after the lookup.
#ifndef SPRITE_INDEXED_SH
#define SPRITE_INDEXED_SH

float spriteIndex(vec2 uv)
{
    if (uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0)
    {
        return 0.0;
    }
    vec2 atlasUv = clamp(u_spriteAtlasRect.xy + uv * u_spriteAtlasRect.zw,
        u_spriteAtlasRect.xy + u_spriteAtlasTexel.xy * 0.5,
        u_spriteAtlasRect.xy + u_spriteAtlasRect.zw - u_spriteAtlasTexel.xy * 0.5);
    return floor(texture2DLod(s_texColor, atlasUv, 0.0).r * 255.0 + 0.5);
}

float spriteIndexAlpha(vec2 uv)
{
    return step(0.5, spriteIndex(uv));
}

// The mean over the screen pixel: near sprites keep their hard pixels with smooth edges between them, distant ones do
// not shimmer.
vec4 spriteIndexedColor(vec2 uv, vec2 dx, vec2 dy)
{
    int count = int(u_spriteAtlasTexel.z);
    vec4 sum = vec4(0.0, 0.0, 0.0, 0.0);
    for (int y = 0; y < count; ++y)
    {
        for (int x = 0; x < count; ++x)
        {
            vec2 offset = (vec2(float(x), float(y)) + 0.5) / float(count) - 0.5;
            float index = spriteIndex(uv + dx * offset.x + dy * offset.y);
            if (index > 0.5)
            {
                sum += vec4(texture2DLod(s_spriteLookup, vec2((index + 0.5) / 256.0, 0.5), 0.0).rgb, 1.0);
            }
        }
    }
    return vec4(sum.rgb / max(sum.a, 1.0), sum.a / float(count * count));
}
#endif
