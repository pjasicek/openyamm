"""Numpy skinning helpers of the fire elemental checks: the joint matrices of a clip at a time (step sampling of the
keys, as the checks sample on key times) and a skinned primitive."""
import numpy as np


def qm(q):
    x, y, z, w = q / np.linalg.norm(q)
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def pose_mats(g, clip, t):
    d = g.doc; nodes = d['nodes']
    parent = {c: i for i, n in enumerate(nodes) for c in n.get('children', [])}
    trs = {i: [np.array(n.get('translation', [0, 0, 0]), float), np.array(n.get('rotation', [0, 0, 0, 1]), float),
               np.array(n.get('scale', [1, 1, 1]), float)] for i, n in enumerate(nodes)}
    if clip != 'rest':
        anim = next(a for a in d['animations'] if a['name'] == clip)
        for ch in anim['channels']:
            s = anim['samplers'][ch['sampler']]
            tt = g.accessor(s['input']); vv = g.accessor(s['output'])
            k = int(np.clip(np.searchsorted(tt, t - 1e-6), 0, len(tt) - 1))
            trs[ch['target']['node']][{'translation': 0, 'rotation': 1, 'scale': 2}[ch['target']['path']]] = vv[k]
    W = {}

    def world(i):
        if i not in W:
            tr, r, sc = trs[i]
            M = np.eye(4); M[:3, :3] = qm(r) * sc; M[:3, 3] = tr
            W[i] = world(parent[i]) @ M if i in parent else M
        return W[i]
    node = next(n for n in nodes if 'skin' in n and 'mesh' in n)
    skin = d['skins'][node['skin']]
    ibm = g.accessor(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
    mats = np.stack([world(j) @ ibm[k] for k, j in enumerate(skin['joints'])])
    prims = d['meshes'][node['mesh']]['primitives']
    return mats, prims, [d['materials'][p['material']]['name'] for p in prims]


def skinned(g, p, mats):
    P = g.accessor(p['attributes']['POSITION']); Ph = np.c_[P, np.ones(len(P))]
    J = g.accessor(p['attributes']['JOINTS_0']).astype(int); Wt = g.accessor(p['attributes']['WEIGHTS_0']).astype(float)
    out = np.zeros((len(P), 3))
    for k in range(4):
        out += Wt[:, k:k + 1] * np.einsum('nij,nj->ni', mats[J[:, k]], Ph)[:, :3]
    return out
