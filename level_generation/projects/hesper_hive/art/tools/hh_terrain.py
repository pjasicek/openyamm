#!/usr/bin/env python3
"""Hesper terrain materials (lanes T and V-T: Kreegfall, Vharakesh): the hesper world's terrain_materials/world.yml, the library fragment of
the Hesper-only materials, their cooked layers, and a swatch preview.

  hh_terrain.py derive                hh_ember_crust and map 2's sulphur, glass cliff, hull plates (assets_source/engine/terrain_materials/hh_*)
  hh_terrain.py write                 art/terrain/world.yml + library_hesper.yml (tints computed from the MM8 tiles)
  hh_terrain.py cook [--output DIR]   cook slag_crust, glass_obsidian and the derived layers (default art/terrain/work/cooked)
  hh_terrain.py preview               art/terrain/work/swatches.png: each material's albedo times its tint

The world stands on MM8's native tileset (world.yml terrainTileset: mm8), so Studio paints MM8 tiles and this file
maps them to Cinder Reach grounds (art/terrain/INDEX.md lists which tile paints which ground). Tints: the weight tool
sets tint = reference colour / library mean x tint_scale; here every material's tint_scale is chosen so the final
tint gives the material the target colour below (sRGB 0-1), whatever the MM8 tile's own colour.
"""
import argparse
import subprocess
import sys
from pathlib import Path

import numpy as np
import yaml
from PIL import Image, ImageDraw

REPO = Path(__file__).resolve().parents[5]
ART = Path(__file__).resolve().parents[1]
OUT = ART / 'terrain'
TILES = REPO / 'assets_source/worlds/mm8/terrain_x2'
SOURCES = REPO / 'assets_source/engine/terrain_materials'
STAGE_LIBRARY = REPO / 'level_generation/projects/hesper_stage/terrain_library.yml'
ENGINE_LIBRARY = REPO / 'assets_dev/engine/terrain_materials/library.yml'
HESPER_ONLY = ['slag_crust', 'glass_obsidian']
# The derived layers' sources (cmd_derive) sit with the other terrain sources, so tools/terrain_materials.py cook
# cooks them for every profile (lane HR; before, art/terrain/work/src).
DERIVED = SOURCES
# The warm average survives the far mip on an ember band. The neutral plate itself stays dark.
EMBER = {'color': [1.42, 0.58, 0.20], 'threshold': 0.23, 'pulse': {'amount': 0.19, 'seconds': 3.0}}

# Ground: library material, the MM8 tile whose colour is measured (its reference_tile), the target colour
# (display sRGB 0-1) and the shading keys. Order = layer priority in the docs only.
MATERIALS = {
    # Fine volcanic grit, speckled with larger cinders. Reference albedo luminance is 51/255.
    'ash': dict(library='hh_ash_dry', tile='dirttyl', target=[0.215, 0.198, 0.197], repeat=370,
                height_contrast=0.5, macro_brightness=0.17, macro_tint=[1.02, 0.94, 0.94], cavity=0.48,
                normal_strength=1.3, variant='ash_basalt', variant_amount=0.22),
    # Ash over basalt: thin ash on rock shelves (MM8 grey rock).
    'ash_basalt': dict(library='hh_ashrock_dry', tile='rktyl', target=[0.195, 0.178, 0.188], repeat=620,
                       height_contrast=0.5, macro_brightness=0.15, cavity=0.7, normal_strength=1.6),
    # Black basalt (MM8 black gravel).
    'basalt': dict(library='slag_crust', tile='voltyl', target=[0.102, 0.081, 0.101], repeat=660,
                   height_contrast=0.55, macro_brightness=0.12, cavity=0.6, normal_strength=1.8),
    # Obsidian glass (MM8 dark stone): violet-black, glossy.
    'obsidian': dict(library='glass_obsidian', tile='gstyl', target=[0.075, 0.062, 0.082], repeat=520,
                     height_contrast=0.5, macro_brightness=0.1, cavity=0.3, normal_strength=1.4),
    # Cracked crust with ember seams (MM8 hardpan and the ground of the lava-shore tiles): black plates, the cracks
    # glow (hh_ember_crust, from Hesper's painted lava floor: hh_terrain.py derive).
    'crust': dict(library='hh_ember_crust', tile='plntyl', target=None, repeat=3900, height_contrast=0.5,
                  macro_brightness=0.1, cavity=0.5, normal_strength=1.6),
    # Scorched rubble: the Kreegan roads and the wreck fields (MM8 cobble roads and grey dust).
    'rubble': dict(library='soil_stony', tile='gdtyl', target=[0.31, 0.257, 0.25], repeat=448,
                   height_contrast=0.46, macro_brightness=0.1, cavity=0.45, normal_strength=1.3,
                   fringe=0.54, edge_softness=66),
    # Cliffs (steep slopes): black basalt faces.
    'cliff': dict(library='slag_crust', tile='voltyl', target=[0.117, 0.092, 0.115], repeat=820,
                  height_contrast=0.5, macro_brightness=0.15, cavity=0.45, normal_strength=1.4),
    # Map 2, Vharakesh (lane V-T; H-68's three new grounds), in their painted colours (target None: tint 1).
    # Sulphur crust: the yellow terraces of s1 and l02.
    'sulphur': dict(library='hh_sulphur_crust', tile='grastyl', target=None, repeat=880,
                    height_contrast=0.55, macro_brightness=0.24, macro_tint=[1.04, 0.97, 0.9], cavity=0.55,
                    normal_strength=1.5),
    # Glassy black cliff (the Glass Teeth, the terrace risers): Vharakesh's slope layer.
    'glass_cliff': dict(library='hh_glass_cliff', tile='voltyl', target=None, repeat=700,
                        height_contrast=0.5, macro_brightness=0.12, cavity=0.35, normal_strength=1.5),
    # Buried Ancient hull plates: the Ruins of the Eaten's ground.
    'hull_plates': dict(library='hh_hull_plates', tile='rctyl', target=None, repeat=640,
                        height_contrast=0.5, macro_brightness=0.12, cavity=0.5, normal_strength=1.3),
}

# Materials only map 2 uses: no `cliff_from` (they never are a map-1 layer) and tiles only in its map rules.
MAP2_ONLY = ['sulphur', 'glass_cliff', 'hull_plates']
# Vharakesh paints MM8 tiles that map 1 never uses for its new grounds (grass = sulphur, cracked rock = hull plates)
# and stands its slopes on the glass cliff; every other tile keeps the world's rule (ash, basalt, crust ...).
MAP2 = 'hh_vharakesh.odm'
MAP2_RULES = {
    'tiles': [
        {'match': ['grastyl', 'grastyl2'], 'material': 'sulphur'},
        {'match': ['grdrt*'], 'materials': ['sulphur', 'ash']},
        {'match': ['rctyl', 'rctylx'], 'material': 'hull_plates'},
        {'match': ['rc*'], 'materials': ['hull_plates', 'ash']},
    ],
    'slope': {'material': 'glass_cliff'},
}

# The Hesper library rows. The stock gravel and rock layers keep their textures but not their gloss: under Hesper's
# low red sun their specular (0.5, 0.6) read as wet ground on Kreegfall's Gate Mesa (K9). Rain wetness is zero on
# Hesper (no rain), so `wet_sheen` alone is not the knob; `specular` is. wet_sheen 0 keeps them dry if rain ever comes.
DRY = {'hh_ash_dry': ('gravel_volcanic', 0.08), 'hh_ashrock_dry': ('rock_ground', 0.12)}
# Hesper-only layers derived from lane V-T's face masters (art/textures): library id -> (face texture, specular,
# roughness at the lowest and highest points, physical size in metres).
FACE_DERIVED = {'hh_sulphur_crust': ('hh_sulphur_crust', 0.10, (0.95, 0.85), 2.2),
                'hh_glass_cliff': ('hh_glass_cliff', 0.55, (0.35, 0.22), 2.4),
                'hh_hull_plates': ('hh_hull_buried', 0.35, (0.75, 0.45), 2.4)}

TILE_RULES = [
    {'match': ['wtrtyl', 'hdwtr*'], 'water': True},
    {'match': ['lavtyl', 'tartyl'], 'water': True, 'shore': False},
    {'match': ['lvdr*'], 'material': 'crust', 'shore': False},
    {'match': ['lv*'], 'material': 'crust', 'shore': False},
    {'match': ['dirttyl', 'dirt1', 'dirt2'], 'material': 'ash'},
    {'match': ['grastyl', 'grastyl2'], 'material': 'ash'},
    {'match': ['gdtyl'], 'material': 'rubble'},
    {'match': ['rktyl', 'rktylx'], 'material': 'ash_basalt'},
    {'match': ['voltyl', 'voltylx'], 'material': 'basalt'},
    {'match': ['gstyl', 'gstylx'], 'material': 'obsidian'},
    {'match': ['rctyl', 'rctylx'], 'material': 'ash_basalt'},
    {'match': ['plntyl'], 'material': 'crust'},
    {'match': ['plsatyl', 'plsatylx'], 'material': 'ash'},
    {'match': ['grdrt*'], 'material': 'ash'},
    {'match': ['rk*'], 'materials': ['ash_basalt', 'ash']},
    {'match': ['vol*'], 'materials': ['basalt', 'ash']},
    {'match': ['gs*'], 'materials': ['obsidian', 'rubble']},
    {'match': ['rc*'], 'materials': ['ash_basalt', 'ash']},
    {'match': ['plsa*'], 'materials': ['ash', 'crust']},
    {'match': ['plrd*'], 'materials': ['rubble', 'crust']},
    {'match': ['gdrd*'], 'materials': ['rubble', 'ash'], 'shape_from': ['gdrd', 'drsr']},
    {'match': ['drsr*', 'rd*'], 'materials': ['rubble', 'ash']},
    {'match': ['tr*'], 'material': 'rubble', 'shore': False},
    {'match': ['wa*'], 'material': 'rubble'},
    {'match': ['wtrdr*'], 'material': 'ash'},
]


def tile_mean(name):
    pixels = np.asarray(Image.open(TILES / f'{name}.png').convert('RGBA'), float) / 255.0
    return pixels[..., :3][pixels[..., 3] > 0.5].mean(axis=0)


def library_means():
    means = {k: v['mean_color'] for k, v in yaml.safe_load(ENGINE_LIBRARY.read_text())['materials'].items()}
    stage = yaml.safe_load(STAGE_LIBRARY.read_text())['materials']
    for name in HESPER_ONLY:
        means[name] = stage[name]['mean_color']
    for name in ['hh_ember_crust', *FACE_DERIVED]:
        derived = DERIVED / name / 'albedo_height.png'
        if derived.exists():
            means[name] = (np.asarray(Image.open(derived).convert('RGB'), float) / 255.0).reshape(-1, 3) \
                .mean(0).round(4).tolist()
    for name, (stock, _) in DRY.items():
        means[name] = means[stock]
    return means


def cmd_write(args):
    means = library_means()
    materials = {}
    for name, spec in MATERIALS.items():
        entry = {'library': spec['library'], 'reference_tile': spec['tile']}
        display = tile_mean(spec['tile'])
        target = np.array(spec['target'] if spec['target'] else means[spec['library']])
        entry['tint_scale'] = [round(float(v), 3) for v in target / np.maximum(display, 1e-3)]
        for key in ('repeat', 'height_contrast', 'macro_brightness', 'macro_tint', 'cavity', 'normal_strength',
                    'variant', 'variant_amount', 'fringe', 'edge_softness'):
            if key in spec:
                entry[key] = spec[key]
        if name not in ('cliff', *MAP2_ONLY):
            entry['cliff_from'] = 'cliff'
        materials[name] = entry
    world = {
        'version': 1,
        'tile_table': 'terrain_tile_data.txt',
        'tile_art_world': 'mm8',
        'continuous_bank_projection': True,
        'edge_softness': 120,
        'fringe': {'strength': 1.8, 'scale': 2048},
        'materials': materials,
        'tiles': TILE_RULES,
        'slope': {'material': 'cliff', 'start': 0.13, 'end': 0.30},
        'maps': {MAP2: MAP2_RULES},
    }
    header = ('# Hesper terrain materials (Cinder Reach first), written by level_generation/projects/hesper_hive/art/\n'
              '# tools/hh_terrain.py write: do not edit by hand. Installs as worlds/hesper/terrain_materials/world.yml;\n'
              '# the world stands on MM8\'s tileset (world.yml terrainTileset: mm8). No shore: lava has no beach.\n')
    (OUT / 'world.yml').write_text(header + yaml.safe_dump(world, sort_keys=False, width=118))
    stage = yaml.safe_load(STAGE_LIBRARY.read_text())['materials']
    fragment = {'version': 1, 'materials': {name: stage[name] for name in HESPER_ONLY}}
    # The stage's slag basalt glints at 0.6; on Hesper's level ground that read wet (K9), so it keeps a low gloss.
    fragment['materials']['slag_crust'] = {**fragment['materials']['slag_crust'], 'specular': 0.25, 'wet_sheen': 0}
    engine = yaml.safe_load(ENGINE_LIBRARY.read_text())['materials']
    for name, (stock, specular) in DRY.items():
        fragment['materials'][name] = {**engine[stock], 'specular': specular, 'wet_sheen': 0,
                                       'origin': f'{engine[stock]["origin"]} (the stock {stock} layer, '
                                                 'Hesper gloss)'}
    for name, (face, specular, _, size) in FACE_DERIVED.items():
        fragment['materials'][name] = {
            'albedo_height': f'{name}/albedo_height.oytex', 'normal_ao_rough': f'{name}/normal_ao_rough.oytex',
            'mean_color': means[name], 'physical_size_m': size, 'license': 'OpenYAMM original',
            'origin': f'Hesper hive art/textures/finished/{face}.png (Codex painting, lane V-T)',
            'specular': specular, 'wet_sheen': 0}
    fragment['materials']['hh_ember_crust'] = {
        'albedo_height': 'hh_ember_crust/albedo_height.oytex', 'normal_ao_rough': 'hh_ember_crust/normal_ao_rough.oytex',
        'mean_color': means['hh_ember_crust'], 'physical_size_m': 1.5, 'license': 'OpenYAMM original',
        'origin': 'Hesper hive art/textures/source/worlds/hesper, hh_lava_crust colour and relief by lane T',
        # 0.4 read wet under the Gate Mesa's fire bowls (their light grid glints, K9); the plates stay matte.
        'specular': 0.12, 'wet_sheen': 0, 'emissive': EMBER}
    (OUT / 'library_hesper.yml').write_text(
        '# Library rows of the Hesper-only terrain materials, to merge into the root\'s engine/terrain_materials/\n'
        '# library.yml (lane W). Cooked layers: hh_terrain.py cook. Sources: assets_source/engine/terrain_materials.\n'
        + yaml.safe_dump(fragment, sort_keys=False))
    print('wrote', OUT / 'world.yml', OUT / 'library_hesper.yml')


def cmd_derive(args):
    """Pack the original Hesper lava painting into the shared 2048-square terrain PBR layout."""
    from scipy import ndimage

    source = ART / 'textures/source/worlds/hesper'
    base = np.asarray(Image.open(source / 'textures_x4/hh_lava_crust.png').convert('RGB'), dtype=np.float32) / 255
    height = np.asarray(Image.open(source / 'surface_materials/hh_lava_crust_h.png'), dtype=np.float32) / 65535
    # Warmth selects the painting's deep fissures. Cooled plates keep their surface relief and charcoal-violet colour.
    heat = np.clip((base[..., 0] - base[..., 2] - 0.18) / 0.48, 0, 1)
    value = base @ [0.21, 0.72, 0.07]
    plate = (0.027 + value * 0.75)[..., None] * [0.98, 0.91, 1.0]
    hot = base.copy()
    hot[..., 0] = np.clip(hot[..., 0] * 1.15, 0, 1)
    colour = plate * (1 - heat[..., None]) + hot * heat[..., None]
    dx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * 2.1
    dy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * 2.1
    length = np.sqrt(1 + dx*dx + dy*dy)
    cavity = np.clip(ndimage.gaussian_filter(height, 5, mode='wrap') - height, 0, 0.6)
    detail = np.dstack([0.5 - 0.5*dx/length, 0.5 + 0.5*dy/length, 1 - 0.72*cavity, 0.87 - 0.23*heat])

    out = DERIVED / 'hh_ember_crust'
    out.mkdir(parents=True, exist_ok=True)
    for name, data in [('albedo_height', np.dstack([colour, height])), ('normal_ao_rough', detail)]:
        pixels = Image.fromarray(np.uint8(np.clip(data, 0, 1) * 255 + 0.5))
        wrap_resize(pixels, 2048).save(out / (name + '.png'))
    print('derived Hesper painted crust', out)
    for library, (face, _, rough, _) in FACE_DERIVED.items():
        derive_face(library, face, rough)


def wrap_resize(image, size):
    """Resize a repeating texture so its edges stay continuous: resize three repeats each way, keep the middle.
    (A plain resize clamps at the border and leaves a seam at every terrain repeat.)"""
    w, h = image.size
    big = Image.new(image.mode, (w * 3, h * 3))
    for i in range(3):
        for j in range(3):
            big.paste(image, (i * w, j * h))
    big = big.resize((size * 3, size * 3), Image.Resampling.BICUBIC)
    return big.crop((size, size, size * 2, size * 2))


def derive_face(library, face, rough_range):
    """Pack a seam-passed face master (colour) and its depth pass (height) into the terrain PBR layout."""
    from scipy import ndimage

    source = ART / 'textures/source/worlds/hesper'
    base = np.asarray(Image.open(source / f'textures_x4/{face}.png').convert('RGB'), dtype=np.float32) / 255
    height = np.asarray(Image.open(source / f'surface_materials/{face}_h.png'), dtype=np.float32) / 65535
    height = ndimage.gaussian_filter(height, 0.8, mode='wrap')
    dx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * 2.4
    dy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * 2.4
    length = np.sqrt(1 + dx * dx + dy * dy)
    cavity = np.clip(ndimage.gaussian_filter(height, 6, mode='wrap') - height, 0, 0.6)
    low, high = rough_range
    detail = np.dstack([0.5 - 0.5 * dx / length, 0.5 + 0.5 * dy / length, 1 - 0.8 * cavity,
                        low + (high - low) * height])
    out = DERIVED / library
    out.mkdir(parents=True, exist_ok=True)
    for name, data in [('albedo_height', np.dstack([base, height])), ('normal_ao_rough', detail)]:
        pixels = Image.fromarray(np.uint8(np.clip(data, 0, 1) * 255 + 0.5))
        wrap_resize(pixels, 2048).save(out / (name + '.png'))
    print('derived', library, 'from', face)


def cmd_cook(args):
    sys.path.insert(0, str(REPO / 'tools'))
    import terrain_materials as tm
    output = Path(args.output or OUT / 'work/cooked').resolve()
    tm.cook('desktop', HESPER_ONLY + ['hh_ember_crust', *FACE_DERIVED], output=output)


def cmd_preview(args):
    world = yaml.safe_load((OUT / 'world.yml').read_text())
    means = library_means()
    cell = 300
    names = list(world['materials'])
    sheet = Image.new('RGB', (cell * 4, (cell + 18) * ((len(names) + 3) // 4)), (20, 18, 20))
    draw = ImageDraw.Draw(sheet)
    for i, name in enumerate(names):
        entry = world['materials'][name]
        tint = tile_mean(entry['reference_tile']) / np.maximum(np.array(means[entry['library']]), 1e-3) \
            * np.array(entry['tint_scale'])
        layer = DRY.get(entry['library'], (entry['library'],))[0]
        folder = DERIVED if layer.startswith('hh_') else SOURCES
        albedo = Image.open(folder / layer / 'albedo_height.png').convert('RGB').resize((cell, cell))
        rgb = np.clip(np.asarray(albedo, float) * tint, 0, 255).astype(np.uint8)
        x, y = (i % 4) * cell, (i // 4) * (cell + 18)
        sheet.paste(Image.fromarray(rgb), (x, y + 18))
        draw.text((x + 4, y + 3), f'{name} ({entry["library"]}) tint {np.round(tint, 2).tolist()}', fill=(255, 200, 0))
    out = OUT / 'work' / 'swatches.png'
    out.parent.mkdir(exist_ok=True)
    sheet.save(out)
    print(out)


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('write')
    sub.add_parser('derive')
    cook = sub.add_parser('cook')
    cook.add_argument('--output')
    sub.add_parser('preview')
    args = parser.parse_args()
    {'write': cmd_write, 'derive': cmd_derive, 'cook': cmd_cook, 'preview': cmd_preview}[args.command](args)


if __name__ == '__main__':
    main()
