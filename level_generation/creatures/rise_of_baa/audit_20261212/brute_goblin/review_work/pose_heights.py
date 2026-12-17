"""Read-only: skin a GLB's first skinned mesh at clip/time and report heights above the floor (y=0).

Usage: python3 pose_heights.py <glb> <clip> <time> [joint-prefix ...]
Prints the mesh's min y, and for each joint prefix the min/max y of the vertices whose main weight is on a
joint starting with that prefix, plus the world position of joints named in the prefixes.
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
        arr = raw.reshape(a['count'], stride)[:, :item].copy().view(dt)
    else:
        arr = np.frombuffer(binb, dtype=dt, count=a['count'] * n, offset=start)
    arr = arr.reshape(a['count'], n).astype(float)
    if a.get('normalized') and dt in (np.uint8, np.uint16):
        arr = arr / float(np.iinfo(dt).max)
    return arr


def qmat(q):
    x, y, z, w = q / np.linalg.norm(q)
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def slerp(a, b, f):
    if np.dot(a, b) < 0:
        b = -b
    r = a * (1 - f) + b * f
    return r / np.linalg.norm(r)


def sample(ts, vs, t, rot):
    if t <= ts[0]:
        return vs[0]
    if t >= ts[-1]:
        return vs[-1]
    k = int(np.searchsorted(ts, t)) - 1
    f = (t - ts[k]) / (ts[k + 1] - ts[k])
    return slerp(vs[k], vs[k + 1], f) if rot else vs[k] * (1 - f) + vs[k + 1] * f


def main():
    gltf, binb = load(sys.argv[1])
    clip, t = sys.argv[2], float(sys.argv[3])
    prefixes = sys.argv[4:]
    nodes = gltf['nodes']
    trs = [[np.array(n.get('translation', [0, 0, 0]), float), np.array(n.get('rotation', [0, 0, 0, 1]), float),
            np.array(n.get('scale', [1, 1, 1]), float)] for n in nodes]
    anim = [a for a in gltf['animations'] if a['name'] == clip][0]
    for ch in anim['channels']:
        tg = ch['target']
        s = anim['samplers'][ch['sampler']]
        ts = acc(gltf, binb, s['input'])[:, 0]
        vs = acc(gltf, binb, s['output'])
        k = {'translation': 0, 'rotation': 1, 'scale': 2}.get(tg['path'])
        if k is not None:
            trs[tg['node']][k] = sample(ts, vs, t, k == 1)
    parent = {}
    for i, n in enumerate(nodes):
        for c in n.get('children', []):
            parent[c] = i
    world = {}

    def wm(i):
        if i in world:
            return world[i]
        m = np.eye(4)
        m[:3, :3] = qmat(trs[i][1]) * trs[i][2]
        m[:3, 3] = trs[i][0]
        if i in parent:
            m = wm(parent[i]) @ m
        world[i] = m
        return m

    mnode = [i for i, n in enumerate(nodes) if 'skin' in n and 'mesh' in n][0]
    skin = gltf['skins'][nodes[mnode]['skin']]
    joints = skin['joints']
    ibm = acc(gltf, binb, skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
    jm = np.array([wm(j) @ ibm[k] for k, j in enumerate(joints)])
    names = [nodes[j].get('name', '') for j in joints]
    allp, allmain = [], []
    for prim in gltf['meshes'][nodes[mnode]['mesh']]['primitives']:
        at = prim['attributes']
        P = acc(gltf, binb, at['POSITION'])
        J = acc(gltf, binb, at['JOINTS_0']).astype(int)
        W = acc(gltf, binb, at['WEIGHTS_0'])
        Ph = np.c_[P, np.ones(len(P))]
        out = np.zeros((len(P), 3))
        for k in range(4):
            out += W[:, k:k + 1] * np.einsum('nij,nj->ni', jm[J[:, k]], Ph)[:, :3]
        allp.append(out)
        allmain.append(J[np.arange(len(J)), np.argmax(W, axis=1)])
    P = np.vstack(allp)
    main_j = np.concatenate(allmain)
    print('%s %s t=%.3f: mesh min y %.3f max y %.3f' % (sys.argv[1].split('/')[-1], clip, t, P[:, 1].min(),
                                                         P[:, 1].max()))
    for pre in prefixes:
        sel = np.array([names[j].startswith(pre) for j in main_j])
        if sel.any():
            print('  verts on %-14s n=%5d  min y %.3f  max y %.3f' % (pre, sel.sum(), P[sel, 1].min(), P[sel, 1].max()))
        for k, j in enumerate(joints):
            if names[k] == pre:
                print('  joint %-14s at y %.3f' % (pre, wm(j)[1, 3]))
    ball = np.array([names[j] == 'Flail_Ball' for j in main_j])
    if ball.any():
        other = ~np.array([names[j].startswith('Flail') for j in main_j])
        c = P[ball].mean(axis=0)
        r = np.linalg.norm((P[ball] - c)[:, [0, 2]], axis=1).max()
        under = other & (np.linalg.norm((P - c)[:, [0, 2]], axis=1) < r * 0.6)
        if under.any():
            top = P[under, 1].max()
            jn = names[main_j[under][np.argmax(P[under, 1])]]
            print('  ball bottom %.3f, highest body vertex under it %.3f (%s): gap %.3f' %
                  (P[ball, 1].min(), top, jn, P[ball, 1].min() - top))
        else:
            print('  ball bottom %.3f, nothing of the body under it' % P[ball, 1].min())


main()
