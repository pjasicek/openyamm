"""high_rig.py: the detailed mesh with the weights of the game mesh under it, for posed pictures (strip.py mesh=high). Writes work/rigged_high.blend and work/rig_high.npz; nothing of it goes into the game."""
import bpy
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); V, F, W, part = g['v'], g['f'], g['w'], g['part']; PN = [str(x) for x in g['parts']]
bpy.ops.wm.open_mainfile(filepath=str(P / 'work/high.blend')); O = [o for o in bpy.data.objects if o.type == 'MESH' and not o.name.endswith('.low')]; [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o not in O]
names = [o.name for o in O]; print('parts', names)
for i, o in enumerate(O): o.hide_viewport = False; o.hide_set(False); at = o.data.attributes.new('pid', 'INT', 'POINT'); at.data.foreach_set('value', [i] * len(o.data.vertices)); o.select_set(True)
bpy.context.view_layer.objects.active = O[0]; bpy.ops.object.convert(target='MESH'); bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = 'M154'; me = o.data; n = len(me.vertices)
v = np.empty(n * 3, 'f4'); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3).astype(float); pid = np.empty(n, 'i4'); me.attributes['pid'].data.foreach_get('value', pid); w = np.zeros((n, W.shape[1]), 'f4')
def bary(T, V_, f, x): h, nn, j, d = T.find_nearest(Vector(x)); t = f[j]; a, b, c = V_[t]; h = np.array(h); u = np.linalg.lstsq(np.array([b - a, c - a]).T, h - a, rcond=None)[0]; q = np.clip([1 - u.sum(), u[0], u[1]], 0, 1); return t, q / q.sum(), h, np.array(nn), d
from mathutils.kdtree import KDTree
def kd(x): k = KDTree(len(x)); [k.insert(Vector(y), i) for i, y in enumerate(x)]; k.balance(); return k
def tunic(sel):                                            # through its cage and without the armpit crease, so that no point jumps to the next fold or to the lining
    S, C = np.load(P / 'work/tunic_sim.npz'), np.load(P / 'work/tunic_cage.npz'); n0 = len(C['v']); f = np.concatenate([C['f'][:, [0, 1, 2]], C['f'][:, [0, 2, 3]]]); f = np.array([[int(x) for x in q] for q in f]); vs = S['vs']; T = BVHTree.FromPolygons(vs[:n0].tolist(), f.tolist()); own = np.nonzero(part == PN.index('Tunic'))[0]; K = kd(V[own]); wc = np.array([W[own[K.find(Vector(x))[1]]] for x in S['v'][:n0]]); ws = np.zeros((len(vs), W.shape[1]))
    for k, x in enumerate(vs): t, q, *_ = bary(T, vs, f, x); ws[k] = q @ wc[t]
    K = kd(S['v']); w[sel] = [ws[K.find(Vector(v[k]))[1]] for k in sel]
drop = np.zeros(n, bool)
for i, nm in enumerate(names):
    if nm == 'Tunic': tunic(np.nonzero(pid == i)[0]); continue
    sel = np.nonzero(pid == i)[0]; ks = [k for k, x in enumerate(PN) if x == nm] or [k for k, x in enumerate(PN) if x.split('.')[0] == nm.split('.')[0]] or list(range(len(PN))); f = F[np.isin(part[F[:, 0]], ks)]; T = BVHTree.FromPolygons(V.tolist(), f.tolist()); far = 0
    for k in sel:
        t, q, h, nn, d = bary(T, V, f, v[k]); w[k] = q @ W[t]; far = max(far, d); drop[k] = nm.startswith(('Mail', 'Skin', 'Thighs')) and d > .012
        if nm.startswith(('Mail', 'Skin', 'Thighs')): s = float((v[k] - h) @ nn); v[k] += nn * (np.clip(s, -.004, .004) - s)      # where the game mesh is pulled in under other cloth
    print(nm, len(sel), 'verts, furthest from the game mesh mm', round(far * 1000, 1))
me.vertices.foreach_set('co', v.astype('f4').ravel()); me.update(); [bpy.data.objects.remove(x) for x in list(bpy.data.objects) if x is not o]
import bmesh; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[int(k)] for k in np.nonzero(drop)[0]], context='VERTS'); bm.to_mesh(me); bm.free(); v, w = v[~drop], w[~drop]; n = len(v); assert n == len(me.vertices)
np.savez(P / 'work/rig_high.npz', v=v, w=w, pos=g['pos'], R=g['R'], names=g['names']); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/rigged_high.blend')); print('HIGH RIG', n, 'verts')
