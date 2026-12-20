"""Blender preview of the same sRGB images, linear masks and 16 linear colour stops as the engine."""
import bpy,sys,json,numpy as np
from pathlib import Path
P=Path(__file__).resolve().parents[1]
work=P/'work/s4'
revision=next((v for v in sys.argv if v in ('s4b','s4c')), 's4')
tex=P/'textures'/revision
bpy.ops.wm.open_mainfile(filepath=str(work/'uv.blend'))
bpy.context.preferences.filepaths.save_version=0
ob,=[o for o in bpy.context.scene.objects if o.type=='MESH']
sets=json.loads((tex/'m406_ramps.json').read_text())['materials']
sys.dont_write_bytecode=True
sys.path.insert(0,str(P/'scripts'))
from shader import material
for i,item in enumerate(sets):
    stem=item['mask'].removesuffix('_region_mask.png')
    for tier,r in item['ramps'].items():
        mat=material(stem+'_'+tier[-1],r,stem,tex)
        if tier=='m406_a': ob.data.materials[i]=mat
for space in bpy.context.screen.areas:
    if space.type=='VIEW_3D': space.spaces.active.shading.type='MATERIAL'
path=str(work.parent/revision/'m406.blend')
bpy.ops.wm.save_as_mainfile(filepath=path,relative_remap=True)
bpy.ops.wm.open_mainfile(filepath=path)
sc=bpy.context.scene
ob,=[o for o in sc.objects if o.type=='MESH']
arm=ob.parent
assert len(sc.objects)==2 and len(bpy.data.actions)==10 and arm.animation_data.action is None
assert len([i for i in bpy.data.images if i.packed_file])==8
assert all(bpy.data.materials[k].use_fake_user for k in [stem+"_"+t for stem in ("m406","m406_head") for t in "abc"])
assert len(ob.data.polygons)==11688
uv=np.array([p.uv[:] for p in ob.data.uv_layers.active.data]).reshape(-1,3,2)
for i,part in enumerate(('body','head')):
    a=np.load(work.parent/f'{part}_uv.npz')
    assert np.array_equal(uv[a['which']],a['uv'])
    assert all(ob.data.polygons[int(j)].material_index==i for j in a['which'])
# Every keyed and intervening half frame still moves like the contact-tested mesh.
count=0
for act in bpy.data.actions:
    arm.animation_data.action=act
    arm.animation_data.action_slot=act.slots[0]
    motion=np.load(work/(act.name+'_actual.npy'),mmap_mode='r')
    v=np.empty(motion[0].size,'f')
    for f,expected in enumerate(motion):
        sc.frame_set(f//2,subframe=.5*(f%2))
        ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices.foreach_get('co',v)
        assert np.max(np.abs(expected.ravel()-v*1000))<.04,(act.name,f)
        count+=1
print('Verified saved master',len(arm.data.bones),'bones',count,'samples')
