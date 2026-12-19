"""Reopen the saved rig, then exercise its actual actions in Blender."""
from pathlib import Path
import bpy,sys,numpy as np
work=Path(__file__).resolve().parents[1]/'work'
data=np.load(work/'motion.npz')
keys=data['names'].tolist()
roles=[k[:-1] for k in data if k.endswith('X')]
path=str(work/'stage2.blend')
if 'verify_uv' in sys.argv:
    path=str(work/'stage3_unpainted.blend')
bpy.ops.wm.open_mainfile(filepath=path)
sc=bpy.context.scene
arm=bpy.data.objects['Astra']
ob=bpy.data.objects['Druidess']
assert len(ob.data.uv_layers)==int('verify_uv' in sys.argv) and len(bpy.data.actions)==9
assert max(len(v.groups) for v in ob.data.vertices)<=4
s=np.load(work/'surface.npz')
V,T,G=s['v'],s['tri'],s['tag']
ob.data.calc_loop_triangles()
assert np.array_equal(T,[tuple(t.vertices) for t in ob.data.loop_triangles])
weights=np.zeros_like(data['weights'])
for v in ob.data.vertices:
    for group in v.groups:weights[v.index,group.group]=group.weight
assert len(keys)==110 and np.allclose(data['weights'],weights,atol=1.e-7)
if ob.data.uv_layers:
    uv=np.array([p.uv[:] for p in ob.data.uv_layers.active.data]).reshape(-1,3,2)
    material=np.array([p.material_index for p in ob.data.polygons])
    for i,part in enumerate(['body','head']):
        atlas=np.load(work/f'{part}_uv.npz')
        assert np.array_equal(np.flatnonzero(material==i),atlas['which'])
        assert np.array_equal(uv[atlas['which']],atlas['uv'].astype('f'))
    print('Saved UV corners and weights match')
def coords():
    evaluated=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    v=np.empty(V.size,dtype=np.float32)
    evaluated.data.vertices.foreach_get('co',v)
    return v.reshape(V.shape)
assert np.allclose(V,coords(),atol=2e-6)
for role in roles:
    act=bpy.data.actions[role]
    arm.animation_data.action=act
    arm.animation_data.action_slot=act.slots[0]
    x=data[role+'X']
    meshes=[]
    joints=[]
    for f in range(len(x)):
        sc.frame_set(f//2,subframe=(f%2)/2)
        meshes.append(coords())
        joints.append([arm.pose.bones[k].head[:] for k in keys])
    vertices=np.array(meshes)
    err=np.max(abs(np.array(joints)-x),axis=(0,2))
    assert max(err)<.00005,(role,keys[err.argmax()],max(err))
    expected=np.load(work/(role+'_skin.npy'),mmap_mode='r')
    diff=np.max(abs(vertices-expected))
    assert diff<.00005,(role,diff)
    print(role,'samples',len(vertices),'max skin delta mm',round(float(diff*1000),4))
