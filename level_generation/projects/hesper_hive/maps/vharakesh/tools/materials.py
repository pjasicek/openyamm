#!/usr/bin/env python3
"""Vharakesh's terrain material weights (lane V-O, from K9's Kreegfall tool): the native tiles' weights (tools/terrain_materials.py), then paint.

The map's four tile sets hold ash (dirt), basalt, the Ichor Mere (tartyl) and the lava; the Creepmire's flesh and
Glassfall's obsidian cannot also be tile sets, so they are painted here as two more weighted layers (the creep on the
Creepmire half of design.py's regions, the obsidian under the glass forest), with the cooled ember crust along every
lava edge as on Cinder Reach (Astra's R1 materials: art/terrain/world.yml).

    python3 tools/materials.py --assets output/hesper_hive/root [--preview out.png]
"""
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
import gen

MAP_NAME = 'hh_vharakesh.odm'
TEXELS = 16


def liquid_coverage(directory, names, texels):
    cells = len(names)
    field = np.zeros((cells * texels, cells * texels), dtype=np.uint8)
    masks = {}
    for y, row in enumerate(names):
        for x, name in enumerate(row):
            if name in ('lavtyl', 'lavatyl'):
                value = 255
            elif name and name.startswith('lv'):
                if name not in masks:
                    edge = Image.open(directory / 'liquid_edges' / (name + '.png'))
                    masks[name] = np.asarray(edge.convert('L').resize((texels, texels), Image.Resampling.BOX))
                value = masks[name]
            else:
                continue
            field[y * texels:(y + 1) * texels, x * texels:(x + 1) * texels] = value
    return field


def polygon_mask(size, polygon, texels):
    image = Image.new('L', (size, size))
    ImageDraw.Draw(image).polygon([(x * texels, y * texels) for x, y in polygon], fill=255)
    return np.asarray(image, dtype=np.float32) / 255


def noise(size, texels, seed, scale):
    y, x = np.mgrid[0:size, 0:size].astype(np.float32) / texels
    out = np.zeros((size, size), np.float32)
    rng = np.random.default_rng(seed)
    for _ in range(5):
        angle, phase = rng.uniform(0, 2 * np.pi, 2)
        freq = rng.uniform(0.6, 1.4) / scale
        out += np.sin((x * np.cos(angle) + y * np.sin(angle)) * freq * 2 * np.pi + phase)
    return out / 5


def build(assets, preview):
    tm.ASSETS = assets
    tm.LIBRARY = assets / 'engine/terrain_materials/library.yml'
    tm.LIQUIDS = assets / 'engine/liquids/liquids.yml'
    tm.weights('hesper', MAP_NAME, TEXELS, None)
    directory = assets / 'worlds/hesper/terrain_materials'
    slot_path = directory / 'hh_vharakesh.yml'
    slots = yaml.safe_load(slot_path.read_text())
    count = slots['weighted_layers']
    names = [entry['name'] for entry in slots['layers']][:count]
    weighted = slots['layers'][:count]
    others = slots['layers'][count:]
    paths = [directory / path for path in slots['weights']]
    field = np.concatenate([np.asarray(Image.open(path).convert('RGBA')) for path in paths], axis=2).astype(np.float32)
    field = field[..., :count]
    field /= np.maximum(field.sum(axis=2, keepdims=True), 1)
    size = field.shape[0]
    library = yaml.safe_load(tm.LIBRARY.read_text())['materials']
    rubble = field[..., names.index('rubble')] if 'rubble' in names else 0
    # Look pass: unlit stone toward black (the paintings' cliffs and crust are near-black; the light is the lava's).
    for entry in slots['layers']:
        if entry['name'] in ('glass_cliff', 'ash', 'ash_basalt'):
            entry['tint'] = [round(t * 0.78, 4) for t in entry.get('tint', [1, 1, 1])]
        # V-O2 round 7: the ash read olive under the warm light; the paintings' ground is violet charcoal.
        if entry['name'] in ('ash', 'ash_basalt', 'rubble'):
            entry['tint'] = [round(t * k, 4) for t, k in zip(entry['tint'], (1.0, 0.8, 1.02))]
    # V-O2 round 7: every slope is the black glass cliff (H-68), not the ground it breaks through: the world's
    # cliff_from tinted the terrace steps sulphur-yellow and the ash cliffs olive (cliff_tint up to [1.4, 3.9, 0.8]).
    glass_tint = next(e['tint'] for e in slots['layers'] if e['name'] == 'glass_cliff')
    for entry in slots['layers']:
        if 'cliff_tint' in entry:
            entry['cliff_tint'] = list(glass_tint)

    # Sulphur in patches on dark crust (the l02 / s1 paintings; a first painting with sulphur everywhere read flat and
    # bright): about half of the sulphur ground goes to ash in broad noisy patches, more at terrace edges.
    if 'sulphur' in names and 'ash' in names:
        patches = noise(size, TEXELS, 13, 6.0) + 0.5 * noise(size, TEXELS, 17, 2.2)
        keep = np.clip((patches + 0.05) / 0.35 + 0.5, 0, 1)
        moved = field[..., names.index('sulphur')] * (1 - keep)
        field[..., names.index('sulphur')] -= moved
        field[..., names.index('ash')] += moved

    # Cooled ember crust along every lava edge (two to three cells, breaking into islands), as on Kreegfall.
    liquid = liquid_coverage(directory, tm.map_tiles('hesper', MAP_NAME), TEXELS)
    if 'crust' in names:
        distance = ndimage.distance_transform_edt(liquid < 128).astype(np.float32) / TEXELS
        y, x = np.ogrid[:size, :size]
        x, y = x / TEXELS, y / TEXELS
        width = 3.2 + 0.45 * np.sin(x * 1.52 + y * 0.71) + 0.3 * np.sin(x * 3.21 - y * 1.16)
        rim = np.clip((width + 0.43 - distance) / 0.85, 0, 1)
        cooled = np.clip(0.50 + 0.31 * np.sin(0.82 * x + 1.02 * y) + 0.28 * np.sin(1.26 * x - 0.73 * y), 0, 1)
        cooled *= 0.25 + 0.30 * np.clip(distance / 3.5, 0, 1)
        amount = rim * (1 - cooled) * (1 - rubble)
        field *= (1 - amount[..., None])
        field[..., names.index('crust')] += amount
        # Ember seams over the Crown's floor and the Shelf's lower terraces (light from below).
        rng = np.random.default_rng(31)
        cracks = Image.new('L', (size, size))
        draw = ImageDraw.Draw(cracks)
        placed = 0
        while placed < 360:
            px, py = rng.uniform(28, 132), rng.uniform(28, 132)
            if gen.inside((px, py), gen.RUINS) or gen.dist((px, py), gen.C) > 21 and py < 86 and px > 72:
                continue
            placed += 1
            angle = rng.uniform(0, 2 * np.pi)
            points = [(px, py)]
            for _ in range(rng.integers(5, 11)):
                angle += rng.normal(0, 0.6)
                step = rng.uniform(0.6, 1.5)
                px, py = px + step * np.cos(angle), py + step * np.sin(angle)
                points.append((px, py))
            draw.line([(qx * TEXELS, qy * TEXELS) for qx, qy in points], fill=255, width=int(rng.integers(4, 11)),
                      joint='curve')
        seams = ndimage.gaussian_filter(np.asarray(cracks, dtype=np.float32) / 255, 1.4)
        amount = np.clip(seams * 1.2, 0, 1) * np.clip(1 - rubble, 0, 1)
        field *= (1 - amount[..., None])
        field[..., names.index('crust')] += amount
    # The lightning circles on the upper terraces (l04): scorched rings of ember crust where the bolts land.
    if 'crust' in names:
        yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) / TEXELS
        for (cx, cy), r in gen.LIGHTNING_CIRCLES[:3]:
            d = np.hypot(xx - cx, yy - cy)
            ring = np.clip(1 - np.abs(d - r) / 0.35, 0, 1) + 0.5 * np.clip(1 - d / (r * 0.5), 0, 1)
            amount = np.clip(ring, 0, 1)
            field *= (1 - amount[..., None])
            field[..., names.index('crust')] += amount
    field /= np.maximum(field.sum(axis=2, keepdims=True), 1e-6)
    tm.check_field(field, MAP_NAME)
    channels = int(np.ceil(len(names) / 4.0)) * 4
    data = np.zeros((size, size, channels), np.uint8)
    data[..., :len(names)] = np.rint(np.clip(field * 255, 0, 255)).astype(np.uint8)
    files = []
    for index in range(channels // 4):
        name = f'hh_vharakesh_weights{index}.png'
        Image.fromarray(data[..., index * 4:index * 4 + 4], 'RGBA').save(directory / name, optimize=True)
        files.append(name)
    for stale in directory.glob('hh_vharakesh_weights*.png'):
        if stale.name not in files:
            stale.unlink()
    slots['weights'] = files
    tm.write_yaml(slot_path, slots, '# Generated by maps/vharakesh/tools/materials.py (lane V-O) over '
                                    'tools/terrain_materials.py weights; edit the script or art/terrain/world.yml.\n')
    if preview:
        colours = []
        for entry in weighted:
            mean = np.array(library[entry['library']]['mean_color'])
            colours.append(np.clip(mean * np.array(entry.get('tint', [1, 1, 1])), 0, 1))
        rgb = field @ np.array(colours)
        coverage = liquid[..., None].astype(np.float32) / 255
        rgb = rgb * (1 - coverage) + np.array([1.0, 0.39, 0.055]) * coverage
        preview.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(np.rint(np.clip(rgb ** (1 / 1.6), 0, 1) * 255).astype(np.uint8)).save(preview)
    print(f'Vharakesh: layers {[entry["name"] for entry in slots["layers"]]}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--assets', type=Path, required=True)
    parser.add_argument('--preview', type=Path)
    args = parser.parse_args()
    build(args.assets.resolve(), args.preview)
