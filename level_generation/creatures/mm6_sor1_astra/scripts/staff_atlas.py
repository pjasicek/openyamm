"""Lay out the staff independently, splitting the shaft at turned sections."""
from pathlib import Path
import bpy,sys,numpy as np,json,tempfile
P=Path(__file__).resolve().parents[1]
work=P/'work'
sys.dont_write_bytecode=True
sys.path.insert(0,str(P.parent/'claude_shared'))
import uv_atlas
tempfile.tempdir=str(work)
bpy.ops.wm.open_mainfile(filepath=str(work/'sor1_astra.blend'))
obj=bpy.data.objects['Staff']
me=obj.data
d=np.load(work/'pole.npz')
V,T=d['v']*.001,d['tri']
assert np.allclose([p.co[:] for p in me.vertices],V)
assert np.array_equal([p.vertices[:] for p in me.loop_triangles],T)
tags=np.array([me.materials[p.material_index].name for p in me.loop_triangles])
normal=np.array([c.vector[:] for c in me.corner_normals])[[p.loops[:] for p in me.loop_triangles]]
group=np.digitize(V[T].mean(1)[:,2],[-.94,-.64,-.33,-.116,.379,.508])
ids,faces=np.unique((T+group[:,None]*len(V)).ravel(),return_inverse=True)
n=bpy.data.meshes.new('Pole')
n.from_pydata(V[ids%len(V)].tolist(),[],faces.reshape(-1,3).tolist())
n.update()
obj.data=n
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active=obj
obj.select_set(True)
report=uv_atlas.unwrap(obj,weld=0,size=512,seam_rounds=1,sparrow_seconds=6,sparrow_runs=5,partuv_threshold=1.08)
uv=np.array([c.uv[:] for c in n.uv_layers.active.data]).reshape(-1,3,2)
assert np.array_equal([p.vertices[:] for p in n.polygons],faces.reshape(-1,3))
# The grip is a 495 mm uninterrupted cylinder. Reduce its aspect error
# without changing its area, then pack the corrected islands together.
grip=(V[T,2].min(1)<-.11)&(V[T,2].max(1)>.37)
assert grip.sum()==32
q=uv[grip]
z=V[T[grip],2]
axis=q[z>0].mean(0)-q[z<0].mean(0)
axis/=np.linalg.norm(axis)
factor=1.135
uv[grip]=q/factor+(q@axis)[...,None]*axis*(factor-1/factor)
islands=uv_atlas._islands(uv,T)
uv,k=uv_atlas._sparrow(uv,islands,512,1.,4,5,5,.705)
uv=uv.astype('f').astype(float)
report['use']=float(np.linalg.det(uv[:,1:]-uv[:,:1]).sum()/2)
print('staff',report['use'])
(P/'review/s3/staff_pack.json').write_text(json.dumps(report,indent=2))
np.savez(work/'staff_uv.npz',uv=uv,positions=V[T],tags=tags,normals=normal)
