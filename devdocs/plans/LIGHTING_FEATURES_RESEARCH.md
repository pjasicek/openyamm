# Lighting features research (2026-12-17)

A community suggestion listed five "before ray tracing" features. This note records what OpenYAMM has today, what
each feature would take, whether it fits the renderer, and what to do. The rule throughout: no approximation that
looks worse than leaving the feature out. Findings come from reading the code; nothing was built, run or captured.

## Summary

| Feature | Today | Fits? | Do | Effort |
| --- | --- | --- | --- | --- |
| Directional baked light for normal maps | Static light has no direction; normal maps react only to dynamic grid lights | Yes, the per-pixel version | Relight static lights per pixel on unbaked maps (materials variant); no directional lightmap format | 2–4 d |
| Volumetric shafts, lit fog | Analytic mist, unlit by lights | Yes, as two bounded pieces | Point-light in-scatter in the mist; authored shaft-card kit | 4–6 d + 3–5 d |
| Natural fire flicker, synced | Outdoor decoration lights: slow sines; indoors none; flame models use their own noise | Yes | Shared noise per entity drives light and flame; indoor delta lights; outdoor lamp index | 6–9 d |
| Scene-colour bloom | Emitter-only glow buffer, RGBA8, no HDR | Glow-buffer extension yes; true HDR is pipeline-wide | Glowing windows into the glow buffer; better mip chain; HDR only as its own project | 2–3 d (HDR: weeks) |
| Point-light shadows | Sun cascades outdoors only; nothing indoors | Incremental on the sun-shadow code | Indoor actor shadows from 2–4 selected static lights | 8–12 d |

Not to do in any case: froxel volumetrics, screen-space god rays, LDR-threshold bloom, dominant-direction specular,
shadowmask lightmaps, party-torch shadows, sprite shadow casters, random per-frame flicker.

## 1. Directional baked lighting

**Today.** BLV faces get one undirected static colour: the RGBM lightmap on baked maps, ambient + 2 × vertex colour
on the rest (`game/shaders/fs_indoor_textured_lit.sc` `indoorStaticLight`). In `surfaceIndoorColor` the normal map
never touches the static term: only the dynamic grid lights are relit (`surface_material.sh` `surfaceRelight`). The
indoor bake format stores no direction (`devdocs/INDOOR_BAKED_LIGHTING.md`). This gap is already listed in
`SURFACE_MATERIALS_PLAN.md` section 8.

**Where it shows.** Surface maps exist for MM6 (351 textures), barely for MM7/MM8/Xeen, not for MM9; indoor bakes
exist for MM9 (25) and Xeen (60), none for MM6–MM8. So "normal maps flat under baked light" barely occurs today;
the real gap is MM6's unbaked maps, where relief reacts only to torch and spells (and the party torch is at the
camera, which flattens it). Android ships no surface maps.

**Options.** Dominant-direction page: direction flips and highlights between torches in multi-light rooms, the
likeliest to look worse. L1 SH: too blurry for small point lights. HL2 radiosity normal mapping (3 basis bakes): the
best baked option for planar BLV faces, but ×3 memory and bake time and useless until baked maps have surface maps.
Shadowmask: overflows its channels in MM's stacked-light rooms; the biggest rewrite.

**Cheap real win.** Static lights are already in the light grid (`IndoorLightingRuntime.cpp` `gridLights`,
`dynamic = false`; cells sort dynamic first and carry total and dynamic counts, `light_grid.sh`). In the materials
variant, loop over the static range too, form a weighted relight factor (`surfaceRelight` weighted by each light's
attenuated brightness) and scale the vertex light by it, falling back to 1 on flat normals or lights behind the face.
No format, baker or vertex change. Risks: cell-overflow seams in light-dense rooms, lamps sunk into walls (the
fallback covers them), up to ~32 extra fetches on material pixels only. Diffuse first; static highlights only later
and weak.

**Revisit** directional bakes (HL2 basis, direct term only) only if baked maps get surface maps or MM6–MM8 dungeons
get bakes: about 1.5–2 weeks plus rebakes.

## 2. Volumetric light shafts and illuminated fog

**Today.** Mist (`devdocs/MIST.md`, `game/shaders/mist.sh`) is analytic height layers and ellipsoid volumes
integrated per fragment, no extra pass or depth read, and takes no light. Indoor fog is a distance fade. Sun shadows
exist outdoors only, and buildings are not in the cascades (their shadows are baked). A depth texture is readable only
when AO or reflections are on (`CinematicGrading.cpp`); Android has neither, and no compute.

**(a) Lit mist: do.** The light falloff (1−d²/r²)² is a polynomial along the ray, so the in-scatter over the segment
inside a light's sphere is exact and cheap; use the mist's mean density there. Pick at most 4 strong lights per frame
from the visible sectors and reuse the grid's sector-reach test so light never glows into an unconnected room.
Forward, Android-safe, any AA. Honest limit: a soft halo ("lantern in fog"), no occlusion by pillars inside a room.
Opt-in per map in the mist block, with dithering against banding in dark caves. 4–6 days.

**(b) Authored shaft cards: do as a kit.** Additive depth-tested GLB cards already work (`openyamm_additive`,
`ModelRenderer.cpp`); add a view-angle and near-camera fade and a gradient that dies before the floor. Place only
where a real source exists (grates, holes, temple windows, MM9 open-sky BLVs). 3–5 days for the kit, then art time.
Most MM6–MM8 dungeons are sealed, so this is for few places.

**Don't.** Screen-space god rays (vanish when the sun leaves the screen, need depth). Froxel volumetrics (compute,
point-light cube shadows, temporal filtering: a rewrite, Android-hostile). Raymarched sun shafts from the cascades:
desktop only, shafts would pass through houses; reconsider only if BModels ever cast into the cascades.

## 3. Fire flicker synchronised with flames

**Today.** Outdoor fire decoration lights flicker with three sines at 0.35–1.2 Hz on intensity and radius
(`OutdoorSpatialFxRuntime.cpp`): slow breathing, and the radius makes the whole pool pulse. Baked outdoor lamps bake
the mean, so the ground stays steady while props flicker. Indoors nothing flickers: decoration lights are summed into
vertex colours once (`IndoorRenderer.cpp`, `encodeBakedLightAbgr`), and pulsing lights are pure sines. The party
torch is constant. 3D flame materials (`openyamm_flicker`, `model_static.sh`) use their own value noise with a
position seed, so flame and light never match.

**Plan.**
1. One deterministic `fireFlicker(time, seed)` in C++ (integer hash, 2–3 octaves of smooth noise around 2, 5 and
   9 Hz, intensity ±10–20 %, radius nearly fixed, slightly redder dips), seeded per decoration entity. 1 day.
2. The same value drives the flame: a per-instance value for 3D flame models instead of their own noise, a ±10 %
   brightness on sprite flames, particle spawn brightness. This is what makes "synchronised" true. 1–2 days.
3. Indoor vertex-lit maps: keep the mean in the vertex light and add a signed delta grid light per nearby fire
   (`(f−1) × base`), nearest 8–12 only. No look change on average, no rebake. Check that the grid accepts negative
   intensity and that fire lights aren't merged by `FxLightClustering`. 2–3 days.
4. Baked outdoor lamps: a per-texel dominant-lamp index beside the lamp page, scaled by that lamp's flicker. Fixes
   the steady-ground mismatch. 2–3 days plus a lamp rebake.
5. Indoor Cycles bakes (MM9): leave steady for now; an unshadowed delta would flicker inside baked shadows.
6. Party torch: ±5 % at most, as a setting; it sits at the camera so more makes the view pulse.

**Don't:** per-frame `rand()` (OpenEnroth's torch strobe), strong radius modulation, lights stepping with sprite
frames, one global flicker value, amplitude above ~25 %.

## 4. Scene-colour bloom

**Today.** Bloom never thresholds the picture: emitters (emissive models, flame cards, shields, additive particles
and effects) draw again into a depth-tested RGBA8 glow target, which is downsampled once and Gaussian-blurred at half
resolution, then screen-blended (`CinematicGrading.cpp`, `fs_bloom_*.sc`, `fs_cinematic_grading.sc`). The scene
target is RGBA8, there is no tone mapping, and light above 1 (RGBM ×4 lightmaps, lighting clamped to 2) is clipped.
Glowing window glass (`surface_material.sh`) never reaches the glow buffer. The HUD is already outside it. Android:
bloom off by default.

**Why not "scene-colour" bloom now.** On LDR colour a threshold cannot tell white plaster, sky or sunlit sand from a
lamp: the 2005 haze. Proper HDR (RGBA16F scene, threshold-free mip-chain bloom, tone mapper) is a pipeline-wide
colour-space change: 29 world fragment shaders, additive FX that would stack hot, sky, water, reflections, grading.
The hard part is art: in MM lighting 1.0 means "the texture as painted" and overbright up to 2 is a tuned look, so
plaster next to a torch would bloom and every map's look would shift. About 2–3 days of plumbing plus 1–2 weeks of
retuning across worlds.

**Do.** (a) Draw glowing surface texels again into the existing glow view with a glow-only variant (no new targets,
no MRT), with a strength separate from the material glow, mostly at night; this also answers OY-391 (light spill
around glowing windows). 1.5–2 days. (b) Replace the single-level blur with a 13-tap downsample plus tent upsample over
4–5 mips for a wider, softer tail. 1 day. HDR only later, as a scoped project that first decides what "above 1" means
per world.

**Don't:** LDR threshold, bloom from the sky or albedo, HUD or view model in the glow, an MRT "bright mask" (GLES
needs every draw to write both targets anyway), bloom on Android by default.

## 5. Dynamic shadows from selected point lights

**Today.** Sun shadows outdoors: 3 cascades in an RGBA8-packed atlas, manual 3×3 PCF, normal-offset bias; casters
are 3D actors, decorations, attachments and terrain; buildings come from the bake. Receivers remove only the baked
direct-sun share, so there are no double shadows. Indoors: no runtime shadows at all, not even blobs; MM6–MM8 static
light is vertex colour without shadows, MM9 bakes have soft static shadows but no prop casters.

**Worth doing: actor shadows from the 2–4 strongest static lights near the camera** (monsters finally sit on torch-lit
floors). Six tiles per light in a 2D atlas (reuses the encoding and PCF, works on GLES3 without cube framebuffers or
compare samplers), distance-to-light depth, a cached static layer per light (BLV faces, doors; rebuilt when a mover in
reach moves), actors re-rendered each frame. On faces, never multiply total light by visibility: keep a static-only
and a static+actors visibility and remove `analytic(light) × (V_static − V_all)`, clamped to the face's static light.
No double shadow in baked shade, no shadow through walls. Models multiply that light's grid term by visibility. The
light grid has a free component for the shadow slot. Fade shadows in and out as the selection changes. 8–12 days,
desktop first; Android 2 × 256² at most.

**Not worth it:** party torch shadows (the light is at the eye, every shadow hides behind its caster), projectile
lights (full re-render every frame; "ultra" at most, later), sprite casters, shadowing every light (mixed shadowed and
unshadowed lights in one room look random), indoor blob shadows as a stand-in.

**Separately:** add 3D props as casters in the indoor bake, as the outdoor bake's `decoration_shadows` does (2–3 days).

## Suggested order

1. Glowing windows into bloom, wider bloom chain (2–3 d; small, safe, answers OY-391).
2. Fire flicker steps 1–3 (4–6 d; visible on every MM6–MM8 map).
3. Per-pixel static relight for surface materials (2–4 d; MM6 maps).
4. Lit mist (4–6 d), then the shaft-card kit where a map has a real source.
5. Indoor actor shadows from selected lights (8–12 d; largest, highest payoff indoors).

Every step ships only after before/after captures on representative maps; if a map looks worse with it, it stays off.
