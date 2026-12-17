#!/usr/bin/env python3
"""rob_prophet: find the base's sun-ray crown. Connected pieces (welded by position) of every mesh in the base GLB,
with triangle count, dominant joint, bounding box; writes review/crown/components_<mesh>.json and a picture of the
LOD0 head pieces (front and side scatter, coloured per piece) to review/crown/head_pieces.png.
Usage: crown_components.py [glb]   (default base/mm7_m174.glb)"""
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parents[2] / 'tools'))
from build_actor_lods import read_glb  # noqa: E402

TY = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}


def acc(doc, binary, i):
    a = doc['accessors'][i]
    bv = doc['bufferViews'][a['bufferView']]
    dt = np.dtype(TY[a['componentType']])
    n = NC[a['type']]
    off = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    assert not bv.get('byteStride') or bv['byteStride'] == dt.itemsize * n
    return np.frombuffer(binary, dt, a['count'] * n, off).reshape(a['count'], n)

path = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / 'base' / 'mm7_m174.glb'
doc, binary = read_glb(path)
names = [n.get('name', '') for n in doc['nodes']]
joints = [names[j] for j in doc['skins'][0]['joints']]
out_dir = HERE / 'review' / 'crown'
out_dir.mkdir(parents=True, exist_ok=True)


def pieces(pos, tri):
    key = np.round(pos, 5)
    _, weld = np.unique(key, axis=0, return_inverse=True)
    weld = weld.reshape(-1)
    parent = np.arange(weld.max() + 1)

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for t in tri:
        a, b, c = (find(weld[v]) for v in t)
        parent[b] = a
        parent[find(c)] = a
    root = np.array([find(weld[t[0]]) for t in tri])
    _, comp = np.unique(root, return_inverse=True)
    return comp


summary = {}
for mi, mesh in enumerate(doc['meshes']):
    pr = mesh['primitives'][0]
    pos = acc(doc, binary, pr['attributes']['POSITION']).astype(float)
    tri = acc(doc, binary, pr['indices']).reshape(-1, 3).astype(int)
    J = acc(doc, binary, pr['attributes']['JOINTS_0']).astype(int)
    W = acc(doc, binary, pr['attributes']['WEIGHTS_0']).astype(float)
    dom = J[np.arange(len(J)), W.argmax(1)]
    comp = pieces(pos, tri)
    rows = []
    for k in range(comp.max() + 1):
        t = tri[comp == k]
        v = np.unique(t)
        jn = Counter(dom[v]).most_common(1)[0][0]
        rows.append({'piece': k, 'tris': int(len(t)), 'joint': joints[jn],
                     'min': pos[v].min(0).round(3).tolist(), 'max': pos[v].max(0).round(3).tolist()})
    rows.sort(key=lambda r: -r['max'][1])
    summary[mesh.get('name')] = rows
    (out_dir / f'components_{mesh.get("name")}.json').write_text(json.dumps(rows, indent=1))
    if mi == 0:
        print(mesh.get('name'), len(rows), 'pieces; highest 25:')
        for r in rows[:25]:
            print('  ', r)
        # scatter of the head pieces (y > 1.35): front (x, y) and side (z, y)
        img = Image.new('RGB', (1000, 520), 'white')
        d = ImageDraw.Draw(img)
        rng = np.random.default_rng(3)
        cols = {k: tuple(int(c) for c in rng.integers(0, 200, 3)) for k in range(comp.max() + 1)}
        for t, k in zip(tri, comp):
            c = pos[t].mean(0)
            if c[1] < 1.35:
                continue
            for ox, ax in ((0, 0), (500, 2)):
                x = ox + 250 + c[ax] * 900
                y = 500 - (c[1] - 1.35) * 1300
                d.point((x, y), fill=cols[k])
        for r in rows[:25]:
            if r['max'][1] > 1.35:
                c = (np.array(r['min']) + np.array(r['max'])) / 2
                d.text((250 + c[0] * 900, 500 - (c[1] - 1.35) * 1300), str(r['piece']), fill='black')
        img.save(out_dir / 'head_pieces.png')
