#!/usr/bin/env python3
"""Kore's ground plants (lane T, T0-6): the plant atlas kr_plants.png, its families and what grows on each ground.

  kr_plants.py gen [SHEET...]     Codex plant sheets on magenta (art/plants/raw/<sheet>_magenta.png), through the
                                  shared slots: clover, grain, frost_stubble
  kr_plants.py atlas              art/plants/kr_plants.png (4 x 4 cells of 256 x 192, plants grounded at row 190) and
                                  output/kore/review/T/plants_review.jpg
  kr_plants.py write              art/plants/families_v2.yml and art/plants/plants.yml

The cells (art/plants/INDEX.md): MM's own where they fit (the meadow atlas plants_v4.png of
level_generation/terrain/meadow: its grass clump cards 0 and 1 keep their numbers, so `clump` and `overhead_fade`
carry over; daisies 15, buttercups 14, flower spikes 10, tall seed grass 12, reeds 4 and 5, fern 11, dry grass 3),
Kore's own painted pairs where nothing fits (clover 2 and 3, frost grass 10, grain 12 and 13, stubble 14). The cut
is process_art.py's (magenta unmixing, split at the middle gap, grounded cells, colour filled under alpha).
"""
import argparse
import subprocess
import sys
from pathlib import Path

import numpy as np
import yaml
from PIL import Image, ImageDraw

REPO = Path(__file__).resolve().parents[6]
ART = Path(__file__).resolve().parents[1]
PLANTS = ART / 'plants'
MEADOW = REPO / 'level_generation/terrain/meadow'
SLOT = REPO / 'level_generation/creatures/claude_shared/codex_slot.sh'
sys.path.insert(0, str(MEADOW))
import process_art as pa  # noqa: E402

CELL = pa.CELL
# Kore cell <- MM plants_v4 cell.
FROM_MM = {0: 0, 1: 1, 4: 15, 5: 14, 6: 10, 7: 12, 8: 4, 9: 5, 11: 11, 15: 3}
# Kore's painted sheets: (left cell, right cell, solid limit for the magenta cut, what to paint).
SHEETS = {
    'clover': (2, 3, -2, 'LEFT: a low, dense clump of clover, small three-leaved leaves on short stems, muted natural '
                         'green with one or two small white clover heads, about as wide as tall. RIGHT: a lower, '
                         'flatter spread of the same clover, wider than tall, no flowers.'),
    'grain': (12, 13, -2, 'LEFT: a tight sheaf of standing ripe grain, many straight golden-ochre stalks with heavy '
                          'bearded wheat ears at the top, three times as tall as wide. RIGHT: the same grain a little '
                          'sparser and leaning slightly, some ears bowed. Warm restrained golds, not yellow paint.'),
    'frost_stubble': (10, 14, 4, 'LEFT: a tuft of frosted grass, thin pale grey-green blades rimed with white hoar '
                                 'frost, about as tall as wide. RIGHT: a patch of short cut grain stubble, hollow '
                                 'golden-ochre stalk ends a hand high in loose rows with a few fallen straws, wider '
                                 'than tall.'),
}
BRIEF = (MEADOW / 'art/BRIEF.md').read_text()


def cmd_gen(args):
    raw = PLANTS / 'raw'
    raw.mkdir(parents=True, exist_ok=True)
    reference = MEADOW / 'plants_v4.png'
    jobs = []
    for sheet in args.sheets or list(SHEETS):
        target = raw / f'{sheet}_magenta.png'
        task = (f'TASK: {SHEETS[sheet][3]}\nSave the image to {target}.\n'
                'The world is Kore, a garden kept by machines: natural, restrained colour (matte gouache), never candy '
                'or neon, no flowers beyond what the task names.')
        prompt = BRIEF + '\n\n' + task
        (raw / f'{sheet}_prompt.txt').write_text(prompt + '\n')
        command = [str(SLOT), 'codex', 'exec', '--json', '-s', 'workspace-write', '-C', str(PLANTS),
                   '--skip-git-repo-check', '--add-dir', str(Path.home() / '.codex/generated_images'),
                   '-i', str(reference)]
        jobs.append((sheet, target, subprocess.Popen(command, stdin=subprocess.PIPE, text=True,
                                                     stdout=open(raw / f'{sheet}.log', 'w'),
                                                     stderr=subprocess.STDOUT)))
        jobs[-1][2].stdin.write(prompt)
        jobs[-1][2].stdin.close()
    for sheet, target, process in jobs:
        process.wait()
        print(sheet, 'ok' if target.exists() else 'FAILED', target)


# Frost grass under hoar frost (2026-12-05, Firstleaf round 1: the painted tuft, mean [170, 162, 150] with pinkish
# stems, drew as brown-grey clumps on the frost where first_v12 paints white frosted grass): saturation to a fifth and
# the light tones lifted toward a cold white, mean luma about 215, the blade structure kept.
RIME_COLOUR = np.array([0.95, 0.98, 1.03])


def rime(cell):
    a = np.asarray(cell.convert('RGBA')).astype(float) / 255.0
    rgb, alpha = a[..., :3], a[..., 3:]
    luma = rgb @ np.array([0.2126, 0.7152, 0.0722])
    grey = np.repeat(luma[..., None], 3, axis=2)
    rgb = grey + (rgb - grey) * 0.2
    opaque = alpha[..., 0] > 0.5
    mean = float(luma[opaque].mean()) if opaque.any() else 0.6
    gain = 0.84 / max(mean, 1e-3)
    rgb = np.clip(1.0 - (1.0 - np.clip(rgb * gain, 0, 1)) * 0.85, 0, 1) * RIME_COLOUR
    out = np.concatenate([np.clip(rgb, 0, 1), alpha], axis=2)
    return Image.fromarray((out * 255 + 0.5).astype(np.uint8), 'RGBA')


def cmd_atlas(_args):
    mm = Image.open(MEADOW / 'plants_v4.png').convert('RGBA')
    cells = {}
    for kore, source in FROM_MM.items():
        x, y = source % 4 * CELL[0], source // 4 * CELL[1]
        cells[kore] = mm.crop((x, y, x + CELL[0], y + CELL[1]))
    for sheet, (left, right, limit, _what) in SHEETS.items():
        path = PLANTS / 'raw' / f'{sheet}_magenta.png'
        if not path.exists():
            print('missing sheet', path, '(cells', left, right, 'left empty)')
            continue
        crops = pa.split(pa.extract(path, limit, green=sheet == 'clover'))
        heights = {12: 1.0, 13: 1.0}   # grain stands tall in its cell; the family's height gives 128 units
        scale = min((CELL[0] - 4) / max(c.width for c in crops), (pa.GROUND - 2) / max(c.height for c in crops))
        cells[left], cells[right] = (pa.cell_of(crop, scale * heights.get(left, 1.0)) for crop in crops)
    if 10 in cells:
        cells[10] = rime(cells[10])
    atlas = Image.new('RGBA', (CELL[0] * 4, CELL[1] * 4))
    review = Image.new('RGB', (CELL[0] * 8, CELL[1] * 4), '#24242a')
    draw = ImageDraw.Draw(review)
    for index, cell in sorted(cells.items()):
        x, y = index % 4 * CELL[0], index // 4 * CELL[1]
        atlas.paste(cell, (x, y))
        for panel, colour in enumerate(['#24242a', '#c9c3b3']):
            back = Image.new('RGBA', CELL, colour)
            back.alpha_composite(cell)
            review.paste(back.convert('RGB'), (panel * CELL[0] * 4 + x, y))
            draw.text((panel * CELL[0] * 4 + x + 4, y + 4), str(index), fill='white')
    PLANTS.mkdir(exist_ok=True)
    atlas.save(PLANTS / 'kr_plants.png')
    out = REPO / 'output/kore/review/T/plants_review.jpg'
    review.save(out, quality=90)
    print('atlas', PLANTS / 'kr_plants.png', 'cells', sorted(cells), 'review', out)


def variant(layer, weight, w=1.0, h=1.0):
    return {'layer': layer, 'weight': weight, 'width_scale': w, 'height_scale': h}


def cmd_write(_args):
    mm7 = yaml.safe_load((REPO / 'assets_dev/worlds/mm7/terrain_decorations/families_v2.yml').read_text())
    # Lane O's look note on kr_p1 round 3 (2026-12-05): the meadow read as scattered clumps and the grain as sparse
    # stalks. The deck's ceiling holds the count (about 7 cards a cell), so the cards grow instead: meadow 120 x 90 ->
    # 165 x 105, clover 110 x 60 -> 150 x 70, grain 70 -> 100 wide; the patch noise evens out (density_variation 0.8
    # -> 0.55) and uncut patches add height (tall_grass_chance 0.08 -> 0.12). The cards drew [144, 152, 82] over a
    # clover ground of [66, 76, 48]: the grounds are brighter now (kr_terrain.py); with them the cards drew a quarter
    # darker than the ground at [0.86, 0.84, 0.6], so they keep about MM7's tints, warmer (meadow [0.93, 0.9, 0.62],
    # clover [0.95, 0.95, 0.72]). Grain stood as single stalks on its field (round 6): 24 candidates of 150-wide sheaves
    # where it grows; kr_p1's field (150 cells) takes them all, Lastleaf's wide fields a third until its budget is
    # measured (wave 3: grain tuned on the real field).
    families = {
        'meadow': {'kind': 'grass', 'candidates': 8, 'width': 165, 'height': 105, 'tint': [0.93, 0.9, 0.62],
                   'variants': [variant(0, 45), variant(1, 40, 1, 0.9), variant(2, 3, 1, 0.9), variant(15, 3, 0.85, 0.85)],
                   'full_footprint': False, 'wind_strength': 2.5,
                   'tall_variants': [variant(7, 3, 1, 1.45), variant(7, 2, 1.0, 1.6)], 'flowers': True},
        'clover': {'kind': 'grass', 'candidates': 8, 'width': 150, 'height': 70, 'tint': [0.95, 0.95, 0.72],
                   'variants': [variant(2, 30), variant(3, 40, 1, 0.9), variant(0, 10, 1, 0.8)],
                   'full_footprint': False, 'wind_strength': 1.5},
        'reeds': {'kind': 'grass', 'candidates': 6, 'width': 120, 'height': 150, 'tint': [0.9, 0.92, 0.82],
                  'variants': [variant(8, 1), variant(9, 1)], 'full_footprint': False, 'wind_strength': 3.0},
        'frost_grass': {'kind': 'grass', 'candidates': 6, 'width': 110, 'height': 70, 'tint': [1.0, 1.0, 1.0],
                        'variants': [variant(10, 1)], 'full_footprint': False, 'wind_strength': 1.0},
        'fern': {'kind': 'grass', 'candidates': 4, 'width': 140, 'height': 110, 'tint': [0.9, 0.92, 0.82],
                 'variants': [variant(11, 1)], 'full_footprint': False, 'wind_strength': 1.5},
        'grain': {'kind': 'grass', 'candidates': 24, 'width': 150, 'height': 128, 'tint': [1.0, 0.97, 0.9],
                  'variants': [variant(12, 1), variant(13, 1)], 'full_footprint': True, 'wind_strength': 3.0},
        'stubble': {'kind': 'grass', 'candidates': 8, 'width': 110, 'height': 40, 'tint': [1.0, 0.97, 0.9],
                    'variants': [variant(14, 1)], 'full_footprint': False, 'wind_strength': 0.5},
        'dry_grass': {'kind': 'grass', 'candidates': 9, 'width': 120, 'height': 85, 'tint': [1.0, 0.95, 0.8],
                      'variants': [variant(15, 3), variant(0, 1, 1, 0.9), variant(1, 1, 1, 0.9)],
                      'full_footprint': False, 'wind_strength': 2.5},
    }
    data = {key: mm7[key] for key in ('version', 'tuft_atlas_grid', 'meadow', 'overhead_fade', 'ground_shade', 'clump',
                                      'bushes', 'verges') if key in mm7}
    data['tuft_texture'] = 'kr_plants.png'
    # Flowers in two restrained mixes (white, yellow) and the River Meads' spikes (cells 4, 5, 6).
    data['flowers'] = {**mm7['flowers'], 'variants': [variant(4, 1, 1, 0.8), variant(5, 1, 1, 0.8), variant(6, 0.4)]}
    data['undergrowth'] = {**mm7['undergrowth'], 'variants': [variant(11, 4, 1, 1.1), variant(7, 1, 1, 1.35)]}
    data['families'] = families
    header = ('# Kore\'s plant families (lane T, written by art/tools/kr_plants.py write; do not edit by hand). Atlas '
              'kr_plants.png:\n# 0-1 short meadow grass (MM\'s clump cards), 2-3 clover, 4-5 white and yellow '
              'flowers, 6 flower spikes, 7 tall\n# seed-head grass, 8-9 reeds, 10 frost grass, 11 fern, 12-13 grain, '
              '14 stubble, 15 dry orchard grass.\n# Global blocks (meadow, clump, bushes, verges, overhead fade) '
              'are MM7\'s.\n')
    (PLANTS / 'families_v2.yml').write_text(header + yaml.safe_dump(data, sort_keys=False, default_flow_style=None,
                                                                    width=118))
    plants = {
        'version': 1,
        'families_file': 'worlds/kore/terrain_decorations/families_v2.yml',
        'mask_size': 64,
        'settings': {'minimum_normal_z': 0.62, 'density_variation': 0.55, 'patch_size': 768,
                     'tall_grass_chance': 0.12, 'tall_grass_scale': 1.5},
        # Cards a cell are about candidates x density: at most about 7.4 between the walls on average keeps a deck
        # under the 115,000 ceiling (P14; New Sorpigal's 60-candidate meadow gave 1.6 M on the 180 grid).
        'materials': {
            'meadow': {'family': 'meadow', 'density': 0.8, 'tint': [0.93, 0.9, 0.62]},
            'clover': {'family': 'clover', 'density': 0.8},
            'frost': {'family': 'frost_grass', 'density': 0.6},
        },
        # Lane O's land sets per deck (O_STATE.md "Ground and plants"); Firstleaf's frost grass on `dirt2` (K-35).
        'maps': {
            'kr_p1.odm': {'materials': {'meadow': {'family': 'meadow', 'density': 0.8, 'tint': [0.93, 0.9, 0.62]},
                                        'clover': {'family': 'clover', 'density': 0.8},
                                        'field': {'family': 'grain', 'density': 1.0}}},
            'kr_firstleaf.odm': {'materials': {'meadow': {'family': 'meadow', 'density': 0.8,
                                                          'tint': [0.93, 0.9, 0.62]},
                                               'clover': {'family': 'clover', 'density': 0.8},
                                               'loam': {'family': 'reeds', 'density': 0.15},
                                               'frost': {'family': 'frost_grass', 'density': 0.6}}},
            'kr_lastleaf.odm': {'materials': {'stubble': {'family': 'grain', 'density': 0.31},
                                              'dry_grass': {'family': 'dry_grass', 'density': 0.8},
                                              'furrow': {'family': 'stubble', 'density': 0.7}}},
        },
    }
    (PLANTS / 'plants.yml').write_text(
        '# Kore\'s ground plants: what grows on each ground of art/terrain/world.yml (lane T, written by\n'
        '# art/tools/kr_plants.py write). tools/terrain_materials.py plants --world kore writes each map\'s decoration\n'
        '# file from it (MEADOW.md "Plants by material"). Per deck as lane O chose: kr_p1 meadow, clover and grain\n'
        '# (on its dirt ground `field`); Firstleaf meadow, clover and sparse reeds on loam (lane O masks the rows and\n'
        '# walks); Lastleaf grain on stubble, dry orchard grass, short stubble on the furrow. Ferns come from the\n'
        '# families\' undergrowth round trees. Painted grounds grow nothing.\n'
        + yaml.safe_dump(plants, sort_keys=False, default_flow_style=None, width=118))
    print('wrote', PLANTS / 'families_v2.yml', PLANTS / 'plants.yml')


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('gen').add_argument('sheets', nargs='*')
    sub.add_parser('atlas')
    sub.add_parser('write')
    args = parser.parse_args()
    {'gen': cmd_gen, 'atlas': cmd_atlas, 'write': cmd_write}[args.command](args)


if __name__ == '__main__':
    main()
