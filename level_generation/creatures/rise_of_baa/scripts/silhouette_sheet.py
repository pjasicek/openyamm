#!/usr/bin/env python3
"""Rise of Baa (lane L8): the silhouette check before tiering a T family (user, 2026-12-10, after the Imp): Maestro's
standing views of every tier set beside the base model's preview (preview_tiers.py front/side/back/three-quarter
renders), each at the same height, so a family whose shape differs strongly from Maestro's is flagged before any tier
work. Writes <project>/review/silhouette_vs_maestro.png.

    silhouette_sheet.py <project dir> <base preview png> <maestro set> [<maestro set> ...] [--height 260]"""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw

NATIVE = Path(__file__).resolve().parents[1] / 'native'


def fit_height(im, h):
    return im.resize((max(1, round(im.width * h / im.height)), h), Image.LANCZOS)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('project')
    ap.add_argument('preview')
    ap.add_argument('sets', nargs='+')
    ap.add_argument('--height', type=int, default=260)
    ap.add_argument('--out', help='sheet name in review/ (default silhouette_vs_maestro.png), e.g. for an alternative base')
    a = ap.parse_args()
    rows = []
    for s in a.sets:
        im = Image.open(NATIVE / s / 'standing_views.png').convert('RGBA')
        rows.append((f'Maestro {s} standing views', fit_height(im, a.height)))
    prev = Image.open(a.preview).convert('RGBA')
    # preview_tiers.py: the first skin row is the top 1/n of the image; take the first row only (labelled band)
    first = prev.crop((0, 0, prev.width, min(prev.height, round(prev.width * 314 / 1200))))
    rows.append((f'base {Path(a.preview).parent.parent.name}: {Path(a.preview).name} (first skin)',
                 fit_height(first, a.height)))
    w = max(r[1].width for r in rows) + 20
    hgt = sum(r[1].height + 26 for r in rows) + 10
    sheet = Image.new('RGBA', (w, hgt), (0x5a, 0x5d, 0x61, 255))
    d = ImageDraw.Draw(sheet)
    y = 6
    for label, im in rows:
        d.text((10, y), label, fill=(255, 240, 160, 255))
        y += 18
        sheet.alpha_composite(im, (10, y))
        y += im.height + 8
    out = Path(a.project) / 'review' / (a.out or 'silhouette_vs_maestro.png')
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.convert('RGB').save(out)
    print('WROTE', out, sheet.size)


if __name__ == '__main__':
    main()
