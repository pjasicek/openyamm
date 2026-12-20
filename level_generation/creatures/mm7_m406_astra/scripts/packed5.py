"""Store the reduced skinned mesh in the original packed scene and check every vertex group on reopen."""
from pathlib import Path
import bpy,numpy as np
P=Path(__file__).resolve().parents[1]
D=P/'work/s5'
a=np.load(D/'mesh_safe.npz')
src=a['src_index']
master=np.load(D/'mesh_in.npz')
bpy.ops.wm.open_mainfile(filepath=str(P/'work/s4c/m406.blend'))
obj=bpy.data.objects['M406']
old=obj.data
me=bpy.data.meshes.new('M406_LOD0')
me.from_pydata(a['verts'].tolist(),[],a['faces'].tolist())
me.update()
for m in old.materials:me.materials.append(m)
mat=master['head'][a['sel']].astype('i')
me.polygons.foreach_set('material_index',mat)
me.polygons.foreach_set('use_smooth',np.ones(len(mat),bool))
uv=me.uv_layers.new(name=old.uv_layers.active.name)
coords=a['wuv'].copy()
coords[:,:,0]-=2*mat[:,None]
uv.data.foreach_set('uv',coords.astype('f').ravel())
sharp={e.key for e in old.edges if e.use_edge_sharp}
for e in me.edges:e.use_edge_sharp=tuple(src[list(e.key)]) in sharp
normals=np.array([p.vector[:] for p in old.corner_normals])[a['corners'].ravel()]
me.normals_split_custom_set(normals.tolist())
weights=master['W'][src]
obj.data=me
for name in master['names']:obj.vertex_groups.new(name=str(name))
for i,j in zip(*np.nonzero(weights)):
    obj.vertex_groups[int(j)].add([int(i)],float(weights[i,j]),'REPLACE')
assert not me.validate() and len(me.polygons)==len(a['faces'])
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(D/'m406.blend'),compress=True)
bpy.ops.wm.open_mainfile(filepath=str(D/'m406.blend'))
obj=bpy.data.objects['M406']
me=obj.data
assert np.array_equal(a['faces'],np.array([p.vertices[:] for p in me.polygons]))
assert np.array_equal(a['verts'],np.array([v.co[:] for v in me.vertices]))
assert np.array_equal(coords.reshape(-1,2),np.array([u.uv[:] for u in me.uv_layers.active.data]))
assert len(bpy.data.actions)>=10 and any(m.type=='ARMATURE' for m in obj.modifiers)
actual=np.zeros_like(weights)
for v in me.vertices:
    for m in v.groups:actual[v.index,m.group]=m.weight
assert np.array_equal(actual,weights)
print('Verified',len(src),'vertices',len(me.polygons),'triangles',len(bpy.data.actions),'actions')
