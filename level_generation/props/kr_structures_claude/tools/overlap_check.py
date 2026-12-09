#!/usr/bin/env python3
"""Faces in one plane between lane P's structures, before a map lane builds (Studio's "faces in one plane" warning,
approximated): runs the hook on a map generator's shells and tests every pair of placed GLBs for triangles that lie
in one plane, face the same way and overlap.

    tools/overlap_check.py <gen.py> [--only rail|hedge|hull]   e.g. kore/maps/p1/gen.py --only rail

Placement as Studio does it: the GLB turned by `turn` (clockwise), its middle at `at`, its lowest point on the land
under its middle (the generator's gz) plus `raise`. Read only: the generator's main() is not run.
"""
import argparse
import importlib.util
import json
import math
import struct
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import hook  # noqa: E402
import kore_structures as ks  # noqa: E402

CELL = 512.0


class Pkg:
    def texture(self, role, names):
        return names[0] if isinstance(names, (list, tuple)) else names

    def __getattr__(self, name):
        return lambda *a, **k: None


def triangles(glb):
    """`glb`: a path, or a name in lane P's out/."""
    path = Path(glb)
    data = (path if path.is_absolute() else ks.OUT / glb).read_bytes()
    n = struct.unpack('<I', data[12:16])[0]
    doc = json.loads(data[20:20 + n])
    binary = data[28 + n:]
    out = []
    for node in doc['nodes']:
        if 'mesh' not in node:
            continue
        for prim in doc['meshes'][node['mesh']]['primitives']:
            mat = doc['materials'][prim['material']]['name'] if 'material' in prim else ''
            a = doc['accessors'][prim['attributes']['POSITION']]
            v = doc['bufferViews'][a['bufferView']]
            off = v.get('byteOffset', 0) + a.get('byteOffset', 0)
            pos = np.frombuffer(binary[off:off + a['count'] * 12], np.float32).reshape(-1, 3).astype(np.float64)
            pos = np.stack([pos[:, 0], -pos[:, 2], pos[:, 1]], 1)       # map axes: x east, y north, z up
            ia = doc['accessors'][prim['indices']]
            iv = doc['bufferViews'][ia['bufferView']]
            ioff = iv.get('byteOffset', 0) + ia.get('byteOffset', 0)
            dt = {5125: np.uint32, 5123: np.uint16, 5121: np.uint8}[ia['componentType']]
            idx = np.frombuffer(binary[ioff:ioff + ia['count'] * np.dtype(dt).itemsize], dt).reshape(-1, 3)
            for t in idx:
                out.append((pos[t], mat))
    return out


def place(s, gz, tris):
    allp = np.concatenate([q for q, _ in tris])     # the model's own bounds (any model, lane P's or the map's)
    lo, hi = allp.min(0), allp.max(0)
    mx, my = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
    a = -math.radians(s.get('turn', 0))           # clockwise in map view (y north)
    c, si = math.cos(a), math.sin(a)
    at = s['at']
    wx, wy = at[0] * CELL, -at[1] * CELL           # cells (y south) to map units (y north), same origin
    z0 = gz(tuple(at)) + s.get('raise', 0) - lo[2]
    out = []
    for p, mat in tris:
        x, y = p[:, 0] - mx, p[:, 1] - my
        q = np.stack([x * c - y * si + wx, x * si + y * c + wy, p[:, 2] + z0], 1)
        out.append((q, mat))
    return out


def clip(poly, a, b):
    """Sutherland-Hodgman: keep the part of poly left of a->b (2D)."""
    out = []
    for i in range(len(poly)):
        p, q = poly[i], poly[(i + 1) % len(poly)]
        sp = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        sq = (b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0])
        if sp >= 0:
            out.append(p)
        if (sp >= 0) != (sq >= 0):
            t = sp / (sp - sq)
            out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return out


def area(poly):
    return 0.5 * abs(sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1]
                         for i in range(len(poly))))


def overlap(t1, t2, n):
    ax = int(np.argmax(np.abs(n)))
    keep = [i for i in range(3) if i != ax]
    p1 = [tuple(v[keep]) for v in t1]
    p2 = [tuple(v[keep]) for v in t2]
    if area(p1) < 1e-6 or area(p2) < 1e-6:
        return 0.0

    def ccw(p):
        s = sum(p[i][0] * p[(i + 1) % 3][1] - p[(i + 1) % 3][0] * p[i][1] for i in range(3))
        return p if s > 0 else p[::-1]
    poly, p2 = ccw(p1), ccw(p2)
    for i in range(3):
        poly = clip(poly, p2[i], p2[(i + 1) % 3])
        if len(poly) < 3:
            return 0.0
    return area(poly)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('gen')
    ap.add_argument('--only', default='')
    ap.add_argument('--fn', default='structures', help="the generator's function that returns its things")
    args = ap.parse_args()
    spec = importlib.util.spec_from_file_location('gen_under_test', args.gen)
    gen = importlib.util.module_from_spec(spec)
    sys.modules['gen_under_test'] = gen
    spec.loader.exec_module(gen)
    things = getattr(gen, args.fn)(Pkg())
    if isinstance(things, tuple):
        things = things[0]
    if args.only:
        things = [t for t in things if args.only in t.get('id', '')]
    placed = hook.apply(things, gen)
    # models placed by `at` (a model without one lies in the map's own coordinates: lane O's water surfaces; skipped)
    models = [s for s in placed if s.get('kind') == 'model' and s.get('at')]
    cache, world = {}, []
    base = Path(getattr(gen, 'HERE', Path(args.gen).resolve().parent))
    for s in models:
        # lane P's GLBs by name in out/; the map's own models (lane O's water, ...) from the project folder
        rel = Path(s['from']['glb'])
        glb = rel.name if (ks.OUT / rel.name).exists() else str((base / rel).resolve())
        cache.setdefault(glb, triangles(glb))
        tris = place(s, gen.gz, cache[glb])
        lo = np.min([q.min(0) for q, _ in tris], 0)
        hi = np.max([q.max(0) for q, _ in tris], 0)
        world.append((s['id'], tris, lo, hi))
    bad = 0
    for i in range(len(world)):
        for j in range(i + 1, len(world)):
            ida, ta, loa, hia = world[i]
            idb, tb, lob, hib = world[j]
            if np.any(loa > hib + 1) or np.any(lob > hia + 1):
                continue
            total = 0.0
            for qa, ma in ta:
                na = np.cross(qa[1] - qa[0], qa[2] - qa[0])
                if np.linalg.norm(na) < 1e-9 or ma == 'kr_railblk':
                    continue
                na /= np.linalg.norm(na)
                da = na @ qa[0]
                for qb, mb in tb:
                    nb = np.cross(qb[1] - qb[0], qb[2] - qb[0])
                    if np.linalg.norm(nb) < 1e-9 or mb == 'kr_railblk':
                        continue
                    nb /= np.linalg.norm(nb)
                    if na @ nb < 0.9999 or abs(nb @ qb[0] - da) > 0.5:
                        continue
                    total += overlap(qa, qb, na)
            if total > 1.0:
                bad += 1
                print(f'IN ONE PLANE: {ida} and {idb}: {total:.0f} square units')
    print(f'{len(models)} models, {bad} pairs with faces in one plane')
    sys.exit(1 if bad else 0)


main()
