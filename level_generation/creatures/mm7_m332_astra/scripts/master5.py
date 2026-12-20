"""Make an editable, packed S5 copy of the approved master. Keep its armature, selectors and motion."""
from pathlib import Path
import bpy,numpy as np,json
P=Path(__file__).resolve().parents[1]
w=P/'work'
maps=P/'textures/final'
d=np.load(w/'bound.npz')
bpy.ops.wm.open_mainfile(filepath=str(w/'stage4.blend'))
bpy.context.preferences.filepaths.save_version=0
for part,mat in zip(('body','head'),bpy.data.objects['Elf'].data.materials,strict=True):
    tree=mat.node_tree
    for kind in ('basecolor','mask','normal','orm'):
        img=tree.nodes[kind].image
        if kind!='mask':
            path=P/f'textures/s5/{part}_{kind}.png'
            assert not img.packed_file
            img.filepath=bpy.path.relpath(str(path))
            img.reload()
        img.pack()
    split=tree.nodes['AO / roughness / metallic']
    split.name=split.label='Specular R / Roughness G / Metal B'
    shader=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
    shader.location.x=648
    next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL').location.x=980
    strength=tree.nodes.new('ShaderNodeMath')
    strength.operation='MULTIPLY'
    strength.inputs[1].default_value=.5
    strength.location=417,253
    strength.label='Dielectric strength'
    tree.links.new(split.outputs[0],strength.inputs[0])
    tree.links.new(strength.outputs[0],shader.inputs['Specular IOR Level'])
    mat['openyamm_specular_mask']=True
    mat['openyamm_specular']=1.
scene=w/'stage5.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(scene))
bpy.ops.wm.open_mainfile(filepath=str(scene))
sc=bpy.context.scene
arm=bpy.data.objects['Astra']
ob=bpy.data.objects['Elf']
me=ob.data
assert np.array_equal(d['tri'],[p.vertices[:] for p in me.polygons])
assert np.array_equal(d['uv'].reshape(-1,2),[u.uv[:] for u in me.uv_layers.active.data])
assert np.array_equal(d['head'],[p.material_index for p in me.polygons])
assert len(bpy.data.actions)==7 and len(arm.data.bones)==97
cfg=json.loads((maps/'ramps.json').read_text())
assert sc['Monster ID']==342 and len(me.materials)==2
assert arm.animation_data.action is None
for i,look in enumerate(cfg['variants']):
    sc['Monster ID']=340+i
    sc.update_tag()
    sc.frame_set(i)
    deps=bpy.context.evaluated_depsgraph_get()
    for j,mat in enumerate(me.materials):
        nodes=mat.evaluated_get(deps).node_tree.nodes
        value=nodes['Monster ID'].outputs[0].default_value
        assert value==340+i,(look,mat.name,value)
        ramp=nodes[look].color_ramp
        expected=cfg['materials'][j]['ramps'][look][j]['colors']
        assert np.allclose([ramp.evaluate(k/15)[:3] for k in range(16)],expected,atol=2e-6)
        if not i:
            for kind in ['basecolor','mask','normal','orm']:
                image=nodes[kind].image
                source=(maps if kind=='mask' else P/'textures/s5')/(['body','head'][j]+'_'+kind+'.png')
                assert Path(bpy.path.abspath(image.filepath)).samefile(source)
                assert image.packed_file.data==source.read_bytes()
                assert mat['openyamm_specular_mask'] and mat['openyamm_specular']==1.
                assert image.size[0]==(2048 if j==0 and kind in ['basecolor','mask'] else 1024)
print('Nine selectors, ramps and eight map links verified')
print('Master',len(me.polygons),'triangles',len(me.vertices),'vertices, 97 bones, 7 actions')
