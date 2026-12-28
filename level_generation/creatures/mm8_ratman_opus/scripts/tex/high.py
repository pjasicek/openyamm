"""The detailed parts of work/frozen as one Blender file, work/high.blend. Where the game mesh was moved after the parts were made (untangle.py, rig.py), the detailed one goes with it."""
import bpy, sys
from pathlib import Path
import numpy as np
from mathutils.kdtree import KDTree
P = Path(__file__).resolve().parents[2]; WD = P / 'work'; bpy.ops.wm.read_factory_settings(use_empty=True); g = np.load(WD / 'frozen/rig.npz'); nm = [str(x) for x in g['parts']]
def obj(name, v, f): q = f[:, 3] >= 0 if f.shape[1] == 4 else np.zeros(len(f), bool); me = bpy.data.meshes.new(name); me.from_pydata(v.tolist(), [], [t.tolist() if k else t[:3].tolist() for t, k in zip(f, q)]); me.polygons.foreach_set('use_smooth', [True] * len(f)); me.update(); bpy.context.scene.collection.objects.link(bpy.data.objects.new(name, me))
sv, sf, o = [], [], 0
for f in sorted((WD / 'frozen/parts').glob('*.npz')):
    d = np.load(f); v = d['v'].astype(float); n = f.stem
    if n in nm:
        a = d['lv'].astype(float); b = g['v'][g['part'] == nm.index(n)].astype(float); assert a.shape == b.shape, n; D = b - a; m = np.linalg.norm(D, axis=1)
        if m.max() > 2e-4:
            t = KDTree(len(a)); [t.insert(a[i], i) for i in range(len(a))]; t.balance(); mv = np.zeros_like(v); near = [i for i in range(len(v))]
            for i in near: h = t.find_n(v[i], 4); w = np.array([1 / (x[2] + 1e-4) ** 2 for x in h]); mv[i] = (D[[x[1] for x in h]] * w[:, None]).sum(0) / w.sum()
            v += mv; print('moved with the game mesh', n, 'most mm', round(m.max() * 1e3, 1))
        f_ = d['f']; k = ~np.isin(d['m'].astype(str), ('vestin', 'pantsin')); obj(n, v, f_[k])      # without the linings: rays caught them through thin cloth (dark specks)
    else: sv.append(v); q = d['f'].astype(int); q[q >= 0] += o; sf.append(q); o += len(v)
obj('Sword', np.vstack(sv), np.vstack(sf)); print('HIGH', len(bpy.data.objects), sum(len(o.data.polygons) for o in bpy.data.objects)); bpy.ops.wm.save_as_mainfile(filepath=str(WD / 'high.blend'))
