#!/usr/bin/env python3
"""The Blood Moon altar, a mod decoration made from one of the game's MM7 magic pedestals
(assets_source/engine/models/mm7_deco_dec64.glb, the pearl orb on a golden column): the gold turned to blackened
iron with a dull red in its hollows, and the orb to a pulsing blood moon with a crimson halo. Geometry, LODs and the
orb's pulse and scroll are the pedestal's own.

    python3 make_altar.py <out.glb> [--preview <png>]

Install it with tools/install_model.py --mod <mod> <out.glb> --engine --decoration (the winding gate runs there).
--preview writes the old and new column texture side by side.
"""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image

import glb

# The column: blackened iron, its luminance kept at `IRON_GAIN`, dark crimson in the hollows and cold grey on the
# raised edges.
IRON_DARK, IRON_LIGHT, IRON_GAIN = (46, 30, 32), (128, 126, 132), 0.24
# The orb and its halo (linear factors): a deep red moon that glows.
ORB_BASE = [0.42, 0.012, 0.012, 1.0]
ORB_EMISSIVE = [0.30, 0.006, 0.006]
HALO_BASE = [0.40, 0.01, 0.012, 1.0]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('out', type=Path)
    parser.add_argument('--preview', type=Path)
    args = parser.parse_args()

    model = glb.Glb(glb.core_root() / 'assets_source' / 'engine' / 'models' / 'mm7_deco_dec64.glb')
    index = model.image_index('gold_basecolor')
    base = model.read_image(index, 'RGB')
    luminance = glb.srgb_to_linear(base) @ glb.LUMA
    low, high = np.percentile(luminance, [2, 98])
    t = np.clip((luminance - low) / (high - low), 0, 1)
    colors = glb.tone_colors(IRON_DARK, IRON_LIGHT, np.linspace(0, 1, 16), 1.0)
    stops = np.minimum((t * 15).astype(int), 14)
    fraction = (t * 15 - stops)[..., None]
    hue = colors[stops] * (1 - fraction) + colors[stops + 1] * fraction
    iron = hue * (luminance * IRON_GAIN / np.maximum(hue @ glb.LUMA, 1e-6))[..., None]
    model.write_image(index, glb.linear_to_srgb(iron))

    materials = {material['name']: material for material in model.json['materials']}
    materials['Orb']['pbrMetallicRoughness']['baseColorFactor'] = ORB_BASE
    materials['Orb']['emissiveFactor'] = ORB_EMISSIVE
    materials['Halo']['pbrMetallicRoughness']['baseColorFactor'] = HALO_BASE
    materials['Gold']['name'] = 'Iron'
    model.save(args.out)
    print(f'wrote {args.out}')

    if args.preview:
        before = Image.fromarray((base * 255 + 0.5).astype(np.uint8))
        after = Image.fromarray((model.read_image(index, 'RGB') * 255 + 0.5).astype(np.uint8))
        sheet = Image.new('RGB', (before.width * 2, before.height))
        sheet.paste(before, (0, 0))
        sheet.paste(after, (before.width, 0))
        args.preview.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(args.preview)
        print(f'preview {args.preview}')


if __name__ == '__main__':
    main()
