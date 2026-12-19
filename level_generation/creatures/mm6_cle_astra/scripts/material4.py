"""Blender preview of the same sRGB images, linear masks and 16 linear colour stops as the engine."""
import bpy,sys,json,numpy as np
from pathlib import Path
P=Path(__file__).resolve().parents[1]
work=P/'work'
tex=P/'textures'
bpy.ops.wm.open_mainfile(filepath=str(work/'rounded.blend'))
bpy.context.preferences.filepaths.save_version=0
ob,=[o for o in bpy.context.scene.objects if o.type=='MESH']
sets=json.loads((tex/'cle_ramps.json').read_text())['materials']
sys.dont_write_bytecode=True
sys.path.insert(0,str(P/'scripts'))
from shader import material
# Give the attachment an identity bind rotation in glTF (+Y along the shaft).
# Conjugate the Blender pose channels by the same half turn about the bone.
arm=ob.parent
bpy.context.view_layer.objects.active=arm
bpy.ops.object.mode_set(mode='EDIT')
arm.data.edit_bones['Staff'].roll+=np.pi
bpy.ops.object.mode_set(mode='OBJECT')
for act in bpy.data.actions:
    for curve in act.layers[0].strips[0].channelbag(act.slots[0]).fcurves:
        if not curve.data_path.startswith('pose.bones["Staff"].'):continue
        if curve.array_index in ((1,3) if curve.data_path.endswith('quaternion') else (0,2)):
            for point in curve.keyframe_points:point.co.y*=-1
            curve.update()
head=material('cle_head',[], 'cle_head',tex)
ob.data.materials[1]=head
for i,item in enumerate(sets):
    stem=item['mask'].removesuffix('_region_mask.png')
    for tier,r in item['ramps'].items():
        mat=material(stem+'_'+tier[-1],r,stem,tex)
        if tier=='cle_a': ob.data.materials[i]=mat
for space in bpy.context.screen.areas:
    if space.type=='VIEW_3D': space.spaces.active.shading.type='MATERIAL'
path=str(work/'stage4.blend')
bpy.ops.wm.save_as_mainfile(filepath=path,relative_remap=True)
bpy.ops.wm.open_mainfile(filepath=path)
sc=bpy.context.scene
ob,=[o for o in sc.objects if o.type=='MESH']
arm=ob.parent
assert len(sc.objects)==2 and len(bpy.data.actions)==9 and arm.animation_data.action is None
assert len([i for i in bpy.data.images if i.packed_file])==7
assert all(bpy.data.materials['cle_'+tier].use_fake_user for tier in 'abc')
assert len(ob.data.polygons)==12000
from hashlib import sha256
for im in bpy.data.images:
    if im.packed_file:
        assert im.packed_file.data==(tex/im.name).read_bytes(), im.name
data=np.load(work/'bound4.npz')
assert np.array_equal(data['v'],[v.co[:] for v in ob.data.vertices])
assert np.array_equal(data['tri'],[t.vertices[:] for t in ob.data.loop_triangles])
W=np.zeros_like(data['W'])
for v in ob.data.vertices:
    for m in v.groups: W[v.index,m.group]=m.weight
assert np.array_equal(W,data['W'])
norm=np.array([p.vector[:] for p in ob.data.corner_normals])
angle=np.rad2deg(2*np.arcsin(np.linalg.norm(norm-data['normals'].reshape(-1,3),axis=1).max()/2))
assert angle<.15
metrics=dict(bones=len(arm.data.bones),vertices=len(W),triangles=len(norm)//3,normal_error_deg=angle,
             packed_images=7,sha256=sha256(Path(path).read_bytes()).hexdigest(),motion={})
uv=np.array([p.uv[:] for p in ob.data.uv_layers.active.data]).reshape(-1,3,2)
for i,part in enumerate(('body','head')):
    a=np.load(work/f'{part}_uv.npz')
    assert np.array_equal(uv[a['which']],a['uv'])
    assert all(ob.data.polygons[int(j)].material_index==i for j in a['which'])
# Every keyed and intervening half frame still moves like the contact-tested mesh.
count=0
for act in bpy.data.actions:
    arm.animation_data.action=act
    arm.animation_data.action_slot=act.slots[0]
    motion=np.load(work/('s4_'+act.name+'.npy'),mmap_mode='r')
    v=np.empty(motion[0].size,'f')
    error=0.
    for f,expected in enumerate(motion):
        sc.frame_set(f//2,subframe=.5*(f%2))
        ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices.foreach_get('co',v)
        assert np.max(np.abs(expected.ravel()-v*1000))<.04,(act.name,f)
        count+=1
        error=max(error,float(np.max(np.abs(expected.ravel()-v*1000))))
    metrics["motion"][act.name]=dict(samples=len(motion),max_mm=error)
print('Verified saved master',len(arm.data.bones),'bones',count,'samples')

assert count==727
(P/'review/s4/master.json').write_text(json.dumps(metrics,indent=2))
