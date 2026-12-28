"""Persist the high relief by part. No UVs or materials in the bake source."""
from pathlib import Path
import bpy
import numpy as np
P=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
data=np.load(P/'work/tmp/sculpt.npz')
total=0
for name in data.files:
    if not name.endswith('_f'):continue
    k=name[:-2]
    mesh=bpy.data.meshes.new(k)
    x,y,z=data[k+'_v'][:,:3].T
    f=data[name]
    total+=len(f)
    mesh.vertices.add(len(x))
    mesh.vertices.foreach_set('co',np.c_[x,-z,y].ravel())
    mesh.loops.add(f.size)
    mesh.loops.foreach_set('vertex_index',f.ravel())
    mesh.polygons.add(len(f))
    mesh.polygons.foreach_set('loop_start',np.arange(len(f),dtype='i')*3)
    mesh.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    mesh.update(calc_edges=True)
    assert not mesh.validate(), k
    obj=bpy.data.objects.new(k+'_high',mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.color=[*data[k+'_c'],1.]
assert total>1000000
print('bake groups',len(bpy.data.objects),'triangles',total)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(P/'export/mm7_m302_high.blend'),compress=True)
