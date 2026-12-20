"""Preserve PartUV seams outside the portrait, flatten the entire front as one chart."""
import bpy,sys,tempfile
import numpy as np
from pathlib import Path
P=Path(__file__).resolve().parents[1]
W=P/'work'
sys.dont_write_bytecode=True
sys.path.insert(0,str(P.parent/'claude_shared'))
import uv_atlas as atlas
tempfile.tempdir=str(W)
assert not (W/'uv.blend').exists()
src=W/'head_default.npz'
if not src.exists(): (W/'head_uv.npz').rename(src)
a=dict(np.load(src))
v=a['positions']
tri=np.load(W/'motion.npz')['tri'][a['which']]
front=~np.isin(a['tags'],['Hair','Ear'])&(v[:,:,1].mean(1)<-.016)
assert np.all(front[~np.isin(a['tags'],['Hair','Ear','Face'])])
bpy.ops.wm.read_factory_settings(use_empty=True)
me=bpy.data.meshes.new('Portrait')
idx,t=np.unique(tri[front],return_inverse=True)
me.from_pydata(np.load(W/'motion.npz')['v'][idx].tolist(),[],t.reshape(-1,3).tolist())
me.update()
ob=bpy.data.objects.new('Portrait',me)
bpy.context.scene.collection.objects.link(ob)
bpy.context.view_layer.objects.active=ob
ob.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.unwrap(method='MINIMUM_STRETCH',correct_aspect=False,margin=0.)
bpy.ops.object.mode_set(mode='OBJECT')
uv=a['uv'].copy()
uv[front]=np.array([p.uv[:] for p in me.uv_layers.active.data]).reshape(-1,3,2)
assert (atlas._signed(uv[front])>0).all()
# Give the uninterrupted crown and the long fall room in the square.
cuts=np.digitize(v[:,:,2].min(1),[1.256,1.58,1.686])*(np.bincount(a['islands'])[a['islands']]>450)
uv[:,:,0]+=10*(np.where(front,5,cuts))[:,None]
isle=atlas._islands(uv,tri)
assert len(np.unique(isle[front]))==1
area3=np.linalg.norm(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]),axis=-1)*.5
for i in np.unique(isle):
    m=isle==i
    uv[m]-=uv[m].mean((0,1))
    uv[m]*=np.sqrt(area3[m].sum()/abs(atlas._signed(uv[m])).sum())
print('Portrait',front.sum(),'islands',np.bincount(isle),'stretch',atlas._stretch_ratio(uv,v,area3),flush=True)
a.update(uv=uv,front=front,islands=isle)
np.savez(W/'head_charts.npz',**a)
