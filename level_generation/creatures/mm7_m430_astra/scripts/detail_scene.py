"""Neutral grey, identical light, scale and pose in both columns. Store bind form and preview as shape keys."""
from pathlib import Path
import numpy as np
from math import sin,cos,radians,atan
from mathutils import Vector
import bpy
P=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
s=bpy.context.scene
s.render.engine='CYCLES';s.cycles.samples=6;s.cycles.max_bounces=2;s.cycles.use_denoising=True
s.render.threads_mode='FIXED';s.render.threads=6
s.world=bpy.data.worlds.new('Studio')
s.world.color=(.20,.22,.25)
s.view_settings.view_transform='Standard'
s.render.image_settings.file_format='PNG'
cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera'))
s.collection.objects.link(cam);s.camera=cam
sun=bpy.data.objects.new('Key',bpy.data.lights.new('Key','SUN'))
s.collection.objects.link(sun);sun.data.energy=2.1;sun.data.angle=.14
rim=bpy.data.objects.new('Edge',bpy.data.lights.new('Edge','SUN'))
s.collection.objects.link(rim);rim.data.energy=1.65;rim.data.angle=.31
clay=bpy.data.materials.new('Clay');clay.diffuse_color=(.54,.54,.54,1)
models=[]
for name in ['Drapery','Claw','Fist','Visage','Knife','Reduced']:
    data=np.load(P/f'work/{name}.npz')
    me=bpy.data.meshes.new(name)
    me.from_pydata(data['v'],[],data['f']);me.update()
    me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
    me.materials.append(clay)
    obj=bpy.data.objects.new(name,me);s.collection.objects.link(obj)
    obj.shape_key_add(name='Bind')
    key=obj.shape_key_add(name='Standing')
    key.data.foreach_set('co',data['x'].ravel());key.value=1
    models.append(obj)
views=np.load(P/'work/views.npz')
def turn(a,e=0):
    a,e=radians(a),radians(e)
    return Vector((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))
def setup(a,e,at,w,h,height,d=None):
    s.render.resolution_x=w;s.render.resolution_y=h
    cam.data.type='PERSP' if d else 'ORTHO'
    cam.data.sensor_fit='VERTICAL';cam.data.ortho_scale=height
    if d:cam.data.lens=cam.data.sensor_height*d/height
    cam.location=Vector(at)+(d or 3)*turn(a,e)
    cam.rotation_euler=(-turn(a,e)).to_track_quat('-Z','Y').to_euler()
    sun.rotation_euler=(-turn(a-45,44)).to_track_quat('-Z','Y').to_euler()
    rim.rotation_euler=(-turn(a+130,24)).to_track_quat('-Z','Y').to_euler()
setup(-22,0,(0,-.04,.89),780,960,2.)
models[-1].hide_render=True;models[-1].hide_set(True)
bpy.ops.wm.save_as_mainfile(filepath=str(P/'work/sculpt.blend'),compress=True)
for high in (True,False):
    for obj in models:obj.hide_render=(obj==models[-1])==high
    for i,job in enumerate([(a,0,(0,-.04,.89),408,704,1.91) for a in (0,-39,-90,180)]+[
            (0,2,(0,-.074,1.59),816,740,.431,1.),
            (45,4,(0,-.066,1.59),816,740,.450,1.),
            (90,1,(0,-.065,1.569),816,740,.485,1.),
            (180,1,(0,.037,1.54),816,740,.536,1.),
            (20,13,views['left']+[0,0,.043],816,692,.32,.72),
            (-16,8,views['right'],816,692,.241,.72)]):
        setup(*job)
        s.render.filepath=str(P/f'work/film/{i}_{int(high)}.png')
        bpy.ops.render.render(write_still=True)
