#ifndef OPENYAMM_SOFT_PARTICLES_SH
#define OPENYAMM_SOFT_PARTICLES_SH

// Soft particles (video.soft_particles): a flat effect sprite stands for a ball of glowing gas. How much of the ball
// lies in front of the solid world at a pixel sets its opacity there, so it has no hard line where it meets a surface
// and a sprite lying flat against a wall still shows. The distances are CinematicGrading's linear depth copy.
SAMPLER2D(s_softDepth, 1);
// xy = 1 / world target size in pixels, z = the near plane's depth in clip space.
uniform vec4 u_softScreen;

// distance: the sprite's own along the view axis; offset: the pixel's place on the sprite, 0 at the centre and 1 at
// the edge; thickness: the ball's half depth at its centre in world units, 0 = a flat sprite that never fades.
float softParticleFade(vec4 fragCoord, float distance, vec2 offset, float thickness)
{
    if (thickness <= 0.0)
    {
        return 1.0;
    }
    // The corners of a sprite, outside the ball, keep a thin layer.
    float halfDepth = thickness * max(sqrt(max(1.0 - dot(offset, offset), 0.0)), 0.25);
    float world = texture2D(s_softDepth, fragCoord.xy * u_softScreen.xy).r;
    float visible = clamp((world - distance + halfDepth) / (2.0 * halfDepth), 0.0, 1.0);
    // Gas in front hides what is behind it: half of the ball gives three quarters of the opacity.
    return visible * (2.0 - visible);
}

#endif
