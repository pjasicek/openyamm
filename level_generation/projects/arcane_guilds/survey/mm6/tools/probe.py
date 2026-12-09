"""Describe a proposed site: height range, tiles under it, nearest BModels, decorations, spawns, actors, doors.

    python3 -I tools/probe.py <stem> x y width depth [margin]
"""

import math
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from survey_lib import MapData, load_events, load_houses, vertex_bounds  # noqa: E402


def rect_gap(ax0, ay0, ax1, ay1, bx0, by0, bx1, by1):
    dx = max(bx0 - ax1, ax0 - bx1, 0)
    dy = max(by0 - ay1, ay0 - by1, 0)
    return math.hypot(dx, dy)


def main():
    stem = sys.argv[1]
    x, y, w, d = (float(v) for v in sys.argv[2:6])
    margin = float(sys.argv[6]) if len(sys.argv) > 6 else 128
    data = MapData(stem)
    houses = load_houses()
    events = load_events(stem)
    x0, y0, x1, y1 = x - w / 2, y - d / 2, x + w / 2, y + d / 2
    lo, hi = data.height_range(x0, y0, x1, y1)
    olo, ohi = data.height_range(x0 - margin, y0 - margin, x1 + margin, y1 + margin)
    print(f'site {stem} ({x:.0f}, {y:.0f}) {w:.0f}x{d:.0f}: ground z at centre {data.ground_z(x, y):.0f}, '
          f'footprint z {lo}..{hi}, with margin {margin:.0f}: {olo}..{ohi}')
    tiles = Counter()
    for tx in range(int(x0), int(x1), 128):
        for ty in range(int(y0), int(y1), 128):
            t = data.tile_at(tx + 64, ty + 64)
            tiles['road' if 198 <= t <= 233 else 'water' if 126 <= t <= 161 else 'grass' if 90 <= t <= 125
                  else 'set3' if 162 <= t <= 197 else 'dirt'] += 1
    print('  tiles under footprint (128-unit samples):', dict(tiles))
    near = []
    for model in data.models:
        lo_, hi_ = vertex_bounds(model)
        if lo_ is None:
            continue
        gap = rect_gap(x0, y0, x1, y1, lo_['x'], lo_['y'], hi_['x'], hi_['y'])
        if gap < 1500:
            evs = sorted({data.face_events.get((model['index'], f['index']), 0) for f in model['faces']} - {0})
            names = []
            for e in evs:
                for h in (events.get(e) or {}).get('houses', []):
                    names.append(f"{houses.get(h, {}).get('name')}({h})")
            near.append((gap, f"bmodel {model['index']} {model['name']} gap {gap:.0f} "
                               f"x {lo_['x']}..{hi_['x']} y {lo_['y']}..{hi_['y']} z {lo_['z']}..{hi_['z']} {names}"))
    for _, text in sorted(near)[:8]:
        print('  ', text)
    ents = []
    for e in data.entities:
        p = e.get('position') or {}
        if 'x' not in p:
            continue
        gap = rect_gap(x0, y0, x1, y1, p['x'], p['y'], p['x'], p['y'])
        if gap < 700:
            ents.append((gap, f"deco {e.get('name')} at ({p['x']}, {p['y']}, {p['z']}) gap {gap:.0f}"))
    for _, text in sorted(ents)[:8]:
        print('  ', text)
    for s in data.spawns:
        p = s['position']
        gap = rect_gap(x0, y0, x1, y1, p['x'], p['y'], p['x'], p['y'])
        if gap < 2000:
            print(f"   spawn type {s.get('type_id')} index {s.get('index')} r {s.get('radius')} at "
                  f"({p['x']}, {p['y']}) gap {gap:.0f}")
    for a in data.actors:
        p = a['position']
        gap = rect_gap(x0, y0, x1, y1, p['x'], p['y'], p['x'], p['y'])
        if gap < 1200:
            print(f"   actor npc {a.get('npc_id')} monster {a.get('monster_id')} '{a.get('name')}' at "
                  f"({p['x']}, {p['y']}) gap {gap:.0f}")


if __name__ == '__main__':
    main()
