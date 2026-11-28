#!/usr/bin/env python3
"""Look metrics of Hesper captures against the concept paintings (CALIBRATION.md).

Measures what the eye reads first: overall brightness, how much of the frame is in shadow, colour strength, the sky's
hue, lava glow and whether light pools (dark corners against lit areas). Game captures lose the HUD bands (top 8 %,
bottom 20 %) before measuring; concept paintings (any path under concept/) are measured whole.

  look_metrics.py --kind outdoor CAPTURE.png ...           table with pass/fail against the outdoor targets
  look_metrics.py --kind indoor  CAPTURE.png ...
  look_metrics.py --kind outdoor --sheet out.jpg \\
      --pair "Gate Mesa" concept/site/art/o00_arrival.webp output/.../01-gate_mesa.png ...
                                                            plus a sheet: concept left, capture right, numbers under each
"""
import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

# Targets come from the concept paintings, measured the same way (CALIBRATION.md, "Measured gap"), widened because a
# game frame is not a painting. None means "not checked for this kind".
TARGETS = {
    'outdoor': {'mean': (36, 54), 'dark': (40, None), 'sat': (0.42, None), 'sky_red': (1.7, None),
                'pool_min': (None, None), 'pool_std': (None, None)},
    'indoor': {'mean': (26, 46), 'dark': (55, None), 'sat': (0.50, None), 'sky_red': (None, None),
               'pool_min': (None, 24), 'pool_std': (7, None)},
}


def is_concept(path):
    return 'concept' in Path(path).parts


def measure(path):
    image = Image.open(path).convert('RGB')
    w, h = image.size
    if not is_concept(path):
        image = image.crop((0, int(h * 0.08), w, int(h * 0.80)))
    a = np.asarray(image).astype(float)
    luma = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
    top = a[:int(a.shape[0] * 0.25)].reshape(-1, 3).mean(0)
    hi = a.max(-1)
    lo = a.min(-1)
    sat = np.where(hi > 0, (hi - lo) / np.maximum(hi, 1), 0)
    hot = (a[..., 0] > 200) & (a[..., 1] > 60) & (a[..., 1] < 200) & (a[..., 2] < 90)
    small = np.asarray(image.convert('L').resize((16, 9), Image.BILINEAR)).astype(float)
    return {
        'mean': luma.mean(),
        'dark': (luma < 40).mean() * 100,
        'sat': sat.mean(),
        'sky_red': top[0] / max(1.0, max(top[1], top[2])),
        'sky_rgb': top.astype(int).tolist(),
        'hot': hot.mean() * 100,
        'pool_min': small.min(),
        'pool_std': small.std(),
    }


def verdict(m, kind):
    fails = []
    for key, (low, high) in TARGETS[kind].items():
        if low is not None and m[key] < low:
            fails.append(f'{key}<{low}')
        if high is not None and m[key] > high:
            fails.append(f'{key}>{high}')
    return fails


def line(m):
    return (f"mean {m['mean']:5.1f}  dark {m['dark']:4.0f}%  sat {m['sat']:.2f}  sky R/GB {m['sky_red']:.2f} "
            f"{m['sky_rgb']}  hot {m['hot']:4.1f}%  pool min {m['pool_min']:4.0f} std {m['pool_std']:4.1f}")


def sheet(pairs, kind, out):
    picture_height, header_height, footer_height, gutter = 480, 43, 59, 10
    title_font = ImageFont.load_default(size=19)
    text_font = ImageFont.load_default(size=15)
    rows = []
    for label, concept, capture in pairs:
        pictures = []
        for path in (concept, capture):
            with Image.open(path) as image:
                width = round(picture_height * image.width / image.height)
                pictures.append(image.convert('RGB').resize((width, picture_height), Image.Resampling.LANCZOS))
        width = sum(img.width for img in pictures) + gutter
        row = Image.new('RGB', (width, header_height + picture_height + footer_height), '#19161a')
        draw = ImageDraw.Draw(row)
        x = 0
        for i, (img, path) in enumerate(zip(pictures, (concept, capture))):
            m = measure(path)
            title = f'{label} · Painting' if i == 0 else 'OpenYAMM · Native capture'
            draw.text((x + 9, 8), title, fill='#f2daca', font=title_font)
            row.paste(img, (x, header_height))
            y = header_height + picture_height + 5
            draw.text((x + 9, y), f"Mean {m['mean']:.1f}    Below 40    {m['dark']:.0f}%    "
                      f"Saturation {m['sat']:.2f}", font=text_font, fill='#e6dedb')
            if kind == 'outdoor':
                detail = f"Sky red ratio {m['sky_red']:.2f}    Sky RGB {m['sky_rgb']}"
            else:
                detail = f"Darkest cell {m['pool_min']:.0f}    Cell deviation {m['pool_std']:.1f}"
            if i == 1:
                fails = verdict(m, kind)
                detail += '    ' + ('Misses ' + ', '.join(fails) if fails else 'Pass')
            draw.text((x + 9, y + 23), detail, font=text_font, fill='#cab9ab')
            x += img.width + gutter
        rows.append(row)
    page = Image.new('RGB', (max(row.width for row in rows), sum(row.height for row in rows)), '#19161a')
    y = 0
    for row in rows:
        page.paste(row, (0, y))
        y += row.height
    page.save(out, quality=91)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--kind', choices=sorted(TARGETS), required=True)
    parser.add_argument('--pair', nargs=3, action='append', default=[], metavar=('LABEL', 'CONCEPT', 'CAPTURE'))
    parser.add_argument('--sheet', help='write a side-by-side sheet of the --pair entries')
    parser.add_argument('captures', nargs='*')
    args = parser.parse_args()
    failed = 0
    paths = list(args.captures) + [p for pair in args.pair for p in pair[1:]]
    for path in paths:
        m = measure(path)
        fails = [] if is_concept(path) else verdict(m, args.kind)
        failed += bool(fails)
        state = 'concept' if is_concept(path) else ('PASS' if not fails else 'FAIL ' + ' '.join(fails))
        print(f'{Path(path).name[:30]:30s} {line(m)}  {state}')
    if args.sheet and args.pair:
        sheet(args.pair, args.kind, args.sheet)
        print('sheet:', args.sheet)
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
