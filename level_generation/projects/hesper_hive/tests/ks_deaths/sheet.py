#!/usr/bin/env python3
"""Lane KS: before/after strips of the death tours (run.sh). One block per family: the before row over the after row,
frames alive, then the OFFSETS after the blow, cropped to the middle of the view.

    python3 sheet.py <before_dir> <after_dir> <out_stem>     writes <out_stem>_a.png and <out_stem>_b.png
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).parent))
from make_tours import FAMILIES, OFFSETS

CROP = (400, 140, 880, 560)  # of a 1280x720 capture
SCALE = 0.5


def frames(root, half, label):
    found = sorted((Path(root) / half).glob(f'{label}_*.png'))
    return found


def main(before, after, stem):
    for half in FAMILIES:
        write(before, after, half, f'{stem}_{half}.png')


def write(before, after, only, out):
    w, h = int((CROP[2] - CROP[0]) * SCALE), int((CROP[3] - CROP[1]) * SCALE)
    columns = 1 + len(OFFSETS)
    label_w = 150
    families = [(only, label) for _, label, _ in FAMILIES[only]]
    sheet = Image.new('RGB', (label_w + columns * w, 24 + len(families) * (2 * h + 8)), (20, 20, 20))
    draw = ImageDraw.Draw(sheet)
    for c, text in enumerate(['alive'] + [f'+{o:.2f}s' for o in OFFSETS]):
        draw.text((label_w + c * w + 4, 6), text, fill=(230, 230, 230))
    for r, (half, label) in enumerate(families):
        y0 = 24 + r * (2 * h + 8)
        for k, (root, tag) in enumerate([(before, 'before'), (after, 'after')]):
            y = y0 + k * h
            draw.text((6, y + 6), f'{label}\n{tag}', fill=(255, 200, 120) if k else (180, 200, 255))
            for c, path in enumerate(frames(root, half, label)[:columns]):
                image = Image.open(path).convert('RGB').crop(CROP).resize((w, h))
                sheet.paste(image, (label_w + c * w, y))
    sheet.save(out)
    print(out, sheet.size)


if __name__ == '__main__':
    main(*sys.argv[1:4])
