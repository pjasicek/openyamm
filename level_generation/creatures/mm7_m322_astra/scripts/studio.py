"""Light the packed materials in Cycles in the matching master cameras."""
import sys,bpy,math
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
sys.dont_write_bytecode=True
bpy.ops.wm.open_mainfile(filepath=str(P/'work/m322_astra.blend'))
sc=bpy.context.scene
ob,=[o for o in sc.objects if o.type=='MESH']
sc.render.engine='CYCLES'
sc.cycles.samples=12
sc.cycles.max_bounces=2
sc.cycles.use_denoising=True
sc.render.film_transparent=False
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGBA'
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.view_settings.exposure=-.79
sc.world=bpy.data.worlds.new("Sky")
sc.world.color=(.087,.091,.105)
sc.render.resolution_percentage=100
cam=bpy.data.objects.new('Review',bpy.data.cameras.new("Orthographic"))
sc.collection.objects.link(cam)
sc.camera=cam
cam.data.type='ORTHO'
lights=[]
for power,size in [(114,1.34),(40,2.3),(83,1.55),(11,1.85),(2,.33),(13,.8)]:
    data=bpy.data.lights.new('Softbox','AREA')
    data.energy=power
    data.shape='DISK'
    data.size=size
    o=bpy.data.objects.new('Light',data)
    sc.collection.objects.link(o)
    lights.append(o)
for key,angle,z,span,variant in [('front',0,1.608,.31,'a1'),('side',-56,1.598,.34,'b2'),
                                ('vest',25,1.29,.50,'c1'),('back',154,1.43,.69,'a1')]:
    for j,part in enumerate(('body','head')):
        ob.data.materials[j]=bpy.data.materials[part+'_m322_'+variant]
    center=Vector((0,0,z))
    w=h=560
    t=math.radians(angle)
    d=Vector((math.sin(t),-math.cos(t),0))
    u=Vector((math.cos(t),math.sin(t),0))
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    cam.location=center+d*4
    cam.rotation_euler=(math.pi/2,0,t)
    cam.data.ortho_scale=span
    for o,(x,y,z) in zip(lights,[(-1.18,1.38,1.65),(1.6,1.5,.4),(.85,-1.45,1.32),(-.35,1.75,-1.05),(-.23,.9,.45),(.29,.75,-.53)]):
        o.location=center+d*y+u*x+Vector((0,0,z))
        o.hide_render=o==lights[-1] and span<1.6
        target=Vector((0,0,.09)) if o==lights[-1] else center
        o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=str(P/f'work/lit_{key}.png')
    bpy.ops.render.render(write_still=True)
