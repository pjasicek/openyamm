"""Update the original welded vertex groups and check the reloaded Attack against the export."""
from pathlib import Path
import bpy, json, numpy as np

P=Path(__file__).resolve().parents[1]
W=P/'work'
D=W/'s6'
raw=(D/'shoulders.glb').read_bytes()
doc=json.loads(raw[20:20+int.from_bytes(raw[12:16],'little')])
names=[doc['nodes'][j]['name'] for j in doc['skins'][0]['joints']]
src=np.load(W/'s5/mesh_safe.npz')['src_index']
goal=np.load(D/'weights.npy')[src]
bpy.ops.wm.open_mainfile(filepath=str(W/'s5b/m406.blend'))
obj=bpy.data.objects['M406']
groups=[obj.vertex_groups[n] for n in names]
def weights(obj):
    indices={obj.vertex_groups[n].index:i for i,n in enumerate(names)}
    w=np.zeros_like(goal)
    for vertex in obj.data.vertices:
        for group in vertex.groups:w[vertex.index,indices[group.group]]=group.weight
    return w
ids=np.where(np.max(abs(weights(obj)-goal),axis=1)>1.e-6)[0].tolist()
assert len(ids)==json.loads((P/'review/s6/receipt.json').read_text())['modified_welded_vertices'][0],len(ids)
for group in groups:group.remove(ids)
for i in ids:
    for j in np.flatnonzero(goal[i]):groups[j].add([i],float(goal[i,j]),'REPLACE')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(D/'m406.blend'),compress=True)
bpy.ops.wm.open_mainfile(filepath=str(D/'m406.blend'))
obj=bpy.data.objects['M406']
assert len(obj.data.polygons)==10560 and len(bpy.data.actions)==10
assert np.max(abs(weights(obj)-goal))<1.e-6
arm=bpy.data.objects['Astra']
act=bpy.data.actions['Attack']
arm.animation_data.action=act
arm.animation_data.action_slot=act.slots[0]
actual=np.empty(len(src)*3,np.float32)
errors=[]
for k,v in enumerate(np.load(D/'Attack_actual.npy')):
    bpy.context.scene.frame_set(k//2,subframe=(k%2)/2)
    obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices.foreach_get('co',actual)
    errors.append(np.linalg.norm(actual.reshape(-1,3)*1000-v[src],axis=1).max())
print('Reloaded master vs GLB max mm',max(errors))
assert len(errors)==89 and max(errors)<.05
(P/'review/s6/packed.json').write_text(json.dumps(dict(samples=len(errors),max_error_mm=float(max(errors)))))
