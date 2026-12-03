"""Reduce the approved female MPFB hand with deform groups and retain one common UV unwrap for both near levels."""
import bpy
import numpy as np
from pathlib import Path
p=Path(__file__).resolve().parents[1]
src=np.load(p.parent/'mm9_peasantf8_claude/work/hand.npz')
bpy.ops.wm.read_factory_settings(use_empty=True)
m=bpy.data.meshes.new('MPFB female left hand')
m.from_pydata(src['co'],[],src['tri'].tolist());m.update()
o=bpy.data.objects.new(m.name,m);bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.objects.active=o;o.select_set(True)
for name,row in zip(src['bones'],src['W'].T):
    group=o.vertex_groups.new(name=str(name))
    for i in np.flatnonzero(row):group.add([int(i)],float(row[i]),'REPLACE')
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=1.30,island_margin=.008)
bpy.ops.object.mode_set(mode='OBJECT')
for lod,n in enumerate([500,245]):
    mod=o.modifiers.new('Hand reduction','DECIMATE');mod.ratio=n/len(m.polygons);mod.use_collapse_triangulate=True
    bpy.ops.object.modifier_apply(modifier=mod.name);m=o.data;m.calc_loop_triangles()
    tri=np.array([t.vertices[:] for t in m.loop_triangles]);uv=np.array([u.uv[:] for u in m.uv_layers.active.data])
    uv=uv[[t.loops[:] for t in m.loop_triangles]]
    weights=np.zeros((len(m.vertices),len(src['bones'])))
    for v in m.vertices:
        for g in v.groups:weights[v.index,g.group]=g.weight
    assert np.all(weights.sum(1)>.8) and len(tri)<=n+2
    np.savez(p/f'work/hand{lod}.npz',co=[v.co[:] for v in m.vertices],normal=[v.normal[:] for v in m.vertices],
             tri=tri,uv=uv,weights=weights,bones=src['bones'],frame=src['frame'],joints=src['joints'])
