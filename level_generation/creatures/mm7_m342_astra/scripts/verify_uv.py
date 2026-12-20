"""Reopen the mapped rig and compare every half-frame against the collision-tested surface."""
from pathlib import Path
import bpy,numpy as np,json
P=Path(__file__).resolve().parents[1]
w=P/'work'
d=np.load(w/'bound.npz')
scene=w/'uv.blend'
bpy.ops.wm.open_mainfile(filepath=str(scene))
sc=bpy.context.scene
arm=bpy.data.objects['Astra']
ob=bpy.data.objects['M342']
me=ob.data
assert np.array_equal(d['tri'],[p.vertices[:] for p in me.polygons])
assert np.array_equal(d['uv'].reshape(-1,2),[u.uv[:] for u in me.uv_layers.active.data])
assert np.array_equal(d['head'],[p.material_index for p in me.polygons])
assert len(bpy.data.actions)==8 and len(arm.data.bones)==116
report={}
for act in bpy.data.actions:
    arm.animation_data.action=act
    arm.animation_data.action_slot=act.slots[0]
    saved=np.load(w/(act.name+'_actual.npy'),mmap_mode='r')
    v=np.empty(d['v'].size,dtype=np.float32)
    peak=0
    evaluated=[]
    for f,measured in enumerate(saved):
        sc.frame_set(f//2,subframe=.5*(f%2))
        ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices.foreach_get('co',v)
        evaluated.append(v.reshape(-1,3)*1000)
        peak=max(peak,float(abs(evaluated[-1]-measured).max()))
    print(act.name,peak)
    assert peak<.002
    del saved
    np.save(w/(act.name+'_actual.npy'),np.asarray(evaluated))
    report[act.name]=dict(samples=len(evaluated),peak_error_mm=peak)
(P/'review/s2c/uv_rig.json').write_text(json.dumps(report,indent=2))
