"""Replace only the rest surface on the accepted rig, retaining actions, bind matrices and groups."""
from pathlib import Path
import bpy,numpy as np
work=Path(__file__).resolve().parents[1]/'work'
bpy.ops.wm.open_mainfile(filepath=str(work/'s3a/stage2.blend'))
bpy.context.preferences.filepaths.save_version=0
ob=bpy.data.objects['Druidess']
old=ob.data
d=np.load(work/'surface.npz')
V,T,G,N=[d[k] for k in ('v','tri','tag','normals')]
me=bpy.data.meshes.new('Druidess')
me.from_pydata(V.tolist(),[],T.tolist())
me.update()
assert not me.validate() and len(me.polygons)==len(T)<=12300
for mat in old.materials:me.materials.append(mat)
for p,k in zip(me.polygons,G):
    p.material_index=me.materials.find(str(k))
    p.use_smooth=True
cuts=set(map(tuple,d["sharp"]))
for e in me.edges:e.use_edge_sharp=tuple(sorted(e.vertices)) in cuts
me.normals_split_custom_set(N.reshape(-1,3).tolist())
ob.data=me
m=np.load(work/'motion.npz')
assert not ob.vertex_groups
for name in m["names"]:ob.vertex_groups.new(name=str(name))
assert [g.name for g in ob.vertex_groups]==m['names'].tolist()
for group,weights in zip(ob.vertex_groups,m['weights'].T):
    for k in np.flatnonzero(weights):group.add([int(k)],float(weights[k]),'REPLACE')
assert max(abs(np.linalg.norm(N,axis=-1)-1).flat)<1e-4
bpy.ops.wm.save_as_mainfile(filepath=str(work/'stage2.blend'))
