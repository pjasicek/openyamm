#!/usr/bin/env python3
"""Build Cinder's native weights, then paint the cooled crust along the actual liquid edge and its fine dry cracks."""
import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
import yaml

MAP = Path(__file__).resolve().parents[1]
REPO = MAP.parents[4]
sys.path.insert(0, str(REPO / 'tools'))
sys.path.insert(0, str(MAP))
import terrain_materials as tm
from gen import EMBER_SEAMS


def liquid_coverage(directory, names, texels):
    """Use the very same shore cutouts as the liquid renderer, including the diagonals."""
    field = np.zeros((128 * texels, 128 * texels), dtype=np.uint8)
    masks = {}
    for y, row in enumerate(names):
        for x, name in enumerate(row):
            if name in ('lavtyl', 'lavatyl'):
                value = 255
            elif name and name.startswith('lv'):
                if name not in masks:
                    edge = Image.open(directory / 'liquid_edges' / (name + '.png'))
                    masks[name] = np.asarray(edge.resize((texels, texels), Image.Resampling.BOX))
                value = masks[name]
            else:
                continue
            field[y*texels:(y+1)*texels, x*texels:(x+1)*texels] = value
    return field


def build(assets, preview):
    tm.ASSETS = assets
    tm.LIBRARY = assets / 'engine/terrain_materials/library.yml'
    tm.LIQUIDS = assets / 'engine/liquids/liquids.yml'
    map_name = 'hh_cinder.odm'
    texels = 16
    # Native roads, land transitions and the two terrain banks are the base paint. The native four tile sets
    # cannot also store the warm land band and thin traversable fractures, so paint them in the native splat images.
    tm.weights('hesper', map_name, texels, None)
    directory = assets / 'worlds/hesper/terrain_materials'
    slots = yaml.safe_load((directory / 'hh_cinder.yml').read_text())
    count = slots['weighted_layers']
    names = [entry['name'] for entry in slots['layers'][:count]]
    paths = [directory / path for path in slots['weights']]
    field = np.concatenate([np.asarray(Image.open(path).convert('RGBA')) for path in paths], axis=2).astype(np.float32)
    field /= np.maximum(field[..., :count].sum(axis=2, keepdims=True), 1)
    liquid = liquid_coverage(directory, tm.map_tiles('hesper', map_name), texels)
    distance = ndimage.distance_transform_edt(liquid < 128).astype(np.float32) / texels
    y, x = np.ogrid[:distance.shape[0], :distance.shape[1]]
    x, y = x / texels, y / texels
    # Two full cells of cooled lava, breaking into islands in the third.
    width = 2.47 + 0.20 * np.sin(x * 1.52 + y * 0.71) + 0.12 * np.sin(x * 3.21 - y * 1.16)
    rim = np.clip((width + 0.43 - distance) / 0.85, 0, 1)
    # Coherent cooled patches interrupt the molten veins. Leave more heat on the inner lip near the liquid.
    cooled = np.clip(0.50 + 0.31*np.sin(0.82*x + 1.02*y) + 0.28*np.sin(1.26*x - 0.73*y), 0, 1)
    cooled *= 0.36 + 0.37*np.clip(distance / 2.4, 0, 1)
    crust, basalt = names.index('crust'), names.index('basalt')
    cold_bank = field[..., crust] * cooled
    field[..., crust] -= cold_bank
    field[..., basalt] += cold_bank
    rim *= 1 - cooled
    cracks = Image.new('L', liquid.shape[::-1])
    draw = ImageDraw.Draw(cracks)
    for line in EMBER_SEAMS:
        draw.line([(round(x*texels), round(y*texels)) for x, y in line], fill=255, width=5, joint='curve')
    seams = ndimage.gaussian_filter(np.asarray(cracks, dtype=np.float32) / 255, 0.85)
    # A road keeps its compacted top where it passes along a hot shoulder.
    amount = np.maximum(rim, seams) * (1 - field[..., names.index('rubble')])
    field *= (1 - amount[..., None])
    field[..., names.index('crust')] += amount
    tm.check_field(field[..., :count], map_name)
    data = np.rint(np.clip(field * 255, 0, 255)).astype(np.uint8)
    for i, path in enumerate(paths):
        Image.fromarray(data[:, :, i*4:i*4+4]).save(path, optimize=True)
    if preview:
        config = tm.world_terrain_config('hesper')
        _, display = tm.reference_colors('hesper', config, tm.map_tiles('hesper', map_name))
        rgb = field[..., :count] @ np.array([display[name] for name in names])
        coverage = liquid[..., None].astype(np.float32) / 255
        rgb = rgb * (1 - coverage) + [1.0, 0.39, 0.055] * coverage
        Image.fromarray(np.rint(rgb.clip(0, 1) * 255).astype(np.uint8)).save(preview)
    print(f'Cinder: {len(EMBER_SEAMS)} dry seams. Cooled crust covers '
          f'{100 * np.mean(field[..., names.index("crust")][liquid < 128]):.1f}% of the land.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--assets', type=Path, required=True)
    parser.add_argument('--preview', type=Path)
    args = parser.parse_args()
    build(args.assets.resolve(), args.preview)
