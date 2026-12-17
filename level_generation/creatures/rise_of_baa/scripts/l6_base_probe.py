#!/usr/bin/env python3
"""Lane L6: what a base GLB holds, for the R prep: meshes (triangles, materials), materials with image sizes, KHR
variants, head-like joints, sockets, clips, and which joints weight each LOD0 triangle group most (top 12).
Usage: l6_base_probe.py <glb>"""
import io
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / 'tools'))
from build_actor_lods import read_glb  # noqa: E402

TY = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}


def acc(doc, binary, i):
    a = doc['accessors'][i]
    bv = doc['bufferViews'][a['bufferView']]
    dt = np.dtype(TY[a['componentType']])
    n = NC[a['type']]
    off = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    stride = bv.get('byteStride', 0)
    if stride and stride != dt.itemsize * n:
        rows = [np.frombuffer(binary, dt, n, off + k * stride) for k in range(a['count'])]
        return np.array(rows)
    return np.frombuffer(binary, dt, a['count'] * n, off).reshape(a['count'], n)


path = Path(sys.argv[1])
doc, binary = read_glb(path)
names = [n.get('name', '') for n in doc['nodes']]
print(path.name)
for m in doc['meshes']:
    tris = sum(doc['accessors'][p['indices']]['count'] // 3 for p in m['primitives'])
    mats = [doc['materials'][p['material']]['name'] for p in m['primitives'] if 'material' in p]
    print(f'  mesh {m.get("name")}: {tris} tris, prims {len(m["primitives"])}, materials {mats}')
for i, img in enumerate(doc.get('images', [])):
    bv = doc['bufferViews'][img['bufferView']]
    data = binary[bv.get('byteOffset', 0):bv.get('byteOffset', 0) + bv['byteLength']]
    print(f'  image {i} {img.get("name")}: {Image.open(io.BytesIO(data)).size}')
variants = doc.get('extensions', {}).get('KHR_materials_variants', {}).get('variants', [])
print('  variants', [v['name'] for v in variants])
joints = [names[j] for j in doc['skins'][0]['joints']]
print('  joints', len(joints), 'head-like', [j for j in joints if any(k in j.lower() for k in ('head', 'neck', 'jaw',
                                                                                             'crown', 'hat', 'hair'))])
print('  sockets', [n for n in names if n.lower().startswith('socket') or n.startswith('X')])
print('  clips', [a['name'] for a in doc.get('animations', [])])
lod0 = doc['meshes'][0]
for pi, pr in enumerate(lod0['primitives']):
    J = acc(doc, binary, pr['attributes']['JOINTS_0']).astype(int)
    W = acc(doc, binary, pr['attributes']['WEIGHTS_0']).astype(float)
    if W.dtype != float or W.max() > 1.5:
        W = W / W.max()
    idx = acc(doc, binary, pr['indices']).reshape(-1, 3)
    dom = J[np.arange(len(J)), W.argmax(1)]
    c = Counter(dom[idx[:, 0]])
    pos = acc(doc, binary, pr['attributes']['POSITION'])
    print(f'  prim {pi}: bbox min {pos.min(0).round(3)} max {pos.max(0).round(3)}; top joints by tris',
          [(joints[j], n) for j, n in c.most_common(12)])
