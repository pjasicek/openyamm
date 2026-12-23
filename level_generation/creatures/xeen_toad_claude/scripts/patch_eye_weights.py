#!/usr/bin/env python3
"""OY-1315: the eyeballs and the loose ridge strip of an exported toad GLB follow the skin around them
(skin_follow.py) instead of Head alone, on every LOD and shadow LOD. Only bytes of JOINTS_0 and WEIGHTS_0 of those
vertices change; the script proves it on its own output.
Usage: ../claude_shared/gltf_venv/bin/python scripts/patch_eye_weights.py <source.glb> <patched.glb>
       ... patch_eye_weights.py --compare <a.glb> <b.glb>     (also two cooked GLBs, whose recorded
       source hash may differ; exit 1 on any other change)"""
import re
import struct
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'claude_shared' / 'floor')); sys.path.insert(0, str(HERE))
from glb_pose import Glb, COMPONENTS, WIDTHS   # noqa: E402
from skin_follow import EYEBALL, RIDGE, follow   # noqa: E402

RIGID = 0.999


def pieces(points, triangles):
    """Connected piece of every vertex (vertices at one position are one)."""
    _, same = np.unique(np.round(points, 5), axis=0, return_inverse=True)
    same = same.ravel(); parent = np.arange(same.max() + 1)

    def root(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]; a = parent[a]
        return a
    for a, b, c in same[triangles]:
        ra = root(a)
        parent[root(b)] = ra; parent[root(c)] = ra
    return np.array([root(a) for a in same])


def layout(doc, index, start):
    """File offset of the first element, the stride and the numpy type of an accessor."""
    a = doc['accessors'][index]; view = doc['bufferViews'][a['bufferView']]
    kind = np.dtype(COMPONENTS[a['componentType']]); width = WIDTHS[a['type']]
    return (start + view.get('byteOffset', 0) + a.get('byteOffset', 0), view.get('byteStride') or kind.itemsize * width,
            kind, width, a['count'])


def skin_accessors(doc):
    return {p['attributes'][k] for m in doc['meshes'] for p in m['primitives']
            for k in ('JOINTS_0', 'WEIGHTS_0') if k in p['attributes']}


def binary_start(data):
    return 20 + struct.unpack_from('<I', data, 12)[0] + 8


def compare(a_path, b_path):
    a, b = (re.sub(rb'("source_sha256":")[0-9a-f]{64}', rb'\g<1>' + b'0' * 64, Path(p).read_bytes(), count=1)
            for p in (a_path, b_path))
    doc, start = Glb(a_path).json, binary_start(a)
    if len(a) != len(b) or a[:start] != b[:start]:
        print(f'DIFFERENT: size {len(a)} / {len(b)}, header and JSON equal: {a[:start] == b[:binary_start(b)]}')
        return False
    allowed = np.zeros(len(a), bool)
    for index in skin_accessors(doc):
        offset, stride, kind, width, count = layout(doc, index, start)
        for k in range(count):
            allowed[offset + k * stride:offset + k * stride + kind.itemsize * width] = True
    changed = np.frombuffer(a, np.uint8) != np.frombuffer(b, np.uint8)
    stray = int((changed & ~allowed).sum())
    print(f'COMPARE header and JSON equal; {int(changed.sum())} bytes differ in joints and weights, {stray} elsewhere')
    return stray == 0


def main(source, target):
    glb = Glb(source); doc = glb.json; data = bytearray(Path(source).read_bytes()); start = binary_start(data)
    bones = [doc['nodes'][j]['name'] for j in doc['skins'][0]['joints']]; head = bones.index('Head')

    def read(primitive):
        at = primitive['attributes']
        points = glb.accessor(at['POSITION']).astype(float)
        joints = glb.accessor(at['JOINTS_0']).astype(int); weights = glb.accessor(at['WEIGHTS_0']).astype(float)
        full = np.zeros((len(points), len(bones)))
        for k in range(4):
            np.add.at(full, (np.arange(len(points)), joints[:, k]), weights[:, k])
        return points, full / full.sum(1, keepdims=True)

    toad = next(m for m in doc['meshes'] if m['name'] == 'Toad')['primitives'][0]
    points, full = read(toad)
    piece = pieces(points, glb.accessor(toad['indices']).astype(int).reshape(-1, 3))
    body = piece == np.bincount(piece).argmax()
    eyes, ridge = [], None
    for p in np.unique(piece[~body]):
        own = piece == p
        if (full[own, head] < RIGID).any():
            continue
        centre = (points[own].min(0) + points[own].max(0)) / 2
        extent = np.ptp(points[own], axis=0)
        if extent.max() < 0.2:
            eyes.append((centre, extent.max() / 2))
        else:
            ridge = points[own]
    if len(eyes) != 2 or ridge is None:
        raise SystemExit(f'expected two eyeballs and one ridge strip rigid on Head, found {len(eyes)}, '
                         f'{ridge is not None}: already patched, or another mesh')
    skin_points, skin_weights = points[body], full[body]
    done = set()
    for mesh in doc['meshes']:
        if not mesh['name'].startswith('Toad'):
            continue
        for primitive in mesh['primitives']:
            at = primitive['attributes']
            if at['JOINTS_0'] in done or not doc['materials'][primitive['material']]['name'].startswith('Toad'):
                continue
            done.add(at['JOINTS_0'])
            points, full = read(primitive)
            rigid = full[:, head] > RIGID
            new = {}
            ball = np.zeros(len(points), bool)
            for centre, radius in eyes:
                ball |= rigid & (np.linalg.norm(points - centre, axis=1) < radius * 1.12)
            strip = rigid & ~ball
            for i in np.flatnonzero(strip):
                strip[i] = np.linalg.norm(ridge - points[i], axis=1).min() < 0.012
            for chosen, rule in ((ball, EYEBALL), (strip, RIDGE)):
                rows = np.flatnonzero(chosen)
                new.update(zip(rows, follow(points[rows], skin_points, skin_weights, **rule)))
            jo, js, jk, _, _ = layout(doc, at['JOINTS_0'], start); wo, ws, wk, _, _ = layout(doc, at['WEIGHTS_0'], start)
            if wk != np.float32:
                raise SystemExit('float weights expected')
            for i, row in new.items():
                order = np.argsort(row)[::-1][:4]
                w = row[order].astype(np.float32); order[w == 0] = 0
                data[jo + i * js:jo + i * js + 4 * jk.itemsize] = order.astype(jk).tobytes()
                data[wo + i * ws:wo + i * ws + 16] = w.tobytes()
            print(f'PATCHED {mesh["name"]}: eyeballs {int(ball.sum())}, ridge {int(strip.sum())} of {len(points)} vertices')
    Path(target).write_bytes(data)
    if not compare(source, target):
        raise SystemExit('the patch changed more than joints and weights')


if __name__ == '__main__':
    if sys.argv[1] == '--compare':
        sys.exit(0 if compare(*sys.argv[2:4]) else 1)
    main(*sys.argv[1:3])
