"""Apply the export's binding to a copy of the packed master. Check every unaffected point against S2b."""
from pathlib import Path
import bpy, json, numpy as np

P=Path(__file__).resolve().parents[1]
work=P/'work'
(work/'s5').mkdir(exist_ok=True)
data=np.load(work/'turn_weights.npz')
w=data['weights']
mask=w.sum(1)>0
idx=np.flatnonzero(mask).tolist()
bpy.ops.wm.open_mainfile(filepath=str(work/'stage3.blend'))
bpy.context.preferences.filepaths.save_version=0
ob=bpy.data.objects['Peasant']
assert np.array_equal(np.load(work/'bound.npz')['v'],[v.co[:] for v in ob.data.vertices])
groups=[ob.vertex_groups[b] for b in data['bones'].tolist()]
assert all(g.group in [b.index for b in groups] for i in idx for g in ob.data.vertices[i].groups)
for column,g in enumerate(groups):
    g.remove(idx)
    for i in idx:
        if w[i,column]:g.add([i],float(w[i,column]),'REPLACE')
path=str(work/'stage5.blend')
bpy.ops.wm.save_as_mainfile(filepath=path)
bpy.ops.wm.open_mainfile(filepath=path)
sc=bpy.context.scene
ob=bpy.data.objects['Peasant']
arm=ob.parent
assert len(arm.data.bones)==105 and len(bpy.data.actions)==7
result={}
for act in bpy.data.actions:
    arm.animation_data.action=act
    arm.animation_data.action_slot=act.slots[0]
    prev=np.load(work/(act.name+'_actual.npy'),mmap_mode='r')
    curr=np.empty_like(prev)
    for k,frame in enumerate(curr):
        sc.frame_set(k//2,subframe=.5*(k%2))
        ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices.foreach_get('co',frame.ravel())
    curr*=1000
    delta=float(np.linalg.norm(curr[:,~mask]-prev[:,~mask],axis=-1).max())
    print(act.name,len(curr),delta,flush=True)
    assert delta<.001
    np.save(work/'s5'/(act.name+'_actual.npy'),curr)
    result[act.name]=dict(samples=len(curr),outside_points=int(sum(~mask)),outside_max_mm=delta)
assert sum(d['samples'] for d in result.values())==615
(P/'review/look/master.json').write_text(json.dumps(result,indent=2)+'\n')
