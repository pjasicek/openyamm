#!/usr/bin/env python3
"""Faces that flicker inside a static model: two parts of one model lying in one plane over each other (F88 of
reviews/PLAYER_FEEDBACK_20261130.md: D7 p6 and p13 "z-fighting", the underside of a Merchant of the Elements' barge
where its gangplank meets the hull).

`tools/xeen/check_faces.py` reads a built map's own faces; a decoration's model is drawn from its GLB, which nothing
looked at. The sky-barge's gangway sill (the port bulwark cut down to z 4) lay in the plane of the gangplank's top (a
box from z -3 to 4): both were drawn at one depth and the sill's gilt showed through the plank in a wedge that moved
with the camera.

  tools/xeen/check_model_faces.py [--models NAME ...] [--assets ROOT] [--all] [--check] [--json OUT] [--verbose]
      (default: every model a Xeen decoration binding names, worlds/xeen/models/*decorations*.yml; --all: every GLB
       of worlds/xeen/models; --models: names or paths)

What is measured, per mesh of the GLB (each LOD is its own mesh; all its primitives together, as drawn):
- the triangles are grouped into connected parts (shared corner positions);
- two triangles of **different parts** lie in one plane when their normals agree within half a degree, the same way
  round (a model is drawn with its back faces culled, so a part's top under another part's underside is never seen:
  the barge's valance under its canopy), and every corner of each lies within PLANE (0.03 % of the mesh's diagonal,
  about 0.4 game units on a 1,400-unit barge) of the other's plane;
- `model.coplanar` (error): such pairs overlap by more than AREA (0.002 % of the diagonal squared in all, about 40
  square game units on the barge). The finding names the mesh, the overlap and its middle in the model's own units.

Overlaps of undersides at the model's foot are not counted (they lie on the floor the model stands on).

Kept findings go in KEPT with a reason. `--check` exits 1 on any error not kept (the gate).
"""
import argparse
import glob
import json
import math
import os
import struct
import sys

import numpy as np
import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PLANE = 3e-4          # of the mesh's diagonal
AREA = 2e-5           # of the diagonal squared, summed over a mesh
NORMAL_COS = math.cos(math.radians(0.5))
MAX_TRIANGLES = 60000  # a mesh over this is a scanned or sculpted body, not a kit of parts: only its report line
# (model file name, mesh name) -> reason
KEPT = {
    # found by the first run (2026-11-30); lane S: 176 square game units at the top of the back, not looked at in game
    ('xeen_deco_cake.glb', 'xeen_deco_cake'): "DD-13's cake: 340 square game units between its tiers, reported to "
                                              'lane S, 2026-11-30',
    ('xeen_deco_throne.glb', 'Throne'): 'the Throne of Legends: reported to lane S, 2026-11-30',
    ('xeen_deco_throne_gold.glb', 'xeen_throne_gold'): 'the Throne of Legends: reported to lane S, 2026-11-30',
    ('xeen_deco_throne_steel.glb', 'xeen_throne_steel'): 'the Throne of Legends: reported to lane S, 2026-11-30',
}
COMPONENT = {5120: ('b', 1), 5121: ('B', 1), 5122: ('h', 2), 5123: ('H', 2), 5125: ('I', 4), 5126: ('f', 4)}
WIDTH = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}


def read_glb(path):
    data = open(path, 'rb').read()
    magic, _, _ = struct.unpack_from('<III', data, 0)
    if magic != 0x46546C67:
        raise ValueError('not a GLB')
    offset, doc, blob = 12, None, b''
    while offset < len(data):
        size, kind = struct.unpack_from('<II', data, offset)
        chunk = data[offset + 8:offset + 8 + size]
        if kind == 0x4E4F534A:
            doc = json.loads(chunk)
        elif kind == 0x004E4942:
            blob = chunk
        offset += 8 + size
    return doc, blob


def accessor(doc, blob, index):
    acc = doc['accessors'][index]
    view = doc['bufferViews'][acc['bufferView']]
    code, size = COMPONENT[acc['componentType']]
    width = WIDTH[acc['type']]
    start = view.get('byteOffset', 0) + acc.get('byteOffset', 0)
    stride = view.get('byteStride') or size * width
    count = acc['count']
    if stride == size * width:
        arr = np.frombuffer(blob, dtype=np.dtype('<' + code), count=count * width, offset=start)
    else:
        arr = np.array([struct.unpack_from('<' + code * width, blob, start + i * stride) for i in range(count)])
    return arr.reshape(count, width) if width > 1 else arr.reshape(count)


def meshes(doc, blob):
    """(mesh name, triangles as an (n, 3, 3) array) of every mesh a node draws."""
    names = {}
    for node in doc.get('nodes') or []:
        if 'mesh' in node:
            names.setdefault(node['mesh'], node.get('name') or doc['meshes'][node['mesh']].get('name') or '')
    for index, mesh in enumerate(doc.get('meshes') or []):
        tris = []
        for prim in mesh['primitives']:
            if prim.get('mode', 4) != 4 or 'POSITION' not in prim['attributes']:
                continue
            pos = accessor(doc, blob, prim['attributes']['POSITION']).astype(np.float64)
            idx = (accessor(doc, blob, prim['indices']).astype(np.int64) if 'indices' in prim
                   else np.arange(len(pos), dtype=np.int64))
            tris.append(pos[idx[:len(idx) // 3 * 3].reshape(-1, 3)])
        if tris:
            yield names.get(index, mesh.get('name') or f'mesh {index}'), np.concatenate(tris)


def parts_of(tris, weld):
    """The connected part of each triangle (corners welded at `weld`)."""
    keys = np.round(tris.reshape(-1, 3) / weld).astype(np.int64)
    _, inverse = np.unique(keys, axis=0, return_inverse=True)
    corner = inverse.reshape(-1, 3)
    parent = np.arange(corner.max() + 1)

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for a, b, c in corner:
        ra, rb, rc = find(a), find(b), find(c)
        parent[rb] = ra
        parent[find(rc)] = ra
    return np.array([find(a) for a in corner[:, 0]])


def clip_area(a, b):
    """The area two triangles (2D) share."""
    def side(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    if side(b[0], b[1], b[2]) < 0:
        b = b[::-1]
    poly = [tuple(p) for p in a]
    for k in range(3):
        p, q = b[k], b[(k + 1) % 3]
        out = []
        for i in range(len(poly)):
            cur, nxt = poly[i], poly[(i + 1) % len(poly)]
            sc, sn = side(p, q, cur), side(p, q, nxt)
            if sc >= 0:
                out.append(cur)
            if (sc >= 0) != (sn >= 0) and sc != sn:
                t = sc / (sc - sn)
                out.append((cur[0] + (nxt[0] - cur[0]) * t, cur[1] + (nxt[1] - cur[1]) * t))
        poly = out
        if len(poly) < 3:
            return 0.0
    return abs(sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1]
                   for i in range(len(poly)))) / 2


def check_mesh(tris):
    """(total overlap, pairs, the largest pair's middle, diagonal) of the mesh's coplanar overlaps between parts."""
    lo, hi = tris.reshape(-1, 3).min(0), tris.reshape(-1, 3).max(0)
    diagonal = float(np.linalg.norm(hi - lo)) or 1.0
    tol = PLANE * diagonal
    normal = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    length = np.linalg.norm(normal, axis=1)
    keep = length > 1e-12 * diagonal * diagonal
    tris, normal, length = tris[keep], normal[keep], length[keep]
    normal = normal / length[:, None]
    major = np.argmax(np.abs(normal), axis=1)
    offset = np.einsum('ij,ij->i', normal, tris[:, 0])
    part = parts_of(tris, max(tol * 0.1, 1e-9))
    buckets = {}
    for shift in (0.0, 0.5):               # two gratings, so that a plane on a cell's edge is still met
        nq = np.floor(normal / 0.02 + shift).astype(np.int64)
        dq = np.floor(offset / (tol * 4) + shift).astype(np.int64)
        for i in range(len(tris)):
            buckets.setdefault((shift, nq[i, 0], nq[i, 1], nq[i, 2], dq[i]), []).append(i)
    seen = set()
    total, pairs, best = 0.0, 0, (0.0, None)
    box_lo, box_hi = tris.min(1), tris.max(1)
    for members in buckets.values():
        if len(members) < 2:
            continue
        members.sort(key=lambda i: box_lo[i, 0])
        for x, i in enumerate(members):
            for j in members[x + 1:]:
                if box_lo[j, 0] > box_hi[i, 0]:
                    break
                if part[i] == part[j] or (i, j) in seen:
                    continue
                if (box_lo[j] > box_hi[i] + tol).any() or (box_lo[i] > box_hi[j] + tol).any():
                    continue
                seen.add((i, j))
                if float(normal[i] @ normal[j]) < NORMAL_COS:
                    continue
                if (np.abs(tris[j] @ normal[i] - offset[i]) > tol).any() \
                        or (np.abs(tris[i] @ normal[j] - offset[j]) > tol).any():
                    continue
                # undersides at the model's foot (glTF: y up) lie on the floor it stands on and are never seen
                if normal[i, 1] < -0.9 and abs(float(tris[i][:, 1].mean()) - lo[1]) < 8 * tol:
                    continue
                axes = [k for k in range(3) if k != major[i]]
                area = clip_area(tris[i][:, axes], tris[j][:, axes]) / max(abs(normal[i, major[i]]), 1e-9)
                if area <= 0:
                    continue
                total += area
                pairs += 1
                if area > best[0]:
                    best = (area, ((tris[i].mean(0) + tris[j].mean(0)) / 2).tolist())
    return total, pairs, best[1], diagonal


def bound_models(assets):
    """The model files Xeen's decoration bindings name."""
    folder = os.path.join(assets, 'worlds', 'xeen', 'models')
    names = set()
    for path in sorted(glob.glob(os.path.join(folder, '*decorations*.yml'))):
        text = open(path, encoding='utf-8', errors='replace').read()
        try:
            doc = yaml.load(text, Loader=getattr(yaml, 'CSafeLoader', yaml.SafeLoader))
        except yaml.YAMLError:
            doc = None

        def walk(node):
            if isinstance(node, dict):
                for key, value in node.items():
                    if key in ('model', 'file') and isinstance(value, str) and value.lower().endswith('.glb'):
                        names.add(os.path.basename(value))
                    walk(value)
            elif isinstance(node, list):
                for value in node:
                    walk(value)
        walk(doc)
    return [os.path.join(folder, n) for n in sorted(names) if os.path.exists(os.path.join(folder, n))]


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('--models', nargs='*', help='model names (in worlds/xeen/models) or paths')
    parser.add_argument('--assets', default=os.path.join(ROOT, 'assets_dev'))
    parser.add_argument('--all', action='store_true', help='every GLB of worlds/xeen/models')
    parser.add_argument('--check', action='store_true', help='exit 1 on an error that is not kept')
    parser.add_argument('--json')
    parser.add_argument('--verbose', action='store_true')
    args = parser.parse_args()
    folder = os.path.join(os.path.abspath(args.assets), 'worlds', 'xeen', 'models')
    if args.models:
        paths = [m if os.path.exists(m) else os.path.join(folder, m if m.endswith('.glb') else m + '.glb')
                 for m in args.models]
    elif args.all:
        paths = sorted(glob.glob(os.path.join(folder, '*.glb')))
    else:
        paths = bound_models(os.path.abspath(args.assets))
    findings, errors, skipped = [], 0, 0
    for path in paths:
        name = os.path.basename(path)
        try:
            doc, blob = read_glb(path)
        except (OSError, ValueError) as problem:
            print(f'{name}: not read ({problem})')
            continue
        for mesh_name, tris in meshes(doc, blob):
            if len(tris) > MAX_TRIANGLES:
                skipped += 1
                if args.verbose:
                    print(f'{name} {mesh_name}: {len(tris)} triangles, not measured')
                continue
            total, pairs, middle, diagonal = check_mesh(tris)
            limit = AREA * diagonal * diagonal
            if total <= limit:
                if args.verbose and pairs:
                    print(f'{name} {mesh_name}: overlap {total:.4g} in {pairs} pairs, under {limit:.4g}')
                continue
            kept = KEPT.get((name, mesh_name))
            errors += 0 if kept else 1
            findings.append({'model': name, 'mesh': mesh_name, 'overlap': total, 'pairs': pairs, 'at': middle,
                             'limit': limit, 'kept': kept})
            print(f"{'kept ' if kept else 'error'} model.coplanar: {name} {mesh_name}: parts in one plane over each "
                  f"other, {total:.4g} square units in {pairs} triangle pairs (limit {limit:.4g}), the largest at "
                  f"[{', '.join(f'{v:.3f}' for v in middle)}]" + (f' [{kept}]' if kept else ''))
    if args.json:
        json.dump(findings, open(args.json, 'w'), indent=1)
    print(f'check_model_faces: {len(paths)} models, {errors} error(s), {len(findings) - errors} kept'
          + (f', {skipped} large meshes not measured' if skipped else ''))
    return 1 if errors and args.check else 0


if __name__ == '__main__':
    sys.exit(main())
