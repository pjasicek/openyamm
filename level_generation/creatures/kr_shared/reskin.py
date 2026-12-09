#!/usr/bin/env python3
"""Kore skins on a copied body (lane C, lanes/C.md section 6.3 step 2): palette.yml's ramps on the source's own
shared texture and region mask, so a copy costs no credits and the palette stays an input of the export.

    kr_shared/reskin.py <source.glb> <out.glb> --family weavers --from m402_a --map carapace=0,legs=1 [--drop-source]

For every skin of the palette family, the materials the source skin `--from` maps to are copied (every LOD alike)
and each mapped region channel gets palette.keyed_ramp over the luminance range its full-weight texels have in the
LOD0 base colour (palette.region_range), its median mapped to the key's mid value times the gain (normalised_gain;
`--no-normalise` keeps the paint's own value); channels not in `--map` keep the source skin's ramp. The new skins are added
as KHR_materials_variants; `--drop-source` then removes the source's own skins from the variant list (their
materials stay unreferenced and are dropped by the model cook). Mesh, clips, LODs, images and the mask are unchanged.
"""
import argparse
import copy
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / 'xeen_tiers_claude'))
import palette as P  # noqa: E402
from xeen_tiers import read, srgb_to_linear, texture_image, write  # noqa: E402


def region_ranges(doc, binary, material, channels):
    pbr = material['pbrMetallicRoughness']
    base = np.asarray(texture_image(doc, binary, pbr['baseColorTexture']['index']).convert('RGB'), np.float64) / 255
    lin = srgb_to_linear(base) * np.array(pbr.get('baseColorFactor', [1, 1, 1, 1])[:3])
    lum = lin @ P.LUMA
    mask = texture_image(doc, binary, material['extras']['openyamm_region_mask']['index']).convert('RGBA')
    # Band by band: Pillow premultiplies alpha when it resizes RGBA, which zeroes every channel where A is empty.
    size = (base.shape[1], base.shape[0])
    bands = np.stack([np.asarray(band.resize(size, Image.BILINEAR) if band.size != size else band, np.float64)
                      for band in mask.split()], -1) / 255
    out = {}
    for channel in channels:
        weight = bands[..., channel]
        if (weight > 0.9).sum() < 50:
            raise SystemExit(f'{material["name"]}: mask channel {channel} has almost no texels')
        values = lum[weight >= 0.9]
        out[channel] = (*P.region_range(lum, weight), float(np.median(values)) if values.size else 0.05)
    return out


def normalised_gain(key, gain, median, pal):
    """A copy's paint can be far darker or lighter than the key (MM7's spider is near black): the region's median
    texel is mapped to the key's mid value times the gain, so palette.yml's keys and gains mean the same on any
    source paint. The paint's own variation around its median stays (keyed_ramp keeps its luminance spread)."""
    mid = P._key_colours(pal, key)[1]
    return gain * float(mid @ P.LUMA) / max(median, 1e-4)


def contrast_ramp(lohi, key, gain, median, contrast, pal):
    """keyed_ramp with the paint's spread compressed: stop i shows key mid x gain x (L / median) ** contrast, where L is
    the texel luminance it stands for (contrast 1 is keyed_ramp after normalised_gain). For paints far wider than the
    key, as MM9's Bigfoot fur (50x from dark strand to light tip; MM9's own white tier shows 3.4x)."""
    lo, hi = lohi
    colours = P._key_colours(pal, key)
    level = float(colours[1] @ P.LUMA) * gain
    stops = []
    for i in range(P.STOPS):
        u = i / (P.STOPS - 1)
        x = u * (len(colours) - 1)
        k = min(int(x), len(colours) - 2)
        hue = colours[k] * (1 - (x - k)) + colours[k + 1] * (x - k)
        texel = max(lo + (hi - lo) * u, 1e-4)
        target = level * (texel / max(median, 1e-4)) ** contrast
        current = float(hue @ P.LUMA)
        colour = hue * (target / current) if current > 1e-6 else np.full(3, target)
        peak = float(colour.max())
        if peak > 1.0:
            colour = colour / peak
            colour = colour + (1 - colour) * min(1.0, (target - float(colour @ P.LUMA)) / max(1e-6, 1 - float(colour @ P.LUMA)))
        stops.append([round(float(c), 5) for c in np.clip(colour, 0, 1)])
    return {'range': [round(lo, 5), round(hi, 5)], 'colors': stops}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('source', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--family', required=True)
    parser.add_argument('--from', dest='from_skin', required=True)
    parser.add_argument('--map', required=True,
                        help='region=channel[+channel],... (palette region names to mask channels)')
    parser.add_argument('--drop-source', action='store_true')
    parser.add_argument('--no-normalise', dest='normalise', action='store_false',
                        help='keep the paint\'s own luminance times the gain (as the Pruner\'s compose does)')
    parser.add_argument('--contrast', default='', help='region=exponent,... (contrast_ramp; below 1 compresses)')
    args = parser.parse_args()
    contrast = {name: float(c) for name, c in (item.split('=') for item in args.contrast.split(',') if item)}
    pal = P.load()
    fam = pal['families'][args.family]
    mapping = {name: [int(c) for c in ch.split('+')] for name, ch in (item.split('=') for item in args.map.split(','))}
    unknown = set(mapping) - set(fam['regions'])
    if unknown:
        raise SystemExit(f'regions {sorted(unknown)} are not in family {args.family} ({fam["regions"]})')
    doc, binary = read(args.source)
    ext = doc['extensions']['KHR_materials_variants']
    names = [v['name'] for v in ext['variants']]
    src_index = names.index(args.from_skin)
    ranges = {}
    for skin, spec in fam['skins'].items():
        if skin in names:
            raise SystemExit(f'skin {skin} exists in {args.source}')
        ext['variants'].append({'name': skin})
        names.append(skin)
        new_index = len(names) - 1
        cloned = {}
        for mesh in doc['meshes']:
            for prim in mesh['primitives']:
                maps = prim.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', [])
                add = []
                for m in maps:
                    if src_index not in m['variants']:
                        continue
                    mi = m['material']
                    if mi not in cloned:
                        mat = copy.deepcopy(doc['materials'][mi])
                        mat['name'] = f'{mat["name"]}_{skin}'
                        ramps = mat.get('extras', {}).get('openyamm_region_ramps')
                        if ramps:
                            if mi not in ranges:
                                ranges[mi] = region_ranges(doc, binary, doc['materials'][mi],
                                                           [c for chs in mapping.values() for c in chs])
                            for region, channels in mapping.items():
                                for channel in channels:
                                    key, gain = spec[region]
                                    lo, hi, median = ranges[mi][channel]
                                    if region in contrast:
                                        ramps[channel] = contrast_ramp((lo, hi), key, gain, median, contrast[region],
                                                                       pal)
                                        continue
                                    if args.normalise:
                                        gain = normalised_gain(key, gain, median, pal)
                                    ramps[channel] = P.keyed_ramp((lo, hi), key, gain, pal)
                        doc['materials'].append(mat)
                        cloned[mi] = len(doc['materials']) - 1
                    add.append({'material': cloned[mi], 'variants': [new_index]})
                maps.extend(add)
        print(f'SKIN {skin}: {len(cloned)} materials, regions {spec}')
    if args.drop_source:
        keep = [i for i, n in enumerate(names) if n in fam['skins']]
        remap = {old: new for new, old in enumerate(keep)}
        ext['variants'] = [ext['variants'][i] for i in keep]
        for mesh in doc['meshes']:
            for prim in mesh['primitives']:
                vext = prim.get('extensions', {}).get('KHR_materials_variants')
                if not vext:
                    continue
                kept = []
                for m in vext['mappings']:
                    variants = [remap[v] for v in m['variants'] if v in remap]
                    if variants:
                        kept.append({'material': m['material'], 'variants': variants})
                vext['mappings'] = kept
                # The primitive's default material: the first Kore skin's, so an unknown skin shows tier A.
                first = next((m['material'] for m in kept if 0 in m['variants']), None)
                if first is not None:
                    prim['material'] = first
    write(args.out, doc, binary)
    print(f'WROTE {args.out}: skins {[v["name"] for v in ext["variants"]]}')


if __name__ == '__main__':
    main()
