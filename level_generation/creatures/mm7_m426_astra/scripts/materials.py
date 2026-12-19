"""Blender preview of the same sRGB images, linear red mask and 16 linear colour stops as the engine."""
import bpy,sys,json,numpy as np
from pathlib import Path
P=Path(__file__).resolve().parents[1]
work=P/'work'
tex=P/'textures'
bpy.ops.wm.open_mainfile(filepath=str(work/'m426_astra_rig.blend'))
bpy.context.preferences.filepaths.save_version=0
ob=bpy.data.objects['M426']
wand=bpy.data.objects['Staff']
def mesh_from(path,name):
    with bpy.data.libraries.load(str(work/path)) as (_,dst):
        dst.meshes=[name]
    return dst.meshes[0]
ob.data=mesh_from('uv.blend','Warlock')
wand.data=mesh_from('wand_uv.blend','Wand')
for poly in wand.data.polygons:poly.use_smooth=True
wand.data.normals_split_custom_set(np.load(work/'wand.npz')['normals'].reshape(-1,3).tolist())
data=dict(np.load(work/'bound.npz'))
for group,k in zip(ob.vertex_groups,data['names']):group.name='B_'+k
assert [g.name for g in ob.vertex_groups]==['B_'+k for k in data['names']]
assert np.array_equal([p.vertices[:] for p in ob.data.polygons],data['tri'])
for v in ob.data.vertices:
    assert all(g.weight==data['W'][v.index,g.group] for g in v.groups)
    assert len(v.groups)==np.count_nonzero(data['W'][v.index])
print('Rig',ob.parent,wand.parent,wand.parent_bone,len(bpy.data.actions))
ramps=json.loads((tex/'m426_ramps.json').read_text())['materials'][0]['ramps']
def material(name,regions=None):
    stem='m426' if regions else name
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
    if name!='m426_wand':
        normal=node('NormalMap',-520,-426)
        link(image('normal',-470),normal.inputs['Color'])
        link(normal.outputs[0],bs.inputs['Normal'])
    return mat
for name,r in ramps.items(): material(name,r)
ob.data.materials[0]=bpy.data.materials['m426_a']
ob.data.materials[1]=material('m426_head')
wand.data.materials.append(material('m426_wand'))
for space in bpy.context.screen.areas:
    if space.type=='VIEW_3D': space.spaces.active.shading.type='MATERIAL'
# Static channels omitted by glTF must return to bind when switching actions in Blender.
arm=ob.parent
for bone in arm.pose.bones:bone.matrix_basis.identity()
for act in bpy.data.actions:
    bag=act.layers[0].strips[0].channelbag(act.slots[0])
    keyed={(f.data_path,f.array_index) for f in bag.fcurves}
    for bone in arm.pose.bones:
        assert bone.rotation_mode=='QUATERNION'
        for prop,values in [('location',(0,0,0)),('rotation_quaternion',(1,0,0,0))]:
            key=bone.path_from_id(prop)
            for i,value in enumerate(values):
                if (key,i) not in keyed:
                    curve=bag.fcurves.new(key,index=i)
                    curve.keyframe_points.insert(0,value)
bpy.context.scene.frame_set(0)
path=str(work/'m426_astra_painted.blend')
bpy.ops.wm.save_as_mainfile(filepath=path,relative_remap=True)
bpy.ops.wm.open_mainfile(filepath=path)
sc=bpy.context.scene
ob=bpy.data.objects['M426']
wand=bpy.data.objects['Staff']
arm=next(o for o in sc.objects if o.type=='ARMATURE')
assert len(bpy.data.actions)==9 and arm.animation_data.action is None
assert len([i for i in bpy.data.images if i.packed_file])==9
for img in bpy.data.images:
    if img.packed_file:
        assert img.packed_file.data==(tex/Path(img.filepath).name).read_bytes(),img.name
assert all(bpy.data.materials[k].use_fake_user for k in ramps)
assert len(ob.data.polygons)==11962
uv=np.array([p.uv[:] for p in ob.data.uv_layers.active.data]).reshape(-1,3,2)
for i,part in enumerate(('body','head')):
    a=np.load(work/f'{part}_uv.npz')
    assert np.array_equal(uv[a['which']],a['uv'].astype('f'))
    assert all(ob.data.polygons[int(j)].material_index==i for j in a['which'])
# Every keyed and intervening half frame still moves like the contact-tested mesh.
count=0
for track in arm.animation_data.nla_tracks:track.mute=True
max_err=0.
for act in bpy.data.actions:
    arm.animation_data.action=act
    arm.animation_data.action_slot=act.slots[0]
    cache=np.load(work/(act.name+'.npz'))
    motion=cache['v']*.001
    staff=cache['staff']*.001
    wood=np.load(work/'wand.npz')['v']/1000
    v=np.empty(motion[0].size,'f')
    for f,expected in enumerate(motion):
        sc.frame_set(f//2,subframe=.5*(f%2))
        ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices.foreach_get('co',v)
        world=np.array(wand.matrix_world)
        error=max(np.max(np.abs(expected.ravel()-v)),np.max(np.abs(wood@world[:3,:3].T+world[:3,3]-staff[f])))
        max_err=max(max_err,error)
        assert error<1e-5,(act.name,f,error)
        count+=1
print('Verified saved master',len(arm.data.bones),'bones',count,'samples',max_err)
