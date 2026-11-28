"""Sleeve ends of a piece's doll files on every portrait of the fitting bench, in both right-hand poses.

    python3 scripts/cuffs.py <piece>

The doll's forearms and hands are their own layers (the bench's rhand_open / rhand_hold / lhand, drawn before the
armour), so a sleeve end is where the armour's edge meets a visible pixel of those layers. The user (2026-11-27): a
sleeve drawn as a tube with a dark inside makes the hand come out of a black hole; it must lie over the arm. For each
portrait and pose this stacks the layers as the bench and the game do (cloak, body, right hand, left hand, armour,
fingers in the weapon pose), finds the cuff edge and, within twelve pixels inside it, the near-black blobs that are
more than an outline (they survive a two-pixel opening): a painted opening is such a blob, a dark design's edge shading
is not. A cuff with a blob of 40 pixels or more is flagged. It writes close-ups of every cuff
(three times enlarged, the stacked doll) and cuffs.json to output/hesper_hive/KP/review/cuffs/<piece>/. Boots: the
same at the boot tops against the body layer's legs.
"""
import json
import re
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

import dolls as D
import paperdoll as P

BENCH = P.BENCH
OUT = D.ROOT / 'output/hesper_hive/KP/review/cuffs'
BAND = 12              # physical pixels inside the edge
NEAR_BLACK = 30        # luma below this reads as a hole at the game's scale
HOLE = 40              # physical pixels of near-black blob (after a two-pixel opening) that flag a cuff


def bench_data():
    text = (BENCH / 'bench.js').read_text()
    return json.loads(re.search(r'const D = (\{.*?\});\n', text, re.S).group(1))


def rgba(path):
    return np.asarray(Image.open(path).convert('RGBA'))


def luma(pixels):
    return pixels[..., 0] * 0.299 + pixels[..., 1] * 0.587 + pixels[..., 2] * 0.114


def main():
    name = sys.argv[1]
    piece = P.pieces()[name]
    data = bench_data()
    fitted = P.WORK / name / 'fitted'
    points = D.ENGINE_POINTS[piece['reference']]
    out = OUT / name
    out.mkdir(parents=True, exist_ok=True)
    report = {}
    shots = []
    for doll in data['dolls']:
        t = doll['t']
        if t not in P.SLOT_TYPES[piece['slot']]:
            continue
        for pose in ('weapon', 'empty'):
            file = fitted / f"{name}{P.suffix(piece['slot'], t, pose == 'weapon')}.png"
            art = rgba(file)
            placed = np.zeros((D.HEIGHT, D.WIDTH, 4), np.uint8)
            x, y = points[t][0] * D.SCALE, points[t][1] * D.SCALE
            h, w = art.shape[:2]
            placed[y:y + h, x:x + w] = art[:D.HEIGHT - y, :D.WIDTH - x]
            solid = placed[:, :, 3] >= 128
            piece_luma = float(np.median(luma(placed[solid].astype(float))))
            worst = None
            for index, body in enumerate(doll['bodies']):
                prefix = BENCH / body['prefix']
                hand = rgba(f"{prefix}{'rhand_hold' if pose == 'weapon' else 'rhand_open'}.png")
                limbs = (hand[:, :, 3] > 0) | (rgba(f'{prefix}lhand.png')[:, :, 3] > 0)
                if piece['slot'] == 'Boots':
                    limbs = rgba(f'{prefix}body.png')[:, :, 3] > 0
                visible = limbs & ~solid
                edge = solid & ndimage.binary_dilation(visible, structure=[[0, 1, 0], [1, 1, 1], [0, 1, 0]])
                band = solid & ndimage.binary_dilation(edge, iterations=BAND)
                labels, count = ndimage.label(ndimage.binary_dilation(edge, iterations=6))
                cuffs = []
                for label in range(1, count + 1):
                    region = (labels == label) & band
                    if region.sum() < 30:
                        continue
                    values = luma(placed[region].astype(float))
                    dark = region & (luma(placed.astype(float)) < NEAR_BLACK)
                    dark = ndimage.binary_opening(dark, iterations=2)
                    blobs, blob_count = ndimage.label(dark)
                    sizes = ndimage.sum(dark, blobs, range(1, blob_count + 1)) if blob_count else []
                    ys, xs = np.nonzero(region)
                    cuff = {'box': [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1],
                            'pixels': int(region.sum()), 'median_luma': round(float(np.median(values)), 1),
                            'largest_dark_blob': int(max(sizes, default=0))}
                    cuff['flag'] = cuff['largest_dark_blob'] >= HOLE
                    cuffs.append(cuff)
                entry = {'portrait': body['name'], 'cuffs': cuffs, 'flagged': sum(c['flag'] for c in cuffs)}
                report.setdefault(f't{t}', {}).setdefault(pose, {'piece_median_luma': round(piece_luma, 1),
                                                                 'portraits': []})['portraits'].append(entry)
                darkest = min((c['median_luma'] for c in cuffs), default=999)
                if index == 0:
                    first = (darkest, index, body, cuffs)
                if worst is None or darkest < worst[0]:
                    worst = (darkest, index, body, cuffs)
            for label, (darkest, index, body, cuffs) in (('first', first), ('darkest', worst)):
                if label == 'darkest' and index == first[1]:
                    continue
                shots.append(closeups(name, data, doll, body, pose, placed, cuffs, out, label))
    (out / 'cuffs.json').write_text(json.dumps(report, indent=1) + '\n')
    flagged = sum(entry['flagged'] for poses in report.values() for pose in poses.values()
                  for entry in pose['portraits'])
    print(name, 'cuffs flagged:', flagged, '| close-ups:', len(shots), out)


def closeups(name, data, doll, body, pose, placed, cuffs, out, label):
    """The stacked doll (as the bench draws it) cropped around each cuff, three times enlarged, side by side."""
    prefix = BENCH / body['prefix']
    canvas = Image.open(BENCH / (doll['prefix'] + 'bg.png')).convert('RGBA')
    for layer in ('body', 'rhand_hold' if pose == 'weapon' else 'rhand_open', 'lhand'):
        canvas.alpha_composite(Image.open(f'{prefix}{layer}.png').convert('RGBA'))
    canvas.alpha_composite(Image.fromarray(placed))
    if pose == 'weapon':
        canvas.alpha_composite(Image.open(f'{prefix}fingers.png').convert('RGBA'))
    cells = []
    for cuff in cuffs:
        x0, y0, x1, y1 = cuff['box']
        cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
        crop = canvas.crop((cx - 36, cy - 36, cx + 36, cy + 36)).resize((216, 216), Image.Resampling.NEAREST)
        draw = ImageDraw.Draw(crop)
        draw.text((3, 3), f"luma {cuff['median_luma']:.0f} blob {cuff['largest_dark_blob']}",
                  fill=(255, 80, 80) if cuff['flag'] else (255, 255, 0))
        cells.append(crop)
    if not cells:
        return None
    sheet = Image.new('RGB', (216 * len(cells), 232), (20, 20, 24))
    ImageDraw.Draw(sheet).text((3, 2), f"t{doll['t']} {pose} {body['name']} ({label})", fill='white')
    for index, cell in enumerate(cells):
        sheet.paste(cell.convert('RGB'), (216 * index, 16))
    path = out / f"t{doll['t']}_{pose}_{label}.jpg"
    sheet.save(path, quality=90)
    return path


if __name__ == '__main__':
    main()
