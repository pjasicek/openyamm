"""hem_gate.py <clips.npz> [clip ...]: does the hem lining (ZHem) come through the skirt from inside? Per frame: lining triangles with a centre outside the skirt, and the deepest (mm)."""
import bpy, sys
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); from hemcap import hemcap; a = sys.argv[sys.argv.index('--') + 1:]; g = dict(np.load(P / 'work/rig.npz')); c = np.load(a[0]); V, W, T = g['v'], g['w'], g['f']; PT = np.array([str(x) for x in g['parts']])[g['part']]; fp = PT[T[:, 0]]; sk, zh = T[fp == 'Skirt'], T[fp == 'ZHem']
if 'old' in a: a.remove('old')
else:
    kw = {x.split('=')[0]: float(x.split('=')[1]) for x in a if '=' in x}; a = [x for x in a if '=' not in x]; drop, v, w, tri = hemcap(g, **kw); keep = np.flatnonzero(fp == 'ZHem'); keep = keep[~np.isin(keep, drop)]; print('cone', len(drop), 'disc', len(tri), 'radius', np.linalg.norm(v[:24] - v[24], axis=1).round(3).min(), np.linalg.norm(v[:24] - v[24], axis=1).round(3).max()); zh = np.r_[T[keep], tri + len(V)]; V = np.r_[V, v]; W = np.r_[W, w]
B = np.array([(1/3, 1/3, 1/3), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6), (.45, .45, .1), (.1, .45, .45), (.45, .1, .45)])
DIR = [Vector((np.cos(x) * .97, np.sin(x) * .97, .24)) for x in np.arange(24) * np.pi / 12]      # seen from the side or a little above: a free line of sight from the point
for k in a[1:] or sorted({x.split('|')[0] for x in c.files}):
    R, p = c[k + '|R'], c[k + '|p']; A = R @ g['R'].transpose(0, 2, 1); t = p - np.einsum('fjab,jb->fja', A, g['pos']); L = []; hit = {}
    for f in range(len(R)):
        X = np.einsum('vj,jab,vb->va', W, A[f], V, optimize=True) + W @ t[f]; tr = BVHTree.FromPolygons(X.tolist(), sk.tolist()); m = 0; n = set()
        for i, tri in enumerate(zh):
            for q in B @ X[tri]:
                h = tr.find_nearest(Vector(q), .08)
                if h[0] is None: continue
                d = (Vector(q) - h[0]).dot(h[1])
                if d > .0015 and d > .5 * h[3] and any(tr.ray_cast(Vector(q), D)[0] is None for D in DIR): n.add(i); m = max(m, d)
        L.append((len(n), round(m * 1000, 1))); [hit.__setitem__(i, hit.get(i, 0) + 1) for i in n]
    w = max(range(len(L)), key=lambda z: L[z][1]); print(f'== {k} lining outside the skirt in {sum(x[0] > 0 for x in L)} of {len(L)} frames, worst {w}: {L[w]}; triangles', sorted(hit.items(), key=lambda z: -z[1])[:12])
