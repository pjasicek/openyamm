"""G4 masters from the Codex raws (raw/, CODEX_BRIEF.md): crop each to its visible content, scale to 2x of its HUD
size at 1080p (4.5 px per HUD unit), split the three rims, and measure the compass's and the grid's wells so the
mockup places its buttons on them. Writes art/g4/<name>.png and masters.json (sizes, wells, rim hole)."""
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parent
RAW = HERE / 'raw'
PX = 4.5  # px per HUD unit: 2x of 1080p (2.25 px per unit)
# The order pictures installed, by raw file: Attack from round 1, Defend, Stay, Follow and Recall from round 2
# (CODEX_BRIEF_GLYPHS.md), Defend's Aggressive stance from round 3 (CODEX_BRIEF_GLYPH_AGGRESSIVE.md, 2026-12-12), picked
# at the real size in glyph_compare.png (compare_glyphs.py).
GLYPHS = {'attack': 'glyph_attack', 'defend': 'glyphs2/glyph2_defend_b', 'stay': 'glyphs2/glyph2_stay_a',
          'follow': 'glyphs2/glyph2_follow_b', 'recall': 'glyphs2/glyph2_recall_a',
          'aggressive': 'glyphs3/glyph3_aggressive_a'}
GLYPH_PICK_NOTE = ('Picked at 19.4 and 29 units on 1080p and 720p (glyph_compare.png): Defend b (the ivory cross reads on '
                   'the dark well; a\'s dark face sinks into it), Stay a (the anchor; b\'s red banner is a small dark '
                   'mark at 720p), Follow b (the trailing arrow; a\'s paw trail is three blobs at 720p), Recall a (the '
                   'arrow round a point; b reads as a hook). Attack keeps the round 1 claws. Aggressive (round 3) a: '
                   'the Defend shield with three claws bursting from its upper right edge reads as that shield and as '
                   'an attack at 720p; b\'s single blade is a thin sliver there, c\'s claws are too small.')


def load(name):
    return Image.open(RAW / f'{name}.png').convert('RGBA')


def content(im, threshold=8):
    a = np.array(im.getchannel('A'))
    ys, xs = np.nonzero(a > threshold)
    return im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))


def save(im, name, w_units, h_units):
    size = (round(w_units * PX), round(h_units * PX))
    im.resize(size, Image.LANCZOS).save(HERE / f'{name}.png')
    return {'file': f'art/g4/{name}.png', 'units': [w_units, h_units], 'px': list(size)}


def dark_wells(im, min_share=0.002):
    """The dark recessed wells: low luminance, opaque, not touching the border; as fractions of the image."""
    arr = np.array(im).astype(float)
    lum = arr[..., :3] @ [0.299, 0.587, 0.114]
    mask = (lum < 40) & (arr[..., 3] > 200)
    mask = ndimage.binary_opening(mask, iterations=2)
    labels, n = ndimage.label(mask)
    wells = []
    for i in range(1, n + 1):
        ys, xs = np.nonzero(labels == i)
        if len(xs) < min_share * mask.size:
            continue
        if xs.min() == 0 or ys.min() == 0 or xs.max() == im.width - 1 or ys.max() == im.height - 1:
            continue
        bw, bh = xs.max() - xs.min() + 1, ys.max() - ys.min() + 1
        # a well is a compact blob about as wide as tall; the dark stone between the wells is not
        if not 0.8 < bw / bh < 1.25 or len(xs) < 0.6 * bw * bh:
            continue
        wells.append({'cx': round(xs.mean() / im.width, 4), 'cy': round(ys.mean() / im.height, 4),
                      'w': round((xs.max() - xs.min() + 1) / im.width, 4),
                      'h': round((ys.max() - ys.min() + 1) / im.height, 4)})
    return sorted(wells, key=lambda w: (round(w['cy'] * 6), w['cx']))


def split_rims(im):
    """The three rims left to right, each cropped square about its own centre."""
    a = np.array(im.getchannel('A')) > 8
    cols = a.any(axis=0)
    runs, start = [], None
    for x, on in enumerate(cols):
        if on and start is None:
            start = x
        if not on and start is not None:
            runs.append((start, x))
            start = None
    if start is not None:
        runs.append((start, len(cols)))
    runs = [r for r in runs if r[1] - r[0] > 40]
    rims = []
    for x0, x1 in runs[:3]:
        part = im.crop((x0, 0, x1, im.height))
        rims.append(content(part))
    return rims


def rim_hole(rim):
    """The transparent hole's diameter over the rim's outer diameter (along the middle row)."""
    a = np.array(rim.getchannel('A'))
    row = a[a.shape[0] // 2] > 60
    xs = np.nonzero(row)[0]
    mid = len(row) // 2
    inner_left = xs[xs < mid].max()
    inner_right = xs[xs > mid].min()
    return round((inner_right - inner_left) / len(row), 4)


def main():
    out = {'px_per_unit': PX}
    out['panel'] = save(content(load('compartment_panel')), 'panel', 90, 91.2)
    out['pillar'] = save(content(load('divider_pillar')), 'pillar', 10, 91.2)
    compass = content(load('compass_medallion'))
    out['compass'] = save(compass, 'compass', 82, 82)
    out['compass']['wells'] = dark_wells(compass)
    grid = content(load('grid_plate'))
    out['grid'] = save(grid, 'grid', 59, 86)
    out['grid']['wells'] = dark_wells(grid)
    rims = split_rims(load('button_rims'))
    out['rims'] = {}
    for name, rim in zip(('normal', 'lit', 'pressed'), rims):
        side = max(rim.size)
        sq = Image.new('RGBA', (side, side))
        sq.alpha_composite(rim, ((side - rim.width) // 2, (side - rim.height) // 2))
        out['rims'][name] = save(sq, f'rim_{name}', 34, 34)
        out['rims'][name]['hole'] = rim_hole(sq)
    for g, raw in GLYPHS.items():
        im = content(load(raw))
        side = max(im.size)
        sq = Image.new('RGBA', (side, side))
        sq.alpha_composite(im, ((side - im.width) // 2, (side - im.height) // 2))
        out[f'glyph_{g}'] = save(sq, f'glyph_{g}', 28, 28)
    (HERE / 'masters.json').write_text(json.dumps(out, indent=2) + '\n')
    # the Codex workers' own records (raw/runs_<first position>.json), merged in list order
    rounds = []
    for folder, brief, script, items in ((RAW, 'CODEX_BRIEF.md', 'run_codex.sh', 'art.json'),
                                         (RAW / 'glyphs2', 'CODEX_BRIEF_GLYPHS.md', 'run_codex_glyphs.sh', 'glyphs2.json'),
                                         (RAW / 'glyphs3', 'CODEX_BRIEF_GLYPH_AGGRESSIVE.md',
                                          'run_codex_glyph_aggressive.sh', 'glyphs3.json')):
        runs = []
        for f in sorted(folder.glob('runs_*.json'), key=lambda p: int(p.stem.split('_')[1])):
            data = json.loads(f.read_text())
            entries = data if isinstance(data, list) else data.get('runs', data.get('generations', [data]))
            runs.extend({'record': str(f.relative_to(HERE)), **e} for e in entries)
        rounds.append({'brief': brief, 'script': script, 'list': items, 'runs': runs})
    (HERE / 'generation_runs.json').write_text(json.dumps(
        {'tool': 'codex exec (built-in image generation) via level_generation/creatures/claude_shared/codex_slot.sh',
         'rounds': rounds, 'glyphs_installed': {g: f'raw/{r}.png' for g, r in GLYPHS.items()},
         'glyph_pick': GLYPH_PICK_NOTE}, indent=2) + '\n')
    print(json.dumps({'compass': out['compass']['wells'], 'grid': out['grid']['wells'],
                      'holes': {k: v['hole'] for k, v in out['rims'].items()}}))


if __name__ == '__main__':
    main()
