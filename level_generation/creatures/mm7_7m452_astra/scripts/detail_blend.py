"""High sculpt by part, with the billhook in its own local frame."""
import bpy,numpy as np
from pathlib import Path
P=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
for label,file in [('Goblin','detail'),('Billhook','bill_detail')]:
    coll=bpy.data.collections.new(label)
    bpy.context.scene.collection.children.link(coll)
    data=np.load(P/('work/'+file+'.npz'))
    for tag in sorted(a[:-1] for a in data.files if a.endswith('v')):
        v,f=data[tag+'v'],data[tag+'f']
        m=bpy.data.meshes.new(tag)
        m.vertices.add(len(v));m.vertices.foreach_set('co',v.ravel())
        m.loops.add(f.size);m.loops.foreach_set('vertex_index',f.ravel())
        m.polygons.add(len(f));m.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype='i4'))
        m.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
        m.update(calc_edges=True)
        assert not m.validate() and not m.uv_layers
        o=bpy.data.objects.new(tag,m)
        coll.objects.link(o)
        if label=='Billhook':o.location=(0,-.55,1.08)
bpy.ops.wm.save_as_mainfile(filepath=str(P/'work/detail.blend'),compress=True)
