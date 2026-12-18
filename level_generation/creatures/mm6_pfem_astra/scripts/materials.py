"""Blender preview of the same sRGB images, linear red mask and 16 linear colour stops as the engine."""
import bpy,sys,json,numpy as np
from pathlib import Path
P=Path(__file__).resolve().parents[1]
work=P/'work'
tex=P/'textures'
bpy.ops.wm.open_mainfile(filepath=str(work/'uv.blend'))
bpy.context.preferences.filepaths.save_version=0
ob,=[o for o in bpy.context.scene.objects if o.type=='MESH']
ramps=json.loads((tex/'pfem_ramps.json').read_text())['materials'][0]['ramps']
def material(name,regions=None):
    stem='pfem' if regions else 'pfem_head'
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    mat.use_fake_user=True
    mat['openyamm_specular_mask']=True
    mat['openyamm_specular']=1.
    tree=mat.node_tree
    bs=tree.nodes['Principled BSDF']
    bs.location=(400,80)
    tree.nodes['Material Output'].location=(730,80)
    link=tree.links.new
    def node(key,x,y):
        n=tree.nodes.new('ShaderNode'+key)
        n.location=(x,y)
        return n
    def image(kind,y):
        n=node('TexImage',-1220,y)
        n.image=bpy.data.images.load(str(tex/f'{stem}_{kind}.png'),check_existing=True)
        if kind!='basecolor': n.image.colorspace_settings.name='Non-Color'
        if not n.image.packed_file: n.image.pack()
        return n.outputs[0]
    color=image('basecolor',620)
    if regions:
        lum=node('VectorMath',-890,530)
        lum.operation='DOT_PRODUCT'
        link(color,lum.inputs[0])
        lum.inputs[1].default_value=(.2126,.7152,.0722)
        mask=node('SeparateColor',-825,222)
        link(image('region_mask',240),mask.inputs[0])
        for i,ramp in enumerate(regions):
            y=530-275*i
            r=node('MapRange',-655,y)
            link(lum.outputs['Value'],r.inputs[0])
            r.inputs[1].default_value,r.inputs[2].default_value=ramp['range']
            stops=node('ValToRGB',-414,y)
            link(r.outputs[0],stops.inputs[0])
            elements=stops.color_ramp.elements
            elements.remove(elements[1])
            for j,col in enumerate(ramp['colors']):
                e=elements.new(j/15) if j else elements[0]
                e.color=(*col,1)
            tint=node('MixRGB',-100+i*200,y)
            link(mask.outputs[i],tint.inputs[0])
            link(color,tint.inputs[1])
            link(stops.outputs[0],tint.inputs[2])
            color=tint.outputs[0]
    link(color,bs.inputs['Base Color'])
    orm=node('SeparateColor',-640,-120)
    link(image('orm',-102),orm.inputs[0])
    link(orm.outputs[1],bs.inputs['Roughness'])
    link(orm.outputs[2],bs.inputs['Metallic'])
    spec=node('Math',-282,-75)
    spec.operation='MULTIPLY'
    spec.inputs[1].default_value=.5
    link(orm.outputs[0],spec.inputs[0])
    link(spec.outputs[0],bs.inputs['Specular IOR Level'])
    normal=node('NormalMap',-520,-426)
    link(image('normal',-470),normal.inputs['Color'])
    link(normal.outputs[0],bs.inputs['Normal'])
    return mat
for name,r in ramps.items(): material(name,r)
ob.data.materials[0]=bpy.data.materials['pfem_a']
ob.data.materials[1]=material('pfem_head')
for space in bpy.context.screen.areas:
    if space.type=='VIEW_3D': space.spaces.active.shading.type='MATERIAL'
path=str(work/'pfem_astra.blend')
bpy.ops.wm.save_as_mainfile(filepath=path,relative_remap=True)
bpy.ops.wm.open_mainfile(filepath=path)
sc=bpy.context.scene
ob,=[o for o in sc.objects if o.type=='MESH']
arm=ob.parent
assert len(sc.objects)==2 and len(bpy.data.actions)==8 and arm.animation_data.action is None
assert len([i for i in bpy.data.images if i.packed_file])==7
assert all(bpy.data.materials[k].use_fake_user for k in ramps)
assert len(ob.data.polygons)==11476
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
    motion=np.load(work/(act.name+'.npy'),mmap_mode='r')
    v=np.empty(motion[0].size,'f')
    for f,expected in enumerate(motion):
        sc.frame_set(f//2,subframe=.5*(f%2))
        ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices.foreach_get('co',v)
        assert np.max(np.abs(expected.ravel()-v))<2e-6,(act.name,f)
        count+=1
print('Verified saved master',len(arm.data.bones),'bones',count,'samples')
