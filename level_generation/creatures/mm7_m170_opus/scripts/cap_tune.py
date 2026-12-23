"""cap_tune.py [check]: looks at the robe from 24 sides and three heights in many frames; where the hem floor (hemcap.py) shows through the cloth, its points move inward, at last the triangle is left out. -> work/hemcap.npz"""
import bpy, sys
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); from hemcap import hemcap, TUNED
a = sys.argv[sys.argv.index('--') + 1:]; g = dict(np.load(P / 'work/rig.npz')); c = np.load(P / 'work/clips.npz'); V, W, T = g['v'], g['w'], g['f']; PT = np.array([str(x) for x in g['parts']])[g['part']]; fp = PT[T[:, 0]]; cloth = T[np.isin(fp, ('Skirt', 'Tunic'))]
FR = [('Standing', f) for f in (0, 30, 60)] + [('Walk', f) for f in range(0, 31, 3)] + [('Run', f) for f in range(0, 18, 2)] + [(k, f) for k in ('Attack', 'Shoot', 'Cast', 'Hit', 'Fidget') for f in range(0, len(c[k + '|R']), 6)]
if 'all' in a: FR = [(k, f) for k in ('Standing', 'Walk', 'Run', 'Attack', 'Shoot', 'Cast', 'Hit', 'Fidget') for f in range(0, len(c[k + '|R']), 2)]
pose = []
for k, f in FR: A = c[k + '|R'][f] @ g['R'].transpose(0, 2, 1); t = c[k + '|p'][f] - np.einsum('jab,jb->ja', A, g['pos']); X = np.einsum('vj,jab,vb->va', W, A, V, optimize=True) + W @ t; pose.append((A, t, X, BVHTree.FromPolygons(X.tolist(), cloth.tolist())))
B = np.array([(i / 8, j / 8, 1 - i / 8 - j / 8) for i in range(9) for j in range(9 - i)]); DIR = [Vector((np.cos(x) * np.cos(e), np.sin(x) * np.cos(e), np.sin(e))) for x in np.arange(24) * np.pi / 12 for e in (.03, .2, .45)]
def seen(fac, lost):
    drop, v, w, tri = hemcap(g, fac=fac, lost=lost); bad = {}
    for (k, f), (A, t, X, tr) in zip(FR, pose):
        Y = np.einsum('vj,jab,vb->va', w, A, v, optimize=True) + w @ t; Q = Y[tri]; N = np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]
        for i in range(len(tri)):
            D = [d for d in DIR if d.dot(N[i]) > .02]; m = sum(any(tr.ray_cast(Vector(q), d)[0] is None for d in D) for q in B @ Q[i])
            if m: bad.setdefault(i, []).append((m, k, f))
    return {i: x for i, x in bad.items() if sum(y[0] for y in x) >= 5}, tri      # fewer: one sample on the rim itself, in one frame
K = 24; fac = np.ones(K); lost = set()
if 'check' in a: q = np.load(TUNED); bad, tri = seen(q['fac'], set(np.atleast_1d(q['lost']).astype(int).tolist())); print('CHECK', len(FR), 'frames, triangles that show:', {i: (len(x), max(x)) for i, x in bad.items()}); sys.exit()
for rnd in range(9):
    bad, tri = seen(fac, lost); print('round', rnd, 'showing', {i: (len(x), max(x)) for i, x in bad.items()}, flush=True)
    if not bad: break
    idx = [i for i in range(24 + 68) if i not in lost]
    for i in bad:
        pts = [x for x in tri[i] if x < K]
        for x in pts: fac[x] = max(fac[x] * .9, .45)
        if rnd >= 4 and len(bad[i]) > 0: lost.add(idx[i])
np.savez(TUNED, fac=fac, lost=sorted(lost)); print('TUNED', fac.round(2).tolist(), sorted(lost))
