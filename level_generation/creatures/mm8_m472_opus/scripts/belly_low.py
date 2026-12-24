"""belly_low.py: the game mesh carries the muscles itself, so its belly vertices are moved out or in onto the new detailed plate (slightly smoothed: the narrow cuts are left to the normal map). Same triangles, UVs, weights;
only positions and corner normals of the Cuirass change. Starts from work/belly/base/ (the installed state), writes rig.npz and geo_Body.npz to work/ and work/frozen/, work/belly/moved.npz."""
import bpy, shutil
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]; B = P / 'work/belly'; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def mesh(f):
    with bpy.data.libraries.load(str(P / f)) as (a, b): b.objects = [n for n in a.objects if n == 'Cuirass']
    me = b.objects[0].data; me.calc_loop_triangles(); return np.array([v.co[:] for v in me.vertices]), np.array([t.vertices[:] for t in me.loop_triangles]), np.array([e.vertices[:] for e in me.edges])
def low_pass(v, E, n):
    d = np.maximum(np.bincount(E.ravel(), minlength=len(v)), 1)[:, None]; v = v.copy(); one = np.zeros(len(v), bool); u, c = np.unique(np.sort(E, 1), axis=0, return_counts=True)
    for _ in range(n): v += .5 * (np.stack([np.bincount(E[:, 0], v[E[:, 1], c], len(v)) + np.bincount(E[:, 1], v[E[:, 0], c], len(v)) for c in range(3)], 1) / d - v)
    return v
ov, of, _ = mesh('work/frozen/high.blend'); nv, nf, ne = mesh('work/belly/cuirass.blend'); tree = lambda v, f: BVHTree.FromPolygons([tuple(x) for x in v], f.tolist()); old, new, soft = tree(ov, of), tree(nv, nf), tree(low_pass(nv, ne, 14), nf)
g = dict(np.load(B / 'base/rig.npz')); q = dict(np.load(B / 'base/geo_Body.npz')); parts = [str(x) for x in g['parts']]; ci = parts.index('Cuirass'); V = g['v'].copy(); ids = np.flatnonzero(g['part'] == ci); ids = ids[(V[ids, 1] < -.03) & (V[ids, 2] > 1.024) & (V[ids, 2] < 1.262) & (np.abs(V[ids, 0]) < .145)]; mv = np.zeros(len(V))
axis = np.array([0, -.037]); hit = lambda t, p, d: (lambda h: None if h[0] is None else (np.array(h[0]) - p) @ d)(t.ray_cast(Vector(p + d * .06), Vector(-d), .12))
for i in ids:
    p = V[i].copy(); d = np.array([p[0] * .6, p[1] - axis[1], 0]); d /= np.linalg.norm(d); a, b, c = hit(old, p, d), hit(new, p, d), hit(soft, p, d)
    if None in (a, b, c): continue
    # how much the surface changed round this place, so that nothing outside it moves
    ch = max(abs(b - a), *[abs((hit(new, p + np.array(o), d) or 0) - (hit(old, p + np.array(o), d) or 0)) for o in ((.004, 0, 0), (-.004, 0, 0), (0, 0, .004), (0, 0, -.004))]) * 1000; w = ss(.15, .6, ch) * ss(1.256, 1.246, p[2]); V[i] = p + d * c * w; mv[i] = np.linalg.norm(V[i] - p)
print('moved', int((mv > 0).sum()), 'of', len(ids), 'mm max %.1f mean %.1f' % (mv.max() * 1000, mv[mv > 0].mean() * 1000), 'box', V[mv > 0].min(0).round(3), V[mv > 0].max(0).round(3))
# corner normals by the rule of uv.py, only where a neighbour moved
F = g['f']; V0 = g['v']; fp = g['part'][F[:, 0]]; mine = np.flatnonzero(fp == ci); pid = np.unique(np.c_[np.round(V0 * 2e4), g['part'][:, None]], axis=0, return_inverse=True)[1].reshape(-1); at = {}
for i in mine: [at.setdefault(pid[x], []).append(i) for x in F[i]]
FN0 = np.cross(V0[F[:, 1]] - V0[F[:, 0]], V0[F[:, 2]] - V0[F[:, 0]]); FU0 = FN0 / np.maximum(np.linalg.norm(FN0, axis=1, keepdims=True), 1e-14); FN = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
def corner(fn, f, i):      # who is averaged with whom is decided on the installed mesh: the same vertices stay split and joined, so LOD0 keeps its vertices and the lower levels their lists
    q_ = np.array(at[pid[f]]); q_ = q_[(FU0[q_] @ FU0[i] > .47) & (lin[q_] == lin[i])]; s = fn[q_].sum(0); return s / np.linalg.norm(s)
rows = np.flatnonzero(q['part'] == ci); lin = np.zeros(len(F), bool); lin[q['fid']] = q['lin']; n = q['n'].copy(); err = 0; changed = np.zeros(len(q['f']), bool); hot = np.zeros(len(F), bool); hot[mine] = (mv[F[mine]] > 0).any(1)
for r in rows:
    for c in range(3):
        f, i = q['f'][r, c], q['fid'][r]
        if hot[at[pid[f]]].any(): err = max(err, np.abs(corner(FN0, f, i) - q['n'][r, c]).max())
for r in rows:
    for c in range(3):
        f, i = q['f'][r, c], q['fid'][r]
        if hot[at[pid[f]]].any(): n[r, c] = corner(FN, f, i); changed[r] = True
print('rule against the stored normals, worst', round(float(err), 6), 'triangles with new normals', int(changed.sum()))
fu = lambda V: (lambda x: x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-14))(np.cross(V[F[mine][:, 1]] - V[F[mine][:, 0]], V[F[mine][:, 2]] - V[F[mine][:, 0]])); print('smallest turn of a triangle (cos)', round(float((fu(V0) * fu(V)).sum(1).min()), 3))
g['v'] = V; q['v'] = V; q['n'] = n
for d in ('work', 'work/frozen'): np.savez_compressed(P / d / 'rig.npz', **g); np.savez(P / d / 'geo_Body.npz', **q)
np.savez(B / 'moved.npz', mv=mv, changed=changed); print('LOW belly written')
