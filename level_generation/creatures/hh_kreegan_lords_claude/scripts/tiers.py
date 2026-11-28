#!/usr/bin/env python3
"""Add the K7a tier skins to a Kreegan body GLB as KHR_materials_variants: each is the hsd_a material (every LOD's
copy) with its three region ramps recoloured (0 flesh, 1 dark leather/horn roots, 2 chitin) and its own ember
emission. One shared texture set, no baked per-tier colour (DECISIONS H-3, H-25).

    tiers.py <in.glb> <out.glb> <tier> [<tier>...]      tiers: see TIERS
"""
import colorsys
import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared/floor'))
import glb_pose  # noqa: E402

# Per region: (hue degrees or None to keep, saturation multiplier, value multiplier); emission factor (linear).
TIERS = {
    # Pit Lord A: deep oxblood flesh, chitin with a stronger purple cast, ember orange.
    'pl_a': {'regions': [(354, 1.10, 0.85), (None, 1.0, 0.95), (285, 1.6, 1.05)], 'emissive': [0.85, 0.20, 0.03]},
    # Pit Lord B: fresher crimson flesh, blue-violet chitin, red-orange ember.
    'pl_b': {'regions': [(2, 1.25, 0.98), (None, 1.0, 0.9), (262, 1.8, 1.1)], 'emissive': [0.95, 0.10, 0.02]},
    # Pit Lord C: near-black ash flesh, black chitin, yellow-hot ember.
    'pl_c': {'regions': [(12, 0.55, 0.55), (None, 0.7, 0.8), (300, 0.6, 0.85)], 'emissive': [1.0, 0.55, 0.12]},
    # Ossuary Tyrant: bled-out grey-oxblood flesh, brown-black chitin, deep red ember.
    'ty': {'regions': [(350, 0.55, 0.78), (25, 0.6, 1.05), (20, 0.5, 0.9)], 'emissive': [0.9, 0.06, 0.02]},
    # Sin-Harvester: wine-violet noble flesh, purple-black chitin, ember orange eyes and seams.
    'hv': {'regions': [(338, 1.05, 0.9), (None, 1.0, 0.95), (282, 1.7, 1.0)], 'emissive': [0.9, 0.28, 0.05]},
}


def recolour(rgb, hue, sat, val):
    srgb = [max(0.0, c) ** (1 / 2.2) for c in rgb]
    h, s, v = colorsys.rgb_to_hsv(*srgb)
    if hue is not None:
        h = (hue % 360) / 360.0
    s = min(1.0, s * sat)
    v = min(1.0, v * val)
    return [round(c ** 2.2, 6) for c in colorsys.hsv_to_rgb(h, s, v)]


def main():
    src, out, names = sys.argv[1], sys.argv[2], sys.argv[3:]
    g = glb_pose.Glb(src)
    doc = g.json
    ext = doc.setdefault('extensions', {}).setdefault('KHR_materials_variants', {'variants': []})
    variants = ext['variants']
    base = next(i for i, v in enumerate(variants) if v['name'] == 'hsd_a')
    clones = {}
    for name in names:
        tier = TIERS[name]
        if any(v['name'] == name for v in variants):
            raise SystemExit(f'variant {name} exists')
        variants.append({'name': name})
        vi = len(variants) - 1
        for mesh in doc['meshes']:
            for prim in mesh['primitives']:
                maps = prim.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', [])
                hit = next((m for m in maps if base in m['variants']), None)
                if hit is None:
                    continue
                key = (hit['material'], name)
                if key not in clones:
                    mat = copy.deepcopy(doc['materials'][hit['material']])
                    mat['name'] = mat['name'].replace('HSD_A', name.upper())
                    for region, (hue, sat, val) in zip(mat['extras']['openyamm_region_ramps'], tier['regions']):
                        region['colors'] = [recolour(c, hue, sat, val) for c in region['colors']]
                    mat['emissiveFactor'] = tier['emissive']
                    doc['materials'].append(mat)
                    clones[key] = len(doc['materials']) - 1
                maps.append({'material': clones[key], 'variants': [vi]})
    g.write(out)
    print('TIERS', out, [v['name'] for v in variants], len(clones), 'materials added')


if __name__ == '__main__':
    main()
