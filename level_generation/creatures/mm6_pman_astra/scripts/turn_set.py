"""Vertex colours on the packed rest mesh. Remove the coat for the underside cutaway."""
from pathlib import Path
import bpy, bmesh, numpy as np
from mathutils import Vector

p=Path(__file__).resolve().parents[1]
w=p/'work'
bpy.ops.wm.open_mainfile(filepath=str(w/'stage5.blend'))
sc=bpy.context.scene
ob=bpy.data.objects['Peasant']
data=np.load(w/'turn_weights.npz')
mask=data['weights']
rigid=data['rigid']
assert (mask[rigid,2]==1).all()
anatomical=set(rigid.tolist())
colour=ob.data.color_attributes.new(name='Set',type='FLOAT_COLOR',domain='POINT')
for v in ob.data.vertices:
    s,n,h=mask[v.index]
    colour.data[v.index].color=(.97,.41,.068,1) if v.index in anatomical else ((.03,.54,.49,1) if n+h>0 else (.073,.12,.19,1))
mat=bpy.data.materials.new('Head set')
mat.use_nodes=True
nodes=mat.node_tree.nodes
src=nodes.new('ShaderNodeVertexColor')
src.layer_name='Set'
mat.node_tree.links.new(src.outputs['Color'],nodes['Principled BSDF'].inputs['Base Color'])
ob.data.materials.clear()
ob.data.materials.append(mat)
sc.render.engine='CYCLES'
sc.cycles.samples=10
sc.cycles.use_denoising=True
sc.cycles.device='CPU'
sc.view_settings.view_transform='Standard'
sc.render.resolution_x=sc.render.resolution_y=640
sc.render.resolution_percentage=100
sc.world=bpy.data.worlds.new('World')
sc.world.use_nodes=True
sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.105,.136,.19,1)
sun=bpy.data.objects.new('Sun',bpy.data.lights.new('Sun','SUN'))
sun.data.energy=2.7
sun.data.angle=.3
camera=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera'))
sc.collection.objects.link(camera)
sc.collection.objects.link(sun)
sc.camera=camera
camera.data.type='ORTHO'
camera.data.ortho_scale=.395
for k,eye in enumerate([(0,-1,0),(1,0,0),(.09,-.61,-.79)]):
    if k==2:
        mesh=bmesh.new()
        mesh.from_mesh(ob.data)
        mesh.verts.ensure_lookup_table()
        bmesh.ops.delete(mesh,geom=[v for v in mesh.verts if not mask[v.index].any()],context='VERTS')
        mesh.to_mesh(ob.data)
        mesh.free()
        camera.data.ortho_scale=.389
    target=Vector((0,-.013,1.576 if k!=2 else 1.59))
    camera.location=target+Vector(eye)
    camera.rotation_euler=(-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    sun.rotation_euler=(-(Vector(eye)+Vector((.56,-.52,.40)))).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=str(w/f'set5_{k}.png')
    bpy.ops.render.render(write_still=True)
