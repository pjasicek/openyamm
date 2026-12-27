"""holes.py (Blender, check only) [clip:frame ...]: rays from all sides (24 directions round, 4 heights, 2 mm apart) that go through the figure although a face is there, because it is turned away (the game draws front faces only). Prints them per part; faces of the worst -> work/holes.json."""
import bpy, sys, json, math
import numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/frozen/rig.npz'); c = np.load(P / 'work/clips.npz'); names = [str(x) for x in g['parts']]; F = g['f']; fp = g['part'][F[:, 0]]; tot = {}; n_all = 0
rest = [(g['R'][j], g['pos'][j]) for j in range(len(g['pos']))]; w = g['w']
for spec in sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['Standing:0']:
    clip, f = spec.split(':'); f = int(f); V = np.zeros_like(g['v'])
    for j in range(len(rest)):
        k = w[:, j] > 0
        if k.any(): A = c[clip + '|R'][f, j] @ rest[j][0].T; V[k] += w[k, j][:, None] * ((g['v'][k] - rest[j][1]) @ A.T + c[clip + '|p'][f, j])
    T = BVHTree.FromPolygons([Vector(x) for x in V], [tuple(map(int, x)) for x in F]); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); fn /= np.maximum(np.linalg.norm(fn, axis=1), 1e-12)[:, None]; lo, hi = V.min(0), V.max(0); mid = (lo + hi) / 2
    for el in (-15, 0, 20, 40):
        for a in range(0, 360, 15):
            e, z = math.radians(el), math.radians(a); d = np.array([math.sin(z) * math.cos(e), -math.cos(z) * math.cos(e), math.sin(e)]); r = np.cross([0, 0, 1], d); r /= np.linalg.norm(r); u = np.cross(d, r); q = (V - mid); X, Y = q @ r, q @ u
            for x in np.arange(X.min(), X.max(), .004):
                for y in np.arange(Y.min(), Y.max(), .004):
                    o = Vector(mid + r * x + u * y + d * 3); dv = Vector(-d); back = []; hit = False
                    for _ in range(12):
                        h = T.ray_cast(o, dv)
                        if h[0] is None: break
                        if fn[h[2]] @ d > 0: hit = True; break
                        back.append(h[2]); o = h[0] + dv * 1e-5
                    n_all += hit or bool(back)
                    if back and not hit:
                        for i in back[-1:]: tot.setdefault(i, []).append((el, a))
P_ = {}
for i, v in tot.items(): P_.setdefault(names[fp[i]], []).append((len(v), i))
print('RAYS', n_all, 'through', sum(len(v) for v in tot.values()))
for n, v in sorted(P_.items(), key=lambda t: -sum(x[0] for x in t[1])): i = max(v)[1]; print('HOLE', n, 'rays', sum(x[0] for x in v), 'faces', len(v), 'directions', len({q for x in v for q in tot[x[1]]}), 'worst face at', g['v'][F[i]].mean(0).round(3))
(P / 'work/holes.json').write_text(json.dumps({int(k): len(v) for k, v in tot.items()}))
