"""cover.py [clip...]: what lies under a layer at rest must stay under it. Rays leave the bone's axis through each hidden point of the lower layer; the depth is how far that point stands outside the layer above. Blender (BVH)."""
import os, sys; os.environ['MIR'] = '0'
import numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); PN = [str(x) for x in g['parts']]; N = [str(x) for x in g['names']]; V, W, F, part = g['v'], g['w'], g['f'], g['part']; fp = part[F[:, 0]]
J, BR = g['pos'], g['R']; dark = np.array([str(x) for x in g['mats']])[g['mat']] == 'dark'
args = sys.argv[sys.argv.index('--') + 1:] or ['Attack', 'Death', 'Hit', 'Walking', 'Running', 'Fidget', 'Standing']
def pose(R, p): A = R @ BR.transpose(0, 2, 1); q = p - np.einsum('jab,jb->ja', A, J); return np.einsum('vj,jab,vb->va', W, A, V, optimize=True) + W @ q
def tree(v, n): return BVHTree.FromPolygons(v.tolist(), [t.tolist() for t in F[(fp == PN.index(n)) & ~dark]])
def out(v, tr, d, s, back):                                 # metres outside, per point, along its direction d; back = how far inside the ray may begin
    res = np.full(len(s), np.nan)
    for i in range(len(s)):
        q = Vector(v[s[i]]); e = Vector(d[i]); h = tr.ray_cast(q, e, .06)[0]
        if h is not None: res[i] = -(h - q).length
        else: k = tr.ray_cast(q, -e, back[i])[0]; res[i] = (k - q).length if k is not None else np.nan
    return res
def radial(v, a, b, s): ax = b - a; u = (v[s] - a) @ ax / (ax @ ax); d = v[s] - a - u[:, None] * ax; r = np.linalg.norm(d, axis=1); return d / r[:, None], r * .95
def report(cl, name, L, n): L = np.array(L) * 1000; b_ = np.nonzero(L > .5)[0]; print(f'COVER {cl} {name}: {n} points, worst {L.max():.1f} mm;', ', '.join(f'{f}:{L[f]:.0f}' for f in b_[:24]))
jobs = []
for s_ in 'LR':
    a, b = N.index(f'B_{s_}_UpperArm'), N.index(f'B_{s_}_Forearm')
    for lo, m in ((f'Mail.{s_}', ~dark), ('Tunic', dark)):       # the mail, and the dark cap inside the sleeve
        s = np.unique(F[(fp == PN.index(lo)) & m]); s = s[V[s, 0] * J[a][0] > .02] if lo == 'Tunic' else s; d, r = radial(V, J[a], J[b], s); o = out(V, tree(V, 'Tunic'), d, s, r); jobs.append((f'{lo}{" cap" if lo == "Tunic" else ""} {s_} under the short sleeve', 'Tunic', s[o < -.0005], ('radial', a, b)))
sp = N.index('B_Spine1')
for lo in ('Tunic', 'Strap', 'Coif', 'Skin'):                 # what the collar covers
    s = np.unique(F[fp == PN.index(lo)]); s = s[V[s, 2] > 1.20]; tr = tree(V, 'Gorget'); d = np.array([np.array(tr.find_nearest(Vector(V[x]))[1]) for x in s]); w = V[s] - np.array([0, -.022, 1.20]); w /= np.linalg.norm(w, axis=1)[:, None]; d = np.where((d * w).sum(1)[:, None] > 0, d, -d); o = out(V, tr, d, s, np.full(len(s), .0)); k = o < -.0005; jobs.append((f'{lo} under the collar', 'Gorget', s[k], ('fixed', d[k])))
for cl in args:
    R, p = c[cl + '|R'], c[cl + '|p']; res = [[] for _ in jobs]; v_ = [pose(R[f], p[f]) for f in range(len(R))]
    for f, v in enumerate(v_):
        for i, (nm, up, s, how) in enumerate(jobs):
            if how[0] == 'radial': d, r = radial(v, p[f][how[1]], p[f][how[2]], s)
            else: d, r = how[1] @ (R[f][sp] @ BR[sp].T).T, np.full(len(s), .035)
            o = out(v, tree(v, up), d, s, r); res[i].append(np.nanmax(np.r_[o, -1]))
    for (nm, up, s, how), L in zip(jobs, res): report(cl, nm, L, len(s))
print('COVER done')
