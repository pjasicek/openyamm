"""Keep the Stage 5 packed scene editable. Replay the fitted Attack on the original bone axes."""
from pathlib import Path
import bpy, json
from mathutils import Matrix
import numpy as np

P=Path(__file__).resolve().parents[1]
W=P/'work'
D=W/'s5b'
data=np.load(W/'motion.npz')
fit=np.load(D/'motion.npz')
X,R=fit['pos']*.001,fit['rot']
channels=set(json.loads((P/'review/s5b/receipt.json').read_text())['channels'].values())
names=data['names'].tolist()
H=data['h']
def attack():
    arm=bpy.data.objects['Astra']
    act=bpy.data.actions['Attack']
    arm.animation_data.action=act
    arm.animation_data.action_slot=act.slots[0]
    return arm,act

bpy.ops.wm.open_mainfile(filepath=str(W/'s5/m406.blend'))
arm,act=attack()
for i,key in enumerate(names):
    p=data['parent'][i]
    name=key.removeprefix('Bip01 ')
    loc=name+' translation' in channels
    turn=name+' rotation' in channels
    if not (loc or turn):continue
    bone=arm.pose.bones[key]
    basis=np.array(bone.bone.matrix_local)[:3,:3]
    pre=R[:,p].transpose(0,2,1)
    xyz=((pre@(X[:,i]-X[:,p])[:,:,None])[:,:,0]-H[i]+H[p])@basis
    rotations=basis.T@pre@R[:,i]@basis
    last=None
    for frame in range(len(X)):
        if loc:
            bone.location=xyz[frame]
            bone.keyframe_insert(data_path='location',frame=frame/2,group=key)
        if turn:
            quat=Matrix(rotations[frame]).to_quaternion()
            if last is not None and last.dot(quat)<0:quat.negate()
            bone.rotation_quaternion=quat
            bone.keyframe_insert(data_path='rotation_quaternion',frame=frame/2,group=key)
            last=quat
for fc in act.layers[0].strips[0].channelbag(act.slots[0]).fcurves:
    for pt in fc.keyframe_points:pt.interpolation='LINEAR'
assert list(act.frame_range)==[0,44]
arm.animation_data.action=None
for bone in arm.pose.bones:bone.matrix_basis=Matrix.Identity(4)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(D/'m406.blend'),compress=True)
bpy.ops.wm.open_mainfile(filepath=str(D/'m406.blend'))
arm,act=attack()
obj=bpy.data.objects['M406']
mesh=np.load(W/'s5/mesh_safe.npz')
assert len(obj.data.polygons)==10560 and len(bpy.data.actions)==10
actual=np.empty(len(obj.data.vertices)*3,np.float32)
errors=[]
for k,v in enumerate(np.load(D/'samples.npz')['v']):
    bpy.context.scene.frame_set(k//2,subframe=(k%2)/2)
    obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices.foreach_get('co',actual)
    errors.append(np.linalg.norm(actual.reshape(-1,3)*1000-v[mesh['src_index']],axis=1).max())
print('Reloaded master vs GLB max mm',max(errors))
assert len(errors)==89 and max(errors)<.05
(P/'review/s5b/packed.json').write_text(json.dumps(dict(samples=len(errors),max_error_mm=float(max(errors)))))
