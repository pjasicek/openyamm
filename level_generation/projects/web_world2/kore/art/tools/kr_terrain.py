#!/usr/bin/env python3
"""Kore's terrain grounds (lane T): the offer of ground materials lane O chooses each deck's eight layers from.

  kr_terrain.py derive [ID...]   pack Kore's painted grounds (art/textures, `grounds` in specs.yml: colour master and
                                 depth pass) into assets_source/engine/terrain_materials/<id>/ (the terrain cook's
                                 sources: albedo_height.png, normal_ao_rough.png, 2048 square, edges kept by wrap)
  kr_terrain.py library          art/terrain/library_kore.yml: rows of the derived layers and Kore's dry rows over
                                 stock layers (lane W merges them into the root's engine library)
  kr_terrain.py cook [ID...]     cook the derived layers with output/kore/bin/openyamm_model_texture_cook into
                                 art/terrain/work/cooked/engine/terrain_materials/ (lane W copies them into the root)
  kr_terrain.py write            art/terrain/world.yml (worlds/kore/terrain_materials/world.yml) from GROUNDS, TILES
  kr_terrain.py swatches         output/kore/review/T/terrain_swatches.jpg: each ground's albedo times its tint

Kore stands on MM8's tile table (lane W's world.yml `terrainTileset: mm8`). The game draws no tile art: each tile
family is a ground here, per map where a deck wants its own (`maps`); Studio shows MM8's tile art while painting, so
art/terrain/INDEX.md says which tile to paint for which ground. Every other ground is a weighted layer that lane O's
`materials.py` paints. Plants follow tiles' grounds (`terrain_decorations/plants.yml`), never painted layers.

Grounds start on stock library rows (`assets_dev/engine/terrain_materials/library.yml`), tinted to a target colour;
Kore's own layers (`kr_*` rows, derived from Codex masters by `derive`) replace them from T0-8 on under the same
ground names, so lane O never renames a ground.
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import yaml
from PIL import Image

REPO = Path(__file__).resolve().parents[6]
ART = Path(__file__).resolve().parents[1]
TILE_ART = REPO / 'assets_source/worlds/mm8/terrain_x2'
LIBRARY = REPO / 'assets_dev/engine/terrain_materials/library.yml'
SOURCES = REPO / 'assets_source/engine/terrain_materials'
FACE_SOURCE = ART / 'textures/source/worlds/kore'
COOKER = REPO / 'output/kore/bin/openyamm_model_texture_cook'
COOKED = ART / 'terrain/work/cooked'
KORE_LIBRARY = ART / 'terrain/library_kore.yml'

# Kore's derived layers: painted ground (art/textures specs.yml `grounds`), metres one repeat covers, roughness range
# (low, high over the height), specular (dry: Hesper's V-T lesson, stock rows glinted wet under a low sun).
DERIVED = {
    'kr_clover': {'size_m': 2.0, 'rough': (0.75, 0.95), 'specular': 0.08},
    'kr_flagstone': {'size_m': 2.6, 'rough': (0.6, 0.85), 'specular': 0.15},
    'kr_stubble': {'size_m': 2.2, 'rough': (0.8, 0.95), 'specular': 0.06},
    'kr_leaflitter': {'size_m': 2.2, 'rough': (0.75, 0.95), 'specular': 0.08},
    # Wave 1 (2026-12-05): Firstleaf's moss, frost grass and petal carpet; the Rind's ice, snow crust and hull plate.
    'kr_moss': {'size_m': 2.2, 'rough': (0.85, 0.98), 'specular': 0.06},
    'kr_frost': {'size_m': 2.0, 'rough': (0.6, 0.85), 'specular': 0.12},
    'kr_petalfall': {'size_m': 2.2, 'rough': (0.75, 0.95), 'specular': 0.08},
    'kr_rindice': {'size_m': 4.0, 'rough': (0.25, 0.5), 'specular': 0.35},
    'kr_crust': {'size_m': 3.0, 'rough': (0.6, 0.85), 'specular': 0.1},
    'kr_hullplate': {'size_m': 4.0, 'rough': (0.5, 0.8), 'specular': 0.15},
    # Wave 2 (2026-12-05): Lastleaf's ploughed earth and compost (matte, no sheen under the low sun: V-T's lesson).
    'kr_furrow': {'size_m': 2.4, 'rough': (0.85, 0.98), 'specular': 0.05},
    'kr_compost': {'size_m': 2.2, 'rough': (0.85, 0.98), 'specular': 0.05},
}
# While the package root lacks a Kore row's library entry or its cooked layer (lane W's build installs both from
# deliveries.yml), `write` falls back to the stock row and this target colour, so the game never meets a ground it
# cannot load (2026-12-05: kr_p1.odm was refused for kr_clover's missing layer).
FALLBACK = {
    'kr_clover': ('grass_patchy', (74, 116, 56)),
    'kr_flagstone': ('road_flagstone', (158, 150, 134)),
    'kr_stubble': ('grass_patchy', (172, 144, 84)),
    'kr_leaflitter': ('soil_stony', (146, 82, 46)),
    'kr_moss': ('grass_patchy', (66, 92, 46)),
    'kr_frost': ('snow', (206, 214, 220)),
    'kr_petalfall': ('sand_flat', (176, 142, 148)),
    'kr_rindice': ('ice', (168, 204, 220)),
    'kr_crust': ('snow', (218, 226, 232)),
    'kr_hullplate': ('road_flagstone', (198, 192, 178)),
    'kr_furrow': ('soil', (90, 68, 50)),
    'kr_compost': ('soil', (66, 52, 38)),
    'kr_pebbles_dry': ('road_pebbles', None),
    'kr_cliff_dry': ('rock_cliff', None),
    'kr_soilstony_dry': ('soil_stony', None),
}
ROOT_PACKAGE = REPO / 'output/kore/root'
# Kore's rows over a stock row's layers with their own gloss (no copies: the layers stay the stock row's).
DRY = {
    'kr_pebbles_dry': ('road_pebbles', 0.12),
    'kr_cliff_dry': ('rock_cliff', 0.2),
    'kr_soilstony_dry': ('soil_stony', 0.08),
}

# Ground: (library row, reference, target display colour, repeat, extra keys, where). The target is the albedo mean
# the ground should show (tools/terrain_materials.py tints by the reference's mean over the row's mean, times
# tint_scale, so tint_scale = target / the reference's mean). The reference is:
#   a tile      the family the ground is painted with (two grounds of one transition tile must differ in colour,
#               or `weights` refuses the tile); painted-only grounds take the dirt tile and an absolute tint
#   sample:<p>  no reference tile: its colour is sampled from the transition tiles <p>* (as MM7's road)
#   variant     a variant patch under its parent's tint (tint_scale relative, as MM7's grass_patches)
# Variants' targets are relative scales, not colours.
GROUNDS = {
    # Firstleaf (inventory B).
    # Brighter, warmer lawns (2026-12-05, kr_p1 round 3: the clover ground drew [66, 76, 48] against the painting's
    # sunlit lawn [126, 129, 46] of first_v2, so its plant cards stood out as pale dashes): meadow (98, 126, 58) ->
    # (124, 138, 54), clover its row's own (83, 94, 50) -> (128, 136, 54).
    # Firstleaf round 1 (2026-12-05, lane T stint 7): with the petals' clouds taken off (baked sun x2.07, sky x1.23,
    # output/kore/T/g1first/clear4/) the lawns drew [113, 125, 63] against first_v2's [140, 141, 53] and first_v12's
    # [126, 137, 48]: warmer and a little brighter, meadow and clover (124/128, 138/136, 54) -> (148, 150, 48).
    'meadow': ('grass_meadow', 'grastyl', (148, 150, 48), 380,
               {'meadow': 1.0, 'variant': 'meadow_patchy', 'variant_amount': 0.25, 'height_contrast': 0.45,
                'macro_brightness': 0.14, 'macro_tint': [1.06, 1.04, 0.88], 'cavity': 0.3, 'cliff_from': 'loam'},
               'flower meadow, orchard grass'),
    'meadow_patchy': ('grass_patchy', 'variant', (0.7, 0.74, 0.62), 640, {'meadow': 0.8, 'height_contrast': 0.25,
                                                                 'cavity': 0.35}, 'the meadow\'s variant patches'),
    'clover': ('kr_clover', 'rktyl', (148, 150, 48), 420, {'meadow': 0.9, 'height_contrast': 0.3,
                                                              'cavity': 0.3, 'cliff_from': 'loam'},
               'clover lawn (Kore kr_clover from T0-8)'),
    'moss': ('kr_moss', 'rctyl', None, 520, {'height_contrast': 0.4, 'macro_brightness': 0.15,
                                                 'cavity': 0.45, 'cliff_from': 'loam'},
             'moss, root ground (Kore kr_moss, wave 1)'),
    # Firstleaf round 1: the Nursery Rows' loam drew [67, 53, 40] (clouds off) against first_v3's [82, 67, 51]: a fifth
    # lighter, (100, 80, 60) -> (120, 100, 74).
    'loam': ('soil', 'dirttyl', (120, 100, 74), 520, {'variant': 'loam_stony', 'variant_amount': 0.1,
                                                     'height_contrast': 0.4, 'macro_brightness': 0.16,
                                                     'cavity': 0.6, 'normal_strength': 1.5},
             'loam, planted rows, mud banks; the slope layer\'s ground and the shore'),
    'loam_stony': ('kr_soilstony_dry', 'variant', (0.57, 0.5, 0.48), 640, {'height_contrast': 0.5, 'cavity': 0.8,
                                                          'normal_strength': 1.8}, 'the loam\'s stony variant'),
    'gravel': ('kr_pebbles_dry', 'gstyl', (150, 144, 128), 640, {'edge_softness': 24, 'fringe': 0.15,
                                                           'height_contrast': 0.6, 'cavity': 1.0,
                                                           'normal_strength': 2.0, 'cliff_from': 'loam'},
               'river gravel, gravel walks'),
    # Warmer and brighter (2026-12-05, kr_p1 round 6: the terrace drew [117, 115, 108] against first_v1's sunlit
    # flagstones [167, 148, 127]): the row's own (134, 125, 110) -> (172, 152, 124).
    'flagstones': ('kr_flagstone', 'gdtyl', (172, 152, 124), 768, {'edge_softness': 24, 'fringe': 0.1,
                                                                 'height_contrast': 0.55, 'cavity': 0.9,
                                                                 'normal_strength': 1.8, 'cliff_from': 'loam'},
                   'alloy flagstones, flagstones, tiled plinths (Kore kr_flagstone from T0-8)'),
    'petals': ('kr_petalfall', 'plntyl', None, 520, {'height_contrast': 0.3, 'macro_brightness': 0.12,
                                                       'cavity': 0.3, 'cliff_from': 'loam'},
               'petal carpet under the orchards (Kore kr_petalfall, wave 1)'),
    # Firstleaf round 1: the frost circle drew [163, 172, 182] (clouds off; [138, 146, 155] under them) against
    # first_v12's hoar frost [187, 191, 202]: the row's own (184, 188, 192) -> fresh hoar frost; previewed at
    # (230, 234, 242) it drew [197, 207, 221] (clouds off), a little bright and blue under the sky's fill: (222, 220, 222).
    'frost': ('kr_frost', 'voltyl', (222, 220, 222), 640, {'height_contrast': 0.3, 'macro_brightness': 0.06,
                                                     'macro_tint': [0.96, 0.98, 1.04], 'cavity': 0.15,
                                                     'normal_strength': 1.3, 'cliff_from': 'loam'},
              'frost grass, snow round the Fall'),
    # Lastleaf.
    'stubble': ('kr_stubble', 'rktyl', None, 520, {'meadow': 0.4, 'height_contrast': 0.3,
                                                              'cavity': 0.35, 'cliff_from': 'compost'},
                'standing grain\'s ground, stubble in the swath (Kore kr_stubble from T0-8)'),
    # kr_p1's grain on dirt (lane O): stubble's look on the dirt family. The weight tool splits transition tiles by
    # each ground's world-level colour, and stubble is rock-coloured for Lastleaf, so the dirt carries its own name.
    'field': ('kr_stubble', 'dirttyl', None, 520, {'meadow': 0.4, 'height_contrast': 0.3, 'cavity': 0.35,
                                                     'cliff_from': 'loam'}, 'the grain field\'s ground on dirt (kr_p1)'),
    'furrow': ('kr_furrow', 'dirttyl', None, 600, {'height_contrast': 0.5, 'cavity': 0.7,
                                                     'normal_strength': 1.6, 'cliff_from': 'compost'},
               'ploughed earth (Kore kr_furrow, wave 2)'),
    'litter': ('kr_leaflitter', 'plntyl', None, 560, {'height_contrast': 0.45, 'cavity': 0.6,
                                                       'cliff_from': 'compost'},
               'red and gold leaf litter (Kore kr_leaflitter later)'),
    'dry_grass': ('grass_patchy', 'grastyl', (140, 128, 72), 640, {'meadow': 0.6, 'height_contrast': 0.25,
                                                                   'cavity': 0.35, 'cliff_from': 'compost'},
                  'orchard grass, dry'),
    'mud': ('soil', 'rctyl', (76, 62, 48), 560, {'height_contrast': 0.35, 'cavity': 0.5, 'cliff_from': 'compost'},
            'the paddies\' bed, mud, dikes; Lastleaf\'s shore'),
    'compost': ('kr_compost', 'voltyl', None, 560, {'height_contrast': 0.45, 'cavity': 0.6},
                'compost; Lastleaf\'s slope ground (Kore kr_compost, wave 2)'),
    'seed_drift': ('sand_flat', 'plsatyl', (192, 158, 92), 520, {'height_contrast': 0.3, 'cavity': 0.3,
                                                           'cliff_from': 'compost'}, 'seed drifts'),
    # The Rind (lane D's ground drawn as terrain on kr_rind.blv). Four distinct reference tiles, so any two of them
    # can share a transition (the weight tool splits a tile by its grounds' reference colours).
    'ice': ('kr_rindice', 'gdtyl', None, 900, {'height_contrast': 0.3, 'cavity': 0.2}, 'blue ice (Kore kr_rindice)'),
    'snow_crust': ('kr_crust', 'rktyl', None, 640, {'height_contrast': 0.35, 'cavity': 0.2,
                                                       'normal_strength': 1.4}, 'wind-carved snow crust'),
    'hull_plate': ('kr_hullplate', 'plsatyl', None, 1024, {'height_contrast': 0.4, 'cavity': 0.7,
                                                         'normal_strength': 1.4},
                   'bare bone-white alloy plate (Kore kr_hullplate)'),
    'heated_track': ('kr_hullplate', 'gstyl', (112, 110, 106), 1024, {'height_contrast': 0.4, 'cavity': 0.7,
                                                                      'normal_strength': 1.4},
                     'the heated track: the same plate, darker and free of ice (Kore kr_hullplate, dark shade)'),
    # Shared.
    'cliff': ('kr_cliff_dry', 'dirttyl', (118, 108, 96), 640, {'height_contrast': 0.5, 'macro_brightness': 0.15,
                                                             'cavity': 0.4, 'normal_strength': 1.3},
              'steep slopes (automatic)'),
    'sand': ('sand_ripples', 'dirttyl', (150, 132, 104), 520, {'height_contrast': 0.3, 'macro_brightness': 0.12,
                                                               'cavity': 0.35, 'normal_strength': 1.2},
             'beaches and beds under shallow water'),
}

# Firstleaf's reading of MM8's families: the default for every Kore map (Lastleaf has its own below). Each family
# with a transition to dirt is a land set a map may carry (grass grdrt*, rock rk*, volcanic vol*, red rock rc*).
TILES = [
    {'match': ['wtrtyl', 'hdwtr*'], 'water': True},
    # Kore paints no lava or oil; rules so that a stray brush never stops the weight tool.
    {'match': ['lavtyl', 'tartyl', 'hdlav*', 'hwoil*'], 'water': True, 'shore': False},
    {'match': ['lv*'], 'material': 'loam', 'shore': False},
    {'match': ['grastyl', 'grastyl2'], 'material': 'meadow'},
    {'match': ['dirttyl', 'dirt1', 'dirt2'], 'material': 'loam'},
    {'match': ['rktyl', 'rktylx'], 'material': 'clover'},
    {'match': ['voltyl', 'voltylx'], 'material': 'frost'},
    {'match': ['rctyl', 'rctylx'], 'material': 'moss'},
    {'match': ['gstyl', 'gstylx'], 'material': 'gravel'},
    {'match': ['gdtyl'], 'material': 'flagstones'},
    {'match': ['plntyl'], 'material': 'petals'},
    {'match': ['plsatyl', 'plsatylx'], 'material': 'gravel'},
    {'match': ['grdrt*'], 'materials': ['meadow', 'loam']},
    # Lane O's look note (2026-12-05): Studio lays a dirt line between the two land kinds (rock tiles' rk* ring, then
    # the grass tiles' grdrt* ring), so a clover lawn sat in a brown band; the rock transitions' dirt part is meadow.
    {'match': ['rk*'], 'materials': ['clover', 'meadow']},
    {'match': ['vol*'], 'materials': ['frost', 'loam']},
    {'match': ['rc*'], 'materials': ['moss', 'loam']},
    {'match': ['gs*'], 'materials': ['gravel', 'flagstones']},
    {'match': ['plsa*'], 'materials': ['gravel', 'petals']},
    {'match': ['plrd*'], 'materials': ['flagstones', 'petals']},
    {'match': ['gdrd*'], 'materials': ['flagstones', 'gravel'], 'shape_from': ['gdrd', 'drsr']},
    {'match': ['drsr*', 'rd*'], 'materials': ['flagstones', 'loam']},
    {'match': ['wtrdr*'], 'material': 'loam'},
    {'match': ['tr*', 'wa*'], 'material': 'loam'},
]

# Lane O's choice per deck (O_STATE.md "Ground and plants", 2026-12-05): which family carries which ground, the
# slope and shore grounds, and a ground's own reference tile where it moves to another family (two grounds of one
# transition tile must differ in colour). Firstleaf is the defaults' reading.
def dirt_rules(ground, partners):
    return ([{'match': ['dirttyl', 'dirt1', 'dirt2'], 'material': ground},
             {'match': ['wtrdr*'], 'material': ground}, {'match': ['tr*', 'wa*'], 'material': ground}]
            + [{'match': [pattern], 'materials': [over, ground]} for pattern, over in partners])


MAPS = {
    # The proof field: meadow on grass, clover on rock, grain's stubble on dirt (lane O's density mask).
    # The clover lawns' rock transitions take meadow for their dirt part (lane O's look note: no brown band).
    'kr_p1.odm': {'tiles': [{'match': ['rk*'], 'materials': ['clover', 'meadow']}]
                  + dirt_rules('field', [('grdrt*', 'meadow'), ('drsr*', 'flagstones'), ('rd*', 'flagstones'),
                                         ('gs*', 'gravel')]),
                  'refs': {}, 'slope': 'loam', 'shore': 'loam'},
    # K-35 (2026-12-05): the spare dirt tile dirt2 (direct tile id 4) is the frost ground, on Firstleaf only (lane O
    # paints the Fall's circle with it).
    'kr_firstleaf.odm': {'tiles': [{'match': ['dirt2'], 'material': 'frost'}], 'refs': {}, 'slope': 'loam',
                         'shore': 'loam'},
    # Lastleaf: rock is stubble (grain by the mask), grass dry orchard grass, dirt the furrow (short stubble).
    'kr_lastleaf.odm': {'tiles': [{'match': ['grastyl', 'grastyl2'], 'material': 'dry_grass'},
                                  {'match': ['rktyl', 'rktylx'], 'material': 'stubble'},
                                  {'match': ['plsatyl', 'plsatylx'], 'material': 'seed_drift'},
                                  {'match': ['plntyl'], 'material': 'litter'},
                                  {'match': ['voltyl', 'voltylx'], 'material': 'compost'},
                                  {'match': ['rctyl', 'rctylx'], 'material': 'mud'},
                                  {'match': ['vol*'], 'materials': ['compost', 'furrow']},
                                  {'match': ['rc*'], 'materials': ['mud', 'furrow']},
                                  {'match': ['plsa*'], 'materials': ['seed_drift', 'litter']},
                                  {'match': ['plrd*'], 'materials': ['flagstones', 'litter']}]
                                 + dirt_rules('furrow', [('grdrt*', 'dry_grass'), ('rk*', 'stubble'),
                                                         ('drsr*', 'flagstones'), ('rd*', 'flagstones')]),
                        'refs': {}, 'slope': 'compost', 'shore': 'mud'},
}


def tile_mean(name):
    pixels = np.asarray(Image.open(TILE_ART / f'{name}.png').convert('RGBA'), float) / 255.0
    opaque = pixels[..., 3] > 0.5
    return pixels[..., :3][opaque].mean(axis=0)


def sampled_mean(prefix, against):
    """A ground drawn only in transition tiles: the quarter of their pixels least like `against` (the tool's way)."""
    pixels = []
    for path in sorted(TILE_ART.glob(f'{prefix}*.png')):
        image = np.asarray(Image.open(path).convert('RGBA'), float) / 255.0
        pixels.append(image[..., :3][image[..., 3] > 0.5])
    rgb = np.concatenate(pixels)
    distance = np.linalg.norm(rgb - against, axis=1)
    return rgb[distance > np.percentile(distance, 75)].mean(axis=0)


def wrap_resize(image, size):
    """Resize a repeating texture so its edges stay continuous: resize three repeats each way, keep the middle
    (a plain resize clamps at the border and leaves a seam at every terrain repeat: Hesper's V-T lesson)."""
    w, h = image.size
    big = Image.new(image.mode, (w * 3, h * 3))
    for i in range(3):
        for j in range(3):
            big.paste(image, (i * w, j * h))
    big = big.resize((size * 3, size * 3), Image.Resampling.BICUBIC)
    return big.crop((size, size, size * 2, size * 2))


def cmd_derive(args):
    from scipy import ndimage
    for name in args.ids or list(DERIVED):
        low, high = DERIVED[name]['rough']
        base = np.asarray(Image.open(FACE_SOURCE / f'textures_x4/{name}.png').convert('RGB'), np.float32) / 255
        height = np.asarray(Image.open(FACE_SOURCE / f'surface_materials/{name}_h.png'), np.float32) / 65535
        height = ndimage.gaussian_filter(height, 0.8, mode='wrap')
        dx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * 2.4
        dy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * 2.4
        length = np.sqrt(1 + dx * dx + dy * dy)
        cavity = np.clip(ndimage.gaussian_filter(height, 6, mode='wrap') - height, 0, 0.6)
        detail = np.dstack([0.5 - 0.5 * dx / length, 0.5 + 0.5 * dy / length, 1 - 0.8 * cavity,
                            low + (high - low) * (1 - height)])
        out = SOURCES / name
        out.mkdir(parents=True, exist_ok=True)
        for layer, data in (('albedo_height', np.dstack([base, height])), ('normal_ao_rough', detail)):
            pixels = Image.fromarray(np.uint8(np.clip(data, 0, 1) * 255 + 0.5))
            wrap_resize(pixels, 2048).save(out / f'{layer}.png')
        print('derived', name, '->', out)


def cmd_library(_args):
    stock = yaml.safe_load(LIBRARY.read_text())['materials']
    rows = {}
    for name, entry in DERIVED.items():
        source = SOURCES / name / 'albedo_height.png'
        if not source.exists():
            continue
        mean = (np.asarray(Image.open(source).convert('RGB'), float) / 255).reshape(-1, 3).mean(0)
        rows[name] = {'albedo_height': f'{name}/albedo_height.oytex', 'normal_ao_rough': f'{name}/normal_ao_rough.oytex',
                      'mean_color': [round(float(v), 4) for v in mean], 'physical_size_m': entry['size_m'],
                      'license': 'OpenYAMM original',
                      'origin': f'Kore art/textures/finished/{name}.png (Codex painting, lane T)',
                      'specular': entry['specular'], 'wet_sheen': 0}
    for name, (row, specular) in DRY.items():
        base = stock[row]
        rows[name] = {'albedo_height': base['albedo_height'], 'normal_ao_rough': base['normal_ao_rough'],
                      'mean_color': base['mean_color'], 'physical_size_m': base['physical_size_m'],
                      'license': base.get('license', 'CC0 1.0'),
                      'origin': f"{base.get('origin', row)} (the stock {row} layer, Kore gloss)",
                      'specular': specular, 'wet_sheen': 0}
    KORE_LIBRARY.write_text('# Library rows of Kore\'s own terrain materials, written by art/tools/kr_terrain.py '
                            'library:\n# do not edit by hand. Lane W merges them into the root\'s engine/terrain_'
                            'materials/library.yml (deliveries.yml engine_rows); cooked layers in art/terrain/work/'
                            'cooked.\nversion: 1\n' + yaml.safe_dump({'materials': rows}, sort_keys=False))
    print('wrote', KORE_LIBRARY, len(rows), 'rows')


def cmd_cook(args):
    import hashlib
    import subprocess
    import tempfile
    sys.path.insert(0, str(REPO / 'tools'))
    import terrain_materials as tm
    if not COOKER.is_file():
        sys.exit(f'no published cooker {COOKER}')
    jobs = []
    for name in args.ids or [n for n in DERIVED if (SOURCES / n / 'albedo_height.png').exists()]:
        for layer, semantic, linear in (('albedo_height', 'srgb', 0), ('normal_ao_rough', 'linear', 1)):
            source = SOURCES / name / f'{layer}.png'
            target = COOKED / 'engine/terrain_materials' / name / f'{layer}.oytex'
            target.parent.mkdir(parents=True, exist_ok=True)
            digest = hashlib.sha256(source.read_bytes()).hexdigest()[:16]
            jobs.append('\t'.join(map(str, (source, target, tm.CODEC['desktop'], semantic, 0, 1,
                                             tm.MAX_SIZE['desktop'], linear, digest, 'terrain_material'))))
    with tempfile.NamedTemporaryFile('w', suffix='.tsv', delete=False) as handle:
        handle.write('\n'.join(jobs) + '\n')
    subprocess.run([str(COOKER), handle.name], check=True)
    Path(handle.name).unlink()
    print('cooked', len(jobs), 'terrain layers into', COOKED)


def row_installed(row, root):
    """A library row the game can load from `root`: its entry in the root's engine library and both its layers."""
    library_path = root / 'engine/terrain_materials/library.yml'
    if not library_path.exists():
        return False
    entry = (yaml.safe_load(library_path.read_text()).get('materials') or {}).get(row)
    if not entry:
        return False
    return all((root / 'engine/terrain_materials' / entry[layer]).exists()
               for layer in ('albedo_height', 'normal_ao_rough'))


def map_entries(materials):
    """Each deck's tile rules, slope, shore, and its grounds' own reference tile and tint where they moved."""
    out = {}
    for stem, entry in MAPS.items():
        item = {}
        if entry['tiles']:
            item['tiles'] = entry['tiles']
        for ground, tile in entry['refs'].items():
            # The same colour from another family's tile: the scale follows the new reference.
            old = materials[ground]
            colour = tile_mean(old['reference_tile']) * np.array(old['tint_scale'])
            item[ground] = {'reference_tile': tile,
                            'tint_scale': [round(float(v), 3) for v in np.clip(colour / tile_mean(tile), 0.05, 4.0)]}
        item['slope'] = {'material': entry['slope']}
        item['shore'] = {'material': entry['shore']}
        out[stem] = item
    return out


def cmd_write(args):
    library = yaml.safe_load(LIBRARY.read_text())['materials']
    if KORE_LIBRARY.exists():
        library.update(yaml.safe_load(KORE_LIBRARY.read_text())['materials'])
    root = Path(args.root).resolve()
    fallbacks = []
    materials = {}
    for name, (row, reference, target, repeat, extra, _where) in GROUNDS.items():
        if row in FALLBACK and not row_installed(row, root):
            fallbacks.append(f'{name}: {row} -> {FALLBACK[row][0]}')
            row, stock_target = FALLBACK[row]
            target = target if target else stock_target
        if row not in library:
            sys.exit(f'{name}: library row {row} is in neither {LIBRARY} nor {KORE_LIBRARY}')
        entry = {'library': row}
        if reference == 'variant':
            entry['tint_scale'] = list(target)
        else:
            # No target: a painted Kore layer keeps its own colour (tint 1: the target is the row's own mean).
            goal = np.array(target, float) / 255.0 if target else np.array(library[row]['mean_color'], float)
            if reference.startswith('sample:'):
                base = sampled_mean(reference.split(':')[1], tile_mean('dirttyl'))
            else:
                entry['reference_tile'] = reference
                base = tile_mean(reference)
            # Up to 8: a white ground over a dark reference tile needs more than 4 (2026-12-05: the snow crust on
            # dirttyl was clipped to gold, frost on voltyl drawn a sixth too dark).
            entry['tint_scale'] = [round(float(v), 3) for v in np.clip(goal / np.maximum(base, 1e-3), 0.05, 8.0)]
        entry['repeat'] = repeat
        entry.update(extra)
        materials[name] = entry
    world = {
        'version': 1,
        'tile_table': 'terrain_tile_data.txt',
        'tile_art_world': 'mm8',
        'continuous_bank_projection': True,
        'edge_softness': 110,
        'fringe': {'strength': 1.6, 'scale': 2048},
        'meadow': {'dry': [1.16, 1.06, 0.7], 'lush': [0.82, 0.96, 0.84]},
        'materials': materials,
        'shore': {'material': 'sand', 'beach_width': 120, 'beach_slope': 0.3, 'seabed_slope': 0.4,
                  'seabed_depth': 96, 'opaque_depth': 72, 'detail_depth': 24, 'range': 1024},
        'tiles': TILES,
        'slope': {'material': 'cliff', 'start': 0.36, 'end': 0.56},
        'maps': map_entries(materials),
    }
    header = ('# Kore terrain grounds, written by level_generation/projects/web_world2/kore/art/tools/kr_terrain.py '
              'write:\n# do not edit by hand. Installs as worlds/kore/terrain_materials/world.yml (lane W\'s build). '
              'The world\n# stands on MM8\'s tile table (world.yml terrainTileset: mm8); the game draws no '
              'tile art.\n# The grounds are an offer: lane O chooses each deck\'s eight layers (plan 10.12) and '
              'writes its choice\n# per map in art/terrain/INDEX.md; the rules below are the defaults (Firstleaf\'s '
              'reading) and Lastleaf\'s.\n')
    out = Path(args.out).resolve() if args.out else ART / 'terrain/world.yml'
    out.parent.mkdir(parents=True, exist_ok=True)
    text = header + yaml.safe_dump(world, sort_keys=False, default_flow_style=None, width=118)
    temporary = out.with_suffix('.tmp')
    temporary.write_text(text)
    temporary.replace(out)
    print('wrote', out, f'({len(materials)} grounds)')
    for line in fallbacks:
        print('  stock row until the root has the Kore row:', line)


def cmd_swatches(_args):
    from PIL import ImageDraw
    world = yaml.safe_load((ART / 'terrain/world.yml').read_text())
    library = yaml.safe_load(LIBRARY.read_text())['materials']
    if KORE_LIBRARY.exists():
        library.update(yaml.safe_load(KORE_LIBRARY.read_text())['materials'])
    cell = 120
    names = list(world['materials'])
    sheet = Image.new('RGB', (cell * 6, (len(names) + 5) // 6 * (cell + 18)), (32, 32, 32))
    draw = ImageDraw.Draw(sheet)
    for index, name in enumerate(names):
        entry = world['materials'][name]
        reference = GROUNDS[name][1]
        if reference == 'variant':
            parent = next(n for n, e in world['materials'].items() if e.get('variant') == name)
            pentry = world['materials'][parent]
            mean = np.array(library[entry['library']]['mean_color'])
            colour = mean * tile_mean(pentry['reference_tile']) / np.array(library[pentry['library']]['mean_color'])
            colour = colour * np.array(entry['tint_scale'])
        elif reference.startswith('sample:'):
            colour = sampled_mean(reference.split(':')[1], tile_mean('dirttyl')) * np.array(entry['tint_scale'])
        else:
            colour = tile_mean(entry['reference_tile']) * np.array(entry['tint_scale'])
        rgb = tuple(int(v) for v in np.clip(colour * 255, 0, 255))
        x, y = (index % 6) * cell, (index // 6) * (cell + 18)
        draw.rectangle([x + 4, y + 4, x + cell - 4, y + cell - 4], fill=rgb)
        draw.text((x + 6, y + cell - 2), f'{name} ({entry["library"]})'[:22], fill=(230, 230, 230))
        _ = library
    out = REPO / 'output/kore/review/T/terrain_swatches.jpg'
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, quality=90)
    print('sheet', out)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('derive').add_argument('ids', nargs='*')
    sub.add_parser('library')
    sub.add_parser('cook').add_argument('ids', nargs='*')
    write = sub.add_parser('write')
    write.add_argument('--root', default=str(ROOT_PACKAGE),
                       help='the package root whose engine library and layers decide Kore rows or stock fallbacks')
    write.add_argument('--out', default='', help='write here instead of art/terrain/world.yml (a test root)')
    sub.add_parser('swatches')
    args = parser.parse_args()
    {'derive': cmd_derive, 'library': cmd_library, 'cook': cmd_cook, 'write': cmd_write,
     'swatches': cmd_swatches}[args.command](args)


if __name__ == '__main__':
    main()
