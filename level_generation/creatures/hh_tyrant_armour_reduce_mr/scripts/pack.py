#!/usr/bin/env python3
"""Write a reduced part: the source part GLB (work/before/<part>.glb) with only the four LOD meshes' vertex data and
indices replaced from <lods.npz> (blend_lods.py); nodes, materials, images, mesh names and extras unchanged.
    pack.py <part> <lods.npz> <out.glb>"""
import sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'claude_shared/floor'))
sys.path.insert(0, str(HERE))
import glb_pose
from fit_parts import compact

part, lods, out = sys.argv[1], sys.argv[2], Path(sys.argv[3])
d = np.load(lods)
g = glb_pose.Glb(HERE.parent / 'work/before' / f'{part}.glb')
assert len(g.json['meshes']) == 4
for level, mesh in enumerate(g.json['meshes']):
    pos, lv, luv, ln, tl = (d[f'{k}{level}'] for k in ('pos', 'lv', 'luv', 'ln', 'tl'))
    # glTF vertices: unique (position, uv, normal) per corner
    key = np.concatenate([lv[:, None].astype(np.float64), np.round(luv, 7), np.round(ln, 6)], 1)
    uniq, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    inv = inv.reshape(-1)
    P = pos[lv[first]]
    U = luv[first]
    N = ln[first] / np.maximum(np.linalg.norm(ln[first], axis=1, keepdims=True), 1e-12)
    idx = inv[tl].astype(np.uint32).reshape(-1)
    prim = mesh['primitives'][0]
    assert len(mesh['primitives']) == 1
    a = prim['attributes']
    a['POSITION'] = g.append_accessor(P, 'VEC3')
    a['NORMAL'] = g.append_accessor(N, 'VEC3')
    a['TEXCOORD_0'] = g.append_accessor(U, 'VEC2')
    g.json['accessors'][a['TEXCOORD_0']].pop('min', None)
    g.json['accessors'][a['TEXCOORD_0']].pop('max', None)
    g.json['accessors'][a['NORMAL']].pop('min', None)
    g.json['accessors'][a['NORMAL']].pop('max', None)
    for k in ('POSITION', 'NORMAL', 'TEXCOORD_0'):
        g.json['bufferViews'][g.json['accessors'][a[k]]['bufferView']]['target'] = 34962
    small = idx.max() < 65536
    arr = idx.astype(np.uint16 if small else np.uint32)
    g.bin += b'\0' * (-len(g.bin) % 4)
    g.json['bufferViews'].append({'buffer': 0, 'byteOffset': len(g.bin), 'byteLength': arr.nbytes, 'target': 34963})
    g.bin += arr.tobytes()
    g.json['accessors'].append({'bufferView': len(g.json['bufferViews']) - 1,
                                'componentType': 5123 if small else 5125, 'count': int(arr.size), 'type': 'SCALAR'})
    g.json['buffers'][0]['byteLength'] = len(g.bin)
    prim['indices'] = len(g.json['accessors']) - 1
    print(part, 'LOD', level, len(tl), 'triangles', len(P), 'vertices')
out.parent.mkdir(parents=True, exist_ok=True)
tmp = out.with_suffix('.tmp.glb')
g.write(tmp)
compact(tmp, out)
tmp.unlink()
print('PACKED', out)
