"""An independent square for the gold and wood, with no paid prop draw."""
from pathlib import Path
import bpy,bmesh,sys,tempfile,json
import numpy as np
P=Path(__file__).resolve().parents[1]
w=P/'work'
sys.dont_write_bytecode=True
sys.path.insert(0,str(P.parent/'claude_shared'))
import uv_atlas
tempfile.tempdir=str(w)
bpy.ops.wm.open_mainfile(filepath=str(w/'cle_staff_astra.blend'))
bpy.context.preferences.filepaths.save_version=0
ob=bpy.data.objects['Staff']
me=ob.data
v=np.array([i.co[:] for i in me.vertices])
t=np.array([i.vertices[:] for i in me.loop_triangles])
tags=np.array([me.materials[i.material_index].name for i in me.loop_triangles])
n=np.array([i.vector[:] for i in me.corner_normals])[[i.loops[:] for i in me.loop_triangles]]
me=bpy.data.meshes.new('Staff')
me.from_pydata(v.tolist(),[],t.tolist())
ob.data=me
for f in me.polygons:f.use_smooth=True
me.update()
me.normals_split_custom_set(n.reshape(-1,3).tolist())
bpy.context.view_layer.objects.active=ob
ob.select_set(True)
assert not (P/'review/STAGE3_REPORT.md').exists()
if (w/'staff_layout.blend').exists():
    report=json.loads((P/'review/s3/staff_pack.json').read_text())
    me.uv_layers.new().data.foreach_set('uv',np.load(w/'staff_seed.npz')['uv'].astype('f').ravel())
else:
    report=uv_atlas.unwrap(ob,size=1024,sparrow_seconds=8,seam_rounds=2)
    np.savez(w/'staff_seed.npz',uv=np.array([i.uv[:] for i in me.uv_layers.active.data]))
print(report)

assert np.array_equal([i.vertices[:] for i in me.polygons],t)
assert np.allclose([i.co[:] for i in me.vertices],v,atol=1.e-8)
uv=np.array([i.uv[:] for i in me.uv_layers.active.data]).reshape(-1,3,2)
# Give the finial and foot extra area. A seam at the grip lets the gold shaft pack in two.
wood=tags=='Wood'
gold=(~wood)&(v[t,2].min(1)>-.319)&(v[t,2].max(1)<.290)
u=uv[wood]
high=v[t[wood],2]>-.5
axis=u[high].mean(0)-u[~high].mean(0)
axis/=np.linalg.norm(axis)
uv[wood]=u*.94-.022*(u@axis)[...,None]*axis
uv[~wood&~gold]*=1.067
uv[gold&(v[t,2].mean(1)<-.056)]+=2
islands=uv_atlas._islands(uv,t)
uv,k=uv_atlas._sparrow(uv,islands,1024,1.,4,9,6,.665)
uv=uv.astype('f').astype(float)
report['final_use']=float(np.linalg.det(uv[:,1:]-uv[:,:1]).sum()/2)
report['final_islands']=len(set(islands))
print('staff',report['final_use'])
(P/'review/s3/staff_pack.json').write_text(json.dumps(report,indent=2))
me.uv_layers.active.data.foreach_set('uv',uv.astype('f').ravel())
me.update()
assert (np.linalg.det(uv[:,1:]-uv[:,:1])>0).all()
np.savez(w/'staff_uv.npz',uv=uv,positions=v[t],tags=tags)
bpy.ops.wm.save_as_mainfile(filepath=str(w/'staff_layout.blend'))
bpy.ops.export_scene.gltf(filepath=str(w/'staff.glb'),export_format='GLB',export_animations=False,export_skins=False)
