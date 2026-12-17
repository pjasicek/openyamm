"""Read-only: report, per clip, the right-hand finger rotation keys of a GLB at given times.

Usage: python3 finger_keys.py <glb> [time ...]
"""
import json
import struct
import sys

import numpy as np

COMP = {5126: np.float32, 5123: np.uint16, 5125: np.uint32, 5121: np.uint8}
NCOMP = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4}


def load(path):
    data = open(path, 'rb').read()
    jlen = struct.unpack_from('<I', data, 12)[0]
    gltf = json.loads(data[20:20 + jlen])
    off = 20 + jlen
    blen = struct.unpack_from('<I', data, off)[0]
    binb = data[off + 8:off + 8 + blen]
    return gltf, binb


def acc(gltf, binb, i):
    a = gltf['accessors'][i]
    bv = gltf['bufferViews'][a['bufferView']]
    n = NCOMP[a['type']]
    dt = COMP[a['componentType']]
    start = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    arr = np.frombuffer(binb, dtype=dt, count=a['count'] * n, offset=start)
    return arr.reshape(a['count'], n) if n > 1 else arr


def angle(q, q0):
    d = abs(float(np.dot(q / np.linalg.norm(q), q0 / np.linalg.norm(q0))))
    return np.degrees(2 * np.arccos(min(1.0, d)))


def main():
    gltf, binb = load(sys.argv[1])
    times = [float(t) for t in sys.argv[2:]] or [0.0]
    nodes = gltf['nodes']
    fingers = [i for i, n in enumerate(nodes) if n.get('name', '').startswith('B_R_Finger')]
    print('finger nodes:', [nodes[i]['name'] for i in fingers])
    for anim in gltf.get('animations', []):
        keyed = {}
        for ch in anim['channels']:
            t = ch['target']
            if t.get('node') in fingers and t['path'] == 'rotation':
                s = anim['samplers'][ch['sampler']]
                keyed[t['node']] = (acc(gltf, binb, s['input']), acc(gltf, binb, s['output']))
        row = []
        for ni in fingers:
            rest = np.array(nodes[ni].get('rotation', [0, 0, 0, 1]), dtype=float)
            if ni not in keyed:
                continue
            ts, qs = keyed[ni]
            vals = []
            for t in times:
                k = int(np.argmin(np.abs(ts - t)))
                vals.append('%5.1f' % angle(qs[k].astype(float), rest))
            spread = max(angle(q.astype(float), qs[0].astype(float)) for q in qs)
            row.append('%s[%s|span %.1f]' % (nodes[ni]['name'][-2:], ','.join(vals), spread))
        print('%-12s keyed %2d/%d  %s' % (anim.get('name'), len(keyed), len(fingers), ' '.join(row[:6])))


main()
