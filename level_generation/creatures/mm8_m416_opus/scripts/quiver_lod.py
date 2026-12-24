"""LOD1-3 of the quiver, piece by piece: blender -b -P quiver_lod.py -- <in.npz> <out.npz>. Fewer arrows and vanes far away, the leather reduced by collapse with its UV borders kept."""
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index('--') + 1:]; g = np.load(a[0]); V, F, UV, part, PT = g['v'], g['f'], g['uv'], g['part'], [str(x) for x in g['names']]
PLAN = {1: dict(Tube=110, Band=36, Strap=30, Loop=12, arrows=range(8), vanes=2), 2: dict(Tube=64, Band=20, Strap=16, Loop=0, arrows=(0, 2, 3, 5, 6), vanes=1), 3: dict(Tube=40, Band=0, Strap=8, Loop=0, arrows=(0, 3, 5), vanes=1)}; out = {}
for l, p in PLAN.items():
    X, U = [], []
    for i in np.unique(part):
        n = PT[i].split('.')[1]; t = np.nonzero(part == i)[0]
        if n[:4] in ('Shaf', 'Vane'):
            if int(n[5 if n[0] == 'S' else 4]) not in p['arrows'] or (n[0] == 'V' and int(n[5]) >= p['vanes']): continue
            goal = len(t) if l == 1 or n[0] == 'V' else 5
        else: goal = p[next(k for k in ('Tube', 'Band', 'Strap', 'Loop') if n.startswith(k))]
        if not goal: continue
        me = bpy.data.meshes.new(n); u, inv = np.unique(F[t], return_inverse=True); me.from_pydata(V[u].tolist(), [], inv.reshape(-1, 3).tolist()); lay = me.uv_layers.new(); lay.data.foreach_set('uv', UV[t].reshape(-1, 2).astype('f4').ravel()); o = bpy.data.objects.new(n, me); bpy.context.collection.objects.link(o)
        if goal < len(t): m = o.modifiers.new('d', 'DECIMATE'); m.ratio = goal / len(t); m.use_collapse_triangulate = True; me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        me.calc_loop_triangles(); W = np.array([v.co for v in me.vertices]); q = np.array([tuple(d.uv) for d in me.uv_layers[0].data])
        for x in me.loop_triangles: X.append(W[list(x.vertices)]); U.append(q[list(x.loops)])
    out[f'x{l}'], out[f'u{l}'] = np.array(X), np.array(U); print('QUIVER LOD', l, len(X))
np.savez(a[1], **out)
