#ifndef OPENYAMM_PARTICLE_SHADING_SH
#define OPENYAMM_PARTICLE_SHADING_SH

// params.x: additive light, weighted by its opacity. params.y: MM9's additive sprites, as LithTech's ONE/ONE blend
// with the default MODULATE texture stage: texture colour times vertex colour, weighted by neither the texture's alpha
// (its glow textures are already dark where transparent) nor the vertex opacity. params.z: multiply blending, which
// fades towards white. fade: 1 = fully drawn.
vec4 particleShading(vec4 textureColor, vec4 vertexColor, vec4 params, float fade)
{
    float alpha = textureColor.a * vertexColor.a * fade;
    vec3 color = textureColor.rgb * vertexColor.rgb;

    if (params.z > 0.5)
    {
        color = mix(vec3_splat(1.0), color, fade);
    }
    else if (params.y > 0.5)
    {
        color *= fade;
    }
    else if (params.x > 0.5)
    {
        color *= alpha;
    }

    return vec4(color, alpha);
}

#endif
