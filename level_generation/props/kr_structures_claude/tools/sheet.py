#!/usr/bin/env python3
"""Side-by-side review sheet (PLAN.md rule 13): the target painting left, the game's capture right (its middle 1350 by
900, as the map lanes' sheets), a caption under each pair. Writes output/kore/review/P/<name>.jpg.

    python3 tools/sheet.py <name> <painting.png> <capture.png> [<painting> <capture> ...] [--caption "text" ...]
"""
import argparse
import os

from PIL import Image, ImageDraw

OUT = '/home/pjasicek/github/OpenYAMM/output/kore/review/P'
W, H = 900, 600


def fit(path, crop_middle=False):
    im = Image.open(path).convert('RGB')
    if crop_middle and im.size[0] >= 1350 and im.size[1] >= 900:
        x0, y0 = (im.size[0] - 1350) // 2, (im.size[1] - 900) // 2
        im = im.crop((x0, y0, x0 + 1350, y0 + 900))
    im.thumbnail((W, H))
    canvas = Image.new('RGB', (W, H), (20, 20, 20))
    canvas.paste(im, ((W - im.size[0]) // 2, (H - im.size[1]) // 2))
    return canvas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('name')
    ap.add_argument('images', nargs='+')
    ap.add_argument('--caption', action='extend', nargs='+', default=[])
    args = ap.parse_args()
    pairs = list(zip(args.images[0::2], args.images[1::2]))
    sheet = Image.new('RGB', (W * 2, (H + 40) * len(pairs)), (12, 12, 12))
    d = ImageDraw.Draw(sheet)
    for i, (painting, capture) in enumerate(pairs):
        y = i * (H + 40)
        sheet.paste(fit(painting), (0, y))
        sheet.paste(fit(capture, crop_middle=True), (W, y))
        text = args.caption[i] if i < len(args.caption) else f'{os.path.basename(painting)}  |  {os.path.basename(capture)}'
        d.text((10, y + H + 12), text, fill=(230, 230, 230))
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, args.name + '.jpg')
    sheet.save(path, quality=88)
    print(path)


if __name__ == '__main__':
    main()
