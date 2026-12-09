#!/usr/bin/env python3
"""Look numbers of Kore's game captures against their intended views (lane T; PLAN.md rule 13, K-34).

Measures what the eye reads first, the way views/make_views.py --measure measured the paintings: mean brightness
(sRGB luma, 0 to 255), the share darker than 40, the share brighter than 215, saturation, and the darkest cell of a
16 x 9 grid (does light pool, or is the frame flat). A painting (any file under views/raw/, art/raw/, art/look/ or
site/) is measured whole; a game capture is first cropped to its middle 1350 by 900 (the views' 3:2 frame out of
1600 by 900; review captures have the HUD off). Each capture is judged twice: against its place's ranges
(art/look/ranges.yml, the look lock's numbers: a floor, not the goal, never met with fog) and against its own
painting (the differences allowed in ranges.yml `pair`).

  look_metrics.py CAPTURE...                         numbers; place from the file name's view id if it has one
  look_metrics.py --place glasshouse CAPTURE...      numbers and pass or fail against a place's ranges
  look_metrics.py --view d04_v1_potting_hall CAPTURE pass or fail against the place and the view's own painting
  look_metrics.py --sheet out.jpg --pair LABEL PAINTING CAPTURE [--pair ...] [--paintover LABEL IMAGE]
                 [--before LABEL NAME CAPTURE]
                                                     the side-by-side sheet: painting, (paint-over,) capture crop,
                                                     the numbers under each; lanes O and D's sheet.py call sheet()

Places: firstleaf, lastleaf, rind, rime_alloy, glasshouse, comb, heartwood, granary, rot, sunworks.
"""
import argparse
import re
import sys
from pathlib import Path

import numpy as np
import yaml
from PIL import Image, ImageDraw, ImageFont

KORE = Path(__file__).resolve().parents[2]
RANGES = KORE / 'art/look/ranges.yml'
VIEWS = KORE / 'views/raw'
FRAME = (1350, 900)
KEYS = ('mean', 'dark', 'bright', 'sat', 'pool_min')
LABELS = {'mean': 'Mean', 'dark': 'Below 40', 'bright': 'Above 215', 'sat': 'Saturation', 'pool_min': 'Darkest cell'}
# A dungeon's tile set, by its number (baseline/world/dungeons.yml `tiles`); the proof maps take their set's.
DUNGEON_PLACE = {1: 'rime_alloy', 2: 'rime_alloy', 3: 'rime_alloy', 4: 'glasshouse', 5: 'comb', 6: 'heartwood',
                 7: 'glasshouse', 8: 'granary', 9: 'glasshouse', 10: 'rot', 11: 'granary', 12: 'granary',
                 13: 'sunworks', 14: 'sunworks'}


def is_painting(path):
    parts = Path(path).resolve().parts
    return any(p in parts for p in ('raw', 'look', 'site')) and 'output' not in parts


def crop_frame(image):
    """A capture's middle 1350 x 900 (scaled to a 900-high frame first if it is not 900 high)."""
    w, h = image.size
    if h != FRAME[1]:
        image = image.resize((round(w * FRAME[1] / h), FRAME[1]), Image.LANCZOS)
        w, h = image.size
    if w > FRAME[0]:
        x0 = (w - FRAME[0]) // 2
        image = image.crop((x0, 0, x0 + FRAME[0], h))
    return image


def framed(path):
    image = Image.open(path).convert('RGB')
    return image if is_painting(path) else crop_frame(image)


def measure_image(image):
    a = np.asarray(image).astype(float)
    luma = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
    hi, lo = a.max(-1), a.min(-1)
    sat = np.where(hi > 0, (hi - lo) / np.maximum(hi, 1), 0)
    small = np.asarray(image.convert('L').resize((16, 9), Image.BILINEAR)).astype(float)
    return {'mean': luma.mean(), 'dark': (luma < 40).mean() * 100, 'bright': (luma > 215).mean() * 100,
            'sat': sat.mean(), 'pool_min': small.min()}


def measure(path):
    return measure_image(framed(path))


def place_of_view(view_id):
    if view_id.startswith('first_') or view_id.startswith('p1_'):
        return 'firstleaf'
    if view_id.startswith('last_'):
        return 'lastleaf'
    if view_id.startswith('rind_'):
        return 'rind'
    if view_id.startswith('p0_'):
        return 'rime_alloy'
    match = re.match(r'd(\d\d)_', view_id)
    return DUNGEON_PLACE.get(int(match.group(1))) if match else None


def view_of(path):
    """The intended view a capture is named after (a tour shot named like its view id), if any."""
    stem = Path(path).stem
    for candidate in sorted(VIEWS.glob('*.png'), key=lambda p: -len(p.stem)):
        if candidate.stem in stem:
            return candidate.stem
    return None


def load_ranges():
    if not RANGES.exists():
        sys.exit(f'{RANGES} is missing (the look lock, T0-3)')
    return yaml.safe_load(RANGES.read_text())


def judge(m, place=None, painting=None, ranges=None):
    """Misses against the place's ranges and against the painting's own numbers."""
    ranges = ranges or load_ranges()
    misses = []
    if place:
        for key, (low, high) in ranges['places'][place].items():
            if low is not None and m[key] < low:
                misses.append(f'{key} {m[key]:.2f} < {low}')
            if high is not None and m[key] > high:
                misses.append(f'{key} {m[key]:.2f} > {high}')
    if painting is not None:
        for key, allowed in ranges['pair'].items():
            if abs(m[key] - painting[key]) > allowed:
                misses.append(f'{key} {m[key]:.2f} vs painting {painting[key]:.2f} (allowed {allowed})')
    return misses


def line(m):
    return (f"mean {m['mean']:5.1f}  dark {m['dark']:4.1f}%  bright {m['bright']:4.1f}%  sat {m['sat']:.2f}  "
            f"darkest cell {m['pool_min']:4.0f}")


def sheet(rows, out, paintovers=None, befores=None):
    """rows: [(label, painting, capture)]; paintovers: {label: image}; befores: {label: (name, capture)}, an earlier
    round's capture of the same camera. Painting left, paint-over or earlier round (if any) middle, capture's 3:2 crop
    right, each at the same height, the numbers and the verdict under them."""
    paintovers = paintovers or {}
    befores = befores or {}
    height, header, footer, gutter = 400, 34, 62, 8
    title = ImageFont.load_default(size=17)
    text = ImageFont.load_default(size=14)
    ranges = load_ranges() if RANGES.exists() else None
    built = []
    for label, painting, capture in rows:
        frames = [('Intended view', framed(painting), painting)]
        if label in paintovers:
            frames.append(('Paint-over', framed(paintovers[label]), paintovers[label]))
        if label in befores:
            frames.append((befores[label][0], framed(befores[label][1]), befores[label][1]))
        frames.append(('Game', framed(capture), capture))
        pictures = [(name, image.resize((round(height * image.width / image.height), height), Image.LANCZOS), path)
                    for name, image, path in frames]
        width = sum(p[1].width for p in pictures) + gutter * (len(pictures) - 1)
        row = Image.new('RGB', (width, header + height + footer), '#17191c')
        draw = ImageDraw.Draw(row)
        reference = measure(painting)
        view = view_of(painting) or view_of(capture)
        place = place_of_view(view) if view else None
        x = 0
        for name, image, path in pictures:
            m = measure(path)
            draw.text((x + 8, 8), f'{label} · {name}', fill='#ece4d2', font=title)
            row.paste(image, (x, header))
            y = header + height + 5
            draw.text((x + 8, y), f"Mean {m['mean']:.0f}   <40 {m['dark']:.1f}%   >215 {m['bright']:.1f}%   "
                      f"Sat {m['sat']:.2f}   Cell {m['pool_min']:.0f}", fill='#dcd6cc', font=text)
            if name != 'Intended view' and name != 'Paint-over' and ranges:
                misses = judge(m, place, reference, ranges)
                verdict = ('Pass' if not misses else 'Misses: ' + '; '.join(misses))[:150]
                draw.text((x + 8, y + 20), f"{place or 'no place'}: {verdict}", fill='#c8b89e', font=text)
            x += image.width + gutter
        built.append(row)
    page = Image.new('RGB', (max(r.width for r in built), sum(r.height for r in built)), '#17191c')
    y = 0
    for row in built:
        page.paste(row, (0, y))
        y += row.height
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    page.save(out, quality=90)
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--place')
    parser.add_argument('--view')
    parser.add_argument('--pair', nargs=3, action='append', default=[], metavar=('LABEL', 'PAINTING', 'CAPTURE'))
    parser.add_argument('--paintover', nargs=2, action='append', default=[], metavar=('LABEL', 'IMAGE'))
    parser.add_argument('--before', nargs=3, action='append', default=[], metavar=('LABEL', 'NAME', 'CAPTURE'),
                        help='an earlier round of the same camera, shown before the game capture')
    parser.add_argument('--sheet')
    parser.add_argument('captures', nargs='*')
    args = parser.parse_args()
    ranges = load_ranges() if RANGES.exists() else None
    failed = 0
    for path in args.captures:
        m = measure(path)
        view = args.view or view_of(path)
        place = args.place or (place_of_view(view) if view else None)
        state = ''
        if not is_painting(path) and ranges:
            painting = measure(VIEWS / f'{view}.png') if view and (VIEWS / f'{view}.png').exists() else None
            misses = judge(m, place, painting, ranges)
            failed += bool(misses)
            state = 'PASS' if not misses else 'MISS ' + '; '.join(misses)
        print(f'{Path(path).name[:34]:34s} {line(m)}  {place or "-"}  {state}')
    if args.sheet and args.pair:
        print('sheet:', sheet(args.pair, args.sheet, dict(args.paintover),
                              {label: (name, capture) for label, name, capture in args.before}))
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
