"""Prop frame probe for gates.json: the prop's shaft axis and extent in Xbase coordinates (its own vertices, rigid on
Xbase), and the hand joints in Xbase coordinates at bind. Usage: prop_frame_probe.py <body glb> <prop glb>"""
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / 'tools'))
from build_actor_lods import read_glb  # noqa: E402

TY = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}


def acc(doc, binary, i):
    a = doc['accessors'][i]
    v = doc['bufferViews'][a['bufferView']]
    off = v.get('byteOffset', 0) + a.get('byteOffset', 0)
    n = NC[a['type']]
    dt = np.dtype(TY[a['componentType']])
    arr = np.frombuffer(bytes(binary[off:off + a['count'] * n * dt.itemsize]), dt)
    return arr.reshape(a['count'], n) if n > 1 else arr


bdoc, bbin = read_glb(Path(sys.argv[1]))
pdoc, pbin = read_glb(Path(sys.argv[2]))
P = np.concatenate([acc(pdoc, pbin, p['attributes']['POSITION']) for p in pdoc['meshes'][0]['primitives']]).astype(float)
c = P.mean(0)
w, v = np.linalg.eigh(np.cov((P - c).T))
ax = v[:, -1]
t = (P - c) @ ax
print('prop centre', c.round(4), 'axis', ax.round(4), 'extent', t.min().round(3), t.max().round(3))
r = np.linalg.norm((P - c) - np.outer(t, ax), axis=1)
for lo in np.linspace(t.min(), t.max(), 12):
    s = (t >= lo) & (t < lo + (t.max() - t.min()) / 12)
    print(f'  t {lo:+.3f}: radius p90 {np.percentile(r[s], 90) * 1000 if s.any() else 0:.1f} mm, n {s.sum()}')
names = [n.get('name') for n in bdoc['nodes']]
skin = bdoc['skins'][0]
jn = [names[k] for k in skin['joints']]
IBM = acc(bdoc, bbin, skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float)
W = {n: np.linalg.inv(IBM[i]) for i, n in enumerate(jn)}
X = IBM[jn.index('Xbase')]
for n in ('Bip01 R Hand', 'Bip01 L Hand', 'Bip01 R Middle', 'Bip01 L Middle'):
    if n in W:
        p = X @ W[n][:, 3]
        print(n, 'in Xbase', p[:3].round(4), 'along shaft', float((p[:3] - c) @ ax))
