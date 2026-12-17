"""Read-only: parent and keyed-rotation span of named nodes per clip, plus which joints weight the hand's skin.

Usage: python3 node_keys.py <glb> <node name> [...]
"""
import json
import struct
import sys

import numpy as np

COMP = {5126: np.float32, 5123: np.uint16, 5125: np.uint32, 5121: np.uint8}
NCOMP = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}


def load(path):
    data = open(path, 'rb').read()
    jlen = struct.unpack_from('<I', data, 12)[0]
    gltf = json.loads(data[20:20 + jlen])
    off = 20 + jlen
    blen = struct.unpack_from('<I', data, off)[0]
    return gltf, data[off + 8:off + 8 + blen]


def acc(gltf, binb, i):
    a = gltf['accessors'][i]
    bv = gltf['bufferViews'][a['bufferView']]
    n = NCOMP[a['type']]
    dt = COMP[a['componentType']]
    start = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    stride = bv.get('byteStride')
    item = np.dtype(dt).itemsize * n
    if stride and stride != item:
        raw = np.frombuffer(binb, dtype=np.uint8, count=stride * a['count'], offset=start)
        raw = raw.reshape(a['count'], stride)[:, :item].copy()
        arr = raw.view(dt)
    else:
        arr = np.frombuffer(binb, dtype=dt, count=a['count'] * n, offset=start)
    arr = arr.reshape(a['count'], n)
    if a.get('normalized') and dt in (np.uint8, np.uint16):
        arr = arr / float(np.iinfo(dt).max)
    return arr


def qang(a, b):
    d = abs(float(np.dot(a / np.linalg.norm(a), b / np.linalg.norm(b))))
    return np.degrees(2 * np.arccos(min(1.0, d)))


def main():
    gltf, binb = load(sys.argv[1])
    nodes = gltf['nodes']
    parent = {}
    for i, n in enumerate(nodes):
        for c in n.get('children', []):
            parent[c] = i
    names = {n.get('name'): i for i, n in enumerate(nodes)}
    for name in sys.argv[2:]:
        ni = names[name]
        print('%s parent %s' % (name, nodes[parent[ni]].get('name') if ni in parent else None))
        for anim in gltf['animations']:
            for ch in anim['channels']:
                t = ch['target']
                if t.get('node') == ni and t['path'] in ('rotation', 'translation'):
                    s = anim['samplers'][ch['sampler']]
                    out = acc(gltf, binb, s['output']).astype(float)
                    if t['path'] == 'rotation':
                        span = max(qang(q, out[0]) for q in out)
                        print('  %-10s rot span %.1f deg (%d keys)' % (anim['name'], span, len(out)))
                    else:
                        span = float(np.max(np.linalg.norm(out - out[0], axis=1)))
                        print('  %-10s pos span %.4f (%d keys)' % (anim['name'], span, len(out)))
    # which joints carry weight on the vertices most weighted to B_R_Hand / fingers, LOD0 skinned meshes
    for si, skin in enumerate(gltf.get('skins', [])):
        joints = skin['joints']
        jn = [nodes[j].get('name', '') for j in joints]
        meshes = [n for n in nodes if n.get('skin') == si and 'mesh' in n]
        for mn in meshes:
            mesh = gltf['meshes'][mn['mesh']]
            totals = {}
            for prim in mesh['primitives']:
                at = prim['attributes']
                if 'JOINTS_0' not in at:
                    continue
                J = acc(gltf, binb, at['JOINTS_0']).astype(int)
                W = acc(gltf, binb, at['WEIGHTS_0']).astype(float)
                hand = np.zeros(len(J), bool)
                for k in range(4):
                    hand |= np.array([jn[j].startswith('B_R_Finger') for j in J[:, k]]) & (W[:, k] > 0.3)
                for k in range(4):
                    for j, w in zip(J[hand, k], W[hand, k]):
                        if w > 0.01:
                            totals[jn[j]] = totals.get(jn[j], 0) + w
            if totals:
                top = sorted(totals.items(), key=lambda x: -x[1])[:12]
                print('skin %d mesh %s finger-vertex joints: %s' % (si, mn.get('name'),
                      ', '.join('%s %.0f' % t for t in top)))


main()
