"""dents.py (Blender, check only): every part of the frozen game mesh against its detailed part: vertices further than LIMIT mm inside or outside it, and faces that look the other way. Prints; writes nothing."""
import bpy, numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/frozen/rig.npz'); names = [str(x) for x in g['parts']]; V, F = g['v'], g['f']; fp = g['part'][F[:, 0]]
with bpy.data.libraries.load(str(P / 'work/frozen/high.blend')) as (a, b): b.objects = [x for x in a.objects if x in names]
for o in b.objects:
    k = np.flatnonzero(fp == names.index(o.name))
    if o.name.startswith(('Stud', 'Eye')) or 'button' in o.name or not len(k): continue
    me = o.data; M = o.matrix_world; hv = [M @ v.co for v in me.vertices]; T = BVHTree.FromPolygons(hv, [tuple(p.vertices) for p in me.polygons]); u = np.unique(F[k]); r = []
    for i in u: h = T.find_nearest(Vector(V[i])); r.append((h[3], (Vector(V[i]) - h[0]).dot(h[1])))
    r = np.array(r) * 1000; fn = np.cross(V[F[k]][:, 1] - V[F[k]][:, 0], V[F[k]][:, 2] - V[F[k]][:, 0]); ar = np.linalg.norm(fn, axis=1); fn /= np.maximum(ar, 1e-12)[:, None]; ag, dc = np.ones(len(k)), np.zeros(len(k))
    for j, f in enumerate(k):
        if ar[j] * 5e5 < 4: continue
        c = Vector(V[F[f]].mean(0)); h = T.find_nearest(c); ag[j] = abs(h[1].dot(Vector(fn[j]))) if h[3] < 1e-5 else h[1].dot(Vector(fn[j])); dc[j] = h[3] * 1000
    bad = np.flatnonzero((ag < .25) & (ar * 5e5 > 15)); far = np.flatnonzero(r[:, 0] > 3)
    print(f'PART {o.name:12s} verts {len(u):4d} off mm median {np.median(r[:, 0]):.2f} p95 {np.percentile(r[:, 0], 95):.2f} max {r[:, 0].max():.1f}; faces: centre off max {dc.max():.1f}, turned {len(bad)}')
    for i in far[np.argsort(-r[far, 0])][:6]: print('   vertex', u[i], V[u[i]].round(3), 'off', r[i, 0].round(1), 'signed', r[i, 1].round(1))
    for j in bad[np.argsort(-ar[bad])][:6]: print('   face', k[j], V[F[k[j]]].mean(0).round(3), 'agreement', ag[j].round(2), 'area mm2', (ar[j] * 5e5).round(0), 'off', dc[j].round(1))
