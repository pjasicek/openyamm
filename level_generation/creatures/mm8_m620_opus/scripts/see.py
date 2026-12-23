"""Holes as the game shows them (front faces only), on work/rig.npz + clips.npz, after mm8_m412_opus/scripts/see_through.py: a ray that meets a
back face first and no front face within 25 mm behind it looks through the model.  see.py [prune] [clip ...]
prune: lining faces that no ray of a much denser set reaches are removed first (rig.npz and rigged.blend)."""
import bpy, sys, math
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; prune = 'prune' in a; a = [x for x in a if x != 'prune']; g = dict(np.load(P / 'work/rig.npz')); c = np.load(P / 'work/clips.npz'); N = [str(x) for x in g['names']]; PT = np.array([str(x) for x in g['parts']]); clips = a or sorted({x.split('|')[0] for x in c.files})
def pose(k, f): A = c[k + '|R'][f] @ g['R'].transpose(0, 2, 1); t = c[k + '|p'][f] - np.einsum('jab,jb->ja', A, g['pos']); return np.einsum('vj,jab,vb->va', g['w'], A, g['v'], optimize=True) + g['w'] @ t
def views(dirs): return [-np.array([math.sin(math.radians(z)) * math.cos(math.radians(e)), -math.cos(math.radians(z)) * math.cos(math.radians(e)), math.sin(math.radians(e))]) for z, e in dirs]
G = [(r, e) for e in (-25, 15) for r in range(0, 360, 60)] + [(0, -60), (0, 60)]; GD = [(r + (22 if e == -15 else 0), e) for e in (-50, -15, 25) for r in range(0, 360, 45)] + [(0, -85), (0, 80)]
def edges():                                              # torn edges and borders: a ray within 4 mm of one is a sliver, not a hole
    E_ = {}
    for f in g['f'][g['inner'][g['f']].max(1) == 0]:
        for x, y in zip(f, np.roll(f, -1)): E_[(min(x, y), max(x, y))] = E_.get((min(x, y), max(x, y)), 0) + 1
    return np.array([e for e, k in E_.items() if k == 1])
def border(X):
    from mathutils.kdtree import KDTree
    q = np.concatenate([X[BE[:, 0]] * (1 - s) + X[BE[:, 1]] * s for s in np.linspace(0, 1, 9)]); k = KDTree(len(q)); [k.insert(x, i) for i, x in enumerate(q)]; k.balance(); return k
def shoot(F, dirs, step, frames):
    global BE; BE = edges(); n = len(F); front = np.zeros(n, int); holes = {}; rays = 0
    for k in clips:
        m = len(c[k + '|R'])
        for f in sorted({round(x * (m - 1)) for x in frames}):
            X = pose(k, f); kd = border(X); tr = BVHTree.FromPolygons(X.tolist(), F.tolist()); fn = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]])
            for D, dr in zip(views(dirs), dirs):
                u = np.cross(D, [0, 0, 1.]); u = u / np.linalg.norm(u) if np.linalg.norm(u) > 1e-6 else np.array([1., 0, 0]); w = np.cross(u, D); U, V_ = X @ u, X @ w; s0 = (X @ D).min() - .1; DV = Vector(D)
                for x in np.arange(U.min() + step / 2, U.max(), step):
                    for y in np.arange(V_.min() + step / 2, V_.max(), step):
                        O = u * x + w * y + D * s0; h = tr.ray_cast(Vector(O), DV); rays += 1
                        if h[2] is None: continue
                        if fn[h[2]] @ D <= 0: front[h[2]] += 1; continue
                        d0 = dist = h[3]; f0 = h[2]; ok = seen = False
                        for _ in range(8):
                            h = tr.ray_cast(Vector(O + D * (dist + 1e-4)), DV)
                            if h[2] is None: break
                            dist += h[3] + 1e-4
                            if fn[h[2]] @ D <= 0: seen = True; ok = dist - d0 < .025; front[h[2]] += 1; break
                        if not ok: r = holes.setdefault(str(PT[g['part'][F[f0, 0]]]), [0, {}, [], {}, 0, 0, []]); r[0] += 1; r[4] += not seen; far = kd.find(O + D * d0)[2] > .004; r[5] += far; r[6] += [g['v'][F[f0]].mean(0)] if far else []; r[1][k] = r[1].get(k, 0) + 1; r[2].append(g['v'][F[f0]].mean(0)); r[3][dr] = r[3].get(dr, 0) + 1
    return front, holes, rays
F = g['f']
if prune:
    inn = g['inner']; pf = PT[g['part'][F[:, 0]]]; X = g['v'][F]; nn = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); cl = F[np.isin(pf, ['Vest', 'Trousers']) & (inn[F].max(1) == 0)]; tc = BVHTree.FromPolygons(g['v'].tolist(), cl.tolist())
    cov = np.array([pf[i] == 'Skin' and tc.ray_cast(Vector(X[i].mean(0)), Vector(nn[i]), .08)[0] is not None for i in range(len(F))])      # skin under cloth goes too where no view of any clip meets it
    b_ = np.array([(inn[f] > 0).any() for f in F]) | cov; front, _, rays = shoot(F, GD, .012, (0, .12, .25, .37, .5, .62, .75, .88)); keep = front > 0; vk = np.zeros(len(g['v']), bool); vk[F[keep & b_].ravel()] = True; keep |= ~b_ | (vk[F].sum(1) >= np.where(cov, 1, 2)); cr = X.mean(1); keep &= ~((pf == 'Skin') & (np.abs(cr[:, 0]) < .085) & (cr[:, 2] > .73) & (cr[:, 2] < .875)); print('covered skin', int(cov.sum()), 'kept', int((cov & keep).sum())); print('lining', int(b_.sum()), 'faces, kept', int((keep & b_).sum()), 'rays', rays)
    used = np.zeros(len(g['v']), bool); used[F[keep].ravel()] = True; nw = np.cumsum(used) - 1; g['f'] = nw[F[keep]]; g['mat'] = g['mat'][keep]
    for k in ('v', 'w', 'part', 'inner'): g[k] = g[k][used]
    np.savez_compressed(P / 'work/rig.npz', **g); bpy.ops.wm.open_mainfile(filepath=str(P / 'work/rigged.blend')); o = bpy.data.objects['Peasant']; old = o.data; me = bpy.data.meshes.new('Peasant'); me.from_pydata(g['v'].tolist(), [], g['f'].tolist()); [me.materials.append(m) for m in old.materials]; me.polygons.foreach_set('material_index', g['mat'].tolist()); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); o.data = me; bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/rigged.blend')); F = g['f']
front, holes, rays = shoot(F, G, .014, (.25, .625) if len(clips) > 1 else np.linspace(0, 1, 6))
fp = PT[g['part'][F[:, 0]]]; print('SEE tris', len(F), {n: int((fp == n).sum()) for n in ('Skin', 'Hair', 'Vest', 'Trousers')}, 'rays', rays, 'looking past a back face', sum(r[0] for r in holes.values()), 'nothing behind at all', sum(r[4] for r in holes.values()), 'farther than 4 mm from an edge', sum(r[5] for r in holes.values()))
for k, r in sorted(holes.items(), key=lambda x: -x[1][0]): q = np.array(r[6] or r[2]); cl, cn = np.unique((q / .08).round().astype(int), axis=0, return_counts=True); o_ = np.argsort(-cn)[:4]; print(f'SEE   {k:12s} {r[0]:4d} open {r[4]} inside {r[5]}', dict(sorted(r[1].items(), key=lambda x: -x[1])[:4]), 'from', dict(sorted(r[3].items(), key=lambda x: -x[1])[:3]), 'places', [((cl[i] * .08).round(2).tolist(), int(cn[i])) for i in o_])
