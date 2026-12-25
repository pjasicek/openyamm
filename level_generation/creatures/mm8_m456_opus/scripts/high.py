"""Step 3 (Blender): the detailed parts of work/frozen as one file, work/high.blend: one object per part, a material per material name. Rivets ride with the part they sit on: rivets are detail only (normal, height)."""
import bpy, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; import os; WD = P / os.environ.get('WORKDIR', 'work'); F = WD / 'frozen'; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; ms = {}
def mat(n):
    if n not in ms: ms[n] = bpy.data.materials.new(n)
    return ms[n]
def obj(name, v, f, m):
    q = f[:, 3] >= 0 if f.shape[1] == 4 else np.zeros(len(f), bool); fs = [t.tolist() if k else t[:3].tolist() for t, k in zip(f, q)]; me = bpy.data.meshes.new(name); me.from_pydata(v.tolist(), [], fs); u, i = np.unique(m, return_inverse=True); [me.materials.append(mat(str(x))) for x in u]; me.polygons.foreach_set('material_index', i.astype('i4')); me.polygons.foreach_set('use_smooth', [True] * len(fs)); me.update(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
for f in sorted((F / 'parts').glob('*.npz')) + sorted((F / 'props').glob('*.npz')):
    d = np.load(f); obj(f.stem, d['v'].astype(float), d['f'].astype(int), d['m'])
print('HIGH', len(bpy.data.objects), sum(len(o.data.polygons) for o in bpy.data.objects)); bpy.ops.wm.save_as_mainfile(filepath=str(WD / 'high.blend'))
