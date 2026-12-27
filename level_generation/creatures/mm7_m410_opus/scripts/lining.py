"""lining.py (Blender) <in.glb> <LOD0..LOD3> <out.json>: the faces whose BACK the game would have to show (rule of opus_wave/see_through.py: the ray meets a back first and no front within 25 mm), counted with finer rays over the moments below. add_lining.py puts reversed copies there."""
import json, math, re, sys
from pathlib import Path
import numpy as np
src = Path(__file__).resolve().parents[2] / 'opus_wave/see_through.py'; A = sys.argv[sys.argv.index('--') + 1:]; sys.argv = ['x', '--', A[0]]
t = src.read_text(); exec(compile(t[:t.index("for m in d['meshes']:")], 'see_through', 'exec'))      # its reader, pose() and bones
STEP = .007 if A[1] in ('LOD0', 'LOD1') else .009; DIR = [(r, e) for e in (-20, 5, 35) for r in range(0, 360, 30)] + [(180, 60), (0, -50)]
MOM = dict(Standing=(.25,), Walking=(.25, .75), Jog=(.25,), Sprint=(.75,), Attack=(.2, .35, .5), Hit=(.35,), Fidget=(.35, .65), Death=(.35, 1.), Dead=(1.,))
base = next(m for m in d['meshes'] if m['name'] == 'M410'); m = base if A[1] == 'LOD0' else d['meshes'][base['extras']['openyamm_lods'][int(A[1][3]) - 1]]; P, F, J, W, K_, o = [], [], [], [], [], 0
for i, p in enumerate(m['primitives']):
    q = p['attributes']; v = acc(q['POSITION']); f = acc(p['indices']).reshape(-1, 3).astype(int); P.append(v); F.append(f + o); J.append(acc(q['JOINTS_0'])); W.append(acc(q['WEIGHTS_0']) / (255 if d['accessors'][q['WEIGHTS_0']]['componentType'] == 5121 else 1)); K_ += [(i, k) for k in range(len(f))]; o += len(v)
P, F, J, W = map(np.concatenate, (P, F, J, W)); n = np.zeros(len(F), int); rays = 0
for an in d['animations']:
    end = max(acc(s['input'])[-1, 0] for s in an['samplers'])
    for k in MOM.get(an['name'], ()):
        X = np.einsum('vk,vkab,vb->va', W, pose(an, end * k)[J][:, :, :3], np.c_[P, np.ones(len(P))]); tr = BVHTree.FromPolygons(X.tolist(), F.tolist()); fn = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]])
        for az, el in DIR:
            z, e = math.radians(az), math.radians(el); D = -np.array([math.sin(z) * math.cos(e), math.sin(e), math.cos(z) * math.cos(e)]); u = np.cross(D, [0, 1, 0]); u /= np.linalg.norm(u); w = np.cross(u, D); U, V = X @ u, X @ w; s0 = (X @ D).min() - .1
            for x in np.arange(U.min(), U.max(), STEP):
                for y in np.arange(V.min(), V.max(), STEP):
                    O = u * x + w * y + D * s0; h = tr.ray_cast(O, D); rays += 1
                    if h[2] is None or fn[h[2]] @ D <= 0: continue
                    d0 = dist = h[3]; f0 = h[2]; ok = any(fn[q[2]] @ D < 0 for q in tr.find_nearest_range(h[0], .001))
                    for _ in range(0 if ok else 8):
                        h = tr.ray_cast(O + D * (dist + 1e-4), D)
                        if h[2] is None: break
                        dist += h[3] + 1e-4
                        if fn[h[2]] @ D <= 0: ok = dist - d0 < .025; break
                    if not ok: n[f0] += 1
print('LINING', A[1], 'rays', rays, 'holes', int(n.sum()), 'faces', int((n > 0).sum())); json.dump([[*K_[i], int(n[i])] for i in np.argsort(-n) if n[i] > 0], open(A[2], 'w'))
