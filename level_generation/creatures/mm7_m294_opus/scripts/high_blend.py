"""Step 5c: work/high.blend from the npz files of the detailed model: one object per game part (the tunic as trunk and two sleeves), one material per piece (plain colours for the repaint renders)."""
import bpy
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; GROUP = {}; MAT = {}; arm = np.load(P / 'work/arm.npz')
COL = [('Skin', (.60, .52, .50)), ('Hand', (.60, .52, .50)), ('Pupil', (.75, .74, .82)), ('Iris', (.75, .74, .82)), ('White', (.75, .74, .82)), ('Hair', (.70, .69, .70)), ('Tunic.black', (.022, .021, .024)), ('Tunic', (.105, .016, .115)), ('Leggings', (.030, .028, .032)), ('Boot', (.018, .017, .020)), ('Heel', (.014, .013, .015)), ('Band', (.55, .30, .06)), ('Cape', (.03, .03, .033)), ('Strap', (.022, .021, .024)), ('Jewel.gold', (.55, .30, .06)), ('Jewel.stone', (.75, .77, .82))]
def put(o, *x): GROUP.setdefault(o, []).append(x)
for fn in ('head', 'suit', 'boots', 'cape', 'hair'):
    z = np.load(P / f'work/{fn}.npz', allow_pickle=True)
    for n in [k[:-2] for k in z.files if k.endswith('|v')]:
        v, f = z[n + '|v'], np.asarray(z[n + '|f'])
        if n.startswith('Tunic'):
            for i, o in enumerate(('Trunk', 'Sleeve.L', 'Sleeve.R')): put(o, n, v, f[arm[n] == i])
        else: put({'Skin': 'Head', 'Pupil.L': 'Eye.L', 'Pupil.R': 'Eye.R', 'Iris.L': 'Eye.L', 'Iris.R': 'Eye.R', 'White.L': 'Eye.L', 'White.R': 'Eye.R'}.get(n, n), n, v, f)
for o, items in GROUP.items():
    V, F, M, at, names = [], [], [], 0, []
    for n, v, f in items: u, i = np.unique(f[f >= 0], return_inverse=True); q = np.full(f.shape, -1); q[f >= 0] = i.ravel() + at; F += [[int(x) for x in dict.fromkeys(p) if x >= 0] for p in q.tolist()]; V.append(v[u]); at += len(u); names.append(n); M += [len(names) - 1] * len(f)
    me = bpy.data.meshes.new(o); me.from_pydata(np.vstack(V).tolist(), [], F); assert len(me.polygons) == len(M), o
    for n in names:
        c = next(c for k, c in COL if n.startswith(k)); m = MAT.get(c) or bpy.data.materials.new(n.split('.')[0]); MAT[c] = m; m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = .8; me.materials.append(m)
    me.polygons.foreach_set('material_index', M); me.polygons.foreach_set('use_smooth', [True] * len(M)); sc.collection.objects.link(bpy.data.objects.new(o, me)); print(o, len(F), names)
    if o == 'Trunk':                                       # cloth and panels meet: weld them, so the shading runs on over the cord
        import bmesh
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bm.to_mesh(me); bm.free()
bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/high.blend'), compress=True); print('HIGH')
