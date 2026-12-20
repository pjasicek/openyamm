"""Softbox clay from the saved master. Render settings and lights live only for this process."""
import bpy,sys
from pathlib import Path
from math import *
from mathutils import Vector
P=Path(__file__).resolve().parents[1]
work=P/'work'
bpy.ops.wm.open_mainfile(filepath=str(work/'mm7_m372_astra.blend'))
sc=bpy.context.scene
ob=bpy.data.objects['M372']
sc.render.engine='CYCLES'
sc.cycles.samples=4
sc.cycles.max_bounces=2
sc.cycles.use_denoising=True
for m in ob.data.materials:
    tree=m.node_tree
    ao=tree.nodes.new('ShaderNodeAmbientOcclusion')
    ao.location=(-330,230)
    ao.samples=3
    ao.inputs['Distance'].default_value=.028
    ao.inputs['Color'].default_value=m.diffuse_color
    tree.links.new(ao.outputs['Color'],tree.nodes.get('Principled BSDF').inputs['Base Color'])
sc.render.film_transparent=True
sc.world=bpy.data.worlds.new("Fill")
sc.world.color=(.085,)*3
sc.view_settings.view_transform='AgX'
sc.view_settings.exposure=-.52
sc.view_settings.look='AgX - Medium High Contrast'
sc.render.resolution_percentage=100
cam=bpy.data.objects.new('Review',bpy.data.cameras.new("Orthographic"))
sc.collection.objects.link(cam)
sc.camera=cam
cam.data.type='ORTHO'
lights=[]
for power,size in [(322,1.12),(68,2.1),(298,1.4),(38,1.6),(14,.42),(11,.125)]:
    data=bpy.data.lights.new('Softbox','AREA')
    data.energy=power*.36
    data.shape='DISK'
    data.size=size
    o=bpy.data.objects.new('Light',data) 
    sc.collection.objects.link(o)
    lights.append(o)

from mathutils import Matrix
import json
cams=json.loads((work/'cameras.json').read_text())
for k in sys.argv[sys.argv.index('--')+1:]:
    axes,aim,scale,w,h=cams[k]
    u,up,d=map(Vector,axes)
    centre=Vector(aim)/1000
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    cam.location=centre+d*4
    cam.rotation_euler=Matrix((u,up,d)).transposed().to_euler()
    span=max(w,h)/scale/1000
    cam.data.ortho_scale=span
    name='studio_'+k
    for o,(x,y,z) in zip(lights,[(-1.52,1.02,1.65),(1.6,1.5,.4),(.85,-1.45,1.32),(-.35,1.75,-1.05),(.26,.59,-.76),(-.17,.85,.25)]):
        o.location=centre+d*y+u*x+up*z
        target=centre if o!=lights[-2] else Vector((0,0,.09))
        o.hide_render=(o==lights[-2] and span<1) or (o==lights[-1] and span>1)
        o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=str(work/(name+'.png'))
    bpy.ops.render.render(write_still=True)
