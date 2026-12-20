"""Join the facial charts on the skin, using the hairline and beard edge as boundaries."""
from pathlib import Path
import bpy,sys,numpy as np
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared'))
import uv_atlas as atlas
w=P/'work'
assert not (w/'uv.blend').exists()
d=dict(np.load(w/'head_partuv.npz'))
b=np.load(w/'bound.npz')
t=b['tri'][d['which']]
v=b['v'][:t.max()+1]
tag=d['tags']
original=np.unique(d['island'],return_inverse=True)[1]
groups=original.copy()
groups[np.isin(tag,['Face','Brow','Eye','Iris','Pupil','Limbus','Lash','Moustache','Lip'])]=100
groups[tag=='Tail']+=200
bpy.ops.wm.read_factory_settings(use_empty=True)
me=bpy.data.meshes.new('head')
me.from_pydata(v.tolist(),[],t.tolist())
me.update()
obj=bpy.data.objects.new('head',me)
bpy.context.collection.objects.link(obj)
obj.select_set(True)
bpy.context.view_layer.objects.active=obj
seams={}
for face in me.polygons:
    i=face.index
    for edge in face.edge_keys:
        u=tuple(tuple(d['uv'][i,list(t[i]).index(k)]) for k in edge)
        seams.setdefault(edge,set()).add((groups[i],None if groups[i]==100 else u))
for e in me.edges:e.use_seam=len(seams[e.key])>1
me.uv_layers.new(name='Map')
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.unwrap(method='MINIMUM_STRETCH',fill_holes=True,correct_aspect=False,margin=0.)
bpy.ops.object.mode_set(mode='OBJECT')
uv=np.array([p.uv[:] for p in me.uv_layers.active.data]).reshape(-1,3,2)
islands=atlas._islands(uv,t)
q=v[t]
area=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1)*.5
for i in np.unique(islands):
    k=islands==i
    if groups[k][0]!=100:uv[k]=d['uv'][k]
    assert atlas._signed(uv[k]).min()>0
    uv[k]*=np.sqrt(area[k].sum()/abs(atlas._signed(uv[k])).sum())
# Keep both lids, lips and cheeks continuous. The two sides of the nape no longer share the wrap chart.
assert len(np.unique(islands[groups==100]))==1
uv[groups==100]*=1.16
packed,k=atlas._sparrow(uv,islands,1024,1,4,8,5,.62)
d.update(uv=packed.astype('f').astype(float),island=islands)
assert d['uv'].min()>0 and d['uv'].max()<1
np.savez(w/'head_uv.npz',**d)
print('Head',len(np.unique(islands)),k)
