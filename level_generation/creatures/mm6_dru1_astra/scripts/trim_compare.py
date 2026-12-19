"""Round 6 (far trim): v7 and the trimmed version side by side from the same in-game tours. For each kind (lod2, lod3,
after) and shot (close, near, mid), the region around the three druidesses is cropped from both captures, enlarged
with nearest-neighbour sampling for the far shots, and stacked: v7 left, the new version right, one row per shot.
Usage: trim_compare.py <new tag, e.g. v8>"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

INGAME = Path(__file__).resolve().parents[1] / 'review' / 'ingame'
SHOTS = ('01-close', '02-near', '03-mid')


def crop_box(shot):
    """Fixed crops per shot from the tour's camera (the actors stand at fixed spots)."""
    boxes = {'01-close': (240, 370, 1360, 900), '02-near': (470, 340, 1130, 670), '03-mid': (690, 395, 910, 500)}
    return boxes[shot]


def main():
    tag = sys.argv[1]
    for kind in ('lod2', 'lod3', 'after'):
        rows = []
        for shot in SHOTS:
            old = Image.open(INGAME / f'{kind}_v7' / f'{shot}.png').convert('RGB')
            new = Image.open(INGAME / f'{kind}_{tag}' / f'{shot}.png').convert('RGB')
            box = crop_box(shot)
            a, b = old.crop(box), new.crop(box)
            scale = max(1, 900 // a.width)
            a = a.resize((a.width * scale, a.height * scale), Image.NEAREST)
            b = b.resize((b.width * scale, b.height * scale), Image.NEAREST)
            diff = np.abs(np.asarray(a, np.int16) - np.asarray(b, np.int16)).sum(-1)
            row = Image.new('RGB', (a.width * 2 + 12, a.height + 28), (24, 24, 24))
            row.paste(a, (0, 28))
            row.paste(b, (a.width + 12, 28))
            ImageDraw.Draw(row).text((6, 6), f'{kind} {shot}: v7 | {tag}   (pixels changed: '
                                     f'{(diff > 30).mean() * 100:.1f} %)', fill=(235, 235, 235))
            rows.append(row)
        width = max(r.width for r in rows)
        sheet = Image.new('RGB', (width, sum(r.height for r in rows)), (24, 24, 24))
        y = 0
        for r in rows:
            sheet.paste(r, (0, y))
            y += r.height
        out = INGAME / f'cmp_{kind}_v7_{tag}.png'
        sheet.save(out)
        print(out)


if __name__ == '__main__':
    main()
