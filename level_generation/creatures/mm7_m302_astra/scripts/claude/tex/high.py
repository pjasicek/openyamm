"""high.py (Blender): the detailed parts of work/tex/frozen as one file, work/tex/high.blend."""
import bpy, os
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[3]; WD = P / os.environ.get('WORKDIR', 'work/tex'); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.preferences.filepaths.save_version = 0; sc = bpy.context.scene; m0 = bpy.data.materials.new('m')
for f in sorted((WD / 'frozen/parts').glob('*.npz')):
    d = np.load(f); v, q = d['v'].astype('f4'), d['f'][:, :3].astype('i4'); me = bpy.data.meshes.new(f.stem); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel()); me.loops.add(q.size); me.loops.foreach_set('vertex_index', q.ravel()); me.polygons.add(len(q)); me.polygons.foreach_set('loop_start', np.arange(len(q), dtype='i4') * 3); me.polygons.foreach_set('loop_total', np.full(len(q), 3, 'i4')); me.polygons.foreach_set('use_smooth', np.ones(len(q), bool)); me.update(calc_edges=True); me.validate(); me.materials.append(m0); o = bpy.data.objects.new(f.stem, me); sc.collection.objects.link(o)
print('HIGH', len(bpy.data.objects), sum(len(o.data.polygons) for o in bpy.data.objects)); bpy.ops.wm.save_as_mainfile(filepath=str(WD / 'high.blend'), compress=False)
