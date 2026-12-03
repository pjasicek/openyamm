"""Fit the PeasantMale rest frames to MM7's measured joints. Retain the reduced, UV-mapped MM7 body."""
from pathlib import Path
import json
import sys
import bpy
import numpy as np
from mathutils import Matrix, Vector

project = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project.parent / 'claude_shared/floor'))
from glb_pose import Glb, Model

work = project / 'work'
old = Model(Glb(work / 'before_rework/mm7_m352.glb'))
donor = Model(Glb(work / '01_pmale.glb'))
bones = [donor.glb.json['nodes'][i]['name'] for i in donor.joints]
def transforms(model, pose):
    return {n['name']: m for n, m in zip(model.glb.json['nodes'], model.world(pose))}
D = transforms(donor, {})
M = transforms(old, {})
parent = {donor.glb.json['nodes'][i]['name']: donor.glb.json['nodes'][p]['name']
          for i,p in enumerate(donor.parent) if p >= 0}
remap = dict(zip(('B_Pelvis','B_Spine','B_Spine1','B_Spine2','B_Neck','B_Head'),
                 ('Bip01 Spine','Bip01 Spine1','Bip01 Spine2','Bip01 Spine3','Bip01 Neck','Bip01 Head')))
for side in 'LR':
    for part in ('Thigh','Calf','Foot','Toe0','Clavicle','UpperArm','Forearm','Hand','Finger0','Finger01','Finger1','Finger11'):
        name = f'B_{side}_{part}'
        if name not in M:
            name = f'B_{side}_Finger0.001'
        remap[name] = f'Bip01 {side} {part}'
P = {b:M[a][:3,3] for a,b in remap.items()}
W = {}
for b in bones:
    w = D[b].copy()
    if b in P:
        w[:3,3] = P[b]
    elif b == 'Scene Root':
        pass
    elif b == 'root_bone':
        w[:3,3] += P['Bip01 Spine'] - D['Bip01 Spine'][:3,3]
    else:
        w = W[parent[b]] @ np.linalg.inv(D[parent[b]]) @ D[b]
    child = next((b.rsplit(' ',1)[0] + ' ' + c for k,c in (
        ('UpperArm','Forearm'),('Forearm','Hand'),('Thigh','Calf'),('Calf','Foot'),('Hand','Finger1'))
        if b.endswith(' '+k)), None)
    if child:
        a = Vector(D[child][:3,3]-D[b][:3,3]); t = Vector(P[child]-P[b])
        rot = np.array(a.rotation_difference(t).to_matrix())
        w[:3,:3] = rot @ D[b][:3,:3]
    W[b] = w
assert max(np.linalg.norm(W[b][:3,3]-p) for b,p in P.items()) < 1e-6
# Body and joints already share a floor origin. The donor clip offsets its scene root from a pelvis-centred bind.
(work/'02_rig.json').write_text(json.dumps({b:w.tolist() for b,w in W.items()},indent=1))
C = np.array([[1,0,0,0],[0,0,-1,0],[0,1,0,0],[0,0,0,1]])
bpy.ops.wm.read_factory_settings(use_empty=True)
data = bpy.data.armatures.new('PeasantMale')
rig = bpy.data.objects.new('MM9_Rig',data); bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig; rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
for b,w in W.items():
    e=data.edit_bones.new(b); bw=Matrix((C@w).tolist())
    e.head=bw.translation; e.tail=e.head+bw.to_3x3().col[1]*.035
    e.align_roll(bw.to_3x3().col[2])
    if b in parent: e.parent=data.edit_bones[parent[b]]
bpy.ops.object.mode_set(mode='OBJECT')
pr=old.primitives[0]; g=old.glb
attrs=g.json['meshes'][0]['primitives'][0]['attributes']
pos=g.accessor(attrs['POSITION']); uv=g.accessor(attrs['TEXCOORD_0'])
joints=[g.json['nodes'][i]['name'] for i in old.joints]
old_weights=pr['weights']; old_indexes=pr['joints']; tri=pr['triangles']
# UV splits are loop data in Blender. Recover the connected shells before diffusion and cuff classification.
_,idx,inv=np.unique(np.round(pos,6),axis=0,return_index=True,return_inverse=True)
inv=inv.ravel(); faces=inv[tri]; points=pos[idx]@C[:3,:3].T
mesh=bpy.data.meshes.new('M352'); mesh.from_pydata(points.tolist(),[],faces.tolist());mesh.update()
body=bpy.data.objects.new('Body',mesh);bpy.context.scene.collection.objects.link(body)
uvl=mesh.uv_layers.new(name='UVMap')
uvl.data.foreach_set('uv',(uv[tri.ravel()]*[1,-1]+[0,1]).ravel())
weights=np.zeros((len(idx),len(bones))); indirect={}
for name in joints:
    if name not in remap:
        s=name.split('_')[1]
        if 'Finger' in name: indirect[name]=f'Bip01 {s} Hand'
        elif 'Twist' in name: indirect[name]=f'Bip01 {s} '+name.split('_')[-1].replace('Twist','')
        else: raise ValueError(name)
lut=np.array([bones.index((remap|indirect)[n]) for n in joints])
for k in range(4): np.add.at(weights,(np.arange(len(idx)),lut[old_indexes[idx,k]]),old_weights[idx,k])
# Diffuse on the welded MM7 surface, so close-fitting trousers, sleeves and the beard keep their own chains.
edge=np.array([e.vertices[:] for e in mesh.edges]); a,b=np.vstack((edge,edge[:,::-1])).T
total=np.bincount(a,minlength=len(idx)).clip(1)
for _ in range(2):
    nb=np.zeros_like(weights);np.add.at(nb,a,weights[b]);weights=.85*weights+.15*nb/total[:,None]
groups=[body.vertex_groups.new(name=n) for n in bones]
for i,row in enumerate(weights):
    ids=np.argsort(row)[-4:];ids=ids[row[ids]>.0001]
    for j in ids: groups[j].add([i],float(row[j]/row[ids].sum()),'REPLACE')
body.parent=rig;mod=body.modifiers.new('Armature','ARMATURE');mod.object=rig
adj=[[] for _ in points]
for i,j in edge: adj[i].append(j);adj[j].append(i)
labels=np.full(len(points),-1)
counts=[]
for i in range(len(points)):
    if labels[i]>=0: continue
    stack=[i];group=len(counts);labels[i]=group;vs=[]
    while stack:
        v=stack.pop();vs.append(v)
        for j in adj[v]:
            if labels[j]<0: labels[j]=group;stack.append(j)
    counts.append(len(vs))
hand_ids={labels[np.argmin(np.linalg.norm(pos[idx]-M[f'B_{s}_Finger11'][:3,3],axis=1))] for s in 'LR'}
assert len(hand_ids)==2
skin=mesh.attributes.new('forearm_skin','INT','FACE')
skin.data.foreach_set('value',np.isin(labels[faces[:,0]],list(hand_ids)).astype(np.int32))
h=mesh.attributes.new('head','INT','FACE')
h.data.foreach_set('value',(np.mean(uv[tri][:,:,0],axis=1)>.51).astype(np.int32))
for f in mesh.polygons: f.use_smooth=True
bpy.ops.wm.save_as_mainfile(filepath=str(work/'02_fitted.blend'))
print('FIT', len(faces),'triangles',len(bones),'joints; forearms',[(int(i),counts[i]) for i in hand_ids])
