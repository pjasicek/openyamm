"""How deep (mm) the leather caps sink into the sleeves: per clip the worst frames, and which cap points are affected. cap_depth.py [clip ...]. Blender."""
import bpy, sys
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:]; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); V, W, B, BR, F, part = g['v'], g['w'], g['pos'], g['R'], g['f'], g['part']; PN = [str(x) for x in g['parts']]; vp = np.array(PN)[part]
for s in 'LR':
    cap = np.nonzero(vp == f'Cap.{s}')[0]; sl = np.isin(vp, [f'Sleeve.{s}', f'Shirt.{s}']); fs = F[sl[F].all(1)]; worst = np.zeros(len(cap))
    for cl in a or ['Standing', 'Walking', 'Running', 'Attack', 'Hit', 'Death', 'Fidget']:
        R, p = c[cl + '|R'], c[cl + '|p']; o = []
        for f in range(0, len(R), 1 if cl in ('Attack', 'Death', 'Hit') else 4):
            A = R[f] @ BR.transpose(0, 2, 1); t = p[f] - np.einsum('jab,jb->ja', A, B); v = np.einsum('vj,jab,vb->va', W, A, V, optimize=True) + W @ t; T = BVHTree.FromPolygons(v.tolist(), fs.tolist()); d = np.zeros(len(cap))
            for i, k in enumerate(cap):
                h, n, _, r = T.find_nearest(Vector(v[k]), .04)
                if h is not None and (Vector(v[k]) - h).dot(n) < 0: d[i] = r * 1000
            worst = np.maximum(worst, d); o.append((f, round(float(d.max()), 1), int((d > 1).sum())))
        print('CAP', s, cl, sorted(o, key=lambda x: -x[1])[:6])
    print('CAP', s, 'points', [(V[cap[i]].round(3).tolist(), round(float(worst[i]), 1)) for i in np.argsort(-worst)[:10]])
