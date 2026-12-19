"""Bake the same local poses into an editable Blender armature, then reopen and sample each action."""
from pathlib import Path
import bpy,sys,numpy as np,json
from mathutils import Matrix,Vector
P=Path(__file__).resolve().parents[1]
W=P/'work/s2'
data=np.load(W/'rig.npz')
names=data['names'].tolist()
bind=data['bind']
parent=data['parents']
J=data['joints']
weight=data['weights']
v=data['v']
staff=data['wood']
def meters(m):
    r=m.copy()
    r[:,:3,3]*=.001
    return r
bpy.ops.wm.open_mainfile(filepath=str(P/'work/sor1_astra.blend'))
sc=bpy.context.scene
sc.render.fps=30
sc.frame_start=0
body=bpy.data.objects['Sorcerer']
pole=bpy.data.objects['Staff']
for t,tag in zip(body.data.loop_triangles,data['tags']):
    p=body.data.polygons[t.polygon_index]
    if body.data.materials[p.material_index].name!=tag:
        assert body.data.materials[p.material_index].name=='Robe' and tag=='Neck'
        p.material_index=body.data.materials.find('Neck')
pole.location=(0,0,0)
body.data.vertices.foreach_set('co',(v*.001).astype('f').ravel())
body.data.update()
B=names.index('B_Staff')
wood=staff+bind[B,:3,3]
pole.data.vertices.foreach_set('co',(wood*.001).astype('f').ravel())
pole.data.update()
arm=bpy.data.armatures.new('Sorcerer · Lich King')
rig=bpy.data.objects.new('Astra',arm)
sc.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig
bpy.ops.object.select_all(action='DESELECT')
rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
for i,name in enumerate(names):
    bone=arm.edit_bones.new(name)
    m=Matrix(meters(bind)[i])
    bone.head=m.translation
    bone.tail=m@Vector((0,.042 if 'Bip01' in name and not name[-1].isdigit() else .018,0))
    bone.align_roll(m.to_3x3()@Vector((0,0,1)))
    if parent[i]>=0:bone.parent=arm.edit_bones[names[parent[i]]]
bpy.ops.object.mode_set(mode='OBJECT')
for n in names:body.vertex_groups.new(name=n)
for k,(bones,ws) in enumerate(zip(J,weight)):
    for b,a in zip(bones,ws):
        if a>0:body.vertex_groups[int(b)].add([k],a,'REPLACE')
pole.vertex_groups.new(name=names[B]).add(list(range(len(staff))),1,'REPLACE')
for ob in [body,pole]:
    ob.modifiers.new('Skin','ARMATURE').object=rig
    ob.hide_render=False
rig.data.display_type='STICK'
rig.show_in_front=False
rig.animation_data_create()
rest=np.array([arm.bones[n].matrix_local for n in names])
assert np.max(abs(meters(bind)-rest))<.001
inv=np.linalg.inv(rest)
corr=inv.copy()
corr[1:]=inv[1:]@rest[parent[1:]]
actions=json.loads((W/'clips.json').read_text())
for role in actions:
    g=np.load(W/(role+'_bake.npy'))
    act=bpy.data.actions.new(role)
    act.use_fake_user=True
    rig.animation_data.action=act
    last=[None]*len(names)
    for k,row in enumerate(g):
        M=meters(row)@rest
        loc=M.copy()
        loc[1:]=np.linalg.inv(M[parent[1:]])@M[1:]
        values=corr@loc
        for i,n in enumerate(names):
            p=rig.pose.bones[n]
            t,r,u=Matrix(values[i]).decompose()
            if last[i] and last[i].dot(r)<0:r.negate()
            last[i]=r
            p.location=t
            p.rotation_quaternion=r
            p.scale=u
            for key in ('location','rotation_quaternion','scale'):
                p.keyframe_insert(key,frame=k*.5,group=n)
    for fc in act.layers[0].strips[0].channelbag(act.slots[0]).fcurves:
        for pt in fc.keyframe_points:pt.interpolation='LINEAR'
    print(role,'baked',flush=True)
rig.animation_data.action=bpy.data.actions['Standing']
sc.frame_end=actions['Standing'][1]
sc.frame_set(0)
bpy.context.preferences.filepaths.save_version=0
file=str(W/'sor1_rig.blend')
bpy.ops.wm.save_as_mainfile(filepath=file,compress=True)
bpy.ops.wm.open_mainfile(filepath=file)
sc=bpy.context.scene
rig=bpy.data.objects['Astra']
errors={}
for role in actions:
    rig.animation_data.action=bpy.data.actions[role]
    g=np.load(W/(role+'_bake.npy'))
    for k in sorted(set([0,len(g)//3,len(g)//2,len(g)-1])):
        sc.frame_set(k//2,subframe=(k%2)/2)
        deps=bpy.context.evaluated_depsgraph_get()
        M=np.einsum('nk,nkij->nij',weight,g[k,J,:3])
        target=np.einsum('nij,nj->ni',M,np.c_[v,np.ones(len(v))])
        for n,t in [('Sorcerer',target),('Staff',wood@g[k,B,:3,:3].T+g[k,B,:3,3])]:
            me=bpy.data.objects[n].evaluated_get(deps).data
            a=np.empty(3*len(t),np.float32)
            me.vertices.foreach_get('co',a)
            err=float(np.abs(a.reshape(-1,3)*1000-t).max())
            errors[role]=max(errors.get(role,0),err)
            assert err<.1,(role,k,n,err)
print(errors)
(W/'reopened.json').write_text(json.dumps(errors,indent=2))
