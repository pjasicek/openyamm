"""One material check from the reopened file. No camera or lighting changes saved to the master."""
import bpy
from mathutils import Vector
from pathlib import Path
p=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(p/'work/stage3.blend'))
sc=bpy.context.scene
sc.render.engine='CYCLES'
sc.cycles.device='CPU'
sc.cycles.samples=24
sc.cycles.use_denoising=True
sc.cycles.max_bounces=3
sc.render.resolution_x=906
sc.render.resolution_y=1180
sc.render.resolution_percentage=100
sc.view_settings.view_transform='Standard'
sc.world=bpy.data.worlds.new('Studio')
sc.world.color=(.155,.173,.20)
def aim(ob,location,target):
    ob.location=location
    ob.rotation_euler=(Vector(target)-Vector(location)).to_track_quat('-Z','Y').to_euler()
    sc.collection.objects.link(ob)
    return ob
target=(0,-.045,1.346)
cam=bpy.data.cameras.new('Portrait')
cam.lens=80
sc.camera=aim(bpy.data.objects.new(cam.name,cam),(-.703,-1.873,1.553),target)
for i,(position,energy,size) in enumerate([((-.78,-1.14,2.25),25,.99),((.94,-.87,1.59),10,1.23),
                                         ((.34,.72,2.02),12,1.12)]):
    lamp=bpy.data.lights.new(str(i),'AREA')
    lamp.energy=energy
    lamp.size=size
    aim(bpy.data.objects.new('Panel',lamp),position,target)
sc.render.image_settings.file_format='PNG'
sc.render.filepath=str(p/'review/S3_material.png')
bpy.ops.render.render(write_still=True)
assert Path(sc.render.filepath).is_file()
