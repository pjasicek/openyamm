#!/usr/bin/env python3
"""Kreegfall's terrain material weights: the native tiles' weights (tools/terrain_materials.py), then paint.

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

MAP_NAME = 'hh_kreegfall.odm'
TEXELS = 16
# The creep: an organic library relief (moss) tinted to dark veined flesh; display colour as the R1 boards' creep.
CREEP = {'name': 'creep', 'library': 'swamp', 'display': [0.15, 0.035, 0.065], 'repeat': 520, 'height_contrast': 0.6,
         'normal_strength': 1.5, 'cavity': 0.55, 'macro_brightness': 0.12, 'macro_tint': [1.0, 0.92, 1.08], 'fringe': 1.2}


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
    slot_path = directory / 'hh_kreegfall.yml'
    slots = yaml.safe_load(slot_path.read_text())
    count = slots['weighted_layers']
    layers = [entry['name'] for entry in slots['layers']]
    names = layers[:count]
    paths = [directory / path for path in slots['weights']]
    field = np.concatenate([np.asarray(Image.open(path).convert('RGBA')) for path in paths], axis=2).astype(np.float32)
    field = field[..., :count]
    field /= np.maximum(field.sum(axis=2, keepdims=True), 1)
    size = field.shape[0]
    library = yaml.safe_load(tm.LIBRARY.read_text())['materials']

    # New weighted layers: creep, and obsidian (from Cinder's computed entry when the map has no gstyl of its own).
    cinder = yaml.safe_load((directory / 'hh_cinder.yml').read_text())
    template = {entry['name']: entry for entry in cinder['layers']}
    added = []
    if 'creep' not in names:
        mean = np.array(library[CREEP['library']]['mean_color'])
        ash = next(entry for entry in slots['layers'] if entry['name'] == 'ash')
        entry = {'name': 'creep', 'library': CREEP['library'],
                 'tint': [round(float(v), 4) for v in np.clip(np.array(CREEP['display']) / mean, 0, 4)],
                 **{key: CREEP[key] for key in ('repeat', 'height_contrast', 'normal_strength', 'cavity',
                                                'macro_brightness', 'macro_tint', 'fringe')}}
        if 'cliff_tint' in ash:
            entry['cliff_tint'] = ash['cliff_tint']
        added.append(entry)
    if 'obsidian' not in names:
        entry = dict(template['obsidian'])
        entry.pop('variant', None)
        added.append(entry)
    others = [entry for entry in slots['layers'][count:]]
    weighted = slots['layers'][:count] + added
    order = [entry['name'] for entry in weighted + others]
    for entry in weighted + others:
        if 'variant' in entry:
            entry['variant'] = order.index(layers[entry['variant']])
    if 'slope' in slots:
        slots['slope']['layer'] = order.index(layers[slots['slope']['layer']])
    if 'shore' in slots:
        slots['shore']['layer'] = order.index(layers[slots['shore']['layer']])
    field = np.concatenate([field, np.zeros((size, size, len(added)), np.float32)], axis=2)
    names = [entry['name'] for entry in weighted]

    # The Creepmire: creep over the land, thinning where the basalt breaks through and on the roads.
    creep_mask = ndimage.gaussian_filter(polygon_mask(size, gen.REGION_CREEP, TEXELS), 2.5 * TEXELS)
    creep_mask = np.clip((creep_mask - 0.2) / 0.6, 0, 1)
    patches = np.clip(0.88 + 0.35 * noise(size, TEXELS, 7, 9.0), 0, 1)
    rubble = field[..., names.index('rubble')] if 'rubble' in names else 0
    basalt = field[..., names.index('basalt')] if 'basalt' in names else 0
    amount = creep_mask * patches * (1 - rubble) * (1 - 0.6 * basalt)
    field *= (1 - amount[..., None])
    field[..., names.index('creep')] += amount
    # Glassfall: melted black glass sheets under the spires.
    glass = ndimage.gaussian_filter(polygon_mask(size, gen.GLASSFALL, TEXELS), 1.5 * TEXELS)
    glass = np.clip((glass - 0.15) / 0.6, 0, 1) * np.clip(0.75 + 0.4 * noise(size, TEXELS, 11, 5.0), 0, 1)
    amount = glass * (1 - (field[..., names.index('rubble')] if 'rubble' in names else 0))
    field *= (1 - amount[..., None])
    field[..., names.index('obsidian')] += amount

    # Cooled ember crust along every lava edge (as Cinder: two cells, breaking into islands in the third).
    liquid = liquid_coverage(directory, tm.map_tiles('hesper', MAP_NAME), TEXELS)
    if 'crust' in names:
        distance = ndimage.distance_transform_edt(liquid < 128).astype(np.float32) / TEXELS
        y, x = np.ogrid[:size, :size]
        x, y = x / TEXELS, y / TEXELS
        # Look round 2: broad crust bands round every lava edge (3.5 cells, breaking up in the fifth).
        width = 3.5 + 0.45 * np.sin(x * 1.52 + y * 0.71) + 0.3 * np.sin(x * 3.21 - y * 1.16)
        rim = np.clip((width + 0.43 - distance) / 0.85, 0, 1)
        cooled = np.clip(0.50 + 0.31 * np.sin(0.82 * x + 1.02 * y) + 0.28 * np.sin(1.26 * x - 0.73 * y), 0, 1)
        cooled *= 0.25 + 0.30 * np.clip(distance / 3.5, 0, 1)
        rim *= 1 - cooled
        amount = rim * (1 - (field[..., names.index('rubble')] if 'rubble' in names else 0))
        # Round 4: no crust band on the Mere's south shore, where it read as a lava channel before the l08 camera.
        mere_shore = ndimage.gaussian_filter(polygon_mask(size, [(62, 43), (93, 43), (93, 51), (62, 51)], TEXELS),
                                             TEXELS)
        amount *= 1 - 0.85 * mere_shore
        field *= (1 - amount[..., None])
        field[..., names.index('crust')] += amount

    # Ember seams: fine glowing cracks over the lowland ash and the shelves (the paintings' light from below; Cinder
    # paints them by hand, here they wander from seeded points). Kept off roads, the creep and Glassfall's glass.
    if 'crust' in names:
        rng = np.random.default_rng(29)
        cracks = Image.new('L', (size, size))
        draw = ImageDraw.Draw(cracks)
        lowland = [(24, 58), (70, 62), (104, 80), (136, 96), (136, 126), (24, 128)]
        count = 0
        while count < 320:
            x, y = rng.uniform(24, 136), rng.uniform(56, 128)
            if not gen.inside((x, y), lowland) or gen.inside((x, y), gen.GLASSFALL):
                continue
            count += 1
            angle = rng.uniform(0, 2 * np.pi)
            points = [(x, y)]
            for _ in range(rng.integers(5, 12)):
                angle += rng.normal(0, 0.6)
                step = rng.uniform(0.6, 1.6)
                x, y = x + step * np.cos(angle), y + step * np.sin(angle)
                points.append((x, y))
            draw.line([(px * TEXELS, py * TEXELS) for px, py in points], fill=255, width=int(rng.integers(5, 13)),
                      joint='curve')
        seams = ndimage.gaussian_filter(np.asarray(cracks, dtype=np.float32) / 255, 1.4)
        keep = 1 - np.maximum(field[..., names.index('rubble')] if 'rubble' in names else 0,
                              np.maximum(field[..., names.index('creep')], field[..., names.index('obsidian')]))
        amount = np.clip(seams * 1.3, 0, 1) * np.clip(keep, 0, 1)
        field *= (1 - amount[..., None])
        field[..., names.index('crust')] += amount

    # Round 4: the mesa top in ash over basalt (the rock_ground variant), not the glossy slag basalt that read wet.
    mesa = ndimage.gaussian_filter(polygon_mask(size, gen.MESA, TEXELS), 0.6 * TEXELS)
    if 'basalt' in names and 'ash' in names:
        moved = field[..., names.index('basalt')] * mesa
        field[..., names.index('basalt')] -= moved
        field[..., names.index('ash')] += moved
    field /= np.maximum(field.sum(axis=2, keepdims=True), 1e-6)
    tm.check_field(field, MAP_NAME)
    channels = int(np.ceil(len(names) / 4.0)) * 4
    data = np.zeros((size, size, channels), np.uint8)
    data[..., :len(names)] = np.rint(np.clip(field * 255, 0, 255)).astype(np.uint8)
    files = []
    for index in range(channels // 4):
        name = f'hh_kreegfall_weights{index}.png'
        Image.fromarray(data[..., index * 4:index * 4 + 4], 'RGBA').save(directory / name, optimize=True)
        files.append(name)
    for stale in directory.glob('hh_kreegfall_weights*.png'):
        if stale.name not in files:
            stale.unlink()
    slots['weights'] = files
    slots['weighted_layers'] = len(names)
    slots['layers'] = weighted + others
    if len(slots['layers']) > 8:
        raise SystemExit(f'{MAP_NAME}: {len(slots["layers"])} layers; at most 8')
    tm.write_yaml(slot_path, slots, '# Generated by maps/kreegfall/tools/materials.py (lane K9) over '
                                    'tools/terrain_materials.py weights; edit the script or art/terrain/world.yml.\n')
    if preview:
        colours = []
        for entry in weighted:
            mean = np.array(library[entry['library']]['mean_color'])
            colours.append(np.clip(mean * np.array(entry['tint']), 0, 1))
        rgb = field @ np.array(colours)
        coverage = liquid[..., None].astype(np.float32) / 255
        rgb = rgb * (1 - coverage) + np.array([1.0, 0.39, 0.055]) * coverage
        preview.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(np.rint(np.clip(rgb ** (1 / 1.6), 0, 1) * 255).astype(np.uint8)).save(preview)
    print(f'Kreegfall: layers {[entry["name"] for entry in slots["layers"]]}; creep covers '
          f'{100 * field[..., names.index("creep")].mean():.1f}% of the map.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--assets', type=Path, required=True)
    parser.add_argument('--preview', type=Path)
    args = parser.parse_args()
    build(args.assets.resolve(), args.preview)
