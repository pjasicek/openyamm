#!/usr/bin/env python3
"""Does any landmark stand on V-O's roads, arrivals or way-back gate? For every built landmark (registry rows), the
GLB's triangles that stand at walking height (rise over z 48, reach below z 224) are turned and placed as on the map; every road of V-O's
gen.ROADS (sampled every 64 units, a corridor of `--half` cells) and every point in POINTS is tested against their
ground outlines. Prints the hits by landmark (road, cell) or "clear".

    tools/clearance.py [--half 0.6] [--group shelf]
"""
import argparse
import json
import math
import struct
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import registry  # noqa: E402


# Pieces meant to bar a road until an event removes them (the Crown Shield's pass walls, H-71).
BLOCKERS = {'thing:lm_crown_wall_south', 'thing:lm_crown_wall_west'}


def triangles(glb):
    data = (registry.OUT / glb).read_bytes()
    n = struct.unpack('<I', data[12:16])[0]
    doc = json.loads(data[20:20 + n])
    binstart = 20 + n + 8
    out = []

    def acc(i):
        a = doc['accessors'][i]
        bv = doc['bufferViews'][a['bufferView']]
        off = binstart + bv.get('byteOffset', 0) + a.get('byteOffset', 0)
        comp = {5126: np.float32, 5123: np.uint16, 5125: np.uint32}[a['componentType']]
        size = {'SCALAR': 1, 'VEC3': 3, 'VEC2': 2}[a['type']]
        return np.frombuffer(data, comp, a['count'] * size, off).reshape(a['count'], size) if size > 1 else \
            np.frombuffer(data, comp, a['count'], off)
    for node in doc['nodes']:
        if 'mesh' not in node:
            continue
        for prim in doc['meshes'][node['mesh']]['primitives']:
            pos = acc(prim['attributes']['POSITION']).astype(float)
            idx = acc(prim['indices']).astype(int).reshape(-1, 3)
            p = np.stack([pos[:, 0], -pos[:, 2], pos[:, 1]], 1)   # map axes
            out.append(p[idx])
    return np.concatenate(out)


def to_map(r, pts):
    a = -math.radians(r['turn'])
    ox, oy = registry.cell_to_map(r['cell'])
    x = pts[..., 0] * math.cos(a) - pts[..., 1] * math.sin(a) + ox
    y = pts[..., 0] * math.sin(a) + pts[..., 1] * math.cos(a) + oy
    return np.stack([x, y], -1)


def inside(tri, q):
    # tri (T, 3, 2), q (2,) -> bool (T,)
    a, b, c = tri[:, 0], tri[:, 1], tri[:, 2]

    def cross(o, p, r):
        return (p[:, 0] - o[:, 0]) * (r[1] - o[:, 1]) - (p[:, 1] - o[:, 1]) * (r[0] - o[:, 0])
    d1, d2, d3 = cross(a, b, q), cross(b, c, q), cross(c, a, q)
    neg = (d1 < 0) | (d2 < 0) | (d3 < 0)
    pos = (d1 > 0) | (d2 > 0) | (d3 > 0)
    return ~(neg & pos)


def samples(line, step):
    pts = []
    for (x0, y0), (x1, y1) in zip(line[:-1], line[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        k = max(1, int(L / step))
        pts += [(x0 + (x1 - x0) * i / k, y0 + (y1 - y0) * i / k) for i in range(k)]
    return pts + [line[-1]]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--half', type=float, default=0.6, help='road corridor half width, cells')
    ap.add_argument('--group', action='append')
    args = ap.parse_args()
    import gen  # V-O's generator
    checks = {f'road {k}': v for k, v in gen.ROADS.items()}
    points = {'arrival': [gen.ARRIVAL]}
    gx, gy = gen.GAP_GATE
    points['gap_return'] = [(gx + i * 0.5, gy + j * 0.5) for i in range(5) for j in range(11)]
    for k, (x, y) in getattr(gen, 'ARRIVALS', {}).items() if isinstance(getattr(gen, 'ARRIVALS', None), dict) else []:
        points[f'arrival {k}'] = [(x, y)]
    total = 0
    for r in registry.rows(args.group or registry.GROUPS):
        if not (registry.OUT / r['glb']).exists() or r['id'] in BLOCKERS:
            continue
        tris = triangles(r['glb'])
        # Solid at walking height: rises over the ground line and reaches below head height (overhead lintels,
        # leaning tips and arches one walks under do not count).
        tall = tris[(tris[:, :, 2].max(1) > 48) & (tris[:, :, 2].min(1) < 224)]
        flat = to_map(r, tall)
        # Upright faces have a ground outline of a segment: tested by distance, the rest by containment.
        e1, e2 = flat[:, 1] - flat[:, 0], flat[:, 2] - flat[:, 0]
        upright = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) <= 2.0
        segs = []
        for t in flat[upright]:
            d = [np.linalg.norm(t[i] - t[j]) for i, j in ((0, 1), (1, 2), (0, 2))]
            i, j = ((0, 1), (1, 2), (0, 2))[int(np.argmax(d))]
            segs.append((t[i], t[j]))
        segs = (np.array([s[0] for s in segs]), np.array([s[1] for s in segs])) if segs else None
        flat = flat[~upright]
        if not len(flat):
            flat = np.zeros((0, 3, 2))
        allpts = np.concatenate([flat.reshape(-1, 2)] + ([segs[0], segs[1]] if segs else []))
        if not len(allpts):
            continue
        lo, hi = allpts.min(0), allpts.max(0)
        hits = []
        for name, line in list(checks.items()) + list(points.items()):
            pts = samples(line, 0.125) if name.startswith('road') else line
            for c in pts:
                cx, cy = registry.cell_to_map(c)
                h = args.half * registry.CELL if name.startswith('road') else 128
                if cx < lo[0] - h or cx > hi[0] + h or cy < lo[1] - h or cy > hi[1] + h:
                    continue
                hit = any(inside(flat, (cx + dx, cy + dy)).any()
                          for dx, dy in ((0, 0), (h, 0), (-h, 0), (0, h), (0, -h))) if len(flat) else False
                if not hit and segs is not None:
                    a, b = segs
                    ab = b - a
                    t = np.clip(((cx - a[:, 0]) * ab[:, 0] + (cy - a[:, 1]) * ab[:, 1]) /
                                np.maximum((ab ** 2).sum(1), 1e-9), 0, 1)
                    px, py = a[:, 0] + ab[:, 0] * t, a[:, 1] + ab[:, 1] * t
                    hit = bool((np.hypot(px - cx, py - cy) < h).any())
                if hit:
                    hits.append((name, tuple(round(v, 1) for v in c)))
        if hits:
            seen = {}
            for name, c in hits:
                seen.setdefault(name, []).append(c)
            for name, cs in seen.items():
                print(f"{r['id']}: {name} at {cs[0]}..{cs[-1]} ({len(cs)} samples)")
            total += 1
    print('clear' if not total else f'{total} landmarks in the way')


if __name__ == '__main__':
    main()
