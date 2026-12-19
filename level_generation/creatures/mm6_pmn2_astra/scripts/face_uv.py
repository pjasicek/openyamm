"""Join the facial charts on the skin, using the hairline and beard edge as boundaries."""
from pathlib import Path
import bpy,sys,numpy as np
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared'))
import uv_atlas as atlas
w=P/'work/s3a'
assert not (w/'uv.blend').exists()
d=dict(np.load(w/'base_head.npz'))
v=np.load(w/'actions.npz')['v'][:2460]
t=np.load(w/'bind.npz')['tri'][d['which']]
tag=d['tags']
original=np.unique(d['island'],return_inverse=True)[1]
groups=np.where(tag=='Hair',original,100)
groups[np.isin(tag,['Beard','Lip'])]=101
groups[tag=='Neck']=102
groups[tag=='Ear']=200+original[tag=='Ear']
# Attach two small triangles below the ear to the adjacent sideburn.
groups[(tag=='Hair') & (t==708).any(1) & (t==814).any(1)]=groups[(tag=='Hair') & (t==870).any(1) & (t==708).any(1)][0]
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
    for edge in face.edge_keys:
        seams.setdefault(edge,set()).add(groups[face.index])
for e in me.edges:
    h=v[list(e.vertices)]
    e.use_seam=bool(len(seams[e.key])>1 or (seams[e.key]=={102} and abs(h[:,0]).max()<.004 and h[:,1].min()>0))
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
    assert k.sum()>=8 and atlas._signed(uv[k]).min()>0
    uv[k]*=np.sqrt(area[k].sum()/abs(atlas._signed(uv[k])).sum())
print('all',atlas._stretch_ratio(uv,q,area),atlas._density_ratio(uv,area))
d.update(uv=uv,island=islands)
np.savez(w/'head_uv.npz',**d)
