"""One matched material preview using the packed Blender shader under a large key."""
import bpy
from mathutils import Vector
from pathlib import Path
w=Path(__file__).resolve().parents[1]/'work'
for stage in (4,5):
    bpy.ops.wm.open_mainfile(filepath=str(w/f'stage{stage}.blend'))
    scene=bpy.context.scene
    scene['Monster ID']=343
    scene.update_tag()
    scene.frame_set(0)
    if stage==4:
        for mat in bpy.data.objects['Elf'].data.materials:
            bsdf=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
            bsdf.inputs['Specular IOR Level'].default_value=0.
    scene.render.engine='CYCLES'
    scene.cycles.device='CPU'
    scene.cycles.samples=10
    scene.cycles.max_bounces=2
    scene.cycles.use_denoising=True
    scene.cycles.seed=332
    scene.view_settings.view_transform='Standard'
    scene.world=bpy.data.worlds.new('Studio fill')
    scene.world.color=(.33,.36,.4)
    center=Vector((0,-.045,1.49))
    def aim(obj):
        obj.rotation_euler=(center-obj.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add(location=(-.43,-1.23,1.63))
    scene.camera=bpy.context.object
    aim(scene.camera)
    scene.camera.data.lens=79
    for where,size,energy in [((-.50,-.88,2.31),.65,33),((.69,.55,2.24),.55,20)]:
        bpy.ops.object.light_add(type='AREA',location=where)
        lamp=bpy.context.object
        lamp.data.energy=energy
        lamp.data.shape='DISK'
        lamp.data.size=size
        aim(lamp)
    scene.render.resolution_percentage=100
    scene.render.resolution_x=510
    scene.render.resolution_y=546
    scene.render.film_transparent=True
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGBA'
    scene.render.filepath=str(w/f's5/light{stage}.png')
    bpy.ops.render.render(write_still=True)
