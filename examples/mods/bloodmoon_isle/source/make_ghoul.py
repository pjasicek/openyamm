#!/usr/bin/env python3
"""The Blood Moon Ghoul: a copy of the game's MM7 Ghoul (assets_source/worlds/mm7/models/mm7_m470.glb) with three
crimson colour tiers, bloodmoon_a, bloodmoon_b and bloodmoon_c, and nothing else changed (mesh, rig, clips, LODs).

The game draws colour tiers as one shared texture set, a region mask and a colour ramp per region and tier
(level_generation/creatures/CLAUDE_CREATURE_TEXTURES.md, "Region mask and ramps"): the shader takes a texel's
luminance, looks it up in the tier's ramp and mixes the result in by the mask. The shipped Ghoul recolours only its
hair. This script keeps every image but the masks and writes three regions instead:

  R  hair, from the shipped mask, and the yellow eyes
  G  skin (pale, lightly saturated texels)
  B  the leather overalls and bracers (saturated browns)

Eyelets, teeth, claws and black gaps fall in no region and keep their colour. Each tier's ramps keep the texture's own
luminance (times a gain) and take their hue from two colours per region (glb.tone_colors), so every shading detail
of the shipped paint stays. The three LODs' own texture sets get masks made by the same rules.

    python3 make_ghoul.py <out.glb> [--preview <folder>]

--preview writes each tier's base colour as the shader computes it (for a look before the cook).
"""
import argparse
import copy
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

import glb

VARIANTS = ['bloodmoon_a', 'bloodmoon_b', 'bloodmoon_c']
# Per region and tier: the hue at the dark and light ends of the ramp (sRGB) and a gain on the texture's luminance.
TIERS = {
    'hair': {
        'bloodmoon_a': ((60, 8, 12), (176, 58, 50), 0.3),      # dried blood
        'bloodmoon_b': ((16, 4, 8), (84, 22, 34), 0.07),       # near black
        'bloodmoon_c': ((100, 0, 8), (226, 40, 40), 0.4),      # fresh blood
    },
    'skin': {
        'bloodmoon_a': ((118, 96, 98), (232, 214, 212), 0.95),  # ashen, a pink cast
        'bloodmoon_b': ((80, 74, 100), (182, 174, 198), 0.7),   # grey-violet corpse
        'bloodmoon_c': ((146, 60, 60), (232, 164, 154), 0.85),  # blood-flushed
    },
    'leather': {
        'bloodmoon_a': ((58, 8, 10), (170, 52, 40), 0.9),       # oxblood
        'bloodmoon_b': ((34, 6, 22), (104, 22, 54), 0.55),      # dark wine
        'bloodmoon_c': ((84, 4, 10), (220, 46, 40), 1.0),       # crimson
    },
}
REGIONS = ['hair', 'skin', 'leather']
STOPS = 16
# The shipped texture sets: (base colour image, region mask image) by image name.
SETS = [('m470_basecolor_1k_head_atlas', 'm470_region_mask_head_atlas'),
        ('Ghoul_A_lod2_basecolor', 'Ghoul_A_lod2_mask'),
        ('Ghoul_A_lod3_basecolor', 'Ghoul_A_lod3_mask')]


def region_weights(base, old_mask):
    """Weights 0..1 of the three regions for one texture set."""
    hue, saturation, value = glb.hsv(base)
    warm = (hue < 60) | (hue > 330)
    hair = old_mask[..., 0]
    eyes = ((hue > 40) & (hue < 75)) * glb.smoothstep(0.45, 0.6, saturation) * glb.smoothstep(0.3, 0.4, value)
    first = np.clip(hair + eyes, 0, 1)
    leather = warm * glb.smoothstep(0.36, 0.48, saturation) * (1 - glb.smoothstep(0.8, 0.9, value)) \
        * glb.smoothstep(0.06, 0.12, value) * (1 - first)
    skin = warm * glb.smoothstep(0.06, 0.12, saturation) * glb.smoothstep(0.3, 0.4, value) * (1 - leather) \
        * (1 - first)
    weights = np.stack([first, skin, leather], -1)
    # Feather by about a texel, as the playbook asks, one channel at a time.
    size = (weights.shape[1], weights.shape[0])
    channels = [Image.fromarray((weights[..., i] * 255 + 0.5).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
                for i in range(3)]
    feathered = np.stack([np.asarray(c, np.float64) / 255 for c in channels], -1)
    assert feathered.shape[:2] == (size[1], size[0])
    return feathered, hair


def ramp_ranges(base, weights, hair):
    """Each region's linear luminance range over its fully weighted texels (2nd to 98th percentile)."""
    luminance = glb.srgb_to_linear(base) @ glb.LUMA
    ranges = []
    for index, name in enumerate(REGIONS):
        core = (hair > 0.9) if name == 'hair' else (weights[..., index] > 0.9)
        low, high = np.percentile(luminance[core], [2, 98])
        ranges.append((float(low), float(max(high, low + 1e-3))))
    return ranges


def ramps_for(variant, ranges):
    ramps = []
    for name, (low, high) in zip(REGIONS, ranges):
        dark, light, gain = TIERS[name][variant]
        luminances = np.linspace(low, high, STOPS)
        colors = glb.tone_colors(dark, light, luminances, gain)
        ramps.append({'range': [round(low, 5), round(high, 5)],
                      'colors': [[round(float(c), 6) for c in color] for color in colors]})
    return ramps


def shade(base, weights, ramps):
    """The base colour as the shader computes it for one tier (fs_model.sc's region rule)."""
    linear = glb.srgb_to_linear(base)
    luminance = linear @ glb.LUMA
    out = linear.copy()
    for index, ramp in enumerate(ramps):
        low, high = ramp['range']
        colors = np.array(ramp['colors'])
        x = np.clip((luminance - low) / (high - low), 0, 1) * (STOPS - 1)
        i = np.minimum(x.astype(int), STOPS - 2)
        f = (x - i)[..., None]
        color = colors[i] * (1 - f) + colors[i + 1] * f
        w = weights[..., index:index + 1]
        out = out * (1 - w) + color * w
    return glb.linear_to_srgb(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('out', type=Path)
    parser.add_argument('--preview', type=Path)
    args = parser.parse_args()

    source = glb.core_root() / 'assets_source' / 'worlds' / 'mm7' / 'models' / 'mm7_m470.glb'
    model = glb.Glb(source)
    gltf = model.json

    # One mask per texture set; the ramps' luminance ranges come from the full-size LOD0 set and serve every LOD.
    masks = {}
    ranges = None
    previews = {}
    for base_name, mask_name in SETS:
        base_index = model.image_index(base_name)
        mask_index = model.image_index(mask_name)
        base = model.read_image(base_index, 'RGB')
        old_mask = model.read_image(mask_index, 'RGB')
        weights, hair = region_weights(base, old_mask)
        if ranges is None:
            ranges = ramp_ranges(base, weights, hair)
            previews = {variant: shade(base, weights, ramps_for(variant, ranges)) for variant in VARIANTS}
            coverage = ', '.join(f'{name} {(weights[..., i] > 0.5).mean():.1%}' for i, name in enumerate(REGIONS))
            print(f'regions on the LOD0 atlas: {coverage}')
        masks[mask_name] = mask_index
        model.write_image(mask_index, weights)

    # Variants: the shipped m470_a/b/c become the three crimson tiers; each tier's materials keep their textures and
    # differ only in their ramps.
    gltf['extensions']['KHR_materials_variants']['variants'] = [{'name': variant} for variant in VARIANTS]
    for material in gltf['materials']:
        name = material['name']
        tier = name.split('_')[1]
        extras = material.setdefault('extras', {})
        extras['openyamm_region_ramps'] = copy.deepcopy(ramps_for(VARIANTS['ABC'.index(tier)], ranges))
        material['name'] = 'Bloodmoon' + name
    model.save(args.out)
    print(f'wrote {args.out} ({args.out.stat().st_size // 1024} KiB), ramp ranges {ranges}')

    if args.preview:
        args.preview.mkdir(parents=True, exist_ok=True)
        for variant, pixels in previews.items():
            path = args.preview / f'ghoul_{variant}.png'
            Image.fromarray((pixels * 255 + 0.5).astype(np.uint8)).save(path)
            print(f'preview {path}')


if __name__ == '__main__':
    main()
