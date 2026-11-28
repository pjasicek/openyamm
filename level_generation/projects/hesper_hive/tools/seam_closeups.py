#!/usr/bin/env python3
"""Close-up tour of every door, exit and special piece of a Hesper dungeon (lane KT, MAP2_PLAN.md "Tiling and seams").

    python3 tools/seam_closeups.py d07 > tour.yml        # a screenshot tour for tools/capture_calibration.py
    python3 tools/seam_closeups.py d07 --sheet before_dir after_dir out.jpg   # before/after sheet of two captures

Shots: each door of objects.yml in its opening, seen from both rooms; each exit; each face of a special picture
(hh_jawdoor, hh_iris, hh_hatch, hh_portal, hh_alloylt) of the installed map that no door shot already shows. The
camera stands `DIST` in front at the floor, looking level at the piece, so the wall round it is in the frame.
"""
import argparse
import json
import math
from pathlib import Path
import subprocess
import sys

import yaml

PROJECT = Path(__file__).resolve().parents[1]
REPO = PROJECT.parents[2]
sys.path.insert(0, str(PROJECT / 'maps'))
from common import SPECIAL, wall_index  # noqa: E402
from kit import door_spans  # noqa: E402

DIST = 384


def inside(poly, x, y):
    hit = False
    for k in range(len(poly)):
        (x0, y0), (x1, y1) = poly[k], poly[(k + 1) % len(poly)]
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            hit = not hit
    return hit


def shot(name, x, y, z, nx, ny, poly=None):
    """Stand DIST along the inward normal (nx, ny) from (x, y) at floor z (nearer in a small room: inside `poly`, 48
    clear of its walls), looking back at it."""
    d = DIST
    while poly and d > 96 and not all(inside(poly, x + nx * d + ex, y + ny * d + ey)
                                     for ex, ey in ((48, 0), (-48, 0), (0, 48), (0, -48))):
        d -= 16
    return {'name': name, 'position': [round(x + nx * d), round(y + ny * d), round(z)],
            'yaw': round(math.atan2(-ny, -nx), 4), 'pitch': 0.08}


def tour(key, root):
    rooms = yaml.safe_load((PROJECT / 'maps' / key / 'rooms.yml').read_text())
    objects = yaml.safe_load((PROJECT / 'maps' / key / 'objects.yml').read_text())
    by = {r['id']: r for r in rooms['rooms']}
    openings = {o['id']: o for o in rooms.get('openings', [])}
    shots, seen = [], []
    for door in objects.get('doors') or []:
        o = openings.get(door.get('opening'))
        if o is None or o.get('in') == 'floor' or any('outline' not in by[o[k]] for k in ('from', 'to')):
            continue
        spans = door_spans(rooms['rooms'], [o])
        for rid in (o['from'], o['to']):
            r = by[rid]
            for edge, lo, hi, bottom, top in spans.get(rid, []):
                poly = r['outline']
                p0, p1 = poly[edge], poly[(edge + 1) % len(poly)]
                ln = math.dist(p0, p1)
                ux, uy = (p1[0] - p0[0]) / ln, (p1[1] - p0[1]) / ln
                mid = (lo + hi) / 2
                x, y = p0[0] + ux * mid, p0[1] + uy * mid
                shots.append(shot(f"{door['id'].split(':')[1]}_{rid.split(':')[1]}", x, y,
                                  r.get('floor', 0) + bottom, -uy, ux, poly))
                seen.append((x, y))
    for ex in objects.get('exits') or []:
        r = by[ex['room']]
        poly = r.get('outline')
        if poly is None or 'wall' not in ex:
            continue        # an exit placed by `at` is a face of the map: found below if it is special
        edge = ex['wall'] if isinstance(ex['wall'], int) else wall_index(poly, ex['wall'])
        p0, p1 = poly[edge], poly[(edge + 1) % len(poly)]
        ln = math.dist(p0, p1)
        ux, uy = (p1[0] - p0[0]) / ln, (p1[1] - p0[1]) / ln
        x, y = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
        shots.append(shot(f"{ex['id'].split(':')[1]}", x, y, r.get('floor', 0), -uy, ux, poly))
        seen.append((x, y))
    blv = root / 'worlds/hesper/maps' / f'hh_{key}.blv'
    mesh = json.loads(subprocess.check_output([REPO / 'openyamm-studio/build-hesper/oymap', 'export', blv]))['map']
    V = mesh['vertices']
    for f in mesh['faces']:
        if f['texture'] not in SPECIAL or f['plane_normal'][2] != 0:
            continue
        pts = [V[v] for v in f['vertices']]
        x = sum(p[0] for p in pts) / len(pts)
        y = sum(p[1] for p in pts) / len(pts)
        if any(math.dist((x, y), s) < 300 for s in seen):
            continue
        seen.append((x, y))
        nx, ny = f['plane_normal'][0] / 65536, f['plane_normal'][1] / 65536
        shots.append(shot(f"{f['texture']}_{len(shots)}", x, y, min(p[2] for p in pts), nx, ny))
    return {'exit': True, 'settle_seconds': 1.5, 'shots': shots}


def spot_tour(key, spots, limit=40):
    """Shots of the seam checker's unlisted part-tile ends and joins (tests/seams_blv.py --spots), one per place."""
    rooms = yaml.safe_load((PROJECT / 'maps' / key / 'rooms.yml').read_text())
    by = {r['id']: r for r in rooms['rooms']}
    shots, seen = [], []
    for sp in spots:
        r = by.get(sp['room'])
        nx, ny = sp['normal'][0] / 65536, sp['normal'][1] / 65536
        if r is None or 'outline' not in r or abs(sp['normal'][2]) > 100 or (nx == 0 and ny == 0):
            continue
        x, y, z = sp['at']
        if any(s[0] == sp['room'] and math.dist((x, y), s[1]) < 384 for s in seen):
            continue
        seen.append((sp['room'], (x, y)))
        floor = r.get('floor', 0)
        one = shot(f"{sp['what']}_{sp['room'].split(':')[1]}_{len(shots)}", x, y, floor, nx, ny, r['outline'])
        d = math.dist(one['position'][:2], (x, y)) or 1
        one['pitch'] = round(max(-0.6, min(0.9, math.atan2(z - (floor + 160), d))), 3)
        shots.append(one)
        if len(shots) >= limit:
            break
    return {'exit': True, 'settle_seconds': 1.5, 'shots': shots}


def sheet(before, after, out, caption=''):
    from PIL import Image, ImageDraw
    names = sorted(p.name for p in Path(after).glob('*.png'))
    w, h = 640, 360
    top = 48 if caption else 0
    im = Image.new('RGB', (2 * w, top + max(1, len(names)) * (h + 24)), (20, 20, 24))
    draw = ImageDraw.Draw(im)
    if caption:
        for k, line in enumerate(caption.split('\n')[:3]):
            draw.text((8, 6 + 14 * k), line, fill=(255, 220, 120))
    for k, name in enumerate(names):
        y = top + k * (h + 24)
        for col, folder in enumerate((before, after)):
            path = Path(folder) / name
            if path.exists():
                im.paste(Image.open(path).convert('RGB').resize((w, h)), (col * w, y + 24))
        draw.text((8, y + 6), f'{name}   (left: before KT, right: after)', fill=(230, 230, 230))
    im.save(out, quality=85)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('key')
    ap.add_argument('--root', type=Path, default=REPO / 'output/hesper_hive/root')
    ap.add_argument('--sheet', nargs=3, metavar=('BEFORE', 'AFTER', 'OUT'))
    ap.add_argument('--spots', type=Path, help='a tour of these flagged spots (tests/seams_blv.py --spots) instead')
    ap.add_argument('--caption', default='', help='sheet header lines (\\n between)')
    args = ap.parse_args()
    if args.spots:
        print(yaml.safe_dump(spot_tour(args.key, json.loads(args.spots.read_text())), sort_keys=False), end='')
    elif args.sheet:
        sheet(*args.sheet, caption=args.caption.replace('\\n', '\n'))
    else:
        print(yaml.safe_dump(tour(args.key, args.root), sort_keys=False), end='')
