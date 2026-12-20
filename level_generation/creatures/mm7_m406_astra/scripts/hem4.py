"""On the frozen rig, smooth only the last paired row of each hem."""
from pathlib import Path
import bpy,json,numpy as np
P=Path(__file__).resolve().parents[1]
W=P/'work'
D=W/'s4'
D.mkdir(exist_ok=True)
out=P/'review/s4'
out.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(W/'uv.blend'))
bpy.context.preferences.filepaths.save_version=0
ob=bpy.data.objects['M406']
me=ob.data
bd=dict(np.load(W/'bound.npz'))
v=bd['v']
old=v.copy()
s=json.loads((W/'sections.json').read_text())
report={}
for k,panel in enumerate(s['panels']):
    a,b=panel[-1]
    t=np.linspace(-1,1,len(a))
    # Keep a shallow, asymmetric arch over each flute and take up the sides.
    z=698+10*k+8*t*t+1.9*np.cos(5*np.pi*t+.43*k)+.69*np.sin(9*t)
    z[4+k*3]-=1.2
    v[a,2]=z/1000
    v[b,2]=v[a,2]+old[b,2]-old[a,2]
    assert np.allclose(v[b]-v[a],old[b]-old[a])
    delta=lambda p:float(np.max(abs(np.diff(p[a,2])))*1000)
    report[['front','back'][k]]=dict(before_mm=delta(old),after_mm=delta(v))
    assert delta(v)<6,delta(v)
changed=np.flatnonzero((old!=v).any(1))
assert len(changed)==76 and np.array_equal(old[:,:2],v[:,:2])
for j in changed:me.vertices[int(j)].co=v[j]
me.update()
assert np.array_equal(bd['tri'],[p.vertices[:] for p in me.polygons])
bd['v']=np.array([q.co[:] for q in me.vertices])
bd['normals']=np.array([q.vector[:] for q in me.corner_normals]).reshape(-1,3,3)
uv=np.array([q.uv[:] for q in me.uv_layers.active.data]).reshape(-1,3,2)
for part in ['body','head']:
    a=np.load(W/f'{part}_uv.npz')
    assert np.array_equal(uv[a['which']],a['uv'])
np.savez(D/'bound.npz',**bd)
bpy.ops.wm.save_as_mainfile(filepath=str(D/'uv.blend'))
sc=bpy.context.scene
arm=ob.parent
for act in bpy.data.actions:
    arm.animation_data.action=act
    arm.animation_data.action_slot=act.slots[0]
    prev=np.load(W/f'{act.name}_actual.npy')
    poses=np.empty_like(prev)
    for i,coords in enumerate(poses):
        sc.frame_set(i//2,subframe=.5*(i%2))
        ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices.foreach_get('co',coords.ravel())
    poses*=1000
    assert np.max(abs(np.delete(poses-prev,changed,axis=1)))<.005
    np.save(D/f'{act.name}_actual.npy',poses)
print(report)
(out/'hem.json').write_text(json.dumps(report,indent=2))
