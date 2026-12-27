"""toe_fix.py (Blender) [apply]: the reduction left five vertices of the left boot's outer toe 5-14 mm inside the detailed boot (found by dents.py). They go onto its surface; faces, UVs and weights stay as frozen.
Without 'apply' it only prints. With it, it rewrites v in work/frozen/rig.npz, geo_*.npz and work/rig.npz and the corner normals around the toe (rule of uv.py), once. Afterwards: bake the Body set again, then the boots views and paint."""
import bpy, hashlib, json, sys
import numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]; go = sys.argv[-1] == 'apply'; BAD = [1537, 1538, 1539, 1557, 1558]; f0 = P / 'work/frozen/rig.npz'; g = dict(np.load(f0)); V, F = g['v'].copy(), g['f']; pid = [str(x) for x in g['parts']].index('Boot.L'); assert (g['part'][BAD] == pid).all(); B = np.flatnonzero(g['part'][F[:, 0]] == pid)
with bpy.data.libraries.load(str(P / 'work/frozen/high.blend')) as (a, b): b.objects = ['Boot.L']
o = b.objects[0]; T = BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons]); near = lambda p: T.find_nearest(Vector(p))
assert max(near(V[i])[3] for i in BAD) > .004, 'already done'
def report(t, V):
    k = B[np.isin(F[B], BAD).any(1)]; q = V[F[k]]; n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); l = np.linalg.norm(n, axis=1); n /= l[:, None]; ag = np.array([near(c)[1].dot(Vector(m)) for c, m in zip(q.mean(1), n)]); d = np.array([near(c)[3] for c in q.mean(1)]) * 1000; e = np.linalg.norm(q - np.roll(q, 1, 1), axis=2).max(1)
    print(t, len(k), 'faces: agreement min', ag.min().round(2), 'centre off max mm', d.max().round(1), 'thinnest height mm', (l / e).min().round(4) * 1000, 'area mm2', (l * 5e5).round(0).tolist()); return k
report('before', V)
# seeded search on the detailed surface: each vertex in turn takes the place that brings its faces closest to the detailed boot (distance and direction at ten points of every face)
same = {i: [int(j) for j in np.flatnonzero(np.linalg.norm(g['v'] - g['v'][i], axis=1) < 1e-6)] for i in BAD}; print('copies', same)
BC = np.array([(a / 4, b / 4, (4 - a - b) / 4) for a in range(5) for b in range(5 - a) if max(a, b, 4 - a - b) < 4] + [(1 / 3, 1 / 3, 1 / 3)]); rng = np.random.default_rng(410)
def cost(W, k):
    q = W[F[k]]; n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); l = np.linalg.norm(n, axis=1); n /= np.maximum(l, 1e-12)[:, None]; e = np.linalg.norm(q - np.roll(q, 1, 1), axis=2).max(1); s = (np.maximum(.006 - l / e, 0) ** 2).sum() * 4
    for t, m, A in zip(q, n, l):
        for c in BC @ t: h = near(c); s += (h[3] ** 2 + (.004 * max(0, .85 - h[1].dot(Vector(m)))) ** 2) * (.3 + A * 2e3) / len(BC)
    return s
W = V.copy(); ring = {i: B[(F[B] == i).any(1)] for i in BAD}; ctr = V[BAD].mean(0)
for i in BAD:      # start: outward from the middle of the boot's toe, on the surface
    d = Vector(V[i] - np.array([.215, -.130, .030])).normalized(); h = T.ray_cast(Vector(V[i]) + d * .05, -d); W[i] = h[0][:] if h[0] else W[i]
for rnd, rad in enumerate((.020, .014, .010, .007, .005, .003, .002, .001)):
    for i in BAD:
        c0 = cost(W, ring[i]); p0 = W[i].copy(); bp = p0
        for _ in range(60):
            h = near(p0 + rng.normal(size=3) * rad * .6); W[i] = np.array(h[0][:]) + np.array(h[1][:]) * .0006; c = cost(W, ring[i])
            if c < c0: c0, bp = c, W[i].copy()
        W[i] = bp
    print('round', rnd, 'cost', round(cost(W, B[np.isin(F[B], BAD).any(1)]) * 1e6, 1))
best = (0, 'search', W)
W = best[2]; print('taken lam', best[1]); report('after', W)
for i in BAD: print(i, V[i].round(4), '->', W[i].round(4), 'moved mm', round(float(np.linalg.norm(W[i] - V[i])) * 1000, 1))
V1 = V.copy()
for i in BAD: V1[same[i]] = W[i]
if not go: print('DRY RUN, nothing written'); raise SystemExit
fp = g['part'][F[:, 0]]; fm = np.array([str(x) for x in g['mats']])[g['mat']]; q = dict(np.load(P / 'work/frozen/geo_Body.npz')); assert np.abs(q['v'] - V).max() < 1e-9
fnn = np.cross(V1[F[:, 1]] - V1[F[:, 0]], V1[F[:, 2]] - V1[F[:, 0]]); ar = np.linalg.norm(fnn, axis=1); fu = fnn / np.maximum(ar, 1e-14)[:, None]; _, wid = np.unique(np.c_[np.round(V1 * 2e4), g['part'][:, None]], axis=0, return_inverse=True); wid = wid.reshape(-1); touched = set(wid[F[B[np.isin(wid[F[B]], wid[BAD]).any(1)]]].ravel().tolist()); at = {}
for i in B:
    for x in F[i]: at.setdefault(int(wid[x]), []).append(i)
n = q['n'].copy(); c_ = 0
for r in np.flatnonzero(q['part'] == pid):
    i = q['fid'][r]
    for c in range(3):
        w = int(wid[q['f'][r, c]])
        if w in touched: m = np.array(at[w]); m = m[fu[m] @ fu[i] > .47]; s = fnn[m].sum(0); n[r, c] = s / np.linalg.norm(s); c_ += 1
print('corner normals renewed', c_, 'largest turn deg', np.degrees(np.arccos(np.clip((n * q['n']).sum(2), -1, 1))).max().round(0))
q['n'] = n
for p, d in ((P / 'work/frozen/geo_Body.npz', q), (P / 'work/frozen/geo_Head.npz', dict(np.load(P / 'work/frozen/geo_Head.npz'))), (f0, g), (P / 'work/rig.npz', dict(np.load(P / 'work/rig.npz')))):
    assert d['v'].shape == V1.shape; d['v'] = V1; t = p.with_name(p.stem + '_new.npz'); np.savez(t, **d) if 'geo' in p.name else np.savez_compressed(t, **d); t.replace(p); print('written', p)
s = P / 'work/frozen/sums.txt'; s.write_text(''.join(f'{hashlib.sha256((s.parent / x).read_bytes()).hexdigest()}  {x}\n' for x in ('rig.npz', 'dagger.npz', 'high.blend'))); print('APPLIED')
