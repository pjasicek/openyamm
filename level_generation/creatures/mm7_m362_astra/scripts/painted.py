"""Pack the default aa look into a review copy of the frozen Blender rig."""
from pathlib import Path
import bpy,numpy as np
P=Path(__file__).resolve().parents[1]
w=P/'work'
maps=P/'textures/graded'
bpy.ops.wm.open_mainfile(filepath=str(w/'uv.blend'))
bpy.context.preferences.filepaths.save_version=0
ob=bpy.data.objects['M362']
for part,mat in zip(('body','head'),ob.data.materials,strict=True):
    mat.use_nodes=True
    nodes=mat.node_tree.nodes
    link=mat.node_tree.links.new
    shader=nodes.get('Principled BSDF')
    shader.inputs['Metallic'].default_value=0
    def image(path,y,colour=False):
        texture=nodes.new('ShaderNodeTexImage')
        texture.location=(-810,y)
        texture.image=bpy.data.images.load(str(path))
        if not colour:texture.image.colorspace_settings.name='Non-Color'
        texture.image.pack()
        return texture
    base=image(w/f'{part}_aa.png',330,True)
    link(base.outputs['Color'],shader.inputs['Base Color'])
    orm=image(maps/f'{part}_orm.png',15)
    split=nodes.new('ShaderNodeSeparateColor')
    split.location=(-420,5)
    link(orm.outputs['Color'],split.inputs[0])
    link(split.outputs['Green'],shader.inputs['Roughness'])
    normal=image(maps/f'{part}_normal.png',-295)
    bump=nodes.new('ShaderNodeNormalMap')
    bump.location=(-420,-300)
    link(normal.outputs['Color'],bump.inputs['Color'])
    link(bump.outputs['Normal'],shader.inputs['Normal'])
    nodes.active=base
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.shading.color_type='TEXTURE'
            space.overlay.show_overlays=False
            space.region_3d.view_location=(0,0,.85)
            space.region_3d.view_distance=2.8
            space.region_3d.view_rotation=(.7071068,.7071068,0,0)
            space.region_3d.view_perspective='ORTHO'
path=str(w/'painted.blend')
bpy.ops.wm.save_as_mainfile(filepath=path)
bpy.ops.wm.open_mainfile(filepath=path)
me=bpy.data.objects['M362'].data
assert len(me.polygons)==11998 and len(bpy.data.actions)==7
assert len(bpy.data.objects['Astra'].data.bones)==110
assert np.array_equal(np.load(w/'bound.npz')['uv'].reshape(-1,2),[u.uv[:] for u in me.uv_layers.active.data])
for m in me.materials:
    images=[n.image for n in m.node_tree.nodes if n.type=='TEX_IMAGE']
    assert len(images)==3 and all(i.packed_file and i.size[0]>=1024 for i in images)
print('Verified painted aa scene, both sets packed.')
